#!/usr/bin/env bash
#
# check-doc-follows-change.sh - a change to how the repository runs carries its
# documentation in the same pull request.
#
# CLAUDE.md already says where a new decision goes (the matching section of
# docs/DESIGN.md). It did not say when, and between 10 and 12 November 2026 the
# maintainer had to ask four times for CLAUDE.md to be brought up to date with
# what a session had changed, the release chain's new deploy job among them. A
# rule that is not applied unasked becomes a check (docs/DESIGN.md, "Lessons
# learned", entry of 2026-12-07).
#
# A pull request that edits a workflow (.github/workflows/*.yml) or a guard
# script (scripts/check-*.sh, scripts/check-*.py) must also edit CLAUDE.md or
# docs/DESIGN.md. A change that needs no documentation (an action pinned to a
# newer version, a typo, a message reworded) says so with one line in the pull
# request description:
#
#     no-doc: <reason>
#
# Allowlists (scripts/check-*-allow.txt) are content work and do not count.
#
# Usage:
#   ./scripts/check-doc-follows-change.sh [BASE]
#     BASE defaults to origin/main. The committed changes of HEAD against BASE
#     are read (BASE...HEAD when the two share history, BASE..HEAD otherwise);
#     uncommitted changes are not.
#   PR_BODY  environment variable holding the pull request description; the
#            doc-follows-change workflow sets it.
#
# Exit 1 when a workflow or guard changed without CLAUDE.md or docs/DESIGN.md
# and without a no-doc line; 0 otherwise.
set -euo pipefail

BASE="${1:-origin/main}"

if git merge-base "$BASE" HEAD >/dev/null 2>&1; then
  changed="$(git diff --name-only "$BASE"...HEAD)"
else
  changed="$(git diff --name-only "$BASE" HEAD)"
fi

triggers="$(printf '%s\n' "$changed" \
  | grep -E '^(\.github/workflows/[^/]+\.ya?ml|scripts/check-[^/]+\.(sh|py))$' || true)"

if [ -z "$triggers" ]; then
  echo "ok: no workflow or guard script changed"
  exit 0
fi

if printf '%s\n' "$changed" | grep -qxE 'CLAUDE\.md|docs/DESIGN\.md'; then
  echo "ok: the workflow or guard change also edits CLAUDE.md or docs/DESIGN.md"
  exit 0
fi

reason="$(printf '%s\n' "${PR_BODY:-}" | tr -d '\r' \
  | sed -n 's/^[[:space:]]*no-doc:[[:space:]]*//p' | head -n 1)"

if [ -n "$reason" ]; then
  echo "ok: no documentation needed, per the description: $reason"
  exit 0
fi

msg="A workflow or guard script changed, but neither CLAUDE.md nor docs/DESIGN.md did."
if [ "${GITHUB_ACTIONS:-}" = "true" ]; then
  echo "::error::$msg"
fi
echo "FAIL: $msg"
echo "Changed:"
printf '  %s\n' $triggers
echo "Write the decision in the matching section of docs/DESIGN.md (in CLAUDE.md only"
echo "if every session needs it), or add one line 'no-doc: <reason>' to the pull"
echo "request description."
exit 1
