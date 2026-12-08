---
name: ai-cost-estimate
description: Estimates the monthly cost of an AI workload you describe (an agent, a chatbot, a batch job), with the arithmetic and assumptions shown, and the levers that lower it - model choice, caching, batch, routing.
---

# AI cost estimate

## 1. What this does and what to bring

Turns a workload description into a monthly cost estimate, with the arithmetic shown,
the assumptions stated and the levers that lower it. The frame is cost per task, not
cost per token. The user brings a description; figures are optional, and the questions
below fill the gaps.

## 2. First move

Load the `cloud-finops` skill if it is not already loaded in this conversation. Then
open, from its folder, the files below. Paths are relative to its `SKILL.md`; in Claude
Code and Cowork that folder is `${CLAUDE_SKILL_DIR}/../cloud-finops/`.

- `references/finops-agentic.md`: cost per completed task, calls per task, loops.
- `references/finops-for-ai.md`: token economics, caching, batch, routing.
- The provider named: `references/finops-anthropic.md`, `references/finops-bedrock.md`,
  `references/finops-azure-openai.md`, `references/finops-vertexai.md` or
  `references/finops-open-weight-vendors.md`.
- Running the model yourself: `references/finops-ai-self-hosted-vs-managed.md`.
- An agent that loops: `playbooks/cross-cloud-agent-loop-burn.md`.

If a file cannot be opened, say which one and lower the confidence of what depends on it.

## 3. Questions

Ask only what the user has not already said, in one message, at most five. Each has a
default, so the user can answer "skip".

1. How many requests or tasks a day, and how many model calls per task? Default: one call
   per request; for an agent, five calls per task, stated as a guess.
2. How many tokens in and out per call? Default: 2,000 in and 500 out; a document or a
   retrieval step raises the input.
3. What share of the input repeats from call to call (system prompt, tool definitions,
   documents)? Default: half.
4. Must it answer live, or can it wait hours? Default: live.
5. Which model tier or provider? Default: compare a frontier tier with a small tier.

## 4. Output

Same shape every time:

1. **Short answer.** The monthly cost as a range, and the cost per task.
2. **Arithmetic.** A table: tasks per month, calls per task, tokens per call split into
   uncached input, cached input and output, then tokens times price for each line.
3. **Prices.** Each price with its source and date, from a live source, as the
   `cloud-finops` skill's "Price figures" rule sets out. With no live source available,
   give the formula and the multipliers from the references (cache read, batch), mark
   each price "to check", and never fill it from memory.
4. **Assumptions.** Each one with a confidence level (high, moderate, low or unknown).
5. **Levers, in order of expected effect,** each with the reference behind it: model
   choice and routing, prompt caching, batch processing for work that can wait, output
   length and loop limits for agents, and self-hosting only past the break-even in
   `references/finops-ai-self-hosted-vs-managed.md`.
6. **Measure in the first week.** Real tokens and calls per task, read from the usage
   data, to replace the assumptions.
7. **Next step.** One action.

## 5. Limits

- This is an estimate, not a quote. Calls per task and tokens per call carry most of the
  uncertainty, especially for agents: measure them before committing a budget.
- Prices move. No price for one model is derived from a neighbouring model, an older
  version or another region.
- Infrastructure around the model (vector store, hosting, observability) is outside the
  estimate unless the user asks for it.

---

> *Part of the Cloud FinOps Skill by OptimNow - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
