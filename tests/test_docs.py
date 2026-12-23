"""The docs are true for the code as it stands: every number README and
.env.example quote is read off the module that owns it, the inventories
(workflows, fixtures, layout, problem words) are the ones that exist, and
the rulebook's bands are the grader's. Prose still needs a human; this is
the mechanically checkable part of the standing doc-sweep rule."""
from __future__ import annotations

import json
import re
from datetime import date, datetime, time, timedelta
from pathlib import Path

import pytest
import yaml

from src import breadth, grader, pipeline, plan, quality, record, report, scans, universe
from tools import make_fixture

ROOT = Path(__file__).resolve().parent.parent
def prose(path: Path) -> str:
    """The file with its line wraps collapsed, so a sentence is matched as a
    sentence and not as the width it happened to be wrapped at."""
    return re.sub(r"[ \t]*\n[ \t]*", " ", path.read_text())


README_RAW = (ROOT / "README.md").read_text()
NUMBER_WORDS = {5: "five", 8: "eight"}
README = prose(ROOT / "README.md")
ENV = prose(ROOT / ".env.example")
CLAUDE_MD = prose(ROOT / "CLAUDE.md")
STRATEGY = prose(ROOT / "knowledge" / "strategy.md")
METHOD = prose(ROOT / "knowledge" / "method.md")


def every(text: str, pattern: str) -> list[str]:
    return re.findall(pattern, text)


# ------------------------------------------------------------- README -----
def test_the_readme_quotes_the_pipelines_own_numbers():
    assert f"up to {['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve'][pipeline.MAX_READS]}" in README
    assert f"{pipeline.LOOKBACK_DAYS} sessions of daily bars" in README
    assert f"{int(pipeline.FETCH_BUDGET_SECONDS)}-second budget" in README
    assert "Fewer than half the intended stocks with usable" in README and pipeline.MIN_COVERAGE_FRACTION == 0.5
    assert f"{market_holdback()} minutes behind the clock" in README


def test_the_readme_and_the_agent_guide_quote_the_feeds_own_numbers():
    """words-1: the feed's figures in README and its guide were held by no test."""
    from src import agent_feed
    guide = prose(ROOT / "docs" / "operations" / "agent-feed.md")
    mib = agent_feed.ARCHIVE_MAX_BYTES // (1024 * 1024)
    assert agent_feed.ARCHIVE_MAX_BYTES == mib * 1024 * 1024
    assert f"the last {agent_feed.BARS_SESSIONS} sessions (`agent_feed.BARS_SESSIONS`)" in README
    assert f"at most {agent_feed.SESSIONS_MAX} sessions (`agent_feed.SESSIONS_MAX`)" in README
    assert f"{mib} MiB (`agent_feed.ARCHIVE_MAX_BYTES`)" in README
    assert ("warns only when the byte cap took a session the session cap would have kept, naming it"
            in README)
    assert f"its last {agent_feed.BARS_SESSIONS} sessions of daily bars" in guide
    assert f"`BARS_SESSIONS` ({agent_feed.BARS_SESSIONS})" in guide
    assert f"at most {agent_feed.SESSIONS_MAX} sessions (`SESSIONS_MAX`) and {mib} MiB" in guide
    assert (f"(`archive N of {agent_feed.SESSIONS_MAX} sessions, X of {agent_feed.ARCHIVE_MAX_BYTES} bytes`)"
            in guide)
    assert "It warns only when the byte cap took a session the session cap would have kept" in guide
    for text in (README, guide):                         # the warning no longer reads a fraction of the cap
        assert "of the byte cap" not in text and "of its byte cap" not in text
    assert f"the first {agent_feed.SET_ASIDE_HEX} hex of its SHA-256" in guide
    assert f"`index.json.unreadable-<{agent_feed.SET_ASIDE_HEX} hex>`" in README


def market_holdback() -> str:
    from src import market_data
    return {16: "sixteen"}[market_data.SIP_HOLDBACK_MINUTES]


def test_the_readme_quotes_the_scans_and_the_universe_floors():
    assert f"c/c1 >= {scans.BURST_RATIO} and v > v1 and v >= {scans.MIN_VOLUME}" in README
    assert f"c - o >= {scans.DOLLAR_MOVE:.2f} and v > {scans.MIN_VOLUME}" in README
    assert f"${universe.MIN_PRICE:g} session-close policy" in README
    assert "227-name seed" in README
    seed = [l for l in (ROOT / "data" / "symbols.txt").read_text().splitlines() if l and not l.startswith("#")]
    assert len(seed) == 227


def test_the_readme_quotes_the_account_defaults_and_the_regime_sizes():
    assert f"default ${plan.DEFAULT_EQUITY:,.0f}, {plan.DEFAULT_RISK_PCT:g}% risk, {plan.DEFAULT_MAX_POSITION_PCT:g}% cap, four slots" in README
    assert plan.DEFAULT_MAX_OPEN_POSITIONS == 4
    # the four prices the plan keeps apart, each quoted from its own constant
    assert f"still inside his {plan.MAX_STOP_PCT:g}% line" in README
    assert (f"`min(close +{plan.ENTRY_ABOVE_PCT:g}%, floor_to_cents(stop / "
            f"(1 - plan.MAX_STOP_PCT/100)))`") in README
    assert f"(`day2_spent_above`, the close +{plan.ENTRY_ABOVE_PCT:g}%)" in README
    assert f"(`planned_entry`), the close +{plan.ASSUMED_SLIPPAGE_PCT:g}% capped at that limit" in README
    assert f"`stop < trigger < limit`" in README
    assert breadth.SIZE_MULTIPLIER == {"green": 1.0, "yellow": 0.5, "red": 0.0}
    assert "yellow (half size, A+ only)" in README and pipeline.YELLOW_GRADES == ("A+",)
    assert "red (no new longs" in README


def test_the_readme_quotes_the_scorecards_rules():
    assert f"rates only from {['twenty'][0]} settled" in README and record.SCORECARD_MIN_PLANS == 20
    assert "everything settles by day 5" in README and plan.FINAL_EXIT_DAY == 5
    assert f"a half sold at +{plan.SELL_HALF_PCT:g}% or at day {plan.SELL_HALF_DAY}" in README
    assert "every pick from the last five sessions" in README and record.OPEN_PLAN_SESSIONS == 5


def test_the_readme_names_the_exit_codes_and_every_problem_word():
    assert "**0** clean, **1** failed before" in README and "**2** degraded but published" in README \
        and "**3** published but the email failed" in README
    for kind in report.PROBLEM_KINDS:
        assert f"`{kind}`" in README, kind
    assert f"one of {['seven'][0]} words" in README and len(report.PROBLEM_KINDS) == 7


def test_the_failure_notice_names_the_stages_the_evening_enters():
    """The notice prints a stage only from ``report.RUN_STAGES``, so the list is
    held to the stages the evening sets, in order; the inputs' stages are the
    first ones after preflight, and README names them."""
    import inspect
    source = "".join(inspect.getsource(f) for f in (
        pipeline.run_evening, pipeline.finish_publication, pipeline.retain_publication))
    assert tuple(dict.fromkeys(re.findall(r'rep\.stage = "(\w+)"', source))) == report.RUN_STAGES
    assert report.INPUT_STAGES == report.RUN_STAGES[1:1 + len(report.INPUT_STAGES)]
    names = ", ".join(f"`{s}`" for s in report.INPUT_STAGES[:-1]) + f" or `{report.INPUT_STAGES[-1]}`"
    assert f"stopped while reading the night's inputs ({names})" in README


def test_the_readme_names_the_crons_and_the_bonde_median():
    assert "6:16 PM ET" in README and "8:16 PM ET" in README
    assert "Bonde's median night is 239" in README
    page = (ROOT / "docs" / "app.js").read_text()
    assert "const BONDE_MEDIAN_NIGHT = 239;" in page


def test_the_page_reads_pending_against_stale_off_the_record_and_keeps_one_sentence_per_recovery_policy():
    """No fixed hour on the page decides pending against stale: the boundary is
    the record's calendar (the next session's open) and the slot words are its
    archived policy's (src/delivery.py). The page keeps one sentence per
    recovery-policy key, as it does per timing limit, and the two lists are
    held equal here; the README says the same in words."""
    from src import delivery
    page = (ROOT / "docs" / "app.js").read_text()
    assert "PENDING_UNTIL_HOUR" not in page
    block = re.search(r"const RECOVERY_WORDS = \{\n(.*?)\n  \};", page, re.S).group(1)
    keys = re.findall(r"^\s*(\w+): '", block, re.M)
    assert tuple(keys) == delivery.RECOVERY_POLICIES
    assert "`run.delivery`" in README and "until the next session opens" in README
    for slot in (delivery.EVENING_PRIMARY_ET, delivery.EVENING_RETRY_ET):
        assert f"{slot.hour - 12}:{slot.minute:02d} PM ET" in README
    assert "run pending · past both slots" in README and "delivery.py (" in README
    assert "run.delivery" in ENV and "until the next session opens" in ENV


def test_the_readme_lists_the_fixture_variants_the_generator_makes():
    listed = re.search(r"\(`(.*?)`\)", README.split("one per state the page can be in")[1]).group(1)
    assert tuple(listed.split("`, `")) == make_fixture.VARIANTS
    sequels = re.search(r"sequels of the `full` night \(`(.*?)`\)", README).group(1)
    assert tuple(sequels.split("`, `")) == make_fixture.SEQUELS
    for variant in make_fixture.VARIANTS + make_fixture.SEQUELS:
        assert (ROOT / "tests" / "fixtures" / "page" / f"{variant}.json").exists(), variant


def test_the_readme_layout_names_files_that_exist():
    block = README_RAW.split("## Layout")[1].split("```")[1]
    names = re.findall(r"[\w.-]+\.(?:py|json|js|css|html|md|yml)", block)
    missing = [n for n in names if not list(ROOT.rglob(n))]
    assert not missing, missing
    # and the reverse for the page's own modules: a docs/app-*.js the layout
    # does not name is a module that shipped undocumented
    for module in (ROOT / "docs").glob("app*.js"):
        assert module.name in block, f"README's layout does not name docs/{module.name}"
    assert set(re.findall(r"(\w+)\.py", block.split("src/")[1].split("docs/")[0])) == \
        {p.stem for p in (ROOT / "src").glob("*.py") if p.stem != "__init__"}


def test_the_readme_names_the_six_cover_sentences():
    for h1 in (report.H1_STAND_ASIDE, report.H1_KEEP_CASH, report.H1_CLOSED):
        assert h1 in README, h1
    assert "Trade next session. N A-quality" in README and "Trade small. N A+" in README and "No verdict for" in README


def test_the_readme_and_the_env_example_name_every_required_variable():
    from src import market_data
    required = set(market_data.REQUIRED_ENV) | set(grader.REQUIRED_ENV) | set(report.REQUIRED_ENV) | {"RESEND_FROM"}
    for name in required:
        assert f"`{name}`" in README, name
        assert name in ENV, name
    for name in ("SCAN_FEED", "SCAN_UNIVERSE", "ACCOUNT_EQUITY", "RISK_PCT", "SCAN_SESSION_DATE", "SCAN_SEND_EMAIL",
                 "CLAUDE_MODEL", "MAX_POSITION_PCT", "MAX_OPEN_POSITIONS"):
        assert name in ENV, name


# -------------------------------------------------------- .env.example ----
def test_the_env_example_quotes_the_read_cap_and_the_universe_floors():
    assert f"MAX_READS ({pipeline.MAX_READS})" in ENV
    assert f"${universe.MIN_PRICE:g} session-close policy" in ENV
    assert f"data/symbols.txt ({227} names)" in ENV
    assert f"$10,000, {plan.DEFAULT_RISK_PCT:g}% risk a trade" in ENV and plan.DEFAULT_EQUITY == 10_000
    assert "0.25-1%" in ENV and (plan.RISK_PCT_BAND_LOW, plan.RISK_PCT_BAND_HIGH) == (0.25, 1.0)
    assert "sixteen minutes behind the clock" in ENV
    assert "'directory'" in ENV and universe.DEFAULT_MODE == "directory"
    assert "seven days" in ENV and universe.DIRECTORY_MAX_AGE.days == 7


def test_the_env_example_names_no_file_the_run_no_longer_writes():
    for stale in ("ledger.json", "results/", "scorer.py", "ScanConfig", "min_dollar_volume_pctile", "2LYNCH"):
        assert stale not in ENV, stale
        assert stale not in README, stale


# ------------------------------------------------------------ CLAUDE.md ---
def test_claude_md_counts_the_suite():
    n = int(re.search(r"(\d+) tests, the chart check", CLAUDE_MD).group(1))
    collected = collected_tests()
    assert n == collected, f"CLAUDE.md says {n} tests, the suite collects {collected}"


def collected_tests() -> int:
    import subprocess, sys
    out = subprocess.run([sys.executable, "-m", "pytest", "tests/", "--collect-only", "-q", "-p", "no:cacheprovider"],
                         cwd=ROOT, capture_output=True, text=True, timeout=300).stdout
    return int(re.search(r"(\d+) tests? collected", out).group(1))


def test_claude_md_is_short_and_names_the_fixture_count():
    assert len(CLAUDE_MD.splitlines()) <= 150
    every = make_fixture.VARIANTS + make_fixture.SEQUELS
    # the current count is the sentence that names the suite's own; the
    # historical measurement beside it keeps the count it was made over
    assert "the page smoke walks twelve fixtures" in CLAUDE_MD and len(every) == 12


# --------------------------------------------- the page's chart anchors ----
# --------------------------------------------- the sequential fixtures ----
# `next` and `revised` exist so a setup followed on the `full` night can be
# read against a genuinely newer record. What makes them useful is exactly
# what is asserted here: a LATER session that INHERITED the full night (not a
# second first night), two followed symbols gone from the candidates, a newer
# signal for one that stayed, one that has moved stage -- and, for `revised`,
# the SAME session at a different close, which is a correction and never
# another trading day. A regeneration that lost any of these would leave the
# page suite asserting nothing, because the two records would be the same.
SEQUELS = {name: json.loads((ROOT / "tests" / "fixtures" / "page" / f"{name}.json").read_text())
           for name in make_fixture.SEQUELS}


def test_the_sequels_are_a_later_session_that_inherited_the_full_night():
    full = json.loads((ROOT / "tests" / "fixtures" / "page" / "full.json").read_text())
    for name, data in SEQUELS.items():
        assert data["run"]["session"] > full["run"]["session"], name
        # inherited, not seeded afresh: the full night's picks are its open
        # model plans, and its own observations are carried with their `since`
        picked = {p["picked"] for p in data["open_plans"]}
        assert full["run"]["session"] in picked, (name, sorted(picked))
        for sym in ("AAPL", "TSLA"):
            obs = data["observations"]["symbols"][sym]
            assert obs["date"] == data["run"]["session"], (name, sym, obs)
            assert obs["since"] == full["run"]["session"], (name, sym, obs)


def test_the_sequels_move_the_symbols_a_follow_through_reading_needs():
    full = json.loads((ROOT / "tests" / "fixtures" / "page" / "full.json").read_text())
    was_coil = {r["ticker"] for r in full["watchlist"]["top"]}
    for name, data in SEQUELS.items():
        bursts = {b["ticker"] for b in data["bursts"]}
        coils = {r["ticker"] for r in data["watchlist"]["top"] + data["watchlist"]["also_quiet"]}
        # the ticket and the withheld setup have left the record altogether
        assert not ({full["trades"][0], "TSLA"} & (bursts | coils)), (name, sorted(bursts | coils))
        # one burst has burst again: a newer signal for a symbol already followed
        assert "NVDA" in bursts and "NVDA" in {b["ticker"] for b in full["bursts"]}, name
        # and the coil has broken out: a newer signal in the OTHER stage
        assert was_coil and was_coil <= bursts and not (was_coil & coils), (name, sorted(was_coil))


def test_the_revised_fixture_is_a_correction_and_not_another_day():
    a, b = SEQUELS["next"], SEQUELS["revised"]
    assert a["run"]["session"] == b["run"]["session"]
    moved = {sym: (a["observations"]["symbols"][sym]["c"], obs["c"])
             for sym, obs in b["observations"]["symbols"].items()
             if obs["c"] != a["observations"]["symbols"][sym]["c"]}
    assert set(moved) == {"AAPL"}, moved
    was, now = moved["AAPL"]
    assert round(abs(now - was) * 100) == make_fixture.REVISION_CENTS, moved
    assert a["observations"]["symbols"]["AAPL"]["date"] == b["observations"]["symbols"]["AAPL"]["date"]


def test_the_declining_ticket_closes_under_the_stop_its_plan_named():
    """The `next` night's AAPL is under the stop the `full` night's plan named,
    so the page has a real price to speak about there -- and a price below a
    stop reference is a statement about a price, never a fill or a stop-out."""
    full = json.loads((ROOT / "tests" / "fixtures" / "page" / "full.json").read_text())
    plan = next(b["plan"] for b in full["bursts"] if b["ticker"] == "AAPL")
    for name, data in SEQUELS.items():
        assert data["observations"]["symbols"]["AAPL"]["c"] < plan["stop"], (name, plan["stop"])


# The evidence row marks a stretch of chart for a recorded check. Every anchor
# is resolved against a field the run wrote, so the two failures worth pinning
# are a key the grader does not write (a control that would mark nothing) and
# a record that stopped carrying the dates the anchor is resolved against --
# the shape-one-level-in class this repository keeps producing.
PAGE_JS = (ROOT / "docs" / "app.js").read_text()
ISSUER_JS = (ROOT / "docs" / "app-issuer-evidence.js").read_text()
FULL_FIXTURE = json.loads((ROOT / "tests" / "fixtures" / "page" / "full.json").read_text())


def page_anchors() -> dict[str, str]:
    block = re.search(r"const CHECK_ANCHOR = \{(.*?)\};", PAGE_JS, re.S).group(1)
    return dict(re.findall(r"(\w+):\s*'(\w+)'", block))


def test_the_pages_chart_anchors_name_checks_the_grader_writes():
    anchored = page_anchors()
    assert anchored, "docs/app.js anchors no check to the chart"
    written = {c["key"] for b in FULL_FIXTURE["bursts"] for c in b["quality"]["checks"]}
    assert set(anchored) <= written, (
        f"the page anchors {sorted(set(anchored) - written)}, which quality.py does not write; "
        "the tile would be a button that marks nothing")
    # a check the record dates no range for is shown in words and never drawn:
    # linearity, the trend's age and the run of up days have measurements but
    # no start and end, so anchoring one would mean inventing a region
    undated = {"linearity", "young_trend", "two_days"}
    assert not (set(anchored) & undated), (
        f"{sorted(set(anchored) & undated)} carries no recorded date range; "
        "show its evidence in words instead of drawing a region for it")


def test_the_record_carries_every_field_the_chart_anchors_resolve_against():
    run = FULL_FIXTURE["run"]
    assert run.get("session"), "the record names no session, so no burst day can be found"
    for b in FULL_FIXTURE["bursts"]:
        base = b["quality"]["base"]
        assert {"start", "end", "low", "high"} <= set(base), f"{b['ticker']}'s base carries {sorted(base)}"
        series = b.get("series") or []
        if series:
            dates = [x["date"] for x in series]
            assert run["session"] in dates, f"{b['ticker']}'s archived frame stops before the session it was picked on"
            # the day before the signal is the previous ARCHIVED bar, so there
            # has to be one: a frame that begins at the signal has no prior day
            assert dates.index(run["session"]) > 0, f"{b['ticker']}'s frame begins at the signal"


# ------------------------------------------------------------ rulebook ----
def test_the_rulebook_bands_are_the_graders():
    bands = {g: s for s, g in grader.GRADE_BANDS}
    for grade, floor in bands.items():
        assert re.search(rf"{re.escape(grade)}[^\n]*\b{floor:g}\b", STRATEGY), (grade, floor)
    assert "may only lower" in STRATEGY.lower() or "never raise" in STRATEGY.lower()


def test_the_pinned_floor_is_quoted_from_the_watchlist():
    """The floor under which a price is pinned rather than coiled is one
    constant; the README and the method file quote it from the module."""
    from src import watchlist
    floor = f"{watchlist.MIN_COMPRESS:.2f}"
    assert f"under {floor} of its sixty-session base is pinned" in re.sub(r"\s+", " ", README), floor
    assert f"\u2265 {floor} of it (under that the price is pinned" in re.sub(r"\s+", " ", METHOD), floor


def test_the_method_file_names_every_module_that_holds_a_rule():
    for module in ("universe", "scans", "quality", "breadth", "watchlist", "plan", "record"):
        assert f"src/{module}.py" in METHOD, module


def test_the_walkthroughs_evidence_line_is_the_method_files():
    """The one number the walkthrough's evidence paragraph carries is the
    study's sample, and knowledge/method.md is where it is sourced."""
    page = (ROOT / "docs" / "index.html").read_text()
    assert "n = 10,947" in page and "n=10,947" in METHOD
    assert "gates remove the losing half" in page and "remove the losing half" in METHOD


def test_the_workflow_inventory_the_readme_names_is_the_one_that_exists():
    named = set(re.findall(r"([\w-]+\.yml)", README_RAW.split("## Layout")[1]))
    assert named == {p.name for p in (ROOT / ".github" / "workflows").glob("*.yml")}


def test_the_page_smoke_reads_the_same_problem_sentences_the_page_prints():
    page = (ROOT / "docs" / "app.js").read_text()
    smoke = (ROOT / "tools" / "page_smoke.mjs").read_text()
    for kind in report.PROBLEM_KINDS:
        sentence = json.loads(re.search(rf"    {kind}: (\"[^\n]+\"),?\n", page).group(1))
        head = re.search(rf"{kind}: '([^']+)'", smoke).group(1)
        assert sentence.startswith(head), (kind, sentence, head)
        # the page and the mail print one sentence per kind, the same one
        assert report.PROBLEM_SENTENCES[kind] == sentence, kind
    # and neither guesses why a frame was missing or stale: "the fetch ran out
    # of time" was the mail's sentence on nights whose fetch took a minute; and
    # the one sentence is true of every path that raises the word -- stocks
    # without session bars, scan or checklist errors, and a late bar that the
    # previous publication would have listed (src.followup)
    page_thin = json.loads(re.search(r"    coverage_thin: (\"[^\n]+\"),?\n", page).group(1))
    for sentence in (page_thin, report.PROBLEM_SENTENCES["coverage_thin"]):
        assert all(w in sentence for w in ("missing", "could not be evaluated", "arrived late",
                                           "unknown, not a measured non-match")), sentence
        assert "ran out of time" not in sentence and "answered late" not in sentence
        assert "lack usable session bars" not in sentence, "not true of a late bar or a scan error"


def test_the_readme_and_the_env_example_quote_the_two_tolerances_from_the_modules():
    """The stale tolerance and the reader's refusal limit are each one constant;
    the prose that tells a reader what keeps a night green quotes them."""
    stale = f"at most {pipeline.STALE_TOLERANCE_FRACTION:.0%} of the intended stocks"
    assert stale in README, stale
    # the sessions BEFORE the one evaluated: "the last five" would count tonight's
    bound = f"within the {pipeline.STALE_SESSIONS_MAX} sessions before the session evaluated"
    assert bound in re.sub(r"\s+", " ", README), bound
    quarter = {0.25: "a quarter"}[pipeline.READER_REFUSAL_FRACTION] + " of the night's reads"
    refusal = "more than both " + quarter + " and " + {1: "one"}[pipeline.READER_REFUSAL_MIN]
    assert refusal in README, refusal
    env = re.sub(r"\s*#\s*", " ", (ROOT / ".env.example").read_text())
    assert "credit balance is too low" in env and refusal in env
    assert f"{pipeline.STALE_TOLERANCE_FRACTION:.0%} of the intended stocks" in env and bound in env
    method = re.sub(r"\s+", " ", (ROOT / "knowledge" / "method.md").read_text())
    assert bound in method and "every session" in method
    # from the rule's third version a stock with no bar before the session in the
    # request window is counted beside the stale tail, and each document says so
    from src import inputs
    first = "stocks with no bar before the session evaluated in the run's request window"
    text = re.sub(r"\s+", " ", README)
    assert first in text and first in method and first in env, first
    assert f"(`pipeline.input_tolerance_version`, {inputs.TOLERANCE_VERSION})" in text
    assert quarter + ", or within " + {1: "one"}[pipeline.READER_REFUSAL_MIN] + " if that is more" in method


def test_the_readme_and_the_env_example_quote_the_reader_archives_bounds_from_the_module():
    """The reader archive's grace, caps and warning are four constants; the
    prose that says when an old tab's copy gives way quotes them."""
    from src import reader
    text = re.sub(r"\s+", " ", README)
    mib = reader.MAX_ARCHIVE_BYTES // (1024 * 1024)
    assert f"{reader.RETENTION_DAYS}-calendar-day retention window" in text
    assert f"capped at {reader.MAX_SIDECARS} objects and {mib} MiB" in text
    assert f"{reader.MAX_OBSERVATION_BYTES // (1024 * 1024)} MiB over the byte cap" in text
    assert f"warns past {reader.RETENTION_WARN_FRACTION:.0%} of either" in text
    env = re.sub(r"\s*#\s*", " ", (ROOT / ".env.example").read_text())
    assert f"keep a {reader.RETENTION_DAYS}-day grace for open tabs; past the {mib} MiB cap" in env


def test_the_readme_and_the_env_example_quote_the_recovery_catalogs_bounds_from_the_module():
    """The recovery catalog's window, caps and warning are constants; the prose
    that says when its oldest records give way quotes them."""
    from src import history
    text = re.sub(r"\s+", " ", README)
    mib = history.CATALOG_BYTES_MAX // (1024 * 1024)
    assert (f"It retains {history.DAYS} calendar days, up to {history.RECORDS_MAX} distinct publications "
            f"and {history.SIGNALS_MAX:,} signals per publication, within {mib} MiB.") in text
    assert (f"The run log states the catalog against both caps, warns past "
            f"{history.CATALOG_WARN_FRACTION:.0%} of either, and names the sessions that gave way") in text
    env = re.sub(r"\s*#\s*", " ", (ROOT / ".env.example").read_text())
    assert (f"the {history.DAYS}-day recovery catalog; past its {history.RECORDS_MAX}-record or "
            f"{mib} MiB cap its oldest records give way") in env
    continuity = re.sub(r"\s+", " ", (ROOT / "docs/continuity/README.md").read_text())
    assert (f"Limits: {history.RECORDS_MAX} publications; {history.SIGNALS_MAX:,} signals per publication; "
            f"256 KiB per lazy file; {mib} MiB catalog. Past the publication or byte cap the records still "
            f"inside their window give way, oldest first") in continuity


def test_the_readme_and_the_env_example_quote_the_canonical_bound_from_the_module():
    """The canonical record's bound and its warning are two constants; the
    prose that says when a night is refused quotes them."""
    from src import reader
    text = re.sub(r"\s+", " ", README)
    mib = reader.MAX_PUBLICATION_BYTES // (1024 * 1024)
    from src import provenance, quality_ledger
    scan = provenance.RETENTION_SCAN_BYTES // (1024 * 1024)
    assert (f"The record is bounded at {mib} MiB (`reader.MAX_PUBLICATION_BYTES`; every reader that bounds "
            f"the record as a publication holds this one number -- the evidence archive's retention scan reads "
            f"it whole under its own larger {scan} MiB -- and the browser holds it only as the size `reader.json` "
            f"may name, since the page never downloads the record): the run log states each night's record "
            f"against it, with its bursts and observation bytes, and warns past "
            f"{reader.PUBLICATION_WARN_FRACTION:.0%}") in text
    assert scan > mib
    projection = reader.MAX_READER_BYTES // (1024 * 1024)
    assert (f"`reader.json`, the file the browser does download, has its own bound of {projection} MiB "
            f"(`reader.MAX_READER_BYTES`), as its observation sidecar has: the run log states each projection "
            f"against it in a line of its own (*Reader projection:*) and the sidecar against its bound in another "
            f"(*Reader observations:*), warns past {reader.PUBLICATION_WARN_FRACTION:.0%} of either") in text
    assert ("failure naming that file's size and bound. Both lines are written only for a record within its own "
            "bound, since the projection is made from it after that bound is asked; when both files are over "
            "theirs, the sidecar's is the bound named.") in text
    assert reader.MAX_OBSERVATION_BYTES == reader.MAX_READER_BYTES       # "as its observation sidecar has"
    assert (f"The run log states each retained entry (expanded) and the archive against these bounds and "
            f"warns past {quality_ledger.WARN_FRACTION:.0%} of any.") in text
    env = re.sub(r"\s*#\s*", " ", (ROOT / ".env.example").read_text())
    assert (f"docs/data.json is written compact; past {reader.PUBLICATION_WARN_FRACTION:.0%} of its "
            f"{mib} MiB bound the run log warns") in env
    assert f"reader.json, which the browser downloads, keeps its own {projection} MiB bound" in env


def test_the_readme_and_the_env_example_quote_the_source_recovery_bounds_from_the_module():
    """The recovery's budget is four constants; the prose that tells a reader
    what one receipt may cost quotes them, and the names bound is one batch."""
    from src import market_data, source_recovery
    text = re.sub(r"\s+", " ", README)
    assert f"`MAX_NAMES` ({source_recovery.MAX_NAMES}, one provider batch)" in text
    assert f"`MAX_BATCHES` ({source_recovery.MAX_BATCHES}) request" in text
    assert f"`MAX_BATCH_ATTEMPTS` ({source_recovery.MAX_BATCH_ATTEMPTS}) attempts" in text
    assert f"`MAX_COLLECTION_SECONDS` ({source_recovery.MAX_COLLECTION_SECONDS})" in text
    assert f"`FETCH_RESERVE_SECONDS` ({source_recovery.FETCH_RESERVE_SECONDS}) short of that bound" in text
    assert f"`recovery_until: {source_recovery.RECOVERY_UNTIL}`" in text
    assert source_recovery.MAX_NAMES == market_data.DEFAULT_BATCH_SIZE * source_recovery.MAX_BATCHES
    env = re.sub(r"\s*#\s*", " ", (ROOT / ".env.example").read_text())
    assert (f"({source_recovery.MAX_NAMES} names, {source_recovery.MAX_BATCH_ATTEMPTS} attempts, "
            f"{source_recovery.MAX_COLLECTION_SECONDS} seconds)") in env


def test_the_page_reads_the_recovery_statuses_the_collector_writes():
    """The Method line prints a receipt only in a status the collector writes;
    the page's list is a copy, held to the module's here."""
    from src import source_recovery
    page = (ROOT / "docs" / "app.js").read_text()
    listed = re.search(r"const RECOVERY_STATUSES = \[(.*?)\];", page).group(1)
    assert tuple(re.findall(r"'(\w+)'", listed)) == source_recovery.STATUSES


_REGEX_AFTER = set("(,=:[!&|?{};+-*%<>~^")


def _js_code(source: str) -> str:
    """The page's script without its comments: line and block comments are
    dropped, while strings, template literals and regex literals -- in which a
    '//' or a quote is text, not a comment or a string -- are kept whole. A
    regex literal starts at a '/' after an operator, an opening bracket, a
    comma, the start of a line or the words return/typeof."""
    out, i, n, last = [], 0, len(source), ""
    while i < n:
        c, nxt = source[i], source[i + 1] if i + 1 < n else ""
        if c == "/" and nxt == "/":
            j = source.find("\n", i)
            i = n if j < 0 else j
            continue
        if c == "/" and nxt == "*":
            j = source.find("*/", i + 2)
            i = n if j < 0 else j + 2
            out.append(" ")
            continue
        if c in "'\"`":
            j = i + 1
            while j < n and source[j] != c:
                j += 2 if source[j] == "\\" else 1
            out.append(source[i:j + 1]); i, last = j + 1, c
            continue
        word = re.search(r"\b(?:return|typeof)\s*$", "".join(out[-12:]))
        if c == "/" and (last in _REGEX_AFTER or last in ("", "\n") or word):
            j, klass = i + 1, False
            while j < n and (klass or source[j] != "/") and source[j] != "\n":
                if source[j] == "\\":
                    j += 1
                elif source[j] == "[":
                    klass = True
                elif source[j] == "]":
                    klass = False
                j += 1
            out.append(source[i:j + 1]); i, last = j + 1, "/"
            continue
        out.append(c)
        if not c.isspace() or c == "\n":
            last = c if not c.isspace() else ("\n" if last in _REGEX_AFTER or last == "" else last)
        i += 1
    return "".join(out)


def test_the_comment_stripper_keeps_strings_regexes_and_templates_and_drops_comments():
    """The count below is only as good as this: a call in a comment of either
    kind is not a call, and a '//' or a quote inside a string, a template or a
    regex literal does not start a comment or a string."""
    src = ("a(); // b()\n/* c() */ d('//e()'); f(/['\"]+\\/\\//g, x); g(`//${h()}`);\n"
           "const k = 1 / 2; m(); /*\n n() */ return /\\/* o()/.test(s);")
    code = _js_code(src)
    for kept in ("a()", "d('//e()')", "/['\"]+\\/\\//g", "g(`//${h()}`)", "m()", "/\\/* o()/"):
        assert kept in code, (kept, code)
    for dropped in ("b()", "c()", "n()"):
        assert dropped not in code, (dropped, code)


def test_the_page_the_handoff_and_the_mail_print_fidelitys_rule_and_the_advice_as_one_text():
    """Fidelity's OTO releases the sell stop only on a full fill, so a part
    fill needs a separate stop. The text labels the two apart -- Fidelity's
    rule, then SpicyStock's advice -- and says that wherever the record's own
    words put the stop at the fill (the ticket's terms, the plan's entry
    instruction, its dated schedule) they assume a full fill. The mail, the
    page and the private handoff's readback print it, defined once in each
    file: the page through one helper, partFillNote(), called ten times --
    once under the Broker notes disclosure a burst ticket's card and entry
    share with the buy-stop note (brokerNotesFold();
    tests/test_broker_buy_stop.py holds that text and its places), and at the
    order block, the recorded ticket, the comparison, the setting-up action
    bar, the tickets sheet, a setting-up ticket's entry in the decision
    summary, the model exits, the saved setup's archived order and an archived
    original's status -- the handoff at its readback. The plan's own words,
    which provenance replays, stay broker-neutral."""
    rule, advice = report.BROKER_PART_FILL.split(" SpicyStock’s advice: ")
    assert rule.startswith("Fidelity’s rule: ") and "in full" in rule, rule
    assert "attached at or live from the fill, that assumes a full fill" in advice, advice
    assert "Sell Stop Loss" in advice and "confirm Fidelity accepts it" in advice, advice
    assert any("is live from the fill" in c for c in plan.dated_schedule.__code__.co_consts if isinstance(c, str))
    assert "attached the moment the buy fills" in plan.ORDER_TERM_STOP
    calls = re.compile(r"(?<![\w.])partFillNote\((?:'[\w-]+')?\)")
    for name, sites in (("app.js", 10), ("app-handoff-ui.js", 1)):
        page = (ROOT / "docs" / name).read_text(encoding="utf-8")
        code = _js_code(page)
        assert len(re.findall(r"(?<![\w.])BROKER_PART_FILL\s*=", code)) == 1, name
        assert re.findall(r"const BROKER_PART_FILL = '([^']+)';", code) == [report.BROKER_PART_FILL], name
        # the definition and its one use, nothing else reads the name
        assert len(re.findall(r"(?<![\w.])BROKER_PART_FILL\b", code)) == 2, name
        if name == "app.js":
            assert len(re.findall(r"const partFillNote = \(extra\) => el\('p', \{ [^}]*text: BROKER_PART_FILL \}\);", code)) == 1
            assert len(calls.findall(code)) == sites, calls.findall(code)
        else:
            assert len(re.findall(r"\}, BROKER_PART_FILL\)", code)) == sites, name
    for term in (plan.ORDER_TERM_STOP, plan.ORDER_TERM_DAY, plan.ORDER_TERM_ABOVE_LIMIT, plan.ORDER_TERM_BELOW_SKIP):
        assert "Fidelity" not in term and "in full" not in term, term


def test_the_page_and_the_mail_refuse_to_say_no_ticket_twice_by_the_same_rule():
    """The budget's reason for a withheld plan opens with "ticket withheld",
    so a line that introduces it with "No ticket" says it twice. Both
    consumers drop the lead, and by the same list of words."""
    page = (ROOT / "docs" / "app.js").read_text()
    leads = set(re.findall(r"s\.indexOf\((NO_TICKET|CUT_WORDS\.withheld)\) === 0", page))
    assert leads == {"NO_TICKET", "CUT_WORDS.withheld"}, leads
    assert re.search(r"const NO_TICKET = '([^']+)'", page).group(1) == report.NO_TICKET_LEADS[0]
    assert re.search(r"withheld: '([^']+)'", page).group(1) == report.NO_TICKET_LEADS[1]
    for reason, doubled in ((f"{report.NO_TICKET_LEADS[1]}: at the $1.00 limit", True),
                            (f"{report.NO_TICKET_LEADS[0]} tonight", True),
                            ("beyond the slot cap", False)):
        assert report.says_no_ticket(reason) is doubled, reason
    # and the mail's own line drops the lead exactly there
    data = {"beyond_cap": ["TSLA", "AAPL"],
            "cash_budget": {"cut": [{"ticker": "TSLA", "reason": f"{report.NO_TICKET_LEADS[1]}: at the $129.18 limit"},
                                    {"ticker": "AAPL", "reason": "beyond the slot cap"}]}}
    lines = report._no_ticket_lines(data)
    assert "No ticket for TSLA" not in lines[0] and "ticket withheld" in lines[0], lines[0]
    assert lines[0].count("ticket withheld") == 1, lines[0]
    assert "No ticket for AAPL: beyond the slot cap" in lines[1], lines[1]


def test_the_page_prints_the_same_plan_status_words_the_mail_does():
    page = (ROOT / "docs" / "app.js").read_text()
    block = re.search(r"const PLAN_STATUS = \{\n(.*?)\n  \};", page, re.S).group(1)
    words = dict(re.findall(r"(\w+): \['([^']+)'", block))
    assert words == report.PLAN_STATUS_WORDS
    for status in ("hold", "sell_half", "sell_into_strength", "exit", "stopped", "expired", "pending",
                   record.NOT_FILLED, record.UNCERTAIN, record.UNREADABLE, "unmeasured"):
        assert status in words, status


# ------------------------------------ the four prices, kept apart -----------


def test_only_the_plan_module_knows_the_day_two_percentage():
    """``ENTRY_ABOVE_PCT`` is the OUTER extension threshold and nothing else
    derives a price from it: any other module that wants that line reads the
    field the plan publishes, so the two prices cannot drift apart in one
    consumer while staying together in the next."""
    readers = sorted(p.name for p in (ROOT / "src").glob("*.py")
                     if "ENTRY_ABOVE_PCT" in p.read_text())
    assert readers == ["plan.py"], readers
    tools = sorted(p.name for p in (ROOT / "tools").glob("*.py")
                   if "ENTRY_ABOVE_PCT" in p.read_text())
    assert tools == ["entry_limit_study.py"], tools     # the retired ceiling lives there alone


def test_no_consumer_reads_the_ticket_limit_as_the_day_two_line():
    """Every module and the page agree on which field is which: ``limit`` and
    ``entry_high`` are the ticket's executable limit, ``day2_spent_above``
    and ``skip_if_open_above`` are the outer threshold. The fixture proves it
    with a plan where the two prices differ."""
    data = json.loads((ROOT / "tests" / "fixtures" / "page" / "full.json").read_text())
    plans = [b["plan"] for b in data["bursts"] if b.get("plan")]
    narrowed = [p for p in plans if p["limit"] != p["day2_spent_above"]]
    assert narrowed, "the full fixture should carry a narrowed ticket"
    for p in plans:
        assert p["limit"] == p["entry_high"] <= p["day2_spent_above"] == p["skip_if_open_above"]
        assert p["planned_entry"] <= p["limit"]
        if p["order_json"]:
            assert p["order_json"]["limit_price"] == p["limit"]
            assert p["order_json"]["stop_price"] == p["entry_ref"] < p["limit"]
    page = (ROOT / "docs" / "app.js").read_text()
    # the page's order sheet prints the ticket's own limit and the day-2 line
    # in two columns, and names the second for the rule rather than the action
    assert "'too extended over'" in page and "plan.skip_if_open_above" in page
    # the Following snapshot saves both, so a saved setup cannot be read back
    # with the extension threshold standing in for the limit
    assert "day2_spent_above: burst && isNum(plan.day2_spent_above)" in page


def test_the_mail_names_the_day_two_line_only_when_it_is_not_the_limit():
    """The digest prints the ticket's buy stop, its limit and the line under
    which an open is skipped; where the record carries a separate extension
    threshold it says so, and where the two are one price it does not print
    it twice."""
    burst = {"ticker": "AAA", "grade": "A+", "score": 9.1, "summary": "AAA: a burst.",
             "plan": {"entry_ref": 100.0, "entry_low": 98.0, "entry_high": 103.64, "day2_spent_above": 104.0,
                      "stop": 99.5, "shares": 6, "position_usd": 621.84}}
    html = report._trade_block(burst, None)
    assert "Buy stop 100.00 · Limit 103.64 · Skip an open under 98.00" in html and "Too extended over 104.00" in html
    assert "Buy zone" not in html
    same = json.loads(json.dumps(burst))
    same["plan"]["entry_high"] = same["plan"]["day2_spent_above"] = 104.0
    assert "Too extended over" not in report._trade_block(same, None)
    older = json.loads(json.dumps(burst))
    older["plan"].pop("day2_spent_above")             # a record from before the split
    assert "Too extended over" not in report._trade_block(older, None)


# --------------------------------- the publication gate's own reach ---------
# tools/publish_dashboard.py is the only check that reads what a reader is
# actually served. It kept its list of files in a tuple beside the page, and
# the tuple named six of the seventeen: the design system's own sc.css -- where
# the v2.11.0 action bar and field group live -- the burst map and the Following
# shelf were never fetched, while the gate printed "Verified". It reads the list
# off docs/index.html now, and these hold it to the page.
#
# Both read the committed docs/ for the page and its assets, which is their subject. The agent feed's own state on
# main is not: the publisher builds and verifies the rest of the site over a feed problem (agent_files()), so a
# feed problem on main must not turn every pull request red through these two. They collect it and hold the list.
PAGE_ASSETS = ("index.html", "data.json", "picks.json",
               "app.js", "app.css", "app-chart.js", "app-map.js", "app-follow.js",
               "design-system/sc.css", "design-system/sc-charts.js",
               "design-system/sc-theme.js", "design-system/sc-motion.js")


def gate_files(root: Path = ROOT) -> set:
    """What the gate asks Pages for over ``root``, a feed problem collected (the publisher's own call), not
    raised."""
    from tools import publish_dashboard
    return set(publish_dashboard.public_files(root, []))


def test_the_two_shells_share_their_record_market_and_method():
    """docs/desk.html is docs/index.html with the retired Morning desk and My setups. The views both carry are
    one markup, so a suite that reads them on either shell has read both."""
    site, desk = ((ROOT / "docs" / name).read_text() for name in ("index.html", "desk.html"))
    journal = re.compile(r'    <section class="sc-card" id="research-journal".*?</section>\n', re.S)
    assert len(journal.findall(site)) == 1 and not journal.findall(desk)
    shared = [re.sub(journal, "", page).split("  <!-- 02 · Record", 1)[1].split('<dialog class="ss-saved"')[0].split("<footer")[0].strip() for page in (site, desk)]
    assert shared[0] == shared[1]
    for gone in ("morning-desk", "view-setups", "app-morning.js", "app-handoff.js", "app-handoff-ui.js", "app-cash-preview.js"):
        assert gone in desk and gone not in site


def page_references(root: Path = ROOT) -> set:
    """The local assets the page names, read a different way from the tool so the two cannot agree by sharing a
    parse."""
    page = (root / "docs" / "index.html").read_text()
    return {token for token in re.findall(r"[\"']([\w./-]+\.(?:js|css|json|png|svg|ico|html))[\"'#]", page)
            if "://" not in token and not token.startswith("/")}


def test_the_publication_gate_fetches_every_asset_the_page_cannot_work_without():
    verified = gate_files()
    for name in PAGE_ASSETS:
        assert name in verified, f"publication never fetches {name}; readers could get a stale one"


def test_the_publication_gate_covers_every_local_reference_the_page_makes():
    """Read the page a different way from the tool, so this cannot pass by
    agreeing with the tool's own parse: whatever index.html grows next is
    verified without being listed anywhere."""
    referenced = page_references()
    assert referenced, "no local asset was found in docs/index.html at all"
    assert referenced <= gate_files(), sorted(referenced - gate_files())


def test_a_feed_problem_does_not_fail_the_gates_asset_list(tmp_path):
    """regress-3 (third review): the two tests above called public_files(ROOT), which raises on any agent-feed
    problem in the committed docs/. The publisher tolerates that state, so through them it turned every pull
    request's pytest red until a commit fixed main. Over a site with the page's own references and a real feed
    problem, the asset list still holds, and the problem is still a problem to the caller that asks."""
    from tools import publish_dashboard
    from tests.test_publish_dashboard import write_reader_records
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "index.html").write_bytes((ROOT / "docs" / "index.html").read_bytes())
    write_reader_records(docs)
    for name in sorted(page_references() | set(PAGE_ASSETS)):
        if not (docs / name).exists():
            (docs / name).parent.mkdir(parents=True, exist_ok=True)
            (docs / name).write_text("/* a stand-in for the committed asset */")
    (docs / "agent").mkdir()
    (docs / "agent" / "notes.txt").write_text("not the feed's")
    with pytest.raises(RuntimeError, match="The agent feed does not match the committed publication"):
        publish_dashboard.public_files(tmp_path)
    verified = gate_files(tmp_path)
    assert set(PAGE_ASSETS) <= verified and page_references(tmp_path) <= verified
    assert not any(name.startswith("agent/") for name in verified)


def test_the_publication_gate_refuses_a_reference_the_checkout_does_not_carry(tmp_path):
    """A page asking for a file main does not publish is a 404 for every
    reader. The gate names it and stops, rather than verifying the rest and
    reporting success."""
    from tools import publish_dashboard
    from tests.test_publish_dashboard import write_reader_records
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "index.html").write_text('<link rel="stylesheet" href="ghost.css">')
    write_reader_records(docs)
    with pytest.raises(RuntimeError, match="ghost.css"):
        publish_dashboard.public_files(tmp_path)
    (docs / "ghost.css").write_text("/* published now */")
    assert "ghost.css" in publish_dashboard.public_files(tmp_path)


def test_the_publication_gate_skips_what_it_cannot_publish(tmp_path):
    """A CDN font, an absolute URL and a bare fragment are not files in docs/;
    reading them off the page must not turn publication red."""
    from tools import publish_dashboard
    from tests.test_publish_dashboard import write_reader_records
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "index.html").write_text(
        '<link href="https://fonts.googleapis.com/css2?family=X" rel="stylesheet">'
        '<link href="//cdn.example/x.css" rel="stylesheet">'
        '<a href="https://github.com/spicyChicken59">src</a>'
        '<a href="#method">skip</a><a href="/absolute.js">skip</a>'
        '<script src="../outside.js"></script>')
    sidecar = write_reader_records(docs)
    assert publish_dashboard.public_files(tmp_path) == ("index.html", *publish_dashboard.RECORD_FILES, sidecar)


def test_the_page_counts_the_reads_causes_the_module_writes_by_version():
    """run.reads names a selected name's missing reading by one word a version;
    the page prints those words and re-derives the counts on the Morning desk,
    so its lists are held to reader_coverage's, version by version, and it
    classifies a refused request by the grader's own marker."""
    from src import grader, reader_coverage
    block = re.search(r"const READ_FAILURES_BY_VERSION = \{ (.*?) \};", PAGE_JS).group(1)
    versions = {int(v): re.findall(r"'(\w+)'", lst) for v, lst in re.findall(r"(\d+): \[([^\]]*)\]", block)}
    assert versions == {v: list(f) for v, f in reader_coverage.FAILURES_BY_VERSION.items()}
    causes = re.search(r"const READ_CAUSES = \{ (.*?) \};", PAGE_JS).group(1)
    assert re.findall(r"(\w+): '", causes) == list(reader_coverage.FAILURES)
    labels = re.search(r"const READ_REQUEST_LABELS = \[([^\]]*)\];", PAGE_JS).group(1)
    markers = re.search(r"const READ_REQUEST_MARKERS = \[([^\]]*)\];", PAGE_JS).group(1)
    assert re.findall(r"'([^']+)'", labels) == [*grader.REQUEST_REFUSAL_LABELS, grader.error_label(grader.RequestOutage)]
    assert re.findall(r"'([^']+)'", markers) == list(grader.REQUEST_REFUSAL_MARKERS)
    # the documents say what the second version tells apart and what the run does about it
    assert "`request`" in README and "not asked again" in README
    assert "review_request" in README, "the funnel's stage list in README lacks the new stage"
    assert "refused as invalid" in (ROOT / "knowledge" / "method.md").read_text()


def _js_class_codepoints(cls: str) -> set[int]:
    """The code points a JavaScript character class names, read off its text:
    the single-letter escapes, \\xNN, \\uNNNN, a literal character, and A-B
    ranges over any of them."""
    escapes = {"t": 9, "n": 10, "v": 11, "f": 12, "r": 13}
    atoms, i = [], 0
    while i < len(cls):
        if cls[i] == "\\":
            if cls[i + 1] in escapes:
                atoms.append(escapes[cls[i + 1]]); i += 2
            elif cls[i + 1] == "x":
                atoms.append(int(cls[i + 2:i + 4], 16)); i += 4
            elif cls[i + 1] == "u":
                atoms.append(int(cls[i + 2:i + 6], 16)); i += 6
            else:
                raise AssertionError(f"unknown escape in class: {cls[i:i + 2]}")
        elif cls[i] == "-" and atoms and i + 1 < len(cls):
            atoms.append("-"); i += 1
        else:
            atoms.append(ord(cls[i])); i += 1
    out, k = set(), 0
    while k < len(atoms):
        if k + 2 < len(atoms) and atoms[k + 1] == "-":
            out.update(range(atoms[k], atoms[k + 2] + 1)); k += 3
        else:
            out.add(atoms[k]); k += 1
    return out


def test_the_issuer_reader_reads_item_codes_by_the_evening_tables():
    """The Morning desk's issuer reader prints each listed filing's 8-K item
    codes under the headings the evening's earnings block uses and marks the
    same material items, parsing SEC's item string as earnings_risk does, so
    its tables, its code pattern and the whitespace its parser strips are held
    to the module's, and the states it names are the module's own words."""
    from src import earnings_risk
    titles = re.search(r"const ITEM_TITLES = (\{.*?\});", ISSUER_JS, re.S).group(1)
    assert json.loads(titles) == earnings_risk.ITEM_TITLES
    material = re.search(r"const MATERIAL_ITEMS = (\[[^\]]*\]);", ISSUER_JS).group(1)
    assert json.loads(material) == list(earnings_risk.MATERIAL_ITEMS)
    words = re.search(r"const MATERIAL_WORDS = (\{[^}]*\});", ISSUER_JS).group(1)
    assert json.loads(words) == earnings_risk.MATERIAL_WORDS
    forms = re.search(r"const CURRENT_REPORT_FORMS = (\[[^\]]*\]);", ISSUER_JS).group(1)
    assert json.loads(forms) == list(earnings_risk.CURRENT_REPORT_FORMS)
    days = re.search(r"const RECENT_REPORT_DAYS = ([0-9]+);", ISSUER_JS).group(1)
    assert int(days) == earnings_risk.RECENT_REPORT_DAYS
    code = re.search(r"const ITEM_CODE = /\^(.*?)\$/;", ISSUER_JS).group(1)
    assert code + "\\Z" == earnings_risk.ITEM_CODE.pattern, "the page's item-code pattern is not the module's"
    space = re.search(r"const ITEM_SPACE = /\^\[(.*?)\]\+\|\[(.*?)\]\+\$/g;", ISSUER_JS)
    assert space and space.group(1) == space.group(2), "the leading and trailing classes differ"
    stripped = {c for c in range(0x110000) if chr(c).isspace()}
    assert _js_class_codepoints(space.group(1)) == stripped, "the page strips other whitespace than str.strip()"
    states = set(re.findall(r"'(none|foreign|material|listed|unreadable|not_checked)'", re.search(r"const state = (.*?);", ISSUER_JS).group(1)))
    assert states == {"none", "foreign", "material", "listed", "unreadable"} and states < set(earnings_risk.ITEMS_STATUSES)
    # the documents say what the desk prints and what it does not establish
    readme = re.sub(r"\s+", " ", README)
    for phrase in ("the five material kinds (1.01, 1.03, 2.01, 3.01, 5.01) first and marked",
                   f"only when it is filed in the {earnings_risk.RECENT_REPORT_DAYS} days before a published ticket's signal session or since",
                   "the desk marks every listed filing whatever its date",
                   "a material item among such tokens never excluded",
                   "Codes are read on an 8-K or 8-K/A only; a 6-K's string is not read.",
                   "never what the filing says; the line is not event clearance",
                   "it changes no ticket, exclusion or order"):
        assert phrase in readme, phrase
    corpus = json.loads((ROOT / "tests" / "fixtures" / "issuer-evidence" / "items-parity.json").read_text())
    assert f"`earnings_risk._parse_items`'s own answer for {len(corpus['cases'])} item strings" in readme
    schema = re.sub(r"\s+", " ", (ROOT / "docs" / "ISSUER_EVIDENCE_SCHEMA.md").read_text())
    for phrase in ("never parsed by the collector", "reads it on an 8-K or 8-K/A only",
                   "marks items 1.01, 1.03, 2.01, 3.01 and 5.01 whatever the filing's date", "A 6-K's string is not read."):
        assert phrase in schema, phrase


def test_the_readme_counts_the_fields_the_smoke_drops():
    """README says how many fields the page smoke drops in turn; that is the
    length of the list the smoke walks, read off the smoke itself."""
    smoke = (ROOT / "tools" / "page_smoke.mjs").read_text()
    head = smoke.index("console.log('-- a field missing');")
    listed = re.search(r"for \(const field of \[([^\]]*)\]\)", smoke[head:]).group(1)
    fields = re.findall(r"'([^']+)'", listed)
    assert len(fields) == len(set(fields)) and {"run.input_tolerance", "run.stale_followup", "run.reads.causes"} <= set(fields)
    words = {17: "seventeen", 18: "eighteen", 19: "nineteen", 20: "twenty", 21: "twenty-one", 22: "twenty-two"}
    assert f"drops {words[len(fields)]} fields in turn" in README, len(fields)


def test_the_readme_and_the_method_quote_the_earnings_rules_from_the_module():
    # the earnings warning's numbers, read off src/earnings_risk.py, in the
    # sentences that state them; and the method says whose rule it is
    from src import earnings_risk as E
    section = README[README.index("### Earnings warnings"):README.index("### Morning observations")]
    for words in (f"policy `{E.POLICY}`", f"put {E.PROJECTION_DAYS} days later",
                  f"within {E.ESTIMATE_SLACK_DAYS} days either side", f"no more than {E.OVERDUE_DAYS} days before the signal", f"does not reach back {E.REACH_DAYS} days",
                  f"within a {E.DEADLINE_SECONDS}-second deadline", f"(form {E.RESULTS_FORM}, item {E.RESULTS_ITEM})",
                  "never withholds, sizes or cuts a ticket", "unknown never reads as clear"):
        assert words in section, words
    assert f"{E.PROJECTION_DAYS} days (P), within ±{E.ESTIMATE_SLACK_DAYS} days (P)" in METHOD
    assert f"more than {E.OVERDUE_DAYS} days before the signal (P)" in METHOD and "Not Bonde's rule" in METHOD
    assert f"within a {E.DEADLINE_SECONDS}-second deadline" in ENV and "never clear" in ENV
    # the README spells the validator's read window in words: it is the module's two hours
    assert E.RETRIEVAL_WINDOW_SECONDS == 2 * 3600 and "two hours after the record's own clock" in section
    # version 2's current reports: the window, the bound and every material item, by code, in README
    # and the method; the environment template says no setting was added
    for words in (f"within {E.RECENT_REPORT_DAYS} days before the signal session", f"{E.MAX_CURRENT_REPORTS} retained -- those carrying a material item first",
                  "never what the filing says", "withholds nothing", "at no extra request",
                  f"the version its rules archived", "version 1 carries no current reports",
                  "filed after the hold's last close is counted and not read", "reads SEC again for the carried"):
        assert words in section, words
    for code in E.MATERIAL_ITEMS:
        assert f"{code} (" in section, code
    assert f"within {E.RECENT_REPORT_DAYS} days (P) before the signal" in METHOD
    assert f"{E.MAX_CURRENT_REPORTS} kept (P)" in METHOD
    assert ", ".join(E.MATERIAL_ITEMS[:-1]) + " or " + E.MATERIAL_ITEMS[-1] in METHOD
    assert "recent current reports (8-K items) off the same filing list" in ENV and "no new setting" in ENV
    assert E.VERSION == 2 and set(E.MATERIAL_ITEMS) <= set(E.ITEM_TITLES)


def test_the_page_holds_the_morning_source_error_kinds_to_the_module():
    """The browser refuses a receipt whose source names an error kind it does not
    know, so the page's list is the module's; a kind the worker can write but
    the page cannot read would refuse every receipt that carries it."""
    from src import morning
    page = (ROOT / "docs" / "app-observations.js").read_text(encoding="utf-8")
    listed = re.search(r"const SOURCE_ERRORS = new Set\(\[(.*?)\]\);", page).group(1)
    kinds = [None if k.strip() == "null" else k.strip().strip("'") for k in listed.split(",")]
    assert kinds == list(morning.SOURCE_ERRORS)
    # every local deferral the worker can write is one the module and the page name
    from src import morning_service_worker as worker
    reasons = {worker.Deferred(r).local_reason for r in ("worker_provider_backoff", "worker_provider_interval", "worker_provider_daily_budget")}
    assert reasons == {"local_backoff", "local_interval", "local_budget"} and reasons <= set(morning.SOURCE_ERRORS)
    # and the page explains each one in its own words
    for kind in sorted(reasons):
        assert re.search(r"observed\.error_kind === '%s' \? 'No provider request was made in this collection: " % kind, page), kind


# -------------------------------------------- the discovery admission ----
def test_the_documents_and_the_page_hold_the_admission_rule_to_the_module():
    """src/admission.py decides which discovered candidates the trade band and
    the reads may consider; the README, the method, the rulebook the reader is
    sent, the source contract and the page print its words, and the page's
    lists are held to the module's."""
    from src import admission, funnel, review_selection
    page = (ROOT / "docs" / "app.js").read_text()
    # the page's own lists
    bases = re.search(r"const ADMISSION_BASES = \[([^\]]*)\];", page).group(1)
    assert re.findall(r"'(\w+)'", bases) == list(admission.BASES)
    checks = re.search(r"const ADMISSION_CHECKS = \[([^\]]*)\];", page).group(1)
    assert re.findall(r"'(\w+)'", checks) == [name for _, name in admission.DOLLAR_CHECKS]
    assert f"a.policy === '{admission.POLICY}'" in page
    assert re.search(r"route: \['dollar scan alone', 'neutral'\]", page), "the chip for a name the admission stopped"
    assert "the A and A+ grades this record archived and admitted" in page
    # the two selection policies the Morning desk reconciles, named as the module names them
    policies = re.search(r"const POLICIES = \{ (.*?) \};", page, re.S).group(1)
    assert f"1: {{ name: '{review_selection.POLICY_V1}', research_pool: '{review_selection.RULES_V1['research_pool']}', route: false }}" in policies
    assert f"2: {{ name: '{review_selection.POLICY}', research_pool: '{review_selection.RULES['review_selection.research_pool']}', route: true }}" in policies
    assert "route_not_admitted" in page and "route_not_admitted" in review_selection.BLOCKERS
    # the funnel's usable words, version by version, and its route stage
    assert funnel.USABLE_WORDS_BY_VERSION[3].endswith(", discovery admitted") and "', discovery admitted'" in page
    assert funnel.LABELS["route"] == admission.NOT_ADMITTED_WORDS == "dollar scan alone, without a range-expansion, higher-volume day"
    # the documents say the rule in the module's words and name the policy strings
    assert "admitted only when its burst day passed the checklist's RE and VOL checks" in README
    assert "`route_not_admitted`" in README and "`route`" in README and review_selection.POLICY in README
    assert review_selection.POLICY in METHOD and "Admission (`src/admission.py`, P, 4 November 2026)" in METHOD
    assert "a dollar-only candidate is admitted only when its burst day passed the recorded RE and VOL checks" in STRATEGY
    contract = prose(ROOT / "knowledge" / "reaction-discovery.md")
    assert "reaction-discovery-sources-v2" in contract and "| Admission | IMPLEMENTATION (`src/admission.py`, 4 November 2026" in contract
    assert "src/admission.py" in ENV and "discovery admission" in ENV
    # the module's own numbers in the documents: the 35 retained sessions to 3 November 2026
    for words in ("1,913 of 2,473", "1,757 of them"):
        assert words in README and words in METHOD, words


def test_the_readme_and_the_runbook_name_the_hosts_status_route_and_the_redeploy_rule():
    """The host's `/status.json` and the rule that an image built before a rules
    change refuses every later publication: both documents say it, in words a
    reader can act on, naming the five paths a merge must touch to need a
    redeploy."""
    from src import morning_service as service
    assert "/status.json" in service.ROUTES and "/morning.json" in service.ROUTES
    runbook = prose(ROOT / "docs" / "operations" / "morning-railway.md")
    # The paths a merge must touch to need a redeploy are the ones the image
    # copies and the host reads: every COPY source of the Dockerfile but the
    # seed, which the host never reads, and the Dockerfile itself.
    copies = [line.split()[1:-1] for line in (ROOT / "Dockerfile").read_text().splitlines() if line.startswith("COPY ")]
    sources = {source for line in copies for source in line}
    assert sources == {"requirements.txt", "requirements-host.txt", "src/*.py", "tools/*.py",
                       "knowledge/event-risk.json", "data/symbols.txt"}, sources
    documented = ("`src/`", "`tools/sync_morning_service.py`", "`tools/publish_morning.py`",
                  "`knowledge/event-risk.json`", "`requirements.txt`", "`requirements-host.txt`", "`Dockerfile`")
    for text in (README, runbook):
        assert "/status.json`" in text  # a code span naming the route
        assert "publication integrity is not verified" in text
        for path in documented:
            assert path in text, path


def test_docs_name_the_hosts_no_receipt_answer_in_the_routes_own_word():
    """The receipt route names the publication it holds and no check for; README,
    the runbook and the page's reader all spell that answer the module's way."""
    from src import morning_service as service
    assert service.NO_RECEIPT == "no_receipt"
    runbook = prose(ROOT / "docs" / "operations" / "morning-railway.md")
    deployment = prose(ROOT / "docs" / "operations" / "morning-deployment.md")
    overview = prose(ROOT / "docs" / "operations" / "morning-service.md")
    for text in (README, runbook, deployment, overview):
        assert "`no_receipt`" in text or '"no_receipt"' in text
        assert "503" in text
    # The 503 clause, in the sentence that states it, not a 503 elsewhere in the file.
    assert "503 for a store it cannot read or serve" in README
    assert "cannot read or serve (nothing ingested, a replay store, a tampered or unbound receipt) answers 503" in runbook
    assert "503 is a store the route cannot read or serve" in deployment
    assert "503 only for a store the route cannot read or serve" in overview
    assert "returns 503" not in deployment and "returns 503" not in overview
    page = (ROOT / "docs" / "app-observations.js").read_text()
    assert "body.status === 'no_receipt'" in page
    assert "No morning check yet for this record" in page and "No morning check yet for this record" in README
    assert "last_detail" in runbook and "watch paths" in runbook
    assert f"newest {NUMBER_WORDS[service.STATUS_EVENTS]} journal events" in runbook
    assert "redeployed after every merge" in README


def test_the_readme_quotes_the_briefs_bounds_from_the_module():
    """The analyst's brief: its two byte bounds, the model record's own bound, the
    five freshness words and where the hook sits, each read off the code."""
    from src import brief, freshness, model_record
    assert f"`docs/brief.json` (at most {brief.MAX_JSON_BYTES:,} bytes)" in README
    assert f"`docs/brief.md` (at most {brief.MAX_MD_BYTES:,} bytes" in README
    assert f"its encoding is within {brief.MODEL_RECORD_MAX_BYTES:,} bytes" in README
    assert (brief.JSON_FILE, brief.MD_FILE) == ("brief.json", "brief.md")
    words = "`newest`, `not_due`, `pending`, `late` or `missing`"
    assert words in README and tuple(re.findall(r"`(\w+)`", words)) == freshness.STATES
    assert "marked `RESEARCH ONLY`" in README and brief.RESEARCH_SHORT == "RESEARCH ONLY"
    full = json.loads((ROOT / "tests" / "fixtures" / "page" / "full.json").read_text())
    assert f"all {NUMBER_WORDS[len(brief.regime_rules(full)['rules'])]} regime rules" in README
    assert "`python -m src.model_record --docs docs`" in README and model_record.VERSION == 1
    # the hook runs after the research companions and before the retained copies, as the README says
    body = (ROOT / "src" / "pipeline.py").read_text().split("def finish_publication", 1)[1].split("\ndef ", 1)[0]
    order = [body.index(name) for name in ("publish_research_outcomes(", "publish_brief(", "retain_publication(")]
    assert order == sorted(order)
    assert "after the research companions and\nbefore the retained copies" in README_RAW


def test_the_readme_quotes_the_service_watch_from_the_tool_and_its_workflow():
    import yaml
    from tools import service_watch as sw
    assert (f"still absent at the earlier of {sw.ALERT_WITHIN_HOURS} hours before its recovery limit (the next "
            f"session's open) and {sw.NOT_PUBLISHED_AFTER_PRIMARY_HOURS} hours after its primary slot") in README
    assert f"Past the limit it is `missing`, flagged for {sw.MISSING_ALERT_HOURS} hours" in README
    assert sw.EVENING_PUBLISHED_BY_ET == "21:45" and "from 9:45 PM ET as well (`EVENING_PUBLISHED_BY_ET`)" in README
    assert sw.EVENING_STARTED_BY_ET == "18:50" and "by 6:50 PM ET (`EVENING_STARTED_BY_ET`)" in README
    # the night's own not-started alert needs the dispatcher in use: the rule, its lookback and its one cost
    from tools import dispatch_schedule as listing_reader
    assert (f"raises its own alert (`evening:not_started:<session>`) only while the dispatcher is in use for the "
            f"evening: the listing shows a dispatch under the dispatcher's evening run name inside one of its evening "
            f"slots' due windows in the last {sw.DISPATCHER_SEEN_DAYS} days (`DISPATCHER_SEEN_DAYS`)") in README
    assert ("With none seen, which is every night until the dispatcher is deployed, the night is said not started, "
            "its first start due \"once it is deployed\", and raises no alert of its own before its `not_published` "
            "deadline") in README
    assert ("The rule has one cost: on the dispatcher's first days, before any of its evening dispatches is in the "
            "listing, a missed first start is not mailed at 6:50 PM ET, and the `not_published` deadline is the first "
            f"alert; and a dispatcher that has made no evening dispatch for {sw.DISPATCHER_SEEN_DAYS} days is read as "
            "not in use again") in README
    per_day = sum(len(times) for name, _, _, times in listing_reader.SLOTS if name == sw.EVENING_WORKFLOW) \
        + len(sw.EVENING_CRONS)
    assert (f"The lookback is {sw.DISPATCHER_SEEN_DAYS} days and not the watch's own {sw.WATCH_LOOKBACK_DAYS} "
            f"(`WATCH_LOOKBACK_DAYS`) because the watch reads one page of the listing (`LIST_PAGE`, "
            f"{listing_reader.LIST_PAGE} runs), which the dispatcher's four starts a day and GitHub's four crons a "
            "night fill in about six days") in README
    assert per_day == 8 and listing_reader.LIST_PAGE // per_day == 6
    assert ("The evening crons a guard skipped that are listed for such a night are named in its sentence, as the "
            "morning's are") in README
    # a later slot is named by the dispatcher or by hand; a hand run of the watch in a slot is that slot's start
    assert ("is named as that start, by the dispatcher or by hand (the sentence says the listing cannot tell, and its "
            "hint is conditional") in README
    assert "If the dispatch was made by hand" in sw.LATER_SLOT_HINT and "If the on-time dispatcher is deployed" in sw.LATER_SLOT_HINT
    assert ("A hand run of the watch inside one of those slots' due windows is read as that slot's start: the listing "
            "cannot tell it from the dispatcher's") in README
    # a receipt replaced after the window is said, and is no missing check
    assert sw.REPLACED == "replaced" and "the answer is `replaced` and no `morning:not_landed` is raised" in README
    assert "Without a readable listing nothing changes: the file alone reads as no check landed" in README
    # the message: the session's alerts first and in the subject; the standing keys together
    assert ("The alerts about a session or a record come first in it (evening, morning, handoff), the standing "
            "scheduler keys after them, and the message's subject names the first alert about a session when there is "
            "one") in README
    assert ("The standing scheduler keys are mailed together: when one of them is mailed (its first mail, its weekly "
            "repeat or its return), every other standing key the run still raises is repeated in the same message and "
            "stamped with it") in README
    assert f"Flagged, for {sw.MORNING_ALERT_HOURS} hours after the alert time, on every session, ticket or not" in README
    assert sw.MORNING_ALERT_CT == "08:25" and "From 8:25 AM CT on the applicable session (`MORNING_ALERT_CT`)" in README
    assert sw.MORNING_DUE_CT == "08:45" and "through 8:45 AM CT (`MORNING_DUE_CT`, the go-live gate's own line)" in README
    assert f"start within {sw.LATE_START_MINUTES} minutes of its primary slot" in README
    assert f"Flagged for {sw.LATE_START_ALERT_HOURS} hours after the run started" in README
    assert f"again only after {sw.REPEAT_DAYS} days (`REPEAT_DAYS`)" in README
    assert "`scheduler:evening:started_late`" in README and sw.KEY_PATTERN.fullmatch("scheduler:evening:started_late")
    assert "`evening:not_started:2026-11-20`" in README and sw.KEY_PATTERN.fullmatch("evening:not_started:2026-11-20")
    for word in (sw.ON_TIME, sw.STARTED_LATE, sw.NOT_STARTED, sw.FAILED, sw.UNKNOWN, sw.NOT_PUBLISHED, sw.MISSING,
                 sw.NOT_CHECKED, sw.NOT_LANDED):
        assert f"`{word}`" in README, word
    assert (sw.EXIT_OK, sw.EXIT_ALERT, sw.EXIT_UNKNOWN, sw.EXIT_UNFINISHED) == (0, 1, 2, 3)
    assert ("it exits 0 with nothing to flag, 1 on an alert and 2 when the record cannot answer, whatever else it "
            "flags; it exits 3 when the run did not finish: with `--mail` the message it owed was refused twice, or "
            "the ledger it changed could not be written, so the next run would mail again") in README
    assert "`ledger=written` or `ledger=failed`" in README
    assert "accepted and the ledger it changed was written" in README
    # the listing's debounce, from the module's own numbers
    assert (sw.LISTING_FAILURES_IN_A_ROW, sw.LISTING_CLEAR_HOURS) == (2, 24)
    assert (f"when {sw.LISTING_FAILURES_IN_A_ROW} watch runs in a row could not read the listing "
            "(`LISTING_FAILURES_IN_A_ROW`; the first is recorded and mails nothing)") in README
    assert f"cleared only after {sw.LISTING_CLEAR_HOURS} hours with no listing failure (`LISTING_CLEAR_HOURS`)" in README
    assert "`in_progress`" in README and sw.IN_PROGRESS == "in_progress"
    # the listing key's return, the count's home and the one rule that needs the listing
    assert (f"after a clear the key returns only once {sw.LISTING_FAILURES_IN_A_ROW} runs in a row fail again, never at "
            "once") in README
    assert "The ledger counts the failing runs, so the rule is the constant's" in README
    assert "when the failures began is never forgotten by age" in README
    assert (f"(the run listing's own key only once {sw.LISTING_FAILURES_IN_A_ROW} watch runs in a row fail again)"
            in README)
    assert "The ledger holds keys, instants and that count only, no address and no message" in README
    assert ("so every alert mails again, while the listing's own key is held back by an empty or missing ledger "
            "until its count is recorded again") in README
    from tools import dispatch_schedule as dispatcher
    last_watch_et = [times for name, _, zone, times in dispatcher.SLOTS
                     if name == "service-watch.yml" and zone == dispatcher.ET][0][-1]
    assert (sw.EVENING_PUBLISHED_BY_ET, last_watch_et) == ("21:45", "21:50")
    assert ("the evening's 9:45 PM ET rule needs a readable listing on the 9:50 PM ET run that applies it"
            in README)
    # a morning run holds the answer only while it is not yet late, by the dispatcher's own wait
    assert sw.IN_PROGRESS_GRACE_SECONDS == dispatcher.WAIT_SECONDS
    assert (f"created less than {sw.IN_PROGRESS_GRACE_SECONDS} seconds before the watch's clock "
            "(`IN_PROGRESS_GRACE_SECONDS`, the dispatcher's own `WAIT_SECONDS`, read there), and only before the entry "
            "cutoff") in README
    assert "At or after the cutoff nothing is in progress" in README
    assert "through the morning guard's own table and rules (`tools/publish_morning.schedule_guard()`)" in README
    assert ("A dispatch in the morning's slot still queued or running at the entry cutoff is no start in it either, "
            "and clears nothing") in README
    # before the cutoff it is said to have started on time, and clears nothing until it has finished with its work
    assert ("Before the cutoff such a dispatch is said to have started on time, and it clears no standing key until "
            "it has finished with its work") in README
    assert "clears no standing alert until it has finished with its work" in sw.NOT_FINISHED_WORDS
    # a cron after the cutoff makes no check, and morning.yml's close job runs for it on the guard's own reason
    assert "are skipped by it, make no morning check, are never in progress and are no morning run" in README
    assert "no morning's work" not in README
    close = yaml.safe_load((ROOT / ".github" / "workflows" / "morning.yml").read_text())["jobs"]["close"]
    assert f"needs.collect.outputs.guard_reason == '{sw.CLOSE_GUARD_REASON}'" in " ".join(close["if"].split())
    assert (f"is skipped for the guard's reason `{sw.CLOSE_GUARD_REASON}`, and `morning.yml`'s `close` job still "
            "runs for it: it writes `orders-morning.json`, `checked` from a morning receipt on `main` that ran and "
            "`no_check` otherwise") in README
    # a go/cancel file that is not checked is said with its own reason, each of the file's fixed words
    from src import orders as orders_module
    assert set(sw.NOT_CHECKED_WORDS) == set(orders_module.CANCEL_ALL_REASONS)
    assert ("is said with its own `cancel_all_reason` ("
            + ", ".join(f"`{reason}`" for reason in orders_module.CANCEL_ALL_REASONS)
            + ": the file's fixed words, never its free text)") in README
    assert "is no fault of `morning.yml`'s run, and the next evening run rewrites it" in README
    # what the alert says of the run the listing shows: what it can still write, and a finished run of any age
    assert ("whether what it writes (its receipt, or its `orders-morning.json`) can still reach `main` before the "
            "entry window closes") in README
    assert ("A run the listing shows completed with its work is named in the alert as well, whatever its age, when "
            "`main` carries no receipt bound to the record") in README
    assert "can still land" not in README and "finished inside those" not in README
    # the watch's slot: a dispatch stamped inside one tick after its due window ended is still the slot's
    assert sw.STAMP_ALLOWANCE_SECONDS == dispatcher.TICK_SECONDS
    assert (f"A dispatch GitHub stamped less than {sw.STAMP_ALLOWANCE_SECONDS} seconds (`STAMP_ALLOWANCE_SECONDS`, one "
            "tick of the dispatcher) after the slot's due window ended is still that slot's") in README
    assert "a watch run GitHub's own cron started, red or green, is read by no watch" in README
    assert "a red run GitHub's cron started is read by no watch, and is seen only in Actions" in README
    assert "with or without `--mail`, and never with a key its own reader refuses" in README
    assert "is dropped alone and named in the run's output" in README
    assert "Its exit code follows the judgement, mailed or dropped as a repeat alike" in README
    assert "exits 2 too, and with `--mail` is mailed once per bytes and again weekly while those bytes stand" in README
    assert sw.MAIL_RETRY_SECONDS == 20 and "once more after 20 seconds (`MAIL_RETRY_SECONDS`)" in README
    assert "`record:unreadable`" in README and "`record:unknown`" in README and "`scheduler:listing:unreadable`" in README
    for key in ("record:unknown:" + "a" * 64, "scheduler:listing:unreadable"):
        assert sw.KEY_PATTERN.fullmatch(key), key
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "service-watch.yml").read_text())
    crons = [c["cron"] for c in (wf.get("on") or wf.get(True))["schedule"]]
    assert crons == ["7 3 * * *", "7 5 * * *", "7 7 * * *", "7 9 * * *", "7 16 * * 1-5"]
    daily = [f"{int(c.split()[1]):02d}:{int(c.split()[0]):02d}" for c in crons if c.endswith("* * *")]
    assert f"at {', '.join(daily[:-1])} and {daily[-1]} UTC daily and 16:07 UTC on weekdays" in README
    assert wf["permissions"] == {"contents": "read", "actions": "read"} and "`actions: read`" in README
    assert "only_if_unpublished" in sw.DISPATCH_HINT and "**only_if_unpublished**" in README_RAW
    assert "Nothing outside GitHub watches the watch" in README
    # the instants the README spells out, derived from the module's own rules
    from src import delivery
    assert _clock(datetime.combine(date(2026, 11, 20), time(9, 30)) - timedelta(hours=sw.ALERT_WITHIN_HOURS)) \
        == "3:30 AM" and "on an ordinary night that is 3:30 AM ET" in README
    after_primary = datetime.combine(date(2026, 11, 20), delivery.EVENING_PRIMARY_ET) + timedelta(
        hours=sw.NOT_PUBLISHED_AFTER_PRIMARY_HOURS)
    assert _clock(after_primary) == "4:16 AM" and "it is 4:16 AM ET the morning after" in README
    from tools import dispatch_schedule as ds
    morning = next(times for wf_name, _, _, times in ds.SLOTS if wf_name == "morning.yml")[0]
    assert _clock(datetime.combine(date(2026, 11, 20), time.fromisoformat(morning))) == "8:20 AM"
    assert "the on-time dispatcher, once it is deployed, starts the check at 8:20 AM CT" in README
    # the pre-open watch's wait for the check, from the dispatcher's own numbers
    assert ds.WAIT_SECONDS == 150 and f"and until {ds.WAIT_SECONDS} seconds (`WAIT_SECONDS`) after the newest dispatch " \
                                      "of it" in README
    assert "while that check's own slot is due and nothing has started it (no dispatch listed, none in the ledger)" \
        in README
    open_at = datetime.combine(date(2026, 11, 20), time(8, 30))
    catch_up = datetime.combine(date(2026, 11, 20), time.fromisoformat(sw.MORNING_ALERT_CT))
    # ticks are on the minute: the watch goes at the first tick the wait has passed, the stamp up to 30 s late
    skew = timedelta(seconds=30)
    ticks_to_clear = -(-(ds.WAIT_SECONDS + skew.seconds) // ds.TICK_SECONDS)
    first_tick = catch_up + timedelta(seconds=ticks_to_clear * ds.TICK_SECONDS)
    last_tick = open_at - timedelta(seconds=ds.TICK_SECONDS)
    assert first_tick < last_tick and first_tick - (catch_up + skew) >= timedelta(seconds=ds.WAIT_SECONDS)
    assert (f"a catch-up that starts the check at {_clock(catch_up)} CT starts the watch at "
            f"{_clock(first_tick).removesuffix(' AM')} (GitHub stamping the dispatch up to 30 seconds after its "
            "tick)") in README
    # a later catch-up cannot always clear the wait before the last tick, and goes there whatever is left of it
    earliest = last_tick - timedelta(seconds=(ticks_to_clear - 1) * ds.TICK_SECONDS) - timedelta(seconds=ds.TICK_SECONDS)
    assert earliest == catch_up + timedelta(seconds=ds.TICK_SECONDS)
    assert (f"It never waits past its last tick before the open: at {_clock(last_tick).removesuffix(' AM')} it is "
            f"dispatched whatever the wait says, so a catch-up at {_clock(earliest).removesuffix(' AM')} to "
            f"{_clock(last_tick).removesuffix(' AM')} still starts a watch before the open") in README
    # a run still queued or running at the last-tick watch holds the answer only while it is younger than the grace
    assert (f"(a run the listing still shows queued or running, less than {sw.IN_PROGRESS_GRACE_SECONDS} seconds "
            "old, is then `in_progress`, and the 09:05 slot judges it; an older one is mailed as not landed") in README
    # a tick that overruns its minute is followed at once by the next
    assert ds.pause(last_tick - timedelta(seconds=ds.TICK_SECONDS), last_tick + timedelta(seconds=1)) == 0
    assert (f"A tick that overruns its minute (slow or refused requests: two {ds.TIMEOUT_SECONDS}-second timeouts are "
            "a minute) is followed at once by the next (`pause()`)") in README
    assert "The pre-open watch is not started only when no tick of the dispatcher could start it" in README
    assert (f"it made none from {_clock(catch_up).removesuffix(' AM')} to {_clock(last_tick)} CT (it was down, or not "
            f"deployed), it stopped ticking before {_clock(last_tick).removesuffix(' AM')} while the watch still "
            "waited, or GitHub refused the watch's own listing or dispatch on every tick that tried") in README
    assert ("Nothing is mailed before the open then: the 09:05 watch mails `scheduler:watch:not_started` (standing) "
            "and judges the morning check for the first time, after the entry window") in README
    # how late a backup cron may be and still land in the alert window before the open, per season
    coverage = _backup_coverage_hours([int(c.split()[1]) * 60 + int(c.split()[0]) for c in crons if c.endswith("* * *")],
                                      sw.ALERT_WITHIN_HOURS)
    assert coverage == ("10.3", "11.3")
    assert f"up to {coverage[0]} hours late in daylight time and {coverage[1]} in standard time" in README
    workflow = comments(ROOT / ".github" / "workflows" / "service-watch.yml")
    assert f"up to {coverage[0]} hours late in daylight time and {coverage[1]} in standard time" in workflow
    # that coverage is of crons late by the same amount: late by different amounts, none of the four may land there
    assert ("are placed so that, when the crons are late by about the same amount, one of them lands inside the alert "
            "window before the open") in README
    assert "each late by its own amount, none of them may land there" in README
    assert "are placed so that, when the crons are late by about the same amount, one of them lands inside" in workflow
    assert "(each late by its own amount, none of them may)" in workflow
    assert "With GitHub's crons alone the morning alert cannot arrive before the open" in README


def comments(path: Path) -> str:
    """A file's ``#`` comments as one line of prose: each comment's marker dropped and the wraps collapsed."""
    return re.sub(r"\s+", " ", " ".join(line.split("#", 1)[1] for line in path.read_text().splitlines() if "#" in line))


def _clock(value) -> str:
    return value.strftime("%I:%M %p").lstrip("0")


def _backup_coverage_hours(daily_utc_minutes, alert_hours) -> tuple[str, str]:
    """For the 9:30 AM ET open in daylight and standard time (13:30 and 14:30 UTC), the longest whole-minute delay
    from zero up to which one of the daily crons always lands in the alert window before the open, in hours to one
    decimal place, rounded down."""
    out = []
    for open_at in (13 * 60 + 30, 14 * 60 + 30):
        delay = 0
        while any(open_at - alert_hours * 60 <= slot + delay < open_at for slot in daily_utc_minutes):
            delay += 1
        out.append(f"{(delay - 1) // 6 / 10:.1f}")
    return tuple(out)


def test_the_operations_note_and_the_example_quote_the_watch_from_the_tool_and_its_workflow():
    import yaml
    from tools import dispatch_schedule as ds
    from tools import service_watch as sw
    note = prose(ROOT / "docs" / "operations" / "external-scheduler.md")
    assert f"an evening not started by {sw.EVENING_STARTED_BY_ET} ET" in note
    assert f"one started on time but not published by {sw.EVENING_PUBLISHED_BY_ET} ET" in note
    deadline = _clock(datetime.combine(date(2026, 11, 20), time(9, 30)) - timedelta(hours=sw.ALERT_WITHIN_HOURS))
    assert deadline == "3:30 AM" and f"a night not published by {deadline} ET" in note
    assert f"{sw.MORNING_ALERT_CT} CT for the morning check" in note
    assert f"landed by {sw.MORNING_ALERT_CT} CT (`MORNING_ALERT_CT`)" in note
    assert f"again only after {sw.REPEAT_DAYS} days (`REPEAT_DAYS`) while it stands" in note
    # the evening's not-started alert needs this dispatcher in use; its cost; the standing keys together
    assert (f"only while this dispatcher is in use for the evening: the listing shows a dispatch under its evening run "
            f"name inside one of its evening slots' due windows in the last {sw.DISPATCHER_SEEN_DAYS} days "
            "(`DISPATCHER_SEEN_DAYS`") in note
    assert ("The evening's `not_started` is not raised until then. That rule has one cost: on this dispatcher's first "
            "days, before any of its evening dispatches is in the listing, a missed first start is not mailed at "
            f"{sw.EVENING_STARTED_BY_ET} ET, and the night's `not_published` deadline is its first alert; and once it "
            f"has made no evening dispatch for {sw.DISPATCHER_SEEN_DAYS} days it is read as not in use again") in note
    assert "The standing keys are mailed together" in note and "come first and name its subject" in note
    assert "by the dispatcher or by hand: the sentence says the listing cannot tell, and its hint is conditional" in note
    assert ("A hand run of the watch inside one of its slots' due windows is read as that slot's start: the listing "
            "cannot tell it from this dispatcher's") in note
    assert "raises no `morning:not_landed` for it (`replaced`)" in note
    example = prose(ROOT / ".env.example")
    assert ("a night with no evening run by 6:50 PM ET is mailed only while one of the dispatcher's own evening "
            f"starts is in the listing of the last {sw.DISPATCHER_SEEN_DAYS} days") in example.replace("# ", "")
    assert f"more than {sw.LATE_START_MINUTES} minutes after its 18:16 ET primary slot" in note
    first = next(times for name, _, _, times in ds.SLOTS if name == "evening.yml")
    assert f"evening not started by {sw.EVENING_STARTED_BY_ET}" in note and first[0] < sw.EVENING_STARTED_BY_ET
    assert f"{', '.join(first[1:-1])} or {first[-1]} ET" in note                # the dispatcher's later evening slots
    assert ("service-watch.yml", "America/Chicago", sw.MORNING_ALERT_CT) in ds.BEFORE_OPEN
    assert "08:25 America/Chicago slot, which is due only until the session's open" in note
    assert "`BEFORE_OPEN`" in note and "`WAITS_FOR`" in note
    assert f"{ds.WAIT_SECONDS} seconds (`WAIT_SECONDS`) after the newest dispatch of the morning check" in note
    assert "88 to 94 seconds (23 October 2026) and 97 to 103 seconds (4 November 2026)" in note
    assert ds.WAIT_SECONDS > 103                                   # it covers the latest landing recorded
    assert "so 150 covers the 103 with margin" in note and f"{ds.WAIT_SECONDS} covers" in note
    assert "while the stamp is within 30 seconds of its tick" in note
    # the two reasons the pre-open watch waits, as the tool logs them, and its last tick
    (pre,) = [slot for slot in ds.slots_on(date(2026, 11, 20)) if (slot.workflow, slot.at.strftime("%H:%M")) ==
              ("service-watch.yml", sw.MORNING_ALERT_CT)]

    class Unlisted:
        def dispatches_since(self, workflow, since):
            return []
    assert f"`{pre.key} waits: {ds._waits(pre, pre.at, Unlisted(), ds._fresh_state())}`" in note
    made = ds._fresh_state()
    made["dispatched"]["morning.yml@2026-11-20T08:20:00-06:00"] = "2026-11-20T08:26:07-06:00"
    assert f"`{pre.key} waits: {ds._waits(pre, pre.at + timedelta(minutes=2), Unlisted(), made)}`" in note
    last = (pre.end - timedelta(seconds=ds.TICK_SECONDS)).astimezone(ds.CT)
    assert ds.last_tick(pre, last) and not ds.last_tick(pre, last - timedelta(seconds=1))
    assert ds._waits(pre, last, Unlisted(), made) is None
    assert (f"never past its last tick before the open. At {last.strftime('%H:%M')} the watch is dispatched "
            "whatever the wait says, and without asking about the check") in note
    assert (f"still shows queued or running, less than {sw.IN_PROGRESS_GRACE_SECONDS} seconds old, is then "
            "`in_progress` and the 09:05 watch judges it; one the listing shows finished with its work, whatever its "
            "age, is named in the alert") in note
    assert (f"A tick that overruns its minute (slow or refused requests: a request times out after "
            f"{ds.TIMEOUT_SECONDS} seconds, so two are a minute) is followed at once by the next (`pause()`)") in note
    assert (f"stamped less than {sw.STAMP_ALLOWANCE_SECONDS} seconds after the slot's due window ended as that "
            "slot's (`STAMP_ALLOWANCE_SECONDS` in `tools/service_watch.py`, one tick)") in note
    assert ("Before the cutoff it is said to have started on time, and it clears no standing key until it has "
            "finished with its work") in note
    assert (f"its guard skips it for `{sw.CLOSE_GUARD_REASON}`, and `morning.yml`'s `close` job runs for it and "
            "writes `orders-morning.json`") in note
    assert "(`orders_earlier_version`, the morning after a merge that moves that version)" in note
    assert "can still land" not in note
    assert "The pre-open watch is not started only when no tick could start it" in note
    assert (f"the dispatcher made no tick from {sw.MORNING_ALERT_CT} to {last.strftime('%H:%M')} (it was down, or not "
            f"deployed), it stopped ticking before {last.strftime('%H:%M')} while the watch still waited, or GitHub "
            "refused the watch's own listing or dispatch on every tick that tried") in note
    assert ("The 09:05 watch mails `scheduler:watch:not_started` (a standing key) and judges the morning check for "
            "the first time, after the entry window") in note
    assert (f"created less than {sw.IN_PROGRESS_GRACE_SECONDS} seconds before the watch's clock "
            "(`IN_PROGRESS_GRACE_SECONDS`, this tool's `WAIT_SECONDS`)") in note
    last_watch_et = [times for name, _, zone, times in ds.SLOTS if name == "service-watch.yml" and zone == ds.ET][0][-1]
    assert (f"The {sw.EVENING_PUBLISHED_BY_ET} ET rule (an evening started on time and not published) needs a "
            f"readable listing on the {last_watch_et} ET run") in note
    assert (f"except the listing's own key, which returns only once {sw.LISTING_FAILURES_IN_A_ROW} watch runs in a "
            "row fail again") in note
    assert "The watch's ledger counts the failing runs, and an empty or missing ledger starts the count over" in note
    workflow = comments(ROOT / ".github" / "workflows" / "service-watch.yml")
    assert sw.LISTING_FAILURES_IN_A_ROW == 2
    assert ("every alert mails again, except the run listing's own, which an empty or missing ledger holds back "
            "until two failing runs in a row are counted again") in workflow
    assert "Keys, instants and the listing's count of failing runs only" in workflow
    assert ("raised (with the ledger) only when two watch runs in a row could not read it; an empty or missing "
            "ledger starts that count over") in comments(ROOT / ".env.example")
    assert (f"{sw.LISTING_FAILURES_IN_A_ROW} watch runs in a row could not read it (`LISTING_FAILURES_IN_A_ROW`)"
            in note and f"{sw.LISTING_CLEAR_HOURS} hours with no listing failure (`LISTING_CLEAR_HOURS`)" in note)
    assert "a red run that GitHub's cron started is read by no watch, and is seen only in Actions" in note
    # the example names the workflow's own crons
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "service-watch.yml").read_text())
    crons = [c["cron"] for c in (wf.get("on") or wf.get(True))["schedule"]]
    daily = [f"{int(c.split()[1]):02d}:{int(c.split()[0]):02d}" for c in crons if c.endswith("* * *")]
    weekday = [f"{int(c.split()[1]):02d}:{int(c.split()[0]):02d}" for c in crons if c.endswith("1-5")]
    assert f"at {', '.join(daily)} and (weekdays) {weekday[0]} UTC" in comments(ROOT / ".env.example")


def test_the_readme_quotes_the_dispatchers_slots_from_the_tool():
    from tools import dispatch_schedule as ds
    seen = set()
    for workflow, _, zone, times in ds.SLOTS:
        when = ", ".join(times[:-1]) + (" and " if len(times) > 1 else "") + times[-1]
        # a workflow with slots in two zones is quoted once, its second zone after "and at"
        lead = f"and at {when}" if workflow in seen else f"`{workflow}` at {when}"
        assert f"{lead} {zone.key}" in README, workflow
        seen.add(workflow)
    assert f"A slot is due for {ds.DUE_MINUTES} minutes from its instant" in README
    assert sorted(ds.EVERY_DAY) == ["evening.yml"] and "on every calendar day (`EVERY_DAY`)" in README
    assert ds.TOKEN_ENV == "GITHUB_TOKEN" and "GITHUB_TOKEN" in ENV and "Actions read and write" in ENV


def test_the_readme_dates_the_registry_review_as_the_registry_does():
    from src import event_risk
    reviewed = event_risk.REGISTRY["reviewed_on"]
    # the 19 November review, as the README dates it, and the review since
    assert "reviewed again on 19 November 2026" in README
    assert "MG to 25 November, ZIM to 2 December, PRTH, ARX, BWIN and CCC to 17 December" in README
    assert reviewed == "2026-11-25" and "MG was reviewed again on 25 November 2026" in README
    due = {event["symbol"]: event["review_due"] for event in event_risk.REGISTRY["events"]}
    assert "its next review is due 17 December" in README
    assert due == {"MG": "2026-12-17", "ZIM": "2026-12-02", "PRTH": "2026-12-17", "ARX": "2026-12-17",
                   "BWIN": "2026-12-17", "CCC": "2026-12-17", "ACVA": "2026-11-25"}
    # ACVA is resolved, and the README says when its interval ends
    acva = next(e for e in event_risk.REGISTRY["events"] if e["symbol"] == "ACVA")
    assert acva["active_until"] == "2026-10-16" and "its interval\n  ends on 16 October" in README_RAW
    for folder in ("2026-11-19-event-review", "2026-11-25-event-review", "2026-11-25-acva-resolution"):
        assert f"release-evidence/{folder}/manifest.json" in README_RAW
        assert (ROOT / "release-evidence" / folder / "manifest.json").is_file()
