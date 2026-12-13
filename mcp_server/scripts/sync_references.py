#!/usr/bin/env python3
"""Copy ``plugins/cloud-finops/skills/cloud-finops/references/*.md``, ``library/references/*.md`` and
``plugins/cloud-finops/skills/cloud-finops/playbooks/*.md`` into the bundled ``data/`` folder.

The references live in two folders: the ones the Claude plugin bundles, and the
ones it leaves out to stay under the directory's size ceiling (``library/``).
The bundle is the whole library, so both are copied into one flat ``data/``.

Runs automatically before each wheel build (declared in ``pyproject.toml`` as a
``hatch-build-scripts`` hook). Also intended to be run manually after
``pip install -e .`` so the editable install picks up the latest reference
content::

    python scripts/sync_references.py

The script is idempotent and clears the destination folders first to drop
files that have been removed upstream. The ``playbooks/README.md`` file is
intentionally skipped: it documents the format for human contributors and is
not a runbook the agent should retrieve.
"""

from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
REFERENCES_SRC = REPO_ROOT / "plugins" / "cloud-finops" / "skills" / "cloud-finops" / "references"
# The references the Claude plugin does not bundle (its folder has a size
# ceiling, see scripts/check-plugin-file-limits.sh). They are part of the
# library all the same: the server, the wheel and the installer serve both
# folders as one catalogue.
LIBRARY_REFERENCES_SRC = REPO_ROOT / "library" / "references"
PLAYBOOKS_SRC = REPO_ROOT / "plugins" / "cloud-finops" / "skills" / "cloud-finops" / "playbooks"
PLUGIN_JSON = REPO_ROOT / "plugins" / "cloud-finops" / ".claude-plugin" / "plugin.json"

DATA_ROOT = Path(__file__).resolve().parents[1] / "src" / "cloud_finops_mcp" / "data"
REFERENCES_DEST = DATA_ROOT
PLAYBOOKS_DEST = DATA_ROOT / "playbooks"
STAMP_FILE = DATA_ROOT / "content_version.txt"


def _sync(
    label: str,
    src_dir: Path,
    dest_dir: Path,
    *,
    skip: set[str],
    extra_src_dirs: tuple[Path, ...] = (),
) -> int:
    """Mirror ``*.md`` from ``src_dir`` and ``extra_src_dirs`` into ``dest_dir``.

    Returns the number of files copied, or -1 if the source could not supply
    any content. Falls back gracefully when ``src_dir`` is missing
    (sdist-build case) but ``dest_dir`` is already populated.

    ``extra_src_dirs`` are folders that belong to the same catalogue as
    ``src_dir``. When ``src_dir`` is there, each of them must be too, and no
    file name may appear in two folders: a missing folder or a clash would
    ship a bundle that silently lacks or overwrites a reference.
    """
    dest_dir.mkdir(parents=True, exist_ok=True)
    existing = [p for p in dest_dir.glob("*.md")]

    if not src_dir.is_dir():
        if existing:
            print(
                f"[sync_references] {label}: source missing; using "
                f"{len(existing)} pre-bundled file(s) at {dest_dir}"
            )
            return len(existing)
        print(
            f"[sync_references] {label}: source directory not found and no "
            f"pre-bundled files present: {src_dir}",
            file=sys.stderr,
        )
        return -1

    # Resolve the candidate list before touching the destination. An existing
    # but empty source would otherwise wipe the bundle and report success,
    # producing a wheel with an empty catalogue that only fails at runtime.
    for extra in extra_src_dirs:
        if not extra.is_dir():
            print(
                f"[sync_references] {label}: {extra} is missing while {src_dir} "
                f"is present. Both folders make up the catalogue; refusing to "
                f"build a bundle without one of them.",
                file=sys.stderr,
            )
            return -1

    candidates = []
    seen: dict[str, Path] = {}
    for folder in (src_dir, *extra_src_dirs):
        for src in sorted(folder.glob("*.md")):
            if src.name in skip:
                continue
            # Skip symlinks: a malicious *.md symlink landed in the skill dir
            # (via a bad PR) would otherwise have its target's content copied
            # verbatim into the published wheel. We only ship real reference files.
            if src.is_symlink():
                print(f"[sync_references] {label}: skipping symlink {src.name}")
                continue
            if src.name in seen:
                print(
                    f"[sync_references] {label}: {src.name} exists in both "
                    f"{seen[src.name].parent} and {folder}. A reference lives in "
                    f"one folder only.",
                    file=sys.stderr,
                )
                return -1
            seen[src.name] = src
            candidates.append(src)

    if not candidates:
        print(
            f"[sync_references] {label}: source directory exists but contains "
            f"no eligible *.md files: {src_dir}. Refusing to empty the bundle "
            f"at {dest_dir} ({len(existing)} file(s) left untouched).",
            file=sys.stderr,
        )
        return -1

    # Wipe stale .md files so deletions upstream propagate to the bundle.
    for stale in existing:
        stale.unlink()

    for src in candidates:
        shutil.copy2(src, dest_dir / src.name)

    copied = len(candidates)
    print(f"[sync_references] {label}: copied {copied} file(s) to {dest_dir}")
    return copied


def _content_version() -> str:
    """The released version the content belongs to, from plugin.json.

    plugin.json is the canonical version holder (the release train bumps it
    and everything else follows). It is absent when building from an sdist,
    where the repo is not around - the caller falls back to the stamp that
    travelled with the pre-bundled data.

    A plugin.json that parses to something other than an object raises
    TypeError on the subscript, so that is caught too: a malformed version
    holder must degrade to "unknown", never fail the build.
    """
    try:
        return str(json.loads(PLUGIN_JSON.read_text(encoding="utf-8"))["version"])
    except (OSError, KeyError, TypeError, ValueError):
        return "unknown"


def _write_stamp(refs: int, playbooks: int) -> None:
    """Record what was synced, so a running server can say what it serves.

    The server logs this file at startup (see ``server._warm_indexes``). It
    exists because a stale bundle is otherwise invisible from the outside:
    the 2026-08-19 audit had to fingerprint deployments by per-file line
    counts to discover they were serving content two releases old.
    """
    version = _content_version()
    if version == "unknown" and STAMP_FILE.exists():
        # sdist rebuild: no repo, no plugin.json - keep the stamp written at
        # original build time rather than overwriting it with "unknown".
        print(f"[sync_references] keeping existing stamp at {STAMP_FILE}")
        return
    synced_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    STAMP_FILE.write_text(
        f"version: {version}\n"
        f"synced_at: {synced_at}\n"
        f"references: {refs}\n"
        f"playbooks: {max(playbooks, 0)}\n",
        encoding="utf-8",
    )
    print(f"[sync_references] wrote {STAMP_FILE} (version {version}, synced {synced_at})")


def main() -> int:
    refs = _sync(
        "references",
        REFERENCES_SRC,
        REFERENCES_DEST,
        skip=set(),
        extra_src_dirs=(LIBRARY_REFERENCES_SRC,),
    )
    playbooks = _sync(
        "playbooks", PLAYBOOKS_SRC, PLAYBOOKS_DEST, skip={"README.md"}
    )

    if refs < 0:
        # Either the source is missing with nothing pre-bundled, or it is
        # present but empty. Both would ship a server with no catalogue, so
        # the build fails here rather than at first query.
        return 1
    _write_stamp(refs, playbooks)
    if playbooks < 0:
        # Playbooks are optional - older skill versions may not have shipped
        # them. Warn but do not fail the build.
        print(
            "[sync_references] WARNING: playbooks unavailable; the MCP "
            "server will still expose references but list_playbooks() will "
            "be empty.",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
