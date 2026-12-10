---
name: cross-cloud-expiring-prepaid-ai-credits
scope: cross-cloud
service: Prepaid and included AI credits (Claude, OpenRouter, Cursor / Grok Build, GitHub Copilot, Gemini API and Google Cloud, Salesforce Agentforce, Microsoft Copilot Credits)
waste_category: commitment-mismatch
confidence: likely
questions:
  - "Our prepaid AI credits expire in March. How do we avoid losing them?"
  - "How much of our prepaid AI credit balance will we lose at expiry at our current burn rate?"
  - "Should we buy AI credits in one large purchase or in small top-ups?"
  - "Do unused Copilot AI credits roll over to the next month?"
  - "Nos crédits IA prépayés expirent bientôt : comment éviter de les perdre ?"
---

# Expiring or Unused Prepaid AI Credits

## Problem

A balance of AI credits bought in advance is a commitment with an expiry date: paid up
front, drawn down by usage, lost when it lapses. Most AI vendors now date each purchase,
and a second form, an allowance included in a seat or plan, resets every period with no
rollover. Neither shows up in a cloud provider's commitment utilisation report: the
balance sits in each vendor's console, most vendors expose no API for the balance or the
expiry date, and a purchase booked as spend in the month it was made hides the
forfeit when it comes. The two forms need different fixes:

- **A purchased balance with an expiry date.** The waste is the part not consumed by
  expiry. The fix is a burn plan and smaller purchases.
- **An included allowance that resets.** The waste is the unused part of every period.
  The fix is the seat count, the plan tier or the pooling rule, never extra usage.

## Symptoms

- A credit balance that has not moved in weeks, or a burn rate below the balance divided
  by the days left to expiry
- Auto-reload or auto top-up buying while an older balance remains: each purchase
  starts its own expiry clock
- One large purchase sized for a discount or a usage tier rather than a measured burn
- Credit purchases booked as usage: the purchase month spikes, and the forfeit never
  shows as a loss
- A seat-based pool where most users never reach the allowance, or per-user budgets set
  below it, so heavier users cannot draw on what lighter users leave
- A monthly spend limit that blocks usage while prepaid credit keeps ageing

## Detection

Project the forfeit per purchase, oldest first, wherever the vendor dates each purchase:

```text
projected_forfeit = max(0, balance_expiring - daily_burn_30d x days_to_expiry)

balance_expiring : the part of the balance that expires on that date
daily_burn_30d   : average daily draw on the balance over the last 30 days
days_to_expiry   : days from today to that expiry date
```

Where the vendor does not document which purchase is consumed first, project the whole
balance against the earliest expiry date: that is the cautious case. For an allowance
that resets, the forfeit is the allowance minus what was consumed in each period.

Where each vendor shows the balance, the expiry and the burn (all read 10 December 2026):

| Product | What lapses | Balance and expiry | Burn |
|---|---|---|---|
| Claude paid plans: usage credits ([plans](https://support.claude.com/en/articles/12429409-manage-usage-credits-for-paid-claude-plans), [Team and Enterprise](https://support.claude.com/en/articles/12005970-manage-usage-credits-for-team-and-seat-based-enterprise-plans), [consumer terms](https://www.anthropic.com/legal/consumer-credit-terms)) | Pro, Max and Ultra purchases from 7 December 2026 expire 12 months after purchase (earlier purchases do not; Japan six months, Canada and Taiwan no expiry), earliest expiry used first. Team purchases expire 12 months after purchase; the pages do not state an expiry for self-serve Enterprise credits. Non-refundable; usable only with an active paid plan | Settings > Usage on individual plans, which also emails before expiry; Organization settings > Usage on Team and self-serve Enterprise. No API: the Admin API is not available on Team | Same pages. Seat-based Enterprise bills credits in arrears, so there is no balance to lose |
| Claude Console: API credits ([billing](https://support.claude.com/en/articles/8977456-how-do-i-pay-for-my-claude-api-usage), [included credits](https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers)) | Purchased credits expire one year after purchase and cannot be extended. Monthly API credits included with Max, Ultra and Team expire at the end of each cycle, and are spent before purchased credits | Billing page (Admin or Billing role) lists each credit with amount and expiry; expired grants appear in Invoice history. No API returns the balance | Admin API cost report; its amounts are before credits |
| OpenRouter ([terms](https://openrouter.ai/terms), [credits API](https://openrouter.ai/docs/api/api-reference/credits/get-remaining-credits)) | OpenRouter reserves the right to expire credits 365 days after purchase; refunds only within 24 hours | `GET /api/v1/credits` (organisation-scoped management key): purchased minus used. No expiry date in any API: date each purchase from its receipt | `GET /api/v1/activity`: last 30 completed UTC days |
| Cursor, now Grok Build ([usage limits](https://docs.grok.com/build/agents-window/help/models-and-usage/usage-limits), [prepaid balance](https://docs.grok.com/x-subscription/prepaid-balance), [pricing policy](https://cursor.com/terms/pricing)) | Top-ups expire 365 days after purchase. The weekly included pool does not roll over, and Teams seats do not share pools. Enterprise precommitted usage does not roll over, and the unused part is invoiced at the end of the term | Billing & invoices > Additional usage credits (billing admins); expiry dates are shown for credit grants, not for top-ups. No API returns the prepaid balance; Enterprise `POST /organizations/pooled-usage` returns the pool's remaining amount and contract end date | Admin API `GET /v2/teams/billing-items`, items with `usageType` `credits` (from 1 September 2026) |
| GitHub Copilot AI credits ([billing](https://docs.github.com/en/copilot/concepts/billing-and-usage/organizations-and-enterprises/billing), [usage API](https://docs.github.com/en/enterprise-cloud@latest/rest/billing/usage)) | Business includes 1,900 and Enterprise 3,900 AI credits per user per month, pooled across the organisation or enterprise and forfeited at month end; removing seats mid-cycle does not shrink the pool until the next cycle. No self-serve prepaid balance (invoiced enterprises can arrange prepaid credits through Sales) | No figure or field gives the pool's size or remainder: compute it as seats x credits per user | AI credit usage report: the `discount*` fields are the part drawn from the included pool |
| Gemini API prepay in AI Studio ([billing](https://aistudio.google.com/docs/billing), [paid credit terms](https://cloud.google.com/terms/supplemental-paid-credit)) | Credits expire 12 months after purchase (or when the agreement ends), are neither refundable nor extendable, and are forfeited if the billing account closes. New accounts start on Prepay | AI Studio Billing, "Available credits"; the Cloud console "How you pay" page shows the Prepay balance too. No API returns it | Usage cost reaches the Cloud Billing export to BigQuery |
| Google Cloud promotional credits on Vertex AI ([credits page](https://docs.cloud.google.com/billing/docs/how-to/resolve-issues#view-promo-credits), [export schema](https://docs.cloud.google.com/billing/docs/how-to/export-data-bigquery-tables/standard-usage), [pricing](https://cloud.google.com/model-garden/pricing)) | Each credit has its own end date: programme credits 12 months by default; the 50% Provisioned Throughput credit expires 30 days after issue | Billing > Credits lists remaining and original value, start and end date per credit. The export carries no balance or end date | Query below: `credits` of type `PROMOTION` |
| Microsoft Copilot Credits ([capacity packs](https://learn.microsoft.com/en-us/microsoft-copilot-studio/faq-billing-licensing), [Pre-Purchase Plan](https://learn.microsoft.com/en-us/azure/cost-management-billing/reservations/copilot-credit-p3), [Flex Plan](https://learn.microsoft.com/en-us/azure/cost-management-billing/benefits/flex-plan/flex-plan-overview), [capacity report](https://learn.microsoft.com/en-us/power-platform/admin/manage-copilot-studio-copilot-credits-capacity), [balance API](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/api/admin-settings/cost-management/overview)) | Capacity packs: 25,000 credits per pack per month, pooled across the tenant; unused capacity does not carry over, and the month resets on the first. Copilot Credit Pre-Purchase Plan (P3) and Agent Pre-Purchase Plan: one-year term from purchase, unused balance forfeited, purchases final; from 1 January 2027, new P3 purchases only through eligible Enterprise Agreements, and no renewals. Flex Plan: unused balance forfeited at term end. Draw order: packs, then P3, then pay-as-you-go | Power Platform admin center > Licensing > Copilot Studio: prepaid capacity available, assigned and consumed. Microsoft 365 admin center > Copilot > Cost Management folds P3 into the pay-as-you-go card and does not show Agent P3. Graph beta `getTenantCreditBalance` returns `remainingQuantity` but no end date, and beta is not supported in production: date each P3 from its purchase. Flex Plan balance and term in the Azure portal | Power Platform licensing reports (preview, delegated sign-in only): capacity-pack credits consumed per environment |
| Salesforce Agentforce Flex Credits ([pricing](https://www.salesforce.com/agentforce/pricing/), [rate card](https://www.salesforce.com/en-us/wp-content/uploads/sites/4/assets/pdf/Flex-Credits-Rate-Card-12.2.26.pdf), [Digital Wallet](https://help.salesforce.com/s/articleView?id=sf.wallet_monitor_usage.htm&language=en_US&type=5)) | Credits must be used before the Order End Date, with no rollover; this covers Pre-Purchase and the credits included with some Salesforce products (Usage Details table on the Order Form). Pre-Commit bills in arrears with a true-up at term end for usage below the commitment | Digital Wallet (App Launcher, "View Consumption" permission): each consumption card shows Credits Remaining, Total Credits and the End Date of the contract behind it ("Multiple" when several contracts feed one card). The monthly statement is the record | Credits Consumed on the same cards; data lake objects `TenantDailyEntitlementConsumption` and `TenantEntitlementTransaction` (field names not checked) |

Read-only queries for the vendors that expose one. Replace the placeholders; keys stay
out of shell history.

```bash
# OpenRouter: remaining balance, then average daily burn over the last 30 days
curl -s https://openrouter.ai/api/v1/credits -H "Authorization: Bearer <OPENROUTER_MANAGEMENT_KEY>" | jq '.data.total_credits - .data.total_usage'
curl -s https://openrouter.ai/api/v1/activity -H "Authorization: Bearer <OPENROUTER_MANAGEMENT_KEY>" | jq '[.data[].usage] | add / 30'

# GitHub Copilot: included AI credits drawn in a month (check unitType first), and seats
gh api --method GET -H "X-GitHub-Api-Version: 2026-03-10" "/enterprises/<enterprise>/settings/billing/ai_credit/usage?year=2026&month=11" --jq '[.usageItems[].discountQuantity] | add'
gh api --method GET /orgs/<org>/copilot/billing --jq '.seat_breakdown'
```

```sql
-- Google Cloud: promotional credit consumed per credit over the last 30 days.
-- Compare with the remaining value and end date on the Billing > Credits page.
SELECT
  c.id AS credit_id,
  c.name AS credit_name,
  service.description AS service,
  ABS(SUM(c.amount)) AS credit_used_30d
FROM `<project>.<dataset>.gcp_billing_export_v1_<account>`,
  UNNEST(credits) AS c
WHERE c.type = 'PROMOTION'
  AND usage_start_time >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY credit_id, credit_name, service
ORDER BY credit_used_30d DESC;
```

For Claude, Cursor's top-ups and Gemini API prepay, no documented API returns the balance
or the expiry date, and Microsoft's balance API carries no end date: read them from the
console pages above, export the purchase receipts, and keep both in the commitment
register. An empty result from a query above means no
recorded draw, not that no balance exists.

Two signals make the finding likely: a projected forfeit above zero at the current burn,
and no dated plan (a launch, a migration) that will raise the burn before expiry. The
first alone is possible: ask the owner before acting.

## Fix

Safest first.

1. **Confirm the rule for each purchase.** Expiry date, which purchase is consumed
   first, and what the balance pays for: Gemini API prepay pays only for the Gemini API,
   and on Google, promotional credits apply only while the Prepay balance stays above
   zero.
2. **Stop the inflow.** Pause auto-reload or auto top-up while an older balance remains.
   On the Claude Console, auto-reload watches the purchased balance only and can buy while
   included credits remain.
3. **Move work you would run anyway onto the expiring balance**: evaluation runs,
   re-embedding a knowledge base, backfills, a pilot already planned. Check that the work
   draws on that balance before scheduling it.
4. **Ask the vendor before expiry, and in writing**, for an extension or for the balance
   to roll into a renewal. Some terms rule it out (Claude Console credits, Gemini API
   paid credits), so do not plan on it there.
5. **For an allowance that resets, fix what funds it.** Remove or downgrade unused seats
   before the cycle ends (billing continues to the end of the cycle). On Copilot, set
   per-user budgets above the per-user allowance so heavier users draw on lighter users'
   unused credits, as GitHub's budget guide advises.
6. **Change how the next purchase is made.** Size top-ups on measured burn for a short
   period, book each purchase as a prepayment expensed on consumption so a forfeit shows
   as a loss in its month (`finops-for-ai.md`, gateway credits), and put each expiry date
   on the same calendar as cloud commitments.

## Anti-pattern

- **Running work to burn credits.** The credit is already paid for; work with no
  business case adds engineering time and follow-on cost, and a partial forfeit can cost
  less. `finops-cloud-contracts.md` calls the same move buy-to-burn.
- **Treating an included allowance as a balance to protect.** Unused monthly or weekly
  allowance is a seat or tier sizing problem, not a reason to consume more.
- **Buying a year of credits for a discount or a tier** (Claude usage bundles, Gemini API
  Prepay tiers that rise with credits bought, OpenRouter's higher free-model rate limit)
  without comparing the gain with the projected forfeit.
- **Optimising tokens without re-projecting the balance.** Caching and cheaper models
  slow the burn and raise the forfeit: the same paradox as Oracle Universal Credits in
  `finops-oci.md`.
- **Relying on the vendor dashboard as the only record.** Most vendors expose no expiry
  date through an API; the purchase receipt is the record.

## See also

- `references/finops-sam.md` - "Credit-priced AI products": how to judge a credit's price
  against the model maker's API
- `references/finops-ai-dev-tools.md` - seat and usage billing for Cursor, Copilot and
  Claude Code, and the governance gap between seat plans and metered use
- `references/finops-for-ai.md` - gateway credits (OpenRouter, Cloudflare) booked as
  prepayments
- `references/finops-oci.md` - "Universal Credits": burn tracking and the optimisation
  paradox on a prepaid commitment
- `playbooks/aws-expiring-commitment-no-decision.md` - the same expiry-calendar
  discipline for reservations and Savings Plans
- `references/finops-waste-detection-playbooks.md` - Category 4 (commitment mismatches)
  and the confidence tiers

---

> *Cloud FinOps Playbook by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
