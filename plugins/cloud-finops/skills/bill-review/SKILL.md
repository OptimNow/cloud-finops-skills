---
name: bill-review
description: Reviews a cloud bill you paste or attach (Cost Explorer, CUR, Azure Cost Management, GCP billing export or FOCUS) and returns the three main cost drivers, likely waste and next steps.
---

# Bill review

## 1. What this does and what to bring

Reads one cost export and returns the three main cost drivers, the likely waste and the
next steps. The user brings the export: CSV pasted as text, an attached file, or a table
copied from a console. One billing period is enough; two consecutive periods show what
moved.

Before the user pastes anything, suggest masking account, subscription and project IDs
and resource names: the review needs services, usage types, amounts and tags, not
identifiers. Never ask for credentials, keys or access to the account.

No export at hand: offer the synthetic sample in `sample-bill.md`, next to this file (a
fictitious company, FOCUS columns).

## 2. First move

Load the `cloud-finops` skill if it is not already loaded in this conversation. Then
open, from its folder, the files below. Paths are relative to its `SKILL.md`; in Claude
Code and Cowork that folder is `${CLAUDE_SKILL_DIR}/../cloud-finops/`.

- The format: `references/finops-focus.md` for FOCUS columns (`BilledCost`,
  `EffectiveCost`, `ChargeCategory`, `PricingCategory`); `references/finops-aws-billing.md`
  for CUR and Cost Explorer; `references/finops-azure-billing.md` for Azure Cost
  Management; `references/finops-gcp.md` for the GCP billing export.
- `playbooks/README.md`, then the playbook behind each finding, for example
  `playbooks/aws-sagemaker-notebook-always-on.md`,
  `playbooks/aws-nat-gateway-endpoint-substitution.md`,
  `playbooks/aws-expiring-commitment-no-decision.md`, `playbooks/azure-idle-vm.md`,
  `playbooks/cross-cloud-schedule-blindness.md`.

If a file cannot be opened, say which one and lower the confidence of what depends on it.

## 3. Questions

Ask only what the export does not already show, in one message, at most five. Each has a
default, so the user can answer "skip".

1. Which provider and period is this? Default: read from the columns.
2. Is this the whole bill, or one account, subscription or project? Default: treat it as
   partial.
3. Which environments are production? Default: read the environment tag; untagged counts
   as unknown.
4. Are commitments in place (reservations, Savings Plans, committed use)? Default: read
   them from the export.
5. What matters most: lower the total, explain a rise, or prepare a budget? Default:
   lower the total.

## 4. Output

Same shape every time:

1. **Format found.** The column set recognised (FOCUS, CUR, Cost Explorer, Azure Cost
   Management, GCP billing export), the period, the currency, and what is missing for a
   full review.
2. **Short answer.** Two or three sentences: the total, the biggest driver, the biggest
   likely saving.
3. **Top three cost drivers.** A table: driver, amount, share of the total, what drives it.
   Use the amortised cost (`EffectiveCost` or its equivalent) and say so.
4. **Likely waste.** A table: finding, the rows that show it, estimated monthly impact as
   a range, confidence (high, moderate, low or unknown), playbook.
5. **Verify in your account.** For each finding, the detection its playbook gives, for
   the user to run.
6. **Next step.** The one action for this week.

## 5. Limits

- Claude sees the rows shared, not the account. A signal in a bill is a candidate until
  the playbook's detection confirms it; never conclude from billing data alone that a
  resource can be deleted.
- A partial export (one account, a filtered view, one month) cannot show the whole
  estate: say what it leaves out and do not extrapolate.
- Savings are estimated from the amounts in the export. A unit price from outside it
  comes from a live source with its date, as the `cloud-finops` skill's "Price figures"
  rule sets out.

---

> *Part of the Cloud FinOps Skill by OptimNow - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
