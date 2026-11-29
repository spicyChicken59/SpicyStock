"""The agent feed as the evening writes it, through the doubles: after ``run_evening()`` the feed is bound to the
record's final bytes and to the handoff written before it, its bars are the run's frames, its universe is the
membership the run selected from, nothing it does can cost the night its record, its exit code or a problem
word, and it pins no evidence object. Every night here is pinned to an instant."""
from __future__ import annotations

import hashlib
import json
import logging
import shutil
from pathlib import Path

import pandas as pd

from src import agent_feed as af
from src import orders, pipeline, provenance
from tests.test_pipeline import EVENING, claude, evening, market  # noqa: F401  (fixtures)

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "tests" / "fixtures" / "page"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def latest(docs: Path) -> dict:
    return json.loads((docs / "agent" / "latest.json").read_bytes())


def feed_of(docs: Path) -> dict:
    return json.loads((docs / "agent" / "sessions" / latest(docs)["session"] / "feed.json").read_bytes())


def test_a_clean_night_writes_a_feed_bound_to_the_final_bytes_and_the_handoff(market, claude, fake_resend, tmp_path):
    rep, data, docs = evening(tmp_path, market)
    assert rep.exit_code() == 0 and rep.status == "ok" and rep.problems == []
    man = latest(docs)
    assert man["status"] == af.DERIVED and data["run"]["email"] == "delivered"
    # bound to the bytes on disk after the restamp that follows delivery, and to the handoff written before it
    assert man["source"]["data_sha256"] == sha(docs / "data.json")
    assert man["source"]["orders_sha256"] == sha(docs / orders.FILE)
    assert man["source"]["picks_sha256"] == sha(docs / "picks.json")
    assert man["source"]["reader_sha256"] == sha(docs / "reader.json")
    assert man["mode"] == json.loads((docs / orders.FILE).read_bytes())["mode"] == "paper"
    assert af.check(docs) == []
    # the full check: every row re-derived byte for byte, every bar held to its retained source frame
    assert af.validate(docs)["status"] == af.DERIVED
    universe = json.loads((docs / "agent" / "sessions" / man["session"] / "universe.json").read_bytes())
    assert universe["status"] == af.MEMBERSHIP_RETAINED and universe["symbols"] == sorted(market)
    feed = feed_of(docs)
    assert feed["universe"]["changes"]["status"] == af.NO_PREVIOUS_FEED
    assert [r["ticker"] for r in feed["candidates"]["reaction"]] == [b["ticker"] for b in data["bursts"]]
    assert all(r["bars"]["n"] > 0 for name in af.LISTS for r in feed["candidates"][name])
    assert not list((docs / "agent").glob(af.STAGING_PREFIX + "*"))


def test_the_next_night_compares_its_universe_with_the_first(market, claude, fake_resend, tmp_path):
    from datetime import timedelta
    evening(tmp_path, market)
    rep, data, docs = evening(tmp_path, market, now=EVENING + timedelta(days=1))
    assert rep.exit_code() == 0
    changes = feed_of(docs)["universe"]["changes"]
    assert changes["status"] == af.COMPARED and changes["counts"]["added"] == changes["counts"]["removed"] == 0
    assert changes["against"]["session"] == "2026-09-10" and changes["against"]["is_previous_session"] is True
    assert sorted(json.loads((docs / "agent" / "index.json").read_bytes())["sessions"]) == ["2026-09-10", "2026-09-11"]
    assert af.check(docs) == []


def test_an_evening_over_a_session_that_does_not_hold_removes_nothing_and_stands(market, claude, fake_resend,
                                                                                tmp_path, caplog):
    """regress-0 (third review), through run_evening(): an archived file changed after it was written. The
    evening after neither drops the session from the index nor removes its directory; the night stands, the run
    log says so, and the gate names the session until a person acts."""
    from datetime import timedelta
    evening(tmp_path, market)
    rep, data, docs = evening(tmp_path, market, now=EVENING + timedelta(days=1))
    assert rep.exit_code() == 0 and af.check(docs) == []
    first = docs / "agent" / "sessions" / "2026-09-10"
    (first / "feed.json").write_bytes((first / "feed.json").read_bytes()[:-1] + b" ")
    before = {p.name: p.read_bytes() for p in first.iterdir()}
    stored = json.loads((docs / "agent" / "index.json").read_bytes())["sessions"]["2026-09-10"]
    with caplog.at_level(logging.WARNING, logger="spicystock.agent_feed"):
        rep, data, docs = evening(tmp_path, market, now=EVENING + timedelta(days=4))      # Monday 14 September
    assert rep.exit_code() == 0 and rep.status == "ok" and rep.problems == []
    assert latest(docs)["session"] == "2026-09-14" and latest(docs)["status"] == af.DERIVED
    assert {p.name: p.read_bytes() for p in first.iterdir()} == before
    index = json.loads((docs / "agent" / "index.json").read_bytes())["sessions"]
    assert sorted(index) == ["2026-09-10", "2026-09-11", "2026-09-14"] and index["2026-09-10"] == stored
    assert "the archived sessions 2026-09-10 do not hold" in caplog.text and "nothing was removed" in caplog.text
    assert af.check(docs) == ["agent/sessions/2026-09-10 is not the session its index entry names: its directory, "
                              "manifest or named files do not hold"]
    # the universe is compared against the session that holds, across the one that does not
    assert feed_of(docs)["universe"]["changes"]["against"]["session"] == "2026-09-11"


def test_a_dry_run_writes_the_feed_for_the_record_it_wrote(market, claude, fake_resend, tmp_path):
    rep, data, docs = evening(tmp_path, market, dry_run=True)
    assert rep.exit_code() == 0 and latest(docs)["source"]["dry_run"] is True
    assert latest(docs)["source"]["picks_sha256"] is None and af.check(docs) == []


def test_a_dry_run_after_a_real_night_binds_no_picks_json(market, claude, fake_resend, tmp_path):
    """contract-5: a dry run writes no picks.json, and the manifest bound the earlier night's one as this
    record's."""
    from datetime import timedelta
    evening(tmp_path, market)
    picks = (tmp_path / "docs" / "picks.json").read_bytes()
    rep, data, docs = evening(tmp_path, market, now=EVENING + timedelta(days=1), dry_run=True)
    assert rep.exit_code() == 0 and (docs / "picks.json").read_bytes() == picks       # the earlier night's
    man = latest(docs)
    assert man["source"]["dry_run"] is True and man["source"]["picks_sha256"] is None
    assert af.check(docs) == []


def test_each_ticket_row_carries_the_evenings_orders_json_verdict(market, claude, fake_resend, tmp_path):
    """fidelity-0: the evening writes the feed after the handoff, so each ticket row carries the verdict the
    orders.json installed beside it gives that ticket."""
    rep, data, docs = evening(tmp_path, market)
    feed, doc = feed_of(docs), json.loads((docs / orders.FILE).read_bytes())
    tickets = {(t["setup_type"], t["symbol"]): t for t in doc["tickets"]}
    rows = [(kind, r) for kind, name in (("burst", "reaction"), ("anticipation", "setting_up"))
            for r in feed["candidates"][name] if r["ticket"]]
    assert rows and {(kind, r["ticker"]) for kind, r in rows} == set(tickets)
    for kind, r in rows:
        t = tickets[(kind, r["ticker"])]
        assert r["orders"] == {"status": t["status"], "reasons": t["reasons"], "ticket_id": t["id"],
                               "night_trade_allowed": doc["trade_allowed"],
                               "night_reasons": [x["code"] for x in doc["reasons"] if x["scope"] == "night"]}
    assert feed["night"]["orders"]["trade_allowed"] is doc["trade_allowed"]
    assert feed["night"]["orders"]["sha256"] == sha(docs / orders.FILE) == latest(docs)["source"]["orders_sha256"]


def test_the_feed_never_costs_the_night(market, claude, fake_resend, tmp_path, monkeypatch, caplog):
    stale = tmp_path / "b" / "docs" / "agent"
    stale.parent.mkdir(parents=True)
    shutil.copytree(ROOT / "tests" / "fixtures" / "agent" / "red", stale)        # another record's feed

    def boom(*args, **kwargs):
        raise OSError("disk full")
    monkeypatch.setattr(af, "write_publication", boom)
    with caplog.at_level(logging.WARNING):
        rep, data, docs = evening(tmp_path / "b", market)
    assert rep.exit_code() == 0 and rep.status == "ok" and rep.problems == [] and rep.stage == "email"
    assert "Agent feed unavailable (OSError)" in caplog.text
    # the earlier latest.json is bound to an earlier record's bytes, so it is removed; the archive stays
    assert latest_gone(docs) and (docs / "agent" / "sessions").is_dir()


def latest_gone(docs: Path) -> bool:
    return not (docs / "agent" / "latest.json").exists()


def test_a_feed_that_cannot_be_derived_says_so_and_the_night_stands(market, claude, fake_resend, tmp_path, monkeypatch):
    monkeypatch.setattr(af, "build_feed", lambda *a, **k: (_ for _ in ()).throw(TypeError("x")))
    rep, data, docs = evening(tmp_path, market)
    assert rep.exit_code() == 0 and rep.status == "ok"
    man = latest(docs)
    assert man["status"] == af.UNAVAILABLE and man["source"]["data_sha256"] == sha(docs / "data.json")
    assert af.check(docs) == []


def test_the_hook_runs_after_the_handoff_and_before_the_retained_copies_with_the_runs_membership():
    body = (ROOT / "src" / "pipeline.py").read_text().split("def finish_publication", 1)[1].split("\ndef ", 1)[0]
    order = [body.index(name) for name in ("publish_orders(", "publish_agent_feed(", "publish_strategy(",
                                           "retain_publication(")]
    assert order == sorted(order)
    run = (ROOT / "src" / "pipeline.py").read_text().split("def run_evening", 1)[1].split("\ndef ", 1)[0]
    assert run.count("finish_publication(") == run.count("membership=uni.symbols") == 2


def test_the_hook_reads_the_bars_off_the_runs_frames(tmp_path, monkeypatch):
    docs = tmp_path / "docs"
    docs.mkdir()
    data = json.loads((PAGE / "full.json").read_bytes())
    row = data["bursts"][4]
    series = row["series"]
    row["series"] = []
    raw = (json.dumps(data, indent=1) + "\n").encode()
    (docs / "data.json").write_bytes(raw)
    index = pd.DatetimeIndex([s["date"] for s in series])
    frame = pd.DataFrame({"Open": [s["o"] for s in series], "High": [s["h"] for s in series],
                          "Low": [s["l"] for s in series], "Close": [s["c"] for s in series],
                          "Volume": [s["v"] for s in series]}, index=index)
    passed = {}
    real = af.write_publication

    def capture(docs, **kwargs):
        passed.update(kwargs["bars"])
        return real(docs, **kwargs)
    monkeypatch.setattr(af, "write_publication", capture)
    pipeline.publish_agent_feed(docs, data, {row["ticker"]: frame, "SPY": frame}, None)
    # the hook hands the feed the candidates' frames alone (tests-10: the test had held only what the feed wrote,
    # which reads candidate tickers whatever it is given)
    assert set(passed) == {row["ticker"]}
    bars = json.loads((docs / "agent" / "sessions" / "2026-09-10" / "bars.json").read_bytes())
    entry = bars["tickers"][row["ticker"]]
    assert entry["source"] == af.RUN_FRAMES and entry["n"] == af.BARS_SESSIONS
    got = [[r["date"], *[r[c] for c in af.BAR_COLUMNS]] for r in af.bars_rows(bars, row["ticker"])]
    assert got == [[s["date"], s["o"], s["h"], s["l"], s["c"], s["v"]] for s in series[-af.BARS_SESSIONS:]]
    assert "SPY" not in bars["tickers"]                               # the benchmark is no candidate


def test_the_feed_pins_no_evidence_object_but_the_reader_charts(market, claude, fake_resend, tmp_path):
    rep, data, docs = evening(tmp_path, market)
    with_feed, _ = provenance.named_objects(docs)
    shutil.move(str(docs / "agent"), str(tmp_path / "agent"))
    without, _ = provenance.named_objects(docs)
    added = with_feed - without
    objects = {p.name.split(".")[0]: p.name for p in (docs / "evidence").iterdir()}
    assert all(objects.get(name, "").endswith(".png") for name in added if name in objects)
    assert not {name for name in added if objects.get(name, "").endswith(".json.gz")}
    # and what the feed's own files name is exactly the evening's reader charts (tests-10: the test passed as well
    # when none was linked, and data.json names the chart too, so it is not among `added`)
    charts = {b["evidence"]["reader_input"]["chart_sha256"] for b in data["bursts"]
              if (b.get("evidence") or {}).get("reader_input", {}).get("chart_sha256")}
    named = set()
    for path in (tmp_path / "agent").rglob("*"):
        if path.is_file():
            named |= set(af.names_pinned(path.read_bytes(), set(objects)))
    assert charts and named == charts and all(objects[n].endswith(".png") for n in named)
