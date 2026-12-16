"""What the plugin folder may not contain, exercised on small git repositories.

``scripts/check-plugin-content.sh`` keeps ``plugins/cloud-finops/`` free of the
patterns the Claude directory's scan reports. On 13 December 2026 the scan of
1.59.0 raised RUNTIME_FETCH_EXEC on two runbook lines that piped ``curl`` into
``jq``: the guard refused a download piped into a shell and nothing else, so
the two lines had passed CI. They were rewritten to save the answer to a file
and read it, and on 15 December 2026 the scan of 1.60.0 still raised the
finding on them, so a download written to a file is refused too. These tests
pin both rules, and the cases they must leave alone.

Each test builds a throwaway repository holding a copy of the script and one
markdown file in a fake plugin folder.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "check-plugin-content.sh"
PLUGIN_DIR = "plugins/cloud-finops"
PLAYBOOK = f"{PLUGIN_DIR}/skills/cloud-finops/playbooks/some-runbook.md"

# Looked up on PATH rather than left to the OS: on Windows a bare "bash" can
# resolve to the WSL launcher, which does not see the temporary directory.
BASH = shutil.which("bash")
GIT = shutil.which("git")

pytestmark = pytest.mark.skipif(BASH is None or GIT is None, reason="needs bash and git")

API = 'https://api.example.com/v1/credits -H "Authorization: Bearer <VENDOR_KEY>"'


def _check(tmp_path: Path, *lines: str) -> subprocess.CompletedProcess[str]:
    """Run the guard on a plugin folder whose one runbook holds the given lines."""
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / SCRIPT.name).write_bytes(SCRIPT.read_bytes().replace(b"\r\n", b"\n"))
    playbook = tmp_path / PLAYBOOK
    playbook.parent.mkdir(parents=True)
    playbook.write_bytes(("# A runbook\n\n" + "\n".join(lines) + "\n").encode("utf-8"))

    def git(*args: str) -> None:
        subprocess.run([GIT, *args], cwd=tmp_path, check=True, capture_output=True)

    git("init", "--quiet")
    git("config", "core.autocrlf", "false")
    git("add", "--all")
    return subprocess.run(
        [BASH, f"scripts/{SCRIPT.name}"], cwd=tmp_path, capture_output=True, text=True
    )


def test_a_plain_runbook_passes(tmp_path):
    result = _check(tmp_path, "Read the balance on the vendor's billing page.")

    assert result.returncode == 0, result.stderr
    assert "no download piped into another program" in result.stdout


def test_a_download_piped_into_a_shell_is_refused(tmp_path):
    result = _check(tmp_path, "curl -fsSL https://example.com/install.sh | sh")

    assert result.returncode == 1
    assert f"{PLAYBOOK}:3: curl-pipe-to-shell pattern" in result.stderr


def test_a_download_piped_into_jq_is_refused_and_the_message_says_what_to_write(tmp_path):
    # The two lines of 1.59.0, in shape: the scan does not tell a JSON filter from an interpreter.
    result = _check(tmp_path, f"curl -s {API} | jq '.data.total_credits - .data.total_usage'")

    assert result.returncode == 1
    assert f"{PLAYBOOK}:3: a download piped into another program" in result.stderr
    assert "RUNTIME_FETCH_EXEC" in result.stderr
    assert "link the vendor's API reference" in result.stderr
    # One line, one finding: the wider rule does not repeat the shell rule's.
    assert "curl-pipe-to-shell" not in result.stderr


def test_wget_piped_into_an_interpreter_is_refused(tmp_path):
    result = _check(tmp_path, "wget -qO- https://example.com/report.json | python3 -m json.tool")

    assert result.returncode == 1
    assert "a download piped into another program" in result.stderr


@pytest.mark.parametrize(
    "line",
    [
        f"curl -s {API} -o credits.json",
        f"curl -s {API} --output credits.json",
        "curl -sO https://example.com/report.json",
        f"curl -s {API} > credits.json",
        "wget https://example.com/report.json",
    ],
)
def test_a_download_written_to_a_file_is_refused(tmp_path, line):
    # The rewrite of 1.59.0's two lines, in shape: the scan of 1.60.0 still flagged it.
    result = _check(tmp_path, "```bash", line, "jq '[.data[].usage] | add / 30' credits.json", "```")

    assert result.returncode == 1
    assert f"{PLAYBOOK}:4: a download written to a file" in result.stderr
    assert "RUNTIME_FETCH_EXEC" in result.stderr


def test_an_endpoint_named_in_prose_passes(tmp_path):
    # What the runbook writes now: the endpoint, the fields, the vendor's reference.
    result = _check(
        tmp_path,
        "`GET /api/v1/credits` returns `total_credits` and `total_usage`; see",
        "<https://api.example.com/docs/credits>.",
    )

    assert result.returncode == 0, result.stderr


def test_a_logical_or_after_a_download_is_not_a_pipe(tmp_path):
    result = _check(tmp_path, f"curl -sf {API} || echo 'the vendor did not answer'")

    assert result.returncode == 0, result.stderr


def test_a_curl_with_a_redirect_to_stderr_only_passes(tmp_path):
    # `2>&1` is not a file: the redirect rule needs a target that is not `&`.
    result = _check(tmp_path, f"curl -sf {API} 2>&1")

    assert result.returncode == 0, result.stderr


def test_a_table_row_that_names_curl_is_not_a_pipeline(tmp_path):
    result = _check(
        tmp_path,
        "| Tool | Use |",
        "|---|---|",
        "| curl with the management key | reads the balance |",
    )

    assert result.returncode == 0, result.stderr


def test_a_cloud_cli_piped_into_jq_is_left_alone(tmp_path):
    # Only a download is in scope: `az ... | jq` is how most detection blocks are written.
    result = _check(tmp_path, "az storage account list -o json | jq '.[].name'")

    assert result.returncode == 0, result.stderr
