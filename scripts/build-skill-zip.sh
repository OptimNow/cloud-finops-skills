#!/usr/bin/env bash
#
# build-skill-zip.sh - build the skill zip attached to each GitHub Release.
#
# The zip is what a user uploads into Claude Desktop or claude.ai (Settings ->
# Skills -> Upload). It holds the whole library with `cloud-finops/...` at its
# root: the plugin's skill folder, the references the plugin leaves out
# (library/references/) and the Kiro entry point (kiro/POWER.md).
#
# Until December 2026 the release workflows zipped the plugin's skill folder as
# it stood. That folder is now a bounded edition (the Claude directory stops
# publishing a plugin above about 2 MiB, see docs/DESIGN.md, "Claude directory
# listing"), so zipping it alone would have shipped a release asset short of
# twelve references without anything failing. The library is assembled by
# install.sh, the one place that knows how; this script calls it and then checks
# the result file by file, so the two release workflows and CI build the zip the
# same way and a missing file fails before a tag exists.
#
# Usage:
#   ./scripts/build-skill-zip.sh <output.zip>   Build, verify, write the zip.
#   ./scripts/build-skill-zip.sh --check        Build and verify; write nothing.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

if [[ $# -ne 1 ]]; then
  echo "usage: $0 <output.zip> | --check" >&2
  exit 2
fi
OUT="$1"

SKILL_DIR="plugins/cloud-finops/skills/cloud-finops"
LIB_DIR="library/references"
POWER="kiro/POWER.md"

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

bash install.sh --tool claude-projects --dest "$WORK" >/dev/null
ZIP="$WORK/dist/claude-projects/cloud-finops.zip"
if [[ ! -s "$ZIP" ]]; then
  echo "ERROR: install.sh --tool claude-projects built no zip." >&2
  exit 1
fi

# Every file of the three sources, once, under cloud-finops/. Nothing else.
python3 - "$ZIP" "$SKILL_DIR" "$LIB_DIR" "$POWER" <<'PY'
import sys
import zipfile
from pathlib import Path

zip_path, skill_dir, lib_dir, power = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
EXCLUDED = {".claude", ".backups", ".git"}

expected = set()
for path in skill_dir.rglob("*"):
    if path.is_file() and not EXCLUDED.intersection(path.relative_to(skill_dir).parts):
        expected.add("cloud-finops/" + path.relative_to(skill_dir).as_posix())
library = sorted(lib_dir.glob("*.md"))
if not library:
    sys.exit(f"ERROR: no reference found under {lib_dir}.")
for path in library:
    expected.add("cloud-finops/references/" + path.name)
if not power.is_file():
    sys.exit(f"ERROR: {power} is missing.")
expected.add("cloud-finops/POWER.md")

with zipfile.ZipFile(zip_path) as archive:
    names = archive.namelist()
    broken = archive.testzip()
if broken:
    sys.exit(f"ERROR: the zip is corrupt at {broken}.")

problems = []
if len(names) != len(set(names)):
    problems.append("an entry appears twice")
missing = sorted(expected - set(names))
extra = sorted(set(names) - expected)
if missing:
    problems.append(f"{len(missing)} file(s) missing, for example {missing[:3]}")
if extra:
    problems.append(f"{len(extra)} unexpected entr(ies), for example {extra[:3]}")
if problems:
    sys.exit("ERROR: the skill zip is not the whole library: " + "; ".join(problems) + ".")
print(f"OK: skill zip holds the whole library ({len(names)} files, {len(library)} from {lib_dir}).")
PY

if [[ "$OUT" == "--check" ]]; then
  exit 0
fi
cp "$ZIP" "$OUT"
echo "Wrote $OUT"
