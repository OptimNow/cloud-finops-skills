---
name: finops-aws
fcp_domain: "Optimize Usage & Cost"
fcp_capability: "Usage Optimization"
fcp_capabilities_secondary: ["Rate Optimization", "Architecting & Workload Placement"]
fcp_phases: ["Optimize", "Operate"]
fcp_personas_primary: ["FinOps Practitioner", "Engineering"]
fcp_personas_collaborating: ["Finance", "Procurement"]
fcp_maturity_entry: "Walk"
business_coverage: ["aws:waste:deep", "aws:ai:deep"]
questions:
  - q: "How do we rightsize EC2 instances without breaking production?"
    section: "EC2 rightsizing"
  - q: "Our SageMaker bill is high even when nobody is training. Why?"
    section: "The billed-while-idle trap"
  - q: "How do we pick the right GPU instance size for inference?"
    section: "GPU instance rightsizing"
  - q: "Is a CloudFront flat-rate plan cheaper than pay-as-you-go for us?"
    section: "CloudFront flat-rate pricing plans"
  - q: "S3 Files or EFS: which filesystem access over S3 costs less for our workload?"
    section: "S3 Files vs EFS comparison"
  - "Where do we start to optimise our AWS usage once the billing data is clean?"
  - "Each of our AI agents gets its own Neptune graph and the bill keeps growing. Is there a cheaper mode?"
  - "Comment optimiser l'usage AWS : EC2, conteneurs, GPU, SageMaker, bases de données ?"
---

# FinOps on AWS

> AWS usage optimisation: EC2, container, Lambda and GPU rightsizing, SageMaker
> operational FinOps, database cost drivers, CloudFront flat-rate plans and S3 Files.
>
> Billing data, allocation and governance, commitments (Savings Plans, RIs, Spot, EDP)
> and the enumerated per-service pattern catalogue live in their own files - see the
> routing table below.

---

## Billing, commitments and the pattern catalogue live in their own files

Three parts were split out of this file so a routine question does not load material
it does not need:

| You want | Read |
|---|---|
| CUR and Data Exports, Cost Explorer, Cost Anomaly Detection, account structure and Cost Categories, SCPs, Budgets and spend limits, the FinOps Agent, billing hierarchy and invoices, multi-org billing | `finops-aws-billing.md` |
| Savings Plans, RIs, Spot, commitment decision tree, portfolio liquidity, how an EDP interacts with them | `finops-aws-commitments.md` |
| Private Pricing (EDP, PPA) negotiation, term sheet review | `finops-cloud-contracts.md` |
| The per-service inefficiency catalogue (index) | `finops-aws-patterns.md` |
| A specific named waste pattern with a runnable detection query | `playbooks/aws-*.md` |

## Compute rightsizing

### EC2 rightsizing

Rightsizing is the highest-ROI optimisation for most AWS environments at Crawl/Walk maturity.

**Data sources for rightsizing analysis:**
- AWS Compute Optimizer - ML-based recommendations using CloudWatch metrics
- AWS Cost Explorer rightsizing recommendations (simpler, less granular)
- Third-party tools (CloudHealth, Apptio, cast.ai for containers)

**Rightsizing process:**
1. Enable Compute Optimizer in all accounts (free for EC2 recommendations)
2. Wait 14 days minimum for sufficient utilisation data; where the workload has a
   monthly cycle, set the lookback to 32 days first (see below)
3. Export recommendations and filter for "Over-provisioned" findings
4. Prioritise by potential monthly savings
5. Validate recommendations with workload owners - check peak utilisation, not average
6. Apply changes in non-production first, then production with monitoring period

**Common rightsizing mistakes:**
- Acting on CPU metrics alone without checking memory (CloudWatch memory requires agent)
- Downsizing during off-peak analysis periods without accounting for peak loads
- Rightsizing stateful databases without testing failover behaviour
- Missing network-intensive workloads that appear CPU-idle but are IO-bound
- Reading a burstable (T) instance on its average CPU without its credit metrics
- Planning the resize as a live change (it is a stop and start, see below)

**What Compute Optimizer measures, and over how long.** The lookback is 14 days by
default. 32 days costs nothing more and is the setting AWS points to for monthly
cycles; 93 days needs the paid enhanced infrastructure metrics preference. A 14-day
window that misses a month-end close sizes the instance for its quiet weeks. The
default CPU threshold is P99.5 with 20% headroom on CPU and on memory, and the
"Maximum savings" preset drops to P90 with no CPU headroom, so know which preset
produced a recommendation before defending it (these utilisation settings exist for
EC2 only). Memory is analysed only where the CloudWatch agent publishes it
(`mem_used_percent` in the `CWAgent` namespace with the `InstanceId` dimension on
Linux, `Available MBytes` on Windows) or where it is ingested from Datadog,
Dynatrace, Instana or New Relic. Without memory data, AWS states that Compute
Optimizer only considers instance types with the same memory or more: the
recommendation stays safe, and the saving on memory stays invisible. Sources:
[Rightsizing recommendation preferences](https://docs.aws.amazon.com/compute-optimizer/latest/ug/rightsizing-preferences.html)
and [EC2 instance metrics](https://docs.aws.amazon.com/compute-optimizer/latest/ug/ec2-metrics-analyzed.html),
read 2 December 2026; the same-memory-or-more behaviour comes from an
[AWS launch post](https://aws.amazon.com/blogs/aws-cloud-financial-management/aws-compute-optimizer-launches-integration-with-application-performance-monitoring-and-observability-partners/)
and is not restated in the user guide.

**Burstable (T) instances: read the credits, not the average.** A T instance earns
CPU credits below a baseline set per instance type and spends them above it, so a
low average can hide an instance that drains its credits every working day. What
happens at zero depends on the credit mode. In `standard` mode the instance is
brought down to its baseline and cannot burst until it has earned credits again. In
`unlimited` mode it keeps bursting on surplus credits, and when average CPU over 24
hours exceeds the baseline the excess is billed at a flat rate per vCPU-hour on top
of the instance price. T3, T3a, T4g and the later T families launch in `unlimited`
by default, T2 in `standard`. For a sizing decision:

- Check `CPUCreditBalance` and `CPUCreditUsage` over the lookback, and compare them
  with the baseline and earn rate of the target type (the EC2 credit table), not
  with `CPUUtilization` alone.
- `CPUSurplusCreditsCharged` above zero means the instance pays for its bursts on
  top of its hourly price (`CPUSurplusCreditBalance` is the surplus spent and not
  yet paid down). That alone does not make the T the wrong choice. In AWS's worked
  example (us-east-1 Linux prices) a t3.large has a 30% baseline and costs the same
  as an m5.large at 42.5% average CPU: between the two it pays surplus and is still
  the cheaper instance, and only above the break-even is a fixed-performance family
  cheaper (a T3 bursting at 100% costs about 1.5 times the same-size M5). A smaller
  T is the wrong move for an instance already charged surplus.
- Unpaid surplus credits are charged when the instance is stopped, terminated or
  switched to `standard`, and a change of instance type needs a stop: expect that
  charge at the resize.

Sources: [Key concepts for burstable performance instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-credits-baseline-concepts.html)
and [Unlimited mode concepts](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-performance-instances-unlimited-mode-concepts.html),
read 2 December 2026.

**Each instance type has its own EBS and network ceilings.** An instance's EBS
performance is bounded by the instance type's limit or by the combined performance
of its attached volumes, whichever is smaller. The smaller sizes of a family list a
baseline and a maximum, and hold the maximum for 30 minutes at least once every 24
hours before reverting to the baseline (m5.large: 3,600 IOPS sustained against
18,750 in burst; m5.4xlarge holds its figure indefinitely). Network has the same
shape: instances with 16 vCPUs or fewer are typically listed with "up to" a
bandwidth, which is a burst on network I/O credits lasting 5 to 60 minutes on a
best-effort basis, above a baseline the EC2 console does not show (c5.large: "up to
10 Gigabit", baseline 0.75 Gbps). A workload that waits on disk or network therefore
shows low CPU on the current size and can be throttled on the next one down. Size
against the baselines of the target type, not its maximums:

```bash
# Sustained (baseline) and burst ceilings of the target type
aws ec2 describe-instance-types --instance-types m5.large \
  --query 'InstanceTypes[0].[EbsInfo.EbsOptimizedInfo,NetworkInfo.NetworkCards[0].BaselineBandwidthInGbps]'
```

On the current instance, `EBSIOBalance%` and `EBSByteBalance%` track the two EBS
burst budgets, and CloudWatch's one- and five-minute periods can miss network
microbursts that the ENA driver's allowance metrics record. After a downsize,
re-check what the volumes are provisioned for: IOPS and throughput bought on a gp3
volume beyond what the instance can drive are billed and never delivered (playbook:
`aws-gp2-to-gp3`). Sources:
[Amazon EBS-optimized instance types](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ebs-optimized.html),
[Amazon EC2 instance network bandwidth](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-network-bandwidth.html)
and [Simulating Amazon EC2 EBS burst credits before downsizing an instance](https://aws.amazon.com/blogs/compute/simulating-amazon-ec2-ebs-burst-credits-before-downsizing-an-instance/),
read 2 December 2026.

**The resize is a stop and start.** An EBS-backed instance must be stopped before
its type can change, and it restarts on other hardware: a public IPv4 address that
is not an Elastic IP is replaced, an Auto Scaling group can terminate the stopped
instance unless its processes are suspended, and a Spot Instance cannot be changed
at all. The target type must also accept the number of EBS volumes already attached
([Change the instance type](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/change-instance-type-of-ebs-backed-instance.html),
read 2 December 2026).

**Compute Optimizer idle recommendations: read an empty list against the
exclusions.** Idle findings cover EC2 instances and Auto Scaling groups,
EBS, ECS on Fargate, Aurora and RDS, NAT Gateway, DynamoDB, ElastiCache,
MemoryDB, DocumentDB, WorkSpaces and SageMaker endpoints, refreshed daily
on a 14-day default lookback (EBS attachment and NAT Gateway use 32 days,
WorkSpaces 63). Several resources are never flagged, however idle:
DynamoDB on-demand tables (provisioned only), ElastiCache engines other
than Redis and Valkey, DocumentDB elastic clusters, Auto Stop and Standby
WorkSpaces, RDS read replicas and Aurora Global Database secondaries.
Estimated savings are priced at On-Demand unless the savings estimation
mode preference is on (or Cost Optimization Hub supplies the discount
data), so on usage already covered by a Savings Plan or RI the figure is
overstated; AWS (Rick Ochs, FinOps X 2026) said that above 95% Savings
Plans coverage most rightsizing and idle savings disappear once discounts
are counted, an AWS figure not independently verified. Source:
[Viewing idle resource recommendations](https://docs.aws.amazon.com/compute-optimizer/latest/ug/view-idle-recommendations.html),
read 3 November 2026.

### Container rightsizing (ECS / EKS)

Container rightsizing requires different tooling than EC2 rightsizing.

- AWS Compute Optimizer provides ECS on Fargate recommendations
- For EKS, use Kubernetes VPA (Vertical Pod Autoscaler) recommendations or cast.ai
- Right-size the pod requests/limits before right-sizing the underlying node group
- Node group rightsizing savings are partially offset by bin-packing efficiency changes

**Scale ECS services on `LiveTaskCount` (no charge, October 2026).** ECS publishes
`LiveTaskCount` as a service utilisation metric at no cost and without opting in to
Container Insights. It counts tasks in the `ACTIVATING`, `RUNNING` and `DEACTIVATING`
states, so a task still draining connections during a scale-in is counted, which is
what an auto scaling alarm or capacity view needs. `RunningTaskCount` counts only
tasks whose current and desired states are both `RUNNING`; AWS positions it as a
health signal. Since 1 October 2026 the Container Insights `RunningTaskCount` metric
is no longer billed, with no action needed. Every other Container Insights metric is
still charged as a CloudWatch custom metric, so a cluster that turned on Container
Insights only to get a task count can now drop it and use the free service metrics.
Sources: [AWS What's New, 13 October 2026](https://aws.amazon.com/about-aws/whats-new/2026/10/ecs-service-metrics/),
[ECS service utilisation metrics](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service_utilization.html)
(both read 16 October 2026).

**ECS Managed Instances consolidation (October 2026).** Since 28 October 2026 the
capacity provider repacks tasks across several under-filled instances at once, and
consolidates under-used Spot Instances only after confirming that replacement capacity
exists. It is on by default for new and existing Managed Instances capacity providers,
at no charge, in all Regions; AWS's own test took a 261-task fleet from 19 to 13
instances. It removes the manual bin-pack-and-drain cycle, not the task sizing: an
oversized task definition is now packed tightly, so right-size the tasks first.
Source: [AWS What's New, 28 October 2026](https://aws.amazon.com/about-aws/whats-new/2026/10/ecs-managed-instances-consolidation/),
read 9 November 2026.

### Lambda Web Functions and Event Functions (October 2026)

Since 12 October 2026 Lambda has two function types with different billing shapes.
Existing functions are now called **Event Functions**: a name change only, with the same
pricing and usage types. **Web Functions** are a new type that runs an HTTP server
(Express, Hono and similar, with no adapter) behind a built-in HTTPS endpoint.

| | Event Functions | Web Functions |
|---|---|---|
| Concurrency per environment | One request at a time | Up to 128 (default 64), sharing CPU and memory |
| Compute billed on | Wall-clock duration times configured memory, I/O wait included | Active vCPU-seconds; time spent waiting on I/O is not billed |
| Memory billed on | Included in duration | GB-seconds held by each environment for its whole life, including idle time between requests |
| Requests | Per request | Per request, at 1.5x the Event Functions request charge (us-east-1 price list, 16 October 2026) |
| Shape | Memory 128 MB to 10,240 MB, x86 or Arm | Fixed: 2 Arm64 vCPUs, up to 2 GB, Node.js 24 only, five Regions at launch |
| Scaling floor | Provisioned concurrency available | None: scales from zero, no reserved environments |

**Where Web Functions win and lose.** The saving comes from concurrency: a web handler
that spends most of each request waiting on a database or an API pays for that wait on
Event Functions and not on Web Functions, and many requests share one environment's
memory. The cost is memory that accrues while an environment sits idle, and Lambda keeps
spare environments ahead of demand; AWS does not say whether that headroom is billed.
Low, spiky traffic with long idle gaps can therefore cost more than on Event Functions.
Cap the bill with `maxEnvironments`, and compare on a week of real traffic, not on unit
rates.

**Two things to settle before a migration case.** AWS has not stated whether Compute
Savings Plans cover Web Functions, and the Compute Savings Plans rate file for us-east-1
(13 October 2026) lists no Web Functions usage type, so model them uncovered until AWS
says otherwise. In CUR they appear as `Lambda-Web-Request-ARM`,
`Lambda-Web-vCPU-Second-ARM` and `Lambda-Web-Memory-GB-Second-ARM` (us-east-1 price
list; other Regions carry the usual prefix).

Sources: [AWS What's New, 12 October 2026](https://aws.amazon.com/about-aws/whats-new/2026/10/aws-lambda-web-functions/),
[Lambda pricing](https://aws.amazon.com/lambda/pricing/),
[Web Functions guide](https://docs.aws.amazon.com/lambda/latest/dg/web-functions.html),
[scaling](https://docs.aws.amazon.com/lambda/latest/dg/web-functions-scaling.html),
[Lambda FAQs](https://aws.amazon.com/lambda/faqs/), AWS Price List API for Lambda and
Compute Savings Plans, us-east-1 (all read 16 October 2026).

### GPU instance rightsizing

GPU instances (G4dn, G5, G6, G7, P3, P4d/P4de, P5/P5e/P5en, Inf2, Trn1) are
the highest-dollar rightsizing candidates in any AWS account running ML.
GPU rightsizing is **not** the same problem as CPU rightsizing because the
basic `nvidia-smi` / CloudWatch `GPUUtilization` metric reports whether
the GPU did anything in the interval, not how much of its capacity was
used. A workload using 1 SM out of 108 on an H100 reports `GPU-Util: 100%`.
For real signals, use NVIDIA DCGM Exporter metrics (`DCGM_FI_PROF_GR_ENGINE_ACTIVE`,
`DCGM_FI_PROF_PIPE_TENSOR_ACTIVE`, `DCGM_FI_PROF_DRAM_ACTIVE`,
`DCGM_FI_DEV_FB_USED`). See `finops-for-ai.md` section "GPU utilization is
misleading" for the metric reference.

The five GPU rightsizing patterns with a dedicated playbook:

- **Oversized GPU instance** - workload uses < 30% of GPU compute and
  < 40% of GPU memory.
  [aws-gpu-instance-oversized](../playbooks/aws-gpu-instance-oversized.md)
- **Multi-GPU instance running single-GPU workload** - 7 of 8 GPUs idle
  on a `g5.48xlarge` or `p4d.24xlarge`.
  [aws-multi-gpu-underutilized](../playbooks/aws-multi-gpu-underutilized.md)
- **MIG candidate** - workload uses < 1/7 of an A100 or H100; partition
  via NVIDIA Multi-Instance GPU.
  [aws-mig-candidate](../playbooks/aws-mig-candidate.md)
- **GPU for CPU-bound workload** - the GPU is idle while the CPU is
  saturated; migrate to a `c7i` or `inf2` instance.
  [aws-gpu-for-cpu-bound-workload](../playbooks/aws-gpu-for-cpu-bound-workload.md)
- **Outdated GPU generation** - P3 (V100) or G4dn (T4) workloads that
  would run cheaper per inference on G5, G6, P4d, or P5.
  [aws-outdated-gpu-generation](../playbooks/aws-outdated-gpu-generation.md)

**G7 is a Regional question before it is a price question.** G7 (NVIDIA RTX PRO 4500
Blackwell, 32 GB per GPU, up to 8 GPUs) is sold On-Demand, Spot and under Savings
Plans; on 10 November 2026 it reached London, Mumbai, Sydney and São Paulo, after
Oregon, N. Virginia, Ohio, Spain, Frankfurt and Stockholm. AWS states up to 4.6x the
AI inference performance of G6, a claim to benchmark per workload. A G6 fleet outside
those Regions cannot move yet, and a Compute Savings Plan follows the move while an
EC2 Instance Savings Plan on the G6 family does not
([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-g7-additional-regions/),
read 14 November 2026).

**EKS Auto Mode / ECS Managed Instances GPU fee reduction.** As of 1 July
2026, AWS reduced the EKS Auto Mode management fee for GPU and accelerated
instance types - a 35% reduction for G-series instances and a 60% reduction
for P-series and Trainium instances. The identical fee reduction applies to
ECS Managed Instances. The reduction is applied automatically with no
customer action required. This meaningfully narrows the cost gap between
managed GPU infrastructure and self-managed node groups, making EKS Auto
Mode a more cost-competitive option for GPU workloads (ML inference,
fine-tuning, and batch). Re-evaluate the EKS Auto Mode vs Karpenter /
self-managed cost comparison for GPU node pools in light of this change.
Source: https://aws.amazon.com/about-aws/whats-new/2026/07/amazon-eks-auto-mode-gpu-price

**ECS GPU sharing with NVIDIA MPS (October 2026).** Since 27 October 2026 several ECS
tasks can run on one NVIDIA GPU, each declaring the GPU memory it needs and optionally
a cap on its share of compute, on ECS Managed Instances and ECS on EC2 (Fargate is not
named), in all commercial and GovCloud (US) Regions. It is the container-level answer
to the partial-GPU patterns above: small-model inference and embedding tasks that each
held a whole GPU can share one, the economics of `aws-mig-candidate` without a
MIG-capable instance. Per-task GPU utilisation from the CloudWatch agent identifies
the candidates. Source: [AWS What's New, 27 October 2026](https://aws.amazon.com/about-aws/whats-new/2026/10/amazon-ecs-gpu-sharing-nvidia-mps/),
read 9 November 2026.

---

## SageMaker operational FinOps

SageMaker spend has two cost shapes that differ from generic EC2 and need
their own operational discipline.

### The billed-while-idle trap

SageMaker real-time endpoints and notebook instances are billed at the
underlying instance hourly rate **as long as they are provisioned**,
whether traffic flows through them or not. This differs from
consumption-based services like Lambda or Bedrock on-demand. What makes this
expensive is the spread: idling a small `ml.m5.xlarge` endpoint costs low
hundreds of dollars a month, a `ml.g4dn.xlarge` GPU endpoint a few times that,
and a `p4d.24xlarge` endpoint is in the tens of thousands - roughly two orders
of magnitude between the cheapest and the most expensive thing you can forget
to switch off (indicative, August 2026; pull current rates from the AWS
pricing API or <https://optimtoken.optimnow.io> before quoting a number).
Forgotten POC endpoints, never-decommissioned A/B
variants, and notebook instances left `InService` over a weekend are the
two highest-density waste patterns in any account running SageMaker.

Detection and remediation playbooks:
- [aws-sagemaker-idle-endpoint](../playbooks/aws-sagemaker-idle-endpoint.md)
- [aws-sagemaker-notebook-always-on](../playbooks/aws-sagemaker-notebook-always-on.md)

### Inference deployment pattern selection

SageMaker offers four deployment patterns. The right choice is workload-
driven: matching the wrong pattern to the wrong workload is itself a waste
pattern (a real-time endpoint serving bursty traffic, a serverless endpoint
behind a strict latency SLA).

| Pattern | Best fit | Optimisation focus | When to avoid |
|---|---|---|---|
| **Real-time endpoint** | User-facing API, strict latency, steady traffic | Rightsizing, autoscaling, GPU vs CPU choice | Intermittent or bursty traffic; long-running batch |
| **Serverless inference** | Intermittent or low-volume traffic, no dedicated capacity needed | Memory configuration, cold-start tolerance, cost per request | Strict p99 SLA; high sustained throughput |
| **Asynchronous inference** | Bursty traffic, large payloads, tolerable response delay | Queue depth, scale-down settings, scale-to-zero | Synchronous request-response APIs |
| **Batch transform** | Offline scoring, scheduled jobs, large datasets | Spot, partitioning, instance type for throughput | Interactive inference; user-facing immediate response |

The default in most teams is real-time. A common silent waste is a
real-time endpoint serving traffic that would be a clean fit for
serverless or asynchronous - keeping the endpoint always-on for what is
a few requests per hour or per day.

### Endpoint consolidation - MME and Inference Components

When several lightly-used real-time endpoints exist in the same account
and region (each on its own dedicated instance), consolidation onto a
shared endpoint is one of the largest savings opportunities in SageMaker.
Two consolidation mechanisms:

- **Multi-Model Endpoints (MME)** - one container, multiple models loaded
  dynamically from S3 on demand. Best for tens to thousands of small,
  homogeneous models that share a runtime (all sklearn, all XGBoost, all
  TensorFlow Serving). Cold-start on cache-miss adds 100 ms - 2 s of
  latency.
- **Inference Components (IC)** - newer mechanism (introduced 2023). Each
  Inference Component is a model + container deployed onto a shared
  instance pool with per-component autoscaling. Best for 5-50 models with
  heterogeneous frameworks or different scaling characteristics. IC is
  generally the right default for new builds unless MME's homogeneous-
  runtime model is a genuine fit.

Decision: same container + same framework + many small models → MME;
heterogeneous frameworks or per-model scaling needs → Inference Components.

Detection and remediation playbook:
[aws-sagemaker-mme-consolidation](../playbooks/aws-sagemaker-mme-consolidation.md)

### Notebook hygiene

SageMaker notebook instances are valuable while someone is actively
working in them and a pure cost drag when they are not. The practical
controls:

- **Lifecycle Configurations (LCC)** with the standard
  `auto-stop-idle` script (AWS publishes the reference in the
  `amazon-sagemaker-notebook-instance-lifecycle-config-samples` repo).
  Run every 5 minutes, stop the instance after N hours of kernel
  inactivity. A 2-hour idle threshold is the practical default; 4 hours
  for teams running long evaluations.
- **EventBridge scheduled stop/start** for predictable office-hours
  patterns (start 09:00 weekday, stop 19:00 weekday, never weekends).
  Cheaper and more predictable than LCC for teams that never use
  notebooks off-hours.
- **Migrate new work to SageMaker Studio**. Studio bills the Studio app
  per-second, supports native idle shutdown via the Studio admin console,
  and avoids the per-notebook EBS footprint. Existing notebook instances
  do not need in-place migration.

Detection and remediation playbook:
[aws-sagemaker-notebook-always-on](../playbooks/aws-sagemaker-notebook-always-on.md)

---

## Database cost optimisation

Database services often represent 20-40% of cloud spend, yet many organisations treat them as black boxes from a cost perspective. This section covers the AWS surface. For the equivalent treatments elsewhere, see "Database optimisation patterns" in `finops-azure-data.md` and "Databases Optimization Patterns" in `finops-gcp-patterns.md`.

### Common database cost drivers

**1. Overprovisioning for peak load**
- Databases sized for Black Friday traffic that run at 10% utilisation for 11 months
- Solution: auto-scaling where the engine supports it, or scheduled scaling for predictable patterns
- Aurora Serverless v2 for variable load; RDS Proxy where the pressure is connection churn rather than compute
  - Since 27 October 2026 Serverless v2 on Aurora PostgreSQL scales to 384 ACUs (about
    768 GiB) instead of 256, still down to zero, on Platform Version 4 with engine
    14.23, 15.18, 16.14, 17.10 or 18.4; older clusters take the pending maintenance
    action first. Bursty workloads above the old ceiling no longer need a provisioned
    instance ([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/10/aurora-serverless-supports-384-acu/),
    read 9 November 2026)

**2. High availability in non-production**
- Multi-AZ deployments double infrastructure costs
- Dev/test rarely needs synchronous replication
- Solution: single-AZ for non-prod, with automated backups sized to the recovery requirement

**3. Storage inefficiencies**
- Provisioned IOPS (io1/io2) where gp3 suffices
- Retained backups and snapshots beyond business requirements
- Uncompressed or poorly indexed tables driving storage growth
- Additional RDS volumes over-provisioned by hand to avoid a resize: since 29 October
  2026 RDS for Oracle and SQL Server storage autoscaling also covers up to three
  additional volumes (256 TiB in total), with a maximum per volume and no charge beyond
  the storage provisioned, on new and existing instances
  ([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/10/amazon-rds-oracle-sqlserver-autoscaling-additional-storage-volumes),
  read 9 November 2026)
- SQL Server `tempdb` paid for as provisioned EBS IOPS and carried in every snapshot:
  on the M8id and R8id classes (RDS for SQL Server, since 12 November 2026, 13 Regions
  at launch) RDS places tempdb data and log files on the local NVMe instance store
  automatically, and snapshots leave them out, so they use less backup storage. Data
  and log files stay on EBS. Re-size the EBS IOPS after the move; the licence still
  weighs more than the instance on this engine ("Commitment and licensing" below)
  ([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/11/rds-sqlserver-supports-m8id-r8id-instances),
  read 14 November 2026)
- Neptune storage that never shrinks after deletes: fragmented indexes keep
  `VolumeBytesUsed` high and raise I/O; the online index rebuild (engine 1.5.0.0,
  provisioned writer instances) reclaims it with reads and writes continuing
  ([AWS What's New, 27 October 2026](https://aws.amazon.com/about-aws/whats-new/2026/10/neptune-online-index-rebuild/))
- One provisioned Neptune Analytics graph per agent, user or task: a provisioned graph
  starts at 16 m-NCU and bills by the hour whether it is queried or not, so each extra
  graph adds that floor. Neptune Graph Sessions (GA 27 November 2026) is the mode for
  many small, intermittent graphs: a graph starts at 4 or 8 s-NCU (1 GB of memory and
  0.25 vCPU each) with headroom up to twice that size, compute bills per second on the
  memory the graph uses, and it scales to zero after 15 minutes idle and resumes in
  seconds with its data kept. A stopped graph bills storage only. An s-NCU and an
  m-NCU are different units with different rates, so compare the two modes per hour of
  expected use on the pricing page, not unit for unit. A graph queried around the
  clock gains nothing from scale to zero, and one that outgrows 16 GB of memory needs
  a provisioned graph. The Neptune pricing page leaves Savings Plan eligibility to the
  Database Savings Plans page: check there before counting s-NCU usage as covered
  ([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-neptune-graph-sessions-generally-available),
  [Neptune pricing](https://aws.amazon.com/neptune/pricing/), read 28 November 2026)
- Cache memory paid for cold data: ElastiCache data tiering keeps least-recently-used
  items on the node's SSD and reads them back on demand (Valkey 7.2 and later, r7gd and
  r8gd Graviton nodes, extended to Europe (Spain) and Asia Pacific (Hyderabad) in
  September 2026), suited to workloads that touch up to about a fifth of their dataset
  ([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/09/elasticache-data-tiering-spain/))
- Observability data kept in hot search storage: time series collections on the next
  generation of OpenSearch Serverless add a warm tier with a configurable hot-to-warm
  age, up to 100 TB hot per collection; the warm rate is on the pricing page, not in the
  announcement ([AWS What's New, 28 October 2026](https://aws.amazon.com/about-aws/whats-new/2026/10/time-series-collection-next-generation-opensearch-serverless/)).
  Since 11 November 2026 intelligent ingestion loads logs from S3 into such a collection
  as a one-time job or a continuous stream, with no ingestion pipeline to run and
  billing only while it processes (seven Regions at launch). Tiering is time-based, so
  a document without a valid timestamp is rejected: load a sample of real data before
  retiring the pipeline it replaces
  ([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-opensearch-serverless-nextgen-time-series-intelligent-ingestion),
  read 14 November 2026)
- Solution: regular storage audits, lifecycle policies, compression strategies

**4. Backup retention overkill**
- 35-day retention when 7 days meets actual RTO/RPO
- Manual snapshots never deleted after migrations
- Solution: align retention to documented recovery requirements, automate cleanup

### Database-specific optimisation strategies

**For transactional workloads (OLTP):**
- Right-size on connection count and active sessions, not just CPU and memory
- Implement connection pooling to reduce instance size requirements
- Reach for RDS Proxy before sizing up an instance to absorb connection churn

**For analytical workloads (OLAP):**
- Evaluate Redshift for columnar storage rather than scaling an OLTP engine into a reporting role
- Implement result caching to reduce repeated query costs
- Schedule large queries off-peak

**For mixed workloads:**
- Separate OLTP and OLAP with read replicas or a warehouse offload
- Use change data capture (CDC) for real-time sync instead of expensive ETL

### Commitment and licensing

Commitment mechanics for databases - which instrument covers RDS, how Reserved Instances interact with the Database Savings Plan, the size-flexibility rules - live in the "Database commitment discount decision tree" of `finops-aws-patterns-databases.md`, which is where `finops-aws-commitments.md` routes the question. Two points belong with the workload rather than with the instrument:

- **Commercial engines (Oracle, SQL Server)**: licence cost routinely exceeds infrastructure cost, so edition choice and BYOL move the bill more than instance sizing does. `finops-itam.md` covers the BYOL governance side.
- **DynamoDB**: On-Demand versus Provisioned capacity swings cost by roughly an order of magnitude in either direction depending on traffic shape. Decide it from the measured traffic profile rather than from a default.

### Quick wins checklist

- [ ] Identify databases with <20% average CPU utilisation for downsizing (playbook: `aws-oversized-rds`)
- [ ] Review Multi-AZ configurations in non-production environments
- [ ] Audit backup retention policies against actual recovery requirements
- [ ] Check for orphaned snapshots from deleted databases (playbook: `aws-snapshot-sprawl`)
- [ ] Evaluate storage tier options (gp3 versus provisioned IOPS)
- [ ] Implement connection pooling for high-connection workloads
- [ ] Schedule non-production databases to stop outside business hours
- [ ] Review commercial database licences for BYOL opportunities

---

## CloudFront flat-rate pricing plans

AWS introduced per-distribution flat-rate plans for CloudFront in late 2025. They
bundle CDN, WAF, Route 53, CloudWatch Logs ingest, ACM, CloudFront Functions and
S3 storage credits into a single monthly price, removing the bill variance that
made CloudFront costs hard to forecast.

> *The durable content in this section is the shape of the trade-off - what each tier locks
> behind it, where the request ceiling bites before the bandwidth one, what the plan does
> not include - not the specific dollar amounts. Verify against the CloudFront pricing page
> before quoting.*

### Tier summary

Plan prices and allowances as listed on the CloudFront pricing page, read 9 November 2026:

| Plan | Monthly cost | Data transfer out | Requests | S3 credit | WAF rules | Cache behaviours |
|---|---|---|---|---|---|---|
| Free | $0 | 100 GB | 1M | 5 GB | 5 | 5 |
| Pro | $15 | 50 TB | 10M | 50 GB | 25 | 10 |
| Business | $200 | 50 TB | 125M | 1 TB | 50 | 50 |
| Premium | $1,000 | 50 TB | 500M | 5 TB | 75 | 100 |

Pay-as-you-go pricing for 50 TB of data transfer out from North America runs
roughly $4,250 at the $0.085/GB first tier (pay-as-you-go page, read 9 November 2026; the
1 TB free tier and the $0.080 tier above 10 TB pull the exact figure nearer $4,000). The
Pro plan delivers the same 50 TB for $15. For
bandwidth-heavy workloads the effective discount is at the 99% mark, so this is
not a repriced meter dressed as simplified pricing. Our reading: the plan targets
mid-market customers who would otherwise move to Cloudflare; AWS has not said so.

### Request-bound vs bandwidth-bound

The break-even average response size (bandwidth cap / request cap) is the number
that decides which tier fits:

| Plan | Break-even avg response size |
|---|---|
| Free | 100 KB |
| Pro | 5 MB |
| Business | 400 KB |
| Premium | 100 KB |

If your average response is smaller than the break-even, you hit the request
ceiling first - you are request-bound. Pro is designed for software binaries,
video chunks, large assets. For API responses or web pages averaging under
400 KB you will exhaust the 10M request budget long before the 50 TB bandwidth,
and Business becomes the real entry point.

**Model the p95 month, not the average.** Flat-rate tiers care about worst-case
volume - a traffic spike during a launch can push you past the cap exactly when
performance matters.

### What is included

- CloudFront CDN distribution
- AWS WAF with bot management (**mandatory** - WebACL must be associated, you
  cannot opt out)
- DDoS protection (blocked attack traffic does not count against allowances)
- Route 53 DNS, with caveats (see below)
- CloudWatch Logs ingestion (storage and queries still billed separately)
- ACM TLS certificates
- CloudFront Functions (serverless edge compute)
- S3 storage credit at the bundled tier

The WAF inclusion is load-bearing for the value math. 25 WAF rules at $1/rule/month
(us-east-1 list rate, read 9 November 2026) is $25/month of standalone WAF value, which by
itself exceeds the $15 Pro price.
If you were going to adopt WAF anyway, Pro pays for itself on that line alone.
That comparison holds through 31 January 2027: from 1 February 2027 WAF drops the
per-rule charge and bills per protected resource and per request ("AWS WAF from
1 February 2027" in `finops-aws-patterns-other.md`), so redo it with those two meters.

### Route 53 gotchas

- Hosted zone must live in the same AWS account as the CloudFront distribution.
  Cross-account Route 53 setups disqualify you from flat-rate entirely.
- ALIAS records pointing at CloudFront or other supported AWS services do not
  count against the DNS query allowance. CNAME records do count.
- If you exceed the DNS query limit AWS may automatically transition the hosted
  zone back to pay-as-you-go without prompting.
- DNSSEC KMS charges and health checks are billed separately.

### What is not included (the real filter)

Lambda@Edge is not supported. There is no migration path, no compatibility
shim, and CloudFront Functions is not a replacement for most Lambda@Edge
workloads (2 MB memory, 10 KB code, JavaScript only, no network access, no AWS
SDK). If your architecture relies on Lambda@Edge - even accidentally after
years of incremental drift - flat-rate is off the table until you can remove or
replace that dependency.

Other exclusions that will disqualify real distributions:

- Real-time logs (Kinesis streaming), Parquet log format
- Continuous deployment, staging distributions, multi-tenant distributions
- Anycast IP list configuration, dedicated IP/SSL, field-level encryption
- Shield Advanced combined subscriptions, Firewall Manager
- WAF targeted bots, CAPTCHA (challenge only), Partner Managed Rules, Account
  Takeover Protection, WAF Rule Groups (must be individual rules)
- Shared CloudFront Functions or WAF WebACLs across distributions - each plan
  requires dedicated, non-shared resources
- Legacy cache settings and origin access identity (OAI) - must migrate to
  cache policies and origin access control (OAC)

### The tier-locked features that drive up-tier selection

| Feature | Minimum tier |
|---|---|
| Geographic restrictions, rate limiting | Free |
| Common bot detection, Origin Shield, custom response headers, private VPC origins | Business |
| Automatic origin failover (origin groups) | Premium |
| Mutual TLS (mTLS) | Premium |

Origin failover is the biggest one. If high availability to multiple origins
matters to you (the December 2021 us-east-1 event is the usual reference), you
are looking at Premium at $1,000/month or staying on pay-as-you-go.

### Multi-tenant SaaS constraint

One apex domain per plan. If every customer runs on a subdomain of your platform
(`customer1.yourplatform.com`) you are fine, all subdomains share the same plan.
If customers bring their own apex domains (`customer1.com`, `customer2.com`),
you need one plan per customer, capped at 100 plans per AWS account. For custom-
domain SaaS at any meaningful scale, flat-rate does not fit - stay on
pay-as-you-go.

### Overages mean throttling, not a bill

AWS does not charge overage fees. When you exceed allowances they **degrade
performance** - fewer or more distant edge locations serve your traffic. There
is no operational signal distinguishing "hit the cap" from "CloudFront is just
slow". Notifications at 50%, 80% and 100% are explicitly "may be delayed". The
failure mode is a P1 investigation that ends with "we forgot about a pricing
tier limit", which is much harder to explain than an invoice.

**Build your own alerting.** CloudWatch metrics for `Requests` and
`BytesDownloaded` with alarms at 50%, 80% and 90% of the plan limits. Do not
rely on AWS's email cadence.

### Ecosystem lock-in is part of the price

AWS can offer 50 TB for $15 because origin traffic from S3 or EC2 to CloudFront
is free. Moving that same workload to Cloudflare triggers standard AWS data
transfer out charges at $0.09/GB for the first 10 TB and $0.085/GB for the next 40
(us-east-1 list, read 9 November 2026) - 50 TB/month becomes about $4,400 in egress
alone, every month. The real price of CloudFront Pro is $15 plus the AWS
dependency you have already accepted.

For greenfield workloads with no AWS origins, Cloudflare's unlimited-bandwidth
Pro plan at $25/month billed monthly ($20 on annual billing, list read 9 November 2026)
is the correct comparison. For existing AWS shops, add the
egress charge on the AWS origin to the Cloudflare side before comparing.

### Operational gotchas

- **Historical usage affects eligibility.** AWS checks recent distribution
  traffic when you subscribe. You cannot subscribe to Pro when your usage
  clearly puts you in Business territory.
- **Disabled distributions still incur plan charges.** Disable without
  cancelling the plan and you keep paying the monthly fee for nothing.
- **Plans must be cancelled before deletion.** You cannot delete a distribution
  while a plan is attached.
- **Upgrades are immediate and prorated. Downgrades take effect next billing
  cycle.**
- **You can mix pricing models.** Keep experimental or low-traffic distributions
  on pay-as-you-go (effectively free at low volume) and move only the
  high-volume production distributions to flat-rate.
- **Unsupported features block subscription.** The console refuses to attach a
  plan while the distribution still has Lambda@Edge, real-time logs or any
  other unsupported feature active.
- **Programmatic management is now available.** Since 3 September 2026, flat-rate
  plan subscription, upgrade, downgrade and cancellation can be managed
  programmatically via the CLI, SDKs, CloudFormation, CDK or the new
  PricingPlanManager API - no longer console-only. Paid plans support an optional
  two-phase activation flow (create the plan, then approve it to start billing;
  free plans activate immediately) so that provisioning a plan does not
  silently commit you to a monthly charge; the approval step is a governance
  safeguard that matters for IaC pipelines and agent-driven provisioning
  workflows, where an unreviewed template change could otherwise attach a paid
  plan. Source: https://aws.amazon.com/about-aws/whats-new/2026/09/cloudfront-flat-rate-pricing-plans-api/
- **Maximum 100 plans per AWS account, 3 Free plans maximum. AWS Free Tier
  accounts are not eligible.**

### Decision flow

1. Audit existing distributions. Most accounts have zombie distributions -
   identify which ones serve traffic.
2. Check blockers per distribution: Lambda@Edge, shared Functions or WebACLs,
   real-time logs, Shield Advanced, cross-account Route 53. Any of these keep
   you on pay-as-you-go for that distribution.
3. Calculate average response size. Under 400 KB you are request-bound - Pro
   will not fit a high-traffic distribution.
4. Model p95 volume, not average. Pick the tier that fits your worst month.
5. Count cache behaviours. Over 10 means Pro is off the table regardless.
6. Build CloudWatch alarms at 50/80/90% of plan limits before subscribing.
7. Migrate one non-critical distribution first, watch usage counters across a
   full billing cycle, then expand.

The downside risk is low - downgrades and cancellations are supported. The upside
is a flat monthly price with no annual commitment, which is rare in AWS pricing,
for mid-market workloads that fit a tier.

---

## S3 Files - filesystem access over S3

S3 Files (launched 2026) lets you mount an S3 bucket as an NFS 4.1/4.2
filesystem on EC2, Lambda, EKS or ECS. The filesystem maintains a view of your
objects and translates POSIX operations into S3 requests. Writes are synced back
to the underlying bucket. S3 itself is still not a filesystem - S3 Files is a
real filesystem layer in front of it, built on EFS infrastructure, with the
original S3 bucket as durable backing store.

### What it replaces

- FUSE-based workarounds: s3fs-fuse, goofys, Mountpoint for Amazon S3 for
  workloads that need genuine POSIX semantics
- Cases where teams ran EFS or FSx purely to give legacy applications something
  to mount, while the data of record lived in S3
- Ad-hoc proxy layers between S3 and ML training pipelines or agentic workloads
  that need shared file storage

### Pricing mechanics

Two cost dimensions on top of the underlying S3 bucket (us-east-1 list rates read on the
Price List API, 9 November 2026 - verify against the AWS pricing page before using them in
a model):

| Dimension | Rate |
|---|---|
| Filesystem storage (hot tier) | $0.30/GB-month |
| Reads | $0.03/GB |
| Writes | $0.06/GB |

Rates are identical to EFS Performance-optimised Standard. The underlying
infrastructure is the same.

**The design that makes it cheap:** you mount a petabyte bucket and pay S3 Files
rates only on the small slice you touch. Everything else stays at
standard S3 pricing ($0.023/GB-month Standard at the us-east-1 November 2026 list rate, or
less on Intelligent-Tiering or Infrequent Access). The hot tier is an opt-in cache, not a
whole-bucket storage class.

### The 128 KB threshold

Files below the threshold (default 128 KB, configurable) get pulled into the
hot tier on first access - small-file latency is where filesystems beat
object stores, so S3 Files caches them.

**Reads of 128 KB or larger stream directly from S3 even when the file is
already on the hot tier.** No S3 Files access charge. This is the key mechanic
that makes the economics work for mixed workloads - your Parquet files and
video chunks go through the free path.

### Metering minimums (the gotcha)

Every data access operation has minimums that round up:

| Operation | Metered as |
|---|---|
| Read of any size | 32 KB minimum |
| Write of any size | 32 KB minimum |
| Metadata op (list, stat, create, delete) | 4 KB read |
| Commit (fsync or close-after-write) | 4 KB write |
| Everything above minimums | Rounds up to next 1 KB |

If your workload is millions of tiny metadata-heavy operations - ML training
checkpointing and some agentic workflows fit this profile exactly - the
minimums dominate the bill. `ls` on a directory with 10,000 files is 10,000
metadata reads at 4 KB each; if that triggers prefetch it is another 10,000
writes at 32 KB minimum each. Model these patterns before you mount anything
production.

**First-read cost for small files:** the $0.06/GB write rate (the import write), not the
$0.03/GB read rate (both us-east-1, November 2026). The read is included in the import
operation. Subsequent reads of the same cached file bill at the read rate. AWS's pricing
examples were misleading on this initially - cost the workload on your real access
patterns.

**Rename cost:** a file rename is an S3 PUT plus a filesystem read (32 KB
minimum). Renaming a directory meters every object with that prefix - moving
50,000 files is 50,000 individual metered operations.

### Expiration and eviction

Untouched data on the hot tier is evicted after a configurable window (1 to
365 days, default 30). This bounds your hot-tier storage cost automatically -
you are charged for actively-used files, not for every file that has ever been
touched.

### Base storage tier constraints

S3 Files works with Standard, Intelligent-Tiering and Infrequent Access as the
underlying bucket tier. It does **not** work with Glacier Flexible Retrieval,
Glacier Deep Archive or the Intelligent-Tiering archive tiers - those require a
standard S3 restore first.

This means you can put the authoritative data on Intelligent-Tiering at roughly
$0.0125/GB-month in the infrequent tier (us-east-1, November 2026) and still mount it as a
filesystem,
paying hot-tier rates only on the active working set. S3 Intelligent-Tiering
transitions between classes are free, which matters because EFS equivalents
charge per-GB tiering fees.

### S3 Files vs EFS comparison

For an illustrative 10 TB workload with 90% cold data, 500 GB hot working set,
500 GB/month reads (90% large files / 10% small files), 100 GB/month writes, at us-east-1
list rates read 9 November 2026:

| | EFS Legacy + IA | EFS Performance-optimised + Archive | S3 Intelligent-Tiering + S3 Files |
|---|---|---|---|
| Cold storage (9 TB) | ~$225 ($0.025/GB IA) | ~$72 ($0.008/GB Archive) | ~$115 ($0.0125/GB IT infrequent) |
| Hot working set (500 GB) | $150 ($0.30/GB Std) | $150 ($0.30/GB Std) | $12 (S3 IT) + Files surcharge on sub-128 KB portion only |
| Read 500 GB large | Included in throughput | ~$15 ($0.03/GB) | $0 (direct from S3) |
| Read 50 GB small | ~$0.50 IA reads | ~$4 ($0.03 + tier surcharge) | ~$3 ($0.06/GB first read) |
| Write 100 GB | Included | $6 ($0.06/GB) | $6 ($0.06/GB via Files) |
| Tiering transitions | $0.01/GB in and out | $0.01-$0.03/GB per transition | Free (S3 IT) |

EFS wins when the workload is metadata-heavy and small-file-dominated (no 32 KB
minimums on EFS). S3 Files wins on cold storage, large-file reads (free),
tiering flexibility, and any workload where the authoritative data already
lives in S3.

### When S3 Files fits

- ML training pipelines that chew through millions of small checkpoint files
  scattered across S3 - the case that Mountpoint-based workarounds served badly
- Agentic AI workloads that need shared storage accessible by a mount command
  without the team becoming S3 API experts
- Legacy applications assuming POSIX semantics where the data of record needs
  to stay in S3 for durability, audit or downstream processing
- Any case where data gravity sits in S3 but one access path needs filesystem
  semantics

### When to stay on S3 API or EFS

- Current workloads happy with native S3 APIs - S3 Files does not replace them,
  it adds an access pattern
- Metadata-heavy workloads (directory listings, frequent stats, mass renames)
  where 4 KB per metadata op dominates the bill
- Ultra-latency-sensitive small-file reads where the first-read import (billed at the
  write rate) is a recurring hit
- Use cases that need filesystem features EFS supports but S3 Files does not

### Decision checklist

- [ ] Is the data already in S3 and does it need to stay there?
- [ ] What is the read/write mix between files above and below 128 KB?
- [ ] How metadata-heavy is the workload (listings, stats, renames)?
- [ ] Can the base tier run on Intelligent-Tiering or IA for the cold bulk?
- [ ] Are the 32 KB/4 KB minimums going to dominate or not?

The rate card matches EFS Performance-optimised. The savings come from the
design - free large-file reads straight from S3, pay-only-for-hot-slice
storage, and free Intelligent-Tiering transitions underneath. For workloads
with meaningful cold storage and large-file reads, this is a structurally
cheaper filesystem than EFS.

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
