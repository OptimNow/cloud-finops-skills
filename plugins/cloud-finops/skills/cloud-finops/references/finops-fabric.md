---
name: finops-fabric
fcp_domain: "Optimize Usage & Cost"
fcp_capability: "Rate Optimization"
fcp_capabilities_secondary: ["Usage Optimization"]
fcp_phases: ["Optimize"]
fcp_personas_primary: ["FinOps Practitioner", "Engineering"]
fcp_personas_collaborating: ["Product", "Finance"]
fcp_maturity_entry: "Walk"
business_coverage: ["data-platforms:data:deep", "azure:data:deep", "data-platforms:bill:deep", "data-platforms:commitments:deep", "data-platforms:waste:deep", "data-platforms:budget:partial", "data-platforms:saas:partial"]
questions:
  - q: "Our Fabric capacity is throttling at month end. Do we need a bigger F-SKU?"
    section: "CU smoothing - the most counterintuitive Fabric mechanic"
  - q: "Should we pause our Fabric capacity at night and at weekends?"
    section: "Pause / Resume"
  - q: "Pro, Premium per user or Fabric capacity: which Power BI licence is cheapest for us?"
    section: "Pricing comparison - Pro vs PPU vs Fabric F-SKU"
  - q: "Is a Fabric reservation worth it, and for which F-SKU?"
    section: "Fabric reservation - CU-based, 1 or 3 years"
  - q: "How do we split one shared Fabric capacity between several business units?"
    section: "Allocation models for shared capacity"
  - "Faut-il mettre notre capacité Fabric en pause la nuit, et quelle taille de F-SKU choisir ?"
---

# FinOps on Microsoft Fabric

> Microsoft Fabric capacity FinOps: F-SKU model, Capacity Units (CU) and the 24-hour
> smoothing window, pause / resume, Reserved Capacity, the Power BI Pro to Fabric
> migration governance trap, allocation models for shared capacity, and monitoring
> via the Fabric Capacity Metrics app.

---

## What Fabric is, in FinOps terms

Microsoft Fabric is the unified analytics platform Microsoft positions as the
successor to Power BI Premium and as a peer to Databricks / Snowflake for
non-engineer-led analytics. It bundles Power BI, Data Factory, Synapse-style data
engineering, real-time analytics, and Copilot under one **capacity-based** licence,
billed in **Capacity Units (CU)** delivered through **F-SKUs**.

The FinOps consequence: spend moves from per-user Power BI Pro / PPU licences to
shared compute capacity. The economic unit changes - and so does the governance
problem.

For the shared-data-platform allocation framing (cost object reported by the
platform vs business object Finance wants to allocate against), see the "data-
platform FinOps problem" callout in `finops-databricks.md`. The mechanics differ
between Databricks and Fabric; the allocation problem is the same.

---

## The capacity model - F-SKUs, Capacity Units, and the 24-hour smoothing window

### F-SKU range and the CU mapping

Fabric capacity is sold as F-SKUs in 11 sizes:

```
F2 / F4 / F8 / F16 / F32 / F64 / F128 / F256 / F512 / F1024 / F2048
```

The number after `F` is the **Capacity Unit (CU)** count. F2 = 2 CU, F64 = 64 CU,
F2048 = 2048 CU. CUs are the unit of compute throughput Fabric measures and bills
against.

**Verify current pricing against the Microsoft Fabric pricing page** -
https://azure.microsoft.com/en-us/pricing/details/microsoft-fabric/ - before
quoting dollar amounts. Fabric pricing has shipped multiple changes since GA;
hard-coded numbers age out fast.

### CU smoothing - the most counterintuitive Fabric mechanic

Fabric **smooths CU usage over a 24-hour rolling window** before applying
throttling decisions. Short spikes are absorbed by the smoothing; sustained
over-consumption triggers throttling. This is a counterintuitive behaviour in
Fabric capacity sizing: customers regularly mis-size
F-SKUs because they reason about peak instead of smoothed load.

**Practical implication:** a 5-minute spike at 200% of capacity does not throttle
anything if the rest of the 24-hour window runs below capacity. Capacity sizing
should target the **smoothed** P95-P99 load, not raw peak load. This is closer
to AWS's Lambda burst-capacity behaviour than to per-second autoscaling.

**Throttling behaviour when smoothed CU usage exceeds capacity:**
- **Interactive operations** (Power BI queries, Direct Lake reads, ad-hoc Spark
  notebooks) are delayed - users see slower response, not failures.
- **Background operations** (scheduled refreshes, pipelines, data warehouse
  loads) are queued and may eventually be rejected if the queue depth exceeds
  service limits.

Source: https://learn.microsoft.com/en-us/fabric/enterprise/throttling

### Autoscale - limited, not general-purpose

Fabric does not have a general-purpose autoscale across all workload types.
**On-demand billing for Apache Spark** (named Autoscale Billing for Spark until
30 November 2026; it works and is priced as before) exists for Spark-specific
overage - Spark jobs that would otherwise throttle can be billed as autoscale CU
consumption above the F-SKU's base capacity. This is opt-in per workspace and bills
separately on the Azure invoice. Outside Spark, the capacity ceiling is the F-SKU and
over-runs throttle - unless **capacity overage** (next section) is on, which it is by
default on new capacities, or the workload's billing category is on on-demand billing
(preview, see "On-demand billing and F0 (preview)" below).

Source: https://learn.microsoft.com/en-us/fabric/data-engineering/autoscale-billing-for-spark-overview

### Capacity overage - default-on, billed at 3x pay-as-you-go

**Capacity overage** pays for usage that would otherwise throttle, at **three times
the pay-as-you-go CU rate**, on a separate meter (`Capacity Overage Capacity Usage
CU` in Cost Management). It is **enabled by default when a Fabric capacity is
created** (configurable at creation or later in the Admin portal) and available on
F SKUs only. This changes the cost model: an F-SKU is no longer a ceiling, and a
capacity can bill above its SKU without anyone having opted in.

Mechanics that matter for sizing and for reading the bill:

- **Trigger point is the throttling point.** Overage activates when smoothed usage
  exceeds 100% of capacity (the interactive-delay threshold), so it sits after the
  24-hour smoothing described above. It pays off the carry-forward debt at that
  moment and keeps the capacity in a non-throttled state. It does not add compute:
  jobs run at SKU speed, they are just not delayed or rejected.
- **The threshold is a spending threshold, not a cap.** The admin sets a rolling
  24-hour CU-hour threshold, evaluated every five minutes. In-flight operations
  continue past it and overage accrued before the capacity entered overage is also
  billed, so actual charges can exceed the threshold. Once reached, overage stops
  and throttling resumes until older overage ages out of the window.
- **The threshold consumes Fabric quota** at 1/24th of its value (a 48 CU-hour
  threshold needs 2 CUs of quota); if quota is short, overage cannot be enabled
  until the threshold is lowered or quota raised.
- **Break-even against scaling up is one third of daily CU-hours.** Microsoft's own
  guidance: keep the threshold below one third of the SKU's daily CU-hours (F64 is
  1,536 CU-hours per day, so about 512), because at 3x that is the point where
  overage costs roughly the same as the next SKU. Frequent overage is a sizing
  signal, not a billing feature to tune.
- **Two traps.** Enabling overage during a throttling event bills the entire
  accumulated carry-forward immediately. Scaling a capacity *down* with overage on
  can convert the former headroom into billed overage at 3x; disable or re-threshold
  before scaling down.
- **Visibility.** Capacity Metrics app logs processed overage and CU-hours billed;
  Cost Management isolates it on the meter above; Real-Time Hub capacity events
  can alert on activation. No standing charge when it never triggers.

Operating rule: treat the overage meter as an anomaly feed. A non-zero line on a
capacity that is not expected to spike means the SKU is under-sized or a workload
has changed, and the 3x rate makes it the most expensive way to buy CU-hours.

Source: https://learn.microsoft.com/en-us/fabric/enterprise/capacity-overage-overview
(Microsoft Learn, page updated 29 September 2026).

### On-demand billing and F0 (preview)

Since 30 November 2026 (preview) a capacity admin can move a whole **billing category**
(Data Warehouse or Data Factory, for example) to on-demand billing. Its operations then
stop drawing CUs from the shared capacity and bill separately on Azure on-demand
meters, measured in CU-hours **without smoothing**, at a multiplier of the regional
pay-as-you-go CU price that varies by category from 1x to 3x. Two ways in:

- **F0**, a capacity with zero provisioned CUs and no capacity charge: every supported
  category bills on demand, and on-demand billing cannot be turned off short of
  upgrading to a paid SKU. It pauses like any capacity and can move to or from a paid
  SKU at any time.
- **Hybrid**: on an F2 or larger capacity, chosen categories go on demand while the rest
  stay on the provisioned CUs, so one bursty workload stops pushing the whole capacity
  up a size.

Mechanics that matter:

- **No smoothing.** A burst bills as it happens, so compare a category's on-demand
  CU-hours at its multiplier with the share of the F-SKU it would otherwise take.
- **The spend limit is a threshold, not a cap.** It is set per category in CU-hours over
  a rolling 24-hour window and checked every five minutes. At the limit new operations
  are rejected, while in-flight ones run to completion and are billed, so consumption can
  pass it. An unset limit defaults to the category's full quota.
- **Price the meter, not the multiplier.** The Azure Retail Prices API returns the
  on-demand meter rate with the multiplier already in it; do not apply it twice.
- **OneLake.** With on-demand billing for OneLake compute, all OneLake CU usage bills
  apart from the capacity at the pay-as-you-go CU rate, so pausing or throttling the
  capacity no longer cuts access to OneLake. An estate that uses OneLake only as the
  data layer for Databricks or Snowflake can run it on F0, with no capacity at all.
- Microsoft's own guidance: F0 while requirements are unknown, then a paid SKU, which a
  reservation can discount, once steady-state consumption is known.

Sources: Fabric Updates blog, [on-demand billing and F0](https://community.fabric.microsoft.com/t5/Fabric-Updates-Blog/Fabric-on-demand-billing-and-Zero-provisioned-F0-Capacity/ba-p/5377585)
and [on-demand billing for OneLake](https://community.fabric.microsoft.com/t5/Fabric-Updates-Blog/On-Demand-Billing-for-OneLake-Pay-Only-for-What-You-Use/ba-p/5428932)
(30 November 2026, read through the blog's RSS feed), and
[on-demand billing overview](https://learn.microsoft.com/en-us/fabric/enterprise/on-demand-billing)
(Microsoft Learn), all read 5 December 2026.

---

## Pause / Resume

Fabric capacities support **manual pause and resume**. While paused, **compute
charges stop**; storage and metadata continue to accrue. Resume takes a few
minutes. This is functionally equivalent to Azure SQL Serverless auto-pause but
**not automatic** - you have to schedule it.

**Pausing puts the carry-over on the bill.** The overages and smoothed operations that
the capacity has not yet absorbed are summed and added to the Azure bill when it is
paused, and they show as a spike in the Capacity Metrics app. In return the pause ends
throttling at once, and the capacity resumes with no future use to pay off. So a nightly
pause saves less than the hours suggest on a capacity that runs over by day: read its
carry-forward before scheduling. The pages give neither the rate nor the treatment of
that charge under a reservation
([pause and resume](https://learn.microsoft.com/en-us/fabric/enterprise/pause-resume),
[monitor a paused capacity](https://learn.microsoft.com/en-us/fabric/enterprise/monitor-paused-capacity),
read 24 December 2026).

**Mirroring storage stops being free while paused.** Database and open mirroring
come with free OneLake storage for the replicas, 1 TB per purchased CU (64 TB on an
F64), and the replication compute does not consume CUs. That allowance applies only
while the capacity runs: paused, the mirrored data bills as ordinary OneLake storage
and nothing replicates, so pausing a capacity that holds large mirrors trades compute
savings against a new storage line. Queries over mirrored data (SQL, Power BI, Spark)
consume CUs at normal rates
([Mirroring - cost](https://learn.microsoft.com/en-us/fabric/mirroring/overview),
read 9 November 2026).

**Use cases:**
- Non-production / dev / departmental capacities only needed during business
  hours.
- Capacity used for monthly or quarterly reporting workloads with long idle
  windows between cycles.

**Saving math:** an F-SKU running 168 hours/week (24x7) vs 50 hours/week
(business hours) is a ~70% saving on capacity compute, with no functional change
beyond accepting the resume delay at the start of each working day.

**Implementation:**
- Fabric REST API: `POST /capacities/{capacityId}/suspend` and `/resume`. Source:
  https://learn.microsoft.com/en-us/rest/api/microsoftfabric/fabric-capacities
- Azure Logic Apps or Function on a schedule, calling the REST endpoints with a
  service principal that has Fabric admin rights.
- Avoid: manual portal-driven pause / resume - it does not survive operator
  attrition.

**Common trap.** Pausing can make the content assigned to the capacity unavailable,
Power BI reports included, and Microsoft asks you to check first that the capacity is
not in use. Its pages do not say that an active semantic model blocks the pause, so do
not rely on one as a safeguard. Before scheduling pause cycles, list what is used outside
business hours, then move those workspaces to another capacity or keep them out of the
pause window.

---

## Scale up and down

An F-SKU bought through Azure on pay-as-you-go carries no commitment: Azure
bills it per second with a one-minute minimum, and a capacity admin with write
rights on the capacity resource can change its size in the portal at any time.
From the change onward the capacity bills at the pay-as-you-go rate of the new
size. Scaling below a reserved size does not reduce the bill; the reservation
sets the floor, so resizing is a tool for the pay-as-you-go portion of the
estate.

That mechanic is what makes a seasonal design sound rather than a compromise:
a base size that carries the normal load, scaled up for the known peak weeks
and back down afterwards. Automate it the same way as the pause schedule. The
Azure Resource Manager `Update` call (`PATCH` on
`.../providers/Microsoft.Fabric/capacities/{name}` with the new `sku.name`)
resizes the capacity, so a Logic App, a Function or a runbook on a calendar can
do it; log each resize next to the capacity-metrics history so the utilisation
review lines up against size. Source:
https://learn.microsoft.com/en-us/rest/api/microsoftfabric/fabric-capacities/update

Three constraints from the documentation:

- **The F256 / F512 boundary.** Scaling across it in either direction puts the
  capacity through a transition that can cancel in-flight operations and
  running jobs. Schedule those changes in a maintenance window and rerun
  anything cancelled.
- **The F64 licence boundary.** Scaling up from below F64 applies almost at
  once, but the Power BI licence change can take up to a day, and Free users
  may be asked for a Pro licence in the meantime (see "Pricing comparison"
  below for why F64 matters).
- **Frequency.** Applying a new size takes time and can delay operations in
  progress, and Microsoft advises against frequent resizing. A weekly or
  seasonal cadence is the intended use; intra-day variation is what the
  smoothing window, autoscale and overage mechanics above are for.

Sources: <https://learn.microsoft.com/en-us/fabric/enterprise/scale-capacity>
and <https://learn.microsoft.com/en-us/fabric/enterprise/licenses> (both read
14 October 2026).

---

## Fabric reservation - CU-based, 1 or 3 years

Fabric reserved capacity is bought in **capacity units (CU)**, in 1-CU increments,
per region, for 1 or 3 years, paid upfront or monthly. It is not tied to an F-SKU:
every hour, the reserved CUs apply to the total CUs of all running capacities in the
region within scope. 64 reserved CUs cover one F64 or two F32; an F128 against 64
reserved CUs bills the other 64 CUs at pay-as-you-go. (An earlier version of this
section said 1-year only and per F-SKU; both statements were outdated by October
2026.)

- **What it covers:** the Fabric capacity meters only. OneLake storage, networking,
  capacity overage (billed at 3x pay-as-you-go) and On-demand billing for Apache Spark
  (formerly Autoscale Billing for Spark) are excluded.
- **Pricing shape (West Europe, Retail Prices API, 15 October 2026, illustrative):**
  pay-as-you-go $0.22 per CU-hour; 1-year reservation $1,146 per CU per year, 40.5%
  below pay-as-you-go; 3-year reservation $3,438 per CU, exactly 3 x the 1-year
  price. The 3-year term buys a price lock and no extra discount, so default to
  1 year.
- **Pause competes with the reservation.** A paused capacity emits no usage, so its
  reserved hours are lost. Decide per capacity: reserve only the capacities that run
  more than the break-even share of hours, `(1 - d) / (1 - a)`, with `d` the
  reservation discount and `a` any pay-as-you-go discount the customer holds. That
  is about 60% of hours at list price, and 66 to 73% under a MACC with an illustrative
  10% ACD and a 10% Fabric pay-as-you-go discount. A capacity paused nights and weekends runs
  about 36% of hours, below any break-even, so for it pausing beats reserving.
- **Smoothing does not change the billed CUs.** A provisioned F64 bills 64 CU every
  running hour whatever its utilisation. Size the reservation on the always-on
  provisioned CUs, not on the Capacity Metrics app's smoothed consumption; use the app
  to decide whether the SKU can be scaled down before reserving.
- **Scope, exchange and refund** follow the standard reservation rules: shared scope
  at enrollment or billing-profile level, refund inside the $50,000 rolling 12-month
  cap, and Synapse Dedicated SQL pool reservations can be exchanged into Fabric
  capacity. The net-discount rule under a MACC and the liquidity mechanics are in
  `finops-azure-commitments.md`.
- **Recommendations:** Advisor and the portal purchase blade produce Fabric
  reservation recommendations; the Consumption REST API does not list Fabric.
- **Sequencing:** commit only after cleanup and capacity sizing have stabilised.
  Reserving before cleanup locks the wrong CU count for a year, the same mistake as
  committing to over-provisioned Databricks compute, with the same recovery cost.

Sources: https://learn.microsoft.com/en-us/azure/cost-management-billing/reservations/fabric-capacity
and https://azure.microsoft.com/en-us/pricing/details/microsoft-fabric/ (both read
15 October 2026).

---

## The Power BI Pro to Fabric capacity migration - the governance failure pattern

The Fabric FinOps failure pattern OptimNow sees most often is the **post-migration
governance gap** in customers transitioning from per-user Power BI Pro licensing
to shared Fabric capacities.

When an organisation moves from Pro / PPU to Fabric:

- The economic unit changes from **per-user licence** to **shared capacity
  consumption**.
- User behaviour does not adjust automatically. Users keep creating workspaces
  and treating them as effectively free, because under Pro they were - the
  marginal cost of a new workspace was zero.
- Costs spike weeks after migration because the operating model lagged the
  licensing model.

**Specific failures to watch for:**
- Users do not understand that workspace activity consumes shared capacity. A
  poorly-written Direct Query can consume meaningful CU on every page render.
- Workspace creation is not controlled - anyone can create one with default
  governance.
- Idle workspaces accumulate; nothing flags them because no per-user licence is
  expiring.
- Capacity sizing is not reviewed early enough. The F-SKU bought at migration is
  often wrong by month 2 - either over-sized (waste) or under-sized (throttling
  events the business owner blames on platform engineering).
- Business demand grows faster than cost governance maturity.

**Day 1 question on any post-migration engagement:** "When did you migrate from
Pro / PPU to Fabric, and what governance did you put in place at the same time?"
If the answer to "what governance" is vague, governance is the engagement -
capacity sizing and reservations are downstream.

---

## Capacity governance controls

| Control area | Practical control |
|---|---|
| Workspace creation | Approval workflow or Azure-Policy-based creation control; do not leave open to all users post-migration |
| Workspace ownership | Mandatory owner, cost centre, business purpose tags at creation |
| Idle cleanup | Recurring (monthly) review of inactive workspaces - delete or archive |
| Capacity sizing | Utilisation review and right-sizing every quarter for the first year, then annually |
| Reservation decision | Only after usage baseline is stable for 60-90 days post-cleanup |
| Monitoring | Capacity utilisation, spikes, throttling events, trend - all surfaced via the Fabric Capacity Metrics app |
| Escalation | Finance + platform owner + workspace owner in the same review cadence; do not silo by function |
| Warehouse SQL pools (from January 2027) | New workspaces get one unified, read-optimised SQL pool that can use up to 100% of capacity compute for SELECT and non-SELECT work, against a 50% default per workload type today; Microsoft notes this can raise compute consumption. Existing workspaces keep their configuration. Cap pool percentages on new workspaces before the change shows up in CU use, and move API clients off `customSQLPoolsEnabled` by mid-December 2026 ([Fabric Updates blog, 9 November 2026](https://community.fabric.microsoft.com/t5/Fabric-Updates-Blog/Unifying-SQL-Pools-Upcoming-changes-to-UI-and-APIs/ba-p/5397390), read 14 November 2026) |

**A worked sizing example (illustrative, as presented at FinOps X 2026).** A
Texas community foundation with a two-person BI team received a 2025 vendor
quote for a Fabric analytics platform at about $165,000 a year: an F64
pay-as-you-go capacity at around $100,000, Power BI Pro licensing at $28,000,
structured training at $25,000 and OneLake storage at $11,000. Each line was
defensible. The team kept the licensing and storage lines unchanged, cut
training to $4,000, and sized the capacity at F16 with F32 pay-as-you-go for a
few peak weeks a year: about $79,000 lower on capacity alone, with the same
reports and outputs and no rip-and-replace of the system of record. The
figures are the speaker's (Chinni Krishna Abburi, Communities Foundation of
Texas), not a rate card. The mechanics that made the design work are the
per-second resize in "Scale up and down" above and the F64 viewer threshold in
the pricing comparison below. The lesson travels: a quote that is defensible
line by line can still be sized for a workload the organisation does not
have, and a seasonal peak is a scaling schedule, not a base size.

---

## Allocation models for shared capacity

When several workspaces share a Fabric capacity, who pays? There is no canonical
right answer; the allocation model has to match the customer's maturity and
political reality.

| Model | When it works | Weakness |
|---|---|---|
| Equal split by workspace | Early-stage, low maturity, "we just need to start somewhere" | Unfair if usage differs materially - high consumers pay the same as light ones |
| Split by department / business-unit ownership | Broad showback, easy to administer | Weak for shared analytics teams that serve multiple BUs |
| Split by capacity consumption (CU-weighted) | Better accuracy, defensible | Requires reliable capacity-metrics telemetry; harder to explain to non-technical stakeholders |
| Centrally funded platform | Strategic platform-adoption phase, executive-sponsored | Weak accountability; users have no incentive to optimise |
| Hybrid (central platform + heavy-user chargeback) | Most realistic for mid-maturity orgs | More complex to explain and reconcile |

**Pragmatic adoption sequence:**

1. Start with workspace-ownership allocation.
2. Use capacity-utilisation metrics from the Fabric Capacity Metrics app to
   identify heavy consumers.
3. Apply exceptions for large workloads (e.g. data engineering pipelines that
   dominate CU).
4. Move to usage-weighted allocation once the capacity-metrics telemetry is
   trusted.

Going to usage-weighted before the telemetry is trusted produces arguments rather
than action. Trust the data first, then bill on it.

---

## Pricing comparison - Pro vs PPU vs Fabric F-SKU

Fabric capacities replace per-user Power BI Pro and PPU licensing at scale. The
breakeven is headcount-dependent.

- **Power BI Pro** - per-user, monthly. Suits low-headcount tenancies, read-only
  consumers, or organisations where a small fraction of users need analytics.
- **Power BI Premium per User (PPU)** - per-user, monthly, gives Premium feature
  set without shared capacity. Useful for power users who need Premium-only
  features (paginated reports, larger model sizes) but are too few to justify a
  capacity.
- **Fabric F-SKU** - capacity-based. Replaces both Pro and PPU at scale and adds
  data engineering / Spark / data-warehouse workloads to the same capacity.

**The F64 viewer threshold.** On F-SKUs smaller than F64, every user who views
Power BI content on the capacity still needs a Pro, PPU or individual trial
licence. From F64 upward, a user with only a Free licence and a viewer role on
the workspace can view it. Creating Power BI items outside My workspace needs
Pro or PPU on any SKU. Two consequences for sizing:

- The breakeven is two lines, not one. Below F64 the capacity replaces nothing
  on the licensing side, so the comparison is capacity plus per-viewer
  licences against per-viewer licences alone. At F64 the viewer licences drop
  out for Free users, which is how F64 ends up in quotes for organisations
  whose workload would fit an F16: the quote is defensible on licensing
  grounds and oversized on compute grounds at the same time.
- A design that sizes below F64 keeps its Pro licensing line. Leave that line
  in the business case; the worked example under "Capacity governance
  controls" above kept it unchanged and still came out lower, because the
  capacity line was the one that moved.

Source: https://learn.microsoft.com/en-us/fabric/enterprise/licenses (read
14 October 2026).

**Rough breakeven:** above ~100-200 users with active Premium feature use, an
F-SKU starts to compete economically. Below that threshold, Pro or PPU is
usually cheaper. The exact crossover depends on F-SKU size selected, workspace
mix, and whether Spark / pipeline workloads are running on the capacity.

Work through the decision as a tree rather than a single-number breakeven - the
answer depends on feature mix, not just headcount.

Source: https://azure.microsoft.com/en-us/pricing/details/power-bi/

---

## Monitoring - where to look

### Microsoft Fabric Capacity Metrics app

Built into the Fabric admin portal. The primary tool for FinOps and platform
engineering. The metrics that matter:

- **CU usage smoothed** - the 24-hour-smoothed view, which is what throttling
  decisions are based on. Use this for sizing, not the raw spike view.
- **Throttling events** - count and duration. Persistent throttling is the signal
  to upsize the F-SKU or migrate workloads.
- **Top items by CU consumption** - typically Power BI datasets, dataflows, or
  Spark notebooks. Surface the top 10 each week as a starting point for
  optimisation.
- **Background vs interactive split** - background operations (refreshes,
  pipelines) often dominate CU but are easier to schedule off-peak; interactive
  operations are user-perceived and cannot be scheduled.
- **On-demand compute** tab (preview, since 30 November 2026) - on-demand CU-hours per
  billing category, the place to watch a category against its spend limit.

Source: https://learn.microsoft.com/en-us/fabric/enterprise/metrics-app

### Azure Monitor / Log Analytics integration

Fabric capacity metrics can be sent to Log Analytics via diagnostic settings -
the right path for customers who already have a centralised observability and
cost-data pipeline. Once in Log Analytics, KQL is the query layer.

```kql
// Top 10 Fabric workspaces by CU consumption over the last 30 days
// Requires diagnostic settings exporting Fabric capacity metrics to Log Analytics.
// Adjust table name to match your diagnostic-setting target.
FabricCapacityMetrics_CL
| where TimeGenerated > ago(30d)
| where MetricName_s == "CU_Consumed"
| summarize total_cu = sum(MetricValue_d)
            by WorkspaceId_g, WorkspaceName_s
| order by total_cu desc
| take 10
```

The query is illustrative - the exact column names depend on the diagnostic-
setting export schema, which evolves. Verify the schema in your tenant before
using this in production reports.

### Cost Management

Azure Cost Management surfaces capacity-level cost only, **not workspace-level**.
Workspace-level allocation has to come from the Fabric Capacity Metrics app
combined with tag-based attribution. Do not expect Cost Management alone to
answer the "who consumed the capacity?" question.

---

## Monthly review cadence - Fabric side

| Review item | Source signal |
|---|---|
| Top cost drivers | Capacity utilisation by workspace (Fabric Capacity Metrics app) |
| Waste | Idle workspaces, oversized capacities, scheduled refreshes that no longer have business owners |
| Allocation gaps | Workspaces without owner, cost centre, or business purpose tags |
| Commitment status | Reserved Capacity utilisation, paused-capacity adherence to schedule |
| Anomalies | Capacity spikes, throttling events, overload windows |
| Actions | Delete idle workspaces, downsize over-provisioned capacities, reserve stable ones, govern creation |

This review is monthly during the first 6-12 months post-migration, then
quarterly once the operating model is mature.

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
