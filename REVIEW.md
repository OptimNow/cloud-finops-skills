# Review instructions

Rules for reviews of this repository. Project context is in `CLAUDE.md`.

## Scope

Review code and supply-chain files: `mcp_server/`, `scripts/`, `install.sh`,
`.github/workflows/`, `Dockerfile`, `fly.toml`, `.dockerignore`, `server.json`,
`glama.json`, the two `.claude-plugin/` manifests and `.claude/`. Do not report on
the prose of reference, playbook, skill or documentation markdown.

## What Important means here

Reserve Important for a finding that describes one of:

- a plausible exploit of the MCP server or the installer: caller input reaching a
  file path, a command, a URL or a regular expression unchecked;
- a data exposure: a tool output, an error message or a log line carrying host
  paths, environment values, tokens, or the content of a private or git-ignored file;
- a wrong figure or calculation in a tool output, or a figure relayed without its
  date and source;
- a release-chain step that could publish something other than the tagged commit,
  or publish without the maintainer's approval.

Style, naming and refactoring suggestions are Nit at most. Report at most five Nits.

## Always check

- Every MCP tool argument is validated before use; a name never becomes a file path
  without being matched against the catalogue.
- `get_live_figures` relays a fetched file only when it is numbers and short labels.
  A change that widens what passes is Important.
- Outbound requests: host fixed in code, timeout set, redirects and response size
  bounded, no URL built from caller input.
- No formula, rate or price copied from a companion tool: route, do not copy.
- Every published dependency keeps an upper bound; every GitHub Action is pinned to
  a commit hash.
- No file from `pipeline/` or another git-ignored area enters the tracked tree; no
  secret-shaped string in the diff.
- Workflows: no untrusted text (pull request title, body, branch name) inside a
  `run:` line; permissions stay minimal.
- A guard script that changes still fails on the case it was written for.
- A change to a tool's name, description, parameters or output is matched in
  `docs/CONCEPTS.md`, `mcp_server/README.md` and the server's `instructions` string.

## Evidence

A behaviour claim needs a `file:line` citation, not an inference from a name.

## Do not report

- What CI already enforces: ruff, the drift checks, the style check.
- Recorded fixtures under `scripts/fixtures/` and `mcp_server/tests/fixtures/`,
  except for secrets.
