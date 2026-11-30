#!/usr/bin/env python3
"""The cross-check's version-2 rule replayed over publications made under version 1.

Version 1 (every publication through 27 November 2026) blocked a ticket on any
difference past ``cross_check.PRICE_PCT`` or ``cross_check.VOLUME_PCT``.
Version 2 blocks only where the iex bar contradicts the sip bar
(``cross_check.contradictions()``) and records every difference as a flag.
This reads what a version-1 record kept for each reading -- its result, its
reason and its five differences -- beside the sip bar the record itself
carries for that session (``observations.symbols``), and says what version 2
would have done with it, as far as those bytes can say:

* **before**: the version-1 result as recorded, a failure split into one on a
  price and one on the volume alone;
* **flags**: under version 2 every recorded difference past a tolerance stays a
  flag; that is the version-1 failure list itself, so it is certain;
* **price contradictions**: version 1 kept each price difference unsigned
  (``abs(iex - sip) / sip``), so each iex price is one of two values. Every
  pairing of them that is a bar (its low under its open and close, its high
  over them) is tried through ``cross_check.contradictions()``: a reading
  contradicts the sip range in ``every`` such pairing, in ``none``, or in
  ``some`` -- the last is undecidable from what was kept;
* **volume contradictions**: version 1 kept the difference of the two feeds'
  volume ratios, never the iex volume, so whether the iex volume exceeded the
  tape's cannot be read at all, and is said so.

From 30 November 2026 on every row keeps both bars, so none of this is needed:
``flags`` is what version 1 would have blocked on and ``contradictions`` what
version 2 blocks on, each re-derived by the validator from the bars.

It reads git and the records, writes nothing and asks no provider.

    python tools/cross_check_replay.py 1ef7d0844d4893b18f788b99e722e4be4f84d5c0 bdf50b0913690b936887ab293a82fa97c0bad020
"""
from __future__ import annotations

import argparse
import itertools
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import cross_check  # noqa: E402

#: the two version-1 publications the owner's decision of 29 November 2026 was taken over (25 and 27 November)
COMMITS = ("1ef7d0844d4893b18f788b99e722e4be4f84d5c0", "bdf50b0913690b936887ab293a82fa97c0bad020")
PRICES = ("open", "high", "low", "close")
#: two prices reconstructed from the same unsigned difference agree to the last few bits only: a bar's own
#: order (its low under its open and close) is read within this relative slack, never the contradiction itself
ORDER_SLACK = 1e-9


def record_at(commit: str) -> dict:
    raw = subprocess.run(["git", "show", f"{commit}:docs/data.json"], cwd=ROOT, check=True,
                         capture_output=True).stdout
    return json.loads(raw)


def sip_bar(data: dict, ticker: str) -> dict | None:
    """The session's sip bar as the record carries it for the symbol, or None."""
    row = ((data.get("observations") or {}).get("symbols") or {}).get(ticker)
    if not isinstance(row, dict) or row.get("date") != (data.get("run") or {}).get("session"):
        return None
    return {"open": row["o"], "high": row["h"], "low": row["l"], "close": row["c"], "volume": row["v"]}


def price_contradiction(sip: dict, differences: dict) -> str:
    """``every``, ``none`` or ``some``: whether an iex bar the unsigned differences allow contradicts the sip
    range on a price. The iex volume is set to none, so only the prices are asked."""
    sides = {k: sorted({sip[k] * (1 + differences[k] / 100), sip[k] * (1 - differences[k] / 100)}) for k in PRICES}
    seen = set()
    for o, h, low, c in itertools.product(*(sides[k] for k in PRICES)):
        if low > min(o, c) * (1 + ORDER_SLACK) or h < max(o, c) * (1 - ORDER_SLACK):
            continue                                            # not a bar: its low over its open, its high under
        iex = {"open": o, "high": h, "low": low, "close": c, "volume": 0.0}
        seen.add(bool(cross_check.contradictions(sip, iex)))
    return {frozenset({True}): "every", frozenset({False}): "none"}.get(frozenset(seen), "some")


def replay(data: dict) -> dict:
    """One version-1 publication's candidate and ticket readings, counted before and after."""
    archived = (data.get("rules") or {}).get("cross_check") or {}
    if cross_check.archived_version(archived) != 1:
        raise ValueError("this replays records made under cross-check version 1 only")
    rows = [("candidate", r["ticker"], r["cross_check"]) for r in (data.get("candidate_checks") or {}).get("rows", [])]
    rows += [("ticket", r["ticker"], r) for r in ((data.get("run") or {}).get("cross_check") or {}).get("rows", [])]
    before, flags, price, volume = Counter(), Counter(), Counter(), Counter()
    for _, ticker, cc in rows:
        if cc["result"] == cross_check.UNKNOWN:
            before["unknown"] += 1
            continue
        over = cross_check.judge(cc["differences"], archived["price_pct"], archived["volume_pct"])
        before["pass" if not over else ("fail_volume_only" if over == ["volume"] else "fail_price")] += 1
        flags["flagged" if over else "not_flagged"] += 1
        sip = sip_bar(data, ticker)
        if sip is None:
            price["no_sip_bar"] += 1
        else:
            price[price_contradiction(sip, cc["differences"])] += 1
        volume["not_retained"] += 1
    return {"session": data["run"]["session"], "readings": len(rows), "before": dict(before), "flags": dict(flags),
            "price_contradiction": dict(price), "volume_contradiction": dict(volume)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("commits", nargs="*", default=list(COMMITS))
    args = parser.parse_args(argv)
    for commit in args.commits:
        print(json.dumps({"commit": commit, **replay(record_at(commit))}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
