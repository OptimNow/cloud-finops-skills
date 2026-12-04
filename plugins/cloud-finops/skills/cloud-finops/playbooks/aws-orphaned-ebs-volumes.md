---
name: aws-orphaned-ebs-volumes
scope: aws
service: AWS EBS
waste_category: orphaned
confidence: obvious
questions:
  - "Which EBS volumes are attached to nothing, and how much do they cost us?"
  - "Is it safe to delete available EBS volumes left behind by terminated instances?"
  - "Why do we have hundreds of small unattached volumes from autoscaling and EKS?"
  - "How do we stop EBS volumes from surviving the instances they belonged to?"
  - "Quels volumes EBS ne sont rattachés à rien, et peut-on les supprimer sans risque ?"
---

# AWS Orphaned EBS Volumes

## Problem

EBS volumes in the `available` state (detached from any EC2 instance) are
billed at the same per-GB rate as attached volumes: at us-east-1 list rates
read in November 2026, $0.08/GB-month for gp3, $0.10 for gp2 and $0.125
for io2. They accumulate after EC2 instance termination when the volume's
`DeleteOnTermination` flag is `false`, after migrations that left source
disks behind, and after manual snapshot-and-detach workflows. Unlike
snapshots, there is no recovery utility for orphaned volumes - they just
bleed money. The rates are illustrative; verify against live pricing before
sizing a business case.

`DeleteOnTermination=false` is not always a setting someone chose: it is
also an AWS default. AWS deletes by default the root volume created at
launch and a data volume created at launch through the CLI. It preserves by
default a data volume created at launch in the console and any volume
attached after launch. The AMI's block device mapping sets the value at
launch unless the launch overrides it
([preserve data when an instance is terminated](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/preserving-volumes-on-termination.html),
read 3 December 2026).

## Symptoms

- Volumes in `available` state for > 30 days
- Volumes with no `aws:tag:owner`, no `aws:tag:project`, and no parent
  EC2 instance still in the account
- Account holds many small `gp2` / `gp3` volumes (~8 GB or 30 GB) - the
  default sizes from auto-scaling group templates and EKS PVCs that
  outlived their pods
- The volume's `Description` references a project name that has since
  been decommissioned

## Detection

```bash
# All volumes detached, sorted by size (largest first)
aws ec2 describe-volumes \
  --filters Name=status,Values=available \
  --query 'Volumes[].{Id:VolumeId,Size:Size,Created:CreateTime,Type:VolumeType,Tags:Tags}' \
  --output json | jq 'sort_by(-.Size)'
```

```sql
-- Athena over CUR 2.0: EBS spend by volume, to rank the API-detected orphans
-- (CUR carries no attachment state - it bills a detached volume under the same
--  "Storage" usage type as an attached one - so this returns ALL EBS volume
--  spend. The orphan list comes from the describe-volumes call above; this
--  query only tells you which of those volumes are worth acting on first.)
SELECT
  line_item_resource_id           AS volume_id,
  line_item_usage_account_id      AS account,
  -- volume type sits in the product map in CUR 2.0 (gp2, gp3, io2...);
  -- element_at returns NULL rather than failing when the key is absent
  element_at(product, 'volume_api_name') AS volume_type,
  SUM(line_item_usage_amount)     AS gb_month,
  SUM(line_item_unblended_cost)   AS cost_30d
FROM cur2
WHERE line_item_usage_start_date >= current_date - interval '30' day
  AND product_servicecode = 'AmazonEC2'
  AND line_item_usage_type LIKE '%EBS:VolumeUsage%'
GROUP BY 1, 2, 3
ORDER BY cost_30d DESC;
```

## Fix

1. Snapshot before delete (cheap insurance: a snapshot bills on the
   blocks written, not the provisioned size, so it costs a fraction of
   the live volume, and you can keep it for 30 days as a safety net
   before final deletion).
2. Delete volumes in the `available` state with confirmed:
   - No parent EC2 instance in the account
   - No matching live AMI or launch template
   - Detached for > 30 days (7 days is defensible where the volumes are
     known to be ephemeral: EKS PVCs, Auto Scaling churn)
   - No restore activity in the last 90 days
   Run the deletion as "alert first, delete next": publish the target list
   to owners a few days before the job runs (a Friday list for a Monday run
   is one working pattern), honour an exemption tag, and review the
   exemptions quarterly so the list does not become permanent. The fix
   sequence in `references/finops-waste-detection-playbooks.md` carries the
   full shape.
3. Set `DeleteOnTermination=true` in launch templates and Auto Scaling
   Group launch configurations going forward to prevent the pattern at
   source. A launch template does not reach a volume attached after
   launch, which is preserved by default: change the flag on the running
   instance with `aws ec2 modify-instance-attribute --block-device-mappings`,
   and keep `false` on volumes whose data must outlive the instance.
4. For EKS, configure the CSI driver's `reclaimPolicy: Delete` on
   StorageClasses so PVC deletion releases the underlying EBS volume
   automatically.

## Anti-pattern

- Mass-deleting all `available` volumes in a sweep without the
  snapshot-first step. One forgotten compliance archive volume gets
  deleted and the recovery window is gone.
- Treating "no tags" as the trigger to delete. Some legitimate orphans
  carry a manual tag added during a migration; some still-needed
  volumes are untagged. Use the API age + state combination, not tag
  state alone.

## See also

- `references/finops-aws-patterns-storage.md` - Storage Optimization Patterns,
  including EBS volume-type modernisation (gp2 / io1 to gp3 / io2) and the
  unattached-volume pattern
- `playbooks/aws-snapshot-sprawl.md` - related snapshot accumulation
- `references/finops-waste-detection-playbooks.md` - "orphaned" category
  rubric

---

> *Cloud FinOps Playbook by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
