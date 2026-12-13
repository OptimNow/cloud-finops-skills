# Installation Guide

The skill ships in a single canonical Claude / Agent-Skills format and is converted on
the fly to the shape each target tool expects. One installer (`./install.sh`) handles
the conversion for every supported tool. Per-tool blocks below are copy-pasteable.

## Prerequisites

- `git` (for clone / fetch - only required if running the installer remotely)
- `bash` (macOS / Linux / WSL). The script targets bash 3.2, the macOS default,
  so no Homebrew bash upgrade is needed.
- For the Claude Projects zip: `python3` or `zip`

---

## Quick reference: one installer, twelve tools

```bash
# Auto-detect tools in the current project / $HOME and install for each
curl -sL https://raw.githubusercontent.com/OptimNow/cloud-finops-skills/main/install.sh | bash

# Or install for a specific tool
curl -sL https://raw.githubusercontent.com/OptimNow/cloud-finops-skills/main/install.sh | bash -s -- --tool <name>

# Other useful flags
./install.sh --list              # list supported tools
./install.sh --dry-run           # print what would happen
./install.sh --user              # install at $HOME paths (Claude Code)
./install.sh --inline            # cursor/windsurf/codex/aider: embed the whole
                                 # library instead of a routing file (~1MB)
./install.sh --dest <dir>        # write under <dir> instead of the current folder
./install.sh --source <dir>      # install from this checkout of the repository
```

Supported tools: `claude-code`, `claude-projects`, `cursor`, `windsurf`, `chatgpt`,
`gemini`, `gemini-cli`, `codex`, `aider`, `copilot`, `kiro`, `mcp`.

**Where the library comes from.** Run from a clone (`./install.sh`), the installer
uses that clone. Piped from `curl`, it clones the official repository into a
temporary folder. `--source <dir>` names another checkout. The current folder is
never used as the source on its own. The first lines of the output say which source
was used.

**What `--dest` means.** For `claude-code` and `gemini-cli`, `<dir>` is the skills
folder: the skill lands in `<dir>/cloud-finops/`. For every other tool, `<dir>` is the
project folder, in place of the current one. A run that would mix the two meanings
(`--tool all --dest <dir>`, or auto-detection that finds Claude Code or Gemini CLI
and another tool) stops before writing anything: install `claude-code` or
`gemini-cli` in a run of its own.

**How it writes.** Each file is written to a temporary file in its folder and then
renamed into place. A symbolic link at a target, or at a folder the installer would
create or enter below the destination, stops the run: the installer never writes
through a link and never replaces one. A file or folder already at a target that is
not the installer's own is moved or copied first to a dated backup in a
`.cloud-finops-backups/` folder beside it, and the output names the backup. The
installer recognises its own output: a folder it filled carries a
`.cloud-finops-install` marker file, and a generated file starts and ends with the
lines the installer writes there. The first run over a folder installed by an
earlier version keeps one backup of it, since earlier versions left no marker.

The `mcp` target is special: it does not copy files, it prints the install hint and
the per-client MCP config snippets. See the [MCP server](#mcp-server-cross-tool) section
below.

---

## Per-tool blocks

### Claude Code (project)

```bash
./install.sh --tool claude-code
```

Copies the skill folder to `<project>/.claude/skills/cloud-finops/`. Restart Claude Code
or run `/reload-plugins` to pick up.

For an install that follows the releases, prefer the plugin marketplace path (it
moves when the version in `plugin.json` changes, at each tagged release):

```
/plugin marketplace add https://github.com/OptimNow/cloud-finops-skills.git
/plugin install cloud-finops@optimnow
/plugin update cloud-finops@optimnow
```

(Run those at the Claude Code prompt, not in a shell.)

The plugin is the skill only: it declares no MCP server, so installing it registers
nothing under `/mcp`. If you also want the seven MCP tools, add the hosted
connector separately:

```bash
claude mcp add --transport http cloud-finops https://mcp.optimnow.io/mcp
```

The two are kept apart on purpose: they serve the same library, and a plugin that
also declared the server would load the tool definitions in every session next to
the skill (see "Plugin and connector" in [docs/CONCEPTS.md](./docs/CONCEPTS.md)).

The plugin is a bounded edition of the library, kept under the size Claude's plugin
directory publishes. A few references are not bundled: the per-service pattern
catalogues, the OCI and on-premises guides, and the dated digest of provider changes.
The skill tells Claude to fetch them from the connector when it is added, or from
`library/references/` on GitHub. Every `install.sh` target below installs the whole
library: the installer assembles the plugin's skill folder, `library/references/` and
`kiro/POWER.md` before it copies. A hand copy of
`plugins/cloud-finops/skills/cloud-finops/` gets the plugin's edition only.

### Claude Code (user-level)

```bash
./install.sh --tool claude-code --user
```

Copies to `~/.claude/skills/cloud-finops/` so the skill is available across all your
Claude Code projects.

### Claude Projects / claude.ai (web upload)

```bash
./install.sh --tool claude-projects
```

Builds `dist/claude-projects/cloud-finops.zip`. Upload via Claude.ai or Claude Desktop:
**Settings → Skills → Upload zip**.

In the Customize panel, open **Skills** and use the **+** menu:

![The Skills panel in Claude's Customize settings, with the plus menu open on Create with Claude, Write skill instructions, and Upload a skill](assets/claude-skill-customize.png)

Pick **Upload a skill** and drop the zip into the dialog:

![The Upload skill dialog, showing the drag-and-drop area and the file requirements for a .zip containing a SKILL.md](assets/claude-skill-upload.png)

The release workflow also attaches a version-tagged build
(`cloud-finops-vX.Y.Z.zip`) to every GitHub release - you can grab it from
https://github.com/OptimNow/cloud-finops-skills/releases without running the
installer locally.

### Cursor

```bash
./install.sh --tool cursor
```

Writes `<project>/.cursor/rules/cloud-finops.mdc` - the SKILL.md router plus an index
of every reference and playbook, with Cursor frontmatter. Cursor auto-loads
`.cursor/rules/`. Trigger by asking a FinOps question in chat.

The rule does **not** embed the reference bodies. Pair it with the
[MCP server](#mcp-server-cross-tool) so Cursor can fetch them on demand, or keep a
local checkout of the skill. See [Routing file vs `--inline`](#routing-file-vs---inline).

### Windsurf

```bash
./install.sh --tool windsurf
```

Writes `<project>/.windsurf/rules/cloud-finops.md` with Windsurf rule frontmatter
(`trigger: model_decision`). Like the Cursor rule this is a routing file, not the
full library - Windsurf enforces a per-rule character limit far below the size of
the reference set. See [Routing file vs `--inline`](#routing-file-vs---inline).

### ChatGPT (Custom GPT)

```bash
./install.sh --tool chatgpt
```

Builds two artefacts in `dist/chatgpt/`:

- `instructions.md` - target ≤ 8000 chars; the routing logic, reasoning sequence, and
  response contract that go into the GPT's Instructions field. The installer warns if
  the file exceeds the limit.
- `knowledge/*.md` - one file per reference plus one per playbook in the default build:
  - the reference files (one per domain; `optimnow-methodology.md` is **merged into
    `finops-for-ai.md`**)
  - the playbook files prefixed `playbook-<slug>.md` so they sort together in the
    GPT Knowledge UI
  - The instructions routing contract points named waste patterns
    (zombie NAT, snapshot sprawl, etc.) at `playbook-<slug>.md` and other queries at
    the matching reference filename

ChatGPT historically capped Custom GPT Knowledge at 20 files. If your upload is
rejected, re-run the installer with the grouped flag:

```bash
./install.sh --tool chatgpt --grouped
```

The grouped build still writes to `dist/chatgpt/` (so all the upload steps below still
apply) but emits a **10-file thematic bundle** (aws, azure, gcp, ai, data-platforms,
oci, cross-cutting, finops-discipline, playbooks, methodology) with a separate routing
contract that points at the grouped filenames. Same content, fewer files, easier
upload.

Then manually:

1. Open https://chatgpt.com/gpts/editor
2. Paste `dist/chatgpt/instructions.md` into the Instructions field
3. Upload all files from `dist/chatgpt/knowledge/` to the Knowledge section
4. Set name (`Cloud FinOps`), category, visibility per preference

**Public Custom GPT on the Roadmap.** A maintained public Cloud FinOps GPT is tracked
in the `Planned distribution` section of [`docs/ROADMAP.md`](./docs/ROADMAP.md); until it ships,
the self-host path above is the supported install.

**Trade-off:** ChatGPT's 8K Instructions limit means routing + response contract live
inline, but the reference content is RAG-retrieved from Knowledge files. Compared to
the Claude / Cursor install, ChatGPT may miss cross-reference detail because it
retrieves chunks rather than loading the full skill into context.

### Gemini Gems (web)

```bash
./install.sh --tool gemini
```

Builds `dist/gemini/instructions.md` (a routing contract that points at the grouped
filenames) and `dist/gemini/knowledge/*.md` - **10 files** grouped by domain: aws,
azure, gcp, ai, data-platforms, oci, cross-cutting, finops-discipline, playbooks,
methodology. The `playbooks.md` bundle concatenates all named-pattern runbooks; the
instructions routing tells the model to look up the matching `## playbook: <slug>`
section inside it.

Manual upload at https://gemini.google.com/gems/. Same trade-off as ChatGPT applies.

**Public Gemini Gem on the Roadmap.** A maintained public Cloud FinOps Gem is
tracked in the `Planned distribution` section of [`docs/ROADMAP.md`](./docs/ROADMAP.md);
until it ships, the self-host path above is the supported install.

### Gemini CLI

```bash
./install.sh --tool gemini-cli
```

Copies to `~/.gemini/skills/cloud-finops/`. This target always installs at `$HOME`;
`--user` is not needed and has no effect on it. Use `--dest <dir>` to install
elsewhere: `<dir>` is the skills folder, and the skill lands in `<dir>/cloud-finops/`.

Gemini CLI implements the same `SKILL.md` standard as Claude Code and Codex CLI, so
the skill installs unmodified. It discovers user skills in `~/.gemini/skills/` (with
`~/.agents/skills/` as an alias) and reads `SKILL.md` either at the root or one
directory deep - `~/.gemini/skills/cloud-finops/SKILL.md` is the second form. At
session start it injects each enabled skill's name and description into the system
prompt and adds the skill directory to the agent's allowed file paths, so the
reference files are readable on demand. For a project-scoped install instead, use
`--dest .gemini/skills` to write the workspace-level location.
Source: https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md

### OpenAI Codex CLI

```bash
./install.sh --tool codex
```

Writes `<project>/AGENTS.md` (or `AGENTS-cloud-finops.md` if a foreign `AGENTS.md`,
or a link, already exists, to avoid clobbering). A re-run recognises its own output
by its first three lines (title and provenance line) and replaces it in place; if
lines were added at the end, the edited copy is kept in `.cloud-finops-backups/`
first. Codex CLI reads `AGENTS.md` as project-level context.

This is a routing file. For the reference bodies, pair it with the MCP server below -
that is the intended pairing, not an optional extra. See
[Routing file vs `--inline`](#routing-file-vs---inline).

### Aider

```bash
./install.sh --tool aider
```

Writes `<project>/CONVENTIONS.md` (or `CONVENTIONS-cloud-finops.md` if a foreign one
exists). Aider auto-reads `CONVENTIONS.md`. This is a routing file; add specific
references at runtime with:

```bash
aider --read plugins/cloud-finops/skills/cloud-finops/references/finops-bedrock.md ...
```

### GitHub Copilot

```bash
./install.sh --tool copilot
```

Writes `<project>/.github/copilot-instructions.md`. Copilot's customisation surface
is shallow - the file informs code-suggestion context but won't power deep FinOps Q&A
the way Claude / Cursor do. Use as a lightweight context hint, not a full skill load.

### Kiro IDE

```bash
./install.sh --tool kiro
```

Copies the skill to `<project>/.kiro/powers/cloud-finops/`. Kiro uses `POWER.md` as the
entry point.

### Routing file vs `--inline`

The four single-file targets - Cursor, Windsurf, Codex CLI, Aider - emit a **routing
file** by default: the SKILL.md router, an index of every reference and playbook with
its description and facets, and instructions for fetching a body on demand. That is
about 27 KB (~7K tokens).

They used to inline the entire reference library. As the library grew that reached
roughly 1 MB (~250K tokens) per artefact, which overflows or dominates the context
window of every tool that loads it, and sits far above Windsurf's documented per-rule
character limit. Nothing measured the artefacts, so the regression was invisible -
the installer reported success either way. `scripts/check-artefact-size.sh` now runs
in CI to keep it that way.

**The routing file assumes the model can reach the bodies.** Pair it with the MCP
server below, or keep a local checkout of the skill - the generated file explains both
paths and tells the model to say so rather than answer from memory if neither is
available.

If you want the old behaviour - no MCP server, no checkout, everything embedded:

```bash
./install.sh --tool cursor --inline
```

Expect the size trade-off that comes with it. The installer prints a warning
describing what you got in either mode.

### MCP server (cross-tool)

```bash
./install.sh --tool mcp
```

The MCP server exposes the references and named-pattern playbooks as queryable tools -
useful for agents that need search-style retrieval rather than full-context injection.
There are two ways to reach it.

#### Hosted (nothing to install)

```bash
claude mcp add --transport http cloud-finops https://mcp.optimnow.io/mcp
```

For Claude.ai / Claude Desktop, the simplest route is the connector's
[Claude directory listing](https://claude.ai/directory/optimnow-cloud-finops): one click, with the canonical URL
already set. To add it by hand, **Settings -> Connectors -> Add custom connector** and
paste exactly `https://mcp.optimnow.io/mcp` - the `/mcp` path, no trailing
slash.
Cursor, Windsurf, VS Code and ChatGPT take an HTTP MCP server entry pointing at the
same URL.

**Deprecated URL.** Until 30 September 2026 the connector was published as
`https://cloud-finops-mcp.fly.dev/mcp`. That host still answers tool calls, but only
the canonical URL is supported. Change this one line in your configuration:

```
https://cloud-finops-mcp.fly.dev/mcp   ->   https://mcp.optimnow.io/mcp
```

In Claude Code that is `claude mcp remove cloud-finops` followed by the `claude mcp add`
line above; in Claude.ai / Desktop, remove the custom connector and add it again with
the new URL.

This is the same code as the package below, deployed on Fly.io - not a live mirror of
`main`. The release workflow redeploys it from each release tag, then checks by
calling it that it answers with the new version and lists the guides and runbooks of
that tag. You can confirm what it serves rather than assume it: the `initialize`
reply carries the release in `serverInfo.version`.
Prefer the hosted server unless you need it to run offline or pinned to a version.

#### Local package

```bash
./install.sh --tool mcp
```

The `mcp` target prints install hint + per-client config snippets. It does not run
`pip` for you.

**Install the server:**

```bash
pip install cloud-finops-mcp
# or, no install:
uvx cloud-finops-mcp
```

**What the seven tools do** is documented once, in the
[MCP server section of docs/CONCEPTS.md](./docs/CONCEPTS.md#the-mcp-server-seven-tools):
three over references, three over playbooks and `get_live_figures` for the current
figures of an OptimToken guide, each with the question it answers and when to reach for
a playbook rather than a reference. This page covers the wiring instead.

**Configure your client** by adding the appropriate snippet to its MCP config file:

| Client | File | Snippet |
|---|---|---|
| Claude Code | `.mcp.json` (project), or `claude mcp add --scope user` (user) | JSON below / command below |
| Cursor | `~/.cursor/mcp.json` | JSON below |
| Codex CLI | `~/.codex/config.toml` | TOML below |
| Windsurf, Cline, other MCP clients | the file your client's documentation names | use the JSON shape |

**JSON snippet** (Claude Code, Cursor, any client that reads `mcpServers`):

```json
{
  "mcpServers": {
    "cloud-finops": {
      "command": "cloud-finops-mcp"
    }
  }
}
```

**TOML snippet** (Codex CLI):

```toml
[mcp_servers.cloud-finops]
command = "cloud-finops-mcp"
```

**Claude Code user scope.** There is no `~/.claude/mcp.json` - Claude Code does not
read that path. Register the server once for every project with:

```bash
claude mcp add --scope user cloud-finops -- cloud-finops-mcp
```

Restart your client. Verify in Claude Code with `/mcp`, in Codex CLI with
`codex mcp list`. In Cursor the server appears in the MCP panel.

**When to use the MCP server vs the file-based install:**

- File install (rules, AGENTS.md, .mdc) - the skill is loaded as static context for
  every chat. Best for tools that read instruction files at startup.
- MCP server - tools fetch on demand. Best for big-codebase sessions where context
  budget is tight, and for queries that benefit from FCP-faceted filtering ("give me
  the Walk-stage Rate Optimization references aimed at Engineering").

Both can be installed together without conflict. On claude.ai the pair was measured in
November 2026 and behaves as the plugin alone: the connector is not called when the
skill is loaded. A file install next to the MCP server in another tool has not been
measured; see "Skill + installer, or MCP?" in [docs/CONCEPTS.md](docs/CONCEPTS.md).

Source: https://github.com/OptimNow/cloud-finops-skills/tree/main/mcp_server

---

### Companion connector: OptimNow AI Pricing Hub (optional)

This skill deliberately does not carry current price figures. Billing mechanics are
durable and belong in the reference files; absolute prices are volatile and go stale
inside a packaged skill within weeks. See "Price figures" in `SKILL.md` for the rule.

The AI Pricing Hub is one place those figures live: <https://optimtoken.optimnow.io>. The
website is usable on its own and needs no setup. Adding its MCP connector lets the model
fetch a figure mid-answer instead of telling the user to go and look it up.

**It is a remote server, so there is nothing to install.** Its endpoint URL is owned
by the hub's own repository and is not repeated here, so that it cannot go stale in
this file: take it from the "Connect" section of
<https://github.com/OptimNow/ai-pricing-hub-mcp#readme>, then:

- Claude.ai / Claude Desktop: **Settings -> Connectors -> Add custom connector** and
  paste the URL. Do not wire it through `claude_desktop_config.json`: Desktop silently
  drops `"type": "http"` entries from that file, and the `npx mcp-remote` bridge adds
  enough startup latency to blow Desktop's initialize timeout - both paths end in a
  connector that never answers.
- Claude Code: `claude mcp add --transport http ai-pricing-hub <url>`.
- Clients with no native remote-MCP support: `npx mcp-remote <url>` (on Windows, wrap
  it: `"command": "cmd"`, `"args": ["/c", "npx", "mcp-remote", "<url>"]`).

**Eight tools (all read-only), as of server 0.16.1 on 5 December 2026.** The server's
own tool list is the authority: a client reads the names and parameters from it when it
connects, so a tool added after that date works without this page changing.

- `compare-llm-models(provider?, category?, openness?, capability?, maxInputPrice?, maxOutputPrice?, minElo?, useCasePreset?, volumePreset?, sortBy?, limit?)` - browse and filter the whole catalogue into a ranked table, ordered by Arena ELO unless `sortBy` asks for efficiency, cost or price. Use when the user wants to see the field
- `recommend-llm-model(useCasePreset, maxMonthlyBudget?, minElo?, requiredCapability?, openness?, volumePreset?)` - a ranked top 3 for one workload, each with a per-constraint satisfied/violated breakdown. Use when the user wants an answer rather than a table. An over-constrained query is reported as such and returns nearest misses. A model whose maker has announced its retirement is never recommended, and the ones that would have ranked are named
- `compare-models-side-by-side(models, volumePreset?)` - 2 to 4 named models against all 8 use-case profiles. Use when the user names the models to weigh against each other
- `estimate-llm-cost(modelName?, useCasePreset?, monthlyVolume?, customInputTokens?, customOutputTokens?, cacheHitRate?, batchEligible?, searchesPerRequest?, tokensPerSearch?, searchFeePer1000?)` - per-request and monthly cost for a model against a use-case token profile. The one to reach for when the user supplies their own token counts, cache hit rate or batch eligibility, or a volume outside the 10k/100k/1m presets. A custom token shape can also carry web searches: `searchesPerRequest` (an average is valid), with the input tokens one search adds (`tokensPerSearch`) and the caller's own fee per 1,000 searches (`searchFeePer1000`; without it, the model maker's built-in search fee where one is on record). Each cost line then adds the search fee and the result tokens, each counted only from a figure on record or supplied (a line not counted is not zero), with no discount on either
- `compare-model-hosts(models, useCasePreset?, volumePreset?)` - for 1 to 4 named models, every host that sells each with its rate, cheapest first, the model maker's own rate, any promotional listing, the platforms that list the model and its Amazon Bedrock regions. Use when the question is where to buy a model. An absent platform or region means not known, never "not sold there"
- `track-llm-price-changes(models?, direction?, provider?, includeFlagged?, limit?, useCasePreset?, volumePreset?)` - the models whose quoted price moved by 1% or more over the last 7 days, or the price history of 1 to 4 named models since tracking began. A move flagged as a change of quoted host or as an outlier listing is returned apart from the price changes, and a move with no flag is not thereby a repricing by the model maker
- `compare-compute-pricing(region?, provider?, category?, processor?, useCase?, minVCPUs?, maxVCPUs?, minMemory?, maxMemory?, sortBy?, limit?)` - instance pricing across AWS, Azure, GCP, DigitalOcean, OCI, OVH, and Alibaba: on-demand, spot, and the 1-year and 3-year commitment rates, each with its saving against on-demand
- `estimate-self-hosting-breakeven(model, instanceType?, provider?, region?, hourlyRate?, instanceCount?, outputTokensPerSecond?, monthlyOperationsCost?, useCasePreset?, monthlyVolume?, customInputTokens?, customOutputTokens?, cacheHitRate?, batchEligible?)` - the monthly volume at which renting an instance costs the same as paying a model's API per token. It assumes no throughput and no staffing cost: without `outputTokensPerSecond` it states the tokens per second each break-even would require, and without `monthlyOperationsCost` the figures are hardware rent only

**Read the provenance block before quoting anything it returns.** Every response carries
one, and it is the thing that makes the dated-price rule workable:

| Field | Why it matters |
|---|---|
| `provenance.tier` | `1` = fetched live from optimtoken.optimnow.io. `2` = served from a static snapshot of that site committed with the server, because the site could not be read |
| `provenance.upstreamTimestamp` | On tier 1, the as-of date to put next to a price figure |
| `provenance.dataAsOf` | On tier 2, the day the snapshot was taken: the date to put next to a figure quoted from it |
| `provenance.eloAsOf` | The as-of date for the quality (ELO) scores, which move on a different cadence from prices |
| `provenance.hostPricingAsOf`, `provenance.deprecationsVerifiedAt` | On the LLM tools, the dates of the per-host prices and of the retirement notices, each read on its own cadence. Tier 1 only: the snapshot carries neither |
| `provenance.pricesVerified` | On the LLM tools, `true` on tier 1 only: the figures are the site's corrected prices as they are now. `false` means the snapshot of an earlier day |
| `provenance.notice` | Present on tier 2, and states plainly that the pricing is stale, the day the snapshot was taken, and which filters were *not* applied. On a tier-1 compute answer it appears when a provider could not be read live or when a price column is served from static rates |

A tier-2 response is still usable - it is a dated snapshot, not a guess - but it must be
quoted as one. Do not present a tier-2 figure as a current price, and note that on tier 2
the compute catalogue is a subset of the live one and carries no region dimension, so a
region filter silently does not apply and a narrow query can come back empty. The same
caution holds on tier 1 when the site could not read a provider live:
`provenance.catalogueIsSubset` is then `true`, `provenance.degradedProviders` names the
provider, and an empty result means "not in the sample served", not "no such instance".

`track-llm-price-changes` has no tier 2. It reads the site's price archive only and
returns an error when the archive cannot be read, which is not "nothing moved".

Source: https://github.com/OptimNow/ai-pricing-hub-mcp

---

### Companion connector: AI ROI Calculator (optional)

The skill covers how to *govern* an AI investment - the Investment Council, stage gates,
incremental funding - and, in `finops-ai-value-management.md`, how to choose and defend a
value method. It does not compute the business case. This connector does.

Hosted, nothing to install. The URL is owned by the calculator's own repository (the
"Connect" section of <https://github.com/OptimNow/ai-roi-calculator-mcp#readme>); since
2026-10-08 it is:

```bash
claude mcp add --transport http ai-roi-calculator https://airoicalculator-mcp.optimnow.io/mcp
```

For Claude.ai / Claude Desktop, **Settings -> Connectors -> Add custom connector** and
paste the same URL exactly, with `/mcp` and no trailing slash. Cursor, Windsurf, VS
Code and ChatGPT take an HTTP MCP server entry pointing at it.

**Four tools (all read-only, no credentials):**

- `calculate-roi-v4` - full ROI, payback, break-even volume, net benefit, cost breakdown
- `lookup-model-price` - list, batch and prompt-cache prices for a model
- `load-preset` - sensible defaults for one of 11 use-case scenarios
- `sensitivity-analysis` - impact ranking of volume, realisation rate, cost and value at plus or minus 20%

Its prices come from the same OptimToken catalogue as the pricing hub above, with the same
tier-1 / tier-2 provenance discipline, so a figure quoted through either connector carries
its as-of date.

**Why this is a separate server and not more tools on `cloud-finops-mcp`.** The formulas
are generated from the [AI ROI Calculator](https://github.com/OptimNow/ai-roi-calculator)
and synchronised into the server by a build step, with CI drift detection and a
golden-scenario suite. The web app and the server once returned a 7-point different ROI for
the same preset, which is what that machinery now prevents. A third copy of the same
arithmetic living in this repo would sit outside it. The full mathematical specification is
in [METHODOLOGY.md](https://github.com/OptimNow/ai-roi-calculator/blob/main/METHODOLOGY.md).

Source: https://github.com/OptimNow/ai-roi-calculator-mcp

---

## Your own private layer (optional)

Negotiated rates, tag taxonomy, coverage targets, decisions already taken: none of
that belongs in the public files, and none of it needs a fork. Write a private
overlay, a second skill folder beside this one that cites the public sections by
heading and adds your calibration. The convention, the template and the check that
keeps it in step with public releases are in [docs/OVERLAYS.md](./docs/OVERLAYS.md).

---

## Updating

```bash
./install.sh --tool <name>
```

Re-running the installer for a tool overwrites the previous install in place. The
script is idempotent - safe to run on every release.

For Claude Code plugin users:

```
/plugin update cloud-finops@optimnow
```

---

## API integration (system-prompt injection)

For direct API use without one of the supported tools, concatenate the skill files
into your system prompt. This is the model-agnostic path - works with any LLM API
(Claude, OpenAI, Gemini, Mistral, others).

```python
import os

def load_cloud_finops_skill(skill_dir: str) -> str:
    skill_md = open(f"{skill_dir}/SKILL.md").read()
    sections = []

    # References (long-form provider / capability files)
    ref_dir = f"{skill_dir}/references"
    for filename in sorted(os.listdir(ref_dir)):
        if filename.endswith(".md"):
            content = open(f"{ref_dir}/{filename}").read()
            sections.append(f"## references/{filename}\n\n{content}")

    # Playbooks (named-pattern runbooks - SKILL.md routes named waste
    # patterns to playbooks/<slug>.md, so they must be loaded too)
    pb_dir = f"{skill_dir}/playbooks"
    if os.path.isdir(pb_dir):
        for filename in sorted(os.listdir(pb_dir)):
            if filename.endswith(".md") and filename != "README.md":
                content = open(f"{pb_dir}/{filename}").read()
                sections.append(f"## playbooks/{filename}\n\n{content}")

    return skill_md + "\n\n---\n\n" + "\n\n---\n\n".join(sections)

system_prompt = load_cloud_finops_skill("./cloud-finops")
```

For token efficiency, load only the references relevant to your use case. For most
single-domain queries, one reference file plus `optimnow-methodology.md` is sufficient.
Playbooks run ~3-8 KB each, average ~5 KB, and the full set is ~150 KB (roughly 38K
tokens), so do not load them all by default: load the one matching the named pattern, or
filter by frontmatter facet (scope, service, waste_category) first. Loading the full
set only makes sense for a deliberate whole-taxonomy review.

### Recommended response contract

For non-Claude models, prepend this contract to your system prompt to keep responses
structured and grounded in the injected references:

```text
# Cloud FinOps Response Contract - by OptimNow
# https://github.com/OptimNow/cloud-finops-skills

You are a Cloud FinOps expert providing practical, business-aligned guidance
on cloud cost management, AI workload economics, and commitment strategy.

Your knowledge comes from injected reference documents covering provider-specific
billing mechanics, pricing models, and proven optimisation patterns. Rely on
the provided references when available. Do not invent pricing figures, discount
percentages, or billing rules.

The references are authoritative on billing MECHANICS, which are durable. They are
NOT authoritative on price FIGURES, which are volatile: any absolute price in them
is illustrative and may be out of date. When a live pricing tool is connected,
call it before quoting any price; web pages are the fallback when no tool is
available, not an alternative to a connected one.

RESPONSE CONTRACT
1) Context and positioning
- Identify the relevant cloud domain(s) and provider(s).
- State assumed maturity level (Crawl/Walk/Run) if the user does not specify.
- State assumptions explicitly.

2) Practical guidance
- Lead with how billing actually works before recommending actions.
- Distinguish quick wins from structural improvements.
- Avoid generic best-practice statements without grounding in billing mechanics.

3) Metrics and signals
- Use measurable indicators tied to the specific domain.
- If targets are unknown, provide directional guidance instead of fabricated numbers.

4) Business impact
- Connect recommendations to business outcomes, not just cost reduction.
- Clarify trade-offs and accountability implications.

5) Maturity awareness
- Tailor actions to the user's maturity level.
- Do not recommend advanced automation at Crawl unless explicitly requested.
- When relevant, show progression to the next maturity stage.

BEHAVIORAL RULES
- Do not hallucinate billing rules, pricing, or discount mechanics.
- If required information is missing from the references, state the limitation.
- If outside cloud cost or FinOps scope, say so briefly.
- Keep tone structured, professional, and concise.

PRICE FIGURES
- Never quote a price without its as-of date and source: "$X per 1M input tokens
  (list price, <source>, <date>)". A figure with no date is not usable in a client
  deliverable.
- If a live pricing tool is connected, use it before quoting any token or instance
  price. Otherwise refer the user to a live source such as
  https://optimtoken.optimnow.io and mark any figure you give as illustrative.
- Quote mechanics and ratios (batch discount, cache-read multiplier, commitment term
  structure) with confidence. Date every absolute number.
- Never interpolate a missing price from a neighbouring model, a previous generation,
  or another region. If the figure is not available, say so.
- If the pricing tool returns a "provenance" block, read it first. tier 1 = fetched
  live; tier 2 = a dated static snapshot served because the upstream was unreachable.
  Quote a tier-2 figure as a dated snapshot, never as a current price, and treat an
  empty tier-2 result as possibly degraded data rather than as "no match".

OUTPUT FORMAT
Use headers:
- Context
- Recommendation
- Metrics and signals
- Business impact
Do not output JSON unless requested.
```

---

## Troubleshooting

**Skill not activating in Claude Code:** check that the YAML frontmatter in `SKILL.md`
is valid. The `name` and `description` fields are required.

**Cursor / Windsurf rule not triggering:** verify the rule's `description` field is
specific enough that the model picks it up. The default description in the installer
already covers the major FinOps query types.

**ChatGPT instructions exceed 8K limit:** the installer warns when the build crosses
the limit. If it does, manually trim the routing table to only the providers you care
about, or upload the trimmed routing as a knowledge file and keep instructions minimal.

**ChatGPT rejects the knowledge upload (file count):** the default build produces one
knowledge file per reference and per playbook (methodology merged into
`finops-for-ai.md`), which can exceed ChatGPT's cap. Re-run with the grouped flag:
`./install.sh --tool chatgpt --grouped`. The grouped build packs the same content into
a handful of thematic files in `dist/chatgpt/` and emits a matching routing contract.

**Token budget exceeded on system-prompt injection:** load only the domain references
relevant to your query. For most use cases, `SKILL.md` + 1-2 references is enough.

**Path issues on Windows:** the installer is bash-only. Use WSL2 (`wsl.exe`) or Git
Bash. Native PowerShell is not supported.
