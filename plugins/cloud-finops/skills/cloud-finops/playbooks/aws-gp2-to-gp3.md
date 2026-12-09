---
name: aws-gp2-to-gp3
scope: aws
service: Amazon EBS
waste_category: modernization
confidence: obvious
questions:
  - "Should we move our EBS volumes from gp2 to gp3, and is it safe?"
  - "How much would we save by migrating gp2 volumes to gp3?"
  - "Our small gp2 volumes run out of burst credits. Would gp3 fix that and cost less?"
  - "Which EBS volumes still run on gp2, and how do we find them?"
  - "Faut-il migrer nos volumes EBS de gp2 vers gp3, et que gagne-t-on ?"
---

# AWS gp2-to-gp3 Volume Migration

## Problem

gp3 is the successor to gp2 at a ~20% lower per-GB rate ($0.08 vs
$0.10/GB-month in us-east-1; illustrative list rates read in November
2026), and it decouples performance from size: every gp3 volume gets
3,000 IOPS and 125 MB/s baseline regardless of capacity, where gp2 ties
IOPS to size (3 IOPS per GB) and relies on burst credits below 1,000 GB.
For the bulk of the fleet - volumes at or under 1,000 GB - gp3 is equal
or better on every performance dimension at a lower price, and the
conversion is a **live, in-place modification with no downtime**. gp2
volumes persist purely because nothing forces the migration: new volumes
default to whatever the IaC template says, and templates written before
gp3 existed (December 2020) still say gp2.

## Symptoms

- CUR shows material spend on usage type `EBS:VolumeUsage.gp2`
- IaC modules and launch templates with `volume_type = "gp2"` hardcoded
  or defaulted
- Small gp2 volumes (< 334 GB) suffering burst-credit exhaustion under
  sustained IO - on gp3 the same workload would sit under the 3,000
  IOPS baseline
- AMI-launched instances inheriting gp2 root volumes from old images

## Detection

Single signal - a gp2 volume at or under 1,000 GB converts to gp3 at
equal-or-better performance for less money, no further analysis needed:

```sql
-- Athena over CUR 2.0: gp2 spend by account, last full month
SELECT
  line_item_usage_account_id    AS account_id,
  SUM(line_item_usage_amount)   AS gb_months,
  SUM(line_item_unblended_cost) AS gp2_cost
FROM cur2
WHERE line_item_usage_start_date >= date_trunc('month', current_date - interval '1' month)
  AND line_item_usage_start_date <  date_trunc('month', current_date)
  AND line_item_usage_type LIKE '%EBS:VolumeUsage.gp2'
GROUP BY 1
ORDER BY gp2_cost DESC;
```

Volume-level inventory with the size split that decides the treatment:

```bash
# gp2 volumes; those <= 1000 GiB are the no-analysis-needed cohort
aws ec2 describe-volumes \
  --filters "Name=volume-type,Values=gp2" \
  --query "Volumes[].{id:VolumeId,size:Size,az:AvailabilityZone,state:State}" \
  --output table
```

## Fix

1. Convert every gp2 volume at or under 1,000 GB:
   `aws ec2 modify-volume --volume-id vol-XXXX --volume-type gp3`.
   The volume stays attached and serving IO throughout; the state is
   visible in `describe-volumes-modifications`. Each modification must
   reach `completed` before the next one starts, and a volume accepts at
   most four modifications in a rolling 24 hours. A 1 TiB volume can
   take up to six hours to finish, so batch scripts should poll
   `describe-volumes-modifications` rather than assume a fixed wait.
2. For gp2 volumes **over 1,000 GB**, decide the performance instead of
   inheriting it. With no `--iops` or `--throughput`, EBS provisions the
   higher of the source gp2 performance (3 IOPS/GB, up to 250 MB/s on
   large volumes) and the gp3 baseline (3,000 IOPS, 125 MB/s), and every
   IOPS and MB/s above the baseline is billed at its own per-unit rate.
   Read the CloudWatch volume metrics and set lower values only where the
   workload does not use them. The conversion usually still wins, but
   compute it rather than assume it.
   Source: [Modify an EBS volume using Elastic Volumes](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-modify-volume.html),
   read 9 December 2026.
3. Fix the source: change `gp2` to `gp3` in launch templates,
   CloudFormation/Terraform defaults, and AMI build pipelines, or the
   fleet regrows.
4. Track the residual with the CUR query monthly until
   `EBS:VolumeUsage.gp2` reads zero.

## Anti-pattern

- Assuming a blind conversion of a volume over 1,000 GB saves the full
  per-GB difference. EBS keeps the gp2 performance and bills the IOPS
  and throughput above the gp3 baseline, so the saving is smaller than
  the per-GB comparison suggests. The conversion no longer slows the
  volume down; it is the cost model that misleads.
- Converting io1/io2 volumes with the same script "while at it".
  Provisioned-IOPS volumes exist for latency-sensitive workloads;
  their migration is a rightsizing decision, not a default.
- Waiting to bundle the conversion into a maintenance window. The
  modification is online by design; treating it as risky delays a pure
  saving for months.

## See also

- `playbooks/aws-graviton-candidate.md` - the compute-side
  modernization pattern, same "newer generation, lower rate" shape
- `playbooks/aws-orphaned-ebs-volumes.md` - run the orphan sweep first
  so you do not migrate volumes that should be deleted
- `references/finops-aws-patterns-storage.md` - the enumerated EBS pattern
  catalogue
- `references/finops-waste-detection-playbooks.md` - "modernization"
  category rubric

---

> *Cloud FinOps Playbook by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
