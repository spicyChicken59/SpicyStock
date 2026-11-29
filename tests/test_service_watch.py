"""tools/service_watch.py: every answer, at every boundary, on a record whose
instants are known. The record is the committed page fixture ``full``
(covers Thursday 10 September 2026; the next session is Friday the 11th,
complete 4:15 PM ET, slots 6:16 and 8:16 PM ET, recoverable until Monday the
14th's 9:30 AM ET open; its own plans are for the 11th, window 9:30 to 10:00
AM ET, collection from 9:00). Every clock here is pinned; no test reads the
machine's clock or docs/, and the network is refused: GitHub's run listing is
a double."""
from __future__ import annotations

import copy
import functools
import hashlib
import html
import http.client
import json
import os
import urllib.error
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest
import yaml

from src import freshness, morning as morning_module, orders, reader
from tools import dispatch_schedule as ds
from tools import publish_morning
from tools import service_watch as sw

FULL = Path(__file__).parent / "fixtures" / "page" / "full.json"
UTC = timezone.utc
COMPLETION = datetime(2026, 9, 11, 20, 15, tzinfo=UTC)
PRIMARY = datetime(2026, 9, 11, 22, 16, tzinfo=UTC)
RETRY = datetime(2026, 9, 12, 0, 16, tzinfo=UTC)
LIMIT = datetime(2026, 9, 14, 13, 30, tzinfo=UTC)
#: 10 hours after Friday's primary slot: earlier than six hours before Monday's open
NOT_PUBLISHED_FROM = datetime(2026, 9, 12, 8, 16, tzinfo=UTC)
COLLECT = datetime(2026, 9, 11, 13, 0, tzinfo=UTC)
CUTOFF = datetime(2026, 9, 11, 14, 0, tzinfo=UTC)
ALERT = datetime(2026, 9, 11, 13, 25, tzinfo=UTC)             # 8:25 AM CDT, sw.MORNING_ALERT_CT
DUE = datetime(2026, 9, 11, 13, 45, tzinfo=UTC)               # 8:45 AM CDT, sw.MORNING_DUE_CT
SECOND = timedelta(seconds=1)
EVENING_FIRST_SLOT = datetime(2026, 9, 11, 22, 20, tzinfo=UTC)   # the dispatcher's 6:20 PM EDT start
STARTED_BY = datetime(2026, 9, 11, 22, 50, tzinfo=UTC)           # 6:50 PM EDT
PUBLISHED_BY = datetime(2026, 9, 12, 1, 45, tzinfo=UTC)          # 9:45 PM EDT


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """No test here talks to GitHub: a token in this machine's environment is removed, and a request refused."""
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)

    def refuse(self, method, path, body=None):
        raise AssertionError(f"a test asked GitHub for {method} {path}")
    monkeypatch.setattr(ds.GitHub, "send", refuse)


@pytest.fixture(scope="module")
def record() -> dict:
    return json.loads(FULL.read_bytes())


def encode(record: dict) -> bytes:
    return json.dumps(record, separators=(",", ":")).encode("utf-8")


def receipt(raw: bytes, generated: datetime, **changes) -> dict:
    """SYNTHETIC morning receipt: only the fields the watch reads."""
    out = {"publication": {"data_sha256": hashlib.sha256(raw).hexdigest()}, "generated_at": generated.isoformat(),
           "status": "observed", "dry_run": False}
    out.update(changes)
    return out


@functools.lru_cache(maxsize=None)
def orders_for(raw: bytes) -> bytes:
    """The real orders.json the evening would write beside these record bytes."""
    return orders.encode(orders.build(raw))


def handoff(raw: bytes, morning: dict | None, *, checked: bool = True) -> dict:
    """orders.json and orders-morning.json beside ``raw``: the morning file is the morning run's own
    (``orders.build_morning()``) for ``morning``, or the evening's pending one."""
    orders_raw = orders_for(raw)
    if morning is not None and checked:
        morning_raw = orders.encode(orders.build_morning(orders_raw, json.dumps(morning).encode()))
    else:
        morning_raw = orders.encode(orders.pending_morning(orders_raw))
    return {"orders_raw": orders_raw, "orders_morning_raw": morning_raw}


def docs_with(tmp_path: Path, record: dict, morning: dict | None = None, *, checked: bool = True,
              handoff_files: bool = True) -> Path:
    """The docs directory the watch reads. A record a test has changed is no longer one ``orders.build()``
    accepts (its provenance no longer holds), so such a test writes no handoff files and stubs that answer."""
    docs = tmp_path / "docs"
    docs.mkdir(exist_ok=True)
    raw = encode(record)
    (docs / sw.DATA_FILE).write_bytes(raw)
    if morning is not None:
        (docs / sw.MORNING_FILE).write_text(json.dumps(morning))
    if not handoff_files:
        return docs
    files = handoff(raw, morning, checked=checked)
    (docs / orders.FILE).write_bytes(files["orders_raw"])
    template = orders.positions_template(json.loads(files["orders_raw"]), files["orders_raw"])
    (docs / orders.POSITIONS_FILE).write_bytes(orders.encode(template))
    (docs / orders.MORNING_FILE).write_bytes(files["orders_morning_raw"])
    return docs


@pytest.fixture
def bound_handoff(monkeypatch):
    """The handoff answer of a night whose files are bound, for a test about something else."""
    def bound(docs, record, record_raw):
        return {"session": freshness.covers_through(record), "problems": [], "judgement": sw.BOUND, "alert": False,
                "action": None, "key": None, "sentence": "SYNTHETIC: bound."}
    monkeypatch.setattr(sw, "handoff", bound)


def run(**fields) -> dict:
    """SYNTHETIC run as GitHub lists it, cut to ds.RUN_FIELDS."""
    out = {"id": 7001, "event": "schedule", "display_title": "Evening cron 16 22 * * 1-5",
           "created_at": "2026-09-12T03:30:00Z", "status": "completed", "conclusion": "success",
           "head_branch": "main", "run_attempt": 1}
    out.update(fields)
    if isinstance(out["created_at"], datetime):
        out["created_at"] = out["created_at"].astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    return out


class Listing:
    """A double of ``ds.GitHub.runs``: the runs given, every workflow, filtered by ``since`` as GitHub filters."""

    def __init__(self, runs: dict[str, list[dict]] | None = None, raises: Exception | None = None):
        self.runs_by = runs or {}
        self.raises = raises
        self.asked: list[tuple[str, datetime]] = []

    def runs(self, workflow, since):
        self.asked.append((workflow, since))
        if self.raises is not None:
            raise self.raises
        return [r for r in self.runs_by.get(workflow, []) if ds._created(r["created_at"]) >= since]


# ------------------------------------------------------------ the fixture ---
def test_the_fixtures_instants_are_the_ones_these_tests_pin(record):
    expected = freshness.expected(record)
    assert expected["covers_through"] == "2026-09-10" and expected["next_session"] == "2026-09-11"
    assert [datetime.fromisoformat(expected[name]).astimezone(UTC) for name in
            ("completion_at", "primary_slot_at", "retry_slot_at", "recovery_until")] == [COMPLETION, PRIMARY, RETRY, LIMIT]
    window = freshness.morning_window(record)
    assert datetime.fromisoformat(window["collection_starts_at"]).astimezone(UTC) == COLLECT
    assert datetime.fromisoformat(window["window_cutoff_at"]).astimezone(UTC) == CUTOFF
    assert sw.ticket_count(record) == 1
    assert sw.not_published_from(record, "2026-09-11", LIMIT) == NOT_PUBLISHED_FROM


def test_the_watchs_bounds_are_the_modules_own():
    assert sw.MAX_RECORD_BYTES == reader.MAX_PUBLICATION_BYTES
    assert sw.MAX_MORNING_BYTES == morning_module.MAX_OBSERVATION_BYTES
    assert 0 < sw.ALERT_WITHIN_HOURS and 0 < sw.MISSING_ALERT_HOURS and 0 < sw.MORNING_ALERT_HOURS
    assert 0 < sw.NOT_PUBLISHED_AFTER_PRIMARY_HOURS and 0 < sw.REPEAT_DAYS
    assert (sw.ORDERS_FILE, sw.ORDERS_MORNING_FILE) == (orders.FILE, orders.MORNING_FILE)


def test_the_watchs_deadlines_are_the_dispatchers_slots():
    """The evening is not started from the dispatcher's first evening start plus its due window; the morning
    is judged at the dispatcher's own watch slot, after its morning start and before the 8:30 AM CT open."""
    evening = next(times for wf, _, zone, times in ds.SLOTS if wf == "evening.yml")
    first = datetime.combine(datetime(2026, 9, 11).date(), datetime.strptime(evening[0], "%H:%M").time())
    assert (first + timedelta(minutes=ds.DUE_MINUTES)).strftime("%H:%M") == sw.EVENING_STARTED_BY_ET
    watch_et = [times for wf, _, zone, times in ds.SLOTS if wf == "service-watch.yml" and zone == ds.ET][0]
    watch_ct = [times for wf, _, zone, times in ds.SLOTS if wf == "service-watch.yml" and zone == ds.CT][0]
    assert watch_et[0] >= sw.EVENING_STARTED_BY_ET and watch_et[-1] >= sw.EVENING_PUBLISHED_BY_ET
    assert sw.EVENING_PUBLISHED_BY_ET > evening[-1]
    assert sw.MORNING_ALERT_CT in watch_ct
    morning_slot = next(times for wf, _, zone, times in ds.SLOTS if wf == "morning.yml")[0]
    gap = (datetime.strptime(sw.MORNING_ALERT_CT, "%H:%M") - datetime.strptime(morning_slot, "%H:%M")).seconds / 60
    assert 4 <= gap and sw.MORNING_ALERT_CT < "08:30" < sw.MORNING_DUE_CT


# ---------------------------------------------------------------- evening ---
@pytest.mark.parametrize("now,state", [
    (COMPLETION - SECOND, "newest"),
    (COMPLETION, "not_due"),
    (PRIMARY, "pending"),
    (RETRY, "late"),
    (NOT_PUBLISHED_FROM - SECOND, "late"),
])
def test_a_publication_that_is_not_yet_due_to_be_flagged_is_never_flagged(record, now, state):
    out = sw.evening(record, now)
    assert (out["state"], out["judgement"], out["alert"], out["action"], out["key"]) == (state, sw.OK, False, None, None)
    assert out["next_session"] == "2026-09-11" and out["covers_through"] == "2026-09-10"


@pytest.mark.parametrize("now", [NOT_PUBLISHED_FROM, LIMIT - timedelta(hours=sw.ALERT_WITHIN_HOURS),
                                 LIMIT - timedelta(hours=1), LIMIT - SECOND])
def test_a_late_publication_is_flagged_from_the_earlier_of_its_two_deadlines(record, now):
    out = sw.evening(record, now)
    assert (out["state"], out["judgement"], out["alert"]) == ("late", sw.NOT_PUBLISHED, True)
    assert out["key"] == "evening:not_published:2026-09-11"
    assert out["action"] == sw.DISPATCH_HINT and "only_if_unpublished" in out["action"]
    assert "2026-09-11 session is not published yet" in out["sentence"]
    assert f"{out['hours_to_limit']:g} hours after this watch's clock" in out["sentence"]
    assert out["hours_to_limit"] == round((LIMIT - now).total_seconds() / 3600, 2)
    assert sw._instant(out["not_published_from"]) == NOT_PUBLISHED_FROM


def test_on_an_ordinary_night_the_limit_rule_is_the_earlier_deadline(record):
    """Six hours before a weekday open is earlier than ten hours after the evening's slot."""
    primary = datetime(2026, 9, 14, 22, 16, tzinfo=UTC)               # Monday 6:16 PM EDT
    tuesday_open = datetime(2026, 9, 15, 13, 30, tzinfo=UTC)
    assert sw.not_published_from(record, "2026-09-14", tuesday_open) == tuesday_open - timedelta(hours=6)
    assert tuesday_open - timedelta(hours=6) < primary + timedelta(hours=sw.NOT_PUBLISHED_AFTER_PRIMARY_HOURS)
    # with no readable policy there is no primary slot: the limit rule alone
    bare = copy.deepcopy(record)
    del bare["run"]["delivery"]
    assert sw.not_published_from(bare, "2026-09-11", LIMIT) == LIMIT - timedelta(hours=sw.ALERT_WITHIN_HOURS)
    assert sw.not_published_from(bare, "2026-09-11", None) is None


def test_an_on_time_start_that_did_not_publish_is_flagged_at_quarter_to_ten(record):
    assert sw.evening(record, PUBLISHED_BY - SECOND, on_time_start=True)["judgement"] == sw.OK
    out = sw.evening(record, PUBLISHED_BY, on_time_start=True)
    assert (out["judgement"], out["alert"], out["key"]) == (sw.NOT_PUBLISHED, True, "evening:not_published:2026-09-11")
    assert "a dispatch in the dispatcher's first evening slot started its evening, and it was still not on main at" in out["sentence"]
    # without an on-time start listed, 9:45 PM ET says nothing: the run may have been started late
    quiet = sw.evening(record, PUBLISHED_BY)
    assert (quiet["judgement"], quiet["alert"], quiet["published_by"]) == (sw.OK, False, None)


MONDAY_DONE = datetime(2026, 9, 14, 20, 15, tzinfo=UTC)      # the session after the missed one completes
TUESDAY_OPEN = datetime(2026, 9, 15, 13, 30, tzinfo=UTC)     # and this is its own recovery limit


@pytest.mark.parametrize("now,alert,behind", [
    (LIMIT, True, 1),
    (MONDAY_DONE - SECOND, True, 1),                                  # 6 h 45 min after the limit: still flagged
    (LIMIT + timedelta(hours=sw.MISSING_ALERT_HOURS) - SECOND, True, 2),    # the first night's own twelve hours
])
def test_a_missing_publication_is_flagged_for_a_bounded_time(record, now, alert, behind):
    out = sw.evening(record, now)
    assert (out["state"], out["judgement"], out["alert"]) == ("missing", sw.MISSING, alert)
    assert out["key"] == "evening:missing:2026-09-11"
    assert out["sessions_behind"]["count"] == behind
    assert sw.MISSING_HINT in out["action"]
    assert "was not published" in out["sentence"] and "still covers 2026-09-10" in out["sentence"]
    assert out["hours_to_limit"] <= 0


def test_one_missed_night_goes_quiet_after_its_bound_while_no_later_session_has_completed(record):
    """The fixture's missed session is a Friday: its limit is Monday's open, and until Monday completes the
    record is one session behind. Twelve hours after the limit Monday has completed, so the one-night case is
    held on a schedule whose next session is made to complete later."""
    late = copy.deepcopy(record)
    for row in late["run"]["calendar"]["schedule"]["sessions"]:
        if row["session"] == "2026-09-14":
            row["completion_at"] = "2026-09-15T08:00:00-04:00"     # SYNTHETIC: Monday completes after the bound
    edge = LIMIT + timedelta(hours=sw.MISSING_ALERT_HOURS)
    assert sw.evening(late, edge - SECOND)["alert"] is True
    out = sw.evening(late, edge)
    assert (out["judgement"], out["alert"], out["sessions_behind"]["count"], out["key"]) == (sw.MISSING, False, 1, None)
    assert out["action"] == sw.MISSING_HINT
    # on the real schedule Monday HAS completed by then and its own limit is 13 hours off: quiet as well
    real = sw.evening(record, edge)
    assert (real["alert"], real["sessions_behind"]["count"], real["sessions_behind"]["newest"]) == (False, 2, "2026-09-14")


@pytest.mark.parametrize("now,alert,key", [
    (TUESDAY_OPEN - timedelta(hours=sw.ALERT_WITHIN_HOURS) - SECOND, False, None),   # Monday may still publish
    (TUESDAY_OPEN - timedelta(hours=sw.ALERT_WITHIN_HOURS), True, "evening:not_published:2026-09-14"),
    (TUESDAY_OPEN, True, "evening:missing:2026-09-14"),
    (TUESDAY_OPEN + timedelta(hours=6), True, "evening:missing:2026-09-14"),       # inside its twelve hours
    (datetime(2026, 9, 15, 20, 15, 1, tzinfo=UTC), False, None),                   # Tuesday is done: it is judged now,
])                                                                                 # and its own limit is 17 hours off
def test_a_second_missed_night_in_a_row_is_flagged_by_the_first_nights_own_rule_under_its_own_key(record, now, alert,
                                                                                                    key):
    """The record still names the first missed session, so ``missing`` alone would go quiet after twelve hours
    while the service is two sessions behind. The newest completed session is judged too, under its own key."""
    out = sw.evening(record, now)
    assert (out["judgement"], out["alert"], out["key"]) == (sw.MISSING, alert, key)
    assert out["sessions_behind"]["count"] >= 2 and out["sessions_behind"]["newest"] >= "2026-09-14"
    assert "none of them is published" in out["sentence"] and sw.BEHIND_HINT in out["action"]
    newest_limit = sw._instant(out["sessions_behind"]["newest_limit"])
    assert f"The first, {out['next_session']}: {sw.MISSING_HINT}" in out["action"]
    can_still = f"The newest, {out['sessions_behind']['newest']}, can still be published: {sw.DISPATCH_HINT}"
    assert (can_still in out["action"]) == (now < newest_limit)


def test_the_missing_hint_does_not_say_nothing_can_publish_the_session():
    assert "Nothing can publish" not in sw.MISSING_HINT
    assert "plain dispatch" in sw.MISSING_HINT and "session box filled still can" in sw.MISSING_HINT


def test_a_record_with_no_readable_delivery_policy_is_flagged_on_its_limit_all_the_same(record):
    """Without ``run.delivery`` freshness answers `pending` until the limit: the alert reads the limit, not the word."""
    bare = copy.deepcopy(record)
    del bare["run"]["delivery"]
    near = LIMIT - timedelta(hours=1)
    out = sw.evening(bare, near)
    assert (out["state"], out["judgement"], out["alert"]) == ("pending", sw.NOT_PUBLISHED, True)
    assert "its publication is still pending" in out["sentence"] and out["action"] == sw.DISPATCH_HINT
    far = sw.evening(bare, LIMIT - timedelta(hours=sw.ALERT_WITHIN_HOURS) - SECOND)
    assert (far["state"], far["judgement"], far["alert"]) == ("pending", sw.OK, False)


def test_a_record_that_cannot_say_answers_unknown_and_flags_nothing(record):
    bare = copy.deepcopy(record)
    del bare["run"]["calendar"]
    out = sw.evening(bare, LIMIT - SECOND)
    assert (out["state"], out["judgement"], out["alert"], out["hours_to_limit"]) == ("unknown", sw.UNKNOWN, False, None)
    assert "research only" in out["sentence"]


# ---------------------------------------------------------------- morning ---
def test_the_morning_check_is_judged_from_its_alert_time_and_keeps_its_answer_through_the_gates_line(record):
    raw = encode(record)
    files = handoff(raw, None)
    assert sw.morning_alert("2026-09-11") == ALERT and sw.MORNING_ALERT_CT == "08:25"
    assert sw.morning_due("2026-09-11") == DUE and sw.MORNING_DUE_CT == "08:45"
    assert sw.morning_alert("2026-12-15").astimezone(UTC).strftime("%H:%M") == "14:25"     # 8:25 AM CST
    out = sw.morning(record, raw, None, "morning.json is not a regular file", ALERT - SECOND, **files)
    assert (out["judgement"], out["alert"], out["receipt"], out["key"]) == (sw.NOT_DUE, False, None, None)
    at = sw.morning(record, raw, None, "morning.json is not a regular file", ALERT, **files)
    assert (at["judgement"], at["alert"], at["key"]) == (sw.NOT_LANDED, True, "morning:not_landed:2026-09-11")
    assert at["alert_at"] == "2026-09-11T08:25:00-05:00" and "landed by 2026-09-11T08:25:00-05:00" in at["sentence"]
    later = sw.morning(record, raw, None, "morning.json is not a regular file", DUE, **files)
    assert (later["judgement"], later["key"]) == (at["judgement"], at["key"])         # the same key: nothing more
    assert later["due_at"] == "2026-09-11T08:45:00-05:00" and "landed by 2026-09-11T08:45:00-05:00" in later["sentence"]


@pytest.mark.parametrize("generated", [COLLECT, COLLECT + timedelta(minutes=22), CUTOFF])
def test_a_check_bound_to_this_record_inside_its_window_has_landed(record, generated):
    raw = encode(record)
    seen = receipt(raw, generated)
    out = sw.morning(record, raw, seen, None, CUTOFF, **handoff(raw, seen))
    assert (out["judgement"], out["alert"], out["action"], out["key"]) == (sw.LANDED, False, None, None)
    opens = COLLECT + timedelta(minutes=30)
    assert out["receipt"] == {"generated_at": generated.isoformat(), "status": "observed", "bound_to_this_record": True,
                              "same_session_other_publication": False, "before_window_opened": generated < opens,
                              "ticket_rows": 0, "rows_with_recent_price": 0, "observation_run_id": None}
    assert "landed inside its collection window" in out["sentence"]
    assert "orders-morning.json is checked for this orders.json" in out["sentence"]
    assert out["orders_morning"] == orders.CHECKED


def test_a_check_that_landed_says_when_it_ran_and_how_many_rows_it_priced(record):
    """Every real ticket morning from 3 to 16 November 2026 was a receipt generated before the open with every
    price stale. That is a check that landed and quoted nothing, and the sentence says so; it is not an alert."""
    raw = encode(record)
    stale = {"trade": {"status": "stale"}, "quote": {"status": "stale"}}
    early = receipt(raw, COLLECT + timedelta(minutes=22), status="partial", rows=[stale])
    out = sw.morning(record, raw, early, None, CUTOFF, **handoff(raw, early))
    assert (out["judgement"], out["alert"]) == (sw.LANDED, False)
    assert "generated before the entry window opened, and 0 of its 1 ticket row carried a recent price" in out["sentence"]
    priced = receipt(raw, COLLECT + timedelta(minutes=35), rows=[{"trade": {"status": "recent"}, "quote": {"status": "stale"}}, stale])
    out = sw.morning(record, raw, priced, None, CUTOFF, **handoff(raw, priced))
    assert "generated after the entry window opened, and 1 of its 2 ticket rows carried a recent price" in out["sentence"]


def _broken(raw: bytes, seen: dict, how: str) -> dict:
    files = handoff(raw, seen)
    if how == "absent":
        files["orders_morning_raw"] = None
    elif how == "pending":
        files = handoff(raw, seen, checked=False)
    elif how == "no_check":
        files["orders_morning_raw"] = orders.encode(orders.build_morning(files["orders_raw"], None))
    elif how == "other_orders":
        other = orders_for(raw + b" ")                  # another night's orders.json
        files["orders_morning_raw"] = orders.encode(orders.build_morning(other, json.dumps(seen).encode()))
    elif how == "schema":
        value = json.loads(files["orders_morning_raw"])
        value["status"] = "maybe"
        files["orders_morning_raw"] = json.dumps(value).encode()
    elif how == "earlier":
        value = json.loads(files["orders_morning_raw"])
        value["version"] = 1
        files["orders_morning_raw"] = json.dumps(value).encode()
    elif how == "earlier_orders":
        # orders.json as an earlier version of the handoff's rules wrote it, and the go/cancel file a morning run
        # derives for such a file (25 November 2026: the morning after the merge that moved orders.VERSION)
        value = json.loads(files["orders_raw"])
        value["version"] = orders.VERSION - 1
        files["orders_raw"] = orders.encode(value)
        files["orders_morning_raw"] = orders.encode(orders.earlier_version_morning(files["orders_raw"]))
    elif how == "no_orders":
        files["orders_raw"] = None
    elif how == "unbound_orders":
        files["orders_raw"] = orders_for(raw + b"\n")
    elif how == "unreadable_orders":
        files["orders_raw"] = b"{not json"
    return files


@pytest.mark.parametrize("how,words,reason", [
    ("absent", "there is no orders-morning.json beside orders.json", None),
    ("pending", "orders-morning.json says pending (morning_check_pending): the evening wrote it, and no morning run "
                "has rewritten it", "morning_check_pending"),
    ("no_check", "orders-morning.json says no_check (no_morning_check): the morning run that wrote it found no "
                 "receipt on main, bound to this record, of a check that ran", "no_morning_check"),
    ("earlier_orders", "orders-morning.json says no_check (orders_earlier_version): orders.json was written under "
                       "an earlier version of the handoff's rules, so no morning check is applied to it",
     "orders_earlier_version"),
    ("other_orders", "orders-morning.json is bound to another orders.json", None),
    ("schema", "orders-morning.json does not meet its schema or hold its hash", None),
    ("earlier", "orders-morning.json was written under an earlier version of this code", None),
    ("no_orders", "there is no orders.json beside the record", None),
    ("unbound_orders", "orders.json is not bound to this record", None),
    ("unreadable_orders", "orders.json cannot be read", None),
])
def test_a_receipt_that_landed_without_a_checked_orders_morning_is_not_checked(record, how, words, reason):
    raw = encode(record)
    seen = receipt(raw, COLLECT + timedelta(minutes=22))
    out = sw.morning(record, raw, seen, None, ALERT, **_broken(raw, seen, how))
    assert (out["judgement"], out["alert"], out["key"]) == (sw.NOT_CHECKED, True, "morning:not_checked:2026-09-11")
    assert words in out["sentence"] and out["orders_morning"] == words
    assert out["orders_morning_reason"] == reason
    # the hint says what the file's own reason means, where the watch can know it
    assert out["action"] == (sw.NOT_CHECKED_HINTS[reason] if reason else sw.NOT_CHECKED_HINT)
    assert "landed inside its collection window" in out["sentence"] and "by 2026-09-11T08:25:00-05:00" in out["sentence"]
    assert sw.morning(record, raw, seen, None, ALERT - SECOND, **_broken(raw, seen, how))["judgement"] == sw.NOT_DUE


def test_the_not_checked_words_and_hints_are_fixed_phrases_for_the_files_own_reasons(record):
    """Every reason a go/cancel file that is not checked can give (``orders.CANCEL_ALL_REASONS``) has its own fixed
    words and hint; the earlier-version hint points at the version change and not at morning.yml's run; and a
    reason the table does not hold, the file's free text, is never printed."""
    assert set(sw.NOT_CHECKED_WORDS) == set(sw.NOT_CHECKED_HINTS) == set(orders.CANCEL_ALL_REASONS)
    assert len(set(sw.NOT_CHECKED_HINTS.values())) == len(orders.CANCEL_ALL_REASONS)
    earlier = sw.NOT_CHECKED_HINTS["orders_earlier_version"]
    assert "src/orders.VERSION" in earlier and "nothing in morning.yml's run is at fault" in earlier
    assert "the next evening run rewrites orders.json" in earlier
    assert "read morning.yml's run" in sw.NOT_CHECKED_HINTS["morning_check_pending"]
    assert "read morning.yml's runs" in sw.NOT_CHECKED_HINTS["no_morning_check"]
    raw = encode(record)
    seen = receipt(raw, COLLECT + timedelta(minutes=22))
    files = _broken(raw, seen, "pending")
    # a file whose reason is free text (no validator admits it; the watch's own reader is stubbed to return it)
    free = {**orders.validate(files["orders_morning_raw"], "orders_morning"), "cancel_all_reason": "SECRET free text"}
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(orders, "validate", lambda raw, kind="orders": free)
        problem, reason = sw.orders_morning_answer(raw, files["orders_raw"], files["orders_morning_raw"])
    assert (problem, reason) == ("orders-morning.json says pending: no morning check was applied to these orders", None)
    assert sw.orders_morning_problem(raw, files["orders_raw"], files["orders_morning_raw"]).startswith(
        "orders-morning.json says pending (morning_check_pending): ")


def test_a_go_cancel_file_for_an_earlier_version_orders_names_no_finished_run(record):
    """The 25 November 2026 morning: the check landed, orders.json was an earlier version's, and the go/cancel file
    said so. Any morning run writes that same file for it, so a run that finished since changes nothing: the alert
    names the reason and not the run. A pending file beside the same finished run names it."""
    raw = encode(record)
    seen = receipt(raw, COLLECT + timedelta(minutes=22))
    done = {"id": 8300, "created_at": "2026-09-11T13:21:52Z", "conclusion": "success"}
    out = sw.morning(record, raw, seen, None, ALERT, finished=done, **_broken(raw, seen, "earlier_orders"))
    assert (out["judgement"], out["orders_morning_reason"]) == (sw.NOT_CHECKED, "orders_earlier_version")
    assert "run 8300" not in out["sentence"] and "Read main" not in out["sentence"]
    pending = sw.morning(record, raw, seen, None, ALERT, finished=done, **_broken(raw, seen, "pending"))
    assert pending["sentence"].endswith(
        " The run listing shows run 8300 finished (success), created 2026-09-11T13:21:52Z. This watch read main "
        "before it read the listing: if that run finished in between, its orders-morning.json is on main now and not "
        "in this watch's copy; if it finished earlier, it left main as this watch read it. Read main before acting "
        "on this.")


@pytest.mark.parametrize("status", ["provider_unavailable", "inapplicable", "unavailable", None, 7])
def test_a_receipt_that_says_it_quoted_nothing_has_not_landed(record, status):
    raw = encode(record)
    seen = receipt(raw, COLLECT + timedelta(minutes=22), status=status)
    out = sw.morning(record, raw, seen, None, CUTOFF, **handoff(raw, seen))
    assert (out["judgement"], out["alert"]) == (sw.NOT_LANDED, True) and "it quoted nothing" in out["sentence"]


def test_the_statuses_that_count_as_a_check_that_ran_are_the_collectors_own():
    from src import morning
    assert set(sw.RAN_STATUSES) < set(morning.STATUSES)
    assert set(morning.STATUSES) - set(sw.RAN_STATUSES) == {"provider_unavailable", "inapplicable"}


def test_a_check_for_an_earlier_publication_of_the_same_session_has_landed(record):
    """The session is published again after the morning: the receipt on disk is bound to the earlier bytes.
    Saying no check landed would be false, and on a ticket night it would mail."""
    raw = encode(record)
    session = sw.freshness.morning_window(record)["applicable_session"]
    earlier = receipt(raw, COLLECT + timedelta(minutes=22),
                      publication={"data_sha256": "0" * 64, "measured_session": record["run"]["session"],
                                   "applicable_session": session})
    out = sw.morning(record, raw, earlier, None, CUTOFF, **handoff(raw, None))
    assert (out["judgement"], out["alert"]) == (sw.LANDED, False)
    assert "for an earlier publication of this session" in out["sentence"]
    other = receipt(raw, COLLECT + timedelta(minutes=22),
                    publication={"data_sha256": "0" * 64, "measured_session": "2026-09-09", "applicable_session": session})
    assert sw.morning(record, raw, other, None, CUTOFF, **handoff(raw, None))["judgement"] == sw.NOT_LANDED


@pytest.mark.parametrize("change", [
    {"dry_run": True}, {"dry_run": None},                                       # a rehearsal
    {"status": "provider_unavailable"}, {"status": "inapplicable"},             # one that quoted nothing
    {"generated_at": (CUTOFF + timedelta(hours=3)).isoformat()},                 # after the entry window
    {"generated_at": (COLLECT - SECOND).isoformat()},                            # before the collection window
    {"applicable": "2026-09-14"},                                               # for another applicable session
], ids=["rehearsal", "dry-run-unsaid", "provider-unavailable", "inapplicable", "after-cutoff", "before-collection",
        "other-applicable"])
def test_a_same_session_check_counts_only_when_it_is_one_that_ran_inside_its_window(record, change):
    """Each guard of the earlier-publication branch, one at a time: a rehearsal, a check that quoted nothing, a
    receipt from outside its window and one for another applicable session never silence the morning alert."""
    raw = encode(record)
    session = sw.freshness.morning_window(record)["applicable_session"]
    change = dict(change)
    applicable = change.pop("applicable", session)
    earlier = receipt(raw, COLLECT + timedelta(minutes=22),
                      publication={"data_sha256": "0" * 64, "measured_session": record["run"]["session"],
                                   "applicable_session": applicable}, **change)
    out = sw.morning(record, raw, earlier, None, CUTOFF, **handoff(raw, None))
    assert (out["judgement"], out["alert"], out["key"]) == (sw.NOT_LANDED, True, "morning:not_landed:2026-09-11")


@pytest.mark.parametrize("change,words", [
    ({"publication": {"data_sha256": "0" * 64}}, "bound to another publication"),
    ({"publication": None}, "bound to another publication"),
    ({"generated_at": (COLLECT - SECOND).isoformat()}, "before the collection window opened"),
    ({"generated_at": (CUTOFF + SECOND).isoformat()}, "after the entry window closed"),
    ({"generated_at": "2026-09-11T13:22:00"}, "names no generation instant"),       # no offset
    ({"generated_at": None}, "names no generation instant"),
    ({"dry_run": True}, "is a rehearsal"),
    ({"dry_run": None}, "is a rehearsal"),
])
def test_a_check_that_is_not_this_records_or_not_in_its_window_has_not_landed(record, change, words):
    raw = encode(record)
    seen = receipt(raw, COLLECT + timedelta(minutes=22), **change)
    out = sw.morning(record, raw, seen, None, CUTOFF, **handoff(raw, None))
    assert out["judgement"] == sw.NOT_LANDED and words in out["sentence"]
    assert "the record published 1 ticket." in out["sentence"]
    assert out["alert"] is True and out["action"] == sw.MORNING_HINT


def test_an_absent_morning_file_has_not_landed_and_says_why(record):
    raw = encode(record)
    out = sw.morning(record, raw, None, "morning.json is not a regular file", CUTOFF, **handoff(raw, None))
    assert out["judgement"] == sw.NOT_LANDED and out["receipt"] is None and out["alert"] is True
    assert "morning.json is not a regular file" in out["sentence"]


@pytest.mark.parametrize("now,alert", [
    (ALERT + timedelta(hours=sw.MORNING_ALERT_HOURS) - SECOND, True),
    (ALERT + timedelta(hours=sw.MORNING_ALERT_HOURS), False),
])
def test_a_check_that_did_not_land_is_flagged_for_a_bounded_time(record, now, alert):
    raw = encode(record)
    out = sw.morning(record, raw, None, "morning.json is not a regular file", now, **handoff(raw, None))
    assert (out["judgement"], out["alert"], out["key"] is not None) == (sw.NOT_LANDED, alert, alert)


@pytest.mark.parametrize("stages,count,words", [
    ({"reaction": 0, "anticipation": 0}, 0, "the record published 0 tickets."),
    ({"reaction": 2, "anticipation": 1}, 3, "the record published 3 tickets."),
])
def test_a_missing_check_is_flagged_with_or_without_a_ticket(record, stages, count, words):
    changed = copy.deepcopy(record)
    for family, value in stages.items():
        changed["funnel"][family]["stages"]["ticket"] = value
    raw = encode(changed)
    out = sw.morning(changed, raw, None, "morning.json is not a regular file", CUTOFF, **handoff(encode(record), None))
    assert out["tickets"] == count and out["judgement"] == sw.NOT_LANDED and words in out["sentence"]
    # every session's morning check is the service's: a record with no ticket still needs one
    assert out["alert"] is True


@pytest.mark.parametrize("break_it", [
    lambda r: r.pop("funnel"),
    lambda r: r["funnel"].__setitem__("reaction", []),
    lambda r: r["funnel"]["anticipation"]["stages"].__setitem__("ticket", True),
    lambda r: r["funnel"]["reaction"]["stages"].__setitem__("ticket", -1),
    lambda r: r["funnel"]["reaction"]["stages"].pop("ticket"),
])
def test_a_record_that_does_not_count_its_tickets_is_flagged_and_says_so(record, break_it):
    changed = copy.deepcopy(record)
    break_it(changed)
    assert sw.ticket_count(changed) is None
    out = sw.morning(changed, encode(changed), None, "morning.json is not a regular file", CUTOFF,
                     orders_raw=None, orders_morning_raw=None)
    assert out["judgement"] == sw.NOT_LANDED and out["alert"] is True
    assert "does not say how many tickets it published" in out["sentence"]


def test_a_record_without_an_entry_window_cannot_be_judged(record):
    bare = copy.deepcopy(record)
    del bare["run"]["timing"]
    out = sw.morning(bare, encode(bare), None, None, CUTOFF, orders_raw=None, orders_morning_raw=None)
    assert (out["judgement"], out["alert"]) == (sw.UNKNOWN, False) and "cannot be judged" in out["sentence"]


# ---------------------------------------------------------------- handoff ---
def test_the_handoff_files_the_evening_writes_are_bound_and_quiet(record, tmp_path):
    docs = docs_with(tmp_path, record)
    out = sw.handoff(docs, record, encode(record))
    assert (out["judgement"], out["alert"], out["problems"], out["key"]) == (sw.BOUND, False, [], None)


def _break_handoff(docs: Path, how: str) -> None:
    if how == "no_orders":
        (docs / orders.FILE).unlink()
    elif how == "linked_orders":
        real = docs.parent / "orders-elsewhere.json"
        real.write_bytes((docs / orders.FILE).read_bytes())
        (docs / orders.FILE).unlink()
        (docs / orders.FILE).symlink_to(real)
    elif how == "unbound":
        (docs / sw.DATA_FILE).write_bytes((docs / sw.DATA_FILE).read_bytes() + b"\n")
    elif how == "no_morning":
        (docs / orders.MORNING_FILE).unlink()
    elif how == "morning_unbound":
        other = orders.encode(orders.pending_morning(orders_for((docs / sw.DATA_FILE).read_bytes() + b" ")))
        (docs / orders.MORNING_FILE).write_bytes(other)
    elif how == "morning_schema":
        (docs / orders.MORNING_FILE).write_text('{"version": 6, "kind": "orders_morning"}')
    elif how == "positions_unbound":
        other = orders_for((docs / sw.DATA_FILE).read_bytes() + b" ")
        (docs / orders.POSITIONS_FILE).write_bytes(
            orders.encode(orders.positions_template(json.loads(other), other)))
    elif how == "orders_schema":
        (docs / orders.FILE).write_text('{"version": 6}')


@pytest.mark.parametrize("how,phrase", [
    ("no_orders", sw.HANDOFF_MISSING),
    ("linked_orders", sw.HANDOFF_MISSING),
    ("unbound", "orders.json is not bound to data.json"),
    ("no_morning", "orders-morning.json is missing beside orders.json: every ticket is cancelled until it is written"),
    ("morning_unbound", "orders-morning.json is not bound to orders.json"),
    ("morning_schema", "orders-morning.json cannot be read or does not meet its schema"),
    ("positions_unbound", "positions-template.json is not bound to orders.json"),
    ("orders_schema", "orders.json cannot be read or does not meet its schema"),
])
def test_each_handoff_problem_is_a_fixed_phrase_with_no_path_or_exception_text(record, tmp_path, how, phrase):
    docs = docs_with(tmp_path, record)
    _break_handoff(docs, how)
    data = json.loads((docs / sw.DATA_FILE).read_bytes())
    out = sw.handoff(docs, data, (docs / sw.DATA_FILE).read_bytes())
    assert out["judgement"] == sw.UNBOUND and out["alert"] is True and phrase in out["problems"]
    assert out["key"] == "handoff:unbound:2026-09-10" and out["action"] == sw.HANDOFF_HINT
    for text in out["problems"] + [out["sentence"]]:
        assert str(tmp_path) not in text and "/" not in text and "Errno" not in text and "Error" not in text
        assert text == sw.HANDOFF_MISSING or text == sw.HANDOFF_UNCHECKABLE or text in sw.HANDOFF_PHRASES \
            or text.endswith("cannot be read or does not meet its schema") or text == out["sentence"]


def test_the_fixed_phrases_are_the_ones_orders_check_writes():
    """Every phrase the watch passes through verbatim is a sentence src/orders.check() can return: written out
    in its source, or as its f-string over the one file name it names."""
    source = Path(orders.__file__).read_text()
    for phrase in sw.HANDOFF_PHRASES:
        spellings = {phrase} | {phrase.replace(name, placeholder)
                                for name in (orders.MORNING_FILE, orders.POSITIONS_FILE)
                                for placeholder in ("{MORNING_FILE}", "{name}")}
        assert any(spelling in source for spelling in spellings), phrase


def test_a_morning_file_main_cannot_derive_again_is_said_in_its_own_phrase(record, tmp_path):
    """orders-morning.json checked against one receipt, then main's receipt changed: orders.check()'s own path-free
    sentence passes through, never folded into the schema phrase."""
    raw = encode(record)
    docs = docs_with(tmp_path, record, receipt(raw, COLLECT + timedelta(minutes=22)))
    (docs / sw.MORNING_FILE).write_text(json.dumps(receipt(raw, COLLECT + timedelta(minutes=23))))
    out = sw.handoff(docs, record, raw)
    assert out["problems"] == [f"{orders.MORNING_FILE} is checked against a morning receipt main does not carry"]


def _check_sentences() -> list[tuple[str, bool]]:
    """Every sentence orders.check() and _morning_problems() can write, as (text, names a path or quotes an
    exception), read off the source: a {name} loop is rendered for both companion files."""
    import ast
    tree = ast.parse(Path(orders.__file__).read_text())
    names = {"MORNING_FILE": orders.MORNING_FILE, "POSITIONS_FILE": orders.POSITIONS_FILE, "FILE": orders.FILE}
    out = []

    def render(node, name):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return node.value, False
        text, quotes = "", False
        for part in node.values:
            if isinstance(part, ast.Constant):
                text += part.value
            elif isinstance(part.value, ast.Name) and part.value.id in names:
                text += names[part.value.id]
            elif isinstance(part.value, ast.Name) and part.value.id == "name":
                text += name
            else:
                quotes = True
                text += "{...}"
        return text, quotes
    for function in (n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ("check", "_morning_problems")):
        for node in ast.walk(function):
            values = []
            if isinstance(node, ast.Call) and getattr(node.func, "attr", None) == "append" and node.args:
                values = [node.args[0]]
            elif isinstance(node, ast.Return) and isinstance(node.value, (ast.List, ast.IfExp)):
                lists = [node.value] if isinstance(node.value, ast.List) else [node.value.body, node.value.orelse]
                values = [element for item in lists if isinstance(item, ast.List) for element in item.elts]
            for value in values:
                if isinstance(value, (ast.Constant, ast.JoinedStr)):
                    for name in (orders.POSITIONS_FILE, orders.MORNING_FILE):
                        out.append(render(value, name))
    return sorted(set(out))


def test_every_sentence_orders_check_writes_is_passed_through_or_named_by_its_file():
    sentences = _check_sentences()
    assert len(sentences) >= 12                                   # the parse found the function's sentences
    for text, quotes in sentences:
        if quotes:
            # one that quotes an exception (a path, a schema's words) is said by the file it names
            assert sw.handoff_phrase(text) in [f"{name} cannot be read or does not meet its schema"
                                               for name in (orders.FILE, orders.POSITIONS_FILE, orders.MORNING_FILE)], text
        else:
            assert sw.handoff_phrase(text) == text and text in sw.HANDOFF_PHRASES, text


def test_two_problems_of_one_file_are_one_phrase_and_a_new_sentence_is_said_by_its_file(record, tmp_path,
                                                                                         monkeypatch):
    """handoff()'s own two rules, whatever check() writes: a phrase is said once, and a sentence it has no phrase
    for -- one a later check() might write -- is said by the file it begins with, never quoted."""
    raw = encode(record)
    docs = docs_with(tmp_path, record)
    schema = f"{orders.MORNING_FILE} cannot be read or does not meet its schema"
    monkeypatch.setattr(orders, "check", lambda docs: [f"{orders.MORNING_FILE}: one /path", f"{orders.MORNING_FILE}: two"])
    assert sw.handoff(docs, record, raw)["problems"] == [schema]
    monkeypatch.setattr(orders, "check", lambda docs: [f"{orders.MORNING_FILE} is something a later check says"])
    assert sw.handoff(docs, record, raw)["problems"] == [schema]


def test_a_check_that_raises_is_a_check_that_could_not_be_made(record, tmp_path, monkeypatch):
    docs = docs_with(tmp_path, record)

    def raises(_docs):
        raise OSError("/somewhere/private: permission denied")
    monkeypatch.setattr(orders, "check", raises)
    out = sw.handoff(docs, record, encode(record))
    assert out["problems"] == [sw.HANDOFF_UNCHECKABLE] and "private" not in out["sentence"]
    assert sw.handoff_phrase("something new: /a/b") == sw.HANDOFF_UNCHECKABLE


# -------------------------------------------------------------- scheduler ---
def evening_run(created, **fields) -> dict:
    return run(created_at=created, **fields)


DISPATCH = {"event": "workflow_dispatch", "display_title": sw.EVENING_DISPATCH_TITLE}
#: SYNTHETIC: the dispatcher's 6:20 PM ET start of the evening before (10 September), which makes it read as in use
#: on the 11th (``sw.dispatcher_evening_seen()``). It was created before the 11 September session completed, so it
#: is no run of that night's.
IN_USE = [evening_run(datetime(2026, 9, 10, 22, 21, tzinfo=UTC), id=6001, **DISPATCH)]


@pytest.mark.parametrize("runs,now,judgement,key", [
    ([], STARTED_BY - SECOND, sw.NOT_DUE, None),                                  # none, before its deadline
    (IN_USE, STARTED_BY - SECOND, sw.NOT_DUE, None),
    (IN_USE, STARTED_BY, sw.NOT_STARTED, "evening:not_started:2026-09-11"),       # none, at it, the dispatcher in use
    ([], STARTED_BY, sw.NOT_STARTED, None),                                       # none, and no dispatcher in use:
    ([], RETRY + timedelta(hours=4), sw.NOT_STARTED, None),                       # said, and no alert of its own
    ([evening_run(datetime(2026, 9, 12, 3, 30, tzinfo=UTC))], RETRY + timedelta(hours=4), sw.STARTED_LATE,
     "scheduler:evening:started_late"),                                            # the backup cron only
    ([evening_run(EVENING_FIRST_SLOT + timedelta(minutes=1), **DISPATCH)], STARTED_BY, sw.ON_TIME, None),
    ([evening_run(EVENING_FIRST_SLOT, **DISPATCH)], STARTED_BY, sw.ON_TIME, None),           # at the slot
    ([evening_run(EVENING_FIRST_SLOT + timedelta(minutes=ds.DUE_MINUTES) - SECOND, **DISPATCH)], STARTED_BY,
     sw.ON_TIME, None),                                                            # the last second of its window
    ([evening_run(EVENING_FIRST_SLOT + timedelta(minutes=ds.DUE_MINUTES), **DISPATCH)], STARTED_BY + SECOND,
     sw.STARTED_LATE, "scheduler:evening:started_late"),                           # exactly at the due bound
    ([evening_run(EVENING_FIRST_SLOT + timedelta(minutes=1), event="workflow_dispatch",
                  display_title="Evening dispatch")], STARTED_BY, sw.STARTED_LATE,
     "scheduler:evening:started_late"),                                            # a hand dispatch is not the dispatcher's
    (IN_USE + [evening_run(EVENING_FIRST_SLOT + timedelta(minutes=1), event="workflow_dispatch",
                           display_title=sw.EVENING_REHEARSAL_TITLE)], STARTED_BY, sw.NOT_STARTED,
     "evening:not_started:2026-09-11"),                                            # a rehearsal is ignored
    (IN_USE + [evening_run(EVENING_FIRST_SLOT + timedelta(minutes=1), event="workflow_dispatch",
                           display_title="Evening backfill 2026-09-09")], STARTED_BY, sw.NOT_STARTED,
     "evening:not_started:2026-09-11"),                                            # so is another session's backfill
    ([evening_run(EVENING_FIRST_SLOT + timedelta(minutes=1), event="workflow_dispatch",
                  display_title="Evening backfill 2026-09-11")], STARTED_BY, sw.STARTED_LATE,
     "scheduler:evening:started_late"),                                            # this session's backfill counts
    (IN_USE + [evening_run(EVENING_FIRST_SLOT + timedelta(minutes=1), head_branch="other", **DISPATCH)], STARTED_BY,
     sw.NOT_STARTED, "evening:not_started:2026-09-11"),                            # another branch is ignored
    (IN_USE + [evening_run(COMPLETION - SECOND, **DISPATCH)], STARTED_BY, sw.NOT_STARTED,
     "evening:not_started:2026-09-11"),                                            # before the session completed
    ([evening_run(EVENING_FIRST_SLOT + timedelta(minutes=1), head_branch="other", **DISPATCH),
      evening_run(COMPLETION - SECOND, id=7002, **DISPATCH)], STARTED_BY, sw.NOT_STARTED, None),   # and neither is
                                                                                   # the dispatcher seen in use
    ([evening_run(EVENING_FIRST_SLOT + timedelta(minutes=1), conclusion="failure", **DISPATCH),
      evening_run(EVENING_FIRST_SLOT + timedelta(hours=1), id=7002, conclusion="cancelled"),
      evening_run(EVENING_FIRST_SLOT + timedelta(hours=2), id=7003, conclusion="timed_out"),
      evening_run(EVENING_FIRST_SLOT + timedelta(hours=3), id=7004, conclusion="startup_failure")],
     RETRY + timedelta(hours=2), sw.FAILED, "evening:failed:2026-09-11"),           # every run failed
    ([evening_run(EVENING_FIRST_SLOT + timedelta(minutes=1), conclusion="startup_failure", **DISPATCH)],
     RETRY, sw.FAILED, "evening:failed:2026-09-11"),                               # a workflow file that will not start
    ([evening_run(COMPLETION, event="workflow_dispatch", display_title="Evening dispatch")], STARTED_BY, sw.STARTED_LATE,
     "scheduler:evening:started_late"),                                            # created at completion: listed
    ([evening_run(EVENING_FIRST_SLOT + timedelta(minutes=1), conclusion="failure", **DISPATCH),
      evening_run(EVENING_FIRST_SLOT + timedelta(hours=1), id=7002, status="in_progress", conclusion=None)],
     RETRY, sw.STARTED_LATE, "scheduler:evening:started_late"),   # one still in progress: not failed, and the
    ([evening_run(EVENING_FIRST_SLOT + timedelta(minutes=1), conclusion="failure", **DISPATCH),     # first slot's
      evening_run(EVENING_FIRST_SLOT + timedelta(hours=1), id=7002, status="in_progress", conclusion="failure",
                  run_attempt=2)],                                 # own dispatch ended without its work
     RETRY, sw.STARTED_LATE, "scheduler:evening:started_late"),   # SYNTHETIC: a re-run still carrying its ending
    ([evening_run(EVENING_FIRST_SLOT + timedelta(minutes=1), conclusion="failure", **DISPATCH),
      evening_run(EVENING_FIRST_SLOT + timedelta(minutes=2), id=7002, **DISPATCH)],
     RETRY, sw.ON_TIME, None),                                     # a second dispatch in the first slot did its work
])
def test_the_evenings_scheduler_answer_for_an_unpublished_session(record, runs, now, judgement, key):
    out = sw.judge_evening(record, now, runs, None)
    assert (out["about"], out["session"], out["judgement"], out["key"]) == ("session", "2026-09-11", judgement, key)
    assert out["alert"] is (key is not None)
    assert out["first_slot_at"] == "2026-09-11T18:20:00-04:00" and out["started_by_at"] == "2026-09-11T18:50:00-04:00"
    if judgement == sw.ON_TIME:
        assert out["on_time_run"] == next(r["id"] for r in runs if not sw._without_work(r))


@pytest.mark.parametrize("status", sw.RUNNING_STATUSES)
def test_an_evening_dispatch_still_running_started_on_time_and_clears_nothing_until_it_has_finished(record, status):
    """The 7:00 PM ET watch reads the 6:20 dispatch still queued or running: it started on time, and the standing
    key stays until a run has finished with its work, as the morning's and the watch's own do."""
    going = evening_run(EVENING_FIRST_SLOT + timedelta(minutes=1), status=status, conclusion=None, **DISPATCH)
    out = sw.judge_evening(record, STARTED_BY, [going], None)
    assert (out["judgement"], out["on_time_run"], out["on_time_finished"]) == (sw.ON_TIME, 7001, False)
    assert out["sentence"].endswith(sw.NOT_FINISHED_WORDS)
    assert "scheduler:evening:started_late" not in sw.clears_of({"scheduler": {"evening": out}, "alerts": []})
    done = sw.judge_evening(record, STARTED_BY, [evening_run(EVENING_FIRST_SLOT + timedelta(minutes=1), **DISPATCH)],
                            None)
    assert (done["judgement"], done["on_time_finished"]) == (sw.ON_TIME, True)
    assert sw.NOT_FINISHED_WORDS not in done["sentence"]
    assert "scheduler:evening:started_late" in sw.clears_of({"scheduler": {"evening": done}, "alerts": []})
    # of two dispatches in the first slot, the one that finished is the start named
    both = sw.judge_evening(record, STARTED_BY, [going, evening_run(EVENING_FIRST_SLOT + timedelta(minutes=2),
                                                                   id=7002, **DISPATCH)], None)
    assert (both["on_time_run"], both["on_time_finished"]) == (7002, True)


def test_a_first_slot_dispatch_that_ended_without_its_work_did_not_start_the_evening_on_time(record):
    """A failed or cancelled dispatch in the first slot is named, and the evening is not on time: neither when a
    later start of the dispatcher's published it, nor when the backup cron did."""
    failed = evening_run(EVENING_FIRST_SLOT + timedelta(minutes=1), conclusion="cancelled", **DISPATCH)
    later = evening_run(EVENING_FIRST_SLOT + timedelta(hours=1), id=7002, **DISPATCH)
    out = sw.judge_evening(record, RETRY, [failed, later], None)
    assert (out["judgement"], out["key"], out["on_time_run"]) == (sw.STARTED_LATE, "scheduler:evening:started_late", None)
    assert out["action"] == sw.FIRST_UNFINISHED_HINT
    assert "the dispatch in its first slot ended without its work: run 7001" in out["sentence"]
    assert "a later slot of the dispatcher's (2026-09-11T19:20:00-04:00; " + sw.WHO + ")" in out["sentence"]
    cron = evening_run(datetime(2026, 9, 12, 3, 30, tzinfo=UTC), id=7003)
    out = sw.judge_evening(record, RETRY + timedelta(hours=4), [failed, cron], None)
    assert out["judgement"] == sw.STARTED_LATE and out["action"] == sw.FIRST_UNFINISHED_HINT
    assert out["sentence"].startswith("The 2026-09-11 evening was not started by a dispatch that did its work in any")
    # a later dispatch that ended without its work is no start of the dispatcher's either
    failed_later = evening_run(EVENING_FIRST_SLOT + timedelta(hours=1), id=7004, conclusion="failure", **DISPATCH)
    out = sw.judge_evening(record, RETRY + timedelta(hours=4), [failed, failed_later, cron], None)
    assert out["judgement"] == sw.STARTED_LATE and "a later slot" not in out["sentence"]
    # a clean night keeps the plain words
    out = sw.judge_evening(record, RETRY + timedelta(hours=4), [cron], None)
    assert out["sentence"].startswith("The 2026-09-11 evening was not started by a dispatch in any of the dispatcher's")
    assert out["action"] == sw.SCHEDULER_HINT


def test_an_unreadable_listing_leaves_the_evenings_own_block_unknown_and_quiet(record):
    out = sw.judge_evening(record, RETRY, None, "the run listing answered HTTP 403")
    assert (out["judgement"], out["alert"], out["key"]) == (sw.UNKNOWN, False, None)
    assert "HTTP 403" in out["sentence"]


def test_the_session_is_judged_from_its_own_primary_slot(record):
    """evening_target(): the session's primary slot itself is in; one second before it is not."""
    assert sw.evening_target(record, PRIMARY - SECOND) is None
    assert sw.evening_target(record, PRIMARY)["session"] == "2026-09-11"
    assert sw.evening_target(record, LIMIT - SECOND)["session"] == "2026-09-11"
    assert sw.evening_target(record, LIMIT) is None


#: The guard skips a cron that is not the active UTC slot for the date's offset: 11 September is EDT, so the
#: EST pair (16 23, 16 1) fires and does nothing; in December the EDT pair (16 22, 16 0) does.
@pytest.mark.parametrize("cron,created,skipped", [
    ("16 22 * * 1-5", datetime(2026, 9, 11, 22, 16, 30, tzinfo=UTC), False),       # EDT primary in EDT
    ("16 23 * * 1-5", datetime(2026, 9, 11, 23, 16, 30, tzinfo=UTC), True),        # EST primary in EDT
    ("16 0 * * 2-6", datetime(2026, 9, 12, 0, 16, 30, tzinfo=UTC), False),         # EDT retry in EDT
    ("16 1 * * 2-6", datetime(2026, 9, 12, 1, 16, 30, tzinfo=UTC), True),          # EST retry in EDT
    ("16 23 * * 1-5", datetime(2026, 9, 12, 5, 0, tzinfo=UTC), True),              # hours late: still its slot's
    ("16 22 * * 1-5", datetime(2026, 12, 4, 22, 16, 30, tzinfo=UTC), True),        # EDT primary in EST
    ("16 23 * * 1-5", datetime(2026, 12, 4, 23, 16, 30, tzinfo=UTC), False),       # EST primary in EST
    ("16 0 * * 2-6", datetime(2026, 12, 5, 0, 16, 30, tzinfo=UTC), True),          # EDT retry in EST
    ("16 1 * * 2-6", datetime(2026, 12, 5, 1, 16, 30, tzinfo=UTC), False),         # EST retry in EST
    ("16 23 * * 1-5", datetime(2026, 12, 5, 6, 0, tzinfo=UTC), False),             # hours late, in season
    ("7 22 * * 1-5", datetime(2026, 9, 11, 22, 7, tzinfo=UTC), True),              # a cron the guard does not know
    # created more than a day late, the guard's nominal slot falls on a weekday the cron does not cover
    ("16 22 * * 1-5", datetime(2026, 9, 12, 23, 0, tzinfo=UTC), True),             # read as Saturday's 22:16
    ("16 0 * * 2-6", datetime(2026, 9, 14, 0, 30, tzinfo=UTC), True),              # read as Monday's 00:16
])
def test_an_evening_cron_its_guard_skips_is_read_off_its_title_and_creation(cron, created, skipped):
    assert sw.skipped_evening_cron(run(display_title=f"Evening cron {cron}", created_at=created)) is skipped
    # a dispatch, or a scheduled run of another workflow, is never one
    assert sw.skipped_evening_cron(run(display_title=f"Evening cron {cron}", created_at=created,
                                       event="workflow_dispatch")) is False
    assert sw.skipped_evening_cron(run(display_title=f"Morning cron {cron}", created_at=created)) is False


def test_the_skipped_crons_are_the_evening_guards_own_table():
    """EVENING_CRONS is evening.yml's guard, entry for entry, and its keys are the workflow's crons."""
    import re as regex
    import yaml
    root = Path(__file__).resolve().parents[1]
    workflow = yaml.safe_load((root / ".github" / "workflows" / "evening.yml").read_text())
    crons = [c["cron"] for c in (workflow.get("on") or workflow.get(True))["schedule"]]
    assert sorted(crons) == sorted(sw.EVENING_CRONS)
    guard = next(step["run"] for step in workflow["jobs"]["scan"]["steps"] if step.get("id") == "guard")
    table = dict((cron, (int(hour), offset, range(int(a), int(b)))) for cron, hour, offset, a, b in regex.findall(
        r"'([0-9 *-]+)': \((\d+), '([+-]\d{4})', range\((\d+), (\d+)\)\)", guard))
    assert table == sw.EVENING_CRONS


SKIP = {"event": "schedule", "display_title": "Evening cron 16 23 * * 1-5"}        # EST primary: skipped in EDT


@pytest.mark.parametrize("runs,now,judgement,key", [
    (IN_USE + [evening_run(datetime(2026, 9, 11, 23, 20, tzinfo=UTC), **SKIP)], datetime(2026, 9, 12, 2, 30, tzinfo=UTC),
     sw.NOT_STARTED, "evening:not_started:2026-09-11"),                            # the skip alone is no run
    ([evening_run(datetime(2026, 9, 11, 23, 20, tzinfo=UTC), **SKIP)], datetime(2026, 9, 12, 2, 30, tzinfo=UTC),
     sw.NOT_STARTED, None),                                                        # nor a sign of the dispatcher
    ([evening_run(EVENING_FIRST_SLOT + timedelta(minutes=1), conclusion="failure", **DISPATCH),
      evening_run(datetime(2026, 9, 11, 23, 20, tzinfo=UTC), id=7009, **SKIP)],
     datetime(2026, 9, 12, 2, 30, tzinfo=UTC), sw.FAILED, "evening:failed:2026-09-11"),   # it cannot hide a failure
    ([evening_run(datetime(2026, 9, 12, 3, 0, tzinfo=UTC), conclusion="failure"),
      evening_run(datetime(2026, 9, 12, 4, 0, tzinfo=UTC), id=7010, conclusion="failure",
                  display_title="Evening cron 16 0 * * 2-6"),
      evening_run(datetime(2026, 9, 12, 3, 30, tzinfo=UTC), id=7011, **SKIP),
      evening_run(datetime(2026, 9, 12, 4, 30, tzinfo=UTC), id=7012, event="schedule",
                  display_title="Evening cron 16 1 * * 2-6")],
     datetime(2026, 9, 12, 5, 0, tzinfo=UTC), sw.FAILED, "evening:failed:2026-09-11"),     # both off-season skips
])
def test_an_off_season_evening_cron_is_never_an_evening_run(record, runs, now, judgement, key):
    out = sw.judge_evening(record, now, runs, None)
    assert (out["judgement"], out["key"]) == (judgement, key)
    assert all(r["display_title"] not in ("Evening cron 16 23 * * 1-5", "Evening cron 16 1 * * 2-6")
               for r in out["runs"])


LATER = datetime(2026, 9, 11, 23, 20, tzinfo=UTC)                 # the dispatcher's 7:20 PM EDT evening start


@pytest.mark.parametrize("created", [LATER, LATER + timedelta(hours=1), LATER + timedelta(hours=2, minutes=29)])
def test_a_later_slot_of_the_dispatcher_is_named_as_its_own_start_and_is_still_not_on_time(record, created):
    out = sw.judge_evening(record, RETRY + timedelta(hours=1), [evening_run(created, **DISPATCH)], None)
    assert (out["judgement"], out["key"], out["action"]) == (
        sw.STARTED_LATE, "scheduler:evening:started_late", sw.LATER_SLOT_HINT)
    assert "a later slot of the dispatcher's" in out["sentence"] and "not started by" not in out["sentence"]
    subject = sw._alert(out["key"], out["sentence"], out["action"])["subject"]
    assert "dispatcher" not in subject                       # the subject never says the dispatcher did not start it
    # outside every one of the dispatcher's windows: not a dispatch in any of its slots
    off = sw.judge_evening(record, RETRY + timedelta(hours=1), [evening_run(LATER - timedelta(minutes=1), **DISPATCH)],
                           None)
    assert off["action"] == sw.SCHEDULER_HINT and "not started by a dispatch in any of the dispatcher's slots" \
        in off["sentence"]


def test_the_dispatchers_evening_slots_run_to_the_next_open_over_a_weekend():
    friday = sw.dispatcher_evening_slots("2026-09-11", LIMIT)
    assert [at.astimezone(UTC).strftime("%m-%d %H:%M") for at in friday] == [
        "09-11 22:20", "09-11 23:20", "09-12 00:20", "09-12 01:20",        # Friday's own
        "09-12 22:20", "09-12 23:20", "09-13 00:20", "09-13 01:20",        # Saturday's recovery
        "09-13 22:20", "09-13 23:20", "09-14 00:20", "09-14 01:20"]        # Sunday's; Monday's are Monday's own
    assert sw.dispatcher_evening_slots("2026-09-11", None) == friday[:4]
    assert sw.dispatcher_evening_slots("not a date", LIMIT) == [] and sw.dispatcher_evening_slots(None, LIMIT) == []


@pytest.mark.parametrize("created,judgement,later", [
    (datetime(2026, 9, 10, 23, 22, tzinfo=UTC), sw.STARTED_LATE, True),            # its 7:20 PM EDT start
    (datetime(2026, 9, 11, 3, 0, tzinfo=UTC), sw.STARTED_LATE, False),             # GitHub's backup cron
])
def test_the_run_that_wrote_the_record_from_a_later_dispatcher_slot_is_named_so(record, created, judgement, later):
    listed = [run(id=9001, created_at=created, **(DISPATCH if later else {}))]
    out = sw.judge_evening(with_run_id(record), FRIDAY_MORNING, listed, None)
    assert (out["about"], out["judgement"]) == ("record_run", judgement)
    assert ("a later slot of the dispatcher's" in out["sentence"]) is later
    assert out["action"] == (sw.LATER_SLOT_HINT if later else sw.SCHEDULER_HINT)


def test_a_failed_first_slot_dispatch_recovered_by_a_later_start_is_said_so_after_the_publication(record):
    """The dispatcher's 6:20 PM start ended failed and its 7:20 PM start published the record. Before the
    publication judge_evening() names the failed start and gives its hint; after it, the run that wrote the record
    is judged, and it says the same: the first start did start the evening, and ended without its work."""
    failed = run(id=9000, created_at=RECORD_FIRST_SLOT + timedelta(seconds=3), conclusion="failure", **DISPATCH)
    wrote = run(id=9001, created_at=RECORD_FIRST_SLOT + timedelta(hours=1, seconds=3), **DISPATCH)
    out = sw.judge_evening(with_run_id(record), FRIDAY_MORNING, [failed, wrote], None)
    assert (out["about"], out["judgement"], out["key"]) == ("record_run", sw.STARTED_LATE,
                                                            "scheduler:evening:started_late")
    assert out["action"] == sw.FIRST_UNFINISHED_HINT
    assert out["sentence"] == (
        "The run that wrote the 2026-09-10 record was a dispatch in a later slot of the dispatcher's "
        "(2026-09-10T19:20:00-04:00; the listing cannot tell the dispatcher's dispatch from one made by hand), not in "
        "its first slot's due window (2026-09-10T18:20:00-04:00 to "
        "2026-09-10T18:50:00-04:00); the dispatch in its first slot ended without its work: run 9000 (Evening "
        "dispatch (only if unpublished), workflow_dispatch, created 2026-09-10T22:20:03Z, failure): run 9001 (Evening "
        "dispatch (only if unpublished), workflow_dispatch, created 2026-09-10T23:20:03Z, success).")
    # the backup cron wrote it after the failed first start: the same hint, the plain words for the run
    cron = run(id=9001, created_at=datetime(2026, 9, 11, 3, 0, tzinfo=UTC))
    out = sw.judge_evening(with_run_id(record), FRIDAY_MORNING, [failed, cron], None)
    assert out["action"] == sw.FIRST_UNFINISHED_HINT and "was not a dispatch in any of the dispatcher's" in out["sentence"]
    assert "the dispatch in its first slot ended without its work: run 9000" in out["sentence"]
    # no failed first start, a first-slot dispatch on another branch, or one that did its work: the hints as before
    for other in ([], [dict(failed, head_branch="other")], [dict(failed, conclusion="success", id=9002)],
                  [dict(failed, created_at="2026-09-10T22:50:00Z")]):
        out = sw.judge_evening(with_run_id(record), FRIDAY_MORNING, [*other, wrote], None)
        assert out["action"] == sw.LATER_SLOT_HINT and "ended without its work" not in out["sentence"], other
    # past the alert's fourteen hours nothing is flagged and no hint is given
    late = sw.judge_evening(with_run_id(record), datetime(2026, 9, 11, 17, 0, tzinfo=UTC), [failed, cron], None)
    assert (late["alert"], late["action"], late["key"]) == (False, None, None)


def test_a_friday_record_written_by_the_saturday_recovery_start_is_the_dispatchers_later_start(record):
    friday = with_run_id(record)
    friday["run"]["session"] = "2026-09-11"
    friday["run"]["delivery"]["completion_at"] = COMPLETION.isoformat()
    saturday = run(id=9001, created_at=datetime(2026, 9, 12, 22, 20, 4, tzinfo=UTC), **DISPATCH)
    out = sw._judge_record_run(friday, datetime(2026, 9, 12, 23, 0, tzinfo=UTC), [saturday], None)
    assert out["judgement"] == sw.STARTED_LATE and "2026-09-12T18:20:00-04:00" in out["sentence"]
    assert "a later slot of the dispatcher's" in out["sentence"]


def with_run_id(record, run_id="9001"):
    changed = copy.deepcopy(record)
    changed["run"]["run_id"] = run_id
    return changed


RECORD_FIRST_SLOT = datetime(2026, 9, 10, 22, 20, tzinfo=UTC)   # the dispatcher's start for the record's own session


FRIDAY_MORNING = datetime(2026, 9, 11, 8, 0, tzinfo=UTC)       # before the next session's primary slot


@pytest.mark.parametrize("listed,now,judgement,alert", [
    ([run(id=9001, created_at=RECORD_FIRST_SLOT + timedelta(minutes=1), **DISPATCH)], FRIDAY_MORNING,
     sw.ON_TIME, False),
    ([run(id=9001, created_at=datetime(2026, 9, 11, 3, 0, tzinfo=UTC))], FRIDAY_MORNING, sw.STARTED_LATE, True),
    ([run(id=9001, created_at=datetime(2026, 9, 11, 3, 0, tzinfo=UTC))],
     datetime(2026, 9, 11, 17, 0, tzinfo=UTC), sw.STARTED_LATE, False),             # at its fourteen hours
    ([run(id=4444, created_at=RECORD_FIRST_SLOT + timedelta(minutes=1), **DISPATCH)], FRIDAY_MORNING,
     sw.UNKNOWN, False),                                                            # its run is not listed
])
def test_the_run_that_wrote_the_record_is_read_off_the_listing_by_its_run_id(record, listed, now, judgement, alert):
    out = sw.judge_evening(with_run_id(record), now, listed, None)
    assert (out["about"], out["session"], out["judgement"], out["alert"]) == ("record_run", "2026-09-10", judgement, alert)
    assert out["key"] == ("scheduler:evening:started_late" if alert else None)
    # the run that wrote the record has done its work: its on-time start clears the standing key, and no other does
    assert out["on_time_finished"] is (judgement == sw.ON_TIME)
    assert ("scheduler:evening:started_late" in sw.clears_of({"scheduler": {"evening": out}, "alerts": []})) is (
        judgement == sw.ON_TIME)
    # the record names no run at all: unknown
    assert sw.judge_evening(record, now, listed, None)["judgement"] == sw.UNKNOWN


MORNING_SLOT = datetime(2026, 9, 11, 13, 20, tzinfo=UTC)        # 8:20 AM CDT


@pytest.mark.parametrize("runs,now,judgement,key", [
    ([], ALERT - SECOND, sw.NOT_DUE, None),
    ([], ALERT, sw.NOT_STARTED, None),                              # folded into the morning's own alert
    ([run(event="workflow_dispatch", display_title=sw.MORNING_DISPATCH_TITLE, created_at=MORNING_SLOT)], ALERT,
     sw.ON_TIME, None),
    # GitHub's own cron, created 15 minutes late and before the entry cutoff: its guard runs it, and it is no
    # dispatch in the slot
    ([run(event="schedule", display_title="Morning cron 20 13 * * 1-5",
          created_at=datetime(2026, 9, 11, 13, 35, tzinfo=UTC))], datetime(2026, 9, 11, 13, 40, tzinfo=UTC),
     sw.STARTED_LATE, "scheduler:morning:started_late"),
    # the same cron created hours late, after the entry cutoff: its guard skips it, and it is no morning run
    ([run(event="schedule", display_title="Morning cron 20 13 * * 1-5",
          created_at=datetime(2026, 9, 11, 18, 0, tzinfo=UTC))], datetime(2026, 9, 11, 18, 5, tzinfo=UTC),
     sw.NOT_STARTED, None),
    # a dispatch under the morning's run name hours after its slot is a run, and a late one
    ([run(event="workflow_dispatch", display_title=sw.MORNING_DISPATCH_TITLE,
          created_at=datetime(2026, 9, 11, 18, 0, tzinfo=UTC))], datetime(2026, 9, 11, 18, 5, tzinfo=UTC),
     sw.STARTED_LATE, "scheduler:morning:started_late"),
    ([run(event="workflow_dispatch", display_title=sw.MORNING_REHEARSAL_TITLE, created_at=MORNING_SLOT)], ALERT,
     sw.NOT_STARTED, None),
    ([run(event="workflow_dispatch", display_title=sw.MORNING_DISPATCH_TITLE, created_at=MORNING_SLOT,
          head_branch="other")], ALERT, sw.NOT_STARTED, None),
    ([run(event="workflow_dispatch", display_title=sw.MORNING_DISPATCH_TITLE, created_at=MORNING_SLOT,
          conclusion="failure")], ALERT, sw.FAILED, None),
    ([run(event="workflow_dispatch", display_title=sw.MORNING_DISPATCH_TITLE,
          created_at=MORNING_SLOT + timedelta(minutes=ds.DUE_MINUTES))], CUTOFF, sw.STARTED_LATE,
     "scheduler:morning:started_late"),
])
def test_the_morning_checks_scheduler_answer(record, runs, now, judgement, key):
    raw = encode(record)
    out = sw.judge_morning(record, None, raw, now, runs, None)
    assert (out["session"], out["judgement"], out["key"], out["alert"]) == ("2026-09-11", judgement, key, key is not None)
    assert out["slot_at"] == "2026-09-11T08:20:00-05:00"


def test_a_later_days_morning_run_is_not_this_sessions(record):
    """A morning dispatch of the next session, listed against this record's applicable session, is not its."""
    raw = encode(record)
    next_day = run(event="workflow_dispatch", display_title=sw.MORNING_DISPATCH_TITLE,
                   created_at=MORNING_SLOT + timedelta(days=1))
    out = sw.judge_morning(record, None, raw, MORNING_SLOT + timedelta(days=1, minutes=10), [next_day], None)
    assert out["judgement"] == sw.NOT_STARTED and out["runs"] == []


def test_a_morning_run_created_at_the_collection_windows_start_is_this_mornings(record):
    raw = encode(record)
    at_start = run(event="workflow_dispatch", display_title=sw.MORNING_DISPATCH_TITLE, created_at=COLLECT)
    out = sw.judge_morning(record, None, raw, ALERT, [at_start], None)
    assert out["judgement"] == sw.STARTED_LATE and [r["id"] for r in out["runs"]] == [at_start["id"]]
    early = run(event="workflow_dispatch", display_title=sw.MORNING_DISPATCH_TITLE, created_at=COLLECT - SECOND)
    assert sw.judge_morning(record, None, raw, ALERT, [early], None)["judgement"] == sw.NOT_STARTED


@pytest.mark.parametrize("hours,alert", [(sw.MORNING_ALERT_HOURS - 0.01, True), (sw.MORNING_ALERT_HOURS, False)])
def test_a_morning_check_started_late_is_flagged_for_a_bounded_time(record, hours, alert):
    raw = encode(record)
    late_run = run(event="workflow_dispatch", display_title=sw.MORNING_DISPATCH_TITLE,
                   created_at=datetime(2026, 9, 11, 18, 0, tzinfo=UTC))
    out = sw.judge_morning(record, None, raw, ALERT + timedelta(hours=hours), [late_run], None)
    assert (out["judgement"], out["alert"]) == (sw.STARTED_LATE, alert)
    assert out["key"] == ("scheduler:morning:started_late" if alert else None)


def test_the_morning_receipt_is_tied_to_the_run_that_wrote_it(record):
    raw = encode(record)
    seen = receipt(raw, COLLECT + timedelta(minutes=21), observation_run_id="8123")
    runs = [run(id=8123, event="workflow_dispatch", display_title=sw.MORNING_DISPATCH_TITLE, created_at=MORNING_SLOT)]
    out = sw.judge_morning(record, seen, raw, ALERT, runs, None)
    assert out["receipt_run"] == 8123 and "The receipt on main was written by run 8123." in out["sentence"]
    other = receipt(b"other", COLLECT + timedelta(minutes=21), observation_run_id="8123")
    assert sw.judge_morning(record, other, raw, ALERT, runs, None)["receipt_run"] is None


#: The 9:05 AM CT watch slot on Friday 11 September (14:05 UTC) and its due window's end.
WATCH_SLOT = datetime(2026, 9, 11, 14, 5, tzinfo=UTC)


def test_the_watchs_previous_slot_is_the_latest_whose_window_has_closed():
    end = WATCH_SLOT + timedelta(minutes=ds.DUE_MINUTES)
    assert sw.previous_watch_slot(end) == WATCH_SLOT
    assert sw.previous_watch_slot(end - SECOND) == datetime(2026, 9, 11, 13, 25, tzinfo=UTC)       # 8:25 AM CDT
    # Saturday and Sunday have no watch slot: the previous one is Friday's 9:50 PM EDT
    assert sw.previous_watch_slot(datetime(2026, 9, 13, 18, 0, tzinfo=UTC)) == datetime(2026, 9, 12, 1, 50, tzinfo=UTC)
    # Monday 30 November, 6:31 AM CST: past Monday's first slot, which is the previous one
    assert sw.previous_watch_slot(datetime(2026, 11, 30, 12, 31, tzinfo=UTC)) == datetime(2026, 11, 30, 12, 0, tzinfo=UTC)
    # Monday 6:00 AM CST itself: its window is open, so the previous slot is Friday's 9:50 PM EST, three days back
    assert sw.previous_watch_slot(datetime(2026, 11, 30, 12, 0, tzinfo=UTC)) == datetime(2026, 11, 28, 2, 50, tzinfo=UTC)
    # and the Monday after Good Friday 2027 (26 March, closed): Thursday's 9:50 PM EDT, four days back
    assert sw.previous_watch_slot(datetime(2027, 3, 29, 11, 0, tzinfo=UTC)) == datetime(2027, 3, 26, 1, 50, tzinfo=UTC)


@pytest.mark.parametrize("runs,judgement,key", [
    ([run(event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE, created_at=WATCH_SLOT)], sw.ON_TIME, None),
    ([run(event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE,
          created_at=WATCH_SLOT + timedelta(minutes=ds.DUE_MINUTES) - SECOND)], sw.ON_TIME, None),
    ([run(event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE, created_at=WATCH_SLOT,
          status="in_progress", conclusion=None)], sw.ON_TIME, None),                # still running: it started
    # a dispatched watch that ended without its work did not finish: it is not a start
    ([run(event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE, created_at=WATCH_SLOT,
          conclusion="failure")], sw.NOT_STARTED, "scheduler:watch:not_started"),
    ([run(event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE, created_at=WATCH_SLOT,
          conclusion="cancelled")], sw.NOT_STARTED, "scheduler:watch:not_started"),
    ([run(event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE, created_at=WATCH_SLOT,
          conclusion="startup_failure")], sw.NOT_STARTED, "scheduler:watch:not_started"),
    ([run(event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE, created_at=WATCH_SLOT,
          conclusion="failure"),
      run(id=7002, event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE,
          created_at=WATCH_SLOT + timedelta(minutes=5))], sw.ON_TIME, None),        # a second dispatch that finished
    ([], sw.NOT_STARTED, "scheduler:watch:not_started"),
    ([run(event="schedule", display_title="Service watch cron 7 9 * * *", created_at=WATCH_SLOT)], sw.NOT_STARTED,
     "scheduler:watch:not_started"),                                                # a cron is not the dispatcher
    # stamped by GitHub at or after the due window's end, inside the allowance: the slot's last tick made it
    ([run(event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE,
          created_at=WATCH_SLOT + timedelta(minutes=ds.DUE_MINUTES))], sw.ON_TIME, None),
    ([run(event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE,
          created_at=WATCH_SLOT + timedelta(minutes=ds.DUE_MINUTES, seconds=sw.STAMP_ALLOWANCE_SECONDS) - SECOND)],
     sw.ON_TIME, None),
    ([run(event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE,
          created_at=WATCH_SLOT + timedelta(minutes=ds.DUE_MINUTES, seconds=sw.STAMP_ALLOWANCE_SECONDS))],
     sw.NOT_STARTED, "scheduler:watch:not_started"),
    ([run(event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE, created_at=WATCH_SLOT,
          head_branch="other")], sw.NOT_STARTED, "scheduler:watch:not_started"),
])
def test_the_watch_reports_a_gap_in_its_own_previous_slot_after_the_fact(runs, judgement, key):
    now = WATCH_SLOT + timedelta(minutes=ds.DUE_MINUTES, hours=1)
    out = sw.judge_watch(now, runs, None)
    assert (sw._instant(out["slot_at"]), out["judgement"], out["key"], out["alert"]) == (
        WATCH_SLOT, judgement, key, key is not None)
    assert out["slot_at"] == "2026-09-11T09:05:00-05:00"                 # said in the slot's own zone
    assert sw.judge_watch(now, None, "no token")["judgement"] == sw.UNKNOWN
    if judgement == sw.ON_TIME:
        assert sw.WHO in out["sentence"]                                  # the listing does not name the dispatcher
        first = min((r for r in runs if not sw._without_work(r)), key=lambda r: r["created_at"])
        # one still queued or running is said to have started, and to clear nothing until it has finished
        assert out["on_time_finished"] is (first["status"] == "completed")
        assert (sw.NOT_FINISHED_WORDS in out["sentence"]) is (first["status"] != "completed")
        late = sw._created(first) >= WATCH_SLOT + timedelta(minutes=ds.DUE_MINUTES)
        assert ("GitHub stamped it at or after the slot's due window ended" in out["sentence"]) is late
    elif runs and runs[0]["head_branch"] == "main" and runs[0]["conclusion"] in sw.FAILED_CONCLUSIONS:
        assert "did not finish" in out["sentence"]


def test_the_watchs_pre_open_slot_is_judged_by_its_own_window_which_ends_at_the_open():
    """The 8:25 AM CT watch slot is due only until the 8:30 AM CT open (the dispatcher's BEFORE_OPEN): a dispatch
    at 8:31 was not one in its slot, and the slot is judged from 8:30, not from the end of a 30-minute window. A
    dispatch its last tick made that GitHub stamped at 8:30:00 or 8:30:02 is still the slot's, and is said so."""
    slot, opens = ALERT, datetime(2026, 9, 11, 13, 30, tzinfo=UTC)
    assert ds.slot_end("service-watch.yml", slot) == opens
    assert sw.previous_watch_slot(opens - SECOND) != slot and sw.previous_watch_slot(opens) == slot
    assert sw.STAMP_ALLOWANCE_SECONDS == ds.TICK_SECONDS and "STAMP_ALLOWANCE_SECONDS = ds.TICK_SECONDS" in (
        Path(sw.__file__).read_text())
    inside = run(event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE, created_at=opens - SECOND)
    assert sw.judge_watch(opens, [inside], None)["judgement"] == sw.ON_TIME
    assert "GitHub stamped it" not in sw.judge_watch(opens, [inside], None)["sentence"]
    for seconds in (0, 2, sw.STAMP_ALLOWANCE_SECONDS - 1):
        stamped = run(event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE,
                      created_at=opens + timedelta(seconds=seconds))
        out = sw.judge_watch(opens + timedelta(minutes=35, seconds=40), [stamped], None)     # the 9:05:40 watch
        assert (out["judgement"], out["key"], out["on_time_run"]) == (sw.ON_TIME, None, 7001), seconds
        assert out["sentence"].endswith(
            " GitHub stamped it at or after the slot's due window ended (2026-09-11T08:30:00-05:00), less than "
            f"{ds.TICK_SECONDS} seconds after: a dispatch made at the slot's last tick.")
    after = run(event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE,
                created_at=opens + timedelta(seconds=sw.STAMP_ALLOWANCE_SECONDS))            # 8:31:00
    out = sw.judge_watch(opens + timedelta(minutes=35, seconds=40), [after], None)
    assert (out["judgement"], out["key"]) == (sw.NOT_STARTED, "scheduler:watch:not_started")
    assert f"due until {opens.astimezone(ds.CT).isoformat()}" in out["sentence"]
    # the watch that was stamped late judges its own slot when it runs, and is its start: said not finished
    itself = run(event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE,
                 created_at=opens + 2 * SECOND, status="in_progress", conclusion=None)
    own = sw.judge_watch(opens + timedelta(seconds=42), [itself], None)
    assert (own["judgement"], own["on_time_finished"]) == (sw.ON_TIME, False)
    assert "scheduler:watch:not_started" not in sw.clears_of({"scheduler": {"watch": own}, "alerts": []})
    # no watch slot begins inside the allowance after another's due window ends: one dispatch answers one slot
    for day in (date(2026, 9, 11), date(2026, 11, 27), date(2026, 11, 2), date(2027, 3, 15)):
        slots = [s for s in ds.slots_on(day) if s.workflow == "service-watch.yml"]
        for one in slots:
            for other in slots:
                assert not one.end <= other.at < one.end + timedelta(seconds=sw.STAMP_ALLOWANCE_SECONDS)


def test_with_no_watch_slot_to_look_back_on_the_watch_has_nothing_to_judge(monkeypatch):
    monkeypatch.setattr(ds, "SLOTS", tuple(s for s in ds.SLOTS if s[0] != "service-watch.yml"))
    assert sw.previous_watch_slot(WATCH_SLOT) is None
    assert sw.judge_watch(WATCH_SLOT, [], None)["judgement"] == sw.NOT_DUE


def test_without_a_token_every_scheduler_answer_is_unknown_and_the_files_still_answer(record, tmp_path):
    docs = docs_with(tmp_path, record)
    out = sw.watch(docs, LIMIT - timedelta(hours=2))
    sched = out["scheduler"]
    assert sched["listing"] == sw.UNKNOWN and sched["reason"] == sw.NO_TOKEN
    assert [sched[name]["judgement"] for name in ("evening", "watch")] == [sw.UNKNOWN, sw.UNKNOWN]
    assert sched["morning"]["judgement"] == sw.UNKNOWN and "GITHUB_TOKEN" in sched["morning"]["sentence"]
    assert [a["key"] for a in out["alerts"]] == ["evening:not_published:2026-09-11"]


@pytest.mark.parametrize("raises,words", [
    (ds.HTTPFailure(403, "listing"), "the run listing answered HTTP 403"),
    (ds.Incomplete("a full page"), "the run listing could not be read whole"),
    (urllib.error.URLError("refused"), "the run listing could not be read (URLError)"),
    (TimeoutError(), "the run listing could not be read (TimeoutError)"),
    (ConnectionResetError(), "the run listing could not be read (ConnectionResetError)"),
    (http.client.IncompleteRead(b"x"), "the run listing could not be read (IncompleteRead)"),
    (http.client.BadStatusLine("garbled"), "the run listing could not be read (BadStatusLine)"),
    (http.client.LineTooLong("header"), "the run listing could not be read (LineTooLong)"),
    (ValueError("anything else"), "the run listing could not be read (ValueError)"),
])
def test_a_listing_that_cannot_be_read_is_unknown_and_is_an_alert_of_its_own(record, tmp_path, raises, words):
    """No fault of the run listing aborts the run: each answer that needed it is unknown with its reason, the file
    answers stand, and a listing a token could not read is itself an alert, standing."""
    docs = docs_with(tmp_path, record)
    out = sw.watch(docs, LIMIT - timedelta(hours=2), github=Listing(raises=raises))
    for name in ("evening", "morning", "watch"):
        assert out["scheduler"][name]["judgement"] == sw.UNKNOWN and words in out["scheduler"][name]["sentence"]
    assert out["evening"]["judgement"] == sw.NOT_PUBLISHED                        # the file answers stand
    sched = out["scheduler"]
    assert sched["listing"] == sw.LISTING_FAILED != sw.LISTING_READ and words in sched["reason"]
    assert [a["key"] for a in out["alerts"]] == ["evening:not_published:2026-09-11", "scheduler:listing:unreadable"]
    (listing,) = [a for a in out["alerts"] if a["key"] == "scheduler:listing:unreadable"]
    assert listing["standing"] is True and listing["action"] == sw.LISTING_HINT
    assert listing["subject"] == "SpicyStock watch: the Actions run listing could not be read"
    assert "3 of the 3 workflows" in listing["sentence"] and "scheduler:listing:unreadable" not in out["clears"]
    assert out["exit_code"] == sw.EXIT_ALERT


def test_each_workflows_listing_stands_or_falls_alone(record, tmp_path):
    class OneFails(Listing):
        def runs(self, workflow, since):
            if workflow == sw.MORNING_WORKFLOW:
                raise http.client.IncompleteRead(b"cut")
            return super().runs(workflow, since)
    docs = docs_with(tmp_path, record)
    out = sw.watch(docs, ALERT, github=OneFails())
    sched = out["scheduler"]
    assert sched["morning"]["judgement"] == sw.UNKNOWN and "IncompleteRead" in sched["morning"]["sentence"]
    assert "IncompleteRead" not in sched["evening"]["sentence"] + sched["watch"]["sentence"]
    assert sched["watch"]["judgement"] == sw.NOT_STARTED                           # its own listing was read
    assert sched["listing"] == sw.LISTING_FAILED and sched["reason"] == (
        "morning.yml: the run listing could not be read (IncompleteRead)")
    assert "1 of the 3 workflows" in sched["listing_answer"]["sentence"]
    assert "scheduler:listing:unreadable" in [a["key"] for a in out["alerts"]]


def test_the_listing_says_it_was_read_only_when_it_was(record, tmp_path):
    docs = docs_with(tmp_path, record)
    read = sw.watch(docs, ALERT, github=Listing())["scheduler"]
    assert (read["listing"], read["reason"], read["listing_answer"]["alert"]) == (sw.LISTING_READ, None, False)
    assert [c["workflow"] for c in read["listing_answer"]["calls"] if c["asked"]] == [
        "evening.yml", "morning.yml", "service-watch.yml"]
    none = sw.watch(docs, ALERT)["scheduler"]
    assert (none["listing"], none["reason"], none["listing_answer"]["alert"]) == (sw.UNKNOWN, sw.NO_TOKEN, False)


def test_a_listing_never_asked_is_never_said_to_have_been_read(record, monkeypatch):
    """With a token but nothing to ask from -- the record gives no instant, no morning is due, no watch slot is
    behind -- the listing is ``not_asked``: neither read, nor an alert."""
    bare = copy.deepcopy(record)
    del bare["run"]["calendar"], bare["run"]["delivery"]
    monkeypatch.setattr(sw, "previous_watch_slot", lambda now: None)
    sched = sw.scheduler(bare, None, encode(bare), ALERT - SECOND, github=Listing())
    answer = sched["listing_answer"]
    assert (sched["listing"], answer["judgement"], answer["alert"]) == (sw.LISTING_NOT_ASKED, sw.LISTING_NOT_ASKED, False)
    assert "the record gives no instant to list the runs from" in sched["reason"]
    assert not [c for c in answer["calls"] if c["asked"]]
    # and one that was asked and read says read
    read = sw._listing_answer(Listing(), [{"workflow": "evening.yml", "asked": True, "read": True, "reason": None}])
    assert (read["listing"], read["alert"]) == (sw.LISTING_READ, False)


@pytest.mark.parametrize("raises", [http.client.IncompleteRead(b"cut"), http.client.BadStatusLine("x"),
                                    ConnectionResetError(), ds.Incomplete("a full page")])
def test_a_transport_fault_in_the_listing_never_stops_the_evening_alert_from_being_mailed(record, tmp_path, monkeypatch,
                                                                                         capsys, raises):
    """The real client, its answer cut or garbled: main() still judges the files and mails the evening's alert,
    and the listing's own."""
    sent = deliveries(monkeypatch)

    def send(self, method, path, body=None):
        raise raises
    monkeypatch.setattr(ds.GitHub, "send", send)
    docs = docs_with(tmp_path, record)
    code = sw.main(["--docs", str(docs), "--now", (LIMIT - timedelta(hours=2)).isoformat(), "--mail"],
                   env={"GITHUB_TOKEN": "synthetic-token"})
    assert code == sw.EXIT_ALERT and len(sent) == 1
    subject, text = sent[0]
    assert "is not published" in subject and "Alert key: evening:not_published:2026-09-11." in text
    assert "Alert key: scheduler:listing:unreadable." in text
    assert "synthetic-token" not in capsys.readouterr().out + text


def test_the_listing_is_asked_from_the_instants_the_answers_need(record, tmp_path):
    docs = docs_with(tmp_path, record)
    listing = Listing()
    sw.watch(docs, ALERT - SECOND, github=listing)
    # before the morning is due its runs are not asked for
    assert [w for w, _ in listing.asked] == ["evening.yml", "service-watch.yml"]
    listing = Listing()
    sw.watch(docs, STARTED_BY, github=listing)
    # the evening's reaches back past the session's completion: it also says whether the dispatcher is in use
    assert listing.asked == [("evening.yml", STARTED_BY - timedelta(days=sw.DISPATCHER_SEEN_DAYS)),
                             ("morning.yml", COLLECT),
                             ("service-watch.yml", datetime(2026, 9, 11, 14, 5, tzinfo=UTC))]


def test_the_start_block_gives_way_to_the_listing_that_read_the_same_run(record, tmp_path, bound_handoff):
    late = with_run_id(record)
    late["run"]["delivery"]["after_primary_minutes"] = 74.0     # SYNTHETIC: queued an hour after an on-time dispatch
    raw = encode(late)
    docs = docs_with(tmp_path, late, receipt(raw, COLLECT + timedelta(minutes=22)), handoff_files=False)
    now = FRIDAY_MORNING
    on_time = Listing({"evening.yml": [run(id=9001, created_at=RECORD_FIRST_SLOT + timedelta(minutes=1), **DISPATCH)]})
    out = sw.watch(docs, now, github=on_time)
    assert out["start"]["judgement"] == sw.STARTED_LATE and out["start"]["alert"] is True
    assert out["scheduler"]["evening"]["judgement"] == sw.ON_TIME
    assert "scheduler:evening:started_late" not in [a["key"] for a in out["alerts"]]
    # with no listing the record's own clock answers
    alone = sw.watch(docs, now)
    assert "scheduler:evening:started_late" in [a["key"] for a in alone["alerts"]]


def test_one_key_is_one_alert_however_many_answers_raise_it(record, tmp_path, bound_handoff):
    """The record's own run started late (its delivery block) and tonight's session's runs started late (the
    listing): two answers, one standing key, one alert."""
    late = with_run_id(record)
    late["run"]["delivery"]["after_primary_minutes"] = 1200.0      # SYNTHETIC: started at 18:16 UTC on the 11th
    raw = encode(late)
    docs = docs_with(tmp_path, late, receipt(raw, COLLECT + timedelta(minutes=22)), handoff_files=False)
    now = datetime(2026, 9, 12, 3, 30, tzinfo=UTC)
    listing = Listing({"evening.yml": [run(id=7100, created_at=datetime(2026, 9, 12, 3, 0, tzinfo=UTC))]})
    out = sw.watch(docs, now, github=listing)
    assert out["start"]["alert"] is True and out["scheduler"]["evening"]["judgement"] == sw.STARTED_LATE
    assert out["scheduler"]["evening"]["about"] == "session"
    keys = [a["key"] for a in out["alerts"]]
    assert keys.count("scheduler:evening:started_late") == 1 and len(keys) == len(set(keys))


def test_the_morning_alert_carries_the_scheduler_reason_beside_it(record, tmp_path):
    docs = docs_with(tmp_path, record)
    out = sw.watch(docs, ALERT, github=Listing())
    morning_alert = next(a for a in out["alerts"] if a["key"] == "morning:not_landed:2026-09-11")
    assert "No morning run for 2026-09-11 is listed on main" in morning_alert["detail"]
    (message,) = [m for m in sw.messages(out) if m["key"] == morning_alert["key"]]
    assert "No morning run for 2026-09-11 is listed on main" in message["body"]
    # a morning started on time carries no scheduler detail: the check was started, and did not land
    on_time = Listing({"morning.yml": [run(event="workflow_dispatch", display_title=sw.MORNING_DISPATCH_TITLE,
                                           created_at=MORNING_SLOT)]})
    quiet = sw.watch(docs, ALERT, github=on_time)
    morning_alert = next(a for a in quiet["alerts"] if a["key"] == "morning:not_landed:2026-09-11")
    assert quiet["scheduler"]["morning"]["judgement"] == sw.ON_TIME and morning_alert["detail"] is None


@pytest.mark.parametrize("listing,now,key", [
    (Listing({"evening.yml": IN_USE}), STARTED_BY, "evening:not_started:2026-09-11"),
    (Listing({"evening.yml": [run(created_at=EVENING_FIRST_SLOT + timedelta(minutes=1), conclusion="failure",
                                  event="workflow_dispatch", display_title=sw.EVENING_DISPATCH_TITLE)]}),
     RETRY + timedelta(hours=1), "evening:failed:2026-09-11"),
    (Listing({"morning.yml": [run(event="workflow_dispatch", display_title=sw.MORNING_DISPATCH_TITLE,
                                  created_at=datetime(2026, 9, 11, 18, 0, tzinfo=UTC))]}),
     datetime(2026, 9, 11, 18, 5, tzinfo=UTC), "scheduler:morning:started_late"),
    (Listing(), WATCH_SLOT + timedelta(minutes=ds.DUE_MINUTES), "scheduler:watch:not_started"),
], ids=["evening-not-started", "evening-failed", "morning-started-late", "watch-not-started"])
def test_each_scheduler_answer_reaches_the_alerts_the_message_and_the_mail_once(record, tmp_path, monkeypatch, listing,
                                                                               now, key):
    sent = deliveries(monkeypatch)
    docs, ledger = docs_with(tmp_path, record), tmp_path / "ledger.json"
    out = sw.watch(docs, now, github=listing)
    assert key in [a["key"] for a in out["alerts"]]
    assert key in [m["key"] for m in sw.messages(out)]
    main_mail_with(docs, now, ledger, listing)
    main_mail_with(docs, now + timedelta(minutes=5), ledger, listing)
    assert sum(f"Alert key: {key}." in text for _, text in sent) == 1


def test_an_on_time_dispatch_that_did_not_publish_is_flagged_at_quarter_to_ten_through_the_watch(record, tmp_path):
    """The 9:50 PM ET watch slot's purpose: a dispatch in the first slot, listed, and no publication by 9:45."""
    docs = docs_with(tmp_path, record)
    on_time = Listing({"evening.yml": [run(event="workflow_dispatch", display_title=sw.EVENING_DISPATCH_TITLE,
                                           created_at=EVENING_FIRST_SLOT + timedelta(minutes=1))]})
    early = sw.watch(docs, PUBLISHED_BY - SECOND, github=on_time)
    assert early["evening"]["judgement"] == sw.OK
    out = sw.watch(docs, PUBLISHED_BY, github=on_time)
    assert out["evening"]["judgement"] == sw.NOT_PUBLISHED and "evening:not_published:2026-09-11" in [
        a["key"] for a in out["alerts"]]
    assert "a dispatch in the dispatcher's first evening slot started its evening" in out["evening"]["sentence"]
    assert "The on-time dispatcher started" not in out["evening"]["sentence"]
    # GitHub's backup cron alone is no on-time start: no evening alert at 9:45, only the scheduler's
    backup = Listing({"evening.yml": [run(created_at=datetime(2026, 9, 12, 1, 30, tzinfo=UTC))]})
    late = sw.watch(docs, PUBLISHED_BY, github=backup)
    assert late["evening"]["judgement"] == sw.OK and not [a for a in late["alerts"] if a["key"].startswith("evening:")]
    # the on-time start of another session is not this one's: the record covering the 11th is judged ok
    behind = sw.watch(docs, PUBLISHED_BY + timedelta(days=3), github=on_time)
    assert behind["evening"]["published_by"] is None


# ------------------------------------------------------------------ watch ---
def test_the_watch_reads_the_files_and_combines_the_answers(record, tmp_path):
    raw = encode(record)
    docs = docs_with(tmp_path, record, receipt(raw, COLLECT + timedelta(minutes=22)))
    quiet = sw.watch(docs, CUTOFF + timedelta(hours=1))
    assert quiet["version"] == sw.VERSION == 2 and quiet["record_sha256"] == hashlib.sha256(raw).hexdigest()
    assert (quiet["evening"]["judgement"], quiet["morning"]["judgement"], quiet["handoff"]["judgement"]) == (
        sw.OK, sw.LANDED, sw.BOUND)
    assert quiet["alert"] is False and quiet["alerts"] == [] and quiet["exit_code"] == sw.EXIT_OK
    assert quiet["clock"] == (CUTOFF + timedelta(hours=1)).isoformat()
    near = sw.watch(docs, LIMIT - timedelta(hours=2))
    assert near["evening"]["alert"] is True and near["morning"]["alert"] is False
    assert near["alert"] is True and near["exit_code"] == sw.EXIT_ALERT
    (docs / sw.MORNING_FILE).unlink()
    morning_only = sw.watch(docs, CUTOFF + timedelta(hours=1))
    assert morning_only["evening"]["alert"] is False and morning_only["morning"]["alert"] is True
    assert morning_only["exit_code"] == sw.EXIT_ALERT
    (docs / orders.FILE).unlink()
    unbound = sw.watch(docs, ALERT - SECOND)
    assert [a["key"] for a in unbound["alerts"]] == ["handoff:unbound:2026-09-10"]


def test_an_unknown_evening_is_its_own_exit_code_and_is_said_once_per_bytes(record, tmp_path, bound_handoff):
    bare = copy.deepcopy(record)
    del bare["run"]["calendar"]
    out = sw.watch(docs_with(tmp_path, bare, handoff_files=False), ALERT - SECOND)
    assert out["evening"]["judgement"] == sw.UNKNOWN and out["evening"]["alert"] is False
    digest = hashlib.sha256(encode(bare)).hexdigest()
    assert [a["key"] for a in out["alerts"]] == [f"record:unknown:{digest}"] and out["exit_code"] == sw.EXIT_UNKNOWN
    (alert,) = out["alerts"]
    assert alert["subject"] == sw.UNKNOWN_SUBJECT and alert["action"] == sw.UNKNOWN_HINT
    assert sw.KEY_PATTERN.fullmatch(alert["key"])


def test_a_record_that_cannot_answer_exits_2_whatever_else_it_flags_or_drops(record, tmp_path, monkeypatch):
    """An unknown evening beside another alert is 2, mailed or dropped as a repeat: never green on a repeat."""
    sent = deliveries(monkeypatch)
    bare = copy.deepcopy(record)
    del bare["run"]["calendar"]
    docs, ledger = docs_with(tmp_path, bare, handoff_files=False), tmp_path / "ledger.json"
    first = ALERT - timedelta(hours=1)
    out = sw.watch(docs, first)
    assert len(out["alerts"]) == 2 and out["exit_code"] == sw.EXIT_UNKNOWN       # its own key and the handoff's
    assert main_mail(docs, first, ledger) == sw.EXIT_UNKNOWN and len(sent) == 1
    assert main_mail(docs, ALERT - SECOND, ledger) == sw.EXIT_UNKNOWN and len(sent) == 1   # every alert a repeat


def test_the_watch_refuses_a_clock_without_an_offset_before_it_reads_anything(record, tmp_path):
    with pytest.raises(ValueError, match="the watch needs its clock as an instant with an offset"):
        sw.watch(docs_with(tmp_path, record), datetime(2026, 9, 11, 15, 0))
    # its own refusal, ahead of the files: a directory with no record is never reached
    with pytest.raises(ValueError, match="the watch needs its clock"):
        sw.watch(tmp_path / "absent", datetime(2026, 9, 11, 15, 0))


@pytest.mark.parametrize("content,words", [
    (b"{incomplete", "is not JSON"),
    (b"[]", "is not a JSON object"),
    (b"\xff\xfe", "is not JSON"),
])
def test_a_record_that_is_not_a_json_object_is_named_not_raised(tmp_path, content, words):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / sw.DATA_FILE).write_bytes(content)
    with pytest.raises(sw.Unreadable, match=words):
        sw.watch(docs, CUTOFF)
    assert sw.main(["--docs", str(docs), "--now", CUTOFF.isoformat()], env={}) == sw.EXIT_UNKNOWN


def test_an_absent_linked_or_oversize_record_is_refused(record, tmp_path, monkeypatch):
    docs = tmp_path / "docs"
    docs.mkdir()
    with pytest.raises(sw.Unreadable, match="not a regular file"):
        sw.watch(docs, CUTOFF)
    real = tmp_path / "real.json"
    real.write_bytes(encode(record))
    (docs / sw.DATA_FILE).symlink_to(real)
    with pytest.raises(sw.Unreadable, match="not a regular file"):
        sw.watch(docs, CUTOFF)
    (docs / sw.DATA_FILE).unlink()
    docs = docs_with(tmp_path, record)
    monkeypatch.setattr(sw, "MAX_RECORD_BYTES", len(encode(record)) - 1)
    with pytest.raises(sw.Unreadable, match="over the"):
        sw.watch(docs, CUTOFF)
    monkeypatch.setattr(sw, "MAX_RECORD_BYTES", len(encode(record)))
    assert sw.watch(docs, ALERT - SECOND)["exit_code"] == sw.EXIT_OK


def test_an_oversize_morning_file_is_a_check_that_did_not_land(record, tmp_path, monkeypatch):
    raw = encode(record)
    docs = docs_with(tmp_path, record, receipt(raw, COLLECT + timedelta(minutes=22)))
    monkeypatch.setattr(sw, "MAX_MORNING_BYTES", 10)
    out = sw.watch(docs, CUTOFF)
    assert out["morning"]["judgement"] == sw.NOT_LANDED and "over the 10 this watch reads" in out["morning"]["sentence"]


# ------------------------------------------------------- the command, mail ---
def test_the_command_prints_every_answer_and_exits_by_the_judgement(record, tmp_path, capsys):
    raw = encode(record)
    docs = docs_with(tmp_path, record, receipt(raw, COLLECT + timedelta(minutes=22)))
    assert sw.main(["--docs", str(docs), "--now", (CUTOFF + timedelta(hours=1)).isoformat()], env={}) == sw.EXIT_OK
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("Service watch at 2026-09-11T15:00:00+00:00")
    assert out[1].startswith("Evening: ok (newest).") and out[2].startswith("Morning: landed.") and out[-1] == "Nothing to flag."
    assert any(line.startswith("Handoff: bound.") for line in out)
    assert any(line.startswith("Scheduler watch: unknown.") for line in out)
    assert sw.main(["--docs", str(docs), "--now", (LIMIT - timedelta(hours=2)).isoformat(), "--json"], env={}) == sw.EXIT_ALERT
    printed = json.loads(capsys.readouterr().out)
    assert printed == sw.watch(docs, LIMIT - timedelta(hours=2))
    assert sw.main(["--docs", str(docs), "--now", "2026-09-11T15:00:00"], env={}) == sw.EXIT_UNKNOWN      # no offset
    assert "not an instant with an offset" in capsys.readouterr().err


class Sent(list):
    """The messages the transport accepted, as (subject, body), with every attempt counted (``tries``) and the
    retry's pauses recorded (``waits``), never slept."""
    tries = 0


def deliveries(monkeypatch, fail: set | None = None, refuse: int = 0) -> Sent:
    """The evening's transport, recorded: a message whose subject or body carries a word of ``fail`` is refused
    every time, and the first ``refuse`` attempts are refused whatever they say."""
    from src import report
    sent = Sent()
    sent.waits = []

    def deliver(subject, body, attachments=None):
        sent.tries += 1
        if (fail and any(word in subject or word in body for word in fail)) or sent.tries <= refuse:
            raise RuntimeError("SYNTHETIC: the transport refused")
        sent.append((subject, body))
        return {"id": "x"}
    monkeypatch.setattr(report, "deliver", deliver)
    monkeypatch.setattr(sw, "_wait", sent.waits.append)
    return sent


def test_mail_goes_once_per_alert_through_the_evenings_transport_and_only_when_asked(record, tmp_path, monkeypatch, capsys):
    sent = deliveries(monkeypatch)
    docs = docs_with(tmp_path, record)                 # no morning file: both answers can alert
    both = (LIMIT - timedelta(hours=2)).isoformat()    # 11:30 UTC Monday: the morning alert window has long passed
    assert sw.main(["--docs", str(docs), "--now", both], env={}) == sw.EXIT_ALERT and sent == []      # not asked
    assert sw.main(["--docs", str(docs), "--now", both, "--mail"], env={}) == sw.EXIT_ALERT
    assert [subject for subject, _ in sent] == ["SpicyStock watch: 2026-09-11 is not published"]
    body = sent[0][1]
    assert "only_if_unpublished" in body and "Watch clock: 2026-09-14T11:30:00+00:00" in body
    assert html.escape(sw.LATE_ITSELF) in body and "Alert key: evening:not_published:2026-09-11." in body
    assert "<script" not in body and body.startswith("<p>") and body.endswith("</p>")
    sent.clear()
    assert sw.main(["--docs", str(docs), "--now", (CUTOFF + timedelta(hours=1)).isoformat(), "--mail"], env={}) == sw.EXIT_ALERT
    assert [subject for subject, _ in sent] == ["SpicyStock watch: no morning check landed for 2026-09-11"]
    sent.clear()
    assert sw.main(["--docs", str(docs), "--now", (ALERT - SECOND).isoformat(), "--mail"], env={}) == sw.EXIT_OK
    assert sent == []                                   # nothing to flag: nothing mailed
    capsys.readouterr()


def test_an_unreadable_record_is_mailed_when_mail_is_asked_for_and_never_otherwise(tmp_path, monkeypatch, capsys):
    """The state in which the site itself can show no record. Without --mail the run is red; with it a person
    hears of it, in one message that names the reason and nothing from the file."""
    sent = deliveries(monkeypatch)
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / sw.DATA_FILE).write_text('{"run": <script>')            # truncated: not JSON
    now = "2026-09-14T11:30:00+00:00"
    assert sw.main(["--docs", str(docs), "--now", now], env={}) == sw.EXIT_UNKNOWN and sent == []
    assert sw.main(["--docs", str(docs), "--now", now, "--mail"], env={}) == sw.EXIT_UNKNOWN
    assert [subject for subject, _ in sent] == [sw.UNREADABLE_SUBJECT]
    body = sent[0][1]
    assert "data.json is not JSON (JSONDecodeError)" in body and "Watch clock: 2026-09-14T11:30:00+00:00" in body
    assert "<script" not in body
    digest = hashlib.sha256(b'{"run": <script>').hexdigest()
    assert f"Alert key: record:unreadable:{digest}." in body
    assert "Mailed 1 alert." in capsys.readouterr().err


def test_a_message_escapes_what_it_quotes(record):
    result = {"clock": "2026-09-14T11:30:00+00:00",
              "alerts": [sw._alert("evening:not_published:2026-09-11", "a <b>record</b> & its words", None)]}
    (message,) = sw.messages(result)
    assert message["subject"] == "SpicyStock watch: 2026-09-11 is not published"
    assert "a &lt;b&gt;record&lt;/b&gt; &amp; its words" in message["body"] and "<b>" not in message["body"]


@pytest.mark.parametrize("key,subject", [
    ("evening:missing:2026-09-11", "SpicyStock watch: 2026-09-11 was not published before the next open"),
    ("evening:not_started:2026-09-11", "SpicyStock watch: the 2026-09-11 evening run has not started"),
    ("evening:failed:2026-09-11", "SpicyStock watch: the 2026-09-11 evening run failed"),
    ("morning:not_checked:2026-09-11", "SpicyStock watch: orders-morning.json is not checked for 2026-09-11"),
    ("handoff:unbound:2026-09-10", "SpicyStock watch: the 2026-09-10 handoff files do not pass their check"),
    ("scheduler:evening:started_late", "SpicyStock watch: the evening was not started at its first slot"),
    ("scheduler:morning:started_late", "SpicyStock watch: the morning check was not started at its slot"),
    ("scheduler:watch:not_started", "SpicyStock watch: the watch was not started at its slot"),
    ("scheduler:listing:unreadable", "SpicyStock watch: the Actions run listing could not be read"),
    ("record:unreadable:absent", sw.UNREADABLE_SUBJECT),
    (f"record:unknown:{'a' * 64}", sw.UNKNOWN_SUBJECT),
])
def test_every_key_has_its_subject_and_is_a_key_the_ledger_reads(key, subject):
    alert = sw._alert(key, "words", None)
    assert alert["subject"] == subject and sw.KEY_PATTERN.fullmatch(key)
    assert alert["standing"] is key.startswith("scheduler:")


def test_the_log_lines_carry_each_action_under_its_answer(record, tmp_path):
    docs = docs_with(tmp_path, record)
    printed = sw.lines(sw.watch(docs, LIMIT - timedelta(hours=2)))
    assert printed[1].startswith("Evening: not_published (late).") and printed[2] == f"  {sw.DISPATCH_HINT}"
    assert printed[3].startswith("Morning: not_landed.") and printed[-1] == "Alert."
    assert "Alert evening:not_published:2026-09-11: SpicyStock watch: 2026-09-11 is not published" in printed


# ------------------------------------------------------------------ start ---
#: the record's own primary slot: the 10 September evening that wrote it
STARTED_SLOT = datetime(2026, 9, 10, 22, 16, tzinfo=UTC)


def late(record, minutes):
    changed = copy.deepcopy(record)
    changed["run"]["delivery"]["after_primary_minutes"] = minutes
    return changed


def test_an_evening_that_started_near_its_slot_is_on_time(record):
    assert sw._instant(record["run"]["delivery"]["primary_slot_at"]) == STARTED_SLOT
    out = sw.start(record, STARTED_SLOT + timedelta(hours=1))
    assert record["run"]["delivery"]["after_primary_minutes"] <= sw.LATE_START_MINUTES
    assert (out["judgement"], out["alert"], out["session"], out["key"]) == (sw.ON_TIME, False, "2026-09-10", None)
    assert out["sentence"].startswith("The 2026-09-10 evening run started 14 minutes after its primary slot")


@pytest.mark.parametrize("minutes, judgement", [(sw.LATE_START_MINUTES, sw.ON_TIME),
                                                (sw.LATE_START_MINUTES + 0.1, sw.STARTED_LATE),
                                                (298.3, sw.STARTED_LATE)])
def test_an_evening_that_started_more_than_an_hour_late_is_flagged_under_the_standing_key(record, minutes, judgement):
    out = sw.start(late(record, minutes), STARTED_SLOT + timedelta(minutes=minutes, hours=1))
    assert out["judgement"] == judgement and out["alert"] is (judgement == sw.STARTED_LATE)
    if judgement == sw.STARTED_LATE:
        assert f"more than {sw.LATE_START_MINUTES} minutes late" in out["sentence"] and out["action"] == sw.START_HINT
        assert out["key"] == "scheduler:evening:started_late"                # no session: a standing condition


@pytest.mark.parametrize("hours, alert", [(sw.LATE_START_ALERT_HOURS, False), (sw.LATE_START_ALERT_HOURS - 0.01, True)])
def test_a_late_start_is_flagged_for_a_bounded_time(record, hours, alert):
    started = STARTED_SLOT + timedelta(minutes=200)
    out = sw.start(late(record, 200), started + timedelta(hours=hours))
    assert (out["judgement"], out["alert"], out["key"] is not None) == (sw.STARTED_LATE, alert, alert)


@pytest.mark.parametrize("value", [None, True, "298"])
def test_a_record_without_a_readable_start_says_so_and_flags_nothing(record, value):
    out = sw.start(late(record, value), STARTED_SLOT)
    assert (out["judgement"], out["alert"], out["key"]) == (sw.UNKNOWN, False, None)


def test_a_late_start_reaches_the_watchs_exit_code_and_its_mail(record, tmp_path, bound_handoff):
    raw = encode(late(record, 298.3))
    changed = json.loads(raw)
    docs = docs_with(tmp_path, changed, receipt(raw, COLLECT + timedelta(minutes=22)), handoff_files=False)
    out = sw.watch(docs, STARTED_SLOT + timedelta(hours=6))
    assert out["start"]["alert"] is True and out["exit_code"] == sw.EXIT_ALERT
    assert [m["subject"] for m in sw.messages(out)] == [
        "SpicyStock watch: the evening was not started at its first slot"]
    assert any(line.startswith("Start: started_late. ") for line in sw.lines(out))


# ----------------------------------------------------------------- ledger ---
def main_mail(docs, now, ledger, env=None, extra=()):
    return sw.main(["--docs", str(docs), "--now", now.isoformat(), "--mail", "--ledger", str(ledger), *extra],
                   env=env or {})


def test_a_second_and_third_run_mail_nothing_and_exit_by_the_judgement(record, tmp_path, monkeypatch, capsys):
    """A repeat is dropped, and the run still exits 1: the exit code is the judgement's, mailed or dropped."""
    sent = deliveries(monkeypatch)
    docs, ledger = docs_with(tmp_path, record), tmp_path / "cache" / "ledger.json"
    near = LIMIT - timedelta(hours=2)
    assert main_mail(docs, near, ledger) == sw.EXIT_ALERT and len(sent) == 1
    for later in (near + timedelta(minutes=30), near + timedelta(hours=1)):
        assert main_mail(docs, later, ledger) == sw.EXIT_ALERT
    assert len(sent) == 1
    err = capsys.readouterr().err
    assert f"Not mailed again: evening:not_published:2026-09-11 was mailed at {near.isoformat()}." in err
    assert json.loads(ledger.read_text()) == {"version": sw.LEDGER_VERSION, "cleared": {}, "failing_since": {},
                                              "failed_at": {}, "failures": {},
                                              "sent": {"evening:not_published:2026-09-11": near.isoformat()}}


def test_a_change_of_state_mails_once_more(record, tmp_path, monkeypatch):
    sent = deliveries(monkeypatch)
    docs, ledger = docs_with(tmp_path, record), tmp_path / "ledger.json"
    for now in (LIMIT - timedelta(hours=1), LIMIT - SECOND, LIMIT, LIMIT + timedelta(hours=1)):
        main_mail(docs, now, ledger)
    assert [s for s, _ in sent] == ["SpicyStock watch: 2026-09-11 is not published",
                                    "SpicyStock watch: 2026-09-11 was not published before the next open"]


MAILED_KEY = "evening:not_published:2026-09-11"


def spoiled(change):
    """The real ledger with one thing about it changed: the key it holds stays in it, so the ledger reads empty
    for that one fault and not for an incidental one."""
    def spoil(path, now):
        value = json.loads(path.read_text())
        change(value, now)
        path.write_text(json.dumps(value))
    return spoil


@pytest.mark.parametrize("spoil,named", [
    (lambda p, now: p.unlink(), None),
    (lambda p, now: p.write_text("{not json"), "The ledger could not be read (JSONDecodeError)"),
    (spoiled(lambda v, now: v.__setitem__("version", sw.LEDGER_VERSION + 1)), "not of the version and shape"),
    (spoiled(lambda v, now: v.__setitem__("version", True)), "not of the version and shape"),      # no version at all
    (spoiled(lambda v, now: v.__setitem__("sent", [list(item) for item in v["sent"].items()])), "version and shape"),
    (spoiled(lambda v, now: v.__setitem__("cleared", [])), "not of the version and shape"),    # clears not a map
    (spoiled(lambda v, now: v.pop("cleared")), "not of the version and shape"),                # no clears at all
    (spoiled(lambda v, now: v.pop("failing_since")), "not of the version and shape"),          # an older shape
    (spoiled(lambda v, now: v.__setitem__("body", "<p>hi</p>")), "not of the version and shape"),   # more than keys
    (lambda p, now: p.write_text(p.read_text() + " " * sw.MAX_LEDGER_BYTES), f"over the {sw.MAX_LEDGER_BYTES}"),
], ids=["deleted", "not-json", "other-version", "bool-version", "sent-not-a-map", "cleared-not-a-map", "no-cleared",
        "older-shape", "more-than-keys", "too-large"])
def test_a_ledger_that_cannot_be_read_as_this_watchs_reads_empty_and_mails_again(record, tmp_path, monkeypatch, capsys,
                                                                                 spoil, named):
    sent = deliveries(monkeypatch)
    docs, ledger = docs_with(tmp_path, record), tmp_path / "ledger.json"
    first = LIMIT - timedelta(hours=2)
    main_mail(docs, first, ledger)
    # unspoiled, it drops the repeat
    assert main_mail(docs, first + timedelta(minutes=15), ledger) == sw.EXIT_ALERT and len(sent) == 1
    spoil(ledger, first + timedelta(minutes=30))
    capsys.readouterr()
    assert main_mail(docs, first + timedelta(minutes=30), ledger) == sw.EXIT_ALERT
    assert len(sent) == 2
    err = capsys.readouterr().err
    assert (named in err) if named else ("ledger" not in err.split("Mailed one message")[0])


@pytest.mark.parametrize("spoil,part,shown,remailed", [
    (spoiled(lambda v, now: v["sent"].__setitem__(MAILED_KEY, (now + timedelta(minutes=1)).isoformat())),
     "sent", f'"{MAILED_KEY}"', True),                                            # its own mail, future-dated
    (spoiled(lambda v, now: v["cleared"].__setitem__("scheduler:watch:not_started",
                                                     (now + timedelta(minutes=1)).isoformat())),
     "cleared", '"scheduler:watch:not_started"', False),                           # a future clear
    (spoiled(lambda v, now: v["sent"].__setitem__("Mail to owner@example.com", now.isoformat())),
     "sent", '"Mail to owner@example.com"', False),                                # not a key
    (spoiled(lambda v, now: v["cleared"].__setitem__("owner@example.com", now.isoformat())),
     "cleared", '"owner@example.com"', False),                                      # a clear, not a key
    (spoiled(lambda v, now: v["sent"].__setitem__("evening:not_published:2026-09-12", "yesterday")),
     "sent", '"evening:not_published:2026-09-12"', False),                          # not an instant
    (spoiled(lambda v, now: v["failing_since"].__setitem__("handoff:unbound:20260910", now.isoformat())),
     "failing_since", '"handoff:unbound:20260910"', False),                          # a key the reader refuses
    (spoiled(lambda v, now: v["failed_at"].__setitem__("k" * 300, now.isoformat())),
     "failed_at", '"' + "k" * 76 + '..."', False),                                    # a long one, cut short
], ids=["future-dated", "future-clear", "not-a-key", "clear-not-a-key", "not-an-instant", "debounce-not-a-key",
        "long-key"])
def test_a_ledger_entry_the_reader_refuses_is_dropped_alone_and_named(record, tmp_path, monkeypatch, capsys, spoil,
                                                                       part, shown, remailed):
    """Never the whole ledger for one entry: the rest is read, so the alerts it holds stay repeats."""
    sent = deliveries(monkeypatch)
    docs, ledger = docs_with(tmp_path, record), tmp_path / "ledger.json"
    first = LIMIT - timedelta(hours=2)
    main_mail(docs, first, ledger)
    spoil(ledger, first + timedelta(minutes=30))
    capsys.readouterr()
    assert main_mail(docs, first + timedelta(minutes=30), ledger) == sw.EXIT_ALERT
    assert len(sent) == (2 if remailed else 1)
    err = capsys.readouterr().err
    assert f"The ledger's {part} entry {shown} was dropped" in err and "The rest of the ledger was read." in err
    held = sw.read_ledger(ledger, first + timedelta(minutes=30))
    assert held["notes"] == [] and MAILED_KEY in held["sent"]        # the run that read it wrote it back without it


def test_a_linked_ledger_is_not_read(record, tmp_path, monkeypatch):
    sent = deliveries(monkeypatch)
    docs, real, ledger = docs_with(tmp_path, record), tmp_path / "real.json", tmp_path / "ledger.json"
    first = LIMIT - timedelta(hours=2)
    main_mail(docs, first, real)
    ledger.symlink_to(real)
    linked = sw.read_ledger(ledger, first)
    assert {part: linked[part] for part in sw.LEDGER_PARTS} == {part: {} for part in sw.LEDGER_PARTS}
    assert linked["notes"] == ["The ledger is a link, not a file this watch wrote: it was not read, and every alert "
                               "mails again."]
    assert len(sw.read_ledger(real, first)["sent"]) == 1
    main_mail(docs, first + timedelta(minutes=5), ledger)
    assert len(sent) == 2


def test_a_mail_the_transport_refuses_is_tried_once_more_and_not_remembered(record, tmp_path, monkeypatch, capsys):
    sent = deliveries(monkeypatch, fail={"is not published"})
    docs, ledger = docs_with(tmp_path, record), tmp_path / "ledger.json"
    near = LIMIT - timedelta(hours=2)
    assert main_mail(docs, near, ledger) == sw.EXIT_UNFINISHED           # refused twice: the run did not finish
    assert sent == [] and sent.tries == 2 and sent.waits == [sw.MAIL_RETRY_SECONDS]
    assert not ledger.exists()                                            # nothing was mailed and nothing cleared
    assert "Mail failed twice for evening:not_published:2026-09-11 (RuntimeError)" in capsys.readouterr().err
    sent = deliveries(monkeypatch)
    assert main_mail(docs, near + timedelta(minutes=5), ledger) == sw.EXIT_ALERT and len(sent) == 1


def test_a_mail_refused_once_is_mailed_by_its_retry_in_the_same_run(record, tmp_path, monkeypatch, capsys):
    sent = deliveries(monkeypatch, refuse=1)
    docs, ledger = docs_with(tmp_path, record), tmp_path / "ledger.json"
    assert main_mail(docs, LIMIT - timedelta(hours=2), ledger) == sw.EXIT_ALERT
    assert len(sent) == 1 and sent.tries == 2 and sent.waits == [sw.MAIL_RETRY_SECONDS]
    assert MAILED_KEY in json.loads(ledger.read_text())["sent"]
    assert "(after a refused first try)" in capsys.readouterr().err


def test_a_key_past_its_repeat_days_is_mailed_again_and_old_entries_are_pruned(record, tmp_path, monkeypatch):
    sent = deliveries(monkeypatch)
    ledger = tmp_path / "ledger.json"
    first = datetime(2026, 9, 1, 12, 0, tzinfo=UTC)
    alert = sw._alert("scheduler:watch:not_started", "words", None)
    gone = sw._alert("evening:not_published:2026-08-01", "words", None)
    sw.send([alert, gone], first, ledger)
    assert len(sent) == 1                                          # one message for both
    edge = first + timedelta(days=sw.REPEAT_DAYS)
    assert sw.send([alert], edge - SECOND, ledger)["dropped"]                  # a standing key: dropped for a week
    again = sw.send([alert], edge, ledger)
    assert again["mailed"] == ["scheduler:watch:not_started"] and len(sent) == 2
    assert json.loads(ledger.read_text())["sent"] == {"scheduler:watch:not_started": edge.isoformat()}


def watch_slot_runs(*slots, conclusion="success"):
    """SYNTHETIC: the dispatcher's watch dispatched at each of ``slots``."""
    return [run(id=8000 + n, event="workflow_dispatch", display_title=sw.WATCH_DISPATCH_TITLE, created_at=at,
                conclusion=conclusion) for n, at in enumerate(slots)]


def test_a_standing_key_that_clears_and_returns_inside_its_repeat_days_is_mailed_again(record, tmp_path, monkeypatch):
    """Not started, then on time, then not started again two days later: the return is a new condition, mailed
    before the window; a run of the same condition with no clear in between is still dropped."""
    sent = deliveries(monkeypatch)
    ledger = tmp_path / "ledger.json"
    alert = sw._alert("scheduler:watch:not_started", "words", None)
    first = datetime(2026, 12, 1, 14, 27, tzinfo=UTC)
    assert sw.send([alert], first, ledger)["mailed"] == ["scheduler:watch:not_started"]
    assert sw.send([alert], first + timedelta(hours=1), ledger)["dropped"]             # uninterrupted: a repeat
    cleared = sw.send([], first + timedelta(days=1), ledger, cleared=["scheduler:watch:not_started"])
    assert cleared["cleared"] == ["scheduler:watch:not_started"] and cleared["ledger_written"] is True
    held = json.loads(ledger.read_text())
    assert held["cleared"] == {"scheduler:watch:not_started": (first + timedelta(days=1)).isoformat()}
    # a second on-time run records nothing more and writes nothing
    assert sw.send([], first + timedelta(days=1, hours=1), ledger, cleared=["scheduler:watch:not_started"]) == {
        "mailed": [], "dropped": [], "together": [], "failed": [], "cleared": [], "attempts": 0,
        "ledger_written": False, "ledger_error": None, "refused_keys": [], "notes": [], "asked": True}
    back = sw.send([alert], first + timedelta(days=3), ledger)
    assert back["mailed"] == ["scheduler:watch:not_started"] and len(sent) == 2
    held = json.loads(ledger.read_text())
    assert held["sent"] == {"scheduler:watch:not_started": (first + timedelta(days=3)).isoformat()} \
        and held["cleared"] == {}
    assert sw.send([alert], first + timedelta(days=3, hours=1), ledger)["dropped"]     # and a repeat of the return


def test_a_clear_is_recorded_only_for_a_key_mailed_and_never_for_one_alerting(tmp_path, monkeypatch):
    deliveries(monkeypatch)
    ledger = tmp_path / "ledger.json"
    now = datetime(2026, 12, 1, 14, 27, tzinfo=UTC)
    # never mailed: nothing to clear, nothing written
    out = sw.send([], now, ledger, cleared=["scheduler:watch:not_started"])
    assert out["cleared"] == [] and not ledger.exists()
    alert = sw._alert("scheduler:watch:not_started", "words", None)
    sw.send([alert], now, ledger)
    # a key a result both raises and clears is alerting: no clear
    assert sw.send([alert], now + timedelta(hours=1), ledger, cleared=["scheduler:watch:not_started"])["cleared"] == []


@pytest.mark.parametrize("key,listing,judge", [
    ("scheduler:watch:not_started", None, "watch"),
    ("scheduler:morning:started_late", None, "morning"),
    ("scheduler:evening:started_late", None, "evening"),
    ("scheduler:listing:unreadable", sw.LISTING_READ, None),
])
def test_each_standing_key_is_cleared_by_its_own_answer_on_time(key, listing, judge):
    def result(judgement, alerts=(), start=None, finished=True, **sched):
        block = {"judgement": judgement, "on_time_finished": finished} if judge else {}
        scheduler = {"listing": listing or sw.UNKNOWN, **({judge: block} if judge else {}), **sched}
        return {"scheduler": scheduler, "start": start or {}, "alerts": [{"key": k} for k in alerts]}
    assert key in sw.clears_of(result(sw.ON_TIME))
    assert key not in sw.clears_of(result(sw.ON_TIME, alerts=[key]))          # raised in the same run: no clear
    if judge:
        # an on-time start that has not finished with its work clears nothing: nor one that does not say
        assert key not in sw.clears_of(result(sw.ON_TIME, finished=False))
        assert key not in sw.clears_of(result(sw.ON_TIME, finished=None))
        assert key not in sw.clears_of(result(sw.STARTED_LATE, finished=True))
        assert key not in sw.clears_of(result(sw.NOT_DUE)) or judge == "evening"
        assert key not in sw.clears_of(result(sw.UNKNOWN))
    else:
        assert key not in sw.clears_of({"scheduler": {"listing": sw.LISTING_FAILED}, "alerts": []})
        assert key not in sw.clears_of({"scheduler": {"listing": sw.UNKNOWN}, "alerts": []})


def test_the_evenings_standing_key_is_cleared_by_the_records_own_on_time_start_when_the_listing_says_nothing(record):
    on_time = {"judgement": sw.ON_TIME}
    for answer in (sw.UNKNOWN, sw.NOT_DUE):
        assert "scheduler:evening:started_late" in sw.clears_of(
            {"scheduler": {"evening": {"judgement": answer}}, "start": on_time, "alerts": []})
    for answer in (sw.STARTED_LATE, sw.NOT_STARTED, sw.FAILED):
        assert "scheduler:evening:started_late" not in sw.clears_of(
            {"scheduler": {"evening": {"judgement": answer}}, "start": on_time, "alerts": []})
    assert "scheduler:evening:started_late" not in sw.clears_of(
        {"scheduler": {"evening": {"judgement": sw.UNKNOWN}}, "start": {"judgement": sw.STARTED_LATE}, "alerts": []})


def test_a_dispatcher_outage_that_returns_after_an_on_time_day_is_mailed_before_the_window(record, tmp_path,
                                                                                         monkeypatch):
    """The finding, end to end: the 8:25 AM CT watch slot missed on Thursday 10 September and mailed; on time on
    Friday morning; missed again on Friday's 9:05 slot. The return is mailed by the next watch, within the week."""
    sent = deliveries(monkeypatch)
    docs, ledger = docs_with(tmp_path, record), tmp_path / "ledger.json"
    thursday_slot, friday_slot = datetime(2026, 9, 10, 13, 25, tzinfo=UTC), datetime(2026, 9, 11, 13, 25, tzinfo=UTC)

    def watch_mails():
        return sum("Alert key: scheduler:watch:not_started." in text for _, text in sent)
    main_mail_with(docs, thursday_slot + timedelta(minutes=10), ledger, Listing({}))
    assert watch_mails() == 1
    on_time = Listing({"service-watch.yml": watch_slot_runs(friday_slot)})
    main_mail_with(docs, friday_slot + timedelta(minutes=10), ledger, on_time)
    assert watch_mails() == 1 and "scheduler:watch:not_started" in json.loads(ledger.read_text())["cleared"]
    main_mail_with(docs, WATCH_SLOT + timedelta(minutes=ds.DUE_MINUTES, seconds=5), ledger,
                   Listing({"service-watch.yml": watch_slot_runs(friday_slot)}))
    assert watch_mails() == 2                         # the return, two days after the first mail


def main_mail_with(docs, now, ledger, listing):
    """main() with --mail and --ledger, its run listing the double ``listing``."""
    import unittest.mock
    with unittest.mock.patch.object(sw, "github_from", lambda env: listing):
        return main_mail(docs, now, ledger)


def test_the_ledger_holds_keys_instants_and_the_listings_count_only(record, tmp_path, monkeypatch):
    monkeypatch.setenv("EMAIL_TO", "owner@example.com")
    deliveries(monkeypatch)
    docs, ledger = docs_with(tmp_path, record), tmp_path / "ledger.json"
    main_mail(docs, LIMIT - timedelta(hours=2), ledger)
    main_mail_with(docs, CUTOFF + timedelta(hours=1), ledger, failing())
    text = ledger.read_text()
    value = json.loads(text)
    assert set(value) == {"version", "sent", "cleared", "failing_since", "failed_at", "failures"} == {
        "version", *sw.LEDGER_PARTS, *sw.LEDGER_COUNTS}
    assert all(sw.KEY_PATTERN.fullmatch(k) and sw._instant(v) for part in sw.LEDGER_PARTS
               for k, v in value[part].items())
    assert value["failures"] == {sw.LISTING_KEY: 1} and sw.LEDGER_COUNTS == ("failures",)
    assert "@" not in text and "<p>" not in text and "only_if_unpublished" not in text


def outputs(path: Path) -> dict:
    return dict(line.split("=", 1) for line in path.read_text().splitlines())


def test_the_workflow_is_told_to_save_the_ledger_only_when_it_was_written(record, tmp_path, monkeypatch):
    deliveries(monkeypatch)
    docs, ledger = docs_with(tmp_path, record), tmp_path / "ledger.json"
    near = LIMIT - timedelta(hours=2)
    first, second = tmp_path / "output-1", tmp_path / "output-2"
    main_mail(docs, near, ledger, env={"GITHUB_OUTPUT": str(first)})
    assert outputs(first)["ledger"] == "written"
    main_mail(docs, near + timedelta(minutes=5), ledger, env={"GITHUB_OUTPUT": str(second)})     # a repeat: dropped
    assert "ledger" not in outputs(second) and outputs(second)["mail"] == "dropped"


def test_the_workflow_is_told_the_judgement_the_alerts_and_that_the_watch_finished(record, tmp_path, monkeypatch):
    deliveries(monkeypatch)
    docs, ledger, summary = docs_with(tmp_path, record), tmp_path / "ledger.json", tmp_path / "summary.md"
    output = tmp_path / "output"
    env = {"GITHUB_OUTPUT": str(output), "GITHUB_STEP_SUMMARY": str(summary)}
    assert main_mail(docs, LIMIT - timedelta(hours=2), ledger, env=env) == sw.EXIT_ALERT
    told = outputs(output)
    assert told == {"exit_code": "1", "alerts": MAILED_KEY, "mail": "mailed", "ledger": "written", "finished": "true"}
    assert output.read_text().splitlines()[-1] == "finished=true"                 # its last act
    text = summary.read_text()
    assert text.startswith("## Service watch") and "Evening: not_published (late)." in text
    assert f"Alert {MAILED_KEY}: SpicyStock watch: 2026-09-11 is not published" in text
    assert "Mailed one message for evening:not_published:2026-09-11." in text


def test_a_watch_whose_mail_failed_twice_does_not_say_it_finished(record, tmp_path, monkeypatch):
    deliveries(monkeypatch, fail={"is not published"})
    docs, output = docs_with(tmp_path, record), tmp_path / "output"
    code = main_mail(docs, LIMIT - timedelta(hours=2), tmp_path / "ledger.json", env={"GITHUB_OUTPUT": str(output)})
    assert code == sw.EXIT_UNFINISHED
    told = outputs(output)
    assert told["mail"] == "failed" and told["exit_code"] == str(sw.EXIT_UNFINISHED) and "finished" not in told


def test_without_mail_the_workflow_is_still_told_what_the_watch_judged(record, tmp_path):
    docs, output = docs_with(tmp_path, record), tmp_path / "output"
    assert sw.main(["--docs", str(docs), "--now", (LIMIT - timedelta(hours=2)).isoformat()],
                   env={"GITHUB_OUTPUT": str(output)}) == sw.EXIT_ALERT
    assert outputs(output) == {"exit_code": "1", "alerts": MAILED_KEY, "mail": "not_asked", "finished": "true"}


def test_an_unreadable_record_is_mailed_once_per_bytes_and_exits_2_mailed_or_dropped(tmp_path, monkeypatch):
    sent = deliveries(monkeypatch)
    docs, ledger = tmp_path / "docs", tmp_path / "ledger.json"
    docs.mkdir()
    (docs / sw.DATA_FILE).write_text("{truncated")
    now = datetime(2026, 9, 14, 11, 30, tzinfo=UTC)
    assert main_mail(docs, now, ledger) == sw.EXIT_UNKNOWN
    assert main_mail(docs, now + timedelta(days=1), ledger) == sw.EXIT_UNKNOWN     # the same bytes: dropped, still 2
    (docs / sw.DATA_FILE).write_text("{truncated again")
    assert main_mail(docs, now + timedelta(days=2), ledger) == sw.EXIT_UNKNOWN     # other bytes: another key
    (docs / sw.DATA_FILE).unlink()
    assert main_mail(docs, now + timedelta(days=3), ledger) == sw.EXIT_UNKNOWN     # absent
    assert len(sent) == 3
    assert "record:unreadable:absent" in json.loads(ledger.read_text())["sent"]
    # the same bytes a week after their first mail: mailed again while they stand
    (docs / sw.DATA_FILE).write_text("{truncated")
    assert main_mail(docs, now + timedelta(days=sw.REPEAT_DAYS), ledger) == sw.EXIT_UNKNOWN and len(sent) == 4


def test_an_unreadable_record_whose_mail_is_refused_twice_does_not_finish(tmp_path, monkeypatch, capsys):
    sent = deliveries(monkeypatch, fail={"could not be read"})
    docs, ledger, output = tmp_path / "docs", tmp_path / "ledger.json", tmp_path / "output"
    docs.mkdir()
    (docs / sw.DATA_FILE).write_text("{truncated")
    now = datetime(2026, 9, 14, 11, 30, tzinfo=UTC)
    assert main_mail(docs, now, ledger, env={"GITHUB_OUTPUT": str(output)}) == sw.EXIT_UNFINISHED
    assert sent == [] and sent.tries == 2 and not ledger.exists()
    assert "finished" not in outputs(output) and outputs(output)["mail"] == "failed"
    # without --mail it is 2 and it finished: nothing was owed
    output.unlink()
    assert sw.main(["--docs", str(docs), "--now", now.isoformat()], env={"GITHUB_OUTPUT": str(output)}) \
        == sw.EXIT_UNKNOWN and outputs(output)["finished"] == "true"


def test_one_run_sends_one_message_naming_every_new_alert(record, tmp_path, monkeypatch):
    sent = deliveries(monkeypatch)
    docs, ledger = docs_with(tmp_path, record), tmp_path / "ledger.json"
    now = STARTED_BY                                    # no morning file, no evening run, no watch run listed,
    listing = Listing({"evening.yml": IN_USE})          # and the dispatcher in use
    result = sw.watch(docs, now, github=listing)
    keys = [a["key"] for a in result["alerts"]]
    # the two about the session first, the standing key after them: the subject names the first
    assert keys == ["evening:not_started:2026-09-11", "morning:not_landed:2026-09-11", "scheduler:watch:not_started"]
    assert main_mail_with(docs, now, ledger, Listing({"evening.yml": IN_USE})) == sw.EXIT_ALERT
    (message,) = sent
    subject, text = message
    assert subject == "SpicyStock watch: 3 alerts: the 2026-09-11 evening run has not started, and 2 more"
    for alert in result["alerts"]:
        assert f"Alert key: {alert['key']}." in text and html.escape(alert["subject"]) in text
    assert text.count("Watch clock:") == 1
    assert sorted(json.loads(ledger.read_text())["sent"]) == sorted(keys)


def test_a_refused_message_is_not_remembered_even_when_the_run_writes_the_ledger_for_a_clear(record, tmp_path,
                                                                                             monkeypatch):
    """A run that records a clear writes the ledger; a message the same run could not send is not in it, and the
    next run mails it."""
    deliveries(monkeypatch)
    ledger = tmp_path / "ledger.json"
    now = datetime(2026, 12, 1, 14, 27, tzinfo=UTC)
    watch_key = sw._alert("scheduler:watch:not_started", "words", None)
    sw.send([watch_key], now, ledger)
    refused = deliveries(monkeypatch, fail={"evening"})
    evening_key = sw._alert("evening:not_published:2026-12-01", "words", None)
    out = sw.send([evening_key], now + timedelta(hours=1), ledger, cleared=["scheduler:watch:not_started"])
    assert out["failed"] and out["cleared"] == ["scheduler:watch:not_started"] and out["ledger_written"] is True
    held = json.loads(ledger.read_text())
    assert "evening:not_published:2026-12-01" not in held["sent"] and refused == []
    again = deliveries(monkeypatch)
    assert sw.send([evening_key], now + timedelta(hours=2), ledger)["mailed"] == ["evening:not_published:2026-12-01"]
    assert len(again) == 1


def test_a_token_in_the_environment_is_what_the_watch_lists_runs_with(record, tmp_path, monkeypatch):
    asked = []

    def send(self, method, path, body=None):
        asked.append((method, path, self.token))
        return 200, json.dumps({"total_count": 0, "workflow_runs": []}).encode()
    monkeypatch.setattr(ds.GitHub, "send", send)
    docs = docs_with(tmp_path, record)
    assert sw.github_from({}) is None and sw.github_from({"GITHUB_TOKEN": "  "}) is None
    sw.main(["--docs", str(docs), "--now", STARTED_BY.isoformat()], env={"GITHUB_TOKEN": "synthetic-token"})
    assert {method for method, _, _ in asked} == {"GET"} and {token for _, _, token in asked} == {"synthetic-token"}
    assert all("/actions/workflows/" in path and "branch=main" in path for _, path, _ in asked) and len(asked) == 3
    asked.clear()
    sw.main(["--docs", str(docs), "--now", STARTED_BY.isoformat()], env={})
    assert asked == []                                  # no token: nothing is asked


# ------------------------------------------------- a morning run in progress ---
GRACE = timedelta(seconds=sw.IN_PROGRESS_GRACE_SECONDS)
OPEN = datetime(2026, 9, 11, 13, 30, tzinfo=UTC)                # 8:30 AM CDT
PRE_OPEN = ALERT + timedelta(seconds=40)                        # the 8:25 AM CT watch's own clock: 8:25:40
POST_WINDOW = datetime(2026, 9, 11, 14, 5, 40, tzinfo=UTC)      # the 9:05 AM CT watch's: 9:05:40, after the cutoff
NEXT = FULL.parent / "next.json"                                # Friday's record: its plans are for Monday the 14th
EARLY = FULL.parent / "early.json"                              # standard time: plans for Friday 29 November 2024


def morning_run(created=MORNING_SLOT + timedelta(minutes=6), **fields) -> dict:
    """SYNTHETIC: the morning check dispatched under its run name; a catch-up by default, at 8:26 AM CDT."""
    return run(**{"id": 8300, "event": "workflow_dispatch", "display_title": sw.MORNING_DISPATCH_TITLE,
                  "created_at": created, **fields})


def test_the_grace_is_the_dispatchers_wait_read_from_the_dispatcher():
    import inspect
    assert sw.IN_PROGRESS_GRACE_SECONDS == ds.WAIT_SECONDS == 150
    assert "IN_PROGRESS_GRACE_SECONDS = ds.WAIT_SECONDS" in inspect.getsource(sw)
    assert GRACE < OPEN - ALERT                    # an on-time 8:20 dispatch is past it at the 8:25 watch


@pytest.mark.parametrize("status", ["queued", "in_progress", "waiting", "requested", "pending"])
def test_a_morning_run_younger_than_the_grace_is_in_progress_not_an_alert(record, tmp_path, monkeypatch, status):
    """The pre-open watch reads main a minute or two before a catch-up check's receipt lands: no receipt for this
    record is there yet, and the listing shows the run that will write it, 80 seconds old. That is no alert and
    no mail."""
    sent = deliveries(monkeypatch)
    raw = encode(record)
    docs = docs_with(tmp_path, record, receipt(b"yesterday's record", COLLECT - timedelta(days=1)))
    listing = Listing({"morning.yml": [morning_run(status=status, conclusion=None)]})
    now = ALERT + timedelta(minutes=2, seconds=20)                       # 8:27:20 AM CDT
    out = sw.watch(docs, now, github=listing)
    block = out["morning"]
    assert (block["judgement"], block["alert"], block["key"], block["action"]) == (sw.IN_PROGRESS, False, None, None)
    assert out["scheduler"]["morning"]["running"] == {"id": 8300, "created_at": "2026-09-11T13:26:00Z",
                                                      "status": status}
    assert out["scheduler"]["morning"]["overdue"] is None
    assert block["sentence"] == (f"A morning run for 2026-09-11 (run 8300, created 2026-09-11T13:26:00Z) is still "
                                 f"{status}, less than 150 seconds after it was created and before the entry window "
                                 "closes (2026-09-11T10:00:00-04:00), so its receipt may not be on main yet. No answer "
                                 "is given now: a later watch judges it.")
    assert not [a for a in out["alerts"] if a["key"].startswith("morning:")]
    main_mail_with(docs, now, tmp_path / "ledger.json", listing)
    assert not [text for _, text in sent if "Alert key: morning:" in text]
    # the same file with no run listed is not_landed, as before
    out = sw.watch(docs, now, github=Listing())
    assert out["morning"]["judgement"] == sw.NOT_LANDED and "morning:not_landed:2026-09-11" in [
        a["key"] for a in out["alerts"]]
    assert sw.morning(record, raw, None, "absent", now, orders_raw=None, orders_morning_raw=None)["judgement"] == \
        sw.NOT_LANDED


def test_a_check_that_landed_but_whose_go_cancel_file_is_not_yet_checked_is_in_progress_while_it_runs(record, tmp_path):
    """The run commits its receipt and then its orders-morning.json: between the two, a watch reads a receipt that
    landed beside a pending file, and the listing shows the run still going."""
    raw = encode(record)
    docs = docs_with(tmp_path, record, receipt(raw, COLLECT + timedelta(minutes=26)), checked=False)
    now = ALERT + timedelta(minutes=2)
    running = Listing({"morning.yml": [morning_run(status="in_progress", conclusion=None)]})
    out = sw.watch(docs, now, github=running)
    assert (out["morning"]["judgement"], out["morning"]["alert"]) == (sw.IN_PROGRESS, False)
    assert "so its orders-morning.json may not be on main yet" in out["morning"]["sentence"]
    done = Listing({"morning.yml": [morning_run(created=COLLECT + timedelta(minutes=20))]})
    assert sw.watch(docs, now, github=done)["morning"]["judgement"] == sw.NOT_CHECKED
    # the same run still going, older than the grace: not checked is said, and the run is named in it
    old = Listing({"morning.yml": [morning_run(created=now - GRACE, status="in_progress", conclusion=None)]})
    late = sw.watch(docs, now, github=old)["morning"]
    assert (late["judgement"], late["alert"], late["key"]) == (sw.NOT_CHECKED, True, "morning:not_checked:2026-09-11")
    assert late["sentence"].endswith(" The run listing shows run 8300 still in_progress, created "
                                     "2026-09-11T13:24:30Z: its orders-morning.json can still reach main before the "
                                     "entry window closes at 2026-09-11T10:00:00-04:00.")
    # after the cutoff the same run still writes that file: it is not said to land a receipt it has already landed
    closed = sw.watch(docs, POST_WINDOW, github=old)["morning"]
    assert (closed["judgement"], closed["key"]) == (sw.NOT_CHECKED, "morning:not_checked:2026-09-11")
    assert closed["sentence"].endswith(" The run listing shows run 8300 still in_progress, created "
                                       "2026-09-11T13:24:30Z: the entry window closed at 2026-09-11T10:00:00-04:00, "
                                       "so its orders-morning.json, if that run still writes it, reaches main after "
                                       "the window.")
    assert "land" not in closed["sentence"].split("The run listing shows")[1]


@pytest.mark.parametrize("now,age,held", [
    (ALERT + timedelta(minutes=3), GRACE - SECOND, True),            # a second inside the grace
    (ALERT + timedelta(minutes=3), GRACE, False),                    # exactly the grace: late
    (ALERT + timedelta(minutes=3), GRACE + SECOND, False),
    (CUTOFF - SECOND, timedelta(seconds=10), True),                  # the last second before the entry cutoff
    (CUTOFF, timedelta(seconds=10), False),                          # at the cutoff nothing is in progress
    (CUTOFF + timedelta(minutes=5), timedelta(seconds=10), False),
], ids=["a-second-inside", "exactly-the-grace", "past-the-grace", "before-the-cutoff", "at-the-cutoff",
        "after-the-cutoff"])
@pytest.mark.parametrize("status", ["queued", "in_progress"])
def test_a_run_holds_the_answer_only_inside_the_grace_and_before_the_entry_cutoff(record, now, age, held, status):
    raw = encode(record)
    listed = [morning_run(created=now - age, status=status, conclusion=None)]
    sched = sw.judge_morning(record, None, raw, now, listed, None)
    named = {"id": 8300, "created_at": (now - age).strftime("%Y-%m-%dT%H:%M:%SZ"), "status": status}
    assert (sched["running"], sched["overdue"]) == ((named, None) if held else (None, named))
    out = sw.morning(record, raw, None, "absent", now, orders_raw=None, orders_morning_raw=None,
                     running=sched["running"], overdue=sched["overdue"])
    assert (out["judgement"], out["alert"]) == ((sw.IN_PROGRESS, False) if held else (sw.NOT_LANDED, True))
    assert ("its receipt can still reach main before the entry window closes at" in out["sentence"]) == (
        not held and now < CUTOFF)
    assert ("so its receipt, if that run still writes it, reaches main after the window." in out["sentence"]) == (
        now >= CUTOFF)


@pytest.mark.parametrize("status", ["queued", "in_progress"])
def test_an_on_time_dispatch_still_unfinished_at_the_pre_open_watch_is_mailed_before_the_open(record, tmp_path,
                                                                                            monkeypatch, status):
    """The dispatcher's 8:20 AM CT check, dispatched on time and never finished. 8:25:40, the only watch before the
    open: it is past the grace, the check has not landed, and that is mailed, the run named. 9:05:40, after the
    window: the same answer, a repeat, and nothing says in progress. After the evening publication the record is the
    next one: the alert was mailed once, for its own session."""
    sent = deliveries(monkeypatch)
    docs, ledger = docs_with(tmp_path, record), tmp_path / "ledger.json"
    unfinished = Listing({"morning.yml": [morning_run(created=MORNING_SLOT + 3 * SECOND, status=status,
                                                      conclusion=None)]})
    named = {"id": 8300, "created_at": "2026-09-11T13:20:03Z", "status": status}
    key = "morning:not_landed:2026-09-11"

    def mails():
        return sum(f"Alert key: {key}." in text for _, text in sent)
    out = sw.watch(docs, PRE_OPEN, github=unfinished)
    block, sched = out["morning"], out["scheduler"]["morning"]
    assert (block["judgement"], block["alert"], block["key"]) == (sw.NOT_LANDED, True, key)
    assert block["sentence"] == (
        "No morning check for 2026-09-11 landed by 2026-09-11T08:25:00-05:00 inside its collection window: "
        "morning.json is not a regular file; the record published 1 ticket. The run listing shows run 8300 still "
        f"{status}, created 2026-09-11T13:20:03Z: its receipt can still reach main before the entry window closes "
        "at 2026-09-11T10:00:00-04:00.")
    assert (sched["running"], sched["overdue"]) == (None, named)
    # before the cutoff the dispatch in its slot is said to have started on time, and clears nothing: not finished
    assert (sched["judgement"], sched["on_time_run"], sched["on_time_finished"]) == (sw.ON_TIME, 8300, False)
    assert sched["sentence"].endswith(sw.NOT_FINISHED_WORDS)
    assert "scheduler:morning:started_late" not in out["clears"]
    main_mail_with(docs, PRE_OPEN, ledger, unfinished)
    assert mails() == 1 and PRE_OPEN < OPEN                 # mailed, and before the 8:30 AM CT open
    # 9:05:40 AM CDT, after the entry window closed
    out = sw.watch(docs, POST_WINDOW, github=unfinished)
    block, sched = out["morning"], out["scheduler"]["morning"]
    assert (block["judgement"], block["key"]) == (sw.NOT_LANDED, key)
    assert block["sentence"].endswith(
        f" The run listing shows run 8300 still {status}, created 2026-09-11T13:20:03Z: the entry window closed at "
        "2026-09-11T10:00:00-04:00, so its receipt, if that run still writes it, reaches main after the window.")
    assert (sched["running"], sched["overdue"]) == (None, named)
    assert sw.IN_PROGRESS not in {out[name]["judgement"] for name in ("evening", "morning", "start", "handoff")}
    assert (sched["judgement"], sched["on_time_run"]) == (sw.FAILED, None)
    assert "scheduler:morning:started_late" not in out["clears"]
    main_mail_with(docs, POST_WINDOW, ledger, unfinished)
    assert mails() == 1                                     # a repeat: dropped
    # 7:00 PM EDT: the evening published Friday's record, and the run ended long after its window
    (tmp_path / "evening").mkdir()
    friday = docs_with(tmp_path / "evening", json.loads(NEXT.read_bytes()))
    ended = Listing({"morning.yml": [morning_run(created=MORNING_SLOT + 3 * SECOND)]})
    evening_clock = datetime(2026, 9, 11, 23, 0, 40, tzinfo=UTC)
    out = sw.watch(friday, evening_clock, github=ended)
    assert (out["morning"]["judgement"], out["morning"]["applicable_session"]) == (sw.NOT_DUE, "2026-09-14")
    main_mail_with(friday, evening_clock, ledger, ended)
    assert mails() == 1 and key in json.loads(ledger.read_text())["sent"]


@pytest.mark.parametrize("status", sw.RUNNING_STATUSES)
def test_a_slot_dispatch_still_unfinished_at_the_entry_cutoff_is_no_on_time_start_and_clears_nothing(record, status):
    raw = encode(record)
    stuck = morning_run(created=MORNING_SLOT, status=status, conclusion=None)
    before = sw.judge_morning(record, None, raw, CUTOFF - SECOND, [stuck], None)
    assert (before["judgement"], before["on_time_run"], before["on_time_finished"]) == (sw.ON_TIME, 8300, False)
    assert before["sentence"] == (
        f"The 2026-09-11 morning check was started on time by a dispatch in its slot ({sw.WHO}): run 8300 (Morning "
        f"publication, workflow_dispatch, created 2026-09-11T13:20:00Z, {status}). It has not finished: it is said "
        "to have started on time, and clears no standing alert until it has finished with its work.")
    # said on time, and it clears no standing key until it has finished with its work
    assert "scheduler:morning:started_late" not in sw.clears_of({"scheduler": {"morning": before}, "alerts": []})
    finished = sw.judge_morning(record, None, raw, CUTOFF - SECOND, [morning_run(created=MORNING_SLOT)], None)
    assert (finished["judgement"], finished["on_time_finished"]) == (sw.ON_TIME, True)
    assert sw.NOT_FINISHED_WORDS not in finished["sentence"]
    assert "scheduler:morning:started_late" in sw.clears_of({"scheduler": {"morning": finished}, "alerts": []})
    # of two dispatches in the slot, the one that finished is the start that is named, and it clears
    both = sw.judge_morning(record, None, raw, CUTOFF - SECOND,
                            [stuck, morning_run(created=MORNING_SLOT + timedelta(minutes=4), id=8302)], None)
    assert (both["on_time_run"], both["on_time_finished"]) == (8302, True)
    at = sw.judge_morning(record, None, raw, CUTOFF, [stuck], None)
    assert (at["judgement"], at["on_time_run"], at["key"], at["alert"]) == (sw.FAILED, None, None, False)
    assert at["sentence"] == ("Every morning run for 2026-09-11 listed on main ended without its work or had not "
                              "finished when the entry window closed (2026-09-11T10:00:00-04:00): run 8300 (Morning "
                              f"publication, workflow_dispatch, created 2026-09-11T13:20:00Z, {status}).")
    assert "scheduler:morning:started_late" not in sw.clears_of({"scheduler": {"morning": at}, "alerts": []})
    # beside a later run that did the work: started late, under the standing key, with the stuck run's own hint
    done = morning_run(created=MORNING_SLOT + timedelta(minutes=35), id=8301)
    out = sw.judge_morning(record, None, raw, CUTOFF, [stuck, done], None)
    assert (out["judgement"], out["key"], out["action"]) == (sw.STARTED_LATE, "scheduler:morning:started_late",
                                                             sw.MORNING_STUCK_HINT)
    assert "not started by a dispatch that did its work in its slot's due window" in out["sentence"]
    assert ("the dispatch in its slot had not finished when the entry window closed (2026-09-11T10:00:00-04:00): "
            "run 8300") in out["sentence"]
    assert "scheduler:morning:started_late" not in sw.clears_of({"scheduler": {"morning": out}, "alerts": []})
    # a run that failed keeps its own words and its own hint
    failed = sw.judge_morning(record, None, raw, CUTOFF, [morning_run(created=MORNING_SLOT, conclusion="failure")], None)
    assert failed["sentence"].startswith("Every morning run for 2026-09-11 listed on main ended without its work: ")


@pytest.mark.parametrize("order", [(0, 1), (1, 0)], ids=["listed-oldest-first", "listed-newest-first"])
def test_of_two_runs_inside_the_grace_the_newest_is_the_one_in_progress_and_in_the_sentence(record, order):
    """Two morning runs both younger than the grace (a catch-up and a second dispatch by hand): whichever way
    GitHub lists them, the newest is the run the in-progress answer names, in the block and in its sentence."""
    raw = encode(record)
    now = ALERT + timedelta(minutes=4, seconds=40)                            # 8:29:40 AM CDT
    first = morning_run(created=now - timedelta(seconds=140), status="in_progress", conclusion=None)
    second = morning_run(created=now - timedelta(seconds=20), id=8301, status="pending", conclusion=None)
    sched = sw.judge_morning(record, None, raw, now, [(first, second)[i] for i in order], None)
    assert (sched["running"], sched["overdue"]) == (
        {"id": 8301, "created_at": "2026-09-11T13:29:20Z", "status": "pending"}, None)
    out = sw.morning(record, raw, None, "absent", now, orders_raw=None, orders_morning_raw=None,
                     running=sched["running"])
    assert out["judgement"] == sw.IN_PROGRESS
    assert "(run 8301, created 2026-09-11T13:29:20Z) is still pending" in out["sentence"]
    assert "8300" not in out["sentence"]


@pytest.mark.parametrize("order", [(0, 1), (1, 0)], ids=["listed-oldest-first", "listed-newest-first"])
def test_of_two_unfinished_runs_the_newest_is_the_one_named_and_the_one_that_holds(record, order):
    """The slot's dispatch never left the queue and a second was made by hand: whichever way GitHub lists them, the
    newest is the one whose age decides, and the one the alert names."""
    raw = encode(record)
    first = morning_run(created=MORNING_SLOT + 3 * SECOND, status="queued", conclusion=None)
    second = morning_run(created=MORNING_SLOT + timedelta(minutes=7), id=8301, status="in_progress", conclusion=None)
    listed = [(first, second)[i] for i in order]
    # 8:27:40 AM CDT: the second is 40 seconds old and holds the answer
    young = sw.judge_morning(record, None, raw, ALERT + timedelta(minutes=2, seconds=40), listed, None)
    assert (young["running"], young["overdue"]) == (
        {"id": 8301, "created_at": "2026-09-11T13:27:00Z", "status": "in_progress"}, None)
    # 8:40 AM CDT: both are past the grace, and the newest is named
    late = sw.judge_morning(record, None, raw, ALERT + timedelta(minutes=15), listed, None)
    assert (late["running"], late["overdue"]) == (
        None, {"id": 8301, "created_at": "2026-09-11T13:27:00Z", "status": "in_progress"})


FINISHED_WORDS = (" The run listing shows run 8300 finished (success), created {created}. This watch read main before "
                  "it read the listing: if that run finished in between, its receipt is on main now and not in this "
                  "watch's copy; if it finished earlier, it left main as this watch read it. Read main before acting "
                  "on this.")


@pytest.mark.parametrize("now,created", [
    (ALERT + timedelta(seconds=48), MORNING_SLOT + 3 * SECOND),              # 8:25:48: the slow 8:20 check, 345 s old
    (ALERT + timedelta(minutes=4, seconds=45), ALERT + timedelta(minutes=2, seconds=16)),   # a catch-up, 149 s old
    (POST_WINDOW, MORNING_SLOT + 3 * SECOND),                                # the 9:05 watch: finished long ago
    (ALERT + timedelta(hours=9), MORNING_SLOT + 3 * SECOND),                 # hours later
], ids=["slow-on-time-check", "catch-up-inside-the-grace", "after-the-window", "hours-later"])
def test_a_finished_morning_run_is_named_whatever_its_age_when_main_has_no_receipt_bound_to_the_record(
        record, tmp_path, monkeypatch, now, created):
    """The watch reads main, then the listing. A check whose receipt reaches main between the two is listed
    completed while this watch's copy of main lacks it: the alert is not held, names the run and says to read
    main. The words are true of a run that finished long ago too, so the run's age does not gate them."""
    sent = deliveries(monkeypatch)
    docs = docs_with(tmp_path, record)
    listed = Listing({"morning.yml": [morning_run(created=created)]})
    out = sw.watch(docs, now, github=listed)
    block, sched = out["morning"], out["scheduler"]["morning"]
    assert (block["judgement"], block["alert"], block["key"]) == (sw.NOT_LANDED, True, "morning:not_landed:2026-09-11")
    stamp = created.strftime("%Y-%m-%dT%H:%M:%SZ")
    assert sched["finished"] == {"id": 8300, "created_at": stamp, "conclusion": "success"}
    assert (sched["running"], sched["overdue"]) == (None, None)
    assert block["sentence"].endswith(FINISHED_WORDS.format(created=stamp))
    assert "150 seconds" not in block["sentence"]                             # no age in the words
    main_mail_with(docs, now, tmp_path / "ledger.json", listed)
    (text,) = [text for _, text in sent if "Alert key: morning:not_landed:2026-09-11." in text]
    assert "Read main before acting on this." in text


def test_a_finished_run_is_not_named_when_it_failed_or_when_main_has_the_records_own_receipt(record, tmp_path):
    raw = encode(record)
    now = ALERT + timedelta(seconds=48)
    done = morning_run(created=MORNING_SLOT + 3 * SECOND)
    # a run that ended without its work wrote nothing: it is the scheduler's answer, not this sentence's
    failed = sw.watch(docs_with(tmp_path, record), now,
                      github=Listing({"morning.yml": [morning_run(created=MORNING_SLOT + 3 * SECOND,
                                                                  conclusion="failure")]}))
    assert failed["scheduler"]["morning"]["finished"] is None and "finished (" not in failed["morning"]["sentence"]
    # a receipt bound to this record that says it quoted nothing is that run's own answer: nothing to re-read
    sched = sw.judge_morning(record, None, raw, now, [done], None)
    quoted_nothing = receipt(raw, COLLECT + timedelta(minutes=22), status="inapplicable")
    out = sw.morning(record, raw, quoted_nothing, None, now, orders_raw=None, orders_morning_raw=None,
                     finished=sched["finished"])
    assert out["judgement"] == sw.NOT_LANDED and "it quoted nothing" in out["sentence"]
    assert "The run listing shows" not in out["sentence"]
    # a morning file bound to another publication (yesterday's, as every morning before the check lands) is none
    other = receipt(raw + b" ", COLLECT + timedelta(minutes=22))
    out = sw.morning(record, raw, other, None, now, orders_raw=None, orders_morning_raw=None,
                     finished=sched["finished"])
    assert "bound to another publication" in out["sentence"]
    assert out["sentence"].endswith(FINISHED_WORDS.format(created="2026-09-11T13:20:03Z"))
    # beside a run still going past the grace, both are named: the one that may still write, and the one that did
    stuck = morning_run(created=MORNING_SLOT + 3 * SECOND, id=8299, status="queued", conclusion=None)
    second = morning_run(created=MORNING_SLOT + timedelta(minutes=3))
    out = sw.watch(docs_with(tmp_path, record), now, github=Listing({"morning.yml": [stuck, second]}))
    assert out["scheduler"]["morning"]["overdue"]["id"] == 8299
    assert out["scheduler"]["morning"]["finished"]["id"] == 8300
    assert "run 8299 still queued" in out["morning"]["sentence"]
    assert out["morning"]["sentence"].endswith(FINISHED_WORDS.format(created="2026-09-11T13:23:00Z"))
    # of two that finished, the newest is named
    newest = sw.judge_morning(record, None, raw, now, [morning_run(created=MORNING_SLOT + timedelta(minutes=4), id=1),
                                                       done], None)
    assert newest["finished"]["id"] == 1


# ---------------------------------- a scheduled morning run, as its guard reads it ---
@pytest.fixture
def guard(monkeypatch):
    """``tools/publish_morning.schedule_guard()`` itself, over a page fixture: the collector's own binding refuses a
    fixture, so the record's applicable session is read off its own timing block, as the guard's tests read it."""
    monkeypatch.setattr(morning_module, "bind_record",
                        lambda raw: {"applicable_session": json.loads(raw)["run"]["timing"]["applicable_session"]})
    return publish_morning.schedule_guard


def cron_run(cron: str, created, **fields) -> dict:
    return run(**{"id": 8400, "event": "schedule", "display_title": f"Morning cron {cron}", "created_at": created,
                  **fields})


def fixture_window(path: Path):
    record = json.loads(path.read_bytes())
    window = freshness.morning_window(record)
    return (record, encode(record), window["applicable_session"], sw._instant(window["collection_starts_at"]),
            sw._instant(window["window_cutoff_at"]))


@pytest.mark.parametrize("path", [FULL, EARLY], ids=["daylight-time", "standard-time"])
def test_a_scheduled_morning_run_is_read_as_the_morning_guard_itself_reads_it(guard, path):
    """Every cron of morning.yml and one the guard does not know, created every seven minutes over the three days
    around the session, in each clock season: what the watch reads off the run's title and created_at is what the
    guard answers at that instant."""
    _, raw, session, _, cutoff = fixture_window(path)
    assert sw.MORNING_CRON_PREFIX == "Morning cron " and set(publish_morning.SCHEDULES) == {
        "20 13 * * 1-5", "28 13 * * 1-5", "20 14 * * 1-5", "28 14 * * 1-5"}
    start = datetime.fromisoformat(session).replace(tzinfo=UTC) - timedelta(days=1)
    seen = set()
    for cron in (*publish_morning.SCHEDULES, "0 13 * * 1-5"):
        for minutes in range(0, 3 * 24 * 60, 7):
            created = start + timedelta(minutes=minutes, seconds=13)
            go, reason = guard(raw, "schedule", cron, created)
            target = sw._morning_cron_target(cron_run(cron, created), session, cutoff)
            seen.add(reason)
            if go:
                assert target == session, (cron, created)
            elif reason == "record_for_another_session":
                assert isinstance(target, str) and target != session, (cron, created)
            else:
                # skipped: and for the guard's close reason, and that reason alone, the close job's kind of skip
                assert target is (sw._CLOSES if reason == sw.CLOSE_GUARD_REASON else sw._SKIPPED), (cron, created, reason)
                assert sw.skipped_morning_cron(cron_run(cron, created), session, cutoff)
                assert sw.closing_morning_cron(cron_run(cron, created), session, cutoff) is (
                    reason == sw.CLOSE_GUARD_REASON)
    assert {"scheduled_morning", "inactive_schedule", "entry_window_ended", "scheduled_day_expired",
            "unknown_schedule"} <= seen
    assert ("record_for_another_session" if path is FULL else "not_exchange_session") in seen
    # a dispatch, a rehearsal and an evening cron are no scheduled morning run at all
    for other in (morning_run(), run(event="schedule", display_title="Evening cron 16 22 * * 1-5")):
        assert sw._morning_cron_target(other, session, cutoff) is None
        assert sw.skipped_morning_cron(other, session, cutoff) is False
        assert sw.closing_morning_cron(other, session, cutoff) is False


@pytest.mark.parametrize("path,cron,created,reason", [
    # the other season's pair. In standard time it is due an hour before the active one, so a run of it created 64
    # minutes late is inside the collection window (the finding's case: 8:24:40 AM CST)
    (EARLY, "20 13 * * 1-5", datetime(2024, 11, 29, 14, 24, 40, tzinfo=UTC), "inactive_schedule"),
    (EARLY, "28 13 * * 1-5", datetime(2024, 11, 29, 14, 25, 10, tzinfo=UTC), "inactive_schedule"),
    # in daylight time it is due at 9:20 AM CDT, after the cutoff
    (FULL, "20 14 * * 1-5", datetime(2026, 9, 11, 14, 20, 5, tzinfo=UTC), "inactive_schedule"),
    # the active pair, created late: at the entry cutoff, and hours after it
    (FULL, "20 13 * * 1-5", datetime(2026, 9, 11, 14, 0, tzinfo=UTC), "entry_window_ended"),
    (FULL, "28 13 * * 1-5", datetime(2026, 9, 11, 19, 31, tzinfo=UTC), "entry_window_ended"),
    (EARLY, "20 14 * * 1-5", datetime(2024, 11, 29, 15, 0, tzinfo=UTC), "entry_window_ended"),
    (EARLY, "28 14 * * 1-5", datetime(2024, 11, 29, 20, 31, tzinfo=UTC), "entry_window_ended"),
], ids=["standard-inactive-20", "standard-inactive-28", "daylight-inactive", "daylight-at-the-cutoff",
        "daylight-hours-late", "standard-at-the-cutoff", "standard-hours-late"])
def test_a_morning_cron_its_guard_skips_is_never_in_progress_and_never_the_sessions_run(guard, bound_handoff, tmp_path,
                                                                                      path, cron, created, reason):
    record, raw, session, _, cutoff = fixture_window(path)
    assert guard(raw, "schedule", cron, created) == (False, reason)
    listed = cron_run(cron, created, status="in_progress", conclusion=None)
    now = created + timedelta(seconds=40)
    sched = sw.judge_morning(record, None, raw, now, [listed], None)
    assert (sched["judgement"], sched["runs"], sched["running"], sched["overdue"]) == (sw.NOT_STARTED, [], None, None)
    assert [r["id"] for r in sched["skipped"]] == [8400]
    named = f"run 8400 (Morning cron {cron}, schedule, created {listed['created_at']}, in_progress)"
    made_none = (" The scheduled runs listed there made no morning check: their guard skips a cron that is not the "
                 f"active pair, is not this session's or was created at or after the entry cutoff ({named}).")
    # a cron created at or after the cutoff still runs morning.yml's close job, which writes the go/cancel file:
    # said for that run, and for no other skipped cron
    closes = (" For a cron created at or after the cutoff morning.yml's close job still runs: it writes "
              f"orders-morning.json, checked from a morning receipt on main that ran and no_check otherwise ({named}).")
    assert sched["sentence"].endswith(made_none + (closes if reason == sw.CLOSE_GUARD_REASON else ""))
    assert ("close job" in sched["sentence"]) is (reason == "entry_window_ended")
    assert "no morning's work" not in sched["sentence"]
    docs = docs_with(tmp_path, record, handoff_files=False)
    out = sw.watch(docs, now, github=Listing({"morning.yml": [listed]}))
    assert (out["morning"]["judgement"], out["morning"]["alert"]) == (sw.NOT_LANDED, True)
    assert out["morning"]["key"] == f"morning:not_landed:{session}"
    # beside the dispatcher's own check, which landed nothing: the skipped cron hides nothing of it
    failed = morning_run(created=sw.dispatcher_slot("morning.yml", session), conclusion="failure")
    both = sw.judge_morning(record, None, raw, now, [failed, listed], None)
    assert (both["judgement"], [r["id"] for r in both["runs"]], both["running"]) == (sw.FAILED, [8300], None)


@pytest.mark.parametrize("path,cron,created", [
    (FULL, "20 13 * * 1-5", datetime(2026, 9, 11, 13, 26, tzinfo=UTC)),       # 8:26 AM CDT, six minutes late
    (FULL, "28 13 * * 1-5", datetime(2026, 9, 11, 13, 59, 59, tzinfo=UTC)),   # a second before the cutoff
    (EARLY, "20 14 * * 1-5", datetime(2024, 11, 29, 14, 26, tzinfo=UTC)),     # 8:26 AM CST
    (EARLY, "28 14 * * 1-5", datetime(2024, 11, 29, 14, 59, 59, tzinfo=UTC)),
], ids=["daylight", "daylight-before-the-cutoff", "standard", "standard-before-the-cutoff"])
def test_a_morning_cron_its_guard_runs_for_this_session_is_its_run_and_holds_the_answer_while_young(guard, path, cron,
                                                                                                  created):
    record, raw, session, _, cutoff = fixture_window(path)
    assert guard(raw, "schedule", cron, created) == (True, "scheduled_morning")
    listed = cron_run(cron, created, status="in_progress", conclusion=None)
    now = min(created + timedelta(seconds=80), cutoff - SECOND)
    sched = sw.judge_morning(record, None, raw, now, [listed], None)
    assert [r["id"] for r in sched["runs"]] == [8400] and sched["skipped"] == []
    assert sched["running"] == {"id": 8400, "created_at": listed["created_at"], "status": "in_progress"}
    assert sched["judgement"] == sw.STARTED_LATE                  # a cron is no dispatch in the dispatcher's slot
    out = sw.morning(record, raw, None, "absent", now, orders_raw=None, orders_morning_raw=None,
                     running=sched["running"])
    assert out["judgement"] == sw.IN_PROGRESS
    # a run GitHub lists under another event or a title no guard reads is a run of the day, and holds nothing
    odd = run(id=8401, event="push", display_title="Morning observation (best effort)", created_at=created,
              status="in_progress", conclusion=None)
    sched = sw.judge_morning(record, None, raw, now, [odd], None)
    assert ([r["id"] for r in sched["runs"]], sched["running"]) == ([8401], None)
    assert sched["overdue"] == {"id": 8401, "created_at": odd["created_at"], "status": "in_progress"}


def test_a_morning_cron_its_guard_runs_for_another_session_is_that_sessions(guard, record):
    """Monday's own cron, created on time on Monday, listed while main still carries the record whose plans were
    for Friday: the guard refuses it this record (record_for_another_session). It is Monday's run: no run of
    Friday's morning, and no skipped cron of Friday's either."""
    raw = encode(record)
    created = datetime(2026, 9, 14, 13, 21, tzinfo=UTC)
    monday = cron_run("20 13 * * 1-5", created, status="in_progress", conclusion=None)
    assert guard(raw, "schedule", "20 13 * * 1-5", created) == (False, "record_for_another_session")
    assert sw._morning_cron_target(monday, "2026-09-11", CUTOFF) == "2026-09-14"
    sched = sw.judge_morning(record, None, raw, created + timedelta(seconds=40), [monday], None)
    assert (sched["judgement"], sched["runs"], sched["skipped"], sched["running"]) == (sw.NOT_STARTED, [], [], None)
    assert "made no morning check" not in sched["sentence"]
    # a cron its guard skips on another day (Monday's run of the other season's pair) is no skipped cron of
    # Friday's morning either
    other_pair = cron_run("20 14 * * 1-5", datetime(2026, 9, 14, 14, 21, tzinfo=UTC))
    assert guard(raw, "schedule", "20 14 * * 1-5", datetime(2026, 9, 14, 14, 21, tzinfo=UTC)) == (
        False, "inactive_schedule")
    sched = sw.judge_morning(record, None, raw, datetime(2026, 9, 14, 14, 22, tzinfo=UTC), [other_pair], None)
    assert (sched["judgement"], sched["runs"], sched["skipped"]) == (sw.NOT_STARTED, [], [])
    assert "made no morning check" not in sched["sentence"]


def test_a_slot_dispatch_that_never_left_the_queue_clears_no_standing_key_at_either_watch(record, tmp_path,
                                                                                         monkeypatch, capsys):
    """The standing key was mailed two days earlier. The dispatcher's 8:20 AM CT check is queued at the 8:25:40
    watch and still queued at 9:05:40: the first says it started on time and the second that it failed, and
    neither clears the key in the ledger. The same morning with the check finished clears it at 8:25:40."""
    deliveries(monkeypatch)
    docs = docs_with(tmp_path, record)
    key = "scheduler:morning:started_late"
    mailed = (PRE_OPEN - timedelta(days=2)).isoformat()

    def ledger_after(runs, *clocks):
        ledger = tmp_path / f"ledger-{len(list(tmp_path.glob('ledger-*')))}.json"
        ledger.write_text(json.dumps({"version": sw.LEDGER_VERSION, "sent": {key: mailed}, "cleared": {},
                                      "failing_since": {}, "failed_at": {}, "failures": {}}))
        said = []
        for clock_ in clocks:
            out = sw.watch(docs, clock_, github=Listing({"morning.yml": runs}))
            said.append((out["scheduler"]["morning"]["judgement"], key in out["clears"]))
            main_mail_with(docs, clock_, ledger, Listing({"morning.yml": runs}))
        return said, json.loads(ledger.read_text())
    queued = [morning_run(created=MORNING_SLOT + 3 * SECOND, status="queued", conclusion=None)]
    said, held = ledger_after(queued, PRE_OPEN, POST_WINDOW)
    assert said == [(sw.ON_TIME, False), (sw.FAILED, False)]
    assert held["cleared"] == {} and held["sent"][key] == mailed
    assert f"Cleared: {key}" not in capsys.readouterr().err
    # the control: the same dispatch finished with its work clears the key at the pre-open watch
    said, held = ledger_after([morning_run(created=MORNING_SLOT + 3 * SECOND)], PRE_OPEN)
    assert said == [(sw.ON_TIME, True)] and held["cleared"] == {key: PRE_OPEN.isoformat()}
    assert f"Cleared: {key}; its next return is mailed at once." in capsys.readouterr().err


def test_what_the_watch_says_of_a_cron_after_the_cutoff_is_what_morning_ymls_close_job_does(guard, record):
    """A morning cron created after the entry cutoff makes no check, and morning.yml's ``close`` job runs for it
    and writes orders-morning.json. The watch's words are held to the workflow's own condition and command, and to
    the guard's own reason."""
    raw = encode(record)
    created = datetime(2026, 9, 11, 17, 40, tzinfo=UTC)                       # 12:40 PM CDT
    assert guard(raw, "schedule", "20 13 * * 1-5", created) == (False, sw.CLOSE_GUARD_REASON)
    workflow = yaml.safe_load((Path(sw.__file__).parents[1] / ".github" / "workflows" / "morning.yml").read_text())
    close = workflow["jobs"]["close"]
    condition = " ".join(close["if"].split())
    assert condition == ("github.ref == 'refs/heads/main' && github.event_name == 'schedule' && "
                         f"needs.collect.outputs.guard_reason == '{sw.CLOSE_GUARD_REASON}'")
    commands = [step["run"] for step in close["steps"] if "run" in step]
    assert "python -m tools.publish_morning orders --window-closed" in commands
    # the job's own command over the evening's pending file: no check ran, so it writes no_check
    derived = json.loads(publish_morning.derive_orders_morning(raw, orders_for(raw), None))
    assert (derived["status"], derived["cancel_all_reason"]) == (orders.NO_CHECK, "no_morning_check")
    late = cron_run("20 13 * * 1-5", created)
    other_pair = cron_run("20 14 * * 1-5", datetime(2026, 9, 11, 18, 20, tzinfo=UTC), id=8401)
    assert sw.closing_morning_cron(late, "2026-09-11", CUTOFF) and not sw.closing_morning_cron(
        other_pair, "2026-09-11", CUTOFF)
    sched = sw.judge_morning(record, None, raw, datetime(2026, 9, 11, 18, 30, tzinfo=UTC), [late, other_pair], None)
    assert (sched["judgement"], [r["id"] for r in sched["skipped"]]) == (sw.NOT_STARTED, [8400, 8401])
    assert "made no morning check" in sched["sentence"] and "no morning's work" not in sched["sentence"]
    # the close job is said of the cron created after the cutoff alone, never of the other season's pair
    assert sched["sentence"].endswith(
        f" {sw.CLOSE_WORDS} (run 8400 (Morning cron 20 13 * * 1-5, schedule, created 2026-09-11T17:40:00Z, success)).")
    assert sw.CLOSE_WORDS == ("For a cron created at or after the cutoff morning.yml's close job still runs: it "
                              "writes orders-morning.json, checked from a morning receipt on main that ran and "
                              "no_check otherwise")


def test_a_morning_whose_orders_are_an_earlier_versions_says_so_and_points_at_the_version_not_the_run(
        record, tmp_path, monkeypatch, bound_handoff):
    """25 November 2026, over the real files: the check landed, orders.json had been written under an earlier
    version of the handoff's rules, and the go/cancel file said no_check for that reason. The alert carries the
    file's own reason, and its hint says what the reason means: nothing in morning.yml's run is at fault."""
    sent = deliveries(monkeypatch)
    raw = encode(record)
    seen = receipt(raw, COLLECT + timedelta(minutes=22), observation_run_id=8300)
    docs = docs_with(tmp_path, record, seen)
    files = _broken(raw, seen, "earlier_orders")
    (docs / orders.FILE).write_bytes(files["orders_raw"])
    (docs / orders.MORNING_FILE).write_bytes(files["orders_morning_raw"])
    listing = Listing({"morning.yml": [morning_run(created=MORNING_SLOT + 3 * SECOND)]})
    out = sw.watch(docs, PRE_OPEN, github=listing)["morning"]
    assert (out["judgement"], out["key"], out["orders_morning_reason"]) == (
        sw.NOT_CHECKED, "morning:not_checked:2026-09-11", "orders_earlier_version")
    assert out["sentence"].endswith(
        "but by 2026-09-11T08:25:00-05:00 orders-morning.json says no_check (orders_earlier_version): orders.json "
        "was written under an earlier version of the handoff's rules, so no morning check is applied to it; the "
        "record published 1 ticket.")
    assert out["action"] == sw.NOT_CHECKED_HINTS["orders_earlier_version"] != sw.NOT_CHECKED_HINT
    main_mail_with(docs, PRE_OPEN, tmp_path / "ledger.json", listing)
    (text,) = [text for _, text in sent if "Alert key: morning:not_checked:2026-09-11." in text]
    assert html.escape("nothing in morning.yml's run is at fault") in text


def test_an_in_progress_run_that_later_fails_is_flagged_by_the_next_watch(record, tmp_path, monkeypatch):
    """8:27 AM CDT: in progress, nothing mailed. The 9:05 AM CDT watch: the run ended failed and no receipt
    landed: the morning's alert is mailed then, once, with the scheduler's reason beside it."""
    sent = deliveries(monkeypatch)
    docs, ledger = docs_with(tmp_path, record), tmp_path / "ledger.json"
    early = ALERT + timedelta(minutes=2, seconds=20)
    main_mail_with(docs, early, ledger, Listing({"morning.yml": [morning_run(status="in_progress", conclusion=None)]}))
    assert not [text for _, text in sent if "Alert key: morning:not_landed:2026-09-11." in text]
    failed = Listing({"morning.yml": [morning_run(conclusion="failure")]})
    out = sw.watch(docs, WATCH_SLOT, github=failed)
    assert out["morning"]["judgement"] == sw.NOT_LANDED and out["scheduler"]["morning"]["judgement"] == sw.FAILED
    (alert,) = [a for a in out["alerts"] if a["key"] == "morning:not_landed:2026-09-11"]
    assert "ended without its work" in alert["detail"]
    for clock_ in (WATCH_SLOT, WATCH_SLOT + timedelta(minutes=5)):
        main_mail_with(docs, clock_, ledger, failed)
    assert sum("Alert key: morning:not_landed:2026-09-11." in text for _, text in sent) == 1


def test_the_morning_sentences_say_the_dispatcher_starts_the_check_once_it_is_deployed(record):
    raw = encode(record)
    early = sw.morning(record, raw, None, "absent", ALERT - SECOND, orders_raw=None, orders_morning_raw=None)
    assert early["judgement"] == sw.NOT_DUE
    assert early["sentence"] == ("A morning check for 2026-09-11 is judged from 2026-09-11T08:25:00-05:00, and this "
                                 "watch's clock is before that; the on-time dispatcher, once it is deployed, starts "
                                 "the check at 2026-09-11T08:20:00-05:00.")
    assert "is started at" not in early["sentence"]
    none = sw.judge_morning(record, None, raw, ALERT, [], None)
    assert none["sentence"].endswith("the on-time dispatcher, once it is deployed, starts it at "
                                     "2026-09-11T08:20:00-05:00.")
    assert "the dispatcher starts it at" not in none["sentence"]


def test_a_morning_dispatch_in_its_slot_that_ended_without_its_work_is_not_on_time(record):
    raw = encode(record)
    failed = morning_run(created=MORNING_SLOT, conclusion="failure")
    later = morning_run(created=CUTOFF - SECOND, id=8301, event="schedule",
                        display_title="Morning cron 20 13 * * 1-5")
    out = sw.judge_morning(record, None, raw, CUTOFF, [failed, later], None)
    assert (out["judgement"], out["key"], out["on_time_run"]) == (sw.STARTED_LATE, "scheduler:morning:started_late",
                                                                  None)
    assert out["action"] == sw.MORNING_UNFINISHED_HINT
    assert "not started by a dispatch that did its work in its slot's due window" in out["sentence"]
    assert "the dispatch in its slot ended without its work: run 8300" in out["sentence"]
    out = sw.judge_morning(record, None, raw, CUTOFF, [later], None)
    assert out["action"] == sw.SCHEDULER_HINT and "that did its work" not in out["sentence"]


# --------------------------------------------- the listing's debounce ---
LISTING_ALERT = "Alert key: scheduler:listing:unreadable."
QUIET_AT = CUTOFF + timedelta(hours=1)          # a check landed and bound, nothing else to flag


def quiet_docs(tmp_path, record) -> Path:
    raw = encode(record)
    return docs_with(tmp_path, record, receipt(raw, COLLECT + timedelta(minutes=22)))


def failing() -> Listing:
    return Listing(raises=ds.HTTPFailure(502, "listing"))


def listing_mails(sent) -> int:
    return sum(LISTING_ALERT in text for _, text in sent)


def test_the_debounce_constants_are_two_runs_in_a_row_and_a_day():
    assert sw.LISTING_FAILURES_IN_A_ROW == 2 and sw.LISTING_CLEAR_HOURS == 24
    assert sw.DEBOUNCED == (sw.LISTING_KEY,) == ("scheduler:listing:unreadable",)


def test_a_single_transient_listing_failure_mails_nothing_and_the_ledger_records_it(record, tmp_path, monkeypatch,
                                                                                  capsys):
    sent = deliveries(monkeypatch)
    docs, ledger, output = quiet_docs(tmp_path, record), tmp_path / "ledger.json", tmp_path / "output"
    import unittest.mock
    with unittest.mock.patch.object(sw, "github_from", lambda env: failing()):
        assert main_mail(docs, QUIET_AT, ledger, env={"GITHUB_OUTPUT": str(output)}) == sw.EXIT_OK
    assert sent == [] and listing_mails(sent) == 0
    told = outputs(output)
    assert told["alerts"] == "" and told["ledger"] == "written" and told["finished"] == "true"
    held = json.loads(ledger.read_text())
    assert held["failing_since"] == {sw.LISTING_KEY: QUIET_AT.isoformat()} and held["sent"] == {}
    assert held["failed_at"] == {sw.LISTING_KEY: QUIET_AT.isoformat()} and held["failures"] == {sw.LISTING_KEY: 1}
    assert "It is the first watch run in a row whose listing failed" in capsys.readouterr().out
    # the next run reads it: the run of failures is over, and nothing was ever mailed
    assert main_mail_with(docs, QUIET_AT + timedelta(minutes=45), ledger, Listing()) in (sw.EXIT_OK, sw.EXIT_ALERT)
    held = json.loads(ledger.read_text())
    assert listing_mails(sent) == 0 and held["failing_since"] == {} == held["failures"]


def test_two_listing_failures_in_a_row_mail_once_and_a_third_is_a_repeat(record, tmp_path, monkeypatch):
    sent = deliveries(monkeypatch)
    docs, ledger = quiet_docs(tmp_path, record), tmp_path / "ledger.json"
    for n in range(3):
        main_mail_with(docs, QUIET_AT + timedelta(minutes=45 * n), ledger, failing())
        assert listing_mails(sent) == (0 if n == 0 else 1), n
    out = sw.watch(docs, QUIET_AT + timedelta(minutes=45), github=failing(),
                   ledger=sw.read_ledger(ledger, QUIET_AT + timedelta(minutes=45)))
    assert out["exit_code"] == sw.EXIT_ALERT and [a["key"] for a in out["alerts"]] == [sw.LISTING_KEY]
    assert out["scheduler"]["listing_answer"]["sentence"].endswith(
        f" Every watch run's listing has failed since {QUIET_AT.isoformat()}: 4 runs in a row.")
    assert json.loads(ledger.read_text())["failures"] == {sw.LISTING_KEY: 3}


def test_failures_alternating_with_reads_for_a_day_mail_at_most_once(record, tmp_path, monkeypatch):
    """The finding's own case: HTTP 502 on every other watch run, ten runs a day for a day and a half."""
    sent = deliveries(monkeypatch)
    docs, ledger = quiet_docs(tmp_path, record), tmp_path / "ledger.json"
    for n in range(16):
        main_mail_with(docs, QUIET_AT + timedelta(minutes=144 * n), ledger, failing() if n % 2 == 0 else Listing())
    assert listing_mails(sent) <= 1


def test_a_day_of_reads_clears_it_and_less_than_a_day_does_not(record, tmp_path, monkeypatch):
    sent = deliveries(monkeypatch)
    docs, ledger = quiet_docs(tmp_path, record), tmp_path / "ledger.json"
    t = QUIET_AT
    main_mail_with(docs, t, ledger, failing())
    main_mail_with(docs, t + timedelta(minutes=30), ledger, failing())               # the second in a row: mailed
    assert listing_mails(sent) == 1
    last_failure = t + timedelta(minutes=30)
    # reads for less than a day after the last failure record no clear
    main_mail_with(docs, last_failure + timedelta(hours=sw.LISTING_CLEAR_HOURS) - SECOND, ledger, Listing())
    assert sw.LISTING_KEY not in json.loads(ledger.read_text())["cleared"]
    main_mail_with(docs, last_failure + timedelta(hours=sw.LISTING_CLEAR_HOURS, minutes=1), ledger, failing())
    main_mail_with(docs, last_failure + timedelta(hours=sw.LISTING_CLEAR_HOURS, minutes=2), ledger, failing())
    assert listing_mails(sent) == 1                                                # still the same condition
    # a full day of reads after that clears it
    again = last_failure + timedelta(hours=sw.LISTING_CLEAR_HOURS, minutes=2)
    main_mail_with(docs, again + timedelta(hours=sw.LISTING_CLEAR_HOURS), ledger, Listing())
    held = json.loads(ledger.read_text())
    assert held["cleared"] == {sw.LISTING_KEY: (again + timedelta(hours=sw.LISTING_CLEAR_HOURS)).isoformat()}
    assert held["failed_at"] == {}                # a last failure a day old holds back no clear, and is not kept
    # its return, two failures in a row, is mailed at once
    back = again + timedelta(hours=sw.LISTING_CLEAR_HOURS, minutes=30)
    main_mail_with(docs, back, ledger, failing())
    assert listing_mails(sent) == 1
    main_mail_with(docs, back + timedelta(minutes=30), ledger, failing())
    assert listing_mails(sent) == 2


@pytest.mark.parametrize("in_a_row", [2, 3, 4])
def test_the_listing_is_raised_at_the_count_the_constant_names(record, tmp_path, monkeypatch, capsys, in_a_row):
    """The rule reads LISTING_FAILURES_IN_A_ROW: driven to 3 or 4, the alert is held one run or two runs longer,
    each held run says which in a row it is, and the ledger counts them."""
    monkeypatch.setattr(sw, "LISTING_FAILURES_IN_A_ROW", in_a_row)
    sent = deliveries(monkeypatch)
    docs, ledger = quiet_docs(tmp_path, record), tmp_path / "ledger.json"
    for n in range(1, in_a_row + 2):
        capsys.readouterr()
        main_mail_with(docs, QUIET_AT + timedelta(minutes=45 * n), ledger, failing())
        printed = capsys.readouterr().out
        assert listing_mails(sent) == (0 if n < in_a_row else 1), n
        assert json.loads(ledger.read_text())["failures"] == {sw.LISTING_KEY: n}
        which = "the first watch run" if n == 1 else f"watch run {n}"
        assert (f"It is {which} in a row whose listing failed: it is raised only when {in_a_row} runs in a row "
                "fail, and nothing is mailed for it now." in printed) == (n < in_a_row), n
        assert (f": {n} runs in a row." in printed) == (n >= in_a_row), n
    # a read forgets the count: the next failure is the first again
    main_mail_with(docs, QUIET_AT + timedelta(hours=10), ledger, Listing())
    held = json.loads(ledger.read_text())
    assert held["failures"] == {} == held["failing_since"]
    main_mail_with(docs, QUIET_AT + timedelta(hours=11), ledger, failing())
    assert json.loads(ledger.read_text())["failures"] == {sw.LISTING_KEY: 1} and listing_mails(sent) == 1


def test_a_week_of_continuous_listing_failure_is_one_run_of_failures_repeated_on_its_day(record, tmp_path, monkeypatch,
                                                                                       capsys):
    """Every watch run's listing fails, every six hours for nine days: the first is held, the second mailed, and
    the weekly repeat goes out REPEAT_DAYS after that mail to the run, never a run late. No run after the first
    says it is the first in a row, and the count and where it began are never forgotten by age."""
    sent = deliveries(monkeypatch)
    docs, ledger = quiet_docs(tmp_path, record), tmp_path / "ledger.json"
    start, step = QUIET_AT, timedelta(hours=6)
    mailed_at, first_said = [], []
    runs = 9 * 4
    for n in range(runs):
        capsys.readouterr()
        before = listing_mails(sent)
        main_mail_with(docs, start + n * step, ledger, failing())
        if "the first watch run in a row whose listing failed" in capsys.readouterr().out:
            first_said.append(n)
        if listing_mails(sent) > before:
            mailed_at.append(n)
        held = json.loads(ledger.read_text())
        assert held["failing_since"] == {sw.LISTING_KEY: start.isoformat()}, n
        assert held["failures"] == {sw.LISTING_KEY: n + 1}, n
    assert first_said == [0]
    week = int(timedelta(days=sw.REPEAT_DAYS) / step)
    assert mailed_at == [1, 1 + week] and 1 + week < runs
    # the first read after it forgets both
    main_mail_with(docs, start + runs * step, ledger, Listing())
    held = json.loads(ledger.read_text())
    assert held["failing_since"] == {} == held["failures"]


def test_a_count_the_ledger_cannot_read_is_dropped_alone_and_a_dated_run_counts_one(record, tmp_path, monkeypatch,
                                                                                  capsys):
    """A failures entry that is not a whole number of one or more is dropped and named, the rest read; the run of
    failures the ledger still dates then counts as one run before this one, so the listing is raised."""
    sent = deliveries(monkeypatch)
    docs, ledger = quiet_docs(tmp_path, record), tmp_path / "ledger.json"
    main_mail_with(docs, QUIET_AT, ledger, failing())
    for bad in (0, -1, True, 1.5, "2", None):
        value = json.loads(ledger.read_text())
        value["failures"] = {sw.LISTING_KEY: bad}
        ledger.write_text(json.dumps(value))
        held = sw.read_ledger(ledger, QUIET_AT + timedelta(minutes=1))
        assert held["failures"] == {} and held["failing_since"] == {sw.LISTING_KEY: QUIET_AT}, bad
        assert held["notes"] == ["The ledger's failures entry \"scheduler:listing:unreadable\" was dropped: its count "
                                 "cannot be read. The rest of the ledger was read."], bad
    value["failures"] = {"not a key": 2}
    ledger.write_text(json.dumps(value))
    assert "its key is not one this watch writes" in sw.read_ledger(ledger, QUIET_AT + timedelta(minutes=1))["notes"][0]
    value["failures"] = {}
    ledger.write_text(json.dumps(value))
    main_mail_with(docs, QUIET_AT + timedelta(minutes=45), ledger, failing())
    assert listing_mails(sent) == 1 and json.loads(ledger.read_text())["failures"] == {sw.LISTING_KEY: 2}
    # a ledger of the shape before the count is not this watch's: refused whole, and the count starts over
    value.pop("failures")
    ledger.write_text(json.dumps(value))
    held = sw.read_ledger(ledger, QUIET_AT + timedelta(hours=1))
    assert held["failing_since"] == {} and "not of the version and shape this watch writes" in held["notes"][0]


def test_the_cleared_line_and_the_hints_say_when_the_listing_key_returns(record, tmp_path, monkeypatch, capsys):
    """F, F, a read a day later, F, F: the read clears the key, and its return is held one run, as its cleared line
    says: 'at once' is said of the other standing keys only."""
    sent = deliveries(monkeypatch)
    docs, ledger = quiet_docs(tmp_path, record), tmp_path / "ledger.json"
    t = QUIET_AT
    for minutes in (0, 30):
        main_mail_with(docs, t + timedelta(minutes=minutes), ledger, failing())
    assert listing_mails(sent) == 1
    capsys.readouterr()
    cleared_at = t + timedelta(minutes=30, hours=sw.LISTING_CLEAR_HOURS)
    main_mail_with(docs, cleared_at, ledger, Listing())
    assert (f"Cleared: {sw.LISTING_KEY}; its next return is mailed when {sw.LISTING_FAILURES_IN_A_ROW} watch runs in "
            "a row fail again.") in capsys.readouterr().err
    main_mail_with(docs, cleared_at + timedelta(hours=1), ledger, failing())
    assert listing_mails(sent) == 1                                   # the first failure after the clear: held
    main_mail_with(docs, cleared_at + timedelta(hours=2), ledger, failing())
    assert listing_mails(sent) == 2
    # the other standing keys' line, and the words every message carries
    out = {"mailed": [], "dropped": [], "failed": [], "cleared": ["scheduler:watch:not_started", sw.LISTING_KEY],
           "attempts": 0, "ledger_error": None, "asked": False}
    assert sw.outcome_lines(out) == [
        "Cleared: scheduler:watch:not_started; its next return is mailed at once.",
        f"Cleared: {sw.LISTING_KEY}; its next return is mailed when 2 watch runs in a row fail again."]
    assert "at once when it returns after clearing" in sw.STANDING and sw.STANDING in sw.SCHEDULER_HINT
    assert sw.STANDING not in sw.LISTING_HINT and "at once" not in sw.LISTING_HINT
    assert sw.LISTING_HINT.endswith(
        "This is mailed once, again after 7 days while it stands, and, when it returns after clearing, once 2 watch "
        "runs in a row fail again.")
    assert sw.LEDGER_SENTENCE == (
        "With its ledger the watch mails a key once, again only after 7 days while it stands, and at once when a "
        "standing condition returns after clearing (the run listing's, once 2 watch runs in a row fail again).")
    assert html.escape(sw.LEDGER_SENTENCE) in sent[-1][1]


def test_without_a_ledger_a_listing_failure_is_raised_at_once(record, tmp_path):
    out = sw.watch(quiet_docs(tmp_path, record), QUIET_AT, github=failing())
    assert [a["key"] for a in out["alerts"]] == [sw.LISTING_KEY] and out["exit_code"] == sw.EXIT_ALERT
    assert out["ledger_updates"] == {"failing_since": {}, "failed_at": {sw.LISTING_KEY: QUIET_AT.isoformat()},
                                     "failures": {}}


def test_a_listing_not_asked_neither_breaks_nor_extends_the_run_of_failures(record, tmp_path):
    held = sw._empty_ledger()
    held["failing_since"][sw.LISTING_KEY] = QUIET_AT
    held["failures"][sw.LISTING_KEY] = 1
    nothing = {"failing_since": {}, "failed_at": {}, "failures": {}}
    answer = {"listing": sw.LISTING_NOT_ASKED, "sentence": "x", "alert": False, "key": None}
    assert sw.debounce(answer, held, QUIET_AT + timedelta(hours=1)) == nothing
    unknown = {"listing": sw.UNKNOWN, "sentence": "x", "alert": False, "key": None}
    assert sw.debounce(unknown, held, QUIET_AT + timedelta(hours=1)) == nothing


def test_a_run_without_mail_records_the_listing_failure_all_the_same(record, tmp_path):
    docs, ledger, output = quiet_docs(tmp_path, record), tmp_path / "ledger.json", tmp_path / "output"
    import unittest.mock
    with unittest.mock.patch.object(sw, "github_from", lambda env: failing()):
        code = sw.main(["--docs", str(docs), "--now", QUIET_AT.isoformat(), "--ledger", str(ledger)],
                       env={"GITHUB_OUTPUT": str(output)})
    assert code == sw.EXIT_OK and json.loads(ledger.read_text())["failing_since"] == {
        sw.LISTING_KEY: QUIET_AT.isoformat()}
    assert outputs(output) == {"exit_code": "0", "alerts": "", "mail": "not_asked", "ledger": "written",
                               "finished": "true"}


# -------------------------------------------------- the ledger's own writes ---
def test_a_ledger_that_cannot_be_written_makes_the_run_not_finish(record, tmp_path, monkeypatch, capsys):
    """The ledger's path under a regular file: the message goes out, the ledger cannot keep it, and the next run
    would mail it again. The run says so and does not finish."""
    sent = deliveries(monkeypatch)
    docs, blocker, output = docs_with(tmp_path, record), tmp_path / "blocker", tmp_path / "output"
    blocker.write_text("a file, not a directory")
    ledger = blocker / "ledger.json"
    code = main_mail(docs, LIMIT - timedelta(hours=2), ledger, env={"GITHUB_OUTPUT": str(output)})
    assert code == sw.EXIT_UNFINISHED and len(sent) == 1
    told = outputs(output)
    assert told["ledger"] == "failed" and told["exit_code"] == str(sw.EXIT_UNFINISHED) and "finished" not in told
    err = capsys.readouterr().err
    assert "The ledger could not be written (" in err and "This run did not finish." in err
    # without mail, a ledger the run changed and could not write is the same
    output.unlink()
    (tmp_path / "q").mkdir()
    import unittest.mock
    with unittest.mock.patch.object(sw, "github_from", lambda env: failing()):
        code = sw.main(["--docs", str(quiet_docs(tmp_path / "q", record)), "--now", QUIET_AT.isoformat(),
                        "--ledger", str(ledger)], env={"GITHUB_OUTPUT": str(output)})
    assert code == sw.EXIT_UNFINISHED and outputs(output)["ledger"] == "failed" and "finished" not in outputs(output)
    # a run that has nothing to write does not touch it and finishes
    output.unlink()
    assert main_mail(docs, LIMIT - timedelta(hours=2) + timedelta(minutes=1), tmp_path / "fine.json",
                     env={"GITHUB_OUTPUT": str(output)}) == sw.EXIT_ALERT


def test_an_unreadable_record_whose_ledger_cannot_be_written_does_not_finish(tmp_path, monkeypatch):
    deliveries(monkeypatch)
    docs, blocker, output = tmp_path / "docs", tmp_path / "blocker", tmp_path / "output"
    docs.mkdir()
    (docs / sw.DATA_FILE).write_text("{truncated")
    blocker.write_text("x")
    code = main_mail(docs, datetime(2026, 9, 14, 11, 30, tzinfo=UTC), blocker / "ledger.json",
                     env={"GITHUB_OUTPUT": str(output)})
    assert code == sw.EXIT_UNFINISHED and outputs(output)["ledger"] == "failed" and "finished" not in outputs(output)


def every_key_the_watch_writes(sha: str) -> list[str]:
    """One key of every family and word the watch can write, each scope in the forms it can take."""
    keys = [f"{family}:{word}:{scope}" for (family, word) in sw.SUBJECTS if not family.startswith("scheduler:")
            for scope in ("2026-09-11", sha)]
    keys += [f"{name}:{word}" for (name, word) in sw.SUBJECTS if name.startswith("scheduler:")]
    keys += [f"record:unreadable:{sha}", "record:unreadable:absent", f"record:unknown:{sha}"]
    return keys


def test_every_key_the_watch_writes_is_read_back_from_its_ledger(tmp_path, monkeypatch):
    """A round trip over every key family the watch can write, record:unknown among them: each one sent, cleared
    and debounced is in the ledger the next run reads, and nothing of it is dropped."""
    deliveries(monkeypatch)
    sha = "ab" * 32
    keys = every_key_the_watch_writes(sha)
    assert len(keys) == len(set(keys)) == 2 * 7 + 4 + 3
    now = datetime(2026, 9, 14, 11, 30, tzinfo=UTC)
    ledger = tmp_path / "ledger.json"
    out = sw.send([sw._alert(key, "words", None) for key in keys], now, ledger)
    assert sorted(out["mailed"]) == sorted(keys) and out["refused_keys"] == []
    sw.send([], now + timedelta(minutes=1), ledger, cleared=[k for k in keys if k.startswith("scheduler:")],
            updates={"failing_since": {sw.LISTING_KEY: (now + timedelta(minutes=1)).isoformat()},
                     "failed_at": {sw.LISTING_KEY: (now + timedelta(minutes=1)).isoformat()},
                     "failures": {sw.LISTING_KEY: 2}})
    held = sw.read_ledger(ledger, now + timedelta(minutes=2))
    assert held["notes"] == [] and sorted(held["sent"]) == sorted(keys)
    assert sorted(held["cleared"]) == sorted(k for k in keys if k.startswith("scheduler:"))
    assert list(held["failing_since"]) == list(held["failed_at"]) == [sw.LISTING_KEY]
    assert held["failures"] == {sw.LISTING_KEY: 2}


def test_a_session_named_in_another_form_is_keyed_in_the_form_the_ledger_reads(record, tmp_path, monkeypatch):
    """A record whose session the calendar names as 20260910 (which date.fromisoformat reads) is keyed as
    2026-09-10, and one named in no date form by its record's SHA-256: each read back, so a repeat is dropped."""
    sent = deliveries(monkeypatch)
    sha = "cd" * 32
    assert sw.canonical_key("handoff:unbound:20260910", sha) == "handoff:unbound:2026-09-10"
    assert sw.canonical_key("evening:not_published:the eleventh", sha) == f"evening:not_published:{sha}"
    assert sw.canonical_key("evening:not_published:2026-09-11", sha) == "evening:not_published:2026-09-11"
    assert sw.canonical_key("scheduler:watch:not_started", sha) == "scheduler:watch:not_started"
    odd = copy.deepcopy(record)
    odd["run"]["session"] = "20260910"
    odd["run"].pop("expected_session", None)
    assert freshness.covers_through(odd) == "20260910"
    docs, ledger = docs_with(tmp_path, odd, handoff_files=False), tmp_path / "ledger.json"
    first = sw.watch(docs, ALERT - SECOND)
    keys = [a["key"] for a in first["alerts"]]
    assert "handoff:unbound:2026-09-10" in keys and first["handoff"]["key"] == "handoff:unbound:2026-09-10"
    assert all(sw.KEY_PATTERN.fullmatch(key) for key in keys), keys
    main_mail(docs, ALERT - timedelta(minutes=2), ledger)
    main_mail(docs, ALERT - SECOND, ledger)
    assert len(sent) == 1
    assert sorted(sw.read_ledger(ledger, ALERT)["sent"]) == sorted(keys)


def test_the_writer_never_writes_a_key_the_reader_refuses_and_names_it(tmp_path, monkeypatch, capsys):
    deliveries(monkeypatch)
    now = datetime(2026, 9, 14, 11, 30, tzinfo=UTC)
    ledger = tmp_path / "ledger.json"
    bad = {"key": "handoff:unbound:not a date", "subject": "SpicyStock watch: x", "sentence": "x", "action": None,
           "detail": None, "standing": False, "scope": "x"}
    out = sw.send([bad, sw._alert("scheduler:watch:not_started", "w", None)], now, ledger)
    assert out["refused_keys"] == ["handoff:unbound:not a date"]
    assert json.loads(ledger.read_text())["sent"] == {"scheduler:watch:not_started": now.isoformat()}
    assert 'Not written to the ledger: "handoff:unbound:not a date" is not a key it reads' in \
        "\n".join(sw.outcome_lines(out))


# ------------------------------------------- the evening, two sessions behind ---
def test_an_on_time_start_of_the_newest_session_is_no_9_45_pm_rule_for_the_first_missed_one(record, tmp_path):
    """The record covers the 10th; at 9:46 PM EDT on Monday the 14th, the 11th is missing and the 14th was started
    on time by a dispatch in its first slot. That start is the 14th's: the 9:45 PM rule is not applied to the
    11th, and the result says so in its published_by field."""
    docs = docs_with(tmp_path, record)
    now = datetime(2026, 9, 15, 1, 46, tzinfo=UTC)
    fourteenth = Listing({"evening.yml": [run(event="workflow_dispatch", display_title=sw.EVENING_DISPATCH_TITLE,
                                              created_at=datetime(2026, 9, 14, 22, 21, tzinfo=UTC))]})
    out = sw.watch(docs, now, github=fourteenth)
    assert out["scheduler"]["evening"]["session"] == "2026-09-14" != out["evening"]["next_session"] == "2026-09-11"
    assert out["scheduler"]["evening"]["judgement"] == sw.ON_TIME
    assert out["evening"]["judgement"] == sw.MISSING and out["evening"]["published_by"] is None


# ------------------------------------- the owner's inbox with no dispatcher ---
def test_a_night_not_started_raises_its_own_alert_only_while_the_dispatcher_is_in_use(record):
    """With no dispatcher deployed GitHub's own cron starts every evening hours late, so "no evening run by
    6:50 PM ET" is every night: it is said, and raises no alert of its own. With one of the dispatcher's evening
    starts in the listing of the last three days the same night is an alert, and names what it saw."""
    quiet = sw.judge_evening(record, STARTED_BY, [], None)
    assert (quiet["judgement"], quiet["alert"], quiet["key"], quiet["action"], quiet["dispatcher_seen"]) == (
        sw.NOT_STARTED, False, None, None, None)
    assert quiet["sentence"] == (
        "No evening run for 2026-09-11 is listed on main since it completed (2026-09-11T16:15:00-04:00): the on-time "
        "dispatcher's first start, once it is deployed, is due at 2026-09-11T18:20:00-04:00, and none had been "
        "created by 2026-09-11T18:50:00-04:00. The listing shows no dispatch in any of the dispatcher's evening slots "
        "in the last 3 days, so the dispatcher is not read as in use and this night raises no alert of its own "
        "before its not-published deadline: until the dispatcher runs, GitHub's own crons start the evening hours "
        "late, which is the standing alert's to say (scheduler:evening:started_late).")
    loud = sw.judge_evening(record, STARTED_BY, IN_USE, None)
    assert (loud["judgement"], loud["alert"], loud["key"], loud["action"]) == (
        sw.NOT_STARTED, True, "evening:not_started:2026-09-11", sw.DISPATCH_HINT)
    assert loud["dispatcher_seen"] == {"id": 6001, "event": "workflow_dispatch",
                                       "display_title": "Evening dispatch (only if unpublished)",
                                       "created_at": "2026-09-10T22:21:00Z", "status": "completed",
                                       "conclusion": "success"}
    assert loud["sentence"] == (
        "No evening run for 2026-09-11 is listed on main since it completed (2026-09-11T16:15:00-04:00): the on-time "
        "dispatcher's first start is due at 2026-09-11T18:20:00-04:00, and none had been created by "
        "2026-09-11T18:50:00-04:00. The dispatcher is read as in use: the listing shows a dispatch in one of its "
        "evening slots in the last 3 days (the listing cannot tell the dispatcher's dispatch from one made by hand): "
        "run 6001 (Evening dispatch (only if unpublished), workflow_dispatch, created 2026-09-10T22:21:00Z, success).")
    # before 6:50 PM ET neither is due, and only a dispatcher in use is expected by then
    assert sw.judge_evening(record, STARTED_BY - SECOND, [], None)["sentence"] == (
        "No evening run for 2026-09-11 is listed yet; the on-time dispatcher's first start, once it is deployed, is "
        "due at 2026-09-11T18:20:00-04:00.")
    assert sw.judge_evening(record, STARTED_BY - SECOND, IN_USE, None)["sentence"] == (
        "No evening run for 2026-09-11 is listed yet; the on-time dispatcher's first start is due at "
        "2026-09-11T18:20:00-04:00, and one is expected by 2026-09-11T18:50:00-04:00.")


SEEN_NOW = datetime(2026, 9, 11, 22, 30, tzinfo=UTC)               # three days before it: 6:30 PM EDT on the 8th


@pytest.mark.parametrize("listed,seen", [
    ([], None),
    ([evening_run(SEEN_NOW - timedelta(days=3), **DISPATCH)], 7001),                # exactly three days old, in a slot
    ([evening_run(SEEN_NOW - timedelta(days=3) - SECOND, **DISPATCH)], None),       # a second older: out of the lookback
    ([evening_run(datetime(2026, 9, 10, 22, 20, tzinfo=UTC), **DISPATCH)], 7001),   # at a slot's own instant
    ([evening_run(datetime(2026, 9, 10, 22, 49, 59, tzinfo=UTC), **DISPATCH)], 7001),   # its window's last second
    ([evening_run(datetime(2026, 9, 10, 22, 50, tzinfo=UTC), **DISPATCH)], None),   # the window's end is out
    ([evening_run(datetime(2026, 9, 11, 1, 49, tzinfo=UTC), **DISPATCH)], 7001),    # the 9:20 PM slot of the 10th
    ([evening_run(datetime(2026, 9, 10, 21, 0, tzinfo=UTC), **DISPATCH)], None),    # 5:00 PM: in no slot's window
    ([evening_run(datetime(2026, 9, 10, 22, 21, tzinfo=UTC), event="workflow_dispatch",
                  display_title="Evening dispatch")], None),                       # a plain hand dispatch's run name
    ([evening_run(datetime(2026, 9, 10, 22, 21, tzinfo=UTC), event="schedule",
                  display_title=sw.EVENING_DISPATCH_TITLE)], None),                # SYNTHETIC: the name on a cron
    ([evening_run(datetime(2026, 9, 10, 22, 21, tzinfo=UTC), head_branch="other", **DISPATCH)], None),
    ([evening_run(datetime(2026, 9, 10, 22, 21, tzinfo=UTC), conclusion="failure", **DISPATCH)], 7001),   # it was made
    ([evening_run(datetime(2026, 9, 10, 22, 21, tzinfo=UTC), status="in_progress", conclusion=None, **DISPATCH)], 7001),
    ([run(created_at="not an instant", **DISPATCH)], None),
    ([evening_run(datetime(2026, 9, 9, 22, 21, tzinfo=UTC), id=7002, **DISPATCH),
      evening_run(datetime(2026, 9, 10, 23, 21, tzinfo=UTC), id=7003, **DISPATCH),
      evening_run(datetime(2026, 9, 10, 22, 21, tzinfo=UTC), id=7004, **DISPATCH)], 7003),               # the newest
])
def test_what_reads_as_one_of_the_dispatchers_evening_starts(listed, seen):
    found = sw.dispatcher_evening_seen(listed, SEEN_NOW)
    assert (found["id"] if found is not None else None) == seen


def test_a_weekends_recovery_start_shows_the_dispatcher_in_use_on_monday():
    """The dispatcher starts the evening on every calendar day (``ds.EVERY_DAY``): Saturday's 6:20 PM ET start is
    one of its evening slots, and is inside the lookback on Monday evening; Friday's is not."""
    assert sw.EVENING_WORKFLOW in ds.EVERY_DAY
    monday = datetime(2026, 9, 14, 22, 50, tzinfo=UTC)
    saturday = evening_run(datetime(2026, 9, 12, 22, 21, tzinfo=UTC), **DISPATCH)   # 6:21 PM EDT on Saturday
    assert sw.dispatcher_evening_seen([saturday], monday)["id"] == 7001
    friday = evening_run(datetime(2026, 9, 11, 22, 21, tzinfo=UTC), **DISPATCH)
    assert sw.dispatcher_evening_seen([friday], monday) is None


def test_the_in_use_lookback_fits_one_page_of_the_listing_and_the_watchs_own_lookback_would_not():
    """Why the in-use lookback is a bound of its own: the watch reads one page of the listing. The dispatcher's
    four evening starts a day and GitHub's four crons a night, over every calendar day the listing can touch."""
    per_day = len([s for s in ds.slots_on(date(2026, 9, 11)) if s.workflow == sw.EVENING_WORKFLOW]) \
        + len(sw.EVENING_CRONS)
    assert per_day == 8 and sw.DISPATCHER_SEEN_DAYS == 3
    assert per_day * (sw.DISPATCHER_SEEN_DAYS + 1) < ds.LIST_PAGE
    assert per_day * (sw.WATCH_LOOKBACK_DAYS + 1) >= ds.LIST_PAGE
    # a Saturday has the same four starts
    assert len([s for s in ds.slots_on(date(2026, 9, 12)) if s.workflow == sw.EVENING_WORKFLOW]) == 4


def test_the_evening_listing_reaches_back_far_enough_to_say_whether_the_dispatcher_is_in_use(record, monkeypatch):
    days = timedelta(days=sw.DISPATCHER_SEEN_DAYS)
    assert sw.evening_since(record, STARTED_BY) == STARTED_BY - days          # the session completed hours ago
    # no unpublished session is current: the record's own run is asked for, from its session's completion
    assert sw.evening_since(record, FRIDAY_MORNING) == datetime(2026, 9, 10, 20, 15, tzinfo=UTC)
    # SYNTHETIC: a session that completed longer ago than the lookback is listed from its completion
    old = dict(sw.evening_target(record, STARTED_BY), completion_at=(STARTED_BY - days - SECOND).isoformat())
    monkeypatch.setattr(sw, "evening_target", lambda record, now: old)
    assert sw.evening_since(record, STARTED_BY) == STARTED_BY - days - SECOND
    monkeypatch.setattr(sw, "evening_target", lambda record, now: dict(old, completion_at=None))
    assert sw.evening_since(record, STARTED_BY) is None


def test_with_no_dispatcher_in_use_a_nights_first_alert_is_its_not_published_deadline(record, tmp_path):
    """The whole watch over GitHub's crons alone: nothing about the night at 6:50 PM ET, at the retry slot or a
    second before 4:16 AM ET, and ``not_published`` from then. With the dispatcher in use, through the listing the
    watch itself asks for, 6:50 PM ET is an alert."""
    docs = docs_with(tmp_path, record)
    for now in (STARTED_BY, RETRY, NOT_PUBLISHED_FROM - SECOND):
        out = sw.watch(docs, now, github=Listing())
        assert out["scheduler"]["evening"]["judgement"] == sw.NOT_STARTED
        assert not [a["key"] for a in out["alerts"] if a["key"].startswith("evening:")], now
    out = sw.watch(docs, NOT_PUBLISHED_FROM, github=Listing())
    assert [a["key"] for a in out["alerts"] if a["key"].startswith("evening:")] == ["evening:not_published:2026-09-11"]
    out = sw.watch(docs, STARTED_BY, github=Listing({"evening.yml": IN_USE}))
    assert "evening:not_started:2026-09-11" in [a["key"] for a in out["alerts"]]


def test_a_night_said_not_started_names_the_evening_crons_its_guard_skipped(record):
    """The owner who opens Actions sees those crons, green: the sentence says they are listed and started nothing."""
    skip = evening_run(datetime(2026, 9, 11, 23, 20, tzinfo=UTC), id=7009, **SKIP)
    named = (" The scheduled runs listed since then started no evening: their guard skips a cron that is not the "
             "active UTC slot, or whose nominal date is no exchange session (run 7009 (Evening cron 16 23 * * 1-5, "
             "schedule, created 2026-09-11T23:20:00Z, success)).")
    now = datetime(2026, 9, 12, 2, 30, tzinfo=UTC)
    for listed, alert in ((IN_USE + [skip], True), ([skip], False)):
        out = sw.judge_evening(record, now, listed, None)
        assert (out["judgement"], out["alert"], out["runs"]) == (sw.NOT_STARTED, alert, [])
        assert [r["id"] for r in out["skipped"]] == [7009]
        assert "and none had been created by 2026-09-11T18:50:00-04:00." + named in out["sentence"]
    # before 6:50 PM ET a skipped cron already listed is named too
    early = evening_run(COMPLETION + timedelta(minutes=5), id=7010, **SKIP)
    out = sw.judge_evening(record, STARTED_BY - SECOND, [early], None)
    assert out["judgement"] == sw.NOT_DUE and "their guard skips a cron" in out["sentence"]
    # none listed: no such words; one created before the session completed is not this night's
    assert "guard" not in sw.judge_evening(record, now, IN_USE, None)["sentence"]
    before = evening_run(COMPLETION - SECOND, id=7011, **SKIP)
    out = sw.judge_evening(record, now, IN_USE + [before], None)
    assert out["skipped"] == [] and "guard" not in out["sentence"]


def test_the_later_slot_words_say_the_dispatch_may_have_been_made_by_hand(record):
    """The not-started alert tells the owner to dispatch the evening by hand; inside 7:20 to 7:50 PM ET that reads
    as a later slot of the dispatcher's, and neither the sentence nor its hint may say the dispatcher did it."""
    out = sw.judge_evening(record, RETRY + timedelta(hours=1), [evening_run(LATER, **DISPATCH)], None)
    assert out["sentence"] == (
        "The 2026-09-11 evening was started by a dispatch in a later slot of the dispatcher's "
        "(2026-09-11T19:20:00-04:00; the listing cannot tell the dispatcher's dispatch from one made by hand), not in "
        "its first slot's due window (2026-09-11T18:20:00-04:00 to 2026-09-11T18:50:00-04:00): run 7001 (Evening "
        "dispatch (only if unpublished), workflow_dispatch, created 2026-09-11T23:20:00Z, success).")
    assert out["action"] == sw.LATER_SLOT_HINT == (
        "If the on-time dispatcher is deployed, its first evening start (6:20 PM ET) did not start it and a later one "
        "of its slots did: read the dispatcher's log for the first slot, and evening.yml's run for it. If the "
        "dispatch was made by hand inside that later slot's window, nothing more is needed for that night. "
        "This is mailed once, again after 7 days while it stands, and at once when it returns after clearing.")


@pytest.mark.parametrize("hint,words", [
    (sw.DISPATCH_HINT, ["Start it by hand: GitHub, Actions, Evening scan, Run workflow, branch main, with "
                        "only_if_unpublished ticked.", "From the session's primary slot (6:16 PM ET) on"]),
    (sw.MORNING_HINT, ["by the on-time dispatcher (tools/dispatch_schedule.py) at 8:20 AM CT, once it is deployed on "
                       "Railway", "GitHub's own cron starts it hours late, after the entry window.",
                       "Read the dispatcher's log for that morning, and morning.yml's runs."]),
    (sw.SCHEDULER_HINT, ["(tools/dispatch_schedule.py, docs/operations/external-scheduler.md)",
                         "the evening at 6:20 PM ET, the morning check at 8:20 AM CT and this watch at its slots, "
                         "once it is deployed on Railway", "GitHub's own crons start them hours late.",
                         "Read the dispatcher's log for that day."]),
    (sw.START_HINT, ["at 6:20 PM ET by the on-time dispatcher (tools/dispatch_schedule.py) once it is deployed on "
                     "Railway", "Read the dispatcher's log for that evening, and evening.yml's run."]),
    (sw.FIRST_UNFINISHED_HINT, ["that run ended without its work: read its log (GitHub, Actions, Evening scan, the "
                                "run named above) before the next start."]),
    (sw.MORNING_UNFINISHED_HINT, ["read its log (GitHub, Actions, Morning publication, the run named above)."]),
    (sw.MORNING_STUCK_HINT, ["had not finished when the entry window closed: read its log and its queue (GitHub, "
                             "Actions, Morning publication, the run named above)."]),
    (sw.NOT_CHECKED_HINT, ["(python -m tools.publish_morning orders)", "an execution agent cancels every ticket: read "
                           "morning.yml's run for that morning."]),
    (sw.RUN_FAILED_HINT, ["Read the failed run's log (GitHub, Actions, Evening scan, the run named above) before "
                          "starting it again."]),
], ids=["dispatch", "morning", "scheduler", "start", "first-unfinished", "morning-unfinished", "morning-stuck",
        "not-checked", "run-failed"])
def test_each_hint_sends_the_owner_to_the_workflow_and_the_log_it_is_about(hint, words):
    """The words of the mail, as literals: a hint compared only with its own constant can say anything."""
    for phrase in words:
        assert phrase in hint
    root = Path(sw.__file__).resolve().parents[1]
    for path in ("tools/dispatch_schedule.py", "docs/operations/external-scheduler.md",
                 ".github/workflows/evening.yml", ".github/workflows/morning.yml"):
        assert (root / path).is_file()


def test_the_runs_alerts_put_the_sessions_before_the_standing_scheduler_keys():
    """alerts_of(): what needs a look that day first, the weekly standing keys after it, each group in its own
    fixed order; the morning's alert keeps the scheduler's reason beside it."""
    def block(key, **more):
        return {"alert": True, "key": key, "sentence": f"about {key}", "action": None, **more}
    result = {"record_sha256": "0" * 64,
              "evening": block("evening:not_published:2026-09-11"),
              "start": block("scheduler:evening:started_late"),
              "morning": block("morning:not_landed:2026-09-11"),
              "handoff": block("handoff:unbound:2026-09-11"),
              "scheduler": {"evening": block("scheduler:evening:started_late"),
                            "morning": block("scheduler:morning:started_late", judgement=sw.STARTED_LATE),
                            "watch": block("scheduler:watch:not_started"),
                            "listing_answer": block("scheduler:listing:unreadable")}}
    alerts = sw.alerts_of(result)
    assert [a["key"] for a in alerts] == [
        "evening:not_published:2026-09-11", "morning:not_landed:2026-09-11", "handoff:unbound:2026-09-11",
        "scheduler:evening:started_late", "scheduler:morning:started_late", "scheduler:watch:not_started",
        "scheduler:listing:unreadable"]
    assert [a["standing"] for a in alerts] == [False, False, False, True, True, True, True]
    assert alerts[1]["detail"] == "about scheduler:morning:started_late"
    # the night's own scheduler alert carries its session: it is one of the first group
    result["evening"] = {"alert": False, "key": None}
    result["scheduler"]["evening"] = block("evening:not_started:2026-09-11")
    assert [a["key"] for a in sw.alerts_of(result)][:4] == [
        "evening:not_started:2026-09-11", "morning:not_landed:2026-09-11", "handoff:unbound:2026-09-11",
        "scheduler:evening:started_late"]
    # a record that cannot answer is said first, with them
    result["evening"] = {"alert": False, "key": None, "judgement": sw.UNKNOWN, "state_sentence": "no calendar."}
    assert sw.alerts_of(result)[0]["key"] == "record:unknown:" + "0" * 64


def test_a_digest_that_mixes_a_standing_key_with_a_session_alert_is_named_for_the_session_alert():
    """The one mail of a fortnight that still allowed action arrived as "the evening was not started at its first
    slot, and 2 more": the subject names the first alert about a session, wherever it stands in the list."""
    evening_key = sw._alert("scheduler:evening:started_late", "late", sw.SCHEDULER_HINT)
    watch_key = sw._alert("scheduler:watch:not_started", "none", sw.SCHEDULER_HINT)
    morning_key = sw._alert("morning:not_landed:2026-12-03", "no check", sw.MORNING_HINT)
    handoff_key = sw._alert("handoff:unbound:2026-12-03", "unbound", sw.HANDOFF_HINT)
    subject, text = sw.digest([evening_key, morning_key, watch_key], "2026-12-03T14:49:41+00:00")
    assert subject == "SpicyStock watch: 3 alerts: no morning check landed for 2026-12-03, and 2 more"
    assert text.count("<h3>") == 3                                  # every alert still has its own part
    assert sw.digest([evening_key, watch_key, handoff_key, morning_key], "c")[0] == (
        "SpicyStock watch: 4 alerts: the 2026-12-03 handoff files do not pass their check, and 3 more")
    # only standing ones: the first of them, as before; one alert: its own subject
    assert sw.digest([evening_key, watch_key], "c")[0] == (
        "SpicyStock watch: 2 alerts: the evening was not started at its first slot, and 1 more")
    assert sw.digest([morning_key], "c")[0] == "SpicyStock watch: no morning check landed for 2026-12-03"


def test_the_first_runs_mail_over_a_late_record_is_named_for_the_morning_and_not_the_weekly_key(record, tmp_path,
                                                                                               monkeypatch, bound_handoff):
    """Through main(): the record's run started late (the standing key, raised first by the watch), no morning
    check landed, no watch slot was started. One message, the morning's subject, the standing keys after it."""
    sent = deliveries(monkeypatch)
    late = with_run_id(record)
    late["run"]["delivery"]["after_primary_minutes"] = 600.0       # SYNTHETIC: started at 08:16 UTC on the 11th
    docs, ledger = docs_with(tmp_path, late, handoff_files=False), tmp_path / "ledger.json"
    now = ALERT + timedelta(minutes=30)
    assert main_mail_with(docs, now, ledger, Listing()) == sw.EXIT_ALERT
    ((subject, text),) = sent
    assert subject == "SpicyStock watch: 3 alerts: no morning check landed for 2026-09-11, and 2 more"
    order = [text.index(f"Alert key: {key}.") for key in (
        "morning:not_landed:2026-09-11", "scheduler:evening:started_late", "scheduler:watch:not_started")]
    assert order == sorted(order)


# ------------------------------------ a receipt replaced after the window ---
SLOT_RUN_AT = MORNING_SLOT + timedelta(minutes=1, seconds=52)       # 8:21:52 AM CDT, the dispatch in the slot
SECOND_AT = CUTOFF + timedelta(minutes=30)                         # 9:30 AM CDT, a second dispatch after the window
AFTERNOON = CUTOFF + timedelta(hours=4)


def replaced_morning(raw: bytes, **changes) -> dict:
    """SYNTHETIC: the receipt a second morning dispatch writes after the entry window, over the first one's."""
    return receipt(raw, SECOND_AT + timedelta(minutes=1), **{"status": "inapplicable", "observation_run_id": "8305",
                                                             **changes})


def test_a_receipt_replaced_after_the_window_is_said_so_and_is_no_missing_check(record, tmp_path, monkeypatch):
    """A check landed at 8:22 AM CT; a second dispatch at 9:30 wrote an inapplicable receipt over it. The file
    alone reads as no check landed. With the listing the watch says the receipt was replaced, that the earlier
    run's check is no longer on main and what the go/cancel file now says, and mails nothing for it."""
    raw = encode(record)
    late = replaced_morning(raw)
    docs = docs_with(tmp_path, record, late)
    runs = [morning_run(created=SLOT_RUN_AT), morning_run(created=SECOND_AT, id=8305)]
    block = sw.judge_morning(record, late, raw, AFTERNOON, runs, None)
    assert (block["judgement"], block["on_time_run"], block["receipt_run"]) == (sw.ON_TIME, 8300, 8305)
    assert block["replaced"] == {"run": {"id": 8300, "created_at": "2026-09-11T13:21:52Z", "conclusion": "success"},
                                 "by": {"id": 8305, "created_at": "2026-09-11T14:30:00Z"}}
    assert block["sentence"].endswith(
        " The receipt on main was written by run 8305. That receipt was generated at 2026-09-11T14:31:00+00:00, "
        "after the entry window closed (2026-09-11T10:00:00-04:00): it replaced what the run in the slot wrote.")
    out = sw.watch(docs, AFTERNOON, github=Listing({"morning.yml": runs}))
    morning = out["morning"]
    assert (morning["judgement"], morning["alert"], morning["key"], morning["action"]) == (sw.REPLACED, False, None, None)
    assert sw.REPLACED == "replaced"
    assert morning["sentence"] == (
        "The morning receipt on main for 2026-09-11 was generated at 2026-09-11T14:31:00+00:00, after the entry "
        "window closed (2026-09-11T10:00:00-04:00), by run 8305: it replaced what run 8300 (created "
        "2026-09-11T13:21:52Z, success) wrote, which the run listing shows started in the morning's slot and finished "
        "with its work. That earlier run's check is no longer on main, so what it found cannot be read here, and no "
        "check is said to be missing; orders-morning.json says no_check (no_morning_check): the morning run that "
        "wrote it found no receipt on main, bound to this record, of a check that ran; the record published 1 ticket.")
    assert (morning["orders_morning_reason"], out["scheduler"]["morning"]["judgement"]) == ("no_morning_check", sw.ON_TIME)
    assert not [a["key"] for a in out["alerts"] if a["key"].startswith("morning:")]
    # through main() with mail: nothing is mailed for the morning
    sent = deliveries(monkeypatch)
    main_mail_with(docs, AFTERNOON, tmp_path / "ledger.json", Listing({"morning.yml": runs}))
    assert not any("morning:" in text for _, text in sent)
    # without the listing nothing changes: the file's own answer, and its alert
    alone = sw.watch(docs, AFTERNOON)["morning"]
    assert (alone["judgement"], alone["key"]) == (sw.NOT_LANDED, "morning:not_landed:2026-09-11")
    assert "after the entry window closed" in alone["sentence"] and "replaced" not in alone["sentence"]


@pytest.mark.parametrize("runs,changes", [
    ([morning_run(created=SECOND_AT, id=8305)], {}),                                   # no run in the slot at all
    ([morning_run(created=SLOT_RUN_AT, conclusion="failure"), morning_run(created=SECOND_AT, id=8305)], {}),
    ([morning_run(created=SLOT_RUN_AT)], {"observation_run_id": "8300"}),              # the slot's own run wrote it
    ([morning_run(created=SLOT_RUN_AT)], {}),                                          # the writer is not listed
    ([morning_run(created=SLOT_RUN_AT), morning_run(created=MORNING_SLOT - timedelta(minutes=10), id=8305)], {}),
    ([morning_run(created=SLOT_RUN_AT), morning_run(created=SECOND_AT, id=8305)],      # bound to another publication
     {"publication": {"data_sha256": "0" * 64}}),
    ([morning_run(created=SLOT_RUN_AT), morning_run(created=SECOND_AT, id=8305)],
     {"generated_at": CUTOFF.isoformat()}),                                            # at the cutoff: in the window
], ids=["no-slot-run", "slot-run-failed", "written-by-the-slot-run", "writer-not-listed", "writer-earlier",
        "another-publication", "generated-at-the-cutoff"])
def test_only_a_later_runs_receipt_written_after_the_window_over_a_finished_slot_run_is_replaced(record, runs,
                                                                                                changes):
    raw = encode(record)
    late = replaced_morning(raw, **changes)
    block = sw.judge_morning(record, late, raw, AFTERNOON, runs, None)
    assert block["replaced"] is None and "replaced" not in block["sentence"]
    out = sw.morning(record, raw, late, None, AFTERNOON, orders_raw=None, orders_morning_raw=None,
                     replaced=block["replaced"])
    assert out["judgement"] != sw.REPLACED


def test_a_replaced_receipt_is_read_only_where_the_file_itself_says_after_the_window(record):
    """morning(): the listing's word changes nothing unless the receipt on main, bound to this record, was
    generated after the entry window; a slot run still unfinished is not one that finished with its work."""
    raw = encode(record)
    word = {"run": {"id": 8300, "created_at": "2026-09-11T13:21:52Z", "conclusion": "success"},
            "by": {"id": 8305, "created_at": "2026-09-11T14:30:00Z"}}
    files = {"orders_raw": None, "orders_morning_raw": None}
    landed = receipt(raw, COLLECT + timedelta(minutes=22))
    assert sw.morning(record, raw, landed, None, AFTERNOON, replaced=word, **files)["judgement"] == sw.NOT_CHECKED
    quoted_nothing = receipt(raw, COLLECT + timedelta(minutes=22), status="inapplicable")
    assert sw.morning(record, raw, quoted_nothing, None, AFTERNOON, replaced=word, **files)["judgement"] == sw.NOT_LANDED
    assert sw.morning(record, raw, None, "morning.json is not a regular file", AFTERNOON, replaced=word,
                      **files)["judgement"] == sw.NOT_LANDED
    going = [morning_run(created=SLOT_RUN_AT, status="in_progress", conclusion=None),
             morning_run(created=SECOND_AT, id=8305)]
    assert sw.judge_morning(record, replaced_morning(raw), raw, CUTOFF - SECOND, going, None)["replaced"] is None


# ----------------------------------- the standing keys keep one weekly day ---
def test_the_standing_scheduler_keys_are_mailed_together_and_keep_one_weekly_day(tmp_path, monkeypatch, capsys):
    """Monday's run has no ledger and is more than fourteen hours after the last evening run: the watch key alone.
    Tuesday the evening key alerts, never mailed: the watch key, a day old, is repeated with it and stamped with
    it, so both come due on the same day a week on. A session's alert pulls no standing key with it."""
    sent = deliveries(monkeypatch)
    ledger = tmp_path / "ledger.json"
    evening_key = sw._alert("scheduler:evening:started_late", "evening words", None)
    watch_key = sw._alert("scheduler:watch:not_started", "watch words", None)
    both = ["scheduler:evening:started_late", "scheduler:watch:not_started"]
    monday = datetime(2026, 11, 30, 11, 40, tzinfo=UTC)
    assert sw.send([watch_key], monday, ledger)["mailed"] == both[1:]
    tuesday = monday + timedelta(days=1)
    out = sw.send([evening_key, watch_key], tuesday, ledger)
    assert (out["mailed"], out["dropped"]) == (both, [])
    assert out["together"] == [{"key": "scheduler:watch:not_started", "mailed_at": monday.isoformat()}]
    assert len(sent) == 2 and sent[1][0] == (
        "SpicyStock watch: 2 alerts: the evening was not started at its first slot, and 1 more")
    assert "evening words" in sent[1][1] and "watch words" in sent[1][1]
    assert json.loads(ledger.read_text())["sent"] == {key: tuesday.isoformat() for key in both}
    assert ("Mailed again with it: scheduler:watch:not_started was mailed at 2026-11-30T11:40:00+00:00, and the "
            "standing scheduler keys are mailed together.") in sw.outcome_lines(out)
    # inside the week both are repeats: nothing is mailed, nothing is mailed "together"
    out = sw.send([evening_key, watch_key], tuesday + timedelta(days=7) - SECOND, ledger)
    assert (out["mailed"], [d["key"] for d in out["dropped"]], out["together"]) == ([], both, [])
    # the evening key alone not alerting (fourteen hours after its run): the watch key is still a repeat
    assert sw.send([watch_key], tuesday + timedelta(days=6), ledger)["mailed"] == []
    # a week on: both, one message, one day
    out = sw.send([evening_key, watch_key], tuesday + timedelta(days=7), ledger)
    assert (out["mailed"], out["together"]) == (both, []) and len(sent) == 3
    # a session's alert that is new pulls no standing key with it, and a standing key pulls no session's repeat
    morning_key = sw._alert("morning:not_landed:2026-12-09", "morning words", None)
    out = sw.send([morning_key, evening_key, watch_key], tuesday + timedelta(days=8), ledger)
    assert (out["mailed"], [d["key"] for d in out["dropped"]], out["together"]) == (
        ["morning:not_landed:2026-12-09"], both, [])
    listing_key = sw._alert("scheduler:listing:unreadable", "listing words", None)
    out = sw.send([morning_key, listing_key, watch_key], tuesday + timedelta(days=9), ledger)
    assert out["mailed"] == ["scheduler:listing:unreadable", "scheduler:watch:not_started"]
    assert [d["key"] for d in out["dropped"]] == ["morning:not_landed:2026-12-09"]
    assert [d["key"] for d in out["together"]] == ["scheduler:watch:not_started"]


def test_a_refused_message_stamps_no_standing_key_it_carried(tmp_path, monkeypatch):
    deliveries(monkeypatch)
    ledger = tmp_path / "ledger.json"
    evening_key = sw._alert("scheduler:evening:started_late", "evening words", None)
    watch_key = sw._alert("scheduler:watch:not_started", "watch words", None)
    monday = datetime(2026, 11, 30, 11, 40, tzinfo=UTC)
    sw.send([watch_key], monday, ledger)
    deliveries(monkeypatch, refuse=2)
    out = sw.send([evening_key, watch_key], monday + timedelta(days=1), ledger)
    assert [f["key"] for f in out["failed"]] == ["scheduler:evening:started_late", "scheduler:watch:not_started"]
    assert json.loads(ledger.read_text())["sent"] == {"scheduler:watch:not_started": monday.isoformat()}
    assert not any(line.startswith("Mailed again with it") for line in sw.outcome_lines(out))
