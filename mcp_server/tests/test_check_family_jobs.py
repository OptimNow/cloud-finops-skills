"""scripts/check-family-jobs.py says what needs a hand, and never calls "not read" fine.

The script reads the scheduled jobs of five repositories in one pass. On the day it was
written two weekly pull requests had waited 17 days and a deploy had stopped behind a
red branch, unseen. These tests hold its verdicts and its exit codes on scripted GitHub
answers: no network. They load the script by path, since it is not part of the package.
"""

from __future__ import annotations

import datetime as dt
import importlib.util
import io
import sys
import urllib.error
import urllib.parse
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "check-family-jobs.py"

pytestmark = pytest.mark.skipif(
    not SCRIPT.is_file(), reason="repository scripts are not part of this checkout"
)

NOW = dt.datetime(2026, 11, 16, 8, 12, tzinfo=dt.timezone.utc)  # a Monday morning


@pytest.fixture()
def check(monkeypatch):
    spec = importlib.util.spec_from_file_location("check_family_jobs_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "check_family_jobs_under_test", module)
    spec.loader.exec_module(module)
    return module


def _run(day: str, conclusion: str = "success", event: str = "schedule", status: str = "completed"):
    return {
        "id": 1,
        "created_at": f"{day}T06:00:00Z",
        "conclusion": conclusion,
        "event": event,
        "status": status,
        "html_url": f"https://github.example/runs/{day}",
    }


def _weekly(check):
    return next(j for j in check.JOBS if j.workflow == "sync-engine.yml")


def _daily(check):
    return next(j for j in check.JOBS if j.workflow == "refresh-llm-fallback.yml")


# --------------------------------------------------------------------------- one job


def test_a_job_that_ran_this_morning_is_fine(check):
    finding = check.judge_job(_weekly(check), _run("2026-11-16"), NOW)
    assert (finding.level, finding.what) == ("ok", "ran")


def test_a_failed_last_run_needs_a_hand_and_carries_its_link(check):
    finding = check.judge_job(_weekly(check), _run("2026-11-16", "failure"), NOW)
    assert finding.level == "hand"
    assert finding.what == "last run failed"
    assert finding.url.endswith("/runs/2026-11-16")


def test_a_weekly_job_silent_for_two_weeks_is_late_even_though_its_last_run_passed(check):
    finding = check.judge_job(_weekly(check), _run("2026-11-02"), NOW)
    assert (finding.level, finding.what) == ("hand", "late")
    assert "14 days ago" in finding.detail


def test_a_daily_job_is_late_after_two_days(check):
    assert check.judge_job(_daily(check), _run("2026-11-15"), NOW).level == "ok"
    assert check.judge_job(_daily(check), _run("2026-11-13"), NOW).what == "late"


def test_a_job_added_this_week_is_not_due_yet(check):
    added = NOW - dt.timedelta(days=3)
    finding = check.judge_job(_weekly(check), None, NOW, registered=added)
    assert (finding.level, finding.what) == ("ok", "not due yet")


def test_a_job_that_never_ran_after_its_first_week_needs_a_hand(check):
    added = NOW - dt.timedelta(days=30)
    assert check.judge_job(_weekly(check), None, NOW, registered=added).what == "never ran"
    assert check.judge_job(_weekly(check), None, NOW).level == "hand"  # age unknown: say so


def test_a_red_default_branch_is_reported_as_a_stopped_deploy(check):
    finding = check.judge_ci(check.CALCULATOR_MCP, _run("2026-11-12", "failure", "push"))
    assert finding.level == "hand"
    assert "deploy behind it is stopped" in finding.detail
    assert check.judge_ci(check.CALCULATOR_MCP, _run("2026-11-12", event="push")).level == "ok"


# ------------------------------------------------------------- what a job left behind


def test_a_pull_request_opened_by_a_job_waits_for_a_human_and_others_do_not(check):
    pulls = [
        {"number": 52, "title": "Sync the engine", "user": {"login": "github-actions[bot]"},
         "created_at": "2026-10-26T07:00:00Z", "html_url": "https://github.example/pull/52"},
        {"number": 60, "title": "A human's change", "user": {"login": "OptimNow"},
         "created_at": "2026-11-15T07:00:00Z"},
        {"number": 57, "title": "Bump zod", "user": {"login": "dependabot[bot]"},
         "created_at": "2026-11-01T07:00:00Z"},
    ]
    findings = check.judge_pulls(check.CALCULATOR_MCP, pulls, NOW)
    assert [f.where for f in findings] == ["ROI calculator MCP: pull request #52"]
    assert "open for 21 day(s)" in findings[0].detail


def test_an_open_alarm_issue_needs_a_hand_and_a_pull_request_in_the_list_is_skipped(check):
    issues = [
        {"number": 348, "title": "Price drift - 2026-11-14", "created_at": "2026-11-14T12:05:00Z"},
        {"number": 349, "title": "a PR the issues API also lists", "created_at": "2026-11-14T12:05:00Z",
         "pull_request": {}},
    ]
    findings = check.judge_alarms(check.SKILL, "price-drift", issues, NOW)
    assert len(findings) == 1
    assert findings[0].where == "Cloud FinOps skill: issue #348 (`price-drift`)"


def test_scan_issues_are_fine_within_the_week_and_a_backlog_past_it(check):
    def issue(day):
        return {"number": 1, "title": "Content update", "created_at": f"{day}T08:00:00Z"}

    assert check.judge_triage([], NOW).what == "none open"
    assert check.judge_triage([issue("2026-11-14")], NOW).level == "ok"
    assert check.judge_triage([issue("2026-10-24")], NOW).level == "hand"  # one, three weeks old
    piled = [issue("2026-11-14"), issue("2026-11-07"), issue("2026-11-02")]
    assert check.judge_triage(piled, NOW).what == "scan issues are piling up"


def test_the_catalogue_is_stale_once_its_host_prices_are_three_days_old(check):
    assert check.judge_catalogue({"hostPricingAsOf": "2026-11-15", "catalogTotal": 315}, NOW).level == "ok"
    stale = check.judge_catalogue({"hostPricingAsOf": "2026-11-12"}, NOW)
    assert (stale.level, stale.what) == ("hand", "stale")
    assert check.judge_catalogue({}, NOW).level == "unread"


# ------------------------------------------------------------------------ the whole run


def _scripted(
    check,
    monkeypatch,
    *,
    private_unreadable=False,
    failing=None,
    bot_pull_in=None,
    other_workflows=None,
    issues_in=None,
    owner_comments=(),
    commits_since=({"commit": {"committer": {"date": "2026-11-16T07:30:00Z"}}},),
    failing_step="Run the job",
    steps_unreadable=False,
    site_alarms=None,
    job_comments=None,
    weekly_pulls=({"number": 470, "state": "open", "head": {"ref": "claude/weekly-2026-11-14"},
                   "created_at": "2026-11-14T09:20:00Z", "html_url": "https://example.test/470"},),
):
    """Replace every outside call. All jobs ran this morning unless told otherwise.

    `other_workflows` maps a repository slug to the workflows GitHub lists for it,
    `issues_in` maps a slug to its open issues, and `owner_comments` holds the numbers
    of the issues the owner has commented on. A failed run stopped at `failing_step`;
    `site_alarms` maps an alarm label to the site's open issues with it, and
    `job_comments` maps an issue number to the comments on it.
    """

    def github(path, token):
        # With its slash: the site's slug is a prefix of the pricing MCP's.
        if private_unreadable and f"/repos/{check.SITE.slug}/" in path:
            raise check.NotRead("not found without a token (a private repository reads so)")
        slug = path.split("/repos/")[1].split("/actions")[0].split("/issues")[0].split("/pulls")[0]
        if path.endswith("/actions/workflows?per_page=100"):
            return {"workflows": (other_workflows or {}).get(slug, [])}
        if "/actions/runs/" in path and path.split("?")[0].endswith("/jobs"):
            if steps_unreadable:
                raise check.NotRead("HTTP 502")
            steps = [
                {"name": "Set up job", "conclusion": "success"},
                {"name": failing_step, "conclusion": "failure"},
            ]
            return {"jobs": [{"name": "refresh", "steps": steps}]}
        if "/comments" in path:
            number = int(path.split("/issues/")[1].split("/")[0])
            if number in (job_comments or {}):
                return job_comments[number]
            return [{"user": {"login": check.OWNER}}] if number in owner_comments else []
        if "/reviews" in path:
            return []
        if path.endswith("/issues?state=open&per_page=100"):
            return (issues_in or {}).get(slug, [])
        if "/actions/workflows/" in path and "/runs" in path:
            workflow = path.split("/actions/workflows/")[1].split("/")[0]
            event = "push" if workflow == "ci.yml" else "schedule"
            conclusion = "failure" if failing == workflow else "success"
            return {"workflow_runs": [_run("2026-11-16", conclusion, event)]}
        if "/pulls?" in path and "state=all" in path:
            return list(weekly_pulls) if slug == check.SKILL.slug else []
        if "/pulls?" in path:
            if bot_pull_in and f"/repos/{bot_pull_in}/" in path:
                return [{"number": 9, "title": "Weekly refresh", "user": {"login": check.BOT},
                         "created_at": "2026-11-16T07:00:00Z"}]
            return []
        if "/issues?" in path:
            label = urllib.parse.parse_qs(path.split("?", 1)[1]).get("labels", [""])[0]
            return (site_alarms or {}).get(label, []) if slug == check.SITE.slug else []
        if "/commits?" in path:
            return list(commits_since)
        raise AssertionError(f"unexpected call: {path}")

    monkeypatch.setattr(check, "github", github)
    monkeypatch.setattr(check, "server_version", lambda url: "server 1.0.0")
    monkeypatch.setattr(check, "read_json", lambda url: {"meta": {"hostPricingAsOf": "2026-11-16", "catalogTotal": 315}})


def test_a_quiet_monday_exits_0_and_says_so_first(check, monkeypatch):
    _scripted(check, monkeypatch)
    findings = check.collect(NOW, "token")
    report = check.render(findings, NOW, with_token=True)
    assert check.exit_code(findings) == check.EXIT_OK
    assert "**Nothing needs a hand.**" in report
    assert "## Needs a hand" not in report
    # jobs + CI + triage + servers + catalogue + the lot of the 15th (NOW is the 16th)
    # + the weekly pull request (NOW is a Monday)
    assert report.count("\n- ") == len(check.JOBS) + len(check.CI_WORKFLOWS) + 1 + len(check.SERVERS) + 3


def test_one_failed_job_exits_1_and_is_listed_before_everything_that_is_fine(check, monkeypatch):
    _scripted(check, monkeypatch, failing="refresh-elo-scores.yml")
    findings = check.collect(NOW, "token")
    report = check.render(findings, NOW, with_token=True)
    assert check.exit_code(findings) == check.EXIT_NEEDS_A_HAND
    assert "**1 item(s) need a hand.**" in report
    assert report.index("weekly ELO scores refresh") < report.index("## Fine")


def test_a_pull_request_left_by_a_job_is_in_the_report(check, monkeypatch):
    _scripted(check, monkeypatch, bot_pull_in=check.PRICING_MCP.slug)
    findings = check.collect(NOW, "token")
    assert check.exit_code(findings) == check.EXIT_NEEDS_A_HAND
    assert any(f.where == "Pricing MCP: pull request #9" for f in findings)


def test_a_private_repository_that_cannot_be_read_is_never_reported_as_fine(check, monkeypatch):
    _scripted(check, monkeypatch, private_unreadable=True)
    findings = check.collect(NOW, None)
    report = check.render(findings, NOW, with_token=False)
    unread = [f for f in findings if f.level == "unread"]
    # five jobs, the CI, the pull requests, each alarm label of the site, and what
    # other people opened there
    assert len(unread) == 5 + 1 + 1 + len(check.SITE.alarm_labels) + 1
    assert check.exit_code(findings) == check.EXIT_NOT_READ
    assert "**Nothing wrong was seen, but not everything could be read.**" in report
    assert "## Not read (not the same as fine)" in report
    assert "without a GitHub token (public data only)" in report


def test_a_server_that_does_not_answer_needs_a_hand(check, monkeypatch):
    _scripted(check, monkeypatch)

    def down(url):
        raise check.NotRead("HTTP 503")

    monkeypatch.setattr(check, "server_version", down)
    findings = check.collect(NOW, "token")
    silent = [f for f in findings if f.what == "does not answer"]
    assert len(silent) == len(check.SERVERS)
    assert check.exit_code(findings) == check.EXIT_NEEDS_A_HAND


def test_only_runs_of_the_right_kind_count_as_the_latest(check, monkeypatch):
    """A pull-request run of mcp-parity, or one still in progress, is not the job's last word."""
    runs = [
        _run("2026-11-16", "failure", "pull_request"),
        _run("2026-11-16", "success", "schedule", status="in_progress"),
        _run("2026-11-15", "success", "schedule"),
    ]
    monkeypatch.setattr(check, "github", lambda path, token: {"workflow_runs": runs})
    run = check.latest_finished_run(check.SITE, "mcp-parity.yml", ("schedule", "workflow_dispatch"), "token")
    assert run["created_at"].startswith("2026-11-15")


# ------------------------------------------------------------- a token that is refused


class _Body(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _refusing(check, monkeypatch, anonymous_answer):
    """GitHub as a scoped token sees it: refused with the token, `anonymous_answer` without."""
    asked = []

    def urlopen(request, timeout=None):
        with_token = request.get_header("Authorization") is not None
        asked.append(with_token)
        if with_token:
            raise urllib.error.HTTPError(request.full_url, 403, "Forbidden", {}, None)
        if isinstance(anonymous_answer, Exception):
            raise anonymous_answer
        return _Body(anonymous_answer)

    monkeypatch.setattr(check.urllib.request, "urlopen", urlopen)
    return asked


def test_a_public_repository_a_scoped_token_refuses_is_read_without_the_token(check, monkeypatch):
    """The routine's first run, 12 November 2026: 403 on three public repositories."""
    asked = _refusing(check, monkeypatch, b'{"workflow_runs": []}')
    assert check.github("/repos/OptimNow/ai-roi-calculator/actions/runs", "scoped") == {"workflow_runs": []}
    assert asked == [True, False]


def test_a_repository_closed_to_both_is_not_read_and_says_the_token_was_refused(check, monkeypatch):
    gone = urllib.error.HTTPError("https://api.github.example", 404, "Not Found", {}, None)
    asked = _refusing(check, monkeypatch, gone)
    with pytest.raises(check.NotRead, match="HTTP 403"):
        check.github("/repos/OptimNow/ai-pricing-hub/pulls", "scoped")
    assert asked == [True, False]


def test_without_a_token_nothing_is_asked_twice(check, monkeypatch):
    calls = []

    def urlopen(request, timeout=None):
        calls.append(request.get_header("Authorization"))
        raise urllib.error.HTTPError(request.full_url, 404, "Not Found", {}, None)

    monkeypatch.setattr(check.urllib.request, "urlopen", urlopen)
    with pytest.raises(check.NotRead, match="without a token"):
        check.github("/repos/OptimNow/ai-pricing-hub/pulls", None)
    assert calls == [None]


# ------------------------------------------- what the daily digest used to read by hand


def _issue(number, login, kind="User", pull=False, day="2026-11-10"):
    item = {
        "number": number,
        "title": f"Item {number}",
        "user": {"login": login, "type": kind},
        "created_at": f"{day}T09:00:00Z",
        "html_url": f"https://github.example/issues/{number}",
    }
    if pull:
        item["pull_request"] = {}
    return item


def test_only_a_person_other_than_the_owner_counts_as_someone_else(check):
    assert check.is_someone_else({"login": "helixoft", "type": "User"})
    assert not check.is_someone_else({"login": check.OWNER, "type": "User"})
    assert not check.is_someone_else({"login": "dependabot[bot]", "type": "Bot"})
    assert not check.is_someone_else({"login": "some-app[bot]", "type": "User"})  # the suffix is enough
    assert not check.is_someone_else(None)


def test_an_issue_by_someone_else_waits_until_the_owner_answers(check, monkeypatch):
    skill = check.SKILL.slug
    issues = {
        skill: [
            _issue(11, "helixoft"),                      # nobody answered
            _issue(12, "crmvet", pull=True),             # the owner commented
            _issue(13, "dependabot[bot]", "Bot", True),  # a bot: not someone waiting
            _issue(14, check.OWNER),                     # the owner's own
        ]
    }
    _scripted(check, monkeypatch, issues_in=issues, owner_comments=(12,))
    findings = check.collect(NOW, "token")
    external = {f.where: f for f in findings if " by " in f.where}
    assert set(external) == {
        "Cloud FinOps skill: issue #11 by helixoft",
        "Cloud FinOps skill: pull request #12 by crmvet",
    }
    waiting = external["Cloud FinOps skill: issue #11 by helixoft"]
    assert (waiting.level, waiting.what) == ("hand", "someone is waiting for your answer")
    assert "open for 5 day(s)" in waiting.detail  # opened on the 10th at 09:00, read on the 16th at 08:12
    assert external["Cloud FinOps skill: pull request #12 by crmvet"].level == "ok"
    assert check.exit_code(findings) == check.EXIT_NEEDS_A_HAND


def test_a_review_by_the_owner_answers_a_pull_request(check, monkeypatch):
    def github(path, token):
        if "/comments" in path:
            return [{"user": {"login": "someone"}}]
        if "/reviews" in path:
            return [{"user": {"login": check.OWNER}}]
        raise AssertionError(path)

    monkeypatch.setattr(check, "github", github)
    assert check.owner_answered(check.SKILL, _issue(5, "crmvet", pull=True), "token")
    assert not check.owner_answered(check.SKILL, _issue(6, "crmvet"), "token")  # an issue has no review


def test_a_smaller_repository_is_read_for_its_own_workflows_only(check, monkeypatch):
    repo = next(r for r in check.OTHER_REPOS if r.label == "cost-per-task")
    workflows = {
        repo.slug: [
            {"path": ".github/workflows/ci.yml", "state": "active"},
            {"path": ".github/workflows/old.yml", "state": "disabled_manually"},
            {"path": "dynamic/dependabot/dependabot-updates", "state": "active"},
        ]
    }
    _scripted(check, monkeypatch, other_workflows=workflows, failing="ci.yml")
    findings = [f for f in check.collect(NOW, "token") if f.where.startswith("cost-per-task")]
    assert [(f.where, f.level, f.what) for f in findings] == [
        ("cost-per-task: `ci.yml` on `main`", "hand", "last run failed")
    ]


def test_a_workflow_with_no_run_on_the_default_branch_says_nothing(check):
    repo = check.OTHER_REPOS[0]
    assert check.judge_other_workflow(repo, {"path": ".github/workflows/ci.yml"}, None) is None
    green = check.judge_other_workflow(repo, {"path": ".github/workflows/ci.yml"}, _run("2026-11-08", event="push"))
    assert (green.level, green.what) == ("ok", "green")


def test_a_late_job_that_github_switched_off_says_so(check):
    """GitHub disables a scheduled workflow after 60 days without activity in the repository."""
    late = check.judge_job(_weekly(check), _run("2026-10-05"), NOW, None, "disabled_inactivity")
    assert late.what == "late"
    assert "GitHub has this workflow as `disabled_inactivity`" in late.detail
    # A job that is off is not "new, not due yet", however recently it was added.
    added = NOW - dt.timedelta(days=2)
    assert check.judge_job(_weekly(check), None, NOW, added, "disabled_manually").what == "never ran"
    assert "GitHub has" not in check.judge_job(_weekly(check), _run("2026-10-05"), NOW, None, "active").detail


def test_the_state_of_a_workflow_is_asked_only_when_a_job_is_late_or_never_ran(check, monkeypatch):
    _scripted(check, monkeypatch)
    asked = []
    monkeypatch.setattr(check, "workflow_info", lambda repo, workflow, token: asked.append(workflow) or (None, ""))
    check.collect(NOW, "token")
    assert asked == []  # every job ran this morning: no extra call

    late = {"workflow_runs": [_run("2026-10-05")]}
    original = check.github
    monkeypatch.setattr(
        check, "github", lambda path, token: late if "/sync-engine.yml/runs" in path else original(path, token)
    )
    check.collect(NOW, "token")
    assert asked == ["sync-engine.yml"]


# ------------------------------------------------- the lot of the 15th (2026-11-28)
# A routine runs the lot (docs/ROADMAP.md, "Operating rhythm"), but the scan's issue,
# which was its de facto reminder, stopped when the two watch circuits were merged. So
# the checkpoint carries the line, read as state and not as a date.


def test_nothing_is_said_about_the_lot_in_the_first_half_of_the_month(check):
    assert check.lot_window(dt.datetime(2026, 12, 1, 7, 30, tzinfo=dt.timezone.utc)) is None
    assert check.lot_window(dt.datetime(2026, 12, 14, 23, 59, tzinfo=dt.timezone.utc)) is None


def test_the_window_opens_at_midnight_on_the_15th_and_stays_open(check):
    start = check.lot_window(dt.datetime(2026, 12, 15, 7, 30, tzinfo=dt.timezone.utc))
    assert start == dt.datetime(2026, 12, 15, 0, 0, tzinfo=dt.timezone.utc)
    assert check.lot_window(dt.datetime(2026, 12, 31, 7, 30, tzinfo=dt.timezone.utc)) == start


def test_a_lot_with_nothing_applied_needs_a_hand_and_names_its_step_2(check):
    now = dt.datetime(2026, 12, 18, 7, 30, tzinfo=dt.timezone.utc)
    finding = check.judge_lot([], now, check.lot_window(now))
    assert finding.level == "hand"
    assert finding.what == "not started"
    assert "since 2026-12-15" in finding.detail
    assert "3 day(s)" in finding.detail
    assert "rotating re-verification" in finding.detail
    assert finding.url.endswith("docs/ROADMAP.md")


def test_content_on_the_branch_closes_the_line_by_itself(check):
    now = dt.datetime(2026, 12, 18, 7, 30, tzinfo=dt.timezone.utc)
    commits = [
        {"commit": {"committer": {"date": "2026-12-16T09:00:00Z"}}},
        {"commit": {"committer": {"date": "2026-12-17T11:00:00Z"}}},
    ]
    finding = check.judge_lot(commits, now, check.lot_window(now))
    assert finding.level == "ok"
    assert finding.what == "started"
    assert "2 commit(s)" in finding.detail
    assert "the last on 2026-12-17" in finding.detail


def test_a_commit_payload_without_a_usable_date_is_still_a_commit(check):
    now = dt.datetime(2026, 12, 18, 7, 30, tzinfo=dt.timezone.utc)
    finding = check.judge_lot([{"commit": {}}, {}], now, check.lot_window(now))
    assert finding.level == "ok"
    assert "2 commit(s)" in finding.detail


def test_the_lot_line_is_read_on_the_default_branch_under_both_content_folders(check, monkeypatch):
    _scripted(check, monkeypatch, commits_since=())
    asked = []
    original = check.github
    monkeypatch.setattr(
        check, "github", lambda path, token: asked.append(path) or original(path, token)
    )
    findings = check.collect(NOW, "token")
    commit_calls = [p for p in asked if "/commits?" in p]
    # The plugin is a bounded edition since 2026-12-12: the references it leaves out live
    # in library/references/, and a lot that touches only those is still a lot.
    assert check.LOT_PATHS == ("plugins/cloud-finops/skills/cloud-finops", "library/references")
    assert len(commit_calls) == len(check.LOT_PATHS)
    for folder, call in zip(check.LOT_PATHS, commit_calls):
        assert "sha=main" in call
        assert "since=2026-11-15" in call
        assert "path=" + folder.replace("/", "%2F") + "&" in call
    lot = [f for f in findings if f.where.endswith(check.LOT_LABEL)]
    assert [f.level for f in lot] == ["hand"]
    assert check.exit_code(findings) == check.EXIT_NEEDS_A_HAND


def test_a_lot_that_touches_only_the_library_folder_counts(check, monkeypatch):
    _scripted(check, monkeypatch, commits_since=())
    original = check.github
    library = urllib.parse.quote(check.LOT_PATHS[1], safe="")
    one = {"sha": "a1", "commit": {"committer": {"date": "2026-11-16T09:00:00Z"}}}

    def github(path, token):
        if "/commits?" in path:
            return [one] if f"path={library}&" in path else []
        return original(path, token)

    monkeypatch.setattr(check, "github", github)
    lot = [f for f in check.collect(NOW, "token") if f.where.endswith(check.LOT_LABEL)]
    assert [(f.level, f.what) for f in lot] == [("ok", "started")]
    assert "1 commit(s)" in lot[0].detail
    assert "library/references" in lot[0].detail


def test_a_commit_that_touches_both_folders_is_counted_once(check, monkeypatch):
    _scripted(check, monkeypatch, commits_since=())
    original = check.github
    both = {"sha": "b2", "commit": {"committer": {"date": "2026-11-16T09:00:00Z"}}}
    monkeypatch.setattr(
        check,
        "github",
        lambda path, token: [both] if "/commits?" in path else original(path, token),
    )
    lot = [f for f in check.collect(NOW, "token") if f.where.endswith(check.LOT_LABEL)]
    assert "1 commit(s)" in lot[0].detail


def test_a_lot_that_cannot_be_read_is_not_reported_as_fine(check, monkeypatch):
    _scripted(check, monkeypatch)
    original = check.github

    def refusing(path, token):
        if "/commits?" in path:
            raise check.NotRead("refused, HTTP 403 (rate limit, or a token that does not cover this repository)")
        return original(path, token)

    monkeypatch.setattr(check, "github", refusing)
    findings = check.collect(NOW, "token")
    lot = [f for f in findings if f.where.endswith(check.LOT_LABEL)]
    assert [f.level for f in lot] == ["unread"]
    assert check.exit_code(findings) == check.EXIT_NOT_READ


def test_a_full_page_of_commits_is_at_least_not_exactly(check):
    now = dt.datetime(2026, 12, 18, 7, 30, tzinfo=dt.timezone.utc)
    one = {"commit": {"committer": {"date": "2026-12-16T09:00:00Z"}}}
    finding = check.judge_lot([one] * check.LOT_PAGE, now, check.lot_window(now))
    assert f"at least {check.LOT_PAGE} commit(s)" in finding.detail


# ------------------------------------------------- where a failed run stopped, and why
#
# On 2-3 December 2026 the site's daily refresh was stopped by its price-anomaly check.
# The report said "last run failed" and listed the check's issue as a second item; the
# routine relayed "re-run the job", which fails the same way, and the price snapshot of
# 2 December was lost before the acknowledgement was sent.

ACK = "gh workflow run refresh-llm-fallback.yml --repo OptimNow/ai-pricing-hub -f 'price_anomaly_ack={keys}'"


def _issue_body(keys: str = "Xiaomi|MiMo-V2.6-Flash-MOPD") -> str:
    return (
        "The daily refresh compared the snapshots ...\n\n```bash\n"
        f"gh workflow run refresh-llm-fallback.yml -f 'price_anomaly_ack={keys}'\n```\n\n"
        "<!-- optimtoken-bot:findings:d2a12ffb24fbe8ce -->\n"
    )


def _alarm(check, text: str | None = None):
    return check.Alarm(
        289,
        "Price anomaly: Xiaomi MiMo-V2.6-Flash-MOPD (×0.5)",
        "https://github.example/issues/289",
        "2026-11-15",
        _issue_body() if text is None else text,
    )


def _anomaly_issue(check, body: str | None = None, login: str | None = None):
    return {
        "number": 289,
        "title": "Price anomaly: Xiaomi MiMo-V2.6-Flash-MOPD (×0.5)",
        "user": {"login": login or check.BOT, "type": "Bot"},
        "created_at": "2026-11-15T12:46:10Z",
        "html_url": "https://github.example/issues/289",
        "body": _issue_body() if body is None else body,
    }


def _failed(check, job):
    return check.judge_job(job, _run("2026-11-16", "failure"), NOW)


def test_an_ordinary_failure_names_the_step_it_stopped_at_and_nothing_more(check):
    finding = check.judge_failure(_weekly(check), _failed(check, _weekly(check)), "Run tests")
    assert (finding.level, finding.what) == ("hand", "last run failed")
    assert finding.detail == 'failure on 2026-11-16, at the step "Run tests"'
    assert check.judge_failure(_weekly(check), _failed(check, _weekly(check)), "") == _failed(check, _weekly(check))


def test_the_price_anomaly_check_says_a_re_run_fails_and_gives_the_acknowledgement(check):
    finding = check.judge_failure(_daily(check), _failed(check, _daily(check)), check.ANOMALY_STEP, _alarm(check))
    assert (finding.level, finding.what) == ("hand", "blocked on purpose by the price-anomaly check")
    assert "A plain re-run fails the same way" in finding.detail
    assert "issue #289" in finding.detail and "open since 2026-11-15" in finding.detail
    # The issue quotes the command for a shell inside the site's checkout; the report's runs anywhere.
    assert ACK.format(keys="Xiaomi|MiMo-V2.6-Flash-MOPD") in finding.detail
    assert "PRICE_OVERRIDES" in finding.detail
    assert "before midnight UTC" in finding.detail
    assert finding.url == "https://github.example/issues/289"


def test_the_same_step_name_in_another_job_is_an_ordinary_failure(check):
    finding = check.judge_failure(_weekly(check), _failed(check, _weekly(check)), check.ANOMALY_STEP, _alarm(check))
    assert finding.what == "last run failed"
    assert "gh workflow run" not in finding.detail


def test_an_issue_that_quotes_no_command_is_pointed_to_and_not_paraphrased(check):
    no_snapshot = _alarm(check, "No price snapshot for today: the newest is 2026-11-15.")
    finding = check.judge_failure(_daily(check), _failed(check, _daily(check)), check.ANOMALY_STEP, no_snapshot)
    assert (finding.level, finding.what) == ("hand", "stopped at the price-anomaly check")
    assert "Read issue #289" in finding.detail
    assert "re-run fails" not in finding.detail and "gh workflow run" not in finding.detail


def test_at_the_check_with_no_open_issue_the_step_log_is_the_place_to_look(check):
    finding = check.judge_failure(_daily(check), _failed(check, _daily(check)), check.ANOMALY_STEP, None)
    assert (finding.level, finding.what) == ("hand", "stopped at the price-anomaly check")
    assert "read that step's log" in finding.detail
    assert finding.url.endswith("/runs/2026-11-16")


def test_alarm_issues_that_cannot_be_read_still_need_a_hand_and_say_why(check):
    finding = check.judge_failure(
        _daily(check), _failed(check, _daily(check)), check.ANOMALY_STEP, alarm_unread="HTTP 502"
    )
    assert finding.level == "hand"
    assert "could not be read (HTTP 502)" in finding.detail


@pytest.mark.parametrize(
    "keys, runnable",
    [
        ("Xiaomi|MiMo-V2.6-Flash-MOPD", True),
        ("DeepSeek|DeepSeek V4 Flash 0423,DeepSeek|DeepSeek V4 Flash 0731", True),
        ("Zhipu|GLM 5.3 Flash", True),
        ("Foo|Bar;$(id)", False),  # a character that has no business in a key
        ("Foo|Bar\\", False),
        ("no pipe at all", False),
        ("", False),
    ],
)
def test_only_plain_keys_are_built_into_a_command(check, keys, runnable):
    command = check.ack_command(_issue_body(keys))
    assert command == (ACK.format(keys=keys) if runnable else "")


def test_the_newest_keys_the_job_quoted_are_the_ones_used(check):
    text = _issue_body("Old|Model") + "\n" + _issue_body("New|Model")
    assert check.ack_command(text) == ACK.format(keys="New|Model")


def test_the_newest_findings_the_job_wrote_on_the_issue_hold_and_a_person_s_do_not(check, monkeypatch):
    comments = [
        {"user": {"login": check.BOT}, "body": _issue_body("Xiaomi|MiMo-V2.6-Flash-MOPD,Zhipu|GLM 5.3 Flash")},
        {"user": {"login": "someone"}, "body": _issue_body("Someone|Else")},
        {"user": {"login": check.BOT}, "body": "Findings unchanged; a closing note carries no marker."},
    ]
    _scripted(check, monkeypatch, site_alarms={"price-anomaly": [_anomaly_issue(check)]}, job_comments={289: comments})
    alarm = check.read_alarm(check.SITE, check.ANOMALY_LABEL, "token")
    assert (alarm.number, alarm.opened) == (289, "2026-11-15")
    assert check.ack_command(alarm.text) == ACK.format(keys="Xiaomi|MiMo-V2.6-Flash-MOPD,Zhipu|GLM 5.3 Flash")


def test_an_alarm_issue_a_person_opened_is_not_read_as_the_job_s(check, monkeypatch):
    person = _anomaly_issue(check, login="someone")
    _scripted(check, monkeypatch, site_alarms={"price-anomaly": [person]})
    assert check.read_alarm(check.SITE, check.ANOMALY_LABEL, "token") is None


def test_a_refresh_stopped_by_the_price_anomaly_check_is_one_item_not_two(check, monkeypatch):
    _scripted(
        check,
        monkeypatch,
        failing="refresh-llm-fallback.yml",
        failing_step=check.ANOMALY_STEP,
        site_alarms={"price-anomaly": [_anomaly_issue(check)]},
    )
    findings = check.collect(NOW, "token")
    report = check.render(findings, NOW, with_token=True)
    assert check.exit_code(findings) == check.EXIT_NEEDS_A_HAND
    assert "**1 item(s) need a hand.**" in report
    assert "blocked on purpose by the price-anomaly check" in report
    assert ACK.format(keys="Xiaomi|MiMo-V2.6-Flash-MOPD") in report
    assert "an alarm is open" not in report


def test_an_anomaly_issue_left_open_after_a_green_run_is_still_listed(check, monkeypatch):
    _scripted(check, monkeypatch, site_alarms={"price-anomaly": [_anomaly_issue(check)]})
    findings = check.collect(NOW, "token")
    assert [f.what for f in findings if f.level == "hand"] == ["an alarm is open"]


def test_a_step_that_cannot_be_read_leaves_the_failure_as_it_was_and_says_so(check, monkeypatch):
    _scripted(check, monkeypatch, failing="refresh-elo-scores.yml", steps_unreadable=True)
    findings = check.collect(NOW, "token")
    [finding] = [f for f in findings if f.level == "hand"]
    assert finding.what == "last run failed"
    assert "the step it stopped at could not be read: HTTP 502" in finding.detail


# ------------------------------------------------- the weekly pull request (2026-12-20)
# Every Saturday a private routine applies the digest's items and opens a draft pull
# request from a claude/weekly-<date> branch. From the Sunday on, the checkpoint asks
# whether it exists, read as state.

SATURDAY = dt.datetime(2026, 12, 26, 0, 0, tzinfo=dt.timezone.utc)


def _weekly_pull(number, ref, created, state="open", merged_at=None):
    return {"number": number, "state": state, "merged_at": merged_at, "head": {"ref": ref},
            "created_at": created, "html_url": f"https://example.test/{number}"}


def test_nothing_is_said_about_the_weekly_pull_request_on_the_saturday(check):
    assert check.weekly_window(dt.datetime(2026, 12, 26, 6, 30, tzinfo=dt.timezone.utc)) is None


def test_the_weekly_window_opens_at_midnight_on_the_last_saturday(check):
    assert check.weekly_window(dt.datetime(2026, 12, 27, 6, 30, tzinfo=dt.timezone.utc)) == SATURDAY
    assert check.weekly_window(dt.datetime(2027, 1, 1, 6, 30, tzinfo=dt.timezone.utc)) == SATURDAY


def test_no_weekly_pull_request_needs_a_hand_and_names_both_causes(check):
    now = dt.datetime(2026, 12, 27, 6, 30, tzinfo=dt.timezone.utc)
    finding = check.judge_weekly([], now, check.weekly_window(now))
    assert finding.level == "hand"
    assert finding.what == "no pull request"
    assert "since 2026-12-26" in finding.detail
    assert "nothing to act on" in finding.detail
    assert "did not run" in finding.detail


def test_a_weekly_pull_request_since_the_saturday_closes_the_line_whatever_its_state(check):
    now = dt.datetime(2026, 12, 29, 6, 30, tzinfo=dt.timezone.utc)
    for pull, state in (
        (_weekly_pull(470, "claude/weekly-2026-12-26", "2026-12-26T09:20:00Z"), "open"),
        (_weekly_pull(470, "claude/weekly-2026-12-26", "2026-12-26T09:20:00Z", "closed", "2026-12-27T10:00:00Z"), "merged"),
        (_weekly_pull(470, "claude/weekly-2026-12-26", "2026-12-26T09:20:00Z", "closed"), "closed"),
    ):
        finding = check.judge_weekly([pull], now, check.weekly_window(now))
        assert finding.level == "ok"
        assert f"#470 ({state})" in finding.detail


def test_an_older_weekly_pull_request_or_another_branch_does_not_count(check):
    now = dt.datetime(2026, 12, 27, 6, 30, tzinfo=dt.timezone.utc)
    pulls = [
        _weekly_pull(469, "claude/weekly-2026-12-19", "2026-12-19T09:20:00Z", "closed", "2026-12-19T12:00:00Z"),
        _weekly_pull(471, "claude/update-circuit-2026-12-26", "2026-12-26T15:00:00Z"),
    ]
    assert check.judge_weekly(pulls, now, check.weekly_window(now)).level == "hand"


def test_the_weekly_line_reads_the_skill_repository_pull_requests_of_every_state(check, monkeypatch):
    _scripted(check, monkeypatch, weekly_pulls=())
    findings = check.collect(NOW, "token")
    [finding] = [f for f in findings if f.where.endswith(check.WEEKLY_LABEL)]
    assert finding.level == "hand"
    assert "since 2026-11-14" in finding.detail
