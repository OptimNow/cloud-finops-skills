"""The release review reads the right files, and its pattern checks say what they found.

``scripts/release-review-scope.py`` is the part of the release review that needs no
model. A release pull request holds the version bump and nothing else, so the review
covers everything since the previous release tag; the script finds that tag, sorts the
changed files into what is read in full, what is only searched for secrets and what is
left alone, and runs the checks a pattern can decide. A file sorted into the wrong
group is a file nobody reviews, so these tests pin the sorting, the choice of the tag
and each check, on throwaway git repositories.

They load the script by path, since it is not part of the package.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "release-review-scope.py"
GIT = shutil.which("git")

pytestmark = pytest.mark.skipif(
    not SCRIPT.is_file() or GIT is None,
    reason="needs git and the repository scripts, which are not part of this checkout",
)

# Built at run time, so that this file holds no secret-shaped string of its own.
FAKE_AWS_KEY = "AK" + "IA" + "Q" * 16
FAKE_ASSIGNED = "api_key" + ' = "' + "z9" * 12 + '"'


@pytest.fixture(scope="module")
def scope():
    spec = importlib.util.spec_from_file_location("release_review_scope", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class Repo:
    """A small git repository in a temporary directory."""

    def __init__(self, root: Path):
        self.root = root
        root.mkdir(parents=True, exist_ok=True)
        self.git("init", "--quiet")
        for key, value in (
            ("user.email", "tests@example.com"),
            ("user.name", "Tests"),
            ("core.autocrlf", "false"),
            ("commit.gpgsign", "false"),
            ("tag.gpgsign", "false"),
        ):
            self.git("config", key, value)

    def git(self, *args: str) -> str:
        done = subprocess.run([GIT, *args], cwd=self.root, check=True, capture_output=True)
        return done.stdout.decode("utf-8")

    def write(self, path: str, text: str) -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.encode("utf-8"))

    def commit(self, files: dict[str, str], message: str = "change", force: bool = False) -> str:
        for path, text in files.items():
            self.write(path, text)
        self.git("add", "--all", *(["--force"] if force else []))
        self.git("commit", "--quiet", "--message", message)
        return self.git("rev-parse", "HEAD").strip()

    def tag(self, name: str) -> None:
        self.git("tag", name)


@pytest.fixture
def repo(tmp_path) -> Repo:
    """One release, v1.0.0, holding a server file, a guard, a workflow and a guide."""
    made = Repo(tmp_path / "repo")
    made.commit(
        {
            "mcp_server/src/cloud_finops_mcp/server.py": "def answer():\n    return 1\n",
            "scripts/check-something.sh": "#!/usr/bin/env bash\necho ok\n",
            ".github/workflows/ci.yml": "jobs:\n  a:\n    steps:\n      - run: echo ok\n",
            "docs/guide.md": "# Guide\n\nText.\n",
            ".gitignore": "pipeline/\n",
        },
        "first release",
    )
    made.tag("v1.0.0")
    return made


def _cli(repo: Repo, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--repo", str(repo.root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


# --------------------------------------------------------------- sorting of files


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("mcp_server/src/cloud_finops_mcp/tools.py", ("review", "served-code")),
        ("mcp_server/scripts/sync_references.py", ("review", "package-build")),
        ("install.sh", ("review", "installer")),
        (".github/workflows/ci.yml", ("review", "release-chain")),
        ("mcp_server/pyproject.toml", ("review", "manifest")),
        ("server.json", ("review", "manifest")),
        ("Dockerfile", ("review", "manifest")),
        (".gitignore", ("review", "manifest")),
        ("mcp_server/src/cloud_finops_mcp/data/.gitignore", ("review", "manifest")),
        ("plugins/cloud-finops/.claude-plugin/plugin.json", ("review", "manifest")),
        ("scripts/check-prices.py", ("review", "guards")),
        ("scripts/build-skill-zip.sh", ("review", "guards")),
        (".claude/settings.json", ("review", "agent-config")),
        (".claude/skills/release-review/SKILL.md", ("review", "agent-config")),
        (".claude/agents/release-security-reviewer.md", ("review", "agent-config")),
        ("REVIEW.md", ("review", "agent-config")),
        ("mcp_server/tests/test_tools.py", ("scan", "tests")),
        ("mcp_server/tests/fixtures/live_figures/llms.txt", ("scan", "data")),
        ("scripts/fixtures/prices/aws-nat.json", ("scan", "data")),
        ("scripts/price-manifest.yaml", ("scan", "data")),
        ("scripts/check-style-allow.txt", ("scan", "data")),
        ("plugins/cloud-finops/skills/cloud-finops/references/finops-aws.md", ("listed", "markdown")),
        ("library/references/finops-oci.md", ("listed", "markdown")),
        ("CLAUDE.md", ("listed", "markdown")),
        ("mcp_server/README.md", ("listed", "markdown")),
        ("llms.txt", ("listed", "markdown")),
        ("assets/fcp-coverage.svg", ("listed", "other")),
        ("plugins/cloud-finops/.claude-plugin/icon.svg", ("listed", "other")),
        (".github/ISSUE_TEMPLATE/question-not-covered.yml", ("listed", "other")),
    ],
)
def test_each_known_place_has_its_group(scope, path, expected):
    assert scope.classify(path) == expected


@pytest.mark.parametrize(
    "path",
    [
        "docs/helper.py",
        "plugins/cloud-finops/skills/cloud-finops/tool.sh",
        "library/data.json",
        "kiro/setup.ps1",
        "Makefile",
    ],
)
def test_code_in_a_new_place_is_reviewed_not_listed(scope, path):
    # The fallback is the safe side: what is not a document gets read.
    assert scope.classify(path) == ("review", "unclassified")


def test_every_tracked_file_of_this_repository_has_a_home(scope):
    listing = subprocess.run(
        [GIT, "-c", "core.quotepath=off", "ls-files", "-z"],
        cwd=REPO_ROOT,
        capture_output=True,
    )
    if listing.returncode != 0 or not listing.stdout:
        pytest.skip("not a git checkout")
    homeless = [
        path
        for path in listing.stdout.decode("utf-8").split("\0")
        if path and scope.classify(path)[1] == "unclassified"
    ]
    assert homeless == [], (
        "A file that is not a document sits outside the places the release review knows. "
        "It is reviewed all the same, as 'unclassified'; give it a category in classify(), "
        "in scripts/release-review-scope.py."
    )


# ------------------------------------------------------------- the previous release


def test_the_previous_release_is_the_highest_version_not_the_latest_tag(scope, repo):
    repo.commit({"docs/guide.md": "# Guide\n\nMore.\n"})
    repo.tag("v1.10.0")
    repo.commit({"docs/guide.md": "# Guide\n\nEven more.\n"})
    repo.tag("v1.9.0")  # tagged later, lower version
    repo.tag("v1.11.0-rc1")  # not a release tag
    repo.tag("v2-draft")

    assert scope.previous_release_tag(repo.root, "HEAD") == "v1.10.0"


def test_a_tag_on_another_branch_is_not_the_previous_release(scope, repo):
    repo.git("checkout", "--quiet", "-b", "side")
    repo.commit({"docs/side.md": "side\n"})
    repo.tag("v9.0.0")
    repo.git("checkout", "--quiet", "-")
    repo.commit({"docs/guide.md": "# Guide\n\nMain line.\n"})

    assert scope.previous_release_tag(repo.root, "HEAD") == "v1.0.0"


def test_without_a_release_tag_the_script_says_how_to_get_one(tmp_path):
    bare = Repo(tmp_path / "untagged")
    bare.commit({"install.sh": "echo hi\n"})

    result = _cli(bare)

    assert result.returncode == 2
    assert "git fetch origin --tags" in result.stderr


def test_an_unknown_base_is_an_error_not_an_empty_scope(repo):
    result = _cli(repo, "--base", "v0.0.1")

    assert result.returncode == 2
    assert "v0.0.1" in result.stderr


# ----------------------------------------------------------------- what is in scope


def test_a_markdown_only_range_needs_no_review(scope, repo):
    repo.commit({"docs/guide.md": "# Guide\n\nRewritten.\n", "docs/new.md": "new\n"})

    report = scope.build_report(repo.root, None, "HEAD", False, False)

    assert report["base"]["ref"] == "v1.0.0"
    assert report["base"]["source"] == "previous-release-tag"
    assert report["review_needed"] is False
    assert report["groups"]["listed"]["files"] == 2
    assert "previous release tag: v1.0.0" in scope.render_text(report)
    assert "No review needed" in scope.render_text(report)


def test_a_given_starting_point_is_not_called_a_release_tag(scope, repo):
    first = repo.git("rev-parse", "HEAD").strip()
    repo.commit({"install.sh": "echo hi\n"})

    report = scope.build_report(repo.root, first, "HEAD", False, False)

    assert report["base"]["source"] == "given"
    assert "starting point given" in scope.render_text(report)
    assert "previous release tag" not in scope.render_text(report)


def test_a_code_change_is_in_scope_with_its_counts(scope, repo):
    repo.commit(
        {
            "mcp_server/src/cloud_finops_mcp/server.py": "def answer():\n    return 2\n\n\nX = 1\n",
            "docs/guide.md": "# Guide\n\nRewritten.\n",
        }
    )

    report = scope.build_report(repo.root, None, "HEAD", False, False)
    [server] = [f for f in report["files"] if f["group"] == "review"]

    assert report["review_needed"] is True
    assert server["path"] == "mcp_server/src/cloud_finops_mcp/server.py"
    assert (server["status"], server["added"], server["deleted"], server["lines"]) == ("M", 4, 1, 5)
    assert report["range"].startswith("v1.0.0..")
    assert "Review needed" in scope.render_text(report)


def test_a_renamed_file_is_read_as_a_new_one(scope, repo):
    repo.git("mv", "scripts/check-something.sh", "scripts/check-other.sh")
    repo.commit({})

    report = scope.build_report(repo.root, None, "HEAD", False, False)
    statuses = {f["path"]: f["status"] for f in report["files"]}

    assert statuses == {"scripts/check-something.sh": "D", "scripts/check-other.sh": "A"}


def test_all_reads_the_whole_tree_and_takes_no_base(scope, repo):
    report = scope.build_report(repo.root, None, "HEAD", True, False)

    assert report["mode"] == "all" and report["base"] is None
    assert report["groups"]["review"]["files"] == 4  # server, guard, workflow, .gitignore
    assert report["groups"]["listed"]["files"] == 1
    assert _cli(repo, "--all", "--base", "v1.0.0").returncode == 2


def test_uncommitted_code_is_reported_as_outside_the_review(scope, repo):
    repo.write("install.sh", "echo not committed\n")

    report = scope.build_report(repo.root, None, "HEAD", False, False)

    assert report["review_needed"] is False
    assert any("install.sh" in warning for warning in report["warnings"])


# ------------------------------------------------------------------ pattern checks


def test_a_secret_shaped_line_is_located_and_its_value_never_printed(repo):
    repo.commit({"mcp_server/tests/test_x.py": f'OLD = 1\nKEY = "{FAKE_AWS_KEY}"\n{FAKE_ASSIGNED}\n'})

    text = _cli(repo, "--checks")
    as_json = _cli(repo, "--checks", "--json")
    hits = json.loads(as_json.stdout)["checks"]["secret_shaped_strings"]

    assert text.returncode == 0 and as_json.returncode == 0
    assert hits == [
        {"path": "mcp_server/tests/test_x.py", "line": 2, "pattern": "aws-access-key-id"},
        {"path": "mcp_server/tests/test_x.py", "line": 3, "pattern": "assigned-secret"},
    ]
    assert "mcp_server/tests/test_x.py:2  aws-access-key-id" in text.stdout
    for output in (text.stdout, text.stderr, as_json.stdout):
        assert FAKE_AWS_KEY not in output
        assert "z9z9" not in output


def test_a_range_reads_added_lines_and_the_baseline_reads_everything(scope, repo):
    repo.commit({"scripts/old.py": f'KEY = "{FAKE_AWS_KEY}"\n'})
    repo.tag("v1.1.0")
    repo.commit({"scripts/old.py": f'KEY = "{FAKE_AWS_KEY}"\nOTHER = 2\n'})

    in_range = scope.build_report(repo.root, None, "HEAD", False, True)
    baseline = scope.build_report(repo.root, None, "HEAD", True, True)

    assert in_range["checks"]["secret_shaped_strings"] == []
    assert baseline["checks"]["secret_shaped_strings"] == [
        {"path": "scripts/old.py", "line": 1, "pattern": "aws-access-key-id"}
    ]


def test_placeholders_and_workflow_secrets_are_not_hits(scope):
    lines = [
        (1, 'token: "${{ secrets.FLY_API_TOKEN }}"'),
        (2, 'api_key = "<YOUR_KEY_GOES_HERE_PLEASE>"'),
        (3, "password = os.environ['PASSWORD']"),
        (4, 'Authorization: "Bearer $VENDOR_KEY_FROM_THE_ENVIRONMENT"'),
    ]

    assert scope.secret_hits("x.yml", lines) == []


def test_private_file_names_are_flagged_and_lookalikes_are_not(scope):
    flagged = ["config/.env", ".env.production", "pipeline/notes.md", "keys/id_rsa", "x/server.pem"]
    harmless = ["scripts/check-env.sh", "docs/pipeline.md", "mcp_server/src/keys.py", ".envrc.md"]

    assert scope.sensitive_paths(flagged + harmless) == sorted(flagged)


def test_a_tracked_file_under_an_ignored_folder_is_reported(scope, repo):
    repo.commit({"pipeline/private-notes.md": "not for the public tree\n"}, force=True)

    report = scope.build_report(repo.root, None, "HEAD", False, True)

    assert report["checks"]["tracked_but_ignored"] == ["pipeline/private-notes.md"]
    assert report["checks"]["sensitive_names"] == ["pipeline/private-notes.md"]


def test_dependencies_without_an_upper_bound_are_named_by_table(scope):
    if scope.tomllib is None:
        pytest.skip("tomllib needs Python 3.11")
    pyproject = """
[build-system]
requires = ["hatchling>=1.27,<2", "some-plugin"]

[project]
dependencies = [
  "mcp>=1.28,<2",
  "pyyaml==6.0.2",
  "compatible~=1.4",
  "marker-only>=1; python_version < '3.11'",
]

[project.optional-dependencies]
dev = ["pytest>=7.4", "ruff>=0.5,<1"]
"""

    assert scope.unbounded_dependencies(pyproject) == [
        {"table": "build-system.requires", "requirement": "some-plugin"},
        {"table": "project.dependencies", "requirement": "marker-only>=1; python_version < '3.11'"},
        {"table": "project.optional-dependencies.dev", "requirement": "pytest>=7.4"},
    ]


def test_an_action_on_a_tag_or_a_branch_is_reported(scope):
    workflow = "\n".join(
        [
            "jobs:",
            "  a:",
            "    steps:",
            "      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1",
            "      - uses: actions/setup-python@v5",
            "      - name: local",
            "        uses: ./.github/actions/local",
            "      - uses: docker://alpine:3.20",
            "      - uses: someone/thing@main",
        ]
    )

    assert scope.unpinned_actions(".github/workflows/x.yml", workflow) == [
        {"path": ".github/workflows/x.yml", "line": 5, "uses": "actions/setup-python@v5"},
        {"path": ".github/workflows/x.yml", "line": 9, "uses": "someone/thing@main"},
    ]


def test_the_checks_of_a_range_look_only_at_what_the_range_changed(scope, repo):
    repo.commit(
        {
            "mcp_server/pyproject.toml": '[project]\ndependencies = ["unbounded"]\n',
            ".github/workflows/old.yml": "steps:\n  - uses: someone/thing@v1\n",
        }
    )
    repo.tag("v1.1.0")
    repo.commit({"docs/guide.md": "# Guide\n\nOnly prose moved.\n"})

    checks = scope.build_report(repo.root, None, "HEAD", False, True)["checks"]

    assert checks["unbounded_dependencies"] == []
    assert checks["unpinned_actions"] == []


# ----------------------------------------------------------------------- the diff


def test_the_diff_goes_to_an_ignored_path_and_holds_the_review_files_only(repo, tmp_path):
    repo.commit(
        {
            "mcp_server/src/cloud_finops_mcp/server.py": "def answer():\n    return 3\n",
            "docs/guide.md": "# Guide\n\nRewritten.\n",
        }
    )

    result = _cli(repo, "--write-diff", "pipeline/release-review/range.diff")
    diff = (repo.root / "pipeline/release-review/range.diff").read_text(encoding="utf-8")

    assert result.returncode == 0, result.stderr
    assert "return 3" in diff and "server.py" in diff
    assert "guide.md" not in diff
    assert _cli(repo, "--write-diff", str(tmp_path / "outside.diff")).returncode == 0


def test_the_diff_is_refused_where_git_would_track_it(repo):
    repo.commit({"install.sh": "echo changed\n"})

    result = _cli(repo, "--write-diff", "docs/range.diff")

    assert result.returncode == 2
    assert "git does not ignore" in result.stderr
    assert not (repo.root / "docs/range.diff").exists()
