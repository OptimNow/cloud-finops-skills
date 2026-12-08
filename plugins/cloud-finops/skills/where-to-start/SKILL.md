---
name: where-to-start
description: Five quick questions that place your organisation's FinOps maturity, then the first three workstreams to start. For when cloud costs feel too high and you do not know where to begin.
---

# Where to start

## 1. What this does and what to bring

Places the organisation's FinOps maturity from five answers, capability by capability,
then names the first three workstreams and the reference behind each. The user brings
nothing: rough answers are enough.

## 2. First move

Load the `cloud-finops` skill if it is not already loaded in this conversation, and read
its "Maturity model quick reference". Then open, from its folder, the files below. Paths
are relative to its `SKILL.md`; in Claude Code and Cowork that folder is
`${CLAUDE_SKILL_DIR}/../cloud-finops/`.

- `references/finops-framework.md`: the four domains, the capabilities, and what Crawl,
  Walk and Run look like.
- `references/finops-practice-operations.md`: who does what, and the review cadence.
- Depending on the answers: `references/finops-allocation-showback.md` and
  `references/finops-tagging.md` (owners), `references/finops-waste-detection-playbooks.md`
  (waste), the commitments reference of the provider named, and
  `references/finops-anomaly-management.md` (surprises on the bill).

If a file cannot be opened, say which one and lower the confidence of what depends on it.

## 3. Questions

Ask these five in one message, unless the user already answered some. Each has a
default, so the user can answer "skip".

1. Monthly cloud spend: under 10,000, 10,000 to 100,000, 100,000 to 1 million, or more
   (USD or EUR)? Default: 10,000 to 100,000.
2. How many cloud providers, and is AI or SaaS spend tracked too? Default: one provider.
3. What share of the spend has a known owner (team, product, cost centre): under half,
   about four in five, nine in ten or more, or unknown? Default: unknown.
4. Is there a plan for reservations, Savings Plans or committed use: none, ad hoc
   purchases, or a reviewed plan with coverage targets? Default: ad hoc.
5. Who reviews the bill today, and how often: nobody, finance once a month, or
   engineering and finance together every week? Default: finance once a month.

## 4. Output

Same shape every time:

1. **Short answer.** The overall stage in one line, and the first thing to do.
2. **Maturity by capability.** A table: capability (allocation, reporting and anomalies,
   rate optimisation, usage optimisation, practice operations), Crawl, Walk or Run in
   plain words, the answer it rests on, and confidence (high, moderate, low or unknown).
3. **First three workstreams.** For each: what it is, why now, the reference behind it,
   and the first deliverable within 30 days. Visibility comes before optimisation: an
   organisation that cannot say who owns its spend starts with allocation, not
   commitments.
4. **Check in your own data.** What to look at to confirm the stage: the share of
   untagged spend, coverage and utilisation of commitments, the last three monthly
   bills.
5. **Next step.** Which entry point to run next, by name: `bill-review` with an export,
   `commitment-check`, or `ai-cost-estimate`.

## 5. Limits

- Five answers place the organisation roughly. The spend bands frame the advice; they
  are not benchmarks.
- An organisation can be at Walk in one capability and at Crawl in another: say so
  rather than averaging.
- Claude sees no account and no bill here. The stage rests on the answers given.

---

> *Part of the Cloud FinOps Skill by OptimNow - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
