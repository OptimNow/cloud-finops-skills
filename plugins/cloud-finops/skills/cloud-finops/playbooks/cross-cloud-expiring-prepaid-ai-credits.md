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

What lapses, and where each vendor shows the balance, the expiry date and the burn, is in
`references/finops-sam.md`, "Prepaid credit balances by vendor" (Claude, OpenRouter,
Cursor / Grok Build, GitHub Copilot, the Gemini API, Google Cloud promotional credits,
Microsoft Copilot Credits and Salesforce Flex Credits, read 10 December 2026). Included
allowances reset each period with no rollover: GitHub Copilot Business and Enterprise
monthly AI credits, Cursor's weekly pool, Microsoft capacity packs and the monthly API
credits of Claude Max, Ultra and Team.

Read-only sources for the vendors that expose one.

- **OpenRouter.** Two read-only endpoints, both called with a management key (an ordinary
  inference key is refused). `GET /api/v1/credits` returns `total_credits` (purchased) and
  `total_usage` (used): the remaining balance is the difference. `GET /api/v1/activity`
  returns one row per day and endpoint for the last 30 completed UTC days, with `usage` in
  credits spent: sum it and divide by 30 for the daily burn. Request format and fields:
  <https://openrouter.ai/docs/api/api-reference/credits/get-remaining-credits> and
  <https://openrouter.ai/docs/api/api-reference/analytics/get-user-activity-grouped-by-endpoint>
  (read 15 December 2026).

Replace the placeholders; keys stay out of shell history.

```bash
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
console pages that `finops-sam.md` lists, export the purchase receipts, and keep both in
the commitment register. An empty result from a query above means no recorded draw,
not that no balance exists.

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
  against the model maker's API, and the vendor table of balances, expiry and burn
- `references/finops-ai-dev-tools.md` - seat and usage billing for Cursor and Claude
  Code, and the governance gap between seat plans and metered use
- `references/finops-github-copilot.md` - GitHub Copilot plans, AI credits and usage
  reports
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
