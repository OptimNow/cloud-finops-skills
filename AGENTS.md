# AGENTS.md

This file is the project context entry point for **Codex CLI** (and other agents
that read `AGENTS.md` from the project root). For deeper conventions and
contributor rules, see [CLAUDE.md](./CLAUDE.md) - the two files share the same
project context, this one is just shorter.

---

## What this repo is

A structured, model-agnostic FinOps knowledge skill for AI agents. The
`plugins/cloud-finops/skills/cloud-finops/` folder contains reference files that give any LLM accurate
Cloud FinOps expertise - Claude, GPT, Gemini, Codex, or any
MCP-compatible agent.

- **SKILL.md** - entry point for Claude Code and generic agents
- **POWER.md** - entry point for Kiro IDE (same references, different format)
- **AGENTS.md** - entry point for Codex CLI (this file)
- **references/** - domain-specific content files (billing mechanics, pricing,
  optimisation patterns)
- **INSTALLATION.md** - cross-tool installer covering 12 tool integrations, plus
  a model-agnostic response contract for non-Claude models

All entry points route to the same reference files. No content is duplicated.

---

## Repository structure

```
cloud-finops-skills/
├── AGENTS.md              <- You are here (Codex CLI entry point)
├── CLAUDE.md              <- Claude Code project context
├── README.md              <- Public-facing documentation
├── INSTALLATION.md        <- Cross-tool installer + response contract
├── LICENSE.md             <- CC BY-SA 4.0
├── install.sh             <- One-liner installer script
├── llms.txt               <- llms.txt index for cross-agent discovery
├── assets/                <- Installation-guide screenshots + social preview
├── docs/ROADMAP.md        <- Deliberately-deferred work + trigger to revisit
├── kiro/POWER.md          <- Kiro IDE entry point (same body as SKILL.md)
├── library/references/    <- References the Claude plugin does not bundle (its folder
│                             is capped at 2,000,000 bytes); the connector, the
│                             package and install.sh serve them like the others
├── plugins/cloud-finops/  <- The Claude plugin folder: manifest, README and the
│                             skills, nothing else (the directory scans only this)
├── plugins/cloud-finops/skills/cloud-finops/   <- The skill (this is what gets installed)
│   ├── SKILL.md           <- Entry point + domain router
│   └── references/        <- reference files, all with YAML FCP frontmatter
└── pipeline/              <- Content update pipeline (gitignored, private)
```

For the full directory listing of the reference files and the pipeline
sub-modules, see docs/STRUCTURE.md.

---

## Content update pipeline

Since 28 November 2026 one circuit does the watching and one does the applying.
A weekly digest routine (a private Claude cloud routine, outside this repository)
reads the sources every Saturday, confirms each item on the provider's own page
and writes a digest with at most eight items to act on, each naming the file and
section it belongs in. The `pipeline/` folder on the maintainer's laptop takes
that digest and applies the chosen items: `run_digest.py` queues them,
`verify_applied.py` checks the applied diff for a date or figure neither the
digest nor the file supports. Both read one source list, kept in the routine's
Drive folder. `pipeline/` is gitignored and not part of the public distribution.

Until 28 November 2026 the pipeline also ran its own scan and opened a public
"Content update" issue. It no longer opens anything: the repository is public, so
a GitHub trail is created by hand and holds approved items only. The scan itself
runs in silent mode for about four weeks as the measurement of whether it still
earns its place; see "Content update pipeline" and the 2026-11-28 entry under
"Lessons learned" in [docs/DESIGN.md](./docs/DESIGN.md).

The pipeline is human-in-the-loop: nothing is changed automatically. Every
proposed update goes through review (list, preview diffs, approve/reject) before
touching any reference file.

---

## Model compatibility

The skill files are plain markdown - any LLM can read them. What differs across
models is how well they follow the structure and avoid hallucinating billing
rules.

- **Claude Code, claude.ai, Claude Desktop** - read SKILL.md natively
- **Codex CLI** - reads this AGENTS.md as project context
- **Kiro IDE** - reads POWER.md natively
- **GPT, Gemini, other models** - inject the reference files as context and add
  the response contract from INSTALLATION.md ("API integration / Recommended
  response contract" section) to the system prompt

The response contract ensures consistent output structure (Context,
Recommendation, Metrics, Business impact) and prevents models from inventing
pricing figures or discount mechanics.

---

## How to contribute

For the full contributor guide (how to add a new reference file, FCP
frontmatter convention, content rules, PR checklist), see
[docs/DESIGN.md](./docs/DESIGN.md), which holds the sections moved out of
[CLAUDE.md](./CLAUDE.md); deliberately-deferred work and the trigger to revisit
each item live in [docs/ROADMAP.md](./docs/ROADMAP.md). The contributor process
is shared regardless of which agent surface you use.

Quick rules:
- Use straight dashes (`-`), never em dashes
- Use British spelling for public-facing content (optimisation, organisation,
  behaviour). Product/framework names keep their official spelling.
- All reference files carry YAML FCP frontmatter mapping the file to the FinOps
  Framework Capability it serves
- Do NOT bump versions in content PRs. Version bumps (`plugins/cloud-finops/.claude-plugin/plugin.json`
  + `marketplace.json` `metadata.version` + `mcp_server/pyproject.toml` +
  `server.json`, which carries the version twice, all together) happen only in a
  dedicated release PR, because every `plugin.json` bump reaching main triggers a
  PyPI publish. See docs/DESIGN.md, "How to add a new reference file", step 6
  (the release-train rule).

---

## License

All content is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Credit OptimNow as the original author.
