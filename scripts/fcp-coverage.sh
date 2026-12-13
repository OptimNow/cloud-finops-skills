#!/usr/bin/env bash
#
# fcp-coverage.sh - Report which FinOps Framework Capabilities are covered by
# the reference files in this repo, and which remain as gaps.
#
# Reads fcp_domain + fcp_capability + fcp_capabilities_secondary from the YAML
# frontmatter of every reference file under plugins/cloud-finops/skills/cloud-finops/references/ and
# compares against the canonical 22 Capabilities of the FinOps Foundation
# Framework (https://www.finops.org/framework/).
#
# Output: writes fcp-coverage.md at the repo root and prints a summary to
# stdout. Both modes exit 1 on a frontmatter error - a missing fcp_domain /
# fcp_capability, a non-canonical value, or a block-style
# fcp_capabilities_secondary. The generator used to collect those errors and
# then exit 0 anyway, writing a matrix with a silently-missing reference in it;
# the header has always claimed otherwise, so the header was the honest half
# and the code was fixed to match it.
#
# A generate run that fails still writes nothing: the render goes to a temp
# file and is only moved over fcp-coverage.md once the frontmatter is clean.
#
# Usage:
#   ./scripts/fcp-coverage.sh           Generate fcp-coverage.md
#   ./scripts/fcp-coverage.sh --check   Fail if a frontmatter is missing or
#                                       declares a non-canonical capability,
#                                       OR if the committed fcp-coverage.md
#                                       differs from a fresh render (use in
#                                       CI). Never writes fcp-coverage.md, so
#                                       a check run leaves the tree clean.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

CHECK_MODE=""
[[ "${1:-}" == "--check" ]] && CHECK_MODE=1

REF_DIR="plugins/cloud-finops/skills/cloud-finops/references"
# The references the Claude plugin leaves out; the matrix covers the whole library.
LIB_DIR="library/references"
OUT_FILE="fcp-coverage.md"

# Always render to a temporary file. In normal mode it is moved over
# OUT_FILE; in --check mode it is diffed against the committed OUT_FILE and
# then discarded, so CI never dirties the working tree.
RENDER_FILE="$(mktemp "${TMPDIR:-/tmp}/fcp-coverage.XXXXXX")"
trap 'rm -f "$RENDER_FILE"' EXIT

# ---- Canonical FinOps Framework 2026 (4 Domains, 22 Capabilities) ----------
# Source: https://www.finops.org/framework/ (post-2026 update)
# Renames vs the 2024 framework, captured here for migration audits:
#   - Architecting for Cloud  -> Architecting & Workload Placement
#   - Workload Optimization   -> Usage Optimization
#   - Cloud Sustainability    -> Sustainability
#   - Benchmarking            -> KPIs & Benchmarking
#   - Policy & Governance     -> Governance, Policy & Risk
#   - FinOps Tools & Services -> Automation, Tools & Services
# Added in 2026:
#   - Executive Strategy Alignment (Manage the FinOps Practice)
# Removed in 2026:
#   - Onboarding Workloads (the workload-placement / sizing-at-intake angle is
#     now part of Architecting & Workload Placement; the practice-operations
#     angle of intake gates folds into FinOps Practice Operations).
declare -A CANONICAL
CANONICAL["Understand Usage & Cost"]="Data Ingestion|Allocation|Reporting & Analytics|Anomaly Management"
CANONICAL["Quantify Business Value"]="Planning & Estimating|Forecasting|Budgeting|KPIs & Benchmarking|Unit Economics"
CANONICAL["Optimize Usage & Cost"]="Architecting & Workload Placement|Usage Optimization|Rate Optimization|Licensing & SaaS|Sustainability"
CANONICAL["Manage the FinOps Practice"]="Executive Strategy Alignment|FinOps Practice Operations|Governance, Policy & Risk|FinOps Education & Enablement|Invoicing & Chargeback|FinOps Assessment|Automation, Tools & Services|Intersecting Disciplines"

DOMAIN_ORDER=("Understand Usage & Cost" "Quantify Business Value" "Optimize Usage & Cost" "Manage the FinOps Practice")

# Reverse map: capability -> domain (for secondary lookups)
declare -A CAP_TO_DOMAIN
for d in "${DOMAIN_ORDER[@]}"; do
  IFS='|' read -ra caps <<< "${CANONICAL[$d]}"
  for c in "${caps[@]}"; do
    CAP_TO_DOMAIN["$c"]="$d"
  done
done

# ---- Walk references and collect coverage ----------------------------------
declare -A PRIMARY    # "Domain||Capability" -> "ref1; ref2; ..."
declare -A SECONDARY  # same shape, secondary mentions only
ERRORS=0

# Strip surrounding quotes from a YAML scalar (single or double).
strip_quotes() {
  local s="$1"
  s="${s#\"}"; s="${s%\"}"
  s="${s#\'}"; s="${s%\'}"
  printf '%s' "$s"
}

while IFS= read -r f; do
  fname=$(basename "$f")

  # First two `---` markers delimit frontmatter
  in_fm=0
  fm_count=0
  domain=""
  capability=""
  secondary_line=""
  secondary_present=0
  while IFS= read -r line; do
    # Strip trailing \r in case the file has CRLF line endings (common on
    # Windows checkouts).
    line="${line%$'\r'}"
    if [[ "$line" == "---" ]]; then
      fm_count=$((fm_count + 1))
      [[ $fm_count -ge 2 ]] && break
      in_fm=1
      continue
    fi
    [[ $in_fm -eq 1 ]] || continue
    case "$line" in
      "fcp_domain:"*)
        domain=$(strip_quotes "$(printf '%s' "${line#fcp_domain:}" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')")
        ;;
      "fcp_capability:"*)
        capability=$(strip_quotes "$(printf '%s' "${line#fcp_capability:}" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')")
        ;;
      "fcp_capabilities_secondary:"*)
        secondary_present=1
        secondary_line="${line#fcp_capabilities_secondary:}"
        ;;
    esac
  done < "$f"

  if [[ -z "$domain" || -z "$capability" ]]; then
    echo "WARN: $fname missing fcp_domain or fcp_capability" >&2
    ERRORS=$((ERRORS + 1))
    continue
  fi

  # Validate primary capability is canonical for the declared domain
  if [[ -z "${CANONICAL[$domain]:-}" ]]; then
    echo "ERROR: $fname declares non-canonical fcp_domain: $domain" >&2
    ERRORS=$((ERRORS + 1))
    continue
  fi
  if [[ "|${CANONICAL[$domain]}|" != *"|${capability}|"* ]]; then
    echo "ERROR: $fname declares fcp_capability=$capability not in canonical list for $domain" >&2
    ERRORS=$((ERRORS + 1))
    continue
  fi

  pkey="${domain}||${capability}"
  if [[ -n "${PRIMARY[$pkey]:-}" ]]; then
    PRIMARY[$pkey]="${PRIMARY[$pkey]}; ${fname}"
  else
    PRIMARY[$pkey]="${fname}"
  fi

  # A declared-but-empty `fcp_capabilities_secondary:` is almost always the
  # block-style YAML list:
  #
  #   fcp_capabilities_secondary:
  #     - "Allocation"
  #     - "Anomaly Management"
  #
  # which is valid YAML and completely invisible to this parser - it only reads
  # the remainder of the key's own line. The declared capabilities were silently
  # dropped, the `[~]` marker degraded to `[ ]`, and CI stayed green because
  # nothing warned. Only the inline form is supported, so say so loudly rather
  # than losing the coverage.
  secondary_trimmed="$(printf '%s' "$secondary_line" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')"
  if [[ $secondary_present -eq 1 && -z "$secondary_trimmed" ]]; then
    echo "ERROR: $fname declares fcp_capabilities_secondary with no value on the same line." >&2
    echo "       Use the inline form - fcp_capabilities_secondary: [\"Cap A\", \"Cap B\"] -" >&2
    echo "       a block-style list is parsed as empty and its coverage is lost." >&2
    ERRORS=$((ERRORS + 1))
  fi

  # Secondary capabilities (YAML inline list: ["Cap A", "Cap B"])
  if [[ -n "$secondary_trimmed" ]]; then
    # Split YAML inline list ["A", "B, C", "D"] on `","` (quote-comma-quote)
    # rather than bare comma so capability names that contain commas
    # (e.g. "Governance, Policy & Risk") stay intact.
    sec=$(printf '%s' "$secondary_line" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//' \
      | sed 's/^\[//;s/\]$//' \
      | sed 's/"[[:space:]]*,[[:space:]]*"/"\n"/g' \
      | sed 's/^[[:space:]]*//;s/[[:space:]]*$//' \
      | sed 's/^"//;s/"$//' \
      | sed "s/^'//;s/'$//")
    while IFS= read -r cap; do
      [[ -z "$cap" ]] && continue
      sd="${CAP_TO_DOMAIN[$cap]:-}"
      if [[ -z "$sd" ]]; then
        echo "WARN: $fname secondary capability $cap not in canonical list" >&2
        continue
      fi
      skey="${sd}||${cap}"
      if [[ -n "${SECONDARY[$skey]:-}" ]]; then
        SECONDARY[$skey]="${SECONDARY[$skey]}; ${fname}"
      else
        SECONDARY[$skey]="${fname}"
      fi
    done <<< "$sec"
  fi
# LC_ALL=C so the ordering is byte-wise and identical everywhere. A plain
# `sort` uses the caller's locale, which orders "finops-azure.md" and
# "finops-azure-openai.md" differently under en_US.UTF-8 than under C - enough
# to make `--check` fail on a developer machine (or a differently-configured CI
# runner) against a matrix generated elsewhere.
# Both folders are read as one catalogue, in file-name order.
done < <(find "$REF_DIR" "$LIB_DIR" -maxdepth 1 -name "*.md" -type f \
           | awk -F/ '{ print $NF "\t" $0 }' | LC_ALL=C sort | cut -f2-)

# ---- Render fcp-coverage.md -----------------------------------------------
total_caps=0
covered_caps=0
{
  echo "# FCP Framework Coverage Matrix"
  echo
  echo "Generated by \`scripts/fcp-coverage.sh\` from the YAML frontmatter of"
  echo "every reference file under \`plugins/cloud-finops/skills/cloud-finops/references/\` and"
  echo "\`library/references/\`. The canonical"
  echo "list is the 4 Domains / 22 Capabilities of the"
  echo "[FinOps Framework](https://www.finops.org/framework/)."
  echo
  echo "**Do not edit this file by hand** - re-run the script after changing a"
  echo "reference's frontmatter."
  echo
  echo "Marker legend:"
  echo "- \`[x]\` - capability has at least one reference declaring it as the primary \`fcp_capability\`"
  echo "- \`[~]\` - capability is only touched as a secondary (\`fcp_capabilities_secondary\`); no primary owner"
  echo "- \`[ ]\` - capability has no coverage at all (true gap)"
  echo

  secondary_only_caps=0
  gap_caps=0
  for d in "${DOMAIN_ORDER[@]}"; do
    echo "## $d"
    echo
    IFS='|' read -ra caps <<< "${CANONICAL[$d]}"
    for c in "${caps[@]}"; do
      total_caps=$((total_caps + 1))
      key="${d}||${c}"
      primary="${PRIMARY[$key]:-}"
      secondary="${SECONDARY[$key]:-}"
      mark=" "
      label_suffix=""
      if [[ -n "$primary" ]]; then
        mark="x"
        covered_caps=$((covered_caps + 1))
      elif [[ -n "$secondary" ]]; then
        # Secondary-only: not a primary owner, but the capability IS
        # touched. Render as `~` to distinguish from a true gap.
        mark="~"
        secondary_only_caps=$((secondary_only_caps + 1))
      else
        gap_caps=$((gap_caps + 1))
      fi
      line="- [$mark] **$c**"
      if [[ -n "$primary" ]]; then
        line="$line - $primary"
      fi
      if [[ -n "$secondary" ]]; then
        line="$line _(secondary: $secondary)_"
      fi
      if [[ -z "$primary" && -z "$secondary" ]]; then
        line="$line - **GAP** (see docs/ROADMAP.md for deferred capabilities)"
      fi
      echo "$line"
    done
    echo
  done

  echo "---"
  echo
  pct_primary=$(( (covered_caps * 100) / total_caps ))
  pct_any=$(( ((covered_caps + secondary_only_caps) * 100) / total_caps ))
  echo "**Primary coverage**: ${covered_caps} / ${total_caps} (${pct_primary}%) - capabilities with at least one reference whose \`fcp_capability\` is the primary classification."
  echo
  echo "**Any-coverage** (primary OR secondary): $((covered_caps + secondary_only_caps)) / ${total_caps} (${pct_any}%) - includes ${secondary_only_caps} capabilities marked \`[~]\` that are touched by another reference's \`fcp_capabilities_secondary\` but have no primary owner yet."
  echo
  echo "**True gaps** (no primary AND no secondary): ${gap_caps}. These are tracked in docs/ROADMAP.md with rationale and trigger-to-revisit."
  # A "Legacy summary line" restating covered/total used to be emitted here for
  # "any caller that greps for it". A grep across the tracked tree found no such
  # caller: the only two hits were this echo and the line it produced in
  # fcp-coverage.md, and render-fcp-heatmap.py parses the `- [x] **Cap**` rows,
  # not the summary. Removed rather than carried - a line that says "do not rely
  # on this" and that nothing relies on is pure maintenance surface.
} > "$RENDER_FILE"

if [[ -z "$CHECK_MODE" ]]; then
  # The generator refuses to commit a matrix built from broken frontmatter.
  # Previously ERRORS was only consulted in --check, so a run that had already
  # printed "WARN: X missing fcp_domain" went on to write and report success -
  # and the file it wrote was quietly missing that reference's coverage.
  if [[ $ERRORS -gt 0 ]]; then
    echo "" >&2
    echo "FAIL: $ERRORS frontmatter error(s) - see the warnings above." >&2
    echo "      $OUT_FILE was NOT written: it would have recorded a coverage gap" >&2
    echo "      that is really a frontmatter bug. Fix the frontmatter and re-run." >&2
    exit 1
  fi
  mv "$RENDER_FILE" "$OUT_FILE"
  trap - EXIT
  echo "Generated $OUT_FILE: ${covered_caps}/${total_caps} capabilities covered"
  exit 0
fi

# ---- --check mode ----------------------------------------------------------
# Two independent failure conditions: bad frontmatter, and a committed matrix
# that no longer matches what the frontmatter renders to. The second one is
# the drift check CI advertises - without it a stale fcp-coverage.md passes
# green, because generating the file and then not comparing it proves nothing.
echo "Rendered matrix from frontmatter: ${covered_caps}/${total_caps} capabilities covered"

CHECK_FAILED=0

if [[ $ERRORS -gt 0 ]]; then
  echo "FAIL: $ERRORS frontmatter error(s) - see warnings above" >&2
  CHECK_FAILED=1
fi

if [[ ! -f "$OUT_FILE" ]]; then
  echo "FAIL: $OUT_FILE is missing - run ./scripts/fcp-coverage.sh and commit it" >&2
  CHECK_FAILED=1
elif ! diff -u "$OUT_FILE" "$RENDER_FILE" \
  --label "$OUT_FILE (committed)" --label "$OUT_FILE (regenerated)"; then
  echo "" >&2
  echo "FAIL: $OUT_FILE is stale - reference frontmatter has changed since it" >&2
  echo "was last generated. Run ./scripts/fcp-coverage.sh and commit the result." >&2
  CHECK_FAILED=1
fi

exit "$CHECK_FAILED"
