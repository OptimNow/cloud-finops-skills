# Cloud FinOps by OptimNow

Cloud Financial Management, also called FinOps, is the discipline of knowing what a
company spends on cloud and AI, deciding what that spend should be, and acting on the
gap. This plugin gives Claude that expertise: how cloud and AI providers bill, where
money is wasted, how to commit, allocate and forecast, and how to run the practice.
It is written from enterprise delivery experience, aligned with the FinOps Foundation
framework, and updated weekly from the providers' own documentation.

## Start here

Four entry points each do one job. In claude.ai chat and in Cowork, type `/` in the
message box, or select **+**, and pick one. In Claude Code, type
`/cloud-finops:bill-review` (or the other names), or ask for it by name.

- **bill-review.** Paste or attach a cost export (AWS Cost Explorer or CUR, Azure Cost
  Management, a GCP billing export, or a FOCUS file) and get the three main cost
  drivers, the likely waste and the next steps. It works on what you paste and never
  asks for access to your account; mask account numbers and resource names before
  pasting. With no export at hand, it offers a synthetic sample bill.
- **commitment-check.** A few questions about your usage, then whether to buy a
  reservation, Savings Plan or committed use discount, how much, for which term, and
  what to check first.
- **ai-cost-estimate.** Describe an AI workload (an agent, a chatbot, a batch job) and
  get a monthly estimate with the arithmetic, the assumptions and the levers that lower
  it.
- **where-to-start.** Five questions that place your FinOps maturity, then the first
  three workstreams.

Or paste one of these as it is:

- *"Our cloud bill grew faster than revenue this year. Which three decisions should I
  ask my team to bring me?"*
- *"Half of our spend has no owner tag. How do we reach an allocation finance will
  accept before the next budget cycle?"*
- *"Our Kubernetes clusters use a third of the CPU they request. Where do I start to
  bring the bill down without risk to production?"*

## Who it is for

You do not need to know the vocabulary. Ask the question the way you would ask a
colleague, in English or in French, and Claude finds the guide that answers it.

- **Executives (CTO, CIO, CFO).** Decisions and their business impact, with the
  mechanics kept to what the decision needs. *"Are we spending the right amount on
  cloud for a company our size?"*
- **Finance, procurement and product.** Budgets, forecasts, contracts, what to charge
  back to whom. *"Our AWS enterprise agreement renews in six months. What should we
  check on the term sheet before signing?"*
- **FinOps practitioners.** Allocation, commitments, KPIs, the operating model.
  *"A third of our bill is unallocated. How do we reach a defensible allocation of
  shared costs?"*
- **Engineers and platform teams.** What to change, and the query to run in your own
  account to find it. *"Our NAT gateway bill is higher than the compute it serves.
  Where does it come from and what do we change?"*

When the question is about your own resources, Claude cannot see your cloud account:
it hands you the detection query to run yourself and reads the result with you.

## Plugin or connector?

The library exists in two forms in the Claude directory. If you use Claude, start
with this plugin. Add the connector as well to keep the few guides the plugin leaves
out (listed below) one call away. For everything else it changes nothing: in our test
of November 2026, with both installed, Claude never called the connector, and every
answer that used the library took it from the plugin.

- **This plugin** adds the knowledge to Claude as text files it reads when a cost
  question comes up. Nothing runs, nothing is sent anywhere: it works like a reference
  book on the desk. Add it once and ask.
- **The MCP connector**, listed separately, is a small service Claude can query for the
  whole library, one guide or runbook at a time, by topic or by your question. It works
  like a librarian you can call. It suits sessions where you want Claude to search the
  library rather than carry it, and assistants other than Claude. On its own, in the
  same test, it answered 15 of 16 questions from the library with Claude Opus 5.5 and
  7 with Claude Sonnet 5.5, against 16 and 13 for this plugin.

## What the plugin contains

Text files only, under `skills/`. Each of the four entry points above is one short
`SKILL.md` that loads the main skill and names the guides it needs; `bill-review` also
holds `sample-bill.md`, a synthetic bill. The main skill, under `skills/cloud-finops/`:

- `SKILL.md`, the entry point: how to reason about a cost question, which guide answers
  which topic, and the rule on price figures (mechanics are durable, absolute prices
  are not, so a current price comes from a live source and carries its date).
- `references/`, one guide per provider or discipline: AWS, Azure, GCP, Bedrock,
  Azure OpenAI, Vertex AI, Anthropic billing, Databricks, Microsoft Fabric, Snowflake,
  Kubernetes, tagging, allocation and showback, chargeback, anomaly management, KPIs,
  forecasting, contracts, AI cost management, agentic FinOps, SaaS and IT asset
  management, GreenOps.
- `playbooks/`, one short runbook per named waste pattern (idle NAT gateway, snapshot
  sprawl, expiring reservation with no decision, oversized GPU instance, and more):
  symptoms, a detection query you run in your own account, the fix and the
  anti-pattern.
- Every guide and runbook declares, in its header, the questions it answers, written
  the way people ask them, in English and in French. That is how a question in your
  own words finds its file.
- Not in the plugin, so that it stays within the size the directory publishes: the
  per-service lists of inefficiency patterns (AWS, Azure, GCP), the OCI and on-premises
  guides, and the dated digest of what the providers changed over the last 90 days.
  The skill keeps an index of them, one line for each pattern, and tells Claude where
  to read them: the MCP connector serves them, and they are on GitHub under
  `library/references/`.

## What the plugin does not do

It runs no code. It declares no hooks, no commands, no agents and no MCP server. It
sends no data anywhere and reads nothing from your machine: the model reads these
files as context and answers from them. It cannot see your cloud account; for a
question about your own resources it hands you the detection query to run yourself.
If your session also holds a connector to your cloud account or your cost platform,
the skill tells the model to ask you before the first read, to run a runbook's
detection only and never its fix, and to say which accounts and regions it covered.
That is an instruction to the model, not a lock, and it acts only once the skill is
loaded: give that connector a read-only role.
The skill names one public website for current prices, the OptimNow AI Pricing Hub;
whether the model opens it is decided in your session, and the plugin itself makes
no request. Where a reference quotes a dated figure from one of that site's guides, the
skill also names the `get_live_figures` tool of the separate MCP connector above, for
sessions where you have added that connector; without it, the skill gives the guide's
link.

## Updates

Content is updated weekly from primary provider sources. The Claude directory serves
each merge to the `main` branch of the repository; an install from the Claude Code
marketplace moves at each tagged release.

If an answer was wrong or incomplete, or a question found nothing, report it at
<https://github.com/OptimNow/cloud-finops-skills/issues/new/choose> with the
wording you used. Each confirmed report is checked against the provider's own
documentation, fixed, and becomes a test question run before every release.

## License and source

Licensed under CC BY-SA 4.0 (see `LICENSE`). Credit OptimNow when you reuse the
content. The full repository, with the installer for other tools, the MCP server,
the contribution guide and the change history, is at
<https://github.com/OptimNow/cloud-finops-skills>.
