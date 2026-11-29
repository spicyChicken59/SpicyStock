"""The agent feed (src/agent_feed.py) over the page fixtures: every candidate is a row in the record's order, a
ticket is a ticket only where the record published one, everything a row states is copied from the record, the
bars are the record's own, the manifest binds every file and companion by SHA-256, the universe changes are the
set difference of two retained memberships, the breadth revisions are the record's, the archive keeps its two
caps oldest first and never tonight, and the publication gate's check holds all of it with the standard library
alone. Nothing here reads a clock or the network."""
from __future__ import annotations

import copy
import hashlib
import json
import logging
import os
import shutil
import subprocess
import sys
import types
from pathlib import Path

import pytest

from src import agent_feed as af
from src import brief, orders, pipeline, schema_check, universe

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "tests" / "fixtures" / "page"
GOLDEN = ROOT / "tests" / "fixtures" / "agent"
VARIANTS = ("full", "yellow", "red", "closed", "next", "empty", "degraded", "notrade", "partial", "thin", "early",
            "revised")


def page(name: str) -> bytes:
    return (PAGE / f"{name}.json").read_bytes()


def record(name: str) -> dict:
    return json.loads(page(name))


def members(name: str = "full") -> list:
    from tests.fixtures.agent.generate import membership
    return membership(name)


def docs_with(tmp_path: Path, name="full", *, raw: bytes | None = None, with_orders=False) -> Path:
    docs = tmp_path / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    (docs / "data.json").write_bytes(raw if raw is not None else page(name))
    if with_orders:
        orders.write_publication(docs)
    return docs


def write(docs: Path, raw: bytes | None = None, **kwargs) -> dict:
    if raw is not None:
        (docs / "data.json").write_bytes(raw)
    return af.write_publication(docs, **kwargs)


def latest(docs: Path) -> dict:
    return json.loads((docs / "agent" / "latest.json").read_bytes())


def session_file(docs: Path, role: str, session: str | None = None) -> Path:
    session = session or latest(docs)["session"]
    return docs / "agent" / "sessions" / session / af.ROLE_FILES[role]


def feed_of(docs: Path, session: str | None = None) -> dict:
    return json.loads(session_file(docs, "feed", session).read_bytes())


def built(name="full", tmp_path=None, **kwargs) -> dict:
    docs = docs_with(tmp_path, name)
    return af.compose(docs, page(name), **kwargs)


def raw_of(data: dict) -> bytes:
    return (json.dumps(data, indent=1, ensure_ascii=False) + "\n").encode()


def reseal_file(docs: Path, role: str, value: dict) -> None:
    """Rewrite one session file and reseal the manifest, latest.json and the index over it: a feed whose hashes
    hold but whose statements are changed."""
    raw = af.encode(value)
    session_file(docs, role).write_bytes(raw)
    man = latest(docs)
    for f in man["files"]:
        if f["role"] == role:
            f.update(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    man = af.sealed({k: v for k, v in man.items() if k != "content_sha256"})
    man_raw = af.encode(man)
    (docs / "agent" / "latest.json").write_bytes(man_raw)
    (docs / "agent" / "sessions" / man["session"] / "manifest.json").write_bytes(man_raw)
    reindex(docs, man["session"])


def reindex(docs: Path, session: str) -> None:
    """Point the index's entry for ``session`` at its manifest on disk again: its SHA-256 and the session's total
    bytes, the manifest and every file it names, counted here and not by the code under test."""
    folder = docs / "agent" / "sessions" / session
    man_raw = (folder / "manifest.json").read_bytes()
    man = json.loads(man_raw)
    index = json.loads((docs / "agent" / "index.json").read_bytes())
    index["sessions"][session].update(manifest_sha256=hashlib.sha256(man_raw).hexdigest(),
                                      bytes=len(man_raw) + sum((docs / "agent" / f["path"]).stat().st_size
                                                               for f in man["files"]))
    (docs / "agent" / "index.json").write_bytes(af.encode(index))


# ----------------------------------------------------------------- constants and the golden archives ---
def test_the_feeds_numbers_are_the_pipelines_and_the_universes():
    assert pipeline._num(1.234567891) == round(1.234567891, af.BAR_DECIMALS) and af.BAR_DECIMALS == 4
    for symbols in (["B", "A", "C"], ["SPY"], [], ["BRK.B", "A-B"]):
        assert af.identity(symbols) == universe.identity(symbols)
    assert af.BARS_SESSIONS == 60 and af.SESSIONS_MAX == 30 and af.ARCHIVE_MAX_BYTES == 96 * 1024 * 1024
    assert af.MAX_SOURCE_BYTES == brief.MAX_SOURCE_BYTES
    assert af.SCHEMA_FILE == ROOT / "docs" / "operations" / "agent-feed-schema.json"


def test_the_golden_archives_are_what_the_generator_writes_and_meet_the_schema():
    from tests.fixtures.agent import generate
    files = generate.outputs()
    committed = {p.relative_to(GOLDEN).as_posix(): p.read_bytes() for name in generate.ARCHIVES
                 for p in (GOLDEN / name).rglob("*") if p.is_file()}
    assert committed == files
    for name in generate.ARCHIVES:
        top = GOLDEN / name
        man = json.loads((top / "latest.json").read_bytes())
        assert af.problems(man, "manifest") == [] and man["status"] == af.DERIVED
        assert (top / "sessions" / man["session"] / "manifest.json").read_bytes() == (top / "latest.json").read_bytes()
        assert af.problems(json.loads((top / "index.json").read_bytes()), "index") == []
        for f in man["files"]:
            raw = (top / f["path"]).read_bytes()
            assert (len(raw), hashlib.sha256(raw).hexdigest()) == (f["bytes"], f["sha256"])
            assert af.problems(json.loads(raw), f["role"]) == []
            assert af.credential_names(json.loads(raw)) == []


def test_the_full_archive_holds_two_sessions_and_compares_the_second_universe_with_the_first():
    top = GOLDEN / "full"
    index = json.loads((top / "index.json").read_bytes())
    assert list(index["sessions"]) == ["2026-09-10", "2026-09-11"] and index["latest"] == "2026-09-11"
    second = json.loads((top / "sessions" / "2026-09-11" / "feed.json").read_bytes())
    changes = second["universe"]["changes"]
    assert changes["status"] == af.COMPARED and changes["against"]["session"] == "2026-09-10"
    assert changes["counts"] == {"added": 0, "removed": 0, "unchanged": 32}
    first = json.loads((GOLDEN / "red" / "sessions" / "2026-09-10" / "feed.json").read_bytes())
    assert first["universe"]["changes"]["status"] == af.NO_PREVIOUS_FEED
    assert second["mode"] == "paper" and second["mode_basis"] == "orders.json, bound to this record"
    assert first["mode_basis"] == "no orders.json bound to this record: paper is the default"


# --------------------------------------------------------------------------------- the rows ---
@pytest.mark.parametrize("name", VARIANTS)
def test_every_candidate_is_a_row_in_the_records_order(name, tmp_path):
    feed = built(name, tmp_path)["feed"]
    data = record(name)
    watch = data.get("watchlist") or {}
    assert [r["ticker"] for r in feed["candidates"]["reaction"]] == [b["ticker"] for b in data["bursts"]]
    assert [r["ticker"] for r in feed["candidates"]["setting_up"]] == [r["ticker"] for r in watch.get("top") or []]
    assert [r["ticker"] for r in feed["candidates"]["also_quiet"]] == [r["ticker"] for r in watch.get("also_quiet") or []]
    counts = feed["candidates"]["counts"]
    assert counts["rows"] == counts["reaction"] + counts["setting_up"] + counts["also_quiet"]
    assert af.problems(feed, "feed") == []


def test_on_a_red_night_every_reaction_row_stops_at_the_market_and_still_carries_its_levels(tmp_path):
    rows = built("red", tmp_path)["feed"]["candidates"]["reaction"]
    assert rows and all(r["funnel"]["stage"] == "market" and r["ticket"] is False for r in rows)
    assert all(r["levels"] is not None or r["levels_unavailable"] for r in rows)
    assert all(r["levels_role"] == af.LEVELS_RESEARCH for r in rows)
    # a red night records no plan, so every row's levels are the record's plan rule over its own bar
    assert {r["levels"]["source"] for r in rows if r["levels"]} == {"derived"}
    assert all("trigger" in r["levels"] for r in rows if r["levels"])
    assert {r["levels"]["source"] for r in built("full", tmp_path / "b")["feed"]["candidates"]["reaction"]} == \
        {"record", "derived"}


def test_a_ticket_is_a_ticket_only_where_the_record_published_one(tmp_path):
    feed = built("full", tmp_path)["feed"]
    assert [r["ticker"] for r in feed["candidates"]["reaction"] if r["ticket"]] == ["AAPL"]
    # COIL's plan is eligible but the slot cap cut it: the allocation did not admit it, so it is no ticket
    coil = feed["candidates"]["setting_up"][0]
    assert coil["ticker"] == "COIL" and coil["ticket"] is False and coil["levels_role"] == af.LEVELS_RESEARCH
    data = record("full")
    data["bursts"][0]["plan"] = None                       # the trades still name AAPL, but no plan is recorded
    rows = af.compose(docs_with(tmp_path / "b", raw=raw_of(data)), raw_of(data))["feed"]["candidates"]["reaction"]
    assert not any(r["ticket"] for r in rows)
    data = record("full")
    data["trades"] = []                                   # the plan is recorded, but the record published no ticket
    rows = af.compose(docs_with(tmp_path / "c", raw=raw_of(data)), raw_of(data))["feed"]["candidates"]["reaction"]
    assert not any(r["ticket"] for r in rows) and rows[0]["levels"]["source"] == "record"
    nxt = built("next", tmp_path / "d")["feed"]["candidates"]
    assert [r["ticker"] for r in nxt["reaction"] if r["ticket"]] == ["NVDA", "COIL"]
    assert nxt["also_quiet"][0]["ticket"] is False and nxt["also_quiet"][0]["funnel"] == {"stage": None, "label": None}


def test_a_rows_stage_label_and_reasons_are_the_records_own(tmp_path):
    data = record("full")
    for row in data["funnel"]["reaction"]["rows"]:
        if row["ticker"] == "PLUG":
            row["stage"] = "veto"                         # a stage the checklist would not give: copied all the same
    rows = {r["ticker"]: r for r in af.compose(docs_with(tmp_path, raw=raw_of(data)), raw_of(data))["feed"]["candidates"]["reaction"]}
    assert rows["PLUG"]["funnel"] == {"stage": "veto", "label": data["funnel"]["labels"]["veto"]}
    assert rows["PLUG"]["no_ticket_reason"] == data["funnel"]["labels"]["veto"]
    cut = {c["ticker"]: c["reason"] for c in data["cash_budget"]["cut"]}
    assert rows["TSLA"]["no_ticket_detail"] == cut["TSLA"] and rows["AMD"]["no_ticket_detail"] == cut["AMD"]
    assert "no_ticket_reason" not in rows["AAPL"] and "no_ticket_detail" not in rows["AAPL"]
    # the detail is the cut's own sentence, else the plan's refusal, else the plan's reason, in that order
    probe = record("full")
    for c in probe["cash_budget"]["cut"]:
        if c["ticker"] == "AMD":
            c["reason"] = "SYNTHETIC: the cut's own words"
    probe["cash_budget"]["cut"] = [c for c in probe["cash_budget"]["cut"] if c["ticker"] != "TSLA"]
    tsla = next(b for b in probe["bursts"] if b["ticker"] == "TSLA")
    tsla["plan"].update(ticket_refusal="SYNTHETIC: the plan's refusal", reason="SYNTHETIC: the plan's reason")
    nvda = next(b for b in probe["bursts"] if b["ticker"] == "NVDA")
    probe["cash_budget"]["cut"] = [c for c in probe["cash_budget"]["cut"] if c["ticker"] != "NVDA"]
    nvda["plan"].pop("ticket_refusal", None)
    nvda["plan"]["reason"] = "SYNTHETIC: the plan's reason alone"
    got = {r["ticker"]: r for r in
           af.compose(docs_with(tmp_path / "p", raw=raw_of(probe)), raw_of(probe))["feed"]["candidates"]["reaction"]}
    assert got["AMD"]["no_ticket_detail"] == "SYNTHETIC: the cut's own words"
    assert got["TSLA"]["no_ticket_detail"] == "SYNTHETIC: the plan's refusal"
    assert got["NVDA"]["no_ticket_detail"] == "SYNTHETIC: the plan's reason alone"
    data["funnel"]["reaction"]["rows"] = [r for r in data["funnel"]["reaction"]["rows"] if r["ticker"] != "DLLR"]
    rows = {r["ticker"]: r for r in
            af.compose(docs_with(tmp_path / "b", raw=raw_of(data)), raw_of(data))["feed"]["candidates"]["reaction"]}
    assert rows["DLLR"]["funnel"] == {"stage": None, "label": None}       # a row the funnel does not carry says so
    assert rows["DLLR"]["no_ticket_reason"] == af.NO_STAGE and rows["DLLR"]["ticket"] is False


def test_a_row_carries_the_records_admission_grades_checks_and_evidence(tmp_path):
    data = record("full")
    rows = {r["ticker"]: r for r in built("full", tmp_path)["feed"]["candidates"]["reaction"]}
    for b in data["bursts"]:
        row = rows[b["ticker"]]
        assert (row["grade"], row.get("grade_mechanical"), row.get("score")) == (b["grade"], b["grade_mechanical"], b["score"])
        assert row["checklist"] == brief.check_marks(b) and len(row["checklist"].split()) == 8
        assert row["admission"]["basis"] == b["admission"]["basis"]
        assert row["admission"]["admitted"] is b["admission"]["admitted"]
        assert row["evidence_id"] == b["evidence"]["id"] and row["bar"]["close"] == b["close"]
        assert row["route"] == b["scan"]
    assert rows["MSFT"]["admission"]["admitted"] is False


def test_the_slim_levels_are_brief_levels_own_fields(tmp_path):
    feed = built("full", tmp_path)["feed"]
    row = feed["candidates"]["reaction"][0]
    assert set(row["levels"]) <= set(af.LEVEL_FIELDS)
    assert row["levels"]["trigger"] == record("full")["bursts"][0]["plan"]["entry_ref"]
    tsla = next(r for r in feed["candidates"]["reaction"] if r["ticker"] == "TSLA")
    # brief.levels() leaves a withheld ticket's limit and stop out: neither is a level anyone could trade from
    assert tsla["levels"]["withheld"] and "stop" not in tsla["levels"] and "limit" not in tsla["levels"]
    assert af.slim_levels(None) is None
    # a counterfactual size is this code's arithmetic, not the plan's own share count: never carried
    assert af.slim_levels({"source": "x", "shares": 0, "at_full_size": {"shares": 3}, "at_yellow_size": {"shares": 2},
                           "target_low": 1}) == {"source": "x", "shares": 0}


def test_no_row_carries_a_share_count_the_record_does_not(tmp_path):
    """fidelity-1: on the red night COIL's plan is sized to no share (no new longs); the feed printed 22 at full
    size beside `source: record`. Every share count a row carries is its plan's own."""
    for name in ("red", "full", "next", "yellow"):
        data = record(name)
        feed = built(name, tmp_path / name)["feed"]
        plans = {("setting_up", r["ticker"]): r.get("plan") for r in (data.get("watchlist") or {}).get("top") or []}
        plans.update({("reaction", b["ticker"]): b.get("plan") for b in data["bursts"]})
        for where in ("reaction", "setting_up"):
            for row in feed["candidates"][where]:
                levels = row["levels"] or {}
                assert not {"shares_at_full_size", "at_full_size", "at_yellow_size"} & set(levels), (name, row["ticker"])
                if levels.get("source") == "record" and "shares" in levels:
                    assert levels["shares"] == plans[(where, row["ticker"])]["shares"], (name, row["ticker"])
    coil = built("red", tmp_path / "again")["feed"]["candidates"]["setting_up"][0]
    assert coil["ticker"] == "COIL" and coil["levels"]["shares"] == 0 and 22 not in coil["levels"].values()
    # the schema refuses the field outright
    feed = built("red", tmp_path / "schema")["feed"]
    feed["candidates"]["setting_up"][0]["levels"]["shares_at_full_size"] = 22
    assert any("shares_at_full_size" in p for p in af.problems(feed, "feed"))


# ----------------------------------------------------------------------------- per-name checks ---
def test_the_check_rows_are_joined_verbatim_and_null_is_never_clear(tmp_path):
    data = record("full")
    rows = {r["ticker"]: r for r in built("full", tmp_path)["feed"]["candidates"]["reaction"]}
    for name in ("sec_flags", "earnings", "cross_check"):
        for row in data["run"][name]["rows"]:
            if row["stage"] == "burst":
                assert rows[row["ticker"]]["name_checks"][name] == row
    # the record's own candidate_checks block (item 4) files a row for each name it checked, joined verbatim
    checked = {r["ticker"]: r for r in data["candidate_checks"]["rows"] if r["stage"] == "burst"}
    assert checked
    for ticker, row in checked.items():
        assert rows[ticker]["name_checks"]["candidate_checks"] == row, ticker
    plug = rows["PLUG"]
    assert "PLUG" not in checked and plug["name_checks"] is None   # no block files a row for this name
    aapl = rows["AAPL"]["name_checks"]
    assert set(aapl) == set(af.CHECK_NAMES)
    night = built("full", tmp_path / "b")["feed"]["night"]["name_checks"]
    assert set(night) == {"sec_flags", "earnings", "cross_check", "candidate_checks"}
    assert night["candidate_checks"]["rows"] == len(data["candidate_checks"]["rows"])
    # a record without the block: the block is absent, and no name reads a row of it
    del data["candidate_checks"]
    bare = af.compose(docs_with(tmp_path / "c", raw=raw_of(data)), raw_of(data))["feed"]
    assert "candidate_checks" not in bare["night"]["name_checks"]
    assert all(r["name_checks"] is None or r["name_checks"]["candidate_checks"] is None
               for r in bare["candidates"]["reaction"])


def test_a_top_level_candidate_checks_block_is_joined_by_stage_and_ticker(tmp_path):
    data = record("full")
    data["candidate_checks"] = {"version": 1, "status": "checked", "rows": [
        {"stage": "burst", "ticker": "PLUG", "verdict": "seen"},
        {"stage": "anticipation", "ticker": "COIL", "verdict": "seen too"},
        {"stage": "burst", "ticker": "COIL", "verdict": "not this list"}]}
    feed = af.compose(docs_with(tmp_path, raw=raw_of(data)), raw_of(data))["feed"]
    plug = next(r for r in feed["candidates"]["reaction"] if r["ticker"] == "PLUG")
    assert plug["name_checks"]["candidate_checks"] == {"stage": "burst", "ticker": "PLUG", "verdict": "seen"}
    assert plug["name_checks"]["sec_flags"] is None
    assert feed["candidates"]["setting_up"][0]["name_checks"]["candidate_checks"]["verdict"] == "seen too"
    assert feed["night"]["name_checks"]["candidate_checks"]["rows"] == 3
    data["candidate_checks"] = [{"stage": "reaction", "ticker": "PLUG", "verdict": "a list"}]
    feed = af.compose(docs_with(tmp_path / "b", raw=raw_of(data)), raw_of(data))["feed"]
    plug = next(r for r in feed["candidates"]["reaction"] if r["ticker"] == "PLUG")
    assert plug["name_checks"]["candidate_checks"]["verdict"] == "a list"


def test_a_check_row_with_a_credential_shaped_name_is_left_out_by_name(tmp_path):
    data = record("full")
    data["candidate_checks"] = {"rows": [{"stage": "burst", "ticker": "PLUG", "api_key": "x"}]}
    docs = docs_with(tmp_path, raw=raw_of(data))
    feed = af.compose(docs, raw_of(data))["feed"]
    plug = next(r for r in feed["candidates"]["reaction"] if r["ticker"] == "PLUG")
    assert plug["name_checks"]["candidate_checks"] == {"status": af.NOT_CARRIED, "reason": af.ROW_CHECKS_NAMES}
    assert af.write_publication(docs)["status"] == af.DERIVED and af.check(docs) == []


@pytest.mark.parametrize("fault", ["names_reason", "bound_reason", "extra_key"])
def test_the_gate_accepts_a_check_row_left_out_only_for_the_reason_that_leaves_it_out(fault, tmp_path):
    """confirm-b-0: the gate took {status: not_carried, ...} in place of any record check row, and its key-set rule
    was held by no test: a row whose names are clean and whose size is within the bound is carried verbatim."""
    docs = docs_with(tmp_path, with_orders=True)
    write(docs)
    feed = feed_of(docs)
    row = next(r for r in feed["candidates"]["reaction"] if r["name_checks"]
               and isinstance(r["name_checks"].get("candidate_checks"), dict)
               and "status" not in r["name_checks"]["candidate_checks"])
    reason = {"names_reason": af.ROW_CHECKS_NAMES, "bound_reason": af.ROW_CHECKS_OMITTED,
              "extra_key": af.ROW_CHECKS_NAMES}[fault]
    row["name_checks"]["candidate_checks"] = {"status": af.NOT_CARRIED, "reason": reason,
                                              **({"extra": 1} if fault == "extra_key" else {})}
    if fault == "bound_reason":                       # every carried row named as left out over the bound
        row["name_checks"] = {k: (None if v is None else {"status": af.NOT_CARRIED, "reason": reason})
                              for k, v in row["name_checks"].items()}
    reseal_file(docs, "feed", feed)
    assert "a row's check rows are not the record's" in af.check(docs)


def test_the_credential_guard_reads_names_as_the_secret_scan_does():
    assert af.credential_names({"a": [{"api_key": "x"}, {"fine": {"AccessToken": 2}}], "monkey": "v"}) == \
        ["api_key", "AccessToken", "monkey"]
    assert af.credential_names({"accession": "0000320193-26-000001", "from_accession": None}) == []
    assert af.credential_names({"accession": "x"}) == ["accession"]
    assert af.credential_names({"KEYS": {"n": 60}, "TOKN": "2026-11-20"}) == []
    assert af.credential_names({"KEYS": "not_at_session"}) == ["KEYS"]
    assert af.credential_names({"keys": {"n": 1}}) == ["keys"]


def test_a_row_over_its_bound_leaves_its_check_rows_out_by_name_and_then_refuses(tmp_path):
    data = record("full")
    data["candidate_checks"] = {"rows": [{"stage": "burst", "ticker": "PLUG", "blob": "y" * af.ROW_MAX_BYTES}]}
    feed = af.compose(docs_with(tmp_path, raw=raw_of(data)), raw_of(data))["feed"]
    plug = next(r for r in feed["candidates"]["reaction"] if r["ticker"] == "PLUG")
    assert plug["name_checks"]["candidate_checks"] == {"status": af.NOT_CARRIED, "reason": af.ROW_CHECKS_OMITTED}
    assert plug["name_checks"]["sec_flags"] is None
    installed = docs_with(tmp_path / "a", raw=raw_of(data))
    assert af.write_publication(installed)["status"] == af.DERIVED and af.check(installed) == []   # the gate agrees
    data["bursts"][5]["name"] = "n" * af.ROW_MAX_BYTES
    docs = docs_with(tmp_path / "b", raw=raw_of(data))
    with pytest.raises(brief.Refusal, match="byte bound"):
        af.compose(docs, raw_of(data))


# ----------------------------------------------------------------------------------- the bars ---
def test_the_bars_are_the_records_own_series_and_a_short_history_carries_its_dates(tmp_path):
    data = record("full")
    bars = built("full", tmp_path)["bars"]
    for _, row in af.candidate_rows(data):
        tail = [[s["date"], s["o"], s["h"], s["l"], s["c"], s["v"]] for s in row["series"][-af.BARS_SESSIONS:]]
        got = af.bars_rows(bars, row["ticker"])
        assert [[r["date"], *[r[c] for c in af.BAR_COLUMNS]] for r in got] == tail
        assert bars["tickers"][row["ticker"]]["source"] == af.RECORD_SERIES
        assert "dates" not in bars["tickers"][row["ticker"]] and len(got) == af.BARS_SESSIONS
    data["bursts"][1]["series"] = data["bursts"][1]["series"][-9:]
    short = af.build_bars(data, "0" * 64)
    entry = short["tickers"][data["bursts"][1]["ticker"]]
    assert entry["n"] == 9 and "dates" not in entry               # the last nine dates of the shared axis
    data["bursts"][1]["series"] = data["bursts"][1]["series"][:-2] + data["bursts"][1]["series"][-1:]
    entry = af.build_bars(data, "0" * 64)["tickers"][data["bursts"][1]["ticker"]]
    assert entry["n"] == 8 and entry["dates"] == [s["date"] for s in data["bursts"][1]["series"]]


def test_a_missing_or_stale_frame_is_named_and_never_an_empty_list(tmp_path):
    data = record("full")
    data["bursts"][2]["series"] = []
    data["bursts"][3]["series"] = data["bursts"][3]["series"][:-1]            # ends a session early
    bars = af.build_bars(data, "0" * 64)
    assert bars["missing"] == {data["bursts"][2]["ticker"]: {"reason": af.NO_FRAME},
                               data["bursts"][3]["ticker"]: {"reason": af.NOT_AT_SESSION}}
    assert not set(bars["missing"]) & set(bars["tickers"])
    assert af._bars_summary(bars, data["bursts"][3]["ticker"]) == {"n": 0, "missing": af.NOT_AT_SESSION}


def test_a_bars_file_over_its_bound_is_left_out_by_name_and_an_earlier_one_never_stays(tmp_path, monkeypatch):
    docs = docs_with(tmp_path)
    write(docs, membership=members())
    assert session_file(docs, "bars").exists()
    data = record("full")
    data["run"]["published_at"] = "2026-09-11T02:00:00+00:00"          # the same session, published again
    monkeypatch.setattr(af, "BARS_MAX_BYTES", 1000)
    result = write(docs, raw_of(data), membership=members())
    assert f"bars.json left out ({af.BARS_OMITTED})" in result["sentence"] and "None" not in result["sentence"]
    man = latest(docs)
    assert [f["role"] for f in man["files"]] == ["feed", "universe"] and man["counts"]["bars_tickers"] is None
    assert man["omitted"] == [{"role": "bars", "reason": af.BARS_OMITTED,
                               "bytes": man["omitted"][0]["bytes"]}] and man["omitted"][0]["bytes"] > 1000
    # the earlier publication's bars.json is not left to read as this one's
    assert not session_file(docs, "bars").exists()
    rows = feed_of(docs)["candidates"]["reaction"]
    assert all(r["bars"] == {"n": 0, "missing": af.BARS_OMITTED} and "bars" not in r["links"] for r in rows)
    assert feed_of(docs)["links"]["bars_file"] is None
    assert af.check(docs) == [] and af.served(docs)[-2:] == (
        f"agent/sessions/{man['session']}/feed.json", f"agent/sessions/{man['session']}/universe.json")


def test_the_runs_frames_fill_a_row_the_record_charts_no_series_for(tmp_path):
    data = record("full")
    series = data["bursts"][4]["series"]
    data["bursts"][4]["series"] = []
    provided = {data["bursts"][4]["ticker"]: series}
    bars = af.build_bars(data, "0" * 64, provided=provided)
    entry = bars["tickers"][data["bursts"][4]["ticker"]]
    assert entry["source"] == af.RUN_FRAMES and len(entry["rows"]) == af.BARS_SESSIONS
    # where the record carries a series, it is the record's: the feed never disagrees with its record
    other = {data["bursts"][0]["ticker"]: [dict(r, c=1.0) for r in data["bursts"][0]["series"]]}
    assert af.build_bars(data, "0" * 64, provided=other)["tickers"]["AAPL"]["source"] == af.RECORD_SERIES


# -------------------------------------------------------------------------- the manifest and the gate ---
def test_the_manifest_binds_every_file_and_companion_by_sha256(tmp_path):
    docs = docs_with(tmp_path, with_orders=True)
    (docs / "picks.json").write_bytes(page("full-picks"))
    (docs / "reader.json").write_bytes(b'{"reader": 1}\n')
    (docs / "orders-morning.json").write_bytes(b'{"m": 1}\n')
    assert write(docs)["status"] == af.DERIVED
    man = latest(docs)
    source = man["source"]
    sha = lambda name: hashlib.sha256((docs / name).read_bytes()).hexdigest()  # noqa: E731
    assert (source["data_sha256"], source["data_bytes"]) == (sha("data.json"), len(page("full")))
    assert (source["picks_sha256"], source["reader_sha256"], source["orders_sha256"]) == \
        (sha("picks.json"), sha("reader.json"), sha("orders.json"))
    assert source["orders_morning_sha256_at_write"] == sha("orders-morning.json") and source["fixture"] is True
    assert af.seal_holds(man) and man["mode"] == json.loads((docs / "orders.json").read_bytes())["mode"]
    assert [f["role"] for f in man["files"]] == ["feed", "bars", "universe"]
    assert (docs / "agent" / "sessions" / man["session"] / "manifest.json").read_bytes() == \
        (docs / "agent" / "latest.json").read_bytes()
    assert af.check(docs) == []
    (docs / "orders-morning.json").write_bytes(b'{"m": 2}\n')          # the morning replaces it: not held
    assert af.check(docs) == []


def test_the_mode_is_orders_own_only_when_orders_is_bound_to_this_record(tmp_path):
    docs = docs_with(tmp_path, with_orders=True)
    sha = hashlib.sha256(page("full")).hexdigest()
    assert af.read_orders(docs, sha)["mode"] == "paper" and af.read_orders(docs, sha)["orders_sha256"]
    doc = json.loads((docs / "orders.json").read_bytes())
    doc["mode"] = "live"
    (docs / "orders.json").write_bytes(json.dumps(doc).encode())
    assert af.read_orders(docs, sha)["mode"] == "live"
    unbound = af.read_orders(docs, "0" * 64)
    assert (unbound["mode"], unbound["orders_sha256"], unbound["night"]["status"], unbound["night"]["reason"]) == \
        ("paper", None, af.ORDERS_NOT_BOUND, "orders.json is bound to another record")
    assert unbound["basis"] == "no orders.json bound to this record: paper is the default"
    doc["mode"] = "margin"
    (docs / "orders.json").write_bytes(json.dumps(doc).encode())
    assert af.read_orders(docs, sha)["mode"] == "paper" and af.read_orders(docs, sha)["orders_sha256"]
    (docs / "orders.json").write_bytes(b"{not json")
    assert af.read_orders(docs, sha)["night"]["reason"] == "orders.json cannot be read"
    (docs / "orders.json").unlink()
    assert af.read_orders(docs, sha)["night"]["reason"] == "there is no orders.json"


@pytest.mark.parametrize("fault", ["byte", "rebound", "companion", "orders", "latest", "index", "symlink", "extra"])
def test_the_gates_check_refuses_a_feed_that_is_not_the_records(fault, tmp_path):
    docs = docs_with(tmp_path, with_orders=True)
    write(docs, membership=members())
    assert af.check(docs) == []
    feed_path = session_file(docs, "feed")
    if fault == "byte":
        feed_path.write_bytes(feed_path.read_bytes()[:-1] + b" ")
    elif fault == "rebound":
        (docs / "data.json").write_bytes(page("red"))
    elif fault == "companion":
        (docs / "picks.json").write_bytes(b"{}\n")
    elif fault == "orders":
        orders.discard_unbound(docs) or (docs / "orders.json").unlink()
    elif fault == "latest":
        man = latest(docs)
        man["run_id"] = "another"
        (docs / "agent" / "latest.json").write_bytes(af.encode(af.sealed({k: v for k, v in man.items()
                                                                           if k != "content_sha256"})))
    elif fault == "index":
        index = json.loads((docs / "agent" / "index.json").read_bytes())
        index["sessions"][latest(docs)["session"]]["manifest_sha256"] = "0" * 64
        (docs / "agent" / "index.json").write_bytes(af.encode(index))
    elif fault == "symlink":
        target = tmp_path / "elsewhere.json"
        target.write_bytes(feed_path.read_bytes())
        feed_path.unlink()
        feed_path.symlink_to(target)
    elif fault == "extra":
        feed = feed_of(docs)
        feed["candidates"]["reaction"][0]["order_line"] = "BUY"            # the feed adds no order field
        reseal_file(docs, "feed", feed)
    assert af.check(docs)


@pytest.mark.parametrize("drift", ["ticket", "stage", "breadth", "checks", "check_row", "check_dropped", "symbols",
                                   "bars", "order", "levels_role", "chart", "bars_summary", "missing"])
def test_the_gates_check_holds_each_statement_to_the_record(drift, tmp_path):
    docs = docs_with(tmp_path, "thin", with_orders=True)
    write(docs, membership=None)
    assert af.check(docs) == []
    feed, bars, uni = feed_of(docs), json.loads(session_file(docs, "bars").read_bytes()), \
        json.loads(session_file(docs, "universe").read_bytes())
    rows = feed["candidates"]["reaction"]
    if drift == "ticket":
        rows[1]["ticket"] = True
        rows[1]["levels_role"] = af.LEVELS_TICKET
    elif drift == "stage":
        rows[0]["funnel"]["stage"] = "ticket"
    elif drift == "breadth":
        feed["breadth_revisions"]["differ_count"] = 7
    elif drift == "checks":                      # no block files a row for AAPL: its checks are null, not a map of nulls
        rows[0]["name_checks"] = {name: None for name in af.CHECK_NAMES}
    elif drift == "check_row":                   # thin's sec_flags block files COIL's row
        feed["candidates"]["setting_up"][0]["name_checks"]["sec_flags"]["state"] = "clear?"
    elif drift == "check_dropped":
        feed["candidates"]["setting_up"][0]["name_checks"]["sec_flags"] = None
    elif drift == "symbols":
        uni["symbols"], uni["status"] = ["AAA"], af.MEMBERSHIP_RETAINED
        feed["universe"]["membership"] = af.MEMBERSHIP_RETAINED
    elif drift == "bars":
        bars["tickers"][rows[0]["ticker"]]["rows"][-1][3] += 1
    elif drift == "order":
        rows[0], rows[1] = rows[1], rows[0]
    elif drift == "levels_role":
        rows[1]["levels_role"] = af.LEVELS_TICKET
    elif drift == "chart":
        rows[1]["links"]["reader_chart"] = f"{brief.SITE_URL}evidence/{'a' * 64}.png"
    elif drift == "bars_summary":
        rows[1]["bars"] = {"n": 0, "missing": af.NO_FRAME}
    elif drift == "missing":
        bars["missing"]["ZZZ"] = {"reason": af.NO_FRAME}
    reseal_file(docs, "feed", feed)
    reseal_file(docs, "bars", bars)
    reseal_file(docs, "universe", uni)
    assert af.check(docs), drift


def test_the_gate_names_the_feed_and_refuses_one_bound_to_another_record(tmp_path):
    from tools import publish_dashboard
    root = tmp_path
    docs = docs_with(root, with_orders=True)
    assert publish_dashboard.agent_files(root) == ()
    write(docs, membership=members())
    session = latest(docs)["session"]
    assert publish_dashboard.agent_files(root) == (
        "agent/latest.json", "agent/index.json", f"agent/sessions/{session}/manifest.json",
        f"agent/sessions/{session}/feed.json", f"agent/sessions/{session}/bars.json",
        f"agent/sessions/{session}/universe.json")
    (docs / "data.json").write_bytes(page("next"))
    with pytest.raises(RuntimeError, match="agent feed"):
        publish_dashboard.agent_files(root)


def test_the_check_and_the_gate_need_only_the_standard_library(tmp_path):
    docs = docs_with(tmp_path, with_orders=True)
    write(docs, membership=members())
    code = ("import sys; sys.path.insert(0, sys.argv[1]); from src import agent_feed; "
            "import tools.publish_dashboard as gate; from pathlib import Path; "
            "found = agent_feed.check(Path(sys.argv[2]) / 'docs'); "
            "names = gate.agent_files(Path(sys.argv[2])); "
            "bad = [m for m in ('pandas', 'numpy', 'exchange_calendars', 'anthropic', 'resend', 'alpaca', 'src.plan', "
            "'src.provenance') if m in sys.modules]; "
            "print(found, len(names), bad); sys.exit(1 if bad or found or not names else 0)")
    done = subprocess.run([sys.executable, "-I", "-S", "-c", code, str(ROOT), str(tmp_path)],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr


def test_the_module_reads_no_clock_no_network_and_writes_only_under_docs_agent():
    source = (ROOT / "src" / "agent_feed.py").read_text()
    for banned in ("datetime.now", "time.time(", "utcnow", "urlopen", "import requests", "import socket", "os.environ",
                   "subprocess", "http.client", "from src import report"):
        assert banned not in source, banned
    assert source.count("write_bytes(") == 1 and source.count(".open(\"wb\")") == 1
    assert source.count(".open(\"xb\")") == 1                    # the set-aside index, beside itself
    assert "tempfile.TemporaryDirectory(prefix=STAGING_PREFIX, dir=agent)" in source


def test_the_schema_uses_only_what_the_checker_reads_and_refuses_an_order_field():
    root = af.schema()
    schema_check.check_definitions(root)
    assert set(root["$defs"]) >= {"feed", "bars", "universe", "index", "reaction_row", "setup_row"}
    assert root["$defs"]["reaction_row"]["additionalProperties"] is False
    assert root["$defs"]["setup_row"]["additionalProperties"] is False
    assert root["properties"]["version"] == {"const": af.VERSION}


# ------------------------------------------------------------------------------- the universe ---
def test_universe_changes_are_the_set_difference_and_each_status_says_why_not(tmp_path):
    docs = docs_with(tmp_path)
    first = members()
    write(docs, membership=first)
    assert feed_of(docs)["universe"]["changes"]["status"] == af.NO_PREVIOUS_FEED
    data = record("next")
    second = sorted(set(first) - {first[0]} | {"ZZNEW"})
    data["run"]["universe"].update(identity=universe.identity(second), size=len(second))
    write(docs, raw_of(data), membership=second)
    changes = feed_of(docs)["universe"]["changes"]
    assert (changes["status"], changes["added"], changes["removed"]) == (af.COMPARED, ["ZZNEW"], [first[0]])
    assert changes["against"]["session"] == "2026-09-10" and changes["against"]["is_previous_session"] is True
    assert af.check(docs) == []
    # the record's previous session is not the base: the difference spans more than one night
    gap = af.universe_changes({"symbols": second, "source_kind": "explicit"},
                              {"session": "2026-09-10", "source": {"data_sha256": "0" * 64}, "symbols": first,
                               "source_kind": "explicit"}, earlier=True, previous_session="2026-09-11")
    assert gap["status"] == af.COMPARED_ACROSS_GAP and "more than one night" in gap["sentence"]
    seed = af.universe_changes({"symbols": second, "source_kind": "seed"},
                               {"session": "2026-09-10", "source": {"data_sha256": "0" * 64}, "symbols": first,
                                "source_kind": "directory_live"}, earlier=True, previous_session="2026-09-10")
    assert seed["status"] == af.NOT_COMPARABLE and seed["added"] is None
    live = af.universe_changes({"symbols": second, "source_kind": "directory_cache"},
                               {"session": "2026-09-10", "source": {"data_sha256": "0" * 64}, "symbols": first,
                                "source_kind": "directory_live"}, earlier=True, previous_session="2026-09-10")
    assert live["status"] == af.COMPARED
    assert af.universe_changes({"symbols": None}, None, earlier=True, previous_session=None)["status"] == af.NOT_SUPPLIED
    assert af.universe_changes({"symbols": []}, None, earlier=True, previous_session=None)["status"] == af.NOT_RETAINED


def test_a_membership_that_is_not_the_records_or_not_supplied_is_said_so(tmp_path):
    data = record("full")
    uni = af.universe_file(data, "0" * 64, ["AAA", "BBB"])
    assert (uni["status"], uni["symbols"]) == (af.MEMBERSHIP_MISMATCH, None)
    assert af.universe_file(data, "0" * 64, None)["status"] == af.NOT_SUPPLIED
    held = af.universe_file(data, "0" * 64, list(reversed(members())))
    assert held["status"] == af.MEMBERSHIP_RETAINED and held["symbols"] == members()
    docs = docs_with(tmp_path)
    write(docs, membership=None)
    write(docs, page("next"), membership=members("next"))
    # the earlier session is archived without a membership: nothing to compare against
    assert feed_of(docs)["universe"]["changes"]["status"] == af.NOT_RETAINED


def test_an_archived_session_whose_files_do_not_hold_is_never_read_as_a_base(tmp_path, caplog):
    """A membership changed after it was written: the session no longer holds, so the next night compares against
    nothing of it. It is not dropped and not removed: it stays on disk and in the index, and the gate names it."""
    docs = docs_with(tmp_path)
    write(docs, membership=members())
    folder = docs / "agent" / "sessions" / "2026-09-10"
    uni = json.loads((folder / "universe.json").read_bytes())
    uni["symbols"] = uni["symbols"][1:]
    (folder / "universe.json").write_bytes(af.encode(uni))
    stored = json.loads((docs / "agent" / "index.json").read_bytes())["sessions"]["2026-09-10"]
    with caplog.at_level(logging.WARNING, logger="spicystock.agent_feed"):
        result = write(docs, page("next"), membership=members("next"))
    # an earlier session is archived and was not read: the feed says that, not that it carries no membership
    changes = feed_of(docs)["universe"]["changes"]
    assert changes["status"] == af.NOT_READ and changes["against"] is None
    assert changes["sentence"] == ("Universe changes are not given: 1 earlier retained session was not read (each "
                                   "does not hold, or was written under another version), and no other earlier "
                                   "session carries a readable membership.")
    assert result["archive"][af.NOT_HOLDING] == ["2026-09-10"] and "sessions 2026-09-10 do not hold" in caplog.text
    assert json.loads((folder / "universe.json").read_bytes()) == uni
    assert json.loads((docs / "agent" / "index.json").read_bytes())["sessions"]["2026-09-10"] == stored
    assert af.check(docs) == ["agent/sessions/2026-09-10 is not the session its index entry names: its directory, "
                              "manifest or named files do not hold"]


def test_a_hand_rewritten_manifest_whose_files_hold_is_read_again_and_compared_against(tmp_path, caplog):
    """A manifest the index does not name, over files it does name: the session's own directory is the archive's
    authority, so the next night re-derives the entry from it and compares the universe against it."""
    docs = docs_with(tmp_path)
    write(docs, membership=members())
    folder = docs / "agent" / "sessions" / "2026-09-10"
    man = json.loads((folder / "manifest.json").read_bytes())
    man["run_id"] = "another"
    (folder / "manifest.json").write_bytes(af.encode(af.sealed({k: v for k, v in man.items() if k != "content_sha256"})))
    with caplog.at_level(logging.WARNING, logger="spicystock.agent_feed"):
        result = write(docs, page("next"), membership=members("next"))
    assert result["archive"]["rederived"] == ["2026-09-10"] and "index entries for 2026-09-10" in caplog.text
    assert feed_of(docs)["universe"]["changes"]["against"]["session"] == "2026-09-10"
    assert af.check(docs) == []


def test_a_feed_that_fails_its_schema_or_names_a_credential_is_not_installed(tmp_path):
    data = record("full")
    data["bursts"][2]["rank"] = 0                                    # the schema's ranks start at one
    docs = docs_with(tmp_path, raw=raw_of(data))
    result = af.write_publication(docs)
    assert result["status"] == af.UNAVAILABLE and "feed fails its schema" in result["failure"]
    assert not (docs / "agent" / "sessions").exists()
    data = record("full")
    data["run"]["admission"]["by_basis"]["api_token"] = "x"   # a copied block's own name
    docs = docs_with(tmp_path / "b", raw=raw_of(data))
    result = af.write_publication(docs)
    assert result["status"] == af.UNAVAILABLE and "secret scan" in result["failure"]
    assert "api_token" not in result["failure"] and "api_token" not in latest(docs)["reason"]
    assert latest(docs)["status"] == af.UNAVAILABLE and af.check(docs) == []


def test_a_second_publication_of_a_session_replaces_its_files_and_names_what_it_supersedes(tmp_path):
    docs = docs_with(tmp_path)
    write(docs, membership=members())
    first = (docs / "agent" / "latest.json").read_bytes()
    write(docs, membership=members())                       # the same record again: the same bytes
    assert (docs / "agent" / "latest.json").read_bytes() == first and latest(docs)["supersedes"] is None
    data = record("full")
    data["run"]["published_at"] = "2026-09-11T03:00:00+00:00"
    write(docs, raw_of(data), membership=members())
    man = latest(docs)
    assert man["supersedes"]["manifest_sha256"] == hashlib.sha256(first).hexdigest()
    index = json.loads((docs / "agent" / "index.json").read_bytes())
    assert list(index["sessions"]) == ["2026-09-10"]
    assert feed_of(docs)["universe"]["changes"]["status"] == af.NO_PREVIOUS_FEED   # never against itself
    assert af.check(docs) == []


# ---------------------------------------------------------------------------- breadth revisions ---
def test_the_breadth_revisions_are_the_records_and_read_again_uncapped():
    data = record("thin")
    block = af.breadth_block(data)
    rev = data["scorecard_reading"]["breadth_revisions"]
    assert block["status"] == af.BREADTH_COPIED and block["differ_count"] == rev["differ_count"] == 1
    assert block["differ"] == rev["differ"] and block["differ_complete"] is True
    assert (block["compared"], block["not_compared"], block["sentence"]) == (rev["compared"], rev["not_retained"],
                                                                             rev["sentence"])
    # more revised sessions than the record names: the feed reads every one of them again
    history = data["breadth"]["history"]
    published = {row["date"]: {"up4": -1, "down4": row.get("down4"), "ratio_10d": row.get("ratio_10d")}
                 for row in history[-15:]}
    data["scorecard_reading"]["breadth_revisions"] = {**rev, "published": published, "differ_count": 15,
                                                      "differ": rev["differ"][:1]}
    block = af.breadth_block(data)
    assert block["differ_complete"] is True and len(block["differ"]) == 15
    assert [d["session"] for d in block["differ"]] == sorted(published, reverse=True)
    data["scorecard_reading"]["breadth_revisions"]["differ_count"] = 16      # the map does not give the count
    block = af.breadth_block(data)
    assert block["differ_complete"] is False and block["differ"] == rev["differ"][:1]
    del data["scorecard_reading"]
    assert af.breadth_block(data)["status"] == af.BREADTH_NOT_RECORDED


# ---------------------------------------------------------------------------------- retention ---
def archive_of(tmp_path: Path, sessions: list) -> Path:
    """An archive holding a session per name, each written from the full fixture moved to that session."""
    docs = docs_with(tmp_path)
    for session in sessions:
        data = record("full")
        data["run"]["session"] = data["run"]["expected_session"] = session
        write(docs, raw_of(data))
    return docs


def test_past_the_session_cap_the_oldest_session_gives_way_and_tonights_never(tmp_path, monkeypatch, caplog):
    monkeypatch.setattr(af, "SESSIONS_MAX", 3)
    docs = archive_of(tmp_path, ["2026-09-01", "2026-09-02", "2026-09-03"])
    assert sorted(json.loads((docs / "agent" / "index.json").read_bytes())["sessions"]) == \
        ["2026-09-01", "2026-09-02", "2026-09-03"]
    (docs / "agent" / "sessions" / "unknown").mkdir()
    (docs / "agent" / "sessions" / "unknown" / "note.txt").write_text("not the feed's")
    with caplog.at_level(logging.INFO, logger="spicystock.agent_feed"):
        result = write(docs, page("full"))
    assert result["archive"]["evicted"] == ["2026-09-01"] and "gave way" in caplog.text
    index = json.loads((docs / "agent" / "index.json").read_bytes())
    assert sorted(index["sessions"]) == ["2026-09-02", "2026-09-03", "2026-09-10"]
    assert not (docs / "agent" / "sessions" / "2026-09-01").exists()
    assert (docs / "agent" / "sessions" / "unknown" / "note.txt").exists()     # only what the index owned
    # a backfill of an older session keeps itself and lets the oldest other go
    data = record("full")
    data["run"]["session"] = data["run"]["expected_session"] = "2026-08-01"
    result = write(docs, raw_of(data))
    assert result["archive"]["evicted"] == ["2026-09-02"] and "2026-08-01" in result["archive"]["kept"]


def test_past_the_byte_cap_the_oldest_session_gives_way_and_tonight_alone_over_it_is_unavailable(tmp_path, monkeypatch):
    docs = archive_of(tmp_path, ["2026-09-01", "2026-09-02"])
    one = sum(p.stat().st_size for p in (docs / "agent" / "sessions" / "2026-09-01").iterdir())
    monkeypatch.setattr(af, "ARCHIVE_MAX_BYTES", 2 * one + one // 2)
    result = write(docs, page("full"))
    assert result["archive"]["evicted"] == ["2026-09-01"] and result["archive"]["bytes"] <= af.ARCHIVE_MAX_BYTES
    monkeypatch.setattr(af, "ARCHIVE_MAX_BYTES", one // 2)
    before = {p: p.read_bytes() for p in (docs / "agent" / "sessions").rglob("*") if p.is_file()}
    result = write(docs, page("red"))
    assert result["status"] == af.UNAVAILABLE and "alone is over" in result["failure"]
    assert latest(docs)["status"] == af.UNAVAILABLE and latest(docs)["files"] == []
    assert before == {p: p.read_bytes() for p in (docs / "agent" / "sessions").rglob("*") if p.is_file()}
    # the index was written under the first bound and an unavailable night rewrites none: the gate holds the
    # index's own bounds to the archive's (feed-confirm-6), so a bound that moved is named until the next derived
    # evening rewrites the index
    assert af.check(docs) == ["agent/index.json's sessions_max or bytes_max is not the archive's bound"]
    monkeypatch.setattr(af, "ARCHIVE_MAX_BYTES", 2 * one + one // 2)
    assert af.check(docs) == []


def test_a_session_that_cannot_be_removed_is_named_unindexed_and_removed_by_a_later_night(tmp_path, monkeypatch,
                                                                                           caplog):
    """regress-0, then feed-confirm-4 (fourth review): a removal retention decided and could not finish is
    recorded in index.json and finished on the next derived night; it is never admitted again first."""
    monkeypatch.setattr(af, "SESSIONS_MAX", 1)
    docs = archive_of(tmp_path, ["2026-09-01"])
    real = af._remove_session
    monkeypatch.setattr(af, "_remove_session", lambda agent, name: False)
    with caplog.at_level(logging.WARNING, logger="spicystock.agent_feed"):
        result = write(docs, page("full"))
    assert result["archive"]["stranded"] == ["2026-09-01"]
    assert feed_warnings(caplog) == [
        "Agent feed: the session directories 2026-09-01 gave way to retention and could not be removed; they are "
        "no longer indexed, index.json records each removal as pending, and the next derived night finishes it. "
        "The publication gate names each until then."]
    caplog.clear()
    index = json.loads((docs / "agent" / "index.json").read_bytes())
    assert list(index["sessions"]) == ["2026-09-10"] and index["pending_removal"] == ["2026-09-01"]
    assert any(p.startswith("agent/sessions/2026-09-01 is not the feed's") for p in af.check(docs))
    monkeypatch.setattr(af, "_remove_session", real)
    with caplog.at_level(logging.INFO, logger="spicystock.agent_feed"):
        result = write(docs, page("next"))
    # the pending removal is finished; the directory, which holds, is not admitted again on the way
    assert result["archive"]["finished"] == ["2026-09-01"] and result["archive"]["readmitted"] == []
    assert result["archive"]["evicted"] == ["2026-09-10"] and result["archive"]["stranded"] == []
    assert "removed the session directories 2026-09-01, which an earlier night's retention let go" in caplog.text
    assert not (docs / "agent" / "sessions" / "2026-09-01").exists() and af.check(docs) == []
    assert json.loads((docs / "agent" / "index.json").read_bytes())["pending_removal"] == []


def test_a_removal_that_half_finished_is_finished_by_the_next_derived_night(tmp_path, monkeypatch):
    """feed-confirm-4 (fourth review): a removal that deleted part of a session and then failed left a directory
    that no longer holds, out of the index, which no later night removed. The index records the removal as
    pending before anything is removed, and the next derived night finishes it."""
    monkeypatch.setattr(af, "SESSIONS_MAX", 2)
    docs = two_sessions(tmp_path)
    agent = docs / "agent"

    def half(path, *args, **kwargs):
        (Path(path) / "feed.json").unlink()
        raise OSError("device busy")
    monkeypatch.setattr(af, "shutil", types.SimpleNamespace(rmtree=half))   # the feed's rmtree alone: tempfile's stays real
    result = next_night(docs)
    assert result["archive"]["evicted"] == ["2026-09-10"] and result["archive"]["stranded"] == ["2026-09-10"]
    assert sorted(p.name for p in (agent / "sessions" / "2026-09-10").iterdir()) == \
        ["bars.json", "manifest.json", "universe.json"]
    assert stored_index(docs).keys() == {"2026-09-11", "2026-09-14"}
    assert json.loads((agent / "index.json").read_bytes())["pending_removal"] == ["2026-09-10"]
    assert af.check(docs) == [NOT_THE_FEEDS.format("2026-09-10")]
    monkeypatch.setattr(af, "shutil", shutil)
    # an unavailable night is not a derived one: the archive is left as it is, the removal still pending
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(af, "build_feed", lambda *a, **k: (_ for _ in ()).throw(KeyError("x")))
        data = record("next")
        data["run"]["session"] = "2026-09-15"
        (docs / "data.json").write_bytes(raw_of(data))
        assert af.write_publication(docs, membership=members("next"))["status"] == af.UNAVAILABLE
    assert (agent / "sessions" / "2026-09-10").is_dir()
    result = af.write_publication(docs, membership=members("next"))
    assert result["status"] == af.DERIVED and result["archive"]["finished"] == ["2026-09-10"]
    assert result["archive"]["unowned"] == [] and not (agent / "sessions" / "2026-09-10").exists()
    assert json.loads((agent / "index.json").read_bytes())["pending_removal"] == [] and af.check(docs) == []


def test_a_pending_removal_an_unreadable_index_records_is_finished_and_never_admitted_again(tmp_path, monkeypatch):
    """feed-confirm-0 with -4: a removal left pending, and then index.json made unreadable by one malformed entry.
    The index is rebuilt from the set-aside file, whose `pending_removal` still names the session: the rebuild
    does not index that directory again (it would stay on disk, named as not holding, until retention reached
    it), and the night finishes the removal."""
    monkeypatch.setattr(af, "SESSIONS_MAX", 2)
    docs = two_sessions(tmp_path)
    agent = docs / "agent"

    def half(path, *args, **kwargs):
        (Path(path) / "feed.json").unlink()
        raise OSError("device busy")
    monkeypatch.setattr(af, "shutil", types.SimpleNamespace(rmtree=half))   # the feed's rmtree alone: tempfile's stays real
    assert next_night(docs)["archive"]["stranded"] == ["2026-09-10"]
    monkeypatch.setattr(af, "shutil", shutil)
    index = json.loads((agent / "index.json").read_bytes())
    assert index["pending_removal"] == ["2026-09-10"]
    index["sessions"]["2026-09-11"] = None                          # one malformed entry: the index does not read
    (agent / "index.json").write_bytes(af.encode(index))
    assert "2026-09-10" not in af.rebuild_index(agent, index)["sessions"]
    assert "2026-09-10" in af.rebuild_index(agent)["sessions"]       # with nothing stored it is kept, as not holding
    data = record("next")
    data["run"]["session"] = data["run"]["expected_session"] = "2026-09-15"
    (docs / "data.json").write_bytes(raw_of(data))
    result = af.write_publication(docs, membership=members("next"))
    assert result["status"] == af.DERIVED and result["archive"]["finished"] == ["2026-09-10"]
    assert not (agent / "sessions" / "2026-09-10").exists() and "2026-09-10" not in stored_index(docs)
    assert json.loads((agent / "index.json").read_bytes())["pending_removal"] == []
    assert [p for p in af.check(docs) if "2026-09-10" in p] == []


def test_a_pending_removal_never_names_a_session_the_index_holds_or_tonights(tmp_path):
    """A pending removal is of a session retention let go: a name the index still holds, tonight's own session
    or a name that is no session date is never removed for being listed."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    index = json.loads((agent / "index.json").read_bytes())
    index["pending_removal"] = ["2026-09-10", "2026-09-14", "unknown", 7]
    (agent / "index.json").write_bytes(af.encode(index))
    (agent / "sessions" / "unknown").mkdir()
    assert af.pending_removals(index) == ["2026-09-14"]
    before = snapshot(agent / "sessions" / "2026-09-10")
    result = next_night(docs)                                        # tonight is 2026-09-14
    assert result["status"] == af.DERIVED and result["archive"]["finished"] == []
    assert snapshot(agent / "sessions" / "2026-09-10") == before and (agent / "sessions" / "unknown").is_dir()
    assert sorted(stored_index(docs)) == ["2026-09-10", "2026-09-11", "2026-09-14"]
    assert json.loads((agent / "index.json").read_bytes())["pending_removal"] == []


def test_a_session_holding_a_directory_of_its_own_is_still_removed_and_a_link_never_followed(tmp_path, monkeypatch):
    """A session directory holding a subdirectory could never be removed, the only shape a fresh checkout gives
    that strands one; a link in it is removed, never followed."""
    monkeypatch.setattr(af, "SESSIONS_MAX", 1)
    docs = archive_of(tmp_path, ["2026-09-01"])
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "keep.txt").write_text("not the feed's")
    folder = docs / "agent" / "sessions" / "2026-09-01"
    (folder / "inner").mkdir()
    (folder / "inner" / "note.txt").write_text("x")
    (folder / "inner" / "out").symlink_to(outside)
    result = write(docs, page("full"))
    assert result["archive"]["evicted"] == ["2026-09-01"] and result["archive"]["stranded"] == []
    assert not folder.exists() and (outside / "keep.txt").read_text() == "not the feed's"


def feed_warnings(caplog) -> list:
    """The warnings the feed's own logger wrote."""
    return [r.getMessage() for r in caplog.records
            if r.name == "spicystock.agent_feed" and r.levelno >= logging.WARNING]


def one_session_bytes(docs: Path, session: str) -> int:
    return sum(p.stat().st_size for p in (docs / "agent" / "sessions" / session).iterdir())


def test_the_session_cap_alone_letting_its_oldest_go_does_not_warn(tmp_path, caplog):
    """contract-4: thirty kept and the thirty-first goes is the archive's steady state, not a warning; the INFO
    line still states the archive against both caps."""
    names = [str(i) for i in range(af.SESSIONS_MAX)]
    full = {"kept": {n: 1 for n in names}, "bytes": af.SESSIONS_MAX, "stranded": []}
    with caplog.at_level(logging.INFO, logger="spicystock.agent_feed"):
        af._log_archive({**full, "evicted": [], "sessions_before": af.SESSIONS_MAX})
        af._log_archive({**full, "evicted": ["oldest"], "sessions_before": af.SESSIONS_MAX + 1})
    assert feed_warnings(caplog) == []
    assert "gave way" in caplog.text and "oldest" in caplog.text            # said, at INFO
    assert not af.byte_cap_warns({"evicted": ["oldest"], "sessions_before": af.SESSIONS_MAX + 1})
    assert af.byte_cap_took({"evicted": ["oldest"], "sessions_before": af.SESSIONS_MAX + 1}) == []
    # the same through an install: the session cap at three, three sessions held and tonight's a fourth
    caplog.clear()
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(af, "SESSIONS_MAX", 3)
        docs = archive_of(tmp_path, ["2026-09-01", "2026-09-02", "2026-09-03"])
        caplog.clear()
        with caplog.at_level(logging.INFO, logger="spicystock.agent_feed"):
            result = write(docs, page("full"))
        assert result["archive"]["evicted"] == ["2026-09-01"]
        assert result["archive"]["sessions_before"] == 4
        assert feed_warnings(caplog) == []
        assert (f"archive 3 of 3 sessions, {result['archive']['bytes']} of {af.ARCHIVE_MAX_BYTES} bytes"
                in result["sentence"])


def test_the_byte_cap_taking_a_session_the_session_cap_would_have_kept_warns_and_names_it(tmp_path, monkeypatch,
                                                                                          caplog):
    """contract-4: two sessions held, room for two and a half, and tonight's a third: the session cap keeps all
    three, so the byte cap took the oldest and the night's warning names it and the bytes against the cap."""
    docs = archive_of(tmp_path, ["2026-09-01", "2026-09-02"])
    one = one_session_bytes(docs, "2026-09-01")
    monkeypatch.setattr(af, "ARCHIVE_MAX_BYTES", 2 * one + one // 2)
    caplog.clear()                                           # the night measured alone, not the archive's setup
    with caplog.at_level(logging.INFO, logger="spicystock.agent_feed"):
        result = write(docs, page("full"))
    archive = result["archive"]
    assert archive["evicted"] == ["2026-09-01"] and archive["sessions_before"] == 3
    assert af.byte_cap_warns(archive) and af.byte_cap_took(archive) == ["2026-09-01"]
    warned = [w for w in feed_warnings(caplog) if "byte cap took" in w]
    assert len(warned) == 1
    assert "(2026-09-01)" in warned[0]
    assert f"{archive['bytes']} of {af.ARCHIVE_MAX_BYTES} bytes" in warned[0]
    assert f"in 2 of {af.SESSIONS_MAX} sessions" in warned[0]


def test_both_caps_at_once_warn_naming_only_the_byte_caps_session(tmp_path, monkeypatch, caplog):
    """contract-4: the session cap at three with three held and tonight's a fourth lets the oldest go; the byte
    cap, with room for two and a half, takes the next. The warning names the byte cap's session alone."""
    monkeypatch.setattr(af, "SESSIONS_MAX", 3)
    docs = archive_of(tmp_path, ["2026-09-01", "2026-09-02", "2026-09-03"])
    one = one_session_bytes(docs, "2026-09-01")
    monkeypatch.setattr(af, "ARCHIVE_MAX_BYTES", 2 * one + one // 2)
    caplog.clear()                                           # the night measured alone, not the archive's setup
    with caplog.at_level(logging.INFO, logger="spicystock.agent_feed"):
        result = write(docs, page("full"))
    archive = result["archive"]
    assert archive["evicted"] == ["2026-09-01", "2026-09-02"] and archive["sessions_before"] == 4
    assert af.byte_cap_took(archive) == ["2026-09-02"]
    warned = feed_warnings(caplog)
    assert len(warned) == 1 and "byte cap took 1 session(s)" in warned[0]
    assert "2026-09-02" in warned[0] and "2026-09-01" not in warned[0]
    assert "gave way" in caplog.text and "2026-09-01, 2026-09-02" in caplog.text   # both, at INFO


# ------------------------------------------------------------------------------------ failure ---
def test_a_derivation_that_fails_installs_the_unavailable_manifest_and_leaves_the_archive(tmp_path, monkeypatch):
    docs = docs_with(tmp_path)
    write(docs, membership=members())
    before = {p: p.read_bytes() for p in (docs / "agent" / "sessions").rglob("*") if p.is_file()}
    index = (docs / "agent" / "index.json").read_bytes()
    monkeypatch.setattr(af, "build_feed", lambda *a, **k: (_ for _ in ()).throw(KeyError("x")))
    result = write(docs, page("red"))
    assert result["status"] == af.UNAVAILABLE and result["failure"] == "KeyError"
    man = latest(docs)
    assert man["status"] == af.UNAVAILABLE and "(KeyError)" in man["reason"] and man["files"] == []
    assert man["source"]["data_sha256"] == hashlib.sha256(page("red")).hexdigest()
    assert before == {p: p.read_bytes() for p in (docs / "agent" / "sessions").rglob("*") if p.is_file()}
    assert (docs / "agent" / "index.json").read_bytes() == index
    assert af.check(docs) == [] and af.served(docs) == ("agent/latest.json", "agent/index.json")
    assert not [p for p in (docs / "agent").iterdir() if p.name.startswith(af.STAGING_PREFIX)]


def test_a_failed_replacement_restores_every_earlier_file_and_raises(tmp_path, monkeypatch):
    docs = docs_with(tmp_path)
    write(docs, membership=members())
    before = {p: p.read_bytes() for p in (docs / "agent").rglob("*") if p.is_file()}
    real, calls = os.replace, []

    def fail_third(src, dst):
        calls.append(dst)
        if len(calls) == 3:
            raise OSError("disk full")
        return real(src, dst)
    data = record("full")
    data["run"]["published_at"] = "2026-09-11T01:00:00+00:00"
    (docs / "data.json").write_bytes(raw_of(data))
    monkeypatch.setattr(os, "replace", fail_third)
    with pytest.raises(OSError):
        af.write_publication(docs, membership=members())
    monkeypatch.setattr(os, "replace", real)
    assert before == {p: p.read_bytes() for p in (docs / "agent").rglob("*") if p.is_file()}
    assert not [p for p in (docs / "agent").iterdir() if p.name.startswith(af.STAGING_PREFIX)]
    assert af.discard_unbound(docs) == ["agent/latest.json"]          # bound to the earlier record: removed


def test_discard_unbound_keeps_a_bound_latest_and_never_follows_a_link(tmp_path):
    docs = docs_with(tmp_path)
    assert af.discard_unbound(docs) == []
    write(docs)
    assert af.discard_unbound(docs) == [] and (docs / "agent" / "latest.json").exists()
    target = tmp_path / "outside.json"
    target.write_bytes((docs / "agent" / "latest.json").read_bytes())
    (docs / "agent" / "latest.json").unlink()
    (docs / "agent" / "latest.json").symlink_to(target)
    assert af.discard_unbound(docs) == ["agent/latest.json"] and target.exists()
    assert (docs / "agent" / "sessions").is_dir()                     # the archive stays


def test_the_installer_refuses_a_path_outside_its_directory_and_a_link_inside(tmp_path):
    agent = tmp_path / "agent"
    agent.mkdir()
    with pytest.raises(ValueError, match="not under"):
        af._install(agent, {tmp_path / "x.json": b"{}"})
    (tmp_path / "real").mkdir()
    (agent / "sessions").symlink_to(tmp_path / "real")
    with pytest.raises(ValueError, match="link"):
        af._install(agent, {agent / "sessions" / "y.json": b"{}"})
    assert not list((tmp_path / "real").iterdir()) and sorted(p.name for p in agent.iterdir()) == ["sessions"]


# ---------------------------------------------------------------------------- evidence pinning ---
def test_no_feed_file_names_an_evidence_object_and_one_that_would_is_refused(tmp_path):
    docs = docs_with(tmp_path)
    data = record("full")
    sources = {b["evidence"]["source"]["sha256"] for b in data["bursts"]}
    out = af.compose(docs, page("full"))
    for raw in out["files"].values():
        assert not af.names_pinned(raw, sources)
    (docs / "evidence").mkdir()
    (docs / "evidence" / f"{'c' * 64}.json.gz").write_bytes(b"x")
    assert "c" * 64 in af.pinned_names(docs, data) and sources <= af.pinned_names(docs, data)
    key = sorted(sources)[0]
    assert af.names_pinned(b'"' + key.encode() + b'"', sources) == [key]
    assert af.names_pinned(b"ff" + key.encode() + b"00", sources) == [key]          # inside a longer run
    assert af.names_pinned(key[:63].encode(), sources) == []
    data["bursts"][6]["name"] = key
    with pytest.raises(brief.Refusal, match="evidence object"):
        af.compose(docs_with(tmp_path / "b", raw=raw_of(data)), raw_of(data))


def test_a_reader_chart_is_linked_only_where_the_record_names_it_and_the_archive_holds_it(tmp_path):
    data = record("full")
    chart = "d" * 64
    data["bursts"][0]["evidence"]["reader_input"] = {"chart_sha256": chart}
    docs = docs_with(tmp_path, raw=raw_of(data))
    rows = af.compose(docs, raw_of(data))["feed"]["candidates"]["reaction"]
    assert "reader_chart" not in rows[0]["links"]
    (docs / "evidence").mkdir()
    (docs / "evidence" / f"{chart}.png").write_bytes(b"\x89PNG")
    write(docs)
    row = feed_of(docs)["candidates"]["reaction"][0]
    assert row["links"]["reader_chart"] == f"{brief.SITE_URL}evidence/{chart}.png"
    assert row["links"]["page"] == brief._link("bursts", "AAPL")
    assert af.check(docs) == []
    (docs / "evidence" / f"{chart}.png").unlink()
    assert any("reader chart" in p for p in af.check(docs))


# ----------------------------------------------------------------------- versions, determinism, CLI ---
def test_an_earlier_versions_manifest_is_held_to_its_binding_alone(tmp_path, monkeypatch):
    docs = docs_with(tmp_path)
    write(docs)
    feed_path = session_file(docs, "feed")
    feed_path.write_bytes(feed_path.read_bytes().replace(b'"kind":"feed"', b'"kind":"other"'))
    assert af.check(docs)
    monkeypatch.setattr(af, "VERSION", af.VERSION + 1)
    assert af.earlier_version((docs / "agent" / "latest.json").read_bytes()) == af.VERSION - 1
    assert af.check(docs) == []
    (docs / "data.json").write_bytes(page("red"))
    assert af.check(docs) == ["agent/latest.json is not bound to data.json"]


def test_the_same_record_gives_the_same_bytes(tmp_path):
    files = []
    for n in (1, 2):
        docs = docs_with(tmp_path / str(n), with_orders=True)
        write(docs, membership=members())
        files.append({p.relative_to(docs).as_posix(): p.read_bytes() for p in (docs / "agent").rglob("*")
                      if p.is_file()})
    assert files[0] == files[1]


def test_the_command_writes_offline_and_checks(tmp_path, capsys):
    docs = docs_with(tmp_path)
    assert af.main(["--docs", str(docs)]) == 0 and "agent feed:" in capsys.readouterr().out
    assert latest(docs)["counts"]["universe_changes"] == af.NOT_SUPPLIED
    assert af.main(["--docs", str(docs), "--check"]) == 0
    feed = feed_of(docs)
    feed["limits"] = ["changed"]
    reseal_file(docs, "feed", feed)
    assert af.check(docs) == []                     # the gate reads no fixed sentence
    assert af.main(["--docs", str(docs), "--check"]) == 1      # the full check re-derives every byte


def retained(docs: Path, row: dict, *, close_shift: float = 0.0) -> str:
    """Retain ``row``'s series as its source frame in docs/evidence, named as provenance names it, and point the
    row's evidence at it."""
    from src import provenance
    import gzip
    frame = {"version": provenance.VERSION, "type": "frame", "dates": [s["date"] for s in row["series"]],
             "columns": list(provenance.COLUMNS),
             "values": [[s[c] for s in row["series"]] for c in af.BAR_COLUMNS]}
    frame["values"][3][-1] += close_shift
    key = provenance.digest(frame)
    row["evidence"]["source"]["sha256"] = key
    (docs / "evidence").mkdir(exist_ok=True)
    (docs / "evidence" / f"{key}.json.gz").write_bytes(gzip.compress(json.dumps(frame).encode()))
    return key


def test_validate_cross_checks_the_bars_against_a_retained_source_frame(tmp_path):
    data = record("full")
    docs = docs_with(tmp_path)
    row = data["bursts"][0]
    retained(docs, row)
    reader = af.retained_rows(docs / "evidence")
    assert af._normal(reader(row), data["run"]["session"]) == af._normal(row["series"], data["run"]["session"])
    write(docs, raw_of(data))
    assert af.validate(docs)["status"] == af.DERIVED
    # a retained frame whose own name holds but whose bars are not the record's: the full check names it
    data = record("full")
    docs = docs_with(tmp_path / "b")
    retained(docs, data["bursts"][0], close_shift=1.0)
    write(docs, raw_of(data))
    assert af.check(docs) == []
    with pytest.raises(ValueError, match="retained source frame"):
        af.validate(docs)


def test_an_offline_rebuild_reads_a_retained_frame_for_a_row_the_record_charts_no_series_for(tmp_path):
    data = record("full")
    row = data["bursts"][3]
    docs = docs_with(tmp_path)
    retained(docs, row)
    tail = af._normal(row["series"], data["run"]["session"])
    row["series"] = []
    assert af.build_bars(data, "0" * 64)["missing"][row["ticker"]] == {"reason": af.NO_FRAME}
    write(docs, raw_of(data), offline=True)
    bars = json.loads(session_file(docs, "bars").read_bytes())
    entry = bars["tickers"][row["ticker"]]
    assert entry["source"] == af.RETAINED_FRAME
    assert [[r["date"], *[r[c] for c in af.BAR_COLUMNS]] for r in af.bars_rows(bars, row["ticker"])] == tail
    assert af.validate(docs)["status"] == af.DERIVED


def test_a_full_night_of_rows_and_bars_stays_inside_the_files_bounds():
    """The publication ceiling's design point is 3,581 bursts (tests/test_publication_ceiling.py). Sized from the
    largest rows across every golden archive (tests-10: the test read the red archive alone, whose rows are the
    smallest): a row no check block files for, at the design point, and the most rows the check blocks can file
    for (each block's own bound on the names it reads), each at the largest checked row, stay under the feed's
    bound; every bars entry likewise under the bars file's."""
    from src import candidate_checks, cross_check, earnings_risk, sec_flags
    from tests.fixtures.agent import generate
    plain, checked, per_ticker = [], [], []
    for name in generate.ARCHIVES:
        for folder in (GOLDEN / name / "sessions").iterdir():
            feed = json.loads((folder / "feed.json").read_bytes())
            for where in af.LISTS:
                for row in feed["candidates"][where]:
                    (plain if row["name_checks"] is None else checked).append(len(af.canonical(row)))
            bars = json.loads((folder / "bars.json").read_bytes())
            per_ticker += [len(af.canonical(e)) + 8 for e in bars["tickers"].values()]
    assert plain and checked
    design_point = 3581
    named = (candidate_checks.MAX_NAMES + sec_flags.MAX_NAMES + cross_check.MAX_NAMES
             + earnings_risk.MAX_TICKETS)
    assert max(plain) * (design_point - named) + max(checked) * named < af.FEED_MAX_BYTES
    assert max(per_ticker) * design_point < af.BARS_MAX_BYTES
    assert max(checked) < af.ROW_MAX_BYTES and max(plain) < max(checked)


def test_a_record_this_feed_cannot_read_is_refused_by_name(tmp_path):
    docs = docs_with(tmp_path, raw=b'{"not": "a record"}\n')
    result = af.write_publication(docs)
    assert result["status"] == af.UNAVAILABLE and "schema-2 record" in result["failure"]
    data = record("full")
    data["bursts"][0]["ticker"] = "lower case"
    docs = docs_with(tmp_path / "b", raw=raw_of(data))
    assert "usable ticker" in af.write_publication(docs)["failure"]
    # an index this code cannot read is set aside and rebuilt (contract-2): the night is derived
    index = docs / "agent" / "index.json"
    index.write_text("[]")
    data["bursts"][0]["ticker"] = "AAPL"
    result = write(docs, raw_of(data))
    assert result["status"] == af.DERIVED and result["set_aside"].startswith("index.json.unreadable-")


# ================================================================ the review of 25 November 2026 ===
# Each case below is a finding of the review by execution, reproduced before it was fixed. The finding's id is
# in the test's docstring.

PRE_ADMISSION_COMMIT = "e4063d25f58135942fbfb8a05a62c11f5299e634"     # the 30 October publication
PRE_ADMISSION_BLOB = "22e3474b85df3e1f060d7b2c8dace56989e3f320"


def _git(*args, check=True):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=check)


@pytest.fixture(scope="module")
def pre_admission() -> bytes:
    """The 30 October publication, from before the discovery-admission rule: no burst carries an admission block.
    Read out of git by commit and held to its blob; a shallow checkout (CI's) fetches exactly that commit, and the
    module fails with the reason when it cannot, never skips."""
    if _git("cat-file", "-e", f"{PRE_ADMISSION_COMMIT}^{{commit}}", check=False).returncode != 0:
        done = _git("fetch", "--quiet", "--no-tags", "--depth=1", "origin", PRE_ADMISSION_COMMIT, check=False)
        assert done.returncode == 0, f"the 30 October publication could not be fetched: {done.stderr.decode()}"
    assert _git("rev-parse", f"{PRE_ADMISSION_COMMIT}:docs/data.json").stdout.decode().strip() == PRE_ADMISSION_BLOB
    return _git("cat-file", "-p", f"{PRE_ADMISSION_COMMIT}:docs/data.json").stdout


def test_a_record_from_before_the_admission_rule_derives_and_reads_admitted(pre_admission, tmp_path):
    """fidelity-2, contract-3: a row with no admission block wrote `admission.reason: null`, which the schema
    refuses, so every publication before 4 November made the whole feed unavailable."""
    data = json.loads(pre_admission)
    assert data["bursts"] and not any("admission" in b for b in data["bursts"])
    docs = docs_with(tmp_path, raw=pre_admission)
    result = af.write_publication(docs)
    assert result["status"] == af.DERIVED, result["failure"]
    rows = feed_of(docs)["candidates"]["reaction"]
    assert len(rows) == len(data["bursts"])
    assert all(r["admission"] == {"basis": None, "admitted": True} for r in rows)
    assert af.check(docs) == []
    # a constructed one: the full night with its admission blocks dropped
    data = record("full")
    for b in data["bursts"]:
        b.pop("admission")
    docs = docs_with(tmp_path / "b", raw=raw_of(data))
    assert af.write_publication(docs)["status"] == af.DERIVED
    assert all(r["admission"] == {"basis": None, "admitted": True} for r in feed_of(docs)["candidates"]["reaction"])


# ------------------------------------------------------------------------------- orders.json's word ---
def _orders_tickets(docs: Path) -> dict:
    doc = json.loads((docs / "orders.json").read_bytes())
    return {(t["setup_type"], t["symbol"]): t for t in doc["tickets"]}, doc


@pytest.mark.parametrize("name", ["full", "next", "yellow", "degraded", "notrade", "closed", "early", "revised"])
def test_a_ticket_row_carries_orders_own_status_and_reasons(name, tmp_path):
    """fidelity-0: a row read `ticket: true` with its levels and shares while orders.json held it for review or
    did not allow the night, and nothing in the feed said so."""
    docs = docs_with(tmp_path, name, with_orders=True)
    write(docs)
    feed = feed_of(docs)
    tickets, doc = _orders_tickets(docs)
    night = feed["night"]["orders"]
    assert (night["status"], night["trade_allowed"], night["mode"], night["version"]) == \
        (af.ORDERS_BOUND, doc["trade_allowed"], doc["mode"], doc["version"])
    assert night["sha256"] == hashlib.sha256((docs / "orders.json").read_bytes()).hexdigest()
    assert night["reasons"] == [{"scope": r["scope"], "code": r["code"]} for r in doc["reasons"]]
    kinds = {"reaction": "burst", "setting_up": "anticipation", "also_quiet": "anticipation"}
    seen = set()
    for where in af.LISTS:
        for row in feed["candidates"][where]:
            if not row["ticket"]:
                assert "orders" not in row, (where, row["ticker"])
                continue
            t = tickets[(kinds[where], row["ticker"])]
            assert row["orders"] == {"status": t["status"], "reasons": t["reasons"], "ticket_id": t["id"],
                                     "night_trade_allowed": doc["trade_allowed"],
                                     "night_reasons": [r["code"] for r in doc["reasons"] if r["scope"] == "night"]}
            seen.add((kinds[where], row["ticker"]))
    assert seen == set(tickets)


@pytest.mark.parametrize("symbol", ["NVDA", "COIL"])
def test_a_ticket_row_whose_levels_are_not_the_bound_orders_tickets_is_never_written(symbol, tmp_path):
    """feed-consumer-0 (fourth review): a ticket row repeats its plan's trigger, limit, stop and shares, and the
    handoff's ticket was written from the same plan. Where the bound orders.json ticket names other numbers, the
    evening writes no feed that says both: tonight's feed is unavailable, by name, and the gate accepts that."""
    docs = docs_with(tmp_path, "next", with_orders=True)
    write(docs)
    assert latest(docs)["status"] == af.DERIVED and af.check(docs) == []     # the plan and the handoff agree
    docs = docs_with(tmp_path / "b", "next", with_orders=True)
    doc = json.loads((docs / "orders.json").read_bytes())
    ticket = next(t for t in doc["tickets"] if t["symbol"] == symbol)
    ticket["protective_stop"]["stop_price"] = round(ticket["protective_stop"]["stop_price"] - 1, 2)
    (docs / "orders.json").write_bytes(orders.encode(doc))
    got = write(docs)
    assert got["status"] == af.UNAVAILABLE
    assert got["failure"] == "a ticket row's levels are not the bound orders.json ticket's"
    assert latest(docs)["status"] == af.UNAVAILABLE and af.check(docs) == []
    assert "the evening writes no feed that says both: that night's feed is `unavailable`" in flat(GUIDE)


def test_a_go_ticket_on_a_night_orders_json_does_not_allow_carries_the_nights_verdict(tmp_path):
    """regress-1: with the night's inputs incomplete, orders.json said trade_allowed false and listed NVDA `go`;
    the feed's row read status `go` with no reasons, and only night.orders said the night allowed nothing."""
    docs = docs_with(tmp_path, "next", with_orders=True)
    doc = json.loads((docs / "orders.json").read_bytes())
    nvda = next(t for t in doc["tickets"] if t["symbol"] == "NVDA")
    doc["trade_allowed"] = False
    doc["reasons"] = [{"scope": "night", "code": "market_inputs_incomplete"}, {"scope": "COIL", "code": "sec_unknown"},
                      *[r for r in doc["reasons"] if r["scope"] != "night"]]
    nvda.update(status="go", reasons=[])
    (docs / "orders.json").write_bytes(orders.encode(doc))
    write(docs)
    row = next(r for r in feed_of(docs)["candidates"]["reaction"] if r["ticker"] == "NVDA")
    assert row["orders"]["status"] == "go" and row["orders"]["reasons"] == []
    assert row["orders"]["night_trade_allowed"] is False
    assert row["orders"]["night_reasons"] == ["market_inputs_incomplete"]   # the night's alone, not COIL's
    assert af.check(docs) == []
    # the feed's words say a row's status is the ticket's own and that such a night cancels every ticket
    assert "cancels every ticket, whatever its status" in af.ORDERS_NOTE and "orders.entry_decisions()" in af.ORDERS_NOTE
    assert "cancels every ticket, whatever its status" in " ".join(af.READ_FIRST)
    # orders.json files its night reasons under the scope the feed reads
    assert {r["scope"] for r in json.loads(orders.encode(doc))["reasons"]} >= {af.NIGHT_SCOPE}


def test_a_ticket_row_says_not_bound_or_not_listed_where_orders_json_cannot_speak_for_it(tmp_path):
    """fidelity-0: with no orders.json, or one bound to another record, a ticket row says `not_bound`; where
    orders.json is bound and lists no ticket for the row, `not_listed`."""
    docs = docs_with(tmp_path)
    write(docs)
    aapl = feed_of(docs)["candidates"]["reaction"][0]
    assert aapl["ticker"] == "AAPL" and aapl["ticket"] is True and aapl["orders"] == {"status": af.ORDERS_NOT_BOUND}
    assert feed_of(docs)["night"]["orders"]["status"] == af.ORDERS_NOT_BOUND
    assert feed_of(docs)["night"]["orders"]["reason"] == "there is no orders.json"
    # bound to another record
    other = docs_with(tmp_path / "o", "next", with_orders=True)
    (docs / "orders.json").write_bytes((other / "orders.json").read_bytes())
    write(docs)
    assert feed_of(docs)["candidates"]["reaction"][0]["orders"] == {"status": af.ORDERS_NOT_BOUND}
    assert feed_of(docs)["night"]["orders"]["reason"] == "orders.json is bound to another record"
    # bound, and listing no ticket for the row
    orders.write_publication(docs)
    doc = json.loads((docs / "orders.json").read_bytes())
    doc["tickets"] = []
    (docs / "orders.json").write_bytes(orders.encode(doc))
    write(docs)
    assert feed_of(docs)["candidates"]["reaction"][0]["orders"] == {
        "status": af.ORDERS_NOT_LISTED, "night_trade_allowed": doc["trade_allowed"],
        "night_reasons": [r["code"] for r in doc["reasons"] if r["scope"] == "night"]}
    assert af.check(docs) == []


def test_the_feeds_first_words_say_a_ticket_is_not_permission():
    """fidelity-0, words-8, words-9."""
    text = " ".join(af.READ_FIRST)
    assert "not permission to enter" in text and "only orders.json and orders-morning.json say" in text
    assert "repeats its plan's prices and share count" in text and "in orders.json alone" in text
    assert "Paper only" not in text and "only the go-live gate can make orders.json live" in text
    assert "nothing else" not in text
    assert "`ticket` alone never does" in af.ORDERS_NOTE


@pytest.mark.parametrize("fault", ["row_status", "row_reasons", "row_on_research", "night_allowed", "night_mode",
                                   "feed_mode", "feed_mode_basis", "manifest_mode"])
def test_the_gate_holds_every_word_of_orders_json_and_the_mode(fault, tmp_path):
    """fidelity-0, tests-0: the gate held the manifest's mode but never feed.json's, and nothing of orders.json's
    verdicts, so a feed.json reading `live` or a ticket reading `go` over a paper orders.json was served."""
    docs = docs_with(tmp_path, "next", with_orders=True)
    write(docs)
    assert af.check(docs) == []
    feed = feed_of(docs)
    rows = feed["candidates"]["reaction"]
    coil = next(r for r in rows if r["ticker"] == "COIL")
    assert coil["orders"]["status"] == orders.HUMAN_REVIEW and feed["mode"] == "paper"
    if fault == "row_status":
        coil["orders"]["status"] = orders.GO
    elif fault == "row_reasons":
        coil["orders"]["reasons"] = []
    elif fault == "row_on_research":
        feed["candidates"]["also_quiet"][0]["orders"] = {"status": orders.GO}
    elif fault == "night_allowed":
        feed["night"]["orders"]["trade_allowed"] = not feed["night"]["orders"]["trade_allowed"]
    elif fault == "night_mode":
        feed["night"]["orders"]["mode"] = "live"
    elif fault == "feed_mode":
        feed["mode"] = "live"
    elif fault == "feed_mode_basis":
        feed["mode_basis"] = "orders.json, bound to this record, and live"
    if fault == "manifest_mode":
        man = latest(docs)
        man["mode"] = "live"
        raw = af.encode(af.sealed({k: v for k, v in man.items() if k != "content_sha256"}))
        (docs / "agent" / "latest.json").write_bytes(raw)
        (docs / "agent" / "sessions" / man["session"] / "manifest.json").write_bytes(raw)
        reindex(docs, man["session"])
        assert "agent/latest.json's mode is not the committed orders.json's" in af.check(docs)
        return
    reseal_file(docs, "feed", feed)
    found = af.check(docs)
    want = {"row_status": "a ticket row's orders status is not the committed orders.json's",
            "row_reasons": "a ticket row's orders status is not the committed orders.json's",
            "row_on_research": "a ticket row's orders status is not the committed orders.json's",
            "night_allowed": "the feed's reading of orders.json is not the committed orders.json's",
            "night_mode": "the feed's reading of orders.json is not the committed orders.json's",
            "feed_mode": "feed.json's mode is not its manifest's",
            "feed_mode_basis": "feed.json's mode is not its manifest's"}[fault]
    assert want in found, found


def test_the_feeds_mode_and_its_basis_are_the_manifests_and_orders_own(tmp_path):
    """tests-0: the mode, asserted by name and not only through the golden bytes."""
    docs = docs_with(tmp_path, with_orders=True)
    write(docs)
    man, feed = latest(docs), feed_of(docs)
    doc = json.loads((docs / "orders.json").read_bytes())
    assert feed["mode"] == man["mode"] == doc["mode"] == "paper"
    assert feed["mode_basis"] == man["mode_basis"] == "orders.json, bound to this record"
    doc["mode"] = "live"
    (docs / "orders.json").write_bytes(orders.encode(doc))
    write(docs)
    assert feed_of(docs)["mode"] == latest(docs)["mode"] == "live"
    assert feed_of(docs)["night"]["orders"]["mode"] == "live"


# --------------------------------------------------------------------------------- the event registry ---
def test_an_also_quiet_rows_event_is_the_records_archived_registry(tmp_path):
    """fidelity-3: an also-quiet row's `event` was always null, though the record archives the registry a
    plan-less row is read against."""
    data = record("next")
    vrt = data["watchlist"]["also_quiet"][0]
    assert vrt["ticker"] == "VRT"
    quiet = af.compose(docs_with(tmp_path, raw=raw_of(data)), raw_of(data))["feed"]["candidates"]["also_quiet"][0]
    assert quiet["event"] == {"status": "not_in_registry", "blocked": False}
    vrt["ticker"] = "ACVA"                                  # a name the archived registry holds an event for
    for row in data["candidate_checks"]["rows"]:
        if row["ticker"] == "VRT":
            row["ticker"] = "ACVA"
    quiet = af.compose(docs_with(tmp_path / "b", raw=raw_of(data)), raw_of(data))["feed"]["candidates"]["also_quiet"][0]
    assert quiet["event"]["blocked"] is True and quiet["event"]["status"] == "known_event"
    del data["rules"]["event_risk"]["registry"]              # a record that archives none: not checked, never clear
    quiet = af.compose(docs_with(tmp_path / "c", raw=raw_of(data)), raw_of(data))["feed"]["candidates"]["also_quiet"][0]
    assert quiet["event"] is None
    assert "null" in " ".join(af.LIMITS) and "never clear" in " ".join(af.LIMITS)


# --------------------------------------------------------------------------------- the whole archive ---
def two_sessions(tmp_path: Path) -> Path:
    docs = docs_with(tmp_path, with_orders=True)
    write(docs, membership=members())
    (docs / "data.json").write_bytes(page("next"))
    orders.write_publication(docs)
    write(docs, membership=members("next"))
    assert af.check(docs) == [] and latest(docs)["session"] == "2026-09-11"
    return docs


@pytest.mark.parametrize("fault", ["feed_byte", "bars_byte", "universe_gone", "manifest_byte", "dir_gone",
                                   "index_hash", "index_bytes", "stray_session", "stray_file", "link"])
def test_the_gate_holds_every_archived_session_to_its_index(fault, tmp_path):
    """contract-0: the gate and --check held only tonight's session; an archived session could drift, vanish or
    lose its directory, or its index entry be wrong, and both still passed."""
    docs = two_sessions(tmp_path)
    older = docs / "agent" / "sessions" / "2026-09-10"
    index_path = docs / "agent" / "index.json"
    if fault in ("feed_byte", "bars_byte", "manifest_byte"):
        path = older / {"feed_byte": "feed.json", "bars_byte": "bars.json", "manifest_byte": "manifest.json"}[fault]
        path.write_bytes(path.read_bytes()[:-1] + b" ")
    elif fault == "universe_gone":
        (older / "universe.json").unlink()
    elif fault == "dir_gone":
        shutil.rmtree(older)
    elif fault in ("index_hash", "index_bytes"):
        index = json.loads(index_path.read_bytes())
        index["sessions"]["2026-09-10"]["manifest_sha256" if fault == "index_hash" else "bytes"] = \
            "0" * 64 if fault == "index_hash" else 1
        index_path.write_bytes(af.encode(index))
    elif fault == "stray_session":
        shutil.copytree(older, docs / "agent" / "sessions" / "2026-09-01")
    elif fault == "stray_file":
        (docs / "agent" / "notes.txt").write_text("not the feed's")
    elif fault == "link":
        (docs / "agent" / "sessions" / "2026-09-11" / "extra.json").symlink_to(older / "feed.json")
    found = af.check(docs)
    assert found, fault
    expect = {"feed_byte": "agent/sessions/2026-09-10 is not the session its index entry names",
              "bars_byte": "agent/sessions/2026-09-10 is not the session its index entry names",
              "universe_gone": "agent/sessions/2026-09-10 is not the session its index entry names",
              "manifest_byte": "agent/index.json's entry for 2026-09-10 is not its session's manifest and files",
              "dir_gone": "agent/sessions/2026-09-10 is not the session its index entry names",
              "index_hash": "agent/index.json's entry for 2026-09-10 is not its session's manifest and files",
              "index_bytes": "agent/index.json's entry for 2026-09-10 is not its session's manifest and files",
              "stray_session": "agent/sessions/2026-09-01 is not the feed's",
              "stray_file": "agent/notes.txt is not the feed's",
              "link": "agent/sessions/2026-09-11/extra.json is a link"}[fault]
    assert any(p.startswith(expect) for p in found), found
    from tools import publish_dashboard
    with pytest.raises(RuntimeError, match="agent feed"):
        publish_dashboard.agent_files(tmp_path)
    with pytest.raises(ValueError):
        af.validate(docs)


@pytest.mark.parametrize("fault", ["zero_hash", "no_bytes", "extra_key", "string_bytes", "string_version"])
def test_a_wrong_archived_entry_is_read_again_off_its_session_by_the_next_night(fault, tmp_path, caplog):
    """contract-0, confirm-a-2, regress-0: a later evening copied an archived session's wrong index entry forward
    every night, so the gate stayed red until a person edited index.json."""
    docs = two_sessions(tmp_path)
    index_path = docs / "agent" / "index.json"
    index = json.loads(index_path.read_bytes())
    right = dict(index["sessions"]["2026-09-10"])
    entry = index["sessions"]["2026-09-10"]
    if fault == "zero_hash":
        entry["manifest_sha256"] = "0" * 64
    elif fault == "no_bytes":
        del entry["bytes"]
    elif fault == "extra_key":
        entry["note"] = "x"
    elif fault == "string_bytes":
        entry["bytes"] = str(entry["bytes"])
    else:
        entry["version"] = "1"
    index_path.write_bytes(af.encode(index))
    assert af.check(docs)                                              # red before the night
    data = record("next")
    data["run"]["published_at"] = "2026-09-12T03:00:00+00:00"
    with caplog.at_level(logging.WARNING, logger="spicystock.agent_feed"):
        result = write(docs, raw_of(data), membership=members("next"))
    assert result["archive"]["rederived"] == ["2026-09-10"] and "index entries for 2026-09-10" in caplog.text
    assert json.loads(index_path.read_bytes())["sessions"]["2026-09-10"] == right
    assert af.check(docs) == []


def test_the_universe_is_compared_against_a_session_whose_entry_the_next_night_heals(tmp_path):
    """confirm-a-2: a zeroed entry made the universe base skip the newest earlier session on disk, while the
    wrong entry was carried on."""
    docs = two_sessions(tmp_path)
    index_path = docs / "agent" / "index.json"
    index = json.loads(index_path.read_bytes())
    index["sessions"]["2026-09-11"]["manifest_sha256"] = "0" * 64
    index_path.write_bytes(af.encode(index))
    data = record("next")
    data["run"]["session"] = data["run"]["expected_session"] = "2026-09-14"
    write(docs, raw_of(data), membership=members("next"))
    assert feed_of(docs)["universe"]["changes"]["against"]["session"] == "2026-09-11"
    assert af.check(docs) == []


def snapshot(folder: Path) -> dict:
    """Every file under ``folder`` with its bytes."""
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file()}


def next_night(docs: Path, session: str = "2026-09-14", **kwargs) -> dict:
    """The `next` fixture moved to ``session``, written as an evening writes it."""
    data = record("next")
    data["run"]["session"] = data["run"]["expected_session"] = session
    return write(docs, raw_of(data), membership=members("next"), **kwargs)


def stored_index(docs: Path) -> dict:
    return json.loads((docs / "agent" / "index.json").read_bytes())["sessions"]


NOT_ITS_ENTRY = "agent/sessions/{} is not the session its index entry names: its directory, manifest or named files " \
                "do not hold"
NOT_THE_FEEDS = "agent/sessions/{} is not the feed's: the archive holds latest.json, index.json and the files its " \
                "indexed sessions' manifests name"


def test_an_indexed_session_that_does_not_hold_stays_on_disk_and_in_the_index_and_is_named(tmp_path, caplog):
    """regress-0 (third review): an archived file changed after it was written. The next night dropped the session
    from the index and removed its directory; it now leaves both exactly as stored, and the gate names it."""
    docs = two_sessions(tmp_path)
    older = docs / "agent" / "sessions" / "2026-09-10"
    (older / "bars.json").write_bytes((older / "bars.json").read_bytes()[:-1] + b" ")
    before, stored = snapshot(older), stored_index(docs)["2026-09-10"]
    with caplog.at_level(logging.WARNING, logger="spicystock.agent_feed"):
        result = next_night(docs)
    assert result["status"] == af.DERIVED and snapshot(older) == before
    assert sorted(stored_index(docs)) == ["2026-09-10", "2026-09-11", "2026-09-14"]
    assert stored_index(docs)["2026-09-10"] == stored
    assert af.check(docs) == [NOT_ITS_ENTRY.format("2026-09-10")]
    assert result["archive"][af.NOT_HOLDING] == ["2026-09-10"]
    assert result["archive"]["evicted"] == [] and result["archive"]["stranded"] == []
    assert "sessions 2026-09-10 do not hold" in caplog.text and "nothing was removed" in caplog.text
    # and the night after: still there, still named
    next_night(docs, "2026-09-15")
    assert snapshot(older) == before and af.check(docs) == [NOT_ITS_ENTRY.format("2026-09-10")]


def test_a_lowered_byte_bound_leaves_every_archived_session_on_disk_and_indexed_and_named(tmp_path, monkeypatch):
    """regress-0 (third review): a release that tightens a rule (here bars.json's byte bound, lowered under every
    archived file) made the next evening drop and delete the whole archive, with the gate green afterwards. Every
    archived directory now stays on disk and in the index as stored, and the gate names each until a person acts."""
    docs = two_sessions(tmp_path)
    sessions = docs / "agent" / "sessions"
    sizes = [p.stat().st_size for p in sessions.glob("*/bars.json")]
    before, stored = snapshot(sessions), stored_index(docs)
    low = min(sizes) - 1
    monkeypatch.setattr(af, "BARS_MAX_BYTES", low)
    monkeypatch.setitem(af.ROLE_MAX_BYTES, "bars", low)
    assert af.session_entry(docs / "agent", "2026-09-10") is None and af.session_entry(docs / "agent", "2026-09-11") is None
    result = next_night(docs)
    assert result["status"] == af.DERIVED
    assert {name: raw for name, raw in snapshot(sessions).items() if not name.startswith("2026-09-14/")} == before
    assert sorted(stored_index(docs)) == ["2026-09-10", "2026-09-11", "2026-09-14"]
    assert {name: stored_index(docs)[name] for name in stored} == stored
    found = af.check(docs)
    assert NOT_ITS_ENTRY.format("2026-09-10") in found and NOT_ITS_ENTRY.format("2026-09-11") in found
    assert result["archive"][af.NOT_HOLDING] == ["2026-09-10", "2026-09-11"] and result["archive"]["evicted"] == []
    # neither archived session is the universe's base: both are archived, neither holds, and the feed says they
    # were not read, never that they carry no membership
    assert feed_of(docs)["universe"]["changes"]["status"] == af.NOT_READ
    assert "2 earlier retained sessions were not read" in feed_of(docs)["universe"]["changes"]["sentence"]


def unsealed(man: dict) -> bytes:
    return af.encode(man)


def resealed(man: dict) -> bytes:
    return af.encode(af.sealed({k: v for k, v in man.items() if k != "content_sha256"}))


def hand_edit(folder: Path, fault: str) -> None:
    """One hand edit of an archived session's manifest, each leaving a manifest that agrees with the files it
    names: the manifest's own rules are what refuse it."""
    man = json.loads((folder / "manifest.json").read_bytes())
    if fault == "seal":
        man["run_id"] = "edited by hand"
        raw = unsealed(man)
    elif fault == "fewer_files":
        man["files"] = [f for f in man["files"] if f["role"] == "universe"]
        (folder / "feed.json").unlink()
        (folder / "bars.json").unlink()
        raw = resealed(man)
    elif fault == "unavailable":
        man.update(status=af.UNAVAILABLE, reason="x")
        raw = resealed(man)
    elif fault == "kind":
        man["kind"] = "index"
        raw = resealed(man)
    elif fault == "feed_twice":
        man["files"] = [*man["files"], next(f for f in man["files"] if f["role"] == "feed")]
        raw = resealed(man)
    elif fault == "bars_left_out_unsaid":
        man["files"] = [f for f in man["files"] if f["role"] != "bars"]
        (folder / "bars.json").unlink()
        raw = resealed(man)
    elif fault == "feed_left_out":
        man["files"] = [f for f in man["files"] if f["role"] != "feed"]
        man["omitted"] = [{"role": "feed", "reason": af.BARS_OMITTED, "bytes": 1}]
        (folder / "feed.json").unlink()
        raw = resealed(man)
    elif fault == "version_as_true":
        man["version"] = True
        raw = resealed(man)
    elif fault == "omitted_gone":
        del man["omitted"]                      # every file named, and no word on what was left out
        raw = resealed(man)
    else:
        raise AssertionError(fault)
    (folder / "manifest.json").write_bytes(raw)


HAND_EDITS = ("seal", "fewer_files", "unavailable", "kind", "feed_twice", "bars_left_out_unsaid", "feed_left_out",
              "version_as_true", "omitted_gone")


@pytest.mark.parametrize("fault", HAND_EDITS)
def test_a_hand_edited_manifest_is_never_adopted_and_stays_red_and_on_disk(fault, tmp_path):
    """regress-1 (third review): the evening adopted any manifest that agreed with the files it named, so a
    hand-edited session with a broken seal, missing files or an unavailable status healed to a green gate. The
    stored entry now stays, the directory stays, and the gate stays red."""
    docs = two_sessions(tmp_path)
    folder = docs / "agent" / "sessions" / "2026-09-10"
    hand_edit(folder, fault)
    before, stored = snapshot(folder), stored_index(docs)["2026-09-10"]
    assert af.session_entry(docs / "agent", "2026-09-10") is None
    assert af.check(docs) == [NOT_ITS_ENTRY.format("2026-09-10")]
    result = next_night(docs)
    assert result["status"] == af.DERIVED and result["archive"]["rederived"] == []
    assert snapshot(folder) == before and stored_index(docs)["2026-09-10"] == stored
    assert af.check(docs) == [NOT_ITS_ENTRY.format("2026-09-10")]
    assert result["archive"][af.NOT_HOLDING] == ["2026-09-10"]
    with pytest.raises(ValueError):
        af.validate(docs)


def test_a_manifest_that_leaves_bars_out_by_name_holds(tmp_path, monkeypatch):
    """The one shape with two files that holds: bars.json left out over its bound, the manifest's `omitted` saying
    so."""
    docs = docs_with(tmp_path)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(af, "BARS_MAX_BYTES", 10)
        write(docs, membership=members())
    man = latest(docs)
    assert [f["role"] for f in man["files"]] == ["feed", "universe"] and man["omitted"][0]["role"] == "bars"
    assert af.session_entry(docs / "agent", "2026-09-10") is not None
    result = write(docs, page("next"), membership=members("next"))
    assert af.check(docs) == [] and feed_of(docs)["universe"]["changes"]["against"]["session"] == "2026-09-10"
    assert result["archive"].get(af.NOT_HOLDING, []) == []


@pytest.mark.parametrize("fault", ["unavailable_manifest", "seal", "fewer_files", "another_session"])
def test_an_unowned_directory_that_does_not_hold_is_never_admitted_and_never_removed(fault, tmp_path, caplog):
    """regress-1 and regress-0 (third review): a session-named directory the index does not own was admitted when
    its manifest merely agreed with the files it named (an unavailable manifest naming none among them), and was
    removed when it did not. One that does not hold is now left on disk as it is and named by the gate."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    folder = agent / "sessions" / "2026-09-09"
    if fault == "unavailable_manifest":
        folder.mkdir()
        man = dict(latest(docs), status=af.UNAVAILABLE, session="2026-09-09", files=[], reason="x")
        (folder / "manifest.json").write_bytes(resealed(man))
    elif fault == "another_session":
        shutil.copytree(agent / "sessions" / "2026-09-10", folder)       # its manifest names 2026-09-10
    else:
        data = record("full")
        data["run"]["session"] = data["run"]["expected_session"] = "2026-09-09"
        other = docs_with(tmp_path / "other", raw=raw_of(data))
        write(other, membership=members())
        shutil.copytree(other / "agent" / "sessions" / "2026-09-09", folder)
        assert af.session_entry(agent, "2026-09-09") is not None          # it holds until it is edited
        hand_edit(folder, fault)
    (agent / "sessions" / "unknown").mkdir()                             # not a session: never the feed's to touch
    before = snapshot(folder)
    assert af.session_entry(agent, "2026-09-09") is None
    with caplog.at_level(logging.WARNING, logger="spicystock.agent_feed"):
        result = next_night(docs)
    assert snapshot(folder) == before and (agent / "sessions" / "unknown").is_dir()
    assert "2026-09-09" not in stored_index(docs)
    assert af.check(docs) == [NOT_THE_FEEDS.format("2026-09-09"), NOT_THE_FEEDS.format("unknown")]
    assert result["archive"]["readmitted"] == [] and result["archive"]["unowned"] == ["2026-09-09"]
    assert result["archive"]["evicted"] == []
    assert feed_warnings(caplog) == ["Agent feed: the session directories 2026-09-09 are not in the index and do "
                                     "not hold. Each is left on disk, the publication gate names it, and nothing "
                                     "was removed: a person decides."]


def test_a_session_directory_that_is_a_link_counts_nothing_against_the_byte_cap(tmp_path, monkeypatch):
    """A session that does not hold stays in the index, so its bytes count against the cap. A directory that is
    a link counted the bytes of whatever it pointed at, and the byte cap then took an older session that held:
    a deletion a failed check caused after all. A link counts nothing, is never followed, and is named."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "big.bin").write_bytes(b"x" * 600_000)
    newer = agent / "sessions" / "2026-09-11"
    shutil.move(str(newer), str(tmp_path / "moved"))
    newer.symlink_to(outside, target_is_directory=True)
    monkeypatch.setattr(af, "ARCHIVE_MAX_BYTES", 400_000)             # room for every real file, not for the link's
    result = next_night(docs)
    assert result["status"] == af.DERIVED and result["archive"]["evicted"] == []
    assert (agent / "sessions" / "2026-09-10").is_dir() and newer.is_symlink()
    assert af._named_bytes(newer) == 0 and af._named_bytes(outside) == 0
    assert (outside / "big.bin").stat().st_size == 600_000
    assert sorted(stored_index(docs)) == ["2026-09-10", "2026-09-11", "2026-09-14"]
    found = af.check(docs)
    assert NOT_ITS_ENTRY.format("2026-09-11") in found and "agent/sessions/2026-09-11 is a link" in found


def test_latest_json_as_a_directory_never_raises_out_of_the_pipeline(tmp_path, caplog):
    """A lead of the fourth review: with latest.json a directory the install raises and discard_unbound() raised
    too. The pipeline caught both; the removal itself no longer raises, the night stands and the gate names it."""
    from src import pipeline as pl
    docs = two_sessions(tmp_path)
    path = docs / "agent" / "latest.json"
    path.unlink()
    path.mkdir()
    (path / "x").write_text("x")
    data = record("next")
    data["run"]["session"] = data["run"]["expected_session"] = "2026-09-14"
    (docs / "data.json").write_bytes(raw_of(data))
    with caplog.at_level(logging.WARNING):
        assert pl.publish_agent_feed(docs, data, {}, members("next")) is None
    assert "Agent feed unavailable (IsADirectoryError)" in caplog.text
    assert "could not be removed" not in caplog.text
    assert af.discard_unbound(docs) == [] and path.is_dir()
    assert sorted(stored_index(docs)) == ["2026-09-10", "2026-09-11"]
    assert af.check(docs) == ["the agent feed cannot be read (ValueError: latest.json must be a regular file)"]


def test_a_night_after_sessions_another_version_wrote_says_they_were_not_read(tmp_path):
    """feed-confirm-1 (fourth review): the first night after a version bump said no earlier retained session
    carries a readable membership, while every archived universe.json carries one: this code declined to read
    them. The state has its own status and a true sentence; a session that holds without a membership keeps the
    old one."""
    docs = two_sessions(tmp_path)
    for session in ("2026-09-10", "2026-09-11"):
        as_another_version(docs, session)
    assert next_night(docs)["status"] == af.DERIVED
    changes = feed_of(docs)["universe"]["changes"]
    assert (changes["status"], changes["against"], changes["added"], changes["counts"]) == (af.NOT_READ, None, None, None)
    assert changes["sentence"].startswith("Universe changes are not given: 2 earlier retained sessions were not read")
    assert latest(docs)["counts"]["universe_changes"] == "previous_sessions_not_read"
    assert all(len(json.loads((docs / "agent" / "sessions" / s / "universe.json").read_bytes())["symbols"]) > 0
               for s in ("2026-09-10", "2026-09-11")) and af.check(docs) == []
    assert af.NOT_READ in af.CHANGE_STATUSES
    assert af.NOT_READ in af.schema()["$defs"]["changes"]["properties"]["status"]["enum"]
    # one read and without a membership beside one not read: still not read, and it says how many
    mixed = af.universe_changes({"symbols": ["A"], "source_kind": "explicit"}, None, earlier=True,
                                previous_session=None, not_read=1)
    assert mixed["status"] == af.NOT_READ and "1 earlier retained session was not read" in mixed["sentence"]
    none = af.universe_changes({"symbols": ["A"], "source_kind": "explicit"}, None, earlier=True, previous_session=None)
    assert none["status"] == af.NOT_RETAINED


def reseal_archived(docs: Path, session: str, *, universe=None, manifest=None) -> None:
    """One archived session with its universe.json or its manifest changed and every hash made to hold again:
    the file, the manifest over it and the index entry."""
    folder = docs / "agent" / "sessions" / session
    man = json.loads((folder / "manifest.json").read_bytes())
    if universe is not None:
        raw = af.encode(universe)
        (folder / "universe.json").write_bytes(raw)
        for f in man["files"]:
            if f["role"] == "universe":
                f.update(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    man.update(manifest or {})
    (folder / "manifest.json").write_bytes(resealed(man))
    reindex(docs, session)


@pytest.mark.parametrize("fault", ["symbols", "identity", "size", "source_kind", "published_at"])
def test_a_session_is_the_universe_base_only_with_the_shapes_this_code_reads(fault, tmp_path):
    """feed-confirm-7a (fourth review): a hash-consistent archived universe.json whose symbols held a non-string
    (or a manifest whose published_at was no string) held, stayed the base, and made every later evening's feed
    unavailable with the gate green. Such a session is not the base: the next older one that reads is."""
    docs = two_sessions(tmp_path)
    newer = docs / "agent" / "sessions" / "2026-09-11"
    uni = json.loads((newer / "universe.json").read_bytes())
    if fault == "published_at":
        reseal_archived(docs, "2026-09-11", manifest={"published_at": 5})
    else:
        uni[fault] = {"symbols": [*uni["symbols"][:-1], 7], "identity": 7, "size": "many", "source_kind": 7}[fault]
        reseal_archived(docs, "2026-09-11", universe=uni)
    assert af.session_entry(docs / "agent", "2026-09-11") is not None           # it holds: the hashes agree
    result = next_night(docs)
    assert result["status"] == af.DERIVED and result["archive"]["not_holding"] == []
    changes = feed_of(docs)["universe"]["changes"]
    assert changes["status"] in af.DIFFERENCE_STATUSES and changes["against"]["session"] == "2026-09-10"
    assert af.validate(docs)["status"] == af.DERIVED


def test_a_failure_inside_the_universe_comparison_says_not_comparable_and_the_feed_stands(tmp_path, monkeypatch):
    """feed-confirm-7a: a failure inside the universe block made the whole feed unavailable. The block says the
    comparison could not be made, and every other statement of the feed stands."""
    docs = two_sessions(tmp_path)
    monkeypatch.setattr(af, "universe_changes", lambda *a, **k: (_ for _ in ()).throw(TypeError("x")))
    result = next_night(docs)
    assert result["status"] == af.DERIVED
    changes = feed_of(docs)["universe"]["changes"]
    assert changes == {"status": af.NOT_COMPARABLE, "against": None, "added": None, "removed": None, "counts": None,
                       "sentence": "Universe changes are not given: the comparison could not be made (TypeError)."}
    assert feed_of(docs)["candidates"]["counts"]["rows"] > 0 and af.check(docs) == []


def forge_an_also_quiet_ticket(docs: Path) -> None:
    """Tonight's feed.json with an also-quiet row made a ticket, every hash made to hold again."""
    feed = feed_of(docs)
    feed["candidates"]["also_quiet"][0]["ticket"] = True
    reseal_file(docs, "feed", feed)


FORGED = ["an also-quiet row is a ticket", "the feed's counts are not its rows' or its manifest's"]


@pytest.mark.parametrize("fault", ["feed_byte", "stray_inside", "unowned_directory", "other_version_manifest"])
def test_a_problem_in_another_archived_session_never_stops_tonights_checks(fault, tmp_path):
    """feed-confirm-2 (fourth review): once any archived session did not hold, check() returned before it held
    tonight's rows to the record, for as long as that session stayed (up to thirty nights), and the publisher
    compared none of tonight's files with the served bytes. A problem confined to another archived session is
    named, and tonight's own files are still held to the manifest and to the record."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    older = agent / "sessions" / "2026-09-10"
    if fault == "feed_byte":
        (older / "feed.json").write_bytes((older / "feed.json").read_bytes()[:-1] + b" ")
        named = NOT_ITS_ENTRY.format("2026-09-10")
    elif fault == "stray_inside":
        (older / "notes.txt").write_text("x")
        named = NOT_THE_FEEDS.format("2026-09-10/notes.txt")
    elif fault == "unowned_directory":
        (agent / "sessions" / "2026-09-09").mkdir()
        named = NOT_THE_FEEDS.format("2026-09-09")
    else:
        as_another_version(docs, "2026-09-10")
        man = older / "manifest.json"
        man.write_bytes(man.read_bytes() + b" ")
        named = "agent/sessions/2026-09-10: the manifest another version wrote is not the one its index entry names"
    assert af.gate(docs) == ([named], True)
    forge_an_also_quiet_ticket(docs)
    found, tonight_stands = af.gate(docs)
    assert found[0] == named and set(FORGED) <= set(found) and tonight_stands is False
    assert af.check(docs) == found


@pytest.mark.parametrize("fault", ["tonights_own_file", "tonights_own_stray", "index_gone", "top_level_stray"])
def test_a_problem_of_tonights_own_or_of_the_index_is_not_another_sessions(fault, tmp_path):
    """feed-confirm-2: only a problem inside another archived session leaves tonight's files to be compared with
    the served bytes; one of tonight's own session, of the index, or beside them, does not."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    tonight = agent / "sessions" / "2026-09-11"
    if fault == "tonights_own_file":
        (tonight / "bars.json").write_bytes((tonight / "bars.json").read_bytes()[:-1] + b" ")
    elif fault == "tonights_own_stray":
        (tonight / "notes.txt").write_text("x")
    elif fault == "index_gone":
        (agent / "index.json").unlink()
    else:
        (agent / "notes.txt").write_text("x")
    found, tonight_stands = af.gate(docs)
    assert found and tonight_stands is False
    assert af.gate(two_sessions(tmp_path / "clean")) == ([], True)


def test_the_gate_names_docs_agent_when_it_is_not_a_directory(tmp_path):
    """feed-confirm-7c (fourth review): with docs/agent a regular file check() returned nothing and the publisher
    verified, while every evening raised and could never write a feed."""
    docs = docs_with(tmp_path)
    (docs / "agent").write_text("not a directory")
    assert af.check(docs) == ["docs/agent is not a directory"] and af.gate(docs) == (["docs/agent is not a directory"], False)
    (docs / "agent").unlink()
    assert af.check(docs) == []


INDEX_FAULTS = {
    "latest_another_session": ({"latest": "2026-09-10"}, "agent/index.json's latest is not the session latest.json names"),
    "latest_no_session": ({"latest": "1999-01-01"}, "agent/index.json's latest is not the session latest.json names"),
    "as_of_older": ({"as_of": "2026-09-10"}, "agent/index.json's as_of is not its newest session"),
    "as_of_later": ({"as_of": "2030-01-01"}, "agent/index.json's as_of is not its newest session"),
    "sessions_max": ({"sessions_max": 5}, "agent/index.json's sessions_max or bytes_max is not the archive's bound"),
    "bytes_max": ({"bytes_max": 1}, "agent/index.json's sessions_max or bytes_max is not the archive's bound"),
    "pending_held": ({"pending_removal": ["2026-09-10"]}, "agent/index.json names a pending removal of a session it holds"),
}


@pytest.mark.parametrize("fault", sorted(INDEX_FAULTS))
def test_the_gate_holds_the_indexs_own_fields(fault, tmp_path):
    """feed-confirm-6 (fourth review): check() held each entry to its session and never read the index's own
    latest, as_of, sessions_max or bytes_max: an index whose latest named a session not in the archive passed."""
    docs = two_sessions(tmp_path)
    path = docs / "agent" / "index.json"
    index = json.loads(path.read_bytes())
    change, said = INDEX_FAULTS[fault]
    path.write_bytes(af.encode({**index, **change}))
    assert af.check(docs) == [said] and af.gate(docs)[1] is False
    path.write_bytes(af.encode(index))
    assert af.check(docs) == []


@pytest.mark.parametrize("latest_state", ["absent", "unavailable"])
def test_with_no_derived_latest_the_indexs_latest_and_as_of_are_among_its_sessions(latest_state, tmp_path, monkeypatch):
    """feed-confirm-6: with latest.json absent or unavailable the index's latest names an earlier publication:
    held to be one of its own sessions, and as_of its newest."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    if latest_state == "absent":
        (agent / "latest.json").unlink()
    else:
        monkeypatch.setattr(af, "build_feed", lambda *a, **k: (_ for _ in ()).throw(KeyError("x")))
        assert next_night(docs)["status"] == af.UNAVAILABLE
    index = json.loads((agent / "index.json").read_bytes())
    assert index["latest"] == "2026-09-11" and af.check(docs) == []
    (agent / "index.json").write_bytes(af.encode({**index, "latest": "2026-09-10"}))
    assert af.check(docs) == []                                   # an earlier session of its own: nothing to say
    (agent / "index.json").write_bytes(af.encode({**index, "latest": "1999-01-01"}))
    assert af.check(docs) == ["agent/index.json's latest is not one of its sessions"]
    (agent / "index.json").write_bytes(af.encode({**index, "as_of": "2026-09-10"}))
    assert af.check(docs) == ["agent/index.json's as_of is not its newest session"]


def test_an_index_another_version_wrote_is_held_to_its_shape_alone(tmp_path, monkeypatch):
    """feed-confirm-5 (fourth review): the first evening after a version bump that could not derive its feed left
    the earlier version's index.json, which this version's schema refused, so the gate treated the index as
    unreadable and named every archived session. An index another whole-number version wrote is held to its
    shape alone, never to this schema or to this code's bounds."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    monkeypatch.setattr(af, "build_feed", lambda *a, **k: (_ for _ in ()).throw(KeyError("x")))
    assert next_night(docs)["status"] == af.UNAVAILABLE and af.check(docs) == []
    index = json.loads((agent / "index.json").read_bytes())
    other = {**index, "version": 2, "sessions_max": 5, "a_field_this_code_does_not_know": 1}
    del other["bytes_max"]
    (agent / "index.json").write_bytes(af.encode(other))
    assert af.problems(other, "index") != [] and af.check(docs) == []
    # its shape is still held, and a version that is no whole number is this schema's to refuse
    (agent / "index.json").write_bytes(af.encode({**other, "sessions": {"2026-09-10": None}}))
    assert af.check(docs)[0] == "agent/index.json cannot be read: its sessions are not session dates with entries"
    for version in (0, True, "2", 2.0):
        (agent / "index.json").write_bytes(af.encode({**other, "version": version}))
        assert af.check(docs)[0].startswith("agent/index.json: "), version


@pytest.mark.parametrize("version", ["later", "earlier"])
def test_a_latest_json_another_version_wrote_is_held_to_its_binding_alone(version, tmp_path, monkeypatch):
    """feed-confirm-5: after a rollback, a latest.json a later version wrote was refused by this version's schema
    until the next evening. A latest.json of another whole-number version, earlier or later, is held to its
    binding to data.json alone, and its session's files are still asked of Pages."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    if version == "earlier":
        monkeypatch.setattr(af, "VERSION", 3)
    man = latest(docs)
    # another version's own words: a status this code does not write is still that version's manifest
    man.update(version=2, status="published", a_field_this_code_does_not_know={"x": 1})
    raw = resealed(man)
    (agent / "latest.json").write_bytes(raw)
    assert af.another_version(raw) == 2 and af.earlier_version(raw) == (2 if version == "earlier" else None)
    assert af.check(docs) == []
    assert "agent/sessions/2026-09-11/feed.json" in af.served(docs)
    (docs / "data.json").write_bytes(page("red"))
    assert af.check(docs) == ["agent/latest.json is not bound to data.json"]
    for odd in (0, True, "2", 2.0):
        assert af.another_version(af.encode({"version": odd})) is None
    assert af.another_version(af.encode({"version": af.VERSION})) is None and af.another_version(b"[1]") is None


def lose_the_index(docs: Path, how: str) -> None:
    """index.json gone, or left as bytes this code cannot read (one malformed entry is enough)."""
    path = docs / "agent" / "index.json"
    if how == "absent":
        path.unlink()
    else:
        index = json.loads(path.read_bytes())
        index["sessions"]["2026-09-11"] = None                 # another session's entry: the whole index is refused
        path.write_bytes(af.encode(index))


@pytest.mark.parametrize("kind", ["not_holding", "other_version"])
@pytest.mark.parametrize("how", ["unreadable", "absent"])
def test_a_session_stays_indexed_when_the_index_is_rebuilt_and_still_gives_way_to_retention(how, kind, tmp_path,
                                                                                            monkeypatch):
    """feed-confirm-0 (fourth review): a night whose index.json did not read, or was absent, rebuilt the index
    from the directories that hold strictly, so every session that does not hold and every session another
    version wrote lost its entry for good: named a stray, never counted by retention, never removed. Every
    session directory stays indexed (its entry from the set-aside file where that carries one this code can
    write, else read off its manifest), is named as not holding, and gives way to retention like any other."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    older = agent / "sessions" / "2026-09-10"
    if kind == "not_holding":
        (older / "bars.json").write_bytes((older / "bars.json").read_bytes()[:-1] + b" ")
        stored = stored_index(docs)["2026-09-10"]
    else:
        stored = as_another_version(docs, "2026-09-10")
    before = snapshot(older)
    manifest_sha = hashlib.sha256((older / "manifest.json").read_bytes()).hexdigest()
    lose_the_index(docs, how)
    result = next_night(docs)
    assert result["status"] == af.DERIVED and (result["set_aside"] is not None) is (how == "unreadable")
    index = stored_index(docs)
    assert sorted(index) == ["2026-09-10", "2026-09-11", "2026-09-14"] and snapshot(older) == before
    # the set-aside file's own entry where there is one; else the least the manifest on disk gives
    least = {"manifest_sha256": manifest_sha, **({"version": 2} if kind == "other_version" else {"version": 1})}
    assert index["2026-09-10"] == (stored if how == "unreadable" else least)
    assert result["archive"]["unowned"] == [] and result["archive"][kind] == ["2026-09-10"]
    assert af.check(docs) == ([NOT_ITS_ENTRY.format("2026-09-10")] if kind == "not_holding" else [])
    # and it still gives way to retention: two more nights under a cap of two
    monkeypatch.setattr(af, "SESSIONS_MAX", 2)
    result = next_night(docs, "2026-09-15")
    assert result["archive"]["evicted"] == ["2026-09-10", "2026-09-11"]
    assert sorted(q.name for q in (agent / "sessions").iterdir()) == ["2026-09-14", "2026-09-15"]
    assert sorted(stored_index(docs)) == ["2026-09-14", "2026-09-15"] and af.check(docs) == []


def test_an_index_rebuilt_on_an_unavailable_night_keeps_every_session_directory_indexed(tmp_path, monkeypatch):
    """feed-confirm-0, the unavailable night's own rebuild: an index set aside on a night whose feed cannot be
    derived is written again with every session directory in it, the one that does not hold under the set-aside
    file's entry."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    older = agent / "sessions" / "2026-09-10"
    (older / "bars.json").write_bytes((older / "bars.json").read_bytes()[:-1] + b" ")
    stored = stored_index(docs)["2026-09-10"]
    lose_the_index(docs, "unreadable")
    monkeypatch.setattr(af, "build_feed", lambda *a, **k: (_ for _ in ()).throw(KeyError("x")))
    assert next_night(docs)["status"] == af.UNAVAILABLE
    index = json.loads((agent / "index.json").read_bytes())
    assert sorted(index["sessions"]) == ["2026-09-10", "2026-09-11"] and index["sessions"]["2026-09-10"] == stored
    assert index["latest"] == "2026-09-11" and index["pending_removal"] == []
    assert af.check(docs) == [NOT_ITS_ENTRY.format("2026-09-10")]


@pytest.mark.parametrize("entry", ["a_number_no_encoder_writes", "nested_past_an_encoder", "over_its_bound",
                                   "a_hash_that_is_none"])
def test_a_stored_entry_this_code_cannot_write_again_is_reduced_to_its_manifest_hash(entry, tmp_path):
    """feed-confirm-7b (fourth review): a stored entry kept as stored, holding a number no encoder writes (1e400
    reads as inf) or nesting past what one walks, made every later night's index unwritable: unavailable for
    good. It is carried forward only where this code can write it again, else reduced to the manifest hash it
    names (the manifest on disk's, where it names none)."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    older = agent / "sessions" / "2026-09-10"
    (older / "bars.json").write_bytes((older / "bars.json").read_bytes()[:-1] + b" ")    # kept as stored
    path = agent / "index.json"
    text = path.read_text()
    sha = json.loads(text)["sessions"]["2026-09-10"]["manifest_sha256"]
    spot = f'"manifest_sha256":"{sha}"'
    assert text.count(spot) == 1
    if entry == "a_number_no_encoder_writes":
        text = text.replace(spot, spot + ',"odd":1e400')
    elif entry == "nested_past_an_encoder":
        text = text.replace(spot, spot + ',"odd":' + "[" * 600 + "]" * 600)
    elif entry == "over_its_bound":
        text = text.replace(spot, spot + ',"odd":"' + "x" * 2000 + '"')
    else:
        text = text.replace(spot, '"manifest_sha256":"not a hash"')
    path.write_text(text)
    assert af.read_index(agent)["sessions"]["2026-09-10"] != {"manifest_sha256": sha}
    result = next_night(docs)
    assert result["status"] == af.DERIVED and result["archive"]["not_holding"] == ["2026-09-10"]
    on_disk = hashlib.sha256((older / "manifest.json").read_bytes()).hexdigest()
    assert on_disk == sha
    assert stored_index(docs)["2026-09-10"] == ({"manifest_sha256": sha, "version": 1}
                                                if entry == "a_hash_that_is_none" else {"manifest_sha256": sha})
    assert next_night(docs, "2026-09-15")["status"] == af.DERIVED
    assert af.check(docs) == [NOT_ITS_ENTRY.format("2026-09-10")]


def test_an_entry_this_code_can_write_again_is_carried_as_stored():
    stored = {"manifest_sha256": "a" * 64, "bytes": 7, "a_field_this_code_does_not_know": True}
    assert af.carried_entry(stored) is stored
    assert af.carried_entry({"manifest_sha256": "a" * 64, "odd": float("inf")}) == {"manifest_sha256": "a" * 64}
    assert af.carried_entry({"manifest_sha256": "A" * 64}) is None and af.carried_entry(None) is None
    exact = {"manifest_sha256": "a" * 64, "pad": ""}
    exact["pad"] = "x" * (af.ENTRY_MAX_BYTES - len(af.canonical(exact)))
    assert len(af.canonical(exact)) == af.ENTRY_MAX_BYTES and af.carried_entry(exact) is exact
    exact["pad"] += "x"
    assert af.carried_entry(exact) == {"manifest_sha256": "a" * 64}


def test_a_stray_file_in_a_kept_session_counts_nothing_against_the_byte_cap(tmp_path, monkeypatch):
    """A lead of the fourth review, reproduced first: every regular file in a session directory counted against
    the byte cap, so a stray in a newer kept session made an older session that holds give way, while the stray
    itself was only named. A session counts its manifest and the files that manifest names, and nothing else."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    newer = agent / "sessions" / "2026-09-11"
    named = one_session_bytes(docs, "2026-09-11")
    (newer / "stray.bin").write_bytes(b"x" * 600_000)
    assert af._named_bytes(newer) == named == stored_index(docs)["2026-09-11"]["bytes"]
    monkeypatch.setattr(af, "ARCHIVE_MAX_BYTES", 400_000)             # room for every named file, not for the stray
    result = next_night(docs)
    assert result["status"] == af.DERIVED and result["archive"]["evicted"] == []
    assert sorted(stored_index(docs)) == ["2026-09-10", "2026-09-11", "2026-09-14"]
    assert (newer / "stray.bin").stat().st_size == 600_000
    assert af.check(docs) == ["agent/sessions/2026-09-11/stray.bin is not the feed's: the archive holds latest.json, "
                              "index.json and the files its indexed sessions' manifests name"]
    # a session whose manifest cannot be read for its names counts its role files, and still no stray
    (newer / "manifest.json").write_bytes(b"{not json\n")
    assert af._named_bytes(newer) == sum((newer / n).stat().st_size
                                         for n in ("manifest.json", "feed.json", "bars.json", "universe.json"))


def as_another_version(docs: Path, session: str, version: int = 2) -> dict:
    """An archived session as another code version left it: its manifest of that version, sealed, and the index
    entry naming that manifest. Returns the entry."""
    folder = docs / "agent" / "sessions" / session
    man = json.loads((folder / "manifest.json").read_bytes())
    man.update(version=version, a_field_this_code_does_not_know={"x": 1})
    del man["omitted"]                                         # a shape this code would refuse of its own
    raw = resealed(man)
    (folder / "manifest.json").write_bytes(raw)
    index = json.loads((docs / "agent" / "index.json").read_bytes())
    index["sessions"][session].update(manifest_sha256=hashlib.sha256(raw).hexdigest(), version=version,
                                      bytes=7, a_field_this_code_does_not_know=True)
    (docs / "agent" / "index.json").write_bytes(af.encode(index))
    return index["sessions"][session]


def test_a_session_another_version_wrote_is_kept_as_stored_and_never_judged(tmp_path, monkeypatch, caplog):
    """regress-0 (third review): session_entry() never read the manifest's own version, so a release that changed
    a file's shape judged every session an earlier one wrote by the new rules. A manifest of a version this code
    does not write keeps its stored entry and its directory, and is held to that entry's manifest hash alone."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    entry = as_another_version(docs, "2026-09-11")
    folder = agent / "sessions" / "2026-09-11"
    (folder / "bars.json").write_bytes(b"not this code's shape\n")           # nothing inside it is judged
    (folder / "something.bin").write_bytes(b"\x00")
    before = snapshot(folder)
    assert af.manifest_version(agent, "2026-09-11") == 2
    assert af.session_state(agent, "2026-09-11") == (af.OTHER_VERSION, None)
    # the gate holds tonight's feed (2026-09-11 is latest.json's own session here), so read it a night later
    with caplog.at_level(logging.INFO, logger="spicystock.agent_feed"):
        result = next_night(docs)
    assert result["status"] == af.DERIVED and result["archive"][af.OTHER_VERSION] == ["2026-09-11"]
    assert result["archive"][af.NOT_HOLDING] == [] and result["archive"]["rederived"] == []
    assert "sessions 2026-09-11 were written under another version" in caplog.text
    assert snapshot(folder) == before and stored_index(docs)["2026-09-11"] == entry
    assert af.check(docs) == []
    # never read as the universe's base: the comparison is against the session before it
    assert feed_of(docs)["universe"]["changes"]["against"]["session"] == "2026-09-10"
    # its one binding: the manifest on disk is the one its entry names
    (folder / "manifest.json").write_bytes((folder / "manifest.json").read_bytes()[:-1] + b" \n")
    assert af.check(docs) == ["agent/sessions/2026-09-11: the manifest another version wrote is not the one its "
                              "index entry names"]
    # a version that is no whole number of one or more is no version: the session is judged, and does not hold
    for bad in (0, "2", 2.0, None):
        man = json.loads((folder / "manifest.json").read_bytes())
        man["version"] = bad
        (folder / "manifest.json").write_bytes(resealed(man))
        assert af.manifest_version(agent, "2026-09-11") is None, bad
        assert af.session_state(agent, "2026-09-11") == (af.NOT_HOLDING, None), bad
    assert af.check(docs) == [NOT_ITS_ENTRY.format("2026-09-11")]


def test_an_unowned_directory_another_version_wrote_is_left_on_disk_and_named(tmp_path):
    """A directory the index does not own holds nothing stored to keep: whatever version wrote it, it is admitted
    only where it holds by this code's rules, and is otherwise left where it is."""
    docs = two_sessions(tmp_path)
    as_another_version(docs, "2026-09-10")
    index = json.loads((docs / "agent" / "index.json").read_bytes())
    index["sessions"].pop("2026-09-10")
    (docs / "agent" / "index.json").write_bytes(af.encode(index))
    before = snapshot(docs / "agent" / "sessions" / "2026-09-10")
    result = next_night(docs)
    assert result["archive"]["readmitted"] == [] and result["archive"]["unowned"] == ["2026-09-10"]
    assert snapshot(docs / "agent" / "sessions" / "2026-09-10") == before
    assert af.check(docs) == [NOT_THE_FEEDS.format("2026-09-10")]


def test_a_session_that_does_not_hold_still_gives_way_to_retention_and_to_nothing_else(tmp_path, monkeypatch):
    """Deletion happens through retention alone: a session that does not hold counts against both caps like any
    other and goes when it is the oldest past one, never before."""
    monkeypatch.setattr(af, "SESSIONS_MAX", 3)
    docs = two_sessions(tmp_path)
    older = docs / "agent" / "sessions" / "2026-09-10"
    (older / "feed.json").write_bytes((older / "feed.json").read_bytes()[:-1] + b" ")
    result = next_night(docs)                                   # three sessions: within the cap, nothing goes
    assert result["archive"]["evicted"] == [] and older.is_dir()
    result = next_night(docs, "2026-09-15")                     # a fourth: the oldest gives way, holding or not
    assert result["archive"]["evicted"] == ["2026-09-10"] and result["archive"][af.NOT_HOLDING] == []
    assert not older.exists() and sorted(stored_index(docs)) == ["2026-09-11", "2026-09-14", "2026-09-15"]
    assert af.check(docs) == []


def test_a_holding_session_dropped_from_the_index_by_hand_is_back_in_the_next_nights_index(tmp_path, caplog):
    """A hand-deleted entry left a good archived session a stray; it is admitted again, and the universe base can
    read it."""
    docs = two_sessions(tmp_path)
    index_path = docs / "agent" / "index.json"
    index = json.loads(index_path.read_bytes())
    entry = index["sessions"].pop("2026-09-11")
    index_path.write_bytes(af.encode(index))
    assert any(p.startswith("agent/sessions/2026-09-11 is not the feed's") for p in af.check(docs))
    data = record("next")
    data["run"]["session"] = data["run"]["expected_session"] = "2026-09-14"
    with caplog.at_level(logging.WARNING, logger="spicystock.agent_feed"):
        result = write(docs, raw_of(data), membership=members("next"))
    assert result["archive"]["readmitted"] == ["2026-09-11"] and "2026-09-11 re-admitted to the index" in caplog.text
    assert json.loads(index_path.read_bytes())["sessions"]["2026-09-11"] == entry
    assert feed_of(docs)["universe"]["changes"]["against"]["session"] == "2026-09-11"
    assert (docs / "agent" / "sessions" / "2026-09-11").is_dir() and af.check(docs) == []


def test_a_holding_session_older_than_retention_keeps_is_removed_not_re_admitted(tmp_path, monkeypatch):
    monkeypatch.setattr(af, "SESSIONS_MAX", 2)
    docs = archive_of(tmp_path, ["2026-09-01", "2026-09-02"])
    index_path = docs / "agent" / "index.json"
    index = json.loads(index_path.read_bytes())
    index["sessions"].pop("2026-09-01")
    index_path.write_bytes(af.encode(index))
    result = write(docs, page("full"))
    assert result["archive"]["evicted"] == ["2026-09-01"] and result["archive"]["readmitted"] == []
    assert not (docs / "agent" / "sessions" / "2026-09-01").exists()
    assert sorted(json.loads(index_path.read_bytes())["sessions"]) == ["2026-09-02", "2026-09-10"]
    assert af.check(docs) == []


@pytest.mark.parametrize("fault", ["session", "record"])
def test_a_file_naming_another_session_than_its_manifest_is_named_and_never_the_base(fault, tmp_path):
    """confirm-b-1: an archived universe.json naming another session (or another record), resealed, passed every
    check; the next night's universe base silently skipped it. The session does not hold: the gate names it, it
    stays where it is, and the universe is compared against the session before it, never against it."""
    docs = two_sessions(tmp_path)
    newest = docs / "agent" / "sessions" / "2026-09-11"
    uni = json.loads((newest / "universe.json").read_bytes())
    if fault == "session":
        uni["session"] = "2026-09-03"
    else:
        uni["source"]["data_sha256"] = "e" * 64
    raw = af.encode(uni)
    (newest / "universe.json").write_bytes(raw)
    man = json.loads((newest / "manifest.json").read_bytes())
    for f in man["files"]:
        if f["role"] == "universe":
            f.update(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    (newest / "manifest.json").write_bytes(resealed(man))
    reindex(docs, "2026-09-11")
    before, stored = snapshot(newest), stored_index(docs)["2026-09-11"]
    assert af.session_entry(docs / "agent", "2026-09-11") is None
    result = next_night(docs)
    assert snapshot(newest) == before and stored_index(docs)["2026-09-11"] == stored
    assert feed_of(docs)["universe"]["changes"]["against"]["session"] == "2026-09-10"
    assert af.check(docs) == [NOT_ITS_ENTRY.format("2026-09-11")]
    assert result["archive"][af.NOT_HOLDING] == ["2026-09-11"]


def test_an_unavailable_night_still_holds_the_archive(tmp_path, monkeypatch):
    """contract-0: the unavailable branch returned before reading the index at all."""
    docs = two_sessions(tmp_path)
    (docs / "agent" / "sessions" / "2026-09-10" / "bars.json").write_bytes(b"{}\n")
    monkeypatch.setattr(af, "build_feed", lambda *a, **k: (_ for _ in ()).throw(KeyError("x")))
    assert write(docs, page("red"))["status"] == af.UNAVAILABLE
    assert "agent/sessions/2026-09-10 is not the session its index entry names" in \
        " ".join(af.check(docs))


# ---------------------------------------------------------------------------------- an offline build ---
def test_an_offline_build_never_replaces_a_session_the_archive_holds(tmp_path, capsys):
    """contract-1: the documented offline rebuild overwrote the evening's session with a worse one (no membership,
    so no universe changes), and its manifest said nothing was superseded."""
    docs = two_sessions(tmp_path)
    before = {p: p.read_bytes() for p in (docs / "agent").rglob("*") if p.is_file()}
    assert af.main(["--docs", str(docs)]) == 1
    assert "already holds session 2026-09-11" in capsys.readouterr().err
    assert before == {p: p.read_bytes() for p in (docs / "agent").rglob("*") if p.is_file()}
    with pytest.raises(ValueError, match="never replaces"):
        af.write_publication(docs, offline=True)
    # a session directory on disk the index does not name is refused too
    index = json.loads((docs / "agent" / "index.json").read_bytes())
    index["sessions"].pop("2026-09-11")
    (docs / "agent" / "index.json").write_bytes(af.encode(index))
    assert af.offline_refusal(docs / "agent", page("next")).startswith("the archive's sessions/2026-09-11 is already")
    # an index the code cannot read: the offline build does not repair the archive
    (docs / "agent" / "index.json").write_bytes(b"{not json\n")
    assert "cannot be read" in af.offline_refusal(docs / "agent", page("next"))
    # a session the archive lacks is built
    fresh = docs_with(tmp_path / "fresh")
    assert af.main(["--docs", str(fresh)]) == 0 and latest(fresh)["status"] == af.DERIVED


def test_an_offline_build_repairs_admits_evicts_and_removes_nothing(tmp_path, capsys):
    """regress-4 (third review): an offline build read every entry again, dropped and removed a session that did
    not hold and admitted one the index did not own, while its refusal said an offline build does not repair the
    archive and its printed sentence said nothing of any of it. It writes its own session and its index entry, and
    leaves every other entry and directory exactly as stored."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    older = agent / "sessions" / "2026-09-10"
    (older / "bars.json").write_bytes((older / "bars.json").read_bytes()[:-1] + b" ")     # does not hold
    zero_tonights_entry(docs, "2026-09-11")                                    # holds, under a wrong stored entry
    data = record("full")
    data["run"]["session"] = data["run"]["expected_session"] = "2026-09-09"
    other = docs_with(tmp_path / "other", raw=raw_of(data))
    write(other, membership=members())
    shutil.copytree(other / "agent" / "sessions" / "2026-09-09", agent / "sessions" / "2026-09-09")   # holds, unowned
    killed = agent / f"{af.STAGING_PREFIX}killed"
    killed.mkdir()
    (killed / "0.json").write_bytes(b"{}")
    before, stored = snapshot(agent), stored_index(docs)
    data = record("next")
    data["run"]["session"] = data["run"]["expected_session"] = "2026-09-14"
    (docs / "data.json").write_bytes(raw_of(data))
    assert af.main(["--docs", str(docs)]) == 0
    printed = capsys.readouterr().out
    assert printed.rstrip().endswith(af.OFFLINE_KEPT) and "reads no entry again, and admits, evicts and removes nothing" in printed
    after = snapshot(agent)
    assert {name: raw for name, raw in after.items()
            if not name.startswith("sessions/2026-09-14/") and name not in ("latest.json", "index.json")} == \
        {name: raw for name, raw in before.items() if name not in ("latest.json", "index.json")}
    index = stored_index(docs)
    assert sorted(index) == ["2026-09-10", "2026-09-11", "2026-09-14"] and {n: index[n] for n in stored} == stored
    assert latest(docs)["session"] == "2026-09-14" and latest(docs)["status"] == af.DERIVED
    # what was wrong before the build is still there for the gate to name, and nothing more
    found = af.check(docs)
    assert NOT_ITS_ENTRY.format("2026-09-10") in found and NOT_THE_FEEDS.format("2026-09-09") in found
    assert "agent/index.json's entry for 2026-09-11 is not its session's manifest and files" in found
    assert f"agent/{af.STAGING_PREFIX}killed is a staging directory an install that did not finish left" in found


def test_an_offline_build_refuses_where_its_session_would_make_another_give_way(tmp_path, capsys, monkeypatch):
    """regress-4 (third review): an offline build never evicts. At the archive's bound it writes nothing and says
    why, where the evening would let the oldest session go."""
    monkeypatch.setattr(af, "SESSIONS_MAX", 2)
    docs = two_sessions(tmp_path)
    before = snapshot(docs / "agent")
    data = record("next")
    data["run"]["session"] = data["run"]["expected_session"] = "2026-09-14"
    (docs / "data.json").write_bytes(raw_of(data))
    assert af.main(["--docs", str(docs)]) == 1
    captured = capsys.readouterr()
    assert captured.err.strip() == f"agent feed: {af.OFFLINE_FULL}" and captured.out == ""
    assert "never evicts or removes a session" in af.OFFLINE_FULL and "nothing was written" in af.OFFLINE_FULL
    assert snapshot(docs / "agent") == before
    with pytest.raises(ValueError, match="never evicts"):
        af.write_publication(docs, offline=True)
    # the evening, over the same archive and record, lets the oldest go
    assert next_night(docs)["archive"]["evicted"] == ["2026-09-10"]


def test_an_offline_build_refuses_session_directories_with_no_index(tmp_path, capsys):
    """regress-4 (third review): with no index.json the offline build rebuilt one from the session directories,
    admitting every one that held: a repair. It refuses, and the evening rebuilds."""
    docs = two_sessions(tmp_path)
    (docs / "agent" / "index.json").unlink()
    before = snapshot(docs / "agent")
    data = record("next")
    data["run"]["session"] = data["run"]["expected_session"] = "2026-09-14"
    (docs / "data.json").write_bytes(raw_of(data))
    assert af.offline_refusal(docs / "agent", raw_of(data)) == af.OFFLINE_NO_INDEX
    assert af.main(["--docs", str(docs)]) == 1 and "does not repair the archive" in capsys.readouterr().err
    assert snapshot(docs / "agent") == before
    # the evening, over the same archive and record, rebuilds the index from the sessions that hold
    assert af.write_publication(docs, membership=members("next"))["status"] == af.DERIVED
    assert sorted(stored_index(docs)) == ["2026-09-10", "2026-09-11", "2026-09-14"]


def test_a_rewrite_of_a_session_with_other_bytes_names_what_it_supersedes(tmp_path):
    """contract-1: writing the same record again with other bytes (here without the membership) kept the old
    manifest's own `supersedes`, so the replacement said it replaced nothing."""
    docs = docs_with(tmp_path)
    write(docs, membership=members())
    first = (docs / "agent" / "latest.json").read_bytes()
    write(docs, membership=members())                        # the same bytes again: nothing superseded
    assert (docs / "agent" / "latest.json").read_bytes() == first and latest(docs)["supersedes"] is None
    write(docs, membership=None)                              # the same record, other bytes
    man = latest(docs)
    assert man["source"]["data_sha256"] == json.loads(first)["source"]["data_sha256"]
    assert man["supersedes"] == {"manifest_sha256": hashlib.sha256(first).hexdigest(),
                                 "data_sha256": json.loads(first)["source"]["data_sha256"],
                                 "published_at": json.loads(first)["published_at"]}
    second = (docs / "agent" / "latest.json").read_bytes()
    write(docs, membership=None)                              # and that again: the same bytes, the same supersedes
    assert (docs / "agent" / "latest.json").read_bytes() == second
    assert af.check(docs) == []


def zero_tonights_entry(docs: Path, session: str = "2026-09-11") -> str:
    """Give ``session`` a wrong stored index entry (a zeroed manifest hash) and return the real manifest's hash."""
    agent = docs / "agent"
    real = hashlib.sha256((agent / "sessions" / session / "manifest.json").read_bytes()).hexdigest()
    index = json.loads((agent / "index.json").read_bytes())
    index["sessions"][session]["manifest_sha256"] = "0" * 64
    (agent / "index.json").write_bytes(af.encode(index))
    return real


@pytest.mark.parametrize("stored", ["wrong_entry", "no_entry"])
def test_a_rerun_of_a_session_names_the_manifest_that_was_on_disk(stored, tmp_path):
    """regress-2 (third review): tonight's own entry was kept as stored, so a same-session re-run over a wrong
    stored entry wrote a `supersedes` naming a manifest that never existed (sixty-four zeros), and a session
    directory the index did not own was superseded by nothing. The manifest superseded is the one on disk."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    was = json.loads((agent / "sessions" / "2026-09-11" / "manifest.json").read_bytes())
    real = zero_tonights_entry(docs)
    if stored == "no_entry":
        index = json.loads((agent / "index.json").read_bytes())
        index["sessions"].pop("2026-09-11")
        (agent / "index.json").write_bytes(af.encode(index))
    data = record("next")
    data["run"]["published_at"] = "2026-09-12T03:00:00+00:00"                # another record of the same session
    result = write(docs, raw_of(data), membership=members("next"))
    assert result["status"] == af.DERIVED
    assert latest(docs)["supersedes"] == {"manifest_sha256": real, "data_sha256": was["source"]["data_sha256"],
                                          "published_at": was["published_at"]}
    # the lists name the other sessions alone: tonight's own is rewritten, not repaired or admitted
    assert result["archive"]["rederived"] == [] and result["archive"]["readmitted"] == []
    assert af.check(docs) == []


@pytest.mark.parametrize("stored", ["wrong_entry", "no_entry"])
def test_a_rerun_writing_the_same_bytes_keeps_what_the_manifest_on_disk_superseded(stored, tmp_path):
    """regress-2 (third review): the same record and membership written again are the same bytes and name what
    the manifest on disk named, whatever the stored entry said; the zeroed entry made them other bytes."""
    docs = docs_with(tmp_path)
    write(docs, membership=members())
    first = hashlib.sha256((docs / "agent" / "latest.json").read_bytes()).hexdigest()
    write(docs, membership=None)                                  # other bytes: it supersedes the first
    on_disk = (docs / "agent" / "latest.json").read_bytes()
    assert latest(docs)["supersedes"]["manifest_sha256"] == first
    files = snapshot(docs / "agent" / "sessions")
    zero_tonights_entry(docs, "2026-09-10")
    if stored == "no_entry":
        index = json.loads((docs / "agent" / "index.json").read_bytes())
        index["sessions"] = {}                                    # no entry at all: the directory alone speaks
        (docs / "agent" / "index.json").write_bytes(af.encode(index))
    write(docs, membership=None)                                  # the same bytes again
    assert (docs / "agent" / "latest.json").read_bytes() == on_disk
    assert latest(docs)["supersedes"]["manifest_sha256"] == first
    assert snapshot(docs / "agent" / "sessions") == files and af.check(docs) == []


def test_a_rerun_over_a_directory_that_does_not_hold_falls_back_to_the_stored_entry(tmp_path):
    """Tonight's own directory that does not hold gives no entry, so the stored one is what tonight supersedes;
    one that does not hold and that the index does not own is superseded by nothing it can name."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    folder = agent / "sessions" / "2026-09-11"
    stored = stored_index(docs)["2026-09-11"]
    (folder / "feed.json").write_bytes(b"{}\n")
    data = record("next")
    data["run"]["published_at"] = "2026-09-12T03:00:00+00:00"
    write(docs, raw_of(data), membership=members("next"))
    assert latest(docs)["supersedes"] == {"manifest_sha256": stored["manifest_sha256"],
                                          "data_sha256": stored["data_sha256"], "published_at": stored["published_at"]}
    assert af.check(docs) == []                                   # tonight's publication replaced its files
    (folder / "feed.json").write_bytes(b"{}\n")
    index = json.loads((agent / "index.json").read_bytes())
    index["sessions"].pop("2026-09-11")
    (agent / "index.json").write_bytes(af.encode(index))
    data["run"]["published_at"] = "2026-09-12T04:00:00+00:00"
    result = write(docs, raw_of(data), membership=members("next"))
    assert latest(docs)["supersedes"] is None and af.check(docs) == []
    assert result["archive"].get("unowned", []) == []             # tonight's own directory is rewritten, not left


# ------------------------------------------------------------------------ an index this code cannot read ---
def test_an_unreadable_index_is_set_aside_and_rebuilt_from_the_session_manifests(tmp_path, caplog):
    """contract-2: one unreadable index.json made every later night unavailable for good, with the gate green."""
    docs = two_sessions(tmp_path)
    index_path = docs / "agent" / "index.json"
    bad = index_path.read_bytes()[: len(index_path.read_bytes()) // 2]
    index_path.write_bytes(bad)
    assert "agent/index.json cannot be read" in af.check(docs)               # the gate names it
    name = f"index.json.unreadable-{hashlib.sha256(bad).hexdigest()[:12]}"
    data = record("next")
    data["run"]["session"] = data["run"]["expected_session"] = "2026-09-14"
    with caplog.at_level(logging.WARNING, logger="spicystock.agent_feed"):
        result = write(docs, raw_of(data))
    assert result["status"] == af.DERIVED and result["set_aside"] == name and name in caplog.text
    assert "tonight's index.json was written from the session manifests on disk" in caplog.text
    assert (docs / "agent" / name).read_bytes() == bad
    assert sorted(json.loads(index_path.read_bytes())["sessions"]) == ["2026-09-10", "2026-09-11", "2026-09-14"]
    # regress-0: the set-aside file is evidence, named by tonight's manifest, and the gate stays green over it
    assert latest(docs)["index_set_aside"] == [name]
    assert af.check(docs) == [] and af.validate(docs)["status"] == af.DERIVED
    from tools import publish_dashboard
    assert "agent/latest.json" in publish_dashboard.agent_files(tmp_path)
    # a file under that name whose bytes are not its name's, or with no index.json that reads, is named
    (docs / "agent" / name).write_bytes(b"other bytes\n")
    assert any(p.startswith(f"agent/{name} is named as a set-aside index.json") for p in af.check(docs))
    (docs / "agent" / name).write_bytes(bad)
    index_raw = index_path.read_bytes()
    index_path.write_bytes(b"{not json\n")
    assert any(p.startswith(f"agent/{name} is named as a set-aside index.json") for p in af.check(docs))
    index_path.write_bytes(index_raw)
    assert af.check(docs) == []
    # confirm-3: latest.json names the file, so removing it is named until the next evening rewrites the manifest
    (docs / "agent" / name).unlink()
    assert af.check(docs) == [SET_ASIDE_NOT_HELD]
    next_night(docs, "2026-09-15")
    assert latest(docs)["index_set_aside"] == [] and af.check(docs) == []


SET_ASIDE_NOT_HELD = "agent/latest.json's index_set_aside is not the index files set aside under docs/agent"


@pytest.mark.parametrize("fault", ["one_more_on_disk", "names_none", "names_one_that_is_gone", "names_one_not_holding",
                                   "unavailable_one_more_on_disk", "unavailable_names_one_that_is_gone"])
def test_the_gate_holds_latest_jsons_index_set_aside_to_the_files_set_aside_exactly(fault, tmp_path):
    """confirm-3 (third review): latest.json's index_set_aside was written and never held, so a manifest naming
    none beside a set-aside file on disk, or one beside two, passed the gate that accepts the file as evidence on
    the strength of that list."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    bad = b"{not json\n"
    (agent / "index.json").write_bytes(bad)
    name = f"index.json.unreadable-{hashlib.sha256(bad).hexdigest()[:12]}"
    if fault.startswith("unavailable_"):                        # an unavailable manifest carries the list too
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(af, "build_feed", lambda *a, **k: (_ for _ in ()).throw(KeyError("x")))
            assert next_night(docs)["status"] == af.UNAVAILABLE
    else:
        next_night(docs)
    assert latest(docs)["index_set_aside"] == [name] and af.check(docs) == []
    extra = b"another index nobody could read\n"
    other = f"index.json.unreadable-{hashlib.sha256(extra).hexdigest()[:12]}"
    if fault.endswith("one_more_on_disk"):
        (agent / other).write_bytes(extra)                       # holds, and the manifest does not name it
        want = [SET_ASIDE_NOT_HELD]
    elif fault.endswith("names_one_that_is_gone"):
        (agent / name).unlink()
        want = [SET_ASIDE_NOT_HELD]
    else:
        man = latest(docs)
        man["index_set_aside"] = [] if fault == "names_none" else sorted([name, other])
        raw = resealed(man)
        (agent / "latest.json").write_bytes(raw)
        (agent / "sessions" / man["session"] / "manifest.json").write_bytes(raw)
        reindex(docs, man["session"])
        want = [SET_ASIDE_NOT_HELD]
        if fault == "names_one_not_holding":
            (agent / other).write_bytes(b"not the bytes its name says\n")
            want = [f"agent/{other} is named as a set-aside index.json, but its name is not the first 12 hex of its "
                    "own SHA-256, or it is not a regular file within its bound, or index.json does not read",
                    SET_ASIDE_NOT_HELD]
    assert sorted(af.check(docs)) == sorted(want)
    with pytest.raises(ValueError):
        af.validate(docs)


def test_a_manifest_names_only_the_set_aside_files_that_hold(tmp_path):
    """A file spelled as a set-aside index whose bytes are not its name's is a stray the gate names, never
    evidence a manifest names: on a derived night and on an unavailable one."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    kept = b"an index nobody could read\n"
    good = f"index.json.unreadable-{hashlib.sha256(kept).hexdigest()[:12]}"
    stray = "index.json.unreadable-0123456789ab"
    (agent / good).write_bytes(kept)
    (agent / stray).write_bytes(b"not the bytes its name says\n")
    assert af.set_aside_files(agent) == sorted([good, stray]) and af.set_aside_held(agent) == [good]
    next_night(docs)
    assert latest(docs)["index_set_aside"] == [good]
    assert [p for p in af.check(docs) if "index_set_aside" in p] == []
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(af, "build_feed", lambda *a, **k: (_ for _ in ()).throw(KeyError("x")))
        assert next_night(docs, "2026-09-15")["status"] == af.UNAVAILABLE
    assert latest(docs)["index_set_aside"] == [good]
    assert [p for p in af.check(docs) if "index_set_aside" in p] == []


def test_a_set_aside_before_a_failed_derivation_still_leaves_a_rebuilt_index(tmp_path, monkeypatch, caplog):
    """confirm-a-1: the index was set aside and the derivation then failed, so no index.json was left at all, every
    session read as not the feed's, and the run log said the index was rebuilt."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    bad = b"{not json\n"
    (agent / "index.json").write_bytes(bad)
    name = f"index.json.unreadable-{hashlib.sha256(bad).hexdigest()[:12]}"
    monkeypatch.setattr(af, "build_feed", lambda *a, **k: (_ for _ in ()).throw(KeyError("x")))
    data = record("next")
    data["run"]["session"] = data["run"]["expected_session"] = "2026-09-14"
    with caplog.at_level(logging.WARNING, logger="spicystock.agent_feed"):
        result = write(docs, raw_of(data))
    assert result["status"] == af.UNAVAILABLE and result["set_aside"] == name
    assert "an index.json rebuilt from the 2 session manifests on disk was written" in caplog.text
    assert sorted(json.loads((agent / "index.json").read_bytes())["sessions"]) == ["2026-09-10", "2026-09-11"]
    assert latest(docs)["index_set_aside"] == [name] and af.check(docs) == []
    # with no session directory on disk (none with a manifest to index), nothing is written and the log says so
    caplog.clear()
    for folder in (agent / "sessions").iterdir():
        shutil.rmtree(folder)
    (agent / "index.json").write_bytes(b"{still not json\n")
    with caplog.at_level(logging.WARNING, logger="spicystock.agent_feed"):
        result = write(docs, raw_of(data))
    assert result["status"] == af.UNAVAILABLE and "none written" in result["sentence"]
    assert "no session directory on disk has a manifest, so no index.json was written" in caplog.text
    assert not (agent / "index.json").exists()


@pytest.mark.parametrize("latest_state", ["absent", "unavailable", "derived"])
@pytest.mark.parametrize("index_state", ["absent", "unreadable"])
def test_with_no_index_that_reads_the_gate_names_only_the_sessions_that_do_not_hold(index_state, latest_state,
                                                                                    tmp_path, monkeypatch):
    """confirm-4 (third review): with index.json gone, the gate named every session directory as not the feed's,
    though the evening rebuilds the index from exactly those that hold. It judges them as the rebuild does."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    if latest_state == "unavailable":
        monkeypatch.setattr(af, "build_feed", lambda *a, **k: (_ for _ in ()).throw(KeyError("x")))
        assert write(docs, membership=members("next"))["status"] == af.UNAVAILABLE
        monkeypatch.undo()
    elif latest_state == "absent":
        (agent / "latest.json").unlink()
    if index_state == "absent":
        (agent / "index.json").unlink()
    else:
        (agent / "index.json").write_bytes(b"{not json\n")
    said = {("absent", "derived"): ["agent/index.json is absent"],
            ("unreadable", "absent"): ["agent/index.json cannot be read"],
            ("unreadable", "unavailable"): ["agent/index.json cannot be read"],
            ("unreadable", "derived"): ["agent/index.json cannot be read"]}.get((index_state, latest_state), [])
    assert sorted(af.rebuild_index(agent)["sessions"]) == ["2026-09-10", "2026-09-11"]
    assert af.check(docs) == said
    # one that does not hold is named, and one alone: as a session that does not hold, never as a stray
    older = agent / "sessions" / "2026-09-10"
    (older / "feed.json").write_bytes((older / "feed.json").read_bytes()[:-1] + b" ")
    assert af.check(docs) == [*said, NOT_ITS_ENTRY.format("2026-09-10")]
    # a directory with no manifest to name is a stray: there is nothing to index
    (agent / "sessions" / "2026-09-09").mkdir()
    assert af.check(docs) == [*said, NOT_ITS_ENTRY.format("2026-09-10"), NOT_THE_FEEDS.format("2026-09-09")]
    (agent / "sessions" / "2026-09-09").rmdir()
    # a file inside a session that holds, which its manifest does not name, is still named
    (agent / "sessions" / "2026-09-11" / "notes.txt").write_text("x")
    assert "agent/sessions/2026-09-11/notes.txt is not the feed's: the archive holds latest.json, index.json and " \
           "the files its indexed sessions' manifests name" in af.check(docs)


def test_an_index_set_aside_on_a_night_whose_install_fails_leaves_an_archive_the_gate_accepts(tmp_path, monkeypatch):
    """confirm-4 (third review): the evening's own double failure. An unreadable index is set aside, the
    derivation fails, and the install of the unavailable manifest and the rebuilt index fails too: docs/agent is
    left with the set-aside file and the sessions, and the gate named both sessions as not the feed's."""
    from src import pipeline as pl
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    bad = b"{not json\n"
    (agent / "index.json").write_bytes(bad)
    name = f"index.json.unreadable-{hashlib.sha256(bad).hexdigest()[:12]}"
    tonight = record("next")
    tonight["run"]["session"] = tonight["run"]["expected_session"] = "2026-09-14"
    (docs / "data.json").write_bytes(raw_of(tonight))
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(af, "build_feed", lambda *a, **k: (_ for _ in ()).throw(KeyError("x")))
        mp.setattr(af, "_install", lambda *a, **k: (_ for _ in ()).throw(OSError("disk full")))
        pl.publish_agent_feed(docs, tonight, {}, members("next"))
    assert sorted(p.name for p in agent.iterdir()) == [name, "sessions"]
    assert af.check(docs) == []
    # the next derived night rebuilds the index from the two sessions that hold, and names the file set aside
    assert next_night(docs)["status"] == af.DERIVED
    assert sorted(stored_index(docs)) == ["2026-09-10", "2026-09-11", "2026-09-14"]
    assert latest(docs)["index_set_aside"] == [name] and af.check(docs) == []


def test_with_latest_json_removed_the_gate_still_holds_the_archive(tmp_path, monkeypatch):
    """confirm-a-0: a failed install removes latest.json, and check() returned [] over a damaged archive and a
    stray file that `git add docs` commits and Pages serves."""
    from src import pipeline as pl
    from tools import publish_dashboard
    docs = two_sessions(tmp_path)
    feed = docs / "agent" / "sessions" / "2026-09-11" / "feed.json"
    feed.write_bytes(feed.read_bytes()[:-1] + b" ")
    (docs / "agent" / "notes.txt").write_text("not the feed's")
    (docs / "data.json").write_bytes(page("red"))
    monkeypatch.setattr(af, "install", lambda *a, **k: (_ for _ in ()).throw(OSError("disk full")))
    pl.publish_agent_feed(docs, record("red"), {}, None)
    assert not (docs / "agent" / "latest.json").exists()
    found = af.check(docs)
    assert any(p.startswith("agent/sessions/2026-09-11 is not the session its index entry names") for p in found)
    assert "agent/notes.txt is not the feed's: the archive holds latest.json, index.json and the files its indexed " \
           "sessions' manifests name" in found
    with pytest.raises(RuntimeError, match="agent feed"):
        publish_dashboard.agent_files(tmp_path)


def test_an_index_set_aside_never_writes_over_a_file_of_that_name(tmp_path):
    """contract-2: a set-aside file already holding the same bytes keeps them; one holding other bytes is never
    overwritten, and the night says so."""
    docs = two_sessions(tmp_path)
    agent = docs / "agent"
    bad = b"{not json\n"
    name = f"index.json.unreadable-{hashlib.sha256(bad).hexdigest()[:12]}"
    (agent / "index.json").write_bytes(bad)
    (agent / name).write_bytes(bad)
    assert af.set_aside_index(agent) == name and not (agent / "index.json").exists()
    assert (agent / name).read_bytes() == bad
    (agent / "index.json").write_bytes(bad)
    (agent / name).write_bytes(b"something else\n")
    result = write(docs, page("next"))
    assert result["status"] == af.UNAVAILABLE and "already holds other bytes" in result["failure"]
    assert (agent / name).read_bytes() == b"something else\n" and (agent / "index.json").read_bytes() == bad
    assert af.set_aside_index(docs / "nowhere") is None


# -------------------------------------------------------------------------------- a killed install ---
def test_a_staging_directory_a_killed_install_left_is_removed_and_one_it_cannot_remove_is_named(tmp_path):
    """contract-6: a killed install's staging directory stayed under docs/agent, which `git add docs` commits,
    and the gate never named it."""
    docs = docs_with(tmp_path)
    write(docs)
    killed = docs / "agent" / f"{af.STAGING_PREFIX}killed"
    killed.mkdir()
    (killed / "0.json").write_bytes(b"{}")
    assert af.check(docs) == [f"agent/{af.STAGING_PREFIX}killed is a staging directory an install that did not "
                              "finish left"]
    write(docs, page("next"))
    assert not killed.exists() and af.check(docs) == []
    nested = docs / "agent" / f"{af.STAGING_PREFIX}nested"
    (nested / "inner").mkdir(parents=True)
    assert af.clear_staging(docs / "agent") == [] and nested.exists()
    assert any(p.startswith(f"agent/{af.STAGING_PREFIX}nested is a staging directory") for p in af.check(docs))


# --------------------------------------------------------------------- an unavailable manifest's fields ---
@pytest.mark.parametrize("field", [("published_at", [1]), ("run_id", 5), ("timing", {"applicable_session": "x"}),
                                   ("evidence", {"context_sha256": 5}), ("session", "not-a-date")])
def test_an_unavailable_manifest_meets_its_schema_whatever_the_record_carries(field, tmp_path):
    """contract-7: the unavailable manifest was not schema-checked, so a bad record field gave a latest.json the
    gate refused."""
    name, value = field
    data = record("full")
    data["run"][name] = value
    data["bursts"][2]["rank"] = 0                              # and the feed cannot be derived
    docs = docs_with(tmp_path, raw=raw_of(data))
    assert af.write_publication(docs)["status"] == af.UNAVAILABLE
    man = latest(docs)
    assert af.problems(man, "manifest") == [] and af.check(docs) == []
    copied = {"published_at": man["published_at"], "run_id": man["run_id"], "session": man["session"],
              "timing": man["applicable_session"], "evidence": man["source"]["context_sha256"]}[name]
    assert copied is None


# -------------------------------------------------------------------------------------- a dry run ---
def test_a_dry_run_binds_no_picks_json(tmp_path):
    """contract-5: a dry run writes no picks.json, so the one beside it is an earlier night's; the manifest bound
    it as this record's."""
    data = record("full")
    data["run"]["dry_run"] = True
    docs = docs_with(tmp_path, raw=raw_of(data))
    (docs / "picks.json").write_bytes(page("full-picks"))
    write(docs)
    assert latest(docs)["source"]["picks_sha256"] is None and latest(docs)["source"]["dry_run"] is True
    assert af.check(docs) == []
    man = latest(docs)
    man["source"]["picks_sha256"] = hashlib.sha256((docs / "picks.json").read_bytes()).hexdigest()
    raw = af.encode(af.sealed({k: v for k, v in man.items() if k != "content_sha256"}))
    (docs / "agent" / "latest.json").write_bytes(raw)
    (docs / "agent" / "sessions" / man["session"] / "manifest.json").write_bytes(raw)
    reindex(docs, man["session"])
    assert any("picks_sha256" in p for p in af.check(docs))


# ------------------------------------------------------------------------------ the universe changes ---
def sessions_with_members(tmp_path: Path, nights: list) -> Path:
    """The full night moved to each (session, extra symbol) in turn, each selected from the fixture market plus
    that one symbol, its record's run.universe held to it."""
    docs = docs_with(tmp_path)
    for session, extra in nights:
        data = record("full")
        data["run"]["session"] = data["run"]["expected_session"] = session
        data["run"]["calendar"]["previous_session"] = None
        symbols = sorted(set(members()) | {extra})
        data["run"]["universe"].update(identity=universe.identity(symbols), size=len(symbols))
        write(docs, raw_of(data), membership=symbols)
    return docs


def test_the_base_is_the_newest_earlier_session_with_a_membership(tmp_path):
    """tests-1, words-6: over three sessions the changes are against the newest earlier one; a record naming no
    previous session says the base's adjacency is not known instead of reading `compared`."""
    docs = sessions_with_members(tmp_path, [("2026-09-08", "ZZ8"), ("2026-09-09", "ZZ9"), ("2026-09-10", "ZZ10")])
    changes = feed_of(docs)["universe"]["changes"]
    assert changes["against"]["session"] == "2026-09-09"
    assert (changes["added"], changes["removed"]) == (["ZZ10"], ["ZZ9"])
    assert changes["status"] == af.COMPARED_PREVIOUS_UNKNOWN and changes["against"]["is_previous_session"] is None
    assert "is not known" in changes["sentence"]
    assert af.check(docs) == []


@pytest.mark.parametrize("fault", ["added", "removed", "older_base", "counts", "status"])
def test_the_gate_derives_the_universe_changes_again_over_the_archive(fault, tmp_path):
    """tests-1: the gate recomputed the difference only against whatever base the feed named, and the counts were
    held by nothing."""
    docs = sessions_with_members(tmp_path, [("2026-09-08", "ZZ8"), ("2026-09-09", "ZZ9"), ("2026-09-10", "ZZ10")])
    feed = feed_of(docs)
    changes = feed["universe"]["changes"]
    if fault == "added":
        changes["added"] = []
    elif fault == "removed":
        changes["removed"] = []
    elif fault == "older_base":                 # a consistent difference against the older session
        older = json.loads((docs / "agent" / "sessions" / "2026-09-08" / "universe.json").read_bytes())
        changes["against"]["session"] = "2026-09-08"
        changes["against"]["data_sha256"] = older["source"]["data_sha256"]
        changes["removed"] = ["ZZ8"]
    elif fault == "counts":
        changes["counts"] = {"added": 0, "removed": 0, "unchanged": 0}
    elif fault == "status":
        changes["status"] = af.COMPARED_ACROSS_GAP
    reseal_file(docs, "feed", feed)
    assert "the feed's universe block or its changes are not what universe.json and the archive give" in \
        af.check(docs)


def test_the_base_is_never_a_session_tonights_retention_lets_go(tmp_path, monkeypatch):
    """tests-1: a base chosen before retention could be the session tonight evicts, leaving a difference no
    later check could read again."""
    monkeypatch.setattr(af, "SESSIONS_MAX", 2)
    docs = sessions_with_members(tmp_path, [("2026-09-09", "ZZ9"), ("2026-09-11", "ZZ11")])
    data = record("full")                                     # a later write of the session between them
    symbols = sorted(set(members()) | {"ZZ10"})
    data["run"]["universe"].update(identity=universe.identity(symbols), size=len(symbols))
    result = write(docs, raw_of(data), membership=symbols)
    assert result["archive"]["evicted"] == ["2026-09-09"]
    changes = feed_of(docs, "2026-09-10")["universe"]["changes"]
    assert changes["status"] == af.NO_PREVIOUS_FEED and changes["against"] is None
    assert af.check(docs) == [] and af.validate(docs)["status"] == af.DERIVED


def test_each_universe_change_status_says_what_the_code_decided():
    """words-6: a mismatched membership read `membership_not_supplied`; a kind this code does not know read as
    two different kinds."""
    base = {"session": "2026-09-10", "source": {"data_sha256": "0" * 64}, "symbols": ["A"],
            "source_kind": "explicit"}
    mismatch = af.universe_changes({"symbols": None, "status": af.MEMBERSHIP_MISMATCH, "source_kind": "explicit"},
                                   base, earlier=True, previous_session="2026-09-10")
    assert mismatch["status"] == af.MEMBERSHIP_MISMATCH and "was not the record's own" in mismatch["sentence"]
    unknown = af.universe_changes({"symbols": ["A"], "source_kind": "unknown"}, {**base, "source_kind": "unknown"},
                                  earlier=True, previous_session="2026-09-10")
    assert unknown["status"] == af.NOT_COMPARABLE and "does not compare" in unknown["sentence"]
    assert "different kinds" not in unknown["sentence"]
    gap = af.universe_changes({"symbols": ["A"], "source_kind": "explicit"}, base, earlier=True,
                              previous_session="2026-09-11")
    assert gap["status"] == af.COMPARED_ACROSS_GAP
    assert set(af.CHANGE_STATUSES) == set(af.schema()["$defs"]["changes"]["properties"]["status"]["enum"])


def test_a_mismatched_membership_is_its_own_status_through_compose(tmp_path):
    """words-6, tests-7: a same-size wrong membership given to universe_file() is a mismatch, and its changes say
    so; validate() derives it again."""
    data = record("full")
    right = members()
    wrong = sorted(right[1:] + ["ZZZ"])
    assert len(wrong) == len(right) and af.identity(wrong) != data["run"]["universe"]["identity"]
    assert af.universe_file(data, "0" * 64, wrong)["status"] == af.MEMBERSHIP_MISMATCH
    docs = docs_with(tmp_path)
    write(docs, membership=wrong)
    feed = feed_of(docs)
    assert feed["universe"]["membership"] == af.MEMBERSHIP_MISMATCH
    assert feed["universe"]["changes"]["status"] == af.MEMBERSHIP_MISMATCH
    assert af.check(docs) == [] and af.validate(docs)["status"] == af.DERIVED


@pytest.mark.parametrize("fault", ["block_membership", "label", "captured_at", "identity"])
def test_the_gate_holds_universe_json_and_its_block_to_the_record(fault, tmp_path):
    """tests-7: the universe block and universe.json were held by nothing beyond the symbols' identity."""
    docs = docs_with(tmp_path)
    write(docs, membership=members())
    feed, uni = feed_of(docs), json.loads(session_file(docs, "universe").read_bytes())
    if fault == "block_membership":
        feed["universe"]["membership"] = af.MEMBERSHIP_MISMATCH
        reseal_file(docs, "feed", feed)
        want = "the feed's universe block or its changes are not what universe.json and the archive give"
    else:
        uni[{"label": "label", "captured_at": "captured_at", "identity": "identity"}[fault]] = "changed"
        reseal_file(docs, "universe", uni)
        want = "universe.json is not the record's run.universe"
    assert want in af.check(docs)


# -------------------------------------------------------------------------- the rows' other statements ---
@pytest.mark.parametrize("drift", ["setup_ticket", "quiet_ticket", "quiet_stage", "quiet_levels", "fabricated_row",
                                   "with_bars", "bars_link"])
def test_the_gate_holds_the_other_lists_and_counts_to_the_record(drift, tmp_path):
    """tests-2, tests-3, tests-8: a setting-up or also-quiet row claimed as a ticket, an also-quiet stage, a check
    row fabricated where the record files none, and the counts and bars links each passed once their own rule was
    removed: the drift test flipped only reaction rows."""
    name = {"setup_ticket": "thin", "fabricated_row": "thin", "with_bars": "thin"}.get(drift, "next")
    docs = docs_with(tmp_path, name, with_orders=True)
    write(docs)
    feed = feed_of(docs)
    c = feed["candidates"]
    if drift == "setup_ticket":
        c["setting_up"][0].update(ticket=True, levels_role=af.LEVELS_TICKET)
        want = "the feed's setting-up tickets are not the record's"
    elif drift == "quiet_ticket":
        c["also_quiet"][0].update(ticket=True, levels_role=af.LEVELS_TICKET)
        want = "an also-quiet row is a ticket"
    elif drift == "quiet_stage":
        c["also_quiet"][0]["funnel"]["stage"] = "ticket"
        want = "a row's funnel stage is not the record's"
    elif drift == "quiet_levels":
        c["also_quiet"][0]["levels"]["trigger"] += 1
        want = "an also-quiet row's levels are not the record's measured trigger and stop"
    elif drift == "fabricated_row":             # AAPL's candidate_checks row is real; the record files no cross_check
        aapl = c["reaction"][0]
        assert aapl["name_checks"]["candidate_checks"] and aapl["name_checks"]["cross_check"] is None
        aapl["name_checks"]["cross_check"] = {"status": "clear", "result": "pass"}
        want = "a row's check rows are not the record's"
    elif drift == "with_bars":
        c["counts"]["with_bars"] += 1
        want = "the feed's counts are not its rows' or its manifest's"
    elif drift == "bars_link":
        c["reaction"][0]["links"].pop("bars")
        want = "a row's bars link is not bars.json's"
    reseal_file(docs, "feed", feed)
    assert want in af.check(docs)


@pytest.mark.parametrize("fault", ["reader", "session_manifest", "files_role", "rebound", "unavailable_files",
                                   "noncanonical", "renamed", "run_frames_count"])
def test_the_gates_binding_rules_each_refuse_their_own_fault(fault, tmp_path):
    """tests-4, tests-5: seven of the gate's binding rules, and the row count of a bars entry from the run's
    frames, could each be deleted with every test green."""
    data = record("full")
    if fault == "run_frames_count":                 # MSFT's bars come from the run's frames, not a record series
        series = data["bursts"][4]["series"]
        data["bursts"][4]["series"] = []
    docs = docs_with(tmp_path, raw=raw_of(data), with_orders=True)
    (docs / "reader.json").write_bytes(b'{"reader": 1}\n')
    if fault == "run_frames_count":
        write(docs, bars={"MSFT": series})
    elif fault == "unavailable_files":
        write(docs)
        files = latest(docs)["files"]
        bad = record("full")
        bad["bursts"][2]["rank"] = 0
        assert write(docs, raw_of(bad))["status"] == af.UNAVAILABLE
    else:
        write(docs)
    assert af.check(docs) == []
    man = latest(docs)
    session = man["session"]
    folder = docs / "agent" / "sessions" / session

    def install_manifest(value, *, encode=af.encode, session_copy=True):
        raw = encode(af.sealed({k: v for k, v in value.items() if k != "content_sha256"}))
        (docs / "agent" / "latest.json").write_bytes(raw)
        if session_copy:
            (folder / "manifest.json").write_bytes(raw)
            reindex(docs, value["session"])
    if fault == "reader":
        (docs / "reader.json").write_bytes(b'{"reader": 2}\n')
        want = "agent/latest.json's reader_sha256 is not the committed reader.json's"
    elif fault == "session_manifest":
        (folder / "manifest.json").write_bytes(af.encode({**man, "run_id": "another"}))
        reindex(docs, session)
        want = "agent/latest.json is not the session's manifest.json"
    elif fault == "files_role":
        man["files"] = [f for f in man["files"] if f["role"] != "bars"]
        install_manifest(man)
        want = "the manifest does not name the session's files"
    elif fault == "rebound":
        feed = feed_of(docs)
        feed["source"]["data_sha256"] = "0" * 64
        reseal_file(docs, "feed", feed)
        want = f"agent/sessions/{session}/feed.json is not bound to data.json"
    elif fault == "unavailable_files":
        man["files"] = files
        install_manifest(man, session_copy=False)
        want = "an unavailable manifest names files"
    elif fault == "noncanonical":
        install_manifest(man, encode=lambda v: (json.dumps(v, sort_keys=True, indent=2) + "\n").encode())
        want = "agent/latest.json is not in its canonical encoding"
    elif fault == "renamed":
        renamed = docs / "agent" / "sessions" / "2026-09-12"
        renamed.mkdir()
        for f in man["files"]:
            value = json.loads((docs / "agent" / f["path"]).read_bytes())
            value["session"] = "2026-09-12"
            if f["role"] == "feed":
                value["universe"]["session"] = "2026-09-12"
            raw = af.encode(value)
            (renamed / Path(f["path"]).name).write_bytes(raw)
            f.update(path=f"sessions/2026-09-12/{Path(f['path']).name}", bytes=len(raw),
                     sha256=hashlib.sha256(raw).hexdigest())
        shutil.rmtree(folder)
        man["session"] = "2026-09-12"
        raw = af.encode(af.sealed({k: v for k, v in man.items() if k != "content_sha256"}))
        (docs / "agent" / "latest.json").write_bytes(raw)
        (renamed / "manifest.json").write_bytes(raw)
        index = json.loads((docs / "agent" / "index.json").read_bytes())
        index["sessions"]["2026-09-12"] = index["sessions"].pop(session)
        index["latest"] = "2026-09-12"
        (docs / "agent" / "index.json").write_bytes(af.encode(index))
        reindex(docs, "2026-09-12")
        want = "the manifest's session is not the record's"
    elif fault == "run_frames_count":
        bars = json.loads(session_file(docs, "bars").read_bytes())
        assert bars["tickers"]["MSFT"]["source"] == af.RUN_FRAMES
        bars["tickers"]["MSFT"]["rows"] = bars["tickers"]["MSFT"]["rows"][:-1]
        reseal_file(docs, "bars", bars)
        want = "bars.json does not count its own rows"
    assert want in af.check(docs), af.check(docs)


# ----------------------------------------- what a reader acts on, held to the record (fourth review, consumer) ---
def reseal_manifest(docs: Path, change) -> None:
    """Change latest.json and reseal it, its session's manifest.json and the index entry over it: a manifest whose
    hashes hold but whose statements are changed."""
    man = latest(docs)
    change(man)
    man = af.sealed({k: v for k, v in man.items() if k != "content_sha256"})
    raw = af.encode(man)
    (docs / "agent" / "latest.json").write_bytes(raw)
    (docs / "agent" / "sessions" / man["session"] / "manifest.json").write_bytes(raw)
    reindex(docs, man["session"])
    index = json.loads((docs / "agent" / "index.json").read_bytes())
    index["sessions"][man["session"]]["published_at"] = man["published_at"]
    (docs / "agent" / "index.json").write_bytes(af.encode(index))


def af_now():
    from datetime import datetime, timezone
    return datetime(2026, 9, 14, 13, 0, tzinfo=timezone.utc)


def row_of(feed: dict, ticker: str, where: str = "reaction") -> dict:
    return next(r for r in feed["candidates"][where] if r["ticker"] == ticker)


def _bump(levels: dict, name: str, by) -> None:
    levels[name] = round(levels[name] + by, 2)


HELD_ROW = "a reaction row's grade, mechanical grade, score or bar is not the record's"
HELD_REGISTRY = "the feed's event registry coverage or review date is not the record's"
#: one wrong value of the right type a reader acts on, each resealed so every hash holds: (fixture, change, what
#: the gate says). notrade's AAPL is A+ mechanically and C after the reader, so a grade copied from the wrong
#: field is told apart; next's NVDA is a reaction ticket, notrade's COIL a setting-up one, full's AMD a recorded
#: plan that is no ticket, full's MSFT a reaction row the record planned nothing for.
FEED_FAULTS = {
    "light": ("next", lambda f: f["night"].update(light="red"), "the feed's light is not the record's regime verdict"),
    "entry_window": ("next", lambda f: f["night"]["entry_window"].update(cutoff_at=f["night"]["entry_window"]["closes_at"]),
                     "the feed's entry window is not the record's"),
    "account": ("next", lambda f: f["night"]["account"].update(equity=f["night"]["account"]["equity"] * 10),
                "the feed's account is not the record's"),
    "funnel_regime": ("next", lambda f: f["night"]["funnel"].update(regime="red"), "the feed's funnel regime is not the record's"),
    "registry_coverage": ("next", lambda f: f["night"]["event_registry"].update(coverage="all_events"), HELD_REGISTRY),
    "registry_reviewed_on": ("next", lambda f: f["night"]["event_registry"].update(reviewed_on="2030-01-01"), HELD_REGISTRY),
    "grade": ("notrade", lambda f: row_of(f, "AAPL").update(grade="A+"), HELD_ROW),
    "grade_mechanical": ("notrade", lambda f: row_of(f, "AAPL").update(grade_mechanical="C"), HELD_ROW),
    "score": ("next", lambda f: row_of(f, "NVDA").update(score=row_of(f, "NVDA")["score"] + 1), HELD_ROW),
    "bar_close": ("next", lambda f: _bump(row_of(f, "NVDA")["bar"], "close", 1), HELD_ROW),
    "ticket_trigger": ("next", lambda f: _bump(row_of(f, "NVDA")["levels"], "trigger", -1),
                       "NVDA's trigger, limit, stop or share count is not its recorded plan's"),
    "ticket_stop": ("next", lambda f: _bump(row_of(f, "NVDA")["levels"], "stop", -1),
                    "NVDA's trigger, limit, stop or share count is not its recorded plan's"),
    "setup_ticket_shares": ("notrade", lambda f: _bump(row_of(f, "COIL", "setting_up")["levels"], "shares", 1),
                            "COIL's trigger, limit, stop or share count is not its recorded plan's"),
    "research_limit": ("full", lambda f: _bump(row_of(f, "AMD")["levels"], "limit", 1),
                       "AMD's trigger, limit, stop or share count is not its recorded plan's"),
    "derived_size": ("full", lambda f: row_of(f, "MSFT")["levels"].update(shares=3, cost=300.0),
                     "MSFT has no recorded plan and its levels are not derived ones without a size"),
    "ticket_no_stop": ("next", lambda f: row_of(f, "NVDA")["levels"].pop("stop"),
                       "a ticket row does not name its trigger, limit, stop and share count as numbers"),
    # a row's bars summary with its count kept: only its first and last session or its source say otherwise
    "bars_summary_first": ("next", lambda f: row_of(f, "NVDA")["bars"].update(first="2026-01-02"),
                           "a row's bars summary is not bars.json's"),
    "bars_summary_source": ("next", lambda f: row_of(f, "NVDA")["bars"].update(
        source=af.RUN_FRAMES if row_of(f, "NVDA")["bars"]["source"] != af.RUN_FRAMES else af.RECORD_SERIES),
        "a row's bars summary is not bars.json's"),
}


@pytest.mark.parametrize("fault", sorted(FEED_FAULTS))
def test_the_gate_holds_what_a_reader_acts_on_to_the_record(fault, tmp_path):
    """feed-consumer-0 (fourth review): a feed whose ticket levels, light, entry window, grades, bar, account and
    registry coverage were not the record's, resealed so every hash held, passed the schema and the gate; only
    --check, which no workflow runs on the nightly tree, refused it. The gate names each now."""
    name, change, want = FEED_FAULTS[fault]
    docs = docs_with(tmp_path, name, with_orders=True)
    write(docs)
    assert af.check(docs) == []
    feed = feed_of(docs)
    change(feed)
    assert af.problems(feed, "feed") == []                # the schema alone cannot see any of these
    reseal_file(docs, "feed", feed)
    found = af.check(docs)
    assert want in found, found


#: one wrong manifest field of the right type, resealed: what an agent judges freshness and the session by
MANIFEST_FAULTS = {
    "expected_session": (lambda m: m.update(expected_session="2030-01-02"), "the manifest's expected_session is not the record's"),
    "applicable_session": (lambda m: m.update(applicable_session="2030-01-02"),
                           "the manifest's applicable_session is not the record's"),
    "published_at": (lambda m: m.update(published_at="2030-01-01T00:00:00+00:00"), "the manifest's published_at is not the record's"),
    "run_id": (lambda m: m.update(run_id="another"), "the manifest's run_id is not the record's"),
    "rules_version": (lambda m: m.update(rules_version="0" * 12), "the manifest's rules_version is not the record's"),
    "completion_at": (lambda m: m["freshness"]["expected"].update(completion_at="2030-01-01T16:15:00-05:00"),
                      "the manifest's freshness instants are not the record's"),
    "recovery_until": (lambda m: m["freshness"]["expected"].update(recovery_until="2030-01-01T09:30:00-05:00"),
                       "the manifest's freshness instants are not the record's"),
    "unknown": (lambda m: m["freshness"]["expected"]["unknown"].update(next_session="said to be unknown"),
                "the manifest's freshness instants are not the record's"),
    "universe_size": (lambda m: m["counts"].update(universe_size=m["counts"]["universe_size"] + 1),
                      "the manifest's universe size or change status is not the record's or the feed's"),
}


@pytest.mark.parametrize("fault", sorted(MANIFEST_FAULTS))
def test_the_gate_holds_the_manifests_own_copies_of_the_record(fault, tmp_path):
    """feed-consumer-0: the manifest's freshness instants, its sessions and its universe size passed the schema,
    the gate and --check whatever they said, and guide step 6 tells an agent to judge freshness with them."""
    change, want = MANIFEST_FAULTS[fault]
    docs = docs_with(tmp_path, "next", with_orders=True)
    write(docs, membership=members("next"))
    assert af.check(docs) == []
    reseal_manifest(docs, change)
    assert af.problems(latest(docs), "manifest") == []
    found = af.check(docs)
    assert want in found, found


def test_the_gate_holds_a_ticket_rows_levels_to_the_bound_orders_json_ticket(tmp_path):
    """feed-consumer-0: every ticket row's trigger, limit, stop and shares against the bound orders.json ticket,
    with every other binding made to hold: the plan and the feed agree, the handoff names another stop."""
    docs = docs_with(tmp_path, "next", with_orders=True)
    write(docs)
    doc = json.loads((docs / "orders.json").read_bytes())
    _bump(next(t for t in doc["tickets"] if t["symbol"] == "NVDA")["protective_stop"], "stop_price", -1)
    raw = orders.encode(doc)
    (docs / "orders.json").write_bytes(raw)
    sha = hashlib.sha256(raw).hexdigest()
    reseal_manifest(docs, lambda m: m["source"].update(orders_sha256=sha))
    feed = feed_of(docs)
    feed["night"]["orders"]["sha256"] = sha
    reseal_file(docs, "feed", feed)
    assert af.check(docs) == ["NVDA's ticket levels are not the committed orders.json ticket's"]


def test_a_ticket_row_carries_its_four_levels_by_a_definition_the_check_applies(tmp_path):
    """feed-consumer-0: a ticket row's levels.stop, limit, trigger and shares could each be missing, and the
    entry window's and the freshness block's instants too, with neither the schema nor the gate refusing. The
    schema requires the entry window's six fields and the freshness block's instants; its subset has no
    conditional, so `ticket_levels` is applied to every ticket row by the evening and by the gate."""
    from src import freshness
    b = built("next", tmp_path)
    feed, man = b["feed"], b["manifest"]
    assert af.problems(feed, "feed") == [] and af.problems(man, "manifest") == [] and af.ticket_level_problems(feed) == []
    for key in af.ENTRY_WINDOW:
        f = copy.deepcopy(feed)
        del f["night"]["entry_window"][key]
        assert af.problems(f, "feed"), key
    for key in freshness.EXPECTED_FIELDS:
        m = copy.deepcopy(man)
        del m["freshness"]["expected"][key]
        assert af.problems(m, "manifest"), key
    for key in af.HELD_LEVELS:
        f = copy.deepcopy(feed)
        del row_of(f, "NVDA")["levels"][key]
        assert af.problems(f, "feed") == [] and af.ticket_level_problems(f), key
        forged = {**b, "feed": f}
        with pytest.raises(af.Refusal, match="a ticket row does not name its trigger, limit, stop and share count"):
            af._check_built(forged)
    # the same levels missing on a research row are no ticket's, and nothing applies the definition to them
    f = copy.deepcopy(built("full", tmp_path / "full")["feed"])
    del row_of(f, "AMD")["levels"]["stop"]
    assert af.ticket_level_problems(f) == []


@pytest.mark.parametrize("name", ["full", "red", "next", "notrade", "yellow"])
def test_the_gates_four_levels_of_a_recorded_plan_are_what_the_row_prints(name, tmp_path):
    """recorded_levels() reads a plan's trigger, limit, stop and share count with the standard library, as
    brief.levels() prints them: no limit or stop for a burst the plan rule withheld, and no share count for a plan
    it did not find eligible (TSLA on the full and yellow nights is both); a plan sized to no share on a red night
    keeps its 0 (COIL). The gate holds every recorded row to it."""
    data = record(name)
    feed = built(name, tmp_path)["feed"]
    seen = {"withheld": 0, "unsized": 0}
    for where, rows in (("reaction", data["bursts"]), ("setting_up", (data.get("watchlist") or {}).get("top") or [])):
        for rec, row in zip(rows, feed["candidates"][where]):
            p = rec.get("plan")
            if not isinstance(p, dict):
                continue
            want = {k: row["levels"].get(k) for k in af.HELD_LEVELS}
            assert af.recorded_levels(p) == want, (name, row["ticker"])
            seen["withheld"] += bool(p.get("kind") == "burst" and p.get("ticket_refusal"))
            seen["unsized"] += p.get("eligible") is not True
    if name in ("full", "yellow"):
        assert seen == {"withheld": 1, "unsized": 1}, seen


def test_a_derived_row_carries_no_share_count_and_no_cost(tmp_path):
    """feed-consumer-2 (fourth review): on a real yellow night 993 of 1,104 reaction rows carried derived shares and
    a cost for names the record planned nothing for, beside a guide saying no row carries a share count its plan
    does not. A derived row carries neither; a recorded plan keeps its own."""
    for name in ("full", "red", "notrade"):
        rows = built(name, tmp_path / name)["feed"]["candidates"]["reaction"]
        derived = [r for r in rows if (r["levels"] or {}).get("source") == "derived"]
        assert derived, name
        assert not any(set(af.DERIVED_DROPPED) & set(r["levels"]) for r in derived), name
    amd = row_of(built("full", tmp_path / "again")["feed"], "AMD")
    assert amd["levels"]["source"] == "record" and {"shares", "cost"} <= set(amd["levels"])


@pytest.mark.parametrize("name", ["full", "notrade"])
def test_a_rows_grade_is_the_records_final_grade_and_its_mechanical_one_beside_it(name, tmp_path):
    """feed-consumer-3 (fourth review): the grade assertion ran over `full` alone, where every grade is its
    mechanical one, so a feed printing the mechanical grade as the final one passed. notrade's four A+ names the
    reader lowered to C tell the two apart, here and in the golden notrade archive."""
    data = record(name)
    rows = {r["ticker"]: r for r in built(name, tmp_path)["feed"]["candidates"]["reaction"]}
    for b in data["bursts"]:
        assert (rows[b["ticker"]]["grade"], rows[b["ticker"]]["grade_mechanical"]) == (b["grade"], b["grade_mechanical"])
    if name == "notrade":
        lowered = [b["ticker"] for b in data["bursts"] if b["grade"] != b["grade_mechanical"]]
        assert lowered and all(rows[t]["grade"] == "C" and rows[t]["grade_mechanical"] == "A+" for t in lowered)
        golden = json.loads((GOLDEN / "notrade" / "sessions" / "2026-09-10" / "feed.json").read_bytes())
        assert [r["ticker"] for r in golden["candidates"]["reaction"] if r["grade"] != r["grade_mechanical"]] == lowered


@pytest.mark.parametrize("name", ["full", "red", "yellow", "next", "closed"])
def test_the_light_is_the_records_regime_verdict(name, tmp_path):
    """feed-consumer-3: night.light was held by the golden bytes alone."""
    want = record(name)["breadth"]["regime"]["verdict"]
    assert want in ("green", "yellow", "red")
    assert built(name, tmp_path)["feed"]["night"]["light"] == want


def test_a_rows_bars_summary_is_bars_jsons_own_entry_and_an_also_quiet_row_routes_to_setting_up(tmp_path):
    """feed-consumer-3: a row's bars summary (its count, first and last session, source) and an also-quiet row's
    page route were held by the golden bytes alone."""
    b = built("next", tmp_path, membership=members("next"))
    bars = b["bars"]
    for where in af.LISTS:
        for r in b["feed"]["candidates"][where]:
            entry = bars["tickers"].get(r["ticker"])
            if entry is None:
                assert r["bars"]["n"] == 0
                continue
            dates = entry.get("dates") or bars["axis"][-entry["n"]:]
            assert len(dates) == len(entry["rows"]) == entry["n"]
            assert r["bars"] == {"n": entry["n"], "first": dates[0], "last": dates[-1], "source": entry["source"]}
    quiet = b["feed"]["candidates"]["also_quiet"]
    assert quiet and all(r["links"]["page"] == brief._link("setting-up", r["ticker"]) for r in quiet)
    assert brief._link("setting-up", "VRT") != brief._link("bursts", "VRT")


def test_the_manifests_freshness_is_the_records_own(tmp_path):
    """feed-consumer-3: the manifest's freshness block was held by the golden bytes alone; a manifest() reading no
    record wrote the same instants for every night."""
    from src import freshness
    for name in ("full", "next", "closed", "early"):
        man = built(name, tmp_path / name)["manifest"]
        assert man["freshness"]["expected"] == freshness.expected(record(name)), name
    assert built("full", tmp_path / "a")["manifest"]["freshness"]["expected"] != \
        built("next", tmp_path / "b")["manifest"]["freshness"]["expected"]


def test_the_event_registrys_coverage_is_stated_once_and_blocked_false_never_reads_clear(tmp_path):
    """feed-consumer-1 (fourth review): every row read {blocked: false, status: not_in_registry} with the record's
    caveat dropped, and nothing said the registry is a short manual list. night.event_registry states its
    coverage, review date and note, and the record's own sentence for a name that is not on it, once."""
    data = record("full")
    feed = built("full", tmp_path)["feed"]
    registry = feed["night"]["event_registry"]
    rules = data["rules"]["event_risk"]
    assert registry["coverage"] == rules.get("coverage", rules["registry"].get("coverage")) == "manual_known_events_only"
    assert registry["reviewed_on"] == rules["registry"]["reviewed_on"]
    assert registry["coverage_note"] == brief._text(rules["registry"]["coverage_note"])
    assert registry["not_in_registry"] == ("No applicable entry in the manual event registry; live news and other "
                                          "corporate events have not been cleared.")
    assert registry["meaning"] == af.EVENT_REGISTRY_MEANING and "never that the name is clear" in registry["meaning"]
    limits = " ".join(feed["limits"])
    assert "`blocked: false` (`not_in_registry`) means only that the name is not on that list" in limits
    assert "have not been cleared for any row" in limits
    guide = flat(GUIDE)
    assert "`blocked: false` (`not_in_registry`) means only that the name is not on that list, never that the name is clear" in guide
    assert "A row's `event` clears nothing" in guide and "have not been cleared for any row" in guide
    # a record that archives no registry says so, and the gate holds the block's facts to the record's
    data.pop("rules")
    assert af.event_registry(data) is None and af.registry_data(None) is None


def test_a_ticket_row_says_when_orders_json_was_written_under_an_earlier_handoff_version(tmp_path):
    """feed-consumer-5 (fourth review): a ticket row copied `go` and night_trade_allowed true from an orders.json the
    handoff's own rule voids (an earlier version), and nothing in the feed said so. night.orders.earlier_version
    is orders.earlier_version() of the bound file, the gate holds it, and the feed's first words say what it
    means."""
    docs = docs_with(tmp_path, "next", with_orders=True)
    write(docs)
    assert feed_of(docs)["night"]["orders"]["earlier_version"] is None
    doc = json.loads((docs / "orders.json").read_bytes())
    doc["version"] = orders.VERSION - 1
    # an earlier version's tickets are never read for their levels: another stop there refuses nothing
    _bump(next(t for t in doc["tickets"] if t["symbol"] == "NVDA")["protective_stop"], "stop_price", -1)
    (docs / "orders.json").write_bytes(orders.encode(doc))
    assert write(docs)["status"] == af.DERIVED
    night = feed_of(docs)["night"]["orders"]
    assert night["earlier_version"] == orders.VERSION - 1 == orders.earlier_version((docs / "orders.json").read_bytes())
    assert af.check(docs) == []
    decided = orders.entry_decisions((docs / "orders.json").read_bytes(), None, af_now())
    assert decided["cancel_all"] is True and decided["cancel_all_reason"] == "orders_earlier_version"
    assert "Where `night.orders.earlier_version` is not null" in " ".join(af.READ_FIRST)
    assert "night.orders.earlier_version" in af.ORDERS_NOTE
    # a feed that says the file is this version's is named
    feed = feed_of(docs)
    feed["night"]["orders"]["earlier_version"] = None
    reseal_file(docs, "feed", feed)
    assert af.check(docs) == ["the feed's reading of orders.json is not the committed orders.json's"]


def test_the_manifest_names_the_schema_and_guide_as_pages_serves_them_and_the_gate_asks_for_both(tmp_path):
    """Leads of the fourth review: urls.schema and urls.guide named GitHub's HTML pages, not the files; the schema's
    own $id is the Pages address. served() names both files where docs/ carries them."""
    docs = docs_with(tmp_path, with_orders=True)
    write(docs, membership=members())
    urls = latest(docs)["urls"]
    assert urls["schema"] == af.schema()["$id"] == f"{brief.SITE_URL}operations/agent-feed-schema.json"
    assert urls["guide"] == f"{brief.SITE_URL}operations/agent-feed.md"
    assert not any(name in af.served(docs) for name in af.GUIDE_FILES)
    for name in af.GUIDE_FILES:
        (docs / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / "docs" / name, docs / name)
    assert [n for n in af.served(docs) if not n.startswith("agent/")] == list(af.GUIDE_FILES)
    assert (ROOT / "docs" / ".nojekyll").is_file()        # Pages serves the guide's Markdown as it is


def test_the_guide_defines_every_row_and_level_field_in_the_schemas_own_words(tmp_path):
    """feed-consumer-2 (fourth review): 91 of the feed's field names were defined nowhere in the guide and the schema
    described none of a row's. The guide's one table names every row and level field the schema allows and every
    one a feed carries, each in the words of the property's own `description`; the three eligibility words are
    defined apart, and `sell_half` says it is measured from the planned entry, not the fill."""
    import re
    table = re.findall(r"^\| `([a-z0-9_.]+)` \| ([a-z_, ]+) \| (.*) \|$", GUIDE.read_text(), re.M)
    defs = af.schema()["$defs"]
    lists = {"reaction": ("reaction_row",), "setting_up": ("setup_row",), "also_quiet": ("setup_row",),
             "all": ("reaction_row", "setup_row")}
    named = {}
    for name, where, meaning in table:
        if name.startswith("levels."):
            assert meaning == defs["levels"]["properties"][name[len("levels."):]]["description"], name
            named.setdefault("levels", set()).add(name[len("levels."):])
            continue
        for part in (w.strip() for w in where.split(",")):
            for defn in lists[part]:
                assert meaning == defs[defn]["properties"][name]["description"], (name, defn)
                named.setdefault(defn, set()).add(name)
    for defn in ("reaction_row", "setup_row", "levels"):
        assert set(defs[defn]["properties"]) == named[defn], defn
        assert all("description" in p for p in defs[defn]["properties"].values()), defn
    carried = {"reaction_row": set(), "setup_row": set(), "levels": set()}
    for name in ("full", "next", "red", "notrade"):
        feed = built(name, tmp_path / name)["feed"]
        for where in af.LISTS:
            for r in feed["candidates"][where]:
                carried["reaction_row" if where == "reaction" else "setup_row"].update(r)
                carried["levels"].update(r["levels"] or {})
    for defn, keys in carried.items():
        assert keys <= named[defn], (defn, keys - named[defn])
    guide = flat(GUIDE)
    for word in ("`passes_coil_checks`", "`eligible`", "`levels.plan_rule_eligible`"):
        assert f"| {word} |" in GUIDE.read_text(), word
    assert "the plan's sell-half level, measured from `planned_entry`" in guide
    assert "The handoff (orders.json) measures the same rule from the fill" in \
        defs["levels"]["properties"]["sell_half"]["description"]


def test_the_guide_bounds_the_retry_and_reads_an_unavailable_feed_as_a_404(tmp_path):
    """feed-consumer-4 (fourth review): after a same-session re-run whose feed was unavailable, index.json's latest
    named that session with a derived feed of the superseded record; step 4 said nothing of it, and step 1's
    'fetch again and start over' could never end. Both say what to do now, and the state they describe is real."""
    guide = flat(GUIDE)
    assert "fetch `latest.json` again and start over, once. After a second mismatch" in guide
    assert "treat the feed as not current, read nothing from it and say so" in guide
    assert "As with a 404, read nothing as current: an unavailable `latest.json` is in no session directory" in guide
    assert "that session can carry tonight's own date, bound to a record the site no longer serves" in guide
    # the state: the same session published again and its feed not derived
    docs = docs_with(tmp_path, with_orders=True)
    write(docs, membership=members())
    first = latest(docs)
    data = record("full")
    data["run"]["published_at"] = "2026-09-11T00:20:00+00:00"
    (docs / "data.json").write_bytes(raw_of(data))
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(af, "build_feed", lambda *a, **k: (_ for _ in ()).throw(ValueError("x")))
        assert write(docs)["status"] == af.UNAVAILABLE
    index = json.loads((docs / "agent" / "index.json").read_bytes())
    assert latest(docs)["status"] == af.UNAVAILABLE and latest(docs)["session"] == first["session"]
    assert index["latest"] == first["session"]
    assert index["sessions"][first["session"]]["data_sha256"] != latest(docs)["source"]["data_sha256"]
    assert af.check(docs) == []


@pytest.mark.parametrize("fault", ["missing", "wrong_type"])
def test_an_entry_window_missing_a_field_is_null_and_never_half_written(fault, tmp_path):
    """feed-consumer-0: night.entry_window is all six fields of the record's timing block or null; a window missing
    one, or with one of another type, is not one to act by, and the feed that says so still meets its schema."""
    data = record("next")
    if fault == "missing":
        del data["run"]["timing"]["cutoff_at"]
    else:
        data["run"]["timing"]["shortened"] = "no"
    docs = docs_with(tmp_path, raw=raw_of(data))
    feed = af.compose(docs, raw_of(data))["feed"]
    assert feed["night"]["entry_window"] is None and af.entry_window(data) is None
    assert af.problems(feed, "feed") == []
    assert set(built("next", tmp_path / "whole")["feed"]["night"]["entry_window"]) == set(af.ENTRY_WINDOW)


def test_the_registry_sentence_is_a_recorded_plans_own_where_the_registry_cannot_be_read_again(tmp_path,
                                                                                               monkeypatch):
    """feed-consumer-1: night.event_registry.not_in_registry is the record's own sentence for a name that is not on
    the list: a recorded plan's where one carries it, read before the registry is read again for a candidate, so it
    stands where this code cannot read the archived registry again."""
    from src import event_risk
    assert built("full", tmp_path / "a")["feed"]["night"]["event_registry"]["not_in_registry"].startswith(
        "No applicable entry in the manual event registry")

    def unreadable(*args, **kwargs):
        raise TypeError("an archived registry this code cannot read")
    monkeypatch.setattr(event_risk, "classify", unreadable)
    registry = built("full", tmp_path / "b")["feed"]["night"]["event_registry"]
    assert registry["not_in_registry"] == record("full")["bursts"][0]["plan"]["event_risk"]["reason"]
    # with no recorded plan carrying one either, the sentence is unknown, never invented
    data = record("full")
    for b in data["bursts"]:
        if isinstance(b.get("plan"), dict):
            b["plan"].pop("event_risk", None)
    for r in data.get("watchlist", {}).get("top") or []:
        if isinstance(r.get("plan"), dict):
            r["plan"].pop("event_risk", None)
    docs = docs_with(tmp_path / "c", raw=raw_of(data))
    assert af.compose(docs, raw_of(data))["feed"]["night"]["event_registry"]["not_in_registry"] is None


def test_a_rows_bars_link_is_a_json_pointer_escaped_as_rfc_6901_says():
    """A lead of the fourth review: '/tickers/<ticker>' with no escaping would not resolve for a name holding '/'
    or '~'."""
    assert af.bars_pointer("AAPL") == "/tickers/AAPL"
    assert af.bars_pointer("BRK/B") == "/tickers/BRK~1B"
    assert af.bars_pointer("A~B/C") == "/tickers/A~0B~1C"


def page_site(tmp_path: Path, name: str = "full") -> Path:
    """A site the publication gate can read over a page fixture alone: the fixture as data.json, its compact reader
    and sidecar, the small records the page fetches, and a page loading one script. No file of the live docs/."""
    from src import reader
    root = tmp_path / "site"
    docs = root / "docs"
    docs.mkdir(parents=True)
    (docs / "index.html").write_text('<script src="app.js"></script>')
    (docs / "app.js").write_text("// static asset")
    raw = page(name)
    projected, observations = reader.derive(raw)
    (docs / "data.json").write_bytes(raw)
    (docs / "reader.json").write_bytes(projected)
    (docs / "reader-observations").mkdir()
    (docs / json.loads(projected)["retained_observations"]["path"]).write_bytes(observations)
    for small in ("picks.json", "historical-validation.json", "historical-findings.json"):
        (docs / small).write_bytes(b"{}")
    return root


def test_the_publication_gate_asks_for_the_feed(tmp_path):
    """tests-6: removing the feed from public_files() left every test green: the gate's test called agent_files()
    directly. regress-2: it read the live committed docs/ tree, so its answer depended on the night's record."""
    from tools import publish_dashboard
    root = page_site(tmp_path)
    docs = root / "docs"
    write(docs, membership=None)
    session = latest(docs)["session"]
    names = publish_dashboard.public_files(root)
    assert {"agent/latest.json", "agent/index.json", f"agent/sessions/{session}/feed.json"} <= set(names)
    (docs / "agent" / "sessions" / session / "bars.json").write_bytes(b"{}\n")
    with pytest.raises(RuntimeError, match="agent feed"):
        publish_dashboard.public_files(root)
    problems = []
    names = publish_dashboard.public_files(root, problems)           # the gate's own run: named, never raised
    assert problems and problems[0].startswith("The agent feed does not match the committed publication")
    assert "data.json" in names and not any(n.startswith("agent/") for n in names)


# --------------------------------------------------------------------------------- the reader charts ---
def test_the_full_check_reads_the_reader_charts_off_the_evidence_archive(tmp_path):
    """words-4: validate() read the chart set from the feed's own links, so a dropped link dropped itself from
    the expected bytes and --check passed."""
    data = record("full")
    chart = "d" * 64
    data["bursts"][0]["evidence"]["reader_input"] = {"chart_sha256": chart}
    docs = docs_with(tmp_path, raw=raw_of(data))
    (docs / "evidence").mkdir()
    (docs / "evidence" / f"{chart}.png").write_bytes(b"\x89PNG")
    write(docs)
    assert af.reader_charts(docs) == {chart} and af.validate(docs)["status"] == af.DERIVED
    feed = feed_of(docs)
    del feed["candidates"]["reaction"][0]["links"]["reader_chart"]
    reseal_file(docs, "feed", feed)
    with pytest.raises(ValueError, match="feed.json differs from its derivation"):
        af.validate(docs)
    assert af.main(["--docs", str(docs), "--check"]) == 1


# --------------------------------------------------------------------------------- the module's rules ---
def test_the_bars_normalisation_refuses_what_it_cannot_read():
    """tests-9: the order, duplicate and number rules of _normal() could each be deleted with every test green."""
    rows = [{"date": "2026-09-08", "o": 1, "h": 1, "l": 1, "c": 1, "v": 1},
            {"date": "2026-09-09", "o": 1, "h": 1, "l": 1, "c": 1, "v": 1},
            {"date": "2026-09-10", "o": 1, "h": 1, "l": 1, "c": 1, "v": 1}]
    assert len(af._normal(rows, "2026-09-10")) == 3
    assert af._normal([rows[1], rows[0], rows[2]], "2026-09-10") is None                   # out of order
    assert af._normal([rows[0], rows[0], rows[2]], "2026-09-10") is None                   # a date twice
    assert af._normal([rows[0], {**rows[1], "c": "1"}, rows[2]], "2026-09-10") is None    # not a number
    assert af._normal([rows[0], {**rows[1], "v": True}, rows[2]], "2026-09-10") is None   # a bool is no number
    assert af._normal([rows[0], {**rows[1], "date": "9/9/26"}, rows[2]], "2026-09-10") is None
    assert af._normal(rows, "2026-09-11") == []                                            # ends on another session


def test_a_retained_object_that_is_not_a_frame_gives_no_bars(tmp_path):
    """tests-9: retained_rows() accepted any object its name held."""
    import gzip
    from src import provenance
    folder = tmp_path / "evidence"
    folder.mkdir()
    prompt = {"version": provenance.VERSION, "type": "prompt", "text": "x"}
    key = provenance.digest(prompt)
    (folder / f"{key}.json.gz").write_bytes(gzip.compress(json.dumps(prompt).encode()))
    row = {"evidence": {"source": {"sha256": key}}}
    assert af.retained_rows(folder)(row) is None
    frame = {"version": provenance.VERSION, "type": "frame", "dates": ["2026-09-10"], "columns": ["o", "h"],
             "values": [[1.0], [1.0]]}
    key = provenance.digest(frame)
    (folder / f"{key}.json.gz").write_bytes(gzip.compress(json.dumps(frame).encode()))
    assert af.retained_rows(folder)({"evidence": {"source": {"sha256": key}}}) is None    # not the frame's columns


def test_the_first_check_row_filed_under_a_stage_and_ticker_is_the_one_joined():
    """tests-9."""
    data = {"candidate_checks": {"rows": [{"stage": "burst", "ticker": "A", "n": 1},
                                          {"stage": "burst", "ticker": "A", "n": 2}]}}
    assert af.check_index(data)["candidate_checks"][("burst", "A")]["n"] == 1


def test_a_row_keeps_its_own_admission_words_where_they_differ_from_its_basis(tmp_path):
    """tests-9: the per-basis words rule moved nothing on any fixture."""
    data = record("full")
    burst = [b for b in data["bursts"] if b["admission"]["basis"] == "burst_route"]
    assert len(burst) >= 2
    burst[1]["admission"]["reason"] = "SYNTHETIC: another sentence under the same basis"
    feed = af.compose(docs_with(tmp_path, raw=raw_of(data)), raw_of(data))["feed"]
    rows = {r["ticker"]: r for r in feed["candidates"]["reaction"]}
    assert "reason" not in rows[burst[0]["ticker"]]["admission"]
    assert rows[burst[1]["ticker"]]["admission"]["reason"] == "SYNTHETIC: another sentence under the same basis"
    assert feed["candidates"]["admission_words"]["burst_route"] == burst[0]["admission"]["reason"]


def test_a_staged_file_that_does_not_read_back_installs_nothing(tmp_path, monkeypatch):
    """tests-9: the install's read-back could be deleted with every test green."""
    agent = tmp_path / "agent"
    agent.mkdir()
    (agent / "latest.json").write_bytes(b"old\n")
    real = Path.read_bytes

    def short(path):
        raw = real(path)
        return raw[:-1] if path.parent.name.startswith(af.STAGING_PREFIX) else raw
    monkeypatch.setattr(Path, "read_bytes", short)
    with pytest.raises(ValueError, match="did not read back"):
        af._install(agent, {agent / "latest.json": b"new\n"})
    monkeypatch.setattr(Path, "read_bytes", real)
    assert (agent / "latest.json").read_bytes() == b"old\n"
    assert sorted(p.name for p in agent.iterdir()) == ["latest.json"]


def test_a_rows_bars_summary_names_its_source_and_no_bars_pointer_where_it_has_none(tmp_path):
    """tests-8, tests-9: the summary's source and the bars pointer were held only by the golden bytes."""
    data = record("full")
    series = data["bursts"][4]["series"]
    data["bursts"][4]["series"] = []
    data["bursts"][2]["series"] = []
    docs = docs_with(tmp_path, raw=raw_of(data))
    write(docs, bars={data["bursts"][4]["ticker"]: series})
    rows = {r["ticker"]: r for r in feed_of(docs)["candidates"]["reaction"]}
    assert rows[data["bursts"][4]["ticker"]]["bars"]["source"] == af.RUN_FRAMES
    assert rows["AAPL"]["bars"]["source"] == af.RECORD_SERIES
    missing = rows[data["bursts"][2]["ticker"]]
    assert missing["bars"] == {"n": 0, "missing": af.NO_FRAME} and "bars" not in missing["links"]
    counts = feed_of(docs)["candidates"]["counts"]
    every = [r for where in af.LISTS for r in feed_of(docs)["candidates"][where]]
    assert counts["without_bars"] == 1 and counts["with_bars"] == len(every) - 1


# ----------------------------------------------------------------------------------------- the words ---
GUIDE = ROOT / "docs" / "operations" / "agent-feed.md"


def flat(path: Path) -> str:
    import re
    return re.sub(r"[ \t]*\n[ \t]*", " ", path.read_text())


def readme_feed() -> str:
    text = flat(ROOT / "README.md")
    return text[text.index("### The agent feed"):text.index("### The go-live gate")]


def test_the_manifests_freshness_rule_names_the_manifests_own_fields(tmp_path):
    """words-2: the manifest carried the brief's freshness rule, which names `service.expected`,
    `identity.canonical.sha256` and `identity.entry_window`: fields latest.json does not have."""
    import re
    from src import freshness
    text = " ".join(freshness.RULE)
    for old, _ in af.RULE_NAMES:
        assert old in text, old                        # every replacement still applies to the brief's rule
    docs = docs_with(tmp_path)
    write(docs)
    man, feed = latest(docs), feed_of(docs)
    rule = " ".join(man["freshness"]["rule"])
    assert man["freshness"]["rule"] == af.manifest_rule()
    assert "service." not in rule and "identity." not in rule and "this file is expired" not in rule

    def resolves(value, path):
        for part in path.split("."):
            if not isinstance(value, dict) or part not in value:
                return False
            value = value[part]
        return True
    for name in re.findall(r"`([a-z_]+(?:\.[a-z_]+)+)`", rule):
        assert resolves(man, name) or resolves(feed, name), name
    assert resolves(feed, "night.entry_window.cutoff_at")
    assert "worded in the manifest's own field names" in flat(GUIDE)


def test_the_words_say_where_the_bars_come_from_and_what_holds_them():
    """words-3: the guide and the first words said the feed came from the record 'and nothing else', and the
    gate's docstring that the bars it states are the record's, while a bar from the run's frames is neither."""
    from tools import publish_dashboard
    guide = flat(GUIDE)
    assert "nothing else" not in guide and "nothing else" not in " ".join(af.READ_FIRST)
    assert "the evening run's own fetched frames otherwise" in " ".join(af.READ_FIRST)
    assert "nothing committed holds it otherwise" in guide
    doc = " ".join(publish_dashboard.agent_files.__doc__.split())
    assert "bars it states are the record's" not in doc and "a bar from the run's frames is not in the record" in doc
    assert "the record's own series where a row carries one, else this run's frames" in \
        " ".join(pipeline.publish_agent_feed.__doc__.split())          # words-12


def test_the_words_say_when_a_binding_is_null_and_how_many_files_a_manifest_names():
    """words-5, words-7, words-11."""
    guide, readme = flat(GUIDE), readme_feed()
    assert "`orders_sha256` is `null` where no `orders.json` bound to this record exists" in guide
    assert "for `orders.json` where none bound to this record exists" in readme
    assert "`derived` names three files, or two where `bars.json` was left out over its bound" in guide
    assert "it is the only file ever left out" in guide
    for reason in (af.NO_FRAME, af.NOT_AT_SESSION, af.BARS_OMITTED):
        assert f"`{reason}`" in guide, reason
    assert set(af.schema()["$defs"]["bars_summary"]["properties"]["missing"]["enum"]) == \
        {af.NO_FRAME, af.NOT_AT_SESSION, af.BARS_OMITTED}
    assert "the session's total bytes (its manifest and every file the manifest names)" in guide
    assert "binds this `orders.json` by SHA-256 only when this file is bound to the same record" in \
        flat(ROOT / "docs" / "operations" / "orders.md")


def test_the_index_counts_each_sessions_total_bytes(tmp_path):
    """words-11: index.json's `bytes` is the session's total, which the guide named as its manifest's."""
    docs = two_sessions(tmp_path)
    index = json.loads((docs / "agent" / "index.json").read_bytes())
    for session, entry in index["sessions"].items():
        folder = docs / "agent" / "sessions" / session
        assert entry["bytes"] == sum(p.stat().st_size for p in folder.iterdir())
        assert entry["bytes"] > (folder / "manifest.json").stat().st_size


def test_the_words_never_call_the_feed_paper_only_or_name_a_field_the_record_does_not_have():
    """words-8, words-9, words-10, words-12."""
    guide, readme = flat(GUIDE), readme_feed()
    for text in (guide, readme, " ".join(af.READ_FIRST), af.__doc__):
        assert "paper only" not in " ".join(text.split()).lower(), text[:60]
        assert "only the go-live gate can make" in " ".join(text.split())
    assert "not permission to enter" in guide and "not permission to enter" in readme
    assert "in `orders.json` alone" in guide and "are in `orders.json` alone" in readme
    assert "`run.funnel`" not in guide and "the record's top-level `funnel`" in guide
    assert "`candidates.admission_words`" in guide and "`basis`, `admitted`, and `reason`" in guide
    assert "each with its bars where it has them" in flat(ROOT / "docs" / "operations" / "orders.md")
    for status in af.CHANGE_STATUSES:
        assert f"| `{status}` |" in guide, status
    assert "or one is a kind this code does not compare" in guide


def test_the_words_say_what_an_offline_build_and_a_dry_run_write():
    """contract-1, contract-5."""
    guide = flat(GUIDE)
    assert "It never replaces a session the archive holds" in guide
    assert "A dry run (`source.dry_run`) writes the feed into that run's working tree and its artifact" in guide
    assert "on a dry run (which writes none" in guide
    assert "never replaces one it does" in readme_feed()


def test_the_words_say_what_a_missing_latest_json_means(tmp_path, monkeypatch):
    """confirm-6 (third review): the guide never said what an agent should do when latest.json is absent, a state
    the pipeline leaves (a failed install removes one bound to another record) and the gate accepts."""
    from src import pipeline as pl
    guide = flat(GUIDE)
    assert "**A 404 at `latest.json` means tonight's feed was not installed.**" in guide
    assert "earlier publications, each bound to its own `data.json`; none of them is tonight's" in guide
    assert "`index.json`'s `latest` names the newest of those, not tonight" in guide
    # the state the words describe: the evening's own failure path leaves it, and the gate accepts it
    docs = two_sessions(tmp_path)
    tonight = record("next")
    tonight["run"]["session"] = tonight["run"]["expected_session"] = "2026-09-14"
    (docs / "data.json").write_bytes(raw_of(tonight))
    monkeypatch.setattr(af, "install", lambda *a, **k: (_ for _ in ()).throw(OSError("disk full")))
    pl.publish_agent_feed(docs, tonight, {}, None)
    assert not (docs / "agent" / "latest.json").exists() and af.check(docs) == [] and af.served(docs) == ()
    index = json.loads((docs / "agent" / "index.json").read_bytes())
    assert index["latest"] == "2026-09-11" and sorted(index["sessions"]) == ["2026-09-10", "2026-09-11"]
    bound = {json.loads((docs / "agent" / "sessions" / s / "manifest.json").read_bytes())["source"]["data_sha256"]
             for s in index["sessions"]}
    assert len(bound) == 2 and hashlib.sha256(raw_of(tonight)).hexdigest() not in bound


def test_the_words_say_what_the_evening_never_drops_or_deletes():
    """regress-0, regress-1, regress-2 (third review): the guide, the README and the module's own words said a
    session that does not hold is dropped from the index and its directory removed."""
    guide, readme, module = flat(GUIDE), readme_feed(), " ".join(af.__doc__.split())
    for text in (guide, readme, module):
        assert "dropped from the index" not in text and "its directory removed" not in text, text[:60]
    assert "It removes a session only when retention lets it go, never because a check failed" in guide
    assert "removes one only when retention lets it go, never because a check failed" in readme
    assert "No session is ever dropped or deleted because a check failed" in module
    assert "stays on disk untouched and stays in the index under its stored entry" in guide
    assert "never judged by this code's bounds or shape rules" in guide and \
        "never judged by this code's bounds or shape rules" in readme
    assert "`supersedes` names the manifest that was on disk" in guide
    assert "the newest earlier session in the archive that holds (Retention, below)" in guide


def test_the_words_say_what_an_offline_build_leaves_alone():
    """regress-4 (third review): the refusal said an offline build does not repair the archive while it repaired
    and removed, and neither the guide nor its printed sentence said what it leaves alone. The same words in the
    guide, the README, the printed sentence and the refusals."""
    guide, readme, module = flat(GUIDE), readme_feed(), " ".join(af.__doc__.split())
    kept = "reads no entry again, and admits, evicts and removes nothing"
    assert kept in guide and kept in readme and kept in af.OFFLINE_KEPT
    assert "It repairs nothing either" in module
    assert "leaves every other entry and directory exactly as stored" in guide
    assert "every other index entry and session directory is left exactly as stored" in af.OFFLINE_KEPT
    for refusal in (af.OFFLINE_FULL, af.OFFLINE_NO_INDEX):
        assert refusal.endswith("nothing was written")
    assert "refuses an archive whose index it cannot read, one with session directories and no index, and a " \
           "session that would make another give way" in guide
    assert "refuses an index it cannot read, session directories with no index, and a session that would make " \
           "another give way" in readme


def test_the_words_say_what_the_gate_holds_of_the_set_aside_list_and_with_no_index():
    """confirm-3, confirm-4 (third review); feed-confirm-0 (fourth review) changed which sessions a rebuilt index
    keeps (every directory with a manifest, one that does not hold named as such), and the words with it."""
    guide, readme = flat(GUIDE), readme_feed()
    assert "The gate holds that list to the set-aside files on disk, exactly." in guide
    assert "`latest.json` goes on naming it until the next evening rewrites the manifest" in guide
    assert "whose list the gate holds to the files on disk exactly" in readme
    assert ("With no `index.json` that reads, the sessions are the directories the evening would rebuild the index "
            "from, and one that does not hold is named as not holding.") in guide
    assert ("with no index that reads, the session directories with a manifest are the archive, and one that does "
            "not hold is named as not holding") in readme
    for words in (guide, readme):
        assert "the session directories that hold are the archive" not in words
        assert "the sessions are the directories that hold" not in words


def test_a_rows_reader_block_carries_only_what_the_record_recorded(tmp_path):
    """tests-9: the reader block's null-dropping rule was held only by the golden bytes."""
    data = record("full")
    rows = {r["ticker"]: r for r in built("full", tmp_path)["feed"]["candidates"]["reaction"]}
    for b in data["bursts"]:
        reader = rows[b["ticker"]]["reader"]
        assert None not in reader.values(), b["ticker"]
        if not b.get("claude"):
            assert set(reader) <= {"state", "selected", "purpose", "blockers"}
    data["bursts"][0]["claude"] = {"source": "claude", "grade": None, "score": None, "chart_seen": None}
    data["bursts"][0]["review_selection"] = {}
    row = af.compose(docs_with(tmp_path / "b", raw=raw_of(data)), raw_of(data))["feed"]["candidates"]["reaction"][0]
    state = data["bursts"][0].get("reader_coverage")
    assert row["reader"] == {"source": "claude", **({"state": state} if state is not None else {})}


@pytest.mark.parametrize("fault", ["universe_meaning", "changes_sentence"])
def test_the_full_check_derives_every_byte_the_gate_leaves_as_this_codes_own_words(fault, tmp_path):
    """The gate compares no sentence of this code's, so a merge that rewords one does not turn it red; --check
    derives universe.json and the universe block again, sentences and all (the mutation pass: with validate()'s
    universe derivation dropped, or the feed's own block copied back, nothing failed once the gate held the
    data)."""
    docs = sessions_with_members(tmp_path, [("2026-09-09", "ZZ9"), ("2026-09-10", "ZZ10")])
    if fault == "universe_meaning":
        uni = json.loads(session_file(docs, "universe").read_bytes())
        uni["status_meaning"] = "SYNTHETIC: other words"
        reseal_file(docs, "universe", uni)
        want = "universe.json differs from its derivation"
    else:
        feed = feed_of(docs)
        feed["universe"]["changes"]["sentence"] = "SYNTHETIC: other words."
        reseal_file(docs, "feed", feed)
        want = "feed.json differs from its derivation"
    assert af.check(docs) == []
    with pytest.raises(ValueError, match=want):
        af.validate(docs)


@pytest.mark.parametrize("flag", ["dry_run", "fixture"])
def test_the_gate_holds_the_manifests_dry_run_and_fixture_flags_to_the_record(flag, tmp_path):
    """contract-5: the manifest's dry_run flag decides whether picks.json is bound; the gate holds both flags to
    the record (the mutation pass: the flag rule could be deleted with every test green)."""
    docs = docs_with(tmp_path)
    (docs / "picks.json").write_bytes(page("full-picks"))
    write(docs)
    man = latest(docs)
    assert man["source"]["dry_run"] is False and man["source"]["fixture"] is True
    man["source"][flag] = not man["source"][flag]
    raw = af.encode(af.sealed({k: v for k, v in man.items() if k != "content_sha256"}))
    (docs / "agent" / "latest.json").write_bytes(raw)
    (docs / "agent" / "sessions" / man["session"] / "manifest.json").write_bytes(raw)
    reindex(docs, man["session"])
    assert af.check(docs) == ["agent/latest.json's dry_run or fixture is not the record's"]
