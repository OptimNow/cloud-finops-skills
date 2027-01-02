---
name: finops-github-copilot
fcp_domain: "Optimize Usage & Cost"
fcp_capability: "Usage Optimization"
fcp_capabilities_secondary: ["Allocation", "Licensing & SaaS"]
fcp_phases: ["Optimize"]
fcp_personas_primary: ["FinOps Practitioner", "Engineering"]
fcp_personas_collaborating: ["Procurement", "Finance"]
fcp_maturity_entry: "Walk"
business_coverage: ["saas:ai:deep", "saas:saas:deep", "saas:bill:partial", "saas:budget:partial"]
questions:
  - "How do GitHub Copilot AI credits work, and what do we pay once the included credits are used up?"
  - "Who is billed for Copilot code review: the member's licence or the organisation that owns the repository?"
  - "GitHub Copilot is retiring a model our developers use. What does the replacement do to our spend?"
  - "Should we move from Copilot Business or Enterprise seats to Copilot access with no seat charge?"
  - "What does a Copilot Enterprise seat cost in total once GitHub Enterprise Cloud is counted?"
  - "Which report shows GitHub Copilot AI credit usage by user and by model?"
  - "Comment GitHub Copilot nous facture-t-il : sièges, crédits IA et revue de code ?"
  - "Le retrait d'un modèle par GitHub Copilot change-t-il nos dépenses ?"
---

# FinOps for GitHub Copilot

> GitHub Copilot billing: the plan structure, GitHub AI Credits and what usage-based
> billing changed, Copilot access, Copilot Fusion, cloud agent sessions, code review
> billing, model retirements and the usage reports.
>
> How Copilot compares with the other AI coding tools, and how to attribute and govern
> spend across them, is in `finops-ai-dev-tools.md` - see the routing table below.

---

## The cross-tool view and the credit pool live in other files

| You want | Read |
|---|---|
| Copilot beside Grok Build (formerly Cursor), Claude Code, Codex and Devin Desktop (formerly Windsurf): billing architectures, pricing comparison, optimisation levers | `finops-ai-dev-tools.md` |
| Copilot usage behind other agents (`totals_by_client`) and overlap with direct API keys | `finops-ai-dev-tools.md`, "Cost attribution patterns" and "Cross-tool spend overlap" |
| When a seat stops capping spend | `finops-ai-dev-tools.md`, "The governance gap" |
| The monthly AI credit pool: its size, what is left of it, what lapses at month end | `finops-sam.md`, "Prepaid credit balances by vendor", and `playbooks/cross-cloud-expiring-prepaid-ai-credits.md` |
| Judging a credit price against the model maker's API | `finops-sam.md`, "Credit-priced AI products" |
| Microsoft 365 Copilot and Copilot Credits, a Microsoft product on a different meter | `finops-sam.md`, "Connection to AI Transition" |

## Plans, AI credits and billing changes

*Plan structure as read on github.com/features/copilot/plans, 9 November 2026 (individual
tiers and their credits) and in August 2026 (Business and Enterprise); the pages carry the
seat prices.*

| Plan | Seat | Notes |
|---|---|---|
| Free | Free | Limited chat and agent usage |
| Pro | Individual baseline | Monthly AI credits worth 1.5x the seat price (a base allotment plus a variable flex top-up) |
| Pro+ | About 4x Pro | Premium models; credits worth about 1.8x the seat price |
| Max | 10x Pro | Top individual tier; credits worth 2x the seat price |
| Business | About 2x Pro, per seat | Admin controls, audit logs, IP indemnity; 1,900 credits/user a month, pooled |
| Enterprise | About 2x Business, per seat | Requires GitHub Enterprise Cloud, itself about half the Enterprise seat again; 3,900 credits/user a month, pooled |

**Copilot retires models on about a month's notice** (16 November and 14 December
2026; the models are listed in `finops-whats-new.md` for December and
`finops-whats-new-earlier.md` for November). On Business and Enterprise the
suggested replacement switches on automatically unless default enablement is off, and
bills at its own model cost under AI credits, so re-baseline credit burn for teams that
pinned a retired model and check which replacement each lands on
([changelog, 13 November 2026](https://github.blog/changelog/2026-11-13-upcoming-deprecation-of-selected-github-copilot-models-in-december)).

**MAI Code 2 and MAI Code 2 Flash double on 17 May 2027.** Both are at a promotional rate
until that date; input, cached input and output then each cost twice as much, so AI
credits on these two models double at constant tokens. Do not extend today's credits per
developer past that date: split credit use by model (the AI usage report, or the REST
endpoints under "October 2026 changes") and apply 2x to these two from 17 May ([models and
pricing](https://docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing),
read 2 January 2027).

**GitHub AI Credits - transition date passed 1 June 2026.** GitHub moved Copilot
overage from a flat `$0.04 per premium request` to usage-based billing in GitHub AI
Credits, where requests are priced against their underlying model token cost with the
provider margin in the credit rate. The flat rate survives only for annual Pro and Pro+
subscribers until their plan expires, and on historical invoices: **verify the current
rate card before quoting any per-request figure**.

The FinOps consequence is a change in cost *shape*, not just rate: a flat
per-request price made Copilot overage forecastable from request volume alone,
while credit-based pricing makes it a function of volume **and** model mix. A team
that shifts its routing default to a higher-cost model sees spend move with no
change in developer behaviour or headcount.

Post-transition actions: (1) reconcile the first full credit-billed month against
the pre-transition baseline per developer, and expect the variance to be
concentrated in whoever routes to the most expensive models; (2) check whether
Enterprise admin model-routing controls are set, rather than left at
default; (3) confirm the variable-spend line is budgeted in the right cost centre,
since a usage-based charge often lands differently from a per-seat one;
(4) re-baseline after a forced model swap (retirements, above).
Source: https://docs.github.com/en/copilot/concepts/billing-and-usage/organizations-and-enterprises/billing.

On Copilot Enterprise seats, total cost of ownership is the Copilot seat plus the required
GitHub Enterprise Cloud seat, about 1.5x the Copilot seat alone at the August 2026 list
prices - a detail that often surprises procurement. Note GitHub flags the GHEC rate as
"for the first 12 months", so model the post-year-1 renewal above that total.

**October 2026 changes.** *Copilot access* (from 28 October 2026 through account teams,
self-serve later) removes the Copilot seat charge for users with a GHEC licence; users
without one take Copilot Standalone at a per-user charge. Neither includes monthly AI
credits, so all usage is metered against the enterprise budget from the first request:
compare today's seats plus overage with the full usage volume priced without an allowance.
The model covers the whole enterprise, cannot be mixed with Business or Enterprise seats,
still assigns seats, and a voluntary transition takes effect on the first day of a month.
With no budget left, completions and next edit suggestions keep working; Chat, code review
and Copilot in the cloud need budget. *Copilot Fusion* (GA) bills each model it uses at
that model's standard rate, with no Fusion charge, and its High and Max levels can call
several models per task; paid plans had 30% off model costs under Fusion until
31 December 2026 (read 10 December 2026), so do not use December spend as the baseline. Cloud agent
sessions run in a cloud sandbox
by default, billed from November 2026 against the included Actions entitlement, now one
dollar-based pool shared with CI runners in which each product keeps its own rate: heavy
agent use can first show up as Actions overage. The billing AI usage report splits AI
credits by user and model (31 days at most per report). For usage from 1 December 2026 the AI
credit usage REST endpoints also return six raw token counts per model, before pricing,
so token unit cost and cache-hit rate no longer need the CSV; since 1 January 2027 the
billing usage report API returns only the past 24 months, so older history depends on
exports already taken; and
parse reports by header name, as a `user_id` column shifted every column after
`username` (GitHub changelog of 2 December 2026:
[tokens](https://github.blog/changelog/2026-12-02-per-model-token-breakdown-in-the-ai-usage-rest-api/),
[24 months](https://github.blog/changelog/2026-12-02-billing-usage-report-api-limited-to-the-past-24-months/),
[user ID](https://github.blog/changelog/2026-12-02-usage-reports-now-include-a-user-id-column/),
read 5 December 2026).
Sources: https://docs.github.com/en/copilot/get-started/whats-changing-with-github-enterprise-and-copilot,
https://docs.github.com/en/copilot/concepts/models/copilot-fusion,
https://docs.github.com/en/billing/concepts/product-billing/github-actions,
https://docs.github.com/en/billing/reference/billing-reports,
[GitHub changelog, 28 October 2026](https://github.blog/changelog/2026-10-28-work-from-anywhere-with-a-new-connected-copilot-cloud-experience/),
read 31 October 2026.

**November 2026.** Copilot code review on Azure Repos (GA 17 November 2026) bills GitHub
AI credits to the Azure subscription linked to the Azure DevOps organisation, so it lands
on the Azure bill, not the GitHub invoice: allocate and budget it in Azure Cost
Management ([GitHub changelog, 17 November 2026](https://github.blog/changelog/2026-11-17-copilot-code-review-adaptive-effort-secret-detection-and-more), read 21 November 2026).
Since 30 December 2026, on Copilot Business and Enterprise, code reviews by members with
a Copilot licence are billed to the organisation that owns the repository wherever no
billing choice was saved. Organisation billing requires AI Credits paid usage and can
raise spend, so check which of Member or Organization applies in the
enterprise or organisation Copilot policy, and set the one you want (accounts without AI Credits paid usage, under a billing lock
or with no billable customer are set to Member)
([GitHub changelog, 25 November 2026](https://github.blog/changelog/2026-11-25-copilot-code-review-billing-will-default-to-the-organization), read 28 November 2026).
Image generation (GA 10 December 2026) bills separately from the session's model, in
text and image tokens that draw on AI credits; an organisation or enterprise owner can
disable its model in the model policy
([GitHub Docs](https://docs.github.com/en/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/image-generation),
read 12 December 2026).

**A code review on GitHub has two charges.** The tokens bill in AI credits, and the infrastructure
that runs the review consumes GitHub Actions minutes, charged to the repository owner on
private repositories. The Member or Organization choice above moves the credits only, so
look for review cost in both lines before and after 30 December. Standard runners stay free on
public repositories, self-hosted runners consume no Actions minutes, and larger runners
bill at a higher rate per minute
([models and pricing](https://docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing),
[code review](https://docs.github.com/en/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/code-review)
and [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions),
read 24 December 2026).

**Agent Merge spends the author's credits, whoever switched it on.** Since 15 December
2026 an organisation owner or repository administrator can set a policy that enrols new
pull requests in Agent Merge, where Copilot fixes failing checks, merge conflicts and
review comments. Its AI credits are charged to the pull request's author, and the page
documents no Member or Organization choice like the one for code review. Where a
user-level budget is set it is a hard stop, so a policy can use up a developer's limit for
every Copilot feature that draws on credits. Check those budgets first, start with
selected repositories or a name or property filter rather than all of them, and watch
credits per user. The policy skips forks and pull requests opened by bots. The fixes run
in an Actions-based environment, so watch Actions minutes too, although GitHub does not
state a minutes charge for them ([Agent Merge
policies](https://docs.github.com/en/copilot/how-tos/copilot-on-github/set-up-copilot/configure-agent-merge),
[Agent
Merge](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/watch-and-fix-pull-requests)
and
[budgets](https://docs.github.com/en/copilot/concepts/billing-and-usage/organizations-and-enterprises/budgets),
read 2 January 2027).

**Code review effort: a relative cost per level (1 : 6 : 40), and a default that changes
on 14 January 2027.** Adaptive and Max review effort are GA since 15 December 2026.
Adaptive picks Lite, Balanced or Max per pull request, never above the maximum review
effort set for the enterprise, organisation or repository, so that setting is the
ceiling to govern. GitHub now publishes an estimated AI-credit cost per review (the
figures are on the GitHub Docs page cited below; this file keeps the ratio): on
average a Balanced review uses about 6 times a Lite review and a Max review about 40
times. The typical ranges overlap widely and grow with pull request size
and custom instructions, so read the ratio as an average, not a rule. Each further
review, automatic reviews of new pushes included, uses credits again. On 14 January
2027 the built-in default moves from Balanced to Adaptive wherever nothing else sets
the level (a level chosen for the review, the level of the pull request's previous
review, or one saved in personal, repository, organisation or enterprise settings),
and Adaptive can pick Max where the ceiling allows it. Before that date, save Balanced
as the review effort level to keep today's behaviour, or set the maximum review effort
below Max so that Adaptive, once the default, chooses among the lower levels only. Max, Adaptive
and scan settings saved during the preview now apply even in organisations that had
preview features off, so check what was saved. The dependency-vulnerability and
licence-compliance scans (GA, off by default) add to the AI credits a review uses; the
Secret Protection AI Scan (GA, off by default) uses Secret Protection AI credits.
Automatic reviews at Adaptive effort dispatched from 15 to 31 December 2026 cost 30%
less (manual reviews and the other levels are excluded), so baseline code review spend without that discount, and again after
the default changes on 14 January
([GitHub changelog, 15 December 2026](https://github.blog/changelog/2026-12-15-copilot-code-review-max-adaptive-security-scans-and-holiday-discount/)
and [GitHub Docs, estimated consumption](https://docs.github.com/en/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/code-review#estimated-consumption),
read 19 December 2026).

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
