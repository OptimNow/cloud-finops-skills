---
name: finops-for-ai
fcp_domain: "Quantify Business Value"
fcp_capability: "Unit Economics"
fcp_capabilities_secondary: ["Usage Optimization", "Allocation"]
fcp_phases: ["Inform", "Optimize"]
fcp_personas_primary: ["FinOps Practitioner", "Engineering", "Product"]
fcp_personas_collaborating: ["Finance", "Leadership"]
fcp_maturity_entry: "Walk"
business_coverage: ["ai-platforms:ai:deep", "ai-platforms:bill:deep", "ai-platforms:waste:deep"]
questions:
  - q: "Where do we start with FinOps for our AI spend?"
    section: "The four-phase AI FinOps implementation"
  - q: "Why do our AI costs behave so differently from the rest of the cloud bill?"
    section: "Why AI cost signals behave differently"
  - q: "What are the classic ways companies waste money on AI, and are we doing them?"
    section: "The five AI cost anti-patterns"
  - q: "How do we measure the cost per request, per user or per feature for an AI product?"
    section: "Phase 2: Establish unit economics"
  - q: "Are we ready to manage AI costs, and what is missing?"
    section: "AI cost readiness assessment"
  - q: "Our AI gateway's cost does not match the provider invoice. Where does the gap come from?"
    section: "Phase 1: Establish AI cost visibility"
  - "Par où commencer le FinOps de nos dépenses IA, et quels gaspillages classiques éviter ?"
---

# FinOps for AI

> AI workloads do not behave like infrastructure workloads. The tools, processes, and
> mental models that have served cloud teams for a decade are insufficient on their own.
> This file covers how to apply and extend FinOps discipline to AI cost management.

---

## AI cost management in the State of FinOps 2026

The State of FinOps 2026 survey (6th edition, 1,192 respondents, published February 2026)
reports that 31% of respondents managed AI spend in 2024, 63% in 2025 and 98% in 2026;
that respondents rank AI cost management as the skillset their FinOps teams most need
to develop; and that respondents rate using AI within their FinOps practice above the midpoint of
importance on average, ranking AI for FinOps among their top future priorities. Many
respondents also report being asked to self-fund AI investments through efficiency
gains, which ties FinOps directly to how AI programmes are funded. The survey's
organisational findings (reporting line, team structure, scope) sit in
`finops-framework.md`; this file quotes the AI figures once so the other AI references
can point here.

---

## Why AI cost signals behave differently
<!-- ref:37b46c22605776cb -->

Traditional FinOps assumes a rhythm: usage happens first, costs are reported later,
decisions follow. AI disrupts this sequence. With LLMs and agentic systems, cost is
incurred at the moment a decision is made - a longer prompt, an extra retry, a different
model, or a poorly bounded loop can change spend materially in seconds, not weeks.
In AI the invoice is written at the keyboard, not at month end: by the time a report
shows the spike, the request that caused it has long since run.

| Dimension | Traditional Cloud | AI Workloads |
|---|---|---|
| Cost unit | vCPU-hour, GB-month | Token, inference call, GPU-second |
| Predictability | High - instance type × hours | Low - depends on user behaviour and model design |
| Billing speed | Hourly/daily accumulation | Per-request, immediate COGS |
| Attribution unit | Infrastructure tag | Application-layer metadata |
| Optimisation lever | Rightsizing, reservations | Model selection, prompt design, caching, routing |
| FinOps sequence | Report → Allocate → Optimise | Allocate first → Real-time ingest → Report |
| Variance source | Provisioning decisions | User behaviour, prompt length, context window |

**The structural mismatch:** Traditional FinOps was built for predictable infrastructure.
AI workloads behave more like real-time COGS than capacity plans. A feature estimated
at $1,600/month can cost $8,800 (illustrative figures, February 2026) without any
infrastructure
change - the variance comes entirely from user behaviour and model design decisions.

**The critical inversion:** For AI workloads, the FinOps sequence must run in reverse.
Cost allocation must happen *before* the cost is created, not after the bill arrives.
Organisations that wait for monthly invoices to understand AI spend are already operating
with a structural disadvantage that compounds with every new model deployment.

**Where token cost is determined.** Token cost is not one number but the
output of decisions stacked across the serving path. The Tokenomics Foundation - a
Linux Foundation project launched in 2026 to standardise AI cost management, with
token cost telemetry in the FOCUS specification on its roadmap - decomposes it as a
seven-layer stack in *The Seven-Layer Tokenomics Stack*
(<https://www.tokeneconomics.com/projects/the-seven-layer-tokenomics-stack-paper/>,
CC BY 4.0, read 15 December 2026; it builds on a five-layer model by Ambud Sharma,
Pinterest): L0 energy, L1 physical infrastructure, L2 infrastructure management
(utilisation), L3 inference stack (engine, caching, tools, agent iteration), L4 model
management and selection, L5 AI access and control (routing, guardrails,
attribution), L6 demand and entry points. The lower three layers set what a token
costs; L3 to L6 decide how many are spent. The framing is diagnostic: a unit-cost
problem blamed on the model (L4) often lives in utilisation (L2) or caching (L3), and
most API consumers control only L5 and L6 - which is where this file's routing and
governance guidance operates.

---

## The four-phase AI FinOps implementation

### Phase 1: Establish AI cost visibility (prerequisite)

Without request-level attribution, everything downstream is guesswork.

**What is required:**

**Request-level instrumentation** - attach metadata to every API call at the moment of
invocation. Minimum required fields:
- Feature or product name
- User or session identifier
- Model name and version (map each channel's model string to one canonical developer,
  family and version; FOCUS 1.5, published by 12 December 2026, defines `ModelDeveloper`,
  `ModelFamily`, `ModelId` and `ModelVersion` as the vocabulary, see `finops-focus.md`,
  "The version ladder")
- Prompt template version or ID
- Environment (prod / staging / dev)

**A proxy or gateway layer** - sits between your application and the AI provider,
attaches metadata before requests execute. Options by complexity:

| Option | Examples | Effort | Metadata richness |
|---|---|---|---|
| Native provider feature | AWS Bedrock inference profiles | Low | Limited |
| Open-source middleware | OpenLLMetry, Langfuse, Helicone | Medium | High |
| API gateway | Kong, NGINX with custom plugins, Azure API Management token policies (`finops-azure-openai.md`) | Medium-High | High |
| Custom application middleware | Direct SDK instrumentation | Low-Medium | Full control |

A hosted gateway that bills you (OpenRouter, Cloudflare AI Gateway with Unified Billing)
replaces the provider invoice. Both pass provider token prices through with no markup and
charge on the credit purchase instead (OpenRouter 5.5%, Cloudflare 5%, checked 17 November
2026; OpenRouter's bring-your-own-key mode charges 5% of the equivalent usage above an
allowance). Book credit purchases as prepayments, not usage, and allocate from the
gateway's per-request cost logs; unused OpenRouter credits can expire after a year.

**Real-time cost ingestion** - token counts must be captured as model responses are
returned, not retrieved from billing exports. Cost Explorer refreshes at least once every 24 hours and some data arrives later (AWS gives no upper bound) - acceptable
for EC2, not for workloads where a misconfigured agent can generate thousands of dollars
within hours.

**Reconcile the gateway ledger against the invoice.** A gateway prices each call from its
own rate card, so its ledger is an estimate until it is checked against the provider's
bill. Compare the two per day (UTC on both sides) and per meter (model and token type),
in two passes:

1. **Tokens first.** More tokens on the invoice than in the ledger is traffic that
   bypassed the gateway: a direct key, a test script, a team not yet migrated. Close the
   direct path; do not adjust the ledger.
2. **Cost second.** Matching tokens with a cost that differs is a rate-card error, often
   the wrong deployment type (an Azure Data Zone or Regional deployment priced at the
   Global rate, `finops-azure-openai.md`) or a price change the card missed. Version the
   rate card and record the version on each ledger row, so a corrected month can be
   re-priced from the rows.

Allocation still splits what the provider billed, not the ledger total (see "Charge the
effective rate, not the list price" below).

**A new model at zero cost is a missing price, not a free model.** A gateway that prices
from a bundled cost map can record a model the map does not know at zero: LiteLLM logs
`This model isn't mapped yet` and records zero spend for it until the map or a custom
price in `model_info` covers it
([missing model](https://docs.litellm.ai/docs/troubleshoot/missing_model)). Alert on
zero-cost rows for paid models, and price a model before it is opened to teams.

> **Implementation baseline:** about 30 minutes of design and about 2 hours of
> implementation for a first gateway - a working estimate, not a benchmark; verify
> against the estate's own gateway setup. The barrier is lower than it looks.

### The full AI cost surface

The model API invoice is the most visible AI cost. It is rarely the complete picture.

In production RAG architectures, the surrounding infrastructure - referred to as the
harness - includes every component that supports the model call but is not itself a model
call. In observed enterprise deployments, the harness represents 40-60% of total AI
feature cost. In RAG-heavy architectures with multi-region data pipelines, it can exceed
inference cost. A named case: Palo Alto Networks reported that in its first phase of
enterprise AI, retrieval and memory for RAG (chunking, embedding, vector storage and
corpus refresh) cost more than the LLM calls themselves, and that charging RAG back
across the many agents sharing one corpus was still unsolved (Abhinav Lad and Kuntal
Patel, FinOps X 2026; no figures given).

**The emerging SaaS dimension:** Beyond infrastructure harness costs, AI agents are
introducing a new cost category: per-query charges from SaaS vendors. As agents interact
with CRM, ERP, and analytics platforms via APIs, vendors are shifting from seat-based
pricing to consumption models that charge per data query. This fundamentally changes how
organisations budget for SaaS tools - a sales intelligence agent querying Salesforce
thousands of times daily can generate costs that dwarf traditional per-seat licensing.

**Harness cost map:**

| Cost component | Primary driver | Allocation difficulty | Attribution approach |
|---|---|---|---|
| Vector DB (managed) | Storage GB + read/write units | High - marketplace billing | Project isolation, app metering, virtual tagging |
| Embedding generation | Token volume per ingestion + query | Medium | Per-request metadata logging |
| Corpus refresh | Re-chunk, re-embed and re-index frequency x corpus size changed | High - shared by every agent that reads the corpus | Charge to the corpus owner, then split by retrieval volume per agent; set the refresh cadence as a cost decision |
| Object storage | Corpus size, retrieval frequency | Low-Medium | Native tags + lifecycle policies |
| GPU compute (self-hosted) | GPU-hours x instance rate | Medium | K8s labels + DCGM + OpenCost/Kubecost |
| KV / in-memory cache | Memory GB-hours | Low | Tags + namespace isolation |
| Data egress | Cross-region transfer volume | High - invisible in model billing | Architecture co-location + networking cost analysis |
| Orchestration layer | Lambda/Fargate invocations, Step Functions | Low-Medium | Tags + application logging |
| Reranking models | Token volume for secondary ranking calls | Medium | Per-request metadata logging |
| Observability and logging | Log ingestion volume | Medium | Tiered logging strategy |
| SaaS API queries | Per-query charges from agent interactions | High - new billing model | Agent-level metering + SaaS cost APIs |
| Evaluation & trace curation | LLM-as-judge calls, trace storage, corpus curation and versioning | Medium | Per-use-case metering; treat as a standing cost line, not a one-off |

**Vector database marketplace attribution:**
Managed vector databases (Pinecone, Weaviate, Qdrant) purchased through a cloud
marketplace consolidate into your cloud bill as a third-party line item. They do not
carry your internal tags and do not map to a feature or team. Remediation approaches:

- Project-based isolation - separate vector DB projects or tenants per team/product
- Application-layer metering - log every query with metadata, multiply volume by unit rate
- Virtual tagging - apply allocation rules via FinOps platform virtual dimensions
- Self-hosting - running on Kubernetes means underlying compute carries standard tags

**GPU compute attribution on Kubernetes:**
Self-hosted models on GPU clusters (EKS, AKS, GKE) require pod-level attribution.
Cloud billing shows the GPU node cost, not which workload consumed it.

Pod labels at deployment time are the primary mechanism:
```yaml
labels:
  team: nlp-team
  product: contract-summarizer
  environment: prod
  cost-centre: cc-1234
```

These labels flow into Prometheus via kube-state-metrics. Combined with NVIDIA DCGM
Exporter (GPU memory and compute utilisation per pod), attributable cost is:
`GPU memory consumed by pod / total GPU memory x hourly node cost`

The core Kubernetes limitation: GPUs are allocated as whole units. A pod requesting
`nvidia.com/gpu: 1` gets the full physical GPU regardless of actual utilisation. NVIDIA
MIG partitioning creates isolated GPU slices that Kubernetes schedules independently,
reducing waste and improving allocation accuracy.

| Layer | Tool |
|---|---|
| Node hardware labels | NVIDIA GPU Feature Discovery |
| Pod attribution | Kubernetes labels + namespaces |
| GPU utilisation metrics | NVIDIA DCGM Exporter + Prometheus |
| Cost attribution | OpenCost or Kubecost |
| GPU partitioning | NVIDIA MIG + GPU Operator |

**GPU utilisation is misleading - read the right DCGM metrics:**

A common GPU FinOps mistake is trusting `nvidia-smi`'s
`GPU-Util` percentage (also surfaced as CloudWatch `GPUUtilization` on EC2,
and as the default in many monitoring stacks). The metric reports whether
the GPU did **anything** during the sampling interval, not how much of its
compute capacity was used. A workload occupying 1 streaming multiprocessor
(SM) out of 132 on an H100 SXM reports `GPU-Util: 100%`. Rightsizing
decisions based on that signal are systematically wrong.

A GPU can appear busy while being significantly underused. The real
signals come from NVIDIA DCGM (Data Center GPU Manager) profiling metrics,
exposed via DCGM Exporter:

| DCGM metric | What it measures | When to use it |
|---|---|---|
| `DCGM_FI_DEV_GPU_UTIL` | (legacy) GPU did something this interval | **Ignore** for rightsizing decisions |
| `DCGM_FI_PROF_GR_ENGINE_ACTIVE` (canonical name now `DCGM_FI_PROF_GR_ENGINE_UTIL_RATIO`) | Fraction of time the graphics or compute engines are active | First honest signal of compute usage |
| `DCGM_FI_PROF_SM_ACTIVE` (now `DCGM_FI_PROF_SM_UTIL_RATIO`) | Fraction of time at least one warp is active on an SM, averaged over all SMs | Parallel-occupancy signal |
| `DCGM_FI_PROF_SM_OCCUPANCY` (now `DCGM_FI_PROF_SM_OCCUPANCY_RATIO`) | Resident warps / max warps per SM | Density of SM utilisation |
| `DCGM_FI_PROF_PIPE_TENSOR_ACTIVE` (now `DCGM_FI_PROF_TENSOR_UTIL_RATIO`) | Tensor core pipeline activity | Critical for ML inference / training - separates "doing matrix maths" from "doing kernel launches" |
| `DCGM_FI_PROF_DRAM_ACTIVE` (now `DCGM_FI_PROF_DRAM_UTIL_RATIO`) | Fraction of cycles the device memory interface is busy (bandwidth in use) | Detects memory-bound workloads (signal to move to higher-bandwidth SKU or batch differently) |
| `DCGM_FI_DEV_FB_USED` (deprecated in DCGM for `DCGM_FI_DEV_FB_USED_BYTES`, in bytes) | Frame buffer (GPU memory) used, in MiB | Sizing decisions, MIG candidacy, OOM risk |

A workload is well-sized when `DCGM_FI_PROF_GR_ENGINE_ACTIVE` and
`DCGM_FI_PROF_PIPE_TENSOR_ACTIVE` are both > 40-60% during steady-state
traffic. If `GR_ENGINE_ACTIVE` is high but `PIPE_TENSOR_ACTIVE` is low for
an ML workload, the GPU is doing work that is not matrix multiplication -
usually a sign of poor batching, memory copies, or framework overhead, and
a candidate for code optimisation before infrastructure rightsizing.

**Practical deployment:**

- **On Kubernetes (EKS/AKS/GKE)**: install NVIDIA GPU Operator, which
  bundles DCGM Exporter. Metrics scrape into Prometheus with `gpu` and pod
  labels for per-workload attribution.
- **On bare EC2**: deploy DCGM Exporter via systemd or SSM Run Command,
  scrape with a CloudWatch agent or Prometheus.
- **On SageMaker managed endpoints**: DCGM metrics are exposed natively
  through SageMaker AI detailed observability, shown in SageMaker AI
  Insights in CloudWatch once enabled, on all GPU endpoints whatever the
  inference framework (read 15 December 2026). The classic endpoint
  metrics (`GPUUtilization`, `GPUMemoryUtilization`) are the legacy
  signals and overestimate real usage: rightsize on the DCGM ones.

This metric reference is the foundation for the GPU rightsizing
playbooks: [aws-gpu-instance-oversized](../playbooks/aws-gpu-instance-oversized.md),
[aws-multi-gpu-underutilized](../playbooks/aws-multi-gpu-underutilized.md),
[aws-mig-candidate](../playbooks/aws-mig-candidate.md),
[aws-gpu-for-cpu-bound-workload](../playbooks/aws-gpu-for-cpu-bound-workload.md).

**Training vs serving - two different FinOps problems (Capital One framing):**

Do not manage a training fleet and an inference fleet with the same metrics, levers,
or cost models:

| | Training | Inference / serving |
|---|---|---|
| Problem type | **Scheduling** - maximise saturation across batch jobs with predictable durations | **Sizing** - engineer for real-time variable traffic under latency SLOs |
| Economic unit | GPU-hour utilised | Tokens: tokens/sec, **cost per million tokens**, input:output ratio |
| Primary signal | GPU utilisation (find idle pockets by hour/day) + DCGM profiling | Token throughput vs latency; GPU-util is misleading (a "20% utilised" GPU may be memory-bound and saturated) |
| Levers | Job packing, scheduling windows, capacity sharing | Instance selection, batching, quantisation, model size, autoscaling |
| Latency metrics | Not applicable | TTFT (user experience), time per output token, end-to-end - tolerance is use-case specific (chatbot vs batch classification) |

CloudWatch now exposes TTFT and estimated token consumption metrics for Bedrock
workloads - token-economics tracking no longer requires custom instrumentation for
managed inference.

**Inference instance selection** balances three factors, and they interact: model
(architecture, parameter count, quantisation), memory footprint (single vs multi-GPU),
and traffic (peak/average, SLO, batch size). Counter-intuitive outcomes are normal -
a larger model can be cheaper if it halves the number of calls; a quantised smaller
model may meet the SLO on far cheaper hardware. Benchmark with FMBench before
committing; SageMaker real-time inference (auto-scaling, multi-model endpoints,
inference components) is the managed path.

**ODCR sharing across accounts:**

On-Demand Capacity Reservations for GPU instances can be shared across accounts via
AWS RAM. Pattern: instead of team A holding idle reserved GPU capacity while team B
is starved, treat ODCRs as a portfolio and move capacity to demand. Same governance
logic as commitment portfolio management - utilisation review cadence, plus internal
allocation rules for who draws on shared capacity when.

**Observability cost feedback loop:**
Token-level logging for every AI request generates large log volumes. Cloud observability
platforms charge by the GB for ingestion and retention. A production AI system with full
request-level logging can generate observability costs that rival inference costs. Use
tiered logging: always log metadata (token counts, feature identifier, latency, model
version); log full request and response content only for sampled traffic or error cases.

**Cross-provider allocation summary:**

| Allocation need | AWS | Azure | GCP |
|---|---|---|---|
| Team / product boundary | Separate accounts | Separate subscriptions / resource groups | Separate projects |
| Training job attribution | SageMaker tags -> CUR | AzureML resource group + tags -> Cost Management | Vertex AI project labels -> BigQuery |
| Inference attribution | Tags on provisioned throughput + app instrumentation | Separate AOAI accounts + tags + app instrumentation | Project labels + API call labels + Cloud Monitoring |
| Token-level unit economics | App instrumentation + CloudWatch | App instrumentation + Azure Monitor | App instrumentation + Cloud Monitoring |
| AI cost visibility | Bedrock inference profiles (limited) | Cost Management data shown per agent and per model deployment in the Foundry portal (preview); no "AI view" in Cost Management itself | AI Cost Summary Agent (preview) + Cloud Billing "Originating products" filter/group-by and Gemini Enterprise preset report |

As of July 2026, Anthropic ships native cost governance tooling directly (announced 2 July
2026, independent of any model release): admin spend analytics by group and user, model
entitlements, spend-threshold alerts, and an Admin API. Scope: **Claude Enterprise** plans
(chat, Cowork, Claude Code seats) - it narrows the visibility and governance gaps for that
surface but does not cover raw API platform spend, where application-layer instrumentation
is still required. See `finops-anthropic.md` for detail
([Anthropic announcement, 2 July 2026](https://claude.com/blog/giving-admins-more-visibility-and-control-over-claude-usage-and-spend)).

The common thread: native billing does not provide feature-level or user-level cost
attribution for inference out of the box. Account and project separation handles
team-level allocation. Application-layer instrumentation is required for feature-level
and per-request attribution.

**Direct model APIs (Anthropic, OpenAI): the same split, with provider-native keys.**

- **Team boundary.** One Anthropic workspace or one OpenAI project per team or product,
  and one API key per service inside it. Keep production out of Anthropic's Default
  Workspace: a spend limit on it might not count or stop some of its usage (Console
  playground, Managed Agents sessions, Claude Code sign-ins) and is not available on
  Claude Platform on AWS or Claude Models on Google Cloud (Anthropic managed), and the legacy Usage and Cost API reports it
  with a `null` `workspace_id`, so it lands in the unallocated bucket there (the
  Analytics API below gives it its real ID).
- **Billing data.** Anthropic's Usage and Cost Analytics API (beta since 29 October 2026,
  Admin key or `org:admin` credential) splits both usage and cost by up to five dimensions,
  API key and `actor` (user, service account or federated cloud identity) included, in
  1-minute, hourly or daily buckets, so per-key and per-identity cost no longer has to be
  computed from usage. Allocate on `amount` (after discounts, before credits), not
  `list_amount`. Priority Tier requests show zero token cost there; the commitment fee is
  billed separately and reconciled from the invoice. Data refreshes within 4 to 24 hours
  and values can still change later: there is no fixed date after which a month is
  final, so read `data_refreshed_at` and reconcile the month close against the invoice.
  The older Usage and Cost API (daily cost report by workspace or description only)
  remains supported as legacy. OpenAI's Costs API
  groups by `project_id`, `user_id`, `line_item`, `api_key_id` and `api_source` in daily
  buckets; its Usage API adds `model`, `batch` and `service_tier`.
- **Charge the effective rate, not the list price.** Two teams on the same model can
  pay different prices per token: one with a high cache-read share, one on batch, one
  through Bedrock rather than the provider directly. Allocate the cost the provider
  billed for each key or project, not tokens times the list rate, or the team that did
  the caching work subsidises the team that did not.
- **Feature and customer level** still comes from request metadata stamped by a gateway
  or SDK wrapper (feature, customer, environment, trace ID), as in Phase 1 above.

Sources: [Anthropic workspaces](https://platform.claude.com/docs/en/manage-claude/workspaces),
[Anthropic Usage and Cost API](https://platform.claude.com/docs/en/manage-claude/usage-cost-api) (legacy),
[Anthropic Usage and Cost Analytics API](https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api) (read 31 October 2026),
[OpenAI API reference, usage and costs](https://platform.openai.com/docs/api-reference/usage)
(read 16 October 2026); lead: [Finout blog, 13 October 2026](https://www.finout.io/blog/how-to-allocate-anthropic-openai-and-gpu-spend-to-teams)
(vendor blog).

### Unallocated % as an AI allocation KPI

Allocation quality deserves its own tracked KPI for AI spend, the same way
`finops-allocation-showback.md` treats unallocated spend as a first-class signal for
infrastructure. Define it tightly and track it weekly, by **repo / team / feature**,
next to the unit-economics numbers.

**Unallocated % of AI spend** = token and harness cost that cannot be tied to a repo,
team, or feature, divided by total AI spend. The threshold discipline mirrors the
infrastructure rule (hold it below ~10%, trend toward 5%), but the failure modes are
AI-specific:

- **API keys drift faster than resources do.** A shared key used across three features
  attributes all of its spend to whatever label the key carries, not to the features
  that consumed it. Static key-level tagging is a Crawl-stage approximation,
  not an allocation.
- **Gateways in series meter the same request twice.** When a call passes through your
  gateway and then a partner's, reseller's or client's, both record its tokens and cost.
  Name one as the system of record for cost, use the other only to reconcile usage, and
  join them on a request ID passed through both, or the same spend is charged back twice.
- **The person is a shared resource.** One engineer runs several concurrent agent
  sessions across different projects on the same key or seat - a Claude Code session on
  repo A, an agent debugging repo B, an ad-hoc script against repo C, all at once.
  Per-key or per-seat tagging collapses the three into one owner. Attribution has to
  happen at the **session level**: a session or trace ID carried as request metadata
  (the Phase 1 instrumentation above) and mapped to repo/team/feature. As agent
  concurrency per person rises, identity-level attribution degrades and unallocated %
  climbs even when nothing else has changed.

Treat a rising unallocated % as a governance signal, not a rounding error - it means new
AI spend (a new agent surface, a wallet-funded payment, a per-query SaaS charge) is
outrunning the instrumentation. Session-level metadata on every call is what keeps the
number low; key-level or seat-level tagging is the fallback that lets it drift.

#### Documented example: spend concentration next to unallocated %

A second allocation-side indicator worth tracking for AI tools is **spend concentration**:
the share of AI tool spend held by the top 1% and the top 10% of users, per team, per
month. Adoption rates (how many people use the tool) say nothing about where the money
goes; concentration does. In one pharmaceutical organisation, 1% of users drove 36% of AI
spend and the top 10% drove 74%. Those figures describe one estate in 2026, not a
benchmark.

What the indicator is for:

- **Finding the conversation.** A handful of heavy users is where model choice, premium
  speed modes and context hygiene move the bill. Talk to them before writing policy for
  everyone.
- **Separating value from waste.** High concentration is not a problem in itself: the top
  users may be the ones getting the most from the tool. Pair the number with the unit
  economics in Phase 2 before treating it as waste.
- **Sizing controls.** A tiered approval ladder (see "Documented example: tiered spending
  controls with renewal" in `finops-ai-dev-tools.md`) only needs to touch the tail the
  concentration figure identifies.

The same Goodhart caveat applies as for spend per merged PR: report concentration at team
level to direct attention, never as a ranking of individuals.

*Sourcing note:* practitioner-reported, from Robertas Vasaris (Lundbeck), "Price the
Outcome, Not the Seat", Tokenomicon FinOps X Amsterdam, September 2026
(https://www.youtube.com/watch?v=tjskeeu8YhI, viewed 13 October 2026). The percentages are
one organisation's data, quoted as reported.

---

### Phase 2: Establish unit economics

Once costs are attributed, translate them from infrastructure metrics to business metrics.

**Step 1 - Define your unit of value:**
- Customer conversation
- Document processed
- Task completed
- Query answered
- Report generated

**Media generation has its own meters.** Image and video output is not priced like text.
Depending on the provider it bills per image, by resolution and step count, or as output
tokens at a fixed count per image or per second of video that rises with resolution. Read
the meter on the provider's pricing page before modelling, and take cost per accepted
asset as the unit, regenerations included: a rejected clip is billed like a kept one.

**Step 2 - Calculate the three-layer cost per unit** (illustrative figures for a support
conversation, written February 2026; the shape is the point, not the numbers):

| Layer | What it measures | Example |
|---|---|---|
| Layer 1: Inference | Raw model API cost (tokens × rate) | $0.0003 per conversation |
| Layer 2: Harness | All surrounding infrastructure (compute, storage, retrieval, egress) | $0.0035 per conversation |
| Layer 3: Total unit cost | Layer 1 + Layer 2 + amortized fixed costs | $0.004 per conversation |

"Amortized fixed costs" in Layer 3 hides the lines that most often go unbudgeted. The
Tokenomics Foundation calls the full numerator the *total cost of AI* (TCA, proposed
September 2026; see `finops-ai-value-management.md` for the ratio it sits in), and the
components it names are the checklist to run before quoting a unit cost:

- **Model consumption** - the token invoice, the only line most teams report
- **Harness** - the infrastructure map above
- **Platform** - gateways, routers, observability and evaluation tooling, bought or built
- **Software and licences** - AI dev tools, SaaS AI add-ons, vector database
  subscriptions, marketplace lines
- **Labour** - the people who build, evaluate, review and supervise the system, including
  residual human review of its output and the FinOps effort to run all of the above
- **Energy and capital** - GPU hardware, power and cooling, wherever any of it is
  self-hosted
- **Process change** - the business-process rework the feature required; one-off, but real

One enterprise audit the foundation cites put model consumption at roughly a quarter of
total AI spend, and the practitioner reports it has collected range from a tenth to a
quarter. Treat the exact share as illustrative and single-sourced; the harness figure
above (40-60%) is consistent with it, and the ordering is durable. A token-only report
understates the bill by a multiple before value is even discussed.

**Step 3 - Define value per unit** (pick the most relevant method):

- **Cost displacement** - what does the equivalent human action cost?
  `Value = human cost × deflection rate`
- **Revenue generation** - does the feature increase conversion or order value?
  `Value = uplift × average transaction value`
- **Retention improvement** - does the feature reduce churn?
  `Value = retained customers × LTV delta`
- **Premium monetisation** - is the feature sold as a paid tier?
  `Value = subscription price − unit cost`

**Step 4 - Track unit economics weekly**, not monthly. AI cost patterns shift faster
than monthly reporting cycles can capture.

**Separate volume from mix.** Spend change is token volume change times the change in
the blended rate per token. If tokens grew 1.5x and spend 2x, the blended rate rose by
2 / 1.5, about 1.33x: the mix moved toward dearer models, output-heavy tasks or
uncached input, and the fix is routing or design, not volume. Track cost per token next
to token volume for each use case. A flat cost per token while spend rises is growth; a
rising one is a mix or design change to investigate. SAP tracks this as a
"token-to-spend drift" metric (Frederik Pohl and Maida Nazifi, FinOps X 2026).

**Core formula:**
```
Unit margin = (Value per output × success_rate) − cost_per_unit
Monthly profit = (unit_margin × volume) − fixed_costs
ROI% = monthly_profit / fixed_costs × 100
Payback period = fixed_costs / monthly_profit (months)
```

**ROI time dimension:** the ramp below is an illustrative shape, not a forecast. The
months are placeholders; replace them with the feature's own measured trajectory.
- Month 1: Negative ROI - integration costs dominate
- Month 3: Near cost parity - prompts improve, routing optimises
- Month 6+: Positive ROI - learning effects compound, volume absorbs fixed costs

Tolerating early losses is rational if the weekly trajectory toward breakeven is positive.
Systems showing no improvement after 8-12 weeks (a working threshold, not a rule) warrant
scrutiny.

#### The agent deployment inequality (go/no-go economics)

The deployment inequality (David Tepper, Pay-i): an agent adds value when

```
P(success) > T(verify) / T(do)
```

where T(verify) is the human time to check the agent's work and T(do) the human time
to do the task. Example: a 2-hour task verifiable in 6 minutes gives a threshold of
5% - the agent only needs to succeed 1 time in 20 to be net positive. For a large
class of enterprise work, the bar is far lower than intuition suggests.

**The agency tax - when the clean math breaks.** The inequality holds only when
failure leaves the environment unchanged (a bad draft is discarded, no harm done).
When failure changes the environment - a wrong refund promised to a customer, a bad
commit merged - add recovery cost:

```
Cost of failure = T(verify) + rework/recovery cost
```

In production, rework is rarely zero. Environment-changing use cases need a
sharply higher reliability bar; assess this use case by use case before deployment.

**Why expensive models can be the cheap option:** a more capable model raises
P(success) AND typically shrinks T(verify). If a pricier model cuts verification
from ten minutes to two, the productivity gain usually swamps the extra token
spend. Per-token price comparison misses this entirely - evaluate at the level of
the inequality, not the rate card.

**Practice note:** use the inequality as a stage-gate artefact (see
`finops-ai-value-management.md`): estimate P(success), T(verify), T(do), and
whether failure is environment-changing, per use case, before funding.

### Phase 3: Optimize

**Model selection** (the lever with the widest range):

Treat model selection like instance rightsizing. Defaulting to the largest or latest model
for every feature is the AI equivalent of running all workloads on ml.p4d.24xlarge.

What drives the routing decision is the **spread between tiers**, not the absolute rate.
The spread is the durable, transferable number; the rate card behind it changes every
few months. Tier structure as read on Anthropic's pricing page, 26 December 2026, on base input:

| Model tier | Use case | Cost ratio vs Haiku 4.5 (Claude) |
|---|---|---|
| Small / fast (Haiku class) | Classification, routing, simple Q&A | 1x |
| Mid-tier (Sonnet class) | Complex reasoning, code generation | 2x (Sonnet 5, 5.5 and 5.6; 3x for Sonnet 4.6) |
| Large (Opus class) | Research, nuanced judgment | 4x (Opus 5.5 and 5.6; 5x for Opus 4.5 to 5) |
| Frontier (Fable class) | Hardest reasoning, high-stakes work | 8x (Fable 5.2; 10x for Fable 5 and 5.1) |

Claude Haiku 5.5 is priced at one tenth of Haiku 4.5 for prompts up to 100K tokens, so
ratios measured against it are ten times higher (Sonnet 5.x 20x, Opus 5.5 and 5.6 40x, Fable 5.2
80x). The spread is vendor-specific and moves across generations: the Claude 3-era
small-to-large ratio was roughly 60x, it narrowed to 4-8x against Haiku 4.5, and Haiku 5.5
widens it back to 40-80x, while OpenAI's spread
depends on the pairing: from about 25x (GPT-5.6) to 80-100x (GPT-6) within one model family, and 150x or more
from a nano model to a pro reasoning model (worked out from OpenAI's pricing table,
15 December 2026; OpenAI states no ratio). A vendor whose spread is 100x rewards
tiered routing far more than one at 5x, and that alone can decide whether the routing
harness is worth building.

**Pull the live rate card before building routing economics on a remembered ratio.**
Call a pricing tool if one is available, or check <https://optimtoken.optimnow.io>. The
payoff from tiered routing depends directly on the current spread. For the Claude
tier structure and the ratios between models, see `finops-anthropic.md`, which carries no
absolute rate: the rates of the day are in the AI Pricing Hub
(<https://optimtoken.optimnow.io>). For the open-weight vendors' own hosted
APIs (DeepSeek, Qwen, Kimi, GLM) and their distinct discount mechanics, see
`finops-open-weight-vendors.md`.

Implement tiered routing: classify query complexity first (cheap), then route to the
appropriate model. Simple queries to small models, complex queries to large models.

**The router enforces a quality floor; it does not set one.** The bar (what output is
acceptable for this task) belongs to the product or business owner, and the router's job
is to find the cheapest path that clears it. A routing change that lowers quality does not
show up as a saving: it shows up later as retention loss or rework, which is why routing
decisions need the same quality gate as the value claims in
`finops-ai-value-management.md`. Vocabulary, since the tooling market blurs it: a *proxy*
is transparent pass-through (rate limits, retries); a *router* is the decision layer, and
model selection is a routing decision; a *gateway* houses both plus organisation-level
policy, observability and failover. Containment runs one way: a router that grows policy
and failover has become a gateway (Tokenomics Foundation consumption working group,
September 2026).

**Prompt engineering as cost control:**
- System prompts are billed on every request - keep them lean and precise
- Context windows accumulate cost - manage conversation history length explicitly
- Always define `max_tokens` on every model call - unbounded responses are a common
  and avoidable source of cost overruns
- Tune `temperature`, `top_p`, `top_k` for concise output on structured tasks
- Constrain classification and extraction answers to a schema (a boolean, an enum,
  named fields) instead of prose. Output is the expensive side of the rate card: on
  every current Claude model the output rate is five times the base input rate
  ([Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing), read
  20 October 2026). A strict schema also removes the retry a malformed answer would
  trigger: OpenAI's Structured Outputs constrain completed, non-refusal output
  to the supplied JSON Schema, so a well-formed answer needs no format retry; refusals
  and responses cut off by the token limit still need handling
  ([OpenAI Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs),
  read 15 December 2026)

**Caching:**
- Cache system prompts and static context (Anthropic and OpenAI support prompt caching)
- Check whether the provider bills cache **writes** before treating caching as free.
  Anthropic always has. OpenAI direct and Azure OpenAI do from the GPT-5.6 family onwards
  (1.25x the input rate on OpenAI direct; Azure's pages confirm the write charge but
  show no multiplier, unconfirmed 15 December 2026. On OpenAI direct that includes the Batch and Flex tiers, at
  1.25x their discounted input rate, though Flex is not offered on new models since
  17 November 2026; GPT-5.5 and earlier carry no write charge). On
  OpenAI direct's Responses API, GPT-5.6 and later can also take a 12-hour lifetime
  (`prompt_cache_options.ttl: "12h"`) at 2.5x input per write, with the same read rate
  (20 October 2026); Azure OpenAI also accepts `ttl: "12h"` on supported Responses API
  and Decisions API deployments, with 12-hour write charges from 1 November 2026
  (`finops-azure-openai.md`). One 12-hour write costs two 30-minute writes, so it pays
  only where the prefix would otherwise be written three or more times in 12 hours, and
  upgrading live 30-minute coverage bills a new write with no credit. Bedrock
  depends on the model: Claude writes at 1.25x or 2x by TTL (Anthropic's multipliers; Bedrock's pages give none, unconfirmed 15 December 2026), recent OpenAI models and
  Kimi K3 at 1.25x, older OpenAI models at no premium. Vertex AI writes Gemini caches at
  the standard input rate (explicit caches add a storage charge, see
  `finops-vertexai.md`), but Claude on Vertex AI bills Anthropic's write premium, 1.25x
  for a 5-minute and 2x for a 1-hour lifetime
  ([Claude prompt caching on Vertex AI](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/partner-models/claude/prompt-caching),
  read 9 November 2026), so the Gemini break-even does not carry over. Read rates vary too: 0.1x on most models, 0.05x on GPT-6.1 Sol and Claude
  Opus 5.5 and 5.6 and Sonnet 5.5 and 5.6, 0.025x on Claude Fable 5.1 and 5.2 and Mythos 5.1 and 5.2 (GPT as of 2 October
  2026; Claude rates read on Anthropic's pricing page, 26 December 2026).
  On OpenAI GPT-5.6 and later, implicit mode (the default) places a breakpoint at the latest
  eligible message and writes it whenever that prefix is not already cached, so
  one-shot workloads should use explicit-only mode with no breakpoints. Where writes
  carry a premium, a prefix that is never re-read costs more
  than not caching - see the provider files for break-even and cache-mode controls
- Break-even, any provider: with w the write multiplier and r the read multiplier (both
  against the uncached input rate), caching pays when reads per write > (w - 1) / (1 - r).
  For k reads the cached cost is w + k x r against 1 + k uncached. At r = 0.1 that gives
  0.28 for a 1.25x write (the first read pays), 1.11 for a 2x write (two reads needed),
  and 0 where writes carry no premium (caching cannot lose)
- Estimate the saving on the whole bill before quoting it to Finance: reduction ≈ input
  share of spend x cache-read share of input tokens x (1 - r), minus write premiums. With
  illustrative shares of 60% and 70% at r = 0.1, that is 60% x 70% x 0.9 = 38% at most,
  not the 90% the read discount suggests. Take both shares from the estate's usage data
- Cache embedding results for repeated documents in RAG systems
- Cache responses for deterministic or near-deterministic queries
- Cache at the application layer before hitting the model API
- Keep provider prefix caching and application-layer response or semantic caching apart.
  Prefix caching hits only on an exact prefix match and the model still generates a fresh
  answer, so it carries no staleness risk. Staleness and correctness risks (an outdated
  answer, or a stored answer matched to a question that only looks similar) belong to
  response caching, which needs its own TTL and invalidation rules
- Check cache isolation scope before a prefix is shared across tenants or business units.
  Gu et al., "Auditing Prompt Caching in Language Model APIs", ICML 2025
  (<https://arxiv.org/abs/2502.07776>), detected cache sharing across users at 7 of the 17
  API providers audited: a cache hit returns faster, so response timing can reveal that
  someone else sent the same prefix. On Anthropic the scope is workspace or organization
  depending on the platform (`finops-anthropic.md`, "Modifiers")
- Routing and caching interact: provider prompt caches are local to the provider and
  often to the serving path, so a request routed to a different model or vendor misses
  the cache it would otherwise have hit. Measure the two levers together, not separately
- Report a cache **hit ratio** (bounded, 0-100%), not a reuse multiple. Bounded ratios
  compose across teams; a reuse multiple in the hundreds of thousands means nothing
  to a reader

**Architecture hygiene:**
- Not every feature needs AI - use deterministic code or standard APIs when they are
  sufficient. A weather API call costs a fraction of a cent. An LLM call to answer
  "what is the weather today?" is waste.
- Audit for zombie features: AI systems still running at full cost after usage has dropped
- Review agentic retry logic - retries multiply token consumption silently

**Model parameters:**
The following inference parameters directly affect output length and therefore cost:
- `temperature` - higher values produce longer, more varied outputs
- `top_p` / `top_k` - affect output distribution and length
- `max_tokens` - the first cost guardrail to set; always set it

#### Token engineering - the input/output optimisation menu

Per-token, input is roughly 4-8x cheaper than output (5x across Anthropic's line, 4-8x
across OpenAI's, as of September 2026). That price signal misleads:
**in multi-turn conversations and agent loops, the entire history is re-billed as
input on every turn.** Input token spend compounds quadratically with conversation
length and routinely dominates. Optimise both sides.

**Input side - before the request:**

| Lever | Mechanism | Impact |
|---|---|---|
| Lexical pre-filtering | Strip filler ("please", greetings, niceties) via rules before the call | Small per-call, large at fleet scale |
| Prompt compression | Automated compression (e.g. LLMLingua) removes low-information tokens | Workload-dependent; rewriting a cached prefix (system prompt, tool definitions) forfeits cache reads, so compress only the uncached part and compare the total bill before and after |
| Small-model preprocessing | Cheap model (Haiku-class) condenses input before the expensive model sees it | Pays when big-model rates dominate |

**Input side - during the conversation:**

- **Rolling context window** - keep only the last N turns (cheap, loses long context)
- **Selective history pruning** - drop niceties, resolved clarifications, dead ends
- **Summarisation checkpoints** - compress history into a summary near context limits
- **Minimum viable context (MVC)** - one file, not the repository; one document, not
  the corpus. Context selection is a cost decision, not just a quality decision.
- **RAG retrieval precision** - broad-match retrieval stuffs marginally relevant
  fragments into every prompt; tune top-k and relevance thresholds
- **Images in the history** - on Claude an image costs about one visual token per
  28 x 28 pixel patch, capped by the model's resolution tier, and like any input it is
  billed again on every turn it stays in the history. The high-resolution tier
  (Claude 4.7 and later) can use up to about three times the visual tokens of the
  standard tier for the same image, so downsample when that fidelity is not needed
  ([vision, resolution and token cost](https://platform.claude.com/docs/en/build-with-claude/vision),
  read 22 October 2026). Referencing an image by Files API `file_id` keeps the request
  payload small; it does not remove its tokens

**The multilingual token tax:**

Tokenizers fragment non-English text into more tokens per unit of meaning - the
same conversation costs materially more in some languages. For multilingual
deployments:

- Include language mix in cost-per-task baselines and forecasts; a rollout to new
  geographies raises unit cost with zero functional change
- Compare tokenizer efficiency across candidate models for the dominant languages
  (it varies by model family and by generation: see the tokenizer note in
  `finops-anthropic.md`)
- On Vertex AI, character-based pricing can be cheaper for verbose target languages
  (see `finops-vertexai.md`)

**Format and schema (agent-to-agent traffic):**

- Minifying JSON (strip whitespace/newlines) between agents: 30-50% token reduction
  (AWS-reported) with zero information loss
- CSV instead of JSON where structure allows: ~30-40% fewer tokens (indicative; the
  saving is the repeated keys)
- Constrain inter-agent outputs to the minimum schema (a number, a label) - verbose
  prose between agents is pure waste and degrades downstream parsing

**Output side:**

- `max_tokens` remains the blunt guardrail (see "Model parameters" above)
- **System-prompt output constraints** are the better lever: instructing the model to
  answer only what is asked, in a fixed format. AWS session demo (Nova): same
  question, output dropped 400 → 90 tokens, latency 6s → 1.3s, ~75% cheaper per call.
- Few-shot examples anchor output format and length
- **Reasoning/chain-of-thought only where justified** (compliance, high-stakes
  accuracy) - reasoning tokens are output tokens; disable or pick non-reasoning
  models for routine tasks. Where reasoning cannot be disabled (Claude Fable and
  Mythos 5 and later, Opus 5.5 and 5.6, Sonnet 5.6), the lever is the effort level: `finops-anthropic.md`, "Modifiers"
- **Task decomposition** - route sub-tasks to smaller models; reserve the large model
  for synthesis (this is the supervisor/worker agentic pattern priced correctly)

### Phase 4: Govern

**Budget guardrails:**
- Set spending limits at the feature level, not just the account level
- Anomaly alerts should trigger within minutes, not surface on the monthly bill
- Define thresholds that require review before spend, not after
- Where the platform offers native token-budget enforcement, use it as a proactive
  guardrail rather than relying on alerts alone. Since 31 August 2026, BigQuery
  again supports daily token quotas for its generative AI functions (AI.GENERATE_TEXT
  and the other Gemini-based inference functions), per project and per user; the
  defaults are high, so the control is the stricter override you set - a GCP-native
  example of token budget enforcement that complements budget alerts and anomaly
  detection (see `finops-gcp.md`).
- A provider's usage tier is a ceiling, not a budget. Since 6 October 2026, OpenAI
  has three paid API usage tiers, Build, Launch and Grow, beside Free. An organisation
  moves up automatically once its total credit purchases reach $5, $100 and $500
  respectively; the old rule's days-since-first-payment condition is gone. Each tier
  carries a monthly usage limit ($500, $5,000 and $200,000 a month) and generally
  higher rate limits. Two consequences: buying credits raises the ceiling with no
  approval step, and at Grow the ceiling sits far above most single workloads. The
  usage limit is separate from the spend limits the customer sets, so set those per
  project; a hard spend limit returns HTTP 429. Rate limits also move with the tier,
  so a load test run before a top-up can understate the throughput available after
  it. Thresholds as published on 6 October 2026:
  [changelog](https://developers.openai.com/api/docs/changelog),
  [usage tiers](https://developers.openai.com/api/docs/guides/rate-limits).

**Governance policies to establish:**
- Require AI cost estimates (COGS modelling) before feature deployment
- Mandate application-layer metadata tagging as a development standard
- Establish a model approval process - preventing shadow AI through procurement
  controls is more effective than prohibition after the fact
- Define escalation paths when unit economics deteriorate

**Shadow AI:**
Surveys of shadow AI put the share of employee AI tool usage that never appears in
corporate billing systems as high as 90%; treat that as an estimate, not a measurement.
The unseen usage runs through personal subscriptions, departmental cards, or free-tier
accounts that bypass procurement. Shadow AI is not only a governance issue - it
removes the spend from cost attribution and from any forecast.

Detection approach:
- Audit for marketplace subscriptions (AWS, Azure, GCP) that may not appear in
  centralized cost management tools
- Review expense reports for recurring SaaS charges from known AI vendors
- Survey teams on tools in active use before assuming billing systems are complete

---

## The five AI cost anti-patterns

These patterns generate significant financial impact within hours, but remain invisible
to monthly dashboards until the bill arrives.

### 1. Zombie AI features
A feature loses adoption but continues processing in the background - pre-processing
documents, indexing content, maintaining persistent connections, or retrying failed calls.
Cost persists while value delivered collapses.

*Real example (figures illustrative, February 2026):* An AI summarization feature was used heavily at
launch, then dropped to fewer than 5 active users per day. The feature continued
pre-processing every uploaded document regardless of whether a summary was requested -
2.8M tokens/month, $1,400. Actual value delivered: negligible.

*Detection signal:* Token consumption stable or rising while active user sessions decline.

### 2. Technology churn debt
Each AI provider or framework migration leaves behind infrastructure that continues
incurring charges: API keys, Lambda functions, S3 buckets, committed capacity reservations.
In organisations running 3 or more AI providers at once, a working estimate is that
30-40% of AI spend supports abandoned experiments rather than production features;
indicative, not a benchmark, so measure it in the estate.

*Detection signal:* Active resources in accounts or regions with no recent deployments;
committed capacity with low utilization.

### 3. Agentic loops
AI agents calling other agents create multiplicative cost patterns. Retry logic, recursive
calls, validation loops, or agents that invoke themselves multiply token consumption by
anywhere from 5x to 50x per user request (an indicative range; the real multiplier is
whatever the retry policy allows). This compounds when agents interact with SaaS APIs
that charge per query - each retry or validation loop triggers additional SaaS charges
alongside model costs.

*Real example (figures illustrative, February 2026):* A sales intelligence agent validated its own output
with a second API call. When validation failed, it retried the full sequence. A single user
query generated 47 API calls, about $2.30 per query where a single call would have cost
$0.05. At 12,000 queries/month: $27,600 in unintended cost. When
the same agent began querying Salesforce data, per-query charges added another $18,000/month
that appeared in the SaaS bill, not the AI infrastructure budget.

*Detection signal:* Average tokens per request significantly above design estimate; high
variance in cost per session; cost growing faster than user volume; unexpected increases
in SaaS API usage charges.

### 4. Data egress in AI pipelines
RAG systems that store data in one region, generate embeddings in another, and run
inference in a third create multi-directional transfer costs invisible in model-level
reporting. For high-volume applications, data movement can reach 15-25% of total
AI costs (a working estimate; verify in the estate's transfer lines).

*Detection signal:* S3 or network costs rising in proportion with AI feature usage;
cross-region data transfer appearing in billing without a clear infrastructure change.

### 5. Negative unit economics at scale
A feature appears viable at low volume. Each interaction loses money, but losses are
small and unnoticed. As adoption grows, the scale-up accelerates the loss.

*Real example (figures illustrative, February 2026):* An AI-powered search feature was included in a
standard $15/user/month subscription. Power users performed 220 searches/month at $0.08
each - $17.60 in AI costs per user, against $15 in subscription revenue, before any other
cost of serving the account. Break-even sat at roughly 187 searches/month, and the users
who adopted the feature most were exactly the ones above it. Feature adoption growth
increased losses, not margins.

*Detection signal:* AI costs growing proportionally with user adoption; unit margin
declining as volume increases.

---

## AI cost readiness assessment

Use this to diagnose an organisation's current state before recommending solutions.

**Visibility (prerequisite - assess first):**
- [ ] Token counts captured per feature, not just per account or model
- [ ] Request-level cost attribution with application metadata at invocation time
- [ ] Cost data available within minutes, not 24-48 hours

**Unit economics:**
- [ ] Cost per unit defined and tracked (conversation / task / document)
- [ ] Unit cost trend tracked weekly
- [ ] Value metric defined and measured alongside cost metric

**Optimization:**
- [ ] Model selection reviewed per use case (not defaulting to largest model)
- [ ] Maximum token limits set on all model calls
- [ ] System prompts and repeated context cached where provider supports it

**Governance:**
- [ ] AI COGS estimated before feature deployment
- [ ] Budget alerts configured at feature level
- [ ] Process exists to detect and decommission zombie features
- [ ] Shadow AI audit conducted in last 12 months
- [ ] SaaS API query costs included in agent budget planning
- [ ] Monitoring for agent-driven SaaS consumption spikes

**Scoring:**
- 0-4 ✓: Crawl - start with visibility. Nothing else is meaningful without it.
- 5-8 ✓: Walk - focus on unit economics and model optimisation.
- 9-14 ✓: Run - focus on governance automation and agentic FinOps patterns.

---

## Agentic FinOps

Agentic systems (true agents that decide at run time what to call, in what order,
and for how long) introduce cost patterns a static budget cannot anticipate:
unbounded per-task cost, refinement-heavy token anatomy, multi-model-per-run
attribution, cost-safe architecture patterns, and a new agent-initiated payment
surface (x402 / MPP wallets). That material now lives in its own reference:

- `finops-agentic.md` - workflow vs pipeline vs true agent cost behaviour, agentic
  cost anatomy, the three architectural pillars for cost-safe agents, and
  agent-initiated payments (x402 / MPP).

The five anti-patterns above (including agentic loops) and the Phase 2
unit-economics model still apply; `finops-agentic.md` extends them for
runtime-autonomous agents.

---

> Sources: FinOps Foundation (State of FinOps 2026), OptimNow methodology.

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
