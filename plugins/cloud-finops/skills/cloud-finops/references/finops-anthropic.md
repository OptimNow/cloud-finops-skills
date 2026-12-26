---
name: finops-anthropic
fcp_domain: "Optimize Usage & Cost"
fcp_capability: "Usage Optimization"
fcp_phases: ["Optimize"]
fcp_personas_primary: ["FinOps Practitioner", "Engineering"]
fcp_personas_collaborating: ["Product", "Finance"]
fcp_maturity_entry: "Walk"
business_coverage: ["ai-platforms:ai:deep", "ai-platforms:bill:deep", "ai-platforms:budget:deep", "ai-platforms:waste:deep"]
questions:
  - q: "Our monthly bill jumped from $12K to $38K after a developer enabled Fast mode in Claude Code. How do I get this under control?"
    persona: "Engineering and platform"
    section: "Fast mode pricing"
  - q: "How is Claude API usage billed beyond input and output tokens?"
    section: "Rate structure"
  - q: "Does prompt caching cut our Anthropic bill, and after how many reuses does it pay?"
    section: "Modifiers"
  - q: "When is the Claude Batch API worth it, given results can take up to 24 hours?"
    section: "Batch API pricing"
  - q: "What controls can an admin set on Claude usage and spend?"
    section: "Governance controls"
  - q: "How do we allocate Anthropic spend to teams and products?"
    section: "Cost allocation"
  - "Comment est facturée l'API Claude, et quels leviers réduisent la facture ?"
---

# FinOps on Anthropic

> Anthropic-specific guidance covering the billing model changes introduced in February 2026,
> including Fast mode pricing, long-context cost cliffs, prompt caching multipliers, tool
> charges, service tiers, and the new Claude Managed Agents runtime. Covers governance
> controls, workload segmentation, and cost allocation practices for Claude API, Claude Code,
> and Managed Agents usage.
>
> Distilled from: [Explaining Anthropic billing changes in 2026](https://www.finout.io/blog/anthropic-billing-changes-2026)
> by Asaf Liveanu (Finout), February 24, 2026 and [Anthropic just launched Managed Agents](https://www.finout.io/blog/anthropic-just-launched-managed-agents.-lets-talk-about-how-were-going-to-pay-for-this).
>
> **Source caveat:** Managed Agents and Fast mode mechanics in this file are partly sourced
> from Finout commentary, not Anthropic primary documentation. Where exact pricing,
> activation rules, or feature scope matter for a customer commitment, **verify against
> Anthropic's primary docs** before quoting:
> - https://platform.claude.com/docs/en/about-claude/pricing
> - https://platform.claude.com/docs/en/build-with-claude/prompt-caching
> - https://code.claude.com/docs/en/costs

---

## Anthropic billing model overview

### From simple token pricing to a multi-variable cost model

As of April 2026, Anthropic's billing is no longer a flat "tokens in, tokens out" model.
Total cost is now shaped by a combination of variables that FinOps must track explicitly:

| Variable | What it does |
|---|---|
| Model choice | Base token rate anchor (see "Rate structure: Claude models" below) |
| Performance tier | Standard vs Fast mode - 2x price multiplier, and only on the models that offer it |
| Context length | **Per-model**: the current generation prices flat across a 1M-token window with no long-context premium, except Haiku 5.5, which bills a whole request at 5x once its prompt passes 100K tokens. Older models (Sonnet 4.5, Sonnet 4) reached 1M through a beta that Anthropic retired on 30 April 2026: they are now capped at 200K tokens. Verify per model rather than assuming either behaviour. |
| Data residency | US-only inference adds a 1.1x multiplier |
| Prompt caching | Writes are priced (1.25x or 2x), reads are discounted (0.1x; 0.05x on Opus 5.5 and 5.6 and Sonnet 5.5 and 5.6; 0.025x on Fable 5.1 and 5.2 and Mythos 5.1 and 5.2) |
| Tool usage | Web search and code execution have separate meters |
| Batch processing | 50% discount via Batch API (Fast mode excluded) |
| Service tier | Standard or Batch. Priority Tier is legacy: only for organisations with an existing capacity commitment, and not on the Claude 5-generation models (read 15 December 2026) |
| Managed Agents | Fully managed runtime with persistent sessions and sandboxed execution |

---

## Rate structure: Claude models

> *No absolute rate in this file since 9 November 2026: the AI Pricing Hub carries the
> rate of the day. If the `ai-pricing-hub` connector is in the session, call
> `compare-llm-models(provider="Anthropic")` for the catalogue or
> `estimate-llm-cost(modelName=...)` for a workload, and read the `provenance` block
> before quoting; otherwise check <https://optimtoken.optimnow.io> or Anthropic's pricing
> page, and write the figure with its source and date. What is durable below is the tier
> structure and the multipliers.*

### Base token pricing: tiers and ratios

Output is priced at 5x input on every model in this table, so one ratio per model
describes both meters. Ratios are against Opus 5 (pricing page and hub, read 9 November
2026); the hub carries the dollar figures.

| Model | Rate vs Opus 5 | Cache read | Context | Notes |
|---|---|---|---|---|
| Claude Fable 5.2 | 1.6x | 0.025x | 1M | Released 9 November 2026, the most capable widely released model, at 0.8x the Fable 5.1 rate. Claude Mythos 5.2 is the same model and price for organisations verified through Anthropic's verification programmes (limited access). Requires 30-day data retention: not available under legacy zero data retention unless Anthropic authorises it; eligible organisations can use it under Enterprise Frontier Safeguards ZDR (beta, read 15 December 2026) |
| Claude Fable 5.1 | 2x | 0.025x | 1M | Previous Fable; Mythos 5.1 is its limited-access twin at the same rate |
| Claude Fable 5 | 2x | 0.1x | 1M | Previous Fable, at the standard cache multiplier |
| Claude Opus 5.6 | 0.8x | 0.05x | 1M | Launched 21 December 2026 at the Opus 5.5 rate. Requires 30-day data retention unless the organisation is eligible for zero data retention; Opus 5.5 does not. Fast mode on Google Cloud only ([what's new](https://platform.claude.com/docs/en/models/opus-5-6/whats-new-opus-5-6), read 26 December 2026) |
| Claude Opus 5.5 | 0.8x | 0.05x | 1M | Launched 22 September 2026 at 0.8x the Opus 5 rate, with cache reads at half the standard multiplier. 128K max output, always-on adaptive thinking |
| Claude Opus 5 | 1x | 0.1x | 1M | Same rate as Opus 4.8 - a drop-in upgrade |
| Claude Opus 4.8 | 1x | 0.1x | 1M | Previous Opus |
| Claude Opus 4.7 | 1x | 0.1x | 1M | |
| Claude Opus 4.6 | 1x | 0.1x | 1M | |
| Claude Opus 4.5 | 1x | 0.1x | 200K | Deprecated 23 November 2026 (`claude-opus-4-5-20251101` and the undated `claude-opus-4-5`); retirement on the Claude API scheduled for 22 January 2027, recommended replacement Opus 5.6, or Opus 5.5 where its data retention rule cannot be met (both 0.8x the rate, 1M window; re-read 26 December 2026). The date covers the platforms Anthropic operates, Microsoft Foundry included; Amazon Bedrock and Google-managed Claude on Google Cloud set their own ([model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations), read 28 November 2026). A prompt that had to fit 200K can grow on the 1M window, so re-check context-heavy cost estimates at migration |
| Claude Sonnet 5.6 | 0.4x | 0.05x | 1M | Launched 21 December 2026 at the Sonnet 5.5 rate. Default effort falls from `high` to `medium`, and thinking can no longer be switched off (see "Modifiers") |
| Claude Sonnet 5.5 | 0.4x | 0.05x | 1M | Launched 28 September 2026 at the Sonnet 5 rate. Carries breaking API changes from Sonnet 5 (thinking-mode and forced-tool-use behaviour), so the upgrade is an engineering change at constant unit cost |
| Claude Sonnet 5 | 0.4x | 0.1x | 1M | |
| Claude Sonnet 4.6 | 0.6x | 0.1x | 1M | |
| Claude Sonnet 4.5 | 0.6x | 0.1x | 200K | Retired 30 November 2026 on the platforms Anthropic operates (Claude API, Claude Platform on AWS, Claude Models on Google Cloud (Anthropic managed), Microsoft Foundry), where requests to it now return an error. Still callable as a deprecated model on Amazon Bedrock (`bedrock-runtime`), on Bedrock's own schedule ([model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations), re-read 26 December 2026). Recommended replacement Sonnet 5.6, at 0.67x the rate |
| Claude Haiku 5.5 | 0.02x for prompts up to 100K tokens, 0.1x above | 0.1x | 1M | Released 7 October 2026. Priced by prompt length: a request whose prompt (cache reads and writes included) passes 100K tokens pays 5x on every meter, request by request. On the newer tokenizer, so the same text counts about 30% more tokens than on Haiku 4.5; minimum cacheable prompt 512 tokens. Also on Bedrock (AWS GovCloud and Canada cross-Region inference included) |
| Claude Haiku 4.5 | 0.2x | 0.1x | 200K | 200K window - the 1M window applies to 4.6-generation and later models only (Opus 4.5, retiring on 22 January 2027, is likewise 200K) |

**Four FinOps consequences of this table.** First, the Opus tier held one list rate across
five generations (4.5 through 5), and Opus 5.5 is the first break in that line: 0.8x
the rate with cache reads at half the standard multiplier, so moving a cache-heavy
agentic workload from Opus 5 to Opus 5.5 is a rate cut as well as a capability change.
Second, the cache-read multiplier is no longer one number across the catalogue (0.1x
standard, 0.05x Opus 5.5 and 5.6 and Sonnet 5.5 and 5.6, 0.025x Fable 5.1 and 5.2 and Mythos 5.1 and 5.2): the caching
break-even below has to be computed per model, and a routing layer that mixes models is
mixing cache economics.
Third, Fable 5.2 sits at 1.6x Opus 5 (2x Opus 5.5), below Fable 5.1 at 2x, so a workload
pinned to Fable 5.1 pays more per token than one on the newer model; Fable is still a
different decision from "use the newest Opus": route to it on evidence, not by default.
Fourth, Haiku 5.5 is the one current model with a price step: below a 100K-token prompt
it costs a tenth of Haiku 4.5 per token, above it half; the step is per request and
counts cached tokens, so a retrieval or agent loop that lets the prompt grow past the
threshold pays 5x on the whole request, output and cache reads included. Keep Haiku 5.5
prompts under 100K tokens by design, and alert on requests that cross it (pricing page,
read 9 November 2026).

**A newer tokenizer raises the token count at the same rate card.** Claude Opus 4.7 and
later models, Fable and Mythos included, use a tokenizer that produces approximately 30%
more tokens for the same input text than earlier models; the exact increase depends on
the content ([token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting),
read 22 October 2026). A migration from an older model at an unchanged per-token price
can therefore raise spend. Before moving a workload, count the same requests under the
current and the target model with the token counting endpoint (free, rate-limited) and
compare `input_tokens`; do not reuse counts measured on the older model, and do not
apply 30% to the bill, because output length changes with the model too.

### Fast mode pricing

Fast mode runs the same model at higher output tokens per second, at premium
pricing. It is **not a general tier** - the scope is narrow enough that it is easy to
over-plan for. Since 15 October 2026, Opus 5.5 fast mode is out of research preview: it
needs no beta header and no access request, and has a default fast-mode rate limit in
the Start, Build and Scale usage tiers. Opus 5 fast mode remains in research preview and
needs the `fast-mode-2026-02-01` beta header, with access through the account manager or
the waitlist:

| Model | Fast mode premium | Status (9 November 2026 unless dated) |
|---|---|---|
| Claude Fable 5.2 | 2x the standard rate | Available since its release on 9 November 2026; Mythos 5.2 also on the Claude API (its start date is not on Anthropic's pages, unconfirmed 15 December 2026) |
| Claude Opus 5.6 | 2x the standard rate (Anthropic managed; Google sets its own price on the other route) | Claude Models on Google Cloud only, both routes, since 21 December 2026. Elsewhere a fast request returns an error: use Opus 5.5 where that route offers its fast mode, else standard speed (read 26 December 2026) |
| Claude Opus 5.5 | 2x the standard rate | Generally available since 15 October 2026 |
| Claude Opus 5 | 2x the standard rate | Research preview: beta header, account-manager or waitlist access |
| Claude Opus 4.8 | None since 30 November 2026 | Removed: a fast request now returns an error (release notes, read 5 December 2026) |

Anthropic states the premium as "a multiplier on standard rates", and 2x is the ratio of
the published Fast and Standard rates (pricing page read 31 October 2026, unchanged on
9 November 2026); the hub carries the standard rate the multiplier applies to.

- **No Sonnet or Haiku Fast tier exists.** Fast mode is limited to the Opus models in
  the table and to Fable 5.2 and Mythos 5.2 (pricing page, read 9 November 2026).
- **Opus 4.7 Fast mode has been removed** - requesting it returns an error. On
  **Opus 4.6**, which has no fast mode, the failure mode is quieter: requests with
  `speed: "fast"` and the `fast-mode-2026-02-01` beta header run at standard speed
  (`usage.speed` shows `"standard"`), hence at standard rates (on Claude Models on
  Google Cloud, Anthropic managed, they return a 400 error), so a misconfigured client pays
  nothing extra but silently loses the latency it thinks it bought.
- **Opus 4.8 Fast mode was removed on 30 November 2026** (deprecated 30 October 2026).
  Since then, `speed: "fast"` on `claude-opus-4-8` returns an error and does not fall
  back to standard Opus 4.8, so a client still pinned to it fails outright; leaving
  `speed` out keeps the request on Opus 4.8 at the standard rate. The migration path is
  Opus 5.5, whose fast mode costs less per token because the same 2x sits on a lower
  standard rate. Sources:
  <https://platform.claude.com/docs/en/release-notes/overview> (30 October and
  30 November 2026, read 5 December 2026),
  <https://platform.claude.com/docs/en/build-with-claude/fast-mode>, Claude Code
  CHANGELOG 2.1.316.
- Fast mode pricing applies **across the full context window**, including
  requests over 200K input tokens - there is no separate long-context tier on top.
- **Claude API**, including Managed Agents, on Opus 5.5 and, in research preview through a waitlist, Opus 5 (Opus 4.8 until its
  removal on 30 November 2026); and, for **Opus 5.5
  but not Opus 5**, Claude in Microsoft Foundry on deployments hosted on Azure (not on Foundry
  deployments hosted on Anthropic), and Claude Models on Google Cloud (Anthropic managed)
  since 22 October 2026. **Fable 5.2** fast mode is on the Claude API, both Google Cloud
  routes (Anthropic managed, and Google managed at Google's prices) and Foundry
  deployments hosted on Anthropic. **Opus 5.6** fast mode is on the two Google Cloud routes
  only. No model's fast mode is on Amazon Bedrock or
  Claude Platform on AWS, so a Bedrock-based estate cannot use it at all.
- **On Microsoft Foundry the deployment, not the request, sets the speed.** Fast mode has
  its own model IDs ending in `-fast` (`claude-opus-5-5-fast`, `claude-fable-5-2-fast`,
  `claude-mythos-5-2-fast`); requests go to a deployment of that model and leave out
  `speed`, and a request that sets `speed` on a standard deployment returns an error. The
  control is therefore who may create a `-fast` deployment, and falling back on a 429
  means retrying on the standard deployment, which misses the prompt cache
  (<https://platform.claude.com/docs/en/build-with-claude/fast-mode>, read 13 November
  2026).
- **The access request no longer gates Opus 5.5.** Any key in the Start tier or above
  can send `speed: "fast"` and pay 2x, so the allow-list has to live in the gateway or
  client configuration, not in Anthropic's approval step. `usage.speed` in each
  response records which speed ran, which is the field to alert on.
- **Not compatible with the Batch API or Priority Tier.**
- Fast mode draws on **separate rate limits** from standard Opus.
- Switching speed mid-conversation **invalidates the prompt cache** - a Fast-mode
  fallback path that flips `speed` on retry silently loses cache reads, which can
  cost more than the latency it saves.

### Batch API pricing

50% discount on both input and output for every model: the Batch rate is half the Standard
rate in the table above, for every row, so it needs no table of its own (current figures:
<https://optimtoken.optimnow.io>). Fast mode is excluded. Most batches complete within an
hour; the ceiling is 24 hours. Results are retained 29 days.

Batch is the largest rate lever on this rate card that needs no commercial negotiation:
50% off, against a 2x Fast premium or a 1.1x residency multiplier. The gating question
is not price but whether the workload tolerates asynchronous completion, which makes it
a workload-classification exercise rather than a procurement one.

### Modifiers

- **US-only inference** (`inference_geo`): 1.1x on all token categories.
  Claude 4.6 and later models only - earlier models return a 400 error if the
  parameter is set. On Haiku 5.5 it also applies to the higher prices above a
  100K-token prompt
- **5-minute cache writes**: 1.25x on base input price
- **1-hour cache writes**: 2x on base input price
- **Cache reads**: 0.1x on base input price (90% discount) as the standard. Eight
  models read cheaper: Opus 5.5 and 5.6 and Sonnet 5.5 and 5.6 at 0.05x (95% discount), Fable 5.1 and
  5.2 and Mythos 5.1 and 5.2 at 0.025x (97.5% discount). Each moves the cache break-even for its tier
  ([Anthropic prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), read 27 October 2026;
  [pricing](https://platform.claude.com/docs/en/about-claude/pricing), read 26 December 2026)
- **Automatic caching**: a top-level `cache_control` on the request puts the breakpoint
  on the last cacheable block and moves it forward as the conversation grows, so no
  markers need maintaining. Not available on the legacy Bedrock integration (the
  `bedrock-runtime` endpoint, InvokeModel and Converse, for every model it serves), which
  returns a 400 error: use explicit breakpoints there
- **Isolation scope**: caches are isolated by workspace on the Claude API, Claude
  Platform on AWS and Microsoft Foundry, and only by organization on Bedrock and Claude
  models on Google Cloud (Google managed). Different organizations never share a cache
- **Modifiers stack** - Fast mode plus US-only inference compounds

**Cache break-even depends on the TTL, and the 1-hour TTL is not a free upgrade.**
At the 5-minute TTL a prefix pays for itself on the second request (1.25x write +
0.1x read = 1.35x, versus 2x uncached). At the 1-hour TTL the doubled write cost
needs at least two reads (2x + 0.2x = 2.2x versus 3x uncached). Choose the 1-hour
TTL for bursty traffic with gaps longer than five minutes, not as a default. On the
reduced-read models the write side is unchanged (1.25x and 2x), so the break-even
point in *requests* barely moves; what changes is the steady-state cost of a long
agentic session, where reads dominate: at 0.05x a 100K-token cached prefix re-read
on every turn costs half what it does at 0.1x. Verify the multiplier for the model
in use on the pricing page before quoting a session cost (list, Anthropic pricing
page, 1 October 2026).

**Total input is the sum of three usage fields.** `input_tokens` counts only the tokens
after the last cache breakpoint, so total input = `cache_read_input_tokens` +
`cache_creation_input_tokens` + `input_tokens`. A dashboard or unit-cost model that reads
`input_tokens` alone undercounts a cached workload and cannot price it, because each of
the three fields carries a different multiplier (prompt caching docs, 27 October 2026).

**Effort sets the token count the rate card is multiplied by.** `output_config.effort`
(`low`, `medium`, `high`, `xhigh`, `max`) steers every output token: thinking, tool
calls and response text. Thinking bills as output tokens at the full count generated,
whatever the response displays; `usage.output_tokens_details.thinking_tokens` gives its
share. It is soft guidance, not a token budget. Three mechanics move a forecast:

- **The default differs by model and by surface.** The API defaults to `high` on most
  models, Fable 5.2 included, and to `medium` on Opus 5.5 and 5.6, Sonnet 5.6 and Haiku 5.5; Claude apps
  and Claude Code run Fable 5.2 at `medium`. The same model costs differently per task
  depending on where it is called, and a request that omits `effort` runs one level
  lower after a move from a model that defaults to `high` (Opus 5, Sonnet 5.5) to one of these: if quality
  drops after that switch, set `effort` before blaming the model.
- **Thinking cannot be switched off on Fable and Mythos 5 and later, Opus 5.5 and 5.6, and Sonnet 5.6.** A
  Sonnet 5.5 workload that ran without thinking starts paying for thinking tokens on 5.6,
  where the old `between_tools` setting returns an error: move it to `low` effort and
  raise `max_tokens`, which now covers thinking too ([migration guide](https://platform.claude.com/docs/en/models/sonnet-5-6/migration-guide),
  read 26 December 2026). Effort and
  `max_tokens` are the spend controls left, and `max_tokens` caps one request,
  thinking included, not a whole agent turn.
- **Changing the top-level effort mid-conversation can invalidate the prompt cache**,
  because the value is rendered into the prompt. Hold it constant in a cached session,
  or use a per-message effort change (beta), which keeps the cache.

In Claude Code the level is each developer's choice unless an administrator sets it,
on subscription seats as on API keys. `maxEffortLevel` in managed settings caps it, for
every model or per model and on every provider, and the lowest cap from any scope
applies (v2.1.267 or later); `lockedEffortLevel` (v2.1.340, 8 December 2026) fixes it
for the organisation. That makes it the organisation-level lever on output tokens
([settings](https://code.claude.com/docs/en/settings) and
[changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md), read
12 December 2026; `lockedEffortLevel` was in the changelog only that day).

This is why the per-token ratios above do not rank models by cost. At 2x the Opus 5.5
token rate, Anthropic reports Fable 5.2 at roughly half the cost per task of Opus 5.5
at `high` effort on one coding benchmark, and under a tenth at `low` on another
evaluation (vendor benchmarks of 9 November 2026, not a forecast for another workload).
Run an effort sweep on the workload's own evals, set effort explicitly per workload,
and track cost per completed task (`finops-agentic.md`). Sources:
[effort](https://platform.claude.com/docs/en/build-with-claude/effort),
[steering thinking](https://platform.claude.com/docs/en/build-with-claude/thinking-steering-and-cost)
and the [Fable 5.2 announcement](https://www.anthropic.com/claude-fable-and-mythos-5-2),
read 14 November 2026.

### Refusals and fallback billing

Since 24 September 2026, a refusal that arrives **before any output** is billed at the
model's normal rates when its `stop_details.category` is `bio`, `frontier_llm` or
`reasoning_extraction`. Pre-output refusals in other categories are still not billed,
and a refusal that arrives **mid-stream** was always billed. The rule applies on every
platform that serves Claude: the Claude API, Claude Platform on AWS, Amazon Bedrock,
Google Cloud and Microsoft Foundry. Refused requests also count against rate limits.

When a fallback model retries a refused request, the refused attempt is billed in
addition to the retry whenever it was mid-stream or in a billed category. Fallback
credit is unchanged: it offsets only the retry's prompt-cache miss, not the refused
attempt. Two practical consequences:

- **Reconcile from `usage.iterations`**, the per-attempt billing record, not from the
  top-level `usage` block, which can understate a request that fell back.
- **Treat the billed-category list as volatile.** Anthropic states it may change; a
  workload with a high refusal rate in those categories should be cost-monitored on
  refusals specifically, not just on tokens.

Sources: <https://platform.claude.com/docs/en/release-notes/api> (24 September 2026)
and <https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback>
(read 2 October 2026).

### Tool charges

*Mechanics from the pricing page, read 9 November 2026; the page carries the rates.*

| Tool | Pricing |
|---|---|
| Web search | A flat meter per 1,000 searches, plus the search results as standard input tokens. Each search counts once whatever the number of results; a search that fails with an error is not billed |
| Code execution | 1,550 free hours/month per org, then a flat rate per container-hour (5-minute minimum billed execution time). **Free** when the request also includes web search or web fetch (tool versions `20260209` or later) |

The search count is reported in `usage.server_tool_use.web_search_requests`, not in
the token counts, and `max_uses` caps it per turn. How this unit compares with the
search tools of OpenAI, Google and Microsoft and with a separate search API is in
`finops-agentic.md`, "Web search and grounding tools - what the meter counts".

---

## Claude Managed Agents: new cost dimension

> **Status (verified August 2026).** Managed Agents is a documented beta with a
> published API surface and, since this section was last revised, **published
> pricing**: tokens at standard model rates plus a flat session-runtime rate per
> session-hour. The architecture and billing model below are from Anthropic's
> documentation. On Amazon Bedrock (beta since 1 December 2026) AWS operates and bills
> it, with no session-hour charge: see "Billing model differences from standard API".

### What Managed Agents are

A server-managed, stateful agent surface. Anthropic runs the agent loop and hosts a
per-session container where the agent's tools execute. The object model matters for
cost attribution:

| Object | What it is | Cost relevance |
|---|---|---|
| **Agent** | A persisted, versioned config (model, system prompt, tools, MCP servers, skills). Created once, reused | No direct cost; the `model` field on it sets the token rate for every session |
| **Session** | One stateful run against an agent, in an environment | The unit to attribute cost to. Carries `usage` |
| **Environment** | A reusable template for provisioning containers | Cloud (Anthropic-hosted) or self-hosted (your infrastructure) |
| **Container** | Where tools execute - bash, file ops, code | The runtime cost surface, and the reason session cost is not purely token-driven |

Three properties change the cost shape versus plain API calls:

- **Sessions are long-lived and can run autonomously.** A scheduled deployment fires
  sessions on a cron cadence with no human in the loop, so cost accrues without an
  interactive trigger to notice it.
- **Context compaction and prompt caching are built in.** Long sessions do not scale
  cost linearly with turn count the way a naive multi-turn loop does.
- **The self-hosted environment option moves tool execution to your own
  infrastructure**, which shifts that portion of the cost from Anthropic's bill to
  your cloud bill. That is an attribution change, not a saving - budget for it in
  the right place.

### Billing model differences from standard API

Anthropic's published billing model has exactly **two dimensions**, and idle time is
not billed.

*Managed Agents pricing page, read 9 November 2026:*

| Dimension | Rate | Metering |
|---|---|---|
| Tokens | Standard model rates (see pricing table above) | All tokens consumed by the session. Prompt-caching multipliers apply identically; Fast mode premium applies if the agent's `model.speed` is `"fast"`; the 1.1x US-residency multiplier applies if `model.inference_geo` is `"us"` |
| Session runtime | A flat rate per session-hour (pricing page; the worked example below carries the dated figure) | Metered to the millisecond, and **only while the session status is `running`**. Time spent `idle`, `rescheduling`, or `terminated` is not billed |

What changes this model, by platform:

- **The Batch API discount does not apply** - sessions are stateful and interactive;
  there is no batch mode.
- **On Amazon Bedrock, AWS operates and bills it (beta since 1 December 2026), with no
  Managed Agents or session-hour charge.** You pay Bedrock token rates for the Claude
  model plus the AWS resources the agent uses. Its built-in tools run in your own AWS
  account or on your own machine; on Amazon Bedrock AgentCore Runtime each session gets
  its own container, and MCP tools are reached through AgentCore Gateway. The cost
  therefore moves from one Anthropic line to Bedrock token lines and AgentCore lines on
  the AWS bill, and a cost view of one agent has to join the two
  ([AWS announcement](https://aws.amazon.com/about-aws/whats-new/2026/12/claude-managed-agents-amazon-bedrock-preview/),
  which calls it a preview, and
  [Claude docs](https://platform.claude.com/docs/en/managed-agents/amazon-bedrock), both
  read 5 December 2026).
- **Not available on the Google-managed Google Cloud route.** Claude Models on Google
  Cloud (Anthropic managed) carries it since 22 October 2026, billed through Google Cloud
  Marketplace. On Claude Platform on AWS, session charges convert to CCUs at the
  standard rate.
- Session runtime **replaces** the code-execution container-hour billing - you are
  not billed container hours on top of it.

### FinOps implications

- **Two meters, not one**: token spend still dominates for most workloads (a
  one-hour Opus 5 session consuming 50K in / 15K out is ~$0.63 of tokens and $0.08 of
  runtime at the 9 November 2026 list rates, so the runtime meter is about an eighth of
  the token meter), but long-running low-token agents invert that ratio
- **Idle time is free** - there is no always-on charge for a session waiting on
  input, so keeping sessions open is an attribution question, not a cost one
- **Harder attribution**: Agent costs spread across multiple invocations vs discrete API calls

---

## Fast mode: key FinOps risks

The premium is **2x** and Fast mode exists only on the models listed in the pricing
section. Changing `speed` **invalidates the prompt cache**, which raises the cost of the
next request; it does not reprice earlier ones, and the distinction matters when
explaining a bill to a customer. Anthropic's cost-governance release (model entitlements,
spend dashboard, threshold alerts) makes admin-level spend controls first-class.

### What Fast mode is

Fast mode runs the same model at up to 2.5x higher output tokens per second. It is not
a different model, and it is not a general tier - see the pricing section above for the
model and platform restrictions, which are narrow enough to change whether it is a
governance concern for a given estate at all. It was released in Claude Code v2.1.36
on 7 February 2026.

### Why it is a FinOps risk, not just a developer feature

- **Extra usage channel**: Fast mode tokens do not count against plan included usage.
  They are billed at the Fast mode rate from token one, even if plan usage remains.
- **Sticky across sessions**: Once enabled in Claude Code, Fast mode persists unless
  explicitly disabled. This makes it an unintentional overage driver.
- **Cache loss on speed switch**: Changing `speed` mid-session invalidates the
  prompt cache, so the next request re-reads the whole conversation context at
  full Fast mode uncached input rates. The effect on the bill resembles a
  retroactive repricing, but the mechanism is a lost cache, not a recharge of
  earlier requests.
- **Mostly outside cloud provider routes**: Fast mode is unavailable on Amazon Bedrock
  and Claude Platform on AWS. Elsewhere it depends on the model: Opus 5.6 fast mode runs on the two Google Cloud
  routes only; Opus 5.5 fast mode runs
  on Microsoft Foundry deployments hosted on Azure (since 15 October 2026) and on Claude
  Models on Google Cloud (Anthropic managed, since 22 October 2026); Fable 5.2 and Mythos
  5.2 fast mode run on both Google Cloud routes, the Google-managed one (Vertex AI) at
  Google's prices, and on Foundry deployments hosted on Anthropic (the model table on the
  fast mode page, read 13 November 2026). Where the route is missing, Opus 5.5 and Fable
  5.2 fast traffic moves spend from consolidated cloud agreements to direct Anthropic
  invoices; Opus 5.6 fast mode cannot be bought direct.

### Context window pricing - per-model, not uniform

Long-context pricing is **not uniform across the Claude line-up.** Practical state
as of 9 November 2026 (5.6 models read 26 December 2026):

- **The current generation** (Fable 5.2 / 5.1 / 5, Opus 5.6 / 5.5 / 5 / 4.8 / 4.7 / 4.6,
  Sonnet 5.6 / 5.5 / 5 / 4.6) carries a **1M-token context window at standard rates** - it is
  both the default and the maximum, with no beta header and no long-context premium.
  For these models the "1M context cliff" no longer exists.
- **Haiku 5.5 brings a cliff back, at 100K tokens.** Its window is 1M, but a request
  whose prompt passes 100K tokens, cache reads and writes included, pays 5x on input,
  output and caching for that whole request. Each request is priced on its own, so the
  exposure is the share of requests that cross, not the average prompt length.
- **Haiku 4.5** remains on a 200K window. That is a capacity limit, not a pricing
  tier: there is no premium band above it, the request cannot exceed it.
- **Older models reached 1M via a beta header and paid premium rates above 200K input
  tokens, until Anthropic retired that beta on 30 April 2026** (Sonnet 4.5 and Sonnet 4).
  The header now has no effect and a request above 200K returns an error, so an estate
  still pinned to one of those has a hard 200K limit, not a pricing cliff (release notes,
  read 15 December 2026).
- **Features that inflate context** (tool results, retrieval dumps) consume the window
  like any other input. On the current generation they cost the flat rate; the
  exposure is context-window exhaustion and token volume, not a rate cliff.

**FinOps action:** before quoting that "long context is now free", check the specific
model and beta-header combination the customer is using. The per-model picture
matters for forecasts. The AI dev tools reference (`finops-ai-dev-tools.md`) carries
the same warning for Anthropic-backed coding workflows.

Source: https://platform.claude.com/docs/en/about-claude/pricing

---

## Governance controls

### Fast mode controls available to admins

- Fast mode for Teams and Enterprise plans is **disabled by default** and requires
  explicit admin enablement (this is the Claude plan setting; on the API, Opus 5.5 fast
  mode has needed no access request since 15 October 2026, see "Fast mode pricing")
- Fast mode requires usage credits (formerly extra usage) to be turned on

**Recommended policy:**

| Scenario | Fast mode policy |
|---|---|
| Interactive debugging, urgent fixes | Allowed |
| CI/CD pipelines | Not allowed |
| Batch jobs or background agents | Not allowed |
| Production usage | Require approval or alerting |

### Native cost governance tooling (July 2026)

As of July 2026, Anthropic released a set of native cost governance features - without
an accompanying model release - that directly address cost visibility and governance
gaps previously flagged in this file. **Scope note:** the release targets **Claude
Enterprise** plan admins (covering Claude chat, Cowork, and Claude Code seat usage);
it is not a billing surface for raw API platform spend:

| Feature | What it does |
|---|---|
| Spend dashboard | Admin analytics showing usage and cost by group and by user, with output (artifacts, files edited, skills/connectors used) shown next to cost |
| Model entitlements | Admin control over which models are available per role or org-wide, and which model new conversations default to (chat, Cowork, Claude Code) |
| Threshold alerts | Admins notified at 75% and 90% of an org-level spend limit; users notified in-app at 75% and 95%, with in-product limit-increase requests |
| Admin API | Programmatic spend controls - automate limit-increase reviews, flag members near their spend limit, detect rapidly changing usage |

**Assessment (as of July 2026):** this is a meaningful step toward native cost
governance, but Finout's analysis suggests it is not yet a complete solution -
notably around granular allocation and cross-workload attribution, and it does
not cover raw API platform spend. Project tags and chat and session tags (December
2026, "Enterprise billing context" below) have since added a native allocation key.

**Additional native signal (as of August 2026):** Claude Code now surfaces gateway
spend limit warnings proactively - displaying the spending cap, reset time, and
operator message directly in usage warnings, rather than failing silently or only
after the cap is hit. This gives teams enforcing per-user or per-team budget caps
an additional native cost-governance signal alongside the July 2026 Enterprise
admin tooling, reducing surprise overage incidents. See the "Cost tracking for
Claude Code" section in `finops-ai-dev-tools.md` for detail.

**Prompt-cache visibility (Claude Code v2.1.251, 28 August 2026):** the `/cost`
command now shows a per-session prompt-cache line (hit ratio, misses, tokens
re-cached, warm or cold), with a matching `prompt_cache` object for status-line
scripts; it covers the main conversation only, not subagents. That signal ties
directly into the cache multiplier mechanics documented above (5-minute writes at
1.25x, 1-hour writes at 2x, reads at 0.1x): it lets teams confirm that prefixes are
being read back rather than silently re-written at full rate - the exact
break-even question raised in the "Modifiers" section. The same release added a
spend-limit bar to `/usage` and a `rate_limits.spend_limit` status field, but only
for developers behind a self-hosted Claude apps gateway with spend limits
configured; Console, Team and Enterprise users do not see it. See the "Cost
tracking for Claude Code" section in `finops-ai-dev-tools.md` for detail. Sources:
https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md (2.1.251),
https://code.claude.com/docs/en/costs.

Sources: [Anthropic - New analytics and cost controls for Claude Enterprise](https://claude.com/blog/giving-admins-more-visibility-and-control-over-claude-usage-and-spend) (primary),
[Anthropic keeps signaling where AI cost governance needs to go](https://www.finout.io/blog/anthropic-keeps-signaling-where-ai-cost-governance-needs-to-go.-its-not-all-the-way-there-yet) (Finout commentary).

### Managed Agents governance

| Control | Recommendation |
|---|---|
| Agent creation | Require approval for production agents |
| Resource limits | Set maximum runtime hours per agent |
| Session timeout | Configure automatic session termination |
| Cost alerts | Monitor runtime costs separately from API usage |

### Workload segmentation: interactive vs batch vs autonomous

| Workload type | Recommended configuration | Rationale |
|---|---|---|
| Interactive / low-latency | Standard mode | Baseline cost |
| Urgent / developer flow | Fast mode (governed) | Justified premium |
| Batch, async, non-latency-sensitive | Batch API | 50% token discount |
| Autonomous agents | Managed Agents | Persistent state, sandboxed execution |

### Monitoring checklist

- [ ] Track total token usage against the model's context window (1M on the current
      generation, 200K on Haiku 4.5) and, on Haiku 5.5, the share of requests whose
      prompt passes 100K tokens, which bill at 5x
- [ ] Monitor cache reads and writes that contribute to the input token count
- [ ] Monitor Fast mode activation per user or team
- [ ] Treat web search and code execution as separate cost centres with their own budgets
- [ ] Detect Fast mode usage in CI/CD or batch jobs (anomaly detection)
- [ ] Track Managed Agent session-runtime hours and the tokens each session consumes
      (the only two billing dimensions)
- [ ] Find sessions left `running` rather than `idle`: runtime bills only while running,
      and idle time is free
- [ ] Use Anthropic's native spend dashboard for organisation-level spend visibility (as of July 2026)
- [ ] Configure native threshold alerts for spend limits per team or workload
- [ ] Apply model entitlements to restrict access to premium models/tiers where appropriate
- [ ] Integrate Anthropic's spend and entitlement APIs into existing FinOps tooling

---

## Named risk pattern: enterprise connector-rollout bill shock

A specific, repeatable way Enterprise spend blows past forecast - worth naming because
the mechanics are predictable and the mitigation is entirely pre-emptive.

**Mechanics.** A connector or feature reaches general availability and ships enabled by
default (a new data connector, a broadened context default, an agentic capability).
Multiply three factors:

1. **Default long-context processing.** The connector pulls large context - documents,
   retrieval dumps, connected-app data - into each request by default. On Haiku 5.5,
   every request whose prompt passes 100K tokens bills at 5x (see "Context window pricing -
   per-model, not uniform" above); even where pricing is flat, the input volume per call jumps.
2. **Thousands of seats.** Enterprise billing is usage-based and usage cannot be fully
   disabled, so a default-on capability activates across the whole seat count at once,
   not a pilot group.
3. **Low-attention periods.** A rollout timed just before holidays or quarter-end runs
   for days or weeks with nobody watching the console, and the usage compounds silently.

**The detection gap.** None of the three factors trips a spike alert on its own, and the
cost report is daily-grained and lags. The first unambiguous signal is the invoice - by
which point a full period of premium-context spend across the seat base has already
accrued.

**Mitigation - all pre-emptive:**

- **Stage the rollout.** Enable the connector for a pilot cohort first, measure
  cost-per-seat and the context-length distribution, and extrapolate to the full seat
  count before switching it on org-wide. A default-on GA flip across thousands of seats
  is the thing to avoid.
- **Set org-level threshold alerts before the flip, not after.** Use the native
  threshold alerts and Admin API from the native cost governance tooling table above
  (org-level 75% / 90% notifications, programmatic detection of rapidly changing usage)
  so a runaway rollout surfaces within the day rather than on the invoice.
- **Watch the leading indicators from the monitoring checklist above** - total tokens
  across the context window and Fast mode activation - during the rollout window
  specifically, including over holidays.
- **Constrain the default** where the connector allows it: cap default context scope and
  require opt-in for the largest-context modes rather than shipping them default-on.

This is the Anthropic-specific instance of the general discipline in
`finops-anomaly-management.md`: a masked, non-spiky cost increase that only usage-side,
pre-configured detection catches in time.

---

## Cost allocation

### What to allocate

Anthropic billing has distinct cost categories that should map to separate allocation
dimensions:

| Category | Allocation approach |
|---|---|
| Base token usage (input/output) | Team / project / environment |
| Fast mode overage | Developer or workflow that enabled it |
| Model tier usage (Opus/Sonnet/Haiku) | Feature or use case requirements |
| Tool usage (web search, code execution) | Function / use case |
| Batch API usage | Workload type |
| Managed Agent runtime | Agent owner / business process |
| Managed Agent session tokens | Agent owner / business process, beside the runtime meter |
| Customer-paid usage (Linked billing, beta) | Off your invoice: log each request's `billing_policy` beside the feature, since the reports do not say who paid |

### Enterprise billing context

- Enterprise billing is usage-based; usage cannot be fully disabled
- Older seat-based enterprise billing models will transition at renewal to a single
  Enterprise seat model with usage-based billing
- Admin controls, spend caps, and usage analytics are available as part of business plans
- Managed Agents have separate billing and may require additional enterprise agreements
- **Project tags are the native chargeback key for Claude Enterprise.** An organisation
  owner creates a tag key in claude.ai (`cost_code`, for example), reports then group
  usage and cost by its values, and since 10 December 2026 the Admin API (beta, header
  `ce-project-tags-2026-10-09`, eligible organisations) lets your own system set each
  project's value from the CMDB or finance system. A project can carry several tags,
  with one value per tag key. Usage counts toward the value the project had when the usage occurred, so a
  retag does not restate past spend: tag projects before usage starts, and read a retag
  as effective from its date. Since 16 December 2026 work outside projects can carry the
  same tag (beta): an owner sets the tag's *Chats and sessions* setting, off by default,
  to Optional or to Required (users must set a value on new chats and sessions; the tag
  must use predefined values), members
  then tag their chats and their Claude Code and Cowork sessions, and the Usage and Cost
  Analytics API reports by tag across projects, chats and sessions. A report by project
  tag alone still counts that usage but lists it under no tag value, so a chargeback built on project tags
  under-reports: set the tag to Required where chargeback depends on it, and show the
  untagged remainder as its own line. Console organisations have no project tags and
  break cost down by workspace. Sources:
  [project tags](https://platform.claude.com/docs/en/manage-claude/project-tags) and
  [release notes](https://platform.claude.com/docs/en/release-notes/overview), read
  12 December 2026;
  [chat and session tags](https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api/projects-and-project-tags/chat-and-session-tags)
  and the [tag settings article](https://support.claude.com/en/articles/18251257-track-spend-by-cost-code-with-project-tags),
  read 19 December 2026.
- **Restate the November and December 2026 chargeback.** Since 22 December 2026 the
  Enterprise cost and usage reports show some costs during the month instead of after it
  closes. They are not new charges, but totals saved before that date can be too low: request both
  months again (December once more after it closes), replace the saved rows and post the difference as an adjustment. As a
  standing rule, replace recent days instead of merging them, keep a line for rows with no
  model (code execution, some flat fees) or no product, and reconcile the per-user total
  with the organisation total: `user_usage_report` and `user_cost_report` leave out usage
  from the most recent hours that has no user yet, and a later refresh assigns one only if
  there is one
  ([release notes](https://platform.claude.com/docs/en/release-notes/overview),
  [Analytics API](https://platform.claude.com/docs/en/manage-claude/analytics-api), read
  26 December 2026). No month has a final date (`finops-for-ai.md`).
- **Linked billing (beta, 17 November 2026) moves a customer's token cost off your
  invoice.** A company building on Claude lets a customer link its own Claude
  organisation, then names the payer on each `/v1/messages` or `/v1/chat/completions`
  request: `billing_policy` with `bill_to: "user_profile"` bills the customer,
  `bill_to: "self"` or no field bills you (beta header `user-profiles-billing-2026-10-01`).
  Unit economics need that split per request: customer-paid requests still count in your
  Console's requests and tokens, add 0 to `amount` and their list price to `list_amount`
  in the cost API, and no field or `group_by[]` value says who paid, so log it yourself.
  It is also an availability dependency: the customer can set a spend cap for your app or
  unlink it, and its requests are then refused (402 at the cap, 403 once unlinked), never
  billed to you; serving them at your cost means resending with `bill_to: "self"`. Only
  organisations that pay Anthropic directly (prepaid credits or invoice) qualify, not
  those billed through a cloud marketplace; Message Batches and billable code execution
  cannot bill the customer, and your organisation's rate limits and data retention apply,
  not the customer's. Sources:
  [release notes](https://platform.claude.com/docs/en/release-notes/overview) and
  [Linked billing](https://platform.claude.com/docs/en/manage-claude/oauth-apps/organization-billing-connections),
  read 21 November 2026.

---

## FinOps considerations

### Forecasting

A forecast based solely on base token pricing is insufficient:
- Fast mode doubles the unit price on the models that offer it (Google sets its own price on its managed route)
- Model choice spans an 80x range per token across the current lineup (Haiku 5.5 below
  a 100K-token prompt to Fable 5.2, per the pricing table above), against 10x from
  Haiku 4.5 to Fable 5: the cheap end moved further than the expensive one, which
  makes routing the lever and the Haiku 5.5 threshold the trap
- Tool usage adds call-based meters that are independent of token volume
- Managed Agents add runtime-based costs that scale differently than token usage
- Behavioural effect: lower latency reduces friction, which increases usage volume
  (more calls, longer sessions, more tool invocations)

### Provider strategy

Fast mode's exclusion from Bedrock and Claude Platform on AWS, and its model-by-model
reach on Google Cloud and Foundry (Opus 5.6 on Google Cloud only; Opus 5.5 not on Vertex AI; Fable 5.2 and Mythos 5.2
not on Azure-hosted Foundry deployments), is a deliberate channel choice. If your strategy relies on CSP-consolidated billing and commitment vehicles,
this feature gap introduces spend fragmentation that governance must account for.
Managed Agents further fragment spend as they represent a distinct service tier, except
on Amazon Bedrock, where they bill as Bedrock tokens and AgentCore usage on the AWS bill
(see "Billing model differences from standard API").

On Google Cloud the gap has a second route since 22 October 2026. Claude Models on
Google Cloud (Anthropic managed) is the Claude API operated by Anthropic and reached
through a Google Cloud project: Fast mode on Opus 5.5 and 5.6 and Managed Agents run there,
usage is metered in Claude Consumption Units on the Google Cloud bill with no separate
Anthropic invoice, and it counts toward a Google Cloud spend commitment as other
Marketplace purchases do. The Google-managed route (Vertex AI) stays as described
above. Two things to settle before moving traffic: setup creates a new Anthropic
organisation per Google Cloud project, separate from any existing one, Claude
Enterprise included; and an existing discount has to be agreed with the account team
first, because discounts cannot be applied to past usage. Source:
<https://platform.claude.com/docs/en/build-with-claude/claude-models-on-google-cloud/anthropic-managed>

Microsoft Foundry now uses the same unit. New Claude deployments bill in CCU on one Azure
Marketplace meter that replaces the per-model token meters: usage is priced at Anthropic's
per-model rates in effect at call time, any private-offer discount is applied at that step,
and the dollar amount converts to CCU at a fixed price published on the Marketplace offer,
metered hourly and invoiced monthly in arrears with no prepaid CCU. CCU spend decrements a
MACC as other Marketplace consumption does; CCU billed on another cloud does not. Foundry's
cost estimates exclude private-offer discounts, and deployments created before CCU became
generally available stay on per-model billing until redeployed, so an estate shows two
shapes for a while. Allocation is in `finops-azure-openai.md` ("Tagging strategy for Azure
OpenAI"). Source:
<https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models-billing>
(updated 27 October 2026).

### Cross-provider applicability

The same pricing pattern is emerging across providers (OpenAI speed tiers and background windows,
batch discounts, managed services). The governance posture built for Anthropic - tier
detection, anomaly detection, cost allocation by feature/team/environment, guardrails
for premium modes and managed services - is reusable across the GenAI vendor landscape.

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*