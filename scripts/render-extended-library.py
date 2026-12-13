#!/usr/bin/env python3
"""render-extended-library.py - the index of the references the Claude plugin leaves out.

The plugin folder is capped in size (docs/DESIGN.md, "Claude directory listing"), so some
references live in library/references/ and not in the plugin. A session that holds the
plugin alone would not know what those files contain: SKILL.md names them, nothing more.
This script writes extended-library.md beside SKILL.md: the list of those files, how to
read one, and one line for each pattern of the per-service catalogues, so that the model
knows a pattern exists, and where, before it fetches the entry.

The file is generated so that it cannot drift: CI runs --check, and a reference that
moves to library/references/ fails that check until the index is rendered again.

Two counts are verified on the way, because the index would repeat a wrong one:
  - a catalogue heading such as "Compute Optimization Patterns (42)" against the number
    of patterns parsed under it;
  - the "Patterns" column of finops-aws-patterns.md against the same numbers.

Usage:
    python scripts/render-extended-library.py           Rewrite the index
    python scripts/render-extended-library.py --check   Exit 1 if the index is stale

Exit codes: 0 in sync (or rewritten); 1 stale, in --check; 2 a source could not be read
as expected (the message names the file and the line).

Standard library only.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
LIBRARY = REPO_ROOT / "library" / "references"
OUTPUT = REPO_ROOT / "plugins" / "cloud-finops" / "skills" / "cloud-finops" / "extended-library.md"

# The order a reader expects: AWS by service family, then Azure, then GCP. A catalogue
# this list does not know is added after these, by name, so it is never left out.
CATALOGUE_ORDER = [
    "finops-aws-patterns-compute.md",
    "finops-aws-patterns-storage.md",
    "finops-aws-patterns-databases.md",
    "finops-aws-patterns-networking.md",
    "finops-aws-patterns-other.md",
    "finops-azure-patterns.md",
    "finops-gcp-patterns.md",
]
AWS_FAMILY_TABLE = "finops-aws-patterns.md"

HEADING = re.compile(r"^(#{1,3}) (.+?)\s*$")
GROUP = re.compile(r"^(\w+) Optimization Patterns \((\d+)\)$")
TITLE = re.compile(r"^\*\*(.+?)\*\*\s*$")
SERVICE = re.compile(r"^Service: (.+?) \| Type: .+$")
PROVIDER = re.compile(r"^finops-([a-z]+)[-.]")
PROVIDER_PREFIX = re.compile(r"^(AWS|Amazon|Azure|GCP|Google Cloud|Google|OCI) ")
FAMILY_ROW = re.compile(r"^\| `(finops-aws-patterns-[a-z]+\.md)` \|.*\| (\d+) \|\s*$")
PROVIDER_NAMES = {"aws": "AWS", "azure": "Azure", "gcp": "GCP", "oci": "OCI"}

FOOTER = (
    "> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under "
    "[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*"
)


class SourceError(Exception):
    """A source file does not have the shape this script reads."""


@dataclass
class Group:
    file: str
    provider: str
    family: str
    heading: str
    declared: int
    patterns: list[tuple[str, str]] = field(default_factory=list)


@dataclass
class Reference:
    name: str
    title: str
    groups: list[Group] = field(default_factory=list)
    other_sections: list[str] = field(default_factory=list)


def _lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")


def _body_start(lines: list[str], name: str) -> int:
    """Index of the first line after the YAML frontmatter."""
    if not lines or lines[0] != "---":
        raise SourceError(f"{name}: no YAML frontmatter on line 1")
    for index in range(1, len(lines)):
        if lines[index] == "---":
            return index + 1
    raise SourceError(f"{name}: the YAML frontmatter is not closed")


def read_reference(path: Path) -> Reference:
    lines = _lines(path)
    start = _body_start(lines, path.name)
    # "finops-aws-patterns-compute.md" and "finops-oci.md" both name their provider in
    # the second word; a file that does not is labelled by its own name.
    provider_match = PROVIDER.match(path.name)
    provider = PROVIDER_NAMES.get(provider_match.group(1) if provider_match else "", path.stem)

    title = ""
    groups: list[Group] = []
    other_sections: list[str] = []
    current: Group | None = None
    in_fence = False

    for number in range(start, len(lines)):
        line = lines[number]
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        heading = HEADING.match(line)
        if heading:
            level, text = len(heading.group(1)), heading.group(2)
            if level == 1:
                title = title or text
                continue
            group = GROUP.match(text)
            if group:
                current = Group(
                    file=path.name,
                    provider=provider,
                    family=group.group(1).lower(),
                    heading=text.rsplit(" (", 1)[0],
                    declared=int(group.group(2)),
                )
                groups.append(current)
            else:
                current = None
                if level == 2:
                    other_sections.append(text)
            continue

        service = SERVICE.match(line)
        if not service:
            continue
        name = TITLE.match(lines[number - 1]) if number > start else None
        if not name:
            raise SourceError(
                f"{path.name}:{number + 1}: a 'Service: ... | Type: ...' line without the "
                "pattern's bold title on the line above"
            )
        if current is None:
            raise SourceError(
                f"{path.name}:{number + 1}: pattern '{name.group(1)}' is not under an "
                "'<Family> Optimization Patterns (N)' heading"
            )
        current.patterns.append((name.group(1), PROVIDER_PREFIX.sub("", service.group(1))))

    if not title:
        raise SourceError(f"{path.name}: no H1 title")
    for group in groups:
        if len(group.patterns) != group.declared:
            raise SourceError(
                f"{path.name}: heading '{group.heading} ({group.declared})' but "
                f"{len(group.patterns)} pattern(s) under it. Correct the number in the heading."
            )
    # A heading that only introduces the groups of its own file is not a section to list.
    if groups:
        other_sections = [s for s in other_sections if "patterns" not in s.lower()]
    else:
        other_sections = []
    return Reference(name=path.name, title=title, groups=groups, other_sections=other_sections)


def check_family_table(references: dict[str, Reference]) -> None:
    """The hand-kept counts of finops-aws-patterns.md, against what was parsed."""
    path = LIBRARY / AWS_FAMILY_TABLE
    if not path.is_file():
        return
    for line in _lines(path):
        row = FAMILY_ROW.match(line)
        if not row:
            continue
        name, declared = row.group(1), int(row.group(2))
        reference = references.get(name)
        if reference is None:
            continue
        actual = sum(len(group.patterns) for group in reference.groups)
        if actual != declared:
            raise SourceError(
                f"{AWS_FAMILY_TABLE}: the table gives {declared} patterns for {name}, "
                f"the file holds {actual}. Correct the table."
            )


def _catalogue_rank(name: str) -> tuple[int, str]:
    if name in CATALOGUE_ORDER:
        return (CATALOGUE_ORDER.index(name), name)
    return (len(CATALOGUE_ORDER), name)


def render() -> str:
    if not LIBRARY.is_dir():
        raise SourceError(f"{LIBRARY} does not exist")
    references = {p.name: read_reference(p) for p in sorted(LIBRARY.glob("*.md"))}
    if not references:
        raise SourceError(f"no reference found under {LIBRARY}")
    check_family_table(references)

    catalogues = sorted(
        (r for r in references.values() if r.groups), key=lambda r: _catalogue_rank(r.name)
    )
    total = sum(len(g.patterns) for r in catalogues for g in r.groups)

    out: list[str] = [
        "# Extended library",
        "",
        "> The references the Claude plugin leaves out, so that its folder stays within the",
        "> size the Claude directory publishes, and one line for each pattern of the",
        "> per-service catalogues. An install made by `install.sh` or from a release zip",
        "> holds these files in `references/`. Generated from `library/references/` by",
        "> `scripts/render-extended-library.py`: do not edit by hand.",
        "",
        "---",
        "",
        "## How to read one of these files",
        "",
        "1. If the file is in `references/`, read it there.",
        "2. With the cloud-finops MCP connector, call `get_reference` with `name` set to the",
        '   file name less `.md`, and `section` set to a heading to get one section only.',
        "3. Otherwise fetch",
        "   `https://raw.githubusercontent.com/OptimNow/cloud-finops-skills/main/library/references/<file>`.",
        "4. With none of the three, say that the guide is not in this install, and answer",
        "   from the guides and playbooks that are.",
        "",
        f"## The files ({len(references)})",
        "",
        "| File | Title |",
        "|---|---|",
    ]
    for reference in references.values():
        out.append(f"| `{reference.name}` | {reference.title} |")

    if catalogues:
        out += [
            "",
            f"## Pattern index ({total})",
            "",
            "One line per pattern: its name and the service it applies to. The entry itself,",
            "in the file named above each list, gives the type of inefficiency, the signal to",
            "look for and the remediation. For a pattern that has a runnable detection query,",
            "prefer `playbooks/`.",
            "",
            "> Source: the [Cloud Efficiency Hub](https://www.pointfive.co/efficiency-hub),",
            "> an open, practitioner-governed library powered by PointFive, credited here as",
            "> the Hub asks of anyone who reuses its content.",
        ]
        for reference in catalogues:
            for group in reference.groups:
                out += [
                    "",
                    f"### {group.provider} {group.family} ({len(group.patterns)}): "
                    f'`{reference.name}`, section "{group.heading}"',
                    "",
                ]
                out += [f"- {name} ({service})" for name, service in group.patterns]
            if reference.other_sections:
                sections = ", ".join(f'"{s}"' for s in reference.other_sections)
                out += ["", f"Also in `{reference.name}`: {sections}."]

    out += ["", "---", "", FOOTER, ""]
    return "\n".join(out)


def main(argv: list[str]) -> int:
    check = "--check" in argv[1:]
    try:
        new = render()
    except (SourceError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    relative = OUTPUT.relative_to(REPO_ROOT).as_posix()
    old = OUTPUT.read_text(encoding="utf-8").replace("\r\n", "\n") if OUTPUT.is_file() else None
    if old == new:
        print(f"OK: {relative} is in sync with library/references/.")
        return 0
    if check:
        print(
            f"FAIL: {relative} is stale. Run: python scripts/render-extended-library.py",
            file=sys.stderr,
        )
        return 1
    OUTPUT.write_text(new, encoding="utf-8", newline="\n")
    print(f"Wrote {relative} ({len(new.encode('utf-8'))} bytes).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
