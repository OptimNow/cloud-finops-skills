#!/usr/bin/env bash
#
# check-installer-safety.sh - hold install.sh to its writing rules.
#
# The installer writes into the user's project and home folders, and is run
# straight from main by the documented one-liner. This check runs it against
# scratch folders and fails when one of its rules stops holding:
#
#   - every file is renamed into place, and a symbolic link at a target or at a
#     folder below the destination is refused, never followed or replaced;
#   - a file or folder that is not provably the installer's own is kept as a
#     dated backup before it is replaced, and a re-run over its own output
#     keeps no backup;
#   - AGENTS.md (and the other shared names) that is not the installer's is
#     left alone and the build goes to the suffixed name;
#   - --dest with targets that read it differently is refused;
#   - the library comes from the installer's own checkout, a folder named with
#     --source, or the official repository, never from the current folder;
#   - every Python call runs in isolated mode (-I);
#   - nothing staged is left behind when a run stops.
#
# Needs no network: the one case that would clone uses a stand-in git.
#
# Usage: ./scripts/check-installer-safety.sh
set -uo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INSTALLER="$REPO_ROOT/install.sh"

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

failures=0
pass() { printf 'ok   %s\n' "$1"; }
fail() { printf 'FAIL %s\n' "$1" >&2; failures=$((failures + 1)); }
check() {   # check <description> <command...>: pass when the command succeeds
  local what="$1"; shift
  if "$@"; then pass "$what"; else fail "$what"; fi
}

# A fresh folder for one case.
n=0
fresh() {
  n=$((n + 1))
  CASE="$WORK/case$n"
  mkdir -p "$CASE/proj" "$CASE/home"
}

# Run the installer as a file from the repository, with a scratch HOME.
# Output in $CASE/out; the exit status is the installer's.
run() {
  (cd "$CASE" && HOME="$CASE/home" NO_COLOR=1 bash "$INSTALLER" "$@") >"$CASE/out" 2>&1
}

no_staging_left() {
  [[ -z "$(find "$CASE" -name '*.tmp.*' -print -quit)" ]]
}

backups_in() {   # count the entries of the backup folder $1
  if [[ -d "$1" ]]; then find "$1" -mindepth 1 -maxdepth 1 | wc -l | tr -d ' '; else echo 0; fi
}

# ---- 1. Python runs in isolated mode -----------------------------------------
# Every line that starts Python (not a comment, a `command -v` probe or a
# message) passes -I.
bad_python="$(grep -nE '(^|[[:space:](;&|])python[0-9.]*([[:space:]]|$)' "$INSTALLER" \
  | grep -vE '^[0-9]+:[[:space:]]*#' \
  | grep -vE 'command -v python' \
  | grep -vE '(err|warn|info|dim|echo|printf) "[^"]*python' \
  | grep -vE 'python[0-9.]* -I( |$)' || true)"
if [[ -z "$bad_python" ]]; then
  pass "every Python call in install.sh passes -I"
else
  fail "a Python call in install.sh runs without -I:"
  printf '       %s\n' "$bad_python" >&2
fi

# ---- 2. A link at a file target is refused -----------------------------------
fresh
printf 'keep\n' > "$CASE/outside.txt"
mkdir -p "$CASE/proj/.cursor/rules"
ln -s "$CASE/outside.txt" "$CASE/proj/.cursor/rules/cloud-finops.mdc"
run --tool cursor --dest "$CASE/proj"; status=$?
check "a link at the Cursor rule stops the run" test "$status" -ne 0
check "  and the file it points to is unchanged" grep -qx keep "$CASE/outside.txt"
check "  and the link is left as it was" test -L "$CASE/proj/.cursor/rules/cloud-finops.mdc"

# ---- 3. A dangling link at AGENTS.md is not written through -------------------
fresh
ln -s "$CASE/nowhere.txt" "$CASE/proj/AGENTS.md"
run --tool codex --dest "$CASE/proj"; status=$?
check "a dangling link at AGENTS.md: the run completes" test "$status" -eq 0
check "  and nothing is created where the link points" test ! -e "$CASE/nowhere.txt"
check "  and the build goes to AGENTS-cloud-finops.md" test -f "$CASE/proj/AGENTS-cloud-finops.md"

# ---- 4. A linked folder below the destination is refused ---------------------
fresh
mkdir -p "$CASE/elsewhere"
ln -s "$CASE/elsewhere" "$CASE/proj/.cursor"
run --tool cursor --dest "$CASE/proj"; status=$?
check "a link at .cursor/ stops the run" test "$status" -ne 0
check "  and nothing is written where it points" test -z "$(ls -A "$CASE/elsewhere")"

# ---- 5. A linked folder target is refused -------------------------------------
fresh
mkdir -p "$CASE/elsewhere" "$CASE/proj/.kiro/powers"
printf 'mine\n' > "$CASE/elsewhere/note.txt"
ln -s "$CASE/elsewhere" "$CASE/proj/.kiro/powers/cloud-finops"
run --tool kiro --dest "$CASE/proj"; status=$?
check "a link at the Kiro power folder stops the run" test "$status" -ne 0
check "  and the folder it points to is untouched" test "$(ls -A "$CASE/elsewhere")" = note.txt
check "  and no staging folder is left" no_staging_left

# ---- 6. A folder that is not the installer's is kept as a backup --------------
fresh
mkdir -p "$CASE/proj/.kiro/powers/cloud-finops"
printf 'mine\n' > "$CASE/proj/.kiro/powers/cloud-finops/note.txt"
run --tool kiro --dest "$CASE/proj"; status=$?
bdir="$CASE/proj/.kiro/powers/.cloud-finops-backups"
check "a foreign Kiro folder: the run completes" test "$status" -eq 0
check "  and the new folder holds POWER.md and the marker" \
  test -f "$CASE/proj/.kiro/powers/cloud-finops/POWER.md" -a -f "$CASE/proj/.kiro/powers/cloud-finops/.cloud-finops-install"
check "  and the old folder is in a dated backup" \
  bash -c 'grep -qx mine "$1"/cloud-finops-*/note.txt' _ "$bdir"
check "  and the run says so" grep -q "Kept a backup" "$CASE/out"
before="$(backups_in "$bdir")"
run --tool kiro --dest "$CASE/proj"
check "a re-run over its own folder keeps no new backup" test "$(backups_in "$bdir")" = "$before"
check "  and no staging folder is left" no_staging_left

# ---- 7. A foreign file at a rule path is kept as a backup ----------------------
fresh
mkdir -p "$CASE/proj/.cursor/rules"
printf 'my own rule\n' > "$CASE/proj/.cursor/rules/cloud-finops.mdc"
run --tool cursor --dest "$CASE/proj"; status=$?
bdir="$CASE/proj/.cursor/rules/.cloud-finops-backups"
check "a foreign Cursor rule: the run completes" test "$status" -eq 0
check "  and the old file is in a dated backup" \
  bash -c 'grep -qx "my own rule" "$1"/cloud-finops.mdc-*' _ "$bdir"
check "  and the rule now holds the generated frontmatter" \
  test "$(head -n 1 "$CASE/proj/.cursor/rules/cloud-finops.mdc")" = "---"
before="$(backups_in "$bdir")"
run --tool cursor --dest "$CASE/proj"
check "a re-run over its own rule keeps no new backup" test "$(backups_in "$bdir")" = "$before"

# ---- 8. AGENTS.md: foreign left alone, edited kept as a backup ----------------
fresh
printf '# My agents file\n\nMine.\n' > "$CASE/proj/AGENTS.md"
run --tool codex --dest "$CASE/proj"
check "a foreign AGENTS.md is left as it was" grep -qx "Mine." "$CASE/proj/AGENTS.md"
check "  and the build goes to AGENTS-cloud-finops.md" test -f "$CASE/proj/AGENTS-cloud-finops.md"
cp "$CASE/proj/AGENTS-cloud-finops.md" "$CASE/proj/AGENTS.md"
printf '\nMy addition.\n' >> "$CASE/proj/AGENTS.md"
run --tool codex --dest "$CASE/proj"
check "an AGENTS.md the installer wrote, then edited, is updated in place" \
  cmp -s "$CASE/proj/AGENTS.md" "$CASE/proj/AGENTS-cloud-finops.md"
check "  and the edited copy is in a dated backup" \
  bash -c 'grep -qx "My addition." "$1"/.cloud-finops-backups/AGENTS.md-*' _ "$CASE/proj"
fresh
run --tool codex --dest "$CASE/proj"
run --tool codex --dest "$CASE/proj"
check "a re-run over its own AGENTS.md keeps no backup" test ! -e "$CASE/proj/.cloud-finops-backups"
check "  and writes no suffixed file" test ! -e "$CASE/proj/AGENTS-cloud-finops.md"

# ---- 9. A link at the ChatGPT knowledge folder is refused ----------------------
fresh
mkdir -p "$CASE/kdir" "$CASE/proj/dist/chatgpt"
ln -s "$CASE/kdir" "$CASE/proj/dist/chatgpt/knowledge"
run --tool chatgpt --dest "$CASE/proj"; status=$?
check "a link at dist/chatgpt/knowledge stops the run" test "$status" -ne 0
check "  and nothing is written where it points" test -z "$(ls -A "$CASE/kdir")"
check "  and no staging folder is left" no_staging_left

# ---- 9b. A run that stops halfway leaves nothing staged ------------------------
# A source with one reference missing makes the grouped build stop after its
# knowledge folder is staged; the exit trap must remove that folder, and the
# previous build must be left in place.
fresh
mkdir -p "$CASE/src"
cp -R "$REPO_ROOT/plugins" "$REPO_ROOT/library" "$REPO_ROOT/kiro" "$CASE/src/"
run --tool chatgpt --grouped --dest "$CASE/proj"
cp -R "$CASE/proj/dist/chatgpt/knowledge" "$CASE/knowledge-before"
rm -f "$CASE/src/library/references/finops-oci.md" "$CASE/src/plugins/cloud-finops/skills/cloud-finops/references/finops-oci.md"
run --tool chatgpt --grouped --dest "$CASE/proj" --source "$CASE/src"; status=$?
check "a build that fails halfway stops the run" test "$status" -ne 0
check "  and leaves no staging folder" no_staging_left
check "  and leaves the previous build in place" diff -r "$CASE/knowledge-before" "$CASE/proj/dist/chatgpt/knowledge"

# ---- 10. --dest with targets that read it differently is refused --------------
fresh
run --tool all --dest "$CASE/proj"; status=$?
check "--tool all with --dest stops the run" test "$status" -ne 0
check "  before anything is written" test -z "$(ls -A "$CASE/proj")"
fresh
run --tool claude-code --dest "$CASE/proj"; status=$?
check "--tool claude-code with --dest installs into <dest>/cloud-finops" \
  test "$status" -eq 0 -a -f "$CASE/proj/cloud-finops/SKILL.md"

# ---- 11. The source ------------------------------------------------------------
# A piped run from a folder that holds a copy of the library must not take that
# folder: with no --source it goes to clone, here a stand-in git that records
# its call and fails.
fresh
mkdir -p "$CASE/proj/plugins/cloud-finops/skills/cloud-finops" "$CASE/bin"
printf -- '---\nname: cloud-finops\n---\n' > "$CASE/proj/plugins/cloud-finops/skills/cloud-finops/SKILL.md"
cat > "$CASE/bin/git" <<'EOF'
#!/usr/bin/env bash
printf '%s\n' "$*" >> "$(dirname "$0")/git-calls"
exit 1
EOF
chmod +x "$CASE/bin/git"
(cd "$CASE/proj" && PATH="$CASE/bin:$PATH" HOME="$CASE/home" NO_COLOR=1 \
  bash -s -- --tool cursor --dry-run < "$INSTALLER") >"$CASE/out" 2>&1
check "a piped run does not install from the current folder" \
  bash -c '! grep -q "Installing from" "$1"' _ "$CASE/out"
check "  and goes to clone the official repository" \
  grep -q "clone .*github.com/OptimNow/cloud-finops-skills" "$CASE/bin/git-calls"
(cd "$CASE/proj" && HOME="$CASE/home" NO_COLOR=1 \
  bash -s -- --tool cursor --dest "$CASE/out-src" --source "$REPO_ROOT" < "$INSTALLER") >"$CASE/out" 2>&1
status=$?
check "a piped run with --source installs from that folder" \
  bash -c '[ "$1" -eq 0 ] && grep -qF "Installing from the folder named by --source: $2" "$3"' \
  _ "$status" "$REPO_ROOT" "$CASE/out"
check "  and writes the rule" test -f "$CASE/out-src/.cursor/rules/cloud-finops.mdc"
run --tool cursor --dest "$CASE/out-file"
check "a run as a file installs from its own checkout" \
  grep -qF "Installing from the checkout this script runs from: $REPO_ROOT" "$CASE/out"

echo
if (( failures > 0 )); then
  echo "FAIL: $failures installer safety check(s) failed. See install.sh, \"writing into the destination\"." >&2
  exit 1
fi
echo "OK: the installer keeps its writing rules."
