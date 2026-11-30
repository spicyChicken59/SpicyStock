"""The cross-check's version-2 rule replayed over the two version-1 publications the owner's decision was taken
over (25 and 27 November 2026), and those publications read unchanged under the rule they archived.

``tools/cross_check_replay.py`` reads what a version-1 record kept -- each reading's result, reason and five
unsigned differences -- beside the sip bar the record itself carries. These counts are the ones the pull request
reports; a change to the tool, the rule or the records moves them and fails here.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from src import candidate_checks, cross_check, report
from tools import cross_check_replay as replay_tool

ROOT = Path(__file__).resolve().parents[1]

#: the 25 and 27 November 2026 publications, by whole object id (a shallow checkout fetches them by it)
NOV_25, NOV_27 = replay_tool.COMMITS


def published(commit: str) -> dict:
    """docs/data.json at a commit, fetched by its whole id when a shallow checkout lacks it; never skipped."""
    def present() -> bool:
        return subprocess.run(["git", "cat-file", "-e", f"{commit}^{{commit}}"], cwd=ROOT,
                              capture_output=True).returncode == 0
    if not present():
        done = subprocess.run(["git", "fetch", "--quiet", "--no-tags", "--depth=1", "origin", commit],
                              cwd=ROOT, capture_output=True, text=True)
        assert done.returncode == 0 and present(), f"{commit} could not be fetched: {done.stderr.strip()}"
    return json.loads(subprocess.run(["git", "show", f"{commit}:docs/data.json"], cwd=ROOT, capture_output=True,
                                     check=True).stdout)


def test_the_two_commits_are_whole_object_ids():
    assert all(len(c) == 40 and set(c) <= set("0123456789abcdef") for c in replay_tool.COMMITS)
    assert len(set(replay_tool.COMMITS)) == 2


@pytest.mark.parametrize("commit, session", [(NOV_25, "2026-11-25"), (NOV_27, "2026-11-27")])
def test_a_version_one_publication_still_validates_under_the_rule_it_archived(commit, session):
    data = published(commit)
    assert data["run"]["session"] == session
    assert data["rules"]["cross_check"]["version"] == 1 and "block_rule" not in data["rules"]["cross_check"]
    assert cross_check.faults(data) == [] and candidate_checks.faults(data) == []
    report.validate(data)


#: the owner's count of 29 November 2026, read again: 9 of 86 passed, 47 failed on a price, 30 on volume alone
EXPECTED = {
    NOV_25: {"session": "2026-11-25", "readings": 73,
             "before": {"pass": 7, "fail_price": 43, "fail_volume_only": 23},
             "flags": {"flagged": 66, "not_flagged": 7},
             "price_contradiction": {"none": 5, "some": 68},
             "volume_contradiction": {"not_retained": 73}},
    NOV_27: {"session": "2026-11-27", "readings": 13,
             "before": {"pass": 2, "fail_price": 4, "fail_volume_only": 7},
             "flags": {"flagged": 11, "not_flagged": 2},
             "price_contradiction": {"some": 13},
             "volume_contradiction": {"not_retained": 13}},
}


@pytest.mark.parametrize("commit", [NOV_25, NOV_27])
def test_the_replay_gives_the_counts_the_pull_request_reports(commit):
    assert replay_tool.replay(published(commit)) == EXPECTED[commit]


def test_the_two_nights_together_are_the_owners_count_and_no_reading_is_certainly_a_contradiction():
    out = [replay_tool.replay(published(c)) for c in replay_tool.COMMITS]
    total = sum(o["readings"] for o in out)
    before = {k: sum(o["before"].get(k, 0) for o in out) for k in ("pass", "fail_price", "fail_volume_only")}
    assert total == 86 and before == {"pass": 9, "fail_price": 47, "fail_volume_only": 30}
    # every version-1 failure is a difference past a tolerance, so under version 2 every one is a recorded flag
    assert sum(o["flags"]["flagged"] for o in out) == before["fail_price"] + before["fail_volume_only"] == 77
    # no reading is a contradiction in every bar its unsigned differences allow; five are one in none
    assert sum(o["price_contradiction"].get("every", 0) for o in out) == 0
    assert sum(o["price_contradiction"].get("none", 0) for o in out) == 5
    assert sum(o["volume_contradiction"]["not_retained"] for o in out) == total


def test_the_price_reading_tries_every_bar_the_unsigned_differences_allow():
    sip = {"open": 100.0, "high": 106.0, "low": 99.5, "close": 105.0, "volume": 2_000_000.0}
    zero = {"open": 0.0, "high": 0.0, "low": 0.0, "close": 0.0, "volume": 0.0}
    assert replay_tool.price_contradiction(sip, zero) == "none"
    # a close 1% off with the high unchanged: over the high it is no bar, so only the side under it is tried
    assert replay_tool.price_contradiction(sip, {**zero, "close": 1.0}) == "none"
    # the high and the close each 1% off: the bar over the sip high contradicts it, the bar under it does not
    assert replay_tool.price_contradiction(sip, {**zero, "high": 1.0, "close": 1.0}) == "some"
    # a high 10% off is outside the range on its upper side; on its lower side the bar is no bar (its high under
    # its close), so every bar the difference allows contradicts the sip range
    assert replay_tool.price_contradiction(sip, {**zero, "high": 10.0}) == "every"


def test_the_replay_refuses_a_record_made_under_version_two():
    data = json.loads((ROOT / "tests" / "fixtures" / "page" / "full.json").read_text())
    assert data["rules"]["cross_check"]["version"] == 2
    with pytest.raises(ValueError, match="version 1 only"):
        replay_tool.replay(data)


def test_the_command_prints_one_line_a_commit(capsys):
    assert replay_tool.main([NOV_27]) == 0
    lines = capsys.readouterr().out.strip().splitlines()
    assert len(lines) == 1 and json.loads(lines[0]) == {"commit": NOV_27, **EXPECTED[NOV_27]}
