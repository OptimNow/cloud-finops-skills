"""scripts/sync_references.py bundles two reference folders as one catalogue.

The Claude plugin folder is capped in size, so some references live in
``library/references/`` instead of the plugin's ``references/``. The server, the
wheel and the hosted image serve the whole library: the sync copies both folders
into one flat ``data/``. These tests pin that, and the two ways it must refuse
rather than ship a bundle that silently lacks or overwrites a reference.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "sync_references.py"


@pytest.fixture()
def sync():
    spec = importlib.util.spec_from_file_location("sync_references_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _folder(path: Path, *names: str) -> Path:
    path.mkdir(parents=True)
    for name in names:
        (path / f"{name}.md").write_text(f"# {name} from {path.name}\n", encoding="utf-8")
    return path


def test_both_folders_land_in_one_bundle(sync, tmp_path):
    plugin = _folder(tmp_path / "plugin", "finops-a", "finops-b")
    library = _folder(tmp_path / "library", "finops-c")
    dest = tmp_path / "data"

    copied = sync._sync("references", plugin, dest, skip=set(), extra_src_dirs=(library,))

    assert copied == 3
    assert sorted(p.name for p in dest.glob("*.md")) == ["finops-a.md", "finops-b.md", "finops-c.md"]
    assert (dest / "finops-c.md").read_text(encoding="utf-8") == "# finops-c from library\n"


def test_a_file_that_left_both_folders_leaves_the_bundle(sync, tmp_path):
    plugin = _folder(tmp_path / "plugin", "finops-a")
    library = _folder(tmp_path / "library", "finops-c")
    dest = _folder(tmp_path / "data", "finops-gone")

    assert sync._sync("references", plugin, dest, skip=set(), extra_src_dirs=(library,)) == 2
    assert not (dest / "finops-gone.md").exists()


def test_the_same_name_in_both_folders_is_refused(sync, tmp_path, capsys):
    plugin = _folder(tmp_path / "plugin", "finops-a", "finops-b")
    library = _folder(tmp_path / "library", "finops-b")
    dest = _folder(tmp_path / "data", "finops-kept")

    assert sync._sync("references", plugin, dest, skip=set(), extra_src_dirs=(library,)) == -1
    assert "finops-b.md exists in both" in capsys.readouterr().err
    # Refused before anything was touched: the previous bundle is still whole.
    assert [p.name for p in dest.glob("*.md")] == ["finops-kept.md"]


def test_a_missing_library_folder_is_refused_when_the_plugin_folder_is_there(sync, tmp_path, capsys):
    plugin = _folder(tmp_path / "plugin", "finops-a")
    dest = _folder(tmp_path / "data", "finops-kept")

    result = sync._sync(
        "references", plugin, dest, skip=set(), extra_src_dirs=(tmp_path / "library",)
    )

    assert result == -1
    assert "is missing" in capsys.readouterr().err
    assert [p.name for p in dest.glob("*.md")] == ["finops-kept.md"]


def test_no_checkout_at_all_keeps_the_bundle_that_travelled_with_the_sdist(sync, tmp_path):
    dest = _folder(tmp_path / "data", "finops-a", "finops-c")

    result = sync._sync(
        "references",
        tmp_path / "plugin",
        dest,
        skip=set(),
        extra_src_dirs=(tmp_path / "library",),
    )

    assert result == 2
    assert sorted(p.name for p in dest.glob("*.md")) == ["finops-a.md", "finops-c.md"]


def test_the_real_checkout_declares_the_library_folder(sync):
    """The constant the build uses points at a folder that exists and is not empty."""
    assert sync.LIBRARY_REFERENCES_SRC.is_dir()
    assert any(sync.LIBRARY_REFERENCES_SRC.glob("*.md"))
    plugin_names = {p.name for p in sync.REFERENCES_SRC.glob("*.md")}
    library_names = {p.name for p in sync.LIBRARY_REFERENCES_SRC.glob("*.md")}
    assert not plugin_names & library_names
