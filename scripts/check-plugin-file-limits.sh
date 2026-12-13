#!/usr/bin/env bash
#
# check-plugin-file-limits.sh - keep the Claude plugin folder inside the
# directory's per-file and file-count limits, and under a ceiling on its total
# size.
#
# The plugin folder is plugins/cloud-finops/ (it holds .claude-plugin/plugin.json),
# and the directory scans every file under it on each commit it picks up from
# `main`. Two of its checks do not block a submission but put every new version
# on hold for a reviewer, which is what would stop the regular content
# releases from auto-publishing:
#
#   - any file that is not an image or a font over 256 KiB;
#   - more than 512 files in the plugin folder.
#
# Source: https://claude.com/docs/plugins/pre-submission-checklist, "Files in
# the plugin folder", read on 2026-09-30. The count ceiling here is 480, not
# 512, so a content batch that adds a few playbooks fails in CI with room to
# spare rather than tripping the hold on the directory side first.
#
# What counts as an image or a font follows the checklist's own list (PNG, JPEG,
# GIF, WebP images; font files). SVG is listed there as a text file, so it is
# NOT exempt here and must stay under the ceiling like any other text.
#
# The file that used to trip the size check, llms-full.txt (~1.2 MB), is no
# longer committed: scripts/build-llms-full.sh builds it in the release
# workflows and it ships as a GitHub Release asset.
#
# A third limit, on the total size of the folder, fails the check since
# 12 December 2026. From 16 November 2026 the directory held every new version
# with "Files the policy review couldn't cover" ("didn't read some of its
# files, for example because they're too large or there are too many"), while
# the folder had 106 files, none over 62 KB. No page of Anthropic's
# documentation gives a total size. The first held commit (d1eaf17, PR 378)
# took the folder to 2,109,903 bytes; the commit before it, at 2,080,926 bytes,
# went live. So the limit, 2 MiB (2,097,152 bytes), is inferred from one
# crossing, not read anywhere.
#
# The ceiling here is 2,000,000 bytes, about 97,000 under that limit, so a
# measuring difference on the directory's side does not put a release on hold.
# Above 1,900,000 bytes the check warns and names the largest files: that is
# the moment to move the next reference out, before a content PR is blocked.
# Over the ceiling it fails. The fix is never to raise the ceiling: the plugin
# is a bounded edition of the library, and the reference that matters least to
# a first answer moves to library/references/, where the hosted connector, the
# PyPI package and install.sh still serve it. The order in which references
# leave is in docs/DESIGN.md, "Claude directory listing".
#
# The total counts the files as git stores them (LF line endings), which is
# what the directory reads from GitHub; a Windows checkout with CRLF line
# endings reads larger on disk.
#
# Usage: ./scripts/check-plugin-file-limits.sh
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

PLUGIN_DIR="plugins/cloud-finops"
MAX_FILE_BYTES=262144   # 256 KiB, the directory's per-file ceiling
MAX_FILES=480           # directory holds a version above 512; fail early
MAX_TOTAL_BYTES=2000000    # fails above; the inferred limit is 2 MiB (see header)
WARN_TOTAL_BYTES=1900000   # warns above: time to move the next reference out

errors=0
count=0
while IFS= read -r -d '' path; do
  count=$((count + 1))
  # A path that is tracked but absent on disk (a deletion staged but the
  # check run before commit) has no size to measure; skip it.
  [[ -f "$path" ]] || continue
  ext="${path##*.}"
  ext="$(printf '%s' "$ext" | tr '[:upper:]' '[:lower:]')"
  case "$ext" in
    png|jpg|jpeg|gif|webp|ttf|otf|woff|woff2|eot)
      continue
      ;;
  esac
  size="$(wc -c < "$path" | tr -d '[:space:]')"
  if (( size > MAX_FILE_BYTES )); then
    echo "TOO BIG: $path is $size bytes (ceiling $MAX_FILE_BYTES); the directory holds every version carrying it for a reviewer" >&2
    errors=$((errors + 1))
  fi
done < <(git ls-files -z -- "$PLUGIN_DIR")

if (( count > MAX_FILES )); then
  echo "TOO MANY: $count tracked files (ceiling $MAX_FILES; the directory holds a version above 512)" >&2
  errors=$((errors + 1))
fi

# Total size, as git stores the files (see header). Sizes come from the
# index, so a local run before `git add` measures the staged content; CI
# checks out a commit, where the index is that commit.
sizes="$(git ls-files -s -- "$PLUGIN_DIR" \
  | awk -F'\t' '{ split($1, meta, " "); print meta[2] " " $2 }' \
  | git cat-file --batch-check='%(objectsize) %(rest)')"
total="$(printf '%s\n' "$sizes" | awk '{ t += $1 } END { print t + 0 }')"
mib() { awk -v b="$1" 'BEGIN { printf "%.2f", b / 1048576 }'; }

too_large=0
if (( total > MAX_TOTAL_BYTES )); then
  size_state="over"
  size_line="TOTAL: $total bytes ($(mib "$total") MiB), $((total - MAX_TOTAL_BYTES)) bytes over the ceiling of $MAX_TOTAL_BYTES."
  too_large=1
elif (( total > WARN_TOTAL_BYTES )); then
  size_state="near"
  size_line="TOTAL: $total bytes ($(mib "$total") MiB), $((MAX_TOTAL_BYTES - total)) bytes left under the ceiling of $MAX_TOTAL_BYTES. Move the next reference to library/references/ before a content PR is blocked."
else
  size_state="ok"
  size_line="TOTAL: $total bytes ($(mib "$total") MiB), $((MAX_TOTAL_BYTES - total)) bytes left under the ceiling of $MAX_TOTAL_BYTES."
fi
echo "$size_line"
if [[ "$size_state" != "ok" ]]; then
  echo "Largest files:"
  printf '%s\n' "$sizes" | sort -rn | head -5 | awk '{ printf "  %8d  %s\n", $1, $2 }'
  if [[ -n "${GITHUB_ACTIONS:-}" ]]; then
    if (( too_large )); then
      echo "::error title=Plugin folder size::$size_line"
    else
      echo "::warning title=Plugin folder size::$size_line"
    fi
  fi
fi
if [[ -n "${GITHUB_STEP_SUMMARY:-}" ]]; then
  echo "Plugin folder size: ${size_line#TOTAL: }" >> "$GITHUB_STEP_SUMMARY"
fi

if (( too_large )); then
  cat >&2 <<'MSG'

FAIL: the plugin folder is over its size ceiling.

Claude's plugin directory stopped publishing new versions once the folder
passed about 2 MiB, so plugins/cloud-finops/ is kept under 2,000,000 bytes. It
is a bounded edition of the library. Do not raise the ceiling: move the
reference that matters least to a first answer into library/references/ (the
hosted connector, the PyPI package and install.sh still serve it), in the order
written in docs/DESIGN.md, "Claude directory listing", and point its routing
row at the extended library.
MSG
fi

if (( errors > 0 )); then
  cat >&2 <<'MSG'

FAIL: the plugin folder breaks a Claude directory file limit.

Every tracked file under plugins/cloud-finops/ is part of the plugin. A
non-image, non-font file over 256 KiB, or more than 512 files, puts each new
directory version on hold for a reviewer and stops auto-publishing. Move a
generated artefact out of the folder (build it in the release workflow, as
llms-full.txt is), split a reference, or prune files; do not raise the
ceilings. See CLAUDE.md "Claude directory listing".
MSG
fi

if (( errors > 0 || too_large )); then
  exit 1
fi

echo "OK: $count tracked files under $PLUGIN_DIR (ceiling $MAX_FILES), none over $MAX_FILE_BYTES bytes outside images and fonts."
