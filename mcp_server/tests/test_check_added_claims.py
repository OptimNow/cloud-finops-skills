"""Tests of scripts/check-added-claims.py: an added date or figure must come from the sources.

Each test builds a small git repository in a temporary folder, commits a base, changes
the library, and runs the check against that base.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "check-added-claims.py"
REF = "plugins/cloud-finops/skills/cloud-finops/references/finops-demo.md"
LIB = "library/references/finops-demo-library.md"
YAML = "scripts/provider-changes.yaml"
WHATS_NEW = "library/references/finops-whats-new.md"


@pytest.fixture(scope="module")
def check():
    spec = importlib.util.spec_from_file_location("check_added_claims", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["check_added_claims"] = mod  # dataclasses look their module up there
    spec.loader.exec_module(mod)
    return mod


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture()
def repo(tmp_path):
    root = tmp_path / "repo"
    for path, text in {
        REF: "# Demo\n\nStorage moved to a new tier on 1 March 2026 at 40% less.\n",
        LIB: "# Library demo\n\nA reservation covers 1,500 units.\n",
        YAML: "entries:\n  - date: \"2026-03-01\"\n    change: \"Old entry\"\n",
        WHATS_NEW: "# What's new\n\n| 2026-03-01 | Old entry |\n",
    }.items():
        f = root / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    _git(root, "init", "-q", "-b", "main")
    _git(root, "-c", "user.email=t@example.com", "-c", "user.name=t", "add", "-A")
    _git(root, "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-q", "-m", "base")
    return root


def _append(root: Path, path: str, text: str) -> None:
    f = root / path
    f.parent.mkdir(parents=True, exist_ok=True)
    with f.open("a", encoding="utf-8") as h:
        h.write(text)


def _sources(tmp_path: Path, text: str) -> Path:
    p = tmp_path / "sources.md"
    p.write_text(text, encoding="utf-8")
    return p


def _run(check, root, sources, today="2026-12-26"):
    return check.main(["--repo", str(root), "--base", "main", "--sources", str(sources), "--today", today])


# --------------------------------------------------------------- normalisation (ported)


def test_three_spellings_of_a_date_are_one_claim(check):
    for text in ("1 February 2027", "February 1, 2027", "2027-02-01"):
        assert check.extract_dates(text) == {"2027-02-01", "2027-02"}


def test_three_spellings_of_a_figure_are_one_claim(check):
    for text in ("2,500 WCUs", "2500 WCU", "2,500 WCU"):
        assert "2500 wcu" in check.extract_figures(text)


def test_a_bare_year_is_not_a_figure(check):
    assert check.extract_figures("since 2026") == set()


# --------------------------------------------------------------------------- the check


def test_a_figure_from_the_sources_passes(check, repo, tmp_path, capsys):
    _append(repo, REF, "From 1 February 2027 the new tier costs 25% less.\n")
    src = _sources(tmp_path, 'Quote: "Beginning February 1, 2027, the price is 25% lower" (read 26 December 2026)')
    assert _run(check, repo, src) == 0
    assert "every added date and figure" in capsys.readouterr().out


def test_an_invented_date_is_printed_with_its_file_and_line(check, repo, tmp_path, capsys):
    _append(repo, REF, "As of March 2026 the tier is 25% cheaper.\n")
    src = _sources(tmp_path, "The tier is 25% cheaper (read 26 December 2026).")
    assert _run(check, repo, src) == 0  # March 2026 is already in the file: not invented

    _append(repo, REF, "The change took effect on 9 September 2026.\n")
    assert _run(check, repo, src) == 1
    out = capsys.readouterr().out
    assert f"{REF}:5" in out
    assert "2026-09-09" in out


def test_a_figure_already_in_the_file_passes(check, repo, tmp_path):
    _append(repo, LIB, "Above 1500 units the second reservation applies.\n")
    assert _run(check, repo, _sources(tmp_path, "no figures here")) == 0


def test_the_run_date_is_allowed_as_a_read_date(check, repo, tmp_path):
    _append(repo, REF, "Read on 26 December 2026.\n")
    assert _run(check, repo, _sources(tmp_path, "nothing dated"), today="2026-12-26") == 0
    assert _run(check, repo, _sources(tmp_path, "nothing dated"), today="2026-12-27") == 1


def test_a_new_untracked_playbook_is_checked_whole(check, repo, tmp_path, capsys):
    _append(repo, "plugins/cloud-finops/skills/cloud-finops/playbooks/demo-waste.md",
            "# Demo waste\n\nIdle for 14 days costs 3x more.\n")
    assert _run(check, repo, _sources(tmp_path, "idle for 14 days")) == 1
    assert "3x" in capsys.readouterr().out


def test_a_yaml_entry_is_checked_and_the_generated_file_is_not(check, repo, tmp_path):
    _append(repo, YAML, "  - date: \"2026-12-14\"\n    change: \"New entry\"\n")
    _append(repo, WHATS_NEW, "| 2026-12-14 | New entry |\n")
    assert _run(check, repo, _sources(tmp_path, "announced on 14 December 2026")) == 0
    assert _run(check, repo, _sources(tmp_path, "announced in December")) == 1


def test_a_change_outside_the_library_is_not_checked(check, repo, tmp_path):
    _append(repo, "docs/notes.md", "Released on 3 May 2031 at 99% off.\n")
    assert _run(check, repo, _sources(tmp_path, "nothing")) == 0


def test_no_sources_file_cannot_run(check, repo, capsys):
    assert check.main(["--repo", str(repo), "--base", "main"]) == 2
    assert "no --sources" in capsys.readouterr().out


def test_an_unknown_base_cannot_run(check, repo, tmp_path):
    assert check.main(["--repo", str(repo), "--base", "no-such-ref",
                       "--sources", str(_sources(tmp_path, "x"))]) == 2
