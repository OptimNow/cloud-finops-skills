---
name: cloud-finops
description: >
  Answers the questions people ask about technology spend: why a cloud bill rose and
  what drove it; whether a reservation, savings plan or one- or three-year commitment is
  worth it and how much to commit; what an AI workload, agent or model API will cost and
  how to lower token spend; where the waste is (idle VMs, NAT gateways, snapshots,
  over-provisioned clusters); how to split shared costs between teams; how to report
  spend and forecasts to finance. Load it too before reading, cleaning up or deleting
  resources in a cloud account through a connector. Covers AWS (EC2, Bedrock,
  SageMaker, Savings Plans, CUR), Azure (reservations, AHB, OpenAI PTUs), Google Cloud
  (Vertex AI, BigQuery), OCI, on-prem; Anthropic and open-weight model APIs,
  self-hosted inference, GPUs; Kubernetes; Databricks, Snowflake, Fabric; SaaS, ITAM,
  shadow IT, AI coding tools (Copilot, Cursor, Claude Code); tagging, allocation,
  showback, chargeback, anomalies, KPIs, rightsizing, M&A, GreenOps (carbon, CSRD).
  Built by OptimNow.
---

# FinOps - Expert Guidance

> Built by OptimNow from hands-on enterprise FinOps delivery.

---

## How to use this skill

This skill covers cloud, AI, SaaS, and adjacent technology spend domains. Apply the
OptimNow lens to every answer: diagnose before prescribing, connect cost to value,
recommend progressively. Then load the domain reference(s) matching the query. Load
`references/optimnow-methodology.md` in full only for strategy, engagement-design, or
methodology questions - not for routine billing-mechanics queries.

### Domain routing

Extended library: references the Claude plugin does not bundle. For a file a row or a
guide names that `references/` lacks, read `extended-library.md` beside this file: it
indexes every catalogue pattern and says how to fetch the file (the cloud-finops MCP,
else GitHub). Failing both, say so.

| Query topic | Load reference |
|---|---|
| OptimNow methodology, engagement approach, four pillars, FinOps strategy design, practice positioning | `references/optimnow-methodology.md` |
| AI costs, LLM inference, token economics, agentic cost patterns, AI ROI, AI cost allocation, GPU cost attribution, GPU telemetry, DCGM metrics, "GPU utilization is misleading", tensor core activity, GPU memory bandwidth, RAG harness costs | `references/finops-for-ai.md` |
| Agentic FinOps, true agents vs pipelines vs workflows, agentic cost anatomy, cost per completed task, cost per outcome (CPO), cost-safe agent architecture, agent-initiated payments, x402, MPP, agent wallets | `references/finops-agentic.md` |
| AI investment governance, AI Investment Council, stage gates, incremental funding, AI value management, AI practice operations, AI business case, quantifying AI business value, cost displacement vs revenue uplift vs retention vs premium monetisation, realisation rate, ROI sensitivity analysis, payback, break-even volume, total cost of AI (TCA), labour claims (capacity gain vs augmentation vs automation), booking AI value (spend removed vs spend avoided, capital freed), cost per outcome (CPO) | `references/finops-ai-value-management.md` |
| GenAI capacity planning, provisioned vs shared capacity, traffic shape, spillover, throughput units | `references/finops-genai-capacity.md` |
| Self-hosted vs managed AI inference, build vs buy LLM, vLLM, SGLang, llama.cpp, GPU rental, RunPod, CoreWeave, Lambda, GPU / inference vendor selection, hidden cost surface, ML-Ops maturity rubric, hybrid routing (LiteLLM, Portkey) | `references/finops-ai-self-hosted-vs-managed.md` |
| Open-weight model vendors on their own hosted APIs, DeepSeek, Qwen, Kimi, Moonshot, GLM, Z.ai, Chinese model APIs, open-weight pricing, time-based pricing, peak and off-peak token rates, vendor API vs third-party host channel choice, open-weight model licensing, GLM Coding Plan | `references/finops-open-weight-vendors.md` |
| AWS usage optimisation: EC2, container, Lambda and GPU rightsizing, Compute Optimizer, SageMaker operational FinOps, database cost drivers, CloudFront flat-rate plans, S3 Files | `references/finops-aws.md` |
| AWS billing data, CUR, Data Exports for FOCUS 1.2, Cost Explorer, Cost Anomaly Detection, cost allocation, Cost Categories, multi-org billing, AWS billing hierarchy, separate invoices per BU, Invoice Configuration, invoice units, Billing Conductor, pro forma billing, Cost Categories vs invoice, expensive IAM actions, cost-preventive SCPs, deny high-cost actions, sandbox account guardrails, AWS Budgets, AWS spend limits, AWS Settings projects, hard spend cap, early cost controls, AWS FinOps Agent, Extended Support audits | `references/finops-aws-billing.md` |
| AWS Savings Plans, Reserved Instances, Spot, commitment decision tree, commitment portfolio liquidity, phased purchasing, EDP discount order, Convertible RI exchange | `references/finops-aws-commitments.md` |
| AWS database commitments: Database Savings Plan, RDS, Aurora, DynamoDB, Redshift reservations | `references/finops-aws-commitments-databases.md` |
| AWS per-service inefficiency catalogue: compute (EC2, Lambda, EKS, ECS / Fargate, EMR, Athena, AppStream, WorkSpaces); storage (S3, EBS, EFS, snapshots, Backup); databases (RDS cost strategy, Aurora, DynamoDB, ElastiCache, OpenSearch); networking (NAT, VPC endpoints, load balancers, cross-AZ, CloudFront, EIPs, Direct Connect flat rate); other (CloudWatch Logs, Config, CloudTrail, EventBridge, EDP double counting, Marketplace, WAF, GuardDuty) | Extended library: `finops-aws-patterns-compute.md`, `-storage.md`, `-databases.md`, `-networking.md`, `-other.md` |
| AWS Bedrock billing, Bedrock provisioned throughput, model unit pricing, Bedrock batch inference, Application Inference Profiles, Bedrock product attributes in Cost Explorer (model, provider, inference type), Bedrock model attributes in CUR 2.0, Bedrock Projects and Workspaces, prompt caching, IAM Principal Cost Allocation | `references/finops-bedrock.md` |
| Azure usage optimisation: compute rightsizing and Advisor calibration, 1 February 2027 price rise, Log Analytics cost control, AKS, networking cost | `references/finops-azure.md` |
| Azure storage, backup and databases: snapshots, blob and disk tiering, soft delete and versioning, Azure SQL, Flexible Server, Cosmos DB | `references/finops-azure-data.md` |
| Azure billing data: Cost Management and FOCUS exports, Retail Prices API, FinOps Toolkit and hubs, MCA billing scopes, cost allocation, tagging and Azure Policy, budgets, EA-to-MCA transition, Azure MCP servers for cost data | `references/finops-azure-billing.md` |
| Azure Reservations, Savings Plans, Azure Hybrid Benefit, AHB, Spot VMs, commitment decision tree, portfolio liquidity, 1 February 2027 exchange retirement, phased purchasing, MACC net discount, ACD, break-even | `references/finops-azure-commitments.md` |
| Azure commitment sizing, Advisor recommendation calibration and API | `references/finops-azure-commitments-sizing.md` |
| Azure database and storage commitments: SQL serverless not reservable, Savings Plan for Databases, Cosmos DB, Blob, ADLS Gen2, Files and Premium SSD disk reservations | `references/finops-azure-commitments-data.md` |
| Azure per-service inefficiency catalogue | Extended library: `finops-azure-patterns.md` |
| Azure OpenAI Service, Azure AI Foundry, PTU reservations, PTU utilisation, PTU vs pay-as-you-go break-even, locality constraint, GPT-4o, GPT-5 pricing, AOAI spillover, fine-tuning costs | `references/finops-azure-openai.md` |
| Anthropic billing, Claude API costs, Claude Code costs, Opus, Sonnet, Haiku pricing, Fast mode, prompt caching, Batch API, long-context pricing, Managed Agents | `references/finops-anthropic.md` |
| GCP billing, Compute Engine, BigQuery billing export, FOCUS export, Sustained Use Discounts, SUDs, Committed Use Discounts, CUDs, Flexible CUDs, Spot VMs, Cloud Carbon Footprint | `references/finops-gcp.md` |
| GCP inefficiency patterns: GKE, Cloud Run, GCS, BigQuery optimisation, Cloud SQL | Extended library: `finops-gcp-patterns.md` |
| GCP Vertex AI billing, Gemini Enterprise Agent Platform, Vertex provisioned throughput, Gemini pricing, AI Studio, Gemini Developer API, Flexible Savings Plans, FSP, Priority / Flex tiers, Vertex batch prediction, default PAYG spillover | `references/finops-vertexai.md` |
| Tagging strategy, naming conventions, IaC enforcement, MCP governance | `references/finops-tagging.md` |
| FinOps framework 2026, 4 domains, 22 capabilities including Executive Strategy Alignment, Usage Optimization, Architecting & Workload Placement, Sustainability, KPIs & Benchmarking, Governance Policy & Risk, Automation Tools & Services, maturity model, phases, personas, shift-left FinOps, prevention rate, shift-left enforcement ladder | `references/finops-framework.md` |
| Databricks clusters, jobs, Spark optimisation, Unity Catalog costs, allocation and governance, DBU executor attribution, DBCU commitments, Photon multiplier, serverless premium, amortised vs PAYG split, Azure VM RI vs DBU clarification | `references/finops-databricks.md` |
| Microsoft Fabric capacity FinOps, F-SKUs, Capacity Units, CU smoothing window, throttling, pause/resume, Fabric reservation (CU-based, 1 or 3 years), pause vs reservation, Pro/PPU to Fabric migration governance, Capacity Metrics app, shared-capacity allocation | `references/finops-fabric.md` |
| Snowflake warehouses, query optimisation, storage, credits, QUERY_ATTRIBUTION_HISTORY, Budgets, Cortex governance, Cortex AI usage views, CORTEX_AISQL_USAGE_HISTORY, Cortex Agents orchestration budget, Cortex Analyst per-message billing, resource monitor scope | `references/finops-snowflake.md` |
| AI coding tools, Grok Build (Cursor), Claude Code, Copilot, Devin Desktop (Windsurf) and Codex costs, seat + usage billing, BYOK coding agents, LiteLLM proxy | `references/finops-ai-dev-tools.md`; Copilot: `references/finops-github-copilot.md` |
| OCI compute, storage, networking optimisation, Cost Reports, FOCUS Reports, cost-tracking tags, Budgets, Universal Credits | Extended library: `finops-oci.md` |
| GreenOps, cloud carbon, sustainability, carbon-aware workloads | Extended library: `greenops-cloud-carbon.md` |
| SaaS management, licence optimisation, shadow IT, SaaS sprawl, renewal governance, SMP, SAM, Microsoft 365 Copilot Business usage billing, AI credit pricing, unlimited AI plans | `references/finops-sam.md` |
| ITAM, IT asset management, BYOL, BYOL vs licence-included, Software Assurance, licence mobility, marketplace channel governance, licence compliance, vendor negotiation, FinOps-ITAM collaboration, entitlement management, consumption-based SaaS overages | `references/finops-itam.md` |
| Cloud contract negotiation, enterprise agreement, EDP, PPA, Private Pricing, MACC, ACD, EA or MCA-E renewal, Google Cloud commitment, Minimum Commitment, Marketplace drawdown, migration credits (MAP, Azure Accelerate, RaMP), term sheet review, shortfall exposure | `references/finops-cloud-contracts.md` |
| Cost anomaly management, anomaly detection, masked anomalies, layered detection, threshold tuning, AWS Cost Anomaly Detection config, Azure anomaly detection, GCP Cost Anomaly Detection, new-region detection, security integration | `references/finops-anomaly-management.md` |
| FinOps KPIs, KPI portfolio by maturity, unit economics denominators, cost per customer / order / transaction, realised vs potential savings reporting, forecast variance, benchmarking (internal and external, data-quality caveats), executive reporting, CFO / CIO narrative, executive strategy alignment, maturity scorecard | `references/finops-kpis-benchmarking.md` |
| FinOps forecasting, forecast vs budget vs estimate, Forecast Accuracy Rate, Forecast Drift Rate, forecast variance bands by maturity, trend-based vs driver-based forecasts, rolling forecast, re-forecast cadence, living forecast, AI forecast scenarios (base, expected, aggressive), forecasting on amortised cost, forecast miss classification | `references/finops-forecasting.md` |
| Cost allocation methodology, showback, EffectiveCost vs BilledCost (FOCUS), amortised vs unblended (AWS legacy), blended-cost trap, defensible allocation keys, shared-services allocation (network, observability, security, ingress), InvoiceId reconciliation, unallocated spend signal, showback report design and routing | `references/finops-allocation-showback.md` |
| Chargeback, soft chargeback, hard chargeback, financial accountability, Finance and accounting prerequisites for chargeback, ERP readiness (SAP CO, Oracle, Workday, NetSuite), inter-BU P&L impact, CFO sponsorship, transfer pricing for intercompany cloud recharge, cross-border tax (VAT, withholding, permanent establishment, Pillar 2, GILTI / FDII / BEAT), SOX-equivalent controls, separate provider invoices per business unit, invoice units vs internal recharge, RI and Savings Plan credits in Billing Conductor pro forma, methodology dispute process, chargeback-revolt anti-pattern | `references/finops-chargeback.md` |
| FinOps practice operations, FinOps operating model, FinOps team structure (central, virtual, hub and spoke, distributed), FinOps champions, executive sponsor, RACI / responsibility matrix, steering committee, governance forums and meeting cadence, decision rights and escalation, how FinOps works with Engineering, Product, Finance, Procurement and Leadership, FinOps and ITFM / TBM, intersecting disciplines, allied personas, savings recognition handoff, chargeback design vs execution, pre-close forecast handoff, variance decomposition (price vs volume), shared identifiers / join keys with ITFM, AI cost classification at contract time | `references/finops-practice-operations.md` |
| Onboarding workloads, migration-time cost hygiene, intake gate, SecNumCloud placement, mandatory tags at go-live, 60-90 day forecast-then-commit rule, double-bubble cost (parallel-run source and target), migration cost estimate vs actuals, network-cost trap (data-centre to cloud), M&A integration patterns, divestiture and corporate separation (disposition tags, TSA costs, commitments that cannot be divided, optimisation debt), FOCUS-during-migration, architecture review integration, post-migration FinOps owner | `references/finops-onboarding-workloads.md` |
| Kubernetes FinOps, K8s cost allocation, OpenCost, Kubecost, GKE Cost Allocation, EKS Split Cost Allocation, AKS Cost Analysis, FOCUS-emitting K8s allocation, container rightsizing (VPA, p95/p99 with safety margins), node-level autoscaling (Karpenter, Cluster Autoscaler), Pod Disruption Budgets, Spot diversification, idle node cost, node efficiency KPI | `references/finops-kubernetes.md` |
| On-premises and hybrid FinOps, data centre internal bill, private capacity chargeback, service owners and meters, internal rate card in practice, CPU and memory meter split, idle capacity line, peak-based internal pricing, on-premises usage ingestion, cost score instead of dollars, AWS Outposts billing, Azure Local per-core billing, Azure Arc pricing, Exadata Cloud@Customer term, VMware Cloud Foundation core licensing (16-core minimum), repatriation, cloud exit data transfer waivers, EU Data Act switching charges | Extended library: `finops-on-prem-hybrid.md` |
| FOCUS, FinOps Open Cost and Usage Specification, multi-cloud cost data normalisation, FOCUS versions 1.0 to 1.4, FOCUS export differences across AWS / Azure / GCP (Tags column shape, numeric precision, x_ provider columns, column drift under one version), billing data ingestion pipeline, pull-based ETL, workload identity federation for cost exports, month-end finalisation, invoice reconciliation datasets, correction handling, minimum viable FOCUS schema, parallel-run migration to FOCUS, FOCUS for SaaS vendors and on-premises sources, FOCUS in contracts and renewals, CID FOCUS dashboard, FinOps hubs | `references/finops-focus.md` |
| Waste detection playbooks, orphaned resources, idle resources, overprovisioned resources, commitment mismatches, schedule blindness, modernization opportunities, AI/ML inefficiency, egress / data transfer waste, cross-AZ egress cost, two-signal classification, classification confidence (obvious / likely / possible), realised vs potential savings, WasteLine appliance, OptimNow waste taxonomy | `references/finops-waste-detection-playbooks.md` |
| Named waste pattern (e.g. zombie NAT, snapshot sprawl, idle ELB, cross-AZ egress, orphan Azure disks, Log Analytics ingestion sprawl, idle GKE Autopilot, idle SageMaker endpoint, oversized GPU instance, agent-loop flat-line burn, expiring commitment without a renewal decision, expiring prepaid AI credits, unused Azure reservation, GCP CUD mismatch, S3 lifecycle gaps - incomplete multipart uploads, noncurrent version sprawl, cold data in Standard) | `playbooks/<slug>.md` (see `playbooks/README.md` for the full pattern list) |
| What changed recently, provider announcements, billing or pricing-rule changes this week or month, FinOps news, upcoming retirements, price changes and deadlines | Extended library: `finops-whats-new.md` (dated digest: say its as-of date, then open the guide a row names; earlier months: `finops-whats-new-earlier.md`) |
| What does model X / instance Y cost right now - a current price figure rather than a billing mechanic | Not a reference. Use a live pricing tool if one is connected in the session; otherwise point the user at a live source such as <https://optimtoken.optimnow.io>. A figure remembered from a reference file is illustrative and dated, not a current price. |
| Multi-domain query | Load all relevant references, synthesise |
| No row above matches the wording | Every reference and playbook carries a `questions:` list in its frontmatter, written the way users ask (English and French). Search it for the user's words, for example `grep -il "<two or three words from the question>" references/*.md playbooks/*.md`, and load the file whose question matches; with the cloud-finops MCP connected, `find_playbooks(query=<the question>)` or `find_references(query=...)` runs the same search |

### Reasoning sequence (apply to every response)

1. **Apply the OptimNow lens** - diagnose before prescribing, connect cost to value, recommend progressively (load `references/optimnow-methodology.md` in full only for strategy or engagement questions)
2. **Load** the domain reference(s) matching the query
3. **Diagnose before prescribing** - understand the organisation's current state before recommending
4. **Connect cost to value** - every recommendation should link spend to a business outcome
5. **Recommend progressively** - quick wins first, structural changes second
6. **Reference open-source FinOps tools** (FinOps Toolkit, OpenCost, Kubecost, Infracost, etc.) where they fit the problem
7. **Never quote an undated price** - see "Price figures" below
8. **Match the reader** - when the asker is a CTO, CIO, CFO or another executive, lead with the decision and its business impact in a few lines, keep billing mechanics to what that decision needs, and hand detection queries and provider detail to their team as an annex
9. **Read the user's account only through a tool they connected, and ask first** - this skill sees no account. When a tool in the session can read the user's cloud resources or cost data (a provider's connector, a FinOps platform's), offer to run the matching playbook's Detection step through it and wait for a yes; with no such tool, hand the query over. Before the first read, load "Running a detection through a connected account" in `references/finops-waste-detection-playbooks.md`. Never run a Fix step, even when asked to: hand its sequence over

---

## Price figures (apply whenever a number is quoted)

Billing **mechanics** are durable and are what these references are for. Price
**figures** are volatile and go stale here within weeks. Treat the two differently.

1. **Prefer a live source.** If a pricing tool is connected in the session, use it
   before quoting any token or instance price. If none is connected, point the user
   at a live source such as <https://optimtoken.optimnow.io>, or at the provider's
   own pricing page, rather than quoting from memory. Either way the figure carries
   its source and date (rule 2).
2. **Every figure carries its as-of date and source.** Write `$X per 1M input tokens
   (list price, <source>, <date>)`, not `$X per 1M input tokens`. A figure with no
   date cannot be used in a client deliverable.
3. **Figures inside these references are illustrative, not authoritative.** They exist
   to make a worked example concrete. The durable, quotable part is the *mechanics*:
   batch and cache-read multipliers, commitment term structure, the shape of a
   break-even calculation. Quote those with confidence; date the absolute numbers.
4. **Never interpolate.** If the live source has no figure for the model, SKU, or
   region asked about, say so. Do not derive one from a neighbouring model, a previous
   generation, or another region.
5. **When the tool returns provenance, read it before quoting.** The AI Pricing Hub
   tools return a `provenance` block. `tier: 1` means the figure was fetched live;
   `tier: 2` means it came from a dated static snapshot because the upstream was
   unreachable, and `provenance.notice` says so explicitly. `upstreamTimestamp` is the
   date to put next to a price; `eloAsOf` dates the quality scores, which move on a
   different cadence. A tier-2 figure is usable
   as a dated snapshot, never as a current price. On tier 2 the compute catalogue is
   also a subset with no region dimension, so a region filter silently does not apply
   and an empty result can mean degraded data rather than no match - say which.
6. **A figure quoted from an OptimToken guide has a live copy.** Some references quote
   a guide figure with the day it was read ("measured on the 2026-10-25 OptimToken
   catalogue") and name the guide's slug. When the cloud-finops MCP is connected,
   `get_live_figures(<slug>)` is the live source for that figure: quote the current
   value with the `snapshotDate` it returns, and say whether it is a median or a range.
   Without the MCP, the reference gives the guide's `figures.json` link. If the call
   fails, the dated figure in the reference stands, quoted with its date.

---

## Core FinOps principles (always apply)
<!-- fp:37b46c22605776cb -->

These six principles from the FinOps Foundation (2026 framework) underpin every recommendation:

1. Teams need to collaborate
2. Business value drives technology decisions
3. Everyone takes ownership for their technology usage
4. FinOps data should be accessible, timely, and accurate
5. FinOps should be enabled centrally
6. Take advantage of the variable cost model of the cloud and other technologies with similar consumption models

---

## The three phases (Inform → Optimize → Operate)

FinOps is an iterative cycle, not a linear progression: Inform (visibility, allocation,
anomaly detection), Optimize (commitment discounts, rightsizing, unit economics),
Operate (governance and automation embedded in engineering and finance workflows).
See `references/finops-framework.md` for the full phase model.

---

## Maturity model quick reference

| Indicator | Crawl | Walk | Run |
|---|---|---|---|
| Cost allocation | <50% allocated | ~80% allocated | 90%+ allocated |
| Commitment coverage | Ad hoc | 70% target | 80%+ with automation |
| Anomaly detection | Manual, monthly | Automated alerts | Real-time, ML-driven |
| Tagging compliance | <60% | ~80% | 90%+ with enforcement |
| FinOps cadence | Reactive | Weekly reviews | Continuous |
| Optimisation | One-off projects | Documented process | Self-executing policies |

Always assess maturity before recommending solutions. A Crawl organisation needs visibility
before optimisation. Recommending commitment discounts to a team with 40% cost allocation is
premature - they risk committing to waste.

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
