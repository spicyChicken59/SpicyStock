"""The strategy page (src/strategy_page.py, tools/build_strategy_page.py).

These hold the committed page to what the code and the committed record
write, every number on it to a constant or a record field (a change to
either moves the page, and the module types no digit of its own), every
exit rule and the EP9M attribution to plan.EXIT_RULES, the funnel to the
record's own sentence, and the evening's write and the gate's inventory to
the page."""
from __future__ import annotations

import ast
import copy
import json
import re
from html import unescape
from pathlib import Path

import pytest

from src import breadth, pipeline, plan, quality, scans, strategy_page as sp

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
RAW = (DOCS / "data.json").read_bytes()


def text_of(page: str) -> str:
    return unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page)))


def _strings(value, out: list) -> list:
    if isinstance(value, str):
        out.append(value)
    elif isinstance(value, dict):
        for v in value.values():
            _strings(v, out)
    elif isinstance(value, list):
        for v in value:
            _strings(v, out)
    return out


def python_words(text: str, data) -> list[str]:
    """The Python words (None, nan) the page's text carries outside the
    strings the record itself wrote, which the page quotes verbatim."""
    quoted = [s for s in _strings(data, []) if re.search(r"\bNone\b|\bnan\b", s)]
    for s in sorted(quoted, key=len, reverse=True):
        text = text.replace(re.sub(r"\s+", " ", s), " ")
    return re.findall(r"\bNone\b|\bnan\b|\bNaN\b", text)


def test_the_committed_page_is_what_the_code_and_the_committed_record_write():
    assert sp.check(DOCS) == []
    assert (DOCS / sp.FILE).read_text() == sp.build(RAW)


def test_the_page_names_the_record_it_was_built_from():
    data = json.loads(RAW)
    page = sp.build(RAW)
    assert data["app"]["rules_version"] in page and data["run"]["session"] in page
    import hashlib
    assert f"record sha256 {hashlib.sha256(RAW).hexdigest()}" in page


@pytest.mark.parametrize("family, key, value, words", [
    ("plan", "max_stop_pct", 5.0, "within 5% of the limit"),
    ("plan", "trigger_cents", 0.03, "the larger of $0.03"),
    ("plan", "ideal_stop_pct", 2.5, "for a stop wider than 2.5% of the limit"),
    ("plan", "gain_ceiling_pct", 16.0, "a burst day up 16% or more"),
    ("plan", "entry_window_minutes", 25, "the first 25 minutes of the session"),
    ("plan", "entry_below_pct", 3.0, "an open more than 3% under the burst close"),
    ("dollar", "min_move", 1.25, "at least $1.25 over the session's own open"),
    ("burst", "min_volume", 250_000, "at least 250,000 shares"),
    ("quality", "min_a_plus_letters", 5, "A+ also needs 5 checks"),
    ("quality", "veto_up_days", 4, "at 4 or more rising closes in a row"),
    ("quality", "min_r2", 0.6, "its R² under 0.6"),
    ("breadth", "reference_universe", 7000, "reference universe of 7,000 names"),
    ("pipeline", "yellow_grades", ["A+", "A"], "yellow 0.5 A+, A"),
])
def test_a_rule_the_record_archived_moves_the_page(family, key, value, words):
    data = json.loads(RAW)
    before = text_of(sp.build(RAW))
    assert words not in before
    data["rules"][family][key] = value
    page = text_of(sp.build(json.dumps(data).encode()))
    assert words in page
    # the record's value is what prints, and the code's own constant is named beside it as moved
    assert f"{family}.{key} (record " in page


@pytest.mark.parametrize("module, name, value, family, key, words", [
    (plan, "MAX_STOP_PCT", 5.0, "plan", "max_stop_pct", "within 5% of the limit"),
    (quality, "MIN_ER", 0.5, "quality", "min_er", "efficiency ratio is under 0.5"),
])
def test_a_rule_the_record_does_not_archive_is_the_codes_and_named(monkeypatch, module, name, value, family, key, words):
    data = json.loads(RAW)
    del data["rules"][family][key]
    monkeypatch.setattr(module, name, value)
    page = text_of(sp.build(json.dumps(data).encode()))
    assert words in page
    assert "Read from the code because this record archives no such rule:" in page and f"{family}.{key}" in page


def test_a_code_constant_that_moved_since_the_record_is_named_and_never_printed_as_the_records(monkeypatch):
    monkeypatch.setattr(plan, "MAX_STOP_PCT", 5.0)
    page = text_of(sp.build(RAW))
    archived = json.loads(RAW)["rules"]["plan"]["max_stop_pct"]
    assert f"within {archived:g}% of the limit" in page and "within 5% of the limit" not in page
    assert f"plan.max_stop_pct (record {archived}, code 5.0)" in page and "The code has moved since this record." in page


def test_the_buy_stop_rule_is_the_one_the_record_was_made_under():
    data = json.loads(RAW)
    data["rules"]["plan"].pop("burst_trigger_rule", None)
    legacy = text_of(sp.build(json.dumps(data).encode()))
    assert "Buy stop ( close , the rule this record was made under): the burst close itself." in legacy
    assert f"plan.burst_trigger_rule (record close, code {plan.BURST_TRIGGER_RULE})" in legacy
    data["rules"]["plan"]["burst_trigger_rule"] = "close_plus_cushion"
    current = text_of(sp.build(json.dumps(data).encode()))
    assert "( close_plus_cushion , the rule this record was made under): the burst close plus the larger of" in current
    assert "plan.burst_trigger_rule (record" not in current


def test_tonights_thresholds_and_values_are_the_records():
    data = json.loads(RAW)
    data["rules"]["plan"]["entry_above_pct"] = 6.0
    assert "the close plus 6% (the outer extension line)" in text_of(sp.build(json.dumps(data).encode()))
    data["breadth"]["regime"]["thresholds"]["down4_alarm"] = 123.4
    data["breadth"]["regime"]["inputs"]["down4"] = 999
    page = text_of(sp.build(json.dumps(data).encode()))
    assert "today at or over 123.4" in page and "999 fired" in page
    data["breadth"]["regime"]["verdict"] = "green"
    assert "Tonight's light is green" in text_of(sp.build(json.dumps(data).encode()))
    bare = copy.deepcopy(data)
    del bare["breadth"]["regime"]["inputs"]
    assert "The record carries no regime inputs to print." in text_of(sp.build(json.dumps(bare).encode()))


def test_every_exit_rule_is_printed_with_its_source_and_the_third_party_rule_is_attributed():
    page = sp.build(RAW)
    for rule in plan.EXIT_RULES:
        assert f"<code>{rule['key']}</code>" in page
    third = [r["key"] for r in plan.EXIT_RULES if r["source"] == "T"]
    assert third == ["no_breakeven"]
    text = text_of(page)
    assert f"{third[0]} is a third party's measurement, theStrat Lab EP9M backtest, of a different setup" in text
    assert f"at least {scans.EP9M_MIN_VOLUME:,} shares" in text
    assert all(f"{k}: {v}" in text for k, v in sp.SOURCE_MARKS.items())


def test_the_funnel_is_the_records_own_sentence_and_its_stages():
    data = json.loads(RAW)
    text = text_of(sp.build(RAW))
    assert data["funnel"]["sentence"] in text
    for key, n in data["funnel"]["reaction"]["stages"].items():
        if n:
            assert f"{data['funnel']['labels'][key]} {n:,}" in text
    del data["funnel"]
    assert "This record carries no funnel." in text_of(sp.build(json.dumps(data).encode()))


def _numbers_typed(source: str) -> list:
    """Every digit the module's own text could print: a string constant with a
    digit outside its HTML scaffolding, anywhere but a docstring, and every
    int or float literal that is not an index, the unit ``PERCENT`` or the
    module's ``VERSION``."""
    tree = ast.parse(source)
    allowed = re.compile(r"</?h[123][ >]|16x16 32x32 48x48|utf-8|initial-scale=1|sha256|\[0-9a-f\]\{64\}|^,?\.\d+f$")
    docstrings = {id(node.body[0].value) for node in ast.walk(tree)
                  if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(node)}
    indexes = {id(node.slice) for node in ast.walk(tree) if isinstance(node, ast.Subscript)}
    indexes |= {id(node.slice.operand) for node in ast.walk(tree)
                if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.UnaryOp)}
    declared = {id(node.value) for node in tree.body if isinstance(node, ast.Assign)
                and [getattr(t, "id", None) for t in node.targets] in (["PERCENT"], ["VERSION"])}
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant) or id(node) in docstrings:
            continue
        if isinstance(node.value, str):
            if not re.fullmatch(r"[a-z][a-z0-9_]*", node.value) and re.search(r"\d", allowed.sub("", node.value)):
                found.append(node.value)
        elif isinstance(node.value, (int, float)) and not isinstance(node.value, bool) \
                and id(node) not in indexes | declared:
            found.append(node.value)
    return found


def test_the_module_types_no_number_of_its_own():
    """Every digit the page prints comes from a rule the record archived, a
    constant or the record: the module's own text carries none outside its
    HTML scaffolding, and no number literal but an index and its unit."""
    assert _numbers_typed((ROOT / "src" / "strategy_page.py").read_text()) == []


@pytest.mark.parametrize("snippet", [
    'CAVEAT = "Never risk more than 3% of one name."\n',
    "def f(x):\n    return x.get('slots', 4)\n",
    "def f(x):\n    return x * 2.5\n",
])
def test_the_guard_refuses_a_typed_number_anywhere(snippet):
    assert _numbers_typed(snippet) != []


def test_a_record_without_an_account_prints_no_typed_figure():
    data = json.loads(RAW)
    del data["account"]
    page = text_of(sp.build(json.dumps(data).encode()))
    assert "risking an unrecorded percentage of the unrecorded model account" in page
    assert "an unrecorded number of model slots" in page and not re.search(r"\$0(?![.\d])", page)
    assert python_words(page, data) == []


def test_the_evening_writes_the_page_after_the_handoff_and_removes_one_it_cannot_write(tmp_path, monkeypatch):
    body = (ROOT / "src" / "pipeline.py").read_text()
    assert body.index("    publish_orders(docs)\n") < body.index("    publish_strategy(docs)\n")
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "data.json").write_bytes(RAW)
    pipeline.publish_strategy(docs)
    assert (docs / sp.FILE).read_text() == sp.build(RAW) and sp.check(docs) == []

    def boom(raw):
        raise ValueError("unreadable")

    monkeypatch.setattr(sp, "build", boom)
    pipeline.publish_strategy(docs)
    assert not (docs / sp.FILE).exists()
    assert list(docs.iterdir()) == [docs / "data.json"]


def test_a_stale_or_missing_page_is_named(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "data.json").write_bytes(RAW)
    assert sp.check(docs) == [f"{sp.FILE} is missing"]
    (docs / sp.FILE).write_text("<html></html>")
    assert sp.check(docs) == [f"{sp.FILE} is not what the code and the committed record write"]
    from tools import build_strategy_page as tool
    assert tool.main(["--docs", str(docs), "--check"]) == 1
    assert tool.main(["--docs", str(docs)]) == 0 and tool.main(["--docs", str(docs), "--check"]) == 0


def test_the_gate_serves_the_page_bound_to_the_committed_record_and_refuses_a_link(tmp_path):
    from tools import publish_dashboard as gate
    root = tmp_path
    docs = root / "docs"
    docs.mkdir()
    (docs / "data.json").write_bytes(RAW)
    assert gate.strategy_files(root) == ()
    (docs / sp.FILE).write_text(sp.build(RAW))
    assert gate.strategy_files(root) == (sp.FILE,)
    other = json.loads(RAW)
    other["run"]["session"] = "2000-01-03"
    (docs / sp.FILE).write_text(sp.build(json.dumps(other).encode()))     # another record's page
    with pytest.raises(RuntimeError, match="not bound to the committed data.json"):
        gate.strategy_files(root)
    (docs / sp.FILE).write_text("x")
    with pytest.raises(RuntimeError, match="not bound"):
        gate.strategy_files(root)
    (docs / sp.FILE).unlink()
    (docs / sp.FILE).mkdir()
    with pytest.raises(RuntimeError, match="not a file"):
        gate.strategy_files(root)
    (docs / sp.FILE).rmdir()
    (docs / sp.FILE).symlink_to(root / "elsewhere.html")
    with pytest.raises(RuntimeError, match="symlink"):
        gate.strategy_files(root)
    assert sp.record_digest(sp.build(RAW)) == __import__("hashlib").sha256(RAW).hexdigest()


def test_ci_checks_the_page():
    workflow = (ROOT / ".github" / "workflows" / "tests.yml").read_text()
    assert "          python tools/build_strategy_page.py --check\n" in workflow


@pytest.mark.parametrize("field, threshold, at, fired", [
    ("down4", "down4_alarm", 0, "fired"),            # at or over the alarm fires
    ("down4", "down4_alarm", -1, "clear"),
    ("ratio_10d", "ratio_10d_red", 0, "clear"),      # under the ratio fires, at it does not
    ("ratio_10d", "ratio_10d_red", -0.01, "fired"),
    ("up50_month", "up50_month_hot", 0, "clear"),    # over the hot mark fires, at it does not
    ("up50_month", "up50_month_hot", 1, "fired"),
])
def test_each_rule_reads_fired_or_clear_at_its_own_boundary(field, threshold, at, fired):
    data = json.loads(RAW)
    regime = data["breadth"]["regime"]
    regime["thresholds"]["down4_alarm"] = 400.0
    regime["thresholds"]["up50_month_hot"] = 20.0
    regime["thresholds"]["ratio_10d_red"] = 1.0
    regime["thresholds"]["ratio_10d_yellow"] = 0.5
    regime["inputs"].update({"down4": 10, "up4": 50, "ratio_10d": 3.0, "ratio_5d": 3.0, "up50_month": 1})
    regime["inputs"][field] = regime["thresholds"][threshold] + at
    if field in ("down4", "up50_month"):
        regime["inputs"][field] = int(regime["inputs"][field])
    page = sp.build(json.dumps(data).encode())
    rows = re.findall(r"<tr>(.*?)</tr>", page, re.S)
    words = {"down4": "today at or over", "ratio_10d": "-session up/down ratio under", "up50_month": "in a month over"}
    row = next(text_of(r) for r in rows if words[field] in text_of(r))
    assert row.rstrip().endswith(fired), row


@pytest.mark.parametrize("ratio_5d, down4, up4, fired", [
    (0.4, 60, 50, "fired"),        # under its line with more down than up
    (0.4, 50, 50, "clear"),        # under its line, down not more than up
    (0.5, 60, 50, "clear"),        # at its line
])
def test_the_five_session_rule_needs_both_halves(ratio_5d, down4, up4, fired):
    data = json.loads(RAW)
    regime = data["breadth"]["regime"]
    regime["thresholds"].update(ratio_5d_red=0.5, down4_alarm=400.0)
    regime["inputs"].update(ratio_5d=ratio_5d, down4=down4, up4=up4)
    rows = [text_of(r) for r in re.findall(r"<tr>(.*?)</tr>", sp.build(json.dumps(data).encode()), re.S)]
    row = next(r for r in rows if "while today's down count exceeds" in r)
    assert row.rstrip().endswith(fired), row


@pytest.mark.parametrize("ratio_10d, fired", [(1.99, "fired"), (2.0, "clear")])
def test_the_yellow_ratio_fires_under_its_line_and_not_at_it(ratio_10d, fired):
    data = json.loads(RAW)
    regime = data["breadth"]["regime"]
    regime["thresholds"].update(ratio_10d_yellow=2.0, ratio_10d_red=1.0)
    regime["inputs"]["ratio_10d"] = ratio_10d
    rows = [text_of(r) for r in re.findall(r"<tr>(.*?)</tr>", sp.build(json.dumps(data).encode()), re.S)]
    yellow = next(r for r in rows if r.startswith(" yellow") and "-session ratio under 2" in r)
    assert yellow.rstrip().endswith(fired), yellow


def test_each_printed_rule_is_its_constant_or_the_records():
    data = json.loads(RAW)
    data["account"]["max_open_positions"] = 7
    data["account"]["max_position_pct"] = 30
    page = text_of(sp.build(json.dumps(data).encode()))
    assert "red 0 none" in page                                             # red admits nothing
    assert "capped at 30% of the account, 7 model slots" in page            # the slots are max_open_positions
    assert f"{' and '.join(quality.GRADE_GATE_LETTERS)} passed outright" in page
    assert len(quality.GRADE_GATE_LETTERS) > 1
    stages = data["funnel"]["reaction"]["stages"]
    for key, n in stages.items():
        line = f"{data['funnel']['labels'][key]} {n:,}"
        assert (line in page) is bool(n), key                               # every nonzero stage, no zero one
    assert f"its R² under {data['rules']['quality']['min_r2']:g}" in page


def test_an_edge_record_prints_no_python_word_and_says_what_it_lacks():
    raw = (ROOT / "tests" / "fixtures" / "page" / "empty.json").read_bytes()
    page = text_of(sp.build(raw))
    assert python_words(page, json.loads(raw)) == []
    data = json.loads(RAW)
    data["breadth"]["regime"]["inputs"].update(ratio_10d=None, ratio_5d=None, down4=None)
    page = text_of(sp.build(json.dumps(data).encode()))
    assert python_words(page, data) == [] and "undefined" in page and "not read" in page
    assert "(no candidate tonight recorded its words)" in text_of(sp.build(raw)) or json.loads(raw).get("bursts")


def test_check_names_a_record_it_cannot_build_from_and_never_raises(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / sp.FILE).write_text("x")
    assert sp.check(docs)[0].startswith(f"{sp.FILE} cannot be built from data.json: FileNotFoundError")
    (docs / "data.json").write_text("[1]")
    assert sp.check(docs) == [f"{sp.FILE} cannot be built from data.json: ValueError: the record is not a JSON object"]
    from tools import build_strategy_page as tool
    assert tool.main(["--docs", str(docs), "--check"]) == 1


def _walk(bars, entry=100.0, stop=96.0, shares=10):
    days = [f"2026-11-{2 + i:02d}" for i in range(len(bars))]
    pick = {"ticker": "X", "kind": "burst", "entry_ref": entry, "stop": stop, "shares": shares}
    return plan.follow(pick, [{"date": d, "o": o, "h": h, "l": l, "c": c} for d, (o, h, l, c) in zip(days, bars)])


def test_the_walk_the_page_states_is_the_models_own_order():
    keys = [k for k, _ in sp.WALK]
    assert set(keys) - {"expired", "stop_at_open", "stop_intraday"} <= {r["key"] for r in plan.EXIT_RULES}
    assert keys[0] == "expired"                                                 # a session past the final day first
    assert keys.index("stop_intraday") < keys.index("sell_half_8pct")          # the stop wins on one bar
    out = _walk([(101, 109, 95, 100)])
    assert out["status"] == "stopped" and not any(e["event"] == "sell_half" for e in out["events"])
    assert keys.index("day3_no_progress") < keys.index("day3_sell_half")       # no progress closes it all
    out = _walk([(101, 102, 99.5, 101), (101, 102, 99.6, 100.5), (100, 101, 99.7, 99.8)])
    assert out["status"] == "exit" and [e["event"] for e in out["events"] if e.get("shares")] == ["no_progress"]
    assert keys.index("gap_20pct") < keys.index("stop_intraday")               # a gap exit at the open
    out = _walk([(121, 122, 90, 95)])
    assert out["status"] == "exit" and out["events"][-1]["price"] == 121
    # an abnormal close sells nothing: after the half is sold, a day closing past the level only raises the stop
    out = _walk([(101, 109, 99.5, 105), (109.5, 112, 109, 111)])
    second = [e for e in out["events"] if e["day"] == 2]
    assert any(e["event"] == "abnormal_day" for e in second) and not any(e.get("shares") for e in second)


def test_every_exit_row_reads_as_a_sentence_and_the_levels_are_from_the_fill():
    page = text_of(sp.build(RAW))
    assert "the protective stop at the ticket's stop price is a stop-market order" in page
    assert "(+8% from the fill)" in page.replace(f"+{plan.SELL_HALF_PCT:g}%", "+8%")
    assert "Each level is measured from the booked fill" in page


def test_the_method_view_links_the_page():
    app = (ROOT / "docs" / "app.js").read_text()
    assert "el('a', { href: 'strategy.html', 'data-strategy-page': ''" in app


# ------------------------------------------------ the page grown to the rule sheet ----
FIXTURES = ROOT / "tests" / "fixtures" / "page"
FULL = json.loads((FIXTURES / "full.json").read_text())
SHEET = (ROOT / "knowledge" / "rules.md").read_text()


def page_of(data: dict) -> str:
    return text_of(sp.build(json.dumps(data).encode()))


def section_text(data: dict, anchor: str) -> str:
    page = sp.build(json.dumps(data).encode())
    m = re.search(rf'<section class="sc-section" id="{re.escape(anchor)}">(.*?)</section>', page, re.S)
    assert m, anchor
    return text_of(m.group(1))


def archived_keys(data: dict) -> set[str]:
    return {f"{f}.{k}" for f, v in data["rules"].items() if isinstance(v, dict) for k in v}


def code_keys() -> set[str]:
    class Membership:
        identity = None
    return archived_keys({"rules": pipeline.build_rules(Membership())})


@pytest.mark.parametrize("data", [json.loads(RAW), FULL], ids=["committed", "full-fixture"])
def test_every_archived_rule_is_read_or_named_as_omitted_never_both(data):
    """A closed set: a rule a later build archives fails here until the page
    prints it or names it in OMITTED, so the page and the record cannot drift
    apart in silence."""
    _, r = sp.render(data)
    keys = archived_keys(data)
    assert keys - r.read - set(sp.OMITTED) == set(), "archived and neither read nor omitted"
    assert r.read & set(sp.OMITTED) == set(), "both read and named omitted"
    assert sp.unread_keys(r) == set()


def test_every_omitted_rule_is_one_the_code_archives_and_named_once():
    assert set(sp.OMITTED) <= code_keys()
    assert len(sp.OMITTED) == len(set(sp.OMITTED))


def test_a_rule_the_page_stops_reading_is_named_by_the_coverage(monkeypatch):
    """Drop one read and the closed set names the key."""
    real = sp.Rules.rule

    def blind(self, family, key):
        if (family, key) == ("sec_flags", "window_days"):
            return None
        return real(self, family, key)
    monkeypatch.setattr(sp.Rules, "rule", blind)
    _, r = sp.render(json.loads(RAW))
    assert sp.unread_keys(r) == {"sec_flags.window_days"}


def test_an_archived_rule_no_section_states_is_named_on_the_page():
    data = json.loads(RAW)
    data["rules"]["plan"]["retired_rule"] = 1
    page = page_of(data)
    assert "Archived by this record and stated by no rule above: plan.retired_rule." in page


@pytest.mark.parametrize("family, key, value, words", [
    ("provenance", "grade_bands", [[9.5, "A+"], [8.0, "A"], [6.5, "B"], [5.0, "C"]], "Bands: A+ from 9.5, A from 8"),
    ("provenance", "quality_gate_letters", ["2", "L"], "need 2 and L passed outright"),
    ("provenance", "quality_gate_cap", "C", "or the grade is capped at C."),
    ("ep_9m", "min_volume", 5_000_000, "the episodic pivot on at least 5,000,000 shares"),
    ("admission", "dollar_checks", ["RE", "C"], "checklist checks RE (range expansion) and C passed"),
    ("watchlist", "min_compress", 0.25, "that compression is at least 0.25"),
    ("watchlist", "max_up_run", 3, "At most 3 rising closes in a row ending today"),
    ("pipeline", "stale_tolerance_fraction", 0.02, "that tail is at most 2% of the intended stocks"),
    ("pipeline", "max_reads", 10, "at most 10 a night"),
    ("pipeline", "delivery_primary_et", "18:46", "It is scheduled for 18:46 New York time"),
    ("pipeline", "reader_refusal_min", 2, "and never fewer than 2,"),
    ("sec_flags", "window_days", 45, "filed in the last 45 days"),
    ("cross_check", "price_pct", 0.75, "A price more than 0.75% off the record's bar"),
    ("go_live", "on_time_sessions", 12, "the 12 sessions up to the one before tonight's"),
    ("go_live", "publish_by_et", "18:30", "published by 18:30 New York time"),
    ("record", "scorecard_min_plans", 25, "printed only from 25 settled plans"),
    ("record", "benchmark", "QQQ", "The benchmark QQQ over the same days"),
    ("timing", "regular_open_et", "09:31", "The session opens at 09:31"),
    ("calendar", "completion_buffer_minutes", 20, "scheduled close plus 20 minutes"),
    ("breadth", "red_ratio_10d", 1.1, "the 10-session ratio is under 1.1"),
    ("breadth", "min_dollar_volume_20", 300_000, "to be at least $300,000"),
    ("review_selection", "research_max", 3, "Then at most 3 research reads"),
    ("earnings_risk", "projection_days", 365, "The last report is projected 365 days on"),
    ("intraday", "window_minutes", 25, "The first minute of the first 25 minutes"),
    ("universe", "session_min_price", 4.0, "is at least $4.00; exempt"),
    ("quality", "max_giveback", 0.3, "; max_giveback = 0.3;"),
    ("quality", "high_gain_pct", 12.0, "and a burst day up 12% or more"),
    ("plan", "target_low_pct", 9.0, "Targets: 9% to"),
    ("plan", "allocation_policy", "combined_v9", "combined_v9 . One budget covers both kinds of ticket"),
    ("plan", "risk_pct_band_high", 2.0, "His risk band is 0.25% to 2% of equity"),
    ("dt", "min_ratio", 2.0, "the close at least 2× the lowest low of the last"),
    ("anticipation", "narrow_lookback", 8, "of the last 8 sessions, those whose range is under the median"),
])
def test_a_newly_printed_rule_the_record_archived_moves_the_page(family, key, value, words):
    data = json.loads(RAW)
    assert words not in text_of(sp.build(RAW))
    data["rules"][family][key] = value
    page = page_of(data)
    assert words in page
    assert f"{family}.{key} (record " in page


@pytest.mark.parametrize("module, name, value, words, named", [
    ("grader", "GRADE_BANDS", ((9.5, "A+"), (8.0, "A"), (6.5, "B"), (5.0, "C")), "Bands: A+ from 9, A from 8",
     "provenance.grade_bands (record"),
    ("quality", "GRADE_GATE_LETTERS", ("2", "L"), "need 2 and H passed outright", "provenance.quality_gate_letters (record"),
    ("quality", "GATE_CAP", "C", "or the grade is capped at B.", "provenance.quality_gate_cap (record B, code C)"),
    ("scans", "EP9M_MIN_VOLUME", 5_000_000, "the episodic pivot on at least 9,000,000 shares",
     "ep_9m.min_volume (record 9000000, code 5000000)"),
])
def test_the_bands_gates_and_attribution_are_the_records_never_the_codes(monkeypatch, module, name, value, words, named):
    """C4: four archived rules the page used to print from the code."""
    import importlib
    monkeypatch.setattr(importlib.import_module(f"src.{module}"), name, value)
    page = text_of(sp.build(RAW))
    assert words in page and named in page and "The code has moved since this record." in page


def test_the_admission_letters_are_the_records_never_typed():
    data = json.loads(RAW)
    data["rules"]["admission"]["dollar_checks"] = ["RE", "C"]
    page = section_text(data, "admission")
    assert "RE (range expansion) and C passed" in page and "VOL" not in page


@pytest.mark.parametrize("family, data_of, phrase", [
    ("admission", lambda: json.loads(RAW), "(a route of"),
    ("sec_flags", lambda: json.loads(RAW), "filed in the last"),
    ("cross_check", lambda: json.loads(RAW), "the signal-day bar is read again from the"),
    ("go_live", lambda: json.loads(RAW), "It is true only when every condition holds"),
    ("earnings_risk", lambda: json.loads(RAW), "The last report is projected"),
    ("event_risk", lambda: json.loads(RAW), "This record's registry"),
    ("review_selection", lambda: json.loads(RAW), "research reads"),
    ("intraday", lambda: json.loads(RAW), "The first minute of the first"),
    ("grading", lambda: json.loads(RAW), "may cite the checks"),
    ("timing", lambda: json.loads(RAW), "The session opens at"),
    ("calendar", lambda: json.loads(RAW), "A session is complete at its scheduled close"),
    ("universe", lambda: json.loads(RAW), "stocks are selected"),
    ("candidate_checks", lambda: copy.deepcopy(FULL), "carry the same earnings estimate"),
])
def test_a_family_the_record_never_archived_is_said_absent_and_never_filled_from_the_code(family, data_of, phrase):
    """C5: a rule that did not exist when the record was made is named as
    absent; none of the code's numbers for it are printed and none of its
    keys are listed as read from the code."""
    data = data_of()
    assert phrase in page_of(data)
    del data["rules"][family]
    page = page_of(data)
    assert phrase not in page
    assert f"This record's rules archive no {family} family" in page
    _, r = sp.render(data)
    assert family in r.absent and not [k for k in r.from_code if k.startswith(f"{family}.")]
    assert f"them are printed: {', '.join(r.absent)}." in page


@pytest.mark.parametrize("key, absent", [
    ("reader_policy", "This record's rules archive no chart-reader policy: no accepted review was required"),
    ("stale_tolerance_fraction", "This record's rules archive no stale tolerance."),
    ("delivery_primary_et", "This record's rules archive no delivery schedule."),
])
def test_a_pipeline_rule_the_record_never_archived_is_said_absent(key, absent):
    data = json.loads(RAW)
    del data["rules"]["pipeline"][key]
    page = page_of(data)
    assert absent in page
    _, r = sp.render(data)
    assert f"pipeline.{key}" not in r.from_code


def test_a_record_made_before_the_allocation_policy_says_so():
    data = json.loads(RAW)
    del data["rules"]["plan"]["allocation_policy"]
    assert "This record's rules archive no allocation policy" in section_text(data, "allocation")


@pytest.mark.parametrize("version, conditions", [(1, 4), (2, 2)])
def test_the_go_live_conditions_are_the_archived_versions(version, conditions):
    from src import go_live
    data = json.loads(RAW)
    data["rules"]["go_live"]["version"] = version
    text = section_text(data, "go-live").split("Tonight")[0]
    named = [c for c in ("fidelity_protocol", "on_time_sessions", "settled_forward_plans", "ablation_report")
             if f"{c} :" in text]
    assert named == list(go_live.CRITERIA_BY_VERSION[version]) and len(named) == conditions
    assert ("No outcome is a condition" in text) is (version == 2)


def test_an_unknown_go_live_version_lists_no_condition():
    data = json.loads(RAW)
    data["rules"]["go_live"]["version"] = 9
    text = section_text(data, "go-live").split("Tonight")[0]
    assert "archives go-live version 9, which this code cannot read: no condition is listed" in text
    assert "fidelity_protocol :" not in text


@pytest.mark.parametrize("version", [1, 2, 7])
def test_the_reads_causes_are_the_archived_versions(version):
    from src import reader_coverage
    data = json.loads(RAW)
    data["rules"]["pipeline"]["reads_version"] = version
    text = section_text(data, "reader")
    if version in reader_coverage.FAILURES_BY_VERSION:
        causes = " , ".join(reader_coverage.FAILURES_BY_VERSION[version])
        assert f"(version {version}) count a name without an accepted reading by its cause: {causes} ." in text
    else:
        assert f"archives reads version {version}, which this code cannot read: no cause is listed" in text


def test_the_setting_up_list_is_its_stage_rules_and_dry_volume_decides_nothing():
    """C1: the list is the seven Stage C rules, in their order, each marked
    whose it is; volume is measured and decides nothing."""
    from src import watchlist
    assert "vol_dry" not in watchlist.STAGE_C
    assert list(sp.STAGE_WORDS) == list(watchlist.STAGE_C)
    for words, keys in sp.STAGE_WORDS.values():
        assert all(f"watchlist.{k}" in watchlist.RULES for k in keys)
        assert all("{" + k + "}" in words for k in keys)
    page = sp.build(RAW)
    m = re.search(r'id="setting-up">(.*?)</section>', page, re.S)
    rows = re.findall(r"<tr>(.*?)</tr>", m.group(1), re.S)
    stages = [re.search(r"<code>([a-z_]+)</code>", row).group(1) for row in rows if row.startswith("<td><code>")]
    assert stages == list(watchlist.STAGE_C)
    for row in rows[1:]:
        cells = re.findall(r"<td>(.*?)</td>", row, re.S)
        name = text_of(cells[0]).strip()
        keys = sp.STAGE_WORDS[name][1] if name in sp.STAGE_WORDS else next(k for n, _, k in sp.LIST_WORDS if n == name)
        marks = re.findall(r'class="sc-chip[^"]*"[^>]*>([BPTR])</span>', cells[-1])
        assert marks == sorted({watchlist.PROVENANCE[f"watchlist.{k}"] for k in keys}), name
    text = text_of(m.group(1))
    assert "is measured and decides nothing" in text and "volume dried up" not in text


def test_the_setting_up_ticket_says_it_carries_no_hazard_and_the_code_agrees():
    """C2: the setting-up ticket is sized by the light and the stop-risk
    multiplier alone; anticipation_plan() writes no hazard."""
    made = plan.anticipation_plan(ticker="XMPL", close=10.0, box_high=10.1, box_low=9.8, lows_last3=[9.85, 9.9, 9.95],
                                  account=plan.Account(), size_multiplier=1.0)
    assert made["hazards"] == [] and made["hazard_multiplier"] == 1.0 and made["multipliers"]["hazard"] == 1.0
    text = section_text(json.loads(RAW), "setting-up")
    assert "There are no hazards on this ticket." in text and "Sized as the burst ticket is" not in text


def test_the_grade_gate_reads_the_final_grade_and_the_planner_agrees():
    """C3: a mechanical A+ whose accepted review lowered it out of the band
    gets no plan; the page says the gate reads the final grade."""
    import datetime as dt
    data = copy.deepcopy(FULL)
    row = copy.deepcopy(next(b for b in data["bursts"] if b["ticker"] in data["trades"]))
    session = dt.date.fromisoformat(data["run"]["session"])
    regime = data["breadth"]["regime"]
    trades, _, _ = pipeline._make_plans([copy.deepcopy(row)], plan.Account(), regime, 0, session, require_reader=True)
    assert trades == [row["ticker"]]
    lowered = copy.deepcopy(row)
    lowered["grade"] = "B"
    lowered["claude"] = {**lowered["claude"], "grade": "B"}
    assert lowered["grade_mechanical"] in pipeline.TRADE_GRADES
    trades, _, _ = pipeline._make_plans([lowered], plan.Account(), regime, 0, session, require_reader=True)
    assert trades == [] and lowered["plan"] is None
    assert "Its final grade -- the mechanical grade after the chart reader's review" in section_text(json.loads(RAW), "gates")


def test_the_gates_are_in_the_order_the_planner_asks_them():
    from tests.test_analyst_prompt import gate_decisions
    order = [key for key, _, _ in sp.GATES]
    assert len(order) == len(set(order))
    for first, second in gate_decisions():
        assert order.index(first) < order.index(second), (first, second)
    text = section_text(json.loads(RAW), "gates")
    positions = [text.index(words) for _, words, _ in sp.GATES]
    assert positions == sorted(positions)


def test_the_order_terms_are_the_tickets_own_and_nothing_is_said_to_cancel_on_its_own():
    """C6: the day order rests until the close; the page quotes the ticket's
    own terms and never says an unfilled order is cancelled for the reader."""
    data = json.loads(RAW)
    text = section_text(data, "ticket")
    words = {"window": data["rules"]["plan"]["entry_window"], "trigger": "[buy stop]", "limit": "[limit]",
             "stop": "[stop]", "skip_below": "[skip-under line]"}
    for template in (plan.ORDER_TERM_DAY, plan.ORDER_TERM_ABOVE_LIMIT, plan.ORDER_TERM_BELOW_SKIP, plan.ORDER_TERM_STOP):
        assert template.format(**words) in text
    assert "is cancelled at the window's end" not in text
    for m in re.finditer(r"cancel(?:led|s)?\b", text):
        sentence = text[text.rfind(".", 0, m.start()) + 1:text.find(".", m.end())]
        assert any(w in sentence for w in ("you", "do not place", "rather than")), sentence


def test_the_ratio_rules_are_printed_from_the_archived_rules_without_tonights_thresholds():
    """C7: a record with no regime thresholds still states its three ratio
    lines and both counts, from its archived rules."""
    data = json.loads(RAW)
    del data["breadth"]["regime"]["thresholds"]
    data["rules"]["breadth"].update(red_ratio_10d=1.2, red_ratio_5d=0.6, yellow_ratio_10d=2.5)
    text = section_text(data, "market")
    assert "The record carries no regime inputs to print." in text
    for words in ("the 10-session ratio is under 1.2", "the 5-session ratio is under 0.6",
                  "the 10-session ratio is under 2.5", "count reaches 700, scaled", "more than 20 names up 50%"):
        assert words in text


SENTENCES = (
    ("when", lambda d: d["run"]["delivery"], "sentence", "this record carries no delivery sentence."),
    ("coverage", lambda d: d["run"]["input_tolerance"], "sentence", "this record carries no stale-tolerance sentence."),
    ("coverage", lambda d: d["run"]["stale_followup"], "sentence", "this record carries no follow-up sentence."),
    ("coverage", lambda d: d["run"]["seed_stale"], "sentence", "this record carries no seed check."),
    ("admission", lambda d: d["run"]["admission"], "sentence", "this record carries no admission sentence."),
    ("reader", lambda d: d["run"]["reader_usage"], "sentence", "this record carries no reader cost."),
    ("events", lambda d: d["run"]["earnings"], "sentence", "this record carries no earnings sentence."),
    ("events", lambda d: d["run"]["sec_flags"], "sentence", "this record carries no SEC flags sentence."),
    ("events", lambda d: d["run"]["cross_check"], "sentence", "this record carries no cross-check sentence."),
    ("events", lambda d: d["candidate_checks"], "sentence", "this record carries no candidate checks."),
    ("fills", lambda d: d["run"]["intraday"], "sentence", "this record carries no minute-bar sentence."),
    ("go-live", lambda d: d["run"]["go_live"], "sentence", "this record carries no go-live gate."),
    ("allocation", lambda d: d["cash_budget"], "sentence", "this record carries no cash budget."),
    ("stops", lambda d: d["scorecard"], "note", "this record carries no scorecard note."),
    ("funnel", lambda d: d["funnel"], "sentence", None),
)


def _carries(block, data, field) -> bool:
    try:
        value = block(data).get(field)
    except (KeyError, TypeError, AttributeError):
        return False
    return isinstance(value, str) and bool(value.strip())


@pytest.mark.parametrize("anchor, block, field, missing", SENTENCES, ids=[f"{a}-{m}" for a, _, _, m in SENTENCES])
def test_each_section_quotes_the_records_own_sentence_or_says_it_has_none(anchor, block, field, missing):
    data = next((d for d in (copy.deepcopy(FULL), json.loads(RAW)) if _carries(block, d, field)), None)
    assert data is not None, "neither the full fixture nor the committed record carries the sentence"
    sentence = block(data)[field]
    assert re.sub(r"\s+", " ", sentence) in section_text(data, anchor)
    del block(data)[field]
    text = section_text(data, anchor)
    assert re.sub(r"\s+", " ", sentence) not in text
    if missing:
        assert f"Tonight : {missing}" in text


def test_the_scorecard_reading_is_quoted_sentence_by_sentence():
    data = copy.deepcopy(FULL)
    text = section_text(data, "scorecard")
    for s in data["scorecard_reading"]["sentences"]:
        assert re.sub(r"\s+", " ", s) in text
    del data["scorecard_reading"]
    assert "this record carries no reading of its scorecard." in section_text(data, "scorecard")


def test_the_whose_table_holds_the_rule_sheets_classes_row_by_row():
    from tests.test_rule_sheet import CLASS_TOKEN, CLASSES, parse, tables
    section = next(s for s in parse(SHEET) if s["title"] == "What is Bonde's and what is this project's")
    sheet = tables(section)[0]["rows"]
    assert len(sheet) == len(sp.WHOSE)
    for (part, words, classes), row in zip(sp.WHOSE, sheet):
        assert set(CLASS_TOKEN.findall(classes)) == set(CLASS_TOKEN.findall(row[1])), part
    assert list(sp.CLASSES) == list(CLASSES)
    classes = next(s for s in parse(SHEET) if s["title"] == "Provenance classes")
    assert [row[0] for row in tables(classes)[0]["rows"]] == list(sp.CLASSES)


#: each numbered heading of the rule sheet, by its number, and the page section that states it
SHEET_SECTIONS = {"0": "when", "1": "universe", "2": "coverage", "3": "market", "4": "discovery", "5": "checklist",
                  "6": "admission", "7": "reader", "8": "gates", "9": "ticket", "10": "size", "11": "events",
                  "12": "setting-up", "13": "allocation", "14": "fills", "15": "exits", "16": "stops", "17": "scorecard"}


def test_the_page_follows_the_rule_sheet_section_by_section():
    numbered = [m.group(1) for m in re.finditer(r"^## (\d+)\. ", SHEET, re.M)]
    assert numbered == list(SHEET_SECTIONS), "a rule-sheet section the page has no counterpart for"
    anchors = [anchor for anchor, _, _, _ in sp.SECTIONS]
    positions = [anchors.index(SHEET_SECTIONS[n]) for n in numbered]
    assert positions == sorted(positions)


def test_the_contents_list_reaches_every_section_once():
    page = sp.build(RAW)
    nav = re.search(r'<nav class="sc-toc" aria-label="Contents">(.*?)</nav>', page).group(1)
    links = re.findall(r'href="#([^"]+)"', nav)
    ids = re.findall(r'<section class="sc-section" id="([^"]+)">', page)
    assert links == ids and len(ids) == len(set(ids)) == len(sp.SECTIONS) + 1
    assert all(not re.search(r"\d", i) for i in ids)


def test_every_service_rule_the_page_names_is_the_codes_own():
    """A rule no record archives is printed from the code and named; each name
    is a real constant of its module."""
    import importlib
    _, r = sp.render(json.loads(RAW))
    assert r.service
    for name in r.service:
        module, _, attr = name.partition(".")
        assert hasattr(importlib.import_module(f"src.{module}"), attr), name
    assert f"which no record archives: {', '.join(r.service)}." in text_of(sp.build(RAW))


def test_the_checklist_constants_are_the_letters_own():
    from src import quality
    by_letter = dict(zip(quality.LETTERS + quality.EXTRA_CHECKS, sp.LETTER_KEYS))
    assert len(sp.LETTER_KEYS) == len(quality.LETTERS + quality.EXTRA_CHECKS)
    assert "min_er" in by_letter["L"] and "max_giveback" in by_letter["C"] and "re_window" in by_letter["RE"]
    assert "cv_min_volume" in by_letter["VOL"] and "min_close_pos" in by_letter["H"] and "veto_up_days" in by_letter["2"]
    assert all(f"quality.{k}" in quality.RULES for keys in sp.LETTER_KEYS for k in keys)


def test_the_page_states_tonights_timing_and_the_records_thresholds_strings():
    data = json.loads(RAW)
    text = section_text(data, "when")
    t = data["run"]["timing"]
    assert f"the plans are for {t['applicable_session']}" in text and t["cutoff_at"] in text
    checks = text_of(sp.build(RAW))
    for b in data["bursts"][:1]:
        for c in b["quality"]["checks"]:
            assert c["threshold"] in checks


def test_the_handoff_is_the_codes_and_says_so():
    from src import orders
    text = section_text(json.loads(RAW), "handoff")
    assert "service rules no record archives: the code's as it stands" in text
    for table in (orders.REASONS, orders.MORNING_REASONS, orders.ENTRY_REASONS):
        for key, words in table.items():
            assert f"{key} {words}" in text
    assert f"Its mode is {orders.MODE} until the go-live gate says otherwise" in text


PUBLICATIONS = (
    "7380a97605c7f16eb902421486c491a95b957cd7",   # 11 Sep 2026
    "43dcb8d7c6eb0d63c1825198aa161fc4d4caec80",   # 9 Oct 2026
    "a0d9172e0a1a8077f0fc954349fe99c713d5feae",   # 4 Nov 2026
    "35dc2cc087e67802e9b49dcc3666b4235b9f3db8",   # 18 Nov 2026
    "f969d2f7cdbb8a613bae0d2ad3d22e3a34eb5979",   # 20 Nov 2026
)


@pytest.fixture(scope="module")
def publications():
    """A shallow checkout -- CI's -- carries only its tip, so the named commits
    are fetched, exactly those and once; when they cannot be had the test fails
    with the reason, and is never skipped."""
    import subprocess

    def present(c):
        return subprocess.run(["git", "cat-file", "-e", f"{c}^{{commit}}"], cwd=ROOT, capture_output=True).returncode == 0
    missing = [c for c in PUBLICATIONS if not present(c)]
    if missing:
        done = subprocess.run(["git", "fetch", "--quiet", "--no-tags", "--depth=1", "origin", *missing],
                              cwd=ROOT, capture_output=True, text=True)
        assert done.returncode == 0 and all(present(c) for c in missing), \
            f"{len(missing)} publications are not in this checkout and could not be fetched: {done.stderr.strip()}"
    return {c: subprocess.check_output(["git", "show", f"{c}:docs/data.json"], cwd=ROOT) for c in PUBLICATIONS}


def test_the_publications_are_named_by_whole_object_id():
    assert all(re.fullmatch(r"[0-9a-f]{40}", c) for c in PUBLICATIONS) and len(set(PUBLICATIONS)) == len(PUBLICATIONS)


@pytest.mark.parametrize("commit", PUBLICATIONS, ids=[c[:8] for c in PUBLICATIONS])
def test_the_page_builds_over_a_real_publication_and_says_what_its_rules_lacked(publications, commit):
    raw = publications[commit]
    data = json.loads(raw)
    text = text_of(sp.build(raw))
    assert python_words(text, data) == []
    _, r = sp.render(data)
    for family in r.absent:
        assert f"This record's rules archive no {family} family" in text
        assert not [k for k in r.from_code if k.startswith(f"{family}.")]


@pytest.mark.parametrize("path", sorted(FIXTURES.glob("*.json")), ids=lambda p: p.stem)
def test_the_page_builds_over_every_page_fixture(path):
    raw = path.read_bytes()
    data = json.loads(raw)
    if not isinstance(data, dict) or "rules" not in data:
        return
    assert python_words(text_of(sp.build(raw)), data) == []


def _fuzz_paths(data: dict) -> list[tuple]:
    paths = [(k,) for k in ("run", "rules", "account", "breadth", "funnel", "watchlist", "cash_budget", "scorecard",
                            "scorecard_reading", "candidate_checks", "bursts", "app")]
    paths += [("run", k) for k in data["run"]]
    paths += [("rules", f) for f in data["rules"]]
    paths += [("rules", f, k) for f, v in data["rules"].items() if isinstance(v, dict) for k in v]
    for block in ("breadth", "funnel", "watchlist", "cash_budget", "scorecard", "scorecard_reading", "account",
                  "candidate_checks"):
        paths += [(block, k) for k in data[block]]
    paths += [("breadth", "regime", k) for k in data["breadth"]["regime"]]
    paths += [("run", k, j) for k in ("timing", "delivery", "universe", "go_live", "reads", "review_selection",
                                      "coverage", "input_basis") for j in data["run"][k]]
    paths += [("bursts", 0, "quality"), ("bursts", 0, "quality", "checks")]
    return paths


def test_a_record_of_any_shape_builds_a_page_and_prints_no_python_word():
    """Every record path the page reads, replaced by a string, a list and a
    number in turn: the page still builds, and quotes no Python word."""
    base = FULL
    paths = _fuzz_paths(base)
    assert len(paths) > len(base["rules"])
    for path in paths:
        for shape in ("x", [1], 5):
            data = copy.deepcopy(base)
            target = data
            for step in path[:-1]:
                target = target[step]
            target[path[-1]] = shape
            body, _ = sp.render(data)
            assert python_words(text_of(body), data) == [], (path, shape)


def test_a_burst_trigger_rule_this_code_cannot_read_is_named_and_never_read_as_another():
    data = json.loads(RAW)
    data["rules"]["plan"]["burst_trigger_rule"] = "close_plus_two"
    text = section_text(data, "ticket")
    assert "Buy stop ( close_plus_two , the rule this record was made under): not stated here" in text
    assert "the burst close itself" not in text and "the burst close plus" not in text
    assert f"plan.burst_trigger_rule (record close_plus_two, code {plan.BURST_TRIGGER_RULE})" in page_of(data)



# The mutation pass's three survivors, each a rule no test read.

@pytest.mark.parametrize("current, stated", [(True, True), (False, False)])
def test_the_first_session_rule_is_stated_only_under_the_tolerance_version_that_has_it(current, stated):
    from src import inputs
    data = json.loads(RAW)
    data["rules"]["pipeline"]["input_tolerance_version"] = (inputs.FIRST_SESSIONS_VERSION if current
                                                          else inputs.FIRST_SESSIONS_VERSION - 1)
    text = section_text(data, "coverage")
    words = "A stock whose request window holds no bar before the signal session is counted beside that tail"
    assert (words in text) is stated


@pytest.mark.parametrize("value, words", [
    (True, "The directory row's own price and volume are a gate."),
    (False, "The directory row's own price and volume are no gate."),
    ("x", "Whether the directory row's own quote is a gate is not recorded."),
    # a falsy value that is not False is not the record saying "no gate"
    (0, "Whether the directory row's own quote is a gate is not recorded."),
    ("", "Whether the directory row's own quote is a gate is not recorded."),
])
def test_the_directory_quote_gate_is_the_records(value, words):
    data = json.loads(RAW)
    data["rules"]["universe"]["directory_quote_filter"] = value
    text = section_text(data, "universe")
    assert words in text
    assert sum(w in text for w in ("price and volume are a gate.", "price and volume are no gate.",
                                   "quote is a gate is not recorded.")) == 1


def test_a_veto_is_said_to_make_the_grade_what_the_checklist_makes_it():
    from src import grader
    top = grader.GRADE_BANDS[0][0]
    vetoed = quality.grade_of(top, len(quality.LETTERS), refused=True)
    text = section_text(json.loads(RAW), "checklist")
    assert f"A veto makes the grade {vetoed} whatever the score." in text
