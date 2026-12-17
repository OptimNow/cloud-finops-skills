---
name: finops-ai-value-management
fcp_domain: "Quantify Business Value"
fcp_capability: "Planning & Estimating"
fcp_capabilities_secondary: ["Forecasting", "FinOps Practice Operations", "Unit Economics"]
fcp_phases: ["Inform", "Operate"]
fcp_personas_primary: ["FinOps Practitioner", "Leadership"]
fcp_personas_collaborating: ["Engineering", "Product", "Finance"]
fcp_maturity_entry: "Walk"
business_coverage: ["ai-platforms:budget:deep", "ai-platforms:ai:deep"]
questions:
  - q: "Our AI projects cost a lot. When do they pay back, and which ones should we stop?"
    persona: "Executive"
    section: "Stage gate model"
  - q: "How do we decide which AI initiatives get funded next quarter?"
    persona: "Executive"
    section: "The AI Investment Council"
  - q: "Is the AI value my teams report real, or a forecast dressed as a result?"
    persona: "Executive"
    section: "Realisation rate is not a quality metric"
  - q: "How do we quantify the business value of an AI feature: cost displacement, revenue uplift, retention or premium pricing?"
    section: "Pick the method from the economic mechanism"
  - "What does an AI initiative cost beyond the API bill?"
  - q: "Can we book an AI saving in the P&L, and when is it only spend avoided?"
    section: "Book the value somewhere"
  - "Nos projets IA coûtent cher : quand sont-ils rentabilisés, et lesquels arrêter ?"
---

# FinOps for AI: Managing Value and Practice Operations

> Guidance on how FinOps practices should evolve to manage AI investments at scale.
> Covers the specific challenges AI brings to practice operations, best practices for
> cost and value management, and the AI Investment Council model for governance.
>
> Distilled from: ["Managing AI Value Using FinOps Practice Operations"](https://www.finops.org/wg/managing-ai-value-finops-practice-operations/)
> (FinOps Foundation AI Working Group paper, February 2026, CC BY 4.0; contributors
> include Jean Latiere et al.)

---

## Why AI complicates FinOps practice operations

The State of FinOps 2026 survey shows AI spend management has become near-universal
among respondents, and AI cost management ranks as the skillset their FinOps teams most
need to develop (the figures are quoted once in `finops-for-ai.md`; the survey's
organisational findings sit in `finops-framework.md`). The challenge is operational
readiness rather than awareness.

Standard FinOps practice operations - building accountability, enabling collaboration,
driving optimisation - face compounded challenges when AI is in scope:

| Challenge | Why it matters |
|---|---|
| High volume of concurrent AI projects | Standard portfolio review cadences cannot keep up |
| Speed of development and decision cycles | Projects spin up, scale, or fail faster than monthly billing cycles |
| Novelty of AI services and use cases | No established benchmarks; forecasting accuracy is low |
| Executive-level visibility on all AI spend | Every cost anomaly becomes a leadership conversation |
| Non-engineering teams building with AI | Shadow AI spend appears outside traditional governance perimeters |

---

## Best practices for managing AI value

### Establish ownership and accountability

Decide the ownership model before projects start - by team, project, or department.
AI carries its own risk profile (ethical, compliance, cost), so accountability must
be explicit from the start.

- Define who owns AI spend and the value it is expected to produce
- Ensure owners understand organisational policies, which may be evolving rapidly
- Accountability should cover both cost and outcomes - not cost alone

### Track and allocate costs

- Tag all AI resources at provisioning time (model, team, project, environment)
- Decide what to track: performance, cost, or both - and be explicit about priority
- Treat cost data quality as a prerequisite for any value conversation
- Monitor per-query charges from SaaS vendors as AI agents interact with their APIs
- Implement cost attribution for agent-driven SaaS usage separate from human usage
- Maintain a live **agent inventory**: every agent in production, its business
  owner, and the KPI it is supposed to move. "Agent sprawl" - Copilot rollouts,
  chatbots, coding assistants, and business-unit deployments central IT never sees -
  is the AI-era shadow-IT pattern, and few enterprises can produce this list
- Record P(success), T(verify), T(do), and failure blast radius per use case at
  stage-gate reviews (see the agent deployment inequality in `finops-for-ai.md`)
- Maintain an inventory of agent payment instruments (wallets): owner, funding
  source and budget, platform (AgentCore, Cloudflare, other), and the use case
  each serves
- Ingest agent payment ledgers (wallet/session level) into cost reporting
  alongside token spend and SaaS per-query charges

### Expand the FinOps collaboration model

AI introduces new stakeholders who are not traditional FinOps participants:
data scientists, ML engineers, AI product owners. Include them in cost reviews.

- Broaden cost review participation beyond finance and engineering leads
- Build shared literacy on AI cost drivers across all stakeholders
- Distribute accountability - cost ownership should not sit only with the finance team

### Set budgets and plan thresholds per AI project

AI workloads are volatile. Standard annual budget cycles do not fit.

- Set project-level budget thresholds, not only department-level budgets
- Build flexibility for training runs, testing phases, and scaling events
- Consider company-level spend caps during early adoption to allow experimentation
  without runaway exposure
- Manage the line on a rolling forecast with the annual budget as the guardrail;
  when the forecast lands outside its band, re-forecast with tighter guardrails
  before cutting (`finops-forecasting.md`, "Volatile and AI workloads")

### Fund incrementally, not upfront

The less structured or proven an AI project is, the more frequently it should be reviewed.

- Do not allocate months of budget when forecasts are only reliable for a few weeks
- Use frequent review cycles to enable a fail-fast approach
- Adjust funding incrementally as implementation details become clearer

### Use the right tools

- Deploy dashboards and alerts for real-time cost visibility - monthly bill reviews
  are too slow for AI workloads
- Implement hard spend caps for experimental or high-speed workloads
- Make spend caps visible to the teams operating the workloads, not only to finance
- Track per-query SaaS charges separately from traditional seat-based licensing
- Set query budgets for AI agents interacting with external SaaS APIs

### Build new skills in the FinOps team

FinOps teams need to develop fluency in:
- AI service architectures and cost drivers (tokens, compute, tools, agents)
- Automation and anomaly detection tooling
- Cross-functional communication with AI and data science teams

### Move from reactive to proactive cost management

Waiting for the monthly invoice is not a viable operating model for AI spend.

- Set proactive guardrails (token budgets, output caps, model routing policies)
- Define spend thresholds that trigger review before costs escalate
- Align AI spending decisions to organisational goals in real time, not retrospectively

### Define and track unit economics

Token-level cost visibility is the prerequisite; the metric that matters is cost per
unit of business value. **ROI is not a KPI - it is computed from KPIs and cost.**
If success KPIs are undefined, inference-layer optimisation is premature
optimisation.

| Metric level | Example |
|---|---|
| Infrastructure | Cost per GPU hour |
| Model | Cost per 1M tokens by model |
| Task | Cost per AI prediction, cost per document processed |
| Business value | Cost per resolved support ticket, cost per qualified lead |

Unit economics enable comparison across AI investments and anchor the value conversation
at a level that is meaningful to business stakeholders.

**The ratio now has a name in the wider discipline.** The Tokenomics Foundation's working
definition (v0.5.2, September 2026) frames AI economics as converting energy and capital
into AI capabilities and consuming them to realise measurable business value, and its
executive director has proposed *total cost of AI* (TCA) as the numerator of AI unit
economics: everything converted into AI capability, over realised value that clears a
quality bar. The FinOps Foundation has since published a two-step method ("The Total Cost
of AI (TCA) and per Product TCA", last updated 18 November 2026). Step 1 builds a fully
loaded rate per delivery path, meaning how AI capacity is bought (self-hosted, CSP-hosted
service, model provider API, seat-based subscription, SaaS-embedded AI): five cost pools
(direct consumption or capacity, shared infrastructure, platform labour,
platform-provision costs, idle and committed waste) over units delivered (tokens or
active seats). Step 2 multiplies each rate by a product's usage across three drivers
(product runtime, build and maintain, team agents and assistants) and adds
product-specific costs such as delivery labour and human review. Idle and committed
waste stays a visible pool in the rate. It is the Foundation's method, not a standard,
and it is the framing this file already uses
(<https://www.finops.org/wg/total-cost-of-ai-tca/>, read 17 December 2026). The numerator is the full
cost surface in `finops-for-ai.md`, of which model consumption is routinely a minority;
the denominator is the booked value described under "Book the value somewhere" below.
Source: Tokenomics Brief, "Why Tokens Aren't the AI Bill: Introducing Total Cost of AI"
(7 September 2026, <https://www.youtube.com/watch?v=SE2sPwZE_t4>) and
<https://www.tokeneconomics.com>.

### Optimise AI platform and GPU utilisation

- Monitor GPU and inference compute utilisation rates
- Rightsize clusters and adjust capacity based on observed utilisation
- Use cheaper compute tiers (spot, batch) where latency is not a constraint
- Embed cost visibility directly into data scientist and ML engineer workflows

### Use AI to improve FinOps itself

AI tools can assist with spend forecasting, anomaly detection, and cost attribution.
Note: high variance and non-determinism in AI outputs means human review remains
required; AI accelerates FinOps work without replacing judgment.

**Documented example: "SQL does the maths, the model does the talking".** One airline
platform team, with a seven-figure Azure bill and no dedicated FinOps team, built a
semi-agentic FinOps assistant around a split that answers the variance problem directly:

- **Deterministic numbers.** Billing data lands raw and append-only, is normalised to
  FOCUS with ownership attached, and every figure the assistant quotes is computed by SQL
  at query time. The model never does arithmetic.
- **The model explains.** The language model reads the query results and writes the
  explanation, and every recommendation traces back to the rows that produced it.
- **Evidence, not permissions.** The assistant has read access to evidence and no write
  access to infrastructure. Its recommendations come out as infrastructure-as-code
  changes (storage tier moves, compute sizing) that an engineer reviews and merges like
  any other change. Nothing runs autonomously.
- **Value, not consumption.** For AI coding tools, the team attributed cost to successful
  deployments rather than stopping at a spend total, and said plainly that the link to
  business value was still to be made.

The team reported a 15% reduction in cloud run rate over three months. That is one
organisation's own result; the transferable part is the design, which keeps the
non-determinism the paragraph above warns about out of every number a decision rests on.

*Sourcing note:* practitioner-reported, from Ina Shabani (Transavia), "Can You Trust an AI
FinOps Agent?", Tokenomicon FinOps X Amsterdam, September 2026
(https://www.youtube.com/watch?v=gzqak-gAv-o, viewed 13 October 2026). It describes one
organisation's design, not vendor mechanics.

### Communicate AI value to executives

Practitioners from Google Cloud and Shopify, quoted in the FinOps Foundation
working-group paper this file distils, describe the same pattern of proactive CFO
communication:

- Frame AI investments in business outcomes, not technical metrics
- Provide regular updates before surprises occur - weekly during rapid scaling phases
- Use scenario planning to show cost ranges under different growth assumptions:
  base, expected and aggressive per AI line, with the driver assumptions written
  beside each (the method is in `finops-forecasting.md`)
- Build trust through transparency about both successes and failures
- Create executive dashboards that show cost-to-value ratios, not just spend

---

## The AI Investment Council

### Purpose

An AI Investment Council is a cross-functional governance body for AI spending decisions.
It is the organisational mechanism for implementing the best practices above at scale.

Analogous to the Tiger Teams organisations formed during early cloud adoption - appropriate
when technology is evolving fast, architectures are not yet standardised, and cost
outcomes are uncertain.

**Council objectives:**
- Identify and evaluate high-impact AI investment opportunities
- Advise on portfolio strategy and risk management
- Ensure AI investments align with organisational mission, ethics, and financial discipline
- Develop consistent methods to tie AI cost to business value

### Guiding principles

| Principle | Description |
|---|---|
| Strategic | Aligned with business goals; move fast, spend intentionally |
| Disciplined | Every AI dollar has an owner |
| Responsible | Start small, prove value, then scale |
| Future-ready | Scalable and competitive |

### FinOps role in the council

FinOps is a strategic partner in the council and sits in it from the first review.

FinOps provides:

| Area | FinOps contribution |
|---|---|
| Financial oversight | Cloud infrastructure, training, inference, third-party AI services, experimentation budgets, per-query SaaS charges |
| ROI and value measurement | Business value metrics, cost-to-value ratios, payback periods |
| Cost transparency and chargeback | Showback/chargeback models; visibility into which teams, products, or models drive cost; attribution of agent-driven SaaS queries |
| Optimisation guidance | Attribution of shared AI platforms; model selection trade-offs; compute rightsizing; query optimisation for SaaS APIs |
| Risk and compliance input | Guardrail recommendations; anomaly thresholds; tagging schema validation; query rate limits |

### Council membership

Recommended personas:

- Business / Product owners
- AI / Technology leads
- Enterprise Architecture
- AI or Technology Platform teams
- Infrastructure leaders (cloud, data centre, colo)
- IT Security / Risk Management
- Finance and IT Finance
- FinOps leads
- Procurement / Contract owners

**Chair:** C-level or senior executive. A FinOps Executive Technology Leader profile
is well-suited to lead.

---

## Council operations

### When review is required

| Trigger | Action |
|---|---|
| New AI initiative requests incremental funding | Mandatory review |
| AI pilot seeks to scale | Mandatory review |
| AI spend exceeds predefined threshold | Mandatory review |
| Variable-cost AI service introduced | Mandatory review |
| Low-cost experimentation within budget | Can proceed without review |

### Review cadence

- Meet as needed; many organisations default to monthly
- Cadence should be frequent enough to avoid engineering teams idling while waiting
  for approvals, but not so frequent that council members cannot attend consistently
- No proxies - council members should attend directly

### What each review produces

The goal of each meeting is a short-term approved spend list allowing projects to
carry forward to the next milestone. Reviews should focus on value, risk, and funding
decisions; detailed cost and architecture debates belong in the working sessions.

Required inputs per project:
- Actual spend vs expectations
- Value signals against defined KPIs
- Cost risks and anomalies
- Optimisation actions underway
- Funding request for next milestone only

### Stage gate model

| Stage | Focus |
|---|---|
| Concept | Value proposition, model shortlist, risk scan |
| MVP | Cost and value baselines, token/output budgets, testing plan |
| Pilot | Cost attribution live, unit economics tracked, guardrails enforced |
| Launch | Business case validated, post-decision review scheduled |
| Scale | Margin target met, model routing tuned |
| Sunset | Defined criteria met or missed for two consecutive reviews |

### Guardrails checklist (evaluated at expert review stage)

- [ ] Token budget defined
- [ ] Max output tokens per call set
- [ ] Anomaly detection threshold configured
- [ ] Model routing policy documented
- [ ] Prompt caching enabled where applicable
- [ ] Tagging schema present and validated
- [ ] Per-query SaaS budgets established for agent workflows
- [ ] Query rate limits configured for external API calls
- [ ] Payment session caps, expiry, and merchant allowlists configured for any
      agent with a payment instrument (x402/MPP)

### Escalation rules

Auto-escalate to council if a project:
- Exceeds approved budget by >15%
- Misses two consecutive milestones
- Fails quality gates

---

## Scaling AI without surprises

The working-group paper's contributors describe these patterns for scaling AI
investments:

### Phased scaling approach

- Start with controlled experiments in low-risk areas
- Establish cost baselines before expanding scope
- Use progressive rollouts with clear go/no-go criteria
- Build organisational muscle memory through smaller projects first

### Operational governance patterns

- Implement automated cost controls that enforce limits, not just alert
- Create self-service dashboards for teams to monitor their own spend
- Use infrastructure-as-code to standardise AI deployments and cost controls
- Establish clear escalation paths before issues arise

### Communication cadence

- Weekly updates during rapid scaling or experimentation phases
- Monthly business reviews focused on value delivery, not just cost
- Quarterly strategic reviews to align AI portfolio with business priorities
- Ad-hoc escalations for any spend anomaly >10% of forecast

---

## Defining success for AI investments

An AI investment is considered successful when it demonstrates:

- Clear business value or fast validated learning
- Cost visibility and predictable spend patterns
- Data-driven scaling decisions based on unit economics

The council's role is not to minimise AI ambition. It is to ensure AI spending is
intentional, attributed, and tied to outcomes the organisation has agreed to pursue.

---

## Quantifying the value side of the business case

Everything above governs *whether* to fund an AI investment. This section is about the
number you put on the value side when you do, because that is where AI business cases
fail. The cost side is arithmetic over token rates and harness components. The value side
is usually a productivity claim someone estimated in a meeting, and it does not survive a
finance review.

### Pick the method from the economic mechanism, not from the use case

There are four ways an AI feature produces money, and the right method follows from
which one is at work. Choosing by use-case label instead of by mechanism is the
common structural error.

| Method | The mechanism | Typical use cases |
|---|---|---|
| **Cost displacement** | Work a human used to do is now done without them | Support deflection, document processing, data entry |
| **Revenue uplift** | Conversion or basket size moves | Recommendations, personalised marketing, dynamic pricing |
| **Retention uplift** | Customers who would have churned do not | Churn prevention, proactive customer success |
| **Premium monetisation** | Customers pay more for an AI-bearing tier | AI subscription tiers, freemium upgrades, paid add-ons |

A feature can plausibly touch two of these. Model the one you can measure, and name the
other as unquantified upside rather than folding a guess into the headline figure.

### The four traps, one per method

Each method has a characteristic way of being overstated. In the business cases OptimNow
has reviewed, these account for most of the gap between the case and its realised
outcome.

- **Cost displacement, gross of residual review.** A deflection rate is not a saving.
  Some proportion of AI output still needs a human to check it, and that review has a
  cost per unit. The saving is the displaced human cost *net of* residual review cost.
  Quoting the deflection rate alone overstates the case, and the error grows as review
  rates rise on harder work. Price the displaced work at the marginal cost of the
  process as it runs today, which may already be optimised or offshored, not at a fully
  loaded salary: the Tokenomics Foundation's value classification converts hours at
  loaded cost, an upper bound for a mature process. And expect human throughput metrics
  to worsen once agents take the easy cases, because the work left is harder: compare
  cost per resolved event across the whole system, not human productivity before and
  after (Tokenomics Foundation value working group discussion, August 2026, Tokenomics
  Brief, <https://www.youtube.com/watch?v=zA-raSjCwMY>).
- **Revenue uplift, absolute versus relative.** A conversion rate moving from 3.0% to
  3.2% is an absolute uplift of 0.2 percentage points, not a relative uplift of 6.67%.
  The formulas take percentage points. Entering the relative figure inflates the value by
  a factor of tens, which no other input error in the category matches. Churn
  reduction carries the same trap.
- **Retention uplift, period mismatch.** Customer value is normally held annually and the
  business case runs monthly. The annual value has to be brought to the period of the
  calculation, and a retained customer's value accrues over their remaining life, not in
  the month they were saved.
- **Premium monetisation, gross of existing COGS.** Only the margin above what you were
  already paying to serve that subscriber counts. Charging the full subscription price
  into the value column counts infrastructure you were paying for anyway.

### Labour claims carry three different baselines

Cost displacement is the method most business cases reach for, and "labour saved" is
where they blur. The Tokenomics Foundation's value working group (*Classifying and
Measuring Realized Value from AI*, Release Candidate 3, 9 December 2026,
<https://www.tokeneconomics.com/ai-value-classification/>)
splits it into three claims that each need their own baseline. The split is worth
adopting because a case that blends them cannot be audited:

| Claim | What happened | Baseline to measure against | Where it usually fails |
|---|---|---|---|
| **Capacity gain** | The same people produce more | The pre-AI output rate of the same team | No counterfactual: extra output only carries value if it was wanted and is used |
| **Augmentation** | AI does part of the task, the human stays in the loop | The human alone on the same task | Gross of the review time the human still spends (the residual-review trap above) |
| **Automation** | AI does the task end to end | The better of the human alone and the previous automation, plus a quality gate | Counting output that failed the gate; nobody named as owner of the decision once the human is out of the loop |

Say which one a case is making. Augmentation is the easiest to measure and the one most
often overstated, because the review time is left out. Automation is the only one that
removes a cost line, and only if the freed capacity is redeployed or removed (next
section). Capacity gain and new
capabilities routinely weigh more with executives than cost avoidance, which is exactly
why they need the strictest counterfactual: without one, the ROI story collapses into an
FTE estimate nobody will sign.

When an agent's unit cost is compared with a human's, the agent side includes the human
review and exception handling that remain, not only the model and tool spend.

### Realisation rate is not a quality metric

Realisation rate answers "did the model produce usable output at all?" - it captures
timeouts, errors, and empty responses. It is orthogonal to quality. An AI call can be
counted as realised and still need human editing before use, which is what the review
rate measures, and still fail to resolve the request, which is what the deflection rate
measures.

Collapsing these into one "accuracy" number is a frequent modelling error and it usually
double-counts the discount: the same shortfall gets applied twice, once as realisation
and once as review, making the case look worse than it is. Keep the three dimensions
separate and state which one each input refers to.

### Report the sensitivity, not just the point estimate

A single ROI figure invites a debate about whether it is right. A sensitivity ranking
moves the conversation to what would have to be true, which is the conversation worth
having with a CFO.

Vary four things independently and rank them by impact: volume, realisation rate, cost,
and the value driver. The output that matters is not the optimistic and pessimistic
bounds, it is **which variable breaks the case first**. That names the assumption to go
and validate before committing, and it usually is not the one the room was arguing about.

Two structural points to carry into the readout:

- Volume dominates in cost-displacement cases, because both cost and value scale with it.
  A case that only works at three times current volume is a forecast, not a business case.
- Where a case is sensitive above all to the value driver, the honest reading is that it
  rests on an unvalidated business assumption rather than on an AI capability. Stage-gate
  it on measuring that assumption, not on building more.

### Book the value somewhere, or it is not yet value

A value claim survives a finance review when it can name three things: the category of
value it is (which mechanism above), the conversion it went through (hours, tickets or
conversion points into money), and the line in the financial statements where it lands.
The same working-group draft proposes five destinations, and they are the useful
discipline:

| Destination | What it means | Test |
|---|---|---|
| **New revenue won** | Revenue that would not otherwise have existed | Attributable in the sales or billing system, not modelled |
| **Revenue retained** | Churn that did not happen | Cohort comparison, brought to the period of the case |
| **Spend removed** | A cost line that is smaller this quarter than last | Visible in the P&L or the vendor invoice trail |
| **Spend avoided** | Growth absorbed without the spend that would have come with it | Budget-relative and counterfactual: state the baseline avoided against |
| **Capital freed** | Capacity, licences or hardware released for other use | Only counts once redeployed or disposed of |

Two rules follow. **Spend removed and spend avoided are not interchangeable.** Removed
shows up in the ledger without argument; avoided rests on a counterfactual and is only as
credible as the baseline it is measured against. A case that reports avoidance as removal
is caught by the first controller who compares it with actuals. **Freed capacity with no
destination is a tracked estimate, not booked value.** A company-wide assistant that saves
every employee half an hour a day is real, and visible to anyone who looks, but until a
team is resized, a hiring plan is reduced, or the hours are redirected into output someone
pays for, it has nowhere to land in the books. Carry it as a tracked FTE-equivalent figure
with a review date, and move it to spend removed or new revenue won in the quarter someone
acts on it. Reporting it as savings in the meantime is a fast way for an AI programme to
lose credibility with Finance.

The value working-group taxonomy was unpublished at the time of writing (September 2026);
re-check it against <https://www.tokeneconomics.com> once the paper ships.

### Where the arithmetic lives

The formulas, worked examples, and the assumptions-and-limitations section behind all of
the above are maintained in the OptimNow
[AI ROI Calculator](https://airoicalculator.optimnow.io) and specified in full in its
[METHODOLOGY.md](https://github.com/OptimNow/ai-roi-calculator/blob/main/METHODOLOGY.md).
They are deliberately not restated here: they are generated into the calculator's MCP
server by a synchronised build with drift detection, and a copy in this file would sit
outside that machinery and diverge.

To compute a case rather than reason about one, use the calculator or its MCP connector
(see INSTALLATION.md). Model prices feeding it come from the same live source this skill
routes to, so the cost side carries its own as-of date.

---

## See also

- `finops-genai-capacity.md` - Capacity model decisions (provisioned vs shared) across providers
- `finops-anthropic.md` - Anthropic-specific billing and governance controls
- `finops-azure-openai.md` - Azure OpenAI PTU model and cost allocation
- `finops-bedrock.md` - AWS Bedrock billing and cost attribution
- `finops-vertexai.md` - GCP Vertex AI billing and cost allocation
- `finops-for-ai.md` - the harness cost surface, which is the cost side of the same
  business case (the components around the model call routinely outweigh the model call)

---

> Sources: FinOps Foundation AI Working Group paper
> ([Managing AI Value Using FinOps Practice Operations](https://www.finops.org/wg/managing-ai-value-finops-practice-operations/), CC BY 4.0, adapted), State of FinOps 2026, Google Cloud
> and Shopify practitioner insights on AI scaling governance; Tokenomics Foundation
> definition v0.5.2 and the Tokenomics Brief episode "Why Tokens Aren't the AI Bill"
> (September 2026) for the TCA framing, labour split and ledger destinations.

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*