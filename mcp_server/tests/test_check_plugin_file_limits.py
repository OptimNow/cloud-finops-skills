"""The plugin folder's size ceiling, exercised on small git repositories.

``scripts/check-plugin-file-limits.sh`` measures what git stores under
``plugins/cloud-finops/`` and fails above 2,000,000 bytes. Claude's plugin
directory stopped publishing new versions once the folder passed about 2 MiB
(November 2026), and for a month the check only warned, so nothing stopped the
folder from growing. These tests pin the three outcomes: under the ceiling,
close to it, over it.

Each test builds a throwaway repository holding a copy of the script and a fake
plugin folder, so the real ceilings are the ones exercised: the script has no
switch that moves them.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "check-plugin-file-limits.sh"
PLUGIN_DIR = "plugins/cloud-finops"

# Looked up on PATH rather than left to the OS: on Windows a bare "bash" can
# resolve to the WSL launcher, which does not see the temporary directory.
BASH = shutil.which("bash")
GIT = shutil.which("git")

pytestmark = pytest.mark.skipif(BASH is None or GIT is None, reason="needs bash and git")


def _repo(tmp_path: Path, file_sizes: list[int]) -> Path:
    """A git repository whose plugin folder holds one text file per given size."""
    (tmp_path / "scripts").mkdir()
    # Bytes in, bytes out: the script must keep its LF endings wherever the test runs.
    (tmp_path / "scripts" / SCRIPT.name).write_bytes(SCRIPT.read_bytes().replace(b"\r\n", b"\n"))
    plugin = tmp_path / PLUGIN_DIR
    plugin.mkdir(parents=True)
    for index, size in enumerate(file_sizes):
        (plugin / f"reference-{index}.md").write_bytes(b"a" * size)

    def git(*args: str) -> None:
        subprocess.run([GIT, *args], cwd=tmp_path, check=True, capture_output=True)

    git("init", "--quiet")
    # The total is read from the index as git stores it; keep the bytes as written.
    git("config", "core.autocrlf", "false")
    git("add", "--all")
    return tmp_path


def _run(repo: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [BASH, f"scripts/{SCRIPT.name}"],
        cwd=repo,
        capture_output=True,
        text=True,
        # As outside GitHub Actions: no annotation lines, nothing added to the
        # step summary of the run these tests are part of.
        env={**os.environ, "GITHUB_ACTIONS": "", "GITHUB_STEP_SUMMARY": ""},
    )


def test_a_small_folder_passes(tmp_path):
    result = _run(_repo(tmp_path, [50_000, 50_000]))

    assert result.returncode == 0, result.stderr
    assert "TOTAL: 100000 bytes" in result.stdout
    assert "1900000 bytes left under the ceiling of 2000000" in result.stdout
    assert "Largest files" not in result.stdout


def test_a_folder_close_to_the_ceiling_passes_with_a_warning(tmp_path):
    # 1,920,000 bytes: above the 1,900,000 warning line, under the ceiling.
    result = _run(_repo(tmp_path, [240_000] * 8))

    assert result.returncode == 0, result.stderr
    assert "TOTAL: 1920000 bytes" in result.stdout
    assert "80000 bytes left under the ceiling of 2000000" in result.stdout
    assert "Move the next reference to library/references/" in result.stdout
    assert "Largest files" in result.stdout


def test_a_folder_over_the_ceiling_fails(tmp_path):
    # 2,070,000 bytes in nine files, each under the 256 KiB per-file limit, so
    # the total is the only rule broken.
    result = _run(_repo(tmp_path, [230_000] * 9))

    assert result.returncode == 1
    assert "TOTAL: 2070000 bytes" in result.stdout
    assert "70000 bytes over the ceiling of 2000000" in result.stdout
    assert "over its size ceiling" in result.stderr
    assert "library/references/" in result.stderr
    assert "TOO BIG" not in result.stderr


def test_one_byte_over_the_ceiling_fails_and_the_ceiling_itself_passes(tmp_path):
    at = tmp_path / "at"
    over = tmp_path / "over"
    at.mkdir()
    over.mkdir()
    eight = [240_000] * 8  # 1,920,000

    assert _run(_repo(at, [*eight, 80_000])).returncode == 0
    assert _run(_repo(over, [*eight, 80_001])).returncode == 1


def test_the_per_file_limit_still_fails_on_its_own(tmp_path):
    result = _run(_repo(tmp_path, [262_145]))

    assert result.returncode == 1
    assert "TOO BIG" in result.stderr
    assert "over its size ceiling" not in result.stderr
