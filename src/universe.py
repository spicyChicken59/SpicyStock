"""Nasdaq security classification, not a prediction of today's price/volume.

Name/industry rules approximate a common-stock universe; they are not TC2000
membership. Directory quotes never decide which stocks reach the bar fetch.
The existing $3 policy is applied to actual session closes, with the existing
seed/explicit exceptions. Each scan owns its actual-session volume conditions.
Live/cache/seed transport and the explicit capacity bound remain in force.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import logging
import math
import os
import re
import tempfile
import time
import zlib
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

log = logging.getLogger(__name__)

SOURCE_URL = "https://api.nasdaq.com/api/screener/stocks?tableonly=true&limit=10000&download=true"
#: The reviewed seed: Bonde's rules are bypassed for a name listed here, and a
#: name listed here is in the universe even when the directory has no row for
#: it. The seed is also the whole universe under SCAN_UNIVERSE=seed and the
#: fallback when neither a live directory nor a valid cache can be had.
SEED_FILE = Path(__file__).resolve().parent.parent / "data" / "symbols.txt"
#: Existing implementation price policy, now read from the scan-session bar.
#: Seed/explicit choices retain their former exemption; not a universal Bonde rule.
MIN_PRICE = 3.0
#: Capacity safeguard, not strategy selection. Its liquidity ranking can exclude
#: a legitimate same-session breakout; all cuts are counted and publication is
#: degraded. Directory price/volume are used ONLY if this explicit bound binds.
MAX_DISCOVERY = 8000
SAMPLE_LIMIT = 8

DIRECTORY_CACHE = "universe-directory.json.gz"
DIRECTORY_CACHE_SCHEMA = 1
DIRECTORY_MAX_AGE = timedelta(days=7)
DIRECTORY_MAX_BYTES = 10 * 1024 * 1024
DIRECTORY_MIN_ROWS = 500
DIRECTORY_MAX_ROWS = 10_000
DIRECTORY_FIELDS = ("symbol", "name", "country", "sector", "industry", "lastsale", "volume")
DIRECTORY_TIMEOUT = (5, 45)
DIRECTORY_ATTEMPTS = 3
DIRECTORY_RETRY_PAUSES = (1, 3)
TRANSIENT_STATUSES = frozenset({500, 502, 503, 504})
#: What api.nasdaq.com is asked with. A BROWSER's User-Agent, on purpose and on
#: evidence: from a GitHub-hosted runner the endpoint holds every non-browser
#: string open, unanswered, until the read times out -- the pipeline's own
#: "SpicyStock/1.0 (...)", python-requests' default, and the honest
#: "Mozilla/5.0 (compatible; SpicyStock/1.0; +url)" form all did -- while this
#: string, from the same kind of runner IP, returned 7,139 listings in 1.2 s.
#: Read off probe run 34414747241 (9 Sep 2026): one header set per fresh
#: runner, each asked with requests and again with curl. Seven runners, five
#: timeouts, and the two that answered were the two that named a browser. Not
#: the size of the reply (a limit=25 request hung too), not the runner's
#: network (the same runners read nasdaqtrader.com in 0.3 s), not the TLS
#: client (requests and curl agreed on every row). The five evening runs that
#: timed out before it, on Linux and on macOS, were this and nothing else.
#: No Alpaca header is sent to a different provider.
DIRECTORY_HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"),
    "Accept": "application/json, text/plain, */*",
}

#: The backup listing: Nasdaq Trader's published symbol directory, the two
#: pipe-delimited files Nasdaq posts for programmatic use (every Nasdaq
#: listing, and every NYSE / NYSE American / NYSE Arca / Cboe listing). Asked
#: only when api.nasdaq.com does not answer: from 17 Dec 2026 every request
#: from a GitHub-hosted runner to that endpoint was held open until the 45 s
#: read timeout, three attempts a night, the browser User-Agent above
#: included. The files carry no sector, industry or country, so the rules
#: that read those fields read them off the newest valid api.nasdaq.com
#: capture (`REFERENCE_MAX_AGE`); a listing that capture lacks has no
#: industry and is refused as "unknown industry", the existing rule.
LISTINGS_URLS = (
    ("nasdaqlisted", "https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt", "Symbol"),
    ("otherlisted", "https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt", "ACT Symbol"),
)
LISTINGS_SOURCE = "https://www.nasdaqtrader.com/dynamic/SymDir/ nasdaqlisted.txt + otherlisted.txt"
LISTINGS_HEADERS = {"User-Agent": "SpicyStock/1.0 (public symbol directory)", "Accept": "text/plain"}
LISTINGS_TIMEOUT = (5, 30)
LISTINGS_MAX_ROWS = 20_000
LISTINGS_CACHE = "universe-listings.json.gz"
LISTINGS_CACHE_SCHEMA = 1
#: The oldest api.nasdaq.com capture whose sector/industry/country may
#: classify tonight's Nasdaq Trader listing. Past REFERENCE_WARN_AGE the run
#: says so, because every listing newer than the capture is refused.
REFERENCE_MAX_AGE = timedelta(days=90)
REFERENCE_WARN_AGE = timedelta(days=30)
#: The listing columns read; a file whose header lacks one is refused.
LISTINGS_COLUMNS = ("Security Name", "Test Issue", "ETF")
LISTINGS_TRAILER = "File Creation Time:"

_SYMBOL = re.compile(r"[A-Z]{1,5}")
#: What a directory name must say before the row is read as a common share.
#: Wider than "common stock" because NYSE rows carry whatever suffix the
#: listing agent typed -- "Class C Capital Stock", "Common New", "Class A
#: Subordinate Voting Shares" -- and a class pattern is safe only because
#: `_REJECT` still refuses the preferreds and depositary shares it also
#: matches. A name with no security wording at all ("Yum! Brands Inc.",
#: "Visa Inc.") is still refused and belongs in the seed if wanted: 60 such
#: otherwise-admissible US names on the 10 Sep 2026 directory.
_NAME = re.compile(r"\b(common stock|common shares|ordinary shares?|capital stock|common new"
                   r"|class [abc]\b.*\b(?:stock|shares))\b", re.I)
_REJECT = re.compile(r"\b(depositary|depository|ADR|ADS|preferred|preference|warrants?|rights?|units?|notes?|ETF|ETN|funds?)\b", re.I)
#: A trust, whatever else the name says: REITs and closed-end trusts list
#: "Common Shares of Beneficial Interest", which `_NAME` alone reads as common
#: stock. Refused; 25 previously admitted names on the 10 Sep 2026 directory.
_BENEFICIAL = re.compile(r"\bshares of beneficial interest\b", re.I)
#: Retained BKHA/EGHA/HCMA rows have operating-industry labels despite explicit
#: acquisition-corporation legal names. Match only Corp[.] / Corporation at
#: the end of the issuer name, optionally numbered as in the retained directory,
#: followed by a common/ordinary-share label. Generic acquisition, capital,
#: investment and holdings words are not a security classification.
_ACQUISITION_CORPORATION = re.compile(
    r"\bacquisition\s+corp(?:oration)?\.?(?:\s+[IVX]+)?\s+"
    r"(?:class\s+[ABC]\s+)?(?:common\s+stock|ordinary\s+shares?)\s*$", re.I)
_BIOTECH = re.compile(r"biotech|pharma|medicinal", re.I)
UNITED_STATES = "United States"
HEALTH_CARE_SECTOR = "Health Care"
BLANK_CHECK_INDUSTRY = "blank checks"
#: The two flags this module raises; a flag is a warning for the reader and
#: never a verdict. Nasdaq prefixes "Biotechnology:" onto several industries
#: that are not biotech at all (Agilent's is "Biotechnology: Laboratory
#: Analytical Instruments"). `foreign` is any row whose country is not
#: "United States", a BLANK country included, since the directory then does
#: not vouch for a US domicile either. On the 10 Sep 2026 directory, of the
#: 3,027 admitted names, 538 carry `biotech` and 481 carry `foreign`, 74 of
#: those with no country stated.
BIOTECH_FLAG = "biotech"
FOREIGN_FLAG = "foreign"

#: SCAN_UNIVERSE's spellings. "adaptive" is what the workflow variable has
#: said since the selector this replaces; it means the directory now.
MODES = {"directory": "directory", "adaptive": "directory", "seed": "seed"}
DEFAULT_MODE = "directory"

SOURCE_LIVE = "nasdaq directory live"
SOURCE_LISTINGS = "nasdaq trader directory live"
#: Both are tonight's own listing; a warning on either is a coverage note.
LIVE_SOURCES = (SOURCE_LIVE, SOURCE_LISTINGS)
SOURCE_CACHE = "nasdaq directory cache"
SOURCE_SEED = "seed file"
SOURCE_EXPLICIT = "explicit"

SEED_EXCEPTION = "seed exception"
CAPACITY_REASON = "discovery capacity"


class SymbolFileError(ValueError):
    """The seed file holds something that is not a ticker."""


class DirectoryRefused(ValueError):
    """A reply this module refused; the message is this module's own words."""


@dataclass(frozen=True)
class Universe:
    """What one run scans, and where the list came from.

    `names` holds a company name only for a symbol the directory listed; a
    seed or explicit name the directory lacks has no entry. `flags` holds a
    set for every symbol -- `biotech`, `foreign`, both or neither. `counts`
    is every exclusion reason with its count, plus `listed` (directory rows
    seen) and `admitted` (symbols kept); `warning` names a fallback or a
    bound that bit, and is None on a clean directory build.
    """
    symbols: list[str]
    names: dict[str, str]
    flags: dict[str, set[str]]
    source: str
    fetched_at: str | None
    counts: dict[str, int]
    label: str
    warning: str | None = None
    selection: dict = field(default_factory=dict)
    snapshot_sha256: str | None = None
    price_exempt: tuple[str, ...] = ()
    #: what each source that failed tonight raised, in this module's words
    #: ("api.nasdaq.com: ReadTimeout on all 3 attempts"); None when none failed
    detail: str | None = None

    @property
    def identity(self) -> str:
        return identity(self.symbols)


def mode() -> str:
    """'directory' or 'seed', from SCAN_UNIVERSE; both old spellings accepted."""
    value = os.getenv("SCAN_UNIVERSE", DEFAULT_MODE).strip().lower() or DEFAULT_MODE
    if value not in MODES:
        raise ValueError("SCAN_UNIVERSE must be 'directory' (or its old spelling 'adaptive') or 'seed'")
    return MODES[value]


def enabled() -> bool:
    """True when the directory is the universe; False for the seed alone."""
    return mode() == "directory"


def read_seed(path: Path | None = None) -> list[str]:
    """The checked-in symbol file, in file order.

    Blank lines and `#` comments are ignored; any other line that is not one
    A-Z ticker of one to five characters, or is a repeat, raises -- a typo must
    fail the run rather than quietly shrink the universe.
    """
    path = SEED_FILE if path is None else Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SymbolFileError(f"cannot read symbol file {path}: {exc}") from exc
    tickers: list[str] = []
    first_seen: dict[str, int] = {}
    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if not _SYMBOL.fullmatch(line):
            raise SymbolFileError(f"{path} line {lineno}: {line!r} is not a ticker "
                                  "(expected one A-Z symbol of 1-5 characters per line)")
        if line in first_seen:
            raise SymbolFileError(f"{path} line {lineno}: {line} is already listed on line {first_seen[line]}")
        first_seen[line] = lineno
        tickers.append(line)
    if not tickers:
        raise SymbolFileError(f"{path}: no symbols found")
    return tickers


# ------------------------------------------------------------- transport ----


def fetch_directory() -> list[dict]:
    """The live directory, or an exception; never a partial answer.

    The retry is for a genuinely transient transport or server failure, with
    a bounded wait. An access refusal (any status outside TRANSIENT_STATUSES)
    raises on the first attempt, and a reply short of DIRECTORY_MIN_ROWS is
    refused rather than scanned, because a failed refresh must never quietly
    approve an unclassified company.
    """
    for attempt in range(DIRECTORY_ATTEMPTS):
        try:
            log.info("Refreshing Nasdaq stock directory (attempt %s/%s)", attempt + 1, DIRECTORY_ATTEMPTS)
            response = requests.get(SOURCE_URL, headers=dict(DIRECTORY_HEADERS), timeout=DIRECTORY_TIMEOUT)
            response.raise_for_status()
            break
        except (requests.Timeout, requests.ConnectionError, requests.HTTPError) as exc:
            if isinstance(exc, requests.HTTPError) and (
                exc.response is None or exc.response.status_code not in TRANSIENT_STATUSES
            ):
                raise
            if attempt == DIRECTORY_ATTEMPTS - 1:
                raise
            log.warning("Directory request %s/%s failed (%s); retrying",
                        attempt + 1, DIRECTORY_ATTEMPTS, type(exc).__name__)
            time.sleep(DIRECTORY_RETRY_PAUSES[attempt])
    try:
        rows = response.json().get("data", {}).get("rows")
    except (ValueError, AttributeError):
        raise DirectoryRefused("reply was not the directory's JSON") from None
    if not isinstance(rows, list) or len(rows) < DIRECTORY_MIN_ROWS:
        raise DirectoryRefused("Nasdaq returned an incomplete stock directory")
    log.info("Nasdaq directory returned %s listings", len(rows))
    return rows


def _get_listing(url: str) -> str:
    """One Nasdaq Trader file's text, with the directory's retry rule."""
    for attempt in range(DIRECTORY_ATTEMPTS):
        try:
            response = requests.get(url, headers=dict(LISTINGS_HEADERS), timeout=LISTINGS_TIMEOUT)
            response.raise_for_status()
            break
        except (requests.Timeout, requests.ConnectionError, requests.HTTPError) as exc:
            if not _transient_directory_error(exc) or attempt == DIRECTORY_ATTEMPTS - 1:
                raise
            log.warning("Listing request %s/%s failed (%s); retrying",
                        attempt + 1, DIRECTORY_ATTEMPTS, type(exc).__name__)
            time.sleep(DIRECTORY_RETRY_PAUSES[attempt])
    raw = response.content
    if len(raw) > DIRECTORY_MAX_BYTES:
        raise DirectoryRefused("listing file exceeds the size limit")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise DirectoryRefused("listing file is not UTF-8") from None


def parse_listing(text: str, symbol_column: str) -> tuple[list[dict], int]:
    """Listings (symbol, name) and the count of test issues and ETFs set aside.

    The file must open with its documented header and close with Nasdaq's
    "File Creation Time:" line: a file cut short has no trailer and is refused
    whole, never scanned in part. Test issues are not securities and ETFs are
    not on the stocks screener this listing stands in for, so neither is a row.
    """
    lines = [line.rstrip("\r") for line in text.split("\n")]
    while lines and not lines[-1].strip():
        lines.pop()
    if len(lines) < 2 or not lines[-1].startswith(LISTINGS_TRAILER):
        raise DirectoryRefused("listing file has no File Creation Time trailer")
    header = lines[0].split("|")
    if symbol_column not in header or not all(column in header for column in LISTINGS_COLUMNS):
        raise DirectoryRefused("listing file header is not the documented one")
    rows, set_aside = [], 0
    for line in lines[1:-1]:
        cells = line.split("|")
        if len(cells) != len(header):
            raise DirectoryRefused("listing file has a malformed row")
        record = dict(zip(header, cells))
        if record["Test Issue"].strip() == "Y" or record["ETF"].strip() == "Y":
            set_aside += 1
            continue
        rows.append({"symbol": record[symbol_column].strip(), "name": record["Security Name"].strip()})
    return rows, set_aside


def fetch_listings() -> list[dict]:
    """Both Nasdaq Trader files as one listing, or an exception; never one alone."""
    rows: list[dict] = []
    set_aside = 0
    for name, url, column in LISTINGS_URLS:
        log.info("Reading Nasdaq Trader %s", name)
        found, skipped = parse_listing(_get_listing(url), column)
        rows += found
        set_aside += skipped
    if not DIRECTORY_MIN_ROWS <= len(rows) <= LISTINGS_MAX_ROWS:
        raise DirectoryRefused(f"Nasdaq Trader listing has {len(rows)} rows")
    log.info("Nasdaq Trader listing: %s rows (%s test issues and ETFs set aside)", len(rows), set_aside)
    return rows


def classified_listings(listings: list[dict], reference: list[dict]) -> list[dict]:
    """Tonight's listing, each row carrying a reference capture's fields.

    Membership is the listing's: a reference symbol tonight's files do not
    list is gone, and a listed symbol the reference lacks keeps its listing
    name with no sector, industry, country, price or volume, so `classify`
    refuses it as "unknown industry" unless it is a seed name. A symbol in
    both takes the reference row whole, so it is classified exactly as the
    screener directory classified it.
    """
    known: dict[str, dict] = {}
    for row in reference:
        if isinstance(row, dict) and isinstance(row.get("symbol"), str):
            known.setdefault(row["symbol"], row)
    rows = []
    for listing in listings:
        found = known.get(listing["symbol"])
        rows.append({key: found.get(key) for key in DIRECTORY_FIELDS} if found else
                    {**dict.fromkeys(DIRECTORY_FIELDS), "symbol": listing["symbol"], "name": listing["name"]})
    return rows


def failure(host: str, exc: BaseException) -> str:
    """What one source raised, in this module's words: a status, a class, or a refusal of ours."""
    if isinstance(exc, requests.HTTPError) and exc.response is not None:
        said = f"HTTP {exc.response.status_code}"
    elif isinstance(exc, DirectoryRefused):
        said = str(exc)
    else:
        said = type(exc).__name__
    if _transient_directory_error(exc):
        said += f" on all {DIRECTORY_ATTEMPTS} attempts"
    return f"{host}: {said}"


def _transient_directory_error(exc: Exception) -> bool:
    return isinstance(exc, (requests.Timeout, requests.ConnectionError)) or (
        isinstance(exc, requests.HTTPError) and exc.response is not None
        and exc.response.status_code in TRANSIENT_STATUSES)


CACHE_UNAVAILABLE = ("Live directory unavailable and no valid Nasdaq directory captured "
                     "within seven days; using the curated seed")


def _read_capture(docs: Path, now: datetime, *, name: str, schema: int, source_url: str,
                  max_age: timedelta, max_rows: int) -> tuple[list[dict], datetime, dict]:
    """A captured directory under `docs`, while it is younger than `max_age`; else ValueError."""
    try:
        path = docs / name
        if path.stat().st_size > DIRECTORY_MAX_BYTES:
            raise ValueError
        with gzip.open(path, "rb") as file:
            raw = file.read(DIRECTORY_MAX_BYTES + 1)
        if len(raw) > DIRECTORY_MAX_BYTES:
            raise ValueError
        cached = json.loads(raw)
        if (not isinstance(cached, dict)
                or type(cached.get("schema_version")) is not int
                or cached["schema_version"] != schema
                or cached.get("source_url") != source_url):
            raise ValueError
        captured = datetime.fromisoformat(cached["fetched_at"])
        if captured.tzinfo is None or captured.utcoffset() != timedelta(0):
            raise ValueError
        age = now - captured
        if not timedelta(0) <= age <= max_age:
            raise ValueError
        rows = cached["rows"]
        if (not isinstance(rows, list) or not DIRECTORY_MIN_ROWS <= len(rows) <= max_rows
                or not all(isinstance(row, dict) and all(key in row for key in DIRECTORY_FIELDS)
                           for row in rows)):
            raise ValueError
    except (OSError, ValueError, TypeError, KeyError, OverflowError, EOFError, zlib.error):
        raise ValueError(CACHE_UNAVAILABLE) from None
    return rows, captured, cached


def _read_directory_cache(docs: Path, now: datetime, max_age: timedelta = DIRECTORY_MAX_AGE
                          ) -> tuple[list[dict], datetime]:
    """A captured api.nasdaq.com directory, while it is younger than `max_age`."""
    rows, captured, _ = _read_capture(docs, now, name=DIRECTORY_CACHE, schema=DIRECTORY_CACHE_SCHEMA,
                                      source_url=SOURCE_URL, max_age=max_age, max_rows=DIRECTORY_MAX_ROWS)
    return rows, captured


def _read_listings_cache(docs: Path, now: datetime) -> tuple[list[dict], datetime, datetime]:
    """A captured, classified Nasdaq Trader listing younger than DIRECTORY_MAX_AGE, and its reference date."""
    rows, captured, cached = _read_capture(docs, now, name=LISTINGS_CACHE, schema=LISTINGS_CACHE_SCHEMA,
                                           source_url=LISTINGS_SOURCE, max_age=DIRECTORY_MAX_AGE,
                                           max_rows=LISTINGS_MAX_ROWS)
    try:
        reference = datetime.fromisoformat(cached["reference_fetched_at"])
        if reference.tzinfo is None or reference.utcoffset() != timedelta(0) or reference > captured:
            raise ValueError
    except (KeyError, TypeError, ValueError):
        raise ValueError(CACHE_UNAVAILABLE) from None
    return rows, captured, reference


def _write_capture(docs: Path, name: str, payload: dict) -> None:
    """Atomically write one gzip capture under `docs`, within the size limits."""
    raw = (json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
    if len(raw) > DIRECTORY_MAX_BYTES:
        raise ValueError("Directory cache exceeds the size limit")
    compressed = gzip.compress(raw, mtime=0)
    if len(compressed) > DIRECTORY_MAX_BYTES:
        raise ValueError("Compressed directory cache exceeds the size limit")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", dir=docs,
                                         prefix=".universe-directory-", suffix=".tmp", delete=False) as file:
            temporary = Path(file.name)
            file.write(compressed)
        temporary.replace(docs / name)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _fields(rows: list[dict]) -> list[dict]:
    return [{key: row.get(key) for key in DIRECTORY_FIELDS} for row in rows if isinstance(row, dict)]


def _save_directory_cache(docs: Path, rows: list[dict], fetched_at: str) -> None:
    """Atomically retain only the official fields the rules inspect."""
    _write_capture(docs, DIRECTORY_CACHE, {"schema_version": DIRECTORY_CACHE_SCHEMA, "source_url": SOURCE_URL,
                                           "fetched_at": fetched_at, "rows": _fields(rows)})


def _save_listings_cache(docs: Path, rows: list[dict], fetched_at: str, reference_fetched_at: str) -> None:
    """Retain tonight's classified listing, so one bad night can borrow it."""
    _write_capture(docs, LISTINGS_CACHE, {"schema_version": LISTINGS_CACHE_SCHEMA, "source_url": LISTINGS_SOURCE,
                                          "fetched_at": fetched_at, "reference_fetched_at": reference_fetched_at,
                                          "rows": _fields(rows)})


# -------------------------------------------------------- classification ----


def _number(raw) -> float | None:
    try:
        value = float(str(raw).replace("$", "").replace(",", ""))
        return value if math.isfinite(value) else None
    except (TypeError, ValueError):
        return None


def flags_for(row: dict) -> set[str]:
    """What the page should warn about; never a reason to refuse."""
    flagged: set[str] = set()
    if row.get("sector") == HEALTH_CARE_SECTOR or _BIOTECH.search(str(row.get("industry") or "")):
        flagged.add(BIOTECH_FLAG)
    if row.get("country") != UNITED_STATES:
        flagged.add(FOREIGN_FLAG)
    return flagged


def classify(row: dict, seeds: set[str]) -> str | None:
    """The reason a directory row is refused, or None when it is admitted.

    A seed name bypasses every rule below by design: the file is the owner's
    reviewed list. Exact blank-check industry labels and narrowly identifiable
    acquisition-corporation legal names are refused. A row whose sector or
    industry is blank remains unknown under the existing precedence -- on the
    10 Sep 2026 directory 67 of the 102 such rows were acquisition shells
    by name.
    """
    symbol = row.get("symbol", "")
    if not isinstance(symbol, str) or not _SYMBOL.fullmatch(symbol):
        return "symbol format"
    if symbol in seeds:
        return None
    name = str(row.get("name") or "")
    if not _NAME.search(name) or _REJECT.search(name) or _BENEFICIAL.search(name):
        return "not verified common stock"
    sector, industry = row.get("sector"), row.get("industry")
    if not sector or not industry:
        return "unknown industry"
    if str(industry).lower() == BLANK_CHECK_INDUSTRY or _ACQUISITION_CORPORATION.search(name):
        return "blank check company"
    return None


def population(symbols) -> dict:
    """Bounded reason evidence: count, stable membership digest and sample."""
    names = sorted(set(symbols))
    return {"count": len(names), "identity": identity(names), "sample": names[:SAMPLE_LIMIT]}


def admit(rows: list[dict], seeds: list[str], *, ledger: dict | None = None
          ) -> tuple[list[str], dict[str, str], dict[str, set[str]], dict[str, int]]:
    """Classify once per symbol; preserve seed overrides; count capacity cuts.

    The first directory row for a symbol wins deterministically; duplicate rows
    are accounted separately rather than inflating admission. Malformed rows
    are exclusions too. Price/volume rank ONLY an explicitly bounded tail.
    """
    seed_set = set(seeds)
    names, flags, dollars = {}, {}, {}
    counts = {"listed": len(rows)}
    excluded, classified, overrides, seen = {}, set(), set(), set()
    duplicates = 0
    for index, row in enumerate(rows):
        symbol = row.get("symbol") if isinstance(row, dict) else None
        if isinstance(symbol, str) and symbol in seen:
            duplicates += 1
            continue
        if isinstance(symbol, str):
            seen.add(symbol)
        reason = classify(row, set()) if isinstance(row, dict) else "malformed row"
        if reason:
            excluded.setdefault(reason, []).append(symbol if isinstance(symbol, str) else f"<row {index}>")
            if not isinstance(symbol, str) or symbol not in seed_set:
                counts[reason] = counts.get(reason, 0) + 1
                continue
            overrides.add(symbol)
        else:
            classified.add(symbol)
        if isinstance(row.get("name"), str) and row["name"].strip():
            names[symbol] = row["name"].strip()
        flags[symbol] = flags_for(row)
        price, volume = _number(row.get("lastsale")), _number(row.get("volume"))
        dollars[symbol] = max(0.0, (price or 0.0) * (volume or 0.0))
    added = seed_set - set(dollars)
    for symbol in added:
        flags[symbol] = set()
        dollars[symbol] = math.inf
    exceptions = len(overrides) + len(added)
    if exceptions:
        counts[SEED_EXCEPTION] = exceptions
    if duplicates:
        counts["duplicate rows"] = duplicates
    ranked = sorted(dollars, key=lambda symbol: (symbol not in seed_set, -dollars[symbol], symbol))
    # A reviewed seed is never silently truncated even if it exceeds the bound.
    limit = max(MAX_DISCOVERY, len(seed_set))
    cut = ranked[limit:]
    if cut:
        counts[CAPACITY_REASON] = len(cut)
        for symbol in cut:
            flags.pop(symbol, None)
            names.pop(symbol, None)
    symbols = sorted(ranked[:limit])
    counts["admitted"] = len(symbols)
    if ledger is not None:
        ledger.update({"kind": "directory", "listed": len(rows), "duplicate_rows": duplicates,
                       "security_admitted": len(classified),
                       "security_excluded": sum(map(len, excluded.values())),
                       "exclusions": {k: {**population(v), "count": len(v)} for k, v in sorted(excluded.items())},
                       "seed_overrides": population(overrides), "seed_added": population(added),
                       "before_capacity": len(ranked), "capacity_excluded": population(cut),
                       "intended": len(symbols)})
    return symbols, names, flags, counts


def provenance(uni: Universe, session) -> dict:
    """A snapshot date is evidence of capture, never historical membership."""
    captured = datetime.fromisoformat(uni.fetched_at).date() if uni.fetched_at else None
    relation = ("unrecorded" if captured is None else "same_date" if captured == session
                else "after_session" if captured > session else "before_session")
    source_kind = ("directory_cache" if uni.source.startswith(SOURCE_CACHE) else
                   "directory_live" if uni.source in LIVE_SOURCES else
                   "seed" if uni.source == SOURCE_SEED else "explicit" if uni.source == SOURCE_EXPLICIT else "unknown")
    return {"label": uni.label, "size": len(uni.symbols), "source": uni.source, "source_kind": source_kind,
            "fetched_at": uni.fetched_at, "identity": uni.identity,
            "snapshot_sha256": uni.snapshot_sha256, "counts": uni.counts,
            "selection": uni.selection, "snapshot_relation": relation, "scan_session": str(session),
            "snapshot_date_basis": "UTC", "point_in_time_membership": False,
            "membership_limit": "Security-name classification is an approximation. This snapshot does not establish historical point-in-time membership."}


def session_eligible(frames: dict, uni: Universe, *, exempt=()) -> tuple[dict, dict]:
    """Existing price policy on actual closes; scanner volume rules stay local."""
    exemptions = set(uni.price_exempt) | set(exempt)
    if uni.source in (SOURCE_SEED, SOURCE_EXPLICIT):
        exemptions.update(uni.symbols)
    excluded = {t: float(df.iloc[-1]["Close"]) for t, df in frames.items()
                if t not in exemptions and round(float(df.iloc[-1]["Close"]), 2) < MIN_PRICE}
    return {t: df for t, df in frames.items() if t not in excluded}, excluded


# ------------------------------------------------------------------ build ----


def identity(symbols: list[str]) -> str:
    """A short, order-independent digest of a symbol list."""
    return hashlib.sha256("\n".join(sorted(symbols)).encode()).hexdigest()[:16]


def selection_faults(selection: dict) -> list[str]:
    """Disjoint directory rows, seed exceptions and capacity must reconcile."""
    if not selection:  # older archives and caller-supplied legacy Universe objects
        return []
    try:
        counts = [selection[k] for k in ("listed", "duplicate_rows", "security_admitted",
                  "security_excluded", "before_capacity", "intended")]
        if any(type(n) is not int or n < 0 for n in counts):
            raise ValueError
        excluded = sum(p["count"] for p in selection["exclusions"].values())
        valid = (
            selection["listed"] == sum(counts[1:4])
            and excluded == selection["security_excluded"]
            and selection["before_capacity"] == (selection["security_admitted"]
                + selection["seed_overrides"]["count"] + selection["seed_added"]["count"]
                + selection.get("manual_admitted", 0))
            and selection["before_capacity"] == selection["intended"] + selection["capacity_excluded"]["count"])
        return [] if valid else ["universe selection does not reconcile"]
    except (KeyError, TypeError, ValueError, AttributeError):  # an exclusions block that is not an object has no .values()
        return ["universe selection does not reconcile"]


def manual_selection(symbols, kind):
    return {"kind": kind, "listed": 0, "duplicate_rows": 0,
            "security_admitted": 0, "security_excluded": 0, "exclusions": {},
            "seed_overrides": population([]), "seed_added": population([]),
            "manual_admitted": len(symbols), "before_capacity": len(symbols),
            "capacity_excluded": population([]), "intended": len(symbols)}


def _seed_universe(seeds: list[str], warning: str | None) -> Universe:
    symbols = sorted(seeds)
    return Universe(symbols=symbols, names={}, flags={s: set() for s in symbols}, source=SOURCE_SEED,
                    fetched_at=None, counts={"admitted": len(symbols)},
                    label=f"{len(symbols)} checked-in US common stocks (data/symbols.txt)", warning=warning,
                    selection=manual_selection(symbols, "seed"))


def _explicit_universe(explicit: list[str]) -> Universe:
    symbols = sorted({s.strip().upper() for s in explicit})
    bad = [s for s in symbols if not _SYMBOL.fullmatch(s)]
    if bad or not symbols:
        raise ValueError(f"explicit tickers must be A-Z symbols of 1-5 characters; refused {bad or 'an empty list'}")
    return Universe(symbols=symbols, names={}, flags={s: set() for s in symbols}, source=SOURCE_EXPLICIT,
                    fetched_at=None, counts={"admitted": len(symbols)},
                    label=f"{len(symbols)} named on the command line (--tickers)",
                    selection=manual_selection(symbols, "explicit"))


@dataclass
class _Directory:
    rows: list[dict]
    source: str
    captured: datetime
    #: the api.nasdaq.com capture whose fields classified a Nasdaq Trader listing
    reference: datetime | None = None
    failures: list[str] = field(default_factory=list)


class _NoDirectory(ValueError):
    """No live listing and no valid capture; `failures` says what each source raised."""

    def __init__(self, failures: list[str]):
        super().__init__(CACHE_UNAVAILABLE)
        self.failures = failures


def _save(saver, *args) -> None:
    try:
        saver(*args)
    except Exception as exc:
        # A storage problem must not discard a valid live directory.
        log.warning("Directory cache could not be saved (%s)", type(exc).__name__)


def _directory(docs: Path, now: datetime) -> _Directory:
    """Tonight's directory: the screener live, else Nasdaq Trader's listing
    classified by the newest screener capture, else the newest capture of
    either younger than DIRECTORY_MAX_AGE, else `_NoDirectory`.

    Every live failure moves to the next source, an access refusal and an
    incomplete reply included: none of them approves an unclassified company,
    because each fallback is a classified capture. What each source raised is
    kept, in this module's words, for the run's problem entry.
    """
    failures: list[str] = []
    try:
        rows = fetch_directory()
    except Exception as exc:
        failures.append(failure("api.nasdaq.com", exc))
        log.warning("Directory unavailable: %s", failures[-1])
    else:
        _save(_save_directory_cache, docs, rows, now.isoformat())
        return _Directory(rows, SOURCE_LIVE, now)
    try:
        reference, referenced = _read_directory_cache(docs, now, REFERENCE_MAX_AGE)
    except ValueError:
        failures.append("no api.nasdaq.com capture within 90 days to classify the Nasdaq Trader listing")
        log.warning("%s", failures[-1])
    else:
        try:
            listings = fetch_listings()
        except Exception as exc:
            failures.append(failure("www.nasdaqtrader.com", exc))
            log.warning("Nasdaq Trader listing unavailable: %s", failures[-1])
        else:
            rows = classified_listings(listings, reference)
            _save(_save_listings_cache, docs, rows, now.isoformat(), referenced.isoformat())
            return _Directory(rows, SOURCE_LISTINGS, now, referenced, failures)
    captures = []
    try:
        rows, captured = _read_directory_cache(docs, now)
        captures.append(_Directory(rows, SOURCE_CACHE, captured, failures=failures))
    except ValueError:
        pass
    try:
        rows, captured, referenced = _read_listings_cache(docs, now)
        captures.append(_Directory(rows, SOURCE_CACHE, captured, referenced, failures))
    except ValueError:
        pass
    if not captures:
        raise _NoDirectory(failures)
    return max(captures, key=lambda capture: capture.captured)


def build(docs: Path, *, explicit: list[str] | None = None, now: datetime | None = None) -> Universe:
    """The universe for one run.

    `explicit` (the --tickers override) wins over everything and asks nothing
    of the network. Otherwise SCAN_UNIVERSE decides: the seed file alone, or
    the directory -- live, then the gzip cache under `docs`, then the seed
    with a warning that says which fallback was taken and why, in a
    controlled sentence that never quotes a provider's reply.
    """
    if explicit is not None:
        return _explicit_universe(explicit)
    seeds = read_seed()
    if mode() == "seed":
        return _seed_universe(seeds, None)
    now = datetime.now(timezone.utc) if now is None else now
    try:
        found = _directory(docs, now)
    except Exception as exc:
        warning = (str(exc) if isinstance(exc, ValueError) else
                   f"Universe refresh unavailable ({type(exc).__name__}); using the curated seed")
        log.warning("%s", warning)
        return replace(_seed_universe(seeds, warning), detail=_detail(getattr(exc, "failures", None)))
    rows, source, captured, referenced = found.rows, found.source, found.captured, found.reference
    selection = {}
    symbols, names, flags, counts = admit(rows, seeds, ledger=selection)
    age_days = (now - captured).total_seconds() / 86400
    listing = "Nasdaq Trader symbol directory" if referenced else "Nasdaq directory"
    classified = (f", classified by the Nasdaq directory captured {referenced.date().isoformat()}"
                  if referenced else "")
    if source == SOURCE_CACHE:
        source = f"{SOURCE_CACHE} {age_days:.1f} days old" + (" (nasdaq trader listing)" if referenced else "")
        provenance = f"{listing} captured {captured.date().isoformat()}{classified}"
        warning = (f"Live listings refresh unavailable; using Nasdaq listings captured "
                   f"{captured.date().isoformat()} (maximum age seven days).")
    else:
        provenance = f"{listing} {captured.date().isoformat()}{classified}"
        warning = None
        if referenced and now - referenced > REFERENCE_WARN_AGE:
            warning = (f"Industries come from the Nasdaq directory captured {referenced.date().isoformat()}; "
                       f"listings newer than it are refused as unknown industry.")
    if CAPACITY_REASON in counts:
        cut = f"MAX_DISCOVERY bound: {counts[CAPACITY_REASON]} least-liquid names cut at {MAX_DISCOVERY}."
        warning = cut if warning is None else f"{warning} {cut}"
        log.warning("%s", cut)
    biotech = sum(BIOTECH_FLAG in flagged for flagged in flags.values())
    foreign = sum(FOREIGN_FLAG in flagged for flagged in flags.values())
    label = (f"{len(symbols)} classified US-listed stocks from the {provenance}; no directory price/volume gate"
             f" ({biotech} flagged {BIOTECH_FLAG}, {foreign} flagged {FOREIGN_FLAG})")
    log.info("Universe: %s", label)
    return Universe(symbols=symbols, names=names, flags=flags, source=source,
                    fetched_at=captured.isoformat(), counts=counts, label=label, warning=warning,
                    selection=selection, price_exempt=tuple(seeds), detail=_detail(found.failures),
                    snapshot_sha256=hashlib.sha256(json.dumps(
                        [{key: row.get(key) for key in DIRECTORY_FIELDS} for row in rows if isinstance(row, dict)],
                        sort_keys=True, separators=(",", ":")).encode()).hexdigest())


def _detail(failures) -> str | None:
    return "; ".join(failures) if failures else None
