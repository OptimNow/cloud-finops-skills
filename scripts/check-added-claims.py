#!/usr/bin/env python3
"""Every date and figure a change adds to the library must come from its sources.

    python scripts/check-added-claims.py --sources sources.md [--sources more.md]
                                         [--base origin/main] [--today 2026-12-26]

Why it exists. A model that writes a change from a source invents dates and
citations: the batch of 9 September 2026 needed a correction on every one of its
nine items, and none tripped a guard, because the guards checked shape and not
truth (docs/DESIGN.md, "Lessons learned"). The rule that catches the invented
number is deterministic: a date, rate or figure on an added line of a library file
must appear in the sources the change was written from, or already in the same file
before the change. Anything else was made up between the source and the write, and
is printed with its file and line.

What it reads. The change is the difference between `--base` and the working tree,
committed or not, new files included, under the library: the references and
playbooks of the plugin, `library/references/`, and `scripts/provider-changes.yaml`.
The two what's-new files are generated from that YAML and are left out; their rows
are checked in the YAML. A sources file is plain text: the digest items, the quoted
sentences of the provider pages and their read dates. The run date (`--today`) is
always allowed as a date, because a read date is the day the page was read.

Normalisation is what makes the comparison work: "1 February 2027",
"February 1, 2027" and "2027-02-01" are one claim, and "2,500 WCUs", "2500 WCU"
and "2,500 WCU" are one figure.

It judges claims, not prose. A sentence can still be wrong and pass here, which is
why each applied claim is also read against its page by an agent that did not write
it, and the pull request by the maintainer.

Exit codes: 0 every added date and figure is supported; 1 at least one is not;
2 the check cannot run (no sources file, a git error).
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

LIBRARY = (
    "plugins/cloud-finops/skills/cloud-finops/references",
    "plugins/cloud-finops/skills/cloud-finops/playbooks",
    "library/references",
    "scripts/provider-changes.yaml",
)
GENERATED = {"finops-whats-new.md", "finops-whats-new-earlier.md"}

MONTHS = {
    "january": 1, "jan": 1, "february": 2, "feb": 2, "march": 3, "mar": 3,
    "april": 4, "apr": 4, "may": 5, "june": 6, "jun": 6, "july": 7, "jul": 7,
    "august": 8, "aug": 8, "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10, "november": 11, "nov": 11,
    "december": 12, "dec": 12,
}
_MONTH_WORDS = "|".join(sorted(MONTHS, key=len, reverse=True))

_ISO_RE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
_DMY_RE = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(%s)\.?,?\s+(\d{4})\b" % _MONTH_WORDS, re.IGNORECASE)
_MDY_RE = re.compile(r"\b(%s)\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})\b" % _MONTH_WORDS, re.IGNORECASE)
_MY_RE = re.compile(r"\b(%s)\.?\s+(\d{4})\b" % _MONTH_WORDS, re.IGNORECASE)
_QUARTER_RE = re.compile(r"\b([Hh][12]|[Qq][1-4])\s*(\d{4})\b")

# Figures that change what a reader does: money, rates, multipliers and a number tied
# to a unit. A bare small integer is not a claim; "10 resources" is.
_CURRENCY_RE = re.compile(r"([$€£])\s?(\d[\d,.]*)\s*(?:per\s+|/)?([A-Za-z%][A-Za-z\-]{0,18})?")
_PERCENT_RE = re.compile(r"(\d[\d,.]*)\s?%")
_MULTIPLIER_RE = re.compile(r"\b(\d[\d,.]*)\s?[x×]\b")
_UNIT_RE = re.compile(
    r"\b(\d[\d,]*(?:\.\d+)?)\s*"
    r"(WCUs?|ACUs?|vCPUs?|CUs?|DBUs?|tokens?|requests?|resources?|minutes?|"
    r"mins?|seconds?|secs?|hours?|hrs?|days?|weeks?|months?|years?|"
    r"GiB|GB|TiB|TB|MiB|MB|PB|slots?|nodes?|instances?|users?|seats?|"
    r"credits?|units?|queries?|calls?|k\b|M\b)",
    re.IGNORECASE,
)
# A number big enough to be a quantity, with or without its separator, so "(was 1,500)"
# is a claim even where the unit sits in the previous clause.
_GROUPED_RE = re.compile(r"\b(\d{1,3}(?:,\d{3})+(?:\.\d+)?)\b")
_BIG_INT_RE = re.compile(r"\b(\d{4,})\b")
_UNIT_ALIASES = {
    "min": "minute", "mins": "minute", "minutes": "minute",
    "sec": "second", "secs": "second", "seconds": "second",
    "hr": "hour", "hrs": "hour", "hours": "hour",
    "gb": "gib", "tb": "tib", "mb": "mib",
}


@dataclass
class Claims:
    dates: set[str] = field(default_factory=set)
    figures: set[str] = field(default_factory=set)

    def __or__(self, other: "Claims") -> "Claims":
        return Claims(self.dates | other.dates, self.figures | other.figures)

    def __bool__(self) -> bool:
        return bool(self.dates or self.figures)

    def missing_from(self, allowed: "Claims") -> "Claims":
        return Claims(self.dates - allowed.dates, self.figures - allowed.figures)

    def render(self) -> str:
        bits = []
        if self.dates:
            bits.append("dates: " + ", ".join(sorted(self.dates)))
        if self.figures:
            bits.append("figures: " + ", ".join(sorted(self.figures)))
        return "; ".join(bits) or "(none)"


def _number(value: str) -> str:
    cleaned = value.replace(",", "").rstrip(".")
    try:
        number = float(cleaned)
    except ValueError:
        return cleaned
    return str(int(number)) if number.is_integer() else str(number)


def _unit(value: str | None) -> str:
    if not value:
        return ""
    unit = value.lower().rstrip(".")
    unit = _UNIT_ALIASES.get(unit, unit)
    if unit.endswith("s") and unit[:-1] in _UNIT_ALIASES.values():
        unit = unit[:-1]
    elif len(unit) > 3 and unit.endswith("s") and not unit.endswith("ss"):
        unit = unit[:-1]
    return unit


def extract_dates(text: str) -> set[str]:
    out: set[str] = set()
    for year, month, day in _ISO_RE.findall(text):
        out.add(f"{year}-{month}-{day}")
    for day, month, year in _DMY_RE.findall(text):
        out.add("%s-%02d-%02d" % (year, MONTHS[month.lower()], int(day)))
    for month, day, year in _MDY_RE.findall(text):
        out.add("%s-%02d-%02d" % (year, MONTHS[month.lower()], int(day)))
    for month, year in _MY_RE.findall(text):
        out.add("%s-%02d" % (year, MONTHS[month.lower()]))
    for part, year in _QUARTER_RE.findall(text):
        out.add(f"{year}-{part.upper()}")
    # A full date implies its month: the file may carry only "February 2027".
    for value in list(out):
        if len(value) == 10:
            out.add(value[:7])
    return out


def extract_figures(text: str) -> set[str]:
    out: set[str] = set()
    for symbol, amount, unit in _CURRENCY_RE.findall(text):
        suffix = _unit(unit)
        out.add(f"{symbol}{_number(amount)}" + (f"/{suffix}" if suffix else ""))
    for amount in _PERCENT_RE.findall(text):
        out.add(f"{_number(amount)}%")
    for amount in _MULTIPLIER_RE.findall(text):
        out.add(f"{_number(amount)}x")
    for amount, unit in _UNIT_RE.findall(text):
        out.add(f"{_number(amount)} {_unit(unit)}")
    for amount in _GROUPED_RE.findall(text):
        out.add(_number(amount))
    for amount in _BIG_INT_RE.findall(text):
        if len(amount) == 4 and 1900 <= int(amount) <= 2100:
            continue  # a bare year is a date, and extract_dates has it
        out.add(_number(amount))
    return out


def extract_claims(text: str) -> Claims:
    """Every date and figure in a piece of text, normalised."""
    if not text:
        return Claims()
    return Claims(extract_dates(text), extract_figures(text))


# ---------------------------------------------------------------------------- git


class CannotRun(Exception):
    """The check cannot run; exit 2."""


def git(repo: Path, *args: str) -> str:
    proc = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise CannotRun(f"git {' '.join(args)}: {proc.stderr.strip()}")
    return proc.stdout


def in_scope(path: str) -> bool:
    if Path(path).name in GENERATED:
        return False
    return any(path == p or path.startswith(p + "/") for p in LIBRARY)


_HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def added_lines(repo: Path, base: str) -> dict[str, list[tuple[int, str]]]:
    """Added lines per library file between `base` and the working tree, new files included."""
    out: dict[str, list[tuple[int, str]]] = {}
    diff = git(repo, "diff", "--unified=0", "--no-color", "--no-renames", base, "--", *LIBRARY)
    path, line_no = None, 0
    for line in diff.splitlines():
        if line.startswith("+++ "):
            target = line[4:]
            path = target[2:] if target.startswith("b/") else None
            continue
        m = _HUNK.match(line)
        if m:
            line_no = int(m.group(1))
            continue
        if path and line.startswith("+") and not line.startswith("+++"):
            out.setdefault(path, []).append((line_no, line[1:]))
            line_no += 1
    untracked = git(repo, "ls-files", "--others", "--exclude-standard", "--", *LIBRARY)
    for new in untracked.splitlines():
        text = (repo / new).read_text(encoding="utf-8", errors="replace")
        out[new] = list(enumerate(text.splitlines(), 1))
    return {p: lines for p, lines in out.items() if in_scope(p)}


def base_text(repo: Path, base: str, path: str) -> str:
    proc = subprocess.run(["git", "-C", str(repo), "show", f"{base}:{path}"], capture_output=True,
                          text=True, encoding="utf-8", errors="replace")
    return proc.stdout if proc.returncode == 0 else ""  # a new file has no base text


def find_unsupported(repo: Path, base: str, sources: Claims) -> list[tuple[str, int, str, Claims]]:
    findings = []
    for path, lines in sorted(added_lines(repo, base).items()):
        allowed = sources | extract_claims(base_text(repo, base, path))
        for line_no, text in lines:
            missing = extract_claims(text).missing_from(allowed)
            if missing:
                findings.append((path, line_no, text.strip(), missing))
    return findings


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sources", action="append", type=Path, default=[],
                    help="text file holding the sources of the change; repeatable")
    ap.add_argument("--base", default="origin/main", help="the commit the change is compared with")
    ap.add_argument("--today", default=dt.date.today().isoformat(), help="run date, always allowed")
    ap.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent)
    args = ap.parse_args(argv)
    try:
        if not args.sources:
            raise CannotRun("no --sources file: the check needs the text the change was written from")
        text = ""
        for src in args.sources:
            if not src.is_file():
                raise CannotRun(f"sources file not found: {src}")
            text += src.read_text(encoding="utf-8", errors="replace") + "\n"
        today = dt.date.fromisoformat(args.today)
        allowed = extract_claims(text) | Claims({today.isoformat(), today.isoformat()[:7]}, set())
        findings = find_unsupported(args.repo, args.base, allowed)
    except (CannotRun, ValueError) as exc:
        print(f"check-added-claims: cannot run: {exc}")
        return 2
    if not findings:
        print("check-added-claims: every added date and figure is in the sources or already in its file.")
        return 0
    print(f"check-added-claims: {len(findings)} added line(s) carry a date or figure that neither the "
          "sources nor the file supports:")
    for path, line_no, text, missing in findings:
        print(f"- {path}:{line_no}: {missing.render()}\n    {text[:200]}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
