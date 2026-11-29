"""A second-source check of each ticket's signal-day bar (``run.cross_check``).

The night's bars are Alpaca's consolidated ``sip`` feed. For every ticket the
record publishes (at most ``MAX_NAMES``), this asks the same provider's
``iex`` feed for the signal session and the one before it, and reads two
things from the two bars.

**What blocks a ticket** (``BLOCK_RULE = "sip_contradiction"``, version 2,
the owner's decision of 29 November 2026): the iex bar contradicts the sip
bar. The consolidated tape carries every trade IEX prints, so no iex price
can lie outside the sip bar's high-low range and the iex volume cannot exceed
the whole tape's; either one means a feed is wrong (``contradictions()``).
Only that blocks the ticket in ``orders.json``.

**What is recorded and blocks nothing** (``flags``): each of the open, high,
low and close more than ``PRICE_PCT`` from the sip price, and the volume
reading more than ``VOLUME_PCT`` apart. IEX is one exchange: its volume is
that venue's share of the tape, so under ``VOLUME_BASIS =
"ratio_to_prior_session"`` each feed's signal-day volume is read against its
own previous session and the two ratios are compared (``"absolute"``, the
literal comparison, is kept as one constant). One venue's prices and its
share of the day's volume differ from the tape's as a matter of course: on 25
and 27 November 2026, 77 of 86 candidate readings differed past one of these
tolerances, which is why version 1, where any difference blocked, is retired.

Every row that is read keeps both bars (``bars``: ``{"sip": [...], "iex":
[...]}``, each the five values and the previous session's volume in
``BAR_KEYS`` order, as the provider gave them) beside the differences,
the flags and the contradictions, so the validator re-derives all three from
the bars exactly. A ticket IEX has no bar for, a bar with a value that is not
a finite positive number, or a previous session either feed does not carry
(the XNYS session before the signal, the same in both), is ``unknown``, which
is never a pass. It reads the provider and decides nothing about the night:
the record's own bars, plans and tickets do not move. The IEX request is one
batch, retried once on failure as every bars request is.

A record made under version 1 (``rules.cross_check.version`` 1, every
publication through 27 November 2026) is read and held under version 1's own
rule (``row_fault()``): there a difference past either tolerance failed the
ticket. Nothing published is rewritten.
"""
from __future__ import annotations

import math
from datetime import date
from typing import Any

VERSION = 2
#: the versions this code can read: version 1's rule is kept to read the records made under it
VERSIONS = (1, 2)
FEED = "iex"
#: (owner's decision, 19 November 2026) a price more than this far from the sip price fails the ticket
PRICE_PCT = 0.5
#: (owner's decision) a volume reading more than this far from the sip one fails the ticket
VOLUME_PCT = 10.0
VOLUME_BASES = ("ratio_to_prior_session", "absolute")
#: (P) see the module docstring: IEX's volume is one venue's, so the ratios are compared
VOLUME_BASIS = "ratio_to_prior_session"
MAX_NAMES = 20
#: the lookback asked of the iex feed, in sessions: the signal day and the one before it
LOOKBACK_DAYS = 10
#: (owner's decision, 29 November 2026) what blocks a ticket: the iex bar contradicts the sip bar. Version 1's
#: rule, ``tolerance``, failed a ticket on any difference past ``PRICE_PCT`` or ``VOLUME_PCT``.
TOLERANCE, SIP_CONTRADICTION = "tolerance", "sip_contradiction"
BLOCK_RULE = SIP_CONTRADICTION
BLOCK_RULES = {1: TOLERANCE, 2: SIP_CONTRADICTION}
PRICES = ("Open", "High", "Low", "Close")
FIELDS = ("open", "high", "low", "close", "volume")
#: one bar as a row keeps it, a list in this order: the five values and the previous session's volume. A list,
#: not an object, so the candidate checks' eighty rows at their widest still fit their byte bound.
BAR_KEYS = (*FIELDS, "prior_volume")
PASS, FAIL, UNKNOWN = "pass", "fail", "unknown"
RESULTS = (PASS, FAIL, UNKNOWN)
#: a version-2 row's keys beside ``stage`` and ``ticker``
ROW_FIELDS = ("result", "reason", "differences", "flags", "contradictions", "bars")
RULES = {"cross_check.version": VERSION, "cross_check.feed": FEED, "cross_check.price_pct": PRICE_PCT,
         "cross_check.volume_pct": VOLUME_PCT, "cross_check.volume_basis": VOLUME_BASIS,
         "cross_check.max_names": MAX_NAMES, "cross_check.block_rule": BLOCK_RULE}


def _pct(a: float, b: float) -> float | None:
    """The difference as a percentage of ``b``, unrounded: compared and stored exactly."""
    return None if b == 0 else abs(a - b) / abs(b) * 100


def _finite(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _two(frame, session: date):
    """The signal session's bar, the volume of the row before it and that row's date, as plain
    numbers, or None when the frame has no signal-session row with one before it."""
    if frame is None or len(frame) == 0:
        return None
    dates = [d.date() if hasattr(d, "date") else d for d in frame.index]
    if session not in dates:
        return None
    i = dates.index(session)
    if i == 0:
        return None
    row, prev = frame.iloc[i], frame.iloc[i - 1]
    try:
        today = {k: float(row[k]) for k in (*PRICES, "Volume")}
        return today, float(prev["Volume"]), dates[i - 1]
    except (KeyError, TypeError, ValueError):
        return None


def judge(diffs: dict, price_pct: float, volume_pct: float) -> list[str]:
    """The fields over their tolerance; a difference that is not a finite number is over it. Version 1 failed a
    ticket on any of them; version 2 records them as ``flags`` and blocks nothing on them."""
    over = [k for k in ("open", "high", "low", "close") if not _finite(diffs.get(k)) or diffs[k] > price_pct]
    if not _finite(diffs.get("volume")) or diffs["volume"] > volume_pct:
        over.append("volume")
    return over


def unknown(reason: str) -> dict:
    """A version-2 row that could not be read: no bars, no differences, no flags, no contradictions."""
    return {"result": UNKNOWN, "reason": reason, "differences": None, "flags": None, "contradictions": None,
            "bars": None}


def differences(sip_bar: dict, iex_bar: dict, basis: str = VOLUME_BASIS) -> dict:
    """Each field's difference as a percentage of the sip value, unrounded; the volume on ``basis``: each feed's
    signal-day volume against its own previous session, or the two volumes themselves."""
    diffs: dict[str, Any] = {k: _pct(iex_bar[k], sip_bar[k]) for k in ("open", "high", "low", "close")}
    if basis == "absolute":
        diffs["volume"] = _pct(iex_bar["volume"], sip_bar["volume"])
    else:
        diffs["volume"] = _pct(iex_bar["volume"] / iex_bar["prior_volume"],
                               sip_bar["volume"] / sip_bar["prior_volume"])
    return diffs


def contradictions(sip_bar: dict, iex_bar: dict) -> list[str]:
    """Where the iex bar contradicts the sip bar: an iex price above the sip high or below the sip low, and an
    iex volume above the sip volume. The tape carries every trade IEX prints, so either is a feed that is wrong.
    Compared exactly, as the provider gave them."""
    high, low = sip_bar["high"], sip_bar["low"]
    out = [k for k in ("open", "high", "low", "close") if iex_bar[k] > high or iex_bar[k] < low]
    if iex_bar["volume"] > sip_bar["volume"]:
        out.append("volume")
    return out


def reason_of(contra: list[str], flags: list[str]) -> str | None:
    if contra:
        return "contradicts the sip bar: " + ", ".join(contra)
    if flags:
        return "differs past the tolerance (a flag, no block): " + ", ".join(flags)
    return None


def _bar(today: dict, prior: float) -> dict:
    return {"open": today["Open"], "high": today["High"], "low": today["Low"], "close": today["Close"],
            "volume": today["Volume"], "prior_volume": prior if _finite(prior) and prior > 0 else None}


def kept(bar: dict) -> list:
    """A bar as a row keeps it: its values in ``BAR_KEYS`` order."""
    return [bar[k] for k in BAR_KEYS]


def bar_of(values) -> dict | None:
    """A kept bar read back into its named values; None when it is not a list of ``BAR_KEYS``' length."""
    if not isinstance(values, list) or len(values) != len(BAR_KEYS):
        return None
    return dict(zip(BAR_KEYS, values))


def compare(sip, iex, session: date, basis: str = VOLUME_BASIS) -> dict:
    """One ticket's comparison of the two feeds' signal-day bars (version 2): the bars kept, the differences and
    their flags recorded, and the result ``fail`` only where the iex bar contradicts the sip bar."""
    a, b = _two(sip, session), _two(iex, session)
    if a is None or b is None:
        return unknown("no_sip_bar" if a is None else "no_iex_bar")
    (s, s_prior, s_date), (x, x_prior, x_date) = a, b
    if not all(_finite(v) and v > 0 for v in (*s.values(), *x.values())):
        return unknown("bar_not_finite")
    if basis != "absolute":
        from src import sessions
        if s_date != x_date or s_date != sessions.previous_session(session):
            return unknown("no_prior_session")
        if not (_finite(s_prior) and _finite(x_prior)) or s_prior <= 0 or x_prior <= 0:
            return unknown("no_prior_volume")
    sip_bar, iex_bar = _bar(s, s_prior), _bar(x, x_prior)
    diffs = differences(sip_bar, iex_bar, basis)
    flags = judge(diffs, PRICE_PCT, VOLUME_PCT)
    contra = contradictions(sip_bar, iex_bar)
    return {"result": FAIL if contra else PASS, "reason": reason_of(contra, flags), "differences": diffs,
            "flags": flags, "contradictions": contra, "bars": {"sip": kept(sip_bar), "iex": kept(iex_bar)}}


def collect(client, tickets: list[dict], frames: dict, session: date, *, fetch=None) -> dict:
    """The night's cross-check. ``fetch(client, symbols, session)`` returns
    the iex frames by symbol; None asks the provider through ``market_data``."""
    block: dict[str, Any] = {"version": VERSION, "feed": FEED, "session": session.isoformat(),
                             "price_pct": PRICE_PCT, "volume_pct": VOLUME_PCT, "volume_basis": VOLUME_BASIS,
                             "block_rule": BLOCK_RULE, "rows": [], "status": "not_applicable"}
    names = [t for t in tickets][:MAX_NAMES]
    if names:
        try:
            iex = (fetch or _fetch)(client, sorted({t["ticker"] for t in names}), session)
            error = None
        except Exception as exc:  # noqa: BLE001 -- the provider's failure is every row unknown, never the night's
            iex, error = {}, type(exc).__name__
        for t in names:
            if error:
                row = unknown(f"iex_unavailable ({error})")
            else:
                row = compare(frames.get(t["ticker"]), iex.get(t["ticker"]), session)
            block["rows"].append({"stage": t["stage"], "ticker": t["ticker"], **row})
        for t in tickets[MAX_NAMES:]:
            block["rows"].append({"stage": t["stage"], "ticker": t["ticker"], **unknown("not_checked")})
    block["status"] = status_of(block["rows"])
    block["sentence"] = sentence(block)
    return block


def _fetch(client, symbols: list[str], session: date) -> dict:
    from alpaca.data.enums import DataFeed
    from src import market_data
    frames, _ = market_data.download_bars(client, symbols, session, LOOKBACK_DAYS, DataFeed.IEX)
    return frames


def status_of(rows: list[dict]) -> str:
    if not rows:
        return "not_applicable"
    return "fail" if any(r["result"] == FAIL for r in rows) else \
        "unknown" if any(r["result"] == UNKNOWN for r in rows) else "pass"


def sentence(block: dict) -> str:
    """The block's one sentence (version 2): what blocks, what is a flag, and each row by what it found."""
    rows = block["rows"]
    if not rows:
        return "No ticket to cross-check."
    basis = ("each feed's volume against its own previous session" if block["volume_basis"] != "absolute"
             else "the two volumes")
    head = (f"Each ticket's signal-day bar was read again from the {block['feed']} feed. A ticket is blocked only "
            "where the iex bar contradicts the sip bar: a price outside the sip bar's high-low range, or more "
            f"volume than its whole tape. A price more than {block['price_pct']:g}% off, or {basis} more than "
            f"{block['volume_pct']:g}% apart, is a flag and blocks nothing.")
    failed = [r for r in rows if r["result"] == FAIL]
    flagged = [r for r in rows if r["result"] == PASS and r.get("flags")]
    missed = [r for r in rows if r["result"] == UNKNOWN]
    tail = []
    if failed:
        tail.append("blocked: " + "; ".join(f"{r['ticker']} ({r['reason']})" for r in failed))
    if flagged:
        tail.append("flagged: " + "; ".join(f"{r['ticker']} ({', '.join(r['flags'])})" for r in flagged))
    if missed:
        tail.append("not checked: " + "; ".join(f"{r['ticker']} ({r['reason']})" for r in missed))
    agree = len(rows) - len(failed) - len(missed)
    return head + f" {agree} of {len(rows)} not contradicted" + ("; " + "; ".join(tail) if tail else "") + "."


def safe_collect(client, tickets: list[dict], frames: dict, session: date, **kwargs) -> dict:
    try:
        return collect(client, tickets, frames, session, **kwargs)
    except Exception:  # noqa: BLE001 -- the check never fails a night
        rows = [{"stage": t["stage"], "ticker": t["ticker"], **unknown("not_checked")} for t in tickets]
        block = {"version": VERSION, "feed": FEED, "session": session.isoformat(), "price_pct": PRICE_PCT,
                 "volume_pct": VOLUME_PCT, "volume_basis": VOLUME_BASIS, "block_rule": BLOCK_RULE, "rows": rows}
        block["status"] = status_of(rows)
        block["sentence"] = sentence(block)
        return block


def archived_version(archived) -> int | None:
    """The cross-check version a record's ``rules.cross_check`` archived; None when it is not one."""
    version = archived.get("version") if isinstance(archived, dict) else None
    return version if type(version) is int else None


def _bar_readable(bar, basis: str) -> bool:
    return (isinstance(bar, dict) and set(bar) == set(BAR_KEYS)
            and all(_finite(bar[k]) and bar[k] > 0 for k in FIELDS)
            and (bar["prior_volume"] is None and basis == "absolute"
                 or _finite(bar["prior_volume"]) and bar["prior_volume"] > 0))


def row_fault(row: dict, archived: dict) -> str | None:
    """What is wrong with one read row under the rules its record archived, or None: version 1's result and
    reason re-derived from its differences (``judge()``); version 2's differences, flags, contradictions, result
    and reason re-derived from the bars the row keeps. An unknown row carries nothing read. ``archived`` is the
    record's ``rules.cross_check``, its tolerances already held to numbers by the caller."""
    version = archived_version(archived)
    if version == 1:
        if row["result"] == UNKNOWN:              # version 1's validator, as it stood, read no unknown row
            return None
        diffs = row.get("differences")
        if not isinstance(diffs, dict) or not all(_finite(diffs.get(k)) for k in FIELDS):
            return "carries no finite differences"
        over = judge(diffs, archived["price_pct"], archived["volume_pct"])
        if (FAIL if over else PASS) != row["result"] or row.get("reason") != (("differ: " + ", ".join(over)) if over else None):
            return "is not what its differences give"
        return None
    if version != 2:
        return "is under a cross-check version this code does not know"
    if not set(ROW_FIELDS) <= set(row):
        return "does not carry a version-2 row's fields"
    if row["result"] == UNKNOWN:
        return None if (all(row[k] is None for k in ("differences", "flags", "contradictions", "bars"))
                        and isinstance(row["reason"], str)) else "an unknown row carries a reading or no reason"
    bars, basis = row["bars"], archived.get("volume_basis")
    if not (isinstance(bars, dict) and set(bars) == {"sip", "iex"}):
        return "carries no readable bars"
    sip, iex = bar_of(bars["sip"]), bar_of(bars["iex"])
    if not (_bar_readable(sip, basis) and _bar_readable(iex, basis)):
        return "carries no readable bars"
    try:
        diffs = differences(sip, iex, basis)
    except (TypeError, ZeroDivisionError):
        return "carries no readable bars"
    if row["differences"] != diffs:
        return "is not what its bars give: differences"
    flags = judge(diffs, archived["price_pct"], archived["volume_pct"])
    contra = contradictions(sip, iex)
    if row["flags"] != flags or row["contradictions"] != contra:
        return "is not what its bars give: flags or contradictions"
    if row["result"] != (FAIL if contra else PASS) or row["reason"] != reason_of(contra, flags):
        return "is not what its bars give: result or reason"
    return None


def faults(data: dict) -> list[str]:
    """``run.cross_check`` under the version its rules archived (``rules.cross_check``)."""
    archived = (data.get("rules") or {}).get("cross_check") if isinstance(data.get("rules"), dict) else None
    run = data.get("run") if isinstance(data.get("run"), dict) else {}
    block = run.get("cross_check")
    if archived is None:
        return [] if block is None else ["run.cross_check present under rules that do not write it"]
    if not isinstance(archived, dict):
        return ["rules.cross_check is not an object"]
    version = archived_version(archived)
    if version not in VERSIONS:
        return ["rules archive a cross-check version this code does not know"]
    if not isinstance(block, dict) or block.get("version") != version or type(block.get("version")) is not int:
        return ["run.cross_check is missing or not the version its rules archived"]
    rows = block.get("rows")
    if not isinstance(rows, list) or not all(isinstance(r, dict) and r.get("result") in RESULTS
                                             and isinstance(r.get("ticker"), str) for r in rows):
        return ["run.cross_check rows are not readable"]
    if not (_finite(archived.get("price_pct")) and _finite(archived.get("volume_pct"))):
        return ["rules.cross_check tolerances are not numbers"]
    out = []
    for r in rows:
        fault = row_fault(r, archived)
        if fault == "carries no finite differences":
            out.append(f"run.cross_check {r['ticker']}: a {r['result']} row carries no finite differences")
        elif fault == "is not what its differences give":
            out.append(f"run.cross_check {r['ticker']}: its result is not what its differences give")
        elif fault:
            out.append(f"run.cross_check {r['ticker']}: {fault}")
    if block.get("status") != status_of(rows):
        out.append("run.cross_check status is not its rows'")
    if (block.get("price_pct"), block.get("volume_pct"), block.get("volume_basis")) != \
            (archived.get("price_pct"), archived.get("volume_pct"), archived.get("volume_basis")):
        out.append("run.cross_check tolerances are not the rules it archived")
    if version >= 2 and not (block.get("block_rule") == archived.get("block_rule") == BLOCK_RULES[version]):
        out.append("run.cross_check block rule is not the rules it archived")
    if not isinstance(block.get("sentence"), str):
        out.append("run.cross_check sentence is not text")
    return out
