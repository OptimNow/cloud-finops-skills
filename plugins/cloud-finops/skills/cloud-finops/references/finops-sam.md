---
name: finops-sam
fcp_domain: "Optimize Usage & Cost"
fcp_capability: "Licensing & SaaS"
fcp_capabilities_secondary: ["Intersecting Disciplines"]
fcp_phases: ["Optimize", "Operate"]
fcp_personas_primary: ["FinOps Practitioner", "Procurement"]
fcp_personas_collaborating: ["Engineering", "Finance", "Leadership"]
fcp_maturity_entry: "Walk"
business_coverage: ["saas:saas:deep", "saas:waste:deep", "saas:contracts:partial", "saas:bill:partial", "saas:budget:partial", "saas:commitments:partial"]
questions:
  - q: "How many SaaS tools are we paying for, and how do we find the ones nobody uses?"
    section: "Discovery Methods"
  - q: "What is SaaS sprawl, and how does it show up in our spend?"
    section: "SaaS Sprawl Patterns"
  - q: "Do we need a SaaS management platform, and how do we choose one?"
    section: "SaaS Management Platform (SMP) Landscape"
  - q: "Who owns SaaS licences: IT, Procurement or the business?"
    section: "SAM Governance Model"
  - q: "Which SaaS metrics should we track to prove the programme pays?"
    section: "Key metrics"
  - q: "Our AI support tool sells credits. Is one credit a fair price versus calling the model API ourselves?"
    section: "Credit-priced AI products"
  - q: "A vendor offers unlimited AI usage for a flat fee. What is the risk?"
    section: "Credit-priced AI products"
  - "Combien d'outils SaaS payons-nous, et comment trouver ceux que personne n'utilise ?"
---

# FinOps for SaaS Asset Management (SAM)

> SaaS management as a FinOps capability: discovery, license optimisation, renewal governance,
> SaaS Management Platforms (SMPs), shadow IT detection, and the connection to AI transition
> readiness. 6 sprawl patterns for diagnosing waste and building optimisation roadmaps.

---

## Why SAM matters for FinOps
<!-- ref:37b46c22605776cb -->

SaaS has become one of the largest and least visible cost categories in most organisations. Unlike IaaS, where billing data flows through cloud provider consoles, SaaS spend is decentralised: purchased on corporate credit cards, expensed by individual teams, auto-renewed without review, and rarely consolidated into a single view.

The State of FinOps 2026 survey (6th edition, 1,192 respondents, $83+ billion in cloud spend, published February 2026) confirms that SaaS is now firmly within the FinOps scope: 90% of respondents manage SaaS or plan to (up from 65% in 2025). Licensing management has also grown to 64% (up from 49%). This expansion reflects a practical reality: SaaS and IaaS are often interchangeable (a managed database versus an RDS instance, a SaaS observability tool versus self-hosted Prometheus), so managing one without the other creates blind spots in cost allocation and optimisation.

Gartner forecasts that by 2028, over 70% of organisations will centralize SaaS management using a SaaS Management Platform (SMP), up from less than 30% in 2025. The same Gartner forecast holds that organizations that fail to centralize SaaS lifecycle management will overspend on SaaS by at least 25% due to unused entitlements and unnecessary overlapping tools, and remain five times more susceptible to cyberincidents or data loss. These are analyst projections, not measured outcomes.

The structural problem is not access to tools. It is loss of control. A mid-sized organisation may run 120+ SaaS applications, where license renewals go unreviewed and tools described as mission-critical are used by three people. Finance discovers overlapping tools doing the same job only during emergency audits, by which point procurement has become the bottleneck instead of the enabler.

**Connection to the FinOps Inform phase:** You cannot optimise what you cannot see. SaaS visibility is the prerequisite for license optimisation, renewal negotiation, and any serious application rationalisation effort.

---

## SaaS Sprawl Patterns (6)

These patterns describe the most common forms of SaaS waste. Use them to diagnose an organisation's SaaS estate and prioritize remediation.

**Unused or Underutilised Licenses (Shelfware)**
Type: License Waste

Licenses allocated to users who have not logged in within 30, 60, or 90 days. Common with enterprise agreements where seats are purchased in bulk and assigned broadly. Often the largest single source of SaaS waste.

- Implement automated license reharvesting after a defined inactivity threshold
- Notify users before revocation to avoid disrupting active but infrequent users
- Track reharvested licenses as a KPI: number of seats reclaimed per quarter
- Distinguish between inactivity (no login) and low usage (login but minimal feature use)

**Overlapping and Redundant Applications**
Type: Portfolio Waste

Multiple tools serving the same function across different teams. Marketing uses Tool A for project management, Engineering uses Tool B, Operations uses Tool C. Each was chosen locally for valid reasons, but the aggregate cost and data fragmentation is significant.

- Conduct application rationalisation: map tools to business functions, identify overlaps
- Consolidate to a single tool per function where possible, or establish a maximum of two
- Use feature-level usage data (not just login frequency) to determine which tool best serves the organisation's needs
- Involve end users in consolidation decisions to reduce resistance

**Per-Query Agent Billing**
Type: Emerging Cost Model

SaaS vendors are introducing per-query pricing specifically for AI agent interactions, moving beyond traditional seat-based models. As of March 2026, this represents a fundamental shift: agents do not need seats, but they generate thousands of API calls. A single agent workflow might query multiple SaaS systems, each charging per interaction.

- Monitor agent-to-SaaS API call volumes as a new cost driver
- Implement rate limiting and caching strategies to control per-query costs
- Negotiate bulk query packages or agent-specific pricing tiers during renewals
- Track cost-per-outcome metrics: what business value did those queries generate?
- Consider hybrid models: human seats plus agent query allowances

**Consumption-billed AI workspaces (ChatGPT Enterprise)**
Type: Emerging Cost Model

An AI workspace subscription can carry a usage meter on top of the seat. On ChatGPT Enterprise the agreement sets one of two models: workspace credits, where ChatGPT Work draws from a shared pool of credits, or usage-based billing in USD against OpenAI's Enterprise token rate card. The two do not mix: on a USD-billed workspace, consumed credits are not an extra invoice line. Seat fees are separate from consumption in both. A small subset of Enterprise customers stays on the legacy Codex rate card until OpenAI migrates them to token-based pricing (as of 24 October 2026).

- Read the agreement before modelling: it decides whether the meter is credits or USD tokens
- Set the controls OpenAI provides: monthly user limits (workspace default, group or individual) and a workspace overage limit. Alerts notify but do not stop spending, and "No limit" is not a zero-spend cap
- Budget the seat and the consumption as separate lines
- Since 9 November 2026 ChatGPT Enterprise is also sold through AWS Marketplace, by private offer only (no list price). The charge lands on the AWS bill as a Marketplace line and eligible spend counts toward an EDP or PPA commitment, subject to the agreement; the product, its seat-plus-consumption model and its support stay with OpenAI. The purchase route moves the invoice and the commitment drawdown, not the unit economics: keep the workspace in the SaaS inventory, or it is tracked in neither place, and read the counting rule and cap in `finops-cloud-contracts.md`, "Marketplace private offers as a commitment lever" ([OpenAI](https://openai.com/index/chatgpt-enterprise-aws-marketplace/); [AWS Marketplace listing](https://aws.amazon.com/marketplace/pp/prodview-sscra4m7iracg), read 14 November 2026)

Sources: <https://learn.chatgpt.com/docs/enterprise/chatgpt-work-usage-and-cost>, <https://learn.chatgpt.com/docs/pricing>. The Enterprise token rate card (help.openai.com article 20001415) could not be reached for verification on 24 October 2026; read it for what each surface costs.

**Shadow SaaS**
Type: Governance Gap

Applications purchased or adopted without IT or procurement approval. Includes free-tier signups, credit-card purchases expensed individually, and trial accounts that convert to paid without review. Shadow SaaS introduces security risk (unvetted data handling), compliance risk (no DPA or SOC2 review), and cost risk (untracked spend).

- Deploy continuous discovery using multiple methods (see Discovery Methods section)
- Distinguish between shadow SaaS that signals unmet needs (positive signal) and careless purchasing (governance failure)
- Create an approved app catalog with a fast-track procurement process for low-cost tools, so employees do not feel the need to bypass IT
- Shadow IT is often a signal of innovation - govern it, do not crush it

**Auto-Renewal Without Review**
Type: Contract Waste

SaaS contracts that renew automatically without a usage review, pricing renegotiation, or competitive assessment. Often discovered only after the renewal window has closed. Particularly costly with multi-year enterprise agreements where termination notice periods are 60-90 days before renewal.

- Maintain a centralised renewal calendar with alerts at 90, 60, and 30 days before renewal
- Require a usage review and business justification before every renewal above a defined spend threshold
- Use actual usage data as negotiation leverage during renewal conversations
- Track auto-renewal clauses, price-lock guarantees, and true-up requirements as contract metadata
- Watch marketplace trials too: since 10 November 2026 a seller can make a 7-to-90-day free trial of a usage-based SaaS product on AWS Marketplace convert automatically to a paid subscription at the seller's usage-based price, with reminder emails and free cancellation before conversion. A trial an engineer starts becomes metered spend on the AWS bill: restrict `aws-marketplace:Subscribe` to a procurement role or a Private Marketplace, and review open trials and their conversion dates monthly ([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/11/aws-marketplace-free-trial-conversion/), read 14 November 2026)

**Tier Mismatch**
Type: Licensing Waste

Users assigned premium or enterprise-tier licenses when their actual usage only requires a standard or basic tier. Common with productivity suites (e.g., Microsoft 365 E5 assigned to users who only need E3 features) and collaboration tools with tiered pricing.

- Analyse feature-level usage to identify users who can be downgraded
- Implement a default-to-lowest-tier policy for new user provisioning, with upgrade requests requiring justification
- Review tier assignments quarterly, particularly after organisational changes
- Calculate the cost delta between current and optimal tier assignments to quantify savings

**Missing Contract Metadata**
Type: Governance Gap

SaaS contracts managed without structured tracking of critical terms: renewal dates, termination notice periods, price escalation clauses, data portability provisions, and exit strategies. This makes the organisation reactive rather than proactive, and creates lock-in by default rather than by choice.

- Store all contract metadata in a centralised system (SMP, ITAM tool, or at minimum a structured spreadsheet)
- Track: renewal date, notice period, price-lock expiry, data export provisions, SLA terms, and named owner
- Flag contracts without exit clauses or data portability provisions as high-risk
- Treat exit strategy as a first-class requirement during procurement, not an afterthought

---

## Discovery Methods

No single discovery method provides complete visibility into an organisation's SaaS estate. Effective SaaS discovery requires layering multiple methods to eliminate blind spots.

**SSO / Identity Provider Logs**
Source: Okta, Azure AD, Google Workspace
Strengths: Reliable view of sanctioned apps accessed via corporate credentials. Easy to implement. Shows login frequency and user-level access.
Limitations: Only covers apps integrated with SSO. Misses shadow SaaS, free-tier tools, and apps where users authenticate with username/password or personal email. SSO licenses can also be significantly more expensive, creating a cost barrier to onboarding all apps.

**Financial and Expense Records**
Source: Coupa, SAP Ariba, Concur, corporate credit card statements, AP systems
Strengths: Reveals what the organisation is paying for, including shadow SaaS that appears on expense reports. Can uncover contracts and subscriptions that IT does not know about.
Limitations: Only shows what is paid for - misses free-tier and trial usage. Delay between purchase and data availability (monthly reconciliation cycles). Line items are often vague, requiring AI-powered categorisation. No user-level attribution.

**API Connectors (Direct Integrations)**
Source: Vendor-specific APIs for major SaaS applications
Strengths: Deep usage and entitlement data directly from the vendor. Can show feature-level usage, not just login counts. High data quality.
Limitations: Only available for apps the organisation already knows about. Limited to the connectors the SMP provider supports (typically hundreds, not thousands). Cannot discover shadow SaaS.

**Cloud Access Security Broker (CASB)**
Source: Network-level traffic analysis (Netskope, Zscaler, Microsoft Defender for Cloud Apps)
Strengths: Can detect SaaS usage across the corporate network, including shadow SaaS. Designed for security, so it captures risk-relevant data. Good for tightly controlled environments.
Limitations: Only sees traffic on managed networks. Misses remote workers not on VPN, personal devices, and BYOD. Designed for security rather than financial optimisation - may flag apps but cannot provide cost or license data. Legacy perimeter-based approach that struggles in decentralised organisations.

**Browser Extensions**
Source: Lightweight agents deployed to corporate browsers
Strengths: Granular, real-time visibility into SaaS usage regardless of network. Can capture the long tail of smaller apps, free-tier tools, and shadow SaaS. Works for remote workers.
Limitations: Privacy concerns from employees. Difficult to scale across large enterprises. Requires managed browser deployment. Does not capture mobile-only SaaS usage.

**Email-Based Discovery**
Source: Corporate email metadata (signup confirmations, password resets, billing notifications)
Strengths: Works retroactively - can discover SaaS usage from before the tool was deployed. Covers apps authenticated via any method (SSO, username/password, OAuth, social sign-on). High coverage across the long tail of shadow SaaS.
Limitations: Cannot detect SaaS tied to personal email accounts. Privacy considerations around email scanning. Requires careful scoping to balance discovery with employee trust.

**Recommended approach:** Layer SSO + financial records as the foundation. Add browser extensions or CASB for shadow SaaS detection. Use API connectors for deep usage data on high-spend apps. Consider email-based discovery for retroactive inventory building.

---

## Core SAM Capabilities Within FinOps

The FinOps Foundation's Licensing & SaaS capability (added to the Framework in 2024) and the FinOps for SaaS scope define how SAM integrates with FinOps practice. The key capabilities, mapped to FinOps phases:

### Inform

**Inventory and Discovery**
Continuous (not one-off) identification of all SaaS applications in use. The goal is a single source of truth: every app, its owner, its cost, its usage level, its contract terms, and its security status.

**Cost Allocation and Chargeback**
Map 100% of SaaS spend to cost centres, products, or application owners. SaaS billing data may come through CSP Marketplace, direct vendor invoices, or expense reports - all need to be normalised and allocated. The FinOps Foundation recommends providing SaaS billing data in FOCUS format where possible.

**SaaS Taxonomy**
Segment applications by function (horizontal vs. vertical) and criticality (core vs. long-tail). Apply tiered governance: high-touch management for top-spend applications, lighter oversight for low-cost tools. This prevents governance overhead from exceeding the cost of the tools being governed.

### Optimise

**License Optimisation**
Rightsize license tiers, reharvest unused seats, and eliminate shelfware. This is the SaaS equivalent of IaaS rightsizing. Requires feature-level usage data, not just login frequency. With per-query agent billing emerging, optimisation now includes both human seat allocation and agent API consumption patterns.

**Concurrent licences are sized on peak use, not headcount.** On a concurrent (floating) licence a pool of keys is shared, and the licence server refuses new checkouts once every key is in use, so the number that matters at renewal is the highest count of simultaneous users, not the number of people who need access. Read the licence-server log over a period that includes month-end and release peaks, and size the pool to the observed peak plus a stated buffer. Check the idle timeout first: a key held by an idle session counts as in use until the server frees it (MathWorks' licence manager will not go below 4 hours), so a long timeout inflates the observed peak. Named-user licences cannot be pooled this way; their lever is reharvesting. Source: [MathWorks, concurrent licences](https://www.mathworks.com/help/install/license/concurrent-licenses.html), read 16 November 2026.

**Renewal Management**
Centralised tracking of all renewal dates, notice periods, and contract terms. Usage data from the Inform phase becomes negotiation leverage. The goal: no renewal happens without a data-backed review of whether the tool is still needed, at the right tier, at a competitive price. Include agent usage projections in renewal negotiations - vendors are increasingly open to hybrid pricing models that account for both human and agent interactions. Add a billing-data clause to the renewal checklist: a FOCUS-conformant usage and cost export (or a dated roadmap to one, ideally certified by the FinOps Foundation) is a contract term, not a feature request, and it is what lets SaaS spend join the same allocation table as cloud spend (see `finops-focus.md`, "The procurement lever").

**Build vs. Buy Decisions**
Data-driven comparison between purchasing SaaS versus building internal solutions. Factor in Total Cost of Ownership (TCO) including maintenance, integration, and opportunity cost - not just license price versus development cost.

### Operate

**Contract Lifecycle Management**
Track the full lifecycle from procurement through renewal or exit. Include: vendor management, termination clauses, price escalation terms, data portability, and true-up/down pricing. Unlike IaaS, most SaaS agreements cannot be changed quickly - some take years to exit. Planning must happen well in advance with procurement and ITAM personas.

**Unit Economics**
Link SaaS costs to business metrics: cost per transaction, cost per customer, cost per employee. This connects SaaS spend to business value, which is the core FinOps principle. Unit economics also help justify SaaS investments and identify when a tool's cost exceeds its contribution.

**Governance and Policy**
Approved app catalog, procurement policies, security review requirements, and shadow IT response procedures. The goal is to make the compliant path the easiest path - fast-track procurement for low-cost tools, automated provisioning for approved apps, clear escalation for exceptions.

---

## SaaS Management Platform (SMP) Landscape

SMPs are purpose-built tools that consolidate discovery, optimisation, and governance into a single platform. They address the transition period where SaaS sprawl is real but full automation (e.g., AI agents replacing SaaS backends) has not yet arrived.

### What an SMP provides

Core capabilities across all mature SMPs: continuous SaaS discovery (multi-method), license usage analytics, spend tracking and benchmarking, renewal management with calendar alerts, workflow automation (onboarding, offboarding, reharvesting), shadow IT detection, and reporting for IT, finance, and procurement stakeholders.

### 2025 Gartner Magic Quadrant

The Gartner Magic Quadrant for SaaS Management Platforms (published July 2025, analysts: Tom Cipolla, Dan Wilson, Lina Al Dana) evaluated 17 vendors. Notable vendors include:

**Zylo** - Enterprise-focused. Manages over $40B in SaaS spend across its customer base. Strong in continuous discovery, license optimisation, and renewal management. Positions itself as a platform for IT, procurement, finance, and SAM teams working together. Recognised as a Leader in both the 2024 and 2025 Gartner MQ editions. Customers include AbbVie, Adobe, Atlassian, Salesforce.

**Flexera** - The only vendor recognised in both the 2025 Gartner MQ for SaaS Management Platforms and the 2024 Gartner MQ for Cloud Financial Management Tools. SaaS management is embedded within the broader Flexera One platform, which also covers ITAM and FinOps. Strong multi-source discovery (browser extension, CASB, agent, financial data). Positioned as a Leader in 2025.

**BetterCloud** - Pioneer in SaaS management. Moved from Visionary to Leader between 2024 and 2025. Strong in SaaS lifecycle management (provisioning, deprovisioning, automation). Has $35B+ in SaaS vendor contracts on the platform, enabling pricing benchmarks for nearly 70 market-leading apps. Focus on operational efficiency and security.

**Torii** - Founded 2017. Discovery-first approach. Launched agentic SaaS management capabilities in 2025, including AI-powered insights and support for Model Context Protocol (MCP). Evaluated in the 2025 Gartner MQ. Particularly relevant for organisations exploring how SaaS management intersects with AI agent workflows.

**SAP LeanIX SaaS Management** - Successor to Cleanshelf (acquired by LeanIX in 2021, subsequently integrated into SAP ecosystem). Natural fit for organisations already operating within SAP infrastructure. Provides SaaS governance with enterprise architecture context.

**Productiv** - SaaS Intelligence platform, known for deep feature-level usage analytics. Useful for renewal negotiations and demonstrating actual ROI. Note: Productiv was not among the 17 vendors evaluated in the 2025 Gartner Magic Quadrant.

**Other evaluated vendors (2025 MQ):** 1Password, Auvik, Axonius, Calero, CloudEagle.ai, Corma, Josys, Lumos, MegazoneCloud, ServiceNow, USU, Viio, Zluri.

### SMP selection criteria

When evaluating SMPs, assess against these dimensions:

- Discovery depth: How many discovery methods are supported? Can it detect shadow SaaS?
- Usage analytics granularity: Login-level only, or feature-level usage data?
- Financial integration: Does it connect to your expense management and AP systems?
- Contract management: Can it track renewal dates, notice periods, and terms?
- Security and compliance: Does it assess app security posture and flag risks?
- ITAM/SAM integration: Does it complement or replace existing ITAM tooling?
- Ecosystem fit: Does it integrate with your identity provider, CASB, and ITSM tools?
- Pricing benchmarks: Does the vendor have enough contract data to benchmark your pricing?
- Scale: Is it designed for enterprise (10,000+ employees) or mid-market?

---

## SAM Governance Model

### RACI between teams

SaaS management is inherently cross-functional. The FinOps Foundation notes that the scope of the FinOps team's involvement depends on organisational setup and the maturity of existing ITAM/SAM teams. On one end, FinOps teams manage SaaS end-to-end. On the other, they collaborate with established ITAM/SAM, Procurement, and Finance teams.

A typical RACI for SaaS management:

| Activity | FinOps | IT/SAM | Procurement | Finance | Security |
|---|---|---|---|---|---|
| Discovery and inventory | R | A | C | I | C |
| Cost allocation | R | C | I | A | I |
| License optimisation | R | A | C | I | I |
| Renewal negotiation | C | C | A | R | I |
| Security review | I | C | I | I | A |
| Shadow IT response | C | A | I | I | R |
| Contract management | C | I | A | C | C |
| Budget and forecasting | R | C | C | A | I |

R = Responsible, A = Accountable, C = Consulted, I = Informed. This is illustrative, not prescriptive. Organizations will differ.

### Crawl / Walk / Run maturity for SAM

| Indicator | Crawl | Walk | Run |
|---|---|---|---|
| SaaS inventory | Spreadsheet, updated quarterly | SMP with multi-source discovery | Continuous, automated, real-time |
| Spend visibility | Partial, found during audits | 80%+ of spend tracked | 95%+ allocated to cost centres |
| Shadow IT detection | Reactive (discovered by accident) | Periodic scans via SSO + finance | Continuous multi-signal detection |
| License optimisation | Manual, annual | Quarterly reviews, some automation | Automated reharvesting, tier rightsizing |
| Renewal management | Ad hoc, often missed | Centralised calendar, 60-day alerts | Data-backed review for every renewal |
| Governance | No formal policy | Approved app catalog exists | Fast-track procurement, automated provisioning |
| ITAM/FinOps alignment | Separate teams, no coordination | Regular collaboration meetings | Integrated practice, shared KPIs |

Always assess maturity before recommending solutions. A Crawl organisation needs a basic inventory before it can meaningfully optimise licenses. Recommending an enterprise SMP to a team that has never audited its SaaS estate is premature.

---

## Credit-priced AI products

A credit is the vendor's unit; a token is the model maker's. Pricing in credits lets the
vendor set its price apart from its model cost, so it can change models and hold its
margin while model prices move. The framing comes from an analysis written for AI
vendors on how to book this revenue (Makarov and Borecky, a16z,
[Whose Revenue Is It?](https://www.a16z.news/p/whose-revenue-is-it-tokens-credits),
9 December 2026). The buyer-side steps below are this file's, and the vendor mechanics
they cite come from vendor documentation, in the files linked.

1. **Decide what you are buying.** If the vendor chooses the model and can replace it,
   you buy a product: compare its price per outcome (a resolved ticket, a processed
   document) with the alternative, including the cost to build and run it yourself. If
   you choose from a menu of named models, you buy model access through an
   intermediary: compare with the model maker's own API rate, read live from the AI
   Pricing Hub (<https://optimtoken.optimnow.io>), and ask what the difference buys (an
   SLA, a data-processing location, a supplier already approved; see
   `finops-open-weight-vendors.md`, "The three buying channels"). Your own API key
   (BYOK) is a fair benchmark only in this second case, and it adds the gateway, key
   management and support you then run yourself.
2. **Convert the credit as far as the documentation allows.** The price of a credit and
   the credits each action consumes give a cost per action. A cost per token is possible
   only where the vendor names the model and publishes what it charges for it: GitHub AI
   credits bill each model at its own model cost, and Cursor bills third-party models at
   API list price, plus a per-token surcharge on Teams and Enterprise
   (`finops-github-copilot.md` and `finops-ai-dev-tools.md`; Cursor now trades as Grok
   Build, and its pages redirect to
   [docs.grok.com](https://docs.grok.com/build/agents-window/models-and-pricing), read
   10 December 2026). Where neither is published, measure credits per outcome from a
   month of usage exports, and make those exports a contract term.
3. **Watch the conversion, not the credit price.** A vendor can change how many credits a
   model or an action consumes without changing the price of a credit, and a forced model
   swap does the same: Copilot bills each replacement model at its own cost. Ask for the
   conversion table in the contract or a linked rate card, a notice period before it
   changes, a price lock for the term, and usage exports by user, model and action. A
   flat-fee or "unlimited" plan carries the same risk in other forms: fair-use limits,
   the models the fee includes, and plan changes at renewal. Get the included models and
   the fair-use thresholds in writing (`finops-ai-dev-tools.md`, "The governance gap",
   records four such plan changes).
4. **Budget and track each part on its own line.** The seat, the credit balance and the
   overage behave differently (ChatGPT Enterprise above; Microsoft Copilot Credits below,
   which land in the Azure reconciliation files, not on the seat invoice). A prepaid
   credit balance is a commitment with an expiry date: the vendor rules are below, and
   the forfeit projection and the fixes are in
   `playbooks/cross-cloud-expiring-prepaid-ai-credits.md`.

### Prepaid credit balances by vendor

What lapses, and where each vendor shows the balance, the expiry and the burn (read
10 December 2026 unless dated otherwise). Most expose no API for the balance or the expiry date: the purchase
receipt is the record.

| Product | What lapses | Balance and expiry | Burn |
|---|---|---|---|
| Claude paid plans: usage credits ([plans](https://support.claude.com/en/articles/12429409-manage-usage-credits-for-paid-claude-plans), [Team and Enterprise](https://support.claude.com/en/articles/12005970-manage-usage-credits-for-team-and-seat-based-enterprise-plans), [consumer terms](https://www.anthropic.com/legal/consumer-credit-terms)) | Pro, Max and Ultra purchases from 7 December 2026 expire 12 months after purchase (earlier purchases do not; Japan six months, Canada and Taiwan no expiry), earliest expiry used first. Team purchases expire 12 months after purchase; the pages do not state an expiry for self-serve Enterprise credits. Non-refundable; usable only with an active paid plan | Settings > Usage on individual plans, which also emails before expiry; Organization settings > Usage on Team and self-serve Enterprise. No API: the Admin API is not available on Team | Same pages. Seat-based Enterprise bills credits in arrears, so there is no balance to lose |
| Claude Console: API credits ([billing](https://support.claude.com/en/articles/8977456-how-do-i-pay-for-my-claude-api-usage), [included credits](https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers)) | Purchased credits expire one year after purchase and cannot be extended. Monthly API credits included with Max, Ultra and Team expire at the end of each cycle, and are spent before purchased credits | Billing page (Admin or Billing role) lists each credit with amount and expiry; expired grants appear in Invoice history. No API returns the balance | Admin API cost report; its amounts are before credits |
| OpenRouter ([terms](https://openrouter.ai/terms), [credits API](https://openrouter.ai/docs/api/api-reference/credits/get-remaining-credits)) | OpenRouter reserves the right to expire credits 365 days after purchase; refunds only within 24 hours | `GET /api/v1/credits` (organisation-scoped management key): purchased minus used. No expiry date in any API: date each purchase from its receipt | `GET /api/v1/activity`: last 30 completed UTC days |
| Cursor, now Grok Build ([usage limits](https://docs.grok.com/build/agents-window/help/models-and-usage/usage-limits), [prepaid balance](https://docs.grok.com/x-subscription/prepaid-balance), [pricing policy](https://cursor.com/terms/pricing)) | Top-ups expire 365 days after purchase. The weekly included pool does not roll over, and Teams seats do not share pools. Enterprise precommitted usage does not roll over, and the unused part is invoiced at the end of the term | Billing & invoices > Additional usage credits (billing admins); expiry dates are shown for credit grants, not for top-ups. No API returns the prepaid balance; Enterprise `POST /organizations/pooled-usage` returns the pool's remaining amount and contract end date | Admin API `GET /v2/teams/billing-items`, items with `usageType` `credits` (from 1 September 2026) |
| GitHub Copilot AI credits ([billing](https://docs.github.com/en/copilot/concepts/billing-and-usage/organizations-and-enterprises/billing), [usage API](https://docs.github.com/en/enterprise-cloud@latest/rest/billing/usage)) | Business includes 1,900 and Enterprise 3,900 AI credits per user per month, pooled across the organisation or enterprise and forfeited at month end; removing seats mid-cycle does not shrink the pool until the next cycle. No self-serve prepaid balance (invoiced enterprises can arrange prepaid credits through Sales) | No figure or field gives the pool's size or remainder: compute it as seats x credits per user | AI credit usage report: the `discount*` fields are the part drawn from the included pool |
| Gemini API prepay in AI Studio ([billing](https://aistudio.google.com/docs/billing), [paid credit terms](https://cloud.google.com/terms/supplemental-paid-credit)) | Credits expire 12 months after purchase (or when the agreement ends), are neither refundable nor extendable, and are forfeited if the billing account closes. New accounts start on Prepay | AI Studio Billing, "Available credits"; the Cloud console "How you pay" page shows the Prepay balance too. No API returns it | Usage cost reaches the Cloud Billing export to BigQuery |
| Gemini Enterprise prepaid credits, self-serve billing accounts ([manage prepaid credits](https://docs.cloud.google.com/gemini/enterprise/docs/manage-prepaid-credits), read 26 December 2026) | Credits expire one year after purchase, are non-refundable except where Google's credit terms allow it, and are lost if the billing account closes. In the Gemini Enterprise app and Google Antigravity they pay for the Pay-as-you-go edition and, where that setting is on, usage above quota on seat editions; not for seat fees, direct Agent Platform usage, compute, memory or storage. Separate from the AI Studio balance above: neither pays for the other. Not for free-trial accounts or reseller-managed subaccounts | Gemini Enterprise > Plans & billing > Credit balance tab, one balance for every project on the billing account; date each purchase from its receipt | Transaction history on the same tab. Paid usage stops at zero unless auto-reload buys more (set its optional monthly limit); late deductions can push the balance below zero, which is then charged |
| Google Cloud promotional credits on Vertex AI ([credits page](https://docs.cloud.google.com/billing/docs/how-to/resolve-issues#view-promo-credits), [export schema](https://docs.cloud.google.com/billing/docs/how-to/export-data-bigquery-tables/standard-usage), [pricing](https://cloud.google.com/model-garden/pricing)) | Each credit has its own end date: programme credits 12 months by default; the 50% Provisioned Throughput credit expires 30 days after issue | Billing > Credits lists remaining and original value, start and end date per credit. The export carries no balance or end date | Query below: `credits` of type `PROMOTION` |
| Microsoft Copilot Credits ([capacity packs](https://learn.microsoft.com/en-us/microsoft-copilot-studio/faq-billing-licensing), [Pre-Purchase Plan](https://learn.microsoft.com/en-us/azure/cost-management-billing/reservations/copilot-credit-p3), [Flex Plan](https://learn.microsoft.com/en-us/azure/cost-management-billing/benefits/flex-plan/flex-plan-overview), [capacity report](https://learn.microsoft.com/en-us/power-platform/admin/manage-copilot-studio-copilot-credits-capacity), [balance API](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/api/admin-settings/cost-management/overview)) | Capacity packs: 25,000 credits per pack per month, pooled across the tenant; unused capacity does not carry over, and the month resets on the first. Copilot Credit Pre-Purchase Plan (P3) and Agent Pre-Purchase Plan: one-year term from purchase, unused balance forfeited, purchases final; from 1 January 2027, new P3 purchases only through eligible Enterprise Agreements, and no renewals. Flex Plan: unused balance forfeited at term end. Draw order: packs, then P3, then pay-as-you-go | Power Platform admin center > Licensing > Copilot Studio: prepaid capacity available, assigned and consumed. Microsoft 365 admin center > Copilot > Cost Management folds P3 into the pay-as-you-go card and does not show Agent P3. Graph beta `getTenantCreditBalance` returns `remainingQuantity` but no end date, and beta is not supported in production: date each P3 from its purchase. Flex Plan balance and term in the Azure portal | Power Platform licensing reports (preview, delegated sign-in only): capacity-pack credits consumed per environment |
| Salesforce Agentforce Flex Credits ([pricing](https://www.salesforce.com/agentforce/pricing/), [rate card](https://www.salesforce.com/en-us/wp-content/uploads/sites/4/assets/pdf/Flex-Credits-Rate-Card-12.2.26.pdf), [Digital Wallet](https://help.salesforce.com/s/articleView?id=sf.wallet_monitor_usage.htm&language=en_US&type=5)) | Credits must be used before the Order End Date, with no rollover; this covers Pre-Purchase and the credits included with some Salesforce products (Usage Details table on the Order Form). Pre-Commit bills in arrears with a true-up at term end for usage below the commitment | Digital Wallet (App Launcher, "View Consumption" permission): each consumption card shows Credits Remaining, Total Credits and the End Date of the contract behind it ("Multiple" when several contracts feed one card). The monthly statement is the record | Credits Consumed on the same cards; data lake objects `TenantDailyEntitlementConsumption` and `TenantEntitlementTransaction` (field names not checked) |

---

## Connection to AI Transition

SaaS management governance is a prerequisite for any serious AI integration strategy. The argument: if an organisation cannot answer "what SaaS tools are we running, what do they cost, and what business logic do they contain?" then it has no foundation for deciding what to replace, integrate, or retire when AI agents mature.

**Why this matters now:**

SaaS applications are, at their core, CRUD databases with embedded business logic. As AI agents become capable of operating across multiple systems and data sources, some of that business logic may migrate out of SaaS tools and into agent workflows. This does not mean SaaS is dead. It means a SaaS estate with no inventory or contract metadata leaves the organisation unable to decide what to replace, integrate or retire as agent workflows mature.

**Practical implications for the transition period:**

- Organizations need full visibility into their current SaaS estate before making informed decisions about what to replace, integrate, or retire
- SaaS inventory data becomes an input to AI strategy: which tools contain business logic that could be displaced by agents? Which are data stores that agents will need to access?
- Torii's 2025 launch of MCP-compatible agentic capabilities is one datapoint that SMPs may become platforms for AI agent orchestration; one vendor is not a market direction
- Until AI agents displace SaaS at scale (which may take years), organisations need the ability to know their current stack, control it deliberately, and evolve it with confidence

**A seat purchase can now open a consumption bill: Microsoft 365 Copilot Business.**
Copilot Cowork, Work IQ APIs and GitHub Copilot Harness are billed in Copilot Credits,
by usage, on top of the seat. For new Copilot Business purchases through CSP
(standalone or bundled; Enterprise, education, nonprofit and government offers are out
of scope), Microsoft makes this usage-based billing on by default from its FY27 Q3,
January to March 2027, in all markets, France included (moved from 1 December 2026 on
3 November 2026). At purchase, Partner Center creates the Azure plan, subscription and
resource group and a default spending policy (a tenant limit of 1,200,000 credits and at
least 4,000 credits per user per month), and a new purchase also turns it on for the
Copilot Business licences already in the tenant. No default policy is created, and
usage-based billing is not turned on at purchase, when the customer already has a
spending policy, is served by more than one CSP partner, buys online from Microsoft or
has enterprise SKUs. Microsoft marks the page as describing features not yet released,
so re-read it before acting. Four rules for whoever owns the SaaS budget:

- **The partner can switch it off.** Partners can change the tenant and per-user limits,
  set the policy to Enabled or Disabled, or delete it. In the Microsoft 365 admin
  center, an identity-based policy takes a user limit of at least 2,000 credits per
  month, so zero is not an option there.
- **The least restrictive policy wins.** When several policies cover a user, the
  highest limit applies, and an unlimited one always does.
- **The charge lands in the Azure reconciliation files,** as consumption separate from
  the seat line, so a SaaS licence review that reads only seat invoices misses it.
- **Adding seats is ambiguous.** The page says licences added to an existing
  subscription do not turn usage-based billing on by themselves, and also that a seat
  addition can turn it on for the whole tenant.

Ask the CSP partner who sets and reviews the limits, and which rule applies, before the
next purchase or seat addition. Sources: [usage-based billing for Copilot Business](https://learn.microsoft.com/en-us/partner-center/pricing/usage-based-billing-copilot)
(updated 4 December 2026), [spending policies in the admin center](https://learn.microsoft.com/en-us/copilot/implement/usage-based-billing-manage-copilot-credits)
and the [Partner Center November 2026 announcements](https://learn.microsoft.com/en-us/partner-center/announcements/2026-november),
read 10 December 2026.

**Dynamics 365 agents: a credits-per-document figure measured in 2026 expires in early 2027.**
Prebuilt agents use a fixed number of Copilot Credits per action today. From January 2027
(Business Central and ERP) and February 2027 (CRM and the Approvals Agent) usage varies
with task complexity. Microsoft's estimates spread by up to about 4x between the lightest and the heaviest case
on the Business Central Payables Agent (invoices), and up to about 8x on its Sales Order Agent.
Usage-based billing also takes effect in early 2027 for the Business Central, Finance &
Operations and Commerce MCP tools, at a fixed fraction of a credit per call; some Finance &
Operations calls [already bill](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/dev-itpro/copilot/copilot-mcp).
To budget, sort a month of real documents into Microsoft's light, medium and
heavy scenarios (invoice lines, purchase order matching, number of exchanges) and price
each band; size capacity packs after the first month under the new billing, because unused
pack capacity [does not carry over](https://learn.microsoft.com/en-us/microsoft-copilot-studio/faq-billing-licensing). Source:
[Dynamics 365 agents billing update](https://www.microsoft.com/en-us/licensing/news/d365agents-copilot-credits),
read 26 December 2026.

**Power Apps Premium: the term start date sets the price.** Microsoft's list price rises
for new purchases, renewals and co-terminations whose term begins on or after 1 January
2027; existing subscriptions keep their price to the end of their term, and other Power
Platform products do not change. Budget 2027 renewals at the new price, and ask
the reseller before assuming that seats added mid-term keep the old one
([price update](https://www.microsoft.com/en-us/licensing/news/power-apps-premium-price-update),
read 26 December 2026).

**Digital sovereignty (European context):**

For European organisations, SaaS governance intersects with sovereignty concerns. Who controls the infrastructure? Where does the data live? What happens when vendor pricing, policies, or geopolitics change? These are governance questions, not technical questions, and they require the same structured approach as cost optimisation.

**Environmental dimension:**

Always-on SaaS services, duplicated infrastructure across overlapping tools, and unnecessary compute cycles all carry an environmental cost. SaaS rationalisation - reducing the number of tools, consolidating redundant services, eliminating shelfware - has direct sustainability benefits. Digital efficiency and sustainability are increasingly the same conversation.

---

## Key metrics

Targets are indicative Run-stage values; a Crawl practice should baseline first.

| Metric | Description | Target |
|---|---|---|
| % of SaaS spend under management | Spend tracked and allocated vs. total SaaS spend | >90% |
| Number of discovered apps | Total apps in inventory, including shadow SaaS | Baseline, then trend |
| License utilization rate | Active users / allocated licenses | >85% |
| Shelfware rate | Unused licenses / total licenses | <15% |
| Renewal review coverage | Renewals reviewed before auto-renewal / total renewals | 100% for top-spend apps |
| Shadow SaaS ratio | Unmanaged apps / total apps | Decreasing quarter over quarter |
| Cost per employee (SaaS) | Total SaaS spend / headcount | Benchmark against industry |
| Redundant app count | Apps with overlapping functionality | Decreasing |
| Time to deprovision | Days between employee departure and SaaS access revocation | <1 day |
| Agent query cost ratio | Per-query agent costs / total SaaS spend | Monitor trend |
| Cost per agent outcome | Total agent query costs / business outcomes delivered | Establish baseline |

---

> Sources: FinOps Foundation (Licensing & SaaS capability; FinOps for SaaS scope; State of FinOps 2026),
> Gartner MQ for SaaS Management Platforms (July 2025), Halit Oener "The SaaSocalypse"
> (March 2026), Flexera 2025 State of Cloud Report, vendor documentation.

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
