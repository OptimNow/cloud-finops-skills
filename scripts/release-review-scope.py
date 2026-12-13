#!/usr/bin/env python3
"""
release-review-scope.py - The part of the release review that needs no model: which
files a review reads, and the checks a pattern can make.

Why: a release pull request in this repository holds the version bump and nothing
else, so reviewing its diff reviews nothing. What a release ships is everything merged
since the previous release tag. Most of that is markdown, which a bug-finding review
would read for no result, so the files are sorted first and only code and supply-chain
files go to the reviewers (docs/DESIGN.md, "Release review").

What it does:

  1. Finds the previous release tag: the highest vX.Y.Z tag reachable from the head.
  2. Lists the files changed between that tag and the head (or, with --all, every
     file at the head: the one-time baseline) in three groups:
       review  read in full by the code review and the security review: the served
               code, the package build scripts, the installer, the workflows, the
               manifests, the guards and generators, the agent configuration
       scan    not read, searched for secret-shaped strings: tests and recorded data
       listed  named and left alone: markdown, images and the rest
     A file that is not a document and sits outside the known places lands in
     "review" as "unclassified", so a new code location cannot pass as markdown.
  3. With --checks, runs what a pattern can decide: secret-shaped strings in the
     added lines (in every file with --all), tracked files that an ignore rule
     covers or whose name marks them as private, published dependencies with no
     upper bound, and workflow actions not pinned to a commit.

`review_needed` is false when no file of the "review" group changed: the release
review says so and stops.

Modes:
  python scripts/release-review-scope.py                  previous release tag .. HEAD
  python scripts/release-review-scope.py --base v1.58.0   another starting tag or commit
  python scripts/release-review-scope.py --head origin/main
  python scripts/release-review-scope.py --all            the whole tree at the head
  ... --checks                                            add the pattern checks
  ... --json                                              one JSON object on stdout
  ... --write-diff FILE                                   the diff of the "review" files

Exit codes: 0 the scope was computed (read `review_needed`); 2 it could not be (no
git, no release tag, an unknown ref, a refused --write-diff).

What it never does: reach the network, change a tracked file, or print the value of a
secret-shaped string (a hit is a path, a line number and the name of the pattern).
--write-diff refuses a destination inside the repository that git does not ignore,
because the diff of an unreleased fix is not for a public tree.

Standard library only. Run by the /release-review skill (.claude/skills/release-review).
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath
from typing import Any

try:  # Python 3.11 and later
    import tomllib
except ModuleNotFoundError:  # the dependency check is skipped, and says so
    tomllib = None  # type: ignore[assignment]

REPO_ROOT = Path(__file__).resolve().parents[1]

EXIT_OK, EXIT_ERROR = 0, 2

RELEASE_TAG = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
VERSION_FILE = "plugins/cloud-finops/.claude-plugin/plugin.json"
PYPROJECT = "mcp_server/pyproject.toml"
WORKFLOWS = ".github/workflows/"

REVIEW, SCAN, LISTED = "review", "scan", "listed"
GROUP_TITLES = {
    REVIEW: "Read in full (code and supply chain)",
    SCAN: "Searched for secrets only (tests and recorded data)",
    LISTED: "Listed, not reviewed (markdown and other files)",
}

# Manifests by path, then by name anywhere in the tree: what decides which code and
# which dependencies are built, published or tracked.
MANIFEST_PATHS = {
    "server.json",
    "glama.json",
    "fly.toml",
    ".claude-plugin/marketplace.json",
    "plugins/cloud-finops/.claude-plugin/plugin.json",
    ".github/dependabot.yml",
}
MANIFEST_NAMES = {
    "pyproject.toml",
    "setup.py",
    "setup.cfg",
    "requirements.txt",
    "uv.lock",
    "poetry.lock",
    "Pipfile",
    "Pipfile.lock",
    "package.json",
    "package-lock.json",
    "Dockerfile",
    ".dockerignore",
    ".gitignore",
    ".gitattributes",
    ".npmrc",
    ".pypirc",
}
MARKDOWN_SUFFIXES = {".md", ".mdx"}
MEDIA_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico", ".mp4", ".pdf"}
DATA_SUFFIXES = {".json", ".yaml", ".yml", ".txt", ".csv"}
# Instructions an agent follows: a change there changes what a session or a review does.
AGENT_FILES = {"REVIEW.md"}


class ScopeError(Exception):
    """The scope could not be computed; the message is for the person at the keyboard."""


@dataclass
class Entry:
    path: str
    group: str
    category: str
    status: str = ""  # A, M, D or T in a range; empty with --all
    added: int | None = None
    deleted: int | None = None
    lines: int | None = None  # at the head; None when deleted, binary or not read


def classify(path: str) -> tuple[str, str]:
    """Return (group, category) for a repository path written with forward slashes."""
    pure = PurePosixPath(path)
    parts, name, suffix = pure.parts, pure.name, pure.suffix.lower()

    if ".claude" in parts or path in AGENT_FILES:
        return REVIEW, "agent-config"
    if path.startswith(WORKFLOWS):
        return REVIEW, "release-chain"
    if path.startswith(".github/ISSUE_TEMPLATE/"):
        return LISTED, "other"
    if path.startswith(("scripts/fixtures/", "mcp_server/tests/fixtures/")):
        return SCAN, "data"
    if path in MANIFEST_PATHS or name in MANIFEST_NAMES:
        return REVIEW, "manifest"
    if path.startswith("mcp_server/tests/"):
        return SCAN, "tests"
    if suffix in MARKDOWN_SUFFIXES or name in {"llms.txt", "LICENSE"}:
        return LISTED, "markdown"
    if suffix in MEDIA_SUFFIXES:
        return LISTED, "other"
    if path.startswith("mcp_server/src/"):
        return REVIEW, "served-code"
    if path.startswith("mcp_server/scripts/"):
        return REVIEW, "package-build"
    if path == "install.sh":
        return REVIEW, "installer"
    if path.startswith("scripts/"):
        if suffix in DATA_SUFFIXES:
            return SCAN, "data"
        return REVIEW, "guards"
    return REVIEW, "unclassified"


# --------------------------------------------------------------------------- git


def _git_exe() -> str:
    exe = shutil.which("git")
    if exe is None:
        raise ScopeError("git is not on PATH")
    return exe


def git_bytes(repo: Path, *args: str, stdin: bytes | None = None) -> bytes:
    result = subprocess.run(
        [_git_exe(), "-c", "core.quotepath=off", *args],
        cwd=repo,
        input=stdin,
        capture_output=True,
    )
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", "replace").strip().splitlines()
        raise ScopeError(f"git {' '.join(args[:3])} failed: {detail[-1] if detail else 'no output'}")
    return result.stdout


def git_text(repo: Path, *args: str) -> str:
    return git_bytes(repo, *args).decode("utf-8", "replace")


def resolve(repo: Path, ref: str) -> str:
    """The commit a ref names, or a ScopeError that names the ref."""
    try:
        return git_text(repo, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}").strip()
    except ScopeError:
        raise ScopeError(f"'{ref}' names no commit here (fetch the tags first?)") from None


def previous_release_tag(repo: Path, head: str) -> str | None:
    """The highest vX.Y.Z tag reachable from the head, by version and not by date."""
    best: tuple[tuple[int, int, int], str] | None = None
    for tag in git_text(repo, "tag", "--merged", head, "--list", "v[0-9]*").split():
        match = RELEASE_TAG.match(tag)
        if match is None:
            continue
        key = (int(match[1]), int(match[2]), int(match[3]))
        if best is None or key > best[0]:
            best = (key, tag)
    return best[1] if best else None


def plugin_version(repo: Path, ref: str) -> str | None:
    try:
        return str(json.loads(git_text(repo, "show", f"{ref}:{VERSION_FILE}"))["version"])
    except (ScopeError, ValueError, KeyError, TypeError):
        return None


def changed_files(repo: Path, base: str, head: str) -> list[Entry]:
    """Every file that differs between two commits; a rename shows as a delete and an add."""
    counts: dict[str, tuple[int | None, int | None]] = {}
    numstat = git_text(repo, "diff", "--numstat", "--no-renames", "-z", base, head)
    for record in filter(None, numstat.split("\0")):
        added, deleted, path = record.split("\t", 2)
        counts[path] = (
            int(added) if added.isdigit() else None,
            int(deleted) if deleted.isdigit() else None,
        )
    fields = git_text(repo, "diff", "--name-status", "--no-renames", "-z", base, head).split("\0")
    entries = []
    for status, path in zip(fields[0::2], fields[1::2]):
        group, category = classify(path)
        added, deleted = counts.get(path, (None, None))
        entries.append(Entry(path, group, category, status[:1], added, deleted))
    return sorted(entries, key=lambda e: e.path)


def tree_files(repo: Path, head: str) -> list[Entry]:
    names = git_text(repo, "ls-tree", "-r", "-z", "--name-only", head).split("\0")
    return sorted((Entry(p, *classify(p)) for p in names if p), key=lambda e: e.path)


def read_blobs(repo: Path, ref: str, paths: list[str]) -> dict[str, bytes]:
    """The content of each path at a ref, in one git process. A missing path is left out."""
    if not paths:
        return {}
    request = "".join(f"{ref}:{path}\n" for path in paths).encode("utf-8")
    data = git_bytes(repo, "cat-file", "--batch", stdin=request)
    blobs: dict[str, bytes] = {}
    position = 0
    for path in paths:
        end = data.index(b"\n", position)
        header = data[position:end].split()
        position = end + 1
        if len(header) != 3 or header[1] != b"blob":
            continue  # "<name> missing", or a submodule
        size = int(header[2])
        blobs[path] = data[position : position + size]
        position += size + 1
    return blobs


def count_lines(blob: bytes) -> int | None:
    if b"\0" in blob:
        return None
    return blob.count(b"\n") + (1 if blob and not blob.endswith(b"\n") else 0)


def uncommitted(repo: Path) -> list[str]:
    """Paths with changes that no commit holds, so that no range can contain them."""
    fields = git_text(repo, "status", "--porcelain", "-z", "--no-renames").split("\0")
    return sorted(field[3:] for field in fields if len(field) > 3)


# ------------------------------------------------------------------------ checks

# A hit names the pattern, never the value. The list is short on purpose: provider
# formats a mistake would paste, and one generic "name = 'long value'" shape.
SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("private-key-block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("aws-access-key-id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})")),
    ("anthropic-key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}")),
    ("openai-key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}")),
    ("slack-token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("pypi-token", re.compile(r"\bpypi-[A-Za-z0-9_-]{50,}")),
    ("fly-token", re.compile(r"\b(?:FlyV1\s+fm\d_|fo1_)[A-Za-z0-9+/=_-]{20,}")),
    (
        "json-web-token",
        re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    ),
    (
        "assigned-secret",
        re.compile(
            r"(?i)\b(?:api[_-]?key|secret|token|passwd|password|authorization)\b[\"']?"
            r"\s*[:=]\s*[\"'][^\"'\s$<{]{16,}[\"']"
        ),
    ),
]

SENSITIVE_NAMES = re.compile(
    r"(?i)(?:^|/)(?:\.env(?:\..*)?|.*\.env|.*\.pem|.*\.key|.*\.p12|.*\.pfx|\.npmrc|\.pypirc"
    r"|\.netrc|serviceAccount[^/]*\.json|[^/]*-key\.json|id_(?:rsa|ed25519|ecdsa)[^/]*"
    r"|INTERNAL_NOTES\.md)$"
)
SENSITIVE_PARTS = {"pipeline", "secrets", "credentials", ".aws", ".azure", ".gcloud", ".ssh"}

HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
USES = re.compile(r"^\s*(?:-\s*)?uses:\s*[\"']?([^\s\"'#]+)")
PINNED = re.compile(r"@[0-9a-f]{40}$")
UPPER_BOUND = re.compile(r"(?:<=?|===?|~=)\s*[0-9]")


def secret_hits(path: str, numbered_lines: list[tuple[int, str]]) -> list[dict[str, Any]]:
    hits = []
    for number, line in numbered_lines:
        for name, pattern in SECRET_PATTERNS:
            if pattern.search(line):
                hits.append({"path": path, "line": number, "pattern": name})
                break
    return hits


def added_lines(repo: Path, base: str, head: str, paths: list[str]) -> dict[str, list[tuple[int, str]]]:
    """The lines a range adds to each path, with their line numbers at the head."""
    if not paths:
        return {}
    diff = git_text(repo, "diff", "-U0", "--no-renames", "--no-color", base, head, "--", *paths)
    result: dict[str, list[tuple[int, str]]] = {}
    current: list[tuple[int, str]] | None = None
    number = 0
    for line in diff.splitlines():
        if line.startswith("+++ "):
            target = line[4:]
            current = None if target == "/dev/null" else result.setdefault(target[2:], [])
        elif (match := HUNK.match(line)) is not None:
            number = int(match[1])
        elif line.startswith("+") and current is not None:
            current.append((number, line[1:]))
            number += 1
    return result


def sensitive_paths(paths: list[str]) -> list[str]:
    return sorted(
        p
        for p in paths
        if SENSITIVE_NAMES.search(p) or SENSITIVE_PARTS.intersection(PurePosixPath(p).parts[:-1])
    )


def tracked_but_ignored(repo: Path) -> list[str]:
    """Tracked files that an ignore rule covers: something from a private area got in."""
    listing = git_text(repo, "ls-files", "-z", "--cached", "--ignored", "--exclude-standard")
    return sorted(filter(None, listing.split("\0")))


def unbounded_dependencies(pyproject_text: str) -> list[dict[str, str]] | None:
    """Requirements with no upper bound, by table. None when this Python cannot read TOML."""
    if tomllib is None:
        return None
    data = tomllib.loads(pyproject_text)
    tables: dict[str, list[str]] = {
        "build-system.requires": data.get("build-system", {}).get("requires", []),
        "project.dependencies": data.get("project", {}).get("dependencies", []),
    }
    for extra, items in data.get("project", {}).get("optional-dependencies", {}).items():
        tables[f"project.optional-dependencies.{extra}"] = items
    return [
        {"table": table, "requirement": requirement}
        for table, requirements in tables.items()
        for requirement in requirements
        if not UPPER_BOUND.search(requirement.split(";", 1)[0])
    ]


def unpinned_actions(path: str, text: str) -> list[dict[str, Any]]:
    """`uses:` lines that name a tag or a branch where a commit hash is expected."""
    hits = []
    for number, line in enumerate(text.splitlines(), start=1):
        match = USES.match(line)
        if match is None:
            continue
        target = match[1]
        if target.startswith(("./", "docker://")) or PINNED.search(target):
            continue
        hits.append({"path": path, "line": number, "uses": target})
    return hits


def run_checks(
    repo: Path, base: str | None, head: str, entries: list[Entry], blobs: dict[str, bytes]
) -> dict[str, Any]:
    """The pattern checks, over the added lines of a range or over whole files with --all."""
    skipped: list[str] = []
    present = [e for e in entries if e.status != "D"]
    searched = [e.path for e in present if e.group in (REVIEW, SCAN) and e.path in blobs]

    secrets: list[dict[str, Any]] = []
    if base is None:
        for path in searched:
            text = blobs[path].decode("utf-8", "replace")
            secrets += secret_hits(path, list(enumerate(text.splitlines(), start=1)))
    else:
        for path, lines in added_lines(repo, base, head, searched).items():
            secrets += secret_hits(path, lines)

    ignored: list[str] = []
    if resolve(repo, "HEAD") == head:
        ignored = tracked_but_ignored(repo)
    else:
        skipped.append("tracked-but-ignored: the head is not the checked-out commit")

    unbounded: list[dict[str, str]] = []
    if PYPROJECT in blobs and any(e.path == PYPROJECT for e in present):
        found = unbounded_dependencies(blobs[PYPROJECT].decode("utf-8", "replace"))
        if found is None:
            skipped.append("dependency bounds: needs Python 3.11 or later")
        else:
            unbounded = found

    unpinned: list[dict[str, Any]] = []
    for entry in present:
        if entry.category == "release-chain" and entry.path in blobs:
            unpinned += unpinned_actions(entry.path, blobs[entry.path].decode("utf-8", "replace"))

    return {
        "secret_shaped_strings": secrets,
        "tracked_but_ignored": ignored,
        "sensitive_names": sensitive_paths([e.path for e in present]),
        "unbounded_dependencies": unbounded,
        "unpinned_actions": unpinned,
        "skipped": skipped,
    }


# ------------------------------------------------------------------------ report


def summarise(entries: list[Entry]) -> dict[str, Any]:
    groups: dict[str, Any] = {}
    for group in (REVIEW, SCAN, LISTED):
        members = [e for e in entries if e.group == group]
        categories: dict[str, dict[str, int]] = {}
        for entry in members:
            bucket = categories.setdefault(entry.category, {"files": 0, "lines": 0})
            bucket["files"] += 1
            bucket["lines"] += entry.lines or 0
        groups[group] = {
            "files": len(members),
            "lines": sum(e.lines or 0 for e in members),
            "added": sum(e.added or 0 for e in members),
            "deleted": sum(e.deleted or 0 for e in members),
            "categories": dict(sorted(categories.items())),
        }
    return groups


def build_report(
    repo: Path, base_ref: str | None, head_ref: str, whole_tree: bool, checks: bool
) -> dict[str, Any]:
    head = resolve(repo, head_ref)
    base: str | None = None
    base_source = "given"
    if whole_tree:
        base_ref = None
        entries = tree_files(repo, head)
    else:
        if base_ref is None:
            base_source = "previous-release-tag"
            base_ref = previous_release_tag(repo, head)
            if base_ref is None:
                raise ScopeError(
                    f"no vX.Y.Z tag is reachable from {head_ref}: run `git fetch origin --tags`, "
                    "or pass --base"
                )
        base = resolve(repo, base_ref)
        entries = changed_files(repo, base, head)

    read = [e.path for e in entries if e.group in (REVIEW, SCAN) and e.status != "D"]
    blobs = read_blobs(repo, head, read)
    for entry in entries:
        if entry.path in blobs:
            entry.lines = count_lines(blobs[entry.path])

    in_scope = {e.path for e in entries if e.group in (REVIEW, SCAN)}
    dirty = uncommitted(repo) if resolve(repo, "HEAD") == head else []
    warnings = []
    if dirty:
        touched = [p for p in dirty if classify(p)[0] in (REVIEW, SCAN) or p in in_scope]
        if touched:
            warnings.append(
                "uncommitted changes are not part of what is reviewed: " + ", ".join(touched[:10])
            )

    report: dict[str, Any] = {
        "mode": "all" if whole_tree else "range",
        "base": {"ref": base_ref, "commit": base, "source": base_source} if base else None,
        "head": {"ref": head_ref, "commit": head},
        "range": f"{base_ref}..{head[:7]}" if base else None,
        "version": {
            "base": plugin_version(repo, base) if base else None,
            "head": plugin_version(repo, head),
        },
        "review_needed": any(e.group == REVIEW for e in entries),
        "groups": summarise(entries),
        "files": [asdict(e) for e in entries],
        "warnings": warnings,
    }
    if checks:
        report["checks"] = run_checks(repo, base, head, entries, blobs)
    return report


def render_text(report: dict[str, Any]) -> str:
    out: list[str] = []
    head = report["head"]
    if report["mode"] == "all":
        out.append(f"Release review scope: every file at {head['ref']} ({head['commit'][:7]})")
    else:
        base = report["base"]
        out.append(f"Release review scope: {report['range']}")
        found = base["source"] == "previous-release-tag"
        label = "previous release tag" if found else "starting point given"
        out.append(f"  {label}: {base['ref']} ({base['commit'][:7]})")
        out.append(f"  head: {head['ref']} ({head['commit'][:7]})")
    version = report["version"]
    if version["head"]:
        was = f", {version['base']} at the start of the range" if version["base"] else ""
        out.append(f"  plugin.json version at the head: {version['head']}{was}")

    for group in (REVIEW, SCAN, LISTED):
        summary = report["groups"][group]
        size = f"{summary['files']} files"
        if group != LISTED:
            size += f", {summary['lines']} lines"
        if report["mode"] == "range":
            size += f", +{summary['added']} -{summary['deleted']}"
        out.append("")
        out.append(f"{GROUP_TITLES[group]}: {size}")
        if group == LISTED:
            for category, bucket in summary["categories"].items():
                out.append(f"  {category:<16} {bucket['files']} files")
            continue
        for category, bucket in summary["categories"].items():
            out.append(f"  {category:<16} {bucket['files']} files, {bucket['lines']} lines")
        if report["mode"] == "range" or group == REVIEW:
            for entry in report["files"]:
                if entry["group"] != group:
                    continue
                change = ""
                if report["mode"] == "range":
                    plus = "?" if entry["added"] is None else entry["added"]
                    minus = "?" if entry["deleted"] is None else entry["deleted"]
                    change = f"{entry['status']} +{plus} -{minus}  "
                lines = "" if entry["lines"] is None else f"  ({entry['lines']} lines)"
                out.append(f"    {change}{entry['path']}{lines}")

    if "checks" in report:
        checks = report["checks"]
        out.append("")
        out.append("Pattern checks")
        hits = checks["secret_shaped_strings"]
        out.append(f"  secret-shaped strings: {len(hits)}")
        out += [f"    {h['path']}:{h['line']}  {h['pattern']} (value not shown)" for h in hits]
        out.append(f"  tracked files an ignore rule covers: {len(checks['tracked_but_ignored'])}")
        out += [f"    {p}" for p in checks["tracked_but_ignored"]]
        out.append(f"  file names that mark a private file: {len(checks['sensitive_names'])}")
        out += [f"    {p}" for p in checks["sensitive_names"]]
        unbounded = checks["unbounded_dependencies"]
        out.append(f"  dependencies with no upper bound: {len(unbounded)}")
        out += [f"    {d['table']}: {d['requirement']}" for d in unbounded]
        unpinned = checks["unpinned_actions"]
        out.append(f"  workflow actions not pinned to a commit: {len(unpinned)}")
        out += [f"    {a['path']}:{a['line']}  {a['uses']}" for a in unpinned]
        out += [f"  skipped - {reason}" for reason in checks["skipped"]]

    out += [f"WARNING: {warning}" for warning in report["warnings"]]
    out.append("")
    if report["review_needed"]:
        out.append("Review needed: code or supply-chain files are in scope.")
    else:
        out.append("No review needed: no code or supply-chain file is in scope.")
    return "\n".join(out)


def write_diff(repo: Path, report: dict[str, Any], destination: Path) -> int:
    """Write the diff of the "review" files; returns its size in bytes."""
    if report["base"] is None:
        raise ScopeError("--write-diff needs a range; with --all there is no diff to write")
    destination = destination if destination.is_absolute() else repo / destination
    try:
        inside = destination.resolve().relative_to(repo.resolve()).as_posix()
    except ValueError:
        inside = None
    if inside is not None:
        ignored = subprocess.run(
            [_git_exe(), "check-ignore", "--quiet", inside], cwd=repo, capture_output=True
        )
        if ignored.returncode != 0:
            raise ScopeError(
                f"refusing to write the diff to {inside}: git does not ignore that path. "
                "Write it under pipeline/ or outside the repository."
            )
    paths = [f["path"] for f in report["files"] if f["group"] == REVIEW]
    diff = b""
    if paths:
        diff = git_bytes(
            repo, "diff", "--no-renames", "--no-color", "-U10",
            report["base"]["commit"], report["head"]["commit"], "--", *paths,
        )  # fmt: skip
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(diff)
    return len(diff)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Scope and pattern checks of the release review (see the file header)."
    )
    parser.add_argument("--base", help="starting tag or commit (default: previous release tag)")
    parser.add_argument("--head", default="HEAD", help="commit under review (default: HEAD)")
    parser.add_argument("--all", action="store_true", help="every file at the head: the baseline")
    parser.add_argument("--checks", action="store_true", help="add the pattern checks")
    parser.add_argument("--json", action="store_true", help="print one JSON object")
    parser.add_argument("--write-diff", metavar="FILE", help="write the diff of the review files")
    parser.add_argument("--repo", default=str(REPO_ROOT), help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    repo = Path(args.repo)
    try:
        if args.all and args.base:
            raise ScopeError("--all reads the whole tree: it takes no --base")
        report = build_report(repo, args.base, args.head, args.all, args.checks)
        if args.write_diff:
            size = write_diff(repo, report, Path(args.write_diff))
            report["diff_file"] = {"path": args.write_diff, "bytes": size}
    except ScopeError as error:
        print(f"release-review-scope: {error}", file=sys.stderr)
        return EXIT_ERROR

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(render_text(report))
        if "diff_file" in report:
            print(f"Diff of the review files: {args.write_diff} ({report['diff_file']['bytes']} bytes)")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
