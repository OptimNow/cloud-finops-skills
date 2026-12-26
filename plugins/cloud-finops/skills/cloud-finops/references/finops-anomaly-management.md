---
name: finops-anomaly-management
fcp_domain: "Understand Usage & Cost"
fcp_capability: "Anomaly Management"
fcp_capabilities_secondary: ["Budgeting"]
fcp_phases: ["Inform", "Operate"]
fcp_personas_primary: ["FinOps Practitioner"]
fcp_personas_collaborating: ["Engineering", "Finance", "Security"]
fcp_maturity_entry: "Crawl"
business_coverage: ["aws:budget:deep", "azure:budget:deep", "gcp:budget:deep", "ai-platforms:budget:partial"]
questions:
  - q: "How do we catch a cloud cost spike before the invoice arrives?"
    section: "Crawl"
  - q: "Which alert thresholds should we set so we are not flooded with false alarms?"
    section: "Threshold philosophy"
  - q: "Which anomaly detection tools do AWS, Azure and GCP include, and are they enough?"
    section: "Native tooling per cloud"
  - q: "How do we detect a cost anomaly that hides inside a normal daily pattern?"
    section: "The layered-detection pattern (catching masked anomalies)"
  - q: "Someone spun up resources in a region we never use. How would we have known?"
    section: "New-region and new-service detection"
  - q: "Who should receive a cost anomaly alert, and where should it land?"
    section: "Where the alert lands (integration points)"
  - "Comment détecter une dérive de coûts cloud avant la facture, et qui doit recevoir l'alerte ?"
---

# FinOps Anomaly Management

> Anomaly management is the entry-point capability of the Inform phase. Without it,
> teams discover cost incidents on the next invoice instead of within the day they
> happen, and structural optimisation work runs on top of an unstable baseline.
> This file covers native tooling per cloud, threshold philosophy, the layered-detection
> pattern that catches masked anomalies, and the integration points that turn an alert
> into action.

---

## Why anomaly management comes first

Cost anomalies are the cheapest signal a FinOps practice gets. An unsanctioned workload
that costs $50K/month is visible the day it appears in CloudWatch, not the day finance
notices the invoice variance. The gap between those two moments is what anomaly
management closes.

Three failure modes if it is missing:

- **Late discovery**: a leaked credential, a runaway batch job, or a developer test
  in an unintended region runs unnoticed for 20-30 days. The cost is the full month's
  burn, not the first day's.
- **Unattributed surprises**: when finance flags an unexpected $80K on the monthly
  reconciliation, no one knows which team or workload caused it. The investigation
  itself costs days of engineering time.
- **Optimisation built on noise**: rightsizing recommendations and commitment purchases
  assume the baseline is meaningful. If the baseline contains undetected anomalies,
  optimisation work mis-calibrates against them.

Anomaly management is required at Crawl maturity. The native tooling is free or
near-free, so deferring it buys nothing.

---

## Native tooling per cloud

### AWS Cost Anomaly Detection

Built into AWS Cost Management. ML-based, free to use, alerts via SNS or email.

**Configuration recommendations:**
- Create monitors at multiple scopes simultaneously: service-level, linked-account level,
  and tag-based for high-value cost categories. A single aggregate monitor will miss
  the masked-anomaly pattern (see below).
- Set alert thresholds as **absolute dollar amounts**, not just percentages. A 100%
  increase on $10 is $10; a 20% increase on $50,000 is $10,000. The percentage view
  surfaces noise; the dollar view surfaces material change.
- Route alerts to both the FinOps practitioner and the engineering team owner. If the
  team that caused the anomaly does not see the alert, no remediation happens.
- Review alert history monthly. Tune thresholds to reduce false positives. A monitor
  that alerts every week trains people to ignore it.

For multi-account organisations, configure monitors in the management (payer) account
so they cover the full consolidated bill. Per-account monitors miss anomalies that
span accounts (e.g. a workload that moved subscriptions).

**Two documented blind spots.** Cost Anomaly Detection does not monitor AWS Marketplace
charges, except third-party foundation models on Amazon Bedrock; for other Marketplace
spend, use an AWS Budgets cost budget filtered on the Billing entity dimension. And a
newly subscribed service needs 10 days of usage history before anomalies can be detected
for it, so the first-time-spend signal in "New-region and new-service detection" below
is what covers a new service's first days. Source:
<https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html>

**Cost data in 14 hours, with tags a day behind (since 14 December 2026).** *Cost data
delivery* is a free preference on the General tab of the Cost Management Preferences
page, set on the payer or standalone account and inherited by member accounts: read the
current choice there first, since it decides which latency applies. *Prioritize
timeliness* delivers
95% of a typical customer's costs to CUR 2.0, legacy CUR and FOCUS exports within 14
hours of usage, and to Cost Explorer, Cost Anomaly Detection and AWS Budgets within 24
hours. *Prioritize consistency*, which accounts that existed before the launch keep
until they switch, delivers every field together, in most cases within 30 hours. AWS
gives these timings as typical, not as a commitment. The trade-off sits in the fields
that follow later: blended rate, cost allocation tags, account names and Cost Categories
catch up within 24 hours in most cases, split cost allocation data for ECS and EKS
within about 18 hours, and tax becomes a rolling estimate. A tag-based showback, budget
or anomaly monitor that reads the freshest rows therefore under-allocates: run burst
detection on the fresh rows by account and service, and run allocation on rows at least
a day old. Payer and standalone accounts that first turn on Cost Explorer from
11 December 2026 start on Prioritize timeliness, so a new organisation has this
behaviour without having chosen it. Sources:
[AWS What's New, 14 December 2026](https://aws.amazon.com/about-aws/whats-new/2026/14/cost-data-delivery-preference/),
[Cost data delivery](https://docs.aws.amazon.com/cost-management/latest/userguide/cost-data-delivery.html)
and [field timing](https://docs.aws.amazon.com/cost-management/latest/userguide/cdd-field-timing.html),
read 19 December 2026.

### Azure Cost Management anomaly detection

Built into Azure Cost Management, at no charge, and scoped to the **subscription only**:
there is no billing-account, billing-profile or management-group anomaly detection. The
mechanics that shape how to use it:

- **Onboarding per subscription.** A subscription is onboarded when someone opens a Cost
  Analysis smart view with that subscription selected; the anomaly status appears within
  24 hours. A subscription nobody has opened is not monitored.
- **Model and latency.** Each day's total usage is compared with a forecast trained on the
  previous 60 days, and the run happens 36 hours after the end of the day (UTC). An anomaly
  on day one is therefore reported on day three at the earliest.
- **No tuning.** Whether a day is anomalous is set by a predetermined confidence interval;
  there is no sensitivity or threshold setting.
- **Alert rules.** Created at subscription scope only, at most five per subscription. The
  alert is an email, sent once at detection, listing the top resource-group changes against
  the previous 60 days. Rules carry an expiry date, and the email is sent only while the
  rule's creator still holds Reader access, so a rule tied to a departed user goes silent.
- **Not available** in Azure Government or the sovereign clouds.

Source: <https://learn.microsoft.com/en-us/azure/cost-management-billing/understand/analyze-unexpected-charges>
(updated 25 March 2026), read 30 October 2026.

**Configuration recommendations:**
- Onboard and create an anomaly alert rule on every production subscription. At scale, create
  the rules with a service principal through the Scheduled Actions API (kind `InsightAlert`),
  so they survive staff changes, and track rule expiry dates.
- Send the alerts to a monitored shared mailbox and parse them into Teams, Slack or the ITSM
  tool (Logic Apps or Power Automate): the native alert is email only.
- Use **budget alerts** as a complement, not a substitute. Budget alerts trigger on a
  spend threshold; anomaly alerts trigger on a deviation from baseline. Both are needed.
- For workloads on FOCUS-conformant exports, run a custom anomaly query (see "Layered
  detection" below) on the FOCUS dataset to catch what the native tool misses.

### GCP Cost Anomaly Detection

Cloud Billing has native anomaly detection, generally available since 30 October 2025.
Google states that it is free and that anomaly alerts are on by default for every customer
on all projects, sent to Billing Administrators. The mechanics that shape how to use it:

- **Thresholds.** A cost-impact amount and a deviation percentage are set automatically from
  usage patterns and updated daily. Billing Account Administrators can override both.
- **Cost basis.** Usage is valued at the billing account's on-demand rates. Totals include
  spend-based CUD discounts but exclude resource-based and legacy spend-based CUD credits,
  sustained use discounts and promotional credits, so an anomaly amount will not match the
  net cost in the BigQuery export.
- **Root cause.** The Anomalies dashboard lists the top contributing services, regions and
  SKUs. When spend is spread evenly, no top contributor appears.
- **Notifications.** Email to Billing admins, Essential Contacts or project owners, per
  anomaly or as a daily summary, and Pub/Sub. Notifications cannot be limited to a subset
  of projects.
- **Latency.** Standard anomalies arrive through next-day channels. Early anomalies for AI
  workloads (Gemini API, Vertex AI; preview since 24 July 2026) arrive 20 to 40 minutes
  after usage. They run on estimated costs that are not final and do not appear in cost
  reports, and their thresholds are system-defined: user-configured thresholds do not apply.

Sources: <https://docs.cloud.google.com/billing/docs/how-to/manage-anomalies> (last updated
26 October 2026), <https://docs.cloud.google.com/billing/docs/release-notes> (30 October 2025
and 24 July 2026 entries) and Google's GA announcement of 4 November 2025 for the free and
on-by-default statements
(<https://cloud.google.com/blog/topics/cost-management/announcing-ga-of-cost-anomaly-detection>),
read 30 October 2026.

**Configuration recommendations:**
- Check who receives the default alerts, and route them via Pub/Sub to Slack or PagerDuty.
  Email-only alerts get filtered.
- Configure Budgets at the billing-account level with **forecasted-spend alerts** at
  50%, 90%, and 100% thresholds. Forecasted alerts catch trajectory changes earlier
  than actual-spend alerts.
- Where you need anomalies on net cost or by label, team or other allocation dimension,
  which the native tool does not group by, build a custom job on the BigQuery billing
  export (detailed export, not standard). A daily query comparing the trailing 7 days
  against the prior 30-day baseline catches most cost spikes within a day.
- For FOCUS-aligned multi-cloud detection, query the GCP FOCUS export the same way
  you query AWS / Azure FOCUS data.

---

## Threshold philosophy

Two common mistakes:

1. **Percentage-only thresholds.** A 50% spike on a $100/day service is $50. A 10%
   spike on a $50,000/day service is $5,000. The first triggers an alert no one acts
   on; the second does not trigger an alert at all. Use absolute dollar floors alongside
   percentage thresholds.
2. **Aggregate-only thresholds.** A monthly total within ±5% of plan looks healthy
   even when a $50K/month new workload appeared and a $50K/month commitment offset
   absorbed the delta. The total moved by zero; the anomaly was real. See "Layered
   detection" for the fix.

Recommended starting thresholds:

| Maturity | Threshold philosophy |
|---|---|
| Crawl | Absolute floor: alert on any daily delta > $1,000 in a $100K/month account. Tune monthly. |
| Walk | Absolute + percentage: alert on > $1,000 OR > 20% deviation from 7-day baseline, per scope. |
| Run | ML-driven (Cost Anomaly Detection / Azure / custom z-score) with absolute floor as backstop. Alert routing differentiated by severity. |

---

## The layered-detection pattern (catching masked anomalies)

A common failure mode in anomaly management is the **masked anomaly**:
two changes of opposite sign in the same billing period that net to a small total
delta. Aggregate monitors do not see it. The classic shape:

- A team spins up unsanctioned compute in an unexpected region (say $80K/month).
- Independently, the FinOps team buys a Reservation that reduces another workload's
  on-demand spend by roughly the same amount.
- The aggregate monthly total moves by 1-2%. No alert fires.
- The unsanctioned workload runs for the full month before anyone investigates.

The fix is **layered detection**: configure anomaly monitors at multiple scopes
simultaneously, so a deviation in any one of them alerts independently of the aggregate.

**Recommended layers:**
- Service (compute, storage, networking, AI, databases)
- Region (each region monitored separately)
- Account or subscription
- Tag dimension that matters most for the org (team, environment, cost-center)
- New-resource detection (any first-time spend in a service-region pair above a small floor)

A custom z-score query against a FOCUS dataset can do this in one pass:

```sql
WITH baseline AS (
  SELECT
    ServiceName,
    Region,
    BillingAccountId,
    element_at(Tags, 'team') AS team,  -- NULL, not an error, when untagged
    AVG(EffectiveCost) AS mean_cost,
    STDDEV(EffectiveCost) AS std_cost
  FROM focus_daily_cost
  WHERE ChargePeriodStart BETWEEN current_date - interval '60' day
                              AND current_date - interval '31' day
    AND ChargeClass IS NULL
    AND ChargeCategory = 'Usage'
  GROUP BY 1, 2, 3, 4
),
recent AS (
  SELECT ServiceName, Region, BillingAccountId, element_at(Tags, 'team') AS team,
         AVG(EffectiveCost) AS recent_cost
  FROM focus_daily_cost
  WHERE ChargePeriodStart >= current_date - interval '30' day
    AND ChargeClass IS NULL
    AND ChargeCategory = 'Usage'
  GROUP BY 1, 2, 3, 4
)
SELECT r.*, b.mean_cost, b.std_cost,
       (r.recent_cost - b.mean_cost) / NULLIF(b.std_cost, 0) AS z_score
FROM recent r
JOIN baseline b USING (ServiceName, Region, BillingAccountId, team)
WHERE ABS((r.recent_cost - b.mean_cost) / NULLIF(b.std_cost, 0)) > 3
  AND r.recent_cost > 100  -- floor: ignore noise
ORDER BY ABS(z_score) DESC;
```

Run daily. Route z-scores above 3 to a triage queue. Cross-reference with commitment
purchases in the same period to separate "real new spend" from "commitment offset".

**Treat commitment-discount application as its own axis.** A drop attributable to a
new Reservation should not cancel out an unrelated rise in a different workload. Report
both as discrete events in the alert payload, not as a netted total.

---

## New-region and new-service detection

A separate, simpler signal: **alert on any first-time spend** in a service-region
pair that has never been used before in the account, above a small floor (e.g. $100).

This catches:
- Test deployments in unintended regions (the usual shape of a leaked-credential
  cryptomining incident).
- Developers spinning up services finance has no contract with.
- Migration drift where workloads end up in regions outside the approved list.

On AWS this signal also fills a gap in the native tool, which needs 10 days of history
before it can flag anomalies on a newly subscribed service.

Implementation: a daily query against the billing export comparing the unique set of
(service, region) pairs in the trailing 7 days against the prior 90 days. New pairs
go to the alert queue regardless of dollar value.

---

## AI and token-workload anomalies

GenAI and agentic workloads break two assumptions the rest of this file relies on:
that cost signals are timely enough to alert on, and that a real anomaly moves the
total. Both fail for token spend.

**The billing-latency gap.** Cost and cost-allocation exports lag. On AWS, cost data
lands roughly a day after the usage happens: within about 30 hours on the long-standing
setting, and under the Prioritize timeliness preference within 14 hours for the exports
and 24 for Cost Explorer ("AWS Cost Anomaly Detection" above). Provider cost reports are
typically daily-grained. Token *usage* telemetry, by contrast,
lands in minutes. For a
workload where a misconfigured agent can burn thousands of dollars within hours, waiting
for the cost export is waiting too long. The same holds for the new AWS Settings spend
limit, which is a type of AWS Budgets and reads the same feed: it caps the month, it
does not shorten detection (see `finops-aws-billing.md`, spend limits). **Detect AI spend on
usage telemetry, not billing data.** The usage surfaces to watch:

- **AWS Bedrock** - CloudWatch runtime metrics in the `AWS/Bedrock` namespace
  (`InputTokenCount`, `OutputTokenCount`, `Invocations`, `InvocationThrottles`), per
  `ModelId`, at minute granularity. Application inference profiles carry cost-allocation
  tags for per-application attribution, but their cost side is daily-grained - use it for
  ownership, not live alerting. Since 19 August 2026, AWS Cost Anomaly Detection also
  covers third-party foundation models on Bedrock (Anthropic Claude and other
  provider-hosted models) through the AWS services managed monitor, with a root-cause
  breakdown ranked by dollar impact across service, account, Region and usage type
  ([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/08/aws-cost-anomaly-detection-bedrock-3P/)).
  Treat this native coverage as a complement to the
  usage-telemetry-based detection above, not a replacement: it narrows the reliance on
  CloudWatch-only detection for this gap, but its cost side remains too latent for the
  minute-scale burn scenarios that follow.
- **Anthropic** - the legacy Usage and Cost API usage endpoint
  (`/v1/organizations/usage_report/messages`, still supported) supports 1-minute buckets
  with data typically within 5 minutes; its cost endpoint is daily-only. The Usage and
  Cost Analytics API (beta since 29 October 2026) refreshes in 4 to 24 hours, too late
  for minute-scale detection.
- **Azure OpenAI** - Azure Monitor metrics (`ProcessedPromptTokens`, `GeneratedTokens`,
  `TokenTransaction`) at 1-minute grain, split by `ModelDeploymentName`.
  `FoundryModelEstimatedCost` (preview) adds an estimated USD figure per minute, so a
  threshold can be set in currency rather than tokens; it is an estimate, not a billed
  charge, and is not exportable through diagnostic settings
  ([metrics reference](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-cognitiveservices-accounts-metrics)).
  Cost Management itself typically lands 8 to 24 hours after usage on EA and MCA, and up
  to 72 hours on pay-as-you-go
  ([Understand Cost Management data](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/understand-cost-mgt-data)).

**AWS AI budgets: a cost control that acts in minutes (since 1 December 2026).** AI
cost governance in AWS Billing and Cost Management shows Bedrock, AWS Quick and Kiro
spend by account, Region, service, model and IAM principal (and IAM Identity Center
user or group) within minutes of usage, and AI budgets alert at chosen thresholds of a
daily, weekly or monthly limit. That puts a currency-denominated alarm beside Bedrock
tokens-per-minute quotas and CloudWatch token alarms, unlike the AWS Settings spend
limit, which rests on Budgets data refreshed hours apart (`finops-aws-billing.md`,
"Spend limits"). Only an account-level budget blocks, and only Bedrock. Created from
the management account of an organisation with SCPs turned on, and scoped to all
Bedrock models (linked accounts are the only filter), it rewrites an AWS-managed SCP at
100% of the limit to deny new `bedrock:InvokeModel*` (Converse included),
`bedrock:CreateModelInvocationJob` and `bedrock-mantle:CreateInference` calls in the
member accounts it covers, untracked request types included. Work already running,
such as Provisioned Throughput or a batch job already started, is not stopped; the
management account is never blocked but its spend counts; access returns when the next
budget period starts or the limit is raised above current spend. Budgets on Quick,
Kiro, or users and groups (preview) only alert, and user and group budgets track only
token-priced inference on the Bedrock Runtime endpoint. The amount tested against the
limit is not the invoice: it is on-demand usage at list or negotiated rates, before
credits, refunds, tax and commitment discounts, and it leaves out Provisioned Throughput
and Guardrails. A sandbox funded by credits can therefore reach its limit and be blocked
while little or nothing is invoiced (our reading of the metric definition): set the limit
on gross usage. The dashboard and alerting
budgets are free; a blocking budget is action-enabled and pays standard AWS Budgets
pricing ([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/12/ai-cost-governance/),
[blocking Bedrock usage](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-action-block-bedrock.html),
[creating an AI cost budget](https://docs.aws.amazon.com/cost-management/latest/userguide/create-ai-cost-budget.html),
all read 5 December 2026; the cost metric re-read 26 December 2026).

**Amazon Bedrock Gateway limits (preview, access on request).** A gateway policy sets
dollar or request caps per caller, team, model or API, and refuses a request with HTTP
429 before it reaches a model once a balance is overdrawn. Four things to check before
relying on it as a budget control. The gateway governs only requests sent to its own
path: a caller who can invoke a model directly bypasses it unless a deny policy forces
the path. Spend is counted at the model's published on-demand price, not at contracted
rates, and a model missing from the gateway price list counts at a default rate. Cost
is known only after a request has run, so a cap can be overdrawn and the overdraft
carries into the next window. Balances are per Region. Use it as a per-user stop beside
the account-level AI budget, and do not read its balances as the bill
([spend and rate limits](https://docs.aws.amazon.com/bedrock/latest/userguide/gateway-spend.html),
[gateway overview](https://docs.aws.amazon.com/bedrock/latest/userguide/gateway.html),
both read 18 December 2026).

**Baseline per workload, on unit signals.** An account total hides a feature-level
spike: one agent doubling its spend moves a large AI bill by a few points. Baseline
each workload and owner on ratios that move before the bill does: tokens per request,
the cache-read share of input (a drop means a prefix stopped caching), the thinking
share of output (`usage.output_tokens_details.thinking_tokens` on the Claude API; it
rises with an effort or model change, see `finops-anthropic.md`, "Modifiers") and, for
agents, cost per completed run.

**Volume or mix.** When AI spend jumps, check whether token volume moved with it before
treating the jump as an anomaly: spend rising faster than tokens means the blended rate
per token rose (a model, routing or caching change), not more usage (`finops-for-ai.md`,
Phase 2, "Separate volume from mix").

**The flat-line failure mode.** The masked anomaly has a token-native cousin. A stuck or
retrying agent - a max-iteration loop, a retry storm against a failing tool, or a
self-validating agent that never converges - holds token throughput roughly *flat* while
it burns. There is no spike, so the percentage and absolute-dollar thresholds this file
recommends never fire; the spend quietly joins the baseline. The fix is the same shape as
layered detection but on a different axis: **alarm on sustained token throughput, not on
cost.** Fire when throughput stays above a floor for N consecutive minutes with no matching
growth in completed units of work (conversations closed, documents processed). See the
[cross-cloud-agent-loop-burn](../playbooks/cross-cloud-agent-loop-burn.md) playbook for the
per-provider detection queries and the kill-switch runbook, and `finops-for-ai.md` for the
agentic-loop cost anatomy behind it.

---

## Integration with Security

**Sudden spend in unexpected regions is also a Security signal.** Cryptomining,
exfiltration, and compromised credentials all show up first as unexpected compute
or networking cost. A FinOps anomaly that looks like a developer mistake may be an
active incident.

Operating model:
- Anomaly alerts that trigger on new-region or new-service patterns CC the Security
  team automatically.
- Security and FinOps share a triage queue for these signals.
- For confirmed incidents, Security owns containment; FinOps owns the post-incident
  cost recovery work (refund requests, marketplace reversals, account isolation).

This is one of the cheapest cross-functional integrations available, and it pays for
itself the first time it catches a real security incident.

---

## Anti-patterns

- **Single-threshold monitor on total spend.** The masked-anomaly failure mode is
  exactly what this configuration produces. Always run layered detection.
- **Monthly anomaly review only.** A masked anomaly can run for the full month before
  anyone notices. Daily detection is the floor.
- **Email-only alert routing.** Cost alerts buried in inbox folders do not get acted
  on. Route to Slack, PagerDuty, or the team's existing incident channel.
- **Alerting only the FinOps practitioner.** The team that caused the anomaly is the
  team that has to fix it. Route alerts to the engineering owner directly, copying
  FinOps for visibility.
- **No alert tuning cadence.** A monitor that fires three false positives a week
  trains people to ignore real alerts. Review alert history monthly; raise thresholds
  on chronic false-positive scopes.
- **Treating "it balanced out" as stability.** Two unrelated changes netting to zero
  is not a healthy month. It is a hidden risk that will compound the next time the
  offset disappears.
- **Aggregating commitment-discount application into the deviation calculation.** A
  Reservation purchase that lowers one workload's on-demand spend should be reported
  as a discrete event, not netted against unrelated spend changes.
- **Counting on Azure's native detector to catch slow growth.** It compares each day's
  subscription total with a forecast trained on the previous 60 days ("Azure Cost
  Management anomaly detection" above), so a cost that climbs over weeks, such as log
  ingestion growing with verbosity, can become part of the expected range instead of
  being flagged. Microsoft does not state this; it follows from the documented model.
  Watch drift against a fixed amount as well: a budget with a forecasted-cost alert
  ([budgets](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets),
  read 21 December 2026), or a monthly comparison per meter against an earlier month.

---

## Maturity progression

### Crawl

- Native cloud anomaly detection enabled in production accounts (AWS Cost Anomaly
  Detection, Azure anomaly detection, GCP Cost Anomaly Detection)
- Absolute-dollar threshold floors set at the level of "would surprise the CFO if
  missed"
- Alerts routed to FinOps practitioner via email or Slack
- Monthly review of alert history with manual threshold tuning

**Quick win:** Enable AWS Cost Anomaly Detection or its Azure equivalent across all
production accounts, and on GCP, where it is on by default, confirm the alerts reach
someone who acts on them. The configuration takes under an hour per account. In
OptimNow's experience the first real alert pays for the next year of FinOps practice
operations.

### Walk

- Layered detection: monitors at service, region, account, and primary tag scope
- Custom anomaly queries on FOCUS / billing exports to catch the masked-anomaly pattern
- New-region and new-service detection running daily
- Alerts routed differently by severity: low-severity to a Slack channel, high-severity
  to PagerDuty or the team's incident channel
- Anomaly investigation has a documented runbook (who triages, what data they need,
  what the escalation path is)
- Cross-functional integration with Security for new-region patterns

### Run

- ML-driven anomaly detection in production with absolute-dollar floors as backstop
- Anomaly alerts trigger automated investigation: the alert payload includes the
  resources involved, the owning team, the recent change history, and the suspected
  cause
- Triage SLA defined and tracked (e.g. 2 hours for high-severity, 1 business day for
  low)
- Anomaly history fed back into forecasting and budget models, so future budgets
  account for the variance class observed in the past
- Post-incident review for any anomaly that ran undetected for more than 7 days, with
  a root-cause action on the detection layer that missed it

---

## Where the alert lands (integration points)

An anomaly alert that does not land in a workflow someone already watches gets ignored.
Recommended integration points by audience:

| Audience | Where the alert lands | Mechanism |
|---|---|---|
| Engineering team owner | Slack channel for the team, PagerDuty if high-severity | Webhook from alert system; include resource ID, region, owning team, dollar amount |
| FinOps practitioner | Slack channel for FinOps, dashboard | Same webhook, plus daily digest |
| Finance | Monthly variance report with anomaly history annotated | CSV export from FOCUS query, included in the close packet |
| Leadership | Anomaly count and resolution SLA in the monthly business review | Aggregate metric, not individual alerts |
| Security | New-region and new-service patterns CC'd in real time | Alert webhook with `ServiceName`, `Region`, `BillingAccountId` payload |

The anti-pattern is sending every alert to every audience. Tier the routing by
severity and audience need.

---

## Cross-references

- `optimnow-methodology.md` - the maturity-aware framing this file builds on
- `finops-aws-billing.md` - AWS Cost Anomaly Detection in the broader AWS context; also the
  cost-preventive SCP subsection (detection is reactive - denying expensive IAM
  actions at the organisation level is the preventive complement)
- `finops-azure-billing.md` - Azure Cost Management exports, budgets and alerts
- `finops-gcp.md` - BigQuery billing export, the substrate for custom GCP anomaly
  detection
- `finops-tagging.md` - tag dimensions are how layered detection becomes useful;
  anomaly maturity correlates with tagging maturity
- `finops-framework.md` - Anomaly Management capability in the FinOps Framework, plus
  the Inform-phase context

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
