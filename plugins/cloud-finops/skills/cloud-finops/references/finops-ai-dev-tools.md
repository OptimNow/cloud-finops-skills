---
name: finops-ai-dev-tools
fcp_domain: "Optimize Usage & Cost"
fcp_capability: "Usage Optimization"
fcp_capabilities_secondary: ["Allocation", "Licensing & SaaS"]
fcp_phases: ["Optimize"]
fcp_personas_primary: ["FinOps Practitioner", "Engineering"]
fcp_personas_collaborating: ["Procurement", "Finance"]
fcp_maturity_entry: "Walk"
business_coverage: ["saas:ai:deep", "saas:saas:deep", "saas:waste:deep", "saas:bill:partial", "saas:budget:partial", "saas:commitments:partial"]
questions:
  - q: "Our AI coding tool spend tripled in 6 months. How do we control it without banning the tools?"
    persona: "AI product owner"
    section: "Optimisation levers"
  - q: "Cursor, Copilot, Claude Code or Codex: how does each one bill us, and which model fits our team?"
    section: "Two billing architectures"
  - q: "How do we attribute Claude Code or Codex API spend to developers and projects?"
    section: "Cost attribution patterns"
  - q: "Why does a developer's Cursor bill vary so much from month to month?"
    section: "Token rate variability"
  - q: "Do MCP servers and context files make every coding session more expensive?"
    section: "context-load tax"
  - q: "Why does our LiteLLM budget block Claude Code when we have barely spent anything?"
    section: "For BYOK tools (Claude Code, Codex)"
  - "Nos dépenses d'outils de codage IA explosent : comment les encadrer sans les interdire ?"
---

# FinOps for AI Coding Tools

> Cost governance for AI-assisted development tools - covering seat-based IDE assistants
> (Grok Build, GitHub Copilot, Devin Desktop) and BYOK coding agents (Claude Code, OpenAI Codex).
> Billing models, cost drivers, attribution patterns, and optimisation levers.
>
> GitHub Copilot's plan structure, AI credits and dated billing changes are in
> `finops-github-copilot.md`; this file keeps Copilot in the cross-tool comparisons.

---

## Why AI dev tools need a distinct FinOps approach

AI coding tools do not fit cleanly into existing cost management categories. They are not
pure SaaS (because variable token costs can exceed the subscription). They are not cloud
infrastructure (because there are no resources to tag or rightsize). They sit in between,
and neither your SaaS management playbook nor your cloud FinOps playbook fully covers them.

The adoption pattern is also distinct. A handful of developers try the tool, productivity
gains spread by word of mouth, and within months the entire engineering organisation is
using it. Spend follows the same curve, but visibility does not. Finance sees a growing
invoice with a single number. Engineering cannot explain what is behind it.

This makes AI dev tools a FinOps blind spot in many organisations - growing fast, poorly
attributed, and governed reactively if at all. For forecasting, treat the day governance
clears general access as a step in spend, and forecast from adoption rate per business
unit times a cost-per-user target (`finops-forecasting.md`, "Volatile and AI workloads").

---

## Two billing architectures

The most important structural distinction in this category is who controls the API calls.
This determines what cost data you can access, what attribution is possible, and which
optimisation levers are available.

### Seat + usage (vendor-mediated)

Tools like Grok Build, GitHub Copilot, and Devin Desktop manage the API routing. You pay the tool
vendor, not the model provider. The vendor decides which models are available, how tokens
are consumed, and what cost data to expose through dashboards or APIs.

**Consequence for FinOps:** your cost visibility is limited to what the vendor chooses to
surface. You cannot inject metadata at the request level. Attribution depends on the
vendor's admin tools, which are typically basic - raw data by developer email, no native
team grouping, no trending, no alerting. To judge a vendor's credit or token price
against the model maker's API, see `finops-sam.md`, "Credit-priced AI products".

### BYOK / API-direct

Tools like Claude Code and OpenAI Codex (in API key mode) use your own API key to call
model providers directly. You pay Anthropic or OpenAI, not the tool vendor. The tool is
a client; the billing relationship is between you and the model provider.

**Consequence for FinOps:** you have full control over the billing pipeline. You can route
requests through an API gateway (like LiteLLM), inject metadata (team, project, cost
centre) at the request level, set per-team budgets, and build custom dashboards. But you
also have no vendor-side cost dashboard unless you build or buy one.

### Architecture comparison

| Dimension | Seat + usage (vendor-mediated) | BYOK / API-direct |
|---|---|---|
| Examples | Grok Build, Copilot, Devin Desktop | Claude Code (API key mode), Codex CLI (API key mode) |
| Who you pay | Tool vendor | Model provider (Anthropic, OpenAI) |
| Billing model | Subscription + token overage | Direct API token consumption |
| Cost visibility | Vendor dashboard / Admin API | API provider billing + custom tooling |
| Attribution control | Limited to vendor-exposed fields | Full (proxy, metadata injection, virtual keys) |
| Team-level allocation | Manual rollup from developer emails | Native via API gateway team tags |
| Budget enforcement | Vendor plan caps (if available) | Per-key or per-team budget caps at the gateway |

---

## Grok Build, formerly Cursor (primary deep-dive)

Grok Build (formerly Cursor) is one of the most widely adopted AI coding assistants, and its cost mechanics
are a template for evaluating any seat + usage tool.

### Pricing model

Grok Build has two cost layers: a fixed subscription and variable usage-based token charges.

**Current plans (read 17 October 2026).** The product is sold through the X
Subscription and trades as Grok Build (cursor.com pages redirect to grok.com, read
10 December 2026); each paid plan includes one usage pool shared with Grok.
Two changes alter the cost shape, not only the price:

- **The pool covers Grok Build's own models only** (Grok and Composer). Claude, GPT and
  Gemini sit outside it: on Premium and above they bill at API list price from the first
  request, paid from prepaid credit, and on Teams and Enterprise at API list price plus a
  Token Rate, a flat surcharge per million tokens. Plus has no
  third-party models at all. A team that relies on Claude or GPT inside Grok Build has moved
  from a seat with an included allowance to metered spend from token one.
- **The pool resets weekly, not monthly.** Usage reports and forecasts built on a
  monthly pool now misread when the allowance runs out.

| Plan | Pool size (relative to Plus) | Third-party models |
|---|---|---|
| Plus | 1x | Not available |
| Premium | 4x | API list price from first request |
| Super | 15x | API list price from first request |
| Ultra | 50x | API list price from first request |
| Teams (a Premium, Super or Ultra seat) | Matches the seat tier | API list price plus Token Rate |
| Enterprise | Pooled usage | API list price plus Token Rate |

On Teams and Enterprise, the Router's Balance and Intelligence modes choose a Grok Build or
a third-party model per request; a route to a third-party model bills as third-party
usage, so the router can create spend nobody chose. Cost mode always draws from the
pool. Prepaid credit pays for third-party models and for Grok Build's own models beyond the
pool, and each top-up expires 365 days after purchase; Auto Top-up refills it below a
threshold, and a monthly additional-usage limit caps paid usage whatever the credit
balance. Sources: [models and pricing](https://docs.grok.com/build/agents-window/models-and-pricing),
[pricing](https://grok.com/pricing) (read 17 October 2026, lineup and pool ratios unchanged
on 10 December 2026; no start date stated).

**Legacy plans keep working as they are.** Hobby, Start, Pro, Pro+, Ultra and Teams
Standard and Premium seats keep two monthly pools (Included Models and Other Models) and
on-demand usage. The table below describes them (structure as read on the pricing page in
August 2026; the page no longer lists these plans, so a legacy seat's price is read from
the invoice).

| Plan | Seat | Included usage | Overage billing |
|---|---|---|---|
| Hobby (free) | Free | Limited requests and completions | Not available |
| Pro | Individual tier | A monthly usage pool worth the seat price | Per token at model rates |
| Pro+ | Higher individual tier | ~3x the Pro usage pool | Per token at model rates |
| Ultra | Top individual tier | ~20x the Pro usage pool | Per token at model rates |
| Teams Standard (was "Business") | 2x the Pro seat, per seat | Usage pool per seat | Per token at model rates |
| Teams Premium | 6x the Pro seat, per seat | Larger pool per seat | Per token at model rates |
| Enterprise | Custom | Custom | Custom |

Annual billing on Pro took about 20% off the monthly seat price. The pool ratios in the
table and this discount are no longer on Grok Build's pages, which say only that Pro+ and
Ultra include more of each pool than Pro: treat them as unconfirmed (15 December 2026). Grok Build renames and
restructures tiers frequently - check which lineup each seat is on before building a seat
forecast, because a mixed estate of legacy and current plans has two cost shapes.

### Token rate variability

Token rates depend on which model handles the request. This is the cost variable with the
widest range:

- **Auto mode** (Grok Build's default routing) has three modes: Cost (classic Auto, the
  only mode on individual plans) bills as an included-model request and draws from the
  weekly pool whatever model serves it; Balance and Intelligence (Teams and Enterprise
  with the Router on) bill at the routed model's list price, so their cost tracks the
  routing mix (models and pricing page, read 15 December 2026)
- **First-party models** (Composer, Grok variants): included in the plan's weekly pool;
  beyond the pool they bill from prepaid credit at per-token rates published on the
  models and pricing page
- **Third-party models** (e.g. the Claude Opus family): on legacy plans they draw from
  the "Other Models" pool and then bill at the provider's rate (no longer stated on the
  current page, unconfirmed 15 December 2026); on current plans they
  bill at API list price from the first request, outside the pool (see "Current plans"
  above)

A 10-50x gap exists between the cheapest and most expensive models available in Grok Build.
Even small shifts in model distribution across a team show up on the invoice fast.

### Max mode

Max mode (legacy request-based plans only) extends a model's context window beyond its
default limit, which increases input token consumption per request. It is a legitimate feature for working with large codebases, but
if enabled organisation-wide by default, the token consumption increase may not be
justified for every use case.

### Cost drivers

Four dimensions explain what is behind a Grok Build invoice:

| Dimension | What it reveals | FinOps action |
|---|---|---|
| **Model mix** | Which models are consuming tokens | Steer simple completions to cheaper models |
| **Token type split** (input vs output) | Whether context or generation drives cost | High input = large context windows or max mode; High output = heavy generation tasks |
| **Per-developer variance** | Outliers in usage patterns | Investigate 5x+ gaps between teams - productivity signal or model mismatch |
| **Included vs overage ratio** | Whether the plan tier fits actual usage | If most spend is overages, the plan is undersized or usage patterns have shifted |

### Built-in cost tracking and its limits

Grok Build's Admin API (Enterprise in its API overview, Team and Enterprise on its dashboard
page; read 10 December 2026) provides structured data by model, token type, and
developer email. This is useful raw data, but it is not a cost management tool:

- No trending (month-over-month spend changes)
- No alerting in the API; dashboard email spend alerts do not stop usage
- Team grouping through Enterprise billing groups or team directory groups (spend and policy within one team); otherwise developer emails
- No cross-provider view (Grok Build spend is isolated from cloud and direct API spend)

For small teams, pulling Admin API data into a spreadsheet may be sufficient. For
organisations with dozens or hundreds of developers across multiple teams, you need
tooling that handles aggregation, team allocation, and alerting. Third-party FinOps
platforms (Vantage, CloudZero, Finout) support Cursor (now Grok Build) natively and can provide this
layer.

---

## Claude Code

Claude Code is a terminal-based coding agent built by Anthropic. It has two access paths,
each with a different billing model.

### Subscription access

*Plan structure as read on claude.com/pricing, 9 November 2026; the page carries the seat
prices.*

| Plan | Price relative to Pro | What you get |
|---|---|---|
| Pro | 1x | Claude Code access, current Sonnet and Opus models, the baseline usage allowance per 5 hours and per week |
| Max | 5x | 5x the Pro usage allowance |
| Ultra | 10x | 10x the Pro weekly allowance, and no 5-hour limit on verified accounts |
| Team | Standard and Premium seats, Premium at 5x the Standard seat | Premium seats get 5x the Standard seat's usage; annual billing takes about 20% off either seat |
| Enterprise | Per seat, 20-seat minimum, plus usage at API rates | Annual billing only |

Annual billing on Pro takes about 15% off the monthly price.

On subscription plans, usage is included up to the plan limit. Past it, a user with
usage credits turned on keeps working at standard API rates, billed as a separate
charge, until the monthly spend limit they set or the credit balance runs out; without
credits, they hit the limit. Fable models sit outside the plan limits on Pro, Team
standard and seat-based Enterprise standard seats, so they run on usage credits from
the first request; on Max, Ultra and premium seats Fable may use up to 50% of the
weekly limit before credits apply. Credits are non-refundable, and credits bought on or
after 7 December 2026 expire 12 months after purchase (earlier purchases do not), so
buy them in small top-ups rather than one annual block
([usage credits](https://support.claude.com/en/articles/12429409-manage-usage-credits-for-paid-claude-plans),
[Fable on your plan](https://support.claude.com/en/articles/15424964-claude-fable-models-on-your-plan),
read 14 November 2026).

### API key access (BYOK)

When using an API key, Claude Code bills directly against your Anthropic account at
standard API rates. The per-model rates are in the AI Pricing Hub
(<https://optimtoken.optimnow.io>) and on Anthropic's pricing page; `finops-anthropic.md`
carries the tier structure and the ratios between models, not the rates, and neither is
repeated here.

Anthropic's own data (costs page, read 15 December 2026) puts the average across
enterprise deployments at around $13 per developer per active day, with 90% of users staying under
$30 per active day, and $150-250 per developer per month at sustained usage. Source:
https://code.claude.com/docs/en/costs.

**Important cross-reference:** Claude Code usage on API key mode is subject to the same
billing mechanics documented in `finops-anthropic.md` - Fast mode (2x, on Opus 5.5, Opus 5, Fable 5.2 and Mythos 5.2; not on Opus 5.6, which has it only through Google Cloud),
prompt-caching multipliers, and Batch API discounts. Read the multipliers there and the
rates in the AI Pricing Hub rather than here; this file states the developer-tool
consequences, `finops-anthropic.md` is the source of truth for the mechanics. Fast mode launched in Claude Code and on the Claude API together (7 February 2026) and bills
2x the standard rate of the model it runs on. From a model without it, Claude Code on the
Anthropic API switches to Opus 5.5 by default, so a Sonnet session steps up by more than 2x
([fast mode](https://code.claude.com/docs/en/fast-mode), read 26 December 2026), which makes it a governance
question wherever developers can toggle it themselves.

### Cost tracking for Claude Code

- **ClaudeXray** - dedicated cost tracking tool for Claude Code usage
- **LiteLLM proxy** - route Claude Code API calls through LiteLLM to inject metadata
  (team, project, cost centre), enforce per-team budgets, and get usage analytics.
  LiteLLM auto-detects Claude Code via User-Agent header
- **Anthropic Console** - basic usage and billing data at the organisation level

**Native gateway spend-limit warnings (as of September 2026).** For teams that run
Claude Code behind a self-hosted Claude apps gateway with spend limits configured, the
client surfaces those limits proactively in its usage warnings - the spending cap, the
reset time and the operator message - rather than only failing silently or after the
fact (since v2.1.225). Since v2.1.251 (28 August 2026) it also shows a spend-limit bar
in `/usage` and exposes a `rate_limits.spend_limit` status-line field, both as a
percentage of the cap (gateway server v2.1.225 or later); since v2.1.284 they also show
the estimated spend and the cap in US dollars, and the status-line field gains
`used_usd`, `limit_usd` and `period`. Anthropic's gateway page describes these warnings for gateway users only and does not
say whether Console API keys or Team and Enterprise seats get them (unconfirmed, 15 December 2026);
those have their own admin-side alerts. The same release added a per-session
prompt-cache line to `/cost` (hit ratio, misses, tokens re-cached, warm or cold) and a
matching `prompt_cache` status object, so developers can see cache efficiency in the
client rather than inferring it from billing data - useful for spotting the cache-miss
patterns described in "The context-load tax" section below. Related: v2.1.243 added
`modelPricing` (contracted rates shown in `/cost`) and a configurable `promptCacheTtl`.
v2.1.268 closes the loop for gateway deployments: with `pricing:` set in the gateway's
`gateway.yaml`, signed-in clients receive the same rates through managed settings, so
`/cost` and telemetry match the gateway's spend meter. Before this, contracted rates had
to be configured client-side and could drift from what the gateway metered - which made
developer-visible cost and the enforced cap disagree. Set rates once, at the gateway.
v2.1.286 (30 September 2026) fixed two under-counts in the gateway's spend meter: it
priced 1-hour prompt cache writes at the cheaper 5-minute rate, and on streamed turns
that ran a server-side tool such as web search it counted only the first model call's
input tokens. Nobody was over-billed; the meter read low, so a gateway spend limit
could trip later than set. On the published multipliers (1.25x input for a 5-minute
write, 2x for a 1-hour write) a 1-hour write was metered at 1.25 / 2 = 62.5% of its
cost. Run v2.1.286 or later, and reconcile gateway spend history from before the fix
against the Anthropic invoice rather than the meter.
**Gateway cost reporting (November 2026).** v2.1.317 (2 November) added a cost report
to the gateway admin API, `GET /v1/organizations/analytics/cost`, which returns past spend
over a date range in total, per developer, per day or per IdP group, and added
`anthropic.plan`, `anthropic.seat_type` and `anthropic.provider` to OTel metrics, events
and spans. v2.1.318 added `assume_role` on `mantle` (Bedrock) upstreams, including for
per-developer AWS cost attribution. v2.1.319 added `admin.pooled_conflict_rule` and
`admin.pooled_priority_order`: when a developer belongs to several groups with pooled
budgets, these set which group's budget pays first, so set them explicitly or overlapping
groups will draw down in an order nobody chose.
**Self-hosted runners** (v2.1.340, 8 December 2026, breaking): sessions use the cloud
provider and sign-in command in `managed-settings.json` and bill to that provider's
account, so check the file before updating.
For gateway users the practical effect is that ClaudeXray and LiteLLM are no longer
needed *purely* for budget-cap visibility; they remain valuable for metadata injection,
cross-tool aggregation and analytics. Sources:
https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md,
https://github.com/anthropics/claude-code/releases/tag/v2.1.286,
https://code.claude.com/docs/en/costs, https://code.claude.com/docs/en/statusline.

---

## OpenAI Codex

Codex is OpenAI's coding agent, available through ChatGPT and as a CLI tool.

### Access paths

**ChatGPT subscription (default):** Codex CLI usage draws from your ChatGPT plan limits
at no extra per-token charge inside those limits; past them, eligible usage continues
on purchased credits. ChatGPT Plus is the cheapest plan with expanded Codex usage
(chatgpt.com/pricing, read 9 November 2026; the Free and Go tiers carry limited Codex
access, and the page holds the seat prices). On ChatGPT Enterprise the agreement decides
whether usage draws workspace credits or bills in USD by token; see `finops-sam.md`,
"SaaS Sprawl Patterns" (the pattern "Consumption-billed AI workspaces").

**The included allowance moves without a price change.** On 29 October 2026 OpenAI
doubled the Work and Codex allowance of the Pro 100 and Pro 500 plans, cancelled a
reduction it had announced for Pro 200, and raised the allowance of Business Premium;
the release note mentions no change in plan price. A plan-size or credit top-up
decision taken on the earlier limits should be re-run: the same seat now absorbs more
usage before credits are drawn
([OpenAI release notes](https://openai.com/products/release-notes#CL-20261029-CHAT-562),
read 14 November 2026).

**From December 2026 that allowance is shared with Chat.** Until then a Plus, Pro or
Business seat carries two meters (as OpenAI's article read before its rewrite of
14-15 December 2026; the current text no longer describes them, so unconfirmed): Chat has its own message limits per model, and Work
and Codex share a separate allowance that follows the model and the task, not a count
of messages, over a five-hour window, a weekly window or both, depending on the plan
(the Pro tiers have no five-hour limit at present). OpenAI has announced that from December 2026 these plans carry one allowance across
ChatGPT and Codex, measured in tokens, with Instant chat outside it. No day, no
allowance size and no price change are published, and Enterprise and Edu are not named;
Pro and Business Premium have a weekly limit only, Plus and Business Standard a
five-hour and a weekly window (read 15 December 2026). Two consequences for sizing:

- **A seat's Codex capacity depends on the same person's Chat use.** A plan size or
  credit top-up worked out from Codex usage alone should be re-run on combined usage.
  On Business, where usage past the included limit continues from the workspace's
  purchased credits, forecast that pool on Chat and Codex together.
- **Chat moves from a count of messages to a count of tokens.** A long conversation
  with a large context will draw more than a short one, where until now each counted
  as one message.

OpenAI expects most users not to wait for a reset more often than today. Check that
against Settings > Usage, which will show the combined balance and reset times, before
changing plan
([Understanding ChatGPT and Codex usage limits](https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-usage-limits);
[Managing usage with GPT-6 Astra in Work and Codex](https://help.openai.com/en/articles/20001516-managing-usage-with-gpt-6-astra-in-work-and-codex),
both read 25 November 2026).

**Fast mode on the subscription path is a consumption multiplier.** Signed in with
ChatGPT, Codex offers a Fast mode on supported models that draws included plan limits at
2x the Standard rate on the current models (2.5x on the GPT-6.1 and GPT-6 families; the
Standard rate on ChatGPT Business through 31 December 2026), and purchased credits or
Enterprise pay-as-you-go usage at 2x (read 15 December 2026). It is toggled per session with `/fast`, and it can be persisted as
the default in `config.toml` (`service_tier = "fast"` with `[features].fast_mode = true`),
which is how one configuration line multiplies a whole team's consumption. Fast mode
credits are not available in API key mode, which uses the API `service_tier` premiums
described under "Optimisation levers" below. On team and enterprise plans where
`config.toml` is shared, treat it like Anthropic Fast mode: allow-listed per engineer or
per task, not the default in the shared configuration. A solo developer on a personal
plan can leave it on; the multiplier only matters once the limit is pooled across a
team. One
organisation reported that switching a Fast
default back to Standard cut its Codex credit consumption by about 60% (Robertas Vasaris,
Lundbeck, "Price the Outcome, Not the Seat", Tokenomicon FinOps X Amsterdam, September
2026, https://www.youtube.com/watch?v=tjskeeu8YhI - practitioner-reported).
Sources: https://learn.chatgpt.com/docs/agent-configuration/speed.md (formerly
developers.openai.com/codex/speed), and OpenAI's ChatGPT rate card for Business,
Enterprise and Edu,
https://help.openai.com/en/articles/11481834-chatgpt-rate-card-business-enterpriseedu-credit-based-pricing
(the former Codex rate card, article 20001106, opened this page on 25 November 2026).

**API key mode:** when switched to API key mode, Codex bills per token at standard
OpenAI API rates for whichever API model the key routes to (Codex now recommends
general GPT-6.x models; the GPT-5.x-Codex variants are legacy, read 15 December 2026).
**This file deliberately does not carry an OpenAI rate card:** a stale table invites
a forecast built on retired models.

For OpenAI capacity planning, price against https://openai.com/api/pricing/ at the time
of the exercise. The structural points that do not rot:

- **Price a Codex seat against the model it routes to** - Codex now recommends general
  API models at their standard rates, while legacy Codex-specific models such as
  `gpt-5.3-codex` keep their own rate row; an estimate built on the wrong row is wrong
  in either direction.
- **Reasoning-model output tokens dominate.** Where a reasoning model is in play,
  output volume, not input, drives the bill, which inverts the usual prompt-caching
  advice that assumes input-heavy workloads.
- **Model deprecation is the forecasting risk.** OpenAI retires and repositions models
  faster than most FinOps refresh cycles, so a rate assumption more than a quarter old
  should be treated as unverified regardless of how it was sourced.

Sources: https://www.finout.io/blog/openai-pricing-in-2026,
https://openai.com/index/introducing-gpt-5-5/,
https://help.openai.com/en/articles/11481834-chatgpt-rate-card-business-enterpriseedu-credit-based-pricing,
https://openai.com/api/pricing/

A claim circulates that Codex CLI is about 4x more token-efficient than Claude Code. The
OpenAI page it was attributed to makes no comparison with Claude Code (read 15 December 2026), so
treat it as unsourced. This claim should be validated against your own workloads
before using it for capacity planning. Note that OpenAI's model naming evolves frequently
(e.g. GPT-6.3 Astra, GPT-6.2 Sol, GPT-5.4, GPT-5.3-Codex; GPT-5.1-Codex-Mini is already shut down) - verify current model names and rates
against the OpenAI pricing page.

### Cost tracking

Codex in API key mode is subject to the same attribution options as any OpenAI API usage.
LiteLLM proxy supports Codex CLI for metadata injection and budget controls, detecting it
via User-Agent header.

---

## GitHub Copilot (own guide) and Devin Desktop, formerly Windsurf (comparison)

These tools are included for reference. Both are seat + usage tools with vendor-mediated
billing.

### GitHub Copilot

On the paid plans (Pro to Max, Business, Enterprise) a Copilot seat carries a monthly
allowance of GitHub AI Credits, and usage beyond it is priced on the underlying model's
token cost, so overage moves with volume and with model mix (annual Pro and Pro+
subscriptions keep the flat per-request rate until they expire). Under Copilot access
(October 2026) there is no seat charge for GitHub Enterprise Cloud users and no
allowance: all usage is metered from the first request. The plan structure, the credit
mechanics, code review billing, model retirements and the billing usage reports are in
`finops-github-copilot.md`; the usage metrics report (`totals_by_client`) is under
"Cost attribution patterns" below.

### Devin Desktop (formerly Windsurf)

The vendor, then Windsurf, overhauled its pricing in March 2026, retiring the credit system in favour of
daily/weekly usage quotas, and rebranded to **Devin Desktop** in June 2026 (windsurf.com
now redirects to devin.ai - expect the vendor name change to surface in invoices and
SaaS-management inventories).

*Plan structure as read on devin.ai/pricing, 9 November 2026; the page carries the seat prices.*

| Plan | Seat | Usage model | Notes |
|---|---|---|---|
| Free | Free | Limited quota | - |
| Pro | Individual baseline | Daily/weekly usage quota | No plan at 2x Pro today; a former mid-tier is not named on the vendor's pages (unconfirmed, 15 December 2026) |
| Max | 10x Pro | Larger quota | Top individual tier |
| Teams | One flat team fee (4x Pro) for up to 100 members, no per-seat price | Shared on-demand team credits | Centralised billing, admin analytics, SAML/OIDC SSO |
| Enterprise | Custom | Per-seat allocation (not on the pricing page, unconfirmed 15 December 2026) | SCIM, role-based access control, central admin controls |

Usage beyond the included quota bills at underlying model API pricing. The legacy
credit mechanics ($0.04/credit, add-on credit packs; the 20% margin often quoted is not on the vendor's page) were retired
with the March 2026 overhaul and survive only on historical invoices.

---

## Cost attribution patterns

Cost attribution for AI dev tools is harder than for cloud infrastructure. There are no
resource IDs, no native tagging, and no equivalent of CUR or Cost Management exports. The
approach depends on the billing architecture.

### For vendor-mediated tools (Grok Build, Copilot, Devin Desktop)

**Vendor Admin API** (where available): pull usage data by developer email, model, and
token type. Roll up to teams manually or using virtual tagging in a third-party platform.
Limitations: Enterprise tier often required, no native team grouping, no alerting.

**Third-party FinOps platforms**: tools like Vantage, CloudZero, or Finout support native
Cursor (Grok Build) integrations and can aggregate spend, create virtual team tags from developer
emails, provide trending and alerting, and show AI dev tool costs alongside cloud
infrastructure spend.

**Manual spreadsheet**: pull Admin API data periodically, map developer emails to teams,
build charts. Works for small teams. Does not scale.

**Copilot behind other agents**: Copilot can be the model provider for OpenCode, Claude
Code, Codex and other clients, which draws Copilot usage outside the IDE. Since
23 October 2026 the 1-day and 28-day usage metrics reports (enterprise, organisation and
per-user levels) carry `totals_by_client`: requests, sessions and prompt and output
tokens per client, broken down by model with `model_selection_mode` (`user_selected`,
`auto`, `product_selected`). GitHub calls the client field a best-effort grouping,
`request_count` counts model calls rather than prompts, and the report carries no AI
Credits (`ai_credits_used` is in per-user reports only, with no split by surface). Use
it to find overlap with direct API keys, not to reconcile the invoice. Source:
<https://github.blog/changelog/2026-10-23-usage-metrics-api-adds-usage-from-tools-like-opencode>

**Grok Build agents on shared surfaces bill whoever steers them.** Since 7 December
2026 a cloud agent started from Slack, Microsoft Teams, Linear, GitHub or Jira runs
under a team-owned service account and bills each step to the teammate steering it,
not to the person who started it. Charge back by mapping users to teams, not by agent
owner, and expect a per-user limit to be reached by work someone else began
([changelog](https://cursor.com/changelog), read 12 December 2026).

### For BYOK tools (Claude Code, Codex in API key mode)

**API gateway / proxy (LiteLLM)**: this is the option with the most control. Route all
API calls through a self-hosted LiteLLM proxy to:

- Inject metadata at request level (team ID, project, feature, environment)
- Set per-team or per-project budget caps with automatic enforcement
- Track usage by any dimension you define
- Get unified analytics across Claude Code, Codex, and any other tool using the same
  API keys
- LiteLLM auto-detects tool type via User-Agent header (Claude Code, Codex CLI, etc.)

**Dedicated tracking tools**: ClaudeXray for Claude Code provides purpose-built cost
visibility without requiring a proxy setup.

**Provider console**: Anthropic Console and OpenAI Dashboard provide organisation-level
billing data but limited per-developer or per-team granularity.

### Attribution maturity model

| Maturity | Approach | Granularity |
|---|---|---|
| Crawl | Invoice total, headcount-based allocation | Organisation-level |
| Walk | Admin API or provider console, spreadsheet rollup | Developer-level |
| Run | API gateway with metadata injection + third-party aggregation | Team / project / feature level |

---

## Optimisation levers

### For seat + usage tools (Grok Build, Copilot, Devin Desktop)

**Model routing governance** - the lever that moves the bill most, because of the
10-50x rate gap noted above. Ensure expensive reasoning
models (Opus, GPT-5) are used for tasks that benefit from them, not for routine code
completions. A team defaulting to the most capable model for every request will spend
10-50x more than one using the auto-routing or budget models for standard work.

**Max mode / premium mode governance** - make premium modes opt-in per task, not default-on
organisation-wide. Max mode increases input token consumption on every request by extending
the context window beyond the model's default.

**Plan tier right-sizing** - track the ratio of included usage to overage spend monthly.
If overages consistently exceed the subscription cost, either upgrade the tier or
investigate whether usage patterns can be adjusted. If included usage is consistently
underconsumed, you may be over-provisioned on seats.

**Usage caps on credit-funded plans** - where a tool funds overage from prepaid credit
(current Grok Build plans), set the monthly additional-usage limit (on Teams, also the
per-member default) and the Auto Top-up threshold deliberately; together they are the
only hard ceiling on third-party model spend, and an Auto Top-up with no monthly limit
has none.

**Seat hygiene** - audit active vs licensed seats quarterly. Offboard promptly. Identify
developers who have not used the tool in 30+ days and reclaim seats.

**Context window policies** - large context windows cost more in input tokens. Not every
task requires the full codebase as context. Teams that scope context deliberately spend
less per request.

### For BYOK tools (Claude Code, Codex)

**Model selection** - the mid tier runs at roughly 0.5x the large tier on the Claude side
(Sonnet 5.6 against Opus 5.6, as of 26 December 2026), and the gap
between a mini and a frontier model on the OpenAI side is wider still. Choose
the model that matches the task complexity, default to the more efficient one, and escalate
only when needed. Pull the current rates before quantifying the saving.

**Prompt caching** (Anthropic) - cache reads cost 0.1x the base input price (0.05x on
Opus 5.5 and 5.6 and Sonnet 5.5 and 5.6, 0.025x on Fable 5.1 and 5.2 and Mythos 5.1 and 5.2, as of
26 December 2026).
Cache writes cost 1.25x (5-minute TTL) or 2x (1-hour TTL). For repetitive workflows with
stable system prompts, caching provides significant savings. See `finops-anthropic.md`
for the full mechanics.

**Batch API** (Anthropic) - 50% discount on all token costs for asynchronous workloads.
Not applicable to interactive coding sessions, but useful for batch code review, test
generation, or codebase analysis tasks.

**OpenAI side (Codex in API key mode)** - 3 mechanics change the bill, as of
2 October 2026. Cache writes cost 1.25x input from GPT-5.6 onwards (2.5x for the 12-hour
lifetime the Responses API added on 20 October 2026), and implicit caching
(the default) writes the prefix up to the latest eligible message on every request that
misses the cache. A request above 272K input tokens is repriced in full (2x input, 1.5x
output), so long agent contexts can double their cost at one boundary. And the speed
tiers are premiums: Fast at 2x and Ultrafast at 6x (listed for GPT-6 Astra, GPT-6.1 Sol, GPT-6.2 Astra
and GPT-6.2 Sol; the GPT-6.2 models are at a promotional 3x until 28 February 2027, then
6x; OpenAI's pricing page, read 15 December 2026), chosen per request with
`service_tier`. Govern them as
Anthropic Fast mode is governed: allow-list, never default. Source: <https://developers.openai.com/api/docs/pricing>.
Since 21 October 2026 OpenAI enforces that allow-list natively: Platform settings
restrict which service tiers (default, flex, priority) each project can use, and
organisation settings restrict them for every project, which a project cannot
override. Fast is evaluated as priority, so blocking priority blocks Fast; the
documentation does not say how Ultrafast is evaluated, so test it before relying on the
block. A request that omits `service_tier` or sends `auto` returns a 400 error if it
resolves to a blocked tier, so test pipelines before tightening. Scale Tier sits outside
the policy. Source: <https://developers.openai.com/api/docs/guides/error-codes>.

**LiteLLM budget caps** - set hard or soft budget limits per team or project at the proxy
level. Prevents runaway spend from a single developer or workflow. Size a hard cap for
the output ceiling, not for expected spend: LiteLLM reserves each request's maximum cost
before sending it, priced from its input plus the request's `max_tokens` (or 16,384
output tokens, capped at the model's output limit, when it sends none), and replaces the
reservation with the actual cost afterwards
([budget reservation](https://docs.litellm.ai/docs/proxy/budget_reservation), read 15 December 2026). A coding agent asks for a large
output ceiling on most calls (Claude Code uses a per-model default, 32,000 tokens for a
model ID it cannot resolve, as behind some gateways), so each call in flight holds the
price of its whole ceiling, and a cap sized on expected spend refuses parallel sessions
while little has been spent. Either budget for the ceiling times the calls in flight, or
lower the ceiling with `CLAUDE_CODE_MAX_OUTPUT_TOKENS` in a managed settings `env` block
([environment variables](https://code.claude.com/docs/en/env-vars)); a ceiling below what
a turn needs ends that turn early. Turning reservation off stops the refusals but lets
concurrent requests overshoot the cap, as LiteLLM documents.

**Effort ceiling** (Claude Code, seats and API keys alike) - `maxEffortLevel` or
`lockedEffortLevel` in managed settings caps or fixes the effort level, hence output
tokens, for the organisation (`finops-anthropic.md`, "Modifiers").

**Context window management** - the 200K repricing cliff applied to older Claude models
that reached 1M context via a beta header (retired 30 April 2026); the current
generation prices flat across a 1M window, except Haiku 5.5, which reprices a whole
request once its prompt passes 100K tokens (see "Context window pricing" in `finops-anthropic.md`). On current models the
exposure is therefore token *volume* and context exhaustion, not a rate cliff - monitor
input tokens because long contexts cost more in absolute terms, not because a threshold
reprices the request. Check which models the estate pins before designing an
alert around a threshold.

---

## The context-load tax: MCP servers, skills, and context files

Every enabled MCP server, skill, and always-on context file is loaded into the model's
context at the **start of every session**, whether or not it is ever used. The model has to
be told a tool exists before it can decide to call it, so the definition is injected as
input tokens up front. A developer who enables twenty MCP servers "just in case" pays for
twenty servers' worth of definitions on every session - most never invoked.

This is not an MCP-specific problem, and framing it as one misdiagnoses the fix. It is
context-window economics, and it applies to anything that lands in the context prefix: MCP
tool definitions, skill instructions, project/memory files (e.g. `CLAUDE.md`), and the base
system prompt itself. MCP is the most *visible* case, because the token count jumps
the moment you enable a server.

**Order of magnitude** (from a live Claude Code walkthrough, July 2026; figures approximate):
the base system prompt alone was on the order of ~30K tokens; enabling two small MCP servers
added a few thousand more and roughly doubled the cost of a trivial turn - with the servers
never called. At scale the arithmetic compounds: 1,000 developers x 10 enabled servers x 10
sessions/day is a material daily line item for capability nobody used that day.

**Interaction with prompt caching.** The context prefix is cached, so within the cache window
the marginal cost is small (cache reads are 0.1x base input on most models, 0.05x on Opus 5.5 and 5.6
and Sonnet 5.5 and 5.6, 0.025x on Fable 5.1 and 5.2 and Mythos 5.1 and 5.2; see `finops-anthropic.md` for the full
mechanics). Two things break that: (1) the cache TTL - about 5 minutes on API-key
or usage-credit billing, 1 hour on subscription sessions, configurable via `promptCacheTtl`
since v2.1.243 - an idle gap longer than the window forces the whole prefix to be
reprocessed at full price on the next turn (in
the walkthrough, a cache miss after a coffee break made the next turn cost about six times
a cached one), and
(2) enabling a new server mid-prefix invalidates the cache from that point on. Long,
unfocused sessions make it worse: the resent context keeps growing, so every miss reprocesses
a larger blob.

### Levers

- **Scope enablement per project, not globally.** Servers placed in the user-level Claude
  Code config load into *every* session on the machine. Enable servers in the project that
  needs them, not in the global config.
- **Audit all three surfaces, not just MCP.** Unused skills and stale context/memory files
  carry the same per-session tax. Review them together.
- **Keep sessions short and single-purpose,** and complete a unit of work inside one cache
  window rather than trickling prompts in over 20 minutes.
- **Control for cache state when measuring.** Cache-window timing can invert a naive A/B
  comparison - a configuration can look cheaper purely because its run stayed inside the
  window while the baseline crossed the TTL. Compare like for like.

### Visibility: session logs and OpenTelemetry

Two data sources expose this without a third-party tool:

- **Local session logs.** Claude Code writes per-session `.jsonl` files (organised by project
  path) containing token counts, the available tool/MCP definitions, and the system prompt -
  raw but forensic. The `/context` command shows the same breakdown live (system prompt vs
  tools/MCP vs messages), and `/cost` estimates session spend.
- **OpenTelemetry.** Claude Code emits OTel metrics - a vendor-neutral standard also supported
  across other AI dev tools - including session counts and per-session cost. Configure via
  environment variables and point the exporter at a collector (local, or an observability
  backend). Governance note: prompt *text* is **off by default** for confidentiality; you get
  token and metadata signals unless you explicitly opt in. Because OTel is tool-agnostic, one
  pipeline can cover Claude Code alongside other agents.

  Three settings decide whether the stream can carry a chargeback. **Team keys:**
  `OTEL_RESOURCE_ATTRIBUTES` adds custom attributes to every metric and event
  (`department=engineering,team.id=platform,cost_center=eng-123`: comma-separated
  key=value pairs, no spaces, other characters URL-encoded); set it in the managed
  settings so it cannot drift per laptop. **Personal data:** `user.email` is always sent
  when available; prompt text, tool parameters and tool output stay redacted unless
  `OTEL_LOG_USER_PROMPTS`, `OTEL_LOG_TOOL_DETAILS` or `OTEL_LOG_TOOL_CONTENT` is set to 1,
  which is a privacy decision, not a FinOps one. **Cost basis:** `claude_code.cost.usage`
  is an estimate, which Anthropic labels an approximation: use it as the key that splits
  the invoice by team, never as the invoice
  ([monitoring usage](https://code.claude.com/docs/en/monitoring-usage), read 12 November
  2026).

---

## Cross-tool spend overlap

Many engineering organisations use multiple AI coding tools simultaneously - for example,
Grok Build for IDE-based work and Claude Code for terminal-based agentic tasks, with some
developers also using direct Anthropic or OpenAI API keys for custom scripts.

This is not inherently wasteful. Different tools serve different workflows. But it
becomes a cost problem when:

- The same developer is paying for a Grok Build Teams seat and a Claude Max 5x
  subscription but only actively using one
- Grok Build is routing requests to Claude models while the team also pays for direct
  Anthropic API usage for the same models
- Multiple API keys exist across the organisation with no centralised tracking, creating
  shadow AI spend
- Copilot serves Claude Code or Codex for developers who also hold direct API keys or
  subscriptions for the same work (`totals_by_client` in the Copilot usage metrics shows it)

### How to audit

1. List all AI dev tool subscriptions (Grok Build, Copilot, Devin Desktop seats) and API accounts
   (Anthropic, OpenAI)
2. Map developer overlap - which individuals appear in multiple billing streams
3. Assess whether the overlap is intentional (different tools for different workflows) or
   accidental (tool proliferation without governance)
4. Consolidate API keys where possible and route through a single proxy for unified
   visibility
5. Establish a policy on which tools are sanctioned and for which use cases

---

## Pricing comparison

> *A shape comparison (who charges for what), not a rate card: seat prices are the most
> frequently repriced figures in this file, so each vendor's section above points to its
> pricing page with the date it was read (GitHub Copilot's is in
> `finops-github-copilot.md`). For the per-token rates behind the BYOK rows,
> use a live source such as <https://optimtoken.optimnow.io>.*

| Tool | Type | Seat cost | Token / usage model | Enterprise option | Proxy-compatible |
|---|---|---|---|---|---|
| **Grok Build (formerly Cursor)** | Seat + usage | Teams seats at the Premium, Super or Ultra tier (current plans, October 2026); legacy Teams Standard / Premium seats still run | Weekly pool for Grok Build's own models; third-party models metered from the first request (current plans) | Yes (custom) | No (vendor-mediated) |
| **Claude Code** | BYOK or subscription | Pro, Max (5x Pro usage at 5x the price), Ultra (10x at 10x); Team Standard and Premium seats; Enterprise seat plus API-rate usage | API key: per-token at current Claude-model rates (see `finops-anthropic.md` for the rate structure) | Via Anthropic Enterprise | Yes (API key mode) |
| **OpenAI Codex** | BYOK or subscription | ChatGPT Plus and up | API key: per-token at current Codex-model rates (see OpenAI pricing page) | Via OpenAI Enterprise | Yes (API key mode) |
| **GitHub Copilot** | Seat + usage | Pro, Pro+ (about 4x Pro), Max (10x Pro); Business (about 2x Pro) and Enterprise (about 2x Business) per seat | AI-credit overage priced on underlying model cost (the legacy flat per-request rate retired June 2026) | Yes (Enterprise seat plus a GitHub Enterprise Cloud seat, about 1.5x the Copilot seat alone) | No (vendor-mediated) |
| **Devin Desktop (formerly Windsurf)** | Seat + usage | Pro, Max (10x Pro), Teams (one flat team fee, 4x Pro, up to 100 members) | Daily/weekly quota + API-priced overage (credits retired March 2026) | Yes (custom) | No (vendor-mediated) |

---

## Crawl-stage unit ratio: AI spend per merged PR

Before an org has session-level attribution, it still needs one number that says whether
dev-tool spend is tracking output. The cheapest lives at Crawl:

**AI dev-tool spend per merged PR** - the ratio of dev-tool spend to merged pull
requests, per team, per month (per developer where useful). It needs only two inputs most
orgs already have: the tool invoice (or per-developer Admin API rollup) and merged-PR
counts from the git host. Track the ratio over time and run anomaly detection on *the
ratio*, not the raw spend. A step change means either spend outran throughput (a
model-routing regression, a max-mode default, a stuck agent) or throughput dropped while
spend held - both are worth a look.

**Goodhart caveat - this is an allocation signal, never a performance metric.** The moment
"spend per merged PR" is used to rank or appraise developers, it is gamed: PRs get split
to inflate the denominator and the number stops measuring anything. Merged PRs are a
noisy, manipulable proxy for value (a one-line fix and a week-long refactor each count as
one). Use the ratio to spot cost-versus-output drift at the team level and to size the
tool budget; never to evaluate a person. See `finops-for-ai.md` for the unit-economics
framing this approximates.

---

## The governance gap: subscription caps vs API and agentic burn

The two billing architectures above have very different blast radii, and budgets break on
the wrong side of the line from where governance attention usually goes:

- **Subscription / seat plans cap spend within a plan period, on two conditions.** A
  Grok Build seat, a Copilot seat, or a Claude Code Max plan has a ceiling: once the included
  usage is consumed, the developer hits a rate limit, not an overage cliff. That holds
  only while paid usage past the allowance is off: third-party models on Grok Build's current
  plans, Claude usage credits and Copilot AI Credits paid usage all bill past it (see each
  tool's section; for Copilot, `finops-github-copilot.md`). It also holds only until the
  vendor changes the plan. A flat price
  over a cost that moves with usage leaves the margin risk with the vendor, and this file
  records four plan changes that moved usage onto metered billing or a tighter allowance:
  Grok Build's third-party models, Copilot's move to AI credits (`finops-github-copilot.md`),
  Devin Desktop's quotas and Fable
  outside Claude plan limits. Treat the seat line as bounded for the current period only,
  re-baseline at each plan change, and on an enterprise agreement ask for a price lock and
  a notice period before the allowance or a model's credit cost changes. (The margin
  explanation is a16z's assessment, without published data: Makarov and Borecky,
  [Whose Revenue Is It?](https://www.a16z.news/p/whose-revenue-is-it-tokens-credits),
  9 December 2026.) Within those limits this is the safe side, and it draws most of the
  governance attention because the invoice is legible.
- **API-direct (BYOK) and agentic consumption is where budgets break.** A raw
  API key with no proxy has no ceiling. An agent looping on that key (see the
  [cross-cloud-agent-loop-burn](../playbooks/cross-cloud-agent-loop-burn.md) playbook) or
  a background job left running bills per token until someone notices, and the overage
  lands 24-48 hours later on the provider bill rather than in a vendor dashboard.
- **A subscription is not a cheaper way to run API workloads.** Anthropic states that
  Pro, Max and Ultra usage limits assume ordinary, individual use, and that developers
  building products or services, the Agent SDK included, should use API key
  authentication; routing requests through subscription credentials on behalf of users
  is not permitted. A plan to move shared pipelines or a product's traffic onto Max seats
  to cap spend breaks the terms, so price those workloads at API rates
  ([legal and compliance](https://code.claude.com/docs/en/legal-and-compliance), read
  12 November 2026).

Put the hard controls where the unbounded risk is. Subscription tiers need seat hygiene
and right-sizing (bounded problems). API keys and agentic workloads need per-key or
per-team budget caps at a proxy (LiteLLM), sustained-throughput alarms, and a kill-switch,
because that is the side with no built-in ceiling. Spending governance effort in
proportion to invoice legibility rather than to unbounded risk is the common mistake.

### Documented example: tiered spending controls with renewal

One organisation's answer to fast-growing AI tool spend was neither a hard cap nor a
shutdown, but a ladder of spending tiers on a single tool. It is a documented example from
one large engineering organisation, not an established best practice; adapt the tier
count and the thresholds to your own approval structure.

| Tier | Who it is for | What it takes to get there |
|---|---|---|
| Explore | Everyone, by default | Nothing: no approval |
| Scale | Users whose work needs more | Line-manager approval and evidence of value |
| Transform | The expensive tail | A written business case, a skip-level review and senior confirmation |

The promotion rules carry most of the design:

- **Sustained usage first.** Four to six weeks at the current tier before a request to
  move up, so a one-off spike does not become an entitlement.
- **Optimisation before promotion.** The requester shows the cheaper levers were tried
  first (the right model for the task, a sound workflow). A tier upgrade is not a
  substitute for model routing.
- **A link to a company priority.** The use is tied to a tracked work item that maps to
  a priority, which gives the approver something to judge besides the amount.
- **Time-boxed tiers.** Each upgrade is renewed every 30 to 60 days or the user drops a
  tier. Renewal is what stops the ladder from ratcheting upward.

The principles the organisation put around it match the rest of this file: visibility
before restriction (individual, team and organisation dashboards went live before the
tiers), ownership at the point of consumption, and managers, not the FinOps team,
accountable for the approvals. Enforce the tier limits where the tool allows it (the
vendor admin console for seat tools, a proxy budget for API keys) so the ladder is a
control, not a request form.

*Sourcing note:* practitioner-reported, from Christian de Wit (Booking.com), "Implementing
AI Cost Controls", Tokenomicon FinOps X Amsterdam, September 2026
(https://www.youtube.com/watch?v=JKC-5ZhJmeM, viewed 13 October 2026). It describes one
organisation's operating practice, introduced in July and August 2026, not vendor
mechanics, and no outcome data was presented beyond the design.

---

## Diagnostic questions for a new engagement

1. Which AI coding tools are in use across the organisation, and is adoption sanctioned or shadow IT?
2. How many seats are active vs licensed? When was the last seat audit?
3. For seat + usage tools: what is the ratio of included usage to overage spend?
4. Are developers also using direct API keys (Anthropic, OpenAI) alongside IDE tools?
5. Is there any cost attribution beyond the total invoice? Can you see spend by team?
6. Are premium modes (max mode, Fast mode) governed or default-on?
7. Is an API gateway or proxy in place for BYOK tools?
8. What is the monthly cost per developer, and how does it compare to the productivity value delivered?

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
