---
name: finops-kubernetes
fcp_domain: "Understand Usage & Cost"
fcp_capability: "Allocation"
fcp_capabilities_secondary: ["Usage Optimization", "Architecting & Workload Placement"]
fcp_phases: ["Inform", "Optimize"]
fcp_personas_primary: ["FinOps Practitioner", "Engineering"]
fcp_personas_collaborating: ["Platform Engineering", "SRE", "Finance"]
fcp_maturity_entry: "Walk"
business_coverage: ["aws:bill:partial", "azure:bill:partial", "gcp:bill:partial", "aws:waste:partial", "azure:waste:partial", "gcp:waste:partial"]
questions:
  - q: "How do we split the cost of a shared Kubernetes cluster between teams?"
    persona: "Engineering and platform"
    section: "Cloud-native K8s cost allocation"
  - q: "OpenCost, Kubecost or the cloud provider's own cost allocation: which one do we pick?"
    section: "Tooling"
  - q: "Our pods request far more CPU and memory than they use. How do we rightsize safely?"
    section: "Container rightsizing"
  - q: "Karpenter or Cluster Autoscaler: which one saves more, and how do we tune it?"
    section: "Karpenter vs Cluster Autoscaler"
  - q: "How much of our cluster bill is idle nodes, and how do we measure it?"
    section: "Idle node cost"
  - q: "We run EKS on Fargate. Why is each pod billed for more CPU and memory than it requests?"
    section: "EKS on Fargate - each pod is billed at a rounded-up size"
  - "Comment répartir le coût d'un cluster Kubernetes partagé entre les équipes ?"
---

# FinOps on Kubernetes

> Kubernetes is the hardest common case for cloud-cost allocation: the bill shows
> node-hours, teams ship pods across shared namespaces. Allocation is the
> prerequisite for chargeback, rightsizing keeps the allocation honest, and
> autoscaling turns both into a smaller bill.
>
> This file is the cross-cluster discipline (EKS, GKE, AKS). Provider-specific
> node mechanics live in the per-cloud files: AKS in
> `finops-azure.md` (Node Auto Provisioning, Azure Linux 2 retirement, MIG /
> MPS / DRA for GPU partitioning), EKS in `finops-aws.md` (node mechanics and
> the Auto Mode vs Karpenter comparison) and `finops-aws-commitments.md`
> (commitment options for node groups), GKE in `finops-gcp.md` (Spot VMs,
> Autopilot vs Standard).

---

## Why K8s allocation is hard

The cloud provider invoices for node-hours. The team consumes pods. Bridging
the two requires mapping per-pod resource consumption back to the node-hour
cost the bill records. Three structural complications make this hard:

1. **Pods do not appear in the bill.** The billing data has no `pod_name` or
   `namespace` column. Allocation must be built from cluster-side telemetry
   (Prometheus, Kubecost, OpenCost) and joined against the node bill.
2. **Idle node capacity is real.** The cluster runs at some utilisation
   (40-70% is a working estimate; verify in the cluster); the gap between
   requested capacity and used capacity
   is paid for but not consumed by any pod. This idle cost has to land
   somewhere - either as overhead on each pod's allocation, or as a
   separate "platform overhead" line item.
3. **Shared cluster resources have no obvious owner.** Ingress controllers,
   service meshes, observability daemonsets, the control plane itself - all
   serve every team. Their cost has to be allocated by a chosen methodology,
   not by a tag on the resource.

K8s cost allocation is a discipline that has to be built. The providers'
native allocation features (next section) get you to namespace level;
everything past that is yours to build.

---

## Tooling

Three tooling categories serve K8s cost allocation. They are not mutually
exclusive; many organisations use a layered combination.

### OpenCost (CNCF)

The CNCF reference implementation. Open-source, self-hosted, vendor-neutral.
Provides per-namespace, per-pod, per-controller allocation by joining
Prometheus metrics with cloud billing data. The `OpenCost` model is also
the FOCUS-aligned reference for K8s cost allocation - emits cost rows in
FOCUS-conformant shape that are joinable to the rest of the FOCUS dataset.

**When to pick OpenCost:**
- Multi-cloud K8s estate where you want consistent allocation methodology
  across EKS, GKE, AKS, and on-premises K8s
- Mature data engineering team that can self-host and integrate with the
  existing FOCUS warehouse
- Strong preference for vendor-neutral, open-source primitives

**Trade-off:** OpenCost is a primitive. The dashboards and chargeback
workflows on top are your job.

### Kubecost

Commercial layer on top of OpenCost. Adds dashboards, chargeback workflows,
budget alerts, anomaly detection, multi-cluster aggregation, savings
recommendations, and SaaS-hosted options. Free tier covers single-cluster
basics; paid tiers add multi-cluster and enterprise features.

**When to pick Kubecost:**
- Single-cluster or small multi-cluster setup that wants out-of-the-box
  dashboards rather than build-your-own
- Engineering teams that want self-service per-namespace cost views
  without a data-engineering investment
- Evaluating whether K8s allocation is worth investing in - the free tier
  is the cheapest way to find out

**Trade-off:** vendor lock-in to a vendor's data model and SaaS roadmap.
Migration to OpenCost-only later requires re-platforming the dashboards.

### Cloud-native K8s cost allocation

GKE, EKS, and AKS all expose some level of native cost allocation:

- **GKE Cost Allocation** - native per-namespace, per-label cost in Cloud
  Billing. Lowest-friction option for GKE-only estates.
- **EKS Split Cost Allocation** - native per-pod allocation in CUR 2.0 and
  the legacy CUR, opted into from Cost Management preferences. It splits the
  amortised instance cost by each pod's share of CPU and memory and adds
  `aws:eks:*` cost allocation tags (cluster, namespace, node, workload).
  Since September 2025 it also allocates NVIDIA and AMD GPU, Trainium and
  Inferentia capacity on EKS. It is not part of the FOCUS 1.2 export, so a
  FOCUS-based pipeline joins it back from the CUR (see `finops-focus.md`).
  Sources: https://docs.aws.amazon.com/cur/latest/userguide/split-cost-allocation-data.html,
  https://aws.amazon.com/about-aws/whats-new/2025/09/split-cost-allocation-data-amazon-eks-nvidia-amd-gpu-trainium-inferentia-ec2
- **AKS Cost Analysis** - per-namespace and per-asset cost in Azure Cost
  Management, built on OpenCost. Check the prerequisites before relying on
  it: the cluster must run on the Standard or Premium tier, not Free; the
  add-on is enabled cluster by cluster; and Microsoft documents the
  Kubernetes cost views for Enterprise Agreement and Microsoft Customer
  Agreement subscriptions only ("Other agreement types aren't supported").
  For a subscription bought through a partner, confirm with the partner
  first; practitioners report the views missing under CSP. The agent's
  memory limit caps it at about 7,000 containers per cluster (Microsoft
  figure, subject to change). Less granular than GKE or EKS native;
  OpenCost or Kubecost typically add value on top.
  Sources: https://learn.microsoft.com/en-us/azure/aks/cost-analysis,
  https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/view-kubernetes-costs
  (read 7 December 2026)

**When to pick cloud-native:**
- Single-cloud K8s estate where the native option is mature (GKE Cost
  Allocation is the strongest)
- No appetite for self-hosting OpenCost or paying for Kubecost
- Allocation needs are at the namespace level, not the pod or workload level

**Trade-off:** allocation methodology is the cloud's, not yours. Cross-cloud
consistency is not available natively. Joining to the rest of the FOCUS dataset
is provider-specific.

### Recommended starting choice

For most organisations: start with the native cost allocation in the cloud
the cluster runs in (GKE Cost Allocation, EKS Split Cost Allocation, AKS
Cost Analysis). If allocation needs grow past the native limits, add
OpenCost (vendor-neutral) or Kubecost (commercial). Avoid running both
OpenCost / Kubecost AND extensive native allocation simultaneously - it
duplicates the work and confuses the source of truth.

---

## FOCUS-emitting allocation

K8s allocation is most useful when the per-workload cost rows can be joined
to the rest of the cost dataset (non-K8s services, managed services,
networking). FOCUS-conformant emission makes this clean.

### How it works

OpenCost (and Kubecost via the underlying OpenCost engine) can emit cost
rows in FOCUS shape. The mapping pattern:

| FOCUS column | K8s source |
|---|---|
| `BilledCost` | Cloud node-hour cost amortised across pods that ran on the node |
| `EffectiveCost` | Same as BilledCost for K8s; cluster-side allocation does not amortise prepaid commitments separately |
| `ServiceName` | Provider's managed-K8s service (`Amazon EKS`, `Azure Kubernetes Service`, `Google Kubernetes Engine`) |
| `ServiceCategory` | `Compute` |
| `SubAccountId` | Cluster's project / subscription / account |
| `ResourceId` | Cluster + workload identifier (e.g. `cluster-name/namespace/workload`) |
| `ResourceType` | `Pod` / `Deployment` / `StatefulSet` |
| `Tags` (FOCUS JSON) | K8s labels mapped to FOCUS Tags namespace |

### K8s labels to FOCUS Tags mapping

Map K8s labels into the FOCUS `Tags` JSON column with a clear namespace
prefix to distinguish them from cloud-native tags:

```yaml
# OpenCost / Kubecost label mapping example
tags:
  k8s_namespace: "{namespace}"
  k8s_workload: "{deployment_or_statefulset_name}"
  k8s_team: "{label.team}"
  k8s_environment: "{label.env}"
  k8s_cost_center: "{label.cost-center}"
```

The downstream FOCUS warehouse then joins K8s pod costs to non-K8s costs by
the same `team` / `cost-center` dimensions. This is what makes per-team
allocation work across "the team's database in RDS" + "the team's pods in
EKS" + "the team's S3 buckets" in a single view.

### Label hygiene is the prerequisite

K8s allocation is only as good as the labels on the workloads. Recommended
mandatory labels (mirrors the cloud-tag policy in `finops-tagging.md`):

- `team` - owning team
- `env` - prod / staging / dev / sandbox
- `cost-center` - finance allocation key
- `app` - workload identifier
- `tier` - critical / standard / batch / experimental (drives PDB and Spot
  decisions)

Enforce label policy via OPA / Gatekeeper or Kyverno. Workloads without
mandatory labels do not deploy. The same enforcement discipline that applies
to cloud-resource tags applies here.

---

## Container rightsizing

Rightsizing pods is the largest single FinOps lever inside the cluster.
Reducing CPU and memory requests to match observed usage reclaims a material
share of cluster spend (30-50% is indicative, not a benchmark) without
degrading service-level objectives, IF done carefully.

One dated benchmark for scale: Cast AI's 2026 State of Kubernetes Resource
Optimization report (March 2026) shows typical clusters running at 8% CPU and
20% memory utilisation, down from 10% and 23% in 2025
(<https://cast.ai/blog/2026-state-of-kubernetes-resource-optimization-cpu-at-8-memory-at-20-and-getting-worse/>).

### Methodology

1. **Collect 14+ days of CPU and memory usage** per container, per workload.
   Two weeks captures most week-over-week patterns.
2. **Compute the right percentile per resource:**
   - **Memory: p99 + 30% safety margin.** OOMKills are catastrophic; over-
     provisioning is cheaper than the pager
   - **CPU: p95 + 50% safety margin.** CPU throttling is bad but recoverable;
     OOM is not
3. **Compare to current requests.** Workloads where the request is more
   than 2x the percentile are candidates for downsize.
4. **Stage the rollout** per workload (canary like any deploy: dev →
   staging → prod canary → prod). Do not change cluster-wide in one pass;
   the blast radius of a bad rightsizing is the entire workload's pods
   restarting.
5. **Monitor for one week post-change** before declaring savings: track
   OOMKills, throttling events, latency SLO attainment. Roll back any
   workload that regresses.

### Tooling

- **VPA (Vertical Pod Autoscaler)** in `updateMode: "Off"` (recommendation-only)
  is the default tool for generating rightsizing suggestions. Do not enable
  auto-update mode in production - the auto-update behaviour can cause
  pod restarts at inopportune moments
- **Kubecost / OpenCost** rightsizing recommendations are based on the
  same VPA logic with extra context (cost impact per recommendation)
- **VPA is not part of core Kubernetes.** Unlike the HPA, it is installed
  separately in the cluster (preconfigured on AKS Automatic, optional on AKS
  Standard); check it is there before planning on its recommendations. `Auto`
  mode is deprecated since VPA 1.4.0 and is an alias for `Recreate`. Sources:
  https://kubernetes.io/docs/concepts/workloads/autoscaling/vertical-pod-autoscale/
  and https://learn.microsoft.com/en-us/azure/aks/vertical-pod-autoscaler (read
  11 December 2026)
- **StormForge / CAST AI / PerfectScale** are commercial alternatives
  that include load-based recommendations and integration with HPA. Worth
  evaluating at scale (>100 workloads); overkill for smaller clusters

### Landmines

- **Memory requests below true usage** cause OOMKills and pager storms.
  Leave memory headroom: an OOMKill costs more than the memory it saves.
- **CPU limits below burstable demand** cause silent throttling that slows
  APIs without a clear failure signal. Many engineering teams set CPU
  requests but NOT CPU limits to avoid this; evaluate per workload (limits
  prevent runaway processes; they also prevent legitimate bursts).
- **VPA recommendations are statistical, not guarantees.** A workload that
  ran at 200m CPU for 14 days may need 2 cores during the next product
  launch. Treat VPA as a starting point, not the final answer.
- **Rightsizing without autoscaling is wasted work.** Reducing pod requests
  on a fixed node pool just creates more headroom on the same nodes; the
  bill does not change. Pair rightsizing with autoscaling tuning (next
  section).

### EKS on Fargate - each pod is billed at a rounded-up size

On EKS Fargate there is no node to bin-pack and no idle node cost: each pod
runs alone and is billed for the vCPU and memory Fargate provisions for it,
whatever it uses. Fargate derives that size from the pod's requests:

1. Take the larger of the biggest init container request and the sum of the
   long-running containers' requests.
2. Add 256 MB of memory for the Kubernetes components (`kubelet`,
   `kube-proxy`, `containerd`).
3. Round up to the next Fargate combination of vCPU and memory:

   | vCPU | Memory |
   |---|---|
   | 0.25 | 0.5, 1 or 2 GB |
   | 0.5 | 1 to 4 GB, in 1 GB steps |
   | 1 | 2 to 8 GB, in 1 GB steps |
   | 2 | 4 to 16 GB, in 1 GB steps |
   | 4 | 8 to 30 GB, in 1 GB steps |
   | 8 | 16 to 60 GB, in 4 GB steps |
   | 16 | 32 to 120 GB, in 8 GB steps |

A pod with no requests gets the smallest combination (0.25 vCPU, 0.5 GB).
The 256 MB can push a pod up a vCPU size: AWS's example is a request of 1 vCPU
and 8 GB. With the 256 MB it no longer fits the 8 GB ceiling of 1 vCPU, so it
is provisioned as 2 vCPU and 9 GB, twice the vCPU the team asked for.

What follows for rightsizing:

- **Read the billed size from the pod, not the node.** The
  `CapacityProvisioned` annotation (`kubectl describe pod`) is the size that
  sets the cost; the node size `kubectl get nodes` reports is unrelated and
  often larger.
- **Only a change of combination saves money.** A memory request lowered
  from 3.5 GB to 3.2 GB at 0.5 vCPU is still provisioned as 4 GB, and the bill
  does not move. Size requests so that memory plus 256 MB lands on a
  combination, not just above one: at 1 vCPU, request 256 MB less than 8 GB.
- **Billing runs from the start of the image pull until the pod terminates**,
  per second with a one-minute minimum, so large images and slow starts are
  paid time. The pods of a finished Job keep existing, and keep billing, until
  they are deleted: set `ttlSecondsAfterFinished` on Jobs.
- **Storage:** 20 GiB of ephemeral storage per pod is included; more is
  billed, and Fargate provisions more than the request (115 GiB for a
  100 GiB request).
- **Rate levers are narrower than on nodes.** A Compute Savings Plan covers
  Fargate; EKS on Fargate has no Spot and no Arm (Graviton) option, so an
  interruptible or Arm-ready workload is cheaper on EC2 nodes.
- **Every per-node agent becomes a per-pod cost.** Fargate does not run
  DaemonSets, so a monitoring or logging agent runs as a sidecar container in
  each pod, and its requests are added to the application's before rounding.
  A sidecar can therefore move a pod into the next vCPU tier: an application
  requesting 2 vCPU plus a 0.2 vCPU agent sidecar is provisioned at 4 vCPU
  (illustrative). Size sidecars into the combination, or keep agent-heavy
  workloads on EC2 nodes, where one DaemonSet pod serves the whole node.
- **No Compute Optimizer recommendation.** Compute Optimizer rightsizes
  Amazon ECS services on Fargate, not EKS pods on Fargate. Use the Vertical
  Pod Autoscaler in `Recreate` mode (`Auto` is a deprecated alias), which redeploys a pod at a new
  combination, and confirm the result in the `CapacityProvisioned` annotation.

Sources: [Fargate Pod configuration](https://docs.aws.amazon.com/eks/latest/userguide/fargate-pod-configuration.html),
[Fargate on EKS, considerations](https://docs.aws.amazon.com/eks/latest/userguide/fargate.html),
[Fargate pricing](https://aws.amazon.com/fargate/pricing/) (read 26 November 2026; the
first two re-read 2 December 2026 for DaemonSets and the Vertical Pod Autoscaler),
[Compute Optimizer supported resources](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html)
(read 2 December 2026)

---

## Node-level autoscaling

Container rightsizing reduces what pods request. Autoscaling reduces what
the cluster provisions. Both are needed.

### Karpenter vs Cluster Autoscaler

On the EKS clusters OptimNow has reviewed, Karpenter beats Cluster Autoscaler
on cost efficiency because Karpenter provisions the right shape node, not
just "a node from the configured node pool." The same pattern applies to
GKE (Karpenter is now available on GKE) and to AKS (Node Auto Provisioning
is the AKS-native equivalent; see `finops-azure.md`).

**The measurement that matters:** node efficiency, defined as
`SUM(requested CPU) / SUM(provisioned CPU)`. Same for memory. A cluster
running at 40% node efficiency is paying for 60% headroom; one running at
75% is well-tuned. Higher than 85% is risky - no headroom for bursts or
node failures.

### Karpenter consolidation tuning

Karpenter's `consolidationPolicy: WhenEmptyOrUnderutilized` (named
`WhenUnderutilized` before v1) is powerful but chatty.
Aggressive `consolidateAfter` settings cause pod churn that affects SLOs.

Karpenter triggers node replacement through three disruption mechanisms:

- **Consolidation** - replaces or removes underutilised nodes to pack pods
  onto fewer or cheaper nodes (`consolidationPolicy: WhenEmptyOrUnderutilized`).
- **Drift** - detects when a node's actual configuration no longer matches
  its NodePool / NodeClass spec (e.g. an AMI, instance-type list, or label
  change) and replaces the drifted node to bring it into alignment. Drift
  is how spec edits roll out to existing nodes rather than only new ones.
- **Expiration** - forces node replacement after `expireAfter` for patching
  cadence.

Recommended starting points:

- `consolidateAfter: 30s` for dev / staging clusters
- `consolidateAfter: 5m` to `10m` for prod clusters; the longer end gives
  pods time to land on the right node before Karpenter judges the old one
  empty, and 10 minutes is the production value one large EKS estate
  reported (see the worked NodePool below)
- `disruption.budgets` configured to limit simultaneous node drains across
  all disruption mechanisms (consolidation, drift, and expiration), with a
  zero-disruption schedule over business hours where SLOs are tight
- `expireAfter: 720h` (30 days) to force a rolling refresh of nodes for
  patching cadence

For workload-level control, use the `karpenter.sh/do-not-disrupt: "true"`
annotation on pods that must not be involuntarily moved (e.g. long-running
batch jobs or stateful workloads mid-operation). This overrides
consolidation and drift for the node running that pod, at the cost of some
consolidation savings - apply it narrowly, not cluster-wide. As of March
2026, disruption budgets and do-not-disrupt are the two primary controls for
governing how aggressively Karpenter replaces nodes.

Tune up or down based on the observed pod-disruption rate vs the savings
delivered.

#### A worked NodePool guardrail set

The NodePool `requirements` block is the cost control surface: every
constraint in it is enforced at provisioning, before a pod can land on an
instance it should not. A production set that one Equifax engineer described
running across more than 100 microservices at about 85% Spot with four-nines
availability (Seshadri Reddy Kommepalli, FinOps X 2026; the figures are the
speaker's) looks like this, using the label names from the Karpenter
documentation:

```yaml
apiVersion: karpenter.sh/v1
kind: NodePool
metadata:
  name: general
spec:
  template:
    spec:
      requirements:
        - key: karpenter.k8s.aws/instance-category
          operator: In
          values: ["c", "m", "r"]
        - key: karpenter.k8s.aws/instance-generation   # no old generations
          operator: Gte
          values: ["6"]
        - key: karpenter.k8s.aws/instance-size          # no oversized nodes
          operator: NotIn
          values: ["12xlarge", "16xlarge", "24xlarge", "32xlarge", "metal"]
        - key: karpenter.sh/capacity-type               # tried in the order reserved, spot, on-demand
          operator: In
          values: ["spot", "on-demand"]
      expireAfter: 720h
  limits:
    cpu: 1000          # a ceiling on the pool, not a target
    memory: 2000Gi
  disruption:
    consolidationPolicy: WhenEmptyOrUnderutilized
    consolidateAfter: 10m
    budgets:
      - nodes: 10%
      - schedule: "0 9 * * mon-fri"   # no voluntary disruption in business hours
        duration: 8h
        nodes: "0"
```

What each line buys. The generation floor keeps the pool on current
price-performance. The size exclusion stops one large pod request from
pulling in a node that then runs at 15% for a month. `limits` caps what the
pool can spend if a deployment misbehaves. Listing both capacity types lets
Spot carry the base and On-Demand absorb exhaustion; the pool-wide ratio is
then a metric to alert on (the cross-AZ pattern below is the failure mode).

The NodePool only works with scheduling constraints on the workload side,
because the two-minute Spot interruption notice (an instance-metadata item
and an EventBridge event, delivered on a best-effort basis) is survivable only
if it never hits a whole service at once:

- `topologySpreadConstraints` on `topology.kubernetes.io/zone` and
  `kubernetes.io/hostname`, plus pod anti-affinity, so one interruption takes
  a fraction of the replicas.
- `karpenter.sh/do-not-disrupt: "true"` on the critical tier, with a separate
  On-Demand NodePool those pods select, so Karpenter never consolidates them
  away.
- A PodDisruptionBudget with `maxUnavailable: 1` on every service with an
  SLO, so consolidation, drift and Spot replacement evict one pod at a time
  (next section).

Sources: <https://karpenter.sh/docs/concepts/nodepools/>,
<https://karpenter.sh/docs/concepts/scheduling/> and
<https://karpenter.sh/docs/concepts/disruption/> (Karpenter project
documentation, not AWS; read 14 October 2026);
<https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/spot-instance-termination-notices.html>
for the interruption notice.

#### Waste pattern: silent cross-AZ drift after Spot exhaustion

When Spot capacity runs out in one zone, Karpenter keeps the cluster healthy by
placing new nodes wherever capacity exists: the busy zone goes first, so the
replacements land in the other zones, often as On-Demand fallback. Nothing
fails, but calls that used to stay zone-local now cross zones and are billed
at the Regional data transfer rate in each direction. The cost lands in
networking, disconnected from any Karpenter or Spot signal, and no health or
utilisation alert fires.

Detection and mitigation (a named pattern since September 2026):

- **Detect** by alerting on the On-Demand to Spot ratio, on nodes per zone,
  and on `DataTransfer-Regional-Bytes` usage on the cluster's accounts, then
  correlate a spike with the Spot exhaustion event that caused it.
- **Reduce the trigger**: widen the NodePool's instance families and sizes so
  more Spot pools qualify and the fallback fires less often.
- **Keep traffic local**: set `trafficDistribution: PreferClose` on Services
  so requests prefer same-zone endpoints, and use topology spread constraints
  to keep pods spread evenly. Even spread on its own does not help; it only
  makes you pay the cross-zone rate consistently. Zones are a filter for
  Karpenter, not a preference, so pinning a NodePool to one zone trades away
  the resilience that makes Spot workable.
- See the Spot best practices in `finops-aws-commitments.md` and the
  networking patterns in `finops-aws-patterns-networking.md`. Source: AWS Fundamentals,
  "Networking Is Still Hard" (Tobias Schmidt, 8 September 2026),
  https://awsfundamentals.com/blog/cross-az-traffic-karpenter - a practitioner
  write-up, not AWS documentation.

### Pod Disruption Budgets make consolidation safe

PDBs are the prerequisite for safe consolidation. Give every workload with an
SLO a PDB: without one, the cluster autoscaler (Karpenter or CA) drains nodes
with no knowledge of the workload's availability commitment.

PDB anti-pattern: setting `minAvailable: 100%` because "we cannot tolerate
any disruption." This blocks all consolidation. The right answer is
`minAvailable: N-1` where N is the replica count, with a corresponding
`maxUnavailable` budget on the Deployment. `maxUnavailable: 1` is the same
budget written the other way round, and it is the form that keeps
consolidation, drift and Spot replacement to one pod at a time per service.

### Spot / preemptible diversification

A single-instance-type Spot setup is asking for simultaneous termination of
the entire workload. Diversify:

- **Multiple instance types** within the same family and across families
  (e.g. m6i, m6a, m7i for general-purpose workloads). Karpenter's
  `nodepool` spec accepts a list; use it.
- **Multiple availability zones.** Spot interruptions correlate within a
  zone; spreading reduces the blast radius.
- **Mixed Spot + On-Demand** with priority. Karpenter and Cluster Autoscaler
  both support this; the on-demand fraction acts as the safety net.

For workloads that cannot tolerate any interruption, Spot is not the right
answer. Stay On-Demand or use commitment discounts on the on-demand portion.

### GPU node pools and EKS Auto Mode fee reduction

GPU node pools change the cost comparison between managed options (EKS Auto
Mode, ECS Managed Instances) and self-managed node groups driven by
Karpenter. As of July 2026, AWS reduced EKS Auto Mode management fees for
GPU and accelerated instance types: a 35% reduction for G-series instances
and a 60% reduction for P-series and Trainium instances, applied
automatically with no customer action required. The identical fee reduction
applies to ECS Managed Instances.

This meaningfully narrows the cost gap between EKS Auto Mode and
Karpenter / self-managed node groups for GPU workloads (ML inference,
fine-tuning, batch). Re-run the Auto Mode vs Karpenter cost comparison for
GPU node pools against the reduced fees before defaulting to self-managed;
the "GPU instance rightsizing" section of `finops-aws.md` carries the same
fee-reduction note alongside the DCGM metric guidance and the five GPU
rightsizing playbooks to run before resizing a node pool.

### Idle node cost

Even with rightsizing and autoscaling, the cluster will have some idle
node-hours - capacity provisioned for safety margin, headroom for bursts,
or pods waiting to schedule. Show this gap explicitly:

- **Allocated cost** - sum of pod-hour costs across all running pods (per
  the allocation methodology)
- **Provisioned cost** - sum of node-hour costs the cluster paid for
- **Idle cost = Provisioned - Allocated** - the cost not attributable to
  any pod

Idle cost is often 20-40% of total cluster cost and is a useful KPI on its
own. It belongs to the Platform team's budget, not the application teams'.

---

## Crawl / Walk / Run progression

### Crawl - allocation

- Cluster-native allocation enabled (GKE Cost Allocation, EKS Split Cost
  Allocation, or AKS Cost Analysis)
- Mandatory labels defined (`team`, `env`, `cost-center`, `app`, `tier`)
- Manual per-namespace cost reports distributed monthly via dashboard or
  email
- Pod requests are best-guess at workload start; rightsizing is reactive

### Walk - allocation

- OpenCost or Kubecost installed; per-pod cost rows emitted in FOCUS shape
- Label policy enforced via OPA / Gatekeeper or Kyverno; workloads without
  mandatory labels do not deploy
- Per-team and per-environment cost views routed into team-existing tools
  (Slack channels, Grafana dashboards) - see `finops-allocation-showback.md`
  for the routing pattern
- Idle cost shown separately as Platform team's overhead, not redistributed
  across application teams
- Quarterly methodology review: are the allocation keys producing
  defensible numbers?

### Run - allocation

- K8s cost rows joinable to non-K8s FOCUS dataset for unified per-team /
  per-product cost views
- Allocation feeds chargeback (see `finops-chargeback.md`) where the
  organisation has progressed there
- Multi-cluster aggregation across EKS / GKE / AKS with consistent
  methodology
- Annual allocation methodology review with stakeholder sign-off

### Crawl - rightsizing and autoscaling

- VPA in recommendation-only mode for the top 10 cluster workloads by spend
- Cluster Autoscaler configured (or Karpenter / NAP for AWS / Azure
  clusters); default consolidation settings
- PDBs configured for top-priority workloads only

### Walk - rightsizing and autoscaling

- VPA recommendations applied per workload with documented safety margins
  (1.3x memory, 1.5x CPU above the percentile)
- Karpenter (AWS / GKE) or NAP (AKS) tuned with consolidation policy
  appropriate to the cluster's tier (prod conservative, dev aggressive)
- PDBs configured for every workload with an SLO
- Spot diversified across instance types and AZs
- Node efficiency tracked as a KPI

### Run - rightsizing and autoscaling

- Continuous rightsizing in CI / CD: VPA recommendations integrated into
  the workload's deployment manifests with periodic refresh
- Consolidation policy tuned per cluster profile based on observed
  pod-disruption rate
- Pending-pod-latency SLO tracked: scale-up delay > 90s triggers an alert
- Spot mixed-instance policy with on-demand safety net; Spot interruption
  rate tracked

---

## Anti-patterns

- **K8s cost allocation by tag-only.** Tags miss what teams consume.
  Build from operational metrics (CPU-hours, memory-bytes,
  request counts) for the per-pod allocation, then attribute to teams via
  labels.
- **Auto-update VPA in production.** Pod restarts at inopportune moments.
  Use recommendation-only mode and apply changes through the normal deploy
  pipeline.
- **CPU limits everywhere by default.** Causes silent throttling on bursty
  workloads. Evaluate per workload; many production workloads run better
  with CPU requests but no CPU limits (memory limits stay).
- **Single-instance-type Spot.** One capacity pool means one reclaim event
  takes every node; spread requests across several instance types.
- **Aggressive Karpenter consolidation in prod.** Pod churn affects SLOs.
  Start conservative and tune based on measurement.
- **Allocating idle node cost to application teams.** The teams cannot
  control idle; the Platform team can. Carry idle as Platform overhead.
- **Running OpenCost AND Kubecost AND extensive native allocation.**
  Duplicates work and confuses the source of truth. Pick one primary, with
  fallbacks.
- **Treating K8s allocation as separate from cloud-cost allocation.** They
  are the same problem. Emit FOCUS-shaped rows from K8s and join them to
  the rest of the warehouse.
- **No PDBs.** Cluster Autoscaler and Karpenter cannot consolidate safely.
  Configure PDBs for every workload with an SLO.
- **Rightsizing without autoscaling.** The bill does not change because
  you reduce pod requests; the cluster still has the same nodes. Pair the
  two.
- **A peak-event replica floor left in place.** The HPA scales down without
  extra configuration: the default scale-down stabilisation window is 300
  seconds, and it can remove every replica above `minReplicas`. The cost that
  remains after a peak is a `minReplicas` (or KEDA `minReplicaCount`, or
  node-pool minimum) raised for the event and never lowered. Put an end date on
  every temporary floor. Source:
  https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/
  (read 11 December 2026)

---

## Cross-references

- `finops-allocation-showback.md` - the upstream allocation methodology;
  K8s allocation is one source feeding the broader allocation pipeline
- `finops-tagging.md` - tag (label) hygiene is the prerequisite
- `finops-aws-commitments.md` - EKS-specific commitment options; Karpenter
  integration with EC2 Savings Plans and Compute Savings Plans; Spot best
  practices and cross-AZ traffic monitoring as a companion signal to Spot
  interruption handling
- `finops-aws-patterns-networking.md` - networking patterns, including cross-AZ data
  transfer cost attribution for Spot-driven node AZ drift
- `finops-azure.md` - AKS-specific deep cuts (Node Auto Provisioning,
  Azure Linux 2 retirement, MIG / MPS / DRA for GPU partitioning)
- `finops-gcp.md` - GKE-specific options (Spot VMs, Autopilot vs Standard,
  GKE Cost Allocation native)
- `finops-anomaly-management.md` - K8s cost spikes (autoscaler runaway,
  workload deployed without resource limits) feed the same anomaly
  pipeline
- `finops-chargeback.md` - K8s allocation is a precondition for K8s-
  aware chargeback
- `optimnow-methodology.md` - the maturity-aware framing this file builds on

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
