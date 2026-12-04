# Dependency map

Five OptimNow repositories make up the FinOps tooling family. They are separate
repos on purpose, but they are not independent: prices flow from one of them into
all the others, and one pair shares generated code.

This file answers two questions. What depends on what, and **if I change this repo,
what else do I need to look at?**

---

## The five repositories

| Repository | What it is | Runtime | Deployed as |
|---|---|---|---|
| [`cloud-sparkle-compare`](https://github.com/OptimNow/cloud-sparkle-compare) | **OptimToken** - the price catalogue, web app and public API | Node / Vite / React | [optimtoken.optimnow.io](https://optimtoken.optimnow.io) on Vercel |
| [`ai-pricing-hub-mcp`](https://github.com/OptimNow/ai-pricing-hub-mcp) | OptimToken as MCP tools | Node / MCP SDK (tools only since 0.5.0; Skybridge before) | [optimtoken-mcp.optimnow.io](https://optimtoken-mcp.optimnow.io/mcp) on Fly.io (since 2026-10-07; Alpic before) |
| [`ai-roi-calculator`](https://github.com/OptimNow/ai-roi-calculator) | AI ROI calculator web app, and the **engine + METHODOLOGY.md** | Node / React | [airoicalculator.optimnow.io](https://airoicalculator.optimnow.io) |
| [`ai-roi-calculator-mcp`](https://github.com/OptimNow/ai-roi-calculator-mcp) | The ROI calculator as MCP tools | Node / Skybridge | [airoicalculator-mcp.optimnow.io](https://airoicalculator-mcp.optimnow.io/mcp) on Fly.io (since 2026-10-08; Alpic before) |
| [`cloud-finops-skills`](https://github.com/OptimNow/cloud-finops-skills) | This repo. FinOps knowledge, and `cloud-finops-mcp` | Python | PyPI + Fly.io |

Two of them are **sources of truth**. Everything else consumes them:

- **OptimToken** is the single source for every price figure in the family.
- **`ai-roi-calculator`** is the single source for the ROI engine and its methodology.

---

## The map

```mermaid
flowchart TD
    SPARKLE["<b>cloud-sparkle-compare</b><br/>OptimToken web + API<br/><i>source of truth: prices</i>"]
    HUBMCP["<b>ai-pricing-hub-mcp</b><br/>pricing MCP"]
    ROI["<b>ai-roi-calculator</b><br/>web app + engine<br/><i>source of truth: ROI engine</i>"]
    ROIMCP["<b>ai-roi-calculator-mcp</b><br/>ROI MCP"]
    SKILL["<b>cloud-finops-skills</b><br/>skill + cloud-finops-mcp"]

    SPARKLE -->|"live prices (runtime)"| HUBMCP
    SPARKLE -->|"live prices (runtime)"| ROIMCP
    SPARKLE -.->|"model snapshot<br/>Mon 06:00 UTC"| ROI
    ROI ==>|"generated engine code<br/>CI-enforced"| ROIMCP
    SKILL -..->|"routes to, documents"| HUBMCP
    SKILL -..->|"routes to, documents"| ROIMCP
    SKILL -..->|"routes to"| SPARKLE
    SPARKLE -->|"guide figures.json (runtime,<br/>get_live_figures)"| SKILL

    SPARKLE <-.->|"deep-link handoff (UI)"| ROI

    classDef truth fill:#ACE849,stroke:#2C2C2C,stroke-width:2px,color:#2C2C2C
    classDef svc fill:#7C3AED,stroke:#2C2C2C,color:#fff
    classDef skill fill:#F5F5F5,stroke:#2C2C2C,color:#2C2C2C
    class SPARKLE,ROI truth
    class HUBMCP,ROIMCP svc
    class SKILL skill
```

Read the arrow weight as coupling strength:

- **`==>` generated code.** `ai-roi-calculator-mcp` contains a copy of the calculator's
  engine, produced by `scripts/sync-engine.mjs`. Its CI checks out
  `OptimNow/ai-roi-calculator` on **every PR** and fails if the copy has drifted. This is
  the tightest coupling in the family, and the only one that can fail a build.
- **`-->` runtime fetch.** The MCP servers call the OptimToken API when a tool runs. A
  change to the API response shape breaks them at request time, not at build time, which
  means CI will not catch it. For `ai-pricing-hub-mcp` a daily job in
  `cloud-sparkle-compare` reports the difference after the fact (see "The scheduled
  jobs" below); nothing does for `ai-roi-calculator-mcp`.
- **`-.->` scheduled data pull.** A snapshot copied on a cron, not a live call.
- **`-..->` documentation only.** `cloud-finops-skills` names these tools and tells the
  model to call them. There is no code dependency in either direction: nothing in this
  repo imports, builds against, or calls them at build time.

---

## The scheduled jobs

The catalogue is refreshed every day. On Mondays the price data then propagates on a
deliberate one-hour stagger, each job running after the one it depends on. Times read
from the workflow files on 2026-11-12.

| Time (UTC) | Repository | Job | What it does |
|---|---|---|---|
| Daily 12:30 | `cloud-sparkle-compare` | `refresh-llm-fallback` | Refreshes the OptimToken catalogue |
| Daily 14:10 | `cloud-sparkle-compare` | `mcp-parity` | Compares the logic `ai-pricing-hub-mcp` ports from the site, and the schema version of each route it reads, with the site's own. Opens an issue on a difference; does not block a merge |
| Sat 12:20 | `cloud-finops-skills` | `companion-tools` | Compares the tools `INSTALLATION.md` lists for the two companion connectors with each server's own `tools/list`. Opens an issue on a difference; never edits a file |
| Mon 05:30 | `cloud-sparkle-compare` | `refresh-bedrock-matrix` | Refreshes the Bedrock matrix |
| Mon 06:00 | `ai-roi-calculator` | `refresh-model-snapshot` | Pulls the model snapshot from OptimToken, tests it and pushes it to `main` |
| Mon 07:00 | `ai-roi-calculator-mcp` | `sync-engine` | Pulls engine + snapshot from the calculator, tests them and, when only prices moved, pushes to `master`, which deploys the server |
| Mon 13:30 | `ai-pricing-hub-mcp` | `refresh-fallback` | Re-snapshots its two static fallbacks from OptimToken, tests them and pushes to `master`, which deploys the server |

**The three Monday jobs land by themselves since 2026-11-12.** Each one pushes to its
default branch with a deploy key that the branch ruleset lets through, the arrangement
`cloud-sparkle-compare` has had since 2026-10-31. Until then the two ROI jobs opened a
pull request that their ruleset made unmergeable without a human (the one of 26 October
sat open for 17 days), and the pricing MCP's snapshots were refreshed by hand. A green
run means the change is on the default branch. A red run means a pull request assigned
to the maintainer is waiting: the engine moved beyond its prices, a refresh was refused,
or the key or its ruleset entry is gone.

**The pricing MCP's fallback is at most a week old, not current.** It is what gets served
whenever the live fetch fails. Read the `provenance` block's `dataAsOf` and its `notice`,
which states the day the snapshot was taken, before trusting a tier-2 response. 19 of its
137 compute rows exist only in the site's private static catalogue and are still refreshed
by hand.

---

## If I change this repo, what else do I review?

The table is ordered by blast radius, widest first.

### `cloud-sparkle-compare` (OptimToken)

The riskiest repo in the family: everything downstream reads it.

| If you change | Also review | Why |
|---|---|---|
| An API **response shape** (`/api/llm-models`, `/api/pricing`, `/api/model-hosts`, `/api/price-changes`) - renamed field, changed nesting, changed `meta` block, bumped `meta.schemaVersion` | `ai-pricing-hub-mcp` (all four routes), `ai-roi-calculator-mcp` (`/api/llm-models`) | Both parse these responses at runtime. Nothing fails at build time, so the first symptom is a tool silently falling back to stale data. `ai-pricing-hub-mcp` records the schema version it was last read against, per route (`SYNCED_SITE_SCHEMAS` in its `server/src/lib/site-schema.ts`), and the daily `mcp-parity` job opens an issue when the site has moved past it |
| A rule the pricing MCP **ports** from the site: workload cost, efficiency score, FinOps Friendly badge, openness bucket, compute category and processor (the files listed under `paths` in `.github/workflows/mcp-parity.yml`) | `ai-pricing-hub-mcp` | Its copy is a port, not a shared module, so each side moves without the other. The daily `mcp-parity` job compares the two over the live catalogue and opens an issue until the server follows |
| An API **URL or route** | Both MCP repos, plus `ai-roi-calculator` | Hard break |
| Cache TTLs, timeouts, payload size | `ai-pricing-hub-mcp` | Its client timeout is tuned against these response times |
| A guide's **`figures.json`** (the envelope keys `guide`, `url`, `snapshotDate`, `figures`, a figure key, a slug) or the "Figures as JSON" line format in `llms.txt` | `cloud-finops-skills` -> `mcp_server/src/cloud_finops_mcp/live_figures.py`, its fixtures, and the references that quote guide figures | `get_live_figures` fetches the file at request time and the references quote its keys. A missing `guide` or `figures` key turns every call into an error that falls back to the dated figure; a renamed figure key makes the quoted path in a reference wrong. The same error follows a file the tool's shape check refuses: a text value over 300 characters, a key over 80, more than 10,000 characters of keys and text, a line break, an angle bracket or a link in a label, a `url` or `page` off `optimtoken.optimnow.io`, a `snapshotDate` or `dateModified` that is not `YYYY-MM-DD`, a `guide` that is not the slug in the path |
| The price-anomaly check of `refresh-llm-fallback.yml`: its step name ("Check for suspicious price ratios"), its `price_anomaly_ack` input, the `price-anomaly` label, or the command and the `optimtoken-bot:findings:` marker its issue carries | `cloud-finops-skills` -> `scripts/check-family-jobs.py` (`ANOMALY_*`, `ACK_IN_TEXT`, `FINDINGS_MARKER`) | The daily checkpoint recognises a run that check stopped and tells the maintainer to acknowledge, not to re-run. Renamed, it falls back to "last run failed at the step ..." and the issue as a separate item, which is what led to a re-run that could not succeed on 2026-12-03 |
| Prices or catalogue contents only | Nothing | This is the normal case and propagates by design |

### `ai-roi-calculator`

| If you change | Also review | Why |
|---|---|---|
| Anything under the engine (formulas, presets, constants) | **`ai-roi-calculator-mcp` - mandatory** | Its CI fails until `npm run sync:engine` is re-run there and the result committed. Do not merge one without the other |
| `METHODOLOGY.md` semantics - a method's definition, an input's meaning, a documented trap | `cloud-finops-skills` -> `references/finops-ai-value-management.md` | That reference explains the same methods in prose. It deliberately holds no formulas, but it does describe what each input means |
| Wording, UI, styling | Nothing | |

### `ai-roi-calculator-mcp`

| If you change | Also review | Why |
|---|---|---|
| Anything in `server/src/lib/` | **Stop** | It is generated. Change `ai-roi-calculator` instead, then re-sync |
| Tool names, signatures, or output shape | `cloud-finops-skills` -> `INSTALLATION.md` | The companion-connector section lists the four tools by name. The weekly `companion-tools` job reports a name that no longer matches the server |
| The deployment URL | `cloud-finops-skills` -> `INSTALLATION.md`, `scripts/check-companion-tools.py` and the table at the top of this file | The connect command is published in the first; the script asks that URL every week, and its `--offline` run in CI fails when this file names another |

### `ai-pricing-hub-mcp`

| If you change | Also review | Why |
|---|---|---|
| The `provenance` block - tier semantics, field names, the stale notice | `cloud-finops-skills` -> `SKILL.md` / `POWER.md` "Price figures" rule 5, and `INSTALLATION.md` | The skill's dated-price doctrine instructs the model to read those exact fields |
| Tool names, signatures, output shape | `cloud-finops-skills` -> `INSTALLATION.md` (the companion-connector section lists every tool with its parameters, under the server version and date it was read at), and the two references that name a tool call, `finops-anthropic.md` and `finops-open-weight-vendors.md` | Hand-synced copies. On 2026-11-12 the list still said five tools while server 0.11.0 served eight; since then the weekly `companion-tools` job compares the list in `INSTALLATION.md` (names, parameters, optional marks) with the server's `tools/list` and opens an issue. It does not read the two references |
| The deployment URL | `cloud-finops-skills` -> `README.md`, `INSTALLATION.md`, `scripts/check-companion-tools.py` and the table at the top of this file | Published in the first two; the script asks that URL every week, and its `--offline` run in CI fails when this file names another |
| The static fallback catalogue | Nothing, but check the `provenance` as-of date | See the note under "The scheduled jobs" above |

### `cloud-finops-skills` (this repo)

The safest repo to change: **nothing downstream depends on it.** The dependencies run
inward. Since 2026-10-25 one of them is a runtime fetch: `get_live_figures` reads
OptimToken guide `figures.json` files (see the OptimToken table above).

| If you change | Also review | Why |
|---|---|---|
| Reference or playbook content | Nothing outside this repo | The intra-repo build hook re-bundles it into `cloud-finops-mcp` automatically |
| The MCP tool surface (`mcp_server/src/`) | Nothing outside this repo | But bump versions per the release-train rule in `CLAUDE.md` |
| Text that quotes another repo's tool names, URLs, or provenance fields | Verify against that repo | This is drift in the inward direction: the other repo changed and this one did not follow |

---

## Known asymmetries

Worth carrying in your head when reviewing anything here.

1. **Runtime coupling is invisible to CI.** Only the ROI calculator to ROI MCP edge is
   enforced by a build. Every other cross-repo edge is a runtime fetch or a piece of
   documentation, so a breaking change ships green and surfaces as a degraded answer.
   Since 2026-11-12 one edge is watched after the merge: the daily `mcp-parity` job in
   `cloud-sparkle-compare` compares the pricing MCP with the site and opens an issue on
   a difference. It reports; it does not block. And one command reads every scheduled
   job of the five repositories and what each left for a human:
   `python scripts/check-family-jobs.py` (in this repository; a routine runs it every
   morning at 07:30 Paris time and pushes to the maintainer's phone only when something
   needs a hand, plus an all-clear on Mondays).
2. **This repo's dependencies are mostly documentation, and documentation drifts
   silently.** Tool names, parameters, endpoint URLs and provenance field names are
   quoted in `SKILL.md`, `POWER.md`, `INSTALLATION.md` and `README.md`. One part is read
   every week since 2026-11-12: `scripts/check-companion-tools.py` compares the tool
   lists in `INSTALLATION.md` with the two servers' own `tools/list` and opens an issue
   on a difference. Nothing checks the rest: endpoint URLs, provenance field names and
   the tool calls two references quote. The one code
   dependency, `get_live_figures` on OptimToken's guide `figures.json`, degrades to an
   error and the dated figure in the reference when the file changes shape; its tests
   run on saved copies, so they do not see the change either.
3. **Duplicated computation is the recurring failure mode in this family.** OptimToken
   drifted between its website and its MCP; the ROI calculator drifted between its web
   app and its MCP far enough to return a 7-point different ROI for the same preset. The
   generated-and-CI-checked sync exists because of the second one. Before adding a
   capability to a second repo, check whether it can route to the first instead. The
   reasoning behind the standing decision not to put pricing tools inside
   `cloud-finops-mcp`, and its 2026-10-25 amendment for `get_live_figures` (a
   pass-through, not a computation), is in [`docs/ROADMAP.md`](docs/ROADMAP.md).

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
