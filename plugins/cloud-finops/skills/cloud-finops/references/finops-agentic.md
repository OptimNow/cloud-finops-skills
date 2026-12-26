---
name: finops-agentic
fcp_domain: "Optimize Usage & Cost"
fcp_capability: "Architecting & Workload Placement"
fcp_capabilities_secondary: ["Usage Optimization", "Anomaly Management", "Governance, Policy & Risk"]
fcp_phases: ["Optimize", "Operate"]
fcp_personas_primary: ["FinOps Practitioner", "Engineering"]
fcp_personas_collaborating: ["Product", "Finance", "Leadership", "Security"]
fcp_maturity_entry: "Run"
business_coverage: ["ai-platforms:ai:deep"]
questions:
  - q: "Why does our AI agent cost ten times more than the chatbot it replaced?"
    section: "Agentic cost anatomy - where the tokens go"
  - q: "How do we estimate the token cost of an agent before we build it?"
    section: "Token complexity classes - Big-T notation"
  - q: "Is our use case a workflow, a pipeline or an agent, and why does it matter for the bill?"
    section: "Workflow, pipeline, agent - three cost problems under one word"
  - q: "Can an AI agent pay for things on its own, and how do we keep control of that spend?"
    section: "Agents as cost actors: agent-initiated payments (x402 / MPP)"
  - q: "Per-token price keeps falling, so why does each agent task cost us more every quarter?"
    section: "Agentic cost anatomy - where the tokens go"
  - q: "What does it cost to let an AI assistant query our AWS cost data through an MCP server, and where does that data go?"
    section: "AWS Billing and Cost Management MCP server - billed calls and where the data goes"
  - q: "Is the model's built-in web search cheaper than a search API like Brave or Bing for our AI agent?"
    section: "Web search and grounding tools - what the meter counts"
  - "Combien va nous coûter un agent IA en tokens, et comment l'estimer avant de le construire ?"
---

# FinOps for Agentic Systems

> True agents decide at run time what to call, in what order, and for how long, so
> their cost is unbounded per task and settles across tokens, harness, and a new
> direct-payment surface. This file covers agentic cost anatomy, web search and
> grounding tool fees, cost-safe architecture, and agent-initiated payments (x402 / MPP).

Agentic systems introduce cost patterns that require a different governance model. Unlike
static applications, agents make runtime decisions that directly affect spend - model
selection, context retention, tool invocation frequency, and retry behaviour all create
variable costs that no static budget can fully anticipate.

## Workflow, pipeline, agent - three cost problems under one word

Cost and evaluation behave differently across three system types that all get sold
as "agents":

| Type | Definition | Cost behaviour | Evaluation |
|---|---|---|---|
| **Workflow** | Traditional software with GenAI bolted into one or more steps | Bounded per invocation | Standard test set |
| **Pipeline** | Predetermined steps, LLM called at one or more of them (most chatbots) | Bounded: per-call cost × known number of calls | LLM-as-judge works (fixed trajectory) |
| **True agent** | Broad objective, tools available, decides at run time what to call, in what order, for how long | **Unbounded per task** - runs on the same task differ by up to 30x in total tokens (Bai et al. 2026, cited in "Agentic cost anatomy" below) | LLM-as-judge breaks: the agent constructs its own prompts, signal lives in the trajectory, not the final output |

**FinOps implications:**

- Budget and forecast per type. Workflows and pipelines can be unit-priced; true
  agents must be budgeted as a **cost distribution** (P50/P90 per task), not a point
  estimate.
- **Procurement diligence:** many products sold as an "agent" are pipelines.
  Often that is exactly what the client needs - but bounded-cost pipelines and
  unbounded-cost agents deserve different contract and budget treatment. Ask which
  one you are buying.
- Agent failures rarely occur at the last step - they occur earlier and are masked
  by later steps. Output-only quality gates therefore under-detect failure, which
  understates the true cost per successful task.

## Token complexity classes - Big-T notation

Big-T notation (Dan Neff, Adobe; published by the
[Tokenomics Foundation](https://www.tokeneconomics.com/projects/big-t-notation/)
under CC BY 4.0) applies the logic of Big-O runtime analysis to token spend: before
committing to an architecture, ask how the bill scales as usage grows, not what one
call costs. Token cost scales as **T(n · k · a)**:

- **n** - request volume and input size (the factor everyone forecasts)
- **k** - model calls per request: reasoning steps, multi-turn chains, tool calls
  that replay context. Usually invisible in the request as written ("hidden k")
- **a** - agent depth: sub-agents spawning sub-agents, multiplying k again

| Class | Scaling behaviour | Example |
|---|---|---|
| T(1) | Constant - no model call per request | Cache hit, embedding lookup |
| T(log n) | Sublinear - deterministic code shrinks input before the model sees it | Pre-filter, then summarise the survivors |
| T(n) | Linear - one call per request, cost proportional to input | Single-shot classification |
| T(n·k) | Multiplicative - k calls per request, k usually invisible | Multi-turn chat replaying full history every turn |
| T(n·k·a) | Agent-multiplicative | Orchestrator spawns sub-agents that spawn tool calls |
| T(∞) | Unbounded - loop with no termination condition | Retry loop without a cap |

This grades the "unbounded per task" verdict in the table above: workflows and
pipelines sit at T(n) or T(n·k) with a known k; true agents are T(n·k·a) with k and
a decided at run time; an uncapped retry loop is T(∞) and belongs in incident
response, not in a budget.

**FinOps implications:**

- **Change the class before optimising the coefficient.** Restructuring a workload
  from T(n·k) to T(n) - isolated contexts instead of full-history replay, bounded
  output templates - is worth more than any amount of prompt-shortening inside the
  wrong class. The framework's own worked example (illustrative, as of August 2026)
  cut a ten-document summarisation job ~34x by moving it from chat-replay T(n·k) to
  engineered T(n).
- **Forecast by class.** A workload's class names the variable that dominates its
  growth: linear workloads scale with volume, agentic ones with depth and retries.
  A cost estimate that assumed T(n) for a system built as T(n·k·a) is the usual
  anatomy of a "30x over estimate" agent pilot.
- **Hidden k is the audit target.** Reasoning tokens, retries, and context replay
  rarely appear in request logs. Per-task tracing across providers (see the cost
  anatomy section below) is what makes k and a observable at all. The standard names
  for it are the OpenTelemetry GenAI semantic conventions: agent operations
  `create_agent`, `invoke_agent`, `invoke_workflow` and `execute_tool` (plus `chat` for
  model calls), and usage attributes `gen_ai.usage.input_tokens`, `output_tokens`,
  `cache_read.input_tokens`, `cache_write.input_tokens` and `reasoning.output_tokens`.
  Unlike the Anthropic API field, the OpenTelemetry `input_tokens` should already include
  cached tokens, so do not add the cache attributes on top. All of them are at
  "development" stability and now live in
  [open-telemetry/semantic-conventions-genai](https://github.com/open-telemetry/semantic-conventions-genai)
  (checked 27 October 2026): cite the names, not the tooling around them.
- **Jevons caveat.** Class improvements get reinvested: cheaper per-task cost
  typically raises run frequency, so total spend falls less than unit cost does.
  Budget for the rebound, not just the efficiency gain.

The notation itself is durable mechanics; the framework is early-stage (published
2026) and most of its companion tooling was still unreleased as of August 2026 -
cite the classification, not the ecosystem.

## Agentic cost anatomy - where the tokens go

- **Refinement is the sink.** ~60% of an agentic task's cost sits in checking,
  repairing, and re-verifying - not in generating the first answer (59.4%
  review/refinement share, 53.9% average input-token share). Source: Salim et al.,
  *Tokenomics: Quantifying Where Tokens Are Used in Agentic Software Engineering*,
  [arXiv:2601.14470](https://arxiv.org/abs/2601.14470) - measured on the ChatDev
  framework across design, coding, completion, review, testing and documentation
  stages. The mechanism generalises; exact ratios vary by workload.
- **Agentic tasks consume ~1,000x the tokens** of comparable single-turn or chat
  interactions, with input rather than output tokens driving the cost, and runs on the
  same task differ by up to 30x in total tokens. Source: Bai, Huang, Wang, Sun, Mihalcea,
  Brynjolfsson, Pentland and Pei, *How Do AI Agents Spend Your Money? Analyzing and Predicting Token Consumption in
  Agentic Coding Tasks*, [arXiv:2604.22750](https://arxiv.org/abs/2604.22750) -
  eight frontier models on SWE-bench Verified; consistent with Anthropic's
  multi-agent research system write-up. Long-lived context is an operating asset
  and a dominant cost.
- **Multi-model by default:** ~3.5 different models per agent run on average, often
  across providers (Pay-i-reported). Single-provider cost views structurally
  under-count agent cost - attribution must be per task, across providers.
- **Track cost per completed task, not per token.** Per-token price for fixed
  capability has been falling (~6.67%/month compounding, Pay-i-reported), yet cost
  per completed task rises in most production workloads because task ambition grows
  faster than prices fall. Falling rate cards are not a savings forecast.
- **Search/retrieval-boundary APIs** - for agents doing live web search or scraping,
  vendors (Exa, Tavily, Firecrawl, Parallel, Valyu) meter the fetch separately from
  model tokens - per credit, per page, or per scoped extraction - instead of the
  agent paying full input-token rates to ingest raw page text. Compare that
  vendor cost against the token cost of stuffing full pages into context; the
  cheaper path depends on page size and how much of the page the task needs. This
  is a fast-moving, mostly early-stage vendor category - check viability before
  wiring one into a production path. The search tools built into the model APIs, and
  what each one counts as a billed search, are in "Web search and grounding tools"
  below.

**Three architectural pillars for cost-safe agents:**

**1. Data connectivity with cost awareness**
Agents require access to real-time cost data alongside operational data. An agent that
can identify a spending anomaly but cannot correlate it to a specific resource, workflow,
or decision point is only half useful. MCP-based connectivity (e.g., OptimNow's finops-tagging
MCP server) provides standardized interfaces for cost data, tagging, and governance without
custom integration code per data source. Give the agent the metrics contract, not
only the raw cost table: when the effective savings rate or the unit cost it reports
comes from the governed definition the Finance dashboard reads
(`finops-kpis-benchmarking.md`, "One definition, every consumer"), the two agree, and
an agent that has to derive a KPI from columns is a defect in the data layer, not in
the prompt. The providers publish their own cost-data servers: for AWS see "AWS Billing
and Cost Management MCP server" below, for Azure `finops-azure-billing.md` ("Agentic
FinOps on Azure").

**2. Memory with cost controls**
Stateful agents accumulate context over time - necessary for meaningful investigation but
expensive if unbounded. Naive implementations store entire conversation histories, creating
context windows that balloon to hundreds of thousands of tokens. Effective architectures
use short-term memory for recent exchanges and long-term memory for persistent preferences
and organisational context, with explicit token budgets for each layer.

**AgentCore short-term memory bills by data volume, not by event (since October
2026).** Before, the AgentCore pricing page listed one short-term memory dimension, a
flat rate per new event. Now it lists three (AWS's What's New is dated 12 October 2026;
the 6 October cutover day is not on AWS's pages, unconfirmed 15 December 2026): ingestion and
retrieval per GB of event data, and storage per GB-month prorated over each event's
time to live (TTL). Ingestion and retrieval bill each event at a minimum of 12 KB and
a maximum of 64 KB whatever its real size; storage uses the real size. Long-term
memory pricing did not change. What this changes for cost design:

- **Small, frequent events got cheaper to write.** On the rates listed in October
  2026, ingesting an event at the 12 KB floor costs about one twentieth of the old
  per-event rate, and one at the 64 KB cap about one quarter (arithmetic from the
  October 2026 pricing page; the old per-event rate is no longer published, so the
  ratios cannot be re-checked).
- **Reading and keeping history now cost money.** Retrieval is billed per GB read,
  so an agent that reloads its whole session history on every turn pays for that
  read each time. Fetch the last few events, not the full list.
- **Event expiry is now a cost lever.** Storage accrues for as long as an event
  lives. The expiry is set per memory resource in days (`eventExpiryDuration`, 3 to
  3,650 in the CreateMemory API reference; the CDK construct accepts 3 to 365 and
  defaults to 90), so a
  resource left at 90 days for an agent that needs a few days of context pays for
  months of idle storage. Set it to the shortest horizon the agent needs.
- **Very small events do not shrink below the floor.** Splitting state into many tiny
  events bills each one at 12 KB on write and read; batch small updates.

Sources: [AWS What's New, 12 October 2026](https://aws.amazon.com/about-aws/whats-new/2026/10/agentcore-memory-consumption-based-pricing/),
[Amazon Bedrock AgentCore pricing](https://aws.amazon.com/bedrock/agentcore/pricing/),
[CreateMemory API reference](https://docs.aws.amazon.com/bedrock-agentcore-control/latest/APIReference/API_CreateMemory.html)
(all read 16 October 2026).

**AgentCore Runtime V2: a higher rate on fewer GB-hours.** Runtime bills per second
on active CPU (zero during I/O waits) and on memory held for the session's whole life.
On V1, memory allocated at a peak stays billed until the session ends. V2 reclaims
memory idle for 120 seconds throughout the session, at higher CPU and memory rates than
V1 (the pricing page lists V2 only: the V1 rates and the V1 memory behaviour are
unconfirmed, 15 December 2026). Since 12 November 2026 V2 is the default for new runtimes in 19 commercial Regions;
existing runtimes stay on V1 until moved, and a new runtime stays on V1 only if
`platformVersion` is set to `V1`
([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/11/new-agentcore-runtime-default/),
read 14 November 2026). Agents that hold memory steadily should now be pinned to V1
deliberately. AWS's position is that
the smaller footprint outweighs the higher rate for most agents; that holds for agents
with a short memory peak and long idle stretches, not for agents that hold their memory
steadily. Compare GB-hours times rate on a measured session profile, not the two rate
cards ([AgentCore pricing](https://aws.amazon.com/bedrock/agentcore/pricing/),
[the new AgentCore Runtime](https://aws.amazon.com/blogs/machine-learning/the-new-agentcore-runtime-elastic-optimized-and-consistently-fast-starts/),
read 10 November 2026).

As of August 2026, Bedrock AgentCore memory, policy, and a new managed harness are
available in AWS GovCloud (US-West), extending these pillars to regulated and government
cloud environments for cost-governance planning. Source: AWS What's New - Bedrock.

**3. Policy-generation over direct mutation**
The agentic architecture with the least risk for FinOps generates governance
policies for human review
rather than executing infrastructure changes directly. An agent that identifies idle
resources and drafts a Cloud Custodian policy or OpenOps rule for review is production-safe.
An agent that stops instances autonomously is not - regardless of how sophisticated its
reasoning is. Governance, not technology capability, is the real constraint on autonomous
FinOps agents.

AWS's own position, published on 10 September 2026 during the public preview of the
AWS FinOps Agent (preview since 9 June 2026; renamed AWS Ops Agent for FinOps on
2 December 2026), lands in the same place from the vendor side: a four-tier ladder from read-only
insights, through human-approved and rule-based mutation, to bounded autonomy, each tier
paired with a control - transparency, preview, permission scope, then blast-radius caps
and rollback. Two things are worth borrowing regardless of cloud. Autonomy is granted
per action type, not per agent. And the top tier is still bounded by a **maximum
financial impact**, which is the agentic equivalent of a spend cap and belongs in any
agent's design, first-party or not. Tier detail and native examples are in
`finops-aws-billing.md`.

**Billing-model flexibility for agent spend.** Since 1 August 2026 (general
availability, rolled out gradually; open to every invoiced billing account from
10 September 2026, and to self-serve accounts on prepaid credits), Gemini Enterprise offers a
Pay-as-you-go edition (compute and tokens at standard model API
rates, no base fee) alongside its per-seat editions - see `finops-gcp.md` for
billing by account type and for choosing between them under budget guardrails. This
matters for cost governance: consumption billing suits variable, unbounded agent
workloads where per-seat licences over- or under-provision, while subscription
billing gives predictable spend for steady-state usage. Match the billing model to
the workload's cost class (see Big-T notation above).

AgentCore's policy capability now supports natural-language-to-Cedar tool-access controls,
consistent with the policy-generation-over-direct-mutation pillar above.

**New cost surface - the managed harness.** AgentCore's managed harness is a declarative
agent runtime that removes orchestration code. It bundles compute, environment, and
observability into API calls, creating a new billing surface to track alongside AgentCore
Payments. Give it its own cost-attribution treatment - similar to the Managed Agents
session-runtime billing documented in finops-anthropic.md - so bundled runtime cost is
not silently folded into token spend. As of August 2026, this is available in AWS GovCloud
(US-West). Source: AWS What's New - Bedrock.

### AWS Billing and Cost Management MCP server - billed calls and where the data goes

The open-source Billing and Cost Management MCP server (AWS Labs, announced 22 August
2025) gives an MCP client Cost Explorer, Budgets, Cost Anomaly Detection, Compute
Optimizer, Cost Optimization Hub, Savings Plans and S3 Storage Lens, plus a SQL engine
that does the arithmetic (period-over-period change, unit cost), so the model does not
work figures out itself. It runs beside the client and makes every call with the
caller's AWS credentials: give it a profile limited to the permissions its README
lists, not an administrator's. Two costs follow.

- **Each Cost Explorer API request is billed**: per request on the primary billing
  view, per source on a custom billing view (`finops-aws-billing.md`, "AWS Cost
  Explorer" and "Custom billing views"). AWS's announcement says it plainly: each API
  call the server makes is charged to the account. One question can take several
  requests (several tools, and by default a tool reads every page of a long result),
  and a scheduled agent repeats them on every run. Keep Cost Explorer for ad hoc
  questions; a recurring report should read the CUR 2.0 export or a stored result. The
  Storage Lens tool runs Athena queries, billed on the data scanned.
- **The cost data goes to the model the client uses.** Tool results (account IDs,
  spend by service and by tag) enter the model's context, so with a desktop assistant
  they are sent to that assistant's model provider. Where that is not acceptable, use
  a client that calls its model through Amazon Bedrock, where model providers have no
  access to prompts and completions.

Sources: [server README](https://github.com/awslabs/mcp/blob/main/src/billing-cost-management-mcp-server/README.md),
[AWS What's New](https://aws.amazon.com/about-aws/whats-new/2025/08/aws-billing-cost-management-mcp-server/),
[AWS announcement, "Cost Considerations"](https://aws.amazon.com/blogs/aws-cloud-financial-management/aws-announces-billing-and-cost-management-mcp-server/),
[Cost Explorer pricing](https://aws.amazon.com/aws-cost-management/aws-cost-explorer/pricing/),
[Athena pricing](https://aws.amazon.com/athena/pricing/),
[Bedrock data protection](https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.html)
(all read 27 November 2026).

## Web search and grounding tools - what the meter counts

A search tool adds two lines to an agent's bill: a fee per search, and the input
tokens of whatever the search returns. The fee is the visible line and usually the
smaller one. On 4 December 2026 the list fees of the six tools below sat within a
factor of three of each other (each provider's pricing page), while the unit they
count and the tokens they put into context differ far more. Compare tools on those
two things first.

| Tool | One billed unit is | Billed on top | What caps or shrinks it |
|---|---|---|---|
| Anthropic web search | One search; a search that errors is not billed | The results as input tokens, while the model keeps searching in the turn and again on later turns. Citation fields are not counted | `max_uses` per turn. From tool version `web_search_20260209`, results are filtered in code before they reach context, with no code execution charge |
| OpenAI web search (Responses API) | One search action; the model may run several in one request | Search content tokens at the model's rate. On `gpt-4o-mini` and `gpt-4.1-mini`, a fixed block of 8,000 input tokens per call instead. The legacy preview tool on non-reasoning models charges 2.5 times the call fee and no content tokens | `search_context_size` and `return_token_budget` shape what comes back; the guide says the first "does not set an exact token count". Searches are capped only through the response-level `max_tool_calls`, shared with every built-in tool |
| Google Grounding with Google Search, Gemini 3 and later | Each search query the model issues; one prompt may issue several | Model tokens | A monthly free allowance shared across those models (`finops-vertexai.md`, "Gemini Developer API (AI Studio) vs Vertex AI") |
| Microsoft Grounding with Bing Search (Foundry Agent Service) | One tool call; a run can make several | Model tokens, with no prompt-cache hits: the tool adds a timestamp instruction to every request | `count` sets the results per call. Raw results are not returned, only the model's answer with its citations |
| Microsoft Web IQ | One API call; search and page extraction are separate endpoints | Nothing on the search side: the caller's model bills what the caller passes to it | The caller trims the JSON results before the model sees them |
| Brave Search API | One request | As for Web IQ; its Answers plan adds a token meter of its own | As for Web IQ |

Foundry also has a Web Search tool that needs no Bing resource and is "powered by Web
IQ", and Microsoft's Bing APIs page says Grounding with Bing "is upgrading to Web IQ".
Web IQ bills each API call on every endpoint, and its `/auto` endpoint, which picks
the sources for a question and returns cited evidence in one call, is charged since
17 November 2026 (Web IQ pricing page, dated 13 November 2026).
Data sent to the Bing grounding tools leaves the Azure compliance boundary and is not
covered by the Data Protection Addendum: settle that with procurement before sizing
the cost.

**What follows for a budget:**

- **The tokens outweigh the fee.** A measurement published on 4 October 2026 (ten
  questions on OpenAI's API, one search each) found about 10,700 input tokens injected
  per search and an answer costing about five times a no-search answer: 17% of it the
  search fee, 60% input tokens, 23% output. It comes from querying.ai, which sells a
  competing product, on one model at that day's prices: indicative, not a benchmark.
  On that split, halving the fee saves under a tenth of the cost of an answer and
  halving the returned tokens saves three tenths. A fetched page can weigh more than a
  search: Anthropic's web fetch tool has no fee beyond tokens, and its documentation
  sizes an average 10 kB page at about 2,500 tokens, a 100 kB documentation page at
  25,000 and a 500 kB PDF at 125,000 (`max_content_tokens` caps text pages, not PDFs).
- **Searches per request is the multiplier, and the model sets it.** Every unit in the
  table counts searches, not user questions. Take the count from the response, not
  from the request log: `usage.server_tool_use.web_search_requests` on Anthropic, the
  `web_search_call` items on OpenAI, on Gemini `groundingMetadata.webSearchQueries` as a floor only (it lists the
  queries tied to cited sources, while Gemini 3 and later bill every unique query), the run steps on Foundry. Budget it as a distribution per task, like any
  other agent variable, and set the cap where one exists.
- **The fee sits outside the token meter.** A cost tracker or a gateway spend cap that
  prices tokens only reads low by the whole search fee. Check that the meter prices
  the search count before relying on a limit set on it.
- **Reconcile billed searches with logged ones.** On 14 April 2026 Google stated on
  its developer forum that a misconfiguration of the Gemini API billing system had
  billed users of the grounding tool for more searches than they consumed, that it was
  fixed and that the amounts were being corrected; one user had reported 268 calls
  billed as 30,573 queries. On OpenAI's forum, from March to May 2025, users reported
  bills about three times the per-call price they expected, one visible call having
  run several billed searches (user reports, under an earlier price list). Neither
  shows in a request count.
- **Built-in tool or separate search API.** A built-in tool chooses the number of
  queries and the volume of results, and Bing grounding keeps the raw results from the
  caller. A search API returns results the caller can trim, cache where the provider's
  terms allow, and reuse across requests, at the price of running the tool loop. The
  retrieval vendors in "Agentic cost anatomy" above go one step further and meter the
  page extraction. Keep the search behind an interface that can change provider:
  Microsoft retired the Bing Search APIs, which returned raw results, on 11 August
  2025 and pointed their users to the grounding tool.

Sources, read 4 December 2026: Anthropic
[pricing](https://platform.claude.com/docs/en/about-claude/pricing),
[web search tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool)
and [web fetch tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-fetch-tool);
OpenAI [pricing](https://developers.openai.com/api/docs/pricing) and
[web search guide](https://developers.openai.com/api/docs/guides/tools-web-search);
Google [Gemini API pricing](https://aistudio.google.com/docs/pricing); Microsoft
[Grounding with Bing Search tools](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/bing-tools),
[web grounding overview](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/web-overview),
[Bing APIs](https://www.microsoft.com/bing/apis),
[Web IQ pricing](https://learn.microsoft.com/web-iq/resources/pricing) and
[Bing Search API retirement](https://learn.microsoft.com/en-us/lifecycle/announcements/bing-search-api-retirement);
Brave [Search API pricing](https://api-dashboard.search.brave.com/documentation/pricing);
the [querying.ai measurement](https://querying.ai/en/blog/openai-api-web-search-cost);
the [Google forum thread](https://discuss.ai.google.dev/t/sudden-cost-spike-with-gemini-3-flash-preview-despite-decreased-usage-april-2026/139138)
and the [OpenAI forum thread](https://community.openai.com/t/open-ai-charging-too-much-for-web-searches/1141592).

## Agents as cost actors: agent-initiated payments (x402 / MPP)

Agent spend historically reached the organisation through two mediated channels:
token consumption (cloud/model bill) and SaaS or API contracts signed by humans.
A third, unmediated channel is now live: agents paying for resources directly -
per request, from a funded wallet, with no account, API key, or procurement step.

**The mechanics.** Both protocols are built on HTTP `402 Payment Required`: the
agent requests a resource, receives a 402 challenge (amount, recipient, network),
pays - typically in USDC stablecoin - and retries with a payment proof; the seller
verifies, settles, and returns the resource with a receipt.

| Layer | What exists (as of July 2026) |
|---|---|
| Protocol | **x402** - open standard, created by Coinbase, now a Linux Foundation project (x402 Foundation; initially developed by Coinbase, Cloudflare and Stripe; AWS, Cloudflare, Coinbase, Google, Stripe and Visa among the premier members; 40 members at the July 2026 launch). **MPP** (Machine Payments Protocol) - Stripe + Tempo Labs, IETF standards track, adds card rails and streaming payment sessions, backwards-compatible with x402 |
| Platform rails | **Amazon Bedrock AgentCore Payments** - managed wallets via Coinbase CDP or Stripe (Privy); every payment runs in a *payment session* with a spending cap (`maxSpendAmount`) and expiry; wallets start empty and the end user explicitly grants the agent transaction permission; AgentCore Gateway reaches paid MCP servers/APIs incl. the Coinbase x402 Bazaar catalogue. **Cloudflare Agents SDK** - agents that pay (optional human-in-the-loop confirmation per payment) and services that charge (`paidTool` for MCP servers, `x402-hono` middleware for HTTP Workers) |
| Control plane | **Ampersend** (Edge & Node, on x402 + Google A2A) - team wallets, funding automation, approvals, spend observability. Early entrant; expect a category |

Scale signal: x402.org self-reported counters showed ~75M transactions / ~$24M
volume / ~22k sellers over 30 days in July 2026 (the counters are no longer on the site,
unconfirmed 15 December 2026) - an average of ~$0.32 per
transaction. Micro-transactions at high frequency, not few large charges.

**FinOps implications:**

- **Attribution gap.** This spend settles on wallet ledgers - outside the cloud
  bill and outside SaaS invoices. It is also *prepaid* (fund wallet, draw down),
  inverting the invoice-in-arrears assumption of most cost reporting. Ingest
  wallet/session ledgers as a first-class cost source next to token spend, and
  tag payment sessions to use cases.
- **Pre-spend controls are native on day one** - unusual for a new cost category.
  Session caps, expiry, explicit permission grants, merchant allowlists,
  human-in-the-loop confirmation. Make them IaC defaults so an uncapped payment
  session is an active choice, not an accident.
- **New shadow-spend vector.** x402 removes exactly the friction (accounts, KYC,
  procurement) that used to force spend through central visibility. A wallet
  funded on an engineer's card is invisible to billing exports. Define who may
  create and fund payment instruments, from which budget. Wallets hold stablecoin
  balances - custody and accounting questions belong to treasury/compliance, not
  FinOps alone.
- **Unit economics.** Cost per completed task must include direct purchases
  (paid MCP tools, specialist APIs, licensed content, agent-to-agent payments)
  alongside tokens and harness. Extends the per-query SaaS dimension described
  above: same mechanism, but contract-free and invoice-free.
- **Anomaly profile changes.** Many sub-dollar transactions behave differently
  from the few large charges existing thresholds expect; alert on session
  patterns and velocity, not only on amounts.
- **Seller side.** The same rails let an organisation charge agents for its own
  APIs, data, or MCP tools per call, without onboarding friction - a
  monetisation option to evaluate, not only a cost risk.

Sources: https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/payments-how-it-works.html,
https://developers.cloudflare.com/agents/tools/payments/, https://x402.org/,
https://ampersend.ai/

**Working hypothesis**, from the 2026 deployments OptimNow has seen: agents earn
autonomy per action type after a period as advisory tools, and the organisations making
progress treat agent development as iterative learning rather than project delivery.

---

> Sources: OptimNow methodology; Big-T Notation by Dan Neff, Tokenomics Foundation (CC BY 4.0, linked inline); x402 / MPP provider documentation (linked inline).

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
