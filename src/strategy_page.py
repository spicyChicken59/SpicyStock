"""``docs/strategy.html``: the strategy as the installed record's rules state it.

Every rule the page prints is read from the rules the record archived
(``data["rules"]``), under the versions it archived. Three things are never
passed off as the record's:

* a value the record archives none of is the code's own constant, and is
  marked where it is printed (``FROM_CODE``), for a missing key and for a
  whole missing family alike; every such key is listed at the end, and the
  closing sentence that every rule is the record's is printed only when
  nothing was read from the code;
* a gate, a clause or a table row whose family or key the record does not
  archive, where the page knows the rule arrived with it, is said on that
  line not to have existed when the record was made (``Rules.lacks()``,
  ``Rules.missing()``), and none of the code's numbers for it are printed;
* a rule whose code constant now differs from the record's is named with
  both values, so a merge that moves a constant is never attributed to an
  older record. The event registry's content is data and not a rule
  (``NOT_COMPARED``): a registry review alone moves nothing on the page.

Service rules no record archives -- the morning check, the execution handoff,
the go/cancel file -- are printed from the code as it stands and named as the
code's; where the record's archived go-live gate is not the code's, the page
says the file this code would write from that record is paper.

It follows the rule sheet (``knowledge/rules.md``) section by section, in the
order ``pipeline.run_evening()`` applies the rules: when the run reads and for
which session, the universe, the bars and their coverage, the market light,
discovery, the checklist, the admission gate, the chart reads, the burst
plan's gates, the burst ticket and its size, the events and earnings, the
setting-up list and its ticket, the allocation, the fill model, the exits and
what the model books at a stop, and the scorecard; then the handoff an
execution agent reads, the go-live gate, whose each part is, the night's
funnel and where each rule came from. Beside each standing rule it prints the
record's own sentence for the night, verbatim, or says the record carries none.

``build()`` is a pure function of the record's bytes; the evening writes the
page after the record (``pipeline.publish_strategy()``), and
``tools/build_strategy_page.py --check`` refuses a committed page that is not
what the code and the committed record write. The page states rules: it
decides nothing and places nothing.
"""
from __future__ import annotations

import hashlib
from html import escape
import json
import math
from pathlib import Path
import re
from string import Formatter

VERSION = 5
FILE = "strategy.html"
#: a unit, not a rule: a fraction times this is a percentage
PERCENT = 100
#: what the page prints beside a value it read from the code because the record archives none
FROM_CODE = " (the code's; this record archived none)"
#: archived keys that are data and not rules, so the code's copy is never compared with the record's:
#: the hand-kept event registry and its digest move with every registry review (CI forces one every week
#: or two), and a review alone must leave the page byte for byte. The page prints what the RECORD
#: archived of them. The other nightly identity, ``universe.identity``, is read by no rule (``OMITTED``)
#: and the code holds no copy of it, so it has nothing to compare.
NOT_COMPARED = ("event_risk.registry", "event_risk.registry_sha256")
#: what each source mark on a rule means (plan's own module docstring)
SOURCE_MARKS = {
    "B": "Bonde's own number or rule",
    "P": "this project's provisional reading of a rule he states without a figure",
    "T": "a third party's measurement, not his",
    "R": "a regulation or a broker rule",
}
#: the rule sheet's provenance classes, in its words (``knowledge/rules.md``)
CLASSES = {
    "PRIMARY": "Bonde's own dated post, its text inspected.",
    "LATER BONDE": "A later dated statement of his, also inspected.",
    "B*": "Marked as Bonde's in the method notes or a module comment, but quoted through a research archive, "
          "bootcamp notes and search snippets, and never re-inspected against his text.",
    "V": "His video, from one machine transcription.",
    "SECONDARY": "A field guide, a community port or a third party's study.",
    "DERIVED": "This project's operational reading of a concept he states in words.",
    "P": "A provisional implementation choice with no source number behind it.",
    "R": "A regulation or a broker's rule.",
}
ROOT = Path(__file__).resolve().parent.parent
LIGHTS = ("green", "yellow", "red")
#: the two checks whose failure is a veto, by the key the checklist records them under
VETO_CHECKS = ("two_days", "linearity")
#: what the page prints for a value the record does not carry
UNRECORDED = "not recorded"
#: ``plan.follow()``'s precedence within one session, in its own order: each
#: step's words name the level or the day constant it reads, never a figure
WALK = (
    ("expired", "a session after the final day finds the plan expired"),
    ("stop_at_open", "an open at or under the stop: stopped at the open, which can be well under the stop"),
    ("gap_20pct", "an open at or over the gap-exit level: the whole position sold at the open"),
    ("stop_intraday", "a low at or under the stop: stopped at the stop (the stop wins over any later level that day)"),
    ("sell_half_8pct", "a high at or over the sell-half level, once: half sold at that level (or the open, if "
                       "higher), and the stop raised under the day's high"),
    ("abnormal_10pct", "a close at or over the abnormal-close level: the stop raised under the day's high; the "
                       "model sells nothing on it"),
    ("day3_no_progress", "on the no-progress day, a close at or under the fill: the whole position exits at the close"),
    ("day3_sell_half", "on the sell-half day, half not yet sold: half sold at the close"),
    ("entry_day_low", "at the close of the entry day the stop rises to that day's low when it is higher"),
    ("trail_after_day3", "from the close of the trail day the stop rises to each day's low; it never moves down"),
    ("day5_exit", "on the final day: the remainder sold at the close"),
)
#: what is Bonde's and what is this project's: the rule sheet's seven rows, each
#: (part, words, the classes the sheet gives it); a ``{name}`` is a plan rule
#: the record archived, and ``{buy_stop}`` and ``{limit}`` are worded by the
#: buy-stop rule and the limit rule the record was made under
WHOSE = (
    ("Entering the next session",
     "His main thesis enters on the burst day itself with the stop at that day's low. Entering the next session "
     "after an end-of-day scan is a route he also describes. Using only that route, {buy_stop}, "
     "the skip lines and {limit} are this project's.",
     "PRIMARY for the route; P, DERIVED for the rest"),
    ("The stop before day {entry_day} closes",
     "His stop is the entry day's low. The run cannot know that low when it writes the ticket, so it uses the "
     "burst day's low, else the burst bar's midpoint, as a stand-in. His own stop replaces it at the close of "
     "day {entry_day} when it is higher.",
     "P"),
    ("The checklist's weights and bands",
     "The letters and what each asks are his. He publishes no weights, no pass count and no grade bands: the "
     "weights, the score, the bands and the rule that the gate letters must pass outright are this project's.",
     "DERIVED"),
    ("The admission gate",
     "This project's, the owner's decision. The dollar scan is his; refusing a plan to a name only the dollar "
     "scan found, unless its day also expanded in range and volume, is not.",
     "P"),
    ("The chart reader",
     "This project's. An AI model reads a chart and may lower a grade. Which names it reads, what it may cite and "
     "the rule that a burst ticket needs an accepted review are implementation choices.",
     "DERIVED, P"),
    ("The market light's thresholds",
     "The counts and the readings of them are his, as a field guide quotes them. Scaling the count thresholds to "
     "the stocks measured that night, the red ratio rules, firing the alarm on a single day, the sizes and the "
     "yellow grade band are this project's.",
     "B*, SECONDARY for the counts; P, DERIVED for the rest"),
    ("The exits",
     "The exit ladder is his. The trail from the close of day {trail_from_day} is a reading of his words. The "
     "caution against an early break-even stop comes from a third party's backtest of a different setup and has "
     "not been measured on bursts.",
     "B* for the ladder; P for the trail; SECONDARY for the break-even caution"),
)
#: the burst plan's gates, in the order ``pipeline._make_plans()`` and the allocation ask them (keys as
#: ``tests/test_analyst_prompt.py``'s gate decisions name them). Each: its words; the archived family and
#: key the gate arrived with (None: every record has it) and what to call it where the record archives
#: none; and the funnel stages whose words the record writes for a candidate stopped there
GATES = (
    ("grade", "Its final grade -- the mechanical grade after the chart reader's review, which can lower it and "
              "never raise it -- is in the band the night's light admits.", None, None,
     ("market", "grade", "review_downgraded")),
    ("veto", "It has no veto.", None, None, ("veto",)),
    ("route", "It is admitted by the discovery admission.", ("admission", None), "the discovery admission",
     ("route",)),
    ("review", "Its chart review was accepted.", ("pipeline", "reader_policy"), "the accepted-review requirement",
     ("preview_event", "preview_geometry", "preview_sizing", "preview_no_order", "preview_unavailable",
      "review_budget", "review_unselected", "review_refused", "review_format", "review_account", "review_credit",
      "review_request", "review_transport", "review_unknown")),
    ("ticket_rule", "The ticket rule can write a ticket: a stop under the buy stop that leaves a limit above it.",
     None, None, ("plan_error", "plan_unavailable", "geometry")),
    ("whole_share", "Its risk budget buys a whole share at the limit; the ticket rule sizes the ticket as it "
                    "writes it.", None, None, ("sizing",)),
    ("event", "The event registry does not block it.", ("event_risk", None), "the event registry", ("event",)),
    ("allocation", "The allocation has a free slot and the cash for it.", ("plan", "allocation_policy"),
     "the allocation that bursts and setting-up tickets share",
     ("allocation_occupied", "allocation_slot", "allocation_cash", "allocation_unknown")),
)
#: the checklist's archived constants, letter by letter in the checklist's own order
#: (``quality.LETTERS`` then ``quality.EXTRA_CHECKS``): the second-day rule, the
#: leg, the young trend, the day before, the base, the close, the range and the volume
LETTER_KEYS = (
    ("max_up_run", "up_day_pct_exclusive", "veto_up_days"),
    ("min_er", "min_r2", "min_leg_sessions"),
    ("max_prior_breakouts", "breakout_min_close_pos", "burst_ratio", "move_search_sessions", "move_sma_sessions"),
    ("narrow_range_pct_exclusive", "narrow_norm_sessions"),
    ("base_min", "base_max", "partial_base_min", "max_breakdowns", "breakdown_ratio", "max_giveback",
     "a_plus_max_giveback", "max_tightness", "a_plus_max_tightness", "tightness_norm_sessions"),
    ("min_close_pos", "a_plus_close_pos", "partial_close_pos"),
    ("re_window", "re_window_long", "min_range_expansion"),
    ("volume_avg_sessions", "volume_rank_sessions", "a_plus_max_volume_rank", "cv_base_sessions_exclusive",
     "cv_min_volume"),
)

#: how the whose-table words the buy stop, by the buy-stop rule the record was made under
BUY_STOP_WORDS = {"close_plus_cushion": "the buy stop a cushion over the burst close",
                  "close": "the buy stop at the burst close itself"}

#: how the whose-table words the limit, by the limit rule the record archived (None: it archives none)
LIMIT_WORDS = {"stop_constrained": "the limit set from the stop", None: "the limit at the outer extension line"}

#: what a gate's line adds where the record archives none of the rule the gate arrived with (None: any
#: gate with no words of its own). The budget is the exception: a record made before the shared allocation
#: still had a model budget, which the code that made it applied and this code does not state
GATE_ABSENT = {None: "It was no gate for this record.",
               "allocation": "The model budget that record's own code applied in its place is not stated here."}
#: the gates the funnel cannot order by itself, in the precedence it names a constructed plan by when
#: the plan fails more than one (``funnel._planned_stage()`` over ``plan.cash_budget()``'s cuts)
PLAN_PRECEDENCE = ("event", "geometry", "sizing", "allocation_occupied", "allocation_slot", "allocation_cash")

#: what each checklist letter asks, in this page's words, by letter in the checklist's own order
#: (``quality.LETTERS`` then ``quality.EXTRA_CHECKS``): (the ordinary standard, the A+ standard); each
#: ``{name}`` is a ``quality`` constant the record archived
LETTER_WORDS = (
    ("Counting back from the session before the burst until a close that fell, the days that rose more than "
     "{up_day_pct_exclusive}% number at most {max_up_run}. A smaller rise is flat: it is not counted and does not "
     "end the count.",
     "No such day."),
    ("The leg's efficiency ratio -- its net move over the sum of its daily moves -- is at least {min_er}, or the "
     "fit of a straight line to its log closes (R²) is at least {min_r2}. A leg of fewer than {min_leg_sessions} "
     "sessions is unmeasured.",
     "The ratio and the fit each at its line."),
    ("The earlier breakouts since the move began number at most {max_prior_breakouts}. A breakout is a day that "
     "closed at least {burst_ratio}× the previous close, on more volume than the previous session's, at a close "
     "position of at least {breakout_min_close_pos}. The move begins at the lowest close of the "
     "{move_search_sessions} sessions before the burst, preferring a close under its own "
     "{move_sma_sessions}-session average.",
     "No earlier breakout."),
    ("The session before the burst closed down, or its range is under {narrow_range_pct_exclusive}% of its close.",
     "It closed down and its range is under the median range of the {narrow_norm_sessions} sessions before it."),
    ("The base is {base_min} to {base_max} sessions long, its breakdown days (a close at or under "
     "{breakdown_ratio}× the previous close, whatever its volume) number at most {max_breakdowns}, it gave back at "
     "most {max_giveback} of the leg (the base's high less its low, over the base's high less the leg's low), and "
     "its average range is at most {max_tightness}× that of the {tightness_norm_sessions} sessions before it. A "
     "base shorter than {base_min} sessions but of at least {partial_base_min}, or longer than {base_max}, that "
     "meets the rest is a partial.",
     "No breakdown day and no day up the burst ratio inside the base, giveback at most {a_plus_max_giveback}, "
     "tightness at most {a_plus_max_tightness}, and the base's average volume under the leg's and under that of "
     "the {volume_avg_sessions} sessions before the burst."),
    ("The close is above the open, at a close position -- where the close sits in the day's range, from its low "
     "to its high -- of at least {min_close_pos}. Above the open and from {partial_close_pos} it is a partial.",
     "A close position of at least {a_plus_close_pos}."),
    ("The burst day's range, as a share of its close, is at least {min_range_expansion}× the largest of the prior "
     "{re_window} sessions'.",
     "Also of the prior {re_window_long} sessions'."),
    ("Volume is above the previous session's. When the base is longer than {cv_base_sessions_exclusive} sessions, "
     "it must also be at least {cv_min_volume}× the average of the {volume_avg_sessions} sessions before the "
     "burst.",
     "Its volume ranks in the top {a_plus_max_volume_rank} of the last {volume_rank_sessions} sessions."),
)

#: what makes a candidate feasible for the review selection, by the blocker
#: ``review_selection.blockers()`` names when it fails: the conditions a policy asks are its own blockers'
FEASIBLE_WORDS = {
    "grade_not_admitted": "its mechanical grade is in the band the night's light admits",
    "quality_veto": "it has no veto",
    "route_not_admitted": "the discovery admission admits it",
    "preview_unavailable": "a private preview of its ticket can be made",
    "known_event": "no known event blocks that preview",
    "plan_withheld": "the ticket rule does not withhold it",
    "no_whole_share": "it sizes to at least a whole share",
    "no_order": "it carries an order",
}

#: the page's own style, after the design system's: a paragraph breaks a word wider than its line (a
#: digest is one long word, and a phone never scrolls the page sideways); a table's cells and headers wrap
#: between words and never inside one, a code identifier after an underscore (``_breakable()``), so a
#: narrow column keeps its words whole and a table too wide for a small phone scrolls inside its own
#: named scroller; no first column is pinned (it took most of a phone's width); a sub-heading
#: stands off the table or the line above it; and a table that scrolls sideways says so above it, its
#: clipped edge fading into the page's own background (``SCROLL_HINT``, ``SCROLL_SCRIPT``)
STYLE = ("<style>.sc-page p, .sc-page li { overflow-wrap: anywhere; } "
         ".sc-page td, .sc-page th { overflow-wrap: break-word; } "
         ".sc-page .sc-table thead th { white-space: normal; line-height: normal; } "
         ".sc-page .sc-table-scroll th:first-child, .sc-page .sc-table-scroll td:first-child { position: static; } "
         ".sc-page h3 { margin-top: var(--sc-s3); } "
         ".sc-page .ss-scroll-hint { text-align: right; } "
         ".sc-page .sc-table-scroll.is-clipped::after { background: linear-gradient(to right, transparent, "
         "var(--sc-bg)); }</style>\n")
#: the words above a table too wide for its column: shown only while it is, never read aloud (the scroller is
#: a named region the keyboard reaches, and its own columns are announced)
SCROLL_HINT = "scroll → for the rest of this table"
#: what shows the hint and fades the clipped edge: each table's scroller measured on load, on a resize, once
#: the fonts are in and on every scroll, the hint shown while the table is wider than its scroller and the
#: fade kept while more of it lies to the right. Nothing here reads the record or changes a cell.
SCROLL_SCRIPT = ("<script>(function () {\n"
                 "  function mark() {\n"
                 "    document.querySelectorAll('.sc-table-scroll').forEach(function (s) {\n"
                 "      var over = s.scrollWidth > s.clientWidth;\n"
                 "      var hint = s.previousElementSibling;\n"
                 "      if (hint && hint.hasAttribute('data-scroll-hint')) hint.hidden = !over;\n"
                 "      s.classList.toggle('is-clipped', over && Math.ceil(s.scrollLeft) + s.clientWidth < s.scrollWidth);\n"
                 "    });\n"
                 "  }\n"
                 "  addEventListener('load', mark);\n"
                 "  addEventListener('resize', mark);\n"
                 "  document.addEventListener('scroll', mark, true);\n"
                 "  if (document.fonts && document.fonts.ready) document.fonts.ready.then(mark);\n"
                 "  mark();\n"
                 "})();</script>\n")
#: the setting-up list's Stage C rules (``watchlist.STAGE_C``, in its order), each
#: with its words and the archived constants it reads
STAGE_WORDS = {
    "tight": ("Tight days: a day is tight when its range is under {tight_fraction_exclusive} of the average range "
              "of the {adr_sessions} sessions ending the day before; the last {ttt_sessions} days are all tight, "
              "or at least {min_tight} of the last {tight_lookback} are. A run of {tt_sessions} tight days in a row is "
              "noted beside it.",
              ("tight_fraction_exclusive", "adr_sessions", "ttt_sessions", "min_tight", "tight_lookback",
               "tt_sessions")),
    "compress": ("Compression: the average range of the last {compress_recent_sessions} sessions, over that of the "
                 "{compress_base_sessions} before them, is at most {max_compress}.",
                 ("compress_recent_sessions", "compress_base_sessions", "max_compress")),
    "pinned": ("Not pinned: that compression is at least {min_compress}. Under it the price is pinned, as a "
               "pending cash takeover pins it, not coiled.", ("min_compress",)),
    "breakdowns": ("The breakdown days in the last {breakdown_lookback} sessions number at most {max_breakdowns}.",
                   ("max_breakdowns", "breakdown_lookback")),
    "up_run": ("The rising closes in a row ending today number at most {max_up_run}.", ("max_up_run",)),
    "extension": ("The close is at most {max_extension} times its {extension_sessions}-session average.",
                  ("max_extension", "extension_sessions")),
    "box": ("A box: the longest run of {box_min_sessions} to {box_max_sessions} sessions ending today whose highs "
            "lie within {box_spread_adrs} times the average range, as a share of today's close, of each other.",
            ("box_min_sessions", "box_max_sessions", "box_spread_adrs")),
}
#: the setting-up list's rules that are not Stage C: the listing line, what is
#: measured and decides nothing, and the ranking
LIST_WORDS = (
    ("listing line", "Only a stock whose own trigger (the box high plus the larger of ${trigger_cents} and "
                     "{trigger_fraction} of the close) is at most {max_risk_pct}% above the lowest low of the last "
                     "{stop_sessions} sessions is listed.",
     ("trigger_cents", "trigger_fraction", "max_risk_pct", "stop_sessions")),
    ("dry volume", "Dry volume -- the average volume of the last {vol_dry_recent_sessions} sessions under that of "
                   "the last {vol_dry_base_sessions}, those sessions among them -- is measured and decides nothing.",
     ("vol_dry_recent_sessions", "vol_dry_base_sessions")),
    ("the list", "The list keeps the top {top_n}: the names whose latest days are all tight, as the tight check "
                 "counts them, come before the rest, then the highest trend-intensity ratio, then the tightest "
                 "compression. Up to {also_n} more are shown as also-quiet rows, with no ticket: the listed names "
                 "past the top, then the names the listing line alone refuses, then the names short of the list by "
                 "exactly one of the checks above other than the pin.",
     ("top_n", "also_n")),
)
#: the delivery's recovery policies, in words (``delivery.RECOVERY_POLICIES``)
RECOVERY_WORDS = {"next_session_open": "the next session opens"}
#: what each go-live condition asks, by the key ``go_live.CRITERIA_BY_VERSION`` names
GO_LIVE_WORDS = {
    "fidelity_protocol": "the owner has recorded the one-sitting Fidelity protocol ({protocol}) as passed, dated no "
                         "later than tonight's session; nothing here can pass it",
    "on_time_sessions": "the {on_time_sessions} sessions up to the session before tonight's, consecutive and none "
                        "missing, were each published by {publish_by_et} New York time on the session's own date, "
                        "started automatically (a scheduled run, or the external dispatcher's guarded dispatch) and "
                        "checked by a morning check that ran ({ran}) by {morning_due_ct} Chicago time on the session "
                        "its plans were for",
    "settled_forward_plans": "at least {min_settled_forward} model plans settled, each picked since the archived "
                             "rules last changed, from a forward publication",
    "ablation_report": "the pre-registered ablation's results are committed under the committed spec they name",
}
#: what the run writes after the record, in the order ``pipeline.finish_publication()`` calls the
#: writers: (the pipeline function, its files, what they are)
AFTER_RECORD = (
    ("publish_stop_research", "stop-research.json", "the registered stop-width research's receipt; optional, and "
                                                    "it changes no plan"),
    ("publish_research_outcomes", "research-outcomes.json", "the follow-through of the retained research cohorts; "
                                                            "optional, and it changes no plan"),
    ("publish_brief", "brief.json, brief.md", "the analyst's brief, derived from the installed record and picks"),
    ("publish_orders", "orders.json, positions-template.json, orders-morning.json",
     "the execution handoff, each entry a published ticket and paper until the go-live gate says otherwise; "
     "a blank position for each ticket; and the go/cancel file, every ticket cancel until a morning check bound "
     "to the record has run"),
    ("publish_agent_feed", "agent/latest.json, agent/index.json, agent/sessions/<session>/",
     "the agent feed: every candidate whatever the light, its bars and its hashes, bound to the installed record and "
     "archived by session; a ticket row is the record's publication and never an order"),
    ("publish_strategy", "strategy.html", "this page"),
)
#: archived keys the page reads by no rule and deliberately does not print:
#: rounding grids, archive and response bounds, identities that move every
#: night, and rules archived and read by no code. A test holds every archived
#: key to being read or named here, never both.
OMITTED = (
    "precision.ratio_decimals", "precision.pct_decimals", "precision.price_decimals",
    "quality.precision.ratio_decimals", "quality.precision.pct_decimals", "quality.precision.price_decimals",
    "plan.precision.cents", "plan.precision.pct_decimals", "plan.precision.cent_floor_epsilon",
    "watchlist.ratio_decimals", "watchlist.pct_decimals", "watchlist.price_decimals",
    "pipeline.series_bars", "pipeline.series_top", "pipeline.observation_days", "pipeline.reader_usage_version",
    "record.nights_kept", "record.max_picks",
    "intraday.max_minutes", "intraday.archive_max_objects", "intraday.archive_max_bytes",
    "intraday.object_max_bytes", "intraday.price_decimals",
    "event_risk.max_events", "event_risk.max_sources", "event_risk.max_text_length",
    "calendar.supported_start", "calendar.supported_end", "calendar.schedule_past_days",
    "calendar.schedule_future_days",
    "provenance.version", "provenance.canonicalization",
    "universe.sample_limit", "universe.identity",
    "timing.bases", "timing.limits",
    "plan.pdt_equity_usd", "plan.pdt_max_day_trades", "plan.pdt_window_days", "plan.pdt_rule_deleted_on",
    "plan.pdt_phase_in_ends", "plan.gfv_limit", "plan.gfv_window_months", "plan.gfv_restriction_days",
    "earnings_risk.max_results_filings", "earnings_risk.max_history_files", "earnings_risk.deadline_seconds",
    "earnings_risk.retrieval_window_seconds",
    "candidate_checks.deadline_seconds", "candidate_checks.max_requests", "candidate_checks.max_block_bytes",
    "candidate_checks.max_filings", "candidate_checks.max_material", "candidate_checks.sentence_names",
)


class _Code:
    """A value read from the code because the record archives none of it:
    every printer marks it where it prints (``FROM_CODE``)."""
    __slots__ = ()


class _CodeInt(int, _Code):
    __slots__ = ()


class _CodeFloat(float, _Code):
    __slots__ = ()


class _CodeStr(str, _Code):
    __slots__ = ()


class _CodeList(list, _Code):
    __slots__ = ()


class _CodeDict(dict, _Code):
    __slots__ = ()


def _coded(value):
    """``value`` as the code's own: marked, and every item of a list or a dict
    marked with it. A yes-or-no value cannot carry a mark (``Rules.flag()``)."""
    if isinstance(value, (_Code, bool)) or value is None:
        return value
    if isinstance(value, int):
        return _CodeInt(value)
    if isinstance(value, float):
        return _CodeFloat(value)
    if isinstance(value, str):
        return _CodeStr(value)
    if isinstance(value, (list, tuple)):
        return _CodeList(_coded(v) for v in value)
    if isinstance(value, dict):
        return _CodeDict((k, _coded(v)) for k, v in value.items())
    return value


def _mark(*values) -> str:
    """What is printed after a figure when any value behind it is the code's."""
    return FROM_CODE if any(isinstance(v, _Code) for v in values) else ""


def _derived(value, *sources):
    """A figure worked out from ``sources``: the code's when any of them is."""
    return _coded(value) if _mark(*sources) else value


def _own(words: str) -> str:
    """A line for the night in the page's own words, built from the record's fields (``words`` is escaped HTML)."""
    return f'<p class="sc-hint"><strong>Tonight</strong>: {words}</p>'


def _e(value) -> str:
    return escape(str(value))


def _num(value) -> bool:
    """A finite number: never a yes-or-no value, and never an integer no float can hold."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _pct(value) -> str:
    return (f"{value:g}%" if _num(value) else "an unrecorded percentage") + _mark(value)


def _frac(value) -> str:
    """A fraction as a percentage."""
    scaled = value * PERCENT if _num(value) else None
    return (f"{scaled:g}%" if _num(scaled) else "an unrecorded percentage") + _mark(value)


def _bare(value) -> str:
    """A number as printed, with no mark of where it was read from."""
    return f"{value:g}" if _num(value) else UNRECORDED


def _g(value) -> str:
    return _bare(value) + _mark(value)


def _int(value) -> str:
    return (f"{value:,}" if _num(value) and isinstance(value, int) else UNRECORDED) + _mark(value)


def _usd(value) -> str:
    return (f"${value:,.2f}" if _num(value) else UNRECORDED) + _mark(value)


def _dollars(value) -> str:
    """A whole-dollar amount."""
    return (f"${value:,.0f}" if _num(value) else UNRECORDED) + _mark(value)


def _text(value) -> str:
    """A word the record or the code wrote, or the page's own word for none."""
    return (str(value) if isinstance(value, str) and value.strip() else UNRECORDED) + _mark(value)


def _words(values, sep: str = ", ") -> str:
    """A list of words, or the page's own word for none."""
    if isinstance(values, (list, tuple)) and values and all(isinstance(v, str) for v in values):
        return sep.join(str(v) for v in values) + _mark(values)
    return UNRECORDED


def _codes(values) -> str:
    """A list of words, each as code, escaped."""
    if isinstance(values, (list, tuple)) and values and all(isinstance(v, str) for v in values):
        return ", ".join(f"<code>{_e(v)}</code>" for v in values) + _e(_mark(values))
    return _e(UNRECORDED)


def _d(value) -> dict:
    return value if isinstance(value, dict) else {}


def _l(value) -> list:
    return value if isinstance(value, list) else []


def _shown(value) -> str:
    """A value as JSON writes it -- ``null``, ``true``, ``false`` -- never as Python does."""
    if isinstance(value, str):
        return str(value) + _mark(value)
    try:
        return json.dumps(_plain(value), ensure_ascii=False, allow_nan=False) + _mark(value)
    except (TypeError, ValueError):
        return "not a finite number" if isinstance(value, float) else UNRECORDED


_CODE = re.compile(r"<code>(?P<name>.*?)</code>", re.S)


def _plain(value):
    """A value as JSON would carry it: tuples are lists."""
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    return value


_CODE_RULES: dict = {}


def _code_rules() -> dict:
    """The rules the code as it stands archives (``pipeline.build_rules()``),
    built once: what a record's archived value is compared with."""
    if not _CODE_RULES:
        from src import pipeline

        class _Membership:
            identity = None
        _CODE_RULES.update(pipeline.build_rules(_Membership()))
    return _CODE_RULES


def _breakable(cell: str) -> str:
    """A cell whose code identifiers may wrap after an underscore: a narrow column then breaks a long
    name between its words, and no word of the cell is ever split."""
    return _CODE.sub(lambda m: "<code>" + m.group("name").replace("_", "_<wbr>") + "</code>", cell)


def _table(label: str, head: list[str], rows: list[list], cls: str = "sc-table sc-table--compact") -> str:
    """A table in its own keyboard-reachable scroller, named ``label`` for a screen
    reader; a header that carries a capital keeps its case."""
    cased = ' class="sc-case"'
    th = "".join(f'<th scope="col"{cased if h != h.lower() else ""}>{_e(h)}</th>' for h in head)
    body = "".join("<tr>" + "".join(f"<td>{_breakable(c)}</td>" for c in row) + "</tr>" for row in rows)
    return (f'<p class="sc-hint ss-scroll-hint" data-scroll-hint aria-hidden="true" hidden>{_e(SCROLL_HINT)}</p>'
            f'<div class="sc-table-scroll" role="region" aria-label="{_e(label)}" tabindex="0">'
            f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>')


def _section(anchor: str, title: str, eyebrow: str, body: str) -> str:
    """A section; an eyebrow that carries a name keeps its case."""
    cased = " sc-eyebrow--case" if eyebrow != eyebrow.lower() else ""
    return (f'<section class="sc-section" id="{_e(anchor)}"><p class="sc-eyebrow{cased}">{_e(eyebrow)}</p>'
            f'<h2>{_e(title)}</h2>{body}</section>')


def _tonight(sentence, missing: str) -> str:
    """The record's own sentence for the night, verbatim and nothing beside it, or the page's own words for none."""
    if isinstance(sentence, str) and sentence.strip():
        return f'<p class="sc-hint"><strong>Tonight</strong>, in the record\'s words: {_e(sentence)}</p>'
    return f'<p class="sc-hint"><strong>Tonight</strong>: {_e(missing)}</p>'


def _chip(mark: str) -> str:
    return (f'<span class="sc-chip sc-chip--neutral sc-chip--case" title="{_e(SOURCE_MARKS.get(mark, mark))}">'
            f'{_e(mark)}</span>')


class Rules:
    """The rules a record archived, read one key at a time. A key the record
    does not archive is the code's constant, marked wherever it prints and
    listed; a key whose code constant now differs from the record's is named
    with both values (the data in ``NOT_COMPARED`` excepted); a family or a
    key whose rule arrived with it is said, where it would stand, not to have
    existed when the record was made, and never filled from the code; a
    service rule no record archives is read from the code and named."""

    def __init__(self, data: dict):
        rules = data.get("rules")
        self.archived = rules if isinstance(rules, dict) else {}
        self.from_code: list[str] = []
        self.differ: list[tuple[str, object, object]] = []
        self.read: set[str] = set()
        self.service: list[str] = []
        self.absent: list[str] = []

    def family(self, name: str) -> dict | None:
        fam = self.archived.get(name)
        return fam if isinstance(fam, dict) else None

    def has(self, family: str, key: str | None = None) -> bool:
        fam = self.family(family)
        return fam is not None and (key is None or key in fam)

    def _moved(self, name: str, value, code) -> None:
        if name not in NOT_COMPARED and _plain(value) != _plain(code) and name not in [d[0] for d in self.differ]:
            self.differ.append((name, value, code))

    def get(self, family: str, key: str, code):
        """The record's value; where it archives none, the code's, marked."""
        fam = self.family(family)
        name = f"{family}.{key}"
        self.read.add(name)
        if fam is not None and key in fam:
            value = fam[key]
            self._moved(name, value, code)
            return value
        if name not in self.from_code:
            self.from_code.append(name)
        return _coded(code)

    def flag(self, family: str, key: str, code: bool) -> tuple[object, str]:
        """A yes-or-no rule, and the mark its sentence carries when it is the code's."""
        archived = self.has(family, key)
        return self.get(family, key, code), ("" if archived else FROM_CODE)

    def value(self, family: str, key: str):
        """The record's own value, with no code beside it: None when it archives none."""
        self.read.add(f"{family}.{key}")
        fam = self.family(family)
        return fam.get(key) if fam is not None else None

    def rule(self, family: str, key: str):
        """The record's own value, None when it archives none -- a rule the
        record never archived is never filled from the code -- and named
        beside the code's archived value when the two now differ."""
        value = self.value(family, key)
        code = _code_rules().get(family)
        if value is not None and isinstance(code, dict) and key in code:
            self._moved(f"{family}.{key}", value, code[key])
        return value

    def code(self, name: str, value):
        """A service rule no record archives: the code's as it stands, named."""
        if name not in self.service:
            self.service.append(name)
        return value

    def _absent(self, name: str) -> None:
        if name not in self.absent:
            self.absent.append(name)

    def lacks(self, family: str, what: str) -> str:
        """What a section says of a family the record archives none of."""
        self._absent(family)
        return (f"<p>This record's rules archive no <code>{_e(family)}</code> family: {_e(what)} did not exist "
                f"when it was made, and none of the code's numbers for it are printed.</p>")

    def missing(self, family: str, key: str | None, what: str) -> str:
        """What a line says of a family (``key`` None) or a key the record
        does not archive, where the rule arrived with it: the words, with no
        element around them."""
        if key is None:
            self._absent(family)
            return (f"This record's rules archive no <code>{_e(family)}</code> family: {_e(what)} did not exist "
                    "when it was made.")
        self.read.add(f"{family}.{key}")
        self._absent(f"{family}.{key}")
        return (f"This record's rules archive no <code>{_e(family)}.{_e(key)}</code>: {_e(what)} did not exist "
                "when it was made.")


def _trigger_rule(r: Rules) -> str:
    """The burst buy-stop rule the record was made under, named beside the code's when the two differ."""
    from src import plan
    r.read.add("plan.burst_trigger_rule")
    try:
        trigger_rule = plan.archived_burst_trigger_rule(r.archived)
    except ValueError:
        # a rule this code does not implement is named as the record wrote it, never read as another
        trigger_rule = _shown(r.value("plan", "burst_trigger_rule"))
    if trigger_rule != plan.BURST_TRIGGER_RULE and "plan.burst_trigger_rule" not in [d[0] for d in r.differ]:
        # a record made before the rule was archived reads as the legacy rule, never the code's
        r.differ.append(("plan.burst_trigger_rule", trigger_rule, plan.BURST_TRIGGER_RULE))
    return trigger_rule


def _limit_rule(r: Rules):
    """The limit rule the record archived (None: it archives none), as a key ``LIMIT_WORDS`` can be asked."""
    rule = r.rule("plan", "limit_rule")
    return rule if rule is None or isinstance(rule, str) else _shown(rule)


def whose(data: dict, r: Rules) -> str:
    from src import plan
    unknown = "under a rule this code does not implement"
    values = {"entry_day": _g(r.get("plan", "entry_day", plan.ENTRY_DAY)),
              "trail_from_day": _g(r.get("plan", "trail_from_day", plan.TRAIL_FROM_DAY)),
              "buy_stop": BUY_STOP_WORDS.get(_trigger_rule(r), f"the buy stop {unknown}"),
              "limit": LIMIT_WORDS.get(_limit_rule(r), f"the limit {unknown}")}
    rows = [[_e(part.format(**values)), _e(words.format(**values)), _e(classes)] for part, words, classes in WHOSE]
    marks = "; ".join(f"{k}: {v}" for k, v in SOURCE_MARKS.items())
    return (_table("Whose each part is", ["part", "whose it is", "class"], rows)
            + "<h3>The provenance classes</h3>"
            + _table("The provenance classes", ["class", "meaning"], [[_e(k), _e(v)] for k, v in CLASSES.items()])
            + f"<p class=\"sc-hint\">A rule's source mark (on the exits and the setting-up list): {_e(marks)}.</p>")


def when(data: dict, r: Rules) -> str:
    from src import plan
    run = _d(data.get("run"))
    parts = []
    if r.has("calendar"):
        parts.append(
            f"<p>The run reads the signal session's finished daily bars after its close. A session is complete at its "
            f"scheduled close plus {_e(_g(r.rule('calendar', 'completion_buffer_minutes')))} minutes, on the "
            f"<code>{_e(_text(r.rule('calendar', 'exchange')))}</code> calendar "
            f"(<code>{_e(_text(r.rule('calendar', 'library')))}</code> "
            f"{_e(_text(r.rule('calendar', 'library_version')))}, version {_e(_g(r.rule('calendar', 'version')))}, "
            f"{_e(_text(r.rule('calendar', 'timezone')))}).</p>")
    else:
        parts.append(r.lacks("calendar", "the exchange calendar"))
    primary = r.rule("pipeline", "delivery_primary_et")
    if primary is not None:
        retry = r.rule("pipeline", "delivery_retry_et")
        recovery = r.rule("pipeline", "delivery_recovery_until")
        parts.append(
            f"<p>It is scheduled for {_e(_text(primary))} New York time, with a retry at {_e(_text(retry))}; a late "
            f"run may still publish a missed session until "
            f"{_e(RECOVERY_WORDS.get(recovery, _text(recovery)) if isinstance(recovery, str) else UNRECORDED)} "
            f"(delivery version {_e(_g(r.rule('pipeline', 'delivery_version')))}).</p>")
    else:
        parts.append("<p>" + r.missing("pipeline", "delivery_primary_et", "the archived delivery schedule") + "</p>")
    window = r.get("plan", "entry_window", plan.ENTRY_WINDOW)
    if r.has("timing"):
        parts.append(
            f"<p>Every plan is for the next session after the signal session, never the burst day itself. The session "
            f"opens at {_e(_text(r.rule('timing', 'regular_open_et')))} and closes at "
            f"{_e(_text(r.rule('timing', 'regular_close_et')))} New York time; the entry window is the "
            f"{_e(_text(window))} after the open, and orders are asked to be ready by "
            f"{_e(_text(r.rule('timing', 'prepare_before_et')))}. An early close moves the close, never the "
            f"window.</p>")
    else:
        parts.append(r.lacks("timing", "the scheduled entry window"))
    parts.append("<p>A night that is not a session publishes nothing new: the previous publication stands, its "
                 "tickets carried.</p>")
    t = _d(run.get("timing"))
    if t:
        early = " (an early close)" if t.get("shortened") is True else ""
        parts.append(_own(
            f"the plans are for "
            f"{_e(_text(t.get('applicable_session')))}{_e(early)}; the session opens at "
            f"{_e(_text(t.get('opens_at')))}, orders are asked to be ready by {_e(_text(t.get('prepare_by')))} and "
            f"the window ends at {_e(_text(t.get('cutoff_at')))}."))
    else:
        parts.append(_tonight(None, "this record carries no timing block."))
    parts.append(_tonight(_d(run.get("delivery")).get("sentence"), "this record carries no delivery sentence."))
    return "".join(parts)


def universe(data: dict, r: Rules) -> str:
    from src import universe as uni
    if not r.has("universe"):
        return r.lacks("universe", "the stock directory's selection rules")
    seed_file = Path(r.code("universe.SEED_FILE", uni.SEED_FILE))
    try:
        seed = seed_file.relative_to(ROOT).as_posix()
    except ValueError:
        seed = seed_file.name
    quote_filter = r.rule("universe", "directory_quote_filter")
    gate = ("The directory row's own price and volume are a gate." if quote_filter is True
            else "The directory row's own price and volume are no gate." if quote_filter is False
            else "Whether the directory row's own quote is a gate is not recorded.")
    if r.has("universe", "session_min_price"):
        price = (f"A stock is measured only when its session close, rounded to the cent, is at least "
                 f"{_e(_usd(r.rule('universe', 'session_min_price')))}; exempt: "
                 f"{_e(_text(r.rule('universe', 'price_exempt')))}. {_e(gate)}")
    elif r.has("universe", "min_price"):
        # the first records archived the directory's own quote gate, and no session-close rule
        price = (f"A directory row was selected only when its own quote was at least "
                 f"{_e(_usd(r.rule('universe', 'min_price')))} on at least "
                 f"{_e(_int(r.rule('universe', 'min_volume')))} shares. "
                 + r.missing("universe", "session_min_price", "the session-close price rule"))
    else:
        price = r.missing("universe", "session_min_price", "the session-close price rule") + f" {_e(gate)}"
    body = (
        "<ul>"
        "<li>A row of the stock directory is a candidate only when its name reads as common stock. Depositary "
        "shares, preferred shares, warrants, rights, units, notes, funds, shares of beneficial interest, "
        "blank-check companies and rows with no sector or industry are refused (<code>universe.classify()</code>, "
        "the code's as it stands: no record archives the classifier). "
        f"A symbol on the hand-kept seed list <code>{_e(seed)}</code> is always kept.</li>"
        f"<li><code>{_e(r.code('universe.BIOTECH_FLAG', uni.BIOTECH_FLAG))}</code> and "
        f"<code>{_e(r.code('universe.FOREIGN_FLAG', uni.FOREIGN_FLAG))}</code> are warnings on a stock; they never "
        "exclude it.</li>"
        f"<li>{price}</li>"
        f"<li>At most {_e(_int(r.get('universe', 'max_discovery', uni.MAX_DISCOVERY)))} stocks are selected.</li>"
        "</ul>")
    u = _d(_d(data.get("run")).get("universe"))
    sel = _d(u.get("selection"))

    def count(key):
        return _e(_int(_d(sel.get(key)).get("count")))
    if not sel:
        counts = ""
    elif sel.get("kind") == "directory":
        counts = _own(
            f"of {_e(_int(sel.get('listed')))} listed rows, {_e(_int(sel.get('security_admitted')))} read as common "
            f"stock and {_e(_int(sel.get('security_excluded')))} were refused; the seed list kept "
            f"{count('seed_overrides')} of the refused and added {count('seed_added')} the directory does not list; "
            f"{count('capacity_excluded')} were cut at the capacity; {_e(_int(sel.get('intended')))} stocks were "
            "intended.")
    else:
        counts = _own(
            f"the stocks were not selected from the directory (a selection of kind "
            f"<code>{_e(_text(sel.get('kind')))}</code>): {_e(_int(sel.get('manual_admitted')))} were named, and "
            f"{_e(_int(sel.get('intended')))} stocks were intended.")
    label = u.get("label")
    return body + _tonight(label, "this record carries no universe label.") + counts


def coverage(data: dict, r: Rules) -> str:
    from src import inputs, pipeline
    run = _d(data.get("run"))
    basis = _d(run.get("input_basis"))
    lookback = r.get("pipeline", "lookback_days", pipeline.LOOKBACK_DAYS)
    minimum = r.get("pipeline", "min_coverage_fraction", pipeline.MIN_COVERAGE_FRACTION)
    budget = r.get("pipeline", "fetch_budget_seconds", pipeline.FETCH_BUDGET_SECONDS)
    errors = r.get("pipeline", "max_error_fraction", pipeline.MAX_ERROR_FRACTION)
    items = [
        f"<li>Daily bars over {_e(_g(lookback))} sessions"
        + (f", from {_e(_text(basis.get('provider')))} ({_e(_text(basis.get('feed')))} feed, "
           f"{_e(_text(basis.get('adjustment')))}-adjusted, {_e(_text(basis.get('timeframe')))})" if basis else "")
        + ".</li>",
        "<li>A stock is measured only with a bar on the signal session and on the session before it. If fewer than "
        f"{_e(_frac(minimum))} of the intended stocks have a usable bar, nothing is published.</li>",
        f"<li>The fetch has a budget of {_e(_g(budget))} seconds; past it the run continues with what it has. More "
        f"names raising inside the scan than {_e(_frac(errors))} of them is a code fault, and stops the run.</li>",
    ]
    fraction = r.rule("pipeline", "stale_tolerance_fraction")
    if fraction is not None:
        version = r.rule("pipeline", "input_tolerance_version")
        block_version = _d(run.get("input_tolerance")).get("version")
        first = (" A stock whose request window holds no bar before the signal session is counted beside that tail "
                 "against the same limit." if _num(version) and version >= inputs.FIRST_SESSIONS_VERSION else "")
        # the version the rules archived; a record from before they archived one says what its own block wrote
        versioned = (f"tolerance version {_e(_g(version))}" if version is not None else
                     "the rules archive no tolerance version; this record's own block is version "
                     f"{_e(_g(block_version))}" if _num(block_version) else "the rules archive no tolerance version")
        sessions_max = r.rule("pipeline", "stale_sessions_max")
        if sessions_max is not None:
            ending = f"each ends within {_e(_g(sessions_max))} sessions before the signal session"
            again = f"reads the sessions it missed again, the newest {_e(_g(sessions_max))} at most"
        else:
            # the first tolerance: a stale frame one session behind, and the longer bound not yet a rule
            ending = ("each ends on the session before the signal session ("
                      + r.missing("pipeline", "stale_sessions_max", "a longer bound") + ")")
            again = "reads the session it missed again"
        items.append(
            f"<li>Status only, never a gate: a night is not called degraded for a tail of stocks whose bars end early, "
            f"when those stale frames are the night's only gap, none of them is under an unfinished open model plan, "
            f"that tail is at most {_e(_frac(fraction))} of the intended stocks (rounded down) and {ending}; up to "
            f"{_e(_g(r.rule('pipeline', 'stale_names_max')))} are named in full ({versioned}).{_e(first)} A stale "
            f"stock is never measured, and the next session's run {again}.</li>")
    else:
        items.append("<li>" + r.missing("pipeline", "stale_tolerance_fraction", "the stale tolerance") + " A night "
                     "with any stock's bars ending early was degraded.</li>")
    seed = r.rule("pipeline", "seed_stale_version")
    if seed is not None:
        items.append(f"<li>A stale stock on the seed list alone, not in the directory, is named (seed check version "
                     f"{_e(_g(seed))}).</li>")
    else:
        items.append("<li>" + r.missing("pipeline", "seed_stale_version", "the seed check of the stale stocks")
                     + "</li>")
    if r.has("inputs"):
        items.append(f"<li>The input ledger (version {_e(_g(r.rule('inputs', 'version')))}) reconciles every "
                     "intended stock to its outcome.</li>")
    else:
        items.append("<li>" + r.missing("inputs", None, "the input ledger that reconciles every intended stock")
                     + "</li>")
    acceptance = _d(_d(run.get("coverage")).get("acceptance"))
    tonight = ""
    if acceptance:
        # three different words, each named: the run's own, the ledger's, and the tolerance's
        tonight = _own(
            f"the run's own status is <code>{_e(_text(run.get('status')))}</code>; the input ledger's acceptance is "
            f"<code>{_e(_text(acceptance.get('status')))}</code>; the stale tolerance's verdict is "
            f"<code>{_e(_text(_d(run.get('input_tolerance')).get('verdict')))}</code>; "
                   f"{_e(_int(acceptance.get('ready_stocks')))} of {_e(_int(acceptance.get('intended_stocks')))} "
                   "intended stocks had usable bars.")
    return ("<ul>" + "".join(items) + "</ul>" + tonight
            + _tonight(_d(run.get("input_tolerance")).get("sentence"), "this record carries no stale-tolerance sentence.")
            + _tonight(_d(run.get("stale_followup")).get("sentence"), "this record carries no follow-up sentence.")
            + _tonight(_d(run.get("seed_stale")).get("sentence"), "this record carries no seed check."))


def _undefined(inputs: dict, key: str, down_key: str) -> bool:
    """A ratio the record wrote as none because nothing broke down in its
    window: ``breadth.ratios()`` gives none exactly then, and ``regime()``
    fires no rule on it."""
    down = inputs.get(down_key)
    return key in inputs and inputs[key] is None and (down is None or (_num(down) and not down))


def _ratio_fired(inputs: dict, key: str, down_key: str, threshold) -> str:
    """Whether a ratio rule fired: an undefined ratio fires none."""
    return "clear" if _undefined(inputs, key, down_key) else _fired(inputs.get(key), threshold, under=True)


def _ratio(inputs: dict, key: str, up_key: str, down_key: str, span) -> str:
    """A ratio beside the sums it is made of, over its own sessions."""
    ratio = "undefined" if _undefined(inputs, key, down_key) else _g(inputs.get(key))
    return (f"{ratio} ({_int(inputs.get(up_key))} up, {_int(inputs.get(down_key))} down over {_g(span)} sessions)")


def _fired(value, threshold, under: bool) -> str:
    if not (_num(value) and _num(threshold)):
        return "not read"
    return "fired" if (value < threshold if under else value >= threshold) else "clear"


def market(data: dict, r: Rules) -> str:
    from src import breadth, pipeline
    regime = _d(_d(data.get("breadth")).get("regime"))
    t = _d(regime.get("thresholds"))
    i = _d(regime.get("inputs"))
    burst_pct = r.get("breadth", "burst_pct", breadth.BURST_PCT)
    big = r.get("breadth", "month_big_move_pct", breadth.MONTH_BIG_MOVE_PCT)
    long_n = r.get("breadth", "ratio_long_sessions", breadth.RATIO_LONG_SESSIONS)
    short_n = r.get("breadth", "ratio_short_sessions", breadth.RATIO_SHORT_SESSIONS)
    alarm = r.get("breadth", "down4_alarm", breadth.DOWN4_ALARM)
    hot = r.get("breadth", "up50_month_hot", breadth.UP50_MONTH_HOT)
    reference = r.get("breadth", "reference_universe", breadth.REFERENCE_UNIVERSE)
    standing = [
        ["red", f"today's down-{_e(_g(burst_pct))}% count reaches {_e(_g(alarm))}, scaled"],
        ["red", f"the {_e(_g(long_n))}-session ratio is under "
                f"{_e(_g(r.get('breadth', 'red_ratio_10d', breadth.RED_RATIO_10D)))}"],
        ["red", f"the {_e(_g(short_n))}-session ratio is under "
                f"{_e(_g(r.get('breadth', 'red_ratio_5d', breadth.RED_RATIO_5D)))} and today's down count is larger "
                f"than its up count"],
        ["yellow", f"the {_e(_g(long_n))}-session ratio is under "
                   f"{_e(_g(r.get('breadth', 'yellow_ratio_10d', breadth.YELLOW_RATIO_10D)))}"],
        ["yellow", f"more than {_e(_g(hot))} names up {_e(_g(big))}% within a month, scaled"],
    ]
    rows = []
    if t and i:
        five = _ratio_fired(i, "ratio_5d", "down4_5d", t.get("ratio_5d_red"))
        if five == "fired" and not (_num(i.get("down4")) and _num(i.get("up4")) and i["down4"] > i["up4"]):
            five = "clear"
        up50 = i.get("up50_month")
        long_ratio = _ratio(i, "ratio_10d", "up4_10d", "down4_10d", long_n)
        rows = [
            ["red", _e(_fired(i.get("down4"), t.get("down4_alarm"), under=False)),
             f"down {_e(_g(burst_pct))}% today at or over {_e(_g(t.get('down4_alarm')))} "
             f"({_e(_g(alarm))} of {_e(_int(t.get('reference_universe')))} scaled to "
             f"{_e(_int(t.get('universe')))} names)",
             _e(_g(i.get("down4")))],
            ["red", _e(_ratio_fired(i, "ratio_10d", "down4_10d", t.get("ratio_10d_red"))),
             f"{_e(_g(long_n))}-session up/down ratio under {_e(_g(t.get('ratio_10d_red')))}", _e(long_ratio)],
            ["red", _e(five),
             f"{_e(_g(short_n))}-session ratio under {_e(_g(t.get('ratio_5d_red')))} while today's down "
             f"count exceeds its up count",
             f"{_e(_ratio(i, 'ratio_5d', 'up4_5d', 'down4_5d', short_n))}; today {_e(_g(i.get('down4')))} down, "
             f"{_e(_g(i.get('up4')))} up"],
            ["yellow", _e(_ratio_fired(i, "ratio_10d", "down4_10d", t.get("ratio_10d_yellow"))),
             f"{_e(_g(long_n))}-session ratio under {_e(_g(t.get('ratio_10d_yellow')))}", _e(long_ratio)],
            ["yellow",
             _e("not read" if not (_num(up50) and _num(t.get("up50_month_hot")))
                else "fired" if up50 > t["up50_month_hot"] else "clear"),
             f"up {_e(_g(big))}% in a month over {_e(_g(t.get('up50_month_hot')))} "
             f"({_e(_g(hot))} of {_e(_int(t.get('reference_universe')))} scaled)",
             _e(_g(up50))],
        ]
    multipliers = _d(r.get("breadth", "size_multiplier", breadth.SIZE_MULTIPLIER))
    trade = r.get("pipeline", "trade_grades", list(pipeline.TRADE_GRADES))
    yellow = r.get("pipeline", "yellow_grades", list(pipeline.YELLOW_GRADES))
    grades = {"green": _words(trade), "yellow": _words(yellow), "red": "none"}
    lights = _table("What each light admits", ["light", "size multiplier", "grades admitted"],
                    [[_e(k), _e(_g(multipliers.get(k))), _e(grades[k])] for k in LIGHTS])
    volume = r.get("breadth", "min_volume", breadth.MIN_VOLUME)
    month = r.get("breadth", "month_sessions", breadth.MONTH_SESSIONS)
    span = r.get("breadth", "quarter_sessions", breadth.QUARTER_SESSIONS)
    span_pct = r.get("breadth", "quarter_move_pct", breadth.QUARTER_MOVE_PCT)
    penny = r.get("breadth", "penny", breadth.PENNY)
    counts = (
        "<ul>"
        f"<li>Up {_e(_g(burst_pct))}%: the close at least {_e(_g(burst_pct))}% over the previous close, on at least "
        f"{_e(_int(volume))} shares and more than the previous session's. Down {_e(_g(burst_pct))}% is the mirror, "
        "with the same volume tests.</li>"
        f"<li>Up or down off an extreme: the close {_e(_g(span_pct))}% "
        f"or more over the lowest close, or under the highest, of the last "
        f"{_e(_g(span))} sessions, measured with {_e(_usd(penny))} added to each price (the published "
        f"formula's guard against a price near nothing).</li>"
        f"<li>Up or down a month: the close {_e(_g(r.get('breadth', 'month_move_pct', breadth.MONTH_MOVE_PCT)))}%, or "
        f"{_e(_g(big))}%, or more away from the close {_e(_g(month))} sessions earlier, when that close was at least "
        f"{_e(_usd(r.get('breadth', 'min_month_price', breadth.MIN_MONTH_PRICE)))}.</li>"
        f"<li>The off-an-extreme and month counts need the average close times the average volume over those "
        f"{_e(_g(month))} sessions to be at least "
        f"{_e(_dollars(r.get('breadth', 'min_dollar_volume_20', breadth.MIN_DOLLAR_VOLUME_20)))}.</li>"
        f"<li>Counted, shown and part of no rule: stocks {_e(_g(r.get('breadth', 'move_13_pct', breadth.MOVE_13_PCT)))}% "
        f"or more off their lowest or highest close of the last "
        f"{_e(_g(r.get('breadth', 'sessions_34', breadth.SESSIONS_34)))} sessions (with the same guard), and the "
        f"share closing above their "
        f"{_e(_g(r.get('breadth', 'ma_sessions', breadth.MA_SESSIONS)))}-session average.</li>"
        f"<li>The ratios: the up counts over the down counts across {_e(_g(short_n))} and {_e(_g(long_n))} sessions, "
        f"each rounded to {_e(_g(r.code('breadth.RATIO_DECIMALS', breadth.RATIO_DECIMALS)))} places and compared "
        "as rounded. A ratio with no down count is undefined and fires no rule.</li>"
        f"<li>A count threshold is his reading over about {_e(_int(reference))} stocks, so it is scaled before it is "
        f"compared: the threshold times tonight's measured stocks over the reference, rounded to "
        f"{_e(_g(r.code('breadth.THRESHOLD_DECIMALS', breadth.THRESHOLD_DECIMALS)))} place. Ratios are never "
        "scaled.</li>"
        f"<li>Informational, never the verdict: fewer stocks down {_e(_g(span_pct))}% off their "
        f"{_e(_g(span))}-session high than the scaled "
        f"{_e(_g(r.get('breadth', 'down25_quarter_oversold', breadth.DOWN25_QUARTER_OVERSOLD)))} is an oversold "
        "flag.</li>"
        "</ul>")
    oversold = regime.get("oversold_extreme")
    flag = (_own(f"{_e(_g(i.get('down25_quarter')))} stocks down {_e(_g(span_pct))}% off their "
                 f"{_e(_g(span))}-session high against the scaled {_e(_g(t.get('down25_quarter_oversold')))}: the oversold flag is "
                 f"{_e('on' if oversold is True else 'off' if oversold is False else UNRECORDED)}.") if t and i else "")
    notes = [n.get("text") for n in _l(_d(data.get("breadth")).get("notes")) if isinstance(n, dict)
             and isinstance(n.get("text"), str)]
    notes_html = ("<p class=\"sc-hint\">The record's own notes beside the counts, in the record's words: "
                  + "; ".join(_e(n) for n in notes) + ".</p>" if notes else "")
    verdict = regime.get("verdict")
    return (
        f"<p>Tonight's light is <strong>{_e(verdict if isinstance(verdict, str) and verdict else UNRECORDED)}</strong>. "
        f"Red on any red rule, yellow on any yellow rule, green otherwise. The count thresholds are Bonde's counts "
        f"over his reference universe of {_e(_int(reference))} names, scaled to tonight's measurable universe; the "
        f"ratios are not scaled. This gate is this project's reading of his Market Monitor; it is not shown here to "
        f"improve outcomes.</p>"
        + "<h3>The rules, as this record's rules archive them</h3>"
        + _table("The light's rules", ["tier", "rule"], standing)
        + "<h3>Tonight</h3>"
        + (_table("Tonight's light, rule by rule",
                  ["tier", "tonight", "rule (tonight's thresholds)", "tonight's value"], rows) if rows
           else "<p>The record carries no regime inputs to print.</p>")
        + "<h3>What each light admits</h3>" + lights
        + "<h3>How the counts are made</h3>" + counts + flag + notes_html)


def discovery(data: dict, r: Rules) -> str:
    from src import scans
    ratio = r.get("burst", "min_ratio", scans.BURST_RATIO)
    burst_pct = _g(_derived(ratio * PERCENT - PERCENT, ratio)) + "%" if _num(ratio) else "an unrecorded percentage"
    burst_volume = r.get("burst", "min_volume", scans.MIN_VOLUME)
    above, above_mark = r.flag("burst", "volume_above_prior", True)
    dollar = r.get("dollar", "min_move", scans.DOLLAR_MOVE)
    dollar_volume = r.get("dollar", "min_volume_exclusive", scans.MIN_VOLUME)
    down = r.get("breakdown", "max_ratio", scans.BREAKDOWN_RATIO)
    down_above, down_mark = r.flag("breakdown", "volume_above_prior", True)
    down_volume = r.get("breakdown", "min_volume", scans.MIN_VOLUME)
    labels = r.code("scans.SETUP_LABELS", scans.SETUP_LABELS)
    prior = r.get("prior_volume", "sessions", scans.PRIOR_VOLUME_SESSIONS)
    scans_html = (
        "<ul>"
        f"<li><strong>The {_e(burst_pct)} burst scan</strong>: the close at least {_e(_g(ratio))}× the previous close, "
        + (f"volume above the previous session's{_e(above_mark)}, " if above is True else "")
        + f"and at least {_e(_int(burst_volume))} shares.</li>"
        f"<li><strong>The dollar scan</strong>: the close at least {_e(_usd(dollar))} over the session's own open (the "
        f"day's body, the gap excluded), on more than {_e(_int(dollar_volume))} shares. It asks nothing of the day's "
        "gain, its range, the previous session's volume or the price.</li>"
        f"<li><strong>A breakdown day</strong>, the burst's mirror: the close at most {_e(_g(down))}× the previous "
        + (f"close, on more volume than the previous session's{_e(down_mark)}" if down_above is True else "close")
        + f" and at least {_e(_int(down_volume))} shares. The setting-up list counts these. The checklist's base "
        "counts a breakdown on the price alone: every close at or under its own breakdown ratio of the previous "
        "close, whatever its volume.</li>"
        "<li>Each candidate records its route: which of the scans found it. Being found is "
        "not being admitted and is not a grade.</li>"
        "</ul>")
    dt_ratio = r.get("dt", "min_ratio", scans.DT_RATIO)
    pool = (
        "<h3>The setting-up pool</h3>"
        f"<p>A quiet day -- the day's change within {_e(_g(r.get('quiet', 'max_abs_pct', scans.QUIET_PCT)))}% either way "
        "-- that passes any of these momentum tests, each asking the lowest volume of the prior "
        f"{_e(_g(prior))} sessions:</p><ul>"
        f"<li>{_e(_text(_d(labels).get('dt')))}: the close at least {_e(_g(dt_ratio))}× the lowest low of the last "
        f"{_e(_g(r.get('dt', 'low_sessions', scans.LOW_LOOKBACK)))} sessions, that prior volume at least "
        f"{_e(_int(r.get('dt', 'min_prior_volume', scans.MIN_VOLUME)))} shares.</li>"
        f"<li>{_e(_text(_d(labels).get('ti65')))}: the average close of the last "
        f"{_e(_g(r.get('ti65', 'short_sessions', scans.TI_SHORT_SESSIONS)))} sessions more than "
        f"{_e(_g(r.get('ti65', 'min_ratio_exclusive', scans.TI65_RATIO)))}× that of the last "
        f"{_e(_g(r.get('ti65', 'long_sessions', scans.TI_LONG_SESSIONS)))}, that prior volume more than "
        f"{_e(_int(r.get('ti65', 'min_prior_volume_exclusive', scans.MIN_VOLUME)))} shares.</li>"
        f"<li>{_e(_text(_d(labels).get('mdt')))}: the close more than "
        f"{_e(_g(r.get('mdt', 'min_ratio_exclusive', scans.MDT_RATIO)))}× the average close of the last "
        f"{_e(_g(r.get('mdt', 'avg_sessions', scans.MDT_SESSIONS)))} sessions, that prior volume more than "
        f"{_e(_int(r.get('mdt', 'min_prior_volume_exclusive', scans.MIN_VOLUME)))} shares.</li></ul>")
    ep_ratio = r.get("ep", "min_ratio_exclusive", scans.EP_RATIO)
    quiet = (
        "<h3>Computed, and deciding nothing</h3><ul>"
        f"<li>The episodic pivot: the close more than {_e(_g(ep_ratio))}× the previous close, on more than "
        f"{_e(_g(r.get('ep', 'volume_mult_exclusive', scans.EP_VOLUME_MULT)))}× the average volume of the "
        f"{_e(_g(r.get('ep', 'avg_volume_sessions', scans.EP_VOLUME_SESSIONS)))} sessions before and at least "
        f"{_e(_int(r.get('ep', 'min_volume', scans.EP_MIN_VOLUME)))} shares; and a volume-only variant, which asks "
        f"nothing of the day's gain: at least "
        f"{_e(_int(r.get('ep_9m', 'min_volume', scans.EP9M_MIN_VOLUME)))} shares at a price of at least "
        f"{_e(_usd(r.get('ep_9m', 'min_price', scans.MIN_PRICE)))}.</li>"
        f"<li>The trend-intensity low-risk entry: a trend-intensity ratio of at least "
        f"{_e(_g(r.get('lre', 'min_ti65', scans.TI65_RATIO)))}, the session before closing under "
        f"{_e(_g(r.get('lre', 'max_prior_ratio_exclusive', scans.LRE_MAX_PRIOR_RATIO)))}× the session before that, "
        f"a price of at least "
        f"{_e(_usd(r.get('lre', 'min_price', scans.MIN_PRICE)))} and prior volume of at least "
        f"{_e(_int(r.get('lre', 'min_prior_volume', scans.MIN_VOLUME)))} shares; and a day that closes over its own "
        "open and over the previous close, on a larger change than the session before made.</li></ul>")
    return scans_html + pool + quiet


def _checks(data: dict) -> dict:
    """Each letter's first recorded check, by letter."""
    out = {}
    for b in _l(data.get("bursts")):
        for c in _l(_d(_d(b).get("quality")).get("checks")):
            if isinstance(c, dict) and isinstance(c.get("letter"), str):
                out.setdefault(c["letter"], c)
    return out


def _bands(value):
    """Grade bands as (floor, grade) pairs, or None when they are not that shape."""
    if not isinstance(value, (list, tuple)) or not value:
        return None
    out = []
    for band in value:
        if not isinstance(band, (list, tuple)):
            return None
        try:
            floor, grade = band
        except ValueError:
            return None
        if not (_num(floor) and isinstance(grade, str)):
            return None
        out.append((floor, grade))
    return out


def _filled(template: str, r: Rules, family: str, code: dict) -> str:
    """A sentence of the page's own with each ``{name}`` the record's archived
    ``family.name`` (the code's, marked, where it archives none), escaped."""
    names = [name for _, name, _, _ in Formatter().parse(template) if name]
    return _e(template.format(**{name: _g(r.get(family, name, code.get(f"{family}.{name}"))) for name in names}))


def checklist(data: dict, r: Rules) -> str:
    from src import grader, quality
    checks = _checks(data)
    unrecorded = "(no candidate tonight recorded its words)"
    weights = {k: r.get("quality", f"weight_{k.lower()}", w) for k, w in quality.WEIGHTS.items()}

    def words(letter, field):
        c = checks.get(letter)
        value = c.get(field) if isinstance(c, dict) else None
        return value if isinstance(value, str) and value.strip() else unrecorded
    table = _table("The checklist, in the record's words",
                   ["letter", "what it checks", "points", "passes when (and its A+ standard), in the record's words"],
                   [[_e(k), _e(words(k, "label")), _e(_g(w)), _e(words(k, "threshold"))] for k, w in weights.items()]
                   + [[_e(k), _e(words(k, "label")), "no points (counts toward the A+ tally only)",
                       _e(words(k, "threshold"))] for k in quality.EXTRA_CHECKS])
    asks = "<ul>" + "".join(
        f"<li><strong>{_e(letter)}</strong>: {_filled(ordinary, r, 'quality', quality.RULES)} "
        f"<em>At its A+ standard</em>: {_filled(a_plus, r, 'quality', quality.RULES)}</li>"
        for letter, (ordinary, a_plus) in zip(quality.LETTERS + quality.EXTRA_CHECKS, LETTER_WORDS)) + "</ul>"
    constants = _table("The constants behind each letter", ["letter", "its archived constants"],
                       [[_e(letter), "; ".join(f"<code>{_e(key)}</code> = "
                                               f"{_e(_shown(r.get('quality', key, quality.RULES.get('quality.' + key))))}"
                                               for key in keys)]
                        for letter, keys in zip(quality.LETTERS + quality.EXTRA_CHECKS, LETTER_KEYS)])
    base = r.get("quality", "base_search_sessions", quality.BASE_SEARCH_SESSIONS)
    leg = r.get("quality", "leg_search_sessions", quality.LEG_SEARCH_SESSIONS)
    bands_value = r.get("provenance", "grade_bands", [list(b) for b in grader.GRADE_BANDS])
    bands = _bands(bands_value)
    # the bands are archived as a whole, so a list read from the code is marked once
    band_words = (", ".join(f"{g} from {_bare(s)}" for s, g in bands) + f", {grader.SKIP} under {_bare(bands[-1][0])}"
                  + _mark(bands_value) if bands else UNRECORDED)
    grades = [g for _, g in bands] if bands else []
    top, second, *_ = grades + [UNRECORDED, UNRECORDED]
    gates = r.get("provenance", "quality_gate_letters", list(quality.GRADE_GATE_LETTERS))
    cap = r.get("provenance", "quality_gate_cap", quality.GATE_CAP)
    # the bands the gate letters guard are the ones over the cap (``quality.GATED_GRADES``)
    gated = ", ".join(grades[:grades.index(cap)]) if cap in grades and grades.index(cap) else UNRECORDED
    letters = r.get("quality", "min_a_plus_letters", quality.MIN_A_PLUS_LETTERS)
    up_days = r.get("quality", "veto_up_days", quality.VETO_UP_DAYS)
    min_er = r.get("quality", "min_er", quality.MIN_ER)
    min_r2 = r.get("quality", "min_r2", quality.MIN_R2)
    min_leg = r.get("quality", "min_leg_sessions", quality.MIN_LEG_SESSIONS)
    vetoes = {}
    for b in _l(data.get("bursts")):
        for c in _l(_d(_d(b).get("quality")).get("checks")):
            if isinstance(c, dict) and c.get("key") in VETO_CHECKS and isinstance(c.get("threshold"), str):
                vetoes.setdefault(c["key"], (c.get("letter"), c["threshold"]))
    notes = (
        "<ul>"
        f"<li>Extension over the {_e(_g(r.get('quality', 'extension_sma_sessions', quality.EXTENSION_SMA_SESSIONS)))}-"
        f"session average, and the run-up over {_e(_g(r.get('quality', 'run_up_sessions', quality.RUN_UP_SESSIONS)))} "
        "sessions.</li>"
        f"<li>A price under {_e(_usd(r.get('quality', 'low_price_exclusive', quality.LOW_PRICE)))}, and a burst day up "
        f"{_e(_pct(r.get('quality', 'high_gain_pct', quality.HIGH_GAIN_PCT)))} or more.</li>"
        f"<li>Of the last {_e(_g(r.get('quality', 'history_max_breakouts', quality.HISTORY_MAX_BREAKOUTS)))} earlier "
        f"burst days in {_e(_g(r.get('quality', 'history_sessions', quality.HISTORY_SESSIONS)))} sessions, how many "
        f"closed higher {_e(_g(r.get('quality', 'history_follow_sessions', quality.HISTORY_FOLLOW_SESSIONS)))} "
        "sessions later.</li>"
        f"<li>A leg of {_e(_pct(r.get('quality', 'fast_leg_min_gain_pct', quality.FAST_LEG_MIN_GAIN_PCT)))} or "
        f"more in {_e(_g(r.get('quality', 'fast_leg_max_sessions', quality.FAST_LEG_MAX_SESSIONS)))} sessions or "
        "fewer.</li></ul>")
    return (
        f"<p>Every reaction candidate is measured. The base and the leg are located before anything is measured, and "
        f"where each begins is this project's reading. The base runs from the session after the earliest print of "
        f"the highest high of the {_e(_g(base))} sessions before the burst -- the last of them is not searched, so "
        f"the session before the burst never opens the base -- through the session before the burst. The leg runs "
        f"from the latest print of the lowest close of the {_e(_g(leg))} sessions before the base, to that high.</p>"
        + table
        + "<h3>What each letter asks, in this page's words</h3>" + asks
        + "<h3>The constants behind each letter</h3>" + constants
        + f"<p>A passed letter earns its points, a partial half. Bands: {_e(band_words)}. {_e(top)} also needs "
          f"{_e(_g(letters))} checks at their A+ standard, and is {_e(second)} without them; the top bands "
          f"({_e(gated)}) need {_e(' and '.join(gates) if _words(gates) != UNRECORDED else UNRECORDED)}"
          f"{_e(_mark(gates))} passed "
          f"outright or the grade is capped at {_e(_text(cap))}. The weighting is this project's: Bonde publishes no "
          f"weights or pass count.</p>"
        + f"<p>Vetoes ({_e(', '.join(quality.VETO_NAMES))}): <code>{_e(quality.VETO_UP_DAYS_NAME)}</code> at "
          f"{_e(_g(up_days))} or more rising closes in a row into the burst, of any size; "
          f"<code>{_e(quality.VETO_NOT_LINEAR)}</code> when the prior leg's efficiency ratio is under {_e(_g(min_er))} "
          f"and its R² under {_e(_g(min_r2))} (either at its line passes; a leg of fewer than {_e(_g(min_leg))} "
          f"sessions is unmeasured, and no veto). A veto makes the grade {_e(grader.SKIP)} whatever the score."
          + (" Tonight's records state them as: "
             + "; ".join(f"{_e(_text(letter))} — {_e(words)}" for letter, words in (vetoes[k] for k in VETO_CHECKS)) + "."
             if set(VETO_CHECKS) <= set(vetoes) else "")
          + "</p>"
        + "<h3>Noted on each row, deciding nothing</h3>" + notes)


def admission_section(data: dict, r: Rules) -> str:
    from src import admission
    if not r.has("admission"):
        return r.lacks("admission", "the discovery admission")
    policy = r.get("admission", "policy", admission.POLICY)
    version = r.get("admission", "version", admission.VERSION)
    routes = r.get("admission", "burst_routes", list(admission.BURST_ROUTES))
    checks = r.get("admission", "dollar_checks", [k for k, _ in admission.DOLLAR_CHECKS])
    names = dict(r.code("admission.DOLLAR_CHECKS", admission.DOLLAR_CHECKS))
    named = (" and ".join(f"{c} ({names[c].replace('_', ' ')})" if c in names else c for c in checks)
             if _words(checks) != UNRECORDED else UNRECORDED)
    return (
        f"<p><code>{_e(_text(policy))}</code> (version {_e(_g(version))}), the owner's decision.</p><ul>"
        f"<li>A candidate the burst scan found (a route of {_codes(routes)}) is admitted.</li>"
        f"<li>A candidate only the dollar scan found is admitted only when its checklist checks "
        f"{_e(named + _mark(checks))} passed. A "
        "check that could not be read is not a pass.</li>"
        "<li>A candidate that is not admitted keeps its checklist grade as research. It gets no plan, no ticket and "
        "no chart read. Admission is never a grade.</li></ul>"
        + _tonight(_d(_d(data.get("run")).get("admission")).get("sentence"), "this record carries no admission sentence."))


def reader(data: dict, r: Rules) -> str:
    from src import grader, pipeline, reader_authority, reader_coverage, review_selection
    run = _d(data.get("run"))
    parts = []
    reads = r.get("pipeline", "max_reads", pipeline.MAX_READS)
    policy = r.rule("pipeline", "reader_policy")
    if r.has("review_selection"):
        selection = r.rule("review_selection", "policy")
        asked = review_selection.BLOCKERS_BY_POLICY.get(selection) if isinstance(selection, str) else None
        # a feasible candidate is one the policy's own blockers name nothing against
        feasible = ("A candidate is feasible when all of these hold: "
                    + "; ".join(FEASIBLE_WORDS[b] for b in asked if b in FEASIBLE_WORDS)
                    + " (<code>review_selection.blockers()</code>)" if asked else
                    "This code does not know that policy, so what made a candidate feasible under it is not listed")
        parts.append(
            f"<p><code>{_e(_text(selection))}</code> (version "
            f"{_e(_g(r.rule('review_selection', 'version')))}) chooses which candidates the chart reader reads, at "
            f"most {_e(_g(reads))} a night.</p><ul>"
            f"<li>The feasible candidates come before any other, in the order "
            f"<code>{_e(_text(r.rule('review_selection', 'order')))}</code> (grades ranked "
            f"{_e(_words(r.rule('review_selection', 'grade_order'), ' over '))}). {feasible}. In the record's words, "
            f"feasibility is: {_e(_text(r.rule('review_selection', 'feasibility')))}.</li>"
            f"<li>Then at most {_e(_g(r.rule('review_selection', 'research_max')))} research reads, "
            f"{_e(_g(r.rule('review_selection', 'ranked_research')))} by rank and the rest by the rotation "
            f"<code>{_e(_text(r.rule('review_selection', 'rotation')))}</code>, from the pool: "
            f"{_e(_text(r.rule('review_selection', 'research_pool')))}. A research read cannot produce a ticket by "
            "itself.</li></ul>")
    else:
        parts.append(f"<p>At most {_e(_g(reads))} candidates are read a night.</p>"
                     + r.lacks("review_selection", "the account-feasible review selection"))
    if isinstance(policy, str):
        parts.append(
            f"<p><strong>What a read is needed for</strong> (<code>{_e(policy)}</code>): a burst ticket needs an "
            "accepted review. The reader sees a chart and the recorded measurements; it may confirm a grade or lower "
            "it and never raise it (<code>grader.final_grade()</code>). A name with no accepted review keeps its "
            "grade as research and gets no ticket.</p>")
    else:
        parts.append("<p>" + r.missing("pipeline", "reader_policy", "the rule that a burst ticket needs an accepted "
                                                                       "review")
                     + " The reader could lower a grade and never raise it; a name it did not review kept its "
                       "mechanical grade and could still get a ticket.</p>")
    authority = r.rule("grading", "reader_authority_version")
    request = r.rule("grading", "reader_request_version")
    contract = r.rule("grading", "discovery_version")
    if contract is not None:
        parts.append(f"<p>The request tells the reader which scan found the candidate and which of that scan's rules "
                     f"apply to it (discovery contract version {_e(_g(contract))}).</p>")
    else:
        parts.append("<p>" + r.missing("grading", "discovery_version", "the discovery contract, which tells the reader "
                                       "which scan found a candidate and which of that scan's rules apply to it,")
                     + "</p>")
    if authority is not None:
        versions = (f"reader authority version {_e(_g(authority))}"
                    + (f", request version {_e(_g(request))}" if request is not None else
                       "; the rules archive no request version"))
        follows = " and no ticket follows" if isinstance(policy, str) else ""
        text = (f"<p>A reply that lowers a grade must cite recorded evidence its criterion allows ({versions}). A "
                "reply that does not is refused whole (<code>reader_authority.validate()</code>) and is not asked "
                f"again: the mechanical grade stands{follows}.")
        if type(authority) is int and authority == reader_authority.VERSION:
            criteria = r.code("reader_authority.CRITERIA", reader_authority.CRITERIA)
            rows = [[f"<code>{_e(name)}</code>", _e(", ".join(spec[-1]))] for name, spec in criteria.items()]
            parts.append(text + " The checks each criterion may cite, in the code as it stands:</p>"
                         + _table("What each criterion may cite", ["criterion", "may cite the checks"], rows))
        else:
            parts.append(text + f" This code holds reader authority version "
                                f"{_e(_g(reader_authority.VERSION))}, so what that version let a criterion cite is "
                                "not listed.</p>")
    else:
        parts.append("<p>" + r.missing("grading", "reader_authority_version", "the reader-authority contract")
                     + "</p>")
    parts.append(
        f"<p>A request that fails in transit is tried at most {_e(_g(r.code('grader.ATTEMPTS', grader.ATTEMPTS)))} "
        f"times; a request the API refuses as invalid is not retried, and after "
        f"{_e(_g(r.code('grader.REQUEST_OUTAGE_AFTER', grader.REQUEST_OUTAGE_AFTER)))} refused alike the rest are "
        "not asked.</p>")
    fraction = r.rule("pipeline", "reader_refusal_fraction")
    floor = r.rule("pipeline", "reader_refusal_min")
    reads_block = _d(run.get("reads"))
    if fraction is not None:
        parts.append(
            f"<p>Status only: refused replies up to {_e(_frac(fraction))} of the night's reads, rounded down"
            + (f" -- or up to {_e(_g(floor))} where that is more, a floor that never reaches every read --"
               if floor is not None else "")
            + " do not degrade the night, while every other read was accepted and no refused name is a name the "
              "light would have planned. A night with no accepted read is unavailable, whatever refused it."
            + ("" if floor is not None else
               " " + r.missing("pipeline", "reader_refusal_min", "a floor under that share of the reads"))
            + "</p>")
        version = r.rule("pipeline", "reads_version")
        causes = r.code("reader_coverage.FAILURES_BY_VERSION", reader_coverage.FAILURES_BY_VERSION)
        # the rules archive the block's version from its second on; a record from before says its own
        said = version if version is not None else reads_block.get("version")
        named = ("" if version is not None else "the rules archive no reads version; this record's own block is ")
        if type(said) is int and said in causes:
            parts.append(f"<p>The night's reads ({named}version {_e(said)}) count a name without an accepted reading "
                         f"by its cause: {_codes(list(causes[said]))}.</p>")
        else:
            parts.append(f"<p>This record's reads are of version {_e(_shown(said))}, which this code cannot read: no "
                         "cause is listed.</p>")
    else:
        parts.append("<p>" + r.missing("pipeline", "reader_refusal_fraction",
                                       "the tolerance for refused replies, and the reads block's causes") + "</p>")
    sel = _d(run.get("review_selection"))
    if reads_block or sel:
        verdict = reads_block.get("verdict")
        parts.append(_own(
            f"the model <code>{_e(_text(run.get('model')))}</code>; "
            f"{_e(_int(reads_block.get('done')))} of {_e(_int(reads_block.get('requested')))} reads done"
            + (f" (the reads block's verdict: {_e(verdict)})" if isinstance(verdict, str) and verdict else "")
            + (f"; of {_e(_int(sel.get('discovered')))} discovered, {_e(_int(sel.get('feasible')))} feasible, "
               f"{_e(_int(sel.get('research_pool')))} in the research pool, {_e(_int(sel.get('requested')))} "
               f"requested, {_e(_int(sel.get('unused_capacity')))} reads unused" if sel else "")
            + "."))
    parts.append(_tonight(reads_block.get("sentence"),
                          "the reads block writes a sentence only for a shortfall, and carries none."
                          if "verdict" in reads_block else "this record carries no reads sentence."))
    parts.append(_tonight(_d(run.get("reader_usage")).get("sentence"), "this record carries no reader cost."))
    return "".join(parts)


def _stage_names(data: dict, r: Rules) -> dict:
    """The record's own words for each reaction stage of the funnel version
    its rules archived; none where it archives no funnel, or a version this
    code does not know."""
    from src import funnel
    version = r.rule("funnel", "version")
    if type(version) is not int or version not in funnel.REACTION_STAGES_BY_VERSION:
        return {}
    labels = _d(_d(data.get("funnel")).get("labels"))
    return {s: labels[s] for s in funnel.REACTION_STAGES_BY_VERSION[version]
            if isinstance(labels.get(s), str) and labels[s].strip()}


def gates(data: dict, r: Rules) -> str:
    names = _stage_names(data, r)
    items = []
    for key, words, needs, what, stages in GATES:
        if needs is not None and not r.has(*needs):
            # a gate that arrived with a rule this record does not archive was not that gate that night
            items.append(f"<li>{r.missing(*needs, what)} {_e(GATE_ABSENT.get(key, GATE_ABSENT[None]))}</li>")
            continue
        said = [names[s] for s in stages if s in names]
        items.append(f"<li>{_e(words)}"
                     + (f" <span class=\"sc-hint\">The funnel names a candidate stopped here: {_e('; '.join(said))}.</span>"
                        if said else "") + "</li>")
    ordered = [names[s] for s in PLAN_PRECEDENCE if s in names]
    return ("<p>A reaction candidate gets a ticket only when it passes every gate, in this order "
            "(<code>pipeline._make_plans()</code>, then the allocation):</p><ol>" + "".join(items) + "</ol>"
            + (f"<p>The funnel names each candidate at the gate that stopped it, and at no other. A candidate that "
               f"fails several of the gates from the "
               f"ticket rule on is named by the earliest of these that applies: {_e('; '.join(ordered))}. So a "
               "candidate the ticket rule withholds, or whose budget buys no whole share, is named for the event "
               "when the registry also blocks it, though the run writes and sizes the ticket before it asks the "
               "registry.</p>" if ordered else
               "<p>" + (r.missing("funnel", None, "the candidate funnel") if not r.has("funnel") else
                        "This record's funnel is of a version this code cannot read.")
               + " No stage names are printed beside the gates.</p>")
            + "<p>On a red night the light admits no grade, so every candidate stops at the grade gate"
            + (f" under the funnel's name for it ({_e(names['market'])})" if "market" in names else "")
            + ", and the record says nothing of the later gates for that night.</p>")


def ticket(data: dict, r: Rules) -> str:
    from src import plan, report
    trigger_rule = _trigger_rule(r)
    cents = r.get("plan", "trigger_cents", plan.TRIGGER_CENTS)
    fraction = r.get("plan", "trigger_fraction", plan.TRIGGER_FRACTION)
    # the outer extension line is read off the record alone: only plan.py derives anything from its constant
    above = r.rule("plan", "entry_above_pct")
    below = r.get("plan", "entry_below_pct", plan.ENTRY_BELOW_PCT)
    gap = r.get("plan", "skip_gap_pct", plan.SKIP_GAP_PCT)
    max_stop = r.get("plan", "max_stop_pct", plan.MAX_STOP_PCT)
    window = r.get("plan", "entry_window_minutes", plan.ENTRY_WINDOW_MINUTES)
    entry_window = r.get("plan", "entry_window", plan.ENTRY_WINDOW)
    limit_rule = _limit_rule(r)
    slip = r.get("plan", "assumed_slippage_pct", plan.ASSUMED_SLIPPAGE_PCT)
    cushion = (f"the larger of {_e(_usd(cents))} and "
               f"{_e(_pct(_derived(fraction * PERCENT, fraction) if _num(fraction) else None))} of the close")
    buy = ("the burst close plus " + cushion if trigger_rule == "close_plus_cushion"
           else "the burst close itself" if trigger_rule == plan.LEGACY_BURST_TRIGGER_RULE
           else "not stated here: this code does not implement the rule this record archives")
    if limit_rule == plan.LIMIT_RULE:
        limit = (f"<li><strong>Limit</strong> (<code>{_e(limit_rule)}</code>): the close plus {_e(_pct(above))} (the "
                 f"outer extension line), narrowed to the highest price at which the stop is still within "
                 f"{_e(_pct(max_stop))} of the limit.</li>")
    elif limit_rule is None:
        # before the rule the limit was the outer line itself, and a stop past his line there withheld the ticket
        limit = ("<li><strong>Limit</strong>: "
                 + r.missing("plan", "limit_rule", "the limit set from the stop")
                 + f" The limit was the outer extension line itself: the close plus {_e(_pct(above))}.</li>")
    else:
        limit = (f"<li><strong>Limit</strong> (<code>{_e(limit_rule)}</code>): not stated here: this code does not "
                 "implement the limit rule this record archives.</li>")
    words = {"window": _text(entry_window), "trigger": "[buy stop]", "limit": "[limit]", "stop": "[stop]",
             "skip_below": "[skip-under line]"}
    terms = [t.format(**words) for t in (plan.ORDER_TERM_DAY, plan.ORDER_TERM_ABOVE_LIMIT, plan.ORDER_TERM_BELOW_SKIP,
                                         plan.ORDER_TERM_STOP)]
    targets = (
        f"always {_e(_pct(r.get('plan', 'target_low_pct', plan.TARGET_LOW_PCT)))} and "
        f"{_e(_pct(r.get('plan', 'target_high_pct', plan.TARGET_HIGH_PCT)))} over the indicative entry. A close under "
        f"{_e(_usd(r.get('plan', 'low_price_band_usd', plan.LOW_PRICE_BAND_USD)))} adds a note that such bursts can "
        f"run {_e(_pct(r.get('plan', 'low_price_target_low_pct', plan.LOW_PRICE_TARGET_LOW_PCT)))} to "
        f"{_e(_pct(r.get('plan', 'low_price_target_high_pct', plan.LOW_PRICE_TARGET_HIGH_PCT)))}, and no level of "
        f"its own; a close over {_e(_usd(r.get('plan', 'high_price_band_usd', plan.HIGH_PRICE_BAND_USD)))} adds "
        f"dollar levels beside them, "
        f"{_e(_usd(r.get('plan', 'high_price_target_low_usd', plan.HIGH_PRICE_TARGET_LOW_USD)))} and "
        f"{_e(_usd(r.get('plan', 'high_price_target_high_usd', plan.HIGH_PRICE_TARGET_HIGH_USD)))} over the "
        "indicative entry")
    return (
        "<ul>"
        f"<li><strong>Buy stop</strong> (<code>{_e(trigger_rule)}</code>, the rule this record was made under): {buy}.</li>"
        + limit
        + f"<li><strong>Stop</strong>: the burst day's low when it is under the buy stop and within "
        f"{_e(_pct(max_stop))} of the limit, else the burst bar's range midpoint when that is; a ticket neither can "
        f"carry is withheld and its setup kept.</li>"
        "<li>The order can fill only from the buy stop up to the limit; under the buy stop it waits and buys "
        "nothing.</li>"
        f"<li><strong>Entry window</strong>: the {_e(_g(window))} minutes from the session's open. Skip lines: an "
        f"open more "
        f"than {_e(_pct(below))} under the burst close (a burst already failing), or more than {_e(_pct(above))} over "
        f"it (the follow-through spent before the fill; over {_e(_pct(gap))} it is an entry the exits would be selling "
        f"into).</li>"
        f"<li><strong>Indicative entry</strong>: the close plus {_e(_pct(slip))}, capped at the limit and never under "
        f"the buy stop. Only the targets "
        f"and the exit levels on the ticket are quoted from it; it is not a fill and not the sizing price. Targets: "
        f"{targets}. A target is a reference level, not a forecast, and no exit step reads it.</li>"
        f"<li><strong>Order</strong>: a day buy stop-limit, with a good-'til-canceled sell stop-market order at the "
        f"stop attached to it (<code>{_e(r.code('plan.OTO', plan.OTO))}</code>).</li>"
        "</ul>"
        "<h3>What the ticket enforces, and what it leaves to the reader</h3>"
        "<p>The ticket's own terms (<code>plan.order_terms()</code>), each bracket that ticket's own price:</p><ul>"
        + "".join(f"<li>{_e(t)}</li>" for t in terms) + "</ul>"
        + "<p>The notes the code prints beside every burst order, verbatim. They are SpicyStock's advice on entering "
          "an order at the broker, labelled as that; they are not a decision to trade:</p>"
        + f"<p class=\"sc-hint\">{_e(r.code('report.BROKER_PART_FILL', report.BROKER_PART_FILL))}</p>"
        + f"<p class=\"sc-hint\">{_e(r.code('report.BROKER_BUY_STOP', report.BROKER_BUY_STOP))}</p>")


def size(data: dict, r: Rules) -> str:
    from src import plan
    account = _d(data.get("account"))
    equity = account.get("equity")
    ceiling = r.get("plan", "gain_ceiling_pct", plan.GAIN_CEILING_PCT)
    extension = r.get("plan", "extension_hazard_pct", plan.EXTENSION_HAZARD_PCT)
    sessions = r.get("plan", "extension_sessions", plan.EXTENSION_SESSIONS)
    hazard = r.get("plan", "hazard_multiplier", plan.HAZARD_MULTIPLIER)
    ideal = r.get("plan", "ideal_stop_pct", plan.IDEAL_STOP_PCT)
    max_stop = r.get("plan", "max_stop_pct", plan.MAX_STOP_PCT)
    stop_multiplier = r.get("plan", "stop_risk_multiplier", plan.STOP_RISK_MULTIPLIER)
    slots = account.get("max_open_positions")
    notes = [n for n in _l(account.get("notes")) if isinstance(n, str) and n.strip()]
    # only a limit set from its stop puts every ticket's stop past the ideal line
    always = (f"<li>Every burst ticket takes the stop-risk multiplier: its limit is set from its stop, so its stop sits "
              f"between {_e(_pct(ideal))} and {_e(_pct(max_stop))} under the limit.</li>"
              if _limit_rule(r) == plan.LIMIT_RULE else "")
    return (
        "<ul>"
        f"<li><strong>Size</strong>: shares at the limit (<code>{_e(_text(r.get('plan', 'sizing_basis', plan.SIZING_BASIS)))}</code>) "
        f"risking {_e(_pct(account.get('risk_pct')))} of the "
        f"{_e(_dollars(equity) if _num(equity) else 'unrecorded')} model account times the light's multiplier, "
        f"times {_e(_g(stop_multiplier))} for a stop wider than {_e(_pct(ideal))} of the limit, and times "
        f"{_e(_g(hazard))} for either hazard: a burst day up {_e(_pct(ceiling))} or more, or a close more than "
        f"{_e(_pct(extension))} over its {_e(_g(sessions))}-session average (a day that is a hazard on each count is "
        f"sized as a day that is a hazard on either, never smaller for it); capped at "
        f"{_e(_pct(account.get('max_position_pct')))} of the account, "
        f"{_e(_int(slots) if _num(slots) else 'an unrecorded number of')} "
        f"model slots. Model sizing, never the owner's holdings.</li>"
        "<li>The budget divided by the distance from the limit to the stop, rounded down to a whole share, and never "
        "more than the position cap buys at the limit. No whole share means no order. A hazard never refuses a "
        "ticket.</li>"
        + always
        + f"<li>His risk band is {_e(_pct(r.get('plan', 'risk_pct_band_low', plan.RISK_PCT_BAND_LOW)))} to "
        f"{_e(_pct(r.get('plan', 'risk_pct_band_high', plan.RISK_PCT_BAND_HIGH)))} of equity. The record's account "
        f"overrides the code's defaults ({_e(_usd(r.get('plan', 'default_equity', plan.DEFAULT_EQUITY)))} at "
        f"{_e(_pct(r.get('plan', 'default_risk_pct', plan.DEFAULT_RISK_PCT)))}, "
        f"{_e(_pct(r.get('plan', 'default_max_position_pct', plan.DEFAULT_MAX_POSITION_PCT)))} a name, "
        f"{_e(_g(r.get('plan', 'default_max_open_positions', plan.DEFAULT_MAX_OPEN_POSITIONS)))} slots). Settlement "
        f"takes {_e(_g(r.get('plan', 'settlement_days', plan.SETTLEMENT_DAYS)))} business day(s).</li>"
        "</ul>"
        + (("<p class=\"sc-hint\">The account's notes, in the record's words:</p><ul>"
            + "".join(f"<li>{_e(n)}</li>" for n in notes) + "</ul>") if notes
           else "<p class=\"sc-hint\">This record carries no account notes.</p>"))


def events(data: dict, r: Rules) -> str:
    from src import candidate_checks, plan
    run = _d(data.get("run"))
    parts = ["<h3>The event registry</h3>"]
    if r.has("event_risk"):
        registry = _d(r.value("event_risk", "registry"))
        rows = [[_e(_text(ev.get("symbol"))), f"<code>{_e(_text(ev.get('kind')))}</code>",
                 _e(f"from {_text(ev.get('active_from'))}, "
                    + (f"resolved {_text(ev.get('active_until'))}" if ev.get("active_until") else "unresolved")),
                 _e(_text(ev.get("review_due")))]
                for ev in _l(registry.get("events")) if isinstance(ev, dict)]
        parts.append(
            f"<p>A stock with an unresolved entry in the hand-kept registry -- from the day the entry is active "
            f"until a sourced resolution; a review that is overdue does not end it -- loses its order: its plan "
            f"stays for research and no ticket is offered "
            f"(<code>{_e(_text(r.rule('event_risk', 'policy')))}</code>, version "
            f"{_e(_g(r.rule('event_risk', 'version')))}). An entry with a resolution date blocks nothing from that "
            f"date on. Coverage: <code>{_e(_text(r.rule('event_risk', 'coverage')))}</code>: "
            "the registry lists pending cash acquisitions someone found and sourced. It is not a news feed, and a stock "
            f"that is not in it has not been cleared. This record's registry (digest "
            f"<code>{_e(_text(r.rule('event_risk', 'registry_sha256')))}</code>) was reviewed on "
            f"{_e(_text(registry.get('reviewed_on')))} and holds {_e(_int(len(rows)))} entries:</p>"
            + (_table("The event registry this record archived",
                      ["symbol", "kind", "active", "review due"], rows) if rows else ""))
    else:
        parts.append(r.lacks("event_risk", "the event registry"))
    parts.append("<h3>The earnings warning</h3>")
    if r.has("earnings_risk"):
        slack = r.rule("earnings_risk", "estimate_slack_days")
        entry_day = r.get("plan", "entry_day", plan.ENTRY_DAY)
        reports = ("current_report_forms", "recent_report_days", "max_current_reports", "material_items")
        if all(r.has("earnings_risk", key) for key in reports):
            current = (
                f" It also lists the issuer's current reports "
                f"({_e(_words(r.rule('earnings_risk', 'current_report_forms')))}) of the last "
                f"{_e(_g(r.rule('earnings_risk', 'recent_report_days')))} days, at most "
                f"{_e(_g(r.rule('earnings_risk', 'max_current_reports')))}, marking the material items "
                f"{_e(_words(r.rule('earnings_risk', 'material_items')))}. A material item among them holds the "
                "ticket for a person's review in the handoff (reason <code>sec_flag</code>), as an SEC filing flag "
                "does, on this list of items and this window, which are not the SEC filing flags' own.")
        else:
            current = " " + r.missing("earnings_risk", "material_items",
                                      "the reading of each ticket's recent current reports")
        parts.append(
            f"<p>Each ticket carries an earnings warning (<code>{_e(_text(r.rule('earnings_risk', 'policy')))}</code>, "
            f"version {_e(_g(r.rule('earnings_risk', 'version')))}): estimated from the issuer's SEC results filings "
            f"(<code>{_e(_text(r.rule('earnings_risk', 'source')))}</code>, form "
            f"{_e(_text(r.rule('earnings_risk', 'results_form')))} item "
            f"{_e(_text(r.rule('earnings_risk', 'results_item')))}). Each of last year's reports is projected "
            f"{_e(_g(r.rule('earnings_risk', 'projection_days')))} days on, with {_e(_g(slack))} "
            f"days' slack either way, and read against the window ({_e(_text(r.rule('earnings_risk', 'window')))}); "
            f"filings are read back "
            f"{_e(_g(r.rule('earnings_risk', 'reach_days')))} days (matching "
            f"<code>{_e(_text(r.rule('earnings_risk', 'matching')))}</code>, at most "
            f"{_e(_g(r.rule('earnings_risk', 'max_tickets')))} tickets). An estimate whose range ended before day "
            f"{_e(_g(entry_day))} with no results filing since reads overdue, for estimates up to "
            f"{_e(_g(r.rule('earnings_risk', 'overdue_days')))} days (plus the slack) before the signal session; so "
            f"does an issuer later than its own longest gap between reports plus the slack. An issuer that files the "
            f"foreign forms ({_e(_words(r.rule('earnings_risk', 'foreign_forms')))}) and no results filing gets no "
            f"estimate: it reads unknown.{current} Coverage: "
            f"<code>{_e(_text(r.rule('earnings_risk', 'coverage')))}</code>; unknown is "
            f"<code>{_e(_text(r.rule('earnings_risk', 'unknown_policy')))}</code>. The warning withholds nothing "
            "from the record, and sizes and cuts no ticket.</p>")
    else:
        parts.append(r.lacks("earnings_risk", "the earnings warning"))
    parts.append(_tonight(_d(run.get("earnings")).get("sentence"), "this record carries no earnings sentence."))
    parts.append("<h3>SEC filing flags</h3>")
    if r.has("sec_flags"):
        parts.append(
            f"<p>For up to {_e(_g(r.rule('sec_flags', 'max_names')))} ticketed and listed names (version "
            f"{_e(_g(r.rule('sec_flags', 'version')))}), the SEC filing list is read for the forms "
            f"{_e(_words(r.rule('sec_flags', 'forms')))} and for current reports carrying the items "
            f"{_e(_words(r.rule('sec_flags', 'items')))}, filed in the last "
            f"{_e(_g(r.rule('sec_flags', 'window_days')))} days. A flagged or unknown name holds its ticket for a "
            "person's review in the handoff; it is never withheld from the record, and unknown is never clear.</p>")
    else:
        parts.append(r.lacks("sec_flags", "the SEC filing flags"))
    parts.append(_tonight(_d(run.get("sec_flags")).get("sentence"), "this record carries no SEC flags sentence."))
    parts.append("<h3>The cross-check against another feed</h3>")
    from src import cross_check
    if r.has("cross_check") and r.rule("cross_check", "block_rule") == cross_check.SIP_CONTRADICTION:
        # version 2: only a contradiction of the sip bar blocks; a difference past the tolerance is a flag
        parts.append(
            f"<p>For up to {_e(_g(r.rule('cross_check', 'max_names')))} tickets (version "
            f"{_e(_g(r.rule('cross_check', 'version')))}), the signal-day bar is read again from the "
            f"<code>{_e(_text(r.rule('cross_check', 'feed')))}</code> feed. A ticket is blocked in the handoff only "
            "where that bar contradicts the record's (block rule <code>sip_contradiction</code>): a price outside "
            "the record's high-low range, or more volume than the record's whole tape, which carries every trade "
            "that venue prints. A price more than "
            f"{_e(_pct(r.rule('cross_check', 'price_pct')))} off the record's bar, or a volume reading more than "
            f"{_e(_pct(r.rule('cross_check', 'volume_pct')))} apart (compared as "
            f"<code>{_e(_text(r.rule('cross_check', 'volume_basis')))}</code>), is recorded as a flag and blocks "
            "nothing; a name with no comparable bar is held for a person's review.</p>")
    elif r.has("cross_check"):
        parts.append(
            f"<p>For up to {_e(_g(r.rule('cross_check', 'max_names')))} tickets (version "
            f"{_e(_g(r.rule('cross_check', 'version')))}), the signal-day bar is read again from the "
            f"<code>{_e(_text(r.rule('cross_check', 'feed')))}</code> feed. A price more than "
            f"{_e(_pct(r.rule('cross_check', 'price_pct')))} off the record's bar, or a volume reading more than "
            f"{_e(_pct(r.rule('cross_check', 'volume_pct')))} apart (compared as "
            f"<code>{_e(_text(r.rule('cross_check', 'volume_basis')))}</code>), blocks the ticket in the handoff; a "
            "name with no comparable bar is held for a person's review.</p>")
    else:
        parts.append(r.lacks("cross_check", "the cross-check against another feed"))
    parts.append(_tonight(_d(run.get("cross_check")).get("sentence"), "this record carries no cross-check sentence."))
    parts.append("<h3>The candidate checks</h3>")
    if r.has("candidate_checks"):
        roles = r.rule("candidate_checks", "roles")
        words = r.code("candidate_checks.ROLE_WORDS", candidate_checks.ROLE_WORDS)
        # the role's words are a template the module fills with the trade band, as its own sentence does
        band = candidate_checks._band(data)
        named = [words[role][-1].format(band=band) + (" without a veto" if role == "candidate" else "")
                 if isinstance(role, str) and role in words else UNRECORDED
                 for role in roles] if isinstance(roles, list) else []
        parts.append(
            f"<p>Up to {_e(_g(r.rule('candidate_checks', 'max_names')))} of the night's candidates, taken as "
            f"{_e(_words(named, ', then '))}, carry the same earnings estimate and recent current reports, their merger "
            "and tender filings and their signal-day bar read again from the other feed, as flags "
            f"(<code>{_e(_text(r.rule('candidate_checks', 'policy')))}</code>, version "
            f"{_e(_g(r.rule('candidate_checks', 'version')))}; unknown is "
            f"<code>{_e(_text(r.rule('candidate_checks', 'unknown_policy')))}</code>). A flag changes no plan, ticket "
            "or order.</p>")
    else:
        parts.append(r.lacks("candidate_checks", "the night's candidate checks"))
    parts.append(_tonight(_d(data.get("candidate_checks")).get("sentence"), "this record carries no candidate checks."))
    return "".join(parts)


def _marks(r: Rules, keys) -> str:
    from src import watchlist
    provenance = r.code("watchlist.PROVENANCE", watchlist.PROVENANCE)
    return " ".join(_chip(m) for m in sorted({provenance.get(f"watchlist.{k}", "") for k in keys} - {""}))


def setting_up(data: dict, r: Rules) -> str:
    from src import breadth, plan, scans, watchlist
    # a Stage C check whose constant this record's rules do not archive was no check that night: its row
    # says so, and the code's constant is never read for it
    gone = {stage: [key for key in keys if r.has("watchlist") and not r.has("watchlist", key)]
            for stage, (_, keys) in STAGE_WORDS.items()}
    unread = {key for keys in gone.values() for key in keys}
    values = {k: _g(r.get("watchlist", k, watchlist.RULES.get(f"watchlist.{k}")))
              for k in ({key for _, keys in STAGE_WORDS.values() for key in keys}
                        | {key for _, _, keys in LIST_WORDS for key in keys}) - unread}
    values["trigger_cents"] = _usd(r.get("watchlist", "trigger_cents", watchlist.TRIGGER_CENTS)).lstrip("$")
    values["trigger_fraction"] = _frac(r.get("watchlist", "trigger_fraction", watchlist.TRIGGER_FRACTION))
    stages = r.code("watchlist.STAGE_C", watchlist.STAGE_C)
    rows = []
    for stage in stages:
        if stage not in STAGE_WORDS:
            continue
        words, keys = STAGE_WORDS[stage]
        rows.append([f"<code>{_e(stage)}</code>",
                     r.missing("watchlist", gone[stage][0], "this check") if gone[stage]
                     else _e(words.format(**values)),
                     _marks(r, keys)])
    rows += [[_e(name), _e(words.format(**values)), _marks(r, keys)] for name, words, keys in LIST_WORDS]
    narrow = (f"Each listed row carries its count of narrow days: of the last "
              f"{_g(r.get('anticipation', 'narrow_lookback', scans.NARROW_LOOKBACK))} sessions, those whose range is "
              f"under the median of the {_g(r.get('anticipation', 'range_norm_sessions', scans.RANGE_NORM_SESSIONS))} "
              "before them -- a proxy, measured, deciding nothing.")
    cents = r.get("plan", "trigger_cents", plan.TRIGGER_CENTS)
    fraction = r.get("plan", "trigger_fraction", plan.TRIGGER_FRACTION)
    multipliers = r.get("breadth", "size_multiplier", breadth.SIZE_MULTIPLIER)
    red = multipliers.get("red") if isinstance(multipliers, dict) else None
    limit_pct = r.get("plan", "trigger_limit_pct", plan.TRIGGER_LIMIT_PCT)
    lookback = r.get("plan", "stop_lookback_sessions", plan.STOP_LOOKBACK_SESSIONS)
    max_stop = r.get("plan", "max_stop_pct", plan.MAX_STOP_PCT)
    ideal = r.get("plan", "ideal_stop_pct", plan.IDEAL_STOP_PCT)
    stop_multiplier = r.get("plan", "stop_risk_multiplier", plan.STOP_RISK_MULTIPLIER)
    gap_ok = r.get("plan", "gap_ok_pct", plan.GAP_OK_PCT)
    top_n = r.get("watchlist", "top_n", watchlist.TOP_N)
    open_n = r.get("plan", "open_entry_top_n", plan.OPEN_ENTRY_TOP_N)
    entry_day = r.get("plan", "entry_day", plan.ENTRY_DAY)
    counts = _d(_d(data.get("watchlist")).get("counts"))
    tonight = (_own(f"{_e(_int(counts.get('momentum')))} momentum names, "
                    f"{_e(_int(counts.get('quiet')))} quiet, {_e(_int(counts.get('coiled', counts.get('admitted'))))} "
                    f"passing the coil checks, {_e(_int(counts.get('top')))} listed.") if counts
               else _tonight(None, "this record carries no setting-up counts."))
    return (
        "<p>A separate list with its own ticket. It has no checklist grade, no admission gate and no chart read; the "
        "light's multiplier still applies. A stock in the setting-up pool (Discovery, above) is listed when all of "
        "these hold:</p>"
        + _table("The setting-up list's rules", ["rule", "what it asks", "source"], rows)
        + f"<p class=\"sc-hint\">{_e(narrow)}</p>"
        + tonight
        + "<h3>The setting-up ticket</h3><ul>"
        f"<li><strong>Which names</strong>: the top {_e(_g(top_n))} of the setting-up list, measured and not graded: "
        f"no checklist band and no chart-reader review. Each is sized by the light's multiplier, so the red light's "
        f"({_e(_g(red))}) gives it no shares.</li>"
        f"<li><strong>Buy stop</strong>: the box's high plus the larger of {_e(_usd(cents))} and "
        f"{_e(_pct(_derived(fraction * PERCENT, fraction) if _num(fraction) else None))} of the close. "
        f"<strong>Limit</strong>: the buy "
        f"stop plus {_e(_pct(limit_pct))}.</li>"
        f"<li><strong>Stop</strong>: the lowest low of the last {_e(_g(lookback))} sessions; a stop more than "
        f"{_e(_pct(max_stop))} under the limit withholds the ticket. The list measures its own line from the trigger, "
        "so a listed stock can still have its ticket withheld.</li>"
        f"<li><strong>Size</strong>: at its limit, by the light's multiplier and the stop-risk multiplier "
        f"({_e(_g(stop_multiplier))} for a stop wider than {_e(_pct(ideal))} of the limit). There are no hazards on "
        "this ticket.</li>"
        f"<li><strong>The open</strong>: it has no skip line; a gap over {_e(_pct(gap_ok))} asks for a catalyst check "
        f"before entry. A day {_e(_g(entry_day))} that never reaches the buy stop ends the plan unfilled. A note "
        f"beside the ticket, "
        f"for research and never the ticket, reads an open entry for the top {_e(_g(open_n))} names only.</li>"
        "</ul>")


def allocation_section(data: dict, r: Rules) -> str:
    from src import allocation
    policy = r.rule("plan", "allocation_policy")
    budget = _d(data.get("cash_budget"))
    tonight = _tonight(budget.get("sentence"), "this record carries no cash budget.")
    if not isinstance(policy, str):
        return "<p>" + r.missing("plan", "allocation_policy", "the combined allocation") + "</p>" + tonight
    occupied = r.code("allocation.OCCUPIED_STATUSES", allocation.OCCUPIED_STATUSES)
    return (
        f"<p><code>{_e(policy)}</code>. Bursts and setting-up tickets draw on the same model budget.</p><ul>"
        "<li>Tickets are taken in rank order, bursts before the setting-up list.</li>"
        f"<li>A ticket needs a free slot. An unfinished model plan holds a slot and reserves its whole original cost, "
        f"and a part sale frees nothing; unfinished is any of {_codes(list(occupied))} (the code's as it stands).</li>"
        "<li>A symbol an unfinished model plan holds gets no new ticket, and neither does a symbol already ticketed "
        "that night.</li>"
        "<li>The tickets' cost at their limits cannot exceed the equity less that reserve.</li>"
        "<li>A plan that is cut keeps its levels and loses its order.</li></ul>"
        "<p>This is a model allocation over the configured account, not a balance, settled cash or buying power.</p>"
        + tonight)


def fills(data: dict, r: Rules) -> str:
    from src import intraday, plan, record
    known = r.get("record", "known_fill", record.KNOWN_FILL)
    intraday_fill = r.rule("record", "intraday_fill")
    entry_day = _e(_g(r.get("plan", "entry_day", plan.ENTRY_DAY)))
    items = [
        f"<li>Day {entry_day} opens at or over the buy stop and at or under the limit: filled at that open "
        f"(<code>{_e(_text(known))}</code>). This assumes the buy order was already resting at the broker before the "
        "open.</li>",
        f"<li>Day {entry_day} never reaches the buy stop, or opens over the limit and never trades back to it: not "
        "filled.</li>",
    ]
    if not r.has("intraday"):
        items.append("<li>" + r.missing("intraday", None, "the minute-bar reading of the entry day") + " A day that "
                     "opened under the buy stop and reached it later stays uncertain.</li>")
    elif not isinstance(intraday_fill, str):
        items.append("<li>" + r.missing("record", "intraday_fill", "the minute-bar reading of the entry day")
                     + "</li>")
    else:
        window = r.rule("intraday", "window_minutes")
        items.append(
            f"<li>Day {entry_day} opens under the buy stop and reaches it later: that session's "
            f"{_e(_text(r.rule('intraday', 'timeframe')))} bars ({_e(_text(r.rule('intraday', 'feed')))} feed, "
            f"{_e(_text(r.rule('intraday', 'adjustment')))}-adjusted) are read "
            f"(<code>{_e(_text(r.rule('intraday', 'policy')))}</code>, version {_e(_g(r.rule('intraday', 'version')))}; "
            f"the record's fill rule <code>{_e(intraday_fill)}</code>). The earliest minute within "
            f"{_e(_g(window))} minutes of the open whose high reaches the buy stop fills at it, or at that minute's "
            "open when it "
            "opened over it; no such minute means not filled, however far the day went later. A crossing minute "
            "that opened over the limit buys nothing at its open: the plan is not filled when no minute from it to "
            "the window's end trades back to the limit, and uncertain when a minute does. A crossing minute that "
            "opened under the buy stop and also traded down to the stop is uncertain. Each such plan carries the "
            f"reason <code>{_e(r.code('intraday.MINUTE_ORDER', intraday.MINUTE_ORDER))}</code>. Minutes that are "
            "missing, another session's, or that do not reproduce the daily bar are not used, and the day stays as "
            "the daily bar left it. Only the reasons "
            f"{_codes(r.rule('intraday', 'resolvable'))} are read again, at most "
            f"{_e(_g(r.rule('intraday', 'max_picks_per_run')))} plans a run, each when its session's close plus "
            f"{_e(_g(r.rule('intraday', 'holdback_minutes')))} minutes has passed.</li>")
    words = r.code("record.UNCERTAIN_WORDS", record.UNCERTAIN_WORDS)
    rows = [[f"<code>{_e(k)}</code>", _e(v)] for k, v in words.items()]
    return ("<p>How the record decides whether a published ticket filled (<code>record.fill()</code>, "
            "<code>record.replay()</code>). It is a model, not a brokerage record.</p><ul>" + "".join(items) + "</ul>"
            "<p>What stays uncertain, by its reason in the code as it stands. Uncertain means no fill and no R; the "
            f"plan still holds its slot until its {_e(_g(r.get('plan', 'final_exit_day', plan.FINAL_EXIT_DAY)))}-day "
            "window ends.</p>"
            + _table("Why a fill is uncertain", ["reason", "what the bars show"], rows)
            + _tonight(_d(_d(data.get("run")).get("intraday")).get("sentence"), "this record carries no minute-bar sentence."))


def _cents(value) -> str:
    """A dollar amount as whole cents, or the page's word for a value that is no such amount."""
    from src import plan
    if not _num(value):
        return UNRECORDED
    try:
        return _g(_derived(plan._cents_int(value), value))
    except (OverflowError, ValueError):
        return UNRECORDED


def _exit_values(r: Rules) -> dict:
    from src import plan
    return {
        "entry": "the fill", "sell_half": "the sell-half level", "abnormal": "the abnormal-close level",
        "gap_exit": "the gap-exit level", "stop": "the ticket's stop price",
        "sell_half_pct": _g(r.get("plan", "sell_half_pct", plan.SELL_HALF_PCT)),
        "abnormal_pct": _g(r.get("plan", "abnormal_day_pct", plan.ABNORMAL_DAY_PCT)),
        "gap_exit_pct": _g(r.get("plan", "gap_exit_pct", plan.GAP_EXIT_PCT)),
        "trail_cents": _cents(r.get("plan", "trail_cents", plan.TRAIL_CENTS)),
        "trail_cents_max": _cents(r.get("plan", "trail_cents_max", plan.TRAIL_CENTS_MAX)),
        "entry_day": _g(r.get("plan", "entry_day", plan.ENTRY_DAY)),
        "sell_half_day": _g(r.get("plan", "sell_half_day", plan.SELL_HALF_DAY)),
        "no_progress_day": _g(r.get("plan", "no_progress_day", plan.NO_PROGRESS_DAY)),
        "trail_from_day": _g(r.get("plan", "trail_from_day", plan.TRAIL_FROM_DAY)),
        "final_exit_day": _g(r.get("plan", "final_exit_day", plan.FINAL_EXIT_DAY)),
        "no_breakeven_day": _g(r.get("plan", "no_breakeven_before_day", plan.NO_BREAKEVEN_BEFORE_DAY)),
    }


def exits(data: dict, r: Rules) -> str:
    from src import plan, scans
    values = _exit_values(r)
    rows = [[f"<code>{_e(rule['key'])}</code>", _e(rule["when"].format(**values)), _e(rule["rule"].format(**values)),
             _chip(rule["source"])] for rule in plan.EXIT_RULES]
    walk = "".join(f"<li><code>{_e(key)}</code>: {_e(words)}</li>" for key, words in WALK)
    marks = "; ".join(f"{k}: {v}" for k, v in SOURCE_MARKS.items())
    third = [rule for rule in plan.EXIT_RULES if rule["source"] == "T"]
    named = {rule["key"]: re.search(r"\(([^:()]+):", rule["rule"]) for rule in third}
    ep9m = r.get("ep_9m", "min_volume", scans.EP9M_MIN_VOLUME)
    return (
        _table("The exit rules", ["rule", "when", "then", "source"], rows)
        + f"<p class=\"sc-hint\">Source marks: {_e(marks)}. Each level is measured from the booked fill, the price "
          f"the model's walk takes as its entry. The table's words are <code>plan.EXIT_RULES</code> as written, "
          f"including the figures its third-party rule quotes.</p>"
        + "<h3>The order the model applies them in</h3>"
        + f"<p>The model's walk (<code>plan.follow()</code>) reads each session in this order, and the earliest step "
          f"that closes the position ends it:</p><ol>{walk}</ol>"
        + f"<p>Every sale is whole shares, so a position of one share cannot be halved: the half-sale step sells it "
          f"all, and the same bars can give a different R at a different size. On a red night the instruction of a "
          f"plan still held gains the words <q>{_e(r.code('plan.RED_CLAUSE', plan.RED_CLAUSE))}</q>; the model moves "
          f"no stop and books no sale for them. A setting-up plan is walked the same way.</p>"
        + "".join(f"<p><strong>Attribution.</strong> <code>{_e(key)}</code> is a third party's measurement, "
                  f"{_e(m.groups()[0] if m else 'unnamed in the rule')}, of a different setup (the episodic pivot on at "
                  f"least {_e(_int(ep9m))} shares), carried over by this build and not validated "
                  f"on bursts here.</p>" for key, m in named.items()))


def stops(data: dict, r: Rules) -> str:
    from src import plan
    entry_day = _e(_g(r.get("plan", "entry_day", plan.ENTRY_DAY)))
    return (
        "<p>The stop on a ticket is a stop-market order. A real order fills at whatever the market gives after it "
        "is touched; the model does not know that price and books either of these (<code>plan.follow()</code>), and "
        "<code>record.r_multiple()</code> turns the sales into R:</p><ul>"
        "<li>A session that opens at or under the stop is booked out at that open; the loss is then larger than the "
        "ticket's risk.</li>"
        "<li>A session whose low reaches the stop, after an open above it, is booked out at exactly the stop price. "
        "Slippage past the stop inside the day is not modelled, so a plan filled at the open and stopped the same "
        "day always reads exactly minus one R.</li>"
        "<li>The stop wins inside a bar: a bar that reached the stop and a sale level alike is booked as "
        "stopped.</li>"
        "<li>A stop raised by an exit step can sit above the fill, so a plan can be stopped at a gain.</li>"
        f"<li>A day {entry_day} that opened under the buy stop, reached it, and also reached the stop is uncertain "
        "unless its minute bars can order them.</li></ul>"
        "<p>The daily brief's model record reads every stopped ticket as booked, at that session's close and at its "
        "low. The close and the low are bounds, not results.</p>"
        + _tonight(_d(data.get("scorecard")).get("note"), "this record carries no scorecard note."))


def scorecard(data: dict, r: Rules) -> str:
    from src import record
    card = _d(data.get("scorecard"))
    reading = _d(data.get("scorecard_reading"))
    sentences = [s for s in _l(reading.get("sentences")) if isinstance(s, str) and s.strip()]
    version = r.rule("pipeline", "scorecard_reading_version")
    tonight = (_own(f"{_e(_int(card.get('plans')))} plans, "
                    f"{_e(_int(card.get('settled')))} settled; "
                    f"{_e('rates are read' if card.get('readable') is True else 'counts only, under the floor')}.")
               if card else _tonight(None, "this record carries no scorecard."))
    return (
        "<ul>"
        "<li>A plan's result in R is the sum over its sales of shares sold times the gain from the fill, divided by "
        "the whole position times the distance from the fill to the published stop.</li>"
        f"<li>Plans picked in the last {_e(_g(r.get('record', 'scorecard_sessions', record.SCORECARD_SESSIONS)))} "
        f"sessions are counted; a plan is followed for "
        f"{_e(_g(r.get('record', 'open_plan_sessions', record.OPEN_PLAN_SESSIONS)))} sessions.</li>"
        f"<li>Rates and averages are printed only from "
        f"{_e(_g(r.get('record', 'scorecard_min_plans', record.SCORECARD_MIN_PLANS)))} settled plans; under that the "
        f"scorecard prints counts.</li>"
        f"<li>The benchmark {_e(_text(r.get('record', 'benchmark', record.BENCHMARK)))} over the same days is a "
        "comparison line beside it.</li>"
        "<li>Each night's re-offer of the same setup is a new plan and is counted again; a later run of the same "
        "session replaces a plan it issues again, and a plan it no longer issues stays.</li></ul>"
        + tonight
        + ("<p class=\"sc-hint\">The record's own reading of it"
           + (f" (version {_e(_g(version))})" if version is not None else
              " (the rules archive no version of it)") + ":</p><ul>"
           + "".join(f"<li>{_e(s)}</li>" for s in sentences) + "</ul>" if sentences
           else _tonight(None, "this record carries no reading of its scorecard.")))


def _paper(r: Rules) -> str:
    """What this code does with a gate of another version than its own, from
    the code: it reads none as live, so the handoff made from this record is
    paper whatever the record's conditions read. Nothing when the versions agree."""
    from src import go_live
    archived = go_live.archived_version(r.archived)
    if archived == go_live.VERSION:
        return ""
    has = (f"this record's rules archive version {_e(_g(archived))}" if archived is not None
           else "this record's rules archive no gate this code can read")
    return (f"This code reads a go-live gate as live only under version {_e(_g(r.code('go_live.VERSION', go_live.VERSION)))} "
            f"(<code>orders.live_ready()</code>); {has}, so an orders.json made from this record is paper whatever "
            "its conditions read.")


def _conditions(r: Rules, criteria, values: dict) -> str:
    return "".join(f"<li><code>{_e(c)}</code>: {_e(GO_LIVE_WORDS.get(c, c).format(**values))}.</li>" for c in criteria)


def handoff(data: dict, r: Rules) -> str:
    from src import morning, orders
    policy = _d(r.code("morning.POLICY", morning.POLICY))
    reasons = r.code("orders.REASONS", orders.REASONS)
    morning_reasons = r.code("orders.MORNING_REASONS", orders.MORNING_REASONS)
    entry = r.code("orders.ENTRY_REASONS", orders.ENTRY_REASONS)
    go_states = r.code("orders.GO_STATES", orders.GO_STATES)
    rule = _d(r.code("orders.MORNING_RULE", orders.MORNING_RULE))
    paper = _paper(r)
    return (
        "<p>These are service rules no record archives: the code's as it stands, which a file made under older code "
        "need not have followed.</p>"
        "<h3>The morning check</h3>"
        f"<p>A morning check quotes each published ticket from "
        f"{_e(_g(policy.get('preopen_minutes')))} minutes before the open until the entry window ends: a quote no "
        f"older than "
        f"{_e(_g(policy.get('quote_max_age_seconds')))} seconds and a trade no older than "
        f"{_e(_g(policy.get('trade_max_age_seconds')))} seconds count as recent, the collection within "
        f"{_e(_g(policy.get('max_collection_seconds')))} seconds. Each price is placed in a state among "
        f"{_codes(list(r.code('morning.PRICE_STATES', morning.PRICE_STATES)))}. Its limits, in its own words: "
        f"{_codes(list(r.code('morning.LIMITS', morning.LIMITS)))}.</p>"
        "<h3>orders.json</h3>"
        f"<p>Written after the brief (version {_e(r.code('orders.VERSION', orders.VERSION))}): an entry for each "
        f"published "
        f"ticket, the order as the record wrote it, its exit plan and its checks. Its mode is "
        f"<code>{_e(r.code('orders.MODE', orders.MODE))}</code> until the go-live gate says otherwise."
        + (f" {paper}" if paper else "")
        + f" The night's "
        f"checks: {_codes(list(r.code('orders.NIGHT_CHECKS', orders.NIGHT_CHECKS)))}; each ticket's own: "
        f"{_codes(list(r.code('orders.TICKET_CHECKS', orders.TICKET_CHECKS)))}. A ticket is "
        f"{_codes(list(r.code('orders.TICKET_STATUSES', orders.TICKET_STATUSES)))}; a reason among "
        f"{_codes(list(r.code('orders.REVIEW_REASONS', orders.REVIEW_REASONS)))} holds it for a person's review "
        "rather than blocking it. Trading is allowed only when every night check passes and a ticket is "
        "go.</p>"
        + _table("Why a night or a ticket is not go", ["reason", "what it means"],
                 [[f"<code>{_e(k)}</code>", _e(v)] for k, v in reasons.items()])
        + "<h3>orders-morning.json, the go/cancel file</h3>"
        f"<p>It always stands beside an orders.json this code wrote. The evening writes every ticket cancel; the "
        f"morning rewrites it from the morning check bound to the record. A ticket is go only in a waiting price state "
        f"({_e('; '.join(f'{k}: ' + ', '.join(v) for k, v in _d(go_states).items()))}), with the halt source clear "
        f"({_codes(list(r.code('orders.HALT_CLEAR', orders.HALT_CLEAR)))}) and inside an entry phase "
        f"({_codes(list(r.code('orders.ENTRY_PHASES', orders.ENTRY_PHASES)))}); anything it cannot read as clear "
        f"cancels. A file that is missing, or bound to other bytes than this orders.json, cancels every ticket "
        f"(<code>{_e(_text(rule.get('missing_or_unbound')))}</code>; the entry reasons below name each). A file "
        f"that stands and records no check says so itself, and cancels every ticket under "
        f"{_codes(list(r.code('orders.CANCEL_ALL_REASONS', orders.CANCEL_ALL_REASONS)))}.</p>"
        + _table("Why the go/cancel file cancels a ticket", ["cancel reason", "what it means"],
                 [[f"<code>{_e(k)}</code>", _e(v)] for k, v in morning_reasons.items()])
        + "<p>An execution agent enters a ticket only when the go/cancel file is bound to this orders.json, says a "
          "check was made, lists the ticket as go and its deadline has not passed; it cancels for the earliest of "
          "these that applies, in this order:</p>"
        + _table("Why an execution agent does not enter a ticket", ["entry reason", "what it means"],
                 [[f"<code>{_e(k)}</code>", _e(v)] for k, v in entry.items()]))


def go_live_section(data: dict, r: Rules) -> str:
    from src import go_live
    gate = _d(_d(data.get("run")).get("go_live"))
    met = [c for c in _l(gate.get("criteria")) if isinstance(c, dict)]
    tonight = _tonight(gate.get("sentence"), "this record carries no go-live gate.") + (
        "<ul>" + "".join(f"<li><code>{_e(_text(c.get('key')))}</code>: "
                         f"{_e('met' if c.get('met') is True else 'not met')} ({_e(_text(c.get('detail')))})</li>"
                         for c in met) + "</ul>" if met else "")
    by_version = r.code("go_live.CRITERIA_BY_VERSION", go_live.CRITERIA_BY_VERSION)
    shared = {"protocol": r.code("go_live.PROTOCOL_NAME", go_live.PROTOCOL_NAME),
              "ran": ", ".join(r.code("go_live.MORNING_RAN", go_live.MORNING_RAN))}
    paper = _paper(r)
    # beside a gate this code does not read as live: the code's own conditions, named as the code's
    current = ("" if not paper else
               f"<p>{paper} The code's own gate, named as the code's and not this record's, holds these conditions:"
               "</p><ul>"
               + _conditions(r, r.code("go_live.CRITERIA", go_live.CRITERIA),
                             {**shared, "on_time_sessions": _g(r.code("go_live.ON_TIME_SESSIONS",
                                                                      go_live.ON_TIME_SESSIONS)),
                              "publish_by_et": _text(r.code("go_live.PUBLISH_BY_ET", go_live.PUBLISH_BY_ET)),
                              "morning_due_ct": _text(r.code("go_live.MORNING_DUE_CT", go_live.MORNING_DUE_CT))})
               + "</ul><p>No outcome is among the code's conditions: not a settled-plan count, a win rate, an "
                 "expectancy or a study.</p>")
    closing = "<p>The gate decides nothing about any trade and places nothing.</p>"
    if not r.has("go_live"):
        return "<p>" + r.missing("go_live", None, "the go-live gate") + "</p>" + current + closing + tonight
    version = r.rule("go_live", "version")
    if not (type(version) is int and version in by_version):
        return (f"<p>This record archives go-live version {_e(_shown(version))}, which this code cannot read: no "
                "condition of it is listed.</p>" + current + closing + tonight)
    criteria = by_version[version]
    values = {**shared,
              "on_time_sessions": _g(r.rule("go_live", "on_time_sessions")),
              "publish_by_et": _text(r.rule("go_live", "publish_by_et")),
              "morning_due_ct": _text(r.rule("go_live", "morning_due_ct"))}
    if "settled_forward_plans" in criteria:
        values["min_settled_forward"] = _g(r.rule("go_live", "min_settled_forward"))
    outcome = ("<p>This version also asked about outcomes: a settled-plan count and the committed ablation.</p>"
               if "settled_forward_plans" in criteria
               else "<p>No outcome is a condition: not a settled-plan count, a win rate, an expectancy or a study.</p>")
    lead = (f"<p>Whether an execution agent may treat orders.json as live rather than paper (version {_e(version)}). "
            + ("It is true only when every condition holds:" if not paper else
               "The gate this record's rules archive read true only when every condition held:")
            + f"</p><ul>{_conditions(r, criteria, values)}</ul>")
    until = "" if paper else "<p>Until it is true, orders.json is paper only.</p>"
    return lead + outcome + current + until + closing + tonight


def funnel(data: dict, r: Rules) -> str:
    f = _d(data.get("funnel"))
    after = _table("What the run writes after the record", ["file", "what it is"],
                   [[f"<code>{_e(files)}</code>", _e(words)] for _, files, words in AFTER_RECORD])
    closing = "<p>After the record, the run writes, in this order:</p>" + after
    if not r.has("funnel"):
        return r.lacks("funnel", "the candidate funnel") + closing
    if not f:
        return "<p>This record carries no funnel.</p>" + closing
    labels = _d(f.get("labels"))
    version = r.rule("funnel", "version")
    policy = r.rule("funnel", "policy")

    def rows(block):
        stages = _d(_d(block).get("stages"))
        return [[_e(labels[k] if isinstance(labels.get(k), str) else k), _e(_int(n))] for k, n in stages.items()
                if isinstance(n, int) and not isinstance(n, bool) and n]
    reaction, anticipation = rows(f.get("reaction")), rows(f.get("anticipation"))
    return (
        (f"<p class=\"sc-hint\">The record's funnel (<code>{_e(_text(policy))}</code>, version {_e(_g(version))}).</p>"
         if policy is not None or version is not None else "")
        + _tonight(f.get("sentence"), "this record's funnel carries no sentence.")
        + (_table("Where the reaction candidates stopped", ["stage", "reaction candidates"], reaction)
           if reaction else "")
        + (_table("Where the listed setups stopped", ["stage", "listed setups"], anticipation) if anticipation else "")
        + closing)


def archived_keys(r: Rules) -> set[str]:
    """Every ``family.key`` the record's rules archive."""
    return {f"{family}.{key}" for family, block in r.archived.items() if isinstance(block, dict)
            for key in block if isinstance(family, str) and isinstance(key, str)}


def unread_keys(r: Rules) -> set[str]:
    """The archived keys the page neither read nor names as omitted."""
    return archived_keys(r) - r.read - set(OMITTED)


def provenance_note(r: Rules) -> str:
    from_code = (f"<p class=\"sc-hint\">Read from the code because this record archives no such rule, and marked "
                 f"where each is printed: {_e(', '.join(r.from_code))}.</p>" if r.from_code else "")
    differ = (f"<p class=\"sc-hint\"><strong>The code has moved since this record.</strong> Each rule above is "
              f"printed as the record archived it; the code now holds another value for "
              + _e("; ".join(f"{name} (record {_shown(value)}, code {_shown(code)})" for name, value, code in r.differ))
              + ".</p>" if r.differ else "")
    absent = (f"<p class=\"sc-hint\">Not archived by this record, and said where each would stand not to have "
              f"existed when it was made: {_e(', '.join(r.absent))}.</p>" if r.absent else "")
    service = (f"<p class=\"sc-hint\">Read from the code as it stands, which no record archives: "
               f"{_e(', '.join(r.service))}.</p>" if r.service else "")
    unread = sorted(unread_keys(r))
    unread_html = (f"<p class=\"sc-hint\">Archived by this record and stated by no rule above: "
                   f"{_e(', '.join(unread))}.</p>" if unread else "")
    # the claim is made only of a page that printed nothing of the code's as a rule
    archived = ("Every rule above is the rule this record archived in its <code>rules</code>, which is what its "
                "tickets were made under." if not r.from_code else
                "Each rule above is the rule this record archived in its <code>rules</code>, which is what its "
                "tickets were made under, except the values marked as the code's where they are printed: this "
                "record archives none of those, and they are listed below.")
    return (f"<p>{archived} The walk's order and the exit table's words are the code's (<code>plan.follow()</code>, "
            "<code>plan.EXIT_RULES</code>). The event registry's content is data and not a rule: the page prints "
            "what this record archived of it and does not compare it with the code's.</p>"
            + from_code + differ + absent + service + unread_html)


# ------------------------------------------------------------------- page ---
#: the page's sections, in the rule sheet's order: (anchor, title, eyebrow, writer)
SECTIONS = (
    ("whose", "Whose each part is", "Bonde's, and this project's", whose),
    ("when", "When", "the signal session, and the session the plans are for", when),
    ("universe", "The universe", "which stocks are measured", universe),
    ("coverage", "Bars and coverage", "what the run needs before it publishes", coverage),
    ("market", "The market light", "the regime gate", market),
    ("discovery", "Discovery", "what the scans find", discovery),
    ("checklist", "The checklist", "how a name is graded", checklist),
    ("admission", "Admission", "which found names may be planned", admission_section),
    ("reader", "Chart reads", "which names an AI model reads, and what it may do", reader),
    ("gates", "The burst plan's gates", "in the order the run asks them", gates),
    ("ticket", "The burst ticket", "a day buy stop-limit with a one-triggers-the-other sell stop", ticket),
    ("size", "Size", "shares at the ticket's limit", size),
    ("events", "Events and earnings", "what is checked about each name, and what is not", events),
    ("setting-up", "Setting up", "a coil listed before it bursts, and its ticket", setting_up),
    ("allocation", "Allocation", "a model budget shared by bursts and setting-up tickets", allocation_section),
    ("fills", "The fill model", "whether a published ticket filled", fills),
    ("exits", "The exits", "the rulebook's rules, then the order the model applies them in", exits),
    ("stops", "At a stop", "what the model books", stops),
    ("scorecard", "The scorecard", "how the model's record is counted", scorecard),
    ("handoff", "The execution handoff", "the morning check, orders.json and the go/cancel file", handoff),
    ("go-live", "The go-live gate", "paper until the owner's conditions hold", go_live_section),
    ("funnel", "Tonight's candidate funnel", "where each candidate stopped", funnel),
)


def render(data: dict) -> tuple[str, Rules]:
    """The page's body for one record, and the rules it read."""
    r = Rules(data)
    body = "".join(_section(anchor, title, eyebrow, part(data, r)) for anchor, title, eyebrow, part in SECTIONS)
    body += _section("sources", "Where each rule comes from", "the record's rules, and the code's", provenance_note(r))
    return body, r


def build(canonical_raw: bytes) -> str:
    """The page for one installed record's bytes."""
    data = json.loads(canonical_raw)
    if not isinstance(data, dict):
        raise ValueError("the record is not a JSON object")
    run = _d(data.get("run"))
    digest = hashlib.sha256(canonical_raw).hexdigest()
    rules_version = _d(data.get("app")).get("rules_version")
    head = (
        "<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        "<meta name=\"color-scheme\" content=\"dark light\">\n"
        "<title>SpicyStock strategy</title>\n"
        "<link rel=\"icon\" href=\"design-system/assets/favicon.ico\" sizes=\"16x16 32x32 48x48\">\n"
        "<link rel=\"stylesheet\" href=\"design-system/sc.css\">\n"
        "<script src=\"design-system/sc-theme.js\"></script>\n"
        + STYLE +
        f"<meta name=\"spicystock-strategy\" content=\"version {VERSION}; record sha256 {digest}\">\n"
        "</head>\n")
    contents = ('<nav class="sc-toc" aria-label="Contents">'
                + "".join(f'<a href="#{_e(anchor)}">{_e(title)}</a>' for anchor, title, _, _ in SECTIONS)
                + '<a href="#sources">Where each rule comes from</a></nav>')
    intro = (
        f'<header class="sc-section"><p class="sc-eyebrow sc-eyebrow--case">SpicyStock</p>'
        f'<h1 class="sc-title">The strategy, as the record\'s rules state it</h1>'
        f'<p class="sc-dek">Generated from the record for {_e(_text(run.get("session")))} (published '
        f'{_e(_text(run.get("published_at")))}, rules version <code>{_e(_text(rules_version))}</code>). '
        f'Every number here is a rule that record archived, or the code\'s own constant where it archives none, '
        f'marked where it is printed and listed at the end; <code>tools/build_strategy_page.py --check</code> '
        f'refuses a stale page. This page states rules: it decides nothing and places nothing, and the owner places '
        f'every order. The broker notes it prints are labelled as SpicyStock\'s advice on entering an order.</p>'
        f'<p><a href="./">Back to the latest scan</a></p>{contents}</header>')
    body, _ = render(data)
    return head + (f'<body>\n<main class="sc-page sc-wrap sc-wrap--prose">{intro}{body}</main>\n'
                   + SCROLL_SCRIPT + '</body>\n</html>\n')


def record_digest(page: str) -> str | None:
    """The record digest a page names in its meta, or None."""
    m = re.search(r'<meta name="spicystock-strategy" content="version [^;"]+; record sha256 ([0-9a-f]{64})">', page)
    return m.groups()[0] if m else None


def write(docs: Path) -> Path:
    """Write the page beside the installed record, atomically."""
    import os
    import stat
    import tempfile
    raw = (docs / "data.json").read_bytes()
    text = build(raw)
    fd, tmp = tempfile.mkstemp(dir=docs, prefix=".strategy-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        # a temporary file is private to its owner; the page is public, as every other file under docs/ is
        os.chmod(tmp, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
        os.replace(tmp, docs / FILE)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    return docs / FILE


def check(docs: Path) -> list[str]:
    """Every way the committed page is not what the code and the committed
    record write, named. It never raises: a build that fails, whatever it
    raised, is named by the exception's type."""
    path = docs / FILE
    try:
        if not path.exists():
            return [f"{FILE} is missing"]
        want = build((docs / "data.json").read_bytes())
    except Exception as exc:  # noqa: BLE001 -- the check names every failure, it never passes one on
        return [f"{FILE} cannot be built from data.json: {type(exc).__name__}"]
    try:
        have = path.read_text(encoding="utf-8")
    except Exception as exc:  # noqa: BLE001
        return [f"{FILE} cannot be read: {type(exc).__name__}"]
    return [] if have == want else [f"{FILE} is not what the code and the committed record write"]
