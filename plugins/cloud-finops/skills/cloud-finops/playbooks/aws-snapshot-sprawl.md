---
name: aws-snapshot-sprawl
scope: aws
service: AWS EBS / RDS Snapshots
waste_category: orphaned
confidence: likely
questions:
  - "We have thousands of old EBS and RDS snapshots. Which ones can go?"
  - "How do we find snapshots whose volume or AMI no longer exists?"
  - "Should we move old snapshots to the archive tier or delete them?"
  - "Why does our snapshot count grow every month while the workloads do not?"
  - "Nous avons des milliers de snapshots EBS et RDS : lesquels supprimer ou archiver ?"
---

# AWS Snapshot Sprawl

## Problem

At us-east-1 list rates read in November 2026, EBS snapshots are billed at
$0.05/GB-month in the Standard tier (the Archive tier is cheaper at the cost
of slower restore), and RDS backup storage, automated backups and manual
snapshots together, is free up to 100% of the provisioned database storage
in the Region and $0.095/GB-month above that. Over years of un-curated
CI / CD pipelines, broken backup automation, and forgotten one-off
"before-the-upgrade" snapshots, accounts accumulate tens of TB of snapshot
storage with no owner and no recovery test in living memory. Cost grows
linearly forever; nothing prunes it. The rates are illustrative; verify
against live pricing before sizing a business case.

## Symptoms

- Number of snapshots in the account grows month-over-month with no
  matching growth in workloads
- Many snapshots have no associated AMI, no `aws:tag:owner`, and no
  parent volume (the volume was deleted long ago)
- The oldest snapshot in the account is > 24 months old, no matching
  compliance retention requirement explains it
- Dev / test accounts hold larger snapshot inventory than production
  (a clear smell)
- Manual RDS snapshots named after an incident, an upgrade or a ticket, with
  no `owner` or `purpose` tag, taken by an on-call engineer under pressure.
  AWS keeps manual snapshots until someone deletes them: they sit outside the
  backup retention period and do not expire, so the incident ends and the
  snapshot does not

## Detection

```sql
-- Athena over CUR 2.0: top snapshot and backup spend by account, last 30 days.
-- EBS bills EBS:SnapshotUsage (Standard) and EBS:SnapshotArchiveStorage;
-- RDS bills backup storage above the free allocation as RDS:ChargedBackupUsage
-- and Aurora as Aurora:BackupUsage - neither RDS type contains "Snapshot".
SELECT
  line_item_usage_account_id      AS account,
  line_item_usage_type            AS usage_type,
  SUM(line_item_usage_amount)     AS gb_month,
  SUM(line_item_unblended_cost)   AS cost_30d
FROM cur2
WHERE line_item_usage_start_date >= current_date - interval '30' day
  AND product_servicecode IN ('AmazonEC2', 'AmazonRDS')
  AND (line_item_usage_type LIKE '%EBS:Snapshot%'
       OR line_item_usage_type LIKE '%BackupUsage%')
GROUP BY 1, 2
ORDER BY cost_30d DESC;
```

Cross-reference with the EC2 API to find orphaned snapshots. The EC2
documentation names no tag that links a snapshot to its AMI: the link lives in
the AMI's block device mappings
([AWS re:Post](https://repost.aws/knowledge-center/view-ami-snapshot-encryption-details),
read 9 November 2026). Build the list of snapshot IDs your AMIs use and of
volume IDs that still exist, then keep the snapshots that match neither:

```bash
# Snapshots used by no AMI you own AND whose source volume no longer exists
# (run per Region; snapshot and volume IDs cannot collide, so one list works)
{ aws ec2 describe-images --owners self \
    --query 'Images[].BlockDeviceMappings[].Ebs.SnapshotId' --output text
  aws ec2 describe-volumes --query 'Volumes[].VolumeId' --output text
} | tr '\t' '\n' | sort -u > in-use.txt
aws ec2 describe-snapshots --owner-ids self \
  --query 'Snapshots[].[SnapshotId,VolumeId,StartTime,VolumeSize]' --output text \
  | awk 'NR==FNR {used[$1]=1; next} !($1 in used) && !($2 in used)' in-use.txt -
```

Manual RDS snapshots need their own pass, because the automated-backup
retention window never touches them:

```bash
# Manual RDS snapshots older than 30 days with no owner or purpose tag
CUTOFF=$(date -u -d '30 days ago' +%Y-%m-%dT%H:%M:%SZ)
aws rds describe-db-snapshots --snapshot-type manual \
  --query "DBSnapshots[?SnapshotCreateTime<='${CUTOFF}'].{Id:DBSnapshotIdentifier,Db:DBInstanceIdentifier,Created:SnapshotCreateTime,Gb:AllocatedStorage,Tags:TagList}" \
  --output json \
  | jq '[.[] | select(((.Tags // []) | map(.Key)) as $k | ($k | index("owner")) == null or ($k | index("purpose")) == null)]'
```

Source: https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_CreateSnapshot.html
(manual snapshots are not subject to the backup retention period and do not
expire; read 14 October 2026).

Since 2 November 2026 RDS backup storage is billed per snapshot: in Cost Explorer
and the CUR each snapshot is its own line, with the snapshot ARN as resource ID, so
the list above can be ranked by cost and not only by age. Allocation rules that
matched a DB instance ARN no longer catch snapshot charges
(https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html,
read 14 November 2026).

## Fix

1. Tag every snapshot with `owner`, `purpose`, and `retention-until` as a
   one-time pass.
2. Delete snapshots that are: (a) older than the documented retention
   window, AND (b) have no parent AMI, AND (c) are in a non-prod account.
3. For remaining production snapshots, move pre-defined retention tiers
   to **EBS Snapshot Archive** (~75% cheaper, restore takes 24-72 h - fine
   for compliance retention, not for hot DR). Archive monthly, quarterly or
   yearly snapshots and the last snapshot of a retired volume, not daily
   incrementals: archiving converts a snapshot to a full snapshot, and AWS
   states that archiving daily incremental snapshots of a single volume can
   cost more than leaving them in the standard tier. The archive tier has a
   90-day minimum: deleting or permanently restoring earlier bills the
   remaining days (usage type `SnapshotArchiveEarlyDelete`). A snapshot used
   by an AMI can be archived only once every such AMI is disabled
   ([considerations](https://docs.aws.amazon.com/ebs/latest/userguide/snapshot-archive-considerations.html),
   [pricing and billing](https://docs.aws.amazon.com/ebs/latest/userguide/snapshot-archive-pricing.html),
   read 4 December 2026).
4. Establish ongoing curation via **Data Lifecycle Manager** policies tied
   to tag rules, NOT calendar-based mass delete.
5. Test restore on a sample once - if no one in the org has restored a
   snapshot from this set in 12 months, the recovery story is not
   credible and the snapshots are theatre, not insurance.
6. Put "tag or delete the manual snapshot" on the incident close-out
   checklist. The on-call engineer who took it is rarely the person running
   the clean-up automation, which is why incident-time snapshots are the
   backup waste nobody owns (an observation from an Equifax engineer,
   Seshadri Reddy Kommepalli, at FinOps X 2026).
7. Check the **Recycle Bin** before declaring the saving. A deleted snapshot
   that matches a Recycle Bin retention rule stays billed at the normal
   snapshot rate until its retention period expires, so a clean-up can show
   no drop in the bill for weeks. List the Region's retention rules first,
   and filter cost on the AWS-generated cost allocation tag
   `aws:recycle-bin:resource-in-bin` = `true` (only the management account
   can activate it, in the Billing console) to see what the bin still costs
   ([Recycle Bin](https://docs.aws.amazon.com/ebs/latest/userguide/recycle-bin.html),
   read 17 November 2026).
8. Turn on **TRIM** for high-churn volumes (databases that compact pages or
   drop temporary tables): since 30 November 2026 EBS leaves blocks the
   operating system has trimmed out of new snapshots, on every volume type
   attached to a Nitro instance. It is off by default except on Adaptive
   Volumes, applies to an existing volume only after a detach and reattach,
   and does not shrink existing snapshots; outside Adaptive Volumes the
   volume itself still bills on provisioned size
   ([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/11/ebs-trim-command-all-volume-types/),
   read 5 December 2026).

## Anti-pattern

- Mass-delete by age alone. A 5-year-old snapshot may be the only copy of
  the production database from before a destructive migration; deleting it
  costs nothing in $ but everything in trust.
- Moving snapshots to Archive tier without confirming RTO. If your DR plan
  needs a 4-hour recovery, Archive tier (24-72 h restore) silently
  invalidates it.
- An age rule (for example 30 days) that archives every daily snapshot:
  each becomes a full copy with a 90-day minimum, so the bill can rise.

## See also

- `references/finops-aws-patterns-storage.md` - Storage Optimization Patterns,
  including EBS Snapshot Archive tiering and the unaccessed-snapshot pattern
- `references/finops-aws.md` - RDS backup and snapshot retention discipline
  in the database cost optimisation section
- `references/finops-waste-detection-playbooks.md` - "orphaned" category
  rubric

---

> *Cloud FinOps Playbook by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
