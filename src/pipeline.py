"""The evening run and the intraday check: preflight, fetch, scan, grade,
plan, record, publish, mail. Exit codes are the workflow's contract:
0 ok, 1 failed before publishing, 2 degraded but published, 3 failed after
publishing (the record is on disk; only delivery failed)."""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import math
import os
import sys
import time
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from src import history, breadth, charts, clock, discovery, grader, market_data, plan, quality, record, report, scans
from src import timing, inputs, sessions, provenance, input_diagnostics, quality_ledger, reader_authority
from src import universe, reader_coverage, followup
from src import watchlist, allocation, event_risk, review_selection, funnel, delivery, intraday, earnings_risk, admission
from src import sec_flags, cross_check, go_live, candidate_checks
from src import scorecard_reading

log = logging.getLogger("spicystock.pipeline")

# ------------------------------------------------------------------ rules ---
MAX_READS = 12                 # Claude reads per night; feasible first, bounded spare research (P)
FETCH_BUDGET_SECONDS = 900     # past this the run continues with what it has (P)
FETCH_CHUNK = 500              # symbols per timed fetch step (plumbing)
LOOKBACK_DAYS = 260            # sessions: Double Trouble needs 252 (B)
MIN_COVERAGE_FRACTION = 0.5    # usable intended stock coverage required to publish (P)
#: (P) The most of the intended stocks a run tolerates stale -- each ending
#: within STALE_SESSIONS_MAX sessions before the evaluated one, and nothing else
#: missing -- before the night is degraded. Every degraded night from 16 Sep to
#: 6 Oct 2026 had 10-24 stale stocks of ~4,790 (0.21%-0.50%), each one session
#: behind; before #69 there were 0-1. 1% is twice the worst of them; the next
#: session's run reads every session each one missed again (src/followup.py).
STALE_TOLERANCE_FRACTION = 0.01
#: (P) The most sessions a tolerated stale frame may end before the evaluated
#: session. The first live night under the tolerance (7 Oct 2026) had sixteen
#: stale stocks, fifteen one session behind and ONE two behind: thin names skip
#: days. Each missed session is read again by the next session's run
#: (src/followup.py), one reading per stock and session, so nothing inside this
#: bound goes unchecked; a frame further back is a different kind of gap and
#: degrades the night. A trading week.
STALE_SESSIONS_MAX = 5
STALE_NAMES_MAX = 100          # stale stocks a record names in full and the next session's run reads again (plumbing)
#: (P) The fraction of the night's reads the reply checks (reader authority and
#: the discovery contract) may refuse before the night is degraded, while every
#: other read was accepted and no refused name is one the regime would otherwise
#: have planned. 16 Sep - 6 Oct 2026: 25 refusals in 186 answered replies, 12 of
#: them on 22 Sep (all twelve, the format defect #88 fixed); the other fifteen
#: publications at most 3 of 12. A refused name keeps its checklist grade and
#: never earns a ticket either way.
READER_REFUSAL_FRACTION = 0.25
#: (P) The fewest refused replies a night tolerates, whatever the fraction
#: gives, and the floor never reaches every one of its reads: a quarter of two
#: reads floors to none, so one refused reply of two degraded 15 Oct 2026 (on
#: 13 Oct both were refused, which no floor covers). On 17 Oct 2026 the owner
#: chose to tolerate one. Every other condition stands: the
#: other reads accepted, no refused name one the regime would have planned.
#: A record made before it was archived reads its limit off the fraction alone.
READER_REFUSAL_MIN = 1
MAX_ERROR_FRACTION = 0.05      # more names raising than this is a code fault, not a market (P)
SERIES_BARS = 120              # bars the page chart carries per trade (plumbing)
SERIES_TOP = 24                # bursts, by rank, that carry a chart beside the trades and the cut names (plumbing)
OBSERVATION_DAYS = 21          # calendar days a recorded signal's newest bar stays in the observation block (plumbing)
NIGHTS_KEPT = record.NIGHTS_KEPT
TRADE_GRADES = ("A+", "A")     # what gets an order (B: "don't settle for marginal setups")
YELLOW_GRADES = ("A+",)        # what a yellow night admits (P)
GRADE_ORDER = {"A+": 0, "A": 1, "B": 2, "C": 3, "skip": 4}
GRADE_KEYS = {"a_plus": "A+", "a": "A", "b": "B", "c": "C", "skip": "skip"}   # run.graded, as the page reads it
BENCHMARK_SYMBOL = "SPY"       # one extra symbol for the scorecard's comparison line
RULES_VERSION_NOTE = "v2.0"

EXIT_OK, EXIT_FAILED, EXIT_DEGRADED, EXIT_FAILED_AFTER_PUBLISH = 0, 1, 2, 3
MODES = ("evening", "intraday")
DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"
CHARTS_DIR_NAME = "charts"
DATA_FILE = "data.json"
LIVE_FILE = "live.json"
MARKET_TZ = sessions.MARKET_TZ

RULES = {
    "pipeline.max_reads": MAX_READS,
    "pipeline.fetch_budget_seconds": FETCH_BUDGET_SECONDS,
    "pipeline.lookback_days": LOOKBACK_DAYS,
    "pipeline.min_coverage_fraction": MIN_COVERAGE_FRACTION,
    "pipeline.stale_tolerance_fraction": STALE_TOLERANCE_FRACTION,
    "pipeline.stale_sessions_max": STALE_SESSIONS_MAX,
    "pipeline.stale_names_max": STALE_NAMES_MAX,
    "pipeline.input_tolerance_version": inputs.TOLERANCE_VERSION,
    "pipeline.seed_stale_version": inputs.SEED_STALE_VERSION,
    "pipeline.max_error_fraction": MAX_ERROR_FRACTION,
    "pipeline.trade_grades": list(TRADE_GRADES),
    "pipeline.yellow_grades": list(YELLOW_GRADES),
    "pipeline.reader_policy": reader_coverage.POLICY,
    "pipeline.reader_refusal_fraction": READER_REFUSAL_FRACTION,
    "pipeline.reader_refusal_min": READER_REFUSAL_MIN,
    "pipeline.reads_version": reader_coverage.READS_VERSION,
    "pipeline.reader_usage_version": reader_coverage.USAGE_VERSION,
    "pipeline.scorecard_reading_version": scorecard_reading.VERSION,
    **delivery.RULES,   # the evening workflow's slots and recovery window, as the record archives them
    "pipeline.series_bars": SERIES_BARS,
    "pipeline.series_top": SERIES_TOP,
    "pipeline.observation_days": OBSERVATION_DAYS,
}


class PreflightError(RuntimeError):
    """A required environment variable is missing; nothing was spent."""


@dataclass
class RunReport:
    """Everything the run would otherwise only whisper into a log."""

    stage: str = "startup"
    problems: list[dict] = field(default_factory=list)
    published: bool = False
    failed: bool = False
    failure: str | None = None
    #: the monotonic clock at the run's start, for the finish stamped at the record's final write
    started: float | None = None

    input_coverage: dict = field(default_factory=dict)
    input_diagnostic: dict = field(default_factory=lambda: {"status": "not_attempted", "path": None})
    quality_ledger: dict = field(default_factory=lambda: {"status": "not_attempted", "path": None})
    calendar_outcome: dict = field(default_factory=dict)
    skipped: str | None = None

    def problem(self, kind: str, message: Any, detail: Any = None) -> None:
        self.problems.append(report.problem(self.stage, kind, message, detail))
        log.warning("%s: %s%s", kind, message, f" ({detail})" if detail else "")

    def fail(self, exc: BaseException) -> None:
        self.failed = True
        self.failure = f"{type(exc).__name__}: {exc}"
        log.error("run failed at %s: %s", self.stage, self.failure)

    @property
    def status(self) -> str:
        if self.skipped:
            return self.skipped
        if self.failed and not self.published:
            return "failed"
        return "degraded" if self.problems or self.failed else "ok"

    def exit_code(self) -> int:
        if self.failed:
            return EXIT_FAILED_AFTER_PUBLISH if self.published else EXIT_FAILED
        return EXIT_DEGRADED if self.problems else EXIT_OK


# -------------------------------------------------------------- preflight ---
def delivery_enabled() -> bool:
    value = os.getenv("SCAN_SEND_EMAIL", "true").strip().lower() or "true"
    if value not in {"true", "false"}:
        raise ValueError("SCAN_SEND_EMAIL must be true or false")
    return value == "true"


def missing_env(run_type: str = "evening", dry_run: bool = False) -> list[str]:
    """Which required variables are unset or empty, composed per mode."""
    required = list(market_data.REQUIRED_ENV)
    if run_type == "evening":
        required += list(grader.REQUIRED_ENV)
    if not dry_run and delivery_enabled():
        required += list(report.REQUIRED_ENV)
    return [name for name in required if not os.environ.get(name, "").strip()]


def preflight(run_type: str = "evening", dry_run: bool = False) -> None:
    """Every variable the run reads, checked before anything is fetched or
    paid for: the required ones for presence, the optional ones for a value
    the code understands. A typo in a workflow variable is a preflight
    failure with its own sentence, not a traceback from the middle of the run."""
    checks = (("SCAN_SEND_EMAIL", delivery_enabled), ("SCAN_SESSION_DATE", clock.pinned_session),
              ("SCAN_FEED", market_data.feed_from_env), ("SCAN_UNIVERSE", universe.mode),
              ("the account variables", plan.Account.from_env))
    for name, read in checks:
        try:
            read()
        except ValueError as exc:
            raise PreflightError(f"{name}: {exc}. Nothing has been spent. See .env.example.") from exc
    missing = missing_env(run_type, dry_run)
    if missing:
        raise PreflightError("missing or empty required environment: " + ", ".join(missing)
                             + ". Nothing has been spent. See .env.example.")
    log.info("Preflight OK%s", " (dry run: delivery keys not required)" if dry_run else "")


# ---------------------------------------------------------------- session ---
def expected_session(now: datetime | None = None) -> date:
    """The session tonight's run is expected to publish: a pin wins, else the
    most recent completed XNYS session."""
    pinned = clock.pinned_session()
    return pinned if pinned else clock.current_session(now)


def session_state(frames: dict[str, pd.DataFrame], expected: date) -> tuple[str, float]:
    """Calendar closure and bar coverage are independent facts."""
    if not sessions.is_session(expected):
        return "closed", 0.0
    if not frames:
        return "outage", 0.0
    newest = [market_data.last_bar_date(df) for df in frames.values()]
    have = sum(1 for d in newest if d == expected) / len(newest)
    if have >= MIN_COVERAGE_FRACTION:
        return "open", have
    return "outage", have


def newest_common_session(frames: dict[str, pd.DataFrame]) -> date | None:
    """The newest date at least half the frames carry (the session a closed
    night re-presents)."""
    calendar = market_data.session_calendar(frames)
    return calendar[-1] if calendar else None


# ------------------------------------------------------------------ fetch ---
def fetch_universe(client, symbols: list[str], session: date, feed, rep: RunReport,
                   *, budget_seconds: float = FETCH_BUDGET_SECONDS,
                   now: datetime | None = None) -> tuple[dict[str, pd.DataFrame], market_data.DownloadStats, float]:
    """Every frame the feed returns for `symbols`, in timed chunks; past the
    budget the rest is left unfetched and recorded as coverage_thin."""
    frames: dict[str, pd.DataFrame] = {}
    merged = market_data.DownloadStats(session=session, feed=getattr(feed, "value", str(feed)))
    started = time.monotonic()
    fetched = 0
    for start in range(0, len(symbols), FETCH_CHUNK):
        chunk = symbols[start:start + FETCH_CHUNK]
        refusal = None
        try:
            got, stats = market_data.download_bars(client, chunk, session, LOOKBACK_DAYS, feed, now=now)
        except (market_data.FeedNotAuthorizedError, market_data.CredentialsRejectedError) as exc:
            got, stats, refusal = exc.frames, exc.download_stats, exc
        frames.update(got)
        merged.requested += stats.requested
        merged.with_bars += stats.with_bars
        merged.dropped += stats.dropped
        merged.dropped_symbols.extend(stats.dropped_symbols)
        merged.batch_attempts += stats.batch_attempts
        merged.no_bars.extend(stats.no_bars)
        merged.duplicates.update(stats.duplicates)
        merged.refused.extend(stats.refused)
        merged.unrequested.extend(stats.unrequested)
        if refusal is not None:
            merged.unrequested.extend(symbols[start + len(chunk):])
            refusal.frames, refusal.download_stats = frames, merged
            raise refusal
        fetched += len(chunk)
        elapsed = time.monotonic() - started
        if elapsed > budget_seconds and fetched < len(symbols):
            rep.problem("coverage_thin",
                        f"the bars fetch passed its {int(budget_seconds)}s budget after {fetched} of "
                        f"{len(symbols)} names; the rest were not read tonight")
            merged.unfetched = symbols[fetched:]
            break
    merged.no_bars.sort()
    return frames, merged, time.monotonic() - started


# ------------------------------------------------------------------ scans ---
def series_of(df: pd.DataFrame, bars: int = SERIES_BARS) -> list[dict]:
    rows = []
    for stamp, row in df.iloc[-bars:].iterrows():
        d = market_data._as_date(stamp)
        if d is None:
            continue
        rows.append({"date": d.isoformat(), "o": _num(row.get("Open")), "h": _num(row.get("High")),
                     "l": _num(row.get("Low")), "c": _num(row.get("Close")), "v": _num(row.get("Volume"))})
    return rows


def _iso_date(value) -> date | None:
    try:
        return date.fromisoformat(str(value)[:10])
    except (TypeError, ValueError):
        return None


def observations(frames: dict[str, pd.DataFrame], previous: dict | None, symbols: set[str],
                 session: date, signal_set: dict | None = None) -> dict:
    """The newest bar per symbol for the recorded signals -- the trades, the
    cut names, the charted bursts, the anticipation list, the open plans --
    and, for OBSERVATION_DAYS, the symbols an earlier record observed. A
    public, per-symbol observation the page's Following shelf reads,
    derived from bars already fetched: nothing is requested for it. A symbol
    with no frame tonight keeps its last observation, dated as it was; a
    symbol with neither is not listed. A committed fixture's block is never
    carried (load_previous() drops it with the rest of the fixture)."""
    if signal_set is not None:
        return history.observe(frames, previous, signal_set, session, series_of, symbols)
    carried: dict[str, dict] = {}
    block = (previous or {}).get("observations")
    prior = block.get("symbols") if isinstance(block, dict) else None
    if isinstance(prior, dict):
        for sym, obs in prior.items():
            since = _iso_date(obs.get("since")) if isinstance(obs, dict) else None
            if isinstance(sym, str) and since is not None and 0 <= (session - since).days <= OBSERVATION_DAYS:
                carried[sym] = obs
    out: dict[str, dict] = {}
    for sym in sorted(set(symbols) | set(carried)):
        prev = carried.get(sym)
        df = frames.get(sym)
        rows = series_of(df, 1) if df is not None and len(df) else []
        if rows:
            out[sym] = dict(rows[-1], since=prev["since"] if prev and _iso_date(prev.get("since")) else session.isoformat())
        elif prev is not None:
            out[sym] = dict(prev)
    return {"as_of": session.isoformat(), "days": OBSERVATION_DAYS, "symbols": out}


def _num(value) -> float | None:
    try:
        f = float(value)
    except (TypeError, ValueError):
        return None
    return round(f, 4) if math.isfinite(f) else None


def extension_pct(df: pd.DataFrame, sessions: int = quality.EXTENSION_SMA_SESSIONS) -> float | None:
    closes = pd.to_numeric(df["Close"], errors="coerce").dropna()
    if len(closes) < sessions + 1:
        return None
    avg = float(closes.iloc[-sessions:].mean())
    return round(100 * (float(closes.iloc[-1]) / avg - 1), 1) if avg > 0 else None


def scan_frames(frames: dict[str, pd.DataFrame], uni: universe.Universe,
                rep: RunReport, *, ledger: dict | None = None) -> tuple[list[dict], int, int]:
    """Every burst tonight (4% or $ breakout) with its measurements and its
    checklist assessment; plus how many names were measured and how many raised."""
    bursts: list[dict] = []
    measured = errors = 0
    tally = {"measured": 0, "scan_errors": 0, "quality_errors": 0, "quality_success": 0,
             "matched": {"burst": 0, "dollar": 0, "both": 0, "neither": 0}}
    for ticker, df in frames.items():
        if ticker == BENCHMARK_SYMBOL:
            continue
        try:
            found = scans.scan_all(df)
            measured += 1
        except Exception as exc:  # noqa: BLE001 -- counted, never fatal per symbol
            errors += 1
            tally["scan_errors"] += 1
            log.debug("scan raised for %s: %s", ticker, exc)
            continue
        burst, dollar = found.get("burst"), found.get("dollar")
        route = "both" if burst and dollar else "burst" if burst else "dollar" if dollar else "neither"
        tally["matched"][route] += 1
        if not burst and not dollar:
            continue
        try:
            assessment = quality.assess(df)
        except Exception as exc:  # noqa: BLE001
            errors += 1
            tally["quality_errors"] += 1
            log.debug("quality raised for %s: %s", ticker, exc)
            continue
        tally["quality_success"] += 1
        last, prev = df.iloc[-1], df.iloc[-2]
        source = burst or {}
        # the session's volume over the previous session's: one field with
        # one meaning whichever scan measured it, so a $-only day carries the
        # dollar scan's ratio (a value under 1 is a value) and the page never
        # has to read the checklist's rounded copy for a row the run wrote
        volume_ratio = (burst or dollar or {}).get("volume_vs_prior")
        row = {
            "ticker": ticker,
            "name": uni.names.get(ticker, ""),
            "flags": sorted(uni.flags.get(ticker, set())),
            "scan": "both" if burst and dollar else ("burst" if burst else "dollar"),
            "close": _num(last["Close"]), "prev_close": _num(prev["Close"]),
            "open": _num(last["Open"]), "high": _num(last["High"]), "low": _num(last["Low"]),
            "gain_pct": source.get("gain_pct", _gain(last, prev)),
            "volume": _num(last["Volume"]), "volume_vs_prior": volume_ratio,
            "prev_volume": (burst or dollar)["prev_volume"],
            "dollar_volume": source.get("dollar_volume", _num(float(last["Close"]) * float(last["Volume"]))),
            "dollar_move": (dollar or {}).get("move"),
            "extension_pct": extension_pct(df),
            "quality": {**assessment.to_dict(), "base": base_block(assessment.base, df)},
            "grade_mechanical": assessment.grade,
            "score": assessment.score,
            "vetoes": list(assessment.vetoes),
            "reclass": assessment.reclass,
            "_assessment": assessment,
        }
        # Admission was decided on the scanner's cent prices / whole shares.
        # The display row may retain finer provider precision; never substitute
        # those values for the ones that actually passed the scan.
        row["discovery"] = discovery.contract({**row, **(burst or {}), **(dollar or {})})
        # whether the trade band and the chart reads may consider it: the 4% route, or
        # the dollar route on a range-expansion, higher-volume day (src/admission.py);
        # read off the route and the checklist's own checks, never a grade
        row["admission"] = admission.block(row)
        provenance.capture(row, df)
        bursts.append(row)
    tally["measured"] = measured
    if ledger is not None:
        ledger.update(tally, errors=errors, scan_unattempted=0)
        inputs.evaluated(ledger)
    if errors / max(measured + tally["scan_errors"], 1) > MAX_ERROR_FRACTION:
        raise RuntimeError(f"{errors} of {measured + errors} names raised inside the scan: "
                           "a code fault, not a market")
    if errors:
        rep.problem("coverage_thin", f"{errors} names raised inside the scan and were skipped")
    return bursts, measured, errors


def base_block(base: dict | None, df: pd.DataFrame) -> dict | None:
    """The checklist's base with its positions turned into dates, its length
    named ``sessions``, its depth in percent of the high, and the sessions
    inside it that closed down a breakdown's worth (the 4% the scan uses).
    ``start``/``end`` positions are kept beside them for the chart renderer."""
    if not base:
        return None
    start, end = int(base["start"]), int(base["end"])
    dates = [market_data._as_date(stamp) for stamp in df.index]
    closes = pd.to_numeric(df["Close"], errors="coerce").to_numpy(dtype=float)
    breakdowns = []
    for i in range(max(start, 1), min(end, len(df) - 1) + 1):
        prev, cur = closes[i - 1], closes[i]
        if prev > 0 and math.isfinite(cur) and cur / prev <= scans.BREAKDOWN_RATIO and dates[i] is not None:
            breakdowns.append(dates[i].isoformat())
    high, low = base.get("high"), base.get("low")
    depth = round(100 * (high - low) / high, 1) if high and low is not None and high > 0 else None
    return {"start": dates[start].isoformat() if dates[start] else None,
            "end": dates[end].isoformat() if dates[end] else None,
            "start_index": start, "end_index": end, "sessions": int(base.get("length") or end - start + 1),
            "high": high, "low": low, "depth_pct": depth, "breakdown_dates": breakdowns}


def _gain(last, prev) -> float | None:
    try:
        return round(100 * (float(last["Close"]) / float(prev["Close"]) - 1), 2)
    except (TypeError, ValueError, ZeroDivisionError):
        return None


def rank(bursts: list[dict]) -> list[dict]:
    bursts.sort(key=lambda b: (GRADE_ORDER.get(b["grade"], 9), -(b["score"] or 0), b["ticker"]))
    for i, b in enumerate(bursts, 1):
        b["rank"] = i
    return bursts


# ---------------------------------------------------------------- grading ---
def stale_endings(stats: market_data.DownloadStats) -> dict[str, str | None]:
    """Where each stale frame ends, as the record carries it: the ISO date of
    its last bar, None when that stamp was unreadable."""
    return {t: (d.isoformat() if d else None) for t, d in stats.stale.items()}


def admitted_grades(verdict: str) -> tuple[str, ...]:
    """The grades the night's regime admits to a plan: one rule for the planner and the reads."""
    return reader_coverage.admitted(verdict, TRADE_GRADES, YELLOW_GRADES)


def read_charts_and_grade(bursts: list[dict], frames: dict[str, pd.DataFrame], rep: RunReport,
                          charts_dir: Path, system_prompt: str, dry_run: bool, admitted=None,
                          selected_tickers=None) -> tuple[dict, dict]:
    """Read the prepared selection; clamp replies to the mechanical grade.
    Returns the night's reads (``run.reads``) and what they cost
    (``run.reader_usage``), both from the grader's own accounting.

    Standalone grader callers may omit selection and supply their own input
    population. The evening run always supplies its versioned selection.
    """
    ordered = sorted(bursts, key=lambda b: (GRADE_ORDER.get(b["grade_mechanical"], 9),
                                            -(b["score"] or 0), b["ticker"]))
    if selected_tickers is not None:
        by_ticker = {b["ticker"]: b for b in bursts}
        if len(set(selected_tickers)) != len(selected_tickers) or len(selected_tickers) > MAX_READS:
            raise ValueError("invalid review selection")
        ordered = [by_ticker[t] for t in selected_tickers]
    candidates = []
    for b in ordered[:MAX_READS]:
        assessment: quality.Assessment = b["_assessment"]
        df = frames[b["ticker"]]
        chart_path = None
        chart_context = None
        try:
            chart_context = charts.reader_context(df, assessment)
            base = assessment.base or {}
            box = (base["start"], base["end"], base["low"], base["high"]) if base else None
            chart_path = charts.render_chart(b["ticker"], df, str(charts_dir), box=box,
                                             context_start=chart_context["start_index"],
                                             stop=(b.get("plan") or {}).get("stop"),
                                             title=f"{b['ticker']} — {b['scan']} scan, close change {b['gain_pct']}%")
        except Exception as exc:  # noqa: BLE001
            rep.problem("chart_missing", f"{b['ticker']}: {type(exc).__name__}")
        b["chart"] = f"{CHARTS_DIR_NAME}/{b['ticker']}.png" if chart_path else None
        extra = {"scan": b["scan"], "discovery": b["discovery"],
                 "flags": b["flags"], "gain_pct": b["gain_pct"],
                 "volume_vs_prior": b["volume_vs_prior"], "dollar_volume": b["dollar_volume"]}
        metrics = quality.metrics_for_model(assessment, b["ticker"], b["close"], extra)
        metrics["chart_context"] = chart_context if chart_path else None
        provenance.prepare_reader(b, metrics, chart_path, system_prompt)
        candidates.append({"ticker": b["ticker"],
                           "metrics": metrics,
                           "chart": chart_path})
    usage: dict = {}
    rows = grader.grade_all(candidates, system_prompt, MAX_READS, usage) if candidates else []
    by_ticker = {r["ticker"]: r for r in rows}
    selected = {c["ticker"] for c in candidates}
    done = unavailable = 0
    for b in bursts:
        r = by_ticker.get(b["ticker"])
        if r is None:
            b["claude"] = None
            b["grade"] = b["grade_mechanical"]
            b["reader_coverage"] = reader_coverage.state(b, selected=b["ticker"] in selected)
            provenance.seal_reader(b)
            continue
        prov = r.get("provenance", {})
        if prov.get("source") == grader.SOURCE_CLAUDE:
            done += 1
            claude_grade = r.get("grade")
            clamped = grader.final_grade(b["grade_mechanical"], claude_grade)
            b["claude"] = {"agree": clamped == b["grade_mechanical"], "grade": clamped,
                           "score": r.get("score"), "reason": r.get("reason"), "key_risk": r.get("key_risk"),
                           "entry_note": r.get("entry_note"), "source": "claude",
                           "chart_seen": bool(prov.get("chart_seen")), "error": None}
            b["claude"].update(returned_grade=claude_grade, model=prov.get("model"))
            b["claude"].update(findings=r.get("findings", []), authority_version=reader_authority.VERSION)
            b["grade"] = clamped
        else:
            unavailable += 1
            b["claude"] = {"agree": None, "grade": None, "score": None, "reason": None, "key_risk": None,
                           "entry_note": None, "source": prov.get("source", "fallback"),
                           "chart_seen": False, "error": prov.get("error")}
            b["grade"] = b["grade_mechanical"]
        b["claude"]["request_text_sha256"] = prov.get("request_text_sha256")
        b["claude"]["input"] = prov.get("input")
        b["claude"]["attempts"] = prov.get("attempts", [])
        b["claude"]["attempted_model"] = prov.get("attempted_model")
        # what this name's reads cost, beside the reader result and outside it:
        # a bill is not part of the judgement's identity
        b["reader_usage"] = reader_coverage.row_usage(b["claude"]["attempts"], prov.get("billing", []))
        b["claude"]["discovery_version"] = discovery.VERSION
        b["reader_coverage"] = reader_coverage.state(b, selected=True)
        provenance.seal_reader(b)
    reads = reader_coverage.reads([b for b in bursts if b["ticker"] in selected], admitted_grades=admitted,
                                  refusal_fraction=READER_REFUSAL_FRACTION,
                                  refusal_min=READER_REFUSAL_MIN)
    causes = ", ".join(f"{v} {k}" for k, v in reads["causes"].items() if v)
    if reads["verdict"] == "unavailable":
        rep.problem("claude_unavailable", f"no usable judgement for any of {len(candidates)} names ({causes})")
    elif reads["verdict"] == "partial":
        planned = reads["refused_admissible"]
        rep.problem("claude_partial", f"{len(candidates) - done} of {len(candidates)} names without an accepted "
                    f"reading: {causes}" + (f"; would otherwise have been planned: {', '.join(planned)}" if planned else ""))
    elif reads["verdict"] == "tolerated":
        log.info("Reader refusals within the night's tolerance: %s", causes)
    cost = reader_coverage.usage_block([b for b in bursts if b["ticker"] in selected], usage, model=grader.MODEL)
    if usage:
        log.info("Claude usage: %s", usage)
    return reads, cost


# ------------------------------------------------------------------ plans ---
def make_plans(bursts: list[dict], frames: dict[str, pd.DataFrame], account: plan.Account,
               regime: dict, open_count: int, session: date | None = None) -> tuple[list[str], list[str], dict]:
    """Only accepted reader-reviewed bursts may enter final planning.

    Mechanical grades survive missing coverage for research, not permission.
    Fallback (rejected/unavailable) and unselected candidates both wait for an
    accepted review; neither state says anything adverse about setup quality.
    """
    return _make_plans(bursts, account, regime, open_count, session, require_reader=True)


def _make_plans(bursts, account, regime, open_count, session, *, require_reader, trigger_rule=None):
    """Construct plans after the applicable gates -- the regime's admitted
    grades, the quality veto, the discovery admission (src/admission.py) and,
    for the final plans, an accepted reader review; the trades list in
    rank order (the plans with an order that fit the slots and the equity)
    and the cash budget over them, with every cut plan named and its reason.
    ``trigger_rule`` is the burst buy stop's rule: the production rule
    (``plan.BURST_TRIGGER_RULE``) unless a reading names another, as
    ``tools/historical_backtest.py --burst-trigger-rule`` does."""
    trigger_rule = plan.BURST_TRIGGER_RULE if trigger_rule is None else trigger_rule
    verdict = regime.get("verdict", "green")
    multiplier = float(regime.get("size_multiplier", 1.0))
    admitted = admitted_grades(verdict)
    plans = []
    for b in bursts:
        b["plan"] = None
        provenance.seal_plan(b, None, regime, session)
        if b["grade"] not in admitted or b["vetoes"] or not admission.admitted(b):
            continue
        if require_reader and not reader_coverage.accepted(b):
            continue
        plan_inputs = dict(ticker=b["ticker"], close=b["close"], low=b["low"], high=b["high"],
                           open_=b["open"], prev_close=b["prev_close"], gain_pct=b["gain_pct"] or 0.0,
                           account=account.to_dict(), size_multiplier=multiplier,
                           scan="dollar" if b["scan"] == "dollar" else "4pct", extension_pct=b.get("extension_pct"),
                           trigger_rule=trigger_rule)
        try:
            p = plan.burst_plan(**{**plan_inputs, "account": account})
        except ValueError as exc:
            log.warning("no plan for %s: %s", b["ticker"], exc)
            provenance.seal_plan(b, plan_inputs, regime, session, str(exc))
            continue
        if session is not None:
            p["exit_schedule"] = plan.dated_schedule(p, session)
            p = event_risk.apply(p, b["ticker"], session)
        b["plan"] = p
        provenance.seal_plan(b, plan_inputs, regime, session)
        plans.append(p)
    budget = plan.cash_budget(plans, account, open_positions=open_count)
    cut = {row["ticker"] for row in budget.get("cut", [])}
    trades = [p["ticker"] for p in plans if p.get("eligible") and p.get("action") in plan.ORDER_ACTIONS
              and p["ticker"] not in cut]
    return trades, sorted(cut), budget


def make_watchlist(frames: dict[str, pd.DataFrame], account: plan.Account, regime: dict,
                   uni: universe.Universe, session: date | None = None) -> dict:
    """The anticipation list with a plan per top name, in the fields the page
    prints: the company name, the quiet-day count, today's range, the box
    with its session count, and the ticket."""
    lists = watchlist.build({t: df for t, df in frames.items() if t != BENCHMARK_SYMBOL})
    multiplier = float(regime.get("size_multiplier", 1.0))
    for row in lists.get("top", []) + lists.get("also_quiet", []):
        row["name"] = uni.names.get(row["ticker"], "")
        row["quiet_days"] = row.get("narrow_range_days")
        row["range_pct"] = row.get("range_pct_today")
        box = row.get("box")
        if isinstance(box, dict) and "length" in box:
            box["sessions"] = box["length"]
    for row in lists.get("top", []):
        df = frames.get(row["ticker"])
        lows = [float(x) for x in df["Low"].iloc[-plan.STOP_LOOKBACK_SESSIONS:]] if df is not None else []
        box = row.get("box") or {}
        provenance.capture_watch(row, df)
        plan_inputs = dict(ticker=row["ticker"], close=row["close"], box_high=box.get("high"), box_low=box.get("low"),
                           lows_last3=lows, account=account.to_dict(), size_multiplier=multiplier)
        try:
            row["plan"] = plan.anticipation_plan(**{**plan_inputs, "account": account})
            if session is not None:
                row["plan"]["exit_schedule"] = plan.dated_schedule(row["plan"], session)
                row["plan"] = event_risk.apply(row["plan"], row["ticker"], session)
            provenance.seal_plan(row, plan_inputs, regime, session)
        except (KeyError, ValueError) as exc:
            row["plan"] = None
            provenance.seal_plan(row, plan_inputs, regime, session, str(exc))
            log.warning("no anticipation plan for %s: %s", row["ticker"], exc)
        if df is not None:
            row["series"] = series_of(df)
    counts = lists.get("counts") or {}
    counts["coiled"] = counts.get("admitted", 0)
    counts["top"], counts["also_quiet"] = len(lists.get("top", [])), len(lists.get("also_quiet", []))
    lists["counts"] = counts
    lists["instruction"] = plan.ANTICIPATION_INSTRUCTION
    return lists


def allocate_plans(bursts: list[dict], lists: dict, account: plan.Account,
                   open_plans: list[dict]) -> tuple[list[str], list[str], dict]:
    """Budget both stages together, reaction rank first, then watchlist rank.

    The same decision removes executable orders, controls retained picks and
    enters the evidence receipt. A stage never gets its own extra cash or slots.
    """
    rows = [row for row in bursts + lists.get("top", []) if row.get("plan")]
    budget = allocation.budget([row["plan"] for row in rows], account, open_plans)
    for row in rows:
        row["plan"] = allocation.apply(row["plan"], budget)
        evidence = row.get("_evidence")
        if evidence and "planning" in evidence:
            evidence["planning"]["output_sha256"] = provenance.digest(row["plan"])
    trades = [row["ticker"] for row in bursts
              if row.get("plan") and row["plan"]["allocation"]["admitted"]]
    cuts = sorted(row["ticker"] for row in bursts
                  if row.get("plan") and not row["plan"]["allocation"]["admitted"])
    return trades, cuts, budget


# ---------------------------------------------------------------- publish ---
def et_now(now: datetime | None = None) -> datetime:
    return (now or datetime.now(timezone.utc)).astimezone(MARKET_TZ)


def build_rules(uni: universe.Universe) -> dict:
    """Every module's RULES, nested by family (``rules.plan.final_exit_day``),
    plus the universe's session price policy and identity. The digest of this block is
    ``app.rules_version``."""
    flat: dict = {}
    for block in (scans.RULES, discovery.RULES, admission.RULES, reader_authority.RULES, grader.RULES, quality.RULES, plan.RULES, watchlist.RULES, record.RULES, timing.RULES, sessions.RULES, provenance.RULES, event_risk.RULES, review_selection.RULES, funnel.RULES, intraday.RULES, earnings_risk.RULES, sec_flags.RULES, cross_check.RULES, candidate_checks.RULES, go_live.RULES, RULES):
        flat.update(block)
    flat.update({(k if k.startswith("breadth.") else "breadth." + k): v for k, v in breadth_rules().items()})
    flat.update({"universe.session_min_price": universe.MIN_PRICE,
                 "universe.price_exempt": "seed and explicit", "universe.directory_quote_filter": False,
                 "inputs.version": inputs.VERSION,
                 "universe.max_discovery": universe.MAX_DISCOVERY, "universe.sample_limit": universe.SAMPLE_LIMIT,
                 "universe.identity": uni.identity})
    nested: dict = {}
    for key, value in flat.items():
        family, _, name = key.partition(".")
        nested.setdefault(family, {})[name] = value
    return nested


def breadth_rules() -> dict:
    return dict(getattr(breadth, "RULES", {}))


def _strip_private(b: dict) -> dict:
    return {k: v for k, v in b.items() if not k.startswith("_")}


def previous_digest(docs: Path) -> str | None:
    """The SHA-256 of the record on disk before this run replaces it: the
    binding a morning file for that publication carries."""
    try:
        return hashlib.sha256((docs / DATA_FILE).read_bytes()).hexdigest()
    except OSError:
        return None


def read_go_live(docs: Path, session: str, previous: dict, previous_sha256,
                 published_at: str | None = None, opens_at: str | None = None) -> dict:
    """``run.go_live``; a morning file that cannot be read is no morning file.
    The gate is operational only: it is given no rule and no scorecard row."""
    try:
        morning = json.loads((docs / "morning.json").read_text())
    except (OSError, ValueError, RecursionError):
        morning = None
    return go_live.build(session=session, previous=previous, previous_sha256=previous_sha256,
                         morning=morning if isinstance(morning, dict) else None,
                         published_at=published_at, opens_at=opens_at)


def load_previous(docs: Path) -> dict:
    """Last night's record, for the reliability row it carries -- unless it
    is the committed fixture, whose nights never happened."""
    try:
        previous = json.loads((docs / DATA_FILE).read_text())
    except (OSError, ValueError):
        return {}
    if not isinstance(previous, dict) or previous.get("fixture"):
        return {}
    return previous


def run_evening(*, dry_run: bool = False, tickers: list[str] | None = None,
                docs: Path = DOCS_DIR, now: datetime | None = None,
                fetch_budget: float = FETCH_BUDGET_SECONDS) -> RunReport:
    """The whole evening, start to finish. Never raises past preflight; the
    report carries the exit code."""
    rep = RunReport()
    started = time.monotonic()
    rep.started = started
    rep.stage = "preflight"
    clock_pinned = now is not None
    now = now or datetime.now(timezone.utc)
    try:
        rep.calendar_outcome = sessions.run_decision(now, clock.pinned_session())
    except ValueError as exc:
        raise PreflightError(f"Session preflight: {exc}. Nothing has been spent.") from exc
    if rep.calendar_outcome["outcome"] != "ready":
        rep.skipped = rep.calendar_outcome["outcome"]
        log.info("Calendar outcome: %s; previous publication unchanged; no new signals or email",
                 json.dumps(rep.calendar_outcome, sort_keys=True))
        return rep
    try:
        target = date.fromisoformat(rep.calendar_outcome["target_date"])
        sessions.sessions_before(target, LOOKBACK_DAYS)
        sessions.next_sessions(target, plan.FINAL_EXIT_DAY)
    except ValueError as exc:
        raise PreflightError(f"Session context: {exc}. Nothing has been spent.") from exc
    preflight("evening", dry_run)
    account = plan.Account.from_env()
    previous = load_previous(docs)
    previous_sha256 = previous_digest(docs) if previous else None
    docs.mkdir(parents=True, exist_ok=True)
    generated = (now or datetime.now(timezone.utc)).isoformat()
    try:
        rep.stage = "universe"
        uni = universe.build(docs, explicit=tickers, now=now)
        if universe.selection_faults(uni.selection):
            raise ValueError("universe selection does not reconcile")
        if uni.warning:
            rep.problem("coverage_thin" if uni.source in universe.LIVE_SOURCES else "universe_cached", uni.warning,
                        uni.detail)
        elif uni.detail:
            # The backup listing answered; the primary's failure is still named in the log.
            log.warning("universe: %s answered; %s", uni.source, uni.detail)
        symbols = list(uni.symbols)
        if BENCHMARK_SYMBOL not in symbols:
            symbols.append(BENCHMARK_SYMBOL)

        rep.stage = "fetch"
        expected = expected_session(now)
        client = market_data.get_clients()
        feed = market_data.feed_from_env()
        rep.input_diagnostic = {"status": "unavailable_before_classification", "path": None}
        try:
            frames, stats, fetch_seconds = fetch_universe(client, symbols, expected, feed, rep,
                                                          budget_seconds=fetch_budget, now=now)
        except (market_data.FeedNotAuthorizedError, market_data.CredentialsRejectedError) as exc:
            ready = market_data.apply_session_rules(exc.frames, expected, exc.download_stats)
            rep.input_coverage = inputs.build(uni, symbols, exc.frames, exc.download_stats, ready,
                expected, expected, closed=False, minimum=MIN_COVERAGE_FRACTION, benchmark=BENCHMARK_SYMBOL)
            rep.input_diagnostic = input_diagnostics.capture(
                docs=docs, uni=uni, symbols=symbols, frames=exc.frames, stats=exc.download_stats,
                ready=ready, coverage=rep.input_coverage, expected=expected, session=expected,
                now=now, lookback=LOOKBACK_DAYS, chunk_size=FETCH_CHUNK, budget=fetch_budget, refused=True)
            inputs.evaluated(rep.input_coverage)
            log.info("Refused fetch input coverage: %s", json.dumps(rep.input_coverage, sort_keys=True))
            raise
        rep.stage = "session"
        state, have = session_state(frames, expected)
        closed = state == "closed"
        session = newest_common_session(frames) if closed else expected
        session = session or expected
        stats.session = session
        ready = market_data.apply_session_rules(frames, session, stats)
        coverage = inputs.build(uni, symbols, frames, stats, ready, expected, session,
                                closed=closed, minimum=MIN_COVERAGE_FRACTION, benchmark=BENCHMARK_SYMBOL)
        rep.input_diagnostic = input_diagnostics.capture(
            docs=docs, uni=uni, symbols=symbols, frames=frames, stats=stats, ready=ready,
            coverage=coverage, expected=expected, session=session, now=now,
            lookback=LOOKBACK_DAYS, chunk_size=FETCH_CHUNK, budget=fetch_budget)
        fresh, price_excluded = universe.session_eligible(ready, uni, exempt=(BENCHMARK_SYMBOL,)) if not closed else ({}, {})
        coverage["price_excluded"] = len(price_excluded)
        coverage["reasons"]["price_excluded"] = universe.population(price_excluded)
        coverage["scan_ready"] = len(fresh) - int(BENCHMARK_SYMBOL in fresh)
        coverage["scan_unattempted"] = coverage["scan_ready"]
        inputs.evaluated(coverage)
        rep.input_coverage = coverage
        if inputs.faults(coverage):
            raise ValueError("; ".join(inputs.faults(coverage)))
        log.info("Input coverage: %s", json.dumps(coverage, sort_keys=True))
        if coverage["acceptance"]["status"] == "fail":
            raise RuntimeError(f"insufficient usable coverage: {coverage['acceptance']['ready_stocks']} of "
                               f"{coverage['acceptance']['intended_stocks']} intended stocks; "
                               "no new publication (no-bars, stale frames, gaps and unfetched names are not non-matches)")
        # a degraded acceptance is a problem unless its only gap is the stale tail
        # the run tolerates, beside stocks with no bar before tonight's session;
        # the ledger and its acceptance stay exactly as built
        first = inputs.first_sessions(stats, BENCHMARK_SYMBOL)
        if first:
            log.warning("%d gapped frames have no bar before %s in the request window (every row dated "
                        "the session): %s", len(first), session, ", ".join(first))
        tolerance = inputs.stale_tolerance(coverage, STALE_TOLERANCE_FRACTION, names=sorted(stats.stale), benchmark=BENCHMARK_SYMBOL,
                                           names_max=STALE_NAMES_MAX, endings=stale_endings(stats),
                                           sessions_max=STALE_SESSIONS_MAX, first=first)
        if (coverage["acceptance"]["status"] == "degraded" and tolerance["verdict"] != inputs.TOLERATED
                and not any(p["kind"] == "coverage_thin" for p in rep.problems)):
            rep.problem("coverage_thin", f"stale tolerance not met ({', '.join(tolerance['reasons'])}): "
                        + inputs.coverage_sentence({"coverage": coverage}))
        elif tolerance["verdict"] == inputs.TOLERATED:
            log.info("Stale tolerance: %d frames within %d sessions behind and %d first sessions, %d stocks within the "
                     "limit of %d; not a problem", tolerance["stale"], STALE_SESSIONS_MAX,
                     tolerance["first_session_stocks"], tolerance["stale_stocks"] + tolerance["first_session_stocks"],
                     tolerance["limit"])

        # the previous publication's stale stocks, read again from this run's frames
        # at every session each one missed: no provider call
        rep.stage = "followup"
        followed = followup.night(previous.get("run"), frames, session, uni, closed=closed,
                                  benchmark=BENCHMARK_SYMBOL, names_max=STALE_NAMES_MAX, feed=stats.feed,
                                  sessions_max=STALE_SESSIONS_MAX)
        if followed["matched"]:
            rep.problem("coverage_thin", followup.problem_message(followed))
        # a closed night re-presents the plans the previous session published,
        # when the record on disk is that session's; the tickets still stand
        carried = previous if (closed and (previous.get("run") or {}).get("session") == session.isoformat()) else {}

        rep.stage = "breadth"
        # the Market Monitor is over the names that printed on the session:
        # on a thin night the minority that answered, never the stale majority
        counted = fresh if not closed else ready
        breadth_block = breadth.snapshot({t: df for t, df in counted.items() if t != BENCHMARK_SYMBOL}, session)
        breadth_block["notes"] = breadth_notes(breadth_block)
        regime = breadth_block.get("regime", {"verdict": "green", "size_multiplier": 1.0, "reasons": []})

        rep.stage = "scan"
        bursts, measured, errors = ([], 0, 0) if closed else scan_frames(fresh, uni, rep, ledger=coverage)
        for b in bursts:
            b["grade"] = b["grade_mechanical"]

        rep.stage = "plan"
        rec = record.load(docs)
        record_problem = rec.get("problem")
        if rec.get("problem"):
            log.warning("picks.json: %s", rec["problem"])
        # a first day the daily bar left uncertain is read again from that
        # session's minute bars, retained once (src/intraday.py); every walk
        # below -- the slots, the open plans, the scorecard, the ledger -- reads
        # the same evidence
        minutes, intraday_block = gather_minutes(client, docs, rec, frames, session, now, dry_run, previous)
        open_now = record.open_plans(rec, frames, session.isoformat(), regime.get("verdict", "green"),
                                     minutes=minutes)
        held = slots_held(open_now)
        # a stale frame under an unfinished open model plan leaves that plan
        # unwalked tonight: never tolerated, whatever the count. So does a frame
        # with no bar before the session: the plan was made on that ticker's
        # earlier bars and the provider returned none of them (a re-issued ticker,
        # or history it has since dropped), so it is held and named as what it is
        open_tickers = {o["ticker"] for o in open_now if o.get("ticker") and o.get("status") not in record.FINISHED}
        held_stale = sorted(open_tickers & (set(stats.stale) | set(first)))
        if held_stale and not any(p["kind"] == "coverage_thin" for p in rep.problems):
            held_words = [words + ", ".join(names) for words, names in (
                ("stale frames under open model plans: ", sorted(open_tickers & set(stats.stale))),
                ("frames with no bar before the session under open model plans: ", sorted(open_tickers & set(first))))
                if names]
            rep.problem("coverage_thin", "; ".join(held_words))
        # Private preview only: preserve the stop/chart supplied to the reader.
        # These plans are discarded by make_plans after grading; preview tickets
        # and budgets are never recorded, published, or used as final permission.
        _make_plans(bursts, account, regime, held, session, require_reader=False)
        decisions, selected = review_selection.select(bursts, session, max_reads=MAX_READS,
            admitted=admitted_grades(regime.get("verdict", "green")), research_grades=TRADE_GRADES)
        for b in bursts:
            b["review_selection"] = decisions[b["ticker"]]

        rep.stage = "grade"
        charts_dir = docs / CHARTS_DIR_NAME
        reads = reader_coverage.reads([], admitted_grades=(), refusal_fraction=READER_REFUSAL_FRACTION,
                                      refusal_min=READER_REFUSAL_MIN)
        reader_usage = reader_coverage.usage_block([], {}, model=grader.MODEL)
        if bursts:
            system_prompt = grader_prompt()
            reads, reader_usage = read_charts_and_grade(bursts, fresh, rep, charts_dir, system_prompt, dry_run,
                                                        admitted=admitted_grades(regime.get("verdict", "green")),
                                                        selected_tickers=selected)
        selection_receipt = review_selection.receipt(bursts, decisions, selected, session, max_reads=MAX_READS)
        rank(bursts)
        trades, beyond_cap, budget = make_plans(bursts, fresh, account, regime, held, session)

        rep.stage = "watchlist"
        lists = (make_watchlist(fresh, account, regime, uni, session) if not closed
                 else {"top": [], "also_quiet": [], "counts": {}, "instruction": plan.ANTICIPATION_INSTRUCTION})
        trades, beyond_cap, budget = allocate_plans(bursts, lists, account, open_now)

        graded = {key: sum(1 for b in bursts if b["grade"] == g) for key, g in GRADE_KEYS.items()}
        faults = inputs.faults(coverage)
        if faults:
            raise ValueError("; ".join(faults))
        log.info("Final input coverage: %s", json.dumps(coverage, sort_keys=True))
        tolerance = inputs.stale_tolerance(coverage, STALE_TOLERANCE_FRACTION, names=sorted(stats.stale), benchmark=BENCHMARK_SYMBOL,
                                           held=held_stale, names_max=STALE_NAMES_MAX, endings=stale_endings(stats),
                                           sessions_max=STALE_SESSIONS_MAX, first=first)
        tolerance["sentence"] = inputs.coverage_sentence({"coverage": coverage, "input_tolerance": tolerance})
        # which of the stale stocks the seed alone asked for, off the record's own lists:
        # a seed name that stopped trading stays stale until a human retires it
        seed_stale = inputs.seed_stale(tolerance, uni.selection)
        if seed_stale["names"]:
            log.warning("Stale stocks on the seed alone: %s", ", ".join(seed_stale["names"]))
        elapsed = round(time.monotonic() - started, 1)
        run_block = {
            "session": session.isoformat(), "session_state": "closed" if closed else "open",
            "expected_session": expected.isoformat(),
            "status": run_status(rep, closed), "problems": list(rep.problems),
            "dry_run": dry_run, "model": grader.MODEL, "feed": getattr(feed, "value", str(feed)),
            "universe": universe.provenance(uni, expected),
            "input_basis": {"provider": "Alpaca", "feed": stats.feed,
                            "adjustment": market_data.BAR_ADJUSTMENT.value,
                            "timeframe": "1Day", "expected_session": expected.isoformat(),
                            "evaluated_session": session.isoformat()},
            "coverage": coverage, "input_tolerance": tolerance, "stale_followup": followed,
            "seed_stale": seed_stale,
            "bursts": len(bursts), "graded": graded, "reads": reads, "reader_usage": reader_usage,
            "review_selection": selection_receipt,
            "email": "skipped", "published_at": generated,
            "run_id": os.environ.get("GITHUB_RUN_ID_FOR_RECORD") or None,
            "elapsed_seconds": elapsed, "fetch_seconds": round(fetch_seconds, 1),
            # the run's finish, stamped at the record's final write after delivery (restamp());
            # the record first installed, and one whose restamp was refused, carries none
            "finish_seconds": None,
            "rules_version": RULES_VERSION_NOTE, "type": "evening",
            "timing": plan_timing(session, expected, closed),
            "calendar": sessions.publication(session),
            # where this publication fell against the service's own schedule (src/delivery.py)
            "delivery": delivery.block(session, generated),
            # the minute bars read for first days a daily bar could not place
            "intraday": intraday_block,
        }
        account_block = account.to_dict() | {"notes": plan.account_notes(account)}
        rules_block = build_rules(uni)
        evidence_context = {"run": run_block, "rules": rules_block,
            "app": {"rules_version": report.rules_version(rules_block)}, "breadth": breadth_block,
            "account": account_block, "cash_budget": budget, "trades": trades, "bursts": bursts, "watchlist": lists}
        evidence_objects = provenance.finish(evidence_context, bursts)
        evidence_objects.update(provenance.finish_watch(evidence_context, lists.get("top", [])))
        lists["top"] = [_strip_private(r) for r in lists.get("top", [])]

        rep.stage = "record"
        if carried:
            # the previous session's tickets, verbatim; its picks are walked as
            # open plans against the session that did not happen, so each
            # reads "no session since the pick yet" with its stop
            published_carried = [dict(b) for b in carried.get("bursts", []) if isinstance(b, dict)]
            trades = [t for t in carried.get("trades", []) if t in {b["ticker"] for b in published_carried}]
            beyond_cap = [t for t in carried.get("beyond_cap", []) if t in {b["ticker"] for b in published_carried}]
            budget = carried.get("cash_budget") or budget
            lists = carried.get("watchlist") or lists
        # each published ticket's earnings, estimated from its SEC results filings:
        # a warning beside the ticket, never a refusal (src/earnings_risk.py)
        tickets = earnings_risk.tickets_of(published_carried if carried else bursts, trades, lists.get("top", []))
        clock_kw = {"now": now} if clock_pinned else {}
        # the night's one SEC reader, shared by the tickets' checks below and the candidate
        # checks after the record is composed (src/candidate_checks.py): each SEC URL is
        # asked once, the tickets first
        sec_reader = candidate_checks.SecReader(now=now if clock_pinned else None)
        clock_kw["fetch"] = sec_reader
        run_block["earnings"] = (earnings_risk.carried((carried.get("run") or {}).get("earnings"), session, tickets, **clock_kw)
                                 if carried else earnings_risk.safe_collect(tickets, session, **clock_kw))
        log.info("Earnings: %s", run_block["earnings"]["sentence"])
        for row in run_block["earnings"]["rows"]:
            log.info("Earnings %s %s: %s", row["stage"], row["ticker"], row["sentence"])
        # the tickets' and listed setups' recent merger, tender and current-report
        # filings, flagged for a person's review in orders.json: never a refusal
        # here, never a clearance (src/sec_flags.py)
        run_block["sec_flags"] = sec_flags.safe_collect(sec_flags.names_of(tickets, lists.get("top", [])),
                                                        session.isoformat(), **clock_kw)
        log.info("SEC flags: %s", run_block["sec_flags"]["sentence"])
        # each ticket's signal-day bar read again from the iex feed; a ticket
        # whose two readings differ is blocked in orders.json (src/cross_check.py)
        run_block["cross_check"] = cross_check.safe_collect(client, tickets, frames, session)
        log.info("Cross-check: %s", run_block["cross_check"]["sentence"])
        if not closed and not dry_run:
            picks = [pick_of(b["plan"], "burst", b["grade"], b["score"]) for b in bursts if b["ticker"] in trades]
            picks += [pick_of(row["plan"], "anticipation", "watch", row.get("ti65"))
                      for row in lists.get("top", [])
                      if row.get("plan") and row["plan"].get("eligible") and row["plan"].get("action") in plan.ORDER_ACTIONS]
            rec = record.append(rec, session.isoformat(), picks, regime.get("verdict", "green"))
        walk_session = expected if closed else session
        open_plans = record.open_plans(rec, frames, walk_session.isoformat(), regime.get("verdict", "green"),
                                       minutes=minutes)
        scorecard = record.scorecard(rec, frames, session.isoformat(), input_basis=run_block["input_basis"],
                                     replay_rules_version=report.rules_version(rules_block), problem=record_problem,
                                     minutes=minutes)
        # how this run was started, and the go-live gate over the sessions
        # before it (src/go_live.py): paper only until both of its operational
        # conditions hold; it reads no outcome
        run_block["trigger"] = go_live.trigger_from(os.environ)
        run_block["go_live"] = read_go_live(docs, session.isoformat(), previous, previous_sha256,
                                            published_at=generated, opens_at=run_block["timing"].get("opens_at"))
        log.info("Go-live: %s", run_block["go_live"]["sentence"])

        rep.stage = "publish"
        miss = report.closest_miss([_strip_private(b) for b in bursts], trades, beyond_cap)
        # every card gets its chart: the trades, the cut names, the closest
        # miss, and the top SERIES_TOP bursts by rank so the page can show a
        # chosen burst's bars without a second fetch; the rest carry none
        keep_series = set(trades) | set(beyond_cap) | ({miss["ticker"]} if miss else set()) \
            | {b["ticker"] for b in bursts[:SERIES_TOP]}
        published_bursts = []
        for b in bursts:
            row = _strip_private(b)
            row["series"] = series_of(fresh[b["ticker"]]) if b["ticker"] in keep_series else []
            row["summary"] = report.summary(row)
            published_bursts.append(row)
        if carried:
            published_bursts = published_carried
        # a closed night is filed under the session that did not happen, so the
        # reliability row shows the holiday as closed and keeps the night before
        nights = record.nights(previous.get("nights"), {"session": night_session(expected, session, closed),
                                                        "status": run_status(rep, closed),
                                                        "published_at": generated})
        public_signals = history.signals({"run": run_block, "app": {"rules_version": report.rules_version(build_rules(uni))},
                                          "bursts": published_bursts, "watchlist": lists})
        observed = observations(frames, previous,
                                {r["ticker"] for r in published_bursts}
                                | {r["ticker"] for r in lists.get("top", []) + lists.get("also_quiet", [])}
                                | {o["ticker"] for o in open_plans if o.get("ticker")}, session, public_signals)
        data = report.build(run_block, account_block, build_rules(uni), breadth_block, published_bursts,
                            trades, beyond_cap, budget, lists, open_plans, scorecard, nights, generated,
                            observations=observed)
        if "candidate_checks" in data:
            # the tickets', listed setups' and admitted candidates' SEC filings, earnings
            # estimates and iex bars, read once plans and allocation are final: flags for a
            # reader that change nothing above and never fail the night (src/candidate_checks.py)
            data["candidate_checks"] = candidate_checks.night(
                data, reader=sec_reader, client=client, frames=frames,
                previous=carried.get("candidate_checks") if carried else None)
            log.info("Candidate checks: %s", data["candidate_checks"]["sentence"])
        data["scorecard_reading"] = read_scorecard(rec, frames, minutes, data, docs, previous)
        report.validate(data)
        retention = provenance.publish_bundle(data, rec, docs, evidence_objects, dry_run=dry_run)
        log_retention(retention)
        rep.published = True
        log.info("published %s: %s", session, data["cover"]["h1"])

        rep.stage = "email"
        if dry_run or not delivery_enabled():
            data["run"]["email"] = "skipped"
        else:
            try:
                report.send_digest(data)
                data["run"]["email"] = "delivered"
            except Exception as exc:  # noqa: BLE001
                rep.problem("email_failed", f"{type(exc).__name__}: {exc}")
                data["run"]["email"] = "failed"
                finish_publication(rep, docs, data, rec, frames, stats, minutes, closed, failure=exc,
                                   membership=uni.symbols)
                return rep
        finish_publication(rep, docs, data, rec, frames, stats, minutes, closed, membership=uni.symbols)
        return rep
    except PreflightError:
        raise
    except Exception as exc:  # noqa: BLE001
        rep.fail(exc)
        if not rep.published:
            try:
                notify_failure(rep, dry_run, expected_session(now))
            except Exception as notice_exc:  # noqa: BLE001
                log.error("the failure notice could not be composed: %s", notice_exc)
        return rep


#: An open model plan in one of these states still occupies a slot: the
#: model holds it, its ticket is live and may still fill, or the bars cannot
#: say whether it filled (an uncertain plan is not freed capacity).
SLOT_STATUSES = allocation.OCCUPIED_STATUSES


def gather_minutes(client, docs: Path, rec: dict, frames: dict, session: date, now: datetime,
                   dry_run: bool, previous: dict | None = None) -> tuple[dict, dict]:
    """The minute evidence every walk tonight reads: what ``docs/intraday/``
    retains, and minutes fetched for the plans whose first day the daily bar
    left uncertain on a reason minutes can read (``record.needs_minutes``),
    stored unless this is a dry run; the plans whose fetch failed in the
    previous publication go after the rest. It never fails the run: when the
    gathering itself fails, every walk still reads what the archive retains,
    and the block says so."""
    needed: list = []
    try:
        needed = record.needs_minutes(rec, frames, session.isoformat())
        failed = (((previous or {}).get("run") or {}).get("intraday") or {}).get("failures") or []
        failed_before = {f["key"] for f in failed if isinstance(f, dict) and isinstance(f.get("key"), str)}
        return intraday.gather(client, docs, needed, now=now, write=not dry_run, failed_before=failed_before)
    except Exception as exc:  # noqa: BLE001 -- the evening goes on with what is retained
        log.error("minute evidence could not be gathered: %s", type(exc).__name__)
        try:
            evidence, problems, _ = intraday.load_archive(docs)
        except Exception:  # noqa: BLE001
            evidence, problems = {}, []
        wanted = sum(1 for p in needed if intraday.key(p) not in evidence)
        return evidence, intraday.failed_block(wanted=wanted, retained=len(evidence), kind=type(exc).__name__,
                                               problems=problems)


def log_retention(retention: dict) -> None:
    """The evidence archive after tonight's removals, before tonight's writes:
    what is left against the cap, and what no file under docs/ names any more.
    A scan that refused removed nothing; a removal that failed stopped where it
    failed, and says how far it got."""
    if "error" in retention:
        if retention["removed"]:
            log.warning("Evidence retention removed %d objects (%d bytes) and stopped at an error (%s); "
                        "the capacity check still applies.", retention["removed"],
                        retention["removed_bytes"], retention["error"])
        else:
            log.warning("Evidence archive left as it was (%s); the capacity check still applies.",
                        retention["error"])
        if "bytes" not in retention:
            return
    level = logging.WARNING if retention["bytes"] > retention["cap"] * provenance.RETENTION_WARN_FRACTION else logging.INFO
    log.log(level, "Evidence archive: %d objects, %d of %d bytes; %d objects (%d bytes) no file "
            "under docs/ names were removed (git keeps them).", retention["objects"],
            retention["bytes"], retention["cap"], retention["removed"], retention["removed_bytes"])


def slots_held(open_plans: list[dict]) -> int:
    """How many of the configured slots the open model plans occupy: model
    allocation over configured sizing assumptions, not a holding count."""
    return sum(1 for o in open_plans if o.get("status") in SLOT_STATUSES)


def finish_publication(rep: RunReport, docs: Path, data: dict, rec: dict, frames: dict, stats, minutes,
                       closed: bool, failure: BaseException | None = None, membership=None) -> None:
    """After delivery: restamp the record and write it once more, derive the
    optional research and companions from the installed bytes (the agent feed
    last, after the handoff it binds, with ``membership``, the symbols this run
    selected from), and retain them. A restamp
    write that is refused (the canonical bound, a full disk) leaves the
    record first installed in place; the research and the retained copies
    are taken from that record and the run fails after publication (exit 3)
    under its own stage, ``restamp``. ``failure`` is the delivery's own,
    recorded before the restamp's."""
    restamp(data, rep, closed)
    from src import reader
    try:
        reader.write_publication(data, docs)
    except Exception as exc:  # noqa: BLE001 -- named below; the first record stays
        restamped = exc
    else:
        restamped = None
    publish_stop_research(docs, rec)
    publish_research_outcomes(docs, rec)
    publish_brief(docs, data, rec, frames, minutes)
    publish_orders(docs)
    publish_agent_feed(docs, data, frames, membership)
    publish_strategy(docs)
    if failure is not None:
        rep.fail(failure)
    if restamped is not None:
        rep.stage = "restamp"
        rep.fail(restamped)
    retain_publication(rep, docs, data, rec, frames, stats, minutes)


def retain_publication(rep: RunReport, docs: Path, data: dict, rec: dict, frames: dict, stats, minutes) -> None:
    """The night's two retained copies of its final publication: the public
    recovery catalog (``history.publish``), then the quality ledger, which is
    captured whatever the catalog did. A catalog that cannot take tonight's
    record fails the run after publication (exit 3) under its own stage, and
    never costs the night its ledger entry."""
    failure = None
    if not data.get("fixture"):
        try:
            history.publish((docs / DATA_FILE).read_bytes(), docs / "history")
        except Exception as exc:  # noqa: BLE001 -- named below, after the ledger
            failure = exc
    rep.quality_ledger = quality_ledger.capture(docs=docs, rec=rec, frames=frames, stats=stats, minutes=minutes)
    if failure is not None:
        rep.stage = "history"
        rep.fail(failure)


def publish_stop_research(docs: Path, rec: dict) -> None:
    """Derive optional research from final bytes without changing the record.

    The writer owns only its receipt and append-only research cohorts. A
    refused research write leaves the evening publication and its history
    usable; any older receipt remains visibly bound to its original source.
    """
    try:
        from src import stop_research
        stop_research.write_publication((docs / DATA_FILE).read_bytes(), docs,
                                        objects=docs / "evidence", picks=rec)
    except Exception as exc:  # noqa: BLE001 — optional derived research only
        log.warning("Stop research publication unavailable (%s); evening record retained.",
                    type(exc).__name__)


def publish_research_outcomes(docs: Path, rec: dict) -> None:
    """Follow retained cohorts using final local evidence, without changing plans.

    This runs even when the preceding optional cohort capture was refused:
    previously frozen cohorts can still have newly completed observations.
    The writer owns its bounded append-only journal and installs its receipt
    last; a refusal leaves the authoritative evening record intact.
    """
    try:
        from src import research_outcomes
        research_outcomes.write_publication((docs / DATA_FILE).read_bytes(), docs,
                                            objects=docs / "evidence", picks=rec)
    except Exception as exc:  # noqa: BLE001 — optional derived research only
        log.warning("Research outcomes publication unavailable (%s); evening record retained.",
                    type(exc).__name__)


def read_scorecard(rec: dict, frames: dict, minutes, data: dict, docs: Path, previous: dict | None) -> dict:
    """The scorecard read honestly (``src/scorecard_reading.py``): the model
    record's distinct setups, account eras and stop readings, and the breadth
    figures this record computes differently from the publication before it.
    A model record that cannot be computed is said so in the block; it never
    fails the night, and the scorecard's own numbers never move."""
    try:
        from src import model_record
        block = model_record.build(rec, frames, minutes, data, docs=docs)
    except Exception as exc:  # noqa: BLE001 -- the block names what it could not compute
        log.warning("Model record unavailable for the scorecard reading (%s).", type(exc).__name__)
        block = {"status": scorecard_reading.NOT_COMPUTED, "reason": f"the model record failed ({type(exc).__name__})"}
    return scorecard_reading.build(block, previous, data)


def publish_orders(docs: Path) -> None:
    """The execution handoff (``src/orders.py``): ``orders.json``, its
    positions template and the morning file that cancels every ticket until a
    morning check has run, derived from the final installed record after the
    brief. It never fails the run: a derivation that fails is one warning, and
    an ``orders.json`` bound to an earlier record is removed with it, so an
    execution agent finds no tickets rather than an earlier night's."""
    try:
        from src import orders
        result = orders.write_publication(docs)
        log.info("Execution handoff: %s ticket(s); trade allowed %s; reasons %s; morning file %s.", result["tickets"],
                 str(result["trade_allowed"]).lower(), ", ".join(result["reasons"]) or "none", result["morning"])
    except Exception as exc:  # noqa: BLE001 -- optional derived companion only
        log.warning("Execution handoff unavailable (%s); evening record retained.", type(exc).__name__)
        try:
            from src import orders
            removed = orders.discard_unbound(docs)
            if removed:
                log.warning("Execution handoff: removed %s, bound to an earlier publication.", " and ".join(removed))
        except Exception as inner:  # noqa: BLE001 -- never fails the night
            log.warning("Execution handoff: the earlier files could not be removed (%s).", type(inner).__name__)


def publish_agent_feed(docs: Path, data: dict, frames: dict, membership) -> None:
    """The agent feed (``src/agent_feed.py``): every candidate whatever the
    light, the last ``agent_feed.BARS_SESSIONS`` sessions of bars (the
    record's own series where a row carries one, else this run's frames, which
    are passed here for the candidates alone), the universe this run selected
    from and its changes, the breadth revisions, and a manifest binding
    data.json, reader.json, picks.json and orders.json, archived per session
    under ``docs/agent/``. Written after the handoff and the final restamp, so
    its manifest binds tonight's orders.json and the record's installed bytes,
    and each ticket row carries orders.json's own status for it.
    It never fails the run: a derivation that fails installs a ``latest.json``
    that says so, and anything else is one warning, with a ``latest.json``
    bound to an earlier record removed (the archived sessions stay, each bound
    to its own record)."""
    try:
        from src import agent_feed
        bars = {}
        for ticker in agent_feed.tickers(data):
            frame = frames.get(ticker) if isinstance(frames, dict) else None
            if frame is not None and len(frame):
                bars[ticker] = series_of(frame, agent_feed.BARS_SESSIONS)
        result = agent_feed.write_publication(docs, bars=bars, membership=membership)
        log.log(logging.INFO if result["status"] == agent_feed.DERIVED else logging.WARNING,
                "Agent feed: %s.", result["sentence"])
    except Exception as exc:  # noqa: BLE001 -- optional derived companion only
        log.warning("Agent feed unavailable (%s); evening record retained.", type(exc).__name__)
        try:
            from src import agent_feed
            removed = agent_feed.discard_unbound(docs)
            if removed:
                log.warning("Agent feed: removed %s, bound to an earlier publication.", " and ".join(removed))
        except Exception as inner:  # noqa: BLE001 -- never fails the night
            log.warning("Agent feed: the earlier latest.json could not be removed (%s).", type(inner).__name__)


def publish_strategy(docs: Path) -> None:
    """``docs/strategy.html`` (``src/strategy_page.py``): the strategy as the
    code and the installed record state it, written after the handoff. It
    never fails the run; a page that cannot be written is removed, so the
    site never serves the strategy beside an earlier night's values."""
    from src import strategy_page
    try:
        strategy_page.write(docs)
        log.info("Strategy page: %s written from the installed record.", strategy_page.FILE)
    except Exception as exc:  # noqa: BLE001 -- optional derived companion only
        log.warning("Strategy page unavailable (%s); evening record retained.", type(exc).__name__)
        try:
            (docs / strategy_page.FILE).unlink(missing_ok=True)
        except OSError as inner:
            log.warning("Strategy page: the earlier page could not be removed (%s).", type(inner).__name__)


def publish_brief(docs: Path, data: dict, rec: dict, frames: dict, minutes) -> None:
    """The analyst's daily brief (``src/brief.py``): two compact companions an
    outside reader takes in place of the record, derived from the final
    installed bytes after the optional research and before the retained
    copies. The model-record block is computed here, from this run's fetched
    bars, and carried in; a run that cannot compute it says so in the brief.

    Like the two optional producers above it, this one never fails the
    run: it sets no stage and adds no problem word, a derivation that
    fails installs the pair that says the brief is unavailable for these
    bytes, and anything else is one warning with the evening record retained
    and an earlier publication's pair removed, so a reader finds no brief
    rather than a stale one and the publication gate still serves the record."""
    try:
        from src import brief
        try:
            from src import model_record
            block = model_record.build(rec, frames, minutes, data, docs=docs)
        except Exception as exc:  # noqa: BLE001 -- an ImportError too: the brief names the reason it carries none
            log.warning("Model record unavailable (%s); the analyst brief says it was not computed.",
                        type(exc).__name__)
            block = brief.not_computed(brief.NOT_COMPUTED_FAILED)
        picks_path = docs / record.PICKS_FILE
        result = brief.write_publication((docs / DATA_FILE).read_bytes(),
                                         picks_path.read_bytes() if picks_path.exists() else None,
                                         docs, model_record=block)
        log.log(logging.INFO if result["status"] == "derived" else logging.WARNING,
                "Analyst brief: %s.", result["sentence"])
    except Exception as exc:  # noqa: BLE001 -- optional derived companion only
        log.warning("Analyst brief unavailable (%s); evening record retained.", type(exc).__name__)
        # The pair still on disk is then an earlier publication's. Left there it would read as current to an
        # outside reader, and the publication gate would refuse the whole site over it: no brief is the honest state.
        try:
            from src import brief
            removed = brief.discard_unbound(docs)
            if removed:
                log.warning("Analyst brief: removed %s, bound to an earlier publication.", " and ".join(removed))
        except Exception as inner:  # noqa: BLE001 -- never fails the night
            log.warning("Analyst brief: the earlier pair could not be removed (%s).", type(inner).__name__)


def restamp(data: dict, rep: RunReport, closed: bool) -> None:
    """The status word and the problems, written into the run block AND the
    night's own row in the reliability list, after a stage that can add a
    problem (delivery). One rule for both, so the row can never call a
    degraded night clean."""
    data["run"]["status"] = run_status(rep, closed)
    data["run"]["problems"] = list(rep.problems)
    if rep.started is not None:
        # seconds from the run's start to this final write: what the go-live gate reads as the
        # finish (src/go_live.py); elapsed_seconds stops where the run block is first composed
        data["run"]["finish_seconds"] = round(time.monotonic() - rep.started, 1)
    run = data["run"]
    key = run.get("expected_session") if run.get("session_state") == "closed" else run.get("session")
    for night in data.get("nights", []):
        if night.get("session") == key:
            night["status"] = run["status"]


def night_session(expected: date, session: date, closed: bool) -> str:
    """The session a night is filed under in the reliability row: the one
    it published for, which on a closed night is the day nobody traded."""
    return (expected if closed else session).isoformat()


def plan_timing(session: date, expected: date, closed: bool) -> dict:
    """The next actual session; a known closure never creates a new plan."""
    if closed and sessions.is_session(expected):
        raise ValueError(f"{expected} is an expected-open XNYS session, not a proven closure")
    applicable = plan.next_sessions(session, 1)[0]
    return timing.plan_timing(session, applicable, window=plan.ENTRY_WINDOW,
                              window_minutes=plan.ENTRY_WINDOW_MINUTES,
                              basis=timing.BASIS_EXCHANGE_AFTER,
                              closed_session=expected if closed else None)


def run_status(rep: RunReport, closed: bool) -> str:
    """The run's status word: a clean closed night says so, any problem says
    degraded, a failure after publishing says degraded too (the record is
    whole; only delivery failed), and failed is for a run that never published."""
    return "closed" if closed and rep.status == "ok" else rep.status


def pick_of(p: dict, kind: str, grade: str, score) -> dict:
    """The slim pick the record keeps for a published plan: what the walk
    reads (the zone or the trigger, the stop, the shares) and what the page
    draws beside it (the targets, the ticket)."""
    return {**({"evidence_ref": p["evidence_ref"]} if p.get("evidence_ref") else {}),
            "ticker": p["ticker"], "kind": kind, "grade": grade, "score": score,
            "entry_ref": p["entry_ref"], "entry_low": p.get("entry_low"), "entry_high": p.get("entry_high"),
            # the ticket's limit and the outer threshold are two prices: the
            # walk fills against the limit (``entry_high``), and the skip
            # rule is the day-2 line, which the pick carries by its own name
            "day2_spent_above": p.get("day2_spent_above"), "limit_basis": p.get("limit_basis"),
            "trigger": p.get("trigger"), "limit": p.get("limit"),
            "stop": p["stop"], "shares": p["shares"], "targets": p.get("targets"),
            "order_json": p.get("order_json")}


def breadth_notes(block: dict) -> list[dict]:
    """His readings of the Market Monitor columns, keyed the way the page's
    fact cards look them up; every number is the archived, scaled threshold."""
    notes = []
    thresholds = (block.get("regime") or {}).get("thresholds", {})
    hot, oversold = thresholds.get("up50_month_hot"), thresholds.get("down25_quarter_oversold")
    yellow = thresholds.get("ratio_10d_yellow")
    if yellow is not None:
        notes.append({"key": "ratio_10d", "text": f"a 10-day ratio below {yellow:g} is not an ideal time for swing longs"})
    if hot is not None:
        notes.append({"key": "up50_month", "text": f"more than {hot:g} names up 50% in a month is froth; a pullback usually follows"})
    if oversold is not None:
        notes.append({"key": "down25_quarter", "text": f"fewer than {oversold:g} names down 25% in a quarter is an oversold extreme; bounces follow in one to six weeks"})
    notes.append({"key": "pct_above_40ma", "text": "T2108: under 20% is washed out, over 80% is stretched"})
    return notes


def grader_prompt() -> str:
    return (Path(__file__).resolve().parent.parent / "knowledge" / "strategy.md").read_text()


def notify_failure(rep: RunReport, dry_run: bool, expected: date) -> None:
    if dry_run or not delivery_enabled():
        log.error("DRY RUN or delivery off -- not mailing the failure notice")
        return
    if [n for n in report.REQUIRED_ENV if not os.environ.get(n, "").strip()]:
        log.error("cannot mail the failure notice: delivery keys are missing")
        return
    try:
        # A stop in a stage that reads the inputs is mailed the missing-inputs
        # sentence; a stop after them is named by its stage and claims no cause,
        # since a later failure can be the code's or the data's. Problems
        # recorded earlier in the night go out as recorded.
        problems = list(rep.problems)
        if rep.stage in report.INPUT_STAGES:
            problems.append(report.problem(rep.stage, "coverage_thin", rep.failure or "run failed"))
        report.send_failure_notice("evening", problems, None, expected_session=expected.isoformat(),
                                   stage=rep.stage)
    except Exception as exc:  # noqa: BLE001
        log.error("the failure notice could not be sent either: %s", exc)


# --------------------------------------------------------------- intraday ---
def snapshot_rows(client, symbols: list[str]) -> dict[str, dict]:
    """Price from IEX (real time on the free plan) and the consolidated
    partial-day bar from the delayed SIP feed, keyed by symbol."""
    from alpaca.data.enums import DataFeed
    from alpaca.data.requests import StockSnapshotRequest

    out: dict[str, dict] = {}
    if not symbols:
        return out
    live = client.get_stock_snapshot(StockSnapshotRequest(symbol_or_symbols=symbols, feed=DataFeed.IEX))
    delayed = client.get_stock_snapshot(StockSnapshotRequest(symbol_or_symbols=symbols, feed=DataFeed.DELAYED_SIP))
    for symbol in symbols:
        a, b = live.get(symbol), delayed.get(symbol)
        trade = getattr(a, "latest_trade", None) if a else None
        daily = getattr(b, "daily_bar", None) if b else None
        prev = getattr(b, "previous_daily_bar", None) if b else None
        out[symbol] = {
            "last": _num(getattr(trade, "price", None)),
            "open": _num(getattr(daily, "open", None)), "high": _num(getattr(daily, "high", None)),
            "low": _num(getattr(daily, "low", None)), "partial_volume": _num(getattr(daily, "volume", None)),
            "prev_close": _num(getattr(prev, "close", None)), "prev_volume": _num(getattr(prev, "volume", None)),
        }
    return out


def intraday_rows(data: dict, snaps: dict[str, dict]) -> list[dict]:
    rows = []
    watch = {row["ticker"]: row for row in (data.get("watchlist") or {}).get("top", [])}
    bursts = {b["ticker"]: b for b in data.get("bursts", [])}
    for ticker in list(watch) + [t for t in data.get("trades", []) if t not in watch]:
        snap = snaps.get(ticker) or {}
        src = watch.get(ticker) or bursts.get(ticker) or {}
        p = src.get("plan") or {}
        # the level the snapshot is read against: an anticipation name's
        # trigger, and for a burst the day-2 line it was before the ticket's
        # limit became a narrower price of its own (older records carry it
        # only as ``entry_high``)
        level = p.get("trigger") if ticker in watch else (p.get("day2_spent_above") or p.get("entry_high"))
        last, prev_close = snap.get("last"), snap.get("prev_close")
        pv, prev_v = snap.get("partial_volume"), snap.get("prev_volume")
        pct = round(100 * (last / prev_close - 1), 2) if last and prev_close else None
        if pv is not None and prev_v:
            volume_state = "confirmed" if pv > prev_v else "not_yet"
        else:
            volume_state = "unknown"
        rows.append({"ticker": ticker, "kind": "anticipation" if ticker in watch else "burst",
                     "last": last, "prev_close": prev_close, "pct_from_prev_close": pct,
                     "level": level, "above_level": bool(last and level and last >= level),
                     "partial_volume": pv, "prev_volume": prev_v, "volume_state": volume_state})
    return rows


def run_intraday(*, docs: Path = DOCS_DIR, now: datetime | None = None, client=None) -> RunReport:
    rep = RunReport()
    rep.stage = "preflight"
    now = now or datetime.now(timezone.utc)
    if not sessions.is_session(sessions.market_time(now).date()):
        rep.calendar_outcome = sessions.run_decision(now, None)
        rep.skipped = "no_session"
        log.info("calendar outcome: %s; no snapshots or email", json.dumps(rep.calendar_outcome, sort_keys=True))
        return rep
    preflight("intraday", dry_run=False)
    data = load_previous(docs)
    if not data:
        rep.fail(RuntimeError("docs/data.json is missing: nothing to check"))
        return rep
    try:
        rep.stage = "snapshots"
        client = client or market_data.get_clients()
        symbols = [r["ticker"] for r in (data.get("watchlist") or {}).get("top", [])] + \
                  [t for t in data.get("trades", [])]
        symbols = list(dict.fromkeys(symbols))
        rows = intraday_rows(data, snapshot_rows(client, symbols))
        live = {"as_of": (now or datetime.now(timezone.utc)).isoformat(), "session": data.get("run", {}).get("session"),
                "rows": rows}
        (docs / LIVE_FILE).write_text(json.dumps(live, indent=1))
        rep.published = True
        rep.stage = "email"
        confirmed = [r for r in rows if r["above_level"] and r["volume_state"] == "confirmed"]
        if confirmed and delivery_enabled():
            body = "".join(f"<p><b>{report.esc(r['ticker'])}</b> {report.esc(r['pct_from_prev_close'])}% "
                           f"above its level {report.esc(r['level'])} on volume already past yesterday's.</p>"
                           for r in confirmed)
            report.deliver(f"Breakout in progress — {', '.join(r['ticker'] for r in confirmed)}", body)
        return rep
    except Exception as exc:  # noqa: BLE001
        rep.fail(exc)
        return rep


# ------------------------------------------------------------------- main ---
def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    p = argparse.ArgumentParser(description="SpicyStock: the evening run or the intraday check")
    p.add_argument("run_type", choices=MODES)
    p.add_argument("--dry-run", action="store_true", help="mail nothing (the record is still written)")
    p.add_argument("--tickers", help="comma-separated symbols instead of the directory (smoke tests)")
    args = p.parse_args(argv)
    tickers = [t.strip().upper() for t in args.tickers.split(",") if t.strip()] if args.tickers else None
    try:
        rep = run_evening(dry_run=args.dry_run, tickers=tickers) if args.run_type == "evening" \
            else run_intraday()
    except PreflightError as exc:
        log.error("%s", exc)
        return EXIT_FAILED
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            out.write(f"published={str(rep.published).lower()}\noutcome={rep.status}\n")
            if args.run_type == "evening" and rep.input_diagnostic["status"] != "not_attempted":
                out.write(f"input_diagnostics={rep.input_diagnostic['path'] or ''}\n"
                          f"input_diagnostic_status={rep.input_diagnostic['status']}\n")
            if args.run_type == "evening":
                if rep.quality_ledger['status'] != 'not_attempted':
                    out.write(f"quality_ledger_status={rep.quality_ledger['status']}\n")
    code = rep.exit_code()
    log.info("exit %d (%s)", code, rep.status)
    return code


if __name__ == "__main__":
    sys.exit(main())
