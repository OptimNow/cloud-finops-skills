---
name: finops-azure-openai
fcp_domain: "Optimize Usage & Cost"
fcp_capability: "Rate Optimization"
fcp_capabilities_secondary: ["Usage Optimization"]
fcp_phases: ["Optimize"]
fcp_personas_primary: ["FinOps Practitioner", "Engineering"]
fcp_personas_collaborating: ["Product", "Finance"]
fcp_maturity_entry: "Walk"
business_coverage: ["azure:ai:deep", "ai-platforms:ai:deep", "ai-platforms:bill:deep", "ai-platforms:commitments:deep", "ai-platforms:waste:deep", "ai-platforms:budget:partial"]
questions:
  - q: "Our Azure OpenAI PTU utilisation is under 40% at night. Should we drop back to pay-as-you-go?"
    section: "When PTUs make sense"
  - q: "How many PTUs do we need, and should we reserve them for a month or a year?"
    section: "Provisioned Throughput Units"
  - q: "How does Azure OpenAI spillover work and what does it cost us?"
    section: "Spillover mechanics"
  - q: "Why can we not see Azure OpenAI cost per deployment or per application in Cost Management?"
    section: "Cost visibility limitation"
  - q: "Should we put Azure API Management in front of Azure OpenAI to track cost per team?"
    section: "Azure API Management"
  - q: "Does Azure OpenAI spend count towards our MACC?"
    section: "Azure Hybrid Benefit and MACC"
  - q: "Is a regional Azure OpenAI deployment more expensive than a Data Zone one?"
    section: "Deployment Locality"
  - "Nos PTU Azure OpenAI sont sous-utilisées la nuit : faut-il repasser au paiement à l'usage ?"
---

# FinOps on Azure OpenAI Service

> Azure OpenAI Service-specific guidance covering the billing model, PTU (Provisioned
> Throughput Unit) reservations, standard token pricing, spillover mechanics, cost
> allocation, and governance. Covers the PTU pool model, unallocated capacity waste,
> model deployment management, and cost visibility within Azure Cost Management.
>
> Distilled from: "Navigating GenAI Capacity Options" - FinOps Foundation GenAI Working Group, 2025/2026;
> and "FinOps for AI: Managing LLM Costs in Azure OpenAI" - PointFive, 2025.
> See also: `finops-genai-capacity.md` for cross-provider capacity concepts.
> See also: `finops-azure.md` for general Azure FinOps guidance.

---

## Azure OpenAI Service billing model overview

Azure OpenAI Service (AOAI) provides access to OpenAI models (GPT-4o, GPT-4.1, GPT-5,
o-series reasoning models, DALL-E, Whisper, and others) through Azure's infrastructure.
It is separate from OpenAI's direct API - billing, compliance, and capacity management
are handled through Azure.

### Billing dimensions

| Dimension | Description |
|---|---|
| Input tokens | Tokens in the prompt, including system prompt and context |
| Output tokens | Tokens generated in the response |
| Cached input tokens | Input tokens served from prompt cache (discounted rate) |
| Model choice | Each model has its own per-token rate |
| Capacity model | Standard (PAYG) vs Provisioned Throughput Units (PTUs) |
| Batch deployment | Global Batch and Data Zone Batch: 50% below Global Standard for a 24-hour target turnaround, on a separate enqueued-token quota that leaves online quota untouched; a job past 24 hours keeps running until cancelled, and a cancelled job returns, and bills, the work already completed ([batch guide](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/batch), read 4 November 2026) |
| Fine-tuning | Training token charges + hosting charges for fine-tuned deployments |
| Image / audio | Billed in units (images per resolution, audio per second) - separate from tokens |
| Web grounding tools (Foundry Agent Service) | Web Search, Grounding with Bing Search and Grounding with Bing Custom Search are billed on top of model tokens. Bing grounding counts each tool call, and a run can make several (`finops-agentic.md`, "Web search and grounding tools - what the meter counts") |

**Key cost driver:** output tokens are billed at 4-8x the input rate on current
Azure OpenAI models, and the multiplier moves by generation rather than by model
size (as of 20 September 2026): GPT-4.1, GPT-4o and the o-series at 4x; GPT-5
through GPT-5.3 at 8x, from nano to Pro; GPT-5.4 and later at 6x, dropping to 4.5x
in the long-context band. High output-ratio workloads carry disproportionately
higher costs, and the multiplier matters more than the headline input rate when you
size a workload - a migration from a 5.x model at 8x to a 5.4+ model at 6x changes
the economics of an output-heavy workload even where the input rate rises.

**Long-context band and Priority Processing stack on top.** On GPT-5.4 and later, a
request above the long-context threshold reprices at 2x input and 1.5x output.
Priority Processing, where offered, bills at 2x the standard rate on most GPT-5.x
models (1.75x on GPT-4.1, 2.5x on GPT-5.5) across input, cached input and output
(as of 20 September 2026). Decide who may enable it and keep it out of batch jobs
and CI - the same control problem as Google's Priority tier (`finops-vertexai.md`)
and Anthropic's service tiers (`finops-anthropic.md`). Source:
https://azure.microsoft.com/en-us/pricing/details/cognitive-services/openai-service/

### Deployment Locality

Deployment locality controls where data is processed and stored. The choice affects
performance, compliance posture, and cost.

| Locality option | Description | Cost vs. Global |
|---|---|---|
| **Global** | Traffic routed across regions for best availability and throughput | Lowest |
| **Data Zone (US or EU)** | Processing within all regions of a chosen zone (e.g., all EU regions) | +10% on standard token rates (as of 20 September 2026) |
| **Regional** | Processing and storage within a single Azure region (e.g., Germany, Australia) | Set per region, on standard token rates: +10% in East US 2, +21% in Sweden Central, Germany West Central, France Central and UK South, +32% in West Europe (Retail Prices API `regnl` meters, 18 November 2026; a few older model versions stay at +10%). Provisioned (PTU) hourly rates run materially higher - verify per model |

**Key trade-offs:**
- Global deployment offers the best performance and lowest cost but provides no data
  residency guarantees
- Data Zone deployment balances compliance and throughput - suited for EU data
  sovereignty requirements without the throughput penalty of single-region
- Regional deployment is the strictest option; suitable for regulated industries
  requiring single-region data residency, but performance is lower
- **Data residency has a visible price, and only the zone price is uniform.** The Data
  Zone premium is a flat 10% over Global across the model list, and Google applies the
  same 10% to non-global Gemini endpoints since 1 July 2026 (`finops-vertexai.md`).
  Regional adds a per-region uplift: in the European regions above it costs two to
  three times the Data Zone premium, so where an EU Data Zone meets the residency
  requirement it is the cheaper in-region option. Before pricing a single-region
  deployment, read that region's `regnl` meters in the
  [Retail Prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices)
  (service `Foundry Models`), and put the figure in front of whoever is asking for
  residency.
- **Price internal cost at the meter of the deployment type in use.** A gateway or
  chargeback rate card that carries the Global price under-charges a Data Zone or
  Regional deployment by its premium, and the gap shows up only when the ledger is
  reconciled against the invoice (`finops-for-ai.md`, "Reconcile the gateway ledger
  against the invoice").

Locality adds a cost premium beyond the base token rate. Always confirm your
compliance requirements before defaulting to a more restrictive (and more expensive)
locality option.

---

## Model pricing reference

### Standard (pay-as-you-go) pricing

Standard pricing is per-million tokens, billed per API call. No upfront commitment.

| Model | Relative cost tier | Notes |
|---|---|---|
| GPT-4o mini | Low | High-volume, cost-sensitive workloads |
| GPT-4.1 mini | Low | Lightweight tasks, classification |
| GPT-4o | Mid | General purpose, balanced capability/cost |
| GPT-4.1 | Mid | Updated GPT-4 generation |
| GPT-5 | High | Complex reasoning, frontier capability |
| o3-mini | Mid | Reasoning model, cost-optimised |
| o3 | High | Full reasoning model |

The rate *structure* is what to plan against - the multipliers below have been stable
while the absolute rates have not (structure as of August 2026):

| Model | Cached input vs standard input | Output vs standard input |
|---|---|---|
| GPT-5 | 0.1x (90% discount) | 8x |
| GPT-4.1 | 0.25x (75% discount) | 4x |
| GPT-5.6 family | 0.1x read, **1.25x cache write** (as of 20 September 2026) | 6x |

For the current absolute rates, use the Azure pricing documentation or a live pricing
tool (<https://optimtoken.optimnow.io>) rather than a figure remembered from this file.

### Provisioned vs standard pricing - hourly PTU vs reservation-discounted PTU

The PTU economics are model-specific and have **three distinct price points** to
keep separate:

1. **Standard (PAYG)** - per-token rate, no capacity commitment.
2. **Hourly PTU (no reservation)** - dedicated capacity priced per PTU-hour. This is
   the price comparison most often quoted; for some models, hourly PTU at 100%
   utilisation is more expensive than the equivalent PAYG token spend, which is why
   provisioned capacity at this price point is mainly a performance and SLA purchase.
3. **PTU + Reservation** - committing to PTU capacity for **1 month or 1 year**
   via an Azure reservation produces meaningful discounts off the hourly PTU rate
   (no 3-year PTU reservation exists, unlike classic Azure compute reservations).
   Microsoft's current docs frame reservations as "considerable discounts" on
   provisioned throughput, with many consistent workloads finding reserved PTU a
   better value than hourly PTU or PAYG.

**Practical implication:** "Is provisioned cheaper?" is the wrong framing. The right
framing is "Is PTU + reservation, at the customer's actual utilisation curve, cheaper
than PAYG?" Run the comparison against the reservation-discounted PTU rate, not the
hourly PTU rate, before concluding provisioned is uneconomic.

**Reservation locality constraint.** PTU reservations are purchased by **deployment
locality (Global / Data Zone / Regional)** and are **not exchangeable across
localities**. A Global PTU reservation cannot serve a Data Zone deployment. Before
purchasing, confirm which locality the deployment will use - the wrong locality
means the reservation is stranded.

Sources: https://learn.microsoft.com/en-us/azure/cost-management-billing/reservations/azure-openai, https://learn.microsoft.com/en-us/azure/ai-services/openai/how-to/provisioned-throughput-onboarding

---

## Provisioned Throughput Units (PTUs)

### How the PTU model works

Azure OpenAI Service - increasingly framed by Microsoft under the **Azure AI Foundry
/ Microsoft Foundry Models** umbrella - uses a **pool-based capacity model**. You
purchase a block of PTUs (hourly) or commit via reservation, then deploy models
against that capacity. PTUs are model-flexible at deploy time within the **same
locality** (Global / Data Zone / Regional), but **reservations are not exchangeable
across localities** - a Global PTU reservation cannot serve a Data Zone deployment
or vice versa. Lock in the locality before purchasing the reservation.

You then **deploy models against that pool**, assigning a number of PTUs to each deployment.
Different models have different PTU minimums to operate effectively, with larger models
requiring more PTUs.

**Example:**
- Reserve 500 PTUs
- Deploy: 100 PTUs → GPT-4o, 50 PTUs → GPT-4.1 mini
- Remaining 350 PTUs: unallocated (waste) unless assigned to additional deployments

### Key characteristics

- **Full model flexibility:** when a new model is released, retire the old deployment
  and reassign its PTUs to the new model - no new reservation required
- **Decoupled reservation and deployment:** a PTU reservation does not guarantee that
  model capacity will be available for your chosen model
- **Spillover available, but opt-in:** overflow traffic can route to a standard
  (PAYG) deployment instead of returning HTTP 429 - it must be configured
  (`spilloverDeploymentName` on the deployment, or the `x-ms-spillover-deployment`
  request header) and requires a matching standard deployment of the same
  model/version in the same resource
- **Two waste types:** idle allocated capacity (PTUs assigned but underutilised) and
  unallocated capacity (PTUs reserved but not assigned to any deployment)

### PTU deployment guidance from Azure

Azure recommends: **deploy models first, then make the reservation**. This validates
model availability before committing spend. For existing reservations, switching models
requires waiting for capacity availability, which can leave PTUs unallocated and paid
for during the wait.

### When PTUs make sense on Azure OpenAI

| Condition | Recommendation |
|---|---|
| Consistent 24/7 workload, latency-sensitive | Strong candidate |
| Frequent model updates expected | PTU flexibility is the key advantage here |
| Data privacy / PII requirement | Not a PTU differentiator - Azure excludes prompts/completions from foundation-model training on **all** deployment types, standard included. The PTU privacy argument is isolation and predictable latency, not training exclusion |
| Bursty traffic with spillover tolerance | Acceptable - spillover is available once configured |
| Cost reduction as primary goal | Caution - run the break-even against the reservation-discounted rate for your model and utilisation curve. Microsoft prices PTUs in $/PTU/hour only; any $/MTok "provisioned premium" figure you encounter is a derived estimate, not a published rate |

### PTU governance checklist

- [ ] Deploy models first - validate capacity availability before purchasing reservation
- [ ] Calculate break-even utilisation for each model (provisioned ÷ standard per-token rate)
- [ ] Load-test to validate effective throughput against your actual token mix
- [ ] Monitor unallocated PTUs - set alerts when PTUs are reserved but undeployed
- [ ] Monitor allocated PTU utilisation - target >80%
- [ ] Define spillover policy: what percentage of requests can route to PAYG within SLA?
- [ ] Set spending alerts on PAYG spillover costs (variable component of a provisioned setup); a Foundry cost control (preview) can also block requests at a budget, see "Azure Cost Management integration"
- [ ] Apply existing Azure EA discounts - verify they apply to PTU reservations

---

## Spillover mechanics

Azure offers native spillover for GenAI capacity - as does GCP Vertex AI, where
Provisioned Throughput overage spills to pay-as-you-go **by default**. Azure's
spillover is opt-in: it must be configured per deployment.

Once configured, when provisioned capacity is fully utilised, overflow requests route
to the designated standard PAYG deployment. Spillover triggers not only on capacity
exhaustion (429) but also on long-context requests (400) and server errors (500/503).
No HTTP 429 errors are returned to callers unless both provisioned and PAYG capacity
are exhausted.

**Native spillover or a gateway circuit breaker.** Native spillover needs a standard
deployment of the same model and version in the same Foundry resource, and it decides
request by request: every request tries the provisioned deployment first. A gateway
alternative (an API Management backend pool with priority groups and a circuit breaker
on the provisioned backend) can fail over across resources, regions or providers, but it
fails over per trip, not per request: once the breaker trips, every request goes to the
pay-as-you-go backend for the trip duration, and for the `Retry-After` period when the
rule accepts it (Microsoft notes an Azure OpenAI `Retry-After` can be as long as a day),
while the provisioned hours already paid for go unused. Size the trip duration against
that cost, and prefer native spillover where its prerequisites fit. Sources:
[spillover traffic management](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/spillover-traffic-management),
[API Management backends](https://learn.microsoft.com/en-us/azure/api-management/backends),
read 4 November 2026.

### Spillover cost implications

- Spillover requests are billed at standard PAYG rates - the variable component of your bill
- Spillover volume depends on traffic spikes relative to your PTU allocation
- Monitor spillover rate to determine whether PTU allocation needs adjustment

### Using spillover to right-size reservations

Spillover allows you to size PTU reservations for **average load**, not peak load.
This is equivalent to the Savings Plan / CUD approach in traditional cloud:
- Set a coverage target (e.g., 70-80% of requests served by PTUs)
- Let spillover handle peaks at PAYG rates
- Adjust PTU allocation over time as traffic patterns evolve

---

## Cost visibility and allocation

### Azure Cost Management integration

Azure OpenAI Service costs appear in Azure Cost Management under the
`Cognitive Services` or `Azure OpenAI` service namespace depending on resource type.

Key filtering dimensions:
- Resource name (OpenAI resource / deployment)
- Meter name (Standard tokens, PTU reservation, fine-tuning)
- Subscription / Resource Group
- Tags

**Limitation:** native Cost Management does not provide token-level granularity per
request. For unit economics, combine billing data with Azure Monitor metrics or
application-level instrumentation.

**A native hard stop, in public preview since 24 November 2026.** A Cost Management
budget alerts after the cost is recorded; it does not refuse a request. A Microsoft
Foundry cost control sets a spending or token budget on a Foundry resource or project,
for all usage or filtered by project, model deployment, agent or hosted agent session,
reset daily, weekly or monthly. At each threshold it sends an alert through Azure Event
Grid or blocks new requests, which then return 429 with the header
`x-ms-budget-cause: budget_exceeded` until the next reset or a higher budget: handle
that header separately from a rate-limit 429, or a retry loop keeps retrying against a
spent budget. It counts usage as requests run, so it acts before the cost appears in Cost Management. Three
limits: during the preview it supports Azure OpenAI model deployments only; spending
totals are estimates and are not reconciled with the Azure bill; and the request that
crosses a threshold still completes, so usage ends slightly above it. Set the blocking
threshold with a margin, and keep Cost Management for reconciliation and chargeback
([Azure Updates](https://azure.microsoft.com/updates?id=581323),
[cost controls overview](https://learn.microsoft.com/azure/foundry/concepts/cost-controls),
read 28 November 2026).

### Tagging strategy for Azure OpenAI

Azure OpenAI resources support standard Azure resource tags, applied at the resource
level. Cost analysis can then go below the resource: it splits a Foundry resource's cost
across model deployments (Costs by resource, with deployment tags as a filter), and, in
preview, attributes usage to Foundry projects through a project tag applied
automatically to Models sold by Azure, Azure OpenAI included. Project attribution does
not yet cover models sold through Azure Marketplace, Claude included. Since October 2026,
CCU-billed Claude charges sit on the Foundry resource (`Microsoft.CognitiveServices/accounts`)
rather than under SaaS, carry that resource's tags and break down by model and usage type
(input, output, cache), so review exports and chargeback rules keyed on `ResourceId`; older
per-model Claude deployments keep their old shape until redeployed (billing mechanics in
`finops-anthropic.md`, "Provider strategy"). Sources:
<https://learn.microsoft.com/en-us/azure/foundry/concepts/manage-costs> (updated 22 October
2026), <https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models-billing>
(updated 27 October 2026).

**Recommended allocation approach:**

| Allocation need | Method |
|---|---|
| Team / product attribution | Separate resource groups or subscriptions per team |
| Environment separation | Separate subscriptions (prod/dev/staging) |
| Workload-level unit economics | Application instrumentation + Azure Monitor |
| PTU allocation tracking | Deployment-level monitoring in Azure OpenAI Studio |

### Cost visibility limitation: account vs. deployment level

Azure OpenAI has two resource types: **accounts** (administrative units, analogous to
clusters) and **deployments** (individual model endpoints that applications call).
Configuration and usage live at the deployment level. Native billing aggregates costs
to the account level.

This creates a structural visibility gap:

- If multiple applications share one deployment, native billing cannot attribute
  costs by application. Separate deployments (or Foundry projects, in preview) can now
  be split in Cost analysis, but per-application or per-feature cost on a shared
  deployment still needs application instrumentation
- Native Cost Management shows what was spent, but not which application or
  workflow drove the spend
- Without deployment-level or application-level attribution, optimisation and
  capacity planning remain reactive: teams discover inefficiency only after the
  bill arrives

**Implication for FinOps:** native Azure Cost Management data is necessary but not
sufficient for AI FinOps. Supplement it with Azure Monitor metrics and
application-level instrumentation (logging token counts per request, per feature,
per use case) to build the cost attribution layer that billing alone cannot provide.

**Allocation approaches, in order of rigor:**

1. Separate Azure OpenAI accounts per team or product (cleanest boundary)
2. Separate resource groups and subscriptions with mandatory tagging
3. Application-layer instrumentation logging token counts per request via Azure
   Monitor or custom middleware

For finer granularity - cost per user journey rather than per team - middleware logging
token counts and feature identifiers to Application Insights provides the additional layer.

**PTU unallocated capacity waste:** Provisioned Throughput Units are reserved at the
account level and allocated to deployments. Unallocated PTUs - reserved but not assigned
to any active deployment - generate cost with no associated output. Monitor PTU allocation
actively; this waste is invisible unless you build a dedicated utilisation view.

### Azure API Management as the AI gateway

When several applications share Azure OpenAI or Foundry deployments, Azure API
Management can sit in front of them and supply the per-consumer attribution and limits
that billing lacks. Three mechanics shape the cost design:

- **Attribute per user from the log, not the metric.** `llm-emit-token-metric` sends
  token counts to Application Insights with up to five custom dimensions, but API
  Management tracks at most 100 unique values per dimension and 1,000 active time series
  per metric namespace, and silently discards data past either limit. A per-user or
  per-tenant dimension therefore loses data once the population passes 100. Keep metrics
  for API- or team-level views, and do per-user chargeback from the gateway's language
  model log (`ApiManagementGatewayLlmLog` in Log Analytics), which records prompt,
  completion and total tokens and the model for each request. Logging the prompts and
  completions themselves is a separate opt-in that adds ingestion volume and puts
  sensitive text in the workspace; token counts alone are enough for chargeback.
  Messages over 32 KB are split across several rows that share a `CorrelationId`
  and carry a `SequenceNumber`, so aggregate per `CorrelationId` (for example the
  maximum of `TotalTokens`) before summing, or a long exchange can be counted more
  than once.
- **A token quota is a volume cap, not a budget.** `llm-token-limit` returns 429 above a
  per-minute rate and 403 above a quota set per hour, day, week, month or year, keyed by
  any expression (subscription, JWT claim, IP address). It counts prompt plus completion
  tokens only, so it does not weigh output against input, cached input or model price. It
  counts per gateway and does not aggregate across regional or workspace gateways, so
  traffic spread over N gateways can consume up to N times the configured quota, and
  concurrent requests can overshoot before responses arrive.
- **Streamed responses need usage reporting switched on.** Some OpenAI models return no
  token counts on streamed responses unless the request sets `include_usage` to true,
  and an interrupted stream leaves the count missing or wrong in both the metric and the
  log.

Two other gateway policies add charges of their own:

- **Semantic caching is not free.** `llm-semantic-cache-lookup` needs an Azure
  Managed Redis instance with the RediSearch module (enabled only when the cache is
  created) and an embeddings deployment: every lookup embeds the incoming prompt, so
  it bills an embeddings call on misses as well as hits, on top of the Redis
  instance. Partition entries with `vary-by` (user or subscription), or one
  consumer can receive another's cached answer; Microsoft warns that a
  `score-threshold` above 0.2 may lead to cache mismatches.
- **Content safety bills a second resource.** `llm-content-safety` sends prompts to
  a separate Azure AI Content Safety resource in 10,000-character windows and, when
  responses are checked, in 1,000-character windows by default. Content Safety bills
  per text record of up to 1,000 characters, so a full prompt window counts as ten
  records, and any `window-overlap-size` sends the overlapping characters twice.

The token policies cover the OpenAI Chat Completions and Responses APIs, the Anthropic
Messages API (v2 tiers only) and the Vertex AI API. Sources:
[llm-emit-token-metric](https://learn.microsoft.com/en-us/azure/api-management/llm-emit-token-metric-policy),
[llm-token-limit](https://learn.microsoft.com/en-us/azure/api-management/llm-token-limit-policy),
[logging for language model APIs](https://learn.microsoft.com/en-us/azure/api-management/api-management-howto-llm-logs),
read 4 November 2026;
[llm-semantic-cache-lookup](https://learn.microsoft.com/en-us/azure/api-management/llm-semantic-cache-lookup-policy),
[enable semantic caching](https://learn.microsoft.com/en-us/azure/api-management/azure-openai-enable-semantic-caching),
[llm-content-safety](https://learn.microsoft.com/en-us/azure/api-management/llm-content-safety-policy),
[Content Safety pricing](https://azure.microsoft.com/en-us/pricing/details/cognitive-services/content-safety/)
and the [ApiManagementGatewayLlmLog table](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/apimanagementgatewayllmlog),
read 5 November 2026.

### Azure Monitor metrics for Azure OpenAI

| Metric | Use |
|---|---|
| `TokenTransaction` | Input plus output token volume by model and deployment |
| `AzureOpenAIProvisionedManagedUtilizationV2` | PTU utilisation (a working target is above 80%); at 100% the deployment returns 429 |
| `AzureOpenAIRequests` | Request volume; split by `StatusCode` for error and throttling (429) rates, and by `IsSpillover` for the share served by spillover |
| `FoundryModelEstimatedCost` (preview) | Estimated USD cost per minute by deployment and `ProjectId`; an estimate, not a billed charge, and not exportable through diagnostic settings |

The generic Cognitive Services metrics (`SuccessfulCalls`, `TotalErrors`,
`BlockedCalls`, `Latency`) are marked "Do not use for Azure OpenAI service" on the
metrics reference; build error rates from `AzureOpenAIRequests` instead. Source:
[Supported metrics - Microsoft.CognitiveServices/accounts](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-cognitiveservices-accounts-metrics),
read 4 November 2026.

---

## Cost optimisation patterns

### Optimisation levers framework

LLM cost optimisation operates across four distinct levers. Address them in order  -
rate is the least impactful lever in isolation; model interaction often delivers the
highest ROI for the effort.

| Lever | Description | Example actions |
|---|---|---|
| **Rate** | Baseline pricing for model usage | Commitment discounts (PTU reservations, EA terms) |
| **Infrastructure configuration** | Deployment parameters affecting cost without changing model behaviour | Right-sizing PTU allocation, adjusting rate limits, deployment locality choice |
| **Model selection** | Choice of model type and version | Switching GPT-4o → GPT-4o mini for eligible tasks; o1 → o3 for reasoning workloads |
| **Model interaction** | How applications engage the model | Prompt optimisation, context truncation, caching |

### Model right-sizing and modernisation

- Define a quality benchmark for your specific task before selecting a model
- Test GPT-4o mini / GPT-4.1 mini before defaulting to GPT-4o or GPT-5
- Reasoning models (o3-mini vs o3) have significant cost differences - benchmark both
- Use the lowest-cost model that meets your quality threshold
- **Model modernisation is an optimisation lever in its own right:** newer models within
  the same capability tier are often faster and cheaper than the models they replace.
  Replacing o1 with o3 cut reasoning-workload cost by up to 80-90% on list rates when
  the PointFive analysis was written in 2025 (a derived figure; recompute from the
  current pricing page before quoting it). Treat model refresh as a recurring FinOps
  activity, not a one-time migration.
- Scan deployments periodically for outdated models - paying a higher per-token rate
  for a superseded model generation is pure waste

### Prompt caching

Azure OpenAI supports prompt caching. The cached-input discount is **model-dependent**,
not a flat rate: roughly 90% on GPT-5, 75% on
GPT-4.1, ~50% on GPT-4o, and up to 100% on Provisioned deployments. Effective for:
- Long, repeated system prompts
- RAG pipelines with consistent prefixes
- Multi-turn conversations with stable context

**From the GPT-5.6 family onwards, cache writes are billed** (verified 20 September
2026). Models before GPT-5.6 do not charge to write to the cache; on GPT-5.6 and later,
a cache write bills at **1.25x the input rate**, against a read at 0.1x. Caching on
Azure OpenAI is no longer a lever with no downside - it is now the same shape as
Anthropic and Bedrock prompt caching, and needs the same hit-rate discipline.

- **Break-even is one reuse.** Write once and read once costs 1.35x the input rate
  against 2x uncached, so any prefix that is read at least once inside its lifetime
  still wins. The loss case is the prefix that is written and never read: 25% more than
  not caching at all.
- **The default mode writes on every request.** `prompt_cache_options.mode` defaults to
  `implicit`, which places a breakpoint on the latest message of every request, so a
  workload with unique prompts of 1,024+ tokens pays the write premium continuously and
  gets nothing back. Setting the mode to `explicit` with no breakpoints disables caching
  and the write charge for that request; with breakpoints, only the marked prefixes are
  written. One-shot, unique-input workloads (bulk classification over distinct
  documents, single-turn extraction) are the ones to move to `explicit`.
- **Hit rate is now a cost control, not a nice-to-have.** Set a stable
  `prompt_cache_key` per shared prefix; above roughly 15 requests per minute on one
  prefix-and-key pair some requests miss the cache, so spread high-volume traffic across
  several keys with a stable mapping. The minimum cache lifetime is 30 minutes (the only
  supported `ttl` value); the service may retain longer. A request can create at most
  four new cache writes.
- **The write is visible in the response.** Standard deployments report
  `cache_write_tokens` alongside `cached_tokens`. Instrument both and track the ratio of
  tokens written to tokens read per workload - a ratio near or above 1 means the workload
  is paying for a cache it does not use.
- **A model upgrade changes the billing, silently.** Moving a deployment from GPT-5.5 or
  earlier to GPT-5.6 turns on write charges with no code change, because implicit mode
  is the default. Add the cache-mode decision to the migration checklist. Provisioned
  (PTU-M) deployments do not support cache breakpoints.

Sources:
https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/prompt-caching,
https://azure.microsoft.com/en-us/pricing/details/cognitive-services/openai-service/

### Prompt optimisation

- Audit system prompt length - verbose instructions inflate every API call
- Truncate or summarise conversation history for multi-turn applications
- Avoid sending redundant context in RAG pipelines

### Context window management

Monitor and alert on:
- Average input token count per request
- P95 and P99 input token counts
- Agents or features that silently inflate context (tool results, retrieval dumps)

### Fine-tuning cost awareness

Fine-tuned model deployments incur both training token charges (one-time) and
ongoing hosting charges (per hour, even when idle). Track these separately from
inference token costs.

### Non-production waste on provisioned capacity

Development, test, and QA environments rarely require guaranteed throughput or low
latency SLAs. Running them on PTU-provisioned capacity adds a premium without
delivering production value.

- Identify non-production deployments by linking deployment metadata to environment
  tags (Environment: dev / test / staging)
- Move non-production workloads to standard (PAYG) tier - they benefit from
  spillover tolerance and can absorb occasional throttling
- Reserve PTU allocations for production workloads with consistent, latency-sensitive
  demand
- The risk is low because non-production rarely needs the SLA, and the return is the
  full PTU premium on those deployments

### Use case economics: beyond token totals

Token spend is the most visible driver of Azure OpenAI costs, but it is not the complete
picture. A single AI feature or application may combine multiple model calls, retrieval
steps, supporting cloud services, and integration layers. Each component adds cost.

**The unit metric that matters is cost per business outcome** - cost per resolved
support ticket, cost per generated document, cost per completed transaction - not
cost per token. This outcome-based view:

- Provides a common frame of reference for engineering and finance teams
- Makes it possible to evaluate whether an AI feature is financially viable
- Guides optimisation priorities: a 20% token reduction on a low-volume workflow
  has less impact than a 10% reduction on a high-volume one

To build use case economics:
1. Instrument applications to log token counts per request, per feature, and per
   user journey - not just in aggregate
2. Map token costs to business transactions using application-level logging or
   middleware
3. Establish a cost-per-outcome baseline, then track it over time as models and
   architectures change
4. Use this data to prioritise optimisation work: focus on the use cases where
   cost-per-outcome is highest relative to the business value delivered

Without this instrumentation layer, optimisation remains reactive and teams cannot
distinguish which AI investments are efficient from which are not.

### Azure Hybrid Benefit and MACC

Azure OpenAI is an Azure service, and Microsoft states that Azure services as defined
in the Product Terms contribute to a Microsoft Azure Consumption Commitment (MACC)
inherently, so Azure OpenAI consumption decrements the MACC on the invoice like any other
Azure consumption. Two exceptions change the answer: consumption that Azure credits or an
Azure prepayment cover does not count (the prepayment purchase itself does), and a
partner model bought through Marketplace counts only where the offer carries the "Azure
benefit eligible" badge and is bought through the Azure portal. Sources, read 9 November
2026: [Track your MACC](https://learn.microsoft.com/en-us/azure/cost-management-billing/benefits/macc/track-consumption-commitment)
and [Azure Consumption Commitment benefit](https://learn.microsoft.com/en-us/marketplace/azure-consumption-commitment-benefit).
Contract-specific exclusions exist, so confirm with your Microsoft account team before
counting GenAI spend against the commitment in a forecast.

---

## Governance checklist

- [ ] Enable Azure Cost Management for OpenAI resources and configure daily anomaly alerts
- [ ] Define model selection policy - default to lower-cost tiers unless justified
- [ ] Instrument applications with token counts per request (input + output + cached)
- [ ] Instrument at the use-case level - track cost per business outcome, not just aggregate tokens
- [ ] Use resource groups or subscriptions for team/environment cost separation
- [ ] Tag all OpenAI resources with owner, team, environment, and cost centre
- [ ] Define deployment locality per workload based on compliance requirements - do not default to Regional unless required
- [ ] Monitor PTU utilisation and unallocated PTUs monthly
- [ ] Track spillover volume and cost as a separate budget line
- [ ] Move non-production workloads (dev/test/QA) to PAYG - remove from PTU allocations
- [ ] Review fine-tuned model hosting charges - decommission idle fine-tuned deployments
- [ ] Establish a model modernisation cadence - review deployed model versions quarterly against current Azure OpenAI catalog
- [ ] Verify whether OpenAI spend counts toward MACC commitments
- [ ] Establish a model review cadence - Azure OpenAI model catalog updates frequently

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
