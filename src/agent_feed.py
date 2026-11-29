"""src.agent_feed -- the agent feed: one stable, versioned, archived handoff under ``docs/agent/``.

An outside agent reads one address and finds everything one publication says
about every candidate, whatever the market light:

* ``docs/agent/latest.json`` -- the newest publication's manifest, byte for byte;
* ``docs/agent/index.json`` -- the archive: every retained session and its manifest's SHA-256;
* ``docs/agent/sessions/<session>/manifest.json`` -- the bindings to ``data.json``,
  ``reader.json``, ``picks.json`` and ``orders.json``, and the bytes and SHA-256 of
  the files beside it (three, or two where bars.json is left out over its bound);
* ``.../feed.json`` -- the night (status, the five regime rules, the funnel) and
  one row for EVERY reaction candidate, every listed setup and every also-quiet
  coil: the signal bar, grades, the checklist marks, the admission, the funnel
  stage the record gave it, the reader's state, whether it is a published ticket,
  its levels, why it has no ticket, its event state, the per-name check rows the
  record carries, its evidence id, its bars and its links; plus the universe's
  changes since the previous retained feed and the breadth revisions;
* ``.../bars.json`` -- the last ``BARS_SESSIONS`` sessions of daily bars for every
  candidate that has them, on one shared date axis;
* ``.../universe.json`` -- the membership this run selected from.

Nothing here is a new decision. Every stage, grade, admission, reader state
and breadth revision is copied from the record; a ticket is a ticket only where
the record published one; research levels for a row with no recorded plan are
``brief.derived_plan()``'s, labelled, and never an order. A ticket row is the
record's publication, not permission to enter: it carries ``orders.json``'s own
status and reasons for it when that file is bound to the same record, and says
``not_bound`` otherwise. The feed's ``mode`` is ``orders.json``'s when that file
is bound to the same record and ``paper`` otherwise (only the go-live gate can
make ``orders.json`` live), and the feed carries no order field of its own.

The record gains no field and no rule from this module, so ``rules_version``
does not move. No clock and no network: every instant is the record's. It
writes under ``docs/agent/`` and nowhere else.

Module level imports are the standard library and standard-library-only
siblings, so the publication gate (``tools/publish_dashboard.py``) can import
this file and run ``check()``. ``build_feed()`` imports ``src.plan``,
``src.event_risk`` and ``src.admission`` lazily, and ``retained_rows()``
``src.provenance``.

    python -m src.agent_feed --docs docs            # build offline from committed files a session the archive lacks
    python -m src.agent_feed --docs docs --check    # hold the installed feed to its derivation

An offline build never replaces a session the archive already holds: the evening
that published it wrote it with the run's membership and frames, which committed
files cannot give again. It repairs nothing either: it reads no entry again,
admits, evicts and removes nothing, and leaves every other index entry and
session directory exactly as stored.

The evening repairs the archive where its own files can show what it should be,
and removes a session only when retention lets it go. Each derived night every
session's directory is read again (``session_state()``): one that holds
(``session_entry()``, strictly) gets its index entry from its own directory; one
that does not hold keeps its stored entry and its directory untouched, and the
gate names it until a person acts; one whose manifest another version wrote keeps
its stored entry and is never judged by this code's rules. A session directory
the index does not own is admitted again where it holds, for retention to keep or
let go, and is left on disk, named by the gate, where it does not. No session is
ever dropped or deleted because a check failed. An ``index.json`` this code
cannot read is set aside beside itself and rebuilt from the session manifests
that hold. The set-aside file is kept as evidence, named in the run log and in
``latest.json``.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import shutil
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import brief, freshness, schema_check, scorecard_reading  # noqa: E402  (stdlib only: the gate imports this)
from src import orders as handoff  # noqa: E402  (stdlib only too: orders.json's own version rule)

log = logging.getLogger("spicystock.agent_feed")

VERSION = 1
SCHEMA = "spicystock-agent-feed-v1"
DIR = "agent"
LATEST_FILE = "latest.json"
INDEX_FILE = "index.json"
SESSIONS_DIR = "sessions"
MANIFEST_FILE = "manifest.json"
FEED_FILE = "feed.json"
BARS_FILE = "bars.json"
UNIVERSE_FILE = "universe.json"
#: the three data files a session's manifest names, by role, in the order they are installed
ROLE_FILES = {"feed": FEED_FILE, "bars": BARS_FILE, "universe": UNIVERSE_FILE}
DATA_FILE = "data.json"
READER_FILE = "reader.json"
PICKS_FILE = "picks.json"
ORDERS_FILE = "orders.json"
ORDERS_MORNING_FILE = "orders-morning.json"
EVIDENCE_DIR = "evidence"
#: the staging directory's prefix under docs/agent; removed when the install returns
STAGING_PREFIX = ".feed-"
SCHEMA_FILE = ROOT / "docs" / "operations" / "agent-feed-schema.json"

#: "60 days of bars": the last 60 trading sessions a candidate's frame holds, fewer when it is shorter
BARS_SESSIONS = 60
BAR_COLUMNS = ("o", "h", "l", "c", "v")
#: ``pipeline.series_of()`` rounds a bar to four decimals; tests/test_agent_feed.py holds the two equal
BAR_DECIMALS = 4

#: the archive: at most this many sessions and this many bytes; past either the oldest session gives way
SESSIONS_MAX = 30
ARCHIVE_MAX_BYTES = 96 * 1024 * 1024
FEED_MAX_BYTES = 16 * 1024 * 1024
BARS_MAX_BYTES = 16 * 1024 * 1024
UNIVERSE_MAX_BYTES = 1024 * 1024
MANIFEST_MAX_BYTES = 64 * 1024
INDEX_MAX_BYTES = 64 * 1024
#: the read bound for learning which version wrote a session's manifest: another version's own bound is not this
#: code's to apply, so this is only a guard against reading a file without one
VERSION_READ_MAX_BYTES = 1024 * 1024
#: a stored index entry is carried forward as stored only within this size: past it, or where this code cannot
#: encode it, it is reduced to the manifest hash it names
ENTRY_MAX_BYTES = 1024
#: one candidate row in its encoding; past it the row's joined check rows are left out by name
ROW_MAX_BYTES = 16 * 1024
MAX_SOURCE_BYTES = brief.MAX_SOURCE_BYTES
MAX_COMPANION_BYTES = 48 * 1024 * 1024      # reader.json, picks.json and orders.json are hashed, orders.json's mode read
ROLE_MAX_BYTES = {"feed": FEED_MAX_BYTES, "bars": BARS_MAX_BYTES, "universe": UNIVERSE_MAX_BYTES}

#: the feed's ``mode`` is ``orders.json``'s when that file is bound to the same record, else ``paper``
PAPER = "paper"
MODES = (PAPER, "live")
DERIVED, UNAVAILABLE = "derived", "unavailable"
#: what the feed says of ``orders.json``: bound to this record, or not (absent, unreadable, another record's); a
#: ticket row orders.json bound to this record does not list is ``not_listed``
ORDERS_BOUND, ORDERS_NOT_BOUND, ORDERS_NOT_LISTED = "bound", "not_bound", "not_listed"
#: the scope orders.json files a reason for the whole night under (``orders.build()``'s ``reasons``)
NIGHT_SCOPE = "night"
#: an index.json this code cannot read is set aside beside itself under this suffix and its SHA-256's first 12 hex;
#: such a file is evidence, kept and named, never a fault while the index reads
UNREADABLE_SUFFIX = ".unreadable-"
SET_ASIDE_HEX = 12
#: how an archived session's directory stands by this code's rules (``session_state()``): it holds; its manifest
#: was written under a version this code does not write, so it is kept as stored and not judged; or it does not
#: hold, and stays on disk and in the index as stored until a person acts
HOLDS, OTHER_VERSION, NOT_HOLDING = "holds", "other_version", "not_holding"

#: a block's own sentence, copied bounded as the brief copies it
SENTENCE_MAX = 1400
#: an evidence object's name: a SHA-256 in lowercase hex (``provenance.OBJECT_FILE``)
NAME_LENGTH = 64

SESSION = re.compile(r"\d{4}-\d{2}-\d{2}\Z")
SET_ASIDE = re.compile(re.escape(f"{INDEX_FILE}{UNREADABLE_SUFFIX}") + f"([0-9a-f]{{{SET_ASIDE_HEX}}})\\Z")
HEX = re.compile(r"[0-9a-f]{64}\Z")
HEX_RUN = re.compile(rb"[0-9a-f]{64,}")
TICKER = re.compile(r"[A-Z0-9][A-Z0-9.-]{0,15}\Z")
OBJECT_JSON = re.compile(r"([0-9a-f]{64})\.json\.gz\Z")
#: the one property the secret scan's words match in the record's check rows: an SEC accession number, which is
#: digits and hyphens (data.json carries it under no allowlist); any other such name keeps a check row out
ACCESSION_NAMES = ("accession", "from_accession")
ACCESSION = re.compile(r"\d{10}-\d{2}-\d{6}\Z")

#: where a ticker's bars came from, in the order the sources are asked
RECORD_SERIES, RUN_FRAMES, RETAINED_FRAME = "record_series", "run_frames", "retained_source_frame"
BAR_SOURCES = (RECORD_SERIES, RUN_FRAMES, RETAINED_FRAME)
NO_FRAME, NOT_AT_SESSION, BARS_OMITTED = "no_frame", "not_at_session", "bars_file_over_its_bound"

#: the record's per-name check blocks, joined to a row by (stage, ticker): the block's name and its path
CHECK_BLOCKS = (("sec_flags", ("run", "sec_flags")), ("earnings", ("run", "earnings")),
                ("cross_check", ("run", "cross_check")), ("candidate_checks", ("candidate_checks",)))
CHECK_NAMES = tuple(name for name, _ in CHECK_BLOCKS)
#: the stage words a check block may file a row of each list under, the first the record's own
CHECK_STAGES = {"reaction": ("burst", "reaction"), "setting_up": ("anticipation", "setting_up"),
                "also_quiet": ("anticipation", "also_quiet")}
LISTS = ("reaction", "setting_up", "also_quiet")
NOT_CARRIED = "not_carried"

# universe changes
COMPARED, COMPARED_ACROSS_GAP = "compared", "compared_across_gap"
#: compared against an earlier session where the record names no previous session to say whether it is the one before
COMPARED_PREVIOUS_UNKNOWN = "compared_previous_session_unknown"
NO_PREVIOUS_FEED, NOT_RETAINED = "no_previous_feed", "previous_membership_not_retained"
#: earlier sessions are archived and none was read as the base: each does not hold or was written under another
#: version, so this code did not read its membership (it may well carry one)
NOT_READ = "previous_sessions_not_read"
NOT_COMPARABLE, NOT_SUPPLIED = "not_comparable", "membership_not_supplied"
MEMBERSHIP_RETAINED, MEMBERSHIP_MISMATCH = "retained", "membership_identity_mismatch"
#: the statuses under which ``added`` and ``removed`` are a difference of two retained memberships
DIFFERENCE_STATUSES = (COMPARED, COMPARED_ACROSS_GAP, COMPARED_PREVIOUS_UNKNOWN)
CHANGE_STATUSES = (*DIFFERENCE_STATUSES, NO_PREVIOUS_FEED, NOT_RETAINED, NOT_READ, NOT_COMPARABLE, NOT_SUPPLIED,
                   MEMBERSHIP_MISMATCH)
MEMBERSHIP_STATUSES = (MEMBERSHIP_RETAINED, NOT_SUPPLIED, MEMBERSHIP_MISMATCH)
MEMBERSHIP_MEANING = {MEMBERSHIP_RETAINED: "symbols is the membership this run selected from",
                      NOT_SUPPLIED: "the feed was built without the run's membership (an offline build)",
                      MEMBERSHIP_MISMATCH: "the membership supplied was not the record's own"}
#: the selection family a ``run.universe.source_kind`` belongs to; two nights of different families are not compared
SELECTION_FAMILY = {"directory_live": "directory", "directory_cache": "directory", "seed": "seed",
                    "explicit": "explicit"}
BREADTH_COPIED, BREADTH_NOT_RECORDED = "copied", "not_recorded"
#: the slim row's levels: brief.levels()'s own fields, the ones brief.compact() prints, and the setting-up
#: ticket's gap check; the full level set of a ticket is in orders.json and of an admitted name in brief.json
LEVEL_FIELDS = ("source", "trigger", "limit", "stop", "stop_basis", "day2_line", "skip_if_open_below",
                "gap_check_above", "planned_entry", "sell_half", "risk_per_share_at_limit", "shares", "cost",
                "plan_rule_eligible", "refusal", "withheld")
LEVELS_TICKET, LEVELS_RESEARCH = "ticket", "research"
#: a derived row carries no size: the record planned no position for the name, so a share count or a cost for it
#: would be a counterfactual size
DERIVED_DROPPED = ("shares", "cost")
#: the four levels the gate holds to the record's plan on every `record` row, and to the bound orders.json ticket
#: on every ticket row
HELD_LEVELS = ("trigger", "limit", "stop", "shares")
ACCOUNT_FIELDS = ("equity", "risk_pct", "max_position_pct", "max_open_positions")
#: the manifest's fields copied from the record, by where the record carries each
MANIFEST_COPIED = (("expected_session", ("run", "expected_session")),
                   ("applicable_session", ("run", "timing", "applicable_session")),
                   ("published_at", ("run", "published_at")), ("run_id", ("run", "run_id")),
                   ("rules_version", ("app", "rules_version")))
#: a freshness block's facts, without this code's own words (its rule, its version, the reasons under `unknown`)
FRESHNESS_DATA = ("covers_through", *freshness.EXPECTED_FIELDS, "timezone", "policy")
#: the event registry's own facts the gate holds: data, never a sentence
REGISTRY_DATA = ("coverage", "reviewed_on")
#: the schema and the guide as Pages serves them: addresses that return the file itself
GUIDE_FILES = ("operations/agent-feed-schema.json", "operations/agent-feed.md")
EVENT_REGISTRY_MEANING = ("a row's `event` reads this manual registry of known events and nothing else: "
                          "`blocked: false` (`not_in_registry`) means only that the name is not on the list, "
                          "never that the name is clear")

SETUP_MEASURED = ("close", "pct_change_today", "adr20_pct", "range_pct_today", "tight_limit_pct", "tight_n", "ttt",
                  "tt", "quiet_days", "range_recent_pct", "range_base_pct", "compress", "volume_ratio", "vol_dry",
                  "breakdowns", "up_run", "close_avg", "extension", "ti65", "dt", "mdt")
SETUP_BOX = ("high", "low", "sessions", "start", "end", "spread", "spread_limit")
ENTRY_WINDOW = ("timezone", "opens_at", "cutoff_at", "prepare_by", "closes_at", "shortened")
#: the breadth-revision fields the gate holds to the record: data, never this code's own sentences
BREADTH_DATA = ("status", "fields", "previous_session", "compared", "not_compared", "differ_count", "differ",
                "differ_complete", "sentence")

#: The first thing feed.json says. Fixed text.
READ_FIRST = (
    "This is SpicyStock's agent feed: one evening publication's model output for every candidate, whatever the "
    "market light. Every row is derived from that publication's record; a row's bars are the record's own series "
    "where it carries one and the evening run's own fetched frames otherwise.",
    "Start at latest.json. It names this file, bars.json and universe.json with the bytes and SHA-256 of each, and "
    "the SHA-256 of the data.json, reader.json, picks.json and orders.json they belong to. Verify each file against "
    "the manifest before using it, and fetch again when a hash does not match: a newer publication may have landed.",
    "`ticket` is true only where the record published a model ticket for the row. That is the record's "
    "publication, not permission to enter: only orders.json and orders-morning.json say whether a ticket may be "
    "entered. Each ticket row carries orders.json's own status and reasons for it under `orders`, with the night's "
    "verdict beside them, or `not_bound` where no orders.json bound to this record exists. A row's `status` is its "
    "ticket's own check: a night orders.json does not allow (`night_trade_allowed` false) cancels every ticket, "
    "whatever its status. Where `night.orders.earlier_version` is not null, orders.json was written under an "
    "earlier version of the handoff, and the handoff cancels every ticket of it, whatever a row says. Every other "
    "row is research only: its levels are reference arithmetic, and SpicyStock offers no order for it.",
    "A ticket row repeats its plan's prices and share count. The order's type, time in force, one-triggers-the-"
    "other protective stop and validity window are in orders.json alone.",
    "`mode` is orders.json's own when that file is bound to the same record, and `paper` otherwise; only the "
    "go-live gate can make orders.json live. The feed adds no order field and decides nothing; the owner decides "
    "and places every order.",
    "Freshness is the reader's own computation with its own clock: apply the manifest's `freshness.rule`, worded "
    "in the manifest's own field names, to `freshness.expected`. The files carry no clock.",
)
#: What the feed does not establish. Fixed, timeless text.
LIMITS = (
    "Every stage, grade, admission, reader state and breadth revision is copied from the record. The feed "
    "re-decides nothing and adds no gate.",
    "No price here is a live quote. Bars are one provider's daily bars as the evening run read them; a session's "
    "volume can be revised afterwards.",
    "Research levels are never tickets: for a reaction row with no recorded plan they are the record's own plan "
    "rule over the row's bar at the archived model account, with no share count and no cost (the record sized no "
    "position for it), for a setting-up row the record's own plan, for an also-quiet row the trigger and stop the "
    "record measured.",
    "A per-name check that is null was not run for that name. Null is never clear. A row's `event` that is null "
    "was not read: the record archives no event registry, or it could not be read for the row.",
    "A row's `event` reads the record's manual registry of known events and nothing else. `blocked: false` "
    "(`not_in_registry`) means only that the name is not on that list: live news and other corporate events have "
    "not been cleared for any row. `night.event_registry` states the registry's coverage, its review date, its "
    "own note and the record's sentence for a name that is not on it.",
    "The page link shows whatever record is live when it is opened, not this session's.",
    "Universe changes are the set difference between two retained membership lists and say nothing of why a "
    "name entered or left. A status other than `compared` says what the difference could not be read against.",
    "Breadth revisions cover the sessions whose first-published figures the record carries; `not_compared` counts "
    "the rest. Whether a revision would have changed a night's light is not computed.",
    "The model record establishes no edge, and nothing in this feed is evidence of one.",
)
#: brief.py's blocks are copied whole; where one of their sentences names a brief field, this is the feed's
FIELD_MAP = {"identity.canonical.sha256": "source.data_sha256 (every file of the feed)",
             "service.expected": "night.service.expected, and the manifest's freshness.expected",
             "service.freshness_rule": "night.service.freshness_rule, and the manifest's freshness.rule",
             "identity.entry_window": "night.entry_window"}
#: ``freshness.RULE`` names brief.json's fields; the manifest's copy names the manifest's own (and feed.json's
#: ``night.entry_window``), each replacement applied in this order (tests hold every one to occur in the rule)
RULE_NAMES = (("`service.expected.unknown`", "`freshness.expected.unknown`"),
              ("`service.expected`", "`freshness.expected`"),
              ("`identity.canonical.sha256`", "`source.data_sha256`"),
              ("`identity.entry_window.opens_at`", "feed.json's `night.entry_window.opens_at`"),
              ("fetch the file again", "fetch latest.json again"),
              ("If this is still the newest file the site serves",
               "If this is still the latest.json the site serves"),
              ("every ticket in this file is expired", "every ticket in the feed.json it names is expired"))
CHECKLIST_MARKS ="letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured)"
NAME_CHECKS_NOTE = ("each block's own row for this name, joined by its stage and ticker and copied as recorded; "
                    "null: the block carries no row for this name, which is NOT CHECKED and never clear. A row "
                    "whose `name_checks` is null has no row in any block; a block the record does not carry is "
                    "absent from `night.name_checks`.")
LEVELS_NOTE = ("`levels.source` is `record` (the record's own plan), `derived` (brief.derived_plan(): the record's "
               "plan rule over the row's own bar, at the archived model account) or `record_row` (an also-quiet "
               "coil's measured trigger and stop). `levels_role` is `ticket` only for a published ticket; every "
               "other row's levels are `research`. A ticket row's levels repeat its plan's prices and shares; the "
               "order's type, time in force, protective stop and validity window are in orders.json alone. A "
               "`derived` row carries no `shares` and no `cost`: the record planned no position for the name. "
               "`plan_rule_eligible` is the plan rule's own answer over its stop and limit, never a ticket. "
               "`sell_half` is the plan's level from its `planned_entry`; the handoff measures that rule from the "
               "fill.")
ORDERS_NOTE = ("`orders` is orders.json's own status and reasons for a ticket row, copied when orders.json is bound "
               "to this record, with the night's verdict beside them: `night_trade_allowed` and `night_reasons`, its "
               "night-scope reason codes. A row's `status` is its ticket's own check; a night orders.json does not "
               "allow cancels every ticket, whatever its status (orders.entry_decisions()), and so does an "
               "orders.json written under an earlier version of the handoff (`night.orders.earlier_version`). "
               "`not_bound` where no "
               "orders.json bound to this record exists, `not_listed` where it is bound and lists no ticket for the "
               "row. Only orders.json and orders-morning.json say whether a ticket may be entered; `ticket` alone "
               "never does.")
PAGE_LINK_NOTE = "the page reads only the live record: this link shows whatever publication is current when opened"
NO_STAGE = "the record carries no funnel stage for this row"
ROW_CHECKS_OMITTED = "left out: the row was over its byte bound with its check rows"
ROW_CHECKS_NAMES = "left out: a property name the secret scan reads as a credential's name"
QUIET_REASON = "also quiet, not listed"
ORDERS_MORNING_NOTE = ("orders-morning.json as it stood when this feed was written: the morning check replaces it "
                       "afterwards, so this hash is not held to the committed file")


Refusal = brief.Refusal


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _hash(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _dict(value) -> dict:
    return value if isinstance(value, dict) else {}


def _list(value) -> list:
    return value if isinstance(value, list) else []


def _num(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def canonical(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def encode(value) -> bytes:
    """Every feed file: compact JSON, names sorted, one trailing newline."""
    return canonical(value) + b"\n"


def sealed(value: dict) -> dict:
    """``value`` with ``content_sha256``: the SHA-256 of its canonical JSON without that field."""
    body = {k: v for k, v in value.items() if k != "content_sha256"}
    return {**body, "content_sha256": _hash(canonical(body))}


def seal_holds(value) -> bool:
    return isinstance(value, dict) and sealed(value).get("content_sha256") == value.get("content_sha256")


def _decode(raw: bytes):
    def invalid(_):
        raise ValueError("nonfinite JSON")
    return json.loads(raw, parse_constant=invalid)


def _regular(path, maximum: int) -> bytes:
    """A bounded regular file, never through a link."""
    path = Path(path)
    _require(not path.is_symlink() and path.is_file(), f"{path.name} must be a regular file")
    with path.open("rb") as handle:
        raw = handle.read(maximum + 1)
    _require(0 < len(raw) <= maximum, f"{path.name} is not within {maximum} bytes")
    return raw


def _present(path) -> bool:
    path = Path(path)
    return path.exists() or path.is_symlink()


def _optional(path, maximum: int):
    return _regular(path, maximum) if _present(path) else None


def identity(symbols) -> str:
    """``universe.identity()``: a short, order-independent digest of a symbol list (tests hold the two equal)."""
    return hashlib.sha256("\n".join(sorted(symbols)).encode()).hexdigest()[:16]


def session_dir(session: str) -> str:
    return f"{SESSIONS_DIR}/{session}"


def _data_key(name, value) -> bool:
    """A property name that is data, not a field this code names, beside a value the secret scan cannot read as a
    credential: an SEC accession number under its own name (digits and hyphens, which the record publishes under
    no allowlist), or a ticker (this code never names a field in capitals) keying an object or an ISO date."""
    if name in ACCESSION_NAMES:
        return value is None or (isinstance(value, str) and bool(ACCESSION.match(value)))
    if isinstance(name, str) and TICKER.match(name) and name == name.upper():
        return isinstance(value, dict) or (isinstance(value, str) and bool(SESSION.match(value)))
    return False


def credential_names(value, found=None) -> list:
    """Every property name in ``value`` the secret scan reads as a credential's name (``brief.scanner_names()``'s
    words), but a data key beside a value the scan cannot read as one (``_data_key``)."""
    found = [] if found is None else found
    if isinstance(value, dict):
        for name, inner in value.items():
            if brief.scanner_names({name: None}) and not _data_key(name, inner) and str(name) not in found:
                found.append(str(name))
            credential_names(inner, found)
    elif isinstance(value, list):
        for inner in value:
            credential_names(inner, found)
    return found


# ---------------------------------------------------------------- the rows ---
def candidate_rows(data: dict):
    """(list, row) for every candidate the record carries, in the record's own order."""
    for row in _list(data.get("bursts")):
        yield "reaction", row
    watch = _dict(data.get("watchlist"))
    for row in _list(watch.get("top")):
        yield "setting_up", row
    for row in _list(watch.get("also_quiet")):
        yield "also_quiet", row


def tickers(data: dict) -> list:
    """Every candidate's ticker once, in the record's order: the names ``bars.json`` is asked for."""
    out = []
    for _, row in candidate_rows(data):
        ticker = _dict(row).get("ticker")
        if isinstance(ticker, str) and ticker not in out:
            out.append(ticker)
    return out


def _check_block(data: dict, path) -> object:
    block = data
    for part in path:
        block = _dict(block).get(part)
    return block


def _block_rows(block) -> list | None:
    """A check block's rows: its ``rows``, or the block itself when it is a list; None when it carries none."""
    if isinstance(block, dict):
        return block.get("rows") if isinstance(block.get("rows"), list) else []
    if isinstance(block, list):
        return block
    return None


def check_index(data: dict) -> dict:
    """{block: {(stage, ticker): row}} over the record's per-name check blocks; a block the record lacks is absent.
    The first row filed under one stage and ticker is the one joined."""
    out = {}
    for name, path in CHECK_BLOCKS:
        rows = _block_rows(_check_block(data, path))
        if rows is None:
            continue
        index = {}
        for row in rows:
            if isinstance(row, dict) and isinstance(row.get("stage"), str) and isinstance(row.get("ticker"), str):
                index.setdefault((row["stage"], row["ticker"]), row)
        out[name] = index
    return out


def joined_row(rows: dict, where: str, ticker):
    """The one row a block files for this name under the first of its list's stage words that it uses; else None."""
    for stage in CHECK_STAGES[where]:
        if (stage, ticker) in rows:
            return rows[(stage, ticker)]
    return None


def name_checks(index: dict, where: str, ticker) -> dict | None:
    """The row each check block carries for this name, verbatim; None when no block carries one. A row with a
    property name the secret scan would read as a credential's is left out by name."""
    found = {name: joined_row(rows, where, ticker) for name, rows in index.items()}
    if not any(row is not None for row in found.values()):
        return None
    out = {}
    for name in CHECK_NAMES:
        row = found.get(name)
        out[name] = ({"status": NOT_CARRIED, "reason": ROW_CHECKS_NAMES} if row is not None and credential_names(row)
                     else row)
    return out


def _night_checks(data: dict, index: dict) -> dict:
    """Each per-name check block the record carries, summarized; a block it does not carry is absent."""
    out = {}
    for name, path in CHECK_BLOCKS:
        if name not in index:
            continue
        block = _dict(_check_block(data, path))
        out[name] = {"version": block.get("version"), "status": block.get("status"), "rows": len(index[name]),
                     "sentence": brief._text(block.get("sentence"), SENTENCE_MAX)}
    return out


def _bars_summary(bars: dict | None, ticker) -> dict:
    if bars is None:
        return {"n": 0, "missing": BARS_OMITTED}
    entry = _dict(bars.get("tickers")).get(ticker)
    if not isinstance(entry, dict):
        return {"n": 0, "missing": _dict(_dict(bars.get("missing")).get(ticker)).get("reason", NO_FRAME)}
    dates = entry.get("dates") or bars["axis"][-entry["n"]:]
    return {"n": entry["n"], "first": dates[0], "last": dates[-1], "source": entry["source"]}


def bars_pointer(ticker) -> str:
    """The JSON pointer (RFC 6901) to a ticker's entry in ``bars.json``: ``~`` and ``/`` in the name escaped."""
    return "/tickers/" + str(ticker).replace("~", "~0").replace("/", "~1")


def _links(stage: str, ticker, bars: dict | None, chart=None) -> dict:
    out = {"page": brief._link(stage, ticker)}
    if bars is not None and ticker in _dict(bars.get("tickers")):
        out["bars"] = bars_pointer(ticker)
    if chart:
        out["reader_chart"] = f"{brief.SITE_URL}{EVIDENCE_DIR}/{chart}.png"
    return out


def _evidence(row: dict, plan) -> dict:
    out = {"evidence_id": _dict(row.get("evidence")).get("id")}
    ref = _dict(_dict(plan).get("evidence_ref"))
    if ref.get("plan_sha256"):
        out["plan_sha256"] = ref["plan_sha256"]
    return out


def _reader(row: dict) -> dict:
    """The reader's recorded state, without its sentences (brief.json carries those for the reviewed names)."""
    claude, sel = _dict(row.get("claude")), _dict(row.get("review_selection"))
    out = {"state": row.get("reader_coverage"), "selected": sel.get("selected"), "purpose": sel.get("purpose"),
           "blockers": sel.get("blockers")}
    if claude:
        out.update({"source": claude.get("source"), "grade": claude.get("grade"), "score": claude.get("score"),
                    "chart_seen": claude.get("chart_seen")})
    return {k: v for k, v in out.items() if v is not None}


def _bound(row: dict) -> dict:
    """The row within ``ROW_MAX_BYTES``: its joined check rows are named as left out before the row is refused."""
    checks = row.get("name_checks")
    if len(canonical(row)) > ROW_MAX_BYTES and isinstance(checks, dict):
        row["name_checks"] = {name: (None if value is None else {"status": NOT_CARRIED, "reason": ROW_CHECKS_OMITTED})
                              for name, value in checks.items()}
    if len(canonical(row)) > ROW_MAX_BYTES:
        raise Refusal(f"a candidate row is over its {ROW_MAX_BYTES}-byte bound")
    return row


def _context(data: dict, modules: dict, orders: dict) -> dict:
    """What every row is read against: brief.build()'s own preamble, off the record, and what ``orders.json``
    bound to it says (``read_orders()``)."""
    plan = modules["plan"]
    rules = _dict(_dict(data.get("rules")).get("pipeline"))
    breadth = _dict(data.get("breadth"))
    regime = _dict(breadth.get("regime"))
    yellow_size = _dict(_dict(breadth.get("rules")).get("size_multiplier")).get("yellow")
    recorded = _dict(data.get("account"))
    funnel = _dict(data.get("funnel"))
    return {
        "plan": plan, "modules": modules,
        "trade": list(rules.get("trade_grades") or []),
        "yellow": list(rules["yellow_grades"]) if isinstance(rules.get("yellow_grades"), list) else None,
        "multiplier": float(regime["size_multiplier"]) if _num(regime.get("size_multiplier")) else 1.0,
        "yellow_size": float(yellow_size) if _num(yellow_size) else None,
        "account": plan.Account(**{name: recorded.get(name, value)
                                   for name, value in plan.Account().to_dict().items()}),
        "mismatched": brief.plan_rules_match(data, plan),
        "labels": _dict(funnel.get("labels")),
        "stages": record_stages(data),
        "cuts": {(c.get("setup_kind") or "burst", c.get("ticker")): c
                 for c in _list(_dict(data.get("cash_budget")).get("cut")) if isinstance(c, dict)},
        "trades": [t for t in _list(data.get("trades")) if isinstance(t, str)],
        "checks": check_index(data),
        "orders": orders,
        "registry": _dict(_dict(data.get("rules")).get("event_risk")).get("registry"),
        "session": _dict(data.get("run")).get("session"),
    }


def record_stages(data: dict) -> dict:
    """{list: {ticker: stage}} off the record's funnel rows; an also-quiet coil has none."""
    funnel = _dict(data.get("funnel"))
    return {where: {r.get("ticker"): r.get("stage") for r in _list(_dict(funnel.get(block)).get("rows"))
                    if isinstance(r, dict)}
            for where, block in (("reaction", "reaction"), ("setting_up", "anticipation"))}


def _funnel(ctx: dict, where: str, ticker) -> dict:
    stage = ctx["stages"].get(where, {}).get(ticker)
    return {"stage": stage, "label": ctx["labels"].get(stage) if isinstance(stage, str) else None}


def _why(ticket: bool, funnel: dict, cut, recorded_plan: dict) -> tuple:
    """(reason, detail) a row has no ticket: the funnel's own label, and the record's own sentence where a
    recorded plan or a budget cut gives one. A ticket has neither."""
    if ticket:
        return None, None
    detail = brief._text(_dict(cut).get("reason") or recorded_plan.get("ticket_refusal") or recorded_plan.get("reason"))
    return funnel["label"] or NO_STAGE, detail


def slim_levels(levels: dict | None) -> dict | None:
    """``brief.levels()``'s output cut to ``LEVEL_FIELDS``: never its counterfactual sizes (``at_full_size``,
    ``at_yellow_size``), which are this code's arithmetic and not the plan's own share count. The trigger, limit and
    stop stay present (null) where brief.levels() keeps them so."""
    if levels is None:
        return None
    return {name: levels[name] for name in LEVEL_FIELDS if name in levels}


def _kept(out: dict) -> dict:
    """A row without its empty fields, but always with the three a reader asks for whether or not they are empty."""
    return {k: v for k, v in out.items() if v is not None or k in ("name_checks", "levels", "event")}


def reaction_ticket(row: dict, trades) -> bool:
    """A reaction row is a published ticket where the record's trades name it and it carries the plan."""
    return row.get("ticker") in trades and bool(_dict(row.get("plan")))


def ticket_orders(orders: dict, kind: str, ticker) -> dict:
    """What ``orders.json`` says of one ticket row: its own status and reasons for the row when it is bound to this
    record and lists it, ``not_listed`` when it is bound and does not, ``not_bound`` otherwise. A bound reading
    carries the night's verdict beside the ticket's own: ``trade_allowed`` false cancels every ticket, whatever
    the ticket's own status (``orders.entry_decisions()``)."""
    night = orders["night"]
    if night["status"] != ORDERS_BOUND:
        return {"status": ORDERS_NOT_BOUND}
    own = dict(orders["tickets"].get((kind, ticker)) or {"status": ORDERS_NOT_LISTED})
    return {**own, "night_trade_allowed": night["trade_allowed"],
            "night_reasons": [r["code"] for r in _list(night["reasons"]) if r["scope"] == NIGHT_SCOPE]}


def registry_event(ctx: dict, ticker) -> dict | None:
    """The record's archived event registry read for a name no plan of its own carries an event state for:
    ``event_risk.classify()`` at the record's session, in ``brief.event_state()``'s shape. None where the record
    archives no registry or it cannot be read for the name: not checked, never clear."""
    if ctx["registry"] is None:
        return None
    try:
        evidence = ctx["modules"]["event_risk"].classify(ticker, ctx["session"], registry=ctx["registry"])
    except (KeyError, TypeError, ValueError, AttributeError):
        return None
    return brief.event_state({"event_risk": evidence})


def _event(ctx: dict, p, ticker) -> dict | None:
    """The plan's own event state, else the archived registry read for the name."""
    return brief.event_state(p) or registry_event(ctx, ticker)


def reaction_row(row: dict, data: dict, ctx: dict, bars, chart) -> dict:
    plan, admission = ctx["plan"], ctx["modules"]["admission"]
    ticker = row.get("ticker")
    recorded = _dict(row.get("plan"))
    p, missing, source = recorded, None, "record"
    if not p:
        p, missing = brief.derived_plan(row, data, ctx["modules"], ctx["account"], ctx["multiplier"], ctx["mismatched"])
        p, source = _dict(p), "derived"
    levels = slim_levels(brief.levels(p, source, plan, ctx["account"], ctx["multiplier"], ctx["yellow_size"])
                         if p else None)
    if levels is not None and source == "derived":
        levels = {name: value for name, value in levels.items() if name not in DERIVED_DROPPED}
    ticket = reaction_ticket(row, ctx["trades"])
    funnel = _funnel(ctx, "reaction", ticker)
    reason, detail = _why(ticket, funnel, ctx["cuts"].get(("burst", ticker)), recorded)
    block = _dict(row.get("admission"))
    words = brief._text(block.get("reason"))
    out = {
        "ticker": ticker, "name": row.get("name"), "kind": "burst", "rank": row.get("rank"),
        "route": row.get("scan"), "flags": _list(row.get("flags")), "vetoes": _list(row.get("vetoes")),
        "bar": brief._pick(row, brief.BAR),
        "grade_mechanical": row.get("grade_mechanical"), "score": row.get("score"), "grade": row.get("grade"),
        "checklist": brief.check_marks(row),
        # a row from before the admission rule carries no block: it reads admitted, with no basis and no words
        "admission": {"basis": block.get("basis"), "admitted": bool(admission.admitted(row)),
                      **({"reason": words} if words is not None else {})},
        "funnel": funnel,
        "reader": _reader(row),
        "ticket": ticket,
        "orders": ticket_orders(ctx["orders"], "burst", ticker) if ticket else None,
        "levels": levels, "levels_role": LEVELS_TICKET if ticket else LEVELS_RESEARCH,
        "levels_unavailable": missing,
        "no_ticket_reason": reason, "no_ticket_detail": detail,
        "event": _event(ctx, p, ticker),
        "name_checks": name_checks(ctx["checks"], "reaction", ticker),
        **_evidence(row, recorded),
        "bars": _bars_summary(bars, ticker),
        "links": _links("bursts", ticker, bars, chart),
    }
    return _bound(_kept(out))


def setup_row(row: dict, rank: int, ctx: dict, bars) -> dict:
    """A listed setting-up row: the record's own measurements, plan and funnel stage."""
    plan = ctx["plan"]
    ticker = row.get("ticker")
    p = _dict(row.get("plan"))
    ticket = brief.is_ticket_plan(p)
    funnel = _funnel(ctx, "setting_up", ticker)
    reason, detail = _why(ticket, funnel, ctx["cuts"].get(("anticipation", ticker)), p)
    out = {
        "ticker": ticker, "name": row.get("name"), "kind": "anticipation", "rank": rank,
        "setups": row.get("setups"),
        "measured": brief._pick(row, SETUP_MEASURED),
        "box": brief._pick(_dict(row.get("box")), SETUP_BOX),
        "risk_pct": row.get("risk_pct"), "passes_coil_checks": row.get("admitted"),
        "eligible": row.get("eligible"), "reasons_failed": row.get("reasons_failed"),
        "funnel": funnel, "ticket": bool(ticket),
        "orders": ticket_orders(ctx["orders"], "anticipation", ticker) if ticket else None,
        "levels": slim_levels(brief.levels(p, "record", plan, ctx["account"], ctx["multiplier"], ctx["yellow_size"])
                              if p else None),
        "levels_role": LEVELS_TICKET if ticket else LEVELS_RESEARCH,
        "levels_unavailable": None if p else "no plan was recorded for this setup",
        "no_ticket_reason": reason, "no_ticket_detail": detail,
        "event": _event(ctx, p, ticker),
        "name_checks": name_checks(ctx["checks"], "setting_up", ticker),
        **_evidence(row, p),
        "bars": _bars_summary(bars, ticker),
        "links": _links("setting-up", ticker, bars),
    }
    return _bound(_kept(out))


def quiet_row(row: dict, rank: int, ctx: dict, bars) -> dict:
    """An also-quiet coil: measured and not listed, so it has no plan, no funnel stage and no ticket."""
    ticker = row.get("ticker")
    why = row.get("why") or "; ".join(str(x) for x in _list(row.get("reasons_failed"))) or None
    out = {
        "ticker": ticker, "name": row.get("name"), "kind": "anticipation", "rank": rank,
        "setups": row.get("setups"),
        "measured": brief._pick(row, SETUP_MEASURED),
        "box": brief._pick(_dict(row.get("box")), SETUP_BOX),
        "risk_pct": row.get("risk_pct"), "passes_coil_checks": row.get("admitted"),
        "eligible": row.get("eligible"), "reasons_failed": row.get("reasons_failed"),
        "funnel": {"stage": None, "label": None}, "ticket": False,
        "levels": {"source": "record_row", "trigger": row.get("trigger"), "stop": row.get("stop_primary")},
        "levels_role": LEVELS_RESEARCH,
        "no_ticket_reason": QUIET_REASON + (f": {brief._text(why)}" if why else ""),
        "event": registry_event(ctx, ticker),
        "name_checks": name_checks(ctx["checks"], "also_quiet", ticker),
        **_evidence(row, None),
        "bars": _bars_summary(bars, ticker),
        "links": _links("setting-up", ticker, bars),
    }
    return _bound(_kept(out))


def _block(build, *args):
    """(value, None), or (None, why) when a copied block cannot be built: a refusal's own words, else its type."""
    try:
        return build(*args), None
    except Refusal as exc:
        return None, str(exc)
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        return None, type(exc).__name__


def entry_window(data: dict) -> dict | None:
    """The record's entry window with every field a reader needs, each of its own type, or None: a window
    missing one is not one to act by."""
    window = brief._pick(_dict(_dict(data.get("run")).get("timing")), ENTRY_WINDOW)
    whole = (len(window) == len(ENTRY_WINDOW) and type(window["shortened"]) is bool
             and all(isinstance(window[name], str) for name in ENTRY_WINDOW if name != "shortened"))
    return window if whole else None


def event_registry(data: dict) -> dict | None:
    """What the record's archived event registry covers, stated once for every row: its coverage word, the day
    it was last reviewed and its own note. None where the record archives none."""
    rules = _dict(_dict(data.get("rules")).get("event_risk"))
    registry = rules.get("registry")
    if not isinstance(registry, dict):
        return None
    reviewed = registry.get("reviewed_on")
    coverage = rules.get("coverage", registry.get("coverage"))
    return {"coverage": coverage if isinstance(coverage, str) else None,
            "reviewed_on": reviewed if isinstance(reviewed, str) else None,
            "coverage_note": brief._text(registry.get("coverage_note"))}


def registry_data(block) -> dict | None:
    """An event-registry block's facts, without any sentence: what the gate holds to the record."""
    return None if block is None else {name: _dict(block).get(name) for name in REGISTRY_DATA}


def recorded_levels(p: dict) -> dict:
    """The four levels the gate holds, as ``brief.levels()`` prints a recorded plan's (a test holds the two
    equal): the trigger, limit, stop and share count, with no limit and no stop for a burst the plan rule
    withheld, and no share count for a plan the rule refused. Standard library only."""
    out = {"trigger": p.get("entry_ref"), "limit": p.get("limit"), "stop": p.get("stop"), "shares": p.get("shares")}
    if p.get("kind") == "burst" and p.get("ticket_refusal"):
        out.update(limit=None, stop=None)
    if p.get("eligible") is not True:
        out["shares"] = None
    return out


def freshness_data(expected) -> dict:
    """A freshness block's instants and policy without this code's own words: ``FRESHNESS_DATA``, and the names
    (never the reasons) under ``unknown``."""
    expected = _dict(expected)
    return {**{name: expected.get(name) for name in FRESHNESS_DATA},
            "unknown": sorted(_dict(expected.get("unknown")))}


def _registry_sentence(data: dict, ctx: dict) -> str | None:
    """The record's own sentence for a name that is not in its registry: a recorded plan's where one carries it,
    else the registry read for a candidate (``event_risk.classify()``, as the record's plans were read)."""
    for _, row in candidate_rows(data):
        block = _dict(_dict(_dict(row).get("plan")).get("event_risk"))
        if block.get("blocked") is False and isinstance(block.get("reason"), str):
            return brief._text(block["reason"])
    for ticker in tickers(data):
        try:
            evidence = ctx["modules"]["event_risk"].classify(ticker, ctx["session"], registry=ctx["registry"])
        except (KeyError, TypeError, ValueError, AttributeError):
            return None
        if evidence.get("blocked") is False and isinstance(evidence.get("reason"), str):
            return brief._text(evidence["reason"])
    return None


def _night(data: dict, canonical_sha: str, ctx: dict) -> dict:
    run, funnel = _dict(data.get("run")), _dict(data.get("funnel"))
    registry = event_registry(data)
    recorded = _dict(data.get("account"))
    service, service_why = _block(brief.service, data, canonical_sha)
    market, market_why = _block(brief.market, data)
    return {
        "session_state": run.get("session_state"), "status": run.get("status"),
        "problems": [p.get("kind") if isinstance(p, dict) else str(p) for p in _list(run.get("problems"))],
        "light": _dict(_dict(data.get("breadth")).get("regime")).get("verdict"),
        "entry_window": entry_window(data),
        "event_registry": ({**registry, "not_in_registry": _registry_sentence(data, ctx),
                            "meaning": EVENT_REGISTRY_MEANING} if registry is not None else None),
        "service": service, "service_unavailable": service_why,
        "market": market, "market_unavailable": market_why,
        "account": {**brief._pick(recorded, ACCOUNT_FIELDS),
                    "meaning": "the model's configured sizing assumptions; not a brokerage balance"},
        "orders": ctx["orders"]["night"],
        "funnel": ({"version": funnel.get("version"), "regime": funnel.get("regime"),
                    "admitted_grades": funnel.get("admitted_grades"),
                    "sentence": brief._text(funnel.get("sentence"), SENTENCE_MAX), "labels": ctx["labels"],
                    "reaction": brief._pick(_dict(funnel.get("reaction")),
                                            ("discovered", "potentially_usable", "by_mechanical_grade", "stages")),
                    "anticipation": brief._pick(_dict(funnel.get("anticipation")), ("listed", "counts", "stages"))}
                   if funnel else None),
        "funnel_unavailable": None if funnel else "this record carries no funnel block",
        "admission": brief._pick(_dict(run.get("admission")),
                                 ("version", "policy", "candidates", "admitted", "by_basis", "in_band", "sentence")) or None,
        "admission_unavailable": None if run.get("admission") else "this record carries no run.admission block",
        "name_checks": _night_checks(data, ctx["checks"]),
    }


def breadth_block(data: dict) -> dict:
    """``scorecard_reading.breadth_revisions`` as the record carries it, with the differing sessions read again,
    uncapped, from that block's own first-published figures against ``breadth.history``."""
    rev = _dict(data.get("scorecard_reading")).get("breadth_revisions")
    if not isinstance(rev, dict) or not isinstance(rev.get("published"), dict):
        return {"status": BREADTH_NOT_RECORDED,
                "reason": "this record carries no scorecard_reading.breadth_revisions block"}
    fields = scorecard_reading.REVISION_FIELDS
    now = {row["date"]: {f: row.get(f) for f in fields}
           for row in _list(_dict(data.get("breadth")).get("history"))
           if isinstance(row, dict) and isinstance(row.get("date"), str)}
    published = {d: {f: _dict(v).get(f) for f in fields} for d, v in rev["published"].items() if isinstance(d, str)}
    differ = [{"session": d, "published": published[d], "revised": now[d]}
              for d in sorted(published, reverse=True) if d in now and published[d] != now[d]]
    complete = len(differ) == rev.get("differ_count")
    return {
        "status": BREADTH_COPIED, "fields": list(fields),
        "previous_session": rev.get("previous_session"), "compared": rev.get("compared"),
        "not_compared": rev.get("not_retained"),
        "not_compared_meaning": "sessions in this record's breadth history that were first published before their "
                                "figures were retained: nothing to compare them with",
        "differ_count": rev.get("differ_count"),
        "differ": differ if complete else [d for d in _list(rev.get("differ")) if isinstance(d, dict)],
        "differ_complete": complete,
        "differ_basis": ("every session whose first-published figures differ from this record's breadth history, "
                         "newest first, read again from the record's own `published` map" if complete else
                         "the record's own capped list: reading its `published` map against its history did not "
                         "give the record's count"),
        "sentence": rev.get("sentence") if isinstance(rev.get("sentence"), str) else None,
    }


def breadth_data(block: dict) -> dict:
    """A breadth-revision block's data, without this code's own sentences: what the gate holds to the record."""
    return {name: block.get(name) for name in BREADTH_DATA}


def reader_charts(docs) -> set:
    """The reader charts the evidence archive holds: every regular ``<sha256>.png`` in ``docs/evidence``. A row
    links the chart its record names only when it is among these."""
    folder = Path(docs) / EVIDENCE_DIR
    if not folder.is_dir() or folder.is_symlink():
        return set()
    return {p.name[:-4] for p in folder.glob("*.png")
            if p.is_file() and not p.is_symlink() and HEX.match(p.name[:-4])}


def build_feed(data: dict, canonical_raw: bytes, *, bars: dict | None, universe: dict, orders: dict,
               charts=frozenset()) -> dict:
    """``feed.json``, unbounded but for each row: every candidate the record carries, and the night. ``orders`` is
    ``read_orders()``'s reading of the ``orders.json`` beside the record."""
    from src import admission, event_risk, plan      # lazy: the publication gate imports this module without them
    ctx = _context(data, {"plan": plan, "event_risk": event_risk, "admission": admission}, orders)
    canonical_sha = _hash(canonical_raw)
    run = _dict(data.get("run"))
    session = run.get("session")
    watch = _dict(data.get("watchlist"))

    def chart_of(row):
        chart = _dict(_dict(row.get("evidence")).get("reader_input")).get("chart_sha256")
        return chart if isinstance(chart, str) and chart in charts else None

    reaction = [reaction_row(r, data, ctx, bars, chart_of(r)) for r in _list(data.get("bursts"))]
    setting_up = [setup_row(r, i, ctx, bars) for i, r in enumerate(_list(watch.get("top")), 1)]
    also_quiet = [quiet_row(r, i, ctx, bars) for i, r in enumerate(_list(watch.get("also_quiet")), 1)]
    # one sentence per admission basis, stated once: a row carries its own only where it differs
    words = {}
    for r in reaction:
        adm = r["admission"]
        if adm.get("reason") is not None and words.setdefault(str(adm.get("basis")), adm["reason"]) == adm["reason"]:
            del adm["reason"]
    rows = reaction + setting_up + also_quiet
    # a ticket row repeats its plan's prices and shares, and the handoff's ticket was written from the same plan:
    # where the bound orders.json ticket names other numbers the two disagree, and no feed says both
    for where, listed in (("reaction", reaction), ("setting_up", setting_up)):
        for r in listed:
            want = orders["ticket_levels"].get((LIST_KINDS[where], r["ticker"])) if r["ticket"] else None
            if want is not None and {name: _dict(r["levels"]).get(name) for name in HELD_LEVELS} != want:
                raise Refusal("a ticket row's levels are not the bound orders.json ticket's")
    return {
        "schema": SCHEMA, "version": VERSION, "kind": "feed", "status": DERIVED,
        "read_first": list(READ_FIRST),
        "session": session, "expected_session": run.get("expected_session"),
        "applicable_session": _dict(run.get("timing")).get("applicable_session"),
        "published_at": run.get("published_at"), "run_id": run.get("run_id"),
        "rules_version": _dict(data.get("app")).get("rules_version"),
        "mode": orders["mode"], "mode_basis": orders["basis"],
        "source": {"data_sha256": canonical_sha, "data_bytes": len(canonical_raw)},
        "night": _night(data, canonical_sha, ctx),
        "universe": universe,
        "breadth_revisions": breadth_block(data),
        "candidates": {
            "counts": {"reaction": len(reaction), "setting_up": len(setting_up), "also_quiet": len(also_quiet),
                       "rows": len(rows), "tickets": sum(1 for r in rows if r["ticket"]),
                       "with_bars": sum(1 for r in rows if r["bars"]["n"]),
                       "without_bars": sum(1 for r in rows if not r["bars"]["n"])},
            "order": "each list in the record's own order: reaction by rank (grade, score descending, ticker), "
                     "setting_up and also_quiet as the record lists them",
            "checklist_marks": CHECKLIST_MARKS,
            "admission_words": words,
            "admission_words_note": "the record's sentence for each admission basis, stated once; a row carries "
                                    "its own `admission.reason` only where it differs",
            "name_checks_note": NAME_CHECKS_NOTE,
            "levels_note": LEVELS_NOTE,
            "orders_note": ORDERS_NOTE,
            "detail_note": "rows are slim; brief.json carries the measured values of each check and the reader's "
                           "sentences for the admitted and reviewed names, and data.json carries every row whole",
            "reaction": reaction, "setting_up": setting_up, "also_quiet": also_quiet,
        },
        "links": {"site": brief.SITE_URL, "base": f"{brief.SITE_URL}{DIR}/",
                  "bars_file": (f"{session_dir(session)}/{BARS_FILE}" if bars is not None else None),
                  "bars_pointer": "a row's `links.bars` is a JSON pointer into this session's bars.json",
                  "page_note": PAGE_LINK_NOTE,
                  "reader_chart_note": "the exact image the chart reader was sent, where the record names one and "
                                       "the evidence archive holds it"},
        "field_map": FIELD_MAP,
        "limits": list(LIMITS),
    }


# ---------------------------------------------------------------- the bars ---
def _normal(rows, session) -> list | None:
    """``pipeline.series_of()`` rows as [date, o, h, l, c, v] lists, the last ``BARS_SESSIONS`` of them, when the
    last is the session's; ``[]`` when they end on another session; None when they cannot be read."""
    out = []
    for row in _list(rows):
        if not isinstance(row, dict) or not isinstance(row.get("date"), str) or not SESSION.match(row["date"]):
            return None
        values = [row.get(c) for c in BAR_COLUMNS]
        if any(v is not None and not _num(v) for v in values):
            return None
        out.append([row["date"], *values])
    if not out or [r[0] for r in out] != sorted({r[0] for r in out}):
        return None
    return out[-BARS_SESSIONS:] if out[-1][0] == session else []


def build_bars(data: dict, canonical_sha: str, *, provided=None, retained=None) -> dict:
    """``bars.json``: for each candidate ticker the last ``BARS_SESSIONS`` sessions of bars, from the first source
    that has them at the record's session: the record's own series (so the feed never disagrees with the record
    it is bound to), the run's frames (``provided``: ticker -> ``series_of`` rows), a retained source frame
    (``retained``: a callable over the row). A ticker with none is named in ``missing``, never an empty list."""
    session = _dict(data.get("run")).get("session")
    provided = provided or {}
    found, missing = {}, {}
    rows_of = {}
    for _, row in candidate_rows(data):
        if isinstance(row, dict) and isinstance(row.get("ticker"), str):
            rows_of.setdefault(row["ticker"], []).append(row)
    for ticker, rows in rows_of.items():
        sources = [(RECORD_SERIES, r.get("series")) for r in rows if r.get("series")]
        sources.append((RUN_FRAMES, provided.get(ticker)))
        chosen, stale = None, False
        for source, raw in sources:
            normal = _normal(raw, session) if raw else None
            if normal:
                chosen = (source, normal)
                break
            stale = stale or normal == []
        if chosen is None and retained is not None:
            for row in rows:
                normal = _normal(retained(row), session)
                if normal:
                    chosen = (RETAINED_FRAME, normal)
                    break
                stale = stale or normal == []
        if chosen is None:
            missing[ticker] = {"reason": NOT_AT_SESSION if stale else NO_FRAME}
        else:
            found[ticker] = chosen
    axes = Counter(tuple(r[0] for r in rows) for _, rows in found.values())
    axis = list(max(axes, key=lambda dates: (axes[dates], len(dates), dates))) if axes else []
    entries = {}
    for ticker, (source, rows) in found.items():
        dates = [r[0] for r in rows]
        entry = {"n": len(rows), "rows": [r[1:] for r in rows], "source": source}
        if dates != axis[-len(dates):]:
            entry["dates"] = dates
        entries[ticker] = entry
    return {
        "schema": SCHEMA, "version": VERSION, "kind": "bars", "session": session,
        "source": {"data_sha256": canonical_sha},
        "sessions": BARS_SESSIONS, "columns": list(BAR_COLUMNS), "decimals": BAR_DECIMALS,
        "axis": axis,
        "axis_note": "a ticker's rows are the last `n` dates of `axis`, oldest first, unless it carries its own `dates`",
        "tickers": entries, "missing": missing,
        "counts": {"tickers": len(entries), "missing": len(missing),
                   **{source: sum(1 for e in entries.values() if e["source"] == source) for source in BAR_SOURCES}},
        "sources": {RECORD_SERIES: "the record's own archived series for the row",
                    RUN_FRAMES: "the evening run's fetched frame, rounded as the record rounds a series",
                    RETAINED_FRAME: "the retained source frame of the row's evidence, read offline"},
        "missing_reasons": {NO_FRAME: "no source carried bars for this ticker",
                            NOT_AT_SESSION: "the bars a source carried did not end on this record's session"},
    }


def bars_rows(bars: dict, ticker) -> list:
    """One ticker's bars as ``series_of`` rows again: what a reader, and ``check()``, reads out of bars.json."""
    entry = bars["tickers"][ticker]
    dates = entry.get("dates") or bars["axis"][-entry["n"]:]
    return [{"date": d, **dict(zip(bars["columns"], values))} for d, values in zip(dates, entry["rows"], strict=True)]


def retained_rows(evidence_dir):
    """A reader of retained source frames for ``build_bars(retained=...)``: the row's ``evidence.source`` object,
    held to its own name by ``provenance``, as ``series_of`` rows. Needs the repository's dependencies."""
    from src import provenance

    def read(row):
        key = _dict(_dict(_dict(row).get("evidence")).get("source")).get("sha256")
        if not isinstance(key, str) or not HEX.match(key) or not (Path(evidence_dir) / f"{key}.json.gz").is_file():
            return None
        obj = provenance._object(evidence_dir, key)
        if obj.get("type") != "frame" or obj.get("columns") != list(provenance.COLUMNS):
            return None
        columns = [obj["values"][i][-BARS_SESSIONS:] for i in range(len(BAR_COLUMNS))]
        return [{"date": d, **{c: (None if v is None else round(float(v), BAR_DECIMALS))
                               for c, v in zip(BAR_COLUMNS, values)}}
                for d, *values in zip(obj["dates"][-BARS_SESSIONS:], *columns)]
    return read


# ------------------------------------------------------------ the universe ---
def universe_file(data: dict, canonical_sha: str, membership) -> dict:
    """``universe.json``: the symbols this run selected from, when they are supplied and are the record's."""
    run = _dict(data.get("run"))
    uni = _dict(run.get("universe"))
    status, symbols = NOT_SUPPLIED, None
    if membership is not None:
        symbols = sorted({s for s in membership if isinstance(s, str)})
        status = MEMBERSHIP_RETAINED
        if identity(symbols) != uni.get("identity") or len(symbols) != uni.get("size"):
            status, symbols = MEMBERSHIP_MISMATCH, None
    return {"schema": SCHEMA, "version": VERSION, "kind": "universe", "session": run.get("session"),
            "source": {"data_sha256": canonical_sha},
            "identity": uni.get("identity"), "size": uni.get("size"), "source_kind": uni.get("source_kind"),
            "label": brief._text(uni.get("label")), "captured_at": uni.get("fetched_at"),
            "status": status, "status_meaning": MEMBERSHIP_MEANING[status],
            "identity_rule": "the first 16 hex characters of the SHA-256 of the sorted symbols joined by newlines",
            "symbols": symbols}


def with_status(doc: dict, status: str) -> dict:
    """A ``universe.json`` with no symbols under another membership status (``validate()`` derives a mismatched
    one again: the membership the run supplied is not on disk to supply again)."""
    return {**doc, "status": status, "status_meaning": MEMBERSHIP_MEANING[status], "symbols": None}


def _family(kind) -> str | None:
    return SELECTION_FAMILY.get(kind) if isinstance(kind, str) else None


def universe_changes(tonight: dict, base: dict | None, *, earlier: bool, previous_session, not_read: int = 0) -> dict:
    """What entered and left the universe since ``base``, the newest earlier retained session's ``universe.json``:
    the set difference of the two symbol lists, or the status that says why there is none. ``not_read`` counts
    the earlier sessions this code did not read (each does not hold, or another version wrote it)."""
    out = {"status": None, "against": None, "added": None, "removed": None, "counts": None, "sentence": None}

    def done(status, sentence):
        out.update(status=status, sentence=sentence)
        return out

    if tonight.get("status") == MEMBERSHIP_MISMATCH:
        return done(MEMBERSHIP_MISMATCH, "Universe changes are not given: the membership supplied was not the "
                                         "record's own, so this feed carries none.")
    if tonight.get("symbols") is None:
        return done(NOT_SUPPLIED, "Universe changes are not given: this feed was built without the run's membership.")
    if base is None:
        if earlier and not_read:
            return done(NOT_READ, f"Universe changes are not given: {not_read} earlier retained "
                                  f"session{' was' if not_read == 1 else 's were'} not read (each does not hold, or "
                                  "was written under another version), and no other earlier session carries a "
                                  "readable membership.")
        if earlier:
            return done(NOT_RETAINED, "Universe changes are not given: no earlier retained session carries a "
                                      "readable membership.")
        return done(NO_PREVIOUS_FEED, "Universe changes are not given: the archive holds no earlier session.")
    out["against"] = {"session": base["session"], "published_at": base.get("published_at"),
                      "data_sha256": base["source"]["data_sha256"], "identity": base.get("identity"),
                      "size": base.get("size"), "source_kind": base.get("source_kind"),
                      "is_previous_session": (base["session"] == previous_session
                                              if isinstance(previous_session, str) else None)}
    ours, theirs = _family(tonight.get("source_kind")), _family(base.get("source_kind"))
    if ours is None or theirs is None:
        return done(NOT_COMPARABLE, f"Universe changes are not given: tonight's selection "
                                    f"({tonight.get('source_kind')}) or {base['session']}'s "
                                    f"({base.get('source_kind')}) is a kind of universe this code does not compare.")
    if ours != theirs:
        return done(NOT_COMPARABLE, f"Universe changes are not given: tonight's selection ({tonight.get('source_kind')}) "
                                    f"and {base['session']}'s ({base.get('source_kind')}) are different kinds of "
                                    "universe.")
    now, then = set(tonight["symbols"]), set(base["symbols"])
    out["added"], out["removed"] = sorted(now - then), sorted(then - now)
    out["counts"] = {"added": len(out["added"]), "removed": len(out["removed"]), "unchanged": len(now & then)}
    previous = out["against"]["is_previous_session"]
    status = COMPARED_ACROSS_GAP if previous is False else COMPARED_PREVIOUS_UNKNOWN if previous is None else COMPARED
    tail = {COMPARED: "",
            COMPARED_ACROSS_GAP: f"; {base['session']} is not the session before this one (the record names "
                                 f"{previous_session}), so the difference spans more than one night",
            COMPARED_PREVIOUS_UNKNOWN: "; the record names no previous session, so whether "
                                       f"{base['session']} is the session before this one is not known"}[status]
    return done(status, f"Against the {base['session']} feed's membership, {len(out['added'])} "
                        f"name{'' if len(out['added']) == 1 else 's'} entered and {len(out['removed'])} left"
                        + tail + ".")


def session_entry(agent: Path, name: str) -> dict | None:
    """One archived session's index entry, read off its own directory: its manifest's SHA-256, the session's total
    bytes (the files the manifest names and the manifest), the ``data.json`` it is bound to, its ``published_at``
    and the version it was written under. None where the directory does not hold, strictly: a session-named
    directory and no link; a manifest within its bound whose own seal holds (``seal_holds()``), written under this
    code's ``VERSION``, of kind ``manifest`` and status ``derived``, naming the session and bound to a
    ``data.json``; files naming ``feed`` and ``universe`` once each and ``bars`` once, or not at all where
    ``omitted`` names it; and every named file under the session, within its bound, with the bytes and SHA-256 the
    manifest names, itself naming the manifest's session and ``data.json``."""
    folder = agent / SESSIONS_DIR / name
    try:
        _require(bool(SESSION.match(name)) and not folder.is_symlink() and folder.is_dir(), "not a session directory")
        manifest_raw = _regular(folder / MANIFEST_FILE, MANIFEST_MAX_BYTES)
        man = _decode(manifest_raw)
        _require(seal_holds(man), "the manifest does not hold its own seal")
        _require(type(man.get("version")) is int and man["version"] == VERSION, "a manifest of another version")
        _require(man.get("kind") == "manifest" and man.get("status") == DERIVED and man.get("session") == name,
                 "not this session's derived manifest")
        data_sha = _dict(man.get("source")).get("data_sha256")
        _require(isinstance(data_sha, str) and bool(HEX.match(data_sha)), "a manifest bound to no data.json")
        files, omitted = man.get("files"), man.get("omitted")
        _require(isinstance(files, list) and isinstance(omitted, list), "a manifest naming no files")
        left_out = [entry["role"] for entry in omitted]
        _require(left_out in ([], ["bars"])
                 and sorted(named["role"] for named in files) == sorted(r for r in ROLE_FILES if r not in left_out),
                 "the manifest does not name the session's files once each")
        total = len(manifest_raw)
        for named in files:
            role = named["role"]
            _require(named["path"] == f"{session_dir(name)}/{ROLE_FILES[role]}", "a file outside its session")
            raw = _regular(agent / named["path"], ROLE_MAX_BYTES[role])
            _require(len(raw) == named["bytes"] and _hash(raw) == named["sha256"], "a file is not the manifest's")
            value = _decode(raw)
            _require(isinstance(value, dict) and value.get("session") == name
                     and _dict(value.get("source")).get("data_sha256") == data_sha,
                     "a file names another session or record than its manifest")
            total += len(raw)
        return {"manifest_sha256": _hash(manifest_raw), "bytes": total, "data_sha256": data_sha,
                "published_at": man.get("published_at"), "version": man["version"]}
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return None


def manifest_version(agent: Path, name: str) -> int | None:
    """The version the manifest in a session's directory says it was written under: a whole number of one or
    more. None where there is no such directory, no manifest that reads as JSON within ``VERSION_READ_MAX_BYTES``,
    or no such number in it. Nothing else of the manifest is read: another version's rules are not this code's."""
    folder = agent / SESSIONS_DIR / name
    try:
        _require(bool(SESSION.match(name)) and not folder.is_symlink() and folder.is_dir(), "not a session directory")
        man = _decode(_regular(folder / MANIFEST_FILE, VERSION_READ_MAX_BYTES))
    except (OSError, ValueError, RecursionError):
        return None
    version = man.get("version") if isinstance(man, dict) else None
    return version if type(version) is int and version >= 1 else None


def session_state(agent: Path, name: str) -> tuple:
    """(how a session's directory stands by this code's rules, its entry where it holds): ``HOLDS`` with
    ``session_entry()``'s entry; ``OTHER_VERSION`` where its manifest says another version than this code writes
    wrote it, which is kept as stored and never judged by this code's bounds or shape rules; else ``NOT_HOLDING``."""
    entry = session_entry(agent, name)
    if entry is not None:
        return HOLDS, entry
    version = manifest_version(agent, name)
    return (OTHER_VERSION if version is not None and version != VERSION else NOT_HOLDING), None


def manifest_is_indexed(agent: Path, name: str, entry) -> bool:
    """Whether the manifest in a session's directory is the one its index entry names, by SHA-256 alone: all the
    gate holds of a session another version wrote."""
    try:
        raw = _regular(agent / SESSIONS_DIR / name / MANIFEST_FILE, VERSION_READ_MAX_BYTES)
    except (OSError, ValueError):
        return False
    return _hash(raw) == _dict(entry).get("manifest_sha256")


def carried_entry(stored) -> dict | None:
    """A stored index entry as tonight's index carries it forward: as stored where this code can write it again
    (``canonical()`` encodes it, within ``ENTRY_MAX_BYTES``, naming a manifest by its SHA-256), else reduced to
    that manifest hash alone; None where it names none. An entry holding a number no encoder writes, or nested
    past what one walks, would otherwise make every later night's index unwritable."""
    sha = stored.get("manifest_sha256") if isinstance(stored, dict) else None
    if not (isinstance(sha, str) and HEX.match(sha)):
        return None
    try:
        if len(canonical(stored)) <= ENTRY_MAX_BYTES:
            return stored
    except (ValueError, TypeError, RecursionError):
        pass
    return {"manifest_sha256": sha}


def minimal_entry(agent: Path, name: str) -> dict | None:
    """The least an index can say of a session directory no stored entry is carried for: the SHA-256 of the
    manifest on disk, and the version that manifest names where it names one. None where the directory holds no
    manifest that can be read as a file: there is nothing to index."""
    folder = agent / SESSIONS_DIR / name
    try:
        _require(bool(SESSION.match(name)) and not folder.is_symlink() and folder.is_dir(), "not a session directory")
        raw = _regular(folder / MANIFEST_FILE, VERSION_READ_MAX_BYTES)
    except (OSError, ValueError):
        return None
    version = manifest_version(agent, name)
    return {"manifest_sha256": _hash(raw), **({"version": version} if version is not None else {})}


def pending_removals(index) -> list:
    """The sessions an index records as let go by retention with their directory still to remove
    (``pending_removal``): session dates only, never one the index still holds."""
    index = _dict(index)
    held = _dict(index.get("sessions"))
    return sorted({name for name in _list(index.get("pending_removal"))
                   if isinstance(name, str) and SESSION.match(name) and name not in held})


#: what ``heal_index()`` found, by name: entries read again that were not the stored ones, sessions admitted
#: again, indexed sessions that do not hold, indexed sessions another version wrote, and session directories the
#: index does not own that do not hold
FOUND = ("rederived", "readmitted", NOT_HOLDING, OTHER_VERSION, "unowned")


def heal_index(agent: Path, index: dict, session: str) -> tuple:
    """(the index as tonight carries it forward, what was found by ``FOUND``'s names): every indexed session's
    directory is read again (``session_state()``). One that holds gets ``session_entry()``'s entry (``rederived``
    where the stored one was not it). One that does not hold (``not_holding``), or whose manifest another version
    wrote (``other_version``), keeps its stored entry and its directory untouched: no session is ever dropped or
    removed for failing a check, the gate names the first, and a person acts. A session directory the index does
    not own is admitted again where it holds (``readmitted``), for retention to keep or let go, and is left on
    disk, unindexed, where it does not (``unowned``). Tonight's own session is read the same way, so the manifest
    tonight's publication supersedes is the one on disk (its stored entry only where the directory does not hold);
    the lists name the other sessions alone."""
    sessions, found = {}, {name: [] for name in FOUND}
    for name, stored in index["sessions"].items():
        state, entry = session_state(agent, name)
        if state != HOLDS:
            # kept as stored where this code can write the stored entry again; else what it can write of it
            entry = carried_entry(stored) or minimal_entry(agent, name)
        if entry is not None:
            sessions[name] = entry
        if name == session:
            continue
        if state != HOLDS:
            found[state].append(name)
        elif entry != stored:
            found["rederived"].append(name)
    # a directory whose removal retention decided and an earlier night could not finish is not admitted again:
    # tonight finishes the removal (``install()``)
    for name in unowned_sessions(agent, {*index["sessions"], *pending_removals(index)}):
        state, entry = session_state(agent, name)
        if state == HOLDS:
            sessions[name] = entry
        if name != session:
            found["readmitted" if state == HOLDS else "unowned"].append(name)
    return {**index, "sessions": sessions}, {name: sorted(names) for name, names in found.items()}


def set_aside_files(agent: Path) -> list:
    """The names under ``docs/agent`` spelled as an index file set aside (``SET_ASIDE``), sorted, whatever they
    hold."""
    if not agent.is_dir() or agent.is_symlink():
        return []
    return sorted(p.name for p in agent.iterdir() if SET_ASIDE.match(p.name))


def set_aside_holds(agent: Path, name: str) -> bool:
    """A set-aside index file is evidence where it is a regular file, no link, within ``MAX_SOURCE_BYTES``, whose
    name's hex is the first ``SET_ASIDE_HEX`` of its own SHA-256."""
    match = SET_ASIDE.match(name)
    try:
        return bool(match) and match.group(1) == _hash(_regular(agent / name, MAX_SOURCE_BYTES))[:SET_ASIDE_HEX]
    except (OSError, ValueError):
        return False


def set_aside_held(agent: Path) -> list:
    """The index files set aside under ``docs/agent`` that hold (``set_aside_holds()``), sorted: what a manifest
    names under ``index_set_aside`` as the archive's evidence of an ``index.json`` this code could not read, and
    what the gate holds that list to, exactly."""
    return [name for name in set_aside_files(agent) if set_aside_holds(agent, name)]


def encode_index(sessions: dict, latest: str, pending=()) -> bytes:
    """``index.json``'s bytes over ``sessions`` (session -> entry), ``latest`` the session latest.json names and
    ``pending`` the sessions retention let go whose directory is still to be removed."""
    return encode({"schema": SCHEMA, "version": VERSION, "kind": "index", "as_of": max(sessions),
                   "sessions_max": SESSIONS_MAX, "bytes_max": ARCHIVE_MAX_BYTES, "latest": latest,
                   "pending_removal": sorted(pending), "sessions": dict(sorted(sessions.items()))})


def rebuild_index(agent: Path, stored=None) -> dict:
    """The index as the session directories on disk give it, where ``index.json`` is absent or was set aside
    (``stored``: what the set-aside file parses to, where it parses). Every session-named directory stays
    indexed: one that holds under the entry its own files give (``session_entry()``); one that does not hold, or
    that another version wrote, under the entry ``stored`` carries for it where that is one this code can write
    (``carried_entry()``), else under the least its manifest on disk gives (``minimal_entry()``). So it still
    counts against retention and the gate names it as not holding, never as a stray. Only a directory with no
    manifest file to name is left unindexed, and one whose removal ``stored`` records as pending."""
    folder = agent / SESSIONS_DIR
    kept = _dict(_dict(stored).get("sessions"))
    pending = [name for name in _list(_dict(stored).get("pending_removal")) if isinstance(name, str)]
    sessions = {}
    if folder.is_dir() and not folder.is_symlink():
        for path in sorted(folder.iterdir()):
            name = path.name
            if not SESSION.match(name) or (name in pending and name not in kept):
                continue
            state, entry = session_state(agent, name)
            if state != HOLDS:
                entry = carried_entry(kept.get(name)) or minimal_entry(agent, name)
            if entry is not None:
                sessions[name] = entry
    return {"sessions": sessions, "pending_removal": [name for name in pending if name not in sessions]}


def set_aside_stored(agent: Path, name) -> dict:
    """What an index file set aside as unreadable parses to, where it parses to an object within the index's
    bound; else nothing. Its entries are read one at a time (``rebuild_index()``), never trusted whole."""
    if not isinstance(name, str):
        return {}
    try:
        value = _decode(_regular(agent / name, INDEX_MAX_BYTES))
    except (OSError, ValueError, RecursionError):
        return {}
    return value if isinstance(value, dict) else {}


def set_aside_index(agent: Path) -> str | None:
    """An ``index.json`` this code cannot read (``read_index()``), set aside beside itself as
    ``index.json.unreadable-<the first 12 hex of its SHA-256>`` and never written over a file of that name (one
    already holding the same bytes keeps them). The next read rebuilds the index from the session manifests on disk.
    Returns the name set aside, or None where the index reads or is absent. A link is never followed: a refusal."""
    path = agent / INDEX_FILE
    if not _present(path):
        return None
    try:
        read_index(agent)
        return None
    except Refusal:
        pass
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_SOURCE_BYTES:
        raise Refusal("the feed archive's index.json cannot be read and cannot be set aside")
    raw = path.read_bytes()
    name = f"{INDEX_FILE}{UNREADABLE_SUFFIX}{_hash(raw)[:SET_ASIDE_HEX]}"
    target = agent / name
    if _present(target):
        if target.is_symlink() or not target.is_file() or target.read_bytes() != raw:
            raise Refusal(f"the feed archive's index.json cannot be read, and {name} already holds other bytes")
    else:
        with target.open("xb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
    path.unlink()
    return name


def clear_staging(agent: Path) -> list:
    """Remove the staging directories an install that was killed left under ``agent`` (``STAGING_PREFIX``): their
    regular files and links, never followed, then the directory. A staging directory holding a directory is left
    where it is, and the gate's check names it. Returns the names removed."""
    removed = []
    if not agent.is_dir() or agent.is_symlink():
        return removed
    for path in sorted(agent.iterdir()):
        if not path.name.startswith(STAGING_PREFIX) or path.is_symlink() or not path.is_dir():
            continue
        try:
            for inner in path.iterdir():
                if inner.is_symlink() or not inner.is_dir():
                    inner.unlink()
            path.rmdir()
            removed.append(path.name)
        except OSError:
            continue
    return removed


def universe_block(agent: Path, index: dict, data: dict, universe_doc: dict, exclude=frozenset()) -> dict:
    """``feed.json``'s ``universe``: tonight's ``universe.json`` summarized, and its changes against the newest
    earlier session the index holds (but ``exclude``) whose ``universe.json`` carries a readable membership. What
    ``compose()`` writes and what ``check()`` and ``validate()`` derive again over the archive on disk."""
    session = _dict(data.get("run")).get("session")
    try:
        base, earlier, not_read = _base_universe(agent, index, session, exclude)
        changes = universe_changes(universe_doc, base, earlier=earlier, not_read=not_read,
                                   previous_session=_dict(_dict(data.get("run")).get("calendar")).get("previous_session"))
    except (KeyError, TypeError, ValueError, AttributeError, RecursionError) as exc:
        # a failure inside the comparison says so in the block; it never makes the whole feed unavailable
        changes = {"status": NOT_COMPARABLE, "against": None, "added": None, "removed": None, "counts": None,
                   "sentence": f"Universe changes are not given: the comparison could not be made "
                               f"({type(exc).__name__})."}
    return {"session": session, "identity": universe_doc["identity"], "size": universe_doc["size"],
            "source_kind": universe_doc["source_kind"], "membership": universe_doc["status"],
            "file": f"{session_dir(session)}/{UNIVERSE_FILE}", "changes": changes}


def _index_shape(index) -> bool:
    """An index whose sessions are session dates, each with an entry naming its manifest's SHA-256."""
    return (isinstance(index, dict) and isinstance(index.get("sessions"), dict)
            and all(isinstance(k, str) and bool(SESSION.match(k)) and isinstance(v, dict)
                    and isinstance(v.get("manifest_sha256"), str) for k, v in index["sessions"].items()))


def read_index(agent: Path, stored=None) -> dict:
    """The archive's index; an absent one is rebuilt from the session directories on disk (``rebuild_index()``,
    with ``stored`` what an index set aside tonight parses to), and an index this code cannot read is a refusal
    (``set_aside_index()`` moves one aside first)."""
    path = agent / INDEX_FILE
    if not _present(path):
        return rebuild_index(agent, stored)
    try:
        index = _decode(_regular(path, INDEX_MAX_BYTES))
        ok = _index_shape(index)
    except (OSError, ValueError, RecursionError):
        ok = False
    if not ok:
        raise Refusal("the feed archive's index.json cannot be read")
    return index


def _archived(agent: Path, index: dict, session: str, role: str):
    """One archived session's file, held to that session's manifest and the manifest to the index; else None."""
    entry = _dict(index["sessions"].get(session))
    try:
        folder = agent / SESSIONS_DIR / session
        _require(not folder.is_symlink(), "a linked session")
        manifest_raw = _regular(folder / MANIFEST_FILE, MANIFEST_MAX_BYTES)
        _require(_hash(manifest_raw) == entry.get("manifest_sha256"), "the manifest is not the index's")
        manifest = _decode(manifest_raw)
        named = next(f for f in manifest["files"] if f["role"] == role)
        raw = _regular(folder / ROLE_FILES[role], named["bytes"])
        _require(len(raw) == named["bytes"] and _hash(raw) == named["sha256"], "the file is not the manifest's")
        return _decode(raw), manifest
    except (OSError, ValueError, KeyError, TypeError, StopIteration):
        return None, None


def _base_universe(agent: Path, index: dict, session: str, exclude=frozenset()) -> tuple:
    """(the newest earlier retained universe.json with symbols, whether any earlier session is indexed, how many
    earlier sessions were not read), over the indexed sessions but ``exclude`` (the ones tonight's retention lets
    go). A session that does not hold (``session_entry()``), or that another version wrote, is never the base: it
    is kept, not read, and counted. A session that holds is the base only when its ``universe.json`` has the
    shapes this code reads (its schema: every symbol a string, the identity, size and kind of their types) and
    its manifest's ``published_at`` is a string or null."""
    earlier = sorted((s for s in index["sessions"] if s < session and s not in exclude), reverse=True)
    not_read = 0
    for name in earlier:
        if session_entry(agent, name) is None:
            not_read += 1
            continue
        value, manifest = _archived(agent, index, name, "universe")
        published = _dict(manifest).get("published_at")
        if isinstance(value, dict) and isinstance(value.get("symbols"), list) and value.get("session") == name \
                and isinstance(_dict(value.get("source")).get("data_sha256"), str) \
                and (published is None or isinstance(published, str)) and not problems(value, "universe"):
            return {**value, "published_at": published}, True, not_read
    return None, bool(earlier), not_read


# ------------------------------------------------------------ the manifest ---
def _strings(value) -> list:
    return [v for v in _list(value) if isinstance(v, str)]


def read_orders(docs: Path, canonical_sha: str) -> dict:
    """What the ``orders.json`` beside the record says, when it is bound to this record (its
    ``source.data_sha256``): its ``mode`` (``paper`` otherwise, and for a mode this feed does not know), its
    version, ``trade_allowed`` and reasons for the night, and each ticket's own status and reasons by
    (``setup_type``, ``symbol``). Copied, never interpreted: nothing of that file's schema is read but these
    fields, so its version can move without this one."""
    try:
        raw = _optional(docs / ORDERS_FILE, MAX_COMPANION_BYTES)
        orders = _decode(raw) if raw is not None else None
        bound = isinstance(orders, dict) and _dict(orders.get("source")).get("data_sha256") == canonical_sha
        unreadable = False
    except (OSError, ValueError):
        raw, orders, bound, unreadable = None, None, False, True
    if not bound:
        why = ("orders.json cannot be read" if unreadable else "there is no orders.json" if raw is None
               else "orders.json is bound to another record")
        return {"mode": PAPER, "orders_sha256": None, "tickets": {},
                "basis": "no orders.json bound to this record: paper is the default",
                "ticket_levels": {},
                "night": {"status": ORDERS_NOT_BOUND, "reason": why, "sha256": None, "version": None, "mode": None,
                          "trade_allowed": None, "reasons": None, "earlier_version": None}}
    mode = orders.get("mode")
    earlier = handoff.earlier_version(raw)
    tickets, ticket_levels = {}, {}
    for t in _list(orders.get("tickets")):
        if isinstance(t, dict) and isinstance(t.get("setup_type"), str) and isinstance(t.get("symbol"), str):
            key = (t["setup_type"], t["symbol"])
            if key in tickets:
                continue
            tickets[key] = {
                "status": t["status"] if isinstance(t.get("status"), str) else None,
                "reasons": _strings(t.get("reasons")),
                "ticket_id": t["id"] if isinstance(t.get("id"), str) else None}
            # the ticket's own prices and share count, read only from a file this code's handoff version wrote,
            # for the gate to hold the row's levels to
            entry, stop = _dict(t.get("entry")), _dict(t.get("protective_stop"))
            levels = {"trigger": entry.get("stop_price"), "limit": entry.get("limit_price"),
                      "stop": stop.get("stop_price"), "shares": t.get("shares")}
            if earlier is None and all(_num(v) for v in levels.values()):
                ticket_levels[key] = levels
    night = {"status": ORDERS_BOUND, "reason": None, "sha256": _hash(raw),
             "version": orders["version"] if type(orders.get("version")) is int else None,
             "mode": mode if isinstance(mode, str) else None,
             "trade_allowed": orders["trade_allowed"] if isinstance(orders.get("trade_allowed"), bool) else None,
             "reasons": [{"scope": r["scope"], "code": r["code"]} for r in _list(orders.get("reasons"))
                         if isinstance(r, dict) and isinstance(r.get("scope"), str) and isinstance(r.get("code"), str)],
             # the handoff's own rule (orders.earlier_version()): a file an earlier version of it wrote cancels
             # every ticket, whatever status a row copies from it
             "earlier_version": earlier}
    if mode in MODES:
        return {"mode": mode, "basis": "orders.json, bound to this record", "orders_sha256": _hash(raw),
                "tickets": tickets, "ticket_levels": ticket_levels, "night": night}
    return {"mode": PAPER, "orders_sha256": _hash(raw), "tickets": tickets, "ticket_levels": ticket_levels,
            "night": night,
            "basis": "orders.json is bound to this record and names no mode this feed knows"}


def _bindings(docs: Path, canonical_raw: bytes, data: dict, orders: dict) -> dict:
    run = _dict(data.get("run"))
    reader_raw = _optional(docs / READER_FILE, MAX_COMPANION_BYTES)
    morning_raw = _optional(docs / ORDERS_MORNING_FILE, MAX_COMPANION_BYTES)
    return {"data_sha256": _hash(canonical_raw), "data_bytes": len(canonical_raw),
            "reader_sha256": _hash(reader_raw) if reader_raw is not None else None,
            "picks_sha256": picks_binding(docs, data),
            "orders_sha256": orders["orders_sha256"],
            "orders_morning_sha256_at_write": _hash(morning_raw) if morning_raw is not None else None,
            "orders_morning_note": ORDERS_MORNING_NOTE,
            "context_sha256": _dict(run.get("evidence")).get("context_sha256"),
            "fixture": bool(data.get("fixture")), "dry_run": bool(run.get("dry_run"))}


def picks_binding(docs: Path, data: dict) -> str | None:
    """The SHA-256 of the ``picks.json`` beside the record; null where there is none, and on a dry run, which writes
    no picks.json: the one beside it is an earlier night's, not this record's."""
    if _dict(data.get("run")).get("dry_run"):
        return None
    raw = _optional(docs / PICKS_FILE, MAX_COMPANION_BYTES)
    return _hash(raw) if raw is not None else None


def manifest_rule() -> list:
    """``freshness.RULE`` in the manifest's own field names (``RULE_NAMES``)."""
    out = []
    for sentence in freshness.RULE:
        for old, new in RULE_NAMES:
            sentence = sentence.replace(old, new)
        out.append(sentence)
    return out


def manifest(data: dict, source: dict, orders: dict, files: list, counts, *, status=DERIVED, reason=None,
             supersedes=None, omitted=(), set_aside=()) -> dict:
    run = _dict(data.get("run"))
    return sealed({
        "schema": SCHEMA, "version": VERSION, "kind": "manifest", "status": status, "reason": reason,
        "session": run.get("session"), "expected_session": run.get("expected_session"),
        "applicable_session": _dict(run.get("timing")).get("applicable_session"),
        "published_at": run.get("published_at"), "run_id": run.get("run_id"),
        "rules_version": _dict(data.get("app")).get("rules_version"),
        "mode": orders["mode"], "mode_basis": orders["basis"],
        "source": source, "files": files, "omitted": list(omitted), "counts": counts,
        "freshness": {"expected": freshness.expected(data), "rule": manifest_rule()},
        "supersedes": supersedes,
        "index_set_aside": list(set_aside),
        "hash_rule": "content_sha256 is the SHA-256 of this object's JSON without that field, names sorted, "
                     "separators ',' and ':', UTF-8, no trailing newline; each file's sha256 is of its bytes",
        "urls": {"latest": f"{brief.SITE_URL}{DIR}/{LATEST_FILE}", "index": f"{brief.SITE_URL}{DIR}/{INDEX_FILE}",
                 "base": f"{brief.SITE_URL}{DIR}/", "schema": f"{brief.SITE_URL}{GUIDE_FILES[0]}",
                 "guide": f"{brief.SITE_URL}{GUIDE_FILES[1]}"},
    })


def pinned_names(docs: Path, data: dict) -> set:
    """The evidence objects a feed file must not name: every source-frame object the record's rows name and every
    ``.json.gz`` object in ``docs/evidence``. A feed file that named one would keep it in the archive past its own
    retention (``provenance.prune_objects`` keeps whatever any file under docs/ names)."""
    out = set()
    for _, row in candidate_rows(data):
        key = _dict(_dict(_dict(row).get("evidence")).get("source")).get("sha256")
        if isinstance(key, str):
            out.add(key)
    folder = Path(docs) / EVIDENCE_DIR
    if folder.is_dir() and not folder.is_symlink():
        for path in folder.iterdir():
            match = OBJECT_JSON.match(path.name)
            if match:
                out.add(match.group(1))
    return out


def names_pinned(raw: bytes, pinned: set) -> list:
    """The pinned names ``raw`` names, as ``provenance.named_objects()`` reads them: a 64-hex run, or any 64 inside
    a longer run."""
    found = []
    for run in HEX_RUN.findall(raw):
        text = run.decode()
        hits = [text[i:i + NAME_LENGTH] for i in range(len(text) - NAME_LENGTH + 1)]
        found += [h for h in hits if h in pinned and h not in found]
    return found


def plan_retention(agent: Path, index: dict, session: str, tonight_bytes: int) -> tuple:
    """(sessions kept with their bytes, sessions that give way oldest first, sessions before any gave way): past
    ``SESSIONS_MAX`` sessions or ``ARCHIVE_MAX_BYTES`` bytes the oldest session goes, tonight's never. Tonight
    alone over the byte cap is a refusal. The count before counts tonight's session too, which
    ``byte_cap_warns()`` reads."""
    if tonight_bytes > ARCHIVE_MAX_BYTES:
        raise Refusal(f"this session alone is over the archive's {ARCHIVE_MAX_BYTES}-byte bound")
    kept = {name: _named_bytes(agent / SESSIONS_DIR / name) for name in index["sessions"] if name != session}
    before = len(kept) + 1                   # tonight's session counts too
    kept[session] = tonight_bytes
    evicted = []
    for name in sorted(n for n in kept if n != session):
        if len(kept) <= SESSIONS_MAX and sum(kept.values()) <= ARCHIVE_MAX_BYTES:
            break
        evicted.append(name)
        del kept[name]
    return kept, evicted, before


def compose(docs, canonical_raw: bytes, *, bars=None, membership=None, offline=False, stored=None) -> dict:
    """Everything one publication's feed is, as bytes, with nothing installed: the files, the manifest, the index
    and the archive plan. Raises ``Refusal`` (its words may be printed) or any other error (named by type)."""
    docs = Path(docs)
    agent = docs / DIR
    data = _decode(canonical_raw)
    if not (isinstance(data, dict) and data.get("schema_version") == 2 and isinstance(data.get("run"), dict)
            and isinstance(data.get("bursts"), list)):
        raise Refusal("the publication is not a schema-2 record this feed can read")
    session = data["run"].get("session")
    if not (isinstance(session, str) and SESSION.match(session)):
        raise Refusal("the record names no session")
    for _, row in candidate_rows(data):
        if not (isinstance(row, dict) and isinstance(row.get("ticker"), str) and TICKER.match(row["ticker"])):
            raise Refusal("a candidate row carries no usable ticker")
    canonical_sha = _hash(canonical_raw)
    index = read_index(agent, stored)
    found = {name: [] for name in FOUND}
    if not offline:
        # every session's directory is read again: an entry that disagrees with a directory that holds heals, a
        # session that does not hold (or that another version wrote) keeps its stored entry and its directory, and
        # a session directory the index does not own is admitted again where it holds, for retention to keep or
        # let go. An offline build reads nothing again and carries every stored entry forward as it is.
        index, found = heal_index(agent, index, session)
    orders = read_orders(docs, canonical_sha)
    omitted = []

    bars_doc = build_bars(data, canonical_sha, provided=bars,
                          retained=retained_rows(docs / EVIDENCE_DIR) if offline else None)
    bars_raw = encode(bars_doc)
    if len(bars_raw) > BARS_MAX_BYTES:
        omitted.append({"role": "bars", "reason": BARS_OMITTED, "bytes": len(bars_raw)})
        bars_doc, bars_raw = None, None

    universe_doc = universe_file(data, canonical_sha, membership)
    universe_raw = encode(universe_doc)
    if len(universe_raw) > UNIVERSE_MAX_BYTES:
        raise Refusal(f"universe.json is over its {UNIVERSE_MAX_BYTES}-byte bound")
    charts = reader_charts(docs)
    pinned = pinned_names(docs, data)
    bindings = _bindings(docs, canonical_raw, data, orders)
    aside_names = set_aside_held(agent)
    # tonight's own entry is its directory's where that holds (its stored entry only where it does not), so the
    # manifest tonight supersedes is the one on disk
    old = _dict(index["sessions"].get(session))

    def assemble(exclude):
        """The night's files and manifest with the universe compared against the newest earlier session that
        tonight's retention keeps (``exclude``: the ones it lets go)."""
        changes = universe_block(agent, index, data, universe_doc, exclude)
        feed = build_feed(data, canonical_raw, bars=bars_doc, orders=orders, charts=charts, universe=changes)
        feed_raw = encode(feed)
        if len(feed_raw) > FEED_MAX_BYTES:
            raise Refusal(f"feed.json is over its {FEED_MAX_BYTES}-byte bound")
        raws = {"feed": feed_raw, "bars": bars_raw, "universe": universe_raw}
        for role, raw in raws.items():
            if raw is not None and names_pinned(raw, pinned):
                raise Refusal(f"{ROLE_FILES[role]} names an evidence object a feed file must not pin")
        files = [{"role": role, "path": f"{session_dir(session)}/{ROLE_FILES[role]}", "bytes": len(raw),
                  "sha256": _hash(raw)} for role, raw in raws.items() if raw is not None]
        counts = {**feed["candidates"]["counts"],
                  "bars_tickers": len(bars_doc["tickers"]) if bars_doc is not None else None,
                  "bars_missing": len(bars_doc["missing"]) if bars_doc is not None else None,
                  "universe_size": universe_doc["size"], "universe_changes": changes["changes"]["status"],
                  "breadth_revisions": feed["breadth_revisions"].get("differ_count")}

        def sealed_manifest(supersedes):
            built = manifest(data, bindings, orders, files, counts, supersedes=supersedes, omitted=omitted,
                             set_aside=aside_names)
            return built, encode(built)

        # A publication of a session the archive holds replaces its four files and names the manifest it
        # supersedes, whatever record it is bound to; only the same bytes written again name what the earlier
        # manifest named, and are then the same bytes.
        built, manifest_raw = sealed_manifest(None)
        if old:
            _, previous = _archived(agent, index, session, "feed") if old.get("data_sha256") == canonical_sha \
                else (None, None)
            built, manifest_raw = sealed_manifest(_dict(previous).get("supersedes"))
            if _hash(manifest_raw) != old.get("manifest_sha256"):
                built, manifest_raw = sealed_manifest({"manifest_sha256": old.get("manifest_sha256"),
                                                       "data_sha256": old.get("data_sha256"),
                                                       "published_at": old.get("published_at")})
        if len(manifest_raw) > MANIFEST_MAX_BYTES:
            raise Refusal(f"the manifest is over its {MANIFEST_MAX_BYTES}-byte bound")
        tonight = sum(len(raw) for raw in raws.values() if raw is not None) + len(manifest_raw)
        kept, evicted, before = plan_retention(agent, index, session, tonight)
        return changes, feed, raws, built, manifest_raw, tonight, kept, evicted, before

    exclude = frozenset()
    while True:
        changes, feed, raws, built, manifest_raw, tonight, kept, evicted, before = assemble(exclude)
        base = _dict(changes["changes"]["against"]).get("session")
        if base is None or base not in evicted:
            break
        exclude = exclude | set(evicted)          # never compared against a session tonight lets go
    changes = changes["changes"]
    run = data["run"]
    sessions = {name: entry for name, entry in index["sessions"].items() if name in kept and name != session}
    sessions[session] = {"manifest_sha256": _hash(manifest_raw), "bytes": tonight, "data_sha256": canonical_sha,
                         "published_at": run.get("published_at"), "version": VERSION}
    # what retention let go and is still to be removed: tonight's evictions, and an earlier night's whose
    # directory is still on disk. The index records them before anything is removed, so a removal that does not
    # finish is finished on the next derived night. An offline build removes nothing and carries the list as stored.
    earlier = [name for name in pending_removals(index) if name not in sessions and name != session]
    remove = [] if offline else sorted({*evicted, *(n for n in earlier if _present(agent / SESSIONS_DIR / n))})
    index_raw = encode_index(sessions, session, earlier if offline else remove)
    if len(index_raw) > INDEX_MAX_BYTES:
        raise Refusal(f"index.json is over its {INDEX_MAX_BYTES}-byte bound")
    return {"session": session, "data": data, "manifest": built, "manifest_raw": manifest_raw,
            "index_raw": index_raw, "kept": kept, "evicted": evicted, "sessions_before": before, "remove": remove,
            "set_aside": aside_names, "unowned": found["unowned"],
            # of the sessions tonight's index keeps: one retention lets go is named among the evicted alone
            **{name: [s for s in found[name] if s in kept] for name in FOUND if name != "unowned"},
            "files": {role: raw for role, raw in raws.items() if raw is not None}, "changes": changes,
            "feed": feed, "bars": bars_doc}


def _record(canonical_raw: bytes) -> dict:
    """The record as an unavailable manifest reads it: the decoded object, else one with an empty run block."""
    try:
        data = _decode(canonical_raw)
    except (ValueError, RecursionError):
        data = {}
    return data if isinstance(data, dict) and isinstance(data.get("run"), dict) else {"run": {}}


#: the fields an unavailable manifest copies from a record it could not read a feed from; a value the manifest's
#: schema refuses is written as null rather than make a latest.json the gate refuses
NULLABLE = ("session", "expected_session", "applicable_session", "published_at", "run_id", "rules_version")


def schema_safe(built: dict) -> dict:
    """An unavailable manifest with every copied field its schema refuses written as null (the freshness instants
    as a record with no session gives them), and sealed again."""
    root = schema()
    body = {k: v for k, v in built.items() if k != "content_sha256"}
    for name in NULLABLE:
        if schema_check.errors(body.get(name), root["properties"][name], root):
            body[name] = None
    source = dict(body["source"])
    if schema_check.errors(source.get("context_sha256"),
                           root["$defs"]["manifest_source"]["properties"]["context_sha256"], root):
        source["context_sha256"] = None
    body["source"] = source
    if schema_check.errors(body.get("freshness"), root["properties"]["freshness"], root):
        body["freshness"] = {"expected": freshness.expected({}), "rule": manifest_rule()}
    return sealed(body)


def unavailable(canonical_raw: bytes, docs, why: str) -> bytes:
    """The manifest written when the feed cannot be derived: bound to the bytes, saying so, naming no file, and
    within its schema whatever the record carries (``schema_safe()``)."""
    data = _record(canonical_raw)
    orders = read_orders(Path(docs), _hash(canonical_raw))
    bindings = _bindings(Path(docs), canonical_raw, data, orders)
    reason = (f"the agent feed could not be derived from this publication ({why}); the canonical record is "
              "unaffected, and the archived sessions are each still bound to their own record")
    aside = set_aside_held(Path(docs) / DIR)
    try:
        built = manifest(data, bindings, orders, [], None, status=UNAVAILABLE, reason=reason, set_aside=aside)
    except Exception:  # noqa: BLE001 -- a record the freshness instants cannot be read from: none are given
        built = manifest({"run": {}}, bindings, orders, [], None, status=UNAVAILABLE, reason=reason,
                         set_aside=aside)
    return encode(schema_safe(built))


# ------------------------------------------------------------- the archive ---
def _named_bytes(folder: Path) -> int:
    """The bytes a session counts against the archive's cap: its manifest and the files that manifest names, as
    they are on disk; the session's three role files where the manifest cannot be read for its names. Never
    through a link (a directory that is itself a link counts nothing), and never a file the manifest does not
    name: a stray in a kept session is named by the gate and must not make an older session give way."""
    try:
        if folder.is_symlink() or not folder.is_dir():
            return 0
        names = set(ROLE_FILES.values())
        try:
            listed = _decode(_regular(folder / MANIFEST_FILE, VERSION_READ_MAX_BYTES))["files"]
            names = {ROLE_FILES[named["role"]] for named in listed}
        except (OSError, ValueError, KeyError, TypeError, RecursionError):
            pass
        total = 0
        for name in (MANIFEST_FILE, *sorted(names)):
            path = folder / name
            if path.is_file() and not path.is_symlink():
                total += path.stat().st_size
        return total
    except OSError:
        return 0


def _remove_session(agent: Path, name: str) -> bool:
    """Remove one session directory retention let go, whatever it holds, never following a link; False when it
    could not all be removed. Retention is the only reason a session directory is ever removed."""
    folder = agent / SESSIONS_DIR / name
    try:
        if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
            folder.unlink()
        elif folder.is_dir():
            shutil.rmtree(folder)
        return True
    except OSError:
        return False


def unowned_sessions(agent: Path, owned) -> list:
    """The session directories under ``docs/agent/sessions`` the index does not own (``owned``): a session left
    by a removal that could not finish, or one whose entry was deleted by hand. Only session-named entries:
    anything else there is not the feed's to re-admit, and the gate's check names it."""
    folder = agent / SESSIONS_DIR
    if not folder.is_dir() or folder.is_symlink():
        return []
    return sorted(p.name for p in folder.iterdir() if SESSION.match(p.name) and p.name not in owned)


def _install(agent: Path, targets: dict) -> None:
    """Stage each ``{path: bytes}`` in a temporary directory under ``agent``, read it back, then replace the targets
    in order; a failed replacement restores the earlier bytes (and removes a file that was not there) and raises."""
    agent = Path(agent)
    for target in targets:
        _require(agent in target.parents, f"{target.name} is not under the feed's directory")
        for part in (target, *target.parents):
            if part == agent:
                break
            _require(not part.is_symlink(), f"{part.name} must not be a link")
    with tempfile.TemporaryDirectory(prefix=STAGING_PREFIX, dir=agent) as tmp:
        stage = Path(tmp)
        staged, previous, installed = {}, {}, []
        for i, (target, raw) in enumerate(targets.items()):
            staged[target] = stage / f"{i}.json"
            with staged[target].open("wb") as handle:
                handle.write(raw)
                handle.flush()
                os.fsync(handle.fileno())
            _require(staged[target].read_bytes() == raw, f"{target.name} did not read back")
            previous[target] = target.read_bytes() if target.exists() else None
        try:
            for target in targets:
                os.replace(staged[target], target)
                installed.append(target)
        except OSError:
            for target in reversed(installed):
                try:
                    if previous[target] is None:
                        target.unlink()
                    else:
                        staged[target].write_bytes(previous[target])
                        os.replace(staged[target], target)
                except OSError:
                    log.warning("Agent feed: %s could not be restored after a failed install.", target.name)
            raise


def install(docs, built: dict) -> dict:
    """Install one composed publication: the session's files, its manifest, the index, then ``latest.json``;
    then remove the sessions retention let go, and nothing else. Returns what the run log says."""
    agent = Path(docs) / DIR
    session = built["session"]
    folder = agent / SESSIONS_DIR / session
    _require(not agent.is_symlink() and not (agent / SESSIONS_DIR).is_symlink() and not folder.is_symlink(),
             "the feed archive must not be a link")
    created = not folder.exists()
    folder.mkdir(parents=True, exist_ok=True)
    targets = {folder / ROLE_FILES[role]: raw for role, raw in built["files"].items()}
    targets[folder / MANIFEST_FILE] = built["manifest_raw"]
    targets[agent / INDEX_FILE] = built["index_raw"]
    targets[agent / LATEST_FILE] = built["manifest_raw"]
    try:
        _install(agent, targets)
    except Exception:
        if created:
            try:
                folder.rmdir()
            except OSError:
                pass
        raise
    # a file of an earlier publication of this session that tonight's manifest does not name is not left to
    # read as tonight's
    for name in ROLE_FILES.values():
        stale = folder / name
        if stale not in targets and _present(stale):
            stale.unlink()
    # only what retention let go is removed: tonight's evictions and an earlier night's removal that did not
    # finish. No session directory is ever removed because it does not hold.
    stranded = [name for name in built["remove"] if not _remove_session(agent, name)]
    if stranded != built["remove"]:
        try:
            index = _decode(built["index_raw"])
            _install(agent, {agent / INDEX_FILE: encode_index(index["sessions"], index["latest"], stranded)})
        except (OSError, ValueError, KeyError, TypeError) as exc:
            log.warning("Agent feed: index.json's pending removals could not be rewritten (%s); the next derived "
                        "night reads them again.", type(exc).__name__)
    return {"kept": built["kept"], "evicted": built["evicted"], "stranded": stranded,
            "finished": [name for name in built["remove"] if name not in built["evicted"] and name not in stranded],
            **{name: built[name] for name in FOUND}, "set_aside": built["set_aside"],
            "sessions_before": built["sessions_before"], "bytes": sum(built["kept"].values())}


def sentence(built: dict, archive: dict) -> str:
    counts, changes = built["manifest"]["counts"], built["changes"]
    sizes = ", ".join(f"{ROLE_FILES[role]} {len(raw)} bytes" for role, raw in built["files"].items())
    moved = (f"{changes['counts']['added']} in and {changes['counts']['removed']} out against "
             f"{changes['against']['session']}" if changes["counts"] else changes["status"])
    bars = (f"bars for {counts['bars_tickers']} tickers, {counts['bars_missing']} without"
            if counts["bars_tickers"] is not None else f"{BARS_FILE} left out ({BARS_OMITTED})")
    return (f"{counts['rows']} rows ({counts['reaction']} reaction, {counts['setting_up']} setting up, "
            f"{counts['also_quiet']} also quiet; {counts['tickets']} tickets); {sizes}; {bars}; universe {moved}; "
            f"archive {len(archive['kept'])} of {SESSIONS_MAX} sessions, {archive['bytes']} of {ARCHIVE_MAX_BYTES} bytes")


def _session_cap_lets_go(archive: dict) -> int:
    """How many sessions the session cap alone lets go tonight: those past ``SESSIONS_MAX``, counting tonight's."""
    return max(0, archive["sessions_before"] - SESSIONS_MAX)


def byte_cap_warns(archive: dict) -> bool:
    """Whether the byte cap took a session the session cap alone would have kept. A full count of sessions, its
    oldest giving way each night, is the archive's steady state and warns of nothing."""
    return len(archive["evicted"]) > _session_cap_lets_go(archive)


def byte_cap_took(archive: dict) -> list:
    """The sessions the byte cap took, oldest first. Eviction goes oldest first, so the session cap's own are the
    first of the evicted and the byte cap's the rest."""
    return list(archive["evicted"][_session_cap_lets_go(archive):])


def _log_archive(archive: dict) -> None:
    """The repairs, what was left for a person and the removals, once a night; for retention a warning only when
    the byte cap took a session. Never raises."""
    try:
        if archive.get("rederived"):
            log.warning("Agent feed: the index entries for %s were not their sessions' on disk and were read again "
                        "off each session's own manifest and files.", ", ".join(archive.get("rederived")))
        if archive.get("readmitted"):
            log.warning("Agent feed: %s re-admitted to the index: the index did not own the directory, which holds "
                        "its manifest and files.", ", ".join(archive.get("readmitted")))
        if archive.get(NOT_HOLDING):
            log.warning("Agent feed: the archived sessions %s do not hold: the directory, manifest or named files "
                        "are not what this code holds a session to. Each stays on disk and in the index as stored, "
                        "the publication gate names it, and nothing was removed: a person decides.",
                        ", ".join(archive.get(NOT_HOLDING)))
        if archive.get("unowned"):
            log.warning("Agent feed: the session directories %s are not in the index and do not hold. Each is left "
                        "on disk, the publication gate names it, and nothing was removed: a person decides.",
                        ", ".join(archive.get("unowned")))
        if archive.get(OTHER_VERSION):
            log.info("Agent feed: the archived sessions %s were written under another version; each is kept as "
                     "stored and is not judged by this code's rules.", ", ".join(archive.get(OTHER_VERSION)))
        if archive["stranded"]:
            log.warning("Agent feed: the session directories %s gave way to retention and could not be removed; "
                        "they are no longer indexed, index.json records each removal as pending, and the next "
                        "derived night finishes it. The publication gate names each until then.",
                        ", ".join(archive["stranded"]))
        if archive.get("finished"):
            log.info("Agent feed: removed the session directories %s, which an earlier night's retention let go "
                     "and could not remove.", ", ".join(archive["finished"]))
        if archive["evicted"]:
            log.info("Agent feed: %d session(s) gave way, oldest first (%s); git keeps them.",
                     len(archive["evicted"]), ", ".join(archive["evicted"]))
        if byte_cap_warns(archive):
            took = byte_cap_took(archive)
            log.warning("Agent feed: the byte cap took %d session(s) the session cap alone would have kept (%s); "
                        "the archive holds %d of %d bytes in %d of %d sessions.", len(took), ", ".join(took),
                        archive["bytes"], ARCHIVE_MAX_BYTES, len(archive["kept"]), SESSIONS_MAX)
    except Exception as exc:  # noqa: BLE001 -- a log line never fails the night
        log.warning("Agent feed archive could not be stated (%s).", type(exc).__name__)


#: what an offline build says of the rest of the archive, and the two refusals that are its own: a session that
#: would make another give way, and session directories with no index
OFFLINE_KEPT = ("built offline: every other index entry and session directory is left exactly as stored (an "
                "offline build reads no entry again, and admits, evicts and removes nothing)")
OFFLINE_FULL = ("the archive is at its bound, and this session would make another give way: an offline build "
                "never evicts or removes a session (the evening does); nothing was written")
OFFLINE_NO_INDEX = ("the feed archive has session directories and no index.json: an offline build does not repair "
                    "the archive (the evening rebuilds the index from the session manifests that hold); nothing "
                    "was written")


def write_publication(docs, *, bars=None, membership=None, offline=False) -> dict:
    """Derive the feed from the installed record and install it.

    ``bars`` is the run's frames as ``series_of`` rows by ticker, ``membership`` the symbols the run selected
    from. A staging directory a killed install left is removed first (``clear_staging()``), and an ``index.json``
    this code cannot read is set aside beside itself and the index rebuilt from the session manifests on disk
    (``set_aside_index()``). A derivation that fails for any reason installs ``latest.json`` as the
    ``unavailable`` manifest bound to the same bytes and leaves the archive as it was, but for an index set
    aside tonight, which is replaced by the one ``rebuild_index()`` gives (none where no session directory has a manifest). An
    install that fails raises, and the caller (``pipeline.publish_agent_feed()``) then removes a ``latest.json`` that is not this
    record's (``discard_unbound``).

    ``offline`` (the command line's build from committed files) refuses, with ``ValueError`` and nothing
    written, a record whose session the archive already holds: the evening that published it wrote it with the
    run's membership and frames, which committed files cannot give again. An offline build repairs nothing: it
    clears no staging directory, sets no index aside, reads no entry again, admits no session directory, and
    refuses (``OFFLINE_FULL``) where its session would make another give way. For a session the archive lacks it
    writes that session's files and its index entry, and leaves every other entry and directory exactly as
    stored. Returns what the run log says."""
    docs = Path(docs)
    canonical_raw = _regular(docs / DATA_FILE, MAX_SOURCE_BYTES)
    agent = docs / DIR
    _require(not agent.is_symlink(), "docs/agent must not be a link")
    if offline:
        refusal = offline_refusal(agent, canonical_raw)
        if refusal is not None:
            raise ValueError(refusal)
    agent.mkdir(parents=True, exist_ok=True)
    cleared, aside = [], None
    try:
        if not offline:
            cleared = clear_staging(agent)
            aside = set_aside_index(agent)
        built = compose(docs, canonical_raw, bars=bars, membership=membership, offline=offline,
                        stored=set_aside_stored(agent, aside))
        _check_built(built)
        failure = None
    except Refusal as exc:
        failure = str(exc)
    except Exception as exc:  # noqa: BLE001 -- named in the file and the log; the record is unaffected
        failure = type(exc).__name__
    if failure is None and offline and built["evicted"]:
        raise ValueError(OFFLINE_FULL)
    if cleared:
        log.warning("Agent feed: removed the staging directories %s, left by an install that did not finish.",
                    ", ".join(cleared))
    if failure is not None:
        targets = {agent / LATEST_FILE: unavailable(canonical_raw, docs, failure)}
        # an index set aside tonight is replaced by the one the session manifests on disk give, so the archive is
        # never left without one; nothing else of the archive is touched on an unavailable night
        again = rebuild_index(agent, set_aside_stored(agent, aside)) if aside is not None else {"sessions": {}}
        rebuilt = again["sessions"]
        if rebuilt:
            targets[agent / INDEX_FILE] = encode_index(rebuilt, max(rebuilt), again["pending_removal"])
        _install(agent, targets)
        if aside is not None:
            log.warning("Agent feed: index.json could not be read and was set aside as %s; %s", aside,
                        f"an index.json rebuilt from the {len(rebuilt)} session manifests on disk was written."
                        if rebuilt else "no session directory on disk has a manifest, so no index.json was written.")
        return {"status": UNAVAILABLE, "failure": failure, "set_aside": aside,
                "sentence": f"unavailable ({failure}); latest.json says so and is bound to this record"
                            + (f"; index.json set aside as {aside}" + (" and rebuilt" if rebuilt else ", none written")
                               if aside else "")}
    archive = install(docs, built)
    if aside is not None:
        log.warning("Agent feed: index.json could not be read and was set aside as %s; tonight's index.json was "
                    "written from the session manifests on disk and tonight's session.", aside)
    _log_archive(archive)
    return {"status": DERIVED, "failure": None, "session": built["session"], "archive": archive,
            "counts": built["manifest"]["counts"], "set_aside": aside,
            "sentence": sentence(built, archive) + (f"; index.json set aside as {aside} and rebuilt" if aside else "")
                        + (f"; {OFFLINE_KEPT}" if offline else "")}


def offline_refusal(agent: Path, canonical_raw: bytes) -> str | None:
    """Why an offline build may not write this record's feed, in fixed words; None where it may: the archive's
    index names the record's session, or its directory is on disk, or the index cannot be read, or there are
    session directories and no index at all. An offline build writes one session the archive lacks and repairs
    nothing."""
    try:
        session = _dict(_decode(canonical_raw).get("run")).get("session")
    except (ValueError, AttributeError, RecursionError):
        return None                         # compose() names a record it cannot read
    if not (isinstance(session, str) and SESSION.match(session)):
        return None
    if _present(agent / INDEX_FILE):
        try:
            if session in read_index(agent)["sessions"]:
                return (f"the archive already holds session {session}: an offline build never replaces a session's "
                        "files, which the evening wrote with the run's membership and frames; nothing was written")
        except Refusal:
            return ("the feed archive's index.json cannot be read: an offline build does not repair the archive "
                    "(the evening sets the index aside and rebuilds it); nothing was written")
    elif unowned_sessions(agent, ()):
        return OFFLINE_NO_INDEX
    if _present(agent / SESSIONS_DIR / session):
        return (f"the archive's sessions/{session} is already on disk: an offline build never replaces a session's "
                "files; nothing was written")
    return None


def discard_unbound(docs) -> list:
    """Remove a ``latest.json`` that is not bound to the record installed beside it, and name what went. The
    archived sessions stay: each is bound to its own record. A link is removed, never followed."""
    docs = Path(docs)
    latest = docs / DIR / LATEST_FILE
    if not _present(latest):
        return []
    try:
        bound = (not latest.is_symlink()
                 and _decode(_regular(latest, MANIFEST_MAX_BYTES))["source"]["data_sha256"]
                 == _hash((docs / DATA_FILE).read_bytes()))
    except (OSError, ValueError, KeyError, TypeError):
        bound = False
    if bound:
        return []
    try:
        latest.unlink()
    except OSError:
        # a directory under that name cannot be unlinked: it is left, the gate names it, and the night stands
        return []
    return [f"{DIR}/{LATEST_FILE}"]


# ------------------------------------------------------------- the checks ----
def schema() -> dict:
    root = json.loads(SCHEMA_FILE.read_text())
    schema_check.check_definitions(root)
    return root


def problems(value, kind: str) -> list:
    """Where ``value`` does not meet its schema (``manifest``, ``feed``, ``bars``, ``universe`` or ``index``),
    and for a manifest whether it holds its own hash."""
    root = schema()
    found = schema_check.errors(value, root if kind == "manifest" else {"$ref": f"#/$defs/{kind}"}, root)
    if kind == "manifest" and isinstance(value, dict) and not seal_holds(value):
        found.append("$: content_sha256 is not the hash of the rest")
    return found


def ticket_level_problems(feed: dict) -> list:
    """Where a row of a schema-valid ``feed.json`` says it is a ticket and its ``levels`` do not meet the schema's
    ``ticket_levels`` definition. The schema's subset has no conditional, so the definition is applied here: a
    ticket row names its trigger, limit, stop and whole share count, or it is not one to publish."""
    root, found = schema(), []
    for where in LISTS:
        for i, row in enumerate(feed["candidates"][where]):
            if row["ticket"]:
                found += schema_check.errors(row.get("levels"), {"$ref": "#/$defs/ticket_levels"}, root,
                                             f"$.candidates.{where}[{i}].levels")
    return found


def _check_built(built: dict) -> None:
    """What is about to be installed, held to the schema and to itself before anything is replaced. A refusal
    names the file and the rule in fixed words; what failed is in the run log, never in the published reason."""
    values = [("manifest", built["manifest"]), ("feed", built["feed"]),
              ("universe", _decode(built["files"]["universe"])), ("index", _decode(built["index_raw"]))]
    if built["bars"] is not None:
        values.append(("bars", built["bars"]))
    for kind, value in values:
        found = problems(value, kind)
        if found:
            log.warning("Agent feed: %s fails its schema at %s.", kind, "; ".join(found[:3]))
            raise Refusal(f"{kind} fails its schema")
        if kind == "feed" and ticket_level_problems(value):
            log.warning("Agent feed: a ticket row's levels are not a ticket's at %s.",
                        "; ".join(ticket_level_problems(value)[:3]))
            raise Refusal("a ticket row does not name its trigger, limit, stop and share count")
        names = credential_names(value)
        if names:
            log.warning("Agent feed: %s names %s, which the secret scan reads as a credential's.", kind,
                        ", ".join(names[:3]))
            raise Refusal(f"{kind} uses a property name the secret scan reads as a credential's")


def another_version(raw: bytes) -> int | None:
    """The version a manifest (or an index) says it was written under, when that is a whole number of one or more
    that this code does not write: an earlier one (the morning after a merge that moved ``VERSION``) or a later
    one (after a rollback). Such a file keeps its own versioned meaning: it is held to its binding to the record
    (an index: to its shape), never to this schema."""
    try:
        value = json.loads(raw)
    except (ValueError, RecursionError):
        return None
    version = value.get("version") if isinstance(value, dict) else None
    return version if type(version) is int and version >= 1 and version != VERSION else None


def earlier_version(raw: bytes) -> int | None:
    """``another_version()`` where that version is an earlier one than this code writes."""
    version = another_version(raw)
    return version if version is not None and version < VERSION else None


def served(docs) -> tuple:
    """The feed's files a reader's browser or agent is asked for tonight, relative to ``docs/``: ``latest.json``,
    ``index.json`` when there is one, and the session the manifest names. Older sessions are named by their
    hashes in the index and are not listed."""
    docs = Path(docs)
    agent = docs / DIR
    if not _present(agent / LATEST_FILE):
        return ()
    names = [f"{DIR}/{LATEST_FILE}"]
    if (agent / INDEX_FILE).is_file():
        names.append(f"{DIR}/{INDEX_FILE}")
    # the schema and the guide the manifest's `urls` name: Pages must serve the files themselves
    names += [name for name in GUIDE_FILES if (docs / name).is_file()]
    try:
        raw = (agent / LATEST_FILE).read_bytes()
        latest = json.loads(raw)
        if latest.get("status") == DERIVED or another_version(raw) is not None:
            if (agent / session_dir(latest["session"]) / MANIFEST_FILE).is_file():
                names.append(f"{DIR}/{session_dir(latest['session'])}/{MANIFEST_FILE}")
            names += [f"{DIR}/{f['path']}" for f in latest["files"]]
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    return tuple(names)


def _same(found: list, condition, message: str) -> None:
    if not condition:
        found.append(message)


def _orders_data(night: dict) -> dict:
    """An orders.json reading's facts, without this code's own words: what the gate holds to the committed file."""
    return {name: _dict(night).get(name)
            for name in ("status", "sha256", "version", "mode", "trade_allowed", "reasons", "earlier_version")}


def _stray(name: str) -> str:
    if name.startswith(f"{INDEX_FILE}{UNREADABLE_SUFFIX}"):
        return (f"agent/{name} is named as a set-aside index.json, but its name is not the first {SET_ASIDE_HEX} "
                "hex of its own SHA-256, or it is not a regular file within its bound, or index.json does not read")
    if name.startswith(STAGING_PREFIX):
        return f"agent/{name} is a staging directory an install that did not finish left"
    return (f"agent/{name} is not the feed's: the archive holds latest.json, index.json and the files its indexed "
            "sessions' manifests name")


def index_fields(index: dict, session=None) -> list:
    """Every way an index of this version does not state its own fields: ``as_of`` its newest session, ``latest``
    the session ``latest.json`` names (``session``; one of its own sessions where there is no derived
    ``latest.json``), ``sessions_max`` and ``bytes_max`` the archive's bounds, and no pending removal of a session
    it still holds."""
    out: list = []
    sessions = index["sessions"]
    _same(out, bool(sessions) and index.get("as_of") == max(sessions, default=None),
          "agent/index.json's as_of is not its newest session")
    if session is not None:
        _same(out, index.get("latest") == session, "agent/index.json's latest is not the session latest.json names")
    else:
        _same(out, index.get("latest") in sessions, "agent/index.json's latest is not one of its sessions")
    _same(out, index.get("sessions_max") == SESSIONS_MAX and index.get("bytes_max") == ARCHIVE_MAX_BYTES,
          "agent/index.json's sessions_max or bytes_max is not the archive's bound")
    _same(out, not any(name in sessions for name in _list(index.get("pending_removal"))),
          "agent/index.json names a pending removal of a session it holds")
    return out


def archive_problems(agent: Path, *, required: bool, session=None) -> tuple:
    """(every way the archive on disk is not its index's, the index or None, the problems confined to an archived
    session other than ``session``): an index that cannot be read (or is absent, where ``required``) or does not
    state its own fields (``index_fields()``); each indexed session whose directory does not hold
    (``session_state()``) or whose entry is not what its directory gives (``session_entry()``); and every path
    under ``docs/agent`` that is neither latest.json, index.json nor an indexed session's manifest or named files
    -- a staging directory an install that did not finish left, a session the index does not own, a link. A
    session whose manifest another version wrote is held to its entry's ``manifest_sha256`` alone, and nothing
    inside its directory is judged; an ``index.json`` another version wrote is held to its shape alone
    (``_index_shape()``), never to this schema or to this code's bounds. With no ``index.json`` that reads, the
    sessions are the directories ``rebuild_index()`` gives, as the evening would rebuild them: one that does not
    hold is named as such, and only a directory with no manifest to name is a stray. An index set aside as
    unreadable (``set_aside_holds()``) is evidence, not a fault, while ``index.json`` reads or is absent.
    ``session`` is the session a derived ``latest.json`` names: a problem inside any other session's directory
    is one of ``others``, which never stops tonight's own files from being checked. With the standard library
    alone."""
    out: list = []
    tagged: dict = {}

    def add(message: str, where=None) -> None:
        out.append(message)
        tagged[message] = where

    path = agent / INDEX_FILE
    index = None
    index_reads = not _present(path)
    if _present(path):
        try:
            raw = _regular(path, INDEX_MAX_BYTES)
            index = _decode(raw)
            other = another_version(raw) is not None
            found = [] if other else problems(index, "index")
            if found:
                add("agent/index.json: " + "; ".join(found[:3]))
                index = None
            elif not _index_shape(index):
                add("agent/index.json cannot be read: its sessions are not session dates with entries")
                index = None
            else:
                index_reads = True
                for message in ([] if other else index_fields(index, session)):
                    add(message)
        except (OSError, ValueError, RecursionError):
            add("agent/index.json cannot be read")
            index = None
    elif required:
        add("agent/index.json is absent")
    allowed, whole = {LATEST_FILE, INDEX_FILE, SESSIONS_DIR}, set()
    if index_reads:
        allowed.update(set_aside_held(agent))
    # with no index that reads, the archive is what the evening would rebuild: every session directory on disk
    entries = index["sessions"] if index is not None else rebuild_index(agent)["sessions"]
    for name, entry in entries.items():
        folder = f"{SESSIONS_DIR}/{name}"
        state, got = session_state(agent, name)
        if state == OTHER_VERSION:
            if not manifest_is_indexed(agent, name, entry):
                add(f"agent/{folder}: the manifest another version wrote is not the one its index entry names", name)
            whole.add(folder)
            continue
        if got is None:
            add(f"agent/{folder} is not the session its index entry names: its directory, manifest or "
                "named files do not hold", name)
            whole.add(folder)
            continue
        if got != entry:
            add(f"agent/index.json's entry for {name} is not its session's manifest and files", name)
        allowed.add(folder)
        allowed.add(f"{folder}/{MANIFEST_FILE}")
        manifest_value = _decode((agent / folder / MANIFEST_FILE).read_bytes())
        allowed.update(f["path"] for f in manifest_value["files"])

    def of(name: str):
        parts = name.split("/")
        return parts[1] if len(parts) > 1 and parts[0] == SESSIONS_DIR and SESSION.match(parts[1]) else None

    def walk(folder: Path, rel: str) -> None:
        for p in sorted(folder.iterdir()):
            name = f"{rel}{p.name}"
            if p.is_symlink():
                add(f"agent/{name} is a link", of(name))
            elif name in whole:
                continue
            elif name not in allowed:
                add(_stray(name), of(name))
            elif p.is_dir():
                walk(p, f"{name}/")
    if agent.is_dir():
        walk(agent, "")
    others = [m for m in out if tagged[m] is not None and tagged[m] != session]
    return out, index, others


def check(docs) -> list:
    """Every way the feed on disk is not the committed record's, with the standard library alone: the publication
    gate's check. An absent ``latest.json`` leaves the archive alone to check. A manifest another code version
    wrote (earlier, or later after a rollback) is held to its binding alone. The whole archive is held to its
    index (``archive_problems()``), whatever tonight's status, and the manifest's ``index_set_aside`` to the index
    files set aside on disk (``set_aside_held()``), exactly. A problem in an archived session other than tonight's
    is named and never stops tonight's own checks: tonight's files are still held to the manifest and to the
    record. Nothing is compared against this code's own sentences, so a merge that rewords one does not turn the
    gate red before the next evening rewrites the feed."""
    return _gate(docs)[0]


def gate(docs) -> tuple:
    """(``check()``'s problems, whether tonight's own files may still be compared with the bytes Pages serves):
    true where nothing is wrong, and where every problem is confined to an archived session other than the one
    ``latest.json`` names, so the publisher still asks for ``latest.json``, ``index.json`` and tonight's session
    while it names the problem."""
    found, others = _gate(docs)
    return found, all(message in others for message in found)


def _gate(docs) -> tuple:
    """(every problem, the ones confined to an archived session other than tonight's)."""
    docs = Path(docs)
    agent = docs / DIR
    latest = agent / LATEST_FILE
    if agent.is_symlink():
        return ["docs/agent is a link"], []
    if _present(agent) and not agent.is_dir():
        return ["docs/agent is not a directory"], []
    if not _present(latest):
        # a failed install removes a latest.json that is not this record's: the archive it leaves is still served
        found, _, others = archive_problems(agent, required=False) if agent.is_dir() else ([], None, [])
        return found, others
    out: list = []
    others: list = []
    try:
        latest_raw = _regular(latest, MANIFEST_MAX_BYTES)
        canonical_raw = _regular(docs / DATA_FILE, MAX_SOURCE_BYTES)
        canonical_sha = _hash(canonical_raw)
        if another_version(latest_raw) is not None:
            bound = _dict(_dict(json.loads(latest_raw)).get("source")).get("data_sha256") == canonical_sha
            return ([] if bound else ["agent/latest.json is not bound to data.json"]), []
        built = _decode(latest_raw)
        found = problems(built, "manifest")
        if found:
            return ["agent/latest.json: " + "; ".join(found[:3])], []
        if built["source"]["data_sha256"] != canonical_sha or built["source"]["data_bytes"] != len(canonical_raw):
            return ["agent/latest.json is not bound to data.json"], []
        _same(out, encode(built) == latest_raw, "agent/latest.json is not in its canonical encoding")
        record = _record(canonical_raw)
        reader_raw = _optional(docs / READER_FILE, MAX_COMPANION_BYTES)
        _same(out, built["source"]["reader_sha256"] == (_hash(reader_raw) if reader_raw is not None else None),
              f"agent/latest.json's reader_sha256 is not the committed {READER_FILE}'s")
        _same(out, built["source"]["picks_sha256"] == picks_binding(docs, record),
              f"agent/latest.json's picks_sha256 is not the committed {PICKS_FILE}'s (null on a dry run)")
        _same(out, built["source"]["dry_run"] is bool(_dict(record.get("run")).get("dry_run"))
              and built["source"]["fixture"] is bool(record.get("fixture")),
              "agent/latest.json's dry_run or fixture is not the record's")
        orders = read_orders(docs, canonical_sha)
        _same(out, built["source"]["orders_sha256"] == orders["orders_sha256"],
              "agent/latest.json's orders_sha256 is not the committed orders.json's")
        _same(out, built["mode"] == orders["mode"], "agent/latest.json's mode is not the committed orders.json's")
        found, index, others = archive_problems(agent, required=built["status"] == DERIVED,
                                                session=built["session"] if built["status"] == DERIVED else None)
        out += found
        _same(out, built["index_set_aside"] == set_aside_held(agent),
              "agent/latest.json's index_set_aside is not the index files set aside under docs/agent")
        if built["status"] == UNAVAILABLE:
            _same(out, built["files"] == [], "an unavailable manifest names files")
            return out, others
        data = _decode(canonical_raw)
        session = built["session"]
        _same(out, session == _dict(data.get("run")).get("session"), "the manifest's session is not the record's")
        # what a reader judges freshness and the entry session by: the manifest's own copies of the record
        for name, path in MANIFEST_COPIED:
            want = data
            for step in path:
                want = _dict(want).get(step)
            _same(out, built.get(name) == want, f"the manifest's {name} is not the record's")
        _same(out, freshness_data(built["freshness"]["expected"]) == freshness_data(freshness.expected(data)),
              "the manifest's freshness instants are not the record's")
        folder = agent / SESSIONS_DIR / session
        if agent.joinpath(SESSIONS_DIR).is_symlink() or folder.is_symlink():
            return out + ["the feed's session directory is a link"], others
        _same(out, _optional(folder / MANIFEST_FILE, MANIFEST_MAX_BYTES) == latest_raw,
              "agent/latest.json is not the session's manifest.json")
        if index is None:
            return out, others
        _same(out, _dict(index["sessions"].get(session)).get("manifest_sha256") == _hash(latest_raw)
              and index["sessions"][session].get("data_sha256") == canonical_sha,
              "agent/index.json does not name this manifest for the session")
        omitted = {o["role"] for o in built["omitted"]}
        _same(out, sorted(f["role"] for f in built["files"]) == sorted(r for r in ROLE_FILES if r not in omitted),
              "the manifest does not name the session's files")
        docs_of = {}
        for named in built["files"]:
            role = named["role"]
            if named["path"] != f"{session_dir(session)}/{ROLE_FILES[role]}":
                out.append(f"the manifest names {named['path']} for {role}")
                continue
            raw = _regular(agent / named["path"], ROLE_MAX_BYTES[role])
            if len(raw) != named["bytes"] or _hash(raw) != named["sha256"]:
                out.append(f"agent/{named['path']} is not the bytes the manifest names")
                continue
            value = _decode(raw)
            found = problems(value, role)
            if found:
                out.append(f"agent/{named['path']}: " + "; ".join(found[:3]))
                continue
            _same(out, value["source"]["data_sha256"] == canonical_sha and value["session"] == session,
                  f"agent/{named['path']} is not bound to data.json")
            docs_of[role] = value
        # a problem in another archived session is named and stops nothing of tonight's: only a problem of
        # tonight's own (or of the index) leaves the rows unheld
        if [message for message in out if message not in others]:
            return out, others
        out += _held_to_record(data, docs_of, docs, index, built, orders)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError) as exc:
        out.append(f"the agent feed cannot be read ({type(exc).__name__}: {exc})"[:300])
    return out, others


#: the ``orders`` a row of each list's ticket is filed under in ``orders.json`` (its ``setup_type``)
LIST_KINDS = {"reaction": "burst", "setting_up": "anticipation", "also_quiet": "anticipation"}
#: a universe block's facts, without this code's own sentence: what the gate derives again
UNIVERSE_DATA = ("session", "identity", "size", "source_kind", "membership", "file")
CHANGES_DATA = ("status", "against", "added", "removed", "counts")


def _universe_data(block: dict) -> dict:
    return {**{name: block.get(name) for name in UNIVERSE_DATA},
            "changes": {name: _dict(block.get("changes")).get(name) for name in CHANGES_DATA}}


def _held_to_record(data: dict, docs_of: dict, docs: Path, index: dict, built: dict, orders: dict) -> list:
    """The feed's own statements that committed files can show again without the repository's dependencies."""
    out: list = []
    agent = docs / DIR
    feed, universe, bars = docs_of["feed"], docs_of["universe"], docs_of.get("bars")
    lists = {name: [r["ticker"] for r in feed["candidates"][name]] for name in LISTS}
    want = {name: [] for name in LISTS}
    for where, row in candidate_rows(data):
        want[where].append(_dict(row).get("ticker"))
    _same(out, lists == want, "the feed's rows are not the record's candidates, in the record's order")
    if lists != want:
        return out
    rows = [r for where in LISTS for r in feed["candidates"][where]]
    recorded = {name: [] for name in LISTS}
    for where, row in candidate_rows(data):
        recorded[where].append(_dict(row))
    night = feed["night"]
    _same(out, night["light"] == _dict(_dict(data.get("breadth")).get("regime")).get("verdict"),
          "the feed's light is not the record's regime verdict")
    _same(out, night["entry_window"] == entry_window(data), "the feed's entry window is not the record's")
    _same(out, brief._pick(night["account"], ACCOUNT_FIELDS) == brief._pick(_dict(data.get("account")), ACCOUNT_FIELDS),
          "the feed's account is not the record's")
    _same(out, _dict(night["funnel"]).get("regime") == _dict(data.get("funnel")).get("regime"),
          "the feed's funnel regime is not the record's")
    _same(out, registry_data(night["event_registry"]) == registry_data(event_registry(data)),
          "the feed's event registry coverage or review date is not the record's")
    _same(out, all(r.get(name) == rec.get(name) for r, rec in zip(feed["candidates"]["reaction"], recorded["reaction"])
                   for name in ("grade", "grade_mechanical", "score"))
          and all(r.get("bar") == brief._pick(rec, brief.BAR)
                  for r, rec in zip(feed["candidates"]["reaction"], recorded["reaction"])),
          "a reaction row's grade, mechanical grade, score or bar is not the record's")
    for where in ("reaction", "setting_up"):
        for r, rec in zip(feed["candidates"][where], recorded[where]):
            levels, plan_of = r.get("levels"), _dict(rec.get("plan"))
            if plan_of:
                held = (_dict(levels).get("source") == "record"
                        and {name: _dict(levels).get(name) for name in HELD_LEVELS} == recorded_levels(plan_of))
                _same(out, held, f"{r['ticker']}'s trigger, limit, stop or share count is not its recorded plan's")
            else:
                _same(out, levels is None or (where == "reaction" and levels.get("source") == "derived"
                                              and not any(name in levels for name in DERIVED_DROPPED)),
                      f"{r['ticker']} has no recorded plan and its levels are not derived ones without a size")
            want_ticket = orders["ticket_levels"].get((LIST_KINDS[where], r["ticker"])) if r["ticket"] else None
            if want_ticket is not None:
                _same(out, {name: _dict(levels).get(name) for name in HELD_LEVELS} == want_ticket,
                      f"{r['ticker']}'s ticket levels are not the committed orders.json ticket's")
    trades = [t for t in _list(data.get("trades")) if isinstance(t, str)]
    _same(out, [r["ticker"] for r in feed["candidates"]["reaction"] if r["ticket"]]
          == [r.get("ticker") for r in _list(data.get("bursts")) if reaction_ticket(_dict(r), trades)],
          "the feed's reaction tickets are not the record's trades")
    _same(out, [r["ticker"] for r in feed["candidates"]["setting_up"] if r["ticket"]]
          == [r.get("ticker") for r in _list(_dict(data.get("watchlist")).get("top"))
              if brief.is_ticket_plan(_dict(r).get("plan"))],
          "the feed's setting-up tickets are not the record's")
    _same(out, not any(r["ticket"] for r in feed["candidates"]["also_quiet"]), "an also-quiet row is a ticket")
    _same(out, all((r["levels_role"] == LEVELS_TICKET) is r["ticket"] for r in rows),
          "a row's levels are labelled a ticket's where it is not one, or research where it is")
    _same(out, not ticket_level_problems(feed),
          "a ticket row does not name its trigger, limit, stop and share count as numbers")
    # a ticket is the record's publication, never permission: each says what orders.json bound to it says
    _same(out, feed["mode"] == built["mode"] and feed["mode_basis"] == built["mode_basis"],
          "feed.json's mode is not its manifest's")
    _same(out, _orders_data(feed["night"]["orders"]) == _orders_data(orders["night"]),
          "the feed's reading of orders.json is not the committed orders.json's")
    _same(out, all(r.get("orders") == (ticket_orders(orders, LIST_KINDS[where], r["ticker"]) if r["ticket"] else None)
                   for where in LISTS for r in feed["candidates"][where]),
          "a ticket row's orders status is not the committed orders.json's")
    stages = record_stages(data)
    _same(out, all(r["funnel"]["stage"] == stages[where].get(r["ticker"])
                   for where in stages for r in feed["candidates"][where])
          and all(r["funnel"]["stage"] is None for r in feed["candidates"]["also_quiet"]),
          "a row's funnel stage is not the record's")
    quiet = _list(_dict(data.get("watchlist")).get("also_quiet"))
    _same(out, [r["levels"] for r in feed["candidates"]["also_quiet"]]
          == [{"source": "record_row", "trigger": _dict(q).get("trigger"), "stop": _dict(q).get("stop_primary")}
              for q in quiet], "an also-quiet row's levels are not the record's measured trigger and stop")
    _same(out, breadth_data(feed["breadth_revisions"]) == breadth_data(breadth_block(data)),
          "the feed's breadth revisions are not the record's")
    index_checks = check_index(data)
    _same(out, all(_names_held(r, index_checks, where) for where in LISTS for r in feed["candidates"][where]),
          "a row's check rows are not the record's")
    rows_of = {(where, _dict(row).get("ticker")): _dict(row) for where, row in candidate_rows(data)}
    for where in LISTS:
        for r in feed["candidates"][where]:
            chart = r["links"].get("reader_chart")
            if chart is None:
                continue
            want_chart = _dict(_dict(rows_of[(where, r["ticker"])].get("evidence")).get("reader_input")).get("chart_sha256")
            _same(out, isinstance(want_chart, str) and chart == f"{brief.SITE_URL}{EVIDENCE_DIR}/{want_chart}.png"
                  and (docs / EVIDENCE_DIR / f"{want_chart}.png").is_file(),
                  f"{r['ticker']}'s reader chart is not the record's retained image")
    counts = feed["candidates"]["counts"]
    _same(out, counts == {"reaction": len(feed["candidates"]["reaction"]),
                          "setting_up": len(feed["candidates"]["setting_up"]),
                          "also_quiet": len(feed["candidates"]["also_quiet"]), "rows": len(rows),
                          "tickets": sum(1 for r in rows if r["ticket"]),
                          "with_bars": sum(1 for r in rows if r["bars"]["n"]),
                          "without_bars": sum(1 for r in rows if not r["bars"]["n"])}
          and all(built["counts"].get(name) == value for name, value in counts.items()),
          "the feed's counts are not its rows' or its manifest's")
    run_universe = _dict(_dict(data.get("run")).get("universe"))
    _same(out, built["counts"].get("universe_size") == run_universe.get("size")
          and built["counts"].get("universe_changes") == feed["universe"]["changes"]["status"],
          "the manifest's universe size or change status is not the record's or the feed's")
    _same(out, [universe.get(name) for name in ("identity", "size", "source_kind", "label", "captured_at")]
          == [run_universe.get("identity"), run_universe.get("size"), run_universe.get("source_kind"),
              brief._text(run_universe.get("label")), run_universe.get("fetched_at")],
          "universe.json is not the record's run.universe")
    if universe["symbols"] is not None:
        _same(out, universe["status"] == MEMBERSHIP_RETAINED
              and identity(universe["symbols"]) == run_universe.get("identity")
              and len(universe["symbols"]) == run_universe.get("size")
              and universe["symbols"] == sorted(set(universe["symbols"])),
              "universe.json's symbols are not the record's membership")
    else:
        _same(out, universe["status"] in (NOT_SUPPLIED, MEMBERSHIP_MISMATCH), "universe.json names no symbols it retains")
    # the base is the newest earlier session the archive holds whose membership reads, and the changes its
    # difference: derived again over the archive on disk. Where the session tonight was compared against is still
    # indexed and no longer holds, that is named already and its difference cannot be shown again: the block's
    # own facts are still held, the changes are not.
    said, again = _universe_data(feed["universe"]), _universe_data(universe_block(agent, index, data, universe))
    base = _dict(said["changes"].get("against")).get("session")
    if isinstance(base, str) and base in index["sessions"] and session_entry(agent, base) is None:
        said, again = {**said, "changes": None}, {**again, "changes": None}
    _same(out, said == again,
          "the feed's universe block or its changes are not what universe.json and the archive give")
    if bars is not None:
        _same(out, bars["sessions"] == BARS_SESSIONS and all(
            e["n"] == len(e["rows"]) <= BARS_SESSIONS and len(e.get("dates") or bars["axis"][-e["n"]:]) == e["n"]
            for e in bars["tickers"].values()), "bars.json does not count its own rows")
        _same(out, set(bars["tickers"]) | set(bars["missing"]) == set(tickers(data))
              and not set(bars["tickers"]) & set(bars["missing"]),
              "bars.json does not name every candidate once, with bars or with a reason")
        session = _dict(data.get("run")).get("session")
        for _, row in candidate_rows(data):
            series, ticker = _dict(row).get("series"), _dict(row).get("ticker")
            tail = _normal(series, session) if series else None
            if tail and ticker in bars["tickers"]:
                if [[r["date"], *[r[c] for c in BAR_COLUMNS]] for r in bars_rows(bars, ticker)] != tail:
                    out.append(f"bars.json's {ticker} is not the record's own series")
                    break
    _same(out, all(_summary_held(r, bars) for r in rows), "a row's bars summary is not bars.json's")
    _same(out, all(r["links"].get("bars") == (bars_pointer(r["ticker"])
                                              if bars is not None and r["ticker"] in bars["tickers"] else None)
                   for r in rows), "a row's bars link is not bars.json's")
    return out


def _summary_held(row: dict, bars) -> bool:
    """A row's ``bars`` summary against ``bars.json``'s own entry for the name: its count, its first and last
    session and its source, or why it has none."""
    try:
        return row["bars"] == _bars_summary(bars, row["ticker"])
    except (LookupError, TypeError):
        return False


def _names_held(row: dict, index: dict, where: str) -> bool:
    """A feed row's ``name_checks`` against the record's check blocks: what ``name_checks()`` gives for the name
    (each block's row verbatim, a row whose property names the secret scan reads as a credential's named as not
    carried), or, only where the row with those check rows would be over ``ROW_MAX_BYTES``, every carried row named
    as left out over the bound (``_bound()``); null exactly where no block carries a row."""
    value, want = row.get("name_checks"), name_checks(index, where, row.get("ticker"))
    if value == want:
        return True
    omitted = (None if want is None else
               {name: (None if got is None else {"status": NOT_CARRIED, "reason": ROW_CHECKS_OMITTED})
                for name, got in want.items()})
    return (want is not None and value == omitted
            and len(canonical({**row, "name_checks": want})) > ROW_MAX_BYTES)


def validate(docs) -> dict:
    """The full check, where the repository's dependencies are installed (the tests, ``--check``): ``check()``,
    then ``feed.json`` re-derived byte for byte from the committed record with the bars, the membership, the
    reader charts in ``docs/evidence`` and the archive on disk, ``universe.json`` re-derived, and every bar
    cross-checked against a retained source frame where one is on disk (a bar from the evening's own frames is
    held there and nowhere else: committed files carry no other copy of it)."""
    docs = Path(docs)
    agent = docs / DIR
    found = check(docs)
    _require(not found, "; ".join(found[:5]))
    latest_raw = _regular(agent / LATEST_FILE, MANIFEST_MAX_BYTES)
    latest = _decode(latest_raw)
    if latest["status"] != DERIVED or another_version(latest_raw) is not None:
        return latest
    canonical_raw = _regular(docs / DATA_FILE, MAX_SOURCE_BYTES)
    data = _decode(canonical_raw)
    canonical_sha = _hash(canonical_raw)
    raws = {f["role"]: _regular(agent / f["path"], ROLE_MAX_BYTES[f["role"]]) for f in latest["files"]}
    universe = _decode(raws["universe"])
    bars = _decode(raws["bars"]) if "bars" in raws else None
    expected_universe = universe_file(data, canonical_sha, universe["symbols"])
    if universe["status"] == MEMBERSHIP_MISMATCH and universe["symbols"] is None:
        expected_universe = with_status(expected_universe, MEMBERSHIP_MISMATCH)
    _require(universe == expected_universe, "universe.json differs from its derivation")
    expected = build_feed(data, canonical_raw, bars=bars, orders=read_orders(docs, canonical_sha),
                          charts=reader_charts(docs),
                          universe=universe_block(agent, read_index(agent), data, expected_universe))
    _require(encode(expected) == raws["feed"], "feed.json differs from its derivation")
    if bars is not None:
        read = retained_rows(docs / EVIDENCE_DIR)
        for _, row in candidate_rows(data):
            rows = read(row)
            ticker = row["ticker"]
            if rows and ticker in bars["tickers"]:
                tail = _normal(rows, data["run"]["session"])
                got = [[r["date"], *[r[c] for c in BAR_COLUMNS]] for r in bars_rows(bars, ticker)]
                _require(got == tail, f"bars.json's {ticker} is not its retained source frame")
    return latest


def main(argv=None) -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Derive the agent feed from a docs directory's record.")
    parser.add_argument("--docs", default="docs", help="the directory holding data.json")
    parser.add_argument("--check", action="store_true", help="hold the installed feed to its derivation; write nothing")
    args = parser.parse_args(argv)
    docs = Path(args.docs)
    try:
        if args.check:
            latest = validate(docs)
            print(f"agent feed current: status {latest['status']}, bound to data.json {latest['source']['data_sha256']}")
            return 0
        result = write_publication(docs, offline=True)
    except (OSError, ValueError) as exc:
        print(f"agent feed: {exc}", file=sys.stderr)
        return 1
    print(f"agent feed: {result['sentence']}")
    return 0 if result["status"] == DERIVED else 2


if __name__ == "__main__":
    raise SystemExit(main())
