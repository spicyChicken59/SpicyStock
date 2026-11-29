# The agent feed

SpicyStock decides nothing and places no order. The agent feed is one
evening publication's model output for an outside agent to read: every
candidate the record carries, whatever the market light, with its last 60
sessions of daily bars, the universe the run selected from and what changed
in it, and the breadth figures the record computes differently from what an
earlier night published. Every row is derived from the record's bytes; a
row's bars are the record's own series where it carries one and the evening
run's own fetched frames otherwise (see Bars). Its `mode` is `orders.json`'s
own when that file is bound to the same record, and `paper` otherwise: only
the go-live gate can make `orders.json` live, and the feed adds no order of
its own.

| file | what it is |
|---|---|
| `docs/agent/latest.json` | the newest publication's manifest, byte for byte: the one stable address |
| `docs/agent/index.json` | the archive: every retained session, its manifest's SHA-256, the session's total bytes (its manifest and every file the manifest names), the `data.json` it is bound to, its `published_at` and the version it was written under; and `pending_removal`, the sessions retention let go whose directories it could not yet remove |
| `docs/agent/sessions/<session>/manifest.json` | that session's manifest |
| `docs/agent/sessions/<session>/feed.json` | the night and one row per candidate |
| `docs/agent/sessions/<session>/bars.json` | the last `BARS_SESSIONS` (60) sessions of bars per candidate, on one date axis |
| `docs/agent/sessions/<session>/universe.json` | the symbols the run selected from |

The evening run writes them (`src/agent_feed.py`,
`pipeline.publish_agent_feed()`) after the execution handoff and after the
record's final write, so the manifest binds that night's `orders.json` and
the record's installed bytes. The served site is
`https://spicychicken59.github.io/SpicyStock/agent/latest.json`. Their schema
is `docs/operations/agent-feed-schema.json` (JSON Schema, draft 2020-12),
served as JSON at the manifest's `urls.schema`
(`https://spicychicken59.github.io/SpicyStock/operations/agent-feed-schema.json`,
its own `$id`); this guide is at `urls.guide`. Every property of a row, of
its levels, of the night and of a manifest carries a `description` there. A
manifest is the root, `feed.json` is `#/$defs/feed`, `bars.json`
`#/$defs/bars`, `universe.json` `#/$defs/universe` and `index.json`
`#/$defs/index`. The repository checks its own files with
`src/schema_check.py` (`python -m src.agent_feed --docs docs --check`).

## Before reading a row

1. **Start at `latest.json`.** It names `feed.json`, `bars.json` and
   `universe.json` under `files`, each with its `bytes` and `sha256`, and
   under `source` the SHA-256 of the `data.json`, `reader.json`,
   `picks.json` and `orders.json` it belongs to. `reader_sha256` is `null`
   where there is no `reader.json`; `picks_sha256` is `null` where there is
   no `picks.json` and on a dry run (which writes none, so the one beside it
   is an earlier night's); `orders_sha256` is `null` where no `orders.json`
   bound to this record exists (none at all, one that cannot be read, or one
   bound to another record). Fetch each file and hold its SHA-256 to the
   manifest. A mismatch means a newer publication may have landed while you
   fetched (Pages serves the files one by one): fetch `latest.json` again and
   start over, once. After a second mismatch the files the site serves do not
   agree with each other: treat the feed as not current, read nothing from it
   and say so. `orders_morning_sha256_at_write` is `orders-morning.json` as it
   stood when the feed was written; the morning check replaces that file
   afterwards, so it is not held to the committed one.
2. **A 404 at `latest.json` means tonight's feed was not installed.** An
   install that fails removes a `latest.json` bound to another record rather
   than leave it to read as tonight's. `index.json` and the sessions it names
   are then earlier publications, each bound to its own `data.json`; none of
   them is tonight's, and `index.json`'s `latest` names the newest of those,
   not tonight. Read nothing as current until `latest.json` is back.
3. **Hold the seal.** A manifest carries `content_sha256`: the SHA-256 of the
   bytes Python's `json.dumps(value, sort_keys=True, separators=(",", ":"),
   ensure_ascii=False)` writes for it without that field, UTF-8 encoded. A
   whole-number float is written as Python writes it (`25.0`), so recompute
   with that call or run the check above.
4. **Read `status`.** `derived` names three files, or two where `bars.json`
   was left out over its bound (the manifest's `omitted` says so; it is the
   only file ever left out). `unavailable` names none and says in `reason`
   why this publication's feed could not be derived; the canonical record is
   unaffected. As with a 404, read nothing as current: an unavailable
   `latest.json` is in no session directory, `index.json`'s `latest` and the
   session it names are an earlier publication, and that session can carry
   tonight's own date, bound to a record the site no longer serves (the same
   session published again, its feed not derived). Only `source.data_sha256`
   tells them apart.
5. **Read the version.** The schema names one `version`. A merge that moves
   it leaves the files on `main` as the earlier code wrote them until the next
   evening rewrites them, and a rollback leaves files a later version wrote.
   A `latest.json` of another whole-number version keeps its own version's
   meaning and is held to its binding to `data.json` alone; an `index.json`
   of another version is held to its shape alone (its sessions, each with a
   manifest hash), never to this schema or to this code's bounds. Do not read
   either with this schema. `index.json` records the version each archived
   session was written under.
6. **Judge freshness with your own clock.** The files carry no clock. Apply
   the manifest's `freshness.rule` to `freshness.expected`: the next session
   after this record, its completion instant, the evening service's two slot
   instants and the recovery limit. The rule is worded in the manifest's own
   field names (`freshness.expected`, `source.data_sha256`, and `feed.json`'s
   `night.entry_window`), not the brief's.

A dry run (`source.dry_run`) writes the feed into that run's working tree and
its artifact, bound to the record it wrote; it is never committed. The
artifact also keeps the `orders.json`, `orders-morning.json` and
`positions-template.json` the manifest binds, so the binding can be checked
from it.

## What a row says

`feed.json`'s `candidates` holds three lists in the record's own order:
`reaction` (every burst the scans found, by rank), `setting_up` (every listed
anticipation setup) and `also_quiet` (the near-miss coils the record measured
and did not list). Every candidate is a row whatever the light: on a RED
night every reaction row stops at the market gate and still carries its
levels. Each row carries:

- **`ticket`**: true only where the record published a model ticket for it
  (a reaction row the record's `trades` name with its plan; a setting-up row
  whose recorded plan is eligible, carries an order action and the
  allocation admitted). That is the record's publication, **not permission
  to enter**: only `orders.json` and `orders-morning.json` say whether a
  ticket may be entered. Every other row is research only. `levels_role`
  says the same in one word (`ticket` or `research`).
- **`orders`** (ticket rows only): `orders.json`'s own `status` and
  `reasons` for this ticket and its `ticket_id`, copied when `orders.json` is
  bound to this record, with the night's verdict beside them:
  `night_trade_allowed` and `night_reasons` (its night-scope reason codes);
  `not_bound` where no `orders.json` bound to this record exists;
  `not_listed` where it is bound and lists no ticket for the row (with the
  night's verdict too). A row's `status` is its ticket's own check: a night
  `orders.json` does not allow cancels every ticket, whatever its status
  (`orders.entry_decisions()`). `night.orders` copies that file's SHA-256,
  `version`, `mode`, `trade_allowed` and `reasons`, or says `not_bound` and
  why. **`night.orders.earlier_version`** is that `version` where
  `orders.json` was written under an earlier version of the handoff than the
  code that wrote the feed (`orders.earlier_version()`), else `null`. Where
  it is not `null` the handoff cancels every ticket of that file
  (`orders_earlier_version`), whatever `status` a row copies from it.
- **`levels`**: the record's own plan (`source: record`), else, for a reaction
  row with no recorded plan, the record's own plan rule over the row's own
  bar at the archived model account (`source: derived`, `brief.derived_plan()`),
  else an also-quiet coil's measured trigger and stop (`source: record_row`).
  Where none can be given, `levels_unavailable` names why (the archived plan
  rules are not this code's, the rule could not be run on the row). A derived
  level is reference arithmetic and never an order, and carries no `shares`
  and no `cost`: the record sized no position for the name. A ticket row's
  levels repeat its plan's prices and share count, each a number; the order's
  type, time in force, one-triggers-the-other protective stop and validity
  window are in `orders.json` alone. Where the bound `orders.json` ticket
  names another trigger, limit, stop or share count, the evening writes no
  feed that says both: that night's feed is `unavailable` and says why. No
  row carries a share count its plan does not. `plan_rule_eligible` is the plan rule's own answer over its stop
  and limit, never a ticket and never a permission; `sell_half` is the plan's
  level measured from its `planned_entry`, where the handoff measures the
  same rule from the fill.
- **`funnel`**: the stage and label the record's own funnel gave the row
  (the record's top-level `funnel`), copied, never re-derived; an also-quiet
  coil has none. `no_ticket_reason` is that label, and `no_ticket_detail` the
  record's own sentence where a budget cut or the plan gives one.
- **`bar`**, **`route`**, **`grade_mechanical`**, **`score`**, **`grade`**,
  **`checklist`** (the eight checks as marks: the letter, then `+` for an A+
  pass, nothing for a pass, `~` partial, `x` fail, `?` not measured),
  **`admission`** (three fields of the row's own discovery-admission block:
  `basis`, `admitted`, and `reason` only where it differs from the sentence
  `candidates.admission_words` states once for that basis; a row from before
  the rule carries no block and reads `admitted` with no basis and no
  reason), **`reader`** (the chart reader's recorded state), **`event`** (the
  name read against the record's manual registry of known events: the plan's
  own state, else, for a row with no plan to carry one, the archived registry
  read for the name; `null` means the record archives no registry or it
  could not be read for the name: not checked, never clear). **`blocked:
  false` (`not_in_registry`) means only that the name is not on that manual
  list, never that the name is clear**: the registry is a short hand-kept
  list of known events, not a news feed. `night.event_registry` states it
  once for every row: the registry's `coverage` word, the day it was
  `reviewed_on`, its own `coverage_note`, and under `not_in_registry` the
  record's own sentence for such a name (live news and other corporate
  events have not been cleared). A name's SEC flags, earnings estimate and
  cross-check are in its `name_checks`, and can be flagged beside `blocked:
  false`.
- **`eligible`**, **`passes_coil_checks`** (setting-up and also-quiet rows):
  the watchlist row's own two flags, neither of them the plan's.
  `passes_coil_checks` says every coil check passed; `eligible` says the
  coil's stop is close enough to its trigger (`risk_pct` within the
  watchlist's limit). `levels.plan_rule_eligible` is the plan rule's answer.
  The three can disagree on one row, and none of them is a ticket: `ticket`
  is.
- **`name_checks`**: the row each of the record's per-name check blocks
  (`run.sec_flags`, `run.earnings`, `run.cross_check`, and a top-level
  `candidate_checks` where a record carries one) files for this name, joined
  by stage and ticker and copied as recorded. `null` for a block means it
  carries no row for this name: **not checked, never clear**. A row whose
  `name_checks` is `null` has no row in any block. A row is named
  `not_carried` where it carries a property name the secret scan reads as a
  credential's, or where the candidate row would pass its byte bound.
- **`evidence_id`**, **`plan_sha256`**: the record's evidence identity for the
  row and its plan. The feed never names a source-frame evidence object.
- **`bars`**: `n`, `first`, `last` and `source` of the row's entry in
  `bars.json`, or `missing` with the reason (`no_frame`, `not_at_session`,
  or `bars_file_over_its_bound` where `bars.json` itself was left out).
- **`links`**: `page`, the page's route for the name (it shows whatever
  record is live when it is opened, not this session's); `reader_chart`, the
  exact image the chart reader was sent, where the record names one and the
  evidence archive holds it; `bars`, a JSON pointer into this session's
  `bars.json`, present only where the row has an entry there.

### Every row and level field

One table, in the schema's own words (`docs/operations/agent-feed-schema.json`
carries each as the property's `description`). *rows* says which lists' rows
carry the field: a setting-up and an also-quiet row share one shape.

| field | rows | meaning |
|---|---|---|
| `ticker` | all | the symbol |
| `name` | all | the company's name, where the record carries it |
| `rank` | all | the row's place in its own list, in the record's order |
| `funnel` | all | where the record's funnel stopped the name |
| `ticket` | all | true only where the record published a ticket for the name. Never a permission: `orders` and the morning file decide whether it may be entered |
| `levels` | all | the prices the row's plan names; null where there is no plan to read |
| `levels_role` | all | `ticket` where `ticket` is true; `research` otherwise: reference arithmetic, and SpicyStock offers no order for it |
| `levels_unavailable` | all | why `levels` is null |
| `no_ticket_reason` | all | why the row is not a ticket: the funnel stage's own label |
| `no_ticket_detail` | all | the record's own sentence for it, where a plan or a budget cut gives one |
| `event` | all | the name read against the record's manual registry of known events (`night.event_registry`): `status`, `blocked`, and for a blocked name its reason and whether its review is overdue. `blocked: false` (`not_in_registry`) means only that the name is not on that list, never that the name is clear. Null: not read |
| `name_checks` | all | the name's own row in each of the night's check blocks (SEC flags, earnings, cross-check, candidate checks), verbatim; a block that carries no row for the name is null there, which is never clear |
| `evidence_id` | all | the record's evidence identity for the setup |
| `plan_sha256` | all | the digest of the recorded plan, where the record sealed one |
| `bars` | all | what bars.json carries for the name |
| `links` | all | the page route, the bars pointer and the reader's chart |
| `kind` | reaction | always `burst` |
| `kind` | setting_up, also_quiet | always `anticipation` |
| `route` | reaction | the scan that discovered the name: `burst` (the 4% scan), `dollar` (the dollar scan) or `both` |
| `flags` | reaction | the universe's warning flags for the name (a health-care or biotech name, a foreign issuer); a warning, never a refusal |
| `vetoes` | reaction | the checklist's vetoes: any one keeps the name out of the trade band |
| `bar` | reaction | the signal session's bar and its scan measurements, as the record's row carries them |
| `grade_mechanical` | reaction | the checklist's own grade, before the chart reader |
| `score` | reaction | the checklist's score behind that grade |
| `grade` | reaction | the final grade: the mechanical grade, or the lower one an accepted chart review gave. The reader only ever lowers a grade |
| `checklist` | reaction | the checklist's letters, each marked as `candidates.checklist_marks` says |
| `admission` | reaction | the discovery admission: `basis` (the route's basis), `admitted` (whether the name may be planned) and its `reason` where it differs from the basis's own words in `candidates.admission_words` |
| `reader` | reaction | the chart reader's recorded state for the name, without its sentences: `state` (the record's reader_coverage word), `selected` (whether the review budget chose the name), `purpose` (`opportunity`: account-feasible; `research`: read for the record only), `blockers` (why the selection held the name back), and for a name it read `source`, `grade`, `score` and `chart_seen` (whether the reply was made with the chart) |
| `orders` | all | what the orders.json bound to this record says of the ticket; present only on a ticket row |
| `setups` | setting_up, also_quiet | the setting-up patterns the watchlist matched |
| `measured` | setting_up, also_quiet | the watchlist's measurements of the coil, as the record's row carries them |
| `box` | setting_up, also_quiet | the coil's box: its high, low, sessions and dates |
| `risk_pct` | setting_up, also_quiet | how far the coil's trigger is above its stop, in percent of the stop |
| `passes_coil_checks` | setting_up, also_quiet | the watchlist's own verdict on the coil's shape (the record's `admitted`): every coil check passed. An also-quiet row is false here and names what failed in `reasons_failed` |
| `eligible` | setting_up, also_quiet | the watchlist row's own flag (the record's `eligible`): `risk_pct` is within the watchlist's limit, so the coil's stop is close enough to its trigger. It is not the plan's verdict (`levels.plan_rule_eligible`) and not a ticket: a row can read `eligible: true` beside a refused plan, and an also-quiet row can read it beside `passes_coil_checks: false` |
| `reasons_failed` | setting_up, also_quiet | the coil checks the name failed |
| `levels.source` | all | `record`, `derived` or `record_row`: whose arithmetic the levels are |
| `levels.trigger` | all | the buy stop: the price the plan enters at or above |
| `levels.limit` | all | the limit of the stop-limit entry: the highest fill the plan permits. Absent or null where the plan rule found none |
| `levels.stop` | all | the protective stop |
| `levels.stop_basis` | all | which of the plan rule's stop candidates the stop is |
| `levels.day2_line` | all | a burst's outer extension line (the close plus the plan's day-2 percentage): an open above it skips the entry. Never an order's limit |
| `levels.skip_if_open_below` | all | a burst's skip-under line: an open under it skips the entry |
| `levels.gap_check_above` | all | a setting-up plan's gap line: an open above it asks for a catalyst check |
| `levels.planned_entry` | all | the plan's indicative entry price, the basis of its own exit levels; never over the limit |
| `levels.sell_half` | all | the plan's sell-half level, measured from `planned_entry`. The handoff (orders.json) measures the same rule from the fill, so its price for a filled ticket can differ |
| `levels.risk_per_share_at_limit` | all | the limit less the stop |
| `levels.shares` | all | the share count the record's own plan sized. Present on `record` levels of a plan the rule did not refuse; never on `derived` levels |
| `levels.cost` | all | that share count at the limit. Present where `shares` is; never on `derived` levels |
| `levels.plan_rule_eligible` | all | the plan rule's own answer over its stop and limit (plan.eligible). Not a ticket and not a permission: the regime, the grade, the reader, the admission, the event registry and the allocation are separate gates (`funnel.stage`), and `ticket` says whether the record published one |
| `levels.refusal` | all | the plan rule's own reason where it refused the plan |
| `levels.withheld` | all | why a burst's ticket was withheld by the plan rule (no stop inside the stop line at any limit); its limit and stop are then absent |

Beside the rows: `read_first` and `limits` are this code's own words on how to
read the file and what it does not establish; `field_map` says where each of
`brief.json`'s fields is in the feed; `mode_basis` says where `mode` was read
from; `night.session_state` is the record's word for the session it measured
(`open`, or `closed` on a closed night); `night.entry_window` is the window
the tickets apply in, all six fields or `null`; `bars.json`'s `axis_note`
says how a ticker's rows sit on the shared date axis; the manifest's
`hash_rule` says how every hash is computed and its `urls` where each file
is served.

Rows are slim. `brief.json` carries each check's measured values, the
reader's sentences and the full level set for the admitted and reviewed
names, and `data.json` carries every row whole.

## Bars

`bars.json` has one shared date `axis` (the dates most tickers share) and per
ticker `n` and `rows`, each `[o, h, l, c, v]` (`columns`), rounded to four
decimals as the record rounds a series. A ticker's rows are the last `n`
dates of `axis`, oldest first, unless it carries its own `dates` (a new
listing, a gap). `source` is `record_series` (the record's own archived
series), `run_frames` (the evening run's fetched frame) or
`retained_source_frame` (read offline from the evidence archive). A ticker
with no bars is in `missing` with its reason, never an empty list. Over its
bound, `bars.json` is left out and the manifest's `omitted` says so;
`feed.json` still ships.

What holds them: the publication gate holds every `record_series` entry to
the record's own series. An entry from the run's frames is the evening's own
fetch, which `data.json` does not carry; `--check` holds it to the row's
retained source frame where one is in `docs/evidence`, and nothing committed
holds it otherwise. The gate holds every entry's row count and that every
candidate is named once.

## The universe and its changes

`universe.json` lists the symbols the run selected from (`status:
retained`), held to the record's `run.universe.identity`: the first 16 hex
characters of the SHA-256 of the sorted symbols joined by newlines. An
offline build has none (`membership_not_supplied`), and a membership that is
not the record's is said so (`membership_identity_mismatch`). `feed.json`'s
`universe.changes` is the set difference against the newest earlier session
in the archive that holds (Retention, below) and whose `universe.json` carries
symbols, among the sessions tonight's retention keeps:

| `status` | meaning |
|---|---|
| `compared` | `added` and `removed` are against `against.session`, the session before this one |
| `compared_across_gap` | the same, against an earlier session: the difference spans more than one night |
| `compared_previous_session_unknown` | the same, where the record names no previous session, so whether `against.session` is the one before this is not known |
| `no_previous_feed` | the archive holds no earlier session (the first night) |
| `previous_membership_not_retained` | earlier sessions are archived, none with a readable membership |
| `previous_sessions_not_read` | earlier sessions are archived and none was read as the base: each does not hold, or another version wrote it, so its membership was not read (it may carry one); the sentence says how many |
| `not_comparable` | the two selections are different kinds of universe (a seed or explicit list against the directory), or one is a kind this code does not compare |
| `membership_not_supplied` | this feed was built without the run's membership |
| `membership_identity_mismatch` | the membership supplied was not the record's own |

A difference says nothing of why a name entered or left.

## Breadth revisions

`breadth_revisions` copies the record's `scorecard_reading.breadth_revisions`:
the sessions whose `up4`, `down4` and `ratio_10d` this record computes
differently from the figures that session's own first publication carried,
newest first. `differ` is read again, uncapped, from the record's own
`published` map against its breadth history (`differ_complete` true), or is
the record's own capped list where that reading does not give the record's
count. `not_compared` counts the sessions first published before their
figures were retained. Whether a revision would have changed a night's light
is not computed.

## Retention

The archive keeps at most 30 sessions (`SESSIONS_MAX`) and 96 MiB
(`ARCHIVE_MAX_BYTES`); past either, the oldest session gives way first, and
tonight's never. A session's bytes are its manifest and the files that
manifest names: a stray file in its directory counts nothing against the cap
(the gate names it). A later publication of a session the archive holds replaces
that session's four files, and its manifest's `supersedes` names the manifest
it replaced whatever record it is bound to; only the same bytes written again
name what the earlier manifest named. git keeps every earlier file.

Each derived night reads every session's directory again and names what it
finds in the run log. It removes a session only when retention lets it go,
never because a check failed:

- **A session that holds** gets its index entry from its own directory, never
  copied from the stored index, so a wrong stored entry heals. Holding is
  strict (`session_entry()`): the manifest's own seal holds, it was written
  under this code's version, it is of kind `manifest` and status `derived`
  and names the session, it names `feed.json` and `universe.json` once each
  and `bars.json` once (or under `omitted`), and each named file has the bytes
  and SHA-256 the manifest names and itself names the manifest's session and
  `data.json`.
- **A session that does not hold** stays on disk untouched and stays in the
  index under its stored entry. The gate names it until a person acts
  (restore its files from git, or remove its directory and its entry). It is
  never the base of a universe comparison, and it still counts against both
  caps and gives way to retention like any other. A session directory that is
  a link counts no bytes: what it points at is not the archive's. Restoring a
  session newer than the one tonight's universe changes were compared
  against (`universe.changes.against.session`) makes it the base the gate
  derives, so the gate then names the universe block until the next evening
  rewrites the feed; removing the directory and its entry does not.
- **A session another version wrote** (its manifest's `version` is not the
  one this code writes) keeps its stored entry and is never judged by this
  code's bounds or shape rules: the gate holds only that its manifest is the
  one its entry names. Its `universe.json` is not read, so it is never the
  base of a universe comparison.
- **A removal retention decided and could not finish** (the directory could
  not be removed) is recorded: the session leaves the index's `sessions` and
  is named under `pending_removal`, and the next derived night removes the
  directory and clears the name. The gate names the directory until then.
- **A session directory the index does not own** (a hand-deleted entry) is
  admitted again where it holds, for retention to keep or let go. Where it
  does not hold it is left on disk as it is, and the gate names it. One named
  under `pending_removal` is never admitted again.
- **Tonight's own session** is read the same way, so `supersedes` names the
  manifest that was on disk (the stored entry's, only where the directory
  does not hold).

Only session-named directories under `sessions/` are the feed's to admit or
let go; anything else there is named by the gate. The run log states the
archive against both caps every night (`archive N of 30 sessions, X of
100663296 bytes`) and names the sessions that gave way. It warns only when the
byte cap took a session the session cap would have kept, naming that session
and the archive's bytes against the cap; a full count of sessions, its oldest
giving way each night, is the archive's steady state and does not warn.

An `index.json` the code cannot read is set aside beside itself as
`index.json.unreadable-<the first 12 hex of its SHA-256>` (never over a file
of that name holding other bytes), and the index is rebuilt from the session
manifests on disk and written, on an unavailable night too (none is written
where no session directory on disk has a manifest, and the run log says so). A rebuilt index
keeps every session directory that has a manifest: one that holds, under the
entry its directory gives; one that does not hold, or that another version
wrote, under its entry in the set-aside file where that file parses and the
entry is one this code can write again, else under its manifest's hash alone.
So such a session stays under retention's count and the gate names it as not
holding, never as a stray; the same is done when `index.json` is absent. The
set-aside file is evidence, not a fault: `latest.json`'s `index_set_aside`
names it, and the gate accepts it while `index.json` reads, so long as its
name is the first 12 hex of its own bytes' SHA-256. The gate holds that list
to the set-aside files on disk, exactly. Read the file, and remove it when it
has told you what it can: `latest.json` goes on naming it until the next
evening rewrites the manifest, so the gate names the difference until then
(the rest of the site is still built and verified). A staging directory an
install that did not finish left is removed before the evening's next one.

`python -m src.agent_feed --docs docs` builds offline, from committed files,
the feed of a record whose session the archive does not hold. It writes that
session's files and its index entry and leaves every other entry and
directory exactly as stored: an offline build reads no entry again, and
admits, evicts and removes nothing, and its printed sentence says so. It never
replaces a session the archive holds (the evening wrote that one with the
run's membership and frames, which committed files cannot give again). It
refuses an archive whose index it cannot read, one with session directories
and no index, and a session that would make another give way (the evening
does each of those); a refusal writes nothing.

## What the gate holds

The publication gate (`tools/publish_dashboard.py`, `agent_feed.check()`)
holds, with the standard library alone, exactly this:

- **The binding.** `latest.json` to the committed `data.json`, `reader.json`,
  `picks.json` and `orders.json`; its seal and its canonical encoding;
  tonight's files to the manifest's bytes and SHA-256, and each to the
  schema.
- **The manifest's copies of the record.** `session`, `expected_session`,
  `applicable_session`, `published_at`, `run_id` and `rules_version`; the
  instants and policy under `freshness.expected` (and which of them are
  unknown), derived again from the record; `counts`, to the feed's rows and
  to the record's universe size.
- **The night.** `night.light` to the record's regime verdict;
  `night.entry_window` to the record's timing block; the account's numbers;
  the funnel's regime; the event registry's coverage word and review date;
  `night.orders` and `mode` to the committed `orders.json`
  (`earlier_version` among them).
- **Every row.** The three lists to the record's candidates, in order; which
  rows are tickets; `levels_role`; a ticket row's `orders` statuses; the
  funnel stage; the check rows; the reader chart's link; the bars link and
  summary.
- **A reaction row's** `grade`, `grade_mechanical`, `score` and `bar`.
- **Levels.** The `trigger`, `limit`, `stop` and `shares` of every row whose
  record carries a plan, to that plan; an also-quiet row's levels, whole; that
  a row with no recorded plan carries derived levels with no `shares` and no
  `cost`, or none; that a ticket row names those four as numbers
  (`ticket_levels` in the schema), and that they are the bound `orders.json`
  ticket's own entry stop, limit, protective stop and share count where that
  file was written under the current handoff version.
- **The universe, the breadth revisions and the bars.** `universe.json` to
  the record's `run.universe` and its symbols to the record's identity; the
  universe changes, derived again over the archive; the breadth revisions;
  every record-series bar, every entry's row count, and that every candidate
  is named once.
- **The archive.** Every archived session's manifest to its index entry and
  every file a manifest names to its bytes and SHA-256 (a session another
  version wrote, to its entry's manifest hash alone); `index.json`'s own
  fields (`as_of` its newest session, `latest` the session `latest.json`
  names, `sessions_max` and `bytes_max` the archive's bounds, no pending
  removal of a session it still holds); `latest.json`'s `index_set_aside` to
  the set-aside files on disk; and every path under `docs/agent` that is
  neither `latest.json`, `index.json` nor an indexed session's manifest or
  named file is named, as is any link.

It does not hold a derived row's own prices (the plan rule needs the
repository's dependencies), a row's other level fields, its `event`,
`reader`, `admission`, `checklist`, `route`, `flags` or `vetoes`, a
setting-up row's measurements, or any sentence:
`python -m src.agent_feed --docs docs --check` re-derives `feed.json` byte for
byte and holds all of them. Nothing is compared against this code's own
words, so a merge that rewords a sentence does not turn the gate red; a merge
that moves one of the archive's bounds is named until the next derived
evening rewrites `index.json`.

A problem in an archived session other than tonight's is named and stops
none of tonight's checks: tonight's files are still held to the manifest and
to the record, and the publisher still asks Pages for `latest.json`,
`index.json`, the schema, this guide and tonight's session files. A failed
install removes a `latest.json` bound to another record; the archive it
leaves is still held to its index. With no `index.json` that reads, the
sessions are the directories the evening would rebuild the index from, and
one that does not hold is named as not holding.

A feed problem never stops the rest of the site. The publisher prints the
problem, still requests the Pages build and verifies every other public file,
then fails the run naming the feed (`The agent feed does not match the
committed publication: ...`); the feed's own files are not verified that run,
unless every problem is in an archived session other than tonight's.
When Pages has not served every file by the deadline, the run's error names
the files found stale at their latest check and, apart from them, any the
deadline came before, which were never checked; a feed problem is named
after both.

## What the feed does not establish

- It re-decides nothing and adds no gate: every stage, grade, admission,
  reader state and breadth revision is copied from the record.
- No price is a live quote: the bars are one provider's daily bars as the
  evening run read them.
- A row's `event` clears nothing: `blocked: false` means the name is not on
  the record's manual registry of known events (`night.event_registry`). Live
  news and other corporate events have not been cleared for any row.
- `ticket` is not permission to enter. `mode` is `orders.json`'s own when
  that file is bound to the same record and is `paper` otherwise; only the
  go-live gate can make `orders.json` live. The feed adds no order field; the
  owner decides and places every order.
- The model record establishes no edge, and nothing in this feed is evidence
  of one.
