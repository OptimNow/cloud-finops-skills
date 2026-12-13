"""Length caps on the tools' string arguments, and the echo of caller values.

Every string a tool receives has a cap well above any real value (the first
test holds the caps against the bundled data). A value over its cap gets the
tool's usual answer for an unknown value, quickly, and a caller's value quoted
back in an error, a hint, the reported filters or a log line is cut to
``ECHO_MAX_CHARS``.
"""

from __future__ import annotations

import logging
import re
import time

import pytest

from cloud_finops_mcp import live_figures, metadata, tools

# Generous on purpose: each call below answers in milliseconds.
TIME_BOUND_SECONDS = 2.0
TWENTY_MIB = 20 * 1024 * 1024


def _timed(call, *args, **kwargs):
    """``(result, seconds)`` for one call, with both indexes built beforehand."""
    metadata.get_index()
    metadata.get_playbook_index()
    started = time.perf_counter()
    result = call(*args, **kwargs)
    return result, time.perf_counter() - started


def _headings() -> list[str]:
    headings = []
    for ref in metadata.get_index():
        body = metadata.strip_frontmatter(ref.path.read_text(encoding="utf-8"))
        headings += [s.heading for s in metadata.split_sections(body, (1, 2, 3, 4, 5, 6))]
    return headings


# --- the caps against the bundled data ---------------------------------------


def test_caps_stay_well_above_the_longest_real_values() -> None:
    names = [r.name for r in metadata.get_index()] + [p.name for p in metadata.get_playbook_index()]
    assert 2 * max(map(len, names)) <= tools.NAME_MAX_CHARS
    assert 2 * max(map(len, _headings())) <= tools.SECTION_MAX_CHARS
    values = [
        value
        for vocabulary in (tools.reference_vocabulary(), tools.playbook_vocabulary())
        for facet_values in vocabulary.values()
        for value in facet_values
    ]
    assert 2 * max(map(len, values)) <= tools.FACET_MAX_CHARS
    # A real value is always quoted back whole.
    assert max(map(len, names + values)) <= tools.ECHO_MAX_CHARS


def test_guide_cap_matches_the_slug_rule() -> None:
    assert re.search(r"\{1,(\d+)\}", live_figures.SLUG_RE.pattern).group(1) == str(
        live_figures.GUIDE_MAX_CHARS
    )


# --- get_reference -------------------------------------------------------------


def test_one_megabyte_section_returns_the_miss_shape_quickly() -> None:
    section = ("storage optimization patterns " * 40_000)[:1_000_000]
    result, elapsed = _timed(tools.get_reference, "finops-azure-patterns", section=section)
    assert elapsed < TIME_BOUND_SECONDS
    assert set(result) == {"error", "available_sections", "suggestions"}
    assert result["available_sections"]
    assert result["suggestions"] == []
    assert str(tools.SECTION_MAX_CHARS) in result["error"]
    assert len(result["error"]) < 400


def test_section_at_the_cap_is_still_matched() -> None:
    phrase = "storage"
    at_cap = phrase + "." * (tools.SECTION_MAX_CHARS - len(phrase))
    result = tools.get_reference("finops-azure-patterns", section=at_cap)
    assert result.get("partial") is True
    over_cap = at_cap + "."
    assert "error" in tools.get_reference("finops-azure-patterns", section=over_cap)


def test_unmatched_section_is_quoted_back_cut() -> None:
    section = "zq" * 200  # under the cap, over the echo length
    result = tools.get_reference("finops-azure-patterns", section=section)
    assert "error" in result
    assert repr(section[: tools.ECHO_MAX_CHARS] + "...") in result["error"]
    assert section not in result["error"]


@pytest.mark.parametrize("call", [tools.get_reference, tools.get_playbook])
def test_over_long_name_returns_the_unknown_name_shape(call) -> None:
    name = "x" * 1_000_000
    result, elapsed = _timed(call, name)
    assert elapsed < TIME_BOUND_SECONDS
    assert set(result) == {"error", "suggestions"}
    assert result["suggestions"] == []
    assert "x" * tools.ECHO_MAX_CHARS + "..." in result["error"]
    assert len(result["error"]) < 400


@pytest.mark.parametrize("call", [tools.get_reference, tools.get_playbook])
def test_name_under_the_cap_keeps_its_suggestions(call) -> None:
    known = "finops-aws" if call is tools.get_reference else "aws-zombie-nat-gateway"
    result = call(known + "x")
    assert known in result["suggestions"]


# --- find_references / find_playbooks ------------------------------------------


QUERIES = [
    pytest.param("idle NAT gateway ", id="content-words"),
    pytest.param("what should we do ", id="no-content-words"),
]


@pytest.mark.parametrize("words", QUERIES)
def test_facet_and_twenty_mib_query_return_quickly(words: str) -> None:
    query = words * (TWENTY_MIB // len(words) + 1)
    for call, facets, key in (
        (tools.find_references, {"phase": "Optimize"}, "references"),
        (tools.find_playbooks, {"scope": "aws"}, "playbooks"),
    ):
        result, elapsed = _timed(call, query=query, **facets)
        assert elapsed < TIME_BOUND_SECONDS, call.__name__
        assert isinstance(result[key], list)
        assert result["total"] == len(result[key])
        if "query" in result["filters"]:
            assert result["filters"]["query_truncated_to_chars"] == tools.QUERY_MAX_CHARS
            assert len(result["filters"]["query"]) <= tools.QUERY_MAX_CHARS
        else:
            assert result["note"] == tools._QUERY_DROPPED_NOTE
            assert result["total"] > 0


def test_twenty_mib_query_ranks_as_its_opening_words_do() -> None:
    query = "idle NAT gateway " * (TWENTY_MIB // 17 + 1)
    result = tools.find_playbooks(query=query, scope="aws")
    opening = tools.find_playbooks(query=result["filters"]["query"], scope="aws")
    assert result["total"] >= 1
    assert [p["name"] for p in result["playbooks"]] == [p["name"] for p in opening["playbooks"]]


@pytest.mark.parametrize(
    ("call", "facet"),
    [(tools.find_references, "domain"), (tools.find_playbooks, "service")],
)
def test_over_long_facet_returns_the_unknown_value_shape(call, facet: str) -> None:
    value = "y" * 1_000_000
    result, elapsed = _timed(call, **{facet: value})
    assert elapsed < TIME_BOUND_SECONDS
    assert result["total"] == 0
    assert result["valid_values"][facet]
    assert result["filters"][facet] == "y" * tools.ECHO_MAX_CHARS + "..."
    assert "y" * (tools.ECHO_MAX_CHARS + 1) not in result["hint"]
    assert len(result["hint"]) < 400


def test_real_facet_values_are_reported_whole() -> None:
    service = max(tools.playbook_vocabulary()["service"], key=len)
    result = tools.find_playbooks(service=service)
    assert result["total"] >= 1
    assert result["filters"] == {"service": service}


def test_zero_result_log_lines_are_cut(caplog) -> None:
    with caplog.at_level(logging.INFO, logger="cloud_finops_mcp.tools"):
        tools.find_playbooks(service="y" * 1_000_000)
        tools.find_references(capability="w" * 1_000_000, query="zzzz qqqq")
        tools.get_reference("finops-azure-patterns", section="v" * 1_000_000)
    lines = [r.getMessage() for r in caplog.records if "zero-result query" in r.getMessage()]
    assert len(lines) == 3
    for line in lines:
        assert len(line) < 600
        for letter in "ywv":
            assert letter * (tools.ECHO_MAX_CHARS + 1) not in line


# --- get_live_figures -------------------------------------------------------------


def test_over_long_guide_is_refused_without_a_request(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []
    monkeypatch.setattr(live_figures, "_fetch", lambda url: calls.append(url) or (404, b""))
    guide = "a" * 1_000_000
    result, elapsed = _timed(live_figures.get_live_figures, guide)
    assert elapsed < TIME_BOUND_SECONDS
    assert set(result) == {"error", "fallback"}
    assert calls == []
    assert repr("a" * live_figures.ECHO_MAX_CHARS) + "..." in result["error"]
    assert len(result["error"]) < 400


# --- section headings: the trailing count --------------------------------------


_COUNT_RE = re.compile(r"\s*\(\s*\d+\s*\)\s*$")


def _with_count_regex(text: str) -> str:
    """The trailing-count removal as a regular expression, the form it had before."""
    return " ".join(metadata._WORD_RE.findall(_COUNT_RE.sub("", text).lower()))


@pytest.mark.parametrize(
    "heading",
    [
        "Storage Optimization Patterns (28)",
        "Storage Optimization Patterns ( 28 )",
        "Storage Optimization Patterns(28)",
        "Storage (1) (2)",
        "Storage ((3))",
        "Storage (a(3)",
        "Storage ()",
        "Storage (1 2)",
        "Storage (3) )",
        "Storage (3)x",
        "Storage (3)\n",
        "(7)",
        "",
    ],
)
def test_trailing_count_removal_is_unchanged(heading: str) -> None:
    assert metadata._normalise_heading(heading) == _with_count_regex(heading)


def test_trailing_count_removal_is_unchanged_on_every_real_heading() -> None:
    headings = _headings()
    assert len(headings) > 500
    for heading in headings:
        assert metadata._normalise_heading(heading) == _with_count_regex(heading), heading
