"""tools/service_watch.py -- a watch on the service, not a reading of it.

GitHub starts this repository's scheduled runs hours after their slots (the
13 October 2026 schedule reading, and every night since), and until now
nothing said so when a night had not arrived: a publication that never came
looked exactly like one that was late. This asks five questions of the files
on main, a clock and (with a token) GitHub's own list of the workflows' runs,
and answers each in one word and one sentence:

``evening``
    Has the session after the one ``docs/data.json`` covers been published?
    The answer is ``src/freshness.py``'s -- the five steps the page's own
    status chip walks, read off the record's calendar and delivery policy --
    and the watch adds one judgement to it: a publication still absent from
    the earlier of ``ALERT_WITHIN_HOURS`` before its recovery limit (the next
    session's open) and ``NOT_PUBLISHED_AFTER_PRIMARY_HOURS`` after its primary
    slot is ``not_published`` -- on an ordinary night that is 3:30 AM ET, over
    a weekend 4:16 AM ET on Saturday -- and from ``EVENING_PUBLISHED_BY_ET``
    when the run listing shows a dispatch in the dispatcher's first evening
    slot started it; one absent past the limit is ``missing``; a record more
    than one completed session behind is judged by its newest session, by
    that session's own deadline and missing window.

``start``
    Did the evening run that wrote the record start within
    ``LATE_START_MINUTES`` of its primary slot? Read off the record's own
    ``run.delivery.after_primary_minutes``; a start an hour late was not the
    dispatcher's first start (``tools/dispatch_schedule.py``, 6:20 PM ET): a
    later start of the dispatcher's, GitHub's backup cron or a hand dispatch.

``morning``
    From ``MORNING_ALERT_CT`` (8:25 AM Chicago, five minutes before the 8:30
    open) on the applicable session: did a morning check for THIS record land
    inside its collection window, and is ``orders-morning.json`` ``checked``
    for this exact ``orders.json``? The same answer stands under the same key
    through ``MORNING_DUE_CT`` (8:45, the go-live gate's line), so nothing more
    is mailed for it. While the run listing shows a morning run still queued or
    running that is not yet late -- a dispatch, or a cron its guard runs for
    this session, created less than ``IN_PROGRESS_GRACE_SECONDS`` (the
    dispatcher's ``WAIT_SECONDS``) before the watch's clock, and that clock
    before the entry cutoff -- a check that has not landed or not been checked
    is ``in_progress``: no alert, and a later watch judges it. A run older than
    that holds nothing: the check is said not landed (or not checked) with the
    run, its status and whether what it writes can still reach main before the
    entry window closes, and at or after the cutoff nothing is in progress. A
    run the listing shows completed with its work, however long ago, is named
    too when main carries no receipt bound to the record (or its go/cancel
    file is not checked): the watch read main before the listing, so the alert
    says to read main before acting. A go/cancel file that is not checked is
    said with its own ``cancel_all_reason`` and what that reason means. When
    the listing shows a run in the morning's slot that finished with its work
    and the receipt on main, bound to the record, was written after the entry
    window by a later run, the answer is ``replaced``, no alert: the earlier
    run's check is no longer on main, and what the go/cancel file now says is
    said with it.

``handoff``
    Do ``orders.json``, ``positions-template.json`` and ``orders-morning.json``
    pass ``src/orders.check()`` against this record? Each problem is said in a
    fixed phrase, never with a path or an exception's text.

``scheduler``
    Did the scheduler run? Read off the Actions run listing of ``evening.yml``,
    ``morning.yml`` and this watch's own ``service-watch.yml`` (``GitHub.runs()``,
    the workflow's read-only token): ``on_time`` (a ``workflow_dispatch`` under the
    dispatcher's run name inside its first slot's due window -- whoever asked
    for it: the listing cannot tell the dispatcher's dispatch from one made by
    hand), ``started_late``, ``not_started``, ``failed`` or ``unknown``. A later
    slot of the dispatcher's is named as its own start, by the dispatcher or
    by hand, and is still not on time; a night with no evening run listed by
    ``EVENING_STARTED_BY_ET`` is ``not_started`` and raises its own alert
    (``evening:not_started:<session>``) only while the dispatcher is in use:
    the listing shows one of its evening starts in the last
    ``DISPATCHER_SEEN_DAYS`` days. With none, the sentence says so and that
    night's first alert is its ``not_published`` deadline; that the dispatcher
    is not starting evenings is the standing key's to say. A dispatch in a
    slot that ended without its work is no start in it,
    and neither is one in the morning's slot still queued or running at the
    entry cutoff; one still queued or running before that is said to have
    started on time and clears no standing key until it has finished with its
    work; an evening cron its guard skips (not the active UTC slot, or
    a nominal date that is no exchange session: a weekday holiday's crons) is
    no evening run, and is named where a night is said not started, and one
    the guard runs for another session is that session's; a morning cron is
    read the same way through the morning guard's
    own rules (``tools/publish_morning.schedule_guard()``: the other season's
    pair, one created at or after the entry cutoff or on a later day is
    skipped, makes no morning check and is no morning run; for one created at
    or after the cutoff morning.yml's ``close`` job still runs and writes
    orders-morning.json). The runs are
    tied to the files by ``run.run_id`` and the receipt's
    ``observation_run_id``. The watch reports a gap in its own previous slot
    after the fact: only a watch dispatched in one of the dispatcher's slots is
    judged so (one GitHub stamped less than ``STAMP_ALLOWANCE_SECONDS`` after
    the slot's due window ended is still that slot's: a dispatch made at its
    last tick), and one that ended failed or cancelled did not finish and is no
    start; a watch run GitHub's cron started, red or green, is read by no
    watch. Without a token every answer that needs the listing is ``unknown``
    and nothing is mailed for it; with one, each workflow's listing stands or
    falls alone, and a listing that cannot be read is an alert of its own
    (``scheduler:listing:unreadable``) -- with a ledger, only once
    ``LISTING_FAILURES_IN_A_ROW`` watch runs in a row could not read it,
    cleared only after ``LISTING_CLEAR_HOURS`` with no failure, and raised
    again after a clear only once as many runs in a row fail again. The file
    answers stand either way; the evening's ``EVENING_PUBLISHED_BY_ET`` rule
    alone needs the listing read on the run that applies it.

Every alert has a key (``family:word:scope``). One about a session carries the
session, in ISO form (a session the record names in another form a date can be
read from is written so; one it names in none, by the record's SHA-256); a
standing one about the scheduler carries none; a record that cannot be read,
or read but cannot answer the evening, carries the SHA-256 of its bytes (or
``absent``). The judgement word is part of the key, so a change of state mails
once. With ``--ledger FILE`` the watch keeps the keys it has mailed and when,
the instant each standing key's condition last cleared, and when the listing
began and last failed and on how many watch runs in a row: a key it holds is
dropped as a repeat only while its condition has not cleared since it was
mailed, and mailed again after ``REPEAT_DAYS`` while it stands. The ledger
holds keys, instants and that count only, is written when a run changed it (a
mail accepted, a clear, the listing's failures) and never with a key its
reader refuses, and reads as empty when it is absent, corrupt or of another
version or shape -- so every alert mails again, except the listing's own,
whose count starts over and holds it back until ``LISTING_FAILURES_IN_A_ROW``
runs are counted again; one entry it refuses (a key it does not write, an
instant it cannot read or one after the clock, a count that is not a whole
number) is dropped alone and named. When the listing began to fail is never
forgotten by age: the first run that reads it forgets it.

One run sends at most one message, naming every new alert in it, the ones
about a session or a record first and the standing scheduler keys after them;
its subject names the first. The standing scheduler keys are mailed together:
when one is mailed, every other one the run still raises is repeated in the
same message and stamped with it, so they keep one weekly day. A refused
send is tried once more after ``MAIL_RETRY_SECONDS``, and a message the
transport refused twice is not remembered. It reads files and decides nothing
about them. It calls no provider, and it mails only with ``--mail``, through
the evening's own transport (``report.deliver``). A watch that runs on
GitHub's scheduler is itself late by hours, so the same answers are printed
for anything else with a clock: ``python tools/service_watch.py --docs docs``.
Nothing outside GitHub watches this watch: the on-time dispatcher on Railway,
once deployed, is that clock.

Exit codes follow the judgement, mailed or dropped as a repeat alike: 0
nothing to flag, 1 an alert, 2 the record could not answer (whatever else it
flags), and 3 when the run did not finish: with ``--mail`` the message it owed
was refused twice, or with ``--ledger`` the ledger it changed could not be
written (the next run would mail again). In a workflow (``GITHUB_OUTPUT`` set)
it writes its exit code, its alerts, ``ledger=written`` or ``ledger=failed``
and, as its last act, ``finished=true`` -- only when it judged, every message
it owed was accepted and the ledger it changed was written -- and its lines to
the job summary.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import sys
import time as clock
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import freshness, orders, sessions  # noqa: E402  (freshness and orders are standard library only at import)
from tools import dispatch_schedule as ds  # noqa: E402  (the dispatcher's slots and its GitHub client)
from tools import publish_morning  # noqa: E402  (the morning guard's own table of crons; standard library at import)

VERSION = 2
DATA_FILE = "data.json"
MORNING_FILE = "morning.json"
ORDERS_FILE = orders.FILE
ORDERS_MORNING_FILE = orders.MORNING_FILE
#: The files this reads are the publication's own; a larger one is not read at all.
MAX_RECORD_BYTES = 48 * 1024 * 1024        # reader.MAX_PUBLICATION_BYTES; tests hold the two equal
MAX_MORNING_BYTES = 512 * 1024             # morning.MAX_OBSERVATION_BYTES; tests hold the two equal

#: A publication still absent this many hours before its recovery limit is flagged.
#: Read off the landing commits on 19 November 2026: every first publication from
#: 19 October to 18 November landed more than nine hours before the next open, so
#: no night of that month would have been flagged.
ALERT_WITHIN_HOURS = 6
#: ... or this many hours after its primary slot, whichever is earlier: on an
#: ordinary night the limit rule is earlier (3:30 AM ET against 4:16 AM ET); over a
#: weekend or a holiday this one is, so a missed Friday is not_published from 4:16 AM
#: ET on Saturday and not six hours before Monday's open. On a closed day only
#: GitHub's backup crons run the watch, hours late; the dispatcher's first watch to
#: mail it is the next session's 6:00 AM CT slot.
NOT_PUBLISHED_AFTER_PRIMARY_HOURS = 10
#: When the run listing shows a dispatch in the dispatcher's first evening slot
#: started the session's evening, a publication still absent at this New York time is
#: flagged as well: an on-time start publishes within minutes of 6:20 PM ET, and the
#: dispatcher's last evening start is at 9:20 PM ET. The 9:50 PM ET watch slot mails it.
EVENING_PUBLISHED_BY_ET = "21:45"
#: No evening run listed for a completed session by this New York time is
#: ``not_started``: the dispatcher's first evening slot plus its due window
#: (tools/dispatch_schedule.SLOTS, DUE_MINUTES; tests hold the two equal).
EVENING_STARTED_BY_ET = "18:50"
#: A missing publication is flagged for this long after its limit, then left: the
#: next evening's run replaces the record, and a watch that repeated itself until
#: then would say nothing new.
MISSING_ALERT_HOURS = 12
#: The same bound for a morning check that did not land.
MORNING_ALERT_HOURS = 12
#: A morning check is judged from this local time on the applicable session: the
#: on-time dispatcher, once deployed, starts it at 8:20 AM CT (tools/dispatch_schedule.SLOTS),
#: a run lands in about 90 seconds, and the dispatcher starts this watch at this minute
#: (or ds.WAIT_SECONDS after a later dispatch of the check), five minutes before the
#: 8:30 AM CT open.
MORNING_ALERT_CT = "08:25"
#: The go-live gate's own line for a morning check (go_live.MORNING_DUE_CT, an
#: archived rule; tests hold the two equal). The answer judged from
#: MORNING_ALERT_CT stands under the same key through it, so it mails nothing more.
MORNING_DUE_CT = "08:45"
CHICAGO = ZoneInfo("America/Chicago")
#: An evening run that started more than this many minutes after its primary
#: slot (6:16 PM ET) was not the dispatcher's first start, at 6:20 PM ET: a later
#: start of the dispatcher's (7:20 PM ET on), GitHub's backup cron or a hand
#: dispatch. GitHub's own cron created every such run of 2 to 18 November 2026
#: 3.56 to 7.99 hours late.
LATE_START_MINUTES = 60
#: Flagged for this long after the late run started: the 6:00 AM CT watch the
#: next morning is about twelve hours after a 6:20 PM ET start.
LATE_START_ALERT_HOURS = 14
#: With a ledger, a key already mailed is mailed again only after this many days,
#: unless its condition cleared in between: a standing condition is repeated weekly
#: while it stands, and mailed at once when it returns after clearing.
REPEAT_DAYS = 7
#: A message the transport refused is tried once more, this many seconds later, in
#: the same run: the 8:25 AM CT watch is the one run before the 8:30 AM CT open.
MAIL_RETRY_SECONDS = 20
LEDGER_VERSION = 1
#: A ledger larger than this is not read: it is not one this watch wrote.
MAX_LEDGER_BYTES = 64 * 1024
#: How far back the watch looks for its own previous slot: past the longest run of
#: days with no XNYS session.
WATCH_LOOKBACK_DAYS = 10
#: The dispatcher is read as in use for the evening while the run listing shows one of its evening starts from
#: the last this many days (``dispatcher_evening_seen()``): a dispatch on main under its evening run name, created
#: inside the due window of one of its evening slots. It starts the evening four times every calendar day
#: (``ds.EVERY_DAY``), so a working one is always in such a listing, and one that stopped is read as in use for
#: this many days more. The listing is one page (``ds.LIST_PAGE`` runs): this many days of the dispatcher's
#: starts and GitHub's own four crons a night fit it, and ``WATCH_LOOKBACK_DAYS`` of them would not (a test holds
#: both), which is why this is a bound of its own.
DISPATCHER_SEEN_DAYS = 3

# evening judgements
OK, NOT_PUBLISHED, MISSING, UNKNOWN = "ok", "not_published", "missing", "unknown"
# morning judgements
NOT_DUE, LANDED, NOT_LANDED, NOT_CHECKED = "not_due", "landed", "not_landed", "not_checked"
#: a morning run the listing shows queued or running, not yet late (``IN_PROGRESS_GRACE_SECONDS``, before the entry
#: cutoff): no answer yet, a later watch judges it
IN_PROGRESS = "in_progress"
#: the receipt on main was written after the entry window by a later run than the one the listing shows started in
#: the morning's slot and finished with its work: that run's check is no longer on main, and none is said to be missing
REPLACED = "replaced"
# start and scheduler judgements
ON_TIME, STARTED_LATE, NOT_STARTED, FAILED = "on_time", "started_late", "not_started", "failed"
# handoff judgements
BOUND, UNBOUND = "bound", "unbound"
# the run listing's judgement when a token was given and a listing it asked for failed
UNREADABLE = "unreadable"

#: The key held back until its condition holds on consecutive runs, and cleared only after a day without it.
LISTING_KEY = f"scheduler:listing:{UNREADABLE}"
DEBOUNCED = (LISTING_KEY,)
#: An Actions run listing that could not be read is an alert only when this many watch runs in a row (the runs
#: that asked it) could not read it, counted in the ledger: one 5xx between good reads is no standing condition.
LISTING_FAILURES_IN_A_ROW = 2
#: ... and its condition is cleared only after this many hours with no listing failure.
LISTING_CLEAR_HOURS = 24

EXIT_OK, EXIT_ALERT, EXIT_UNKNOWN, EXIT_UNFINISHED = 0, 1, 2, 3

EVENING_WORKFLOW, MORNING_WORKFLOW, WATCH_WORKFLOW = "evening.yml", "morning.yml", "service-watch.yml"
#: The run names the three workflows give themselves (their ``run-name:``; tests hold them to the files).
DISPATCH_EVENT = "workflow_dispatch"
EVENING_DISPATCH_TITLE = "Evening dispatch (only if unpublished)"
EVENING_REHEARSAL_TITLE = "Evening rehearsal"
EVENING_BACKFILL_PREFIX = "Evening backfill "
MORNING_DISPATCH_TITLE = "Morning publication"
MORNING_REHEARSAL_TITLE = "Morning rehearsal"
WATCH_DISPATCH_TITLE = "Service watch (manual)"
#: A completed run with one of these conclusions did not do its work.
FAILED_CONCLUSIONS = ("failure", "cancelled", "timed_out", "startup_failure")
SCHEDULE_EVENT = "schedule"
#: The title a scheduled evening run gives itself: this, then the cron that fired (evening.yml's ``run-name:``).
EVENING_CRON_PREFIX = "Evening cron "
#: evening.yml's four crons, each with the UTC hour, the UTC offset and the UTC weekdays at which its guard
#: takes it as the active slot (the guard's own table; tests hold the two equal). A scheduled run of any other
#: cron, or of one of these at another offset or weekday, is skipped by the guard and does no evening's work.
EVENING_CRONS = {
    "16 22 * * 1-5": (22, "-0400", range(0, 5)),
    "16 23 * * 1-5": (23, "-0500", range(0, 5)),
    "16 0 * * 2-6": (0, "-0400", range(1, 6)),
    "16 1 * * 2-6": (1, "-0500", range(1, 6)),
}
MAIN = "main"
NO_TOKEN = f"no {ds.TOKEN_ENV} was given, so the Actions run listing was not read"
#: What every on-time sentence says of who dispatched it: the listing names a run name, not the dispatcher.
WHO = "the listing cannot tell the dispatcher's dispatch from one made by hand"
# the run listing's own word in the result
LISTING_READ, LISTING_FAILED, LISTING_NOT_ASKED = "read", "failed", "not_asked"

#: An alert's key: ``family:word:scope``. A scheduler key carries no session.
KEY_PATTERN = re.compile(r"(?:(?:evening|morning|handoff):[a-z_]+:(?:\d{4}-\d{2}-\d{2}|[0-9a-f]{64})"
                         r"|scheduler:(?:evening|morning|watch|listing):[a-z_]+"
                         r"|record:unreadable:(?:[0-9a-f]{64}|absent)"
                         r"|record:unknown:[0-9a-f]{64})")

DISPATCH_HINT = ("Start it by hand: GitHub, Actions, Evening scan, Run workflow, branch main, with only_if_unpublished "
                 "ticked. From the session's primary slot (6:16 PM ET) on, it publishes the newest completed session "
                 "if it is still unpublished, and it does nothing otherwise.")
MISSING_HINT = ("The scheduled slots and a dispatch with only_if_unpublished ticked will not publish that session now. "
                "A plain dispatch of the Evening scan with the session box filled still can, and the tickets it writes "
                "would be for an entry window that may have ended. Read the evening workflow's runs for that evening, "
                "and treat every ticket in the record on the site as expired.")
BEHIND_HINT = ("More than one session has completed since the record on main. Read the Evening scan's runs: this is "
               "an outage, not a late night.")
RUN_FAILED_HINT = ("Read the failed run's log (GitHub, Actions, Evening scan, the run named above) before starting it "
                   "again. " + DISPATCH_HINT)
UNREADABLE_SUBJECT = "SpicyStock watch: the record on main could not be read"
UNKNOWN_SUBJECT = "SpicyStock watch: the record on main cannot say whether its next session is published"
UNKNOWN_HINT = ("The record on main carries no calendar or delivery block the watch can read the next session and "
                "its limit from, so whether that session is published, late or missing is not known. Read the "
                "Evening scan log of the run that wrote it.")
#: What a morning receipt's status must be for the check to count as one that ran for the record's tickets.
#: ``provider_unavailable`` and ``inapplicable`` (``src/morning.STATUSES``) quoted nothing and say so themselves.
RAN_STATUSES = ("observed", "partial", "no_tickets")
#: A listed run with one of these statuses has not finished (GitHub's own words; ``completed`` is the other).
RUNNING_STATUSES = ("queued", "in_progress", "requested", "waiting", "pending")
#: A morning run the listing shows queued or running holds the morning's answer (``in_progress``, no alert) only
#: while it is not yet late: created less than this many seconds before the watch's clock, and that clock before
#: the entry cutoff. It is the dispatcher's own wait for the check's receipt (``tools/dispatch_schedule.WAIT_SECONDS``:
#: the receipts have landed 88 to 103 seconds after the dispatch), read there and typed nowhere else. A run older
#: than that is late, and a check that has not landed is said so: the 8:25 AM CT watch is the only one before the
#: 8:30 AM CT open.
IN_PROGRESS_GRACE_SECONDS = ds.WAIT_SECONDS
#: The title a scheduled morning run gives itself: this, then the cron that fired (morning.yml's ``run-name:``).
MORNING_CRON_PREFIX = "Morning cron "
#: The morning guard's reason for a cron of the active pair created at or after its session's entry cutoff
#: (``tools/publish_morning.schedule_guard()``). Such a run makes no morning check, and morning.yml's ``close`` job
#: runs on exactly this reason: it writes orders-morning.json (``python -m tools.publish_morning orders
#: --window-closed``), ``checked`` from a receipt on main of a check that ran, ``no_check`` otherwise.
CLOSE_GUARD_REASON = "entry_window_ended"
#: A dispatch the dispatcher makes at a slot's last tick is stamped by GitHub when it accepts it, after the tick
#: began. One created less than this long after the slot's due window ended is still read as that slot's start
#: (``judge_watch()``): one tick of the dispatcher, read there. The dispatcher's own due window is not widened.
STAMP_ALLOWANCE_SECONDS = ds.TICK_SECONDS
RECENT = "recent"
MORNING_HINT = ("The morning check is started from outside GitHub's scheduler by the on-time dispatcher "
                "(tools/dispatch_schedule.py) at 8:20 AM CT, once it is deployed on Railway; until then, or while "
                "it is down, GitHub's own cron starts it hours late, after the entry window. Read the dispatcher's "
                "log for that morning, and morning.yml's runs.")
NOT_CHECKED_HINT = ("The morning run writes orders-morning.json after its receipt lands (python -m tools.publish_morning "
                    "orders). Until it is checked for this orders.json an execution agent cancels every ticket: read "
                    "morning.yml's run for that morning.")
#: What each cancel-all reason of a go/cancel file that is not ``checked`` means (``orders.CANCEL_ALL_REASONS``,
#: held equal by a test). The not-checked sentence carries the file's own reason word and these fixed words, never
#: the file's free text; a reason outside this table is not printed.
NOT_CHECKED_WORDS = {
    "morning_check_pending": "the evening wrote it, and no morning run has rewritten it",
    "no_morning_check": "the morning run that wrote it found no receipt on main, bound to this record, of a check "
                        "that ran",
    "orders_earlier_version": "orders.json was written under an earlier version of the handoff's rules, so no "
                              "morning check is applied to it",
}
#: What to do about each of those reasons, where the watch can know it; ``NOT_CHECKED_HINT`` for anything else.
NOT_CHECKED_HINTS = {
    "morning_check_pending": NOT_CHECKED_HINT,
    "no_morning_check": ("The morning run that wrote orders-morning.json found no receipt on main, bound to this "
                         "record, of a check that ran (observed, partial or no tickets), or it closed the file after "
                         "the entry window; this watch read a receipt that landed, so read morning.yml's runs for "
                         "that morning. Until the file is checked for this orders.json an execution agent cancels "
                         "every ticket."),
    "orders_earlier_version": ("orders.json on main was written under an earlier version of the handoff's rules than "
                               "this code's, as on the morning after a merge that moves that version "
                               "(src/orders.VERSION). The morning run derives no go/cancel decision from such a "
                               "file and an execution agent enters nothing from it: nothing in morning.yml's run is "
                               "at fault, and the next evening run rewrites orders.json under the current version."),
}
HANDOFF_HINT = ("The evening run writes orders.json, positions-template.json and orders-morning.json after the brief "
                "(pipeline.publish_orders()), and removes them when it cannot write them. Read that night's Evening "
                "scan log. Until a bound orders.json and orders-morning.json are on main an execution agent enters "
                "nothing.")
STANDING = (f"This is mailed once, again after {REPEAT_DAYS} days while it stands, and at once when it returns "
            "after clearing.")
SCHEDULER_HINT = ("The on-time dispatcher (tools/dispatch_schedule.py, docs/operations/external-scheduler.md) starts the "
                  "evening at 6:20 PM ET, the morning check at 8:20 AM CT and this watch at its slots, once it is "
                  "deployed on Railway; until then, or while it is down, GitHub's own crons start them hours late. "
                  f"Read the dispatcher's log for that day. {STANDING}")
LATER_SLOT_HINT = ("If the on-time dispatcher is deployed, its first evening start (6:20 PM ET) did not start it "
                   "and a later one of its slots did: read the dispatcher's log for the first slot, and "
                   "evening.yml's run for it. If the dispatch was made by hand inside that later slot's window, "
                   "nothing more is needed for that night. " + STANDING)
START_HINT = ("The evening is started at 6:20 PM ET by the on-time dispatcher (tools/dispatch_schedule.py) once it is "
              "deployed on Railway; a start more than an hour after the primary slot was a later start of the "
              "dispatcher's, GitHub's backup cron (hours late) or a hand dispatch. Read the dispatcher's log for that "
              f"evening, and evening.yml's run. {STANDING}")
MORNING_UNFINISHED_HINT = ("The dispatcher started the morning check in its slot, and that run ended without its "
                           "work: read its log (GitHub, Actions, Morning publication, the run named above). " + STANDING)
MORNING_STUCK_HINT = ("The dispatcher started the morning check in its slot, and that run had not finished when the "
                      "entry window closed: read its log and its queue (GitHub, Actions, Morning publication, the run "
                      "named above). " + STANDING)
FIRST_UNFINISHED_HINT = ("The dispatcher started the evening in its first slot, and that run ended without its work: "
                         "read its log (GitHub, Actions, Evening scan, the run named above) before the next start. "
                         + STANDING)
#: What a scheduler block says of an on-time dispatch the listing still shows queued or running.
NOT_FINISHED_WORDS = (" It has not finished: it is said to have started on time, and clears no standing alert until "
                      "it has finished with its work.")
#: What the morning's scheduler block says of a cron its guard skipped for ``CLOSE_GUARD_REASON``.
CLOSE_WORDS = ("For a cron created at or after the cutoff morning.yml's close job still runs: it writes "
               "orders-morning.json, checked from a morning receipt on main that ran and no_check otherwise")
#: The listing's own standing words: its return after clearing is debounced like its first failure, never at once.
LISTING_RETURNS = f"once {LISTING_FAILURES_IN_A_ROW} watch runs in a row fail again"
LISTING_HINT = ("The watch's token could not read the Actions run listing, so whether the scheduler started the "
                "evening, the morning check and this watch is not known. Read this watch run's log, where each listing "
                "that failed is named by its HTTP status or its error's type, and the workflow's permissions "
                f"(actions: read). This is mailed once, again after {REPEAT_DAYS} days while it stands, and, when it "
                f"returns after clearing, {LISTING_RETURNS}.")
LATE_ITSELF = ("This watch may itself have been started late by GitHub's scheduler, which starts scheduled runs hours "
               "late: read the clock it names.")
SUBJECTS = {
    ("evening", NOT_PUBLISHED): "SpicyStock watch: {scope} is not published",
    ("evening", MISSING): "SpicyStock watch: {scope} was not published before the next open",
    ("evening", NOT_STARTED): "SpicyStock watch: the {scope} evening run has not started",
    ("evening", FAILED): "SpicyStock watch: the {scope} evening run failed",
    ("morning", NOT_LANDED): "SpicyStock watch: no morning check landed for {scope}",
    ("morning", NOT_CHECKED): "SpicyStock watch: orders-morning.json is not checked for {scope}",
    ("handoff", UNBOUND): "SpicyStock watch: the {scope} handoff files do not pass their check",
    ("scheduler:evening", STARTED_LATE): "SpicyStock watch: the evening was not started at its first slot",
    ("scheduler:morning", STARTED_LATE): "SpicyStock watch: the morning check was not started at its slot",
    ("scheduler:watch", NOT_STARTED): "SpicyStock watch: the watch was not started at its slot",
    ("scheduler:listing", UNREADABLE): "SpicyStock watch: the Actions run listing could not be read",
}
#: ``orders.check()``'s own sentences that name no path and quote nothing; any other is said by the file it names.
HANDOFF_PHRASES = (
    "orders.json is not bound to data.json",
    "orders.json written under an earlier version is not paper",
    "orders.json's live_ready is not the committed record's gate",
    "orders.json is live while the committed protocol record is not passed",
    f"{orders.MORNING_FILE} is missing beside orders.json: every ticket is cancelled until it is written",
    f"{orders.POSITIONS_FILE} is not bound to orders.json",
    f"{orders.MORNING_FILE} is not bound to orders.json",
    f"{orders.POSITIONS_FILE} does not carry orders.json's mode",
    f"{orders.MORNING_FILE} does not carry orders.json's mode",
    f"{orders.MORNING_FILE} is not the file that cancels every ticket of an earlier version's orders.json",
    f"{orders.MORNING_FILE} is checked against a morning receipt main does not carry",
    f"{orders.MORNING_FILE} cannot be derived again from main's files",
    f"{orders.MORNING_FILE} is not what main's orders.json and morning receipt give",
)
HANDOFF_MISSING = "orders.json is missing"
HANDOFF_UNCHECKABLE = "the handoff files could not be checked"


class Unreadable(ValueError):
    """A file the watch needs is absent, too large or not the JSON object it should be."""


def _instant(value) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None and parsed.utcoffset() is not None else None


def _dict(value) -> dict:
    return value if isinstance(value, dict) else {}


def _hours(delta: timedelta) -> float:
    return round(delta.total_seconds() / 3600, 2)


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value is not None else None


def read_bytes(path: Path, maximum: int) -> bytes:
    try:
        if path.is_symlink() or not path.is_file():
            raise Unreadable(f"{path.name} is not a regular file")
        size = path.stat().st_size
        if size > maximum:
            raise Unreadable(f"{path.name} is {size} bytes, over the {maximum} this watch reads")
        return path.read_bytes()
    except OSError as exc:
        raise Unreadable(f"{path.name} could not be read ({type(exc).__name__})") from exc


def _optional(path: Path, maximum: int) -> bytes | None:
    """A companion file's bytes, or None when it is absent or cannot be read."""
    try:
        return read_bytes(path, maximum)
    except Unreadable:
        return None


def decode(raw: bytes, name: str) -> dict:
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, RecursionError) as exc:
        raise Unreadable(f"{name} is not JSON ({type(exc).__name__})") from exc
    if not isinstance(value, dict):
        raise Unreadable(f"{name} is not a JSON object")
    return value


def record_key(path: Path) -> str:
    """The scope of an unreadable record's key: the SHA-256 of its bytes, or ``absent``."""
    try:
        if path.is_symlink() or not path.is_file():
            return "absent"
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1 << 20), b""):
                digest.update(chunk)
        return digest.hexdigest()
    except OSError:
        return "absent"


def ticket_count(record: dict) -> int | None:
    """How many model tickets the record published, off its own funnel block
    (``src/funnel.py``); None when the record carries no readable count."""
    funnel = record.get("funnel")
    if not isinstance(funnel, dict):
        return None
    total = 0
    for family in ("reaction", "anticipation"):
        block = funnel.get(family)
        stages = block.get("stages") if isinstance(block, dict) else None
        count = stages.get("ticket") if isinstance(stages, dict) else None
        if type(count) is not int or count < 0:
            return None
        total += count
    return total


# ------------------------------------------------------ the record's clock ---
def _sessions(record: dict) -> list[tuple[str, datetime, datetime]] | None:
    """(session, completion, open) for every row of ``run.calendar.schedule``, in
    order; None when a row cannot be read whole."""
    schedule = _dict(_dict(_dict(record.get("run")).get("calendar")).get("schedule"))
    rows = schedule.get("sessions")
    if not isinstance(rows, list):
        return None
    out = []
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("session"), str):
            return None
        done, opens = _instant(row.get("completion_at")), _instant(row.get("opens_at"))
        if done is None or opens is None:
            return None
        out.append((row["session"], done, opens))
    return sorted(out)


def _hhmm(value) -> time | None:
    if not isinstance(value, str) or len(value) != 5 or value[2] != ":":
        return None
    try:
        return time(int(value[:2]), int(value[3:]))
    except ValueError:
        return None


def _local(record: dict, session: str | None, clock: str | None = None) -> datetime | None:
    """``clock`` (HH:MM; the policy's primary slot when None) on ``session``, in the
    zone of the record's own delivery policy; None when the record cannot give it."""
    policy = _dict(_dict(_dict(record.get("run")).get("delivery")).get("policy"))
    try:
        zone = ZoneInfo(policy["timezone"]) if isinstance(policy.get("timezone"), str) else None
        day = date.fromisoformat(session) if isinstance(session, str) else None
    except (KeyError, ValueError, OSError):
        return None
    wall = _hhmm(policy.get("primary_et") if clock is None else clock)
    if zone is None or day is None or wall is None:
        return None
    return datetime.combine(day, wall, tzinfo=zone)


def not_published_from(record: dict, session: str | None, limit: datetime | None) -> datetime | None:
    """The first instant an unpublished ``session`` is ``not_published``: the earlier
    of ``ALERT_WITHIN_HOURS`` before its limit and ``NOT_PUBLISHED_AFTER_PRIMARY_HOURS``
    after its primary slot (elapsed hours, in UTC)."""
    candidates = []
    if limit is not None:
        candidates.append(limit.astimezone(timezone.utc) - timedelta(hours=ALERT_WITHIN_HOURS))
    primary = _local(record, session)
    if primary is not None:
        candidates.append(primary.astimezone(timezone.utc) + timedelta(hours=NOT_PUBLISHED_AFTER_PRIMARY_HOURS))
    return min(candidates) if candidates else None


def sessions_behind(record: dict, covers_through, now: datetime) -> dict | None:
    """The sessions after the one the record covers that have completed by ``now``, read off the record's own
    calendar (``run.calendar.schedule.sessions``, each with its ``completion_at``): how many, the newest of them,
    and that one's own recovery limit (the open of the session after it). None when the record does not carry a
    schedule this can be read from."""
    rows = _sessions(record)
    if rows is None or not isinstance(covers_through, str):
        return None
    later = [row for row in rows if row[0] > covers_through]
    completed = [index for index, (_, done, _) in enumerate(later) if done <= now]
    if not completed:
        return {"count": 0, "newest": None, "newest_limit": None}
    newest = completed[-1]
    limit = later[newest + 1][2] if newest + 1 < len(later) else None
    return {"count": len(completed), "newest": later[newest][0],
            "newest_limit": limit.isoformat() if limit is not None else None}


def evening_target(record: dict, now: datetime) -> dict | None:
    """The unpublished session whose evening is current at ``now``: the session after the one the record
    covers whose primary slot has passed and whose limit (the next session's open) has not. None when there is
    none, or when the record cannot give the instants."""
    covered = freshness.covers_through(record)
    rows = _sessions(record)
    if rows is None or covered is None:
        return None
    later = [row for row in rows if row[0] > covered]
    for index, (session, done, _) in enumerate(later):
        primary = _local(record, session)
        limit = later[index + 1][2] if index + 1 < len(later) else None
        if primary is not None and limit is not None and primary <= now < limit:
            first = dispatcher_slot(EVENING_WORKFLOW, session)
            return {"session": session, "completion_at": done.isoformat(), "primary_slot_at": primary.isoformat(),
                    "limit_at": limit.isoformat(), "first_slot_at": _iso(first),
                    "started_by_at": _iso(_local(record, session, EVENING_STARTED_BY_ET))}
    return None


def dispatcher_slot(workflow: str, session: str | None, index: int = 0) -> datetime | None:
    """The on-time dispatcher's ``index``-th slot for ``workflow`` on ``session``'s date (tools/dispatch_schedule)."""
    try:
        day = date.fromisoformat(session) if isinstance(session, str) else None
    except ValueError:
        return None
    for name, _, zone, times in ds.SLOTS:
        if name == workflow and day is not None:
            return datetime.combine(day, time.fromisoformat(times[index]), tzinfo=zone)
    return None


# ----------------------------------------------------------------- evening ---
def evening(record: dict, now: datetime, on_time_start: bool = False) -> dict:
    """The freshness answer for the session after the one the record covers,
    and whether its absence is worth an alert. ``on_time_start`` says the run
    listing shows a dispatch in the dispatcher's first evening slot started that
    session's evening."""
    expected = freshness.expected(record)
    answer = freshness.state(expected, now)
    session = expected.get("next_session")
    limit = _instant(expected.get("recovery_until"))
    hours = _hours(limit - now) if limit is not None else None
    behind = sessions_behind(record, expected.get("covers_through"), now)
    deadline = not_published_from(record, session, limit) if session else None
    published_by = _local(record, session, EVENING_PUBLISHED_BY_ET) if session and on_time_start else None
    out = {"covers_through": expected.get("covers_through"), "next_session": session,
           "state": answer["state"], "state_sentence": answer["sentence"],
           "recovery_until": expected.get("recovery_until"), "hours_to_limit": hours,
           "not_published_from": _iso(deadline), "published_by": _iso(published_by),
           "sessions_behind": behind,
           "judgement": OK, "sentence": answer["sentence"], "alert": False, "action": None, "key": None}
    if answer["state"] == freshness.UNKNOWN:
        out["judgement"] = UNKNOWN
    elif answer["state"] == freshness.MISSING:
        out["judgement"] = MISSING
        out["sentence"] = (f"The {session} session was not published before the session after it opened "
                           f"({expected.get('recovery_until')}), and the service will not publish it now. The record "
                           f"on main still covers {out['covers_through']}.")
        # the limit is known here: state() answers missing only past it
        if limit is not None and now - limit < timedelta(hours=MISSING_ALERT_HOURS):
            out["alert"], out["key"] = True, f"evening:{MISSING}:{session}"
        out["action"] = MISSING_HINT
        if behind is not None and behind["count"] > 1:
            # A second night in a row never gets its own "missing": the record still names the first one. The
            # newest completed session is judged by the first night's own rule, under its own key.
            out["sentence"] += (f" {behind['count']} sessions have completed since {out['covers_through']} and none "
                                f"of them is published; the newest is {behind['newest']}.")
            newest, newest_limit = behind["newest"], _instant(behind["newest_limit"])
            newest_deadline = not_published_from(record, newest, newest_limit)
            if newest_limit is not None and newest_deadline is not None and newest_deadline <= now < newest_limit:
                out["alert"], out["key"] = True, f"evening:{NOT_PUBLISHED}:{newest}"
            elif newest_limit is not None and timedelta(0) <= now - newest_limit < timedelta(hours=MISSING_ALERT_HOURS):
                out["alert"], out["key"] = True, f"evening:{MISSING}:{newest}"
            # MISSING_HINT is about the first missed session; the newest can still be published until its limit
            if newest_limit is not None and now < newest_limit:
                out["action"] = (f"{BEHIND_HINT} The newest, {newest}, can still be published: "
                                 f"{DISPATCH_HINT} The first, {session}: {MISSING_HINT}")
            else:
                out["action"] = f"{BEHIND_HINT} The first, {session}: {MISSING_HINT}"
    elif answer["state"] in (freshness.PENDING, freshness.LATE) and (
            (deadline is not None and now >= deadline) or (published_by is not None and now >= published_by)):
        # the deadline decides, not the state word: a record with no readable delivery policy stays `pending`
        # until its limit, and is as unpublished as a late one
        out["judgement"] = NOT_PUBLISHED
        slots = ("Both scheduled slots have passed" if answer["state"] == freshness.LATE
                 else "It completed and its publication is still pending")
        out["sentence"] = (f"The {session} session is not published yet. {slots} and the "
                           f"session after it opens at {expected.get('recovery_until')}, {hours:g} hours after this "
                           "watch's clock; after that the scheduled service will not publish it.")
        if published_by is not None and now >= published_by and not (deadline is not None and now >= deadline):
            out["sentence"] += (f" The run listing shows a dispatch in the dispatcher's first evening slot started its "
                                f"evening, and it was still not on main at {published_by.isoformat()}.")
        out["alert"], out["key"] = True, f"evening:{NOT_PUBLISHED}:{session}"
        out["action"] = DISPATCH_HINT
    return out


# ------------------------------------------------------------------- start ---
def start(record: dict, now: datetime) -> dict:
    """Whether the evening run that wrote the record started within
    LATE_START_MINUTES of its primary slot, off the record's own delivery block."""
    run = _dict(record.get("run"))
    delivery = _dict(run.get("delivery"))
    minutes, slot = delivery.get("after_primary_minutes"), _instant(delivery.get("primary_slot_at"))
    out = {"session": delivery.get("session"), "primary_slot_at": delivery.get("primary_slot_at"),
           "after_primary_minutes": None, "judgement": UNKNOWN, "sentence": None, "alert": False, "action": None,
           "key": None}
    if isinstance(minutes, bool) or not isinstance(minutes, (int, float)) or slot is None:
        out["sentence"] = "The record carries no delivery block to say when its run started."
        return out
    out["after_primary_minutes"] = minutes
    if minutes <= LATE_START_MINUTES:
        out["judgement"] = ON_TIME
        out["sentence"] = (f"The {out['session']} evening run started {minutes:g} minutes after its primary slot "
                           f"({delivery['primary_slot_at']}).")
        return out
    out["judgement"] = STARTED_LATE
    out["sentence"] = (f"The {out['session']} evening run started {minutes:g} minutes after its primary slot "
                       f"({delivery['primary_slot_at']}), more than {LATE_START_MINUTES} minutes late.")
    out["alert"] = now - (slot + timedelta(minutes=minutes)) < timedelta(hours=LATE_START_ALERT_HOURS)
    out["action"] = START_HINT if out["alert"] else None
    out["key"] = f"scheduler:evening:{STARTED_LATE}" if out["alert"] else None
    return out


# ----------------------------------------------------------------- morning ---
def _morning_at(session: str | None, clock: str) -> datetime | None:
    try:
        return datetime.combine(date.fromisoformat(session), time.fromisoformat(clock), tzinfo=CHICAGO)
    except (TypeError, ValueError):
        return None


def morning_due(session: str | None) -> datetime | None:
    """MORNING_DUE_CT (the go-live gate's line) on the applicable session, in Chicago."""
    return _morning_at(session, MORNING_DUE_CT)


def morning_alert(session: str | None) -> datetime | None:
    """MORNING_ALERT_CT on the applicable session, in Chicago: the morning is judged from here."""
    return _morning_at(session, MORNING_ALERT_CT)


def _measured(record: dict):
    return _dict(record.get("run")).get("session")


def orders_morning_answer(record_raw: bytes, orders_raw: bytes | None,
                          orders_morning_raw: bytes | None) -> tuple[str | None, str | None]:
    """(problem, reason). ``problem`` is None when ``orders-morning.json`` is ``checked`` for the exact
    ``orders.json`` bound to this record; otherwise what is not, in a fixed phrase. ``reason`` is the file's own
    ``cancel_all_reason`` when the file is read, bound and not checked and the reason is one of
    ``NOT_CHECKED_WORDS``; None otherwise. Nothing of the file's free text is returned."""
    if orders_raw is None:
        return "there is no orders.json beside the record", None
    try:
        source = _dict(json.loads(orders_raw).get("source"))
    except (ValueError, UnicodeDecodeError, RecursionError, AttributeError):
        return "orders.json cannot be read", None
    if source.get("data_sha256") != hashlib.sha256(record_raw).hexdigest():
        return "orders.json is not bound to this record", None
    if orders_morning_raw is None:
        return "there is no orders-morning.json beside orders.json", None
    if orders.earlier_version(orders_morning_raw) is not None:
        return "orders-morning.json was written under an earlier version of this code", None
    try:
        value = orders.validate(orders_morning_raw, "orders_morning")
    except (ValueError, RecursionError):
        return "orders-morning.json does not meet its schema or hold its hash", None
    if value["orders_sha256"] != hashlib.sha256(orders_raw).hexdigest():
        return "orders-morning.json is bound to another orders.json", None
    if value["status"] != orders.CHECKED:
        # the schema allows pending and no_check besides checked, and names the reason every ticket is cancelled:
        # fixed words, the file's own reason word among them
        reason = value.get("cancel_all_reason")
        if isinstance(reason, str) and reason in NOT_CHECKED_WORDS:
            return f"orders-morning.json says {value['status']} ({reason}): {NOT_CHECKED_WORDS[reason]}", reason
        return f"orders-morning.json says {value['status']}: no morning check was applied to these orders", None
    return None, None


def orders_morning_problem(record_raw: bytes, orders_raw: bytes | None, orders_morning_raw: bytes | None) -> str | None:
    """``orders_morning_answer()``'s problem alone."""
    return orders_morning_answer(record_raw, orders_raw, orders_morning_raw)[0]


def _in_progress(out: dict, running: dict, what: str) -> dict:
    out.update(judgement=IN_PROGRESS, alert=False, action=None, key=None,
               sentence=(f"A morning run for {out['applicable_session']} (run {running.get('id')}, created "
                         f"{running.get('created_at')}) is still {running.get('status')}, less than "
                         f"{IN_PROGRESS_GRACE_SECONDS} seconds after it was created and before the entry window "
                         f"closes ({out['window_cutoff_at']}), so {what} may not be on main yet. No answer is given "
                         "now: a later watch judges it."))
    return out


def _listed_words(overdue: dict | None, finished: dict | None, now: datetime, cutoff: datetime, what: str) -> str:
    """What a check that has not landed, or not been checked, says of the morning runs the listing shows.
    ``overdue`` is one still queued or running that is late: its status, when it was created, and whether ``what``
    (its receipt, its orders-morning.json) can still reach main before the entry window closes. ``finished`` is one
    that completed with its work, however long ago: this watch read main before it read the listing, so a run that
    finished in between wrote to main after this watch's copy was taken, and one that finished earlier left main as
    this watch read it. The sentence is true of both, and says to read main."""
    out = ""
    if overdue is not None:
        named = (f" The run listing shows run {overdue.get('id')} still {overdue.get('status')}, created "
                 f"{overdue.get('created_at')}")
        if now < cutoff:
            out += f"{named}: {what} can still reach main before the entry window closes at {cutoff.isoformat()}."
        else:
            out += (f"{named}: the entry window closed at {cutoff.isoformat()}, so {what}, if that run still writes "
                    "it, reaches main after the window.")
    if finished is not None:
        out += (f" The run listing shows run {finished.get('id')} finished ({finished.get('conclusion')}), created "
                f"{finished.get('created_at')}. This watch read main before it read the listing: if that run "
                f"finished in between, {what} is on main now and not in this watch's copy; if it finished earlier, "
                "it left main as this watch read it. Read main before acting on this.")
    return out


def morning(record: dict, record_raw: bytes, receipt: dict | None, receipt_problem: str | None, now: datetime, *,
            orders_raw: bytes | None, orders_morning_raw: bytes | None, running: dict | None = None,
            overdue: dict | None = None, finished: dict | None = None, replaced: dict | None = None) -> dict:
    """Whether a morning check for this record landed inside its collection
    window and orders-morning.json is checked for this orders.json, from
    MORNING_ALERT_CT on the applicable session. ``running`` is a morning run the
    listing shows queued or running that is not yet late (``judge_morning()``:
    created less than ``IN_PROGRESS_GRACE_SECONDS`` before ``now``, before the
    entry cutoff): a check that has not landed, or not been checked, while it
    runs is ``in_progress``, not an alert. ``overdue`` is one still queued or
    running that is late, and ``finished`` one that completed with its work,
    however long ago: neither holds the answer, and the alert names each
    (``_listed_words()``). A check that has not landed names a finished run only
    when main carries no receipt bound to this record. ``replaced`` is the
    scheduler block's reading of a receipt bound to this record and generated
    after the entry window by a later run than the one the listing shows
    started in the morning's slot and finished with its work
    (``judge_morning()``): the answer is ``replaced``, no alert, and says the
    earlier run's check is no longer on main and what the go/cancel file now
    says. Without the listing it is None, and nothing changes."""
    window = freshness.morning_window(record)
    session = window.get("applicable_session")
    tickets = ticket_count(record)
    out = {"applicable_session": session, "collection_starts_at": window.get("collection_starts_at"),
           "window_cutoff_at": window.get("window_cutoff_at"), "tickets": tickets,
           "judgement": UNKNOWN, "sentence": None, "alert": False, "action": None, "receipt": None, "key": None,
           "orders_morning": None, "orders_morning_reason": None}
    start_at, cutoff = _instant(window.get("collection_starts_at")), _instant(window.get("window_cutoff_at"))
    due, alert_at = morning_due(session), morning_alert(session)
    if window.get("unknown") or start_at is None or cutoff is None or due is None or alert_at is None:
        out["sentence"] = f"The morning check cannot be judged: {window.get('unknown') or 'the record gives no entry window'}."
        return out
    out["due_at"], out["alert_at"] = due.isoformat(), alert_at.isoformat()
    if now < alert_at:
        slot = dispatcher_slot(MORNING_WORKFLOW, session)
        out["judgement"] = NOT_DUE
        out["sentence"] = (f"A morning check for {session} is judged from {alert_at.isoformat()}, and this watch's "
                           f"clock is before that; the on-time dispatcher, once it is deployed, starts the check at "
                           f"{_iso(slot)}.")
        return out
    judged_by = due if now >= due else alert_at
    wanted = hashlib.sha256(record_raw).hexdigest()
    problem = receipt_problem
    generated, after_window = None, False
    if receipt is not None:
        publication = receipt.get("publication")
        bound = publication.get("data_sha256") if isinstance(publication, dict) else None
        generated = _instant(receipt.get("generated_at"))
        status = receipt.get("status") if isinstance(receipt.get("status"), str) else None
        rows = [r for r in receipt.get("rows", []) if isinstance(r, dict)] if isinstance(receipt.get("rows"), list) else []
        recent = sum(1 for r in rows if any(isinstance(r.get(side), dict) and r[side].get("status") == RECENT
                                            for side in ("trade", "quote")))
        opens = _instant(window.get("window_opens_at"))
        same_session = (isinstance(publication, dict)
                        and publication.get("measured_session") == _measured(record)
                        and publication.get("applicable_session") == session)
        out["receipt"] = {"generated_at": receipt.get("generated_at") if generated else None,
                          "status": status, "bound_to_this_record": bound == wanted,
                          "same_session_other_publication": bound != wanted and bool(same_session),
                          "before_window_opened": bool(generated and opens and generated < opens),
                          "ticket_rows": len(rows), "rows_with_recent_price": recent,
                          "observation_run_id": receipt.get("observation_run_id")
                          if isinstance(receipt.get("observation_run_id"), (str, int))
                          and not isinstance(receipt.get("observation_run_id"), bool) else None}
        if bound != wanted and same_session and generated is not None and start_at <= generated <= cutoff \
                and receipt.get("dry_run") is False and status in RAN_STATUSES:
            # the session was published again after the morning: the check that landed was for the earlier
            # publication of the same session, and saying none landed would be false. Its orders-morning.json
            # was the earlier orders' too, so it is not asked of this one.
            out["judgement"] = LANDED
            out["sentence"] = (f"A morning check for {session} landed inside its collection window, generated "
                               f"{receipt['generated_at']} (status {status}), for an earlier publication of this "
                               "session: the record on main was published again after it.")
            return out
        if bound != wanted:
            problem = "the morning file on disk is bound to another publication"
        elif generated is None:
            problem = "the morning file names no generation instant"
        elif generated < start_at:
            problem = f"the morning file was generated at {receipt['generated_at']}, before the collection window opened"
        elif generated > cutoff:
            problem = f"the morning file was generated at {receipt['generated_at']}, after the entry window closed"
            after_window = True
        elif receipt.get("dry_run") is not False:
            problem = "the morning file is a rehearsal"
        elif status not in RAN_STATUSES:
            problem = f"the morning file says status {status!r}: it quoted nothing"
    counted = ("the record does not say how many tickets it published" if tickets is None
               else f"the record published {tickets} ticket{'' if tickets == 1 else 's'}")
    # every session's morning check is the service's, ticket or not: flagged for MORNING_ALERT_HOURS from alert_at
    flagged = now - alert_at < timedelta(hours=MORNING_ALERT_HOURS)
    if problem is None:
        seen = out["receipt"]
        landed = (f"A morning check for {session} landed inside its collection window, generated "
                  f"{receipt['generated_at']} (status {seen['status']})")
        if tickets:
            landed += (f"; it was generated {'before' if seen['before_window_opened'] else 'after'} the entry "
                       f"window opened, and {seen['rows_with_recent_price']} of its {seen['ticket_rows']} ticket "
                       f"row{'' if seen['ticket_rows'] == 1 else 's'} carried a recent price")
        checked, reason = orders_morning_answer(record_raw, orders_raw, orders_morning_raw)
        out["orders_morning"], out["orders_morning_reason"] = checked or orders.CHECKED, reason
        if checked is None:
            out["judgement"] = LANDED
            out["sentence"] = landed + "; orders-morning.json is checked for this orders.json."
            return out
        if running is not None:
            return _in_progress(out, running, "its orders-morning.json")
        out["judgement"] = NOT_CHECKED
        # a go/cancel file that answers an earlier-version orders.json is the one any morning run writes for it: a
        # run that finished since this watch read main changed nothing, so no finished run is named
        named = None if reason == "orders_earlier_version" else finished
        out["sentence"] = (f"{landed}, but by {judged_by.isoformat()} {checked}; {counted}."
                           + _listed_words(overdue, named, now, cutoff, "its orders-morning.json"))
        out["alert"] = flagged
        out["action"] = NOT_CHECKED_HINTS.get(reason, NOT_CHECKED_HINT) if flagged else None
        out["key"] = f"morning:{NOT_CHECKED}:{session}" if flagged else None
        return out
    if after_window and replaced is not None:
        earlier, later = _dict(replaced.get("run")), _dict(replaced.get("by"))
        checked, reason = orders_morning_answer(record_raw, orders_raw, orders_morning_raw)
        out["orders_morning"], out["orders_morning_reason"] = checked or orders.CHECKED, reason
        out["judgement"] = REPLACED
        out["sentence"] = (f"The morning receipt on main for {session} was generated at {receipt['generated_at']}, "
                           f"after the entry window closed ({cutoff.isoformat()}), by run {later.get('id')}: it "
                           f"replaced what run {earlier.get('id')} (created {earlier.get('created_at')}, "
                           f"{earlier.get('conclusion')}) wrote, which the run listing shows started in the morning's "
                           f"slot and finished with its work. That earlier run's check is no longer on main, so what "
                           f"it found cannot be read here, and no check is said to be missing; "
                           f"{checked or 'orders-morning.json is checked for this orders.json'}; {counted}.")
        return out
    if running is not None:
        return _in_progress(out, running, "its receipt")
    out["judgement"] = NOT_LANDED
    # a finished run is named only when main carries no receipt bound to this record: a bound receipt that says it
    # quoted nothing, or was generated outside the window, is that run's own answer
    unbound = receipt is None or not out["receipt"]["bound_to_this_record"]
    out["sentence"] = (f"No morning check for {session} landed by {judged_by.isoformat()} inside its collection window: "
                       f"{problem}; {counted}."
                       + _listed_words(overdue, finished if unbound else None, now, cutoff, "its receipt"))
    out["alert"] = flagged
    out["action"] = MORNING_HINT if flagged else None
    out["key"] = f"morning:{NOT_LANDED}:{session}" if flagged else None
    return out


# ----------------------------------------------------------------- handoff ---
def handoff_phrase(problem: str) -> str:
    """One of ``orders.check()``'s problems as a fixed phrase: its own sentence when it names no path and
    quotes nothing, else the file it is about."""
    if problem in HANDOFF_PHRASES:
        return problem
    for name in (orders.FILE, orders.POSITIONS_FILE, orders.MORNING_FILE):
        if problem.startswith(name + ":") or problem.startswith(name + " "):
            return f"{name} cannot be read or does not meet its schema"
    return HANDOFF_UNCHECKABLE


def handoff(docs: Path, record: dict, record_raw: bytes) -> dict:
    """Whether the handoff files beside the record pass ``src/orders.check()``."""
    scope = freshness.covers_through(record) or hashlib.sha256(record_raw).hexdigest()
    target = docs / orders.FILE
    if target.is_symlink() or not target.is_file():
        problems = [HANDOFF_MISSING]
    else:
        try:
            problems = [handoff_phrase(str(problem)) for problem in orders.check(docs)]
        except Exception:                          # anything check() raises is a check that could not be made
            problems = [HANDOFF_UNCHECKABLE]
    problems = list(dict.fromkeys(problems))
    out = {"session": scope, "problems": problems, "judgement": BOUND, "alert": False, "action": None, "key": None}
    if not problems:
        out["sentence"] = ("orders.json, positions-template.json and orders-morning.json are bound to this record and "
                           "pass their check.")
        return out
    out["judgement"] = UNBOUND
    out["sentence"] = f"The handoff files beside the {scope} record do not pass their check: {'; '.join(problems)}."
    out["alert"], out["action"], out["key"] = True, HANDOFF_HINT, f"handoff:{UNBOUND}:{scope}"
    return out




# --------------------------------------------------------------- scheduler ---
def _created(run: dict) -> datetime | None:
    return ds._created(run.get("created_at"))


def _on_time(run: dict, title: str, slot: datetime | None, end: datetime | None = None) -> bool:
    """A ``workflow_dispatch`` by the dispatcher's run name created inside the slot's due window: until ``end``,
    else ``DUE_MINUTES`` after the slot. Whoever asked for it: the listing names the run, not who dispatched it."""
    created = _created(run)
    if slot is None or created is None:
        return False
    end = end if end is not None else slot + timedelta(minutes=ds.DUE_MINUTES)
    return run.get("event") == DISPATCH_EVENT and run.get("display_title") == title and slot <= created < end


def _without_work(run: dict) -> bool:
    return run.get("status") == "completed" and run.get("conclusion") in FAILED_CONCLUSIONS


def _failed(runs: list[dict]) -> bool:
    return bool(runs) and all(_without_work(r) for r in runs)


def _finished(run: dict) -> bool:
    """A listed run that completed with its work: not one still queued or running, not one that ended without it."""
    return run.get("status") == "completed" and not _without_work(run)


_SKIPPED = object()
#: a scheduled morning run its guard skips for ``CLOSE_GUARD_REASON``: no check, and morning.yml's close job runs
_CLOSES = object()


def _cron_target(run: dict):
    """What the evening guard does with a scheduled evening run, read off its title and ``created_at`` by the
    guard's own rules (``EVENING_CRONS``): None when the run is no scheduled evening run (or its instant cannot
    be read), ``_SKIPPED`` when the guard skips it -- a cron it does not know, one that was not the active UTC
    slot, or one whose nominal date is not an XNYS session (a weekday holiday's crons) -- and otherwise the
    session (its New York date) the guard runs it for."""
    title = run.get("display_title") or ""
    if run.get("event") != SCHEDULE_EVENT or not title.startswith(EVENING_CRON_PREFIX):
        return None
    slot = EVENING_CRONS.get(title[len(EVENING_CRON_PREFIX):])
    if slot is None:
        return _SKIPPED
    created = _created(run)
    if created is None:
        return None
    hour, offset, weekdays = slot
    fired = created.astimezone(timezone.utc)
    nominal = fired.replace(hour=hour, minute=16, second=0, microsecond=0)
    if nominal > fired:
        nominal -= timedelta(days=1)
    intended = nominal.astimezone(ds.ET)
    if nominal.weekday() not in weekdays or intended.strftime("%z") != offset:
        return _SKIPPED
    try:
        if not sessions.is_session(intended.date()):
            return _SKIPPED
    except ValueError:                                 # outside the calendar's range: the guard could not run it
        return _SKIPPED
    return intended.date().isoformat()


def skipped_evening_cron(run: dict) -> bool:
    """A scheduled evening run its guard skips, which ends ``success`` and does no evening's work: a cron the
    guard does not know, one that was not the active UTC slot at the run's ``created_at``, or one whose nominal
    date is not an exchange session (``_cron_target()``, the guard's own rules)."""
    return _cron_target(run) is _SKIPPED


def evening_cron_session(run: dict) -> str | None:
    """The session a scheduled evening run's guard runs it for (its nominal New York date), or None when the run
    is no scheduled evening run or its guard skips it."""
    target = _cron_target(run)
    return target if isinstance(target, str) else None


def _morning_cron_target(run: dict, session: str | None = None, cutoff: datetime | None = None):
    """What the morning guard (``tools/publish_morning.schedule_guard()``) does with a scheduled morning run, read
    off its title and ``created_at`` by the guard's own table (``publish_morning.SCHEDULES``) and rules: None when
    the run is no scheduled morning run (or its instant cannot be read); ``_SKIPPED`` when the guard skips it -- a
    cron it does not know, the inactive season's pair or a weekend's, one created on a later New York day than its
    nominal slot, or one whose nominal date is not an XNYS session; ``_CLOSES`` when the guard skips it because it
    is for ``session`` and was created at or after ``cutoff`` (that session's entry cutoff: the guard's
    ``CLOSE_GUARD_REASON``, on which morning.yml's close job runs) -- and otherwise the session (its nominal New
    York date) the guard runs it for. The guard reads its own clock, some seconds after ``created_at``; this reads
    ``created_at``."""
    title = run.get("display_title") or ""
    if run.get("event") != SCHEDULE_EVENT or not title.startswith(MORNING_CRON_PREFIX):
        return None
    slot = publish_morning.SCHEDULES.get(title[len(MORNING_CRON_PREFIX):])
    if slot is None:
        return _SKIPPED
    created = _created(run)
    if created is None:
        return None
    hour, minute, offset = slot
    fired = created.astimezone(timezone.utc)
    nominal = fired.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if nominal > fired:
        nominal -= timedelta(days=1)
    intended = nominal.astimezone(sessions.MARKET_TZ)
    target = intended.date()
    if nominal.weekday() not in range(5) or intended.strftime("%z") != offset:
        return _SKIPPED                                # a weekend, or the other season's pair
    if fired.astimezone(sessions.MARKET_TZ).date() != target:
        return _SKIPPED                                # created on a later day than its slot
    try:
        if not sessions.is_session(target):
            return _SKIPPED
    except ValueError:                                 # outside the calendar's range: the guard could not run it
        return _SKIPPED
    if target.isoformat() == session and cutoff is not None and created >= cutoff:
        return _CLOSES                                 # at or after the entry cutoff: no check; the close job runs
    return target.isoformat()


def skipped_morning_cron(run: dict, session: str | None = None, cutoff: datetime | None = None) -> bool:
    """A scheduled morning run its guard skips, which ends ``success`` and makes no morning check
    (``_morning_cron_target()``, the guard's own rules). One skipped because it was created at or after its
    session's entry cutoff still runs morning.yml's close job (``closing_morning_cron()``)."""
    return _morning_cron_target(run, session, cutoff) in (_SKIPPED, _CLOSES)


def closing_morning_cron(run: dict, session: str | None = None, cutoff: datetime | None = None) -> bool:
    """A scheduled morning run its guard skips for ``CLOSE_GUARD_REASON``: a cron of the active pair, for
    ``session``, created at or after ``cutoff``. It makes no morning check; morning.yml's ``close`` job runs for
    it and writes orders-morning.json."""
    return _morning_cron_target(run, session, cutoff) is _CLOSES


def _summary(runs: list[dict]) -> list[dict]:
    return [{name: r.get(name) for name in ("id", "event", "display_title", "created_at", "status", "conclusion")}
            for r in runs]


def _named(runs: list[dict]) -> str:
    return "; ".join(f"run {r['id']} ({r.get('display_title')}, {r.get('event')}, created {r.get('created_at')}, "
                     f"{r.get('conclusion') or r.get('status')})" for r in runs)


def _block(workflow: str, **fields) -> dict:
    out = {"workflow": workflow, "judgement": UNKNOWN, "sentence": None, "alert": False, "action": None,
           "key": None, "runs": []}
    out.update(fields)
    return out


def evening_since(record: dict, now: datetime) -> datetime | None:
    """Where the evening listing starts: for the current unpublished session, its completion or
    ``DISPATCHER_SEEN_DAYS`` before ``now``, whichever is earlier (the listing also says whether the dispatcher is
    in use, ``dispatcher_evening_seen()``); else the completion of the session the record covers (the run that
    wrote it is listed after it)."""
    target = evening_target(record, now)
    if target is not None:
        completion = _instant(target["completion_at"])
        return min(completion, now - timedelta(days=DISPATCHER_SEEN_DAYS)) if completion is not None else None
    return _instant(_dict(_dict(record.get("run")).get("delivery")).get("completion_at"))


def dispatcher_evening_seen(runs: list[dict], now: datetime) -> dict | None:
    """The newest listed run that reads as one of the dispatcher's evening starts in the ``DISPATCHER_SEEN_DAYS``
    before ``now``: a dispatch on main under its evening run name, created inside the due window of one of its
    evening slots (every calendar day's, ``ds.slots_on()``). None when the listing shows none. Whoever made it:
    the listing cannot tell the dispatcher's dispatch from one made by hand inside such a window."""
    since = now - timedelta(days=DISPATCHER_SEEN_DAYS)
    found = []
    for r in runs:
        created = _created(r)
        if r.get("head_branch") != MAIN or created is None or created < since:
            continue
        try:
            slots = [s.at for s in ds.slots_on(created.astimezone(ds.ET).date()) if s.workflow == EVENING_WORKFLOW]
        except ValueError:                             # outside the calendar's range: no slot can be read
            continue
        if _dispatch_slot(r, slots) is not None:
            found.append(r)
    return max(found, key=_created) if found else None


def dispatcher_evening_slots(session: str | None, until: datetime | None) -> list[datetime]:
    """Every evening start the dispatcher makes that can publish ``session``, in order: its slots on that date and
    then, on each later calendar day (``EVERY_DAY``: a weekend's or a holiday's recovery), each one before
    ``until``, the open of the session after it. Only that date's when ``until`` is not known."""
    try:
        day = date.fromisoformat(session) if isinstance(session, str) else None
    except ValueError:
        return []
    out: list[datetime] = []
    for back in range(WATCH_LOOKBACK_DAYS + 1) if day is not None else ():
        current = day + timedelta(days=back)
        if back and (until is None or current > until.astimezone(ds.ET).date()):
            break
        try:
            starts = [s.at for s in ds.slots_on(current) if s.workflow == EVENING_WORKFLOW]
        except ValueError:
            break
        out += [at for at in starts if not back or at < until]
    return out


def _dispatch_slot(run: dict, slots: list[datetime]) -> datetime | None:
    """The one of ``slots`` whose due window holds ``run``, a dispatch under the evening dispatcher's run name."""
    return next((at for at in slots if _on_time(run, EVENING_DISPATCH_TITLE, at)), None)


def _window(first: datetime | None) -> str:
    return f"{_iso(first)} to {_iso(first + timedelta(minutes=ds.DUE_MINUTES)) if first else None}"


def judge_evening(record: dict, now: datetime, runs: list[dict] | None, reason: str | None) -> dict:
    """The evening's scheduler answer: about the current unpublished session's runs, or, when the record covers
    the newest session due, about the run that wrote it (``run.run_id``)."""
    target = evening_target(record, now)
    if target is None:
        return _judge_record_run(record, now, runs, reason)
    session = target["session"]
    first = _instant(target["first_slot_at"])
    started_by = _instant(target["started_by_at"])
    out = _block(EVENING_WORKFLOW, about="session", session=session, since=target["completion_at"],
                 first_slot_at=target["first_slot_at"], started_by_at=target["started_by_at"], on_time_run=None,
                 on_time_finished=False, skipped=[], dispatcher_seen=None)
    if runs is None:
        out["sentence"] = f"The {session} evening's runs cannot be judged: {reason}."
        return out
    since = _instant(target["completion_at"])
    relevant, skipped = [], []
    for r in runs:
        created, title = _created(r), r.get("display_title") or ""
        if r.get("head_branch") != MAIN or created is None or created < since or title == EVENING_REHEARSAL_TITLE:
            continue
        if title.startswith(EVENING_BACKFILL_PREFIX) and title[len(EVENING_BACKFILL_PREFIX):] != session:
            continue                                   # a backfill of another session is that session's
        if skipped_evening_cron(r):
            skipped.append(r)                          # its guard skipped it: not the active UTC slot, or no session
            continue
        cron = evening_cron_session(r)
        if cron is not None and cron != session:
            continue                                   # a cron for another session's evening is that session's
        relevant.append(r)
    out["runs"], out["skipped"] = _summary(relevant), _summary(skipped)
    first_slot = [r for r in relevant if _on_time(r, EVENING_DISPATCH_TITLE, first)]
    # a dispatch in the first slot that ended without its work did not start the evening on time
    on_time = [r for r in first_slot if not _without_work(r)]
    unfinished = [r for r in first_slot if _without_work(r)]
    later_slots = dispatcher_evening_slots(session, _instant(target["limit_at"]))[1:]
    later = [(r, at) for r in relevant if (at := _dispatch_slot(r, later_slots)) is not None and not _without_work(r)]
    window = _window(first)
    ended = (f"; the dispatch in its first slot ended without its work: {_named(unfinished)}" if unfinished else "")
    if not relevant:
        # the night's own alert is raised only while the dispatcher is in use for the evening: with none of its
        # evening starts in the listing, a night GitHub's own late cron has not started yet is every night, and
        # that the dispatcher is not starting evenings is the standing key's to say (scheduler:evening:started_late)
        seen = dispatcher_evening_seen(runs, now)
        out["dispatcher_seen"] = _summary([seen])[0] if seen is not None else None
        guarded = (f" The scheduled runs listed since then started no evening: their guard skips a cron that is "
                   f"not the active UTC slot, or whose nominal date is no exchange session ({_named(skipped)})."
                   if skipped else "")
        deployed = "" if seen is not None else ", once it is deployed,"
        if started_by is not None and now >= started_by:
            sentence = (f"No evening run for {session} is listed on main since it completed "
                        f"({target['completion_at']}): the on-time dispatcher's first start{deployed} is due at "
                        f"{target['first_slot_at']}, and none had been created by {target['started_by_at']}.{guarded}")
            if seen is not None:
                out.update(judgement=NOT_STARTED, alert=True, action=DISPATCH_HINT,
                           key=f"evening:{NOT_STARTED}:{session}",
                           sentence=(f"{sentence} The dispatcher is read as in use: the listing shows a dispatch in "
                                     f"one of its evening slots in the last {DISPATCHER_SEEN_DAYS} days ({WHO}): "
                                     f"{_named([seen])}."))
            else:
                out.update(judgement=NOT_STARTED,
                           sentence=(f"{sentence} The listing shows no dispatch in any of the dispatcher's evening "
                                     f"slots in the last {DISPATCHER_SEEN_DAYS} days, so the dispatcher is not read "
                                     f"as in use and this night raises no alert of its own before its not-published "
                                     f"deadline: until the dispatcher runs, GitHub's own crons start the evening "
                                     f"hours late, which is the standing alert's to say "
                                     f"(scheduler:evening:{STARTED_LATE})."))
        else:
            expected = f", and one is expected by {target['started_by_at']}" if seen is not None else ""
            out.update(judgement=NOT_DUE,
                       sentence=(f"No evening run for {session} is listed yet; the on-time dispatcher's first "
                                 f"start{deployed} is due at {target['first_slot_at']}{expected}.{guarded}"))
        return out
    if _failed(relevant):
        out.update(judgement=FAILED, alert=True, action=RUN_FAILED_HINT, key=f"evening:{FAILED}:{session}",
                   sentence=f"Every evening run for {session} listed on main has ended without publishing it: "
                            f"{_named(relevant)}.")
        return out
    if on_time:
        done = [r for r in on_time if _finished(r)]
        first_run = (done or on_time)[0]
        out.update(judgement=ON_TIME, on_time_run=first_run["id"], on_time_finished=bool(done),
                   sentence=(f"The {session} evening was started on time by a dispatch in the dispatcher's first "
                             f"slot ({WHO}): {_named([first_run])}.{'' if done else NOT_FINISHED_WORDS}"))
        return out
    action = FIRST_UNFINISHED_HINT if unfinished else None
    if later:
        run, at = later[0]
        out.update(judgement=STARTED_LATE, alert=True, action=action or LATER_SLOT_HINT,
                   key=f"scheduler:evening:{STARTED_LATE}",
                   sentence=(f"The {session} evening was started by a dispatch in a later slot of the dispatcher's "
                             f"({at.isoformat()}; {WHO}), not in its first slot's due window ({window}){ended}: "
                             f"{_named([run])}."))
        return out
    out.update(judgement=STARTED_LATE, alert=True, action=action or SCHEDULER_HINT,
               key=f"scheduler:evening:{STARTED_LATE}",
               sentence=(f"The {session} evening was not started by a dispatch "
                         f"{'that did its work ' if unfinished else ''}in any of the dispatcher's slots; its first "
                         f"slot's due window was {window}{ended}, and the runs listed are {_named(relevant)}."))
    return out


def _next_open(record: dict, session) -> datetime | None:
    """The open of the session after ``session``, off the record's own calendar."""
    rows = _sessions(record) or []
    later = [opens for name, _, opens in rows if isinstance(session, str) and name > session]
    return later[0] if later else None


def _judge_record_run(record: dict, now: datetime, runs: list[dict] | None, reason: str | None) -> dict:
    run = _dict(record.get("run"))
    session, run_id = run.get("session"), run.get("run_id")
    since = _instant(_dict(run.get("delivery")).get("completion_at"))
    first = dispatcher_slot(EVENING_WORKFLOW, session)
    out = _block(EVENING_WORKFLOW, about="record_run", session=session, since=_iso(since), run_id=run_id,
                 first_slot_at=_iso(first), on_time_run=None, on_time_finished=False)
    if not isinstance(session, str) or not isinstance(run_id, (str, int)) or isinstance(run_id, bool) \
            or since is None or first is None:
        out["sentence"] = "The record does not name the run that wrote it, so its start cannot be read off the listing."
        return out
    if runs is None:
        out["sentence"] = f"The start of the run that wrote the {session} record cannot be judged: {reason}."
        return out
    listed = [r for r in runs if str(r.get("id")) == str(run_id)]
    if not listed:
        out["sentence"] = f"The run that wrote the {session} record (run {run_id}) is not in the listing since {since.isoformat()}."
        return out
    out["runs"] = _summary(listed)
    window = _window(first)
    if _on_time(listed[0], EVENING_DISPATCH_TITLE, first):
        # it wrote the record this watch read: its work is done, whatever the listing still says of its last steps
        out.update(judgement=ON_TIME, on_time_run=listed[0]["id"], on_time_finished=True,
                   sentence=(f"The run that wrote the {session} record was a dispatch in the dispatcher's first "
                             f"evening slot ({WHO}): {_named(listed)}."))
        return out
    created = _created(listed[0])
    alert = created is not None and now - created < timedelta(hours=LATE_START_ALERT_HOURS)
    at = _dispatch_slot(listed[0], dispatcher_evening_slots(session, _next_open(record, session))[1:])
    # a dispatch in the first slot that ended without its work: the dispatcher did start it there, as judge_evening()
    # says of the same night before it is published
    unfinished = [r for r in runs if r.get("head_branch") == MAIN and _on_time(r, EVENING_DISPATCH_TITLE, first)
                  and _without_work(r)]
    ended = (f"; the dispatch in its first slot ended without its work: {_named(unfinished)}" if unfinished else "")
    if at is not None:
        sentence = (f"The run that wrote the {session} record was a dispatch in a later slot of the dispatcher's "
                    f"({at.isoformat()}; {WHO}), not in its first slot's due window ({window}){ended}: "
                    f"{_named(listed)}.")
    else:
        sentence = (f"The run that wrote the {session} record was not a dispatch in any of the dispatcher's evening "
                    f"slots; its first slot's due window was {window}{ended}: {_named(listed)}.")
    hint = FIRST_UNFINISHED_HINT if unfinished else LATER_SLOT_HINT if at is not None else SCHEDULER_HINT
    out.update(judgement=STARTED_LATE, alert=alert, action=hint if alert else None,
               key=f"scheduler:evening:{STARTED_LATE}" if alert else None, sentence=sentence)
    return out


def judge_morning(record: dict, receipt: dict | None, record_raw: bytes, now: datetime, runs: list[dict] | None,
                  reason: str | None) -> dict:
    """The morning check's scheduler answer on the record's applicable session, from MORNING_ALERT_CT. A scheduled
    run is read through the morning guard's own rules (``_morning_cron_target()``): one the guard skips is no
    morning run, and one it runs for another session is that session's. ``running`` is the run that holds the
    morning's answer (``IN_PROGRESS_GRACE_SECONDS``), ``overdue`` one still queued or running that does not, and
    ``finished`` one that completed with its work, however long ago. A dispatch in the slot that has not finished
    is said to have started on time, and ``on_time_finished`` is False: it clears no standing key until it has
    finished with its work (``clears_of()``)."""
    window = freshness.morning_window(record)
    session = window.get("applicable_session")
    alert_at, collection = morning_alert(session), _instant(window.get("collection_starts_at"))
    cutoff = _instant(window.get("window_cutoff_at"))
    slot = dispatcher_slot(MORNING_WORKFLOW, session)
    out = _block(MORNING_WORKFLOW, about="session", session=session, since=_iso(collection),
                 slot_at=_iso(slot), on_time_run=None, on_time_finished=False, receipt_run=None, running=None,
                 overdue=None, finished=None, skipped=[], replaced=None)
    if window.get("unknown") or alert_at is None or collection is None or slot is None or cutoff is None:
        out["sentence"] = "The record gives no entry window, so its morning runs cannot be judged."
        return out
    if now < alert_at:
        out.update(judgement=NOT_DUE, sentence=f"The {session} morning's runs are judged from {alert_at.isoformat()}.")
        return out
    if runs is None:
        out["sentence"] = f"The {session} morning's runs cannot be judged: {reason}."
        return out
    relevant, skipped, closing, by_guard = [], [], [], set()
    for r in runs:
        created = _created(r)
        if r.get("head_branch") != MAIN or r.get("display_title") == MORNING_REHEARSAL_TITLE or created is None \
                or created < collection:
            continue
        today = created.astimezone(CHICAGO).date().isoformat() == session
        target = _morning_cron_target(r, session, cutoff)
        if target is _SKIPPED or target is _CLOSES:
            if today:
                skipped.append(r)                      # its guard skips it: it makes no morning check
                if target is _CLOSES:
                    closing.append(r)                  # and morning.yml's close job runs for it
            continue
        if target is not None:
            if target != session:
                continue                               # a cron its guard runs for another session is that session's
            by_guard.add(r.get("id"))
        elif not today:
            continue
        relevant.append(r)
    out["runs"], out["skipped"] = _summary(relevant), _summary(skipped)
    bound = (isinstance(receipt, dict) and _dict(receipt.get("publication")).get("data_sha256")
             == hashlib.sha256(record_raw).hexdigest())
    writer = [r for r in relevant if bound and str(r.get("id")) == str(receipt.get("observation_run_id"))]
    if writer:
        out["receipt_run"] = writer[0]["id"]
    wrote = f" The receipt on main was written by run {writer[0]['id']}." if writer else ""
    grace = timedelta(seconds=IN_PROGRESS_GRACE_SECONDS)
    unfinished_runs = sorted((r for r in relevant if r.get("status") in RUNNING_STATUSES), key=_created)
    # a run holds the morning's answer only while it is not yet late: a dispatch, or a cron its guard runs for this
    # session, created less than the grace before this clock, and this clock before the entry cutoff
    holding = [r for r in unfinished_runs if now < cutoff and now - _created(r) < grace
               and (r.get("event") == DISPATCH_EVENT or r.get("id") in by_guard)]
    if holding:
        out["running"] = {name: holding[-1].get(name) for name in ("id", "created_at", "status")}
    elif unfinished_runs:
        out["overdue"] = {name: unfinished_runs[-1].get(name) for name in ("id", "created_at", "status")}
    # one that completed with its work, however long ago: this watch read main before it read the listing, so what
    # that run wrote may have reached main after this watch's copy was taken (the alert says so, and to read main)
    finished = sorted((r for r in relevant if _finished(r)), key=_created)
    if finished:
        out["finished"] = {name: finished[-1].get(name) for name in ("id", "created_at", "conclusion")}

    def stuck(r):                                      # still queued or running when the entry window closed
        return r.get("status") in RUNNING_STATUSES and now >= cutoff

    in_slot = [r for r in relevant if _on_time(r, MORNING_DISPATCH_TITLE, slot)]
    # a dispatch in the slot that ended without its work, or had not finished by the entry cutoff, did not start
    # the check on time
    on_time = [r for r in in_slot if not _without_work(r) and not stuck(r)]
    unfinished = [r for r in in_slot if _without_work(r)]
    late = [r for r in in_slot if stuck(r)]
    end = slot + timedelta(minutes=ds.DUE_MINUTES)
    if not relevant:
        guarded = (f" The scheduled runs listed there made no morning check: their guard skips a cron that is not "
                   f"the active pair, is not this session's or was created at or after the entry cutoff "
                   f"({_named(skipped)})." if skipped else "")
        guarded += (f" {CLOSE_WORDS} ({_named(closing)})." if closing else "")
        out.update(judgement=NOT_STARTED,
                   sentence=(f"No morning run for {session} is listed on main from the collection window's start "
                             f"({collection.isoformat()}) by this watch's clock; the on-time dispatcher, once it is "
                             f"deployed, starts it at {slot.isoformat()}.{guarded}"))
        return out
    if all(_without_work(r) or stuck(r) for r in relevant):
        how = ("ended without its work" if _failed(relevant) else
               f"ended without its work or had not finished when the entry window closed ({cutoff.isoformat()})")
        out.update(judgement=FAILED, sentence=f"Every morning run for {session} listed on main {how}: "
                                               f"{_named(relevant)}.{wrote}")
        return out
    if on_time:
        # one that has not finished is said to have started on time, and clears no standing key until it has
        done = [r for r in on_time if _finished(r)]
        first_run = (done or on_time)[0]
        # the receipt on main is another run's, written after the entry window: it replaced what the run in the
        # slot wrote, and the file answers no longer say what that check found (``morning()`` says so, no alert)
        generated = _instant(receipt.get("generated_at")) if bound else None
        if done and writer and generated is not None and generated > cutoff \
                and _created(writer[0]) > _created(first_run):       # a later run: created after the one in the slot
            out["replaced"] = {"run": {name: first_run.get(name) for name in ("id", "created_at", "conclusion")},
                               "by": {name: writer[0].get(name) for name in ("id", "created_at")}}
            wrote += (f" That receipt was generated at {receipt['generated_at']}, after the entry window closed "
                      f"({cutoff.isoformat()}): it replaced what the run in the slot wrote.")
        out.update(judgement=ON_TIME, on_time_run=first_run["id"], on_time_finished=bool(done),
                   sentence=f"The {session} morning check was started on time by a dispatch in its slot ({WHO}): "
                            f"{_named([first_run])}.{'' if done else NOT_FINISHED_WORDS}{wrote}")
        return out
    alert = now - alert_at < timedelta(hours=MORNING_ALERT_HOURS)
    ended = (f"; the dispatch in its slot ended without its work: {_named(unfinished)}" if unfinished else "")
    ended += (f"; the dispatch in its slot had not finished when the entry window closed ({cutoff.isoformat()}): "
              f"{_named(late)}" if late else "")
    hint = MORNING_UNFINISHED_HINT if unfinished else MORNING_STUCK_HINT if late else SCHEDULER_HINT
    out.update(judgement=STARTED_LATE, alert=alert, action=hint if alert else None,
               key=f"scheduler:morning:{STARTED_LATE}" if alert else None,
               sentence=(f"The {session} morning check was not started by a dispatch "
                         f"{'that did its work ' if unfinished or late else ''}in its slot's due window "
                         f"({slot.isoformat()} to {end.isoformat()}){ended}: the runs listed are "
                         f"{_named(relevant)}.{wrote}"))
    return out


def previous_watch_slot(now: datetime) -> datetime | None:
    """The latest of the dispatcher's watch slots whose due window (``Slot.end``) has closed by ``now``; None when
    there is none in ``WATCH_LOOKBACK_DAYS``, or the calendar cannot say."""
    days = {(now - timedelta(days=back)).astimezone(zone).date()
            for back in range(WATCH_LOOKBACK_DAYS + 1) for zone in (ds.ET, ds.CT)}
    found = []
    try:
        for day in days:
            found += [s.at for s in ds.slots_on(day) if s.workflow == WATCH_WORKFLOW and s.end <= now]
    except ValueError:
        return None
    return max(found) if found else None


_UNSET = object()


def judge_watch(now: datetime, runs: list[dict] | None, reason: str | None, previous=_UNSET) -> dict:
    """Whether a dispatch started this watch at its own previous slot and the run did its work: said after the
    fact. A dispatched watch that ended failed or cancelled did not finish, and is not a start."""
    previous = previous_watch_slot(now) if previous is _UNSET else previous
    out = _block(WATCH_WORKFLOW, about="slot", slot_at=_iso(previous), on_time_run=None, on_time_finished=False)
    if previous is None:
        out.update(judgement=NOT_DUE, sentence="The dispatcher has no earlier watch slot to judge.")
        return out
    if runs is None:
        out["sentence"] = f"The watch's previous slot ({previous.isoformat()}) cannot be judged: {reason}."
        return out
    try:
        end = ds.slot_end(WATCH_WORKFLOW, previous)
    except ValueError:
        end = previous + timedelta(minutes=ds.DUE_MINUTES)
    # a dispatch the slot's last tick made is stamped by GitHub when it accepts it: one created less than
    # STAMP_ALLOWANCE_SECONDS after the due window ended is still this slot's, and is said so
    stamped_by = end + timedelta(seconds=STAMP_ALLOWANCE_SECONDS)
    in_window = [r for r in runs if r.get("head_branch") == MAIN and _created(r) is not None
                 and previous <= _created(r) < stamped_by]
    out["runs"] = _summary(in_window)
    dispatched = [r for r in in_window if _on_time(r, WATCH_DISPATCH_TITLE, previous, stamped_by)]
    on_time = sorted((r for r in dispatched if not _without_work(r)), key=_created)
    if on_time:
        done = [r for r in on_time if _finished(r)]
        first_run = (done or on_time)[0]
        late = _created(first_run) >= end
        stamped = (f" GitHub stamped it at or after the slot's due window ended "
                   f"({end.astimezone(previous.tzinfo).isoformat()}), less than {STAMP_ALLOWANCE_SECONDS} seconds "
                   "after: a dispatch made at the slot's last tick." if late else "")
        out.update(judgement=ON_TIME, on_time_run=first_run["id"], on_time_finished=bool(done),
                   sentence=f"The watch's previous slot ({previous.isoformat()}) was started by a dispatch in it "
                            f"({WHO}): {_named([first_run])}.{stamped}{'' if done else NOT_FINISHED_WORDS}")
        return out
    if dispatched:
        sentence = (f"The watch dispatched in its slot at {previous.isoformat()} did not finish: {_named(dispatched)}; "
                    "a later watch says so after the fact.")
    else:
        sentence = (f"No watch was dispatched in its slot at {previous.isoformat()} (due until "
                    f"{end.astimezone(previous.tzinfo).isoformat()}); a later watch says so after the fact.")
    out.update(judgement=NOT_STARTED, alert=True, action=SCHEDULER_HINT, key=f"scheduler:watch:{NOT_STARTED}",
               sentence=sentence)
    return out


def _listing(github, workflow: str, since: datetime | None) -> tuple[list[dict] | None, str | None, bool]:
    """(the runs, why there are none, whether GitHub was asked). Nothing the listing raises leaves here: a refused,
    cut or garbled answer, or a fault in the transport, is that workflow's answer unknown with its reason."""
    if since is None:
        return None, "the record gives no instant to list the runs from", False
    if github is None:
        return None, NO_TOKEN, False
    try:
        return github.runs(workflow, since), None, True
    except ds.HTTPFailure as exc:
        return None, f"the run listing answered HTTP {exc.status}", True
    except ds.Incomplete:
        return None, "the run listing could not be read whole", True
    except Exception as exc:                           # any other fault of the transport: named by its type alone
        return None, f"the run listing could not be read ({type(exc).__name__})", True


def _listing_answer(github, calls: list[dict]) -> dict:
    """The run listing's own answer: ``unreadable`` (an alert, standing) when a token was given and a listing it
    asked for failed; ``read`` when every one asked was read; ``unknown`` with no token; ``not_asked`` when the
    record gave no instant to ask from."""
    asked = [c for c in calls if c["asked"]]
    failed = [c for c in asked if not c["read"]]
    out = {"judgement": UNKNOWN, "listing": UNKNOWN, "reason": NO_TOKEN, "calls": calls, "sentence": None,
           "alert": False, "action": None, "key": None}
    if github is None:
        out["sentence"] = f"The Actions run listing was not read: {NO_TOKEN}."
        return out
    if failed:
        named = "; ".join(f"{c['workflow']}: {c['reason']}" for c in failed)
        out.update(judgement=UNREADABLE, listing=LISTING_FAILED, reason=named, alert=True, action=LISTING_HINT,
                   key=f"scheduler:listing:{UNREADABLE}",
                   sentence=(f"The Actions run listing could not be read for {len(failed)} of the {len(asked)} "
                             f"workflows the watch asked about ({named}): their scheduler answers are unknown."))
        return out
    if asked:
        out.update(judgement=LISTING_READ, listing=LISTING_READ, reason=None,
                   sentence=f"The Actions run listing was read for {', '.join(c['workflow'] for c in asked)}.")
        return out
    why = "; ".join(sorted({c["reason"] for c in calls if c["reason"]})) or "nothing was due to be asked"
    out.update(judgement=LISTING_NOT_ASKED, listing=LISTING_NOT_ASKED, reason=why,
               sentence=f"The Actions run listing was not asked: {why}.")
    return out


def scheduler(record: dict, receipt: dict | None, record_raw: bytes, now: datetime, github=None) -> dict:
    """The three scheduler answers and the listing's own. ``github`` is a ``tools/dispatch_schedule.GitHub`` (or
    a double); without one every answer that needs the listing is ``unknown`` and nothing is asked."""
    calls: list[dict] = []

    def listing(workflow, since):
        runs, why, asked = _listing(github, workflow, since)
        calls.append({"workflow": workflow, "asked": asked, "read": runs is not None, "reason": why})
        return runs, why

    first = judge_evening(record, now, *listing(EVENING_WORKFLOW, evening_since(record, now)))
    window = freshness.morning_window(record)
    alert_at = morning_alert(window.get("applicable_session"))
    if alert_at is not None and now >= alert_at:
        runs, why = listing(MORNING_WORKFLOW, _instant(window.get("collection_starts_at")))
    else:
        runs, why = None, None
    second = judge_morning(record, receipt, record_raw, now, runs, why)
    previous = previous_watch_slot(now)
    runs, why = listing(WATCH_WORKFLOW, previous) if previous is not None else (None, None)
    third = judge_watch(now, runs, why, previous)
    answer = _listing_answer(github, calls)
    return {"listing": answer["listing"], "reason": answer["reason"], "listing_answer": answer,
            "evening": first, "morning": second, "watch": third}


# ------------------------------------------------------------------- watch ---
def _alert(key: str, sentence: str, action: str | None, detail: str | None = None) -> dict:
    family, rest = key.split(":", 1)
    if family == "scheduler":
        name, word = rest.split(":", 1)
        subject = SUBJECTS[(f"scheduler:{name}", word)]
        scope = None
    elif family == "record":
        word, scope = rest.split(":", 1)
        subject = UNKNOWN_SUBJECT if word == UNKNOWN else UNREADABLE_SUBJECT
    else:
        word, scope = rest.split(":", 1)
        subject = SUBJECTS[(family, word)].format(scope=scope)
    return {"key": key, "subject": subject, "sentence": sentence, "action": action, "detail": detail,
            "standing": family == "scheduler", "scope": scope}


def canonical_key(key: str, record_sha256: str | None) -> str:
    """``key`` as the ledger reads it (``KEY_PATTERN``): a session's scope in the ISO form ``date.isoformat()``
    writes, or, when the record names its session in no form a date can be read from, the record's SHA-256. A key
    that already reads is itself."""
    if KEY_PATTERN.fullmatch(key):
        return key
    family, _, rest = key.partition(":")
    word, _, scope = rest.partition(":")
    if family not in ("evening", "morning", "handoff"):
        return key
    try:
        scope = date.fromisoformat(scope).isoformat()
    except ValueError:
        scope = record_sha256 or scope
    return f"{family}:{word}:{scope}"


def alerts_of(result: dict) -> list[dict]:
    """Every alert the result carries, once per key, each key the one the ledger reads, in a fixed order: the ones
    about a session or a record first (evening, record, morning, handoff: each needs a look that day), then the
    standing scheduler keys (mailed weekly while they stand). A digest's subject names the first (``digest()``)."""
    out, seen = [], set()

    def add(block, detail=None):
        if block.get("alert") and block.get("key"):
            block["key"] = canonical_key(block["key"], result.get("record_sha256"))
            if block["key"] not in seen:
                seen.add(block["key"])
                out.append(_alert(block["key"], block["sentence"], block.get("action"), detail))
    sched = result.get("scheduler") or {}
    add(result["evening"])
    if result["evening"].get("judgement") == UNKNOWN and result.get("record_sha256"):
        # a record that cannot answer the evening question is said once per bytes: it is never green unsaid
        add({"alert": True, "key": f"record:{UNKNOWN}:{result['record_sha256']}", "action": UNKNOWN_HINT,
             "sentence": f"The record on main cannot say whether its next session is published: "
                         f"{result['evening'].get('state_sentence')}"})
    add(sched.get("evening") or {})
    start_block = result.get("start") or {}
    record_run = sched.get("evening") or {}
    if not (record_run.get("about") == "record_run" and record_run.get("judgement") in (ON_TIME, STARTED_LATE)):
        add(start_block)                               # the listing, when it read the same run, answers instead
    morning_sched = sched.get("morning") or {}
    detail = morning_sched.get("sentence") if morning_sched.get("judgement") in (NOT_STARTED, FAILED, STARTED_LATE) \
        else None
    add(result["morning"], detail)
    add(morning_sched)
    add(result.get("handoff") or {})
    add(sched.get("watch") or {})
    add(sched.get("listing_answer") or {})
    return [a for a in out if not a["standing"]] + [a for a in out if a["standing"]]


#: The standing keys and what clears each: the block that judges its condition answering that it does not hold.
STANDING_KEYS = ("scheduler:evening:started_late", "scheduler:morning:started_late", "scheduler:watch:not_started",
                 f"scheduler:listing:{UNREADABLE}")


def clears_of(result: dict, ledger: dict | None = None, now: datetime | None = None) -> list[str]:
    """The standing keys whose condition this result judged and found not holding, and no alert of it raises: a
    later return of one of them is a new condition, mailed at once. A scheduler block's on-time start clears its
    key only once that run has finished with its work (``on_time_finished``): a slot dispatch still queued or
    running is said to have started on time, and clears nothing until it has. The listing's condition clears only
    after ``LISTING_CLEAR_HOURS`` with no listing failure the ledger recorded."""
    sched = result.get("scheduler") or {}
    evening_sched = sched.get("evening") or {}

    def started(block: dict) -> bool:
        return block.get("judgement") == ON_TIME and block.get("on_time_finished") is True
    out = set()
    if started(evening_sched) or (
            evening_sched.get("judgement") in (UNKNOWN, NOT_DUE) and (result.get("start") or {}).get("judgement") == ON_TIME):
        out.add("scheduler:evening:started_late")
    if started(sched.get("morning") or {}):
        out.add("scheduler:morning:started_late")
    if started(sched.get("watch") or {}):
        out.add("scheduler:watch:not_started")
    last = (ledger or {}).get("failed_at", {}).get(LISTING_KEY)
    if sched.get("listing") == LISTING_READ and (
            last is None or now is None or now - last >= timedelta(hours=LISTING_CLEAR_HOURS)):
        out.add(LISTING_KEY)
    return sorted(out - {a["key"] for a in result.get("alerts") or []})


def watch(docs: Path, now: datetime, github=None, ledger: dict | None = None) -> dict:
    """Every answer for the files under ``docs`` at ``now`` (an aware instant); ``github`` reads the run listing, and
    ``ledger`` (``read_ledger()``) is what earlier runs recorded, read for the listing's debounce."""
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("the watch needs its clock as an instant with an offset")
    record_raw = read_bytes(docs / DATA_FILE, MAX_RECORD_BYTES)
    record = decode(record_raw, DATA_FILE)
    receipt, receipt_problem = None, None
    try:
        receipt = decode(read_bytes(docs / MORNING_FILE, MAX_MORNING_BYTES), MORNING_FILE)
    except Unreadable as exc:
        receipt_problem = str(exc)
    orders_raw = _optional(docs / ORDERS_FILE, orders.MAX_BYTES)
    orders_morning_raw = _optional(docs / ORDERS_MORNING_FILE, orders.MAX_BYTES)
    sched = scheduler(record, receipt, record_raw, now, github)
    updates = debounce(sched["listing_answer"], ledger, now)
    next_session = freshness.expected(record).get("next_session")
    on_time_start = (sched["evening"].get("about") == "session" and sched["evening"].get("session") == next_session
                     and sched["evening"].get("on_time_run") is not None)
    first = evening(record, now, on_time_start=on_time_start)
    second = morning(record, record_raw, receipt, receipt_problem, now, orders_raw=orders_raw,
                     orders_morning_raw=orders_morning_raw, running=sched["morning"].get("running"),
                     overdue=sched["morning"].get("overdue"),
                     finished=sched["morning"].get("finished"), replaced=sched["morning"].get("replaced"))
    third = start(record, now)
    fourth = handoff(docs, record, record_raw)
    result = {"version": VERSION, "clock": now.astimezone(timezone.utc).isoformat(),
              "record_sha256": hashlib.sha256(record_raw).hexdigest(),
              "evening": first, "morning": second, "start": third, "handoff": fourth, "scheduler": sched}
    result["alerts"] = alerts_of(result)
    result["alert"] = bool(result["alerts"])
    result["clears"] = clears_of(result, ledger, now)
    result["ledger_updates"] = updates
    # the judgement decides the code, whatever is mailed: a record that cannot answer is 2 whatever else it flags
    result["exit_code"] = (EXIT_UNKNOWN if first["judgement"] == UNKNOWN else EXIT_ALERT if result["alert"]
                           else EXIT_OK)
    return result


def lines(result: dict) -> list[str]:
    """The result as the run log prints it."""
    first, second = result["evening"], result["morning"]
    out = [f"Service watch at {result['clock']}.",
           f"Evening: {first['judgement']} ({first['state']}). {first['sentence']}"]
    if first["action"]:
        out.append(f"  {first['action']}")
    out.append(f"Morning: {second['judgement']}. {second['sentence']}")
    if second["action"]:
        out.append(f"  {second['action']}")
    third = result.get("start") or {}
    if third:
        out.append(f"Start: {third['judgement']}. {third['sentence']}")
    fourth = result.get("handoff") or {}
    if fourth:
        out.append(f"Handoff: {fourth['judgement']}. {fourth['sentence']}")
    sched = result.get("scheduler") or {}
    for name in ("evening", "morning", "watch"):
        block = sched.get(name)
        if block:
            out.append(f"Scheduler {name}: {block['judgement']}. {block['sentence']}")
    answer = sched.get("listing_answer")
    if answer:
        out.append(f"Scheduler listing: {answer['judgement']}. {answer['sentence']}")
    for entry in result.get("alerts") or []:
        out.append(f"Alert {entry['key']}: {entry['subject']}")
    out.append("Alert." if result["alert"] else "Nothing to flag.")
    return out


SUBJECT_PREFIX = "SpicyStock watch: "
LEDGER_SENTENCE = (f"With its ledger the watch mails a key once, again only after {REPEAT_DAYS} days while it stands, "
                   "and at once when a standing condition returns after clearing (the run listing's, "
                   f"{LISTING_RETURNS}).")


def _paragraphs(alert: dict) -> list[str]:
    return [alert["sentence"], alert["action"], alert.get("detail"), f"Alert key: {alert['key']}."]


def _html(paragraphs) -> str:
    return "".join(f"<p>{html.escape(text)}</p>" for text in paragraphs if text)


def body(alert: dict, clock: str) -> str:
    """One alert's message on its own: its sentence, action and key, then the watch's clock and the ledger rule."""
    return _html(_paragraphs(alert) + [f"Watch clock: {clock}. {LATE_ITSELF}", LEDGER_SENTENCE])


def digest(alerts: list[dict], clock: str) -> tuple[str, str]:
    """The one message a run sends for its new alerts: (subject, HTML body). One alert is its own message; several
    are one message with a part per alert, each under its own subject, and the message's subject names the first
    alert that is about a session or a record when there is one, else the first standing one: a weekly repeat
    never hides the alert that needs a look that day behind "and N more"."""
    if len(alerts) == 1:
        return alerts[0]["subject"], body(alerts[0], clock)
    lead = next((a for a in alerts if not a.get("standing")), alerts[0])
    first = lead["subject"].removeprefix(SUBJECT_PREFIX)
    subject = f"{SUBJECT_PREFIX}{len(alerts)} alerts: {first}, and {len(alerts) - 1} more"
    parts = "".join(f"<h3>{html.escape(a['subject'])}</h3>{_html(_paragraphs(a))}" for a in alerts)
    return subject, parts + _html([f"Watch clock: {clock}. {LATE_ITSELF}", LEDGER_SENTENCE])


def messages(result: dict) -> list[dict]:
    """(key, subject, HTML body) for each alert the result carries, as each would read on its own; a run sends
    them as one message (``digest()``)."""
    return [{"key": a["key"], "subject": a["subject"], "body": body(a, result["clock"])} for a in result["alerts"]]


# ------------------------------------------------------------------ ledger ---
#: What the ledger holds, each a map of key to instant: when a key was mailed, when its condition last cleared,
#: and, for a debounced key (``DEBOUNCED``), when the run of consecutive failures it is about began and when it
#: last failed.
LEDGER_PARTS = ("sent", "cleared", "failing_since", "failed_at")
#: ... and, a map of key to a whole number: how many watch runs in a row a debounced key's condition has held.
LEDGER_COUNTS = ("failures",)


def _empty_ledger(note: str | None = None) -> dict:
    out: dict = {part: {} for part in LEDGER_PARTS + LEDGER_COUNTS}
    out["notes"] = [note] if note else []
    return out


def _shown(key) -> str:
    """A ledger entry's key as the run's own words name it: quoted, ASCII, and cut short."""
    text = json.dumps(key, ensure_ascii=True)
    return text if len(text) <= 80 else text[:77] + '..."'


def read_ledger(path: Path | None, now: datetime) -> dict:
    """``{"sent", "cleared", "failing_since", "failed_at"}``, each a map of key to instant, ``failures``, a map of
    key to a count of runs, and ``notes``: what of the ledger was not read, in the run's own words. Empty -- so
    every alert mails again, and the listing's count starts over -- when there is no ledger, or it is not a
    regular file this watch wrote: too large, not JSON, another version or shape. An entry whose key is not one
    this watch writes, whose instant it cannot read or is after ``now``, or whose count is not a whole number of
    one or more, is dropped alone and named; the rest of the ledger is read."""
    if path is None:
        return _empty_ledger()
    try:
        if path.is_symlink():
            return _empty_ledger("The ledger is a link, not a file this watch wrote: it was not read, and every "
                                 "alert mails again.")
        if not path.exists():
            return _empty_ledger()
        if not path.is_file():
            return _empty_ledger("The ledger is not a regular file: it was not read, and every alert mails again.")
        size = path.stat().st_size
        if size > MAX_LEDGER_BYTES:
            return _empty_ledger(f"The ledger is {size} bytes, over the {MAX_LEDGER_BYTES} this watch reads: it was "
                                 "not read, and every alert mails again.")
        value = json.loads(path.read_bytes().decode("utf-8"))
    except (OSError, UnicodeDecodeError, ValueError, RecursionError) as exc:
        return _empty_ledger(f"The ledger could not be read ({type(exc).__name__}): every alert mails again.")
    if not isinstance(value, dict) or set(value) != {"version", *LEDGER_PARTS, *LEDGER_COUNTS} \
            or type(value["version"]) is not int or value["version"] != LEDGER_VERSION \
            or not all(isinstance(value[part], dict) for part in LEDGER_PARTS + LEDGER_COUNTS):
        return _empty_ledger("The ledger is not of the version and shape this watch writes: it was not read, and "
                             "every alert mails again.")
    out = _empty_ledger()
    for part in LEDGER_PARTS:
        for key, at in value[part].items():
            when = _instant(at)
            why = ("its key is not one this watch writes" if not KEY_PATTERN.fullmatch(key)
                   else "its instant cannot be read" if when is None
                   else "it is dated after this watch's clock" if when > now else None)
            if why is not None:
                out["notes"].append(f"The ledger's {part} entry {_shown(key)} was dropped: {why}. The rest of the "
                                    "ledger was read.")
                continue
            out[part][key] = when
    for part in LEDGER_COUNTS:
        for key, count in value[part].items():
            why = ("its key is not one this watch writes" if not KEY_PATTERN.fullmatch(key)
                   else "its count cannot be read" if type(count) is not int or count < 1 else None)
            if why is not None:
                out["notes"].append(f"The ledger's {part} entry {_shown(key)} was dropped: {why}. The rest of the "
                                    "ledger was read.")
                continue
            out[part][key] = count
    return out


def write_ledger(path: Path, ledger: dict, now: datetime) -> list[str]:
    """The keys, their instants and the debounced key's count alone, written whole or not at all: a key mailed
    more than ``REPEAT_DAYS`` ago is dropped, a clear is kept only beside the key it cleared, a debounced key's
    last failure only while it can still hold back its clear (``LISTING_CLEAR_HOURS``). When its run of failures
    began and how many runs it counts are never dropped by age: the first run that reads the listing forgets them
    (``debounce()``). A key the reader would refuse (``KEY_PATTERN``) is never written: it is returned instead, so
    the run can name it."""
    refused = sorted({key for part in LEDGER_PARTS + LEDGER_COUNTS for key in ledger.get(part, {})
                      if not (isinstance(key, str) and KEY_PATTERN.fullmatch(key))}, key=str)

    def kept(part, keep):
        return {key: at for key, at in ledger.get(part, {}).items() if key not in refused and keep(key, at)}
    sent = kept("sent", lambda key, at: now - at < timedelta(days=REPEAT_DAYS))
    parts = {"sent": sent,
             "cleared": kept("cleared", lambda key, at: key in sent),
             "failing_since": kept("failing_since", lambda key, at: True),
             "failed_at": kept("failed_at", lambda key, at: now - at < timedelta(hours=LISTING_CLEAR_HOURS))}
    payload = {"version": LEDGER_VERSION,
               **{part: {key: at.astimezone(timezone.utc).isoformat() for key, at in sorted(entries.items())}
                  for part, entries in parts.items()},
               **{part: dict(sorted(kept(part, lambda key, count: True).items())) for part in LEDGER_COUNTS}}
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(payload, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temporary, path)
    return refused


def _wait(seconds: float) -> None:
    clock.sleep(seconds)


def repeat_of(key: str, ledger: dict, now: datetime) -> datetime | None:
    """When ``key`` was mailed, if it is a repeat to drop: mailed within ``REPEAT_DAYS`` and its condition not
    cleared since."""
    before, cleared = ledger["sent"].get(key), ledger["cleared"].get(key)
    if before is None or now - before >= timedelta(days=REPEAT_DAYS) or (cleared is not None and cleared > before):
        return None
    return before


# --------------------------------------------------------------- debounce ---
def debounce(answer: dict, ledger: dict | None, now: datetime) -> dict:
    """Hold back the listing's alert until it has failed on ``LISTING_FAILURES_IN_A_ROW`` watch runs in a row,
    counted in the ledger (``failures``). Changes ``answer`` (the listing's own block) and returns what the ledger
    must record: ``{"failing_since": {key: instant or None}, "failed_at": {key: instant}, "failures": {key: count
    or None}}``, ISO instants, None to forget. The first run that reads the listing forgets the count and when it
    began; nothing else does. With no ledger there is no run before this one to count, and a failure is raised at
    once; with an empty one the count starts at this run."""
    updates: dict = {"failing_since": {}, "failed_at": {}, "failures": {}}
    if answer.get("listing") == LISTING_FAILED:
        updates["failed_at"][LISTING_KEY] = now.isoformat()
        if ledger is None:
            return updates
        since = ledger["failing_since"].get(LISTING_KEY)
        # a run of failures the ledger dates but does not count (its count was dropped) is one run at least
        before = ledger.get("failures", {}).get(LISTING_KEY) or (1 if since is not None else 0)
        count = before + 1
        updates["failures"][LISTING_KEY] = count
        if since is None:
            since = now
            updates["failing_since"][LISTING_KEY] = now.isoformat()
        if count < LISTING_FAILURES_IN_A_ROW:
            which = "the first watch run" if count == 1 else f"watch run {count}"
            answer.update(alert=False, action=None, key=None, held=True,
                          sentence=answer["sentence"] + (
                              f" It is {which} in a row whose listing failed: it is raised only when "
                              f"{LISTING_FAILURES_IN_A_ROW} runs in a row fail, and nothing is mailed for it now."))
        else:
            answer["sentence"] += (f" Every watch run's listing has failed since {since.isoformat()}: {count} runs "
                                   "in a row.")
    elif answer.get("listing") == LISTING_READ and ledger is not None and (
            LISTING_KEY in ledger["failing_since"] or LISTING_KEY in ledger.get("failures", {})):
        updates["failing_since"][LISTING_KEY] = None
        updates["failures"][LISTING_KEY] = None
    return updates


def _apply(held: dict, updates: dict | None) -> bool:
    """Record the debounce's updates in the held ledger; whether anything changed."""
    changed = False
    for part in ("failing_since", "failed_at"):
        for key, at in ((updates or {}).get(part) or {}).items():
            if at is None:
                changed |= held[part].pop(key, None) is not None
            else:
                when = _instant(at)
                changed |= held[part].get(key) != when
                held[part][key] = when
    for part in LEDGER_COUNTS:
        for key, count in ((updates or {}).get(part) or {}).items():
            if count is None:
                changed |= held.setdefault(part, {}).pop(key, None) is not None
            else:
                changed |= held.setdefault(part, {}).get(key) != count
                held[part][key] = count
    return changed


def _record(path: Path | None, held: dict, now: datetime, outcome: dict, changed: bool) -> None:
    """Write the held ledger when this run changed it; a write that fails is the outcome's ``ledger_error``."""
    if not changed or path is None:
        return
    try:
        outcome["refused_keys"] = write_ledger(path, held, now)
        outcome["ledger_written"] = True
    except OSError as exc:
        outcome["ledger_error"] = type(exc).__name__


def _clear(held: dict, cleared, alerting: set, now: datetime, outcome: dict) -> bool:
    changed = False
    for key in cleared:
        if key not in alerting and key in held["sent"] and not (
                key in held["cleared"] and held["cleared"][key] > held["sent"][key]):
            held["cleared"][key] = now
            outcome["cleared"].append(key)
            changed = True
    return changed


def _outcome(held: dict, asked: bool = True) -> dict:
    return {"mailed": [], "dropped": [], "together": [], "failed": [], "cleared": [], "attempts": 0,
            "ledger_written": False, "ledger_error": None, "refused_keys": [],
            "notes": list(held.get("notes") or []), "asked": asked}


def send(alerts: list[dict], now: datetime, ledger: Path | None, clock: str | None = None,
         cleared: list[str] | tuple = (), held: dict | None = None, updates: dict | None = None) -> dict:
    """Mail every alert whose key is not a repeat (``repeat_of()``) in ONE message through the evening's transport,
    trying a refused send once more after ``MAIL_RETRY_SECONDS``; remember the keys only once the message was
    accepted, record the instant each of ``cleared`` cleared and the debounce's ``updates``, and write the ledger
    only when any of it changed it. ``held`` is the ledger already read for this run (else it is read here).
    The standing scheduler keys are mailed together: when one of them is mailed (its first mail, its weekly
    repeat or its return), every other standing key this run still raises is repeated in the same message and
    stamped with it (``together``), so the keys that say one fact keep one weekly day."""
    clock = clock or now.astimezone(timezone.utc).isoformat()
    held = read_ledger(ledger, now) if held is None else held
    outcome = _outcome(held)
    repeats = {alert["key"]: before for alert in alerts
               if (before := repeat_of(alert["key"], held, now)) is not None}
    if any(alert.get("standing") and alert["key"] not in repeats for alert in alerts):
        for alert in alerts:
            if alert.get("standing") and alert["key"] in repeats:
                before = repeats.pop(alert["key"])
                outcome["together"].append({"key": alert["key"],
                                            "mailed_at": before.astimezone(timezone.utc).isoformat()})
    new = [alert for alert in alerts if alert["key"] not in repeats]
    outcome["dropped"] = [{"key": key, "mailed_at": before.astimezone(timezone.utc).isoformat()}
                          for key, before in repeats.items()]
    if new:
        from src import report  # the one send path; imported only when a message is owed
        subject, text = digest(new, clock)
        error = None
        for attempt in range(2):
            outcome["attempts"] += 1
            try:
                report.deliver(subject, text)
                error = None
                break
            except Exception as exc:                   # a refused or failed send is tried once more, then not remembered
                error = type(exc).__name__
                if attempt == 0:
                    _wait(MAIL_RETRY_SECONDS)
        if error is not None:
            outcome["failed"] = [{"key": alert["key"], "error": error} for alert in new]
        else:
            for alert in new:
                held["sent"][alert["key"]] = now
                held["cleared"].pop(alert["key"], None)
                outcome["mailed"].append(alert["key"])
    changed = _clear(held, cleared, {alert["key"] for alert in alerts}, now, outcome)
    changed = _apply(held, updates) or changed
    # a ledger the reader refused (an entry, or the whole of it) is written back as it was read
    _record(ledger, held, now, outcome, bool(outcome["mailed"]) or changed or bool(outcome["notes"]))
    return outcome


def remember(ledger: Path | None, held: dict, now: datetime, cleared, alerts: list[dict],
             updates: dict | None) -> dict:
    """A run without ``--mail``: nothing is mailed, and the clears and the debounce's updates are recorded all the
    same, since they are about the conditions and not about a message."""
    outcome = _outcome(held, asked=False)
    changed = _clear(held, cleared, {alert["key"] for alert in alerts}, now, outcome)
    changed = _apply(held, updates) or changed
    _record(ledger, held, now, outcome, changed or bool(outcome["notes"]))
    return outcome


def outcome_lines(outcome: dict) -> list[str]:
    out = list(outcome.get("notes") or [])
    if outcome["mailed"]:
        out.append(f"Mailed one message for {', '.join(outcome['mailed'])}"
                   f"{' (after a refused first try)' if outcome['attempts'] > 1 else ''}.")
    if outcome["mailed"]:
        out += [f"Mailed again with it: {d['key']} was mailed at {d['mailed_at']}, and the standing scheduler keys "
                "are mailed together." for d in outcome.get("together") or []]
    out += [f"Not mailed again: {d['key']} was mailed at {d['mailed_at']}." for d in outcome["dropped"]]
    if outcome["failed"]:
        keys = ", ".join(f["key"] for f in outcome["failed"])
        out.append(f"Mail failed twice for {keys} ({outcome['failed'][0]['error']}); it is not remembered, so the "
                   "next run mails it. This run did not finish.")
    out += [f"Cleared: {key}; its next return is mailed "
            f"{'when ' + LISTING_RETURNS.removeprefix('once ') if key in DEBOUNCED else 'at once'}."
            for key in outcome["cleared"]]
    out += [f"Not written to the ledger: {_shown(key)} is not a key it reads; the next run mails it again."
            for key in outcome.get("refused_keys") or []]
    if outcome["ledger_error"]:
        out.append(f"The ledger could not be written ({outcome['ledger_error']}): the next run mails these again. "
                   "This run did not finish.")
    if outcome.get("asked", True):
        sent = len(outcome["mailed"])
        out.append(f"Mailed {sent} alert{'' if sent == 1 else 's'}.")
    return out


def _mail_word(outcome: dict | None) -> str:
    if outcome is None:
        return "not_asked"
    for word in ("failed", "mailed", "dropped"):
        if outcome[word]:
            return word
    return "none"


def _ledger_word(outcome: dict | None) -> str | None:
    if outcome is None:
        return None
    return "failed" if outcome.get("ledger_error") else "written" if outcome.get("ledger_written") else None


def github_report(env, printed: list[str], alerts: list[dict], outcome: dict | None, code: int,
                  mailed: bool | None = None) -> None:
    """In a workflow: the lines and the mail outcome in the job summary (``$GITHUB_STEP_SUMMARY``), and in
    ``$GITHUB_OUTPUT`` the exit code, the alerts' keys, the mail outcome, ``ledger=written`` when the ledger
    changed or ``ledger=failed`` when it could not be written, and, as the last line, ``finished=true`` --
    unless a message it owed was refused twice or the ledger it changed could not be written. ``mailed`` says
    whether ``--mail`` was asked for (by default: whether there is an outcome)."""
    env = env or {}
    mailed = outcome is not None if mailed is None else mailed
    summary = env.get("GITHUB_STEP_SUMMARY")
    if summary:
        text = printed + (outcome_lines(outcome) if outcome is not None else [])
        if not mailed:
            text.append("No mail was asked for.")
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write("## Service watch\n\n```\n" + "\n".join(t.replace("`", "'") for t in text) + "\n```\n")
    target = env.get("GITHUB_OUTPUT")
    if target:
        with open(target, "a", encoding="utf-8") as handle:
            handle.write(f"exit_code={code}\nalerts={','.join(alert['key'] for alert in alerts)}\n"
                         f"mail={_mail_word(outcome if mailed else None)}\n")
            word = _ledger_word(outcome)
            if word is not None:
                handle.write(f"ledger={word}\n")
            if code != EXIT_UNFINISHED:
                handle.write("finished=true\n")


def github_from(env) -> ds.GitHub | None:
    """The run listing's client, when the environment carries a token; else None and the scheduler is unknown."""
    token = ((env or {}).get(ds.TOKEN_ENV) or "").strip()
    return ds.GitHub(token) if token else None


def main(argv: list[str] | None = None, env=None) -> int:
    env = os.environ if env is None else env
    parser = argparse.ArgumentParser(description="Is the evening publication late or missing, did the morning check "
                                                 "land, are the handoff files bound, and did the scheduler run?")
    parser.add_argument("--docs", type=Path, default=ROOT / "docs")
    parser.add_argument("--now", help="the clock to judge by, ISO-8601 with an offset (default: this machine's clock)")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    parser.add_argument("--mail", action="store_true", help="mail the run's new alerts, as one message, through the "
                                                            "evening's transport")
    parser.add_argument("--ledger", type=Path, default=None,
                        help="the sent-alert ledger: a key it holds is not mailed again for REPEAT_DAYS unless it "
                             "cleared in between")
    args = parser.parse_args(argv)
    now = _instant(args.now) if args.now else datetime.now(timezone.utc)
    if now is None:
        print("--now is not an instant with an offset", file=sys.stderr)
        return EXIT_UNKNOWN
    held = read_ledger(args.ledger, now) if args.ledger is not None else None
    try:
        result = watch(args.docs, now, github_from(env), ledger=held)
    except Unreadable as exc:
        printed = [f"Service watch: {exc}."]
        print(printed[0], file=sys.stderr)
        # the state in which the site itself can show no record: a person should hear of it, once per bytes
        alert = _alert(f"record:unreadable:{record_key(args.docs / DATA_FILE)}",
                       f"The record on main could not be read: {exc}.", None)
        outcome, code = None, EXIT_UNKNOWN
        if args.mail:
            outcome = send([alert], now, args.ledger, held=held)
            print("\n".join(outcome_lines(outcome)), file=sys.stderr)
            code = EXIT_UNFINISHED if outcome["failed"] or outcome["ledger_error"] else EXIT_UNKNOWN
        github_report(env, printed, [alert], outcome, code, mailed=args.mail)
        return code
    printed = lines(result)
    print(json.dumps(result, indent=1, sort_keys=True) if args.json else "\n".join(printed))
    outcome, code = None, result["exit_code"]
    if args.mail:
        outcome = send(result["alerts"], now, args.ledger, result["clock"], cleared=result["clears"], held=held,
                       updates=result["ledger_updates"])
    elif held is not None:
        outcome = remember(args.ledger, held, now, result["clears"], result["alerts"], result["ledger_updates"])
    if outcome is not None:
        if any(outcome[name] for name in ("mailed", "dropped", "failed", "cleared", "refused_keys", "notes")) \
                or outcome["ledger_error"]:
            print("\n".join(outcome_lines(outcome)), file=sys.stderr)
        if outcome["failed"] or outcome["ledger_error"]:
            # a message refused twice, or a ledger the run changed and could not write: the next run mails again
            code = EXIT_UNFINISHED
    github_report(env, printed, result["alerts"], outcome, code, mailed=args.mail)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
