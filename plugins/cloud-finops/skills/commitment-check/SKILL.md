---
name: commitment-check
description: Decides whether to buy a reservation, Savings Plan or committed use discount, from a few questions about your usage. Returns commit or not, how much, which term, and what to verify first.
---

# Commitment check

## 1. What this does and what to bring

Answers one decision: commit or not, how much, for which term and payment option, and
what to verify before buying. The user brings a few figures: the monthly on-demand spend
in scope, how stable it has been, what is already covered. A recommendation export (AWS
Cost Explorer, Azure Advisor, Google Cloud recommender) helps and is optional.

## 2. First move

Load the `cloud-finops` skill if it is not already loaded in this conversation. Then
open, from its folder, the files for the provider named. Paths are relative to its
`SKILL.md`; in Claude Code and Cowork that folder is `${CLAUDE_SKILL_DIR}/../cloud-finops/`.

- AWS: `references/finops-aws-commitments.md`.
- Azure: `references/finops-azure-commitments.md`, with
  `references/finops-azure-commitments-sizing.md` for the amount and
  `references/finops-azure-commitments-data.md` for databases and storage.
- Google Cloud: `references/finops-gcp.md` (committed use discounts).
- Something expiring: `playbooks/aws-expiring-commitment-no-decision.md`,
  `playbooks/azure-unused-reservation.md`, `playbooks/gcp-cud-mismatch.md`.
- A negotiated agreement on top (EDP, MACC, private pricing):
  `references/finops-cloud-contracts.md`.

If a file cannot be opened, say which one and lower the confidence of what depends on it.

## 3. Questions

Ask only what the user has not already said, in one message, at most five. Each has a
default, so the user can answer "skip".

1. Provider, service and monthly on-demand spend in scope? Default: compute only.
2. How stable was usage over the last three to six months: the lowest month as a share
   of the average? Default: unknown, treated as variable.
3. What is covered today, and what expires in the next 90 days? Default: nothing.
4. What changes in the next one to three years: migration, decommissioning, a move to
   containers or serverless, growth? Default: flat.
5. Which payment option and term will finance accept, and what is the exit risk?
   Default: no upfront, one year.

## 4. Output

Same shape every time:

1. **Short answer.** One line: commit, commit part, or not yet, with the amount and term.
2. **Recommendation.** A table: instrument, term, payment option, commitment as a share
   of the stable baseline, confidence (high, moderate, low or unknown).
3. **Why.** The baseline against the peaks, the break-even shape from the reference, and
   what the instrument allows later (exchange, scope change, resale, expiry).
4. **If the stability assumption is wrong.** What changes if usage falls or grows by a
   fifth: commitment left unused against discount missed, in words and as a share of the
   commitment.
5. **Verify first.** The recommendation report or query to run in the account, the
   utilisation and coverage of what is already held, and the expiry dates.
6. **Next step.** One action, with a date when something expires.

## 5. Limits

- Claude does not see the usage history: the answer rests on the figures given, and the
  confidence says so.
- Discount rates and prices change. They come from the provider's pricing page or
  calculator, or a live source, with the date, as the `cloud-finops` skill's "Price
  figures" rule sets out; never from memory.
- With stability unknown, do not size above the lowest stable baseline.
- When less than about half of the spend has an owner, a commitment risks locking in
  waste: say so and point to allocation first.

---

> *Part of the Cloud FinOps Skill by OptimNow - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
