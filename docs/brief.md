# SpicyStock daily brief: measured Tue 1 Dec 2026, plans for Wed 2 Dec 2026

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate RED: size multiplier 0.0; 0 published model tickets for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "Stand aside."

## 1. Identity and binding

- Measured session: 2026-12-01 (open); plans are for **2026-12-02**, entry window 2026-12-02T09:30:00-05:00 to 2026-12-02T10:00:00-05:00 (America/New_York), full session closes 2026-12-02T16:00:00-05:00.
- Published 2026-12-01T23:20:47.299524+00:00 (run 46768727780, evening); rules version `aef306d5749b`.
- Canonical record `data.json`: 10,935,274 bytes, SHA-256 `e806f1db07aae0ffabdda1fd7dedd3763f5182764a27ccae9317c6180be1827d`.
- `picks.json`: 28,615 bytes, SHA-256 `7f232ab84aca7c3438f70c8110325660b3a40a339fb12f30d502883089b146b0`.
- This file renders `brief.json` (182,196 bytes, SHA-256 `bd662c66dceb72fb6d6a2df8b342323689e23ef490ce28b3196eac3792b31e78`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/46768727780.

## 2. Service state

- Run status: **ok**; problems: none; mail delivered.
- Delivery: Published 6:20 PM ET on Tue 1 Dec, 125.8 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Wed 2 Dec, 9:30 AM ET). (slot `after_primary`, 125.8 minutes after completion).
- Next publication (`service.expected`): the next session is 2026-12-02; it completes at 2026-12-02T16:15:00-05:00; primary slot 2026-12-02T18:16:00-05:00; retry slot 2026-12-02T20:16:00-05:00; recovery limit 2026-12-03T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2026-12-02; entry window 2026-12-02T09:30:00-05:00 to 2026-12-02T10:00:00-05:00; the morning collection starts at 2026-12-02T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-12-01T23:20:47.299524+00:00; 4,740 of 4,752 intended stocks ready (acceptance `degraded`); 3,529 measured, 12 stale.
- Stale tolerance: `tolerated` (12 stale against a limit of 47). Stale: BGM, CUB, DSGR, GSIW, LEGO, MAYS, MDRR, PFX, PHOE, PSNL, TOVX, UTSI.
- Seed: None of the 12 stale stocks is on the seed alone; each is in the directory this run selected from.
- Follow-up: The 2026-11-30 publication's 9 stocks without a 2026-11-30 bar, read again from this run's split-adjusted fetch: 9 now carry a 2026-11-30 bar (9 with zero volume); 5 would not have been listed; 4 fall under the $3 session-close policy. A late bar is the bar the provider served at this run's check; it never becomes a signal, plan or ticket.
- Minute bars: No plan's first day needed its minute bars tonight; minute bars are retained for 5 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-12-01T23:20:47.299524+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 2 of 2 reads accepted, verdict `complete`. Chart reader cost: 2 calls for 2 names, 2 replies; 17,270 input tokens (9,150 uncached, 4,060 written to the cache, 4,060 read from it) and 1,185 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 0 feasible, 2 requested of 12; selected: DSGX (research_ranked), BNC (research_rotating).
- Admission: 694 reaction candidates, 263 admitted to the trade band and the chart reads (246 by the 4% scan, 17 by the dollar scan on a range-expansion, higher-volume day); 431 came through the dollar scan alone without one and are research only. Of the 62 mechanical A-band names without a veto, 14 are admitted and 48 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `not_applicable`): Earnings: no ticket to check.
- Candidate checks (flags only) for 28 of 28 names: 4 listed setups, 2 reviewed bursts, 12 discovery-admitted A+/A bursts, 10 also-quiet coils. SEC merger, tender or deal filings flagged for 7 (BWIN, ARKO, SRZN and 4 more); a material 8-K item for 2 (ROL, SARO); earnings reported after the signal, estimated in or near the hold window, or overdue for 1 (BNC); the iex bar differs past the cross-check tolerance (a flag, no block) for 25 (PCG, FDS, BWIN and 22 more). Unknown, and unknown is never clear: the earnings date of 6. A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a RED market: 694 reaction candidates discovered, 0 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 694 market gate: the regime admits no new longs. Anticipation: 871 momentum names, 332 quiet, 8 passing the coil checks, 4 listed, 0 tickets. Listed setups stopped at: 4 market gate: the regime admits no new longs. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: STZ came closest at A+ 10.0: dollar scan alone, without a range-expansion, higher-volume day: research only, no ticket and no chart read.

## 3. Market regime

- Verdict **RED** for 2026-12-01: size multiplier 0.00; grades the regime admits to a ticket: none. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: 10-session ratio 0.89 (1679 up, 1884 down) < 1.0: more breakdowns than breakouts
- Counts over 3,529 measured stocks (4,752 intended, 4,740 with a session bar, 1,211 under the $3.00 session close floor): up 4% 246, down 4% 63; up/down 25% in a quarter 819/820; up/down 25% in a month 139/145; up/down 50% in a month 21/12; up/down 13% in 34 days 1,486/1,141; 44.7% above the 40-day average.
- Ratios: 5-session 2.79 (1,041 up, 373 down, unrounded 2.7909); 10-session 0.89 (1,679 up, 1,884 down, unrounded 0.8912). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 3,529 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 63 | at or over | 380 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 0.89 | under | 1 | 1, not scaled | yes | yes | no |
| ratio_5d_red | red | ratio_5d 2.79 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | no | no | no |
| ratio_10d_yellow | yellow | ratio_10d 0.89 | under | 2 | 2, not scaled | yes | no | yes |
| up50_month_hot | yellow | up50_month 21 | over | 10.9 | 20 of 6,500 | yes | no | yes |

- GREEN needs all five rules quiet: fewer than 380 names down 4% today (it is 63); a 10-session ratio at or over 2 (it is 0.89: 1,679 up against 1,884 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 2.79, with 63 down against 246 up); and no more than 10.9 names up 50% in a month (it is 21).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: no (the 10-session ratio is -0.11 from the red line and -1.11 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-11-17 61/218 r10 0.79; 2026-11-18 162/175 r10 0.61; 2026-11-19 47/352 r10 0.75; 2026-11-20 29/733 r10 0.51; 2026-11-23 339/33 r10 0.44; 2026-11-24 258/126 r10 0.51; 2026-11-25 189/51 r10 0.49; 2026-11-27 40/5 r10 0.55; 2026-11-30 308/128 r10 0.66; 2026-12-01 246/63 r10 0.89.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $0.00 of the configured $30,000.00; 0 of 4 slots.
- Cut: CAE (anticipation, no_new_longs): breadth sizes new positions at zero tonight
- Cut: PCG (anticipation, no_new_longs): breadth sizes new positions at zero tonight
- Cut: FDS (anticipation, withheld): ticket withheld: at the $329.89 limit, the highest fill the ticket permits, the stop $316.59 is 4.03% away, past his 4% line; the setup stands, the ticket does not
- Cut: BWIN (anticipation, withheld): Known cash-acquisition event: Baldwin announced an acquisition by affiliates of Sequence Holdings and the Dell Family Office for $32.50 per share in cash, expected at announcement to close in the first quarter of 2027. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket.

## 5. Published model tickets (0)

None. The record published no model ticket for the applicable session.

## 6. Admitted trade-band candidates (14 of 62 in the band; 694 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2026-12-02, day 2 = 2026-12-03, day 3 = 2026-12-04, day 4 = 2026-12-07, day 5 = 2026-12-08. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 69 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (14 of 14 listed: every ticket and reviewed name, then the first 12 others)

### DSGX · Descartes Systems Group Inc. (The) Common Stock · rank 63 · A 8.50, final B · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $92.75 (1.59% from $91.30), open $90.46, high $92.91, low $89.84; volume 573,781 (1.19x the prior session, 1.25x its 50-session average), dollar volume $53.2M; -0.1% over its 20-session average; route dollar (dollar_expansion); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.01 · **L+** er=0.44 r2=0.86 leg_sessions=41 leg_gain_pct=33 · **Yx** breakouts_in_move=2 sessions_since_move_start=57 gain_since_move_start_pct=30 · **N+** prior_day_pct=-1.01 prior_range_pct=2 negative=yes narrow=no median_range_pct=2.3 · **C** base_sessions=16 breakdowns=0 bursts_in_base=0 giveback=0.3 tightness=0.64 base_volume_vs_leg=0.56 base_volume_vs_avg=0.73 · **H+** close_pos=0.95 close_above_open=yes · **RE+** vs_prior_5=1.32 vs_prior_10=1.03 bar_range_pct=3.3 · **VOL** volume_vs_prior=1.19 volume_vs_avg50=1.25 volume_rank_60=16 cv_required=no. Base 2026-11-06 to 2026-11-30, $88.96 to $96.75; extension: close -0.1% vs its 20-SMA, 1.5% over 20 sessions; prior breakouts worked 2 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, B 7.5 (research_ranked); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The single most decisive factor is the Y check FAIL: this would be the third breakout of a move that started 57 sessions ago with a 30% gain already banked, meaning the trend is mature and the odds of follow-through are meaningfully reduced. The base itself looks orderly in the shaded region — 16 sessions, tight bars, low volume versus the leg — and the signal bar closed near its high with honest range expansion, so the chart does not add further structural flaws. The Y FAIL alone is enough to drop from the mechanical A to B, as a third push out of a rising move is exactly the 'third-day buyer becomes the bag holder' scenario Bonde warns against.
  - Reader's main risk (commentary): This is the third breakout of a 57-session, 30%-gain move; prior breakouts worked only 2 of 3 times and the trend is visibly extended from its September launch.
  - Reader's entry note (not the ticket): Skip if the open gaps above the base high near 96.75 or if the first 30 minutes show a fade back below the prior close of 91.30.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $92.84; limit $93.58; stop $89.84 (burst_low, 4.00% under the limit); day-2 line $96.46; skip if it opens under $90.89; sell-half $101.07; risk a share at the limit $3.74; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 20 shares, $1,871.60; at the YELLOW size 10 shares, $935.80; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### BNC · BNB Standard Corporation Common Stock · rank 247 · A 8.00, final skip · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.04 (4.47% from $2.91), open $3.00, high $3.06, low $2.95; volume 723,959 (1.10x the prior session, 0.76x its 50-session average), dollar volume $2.2M; -20.8% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-5.52 · **L** er=0.36 r2=0.9 leg_sessions=42 leg_gain_pct=163.9 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=4.5 · **N+** prior_day_pct=-5.52 prior_range_pct=5.5 negative=yes narrow=no median_range_pct=6.4 · **Cx** base_sessions=39 breakdowns=16 bursts_in_base=8 giveback=0.9 tightness=0.82 base_volume_vs_leg=0.32 base_volume_vs_avg=0.93 · **H** close_pos=0.82 close_above_open=yes · **REx** vs_prior_5=0.31 vs_prior_10=0.2 bar_range_pct=3.6 · **VOLx** volume_vs_prior=1.1 volume_vs_avg50=0.76 volume_rank_60=42 cv_required=yes. Base 2026-10-06 to 2026-11-30, $2.68 to $6.20; extension: close -20.8% vs its 20-SMA, -35.2% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 0 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, skip 4.2 (research_rotating); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The consolidation box spans 39 sessions with 16 recorded 4% breakdowns and a giveback of 0.9 — the chart confirms a prolonged, declining base that gave back nearly the entire prior leg, not a tight orderly pause. The burst bar itself is narrow (3.6% range, only 0.31x the prior 5 bars) on below-average volume (0.76x the 50-session average), and the price is trading well below all moving averages in a clear downtrend throughout the base region. Three independent FAIL checks (C, RE, VOL) and a visibly declining base make this plan wrong.
  - Reader's main risk (commentary): The base is a multi-month downtrend, not a consolidation, and the burst lacks the range expansion and volume confirmation needed to signal a genuine momentum burst.
  - Reader's entry note (not the ticket): Skip at the open if price gaps below the prior close or opens weak with no buying interest in the first 15 minutes, confirming the downtrend remains in control.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.06; limit $3.07; stop $2.95 (burst_low, 3.91% under the limit); day-2 line $3.16; skip if it opens under $2.98; sell-half $3.32; risk a share at the limit $0.12; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 625 shares, $1,918.75; at the YELLOW size 312 shares, $957.84; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### PCOR · Procore Technologies Inc. Common Stock · rank 5 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $79.71 (5.63% from $75.46), open $74.96, high $79.76, low $74.15; volume 2,910,666 (1.30x the prior session, 0.95x its 50-session average), dollar volume $232M; 6.2% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.03 · **L+** er=0.73 r2=0.86 leg_sessions=29 leg_gain_pct=54.1 · **Yx** breakouts_in_move=3 sessions_since_move_start=45 gain_since_move_start_pct=62.5 · **N+** prior_day_pct=-0.03 prior_range_pct=3 negative=yes narrow=no median_range_pct=3.7 · **C** base_sessions=16 breakdowns=0 bursts_in_base=0 giveback=0.25 tightness=0.86 base_volume_vs_leg=0.66 base_volume_vs_avg=0.76 · **H+** close_pos=0.99 close_above_open=yes · **RE+** vs_prior_5=1.3 vs_prior_10=1.19 bar_range_pct=7 · **VOL** volume_vs_prior=1.3 volume_vs_avg50=0.95 volume_rank_60=25 cv_required=no. Base 2026-11-06 to 2026-11-30, $71.51 to $79.80; extension: close 6.2% vs its 20-SMA, 27.4% over 20 sessions; prior breakouts worked 4 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $79.79; limit $80.16; stop $76.96 (half_range, 3.99% under the limit); day-2 line $82.90; skip if it opens under $78.12; sell-half $86.57; risk a share at the limit $3.20; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 23 shares, $1,843.68; at the YELLOW size 11 shares, $881.76; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### STN · Stantec Inc Common Stock · rank 6 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $87.40 (2.64% from $85.15), open $84.98, high $87.58, low $84.20; volume 621,060 (1.00x the prior session, inside the near-volume band, 1.59x its 50-session average), dollar volume $54.3M; 7.2% over its 20-session average; route dollar (dollar_expansion); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.59 · **L+** er=0.41 r2=0.9 leg_sessions=35 leg_gain_pct=28.7 · **Yx** breakouts_in_move=2 sessions_since_move_start=38 gain_since_move_start_pct=31.1 · **N** prior_day_pct=-2.59 prior_range_pct=3.2 negative=yes narrow=no median_range_pct=2.5 · **C** base_sessions=3 breakdowns=0 bursts_in_base=0 giveback=0.14 tightness=0.89 base_volume_vs_leg=1.42 base_volume_vs_avg=1.39 · **H+** close_pos=0.95 close_above_open=yes · **RE+** vs_prior_5=1.22 vs_prior_10=1.22 bar_range_pct=3.9 · **VOL** volume_vs_prior=1 volume_vs_avg50=1.59 volume_rank_60=4 cv_required=no. Base 2026-11-25 to 2026-11-30, $84.81 to $88.11; extension: close 7.2% vs its 20-SMA, 14.6% over 20 sessions; prior breakouts worked 0 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $87.49; limit $87.70; stop $84.20 (burst_low, 3.99% under the limit); day-2 line $90.90; skip if it opens under $85.65; sell-half $94.72; risk a share at the limit $3.50; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 21 shares, $1,841.70; at the YELLOW size 10 shares, $877.00; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### ALRM · Alarm.com Holdings Inc. Common Stock · rank 8 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $67.89 (2.65% from $66.14), open $65.92, high $67.99, low $65.42; volume 538,680 (1.05x the prior session, 1.11x its 50-session average), dollar volume $36.6M; 2.4% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.12 · **L+** er=0.57 r2=0.91 leg_sessions=34 leg_gain_pct=26.1 · **Y** breakouts_in_move=1 sessions_since_move_start=50 gain_since_move_start_pct=27.8 · **N+** prior_day_pct=-2.12 prior_range_pct=2.3 negative=yes narrow=no median_range_pct=3 · **Cx** base_sessions=16 breakdowns=0 bursts_in_base=0 giveback=0.33 tightness=1.13 base_volume_vs_leg=0.91 base_volume_vs_avg=0.94 · **H+** close_pos=0.96 close_above_open=yes · **RE** vs_prior_5=1.09 vs_prior_10=0.86 bar_range_pct=3.8 · **VOL** volume_vs_prior=1.05 volume_vs_avg50=1.11 volume_rank_60=20 cv_required=no. Base 2026-11-06 to 2026-11-30, $63.66 to $69.40; extension: close 2.4% vs its 20-SMA, 2.8% over 20 sessions; prior breakouts worked 1 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $67.96; limit $68.14; stop $65.42 (burst_low, 3.99% under the limit); day-2 line $70.61; skip if it opens under $66.53; sell-half $73.59; risk a share at the limit $2.72; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 27 shares, $1,839.78; at the YELLOW size 13 shares, $885.82; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### ARKO · ARKO Corp. Common Stock · rank 10 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.40 (4.29% from $3.25), open $3.24, high $3.42, low $3.17; volume 869,450 (1.12x the prior session, 1.25x its 50-session average), dollar volume $3M; -9.1% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-4.4 · **L+** er=0.59 r2=0.86 leg_sessions=11 leg_gain_pct=14.9 · **Y+** breakouts_in_move=0 sessions_since_move_start=6 gain_since_move_start_pct=5.9 · **N** prior_day_pct=-4.4 prior_range_pct=5.5 negative=yes narrow=no median_range_pct=5.1 · **Cx** base_sessions=12 breakdowns=3 bursts_in_base=1 giveback=1.66 tightness=1.58 base_volume_vs_leg=0.8 base_volume_vs_avg=1.1 · **H+** close_pos=0.92 close_above_open=yes · **REx** vs_prior_5=0.95 vs_prior_10=0.44 bar_range_pct=7.4 · **VOL** volume_vs_prior=1.12 volume_vs_avg50=1.25 volume_rank_60=19 cv_required=no. Base 2026-11-12 to 2026-11-30, $3.11 to $4.34; extension: close -9.1% vs its 20-SMA, -11.7% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 1 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.42; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $3.54; skip if it opens under $3.33.
- Plan rule refusal: ticket withheld: no limit above the $3.42 buy stop keeps a stop inside his 4% line — the burst day's low $3.17 caps the limit at $3.30, at or under that buy stop; the bar's midpoint $3.29 caps the limit at $3.42, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### DTM · DT Midstream Inc. Common Stock · rank 25 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $119.88 (2.95% from $116.44), open $117.39, high $120.52, low $116.65; volume 1,029,047 (1.17x the prior session, 1.07x its 50-session average), dollar volume $123.4M; 2.7% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.03 · **L+** er=0.4 r2=0.67 leg_sessions=11 leg_gain_pct=6.9 · **Y+** breakouts_in_move=0 sessions_since_move_start=6 gain_since_move_start_pct=8.1 · **N+** prior_day_pct=-0.03 prior_range_pct=1.1 negative=yes narrow=yes median_range_pct=2.8 · **Cx** base_sessions=21 breakdowns=2 bursts_in_base=0 giveback=1.32 tightness=1.22 base_volume_vs_leg=0.92 base_volume_vs_avg=1.03 · **H** close_pos=0.83 close_above_open=yes · **RE** vs_prior_5=1.03 vs_prior_10=0.63 bar_range_pct=3.2 · **VOL** volume_vs_prior=1.17 volume_vs_avg50=1.07 volume_rank_60=21 cv_required=no. Base 2026-10-30 to 2026-11-30, $110.46 to $133.03; extension: close 2.7% vs its 20-SMA, -0.9% over 20 sessions; prior breakouts worked 1 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $120.00; limit $121.51; stop $116.65 (burst_low, 4.00% under the limit); day-2 line $124.68; skip if it opens under $117.48; sell-half $130.77; risk a share at the limit $4.86; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 15 shares, $1,822.65; at the YELLOW size 7 shares, $850.57; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### NSSC · NAPCO Security Technologies Inc. Common Stock · rank 43 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $31.71 (2.99% from $30.79), open $30.81, high $31.92, low $30.26; volume 378,595 (1.33x the prior session, 0.98x its 50-session average), dollar volume $12M; 4.1% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.16 · **L+** er=0.84 r2=0.94 leg_sessions=12 leg_gain_pct=14.2 · **Y+** breakouts_in_move=0 sessions_since_move_start=6 gain_since_move_start_pct=10.6 · **N+** prior_day_pct=-0.16 prior_range_pct=2.6 negative=yes narrow=no median_range_pct=3.8 · **Cx** base_sessions=21 breakdowns=2 bursts_in_base=1 giveback=2.09 tightness=1.23 base_volume_vs_leg=1.66 base_volume_vs_avg=1.31 · **H** close_pos=0.87 close_above_open=yes · **RE** vs_prior_5=1.02 vs_prior_10=0.91 bar_range_pct=5.2 · **VOL** volume_vs_prior=1.33 volume_vs_avg50=0.98 volume_rank_60=20 cv_required=no. Base 2026-10-30 to 2026-11-30, $28.57 to $40.22; extension: close 4.1% vs its 20-SMA, -1.2% over 20 sessions; prior breakouts worked 1 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $31.74; limit $32.38; stop $31.09 (half_range, 3.98% under the limit); day-2 line $32.98; skip if it opens under $31.08; sell-half $34.59; risk a share at the limit $1.29; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 58 shares, $1,878.04; at the YELLOW size 29 shares, $939.02; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### PINS · Pinterest Inc. Class A Common Stock · rank 50 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $21.29 (6.08% from $20.07), open $19.80, high $21.53, low $19.80; volume 19,993,061 (1.04x the prior session, inside the near-volume band, 1.50x its 50-session average), dollar volume $425.7M; 12.0% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.23 · **L** er=0.34 r2=0.77 leg_sessions=31 leg_gain_pct=25.5 · **Y+** breakouts_in_move=0 sessions_since_move_start=6 gain_since_move_start_pct=30.4 · **N+** prior_day_pct=-1.23 prior_range_pct=2.3 negative=yes narrow=no median_range_pct=4.4 · **Cx** base_sessions=27 breakdowns=5 bursts_in_base=4 giveback=1.27 tightness=1.33 base_volume_vs_leg=1.03 base_volume_vs_avg=1.08 · **H** close_pos=0.86 close_above_open=yes · **REx** vs_prior_5=0.6 vs_prior_10=0.6 bar_range_pct=8.1 · **VOL** volume_vs_prior=1.04 volume_vs_avg50=1.5 volume_rank_60=9 cv_required=yes. Base 2026-10-22 to 2026-11-30, $16.30 to $23.60; extension: close 12.0% vs its 20-SMA, 4.8% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $21.31; limit $21.52; stop $20.66 (half_range, 4.00% under the limit); day-2 line $22.14; skip if it opens under $20.86; sell-half $23.22; risk a share at the limit $0.86; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 87 shares, $1,872.24; at the YELLOW size 43 shares, $925.36; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### PS · Pershing Square Inc. Common Stock · rank 52 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $36.18 (12.50% from $32.16), open $32.50, high $36.30, low $32.15; volume 1,285,371 (1.46x the prior session, 2.38x its 50-session average), dollar volume $46.5M; -12.7% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-3.57 · **L** er=0.32 r2=0.7 leg_sessions=49 leg_gain_pct=81.7 · **Y+** breakouts_in_move=0 sessions_since_move_start=4 gain_since_move_start_pct=14.9 · **N+** prior_day_pct=-3.57 prior_range_pct=7.3 negative=yes narrow=no median_range_pct=8.7 · **Cx** base_sessions=38 breakdowns=11 bursts_in_base=1 giveback=1.1 tightness=1.11 base_volume_vs_leg=1.24 base_volume_vs_avg=0.97 · **H+** close_pos=0.97 close_above_open=yes · **RE** vs_prior_5=1 vs_prior_10=0.68 bar_range_pct=11.5 · **VOL** volume_vs_prior=1.46 volume_vs_avg50=2.38 volume_rank_60=9 cv_required=yes. Base 2026-10-07 to 2026-11-30, $29.89 to $60.40; extension: close -12.7% vs its 20-SMA, -22.4% over 20 sessions; prior breakouts worked 0 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $36.22; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $37.63; skip if it opens under $35.46.
- Plan rule refusal: ticket withheld: no limit above the $36.22 buy stop keeps a stop inside his 4% line — the burst day's low $32.15 caps the limit at $33.48, at or under that buy stop; the bar's midpoint $34.22 caps the limit at $35.64, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### SMX · SMX (Security Matters) Public Limited Company Ordinary Shares · rank 53 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.11 (53.20% from $2.03), open $2.11, high $3.24, low $2.08; volume 2,712,688 (5.06x the prior session, 1.88x its 50-session average), dollar volume $8.4M; -34.6% over its 20-session average; route both (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-8.56 · **L+** er=1 r2=0.92 leg_sessions=5 leg_gain_pct=483.3 · **Y+** breakouts_in_move=0 sessions_since_move_start=4 gain_since_move_start_pct=56.3 · **N+** prior_day_pct=-8.56 prior_range_pct=12.3 negative=yes narrow=no median_range_pct=22.5 · **Cx** base_sessions=13 breakdowns=8 bursts_in_base=2 giveback=1.08 tightness=1.85 base_volume_vs_leg=0.23 base_volume_vs_avg=1.3 · **H** close_pos=0.89 close_above_open=yes · **RE** vs_prior_5=1.57 vs_prior_10=0.33 bar_range_pct=37.3 · **VOL** volume_vs_prior=5.06 volume_vs_avg50=1.88 volume_rank_60=7 cv_required=no. Base 2026-11-11 to 2026-11-30, $1.80 to $21.50; extension: close -34.6% vs its 20-SMA, -35.1% over 20 sessions; price under $5: explosive, wider stops; gain of 53.2% is 15% or more: the worst cell in the only event study, a 36% win rate and -9.3% at 20 sessions; prior breakouts worked 0 of 3 (closed higher 3 sessions later, last 4 in 60 sessions); first leg of 483.3% in 5 sessions: his '15% plus in 10 days or less'.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.13; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $3.23; skip if it opens under $3.05.
- Plan rule refusal: ticket withheld: no limit above the $3.13 buy stop keeps a stop inside his 4% line — the burst day's low $2.08 caps the limit at $2.16, at or under that buy stop; the bar's midpoint $2.66 caps the limit at $2.77, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### USLM · United States Lime & Minerals Inc. Common Stock · rank 56 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $109.14 (3.67% from $105.28), open $105.12, high $109.61, low $104.05; volume 146,181 (1.24x the prior session, 1.13x its 50-session average), dollar volume $16M; -1.6% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.52 · **L+** er=0.59 r2=0.79 leg_sessions=16 leg_gain_pct=17.6 · **Y+** breakouts_in_move=0 sessions_since_move_start=6 gain_since_move_start_pct=9.1 · **N+** prior_day_pct=-0.52 prior_range_pct=1.9 negative=yes narrow=yes median_range_pct=3.2 · **Cx** base_sessions=17 breakdowns=1 bursts_in_base=0 giveback=1.16 tightness=1.11 base_volume_vs_leg=0.74 base_volume_vs_avg=0.88 · **H+** close_pos=0.92 close_above_open=yes · **RE** vs_prior_5=1.31 vs_prior_10=0.75 bar_range_pct=5.1 · **VOL** volume_vs_prior=1.24 volume_vs_avg50=1.13 volume_rank_60=22 cv_required=no. Base 2026-11-05 to 2026-11-30, $99.76 to $126.03; extension: close -1.6% vs its 20-SMA, -8.3% over 20 sessions; prior breakouts worked 2 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $109.25; limit $111.28; stop $106.83 (half_range, 4.00% under the limit); day-2 line $113.51; skip if it opens under $106.96; sell-half $119.05; risk a share at the limit $4.45; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 16 shares, $1,780.48; at the YELLOW size 8 shares, $890.24; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### UTI · Universal Technical Institute Inc Common Stock · rank 57 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $19.87 (6.37% from $18.68), open $18.97, high $19.88, low $18.55; volume 1,253,461 (1.24x the prior session, 0.78x its 50-session average), dollar volume $24.9M; -4.2% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.35 · **L** er=0.28 r2=0.64 leg_sessions=33 leg_gain_pct=24.5 · **Y+** breakouts_in_move=0 sessions_since_move_start=6 gain_since_move_start_pct=15.7 · **N+** prior_day_pct=-2.35 prior_range_pct=4.8 negative=yes narrow=no median_range_pct=6.2 · **Cx** base_sessions=12 breakdowns=2 bursts_in_base=1 giveback=1.15 tightness=1.5 base_volume_vs_leg=1.11 base_volume_vs_avg=1.01 · **H+** close_pos=0.99 close_above_open=yes · **REx** vs_prior_5=0.63 vs_prior_10=0.3 bar_range_pct=6.7 · **VOL** volume_vs_prior=1.24 volume_vs_avg50=0.78 volume_rank_60=41 cv_required=no. Base 2026-11-12 to 2026-11-30, $17.14 to $23.88; extension: close -4.2% vs its 20-SMA, -9.1% over 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $19.89; limit $20.01; stop $19.21 (half_range, 4.00% under the limit); day-2 line $20.66; skip if it opens under $19.47; sell-half $21.61; risk a share at the limit $0.80; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 93 shares, $1,860.93; at the YELLOW size 46 shares, $920.46; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### VSTS · Vestis Corporation Common Stock · rank 58 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $15.78 (8.01% from $14.61), open $14.98, high $15.87, low $14.58; volume 3,314,371 (1.36x the prior session, 2.67x its 50-session average), dollar volume $52.3M; 9.9% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.79 · **L** er=0.33 r2=0.76 leg_sessions=42 leg_gain_pct=25.4 · **Y+** breakouts_in_move=0 sessions_since_move_start=55 gain_since_move_start_pct=22 · **N** prior_day_pct=-2.79 prior_range_pct=3.8 negative=yes narrow=no median_range_pct=3.7 · **Cx** base_sessions=21 breakdowns=1 bursts_in_base=1 giveback=0.6 tightness=1.05 base_volume_vs_leg=0.72 base_volume_vs_avg=0.87 · **H+** close_pos=0.93 close_above_open=yes · **REx** vs_prior_5=0.92 vs_prior_10=0.92 bar_range_pct=8.2 · **VOL+** volume_vs_prior=1.36 volume_vs_avg50=2.67 volume_rank_60=2 cv_required=no. Base 2026-10-30 to 2026-11-30, $13.41 to $15.43; extension: close 9.9% vs its 20-SMA, 7.5% over 20 sessions; prior breakouts worked 1 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $15.80; limit $15.85; stop $15.22 (half_range, 3.97% under the limit); day-2 line $16.41; skip if it opens under $15.46; sell-half $17.12; risk a share at the limit $0.63; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 119 shares, $1,886.15; at the YELLOW size 59 shares, $935.15; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### 6b. Compact rows (0 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. 

## 7. Research tail (680 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (48): STZ, CBOE, LQDA, ONT, ACM, APEI, ATRC, BKNG, BOX, BSY, BWA, CMPR, CNI, CP, CVLG, DBX, DCI, DOCU, DOV, DT, DY, EQIX, EXPD, FSLR, GD, GGG, GM, GVA, GWRE, IBM, ICFI, J, LOPE, LRN, MAR, MBUU, MZTI, NTAP, NWPX, NXT, ODFL, OMC, PCAR, PLD, TEAM, TEL, WAB, ZM
- mechanical grade B, below the trade band (98): HLT, CASY, DPZ, AN, APG, ATMU, BNY, GATX, GRMN, HON, INSP, KNTK, MATX, MSCI, NSIT, PHIN, RH, RILY, SNA, SWK, TOST, UNP, VNT, W, XYL, HGV, KTB, RYTM, VIK, ABNB, ADSK, AGYS, ALK, ALSN, AMPL, ATR, BG, BLSH, BMNR, BSP, CACI, CBRE, CBRL, CMG, COST, CRTO, CSIQ, CVLT, CVSA, DXCM, ESE, ETSY, FAC, FERG, FWRD, GIC, GPGI, GPI, GS, H, HUBS, HURN, IBP, INTU, ITRI, ITRN, JBGS, JBIO, JCI, LAD, LAR, LBRX, LIF, LIVN, LULU, MGRC, MIDD, MMM, NSC, OLED, PGEN, PURR, RGC, RJET, RNG, RS, SAM, SITE, SN, SVCO, TMUS, TTAN, TXRH, VRDN, WERN, WEX, WMS, WRBY
- mechanical grade C, below the trade band (86): MSGR, FRVO, HD, PARA, UNF, ANRO, CARL, CDW, DD, FRPT, HLF, LYV, MSGK, PATK, REF, SLGL, SMG, KOD, JEM, ABG, ACMR, AEIS, AMAT, AMD, AMZN, ASYS, AXGN, BAND, CAR, CCL, CEVA, CLYM, CRI, CSL, CVCO, CW, DDOG, DMAC, ENTX, EXP, FDS, GE, GEV, GFF, GKOS, HEI, ICHR, IPAR, JEF, KRRO, LINC, LLYVK, LPX, LRMR, MANE, MKSI, MU, NCLH, NPO, OC, OCC, ODTX, PH, PSX, PTRN, PVH, Q, RCL, REGN, RELL, RL, RTSN, SABS, SAIC, SEZL, SKIN, SKY, SLQT, SNDK, TARS, TPR, TSLA, UMC, USEA, VCYT, WS
- quality veto: up_days (185): AIT, EMR, NUE, SNDR, CME, FWONA, CSCO, CSW, DASH, DIS, FDX, IR, KEX, MELI, ORA, TKR, AER, ENS, NDAQ, ROK, TDY, AAON, ADI, AEVA, AFRM, AGCC, ALGM, ALTG, APO, ARMK, ATI, BA, BHE, BRVE, BWXT, CGNX, CIEN, CTEV, CTS, DCH, DELL, EE, ENTG, FANG, FFIV, FIX, FPS, GTLB, GWW, HPE, HUBB, IOND, ITT, JBHT, JBL, KGS, KLAC, LHX, MCHP, MPWR, MRCY, MSM, MTZ, MWH, MYRG, NOVT, NVMI, OKE, ON, P, PLXS, POWI, POWL, PPIH, PRIM, PSIX, PXS, R, RAL, RBC, RTX, SBGI, SMCI, SOLS, STRL, TIGO, TKO, TRXB, TWLO, VPG, VRSN, VTOL, WLDN, YOU, LOW, TFII, ABTC, ACDC, CLF, CLFD, FTNT, META, SEI, SMTC, SUNB, TDG, TPL, VSAT, ACHR, ACLS, AGX, AOSL, ARAY, ATEX, ATRO, BGIN, BNAI, BRCB, CMCO, ENLT, ESAB, FOSL, GCT, GNRC, GTN, HOOD, HPK, HQ, HRI, LASR, LAW, LOAR, LYNX, NRGV, NXST, PLAB, PRAX, RFIL, RHLD, ROAD, SEPN, SPXC, SSP, STGW, TPC, TRNS, TSAT, TTWO, TXN, UPS, USDE, WKHS, ANT, ARWR, AVTX, BYND, CEPL, NRG, PMN, TNXP, UNCY, UUUU, AIR, EVR, FDXF, FER, PSN, XNCR, ADUR, AUDC, CVNA, MFP, MLAB, OBX, QLYS, RRX, TENB, ITG, QNT, RAIL, STI, HMH, OSS, QVCG, CBRS
- quality veto: not_linear (122): MANH, ALNY, BDC, BHF, BLBD, CCSI, CHRN, CLRO, CRM, DLR, FSS, HONA, LOGI, MOVE, PLTR, SHOP, SKYW, STLD, SUJA, VGNT, ABSI, DGII, FIVN, GPC, MGA, SXT, WTS, ZBRA, AESI, ALMR, AMBA, ARE, ATTO, AVNW, CEG, CLSK, COMP, DAVE, DLTH, DXPE, ELMT, EME, EROC, ETN, GPOR, IEX, INTA, LMB, MEDP, OLMA, RCUS, SDOT, SPT, VRTX, WIX, XYZ, APMD, CORT, CRSP, FELE, GOOG, GOOGL, LLYVA, TRGP, USAR, AAMI, AEHR, ALOY, BLZE, COHU, CRML, CRNC, ECPG, FOX, FOXA, GFS, GLW, INTC, KEYS, LGN, LRCX, NVT, OMH, OPHI, PENG, PWR, RBLX, SHAZ, STUB, STX, TER, TSEM, TTMI, VCTR, VRT, WDC, WOLF, AGEN, AVGO, COHR, DCO, DJT, MEI, POET, VOYG, ALNT, ANET, CIFR, CRWV, DOCN, MP, MTSI, NBIS, OBIO, ONTO, PBLS, PI, SDGR, SNOW, APH, AKAM, GRDX
- quality veto: up_days, not_linear (90): NDSN, ARW, CMI, LECO, LSTR, SAIA, SNX, VMI, WMB, WWD, AIN, ALM, ANF, ASPN, AVT, CTOS, DIOD, ECG, ELF, ELVA, FLEX, FLR, IESC, IPGP, LFUS, MDB, MRAM, OUST, RDDT, RGTI, RKLB, ROG, SMC, SMMT, SNAP, SOUN, SSMR, ST, TECK, UMAC, WCC, WTI, WW, XPO, ARCB, CAMT, CAT, ECHO, EQPT, FLNC, IONQ, OKLO, SITM, VIAV, VST, ALMU, AMG, APLD, ARXS, BB, CHPT, DRUG, FCEL, FEIM, GHM, GLXY, GSIT, HUT, HWM, INFQ, INSG, LB, MARA, NXPI, QUBT, SANM, SEDG, SMXT, SYM, WTTR, ICLR, LNG, PRLB, TLN, ZETA, BTDR, EL, PANW, RIOT, XMTR
- mechanical grade skip, below the trade band (51): CUE, DUOL, KWR, VC, ALGT, BE, CDNS, CLS, FLS, LITE, MRVL, URI, VG, GLUE, KALU, ABCL, AIOK, AMRC, APP, CBIO, CRWD, DINO, FLY, FN, IRLA, LEU, LSCC, LYEL, NEO, NMAD, RLMD, SNPS, TSSI, U, VAC, VICR, VIRT, VLO, CELC, CRS, SLS, TGL, INTT, NET, RBRK, ZS, AIIO, BW, IAM, CGEM, CTY

## 8. Setting up (anticipation): 4 listed, 10 also quiet

Of 871 momentum names, 332 quiet, 8 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### CAE · CAE Inc. Common Shares · listed 1 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $28.06 (-0.14% today); setups TI65; compress 0.74, tight days 5, quiet days 6, volume ratio 1.07, ADR 3.0%, extension 1.02; box $26.61 to $28.26 over 10 sessions (2026-11-17 to 2026-12-01).
- research levels (record; no order is offered at them): trigger $28.29; limit $28.57; stop $27.68 (lowest low of the last 3 sessions, 3.12% under the limit); gap check above $28.62; sell-half $30.55; risk a share at the limit $0.89; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 84 shares, $2,399.88; at the YELLOW size 42 shares, $1,199.94; no new longs: the size multiplier is 0.
- No ticket: breadth sizes new positions at zero tonight (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $28.06
- Event registry: not_in_registry.

### PCG · Pacific Gas & Electric Co. Common Stock · listed 2 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $14.43 (0.77% today); setups TI65; compress 0.57, tight days 3, quiet days 6, volume ratio 0.68, ADR 2.5%, extension 1.06; box $13.94 to $14.51 over 5 sessions (2026-11-24 to 2026-12-01).
- research levels (record; no order is offered at them): trigger $14.53; limit $14.68; stop $14.16 (lowest low of the last 3 sessions, 3.54% under the limit); gap check above $14.72; sell-half $15.69; risk a share at the limit $0.52; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 144 shares, $2,113.92; at the YELLOW size 72 shares, $1,056.96; no new longs: the size multiplier is 0.
- No ticket: breadth sizes new positions at zero tonight (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $14.43
- Event registry: not_in_registry.

### FDS · FactSet Research Systems Inc. Common Stock · listed 3 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $322.78 (0.45% today); setups TI65; compress 0.70, tight days 4, quiet days 4, volume ratio 0.51, ADR 3.1%, extension 0.99; box $310.51 to $326.30 over 5 sessions (2026-11-24 to 2026-12-01).
- research levels (record; no order is offered at them): trigger $326.62; limit $329.89; stop $316.59 (lowest low of the last 3 sessions, 4.03% under the limit); gap check above $329.24; sell-half $352.75; risk a share at the limit $13.30; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $329.89 limit, the highest fill the ticket permits, the stop $316.59 is 4.03% away, past his 4% line; the setup stands, the ticket does not (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $322.78
- Event registry: not_in_registry.

### BWIN · The Baldwin Insurance Group Inc. Class A Common Stock · listed 4 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $32.22 (-0.03% today); setups DT; compress 0.36, tight days 3, quiet days 2, volume ratio 0.39, ADR 0.4%, extension 1.00; box $32.16 to $32.40 over 4 sessions (2026-11-25 to 2026-12-01).
- research levels (record; no order is offered at them): trigger $32.43; limit $32.75; stop $32.16 (lowest low of the last 3 sessions, 1.80% under the limit); gap check above $32.86; sell-half $35.02; risk a share at the limit $0.59; the plan rule refused it, so no model size is stated.
- No ticket: Known cash-acquisition event: Baldwin announced an acquisition by affiliates of Sequence Holdings and the Dell Family Office for $32.50 per share in cash, expected at announcement to close in the first quarter of 2027. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket. (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $32.22
- Event registry: known_event.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| SRZN | DT/TI65/MDT | 32.00 | 0.64 | 4 | 0.55 | 33.03 | 31.36 | 5.3 | stop wider than 4% |
| DIN | TI65 | 37.04 | 0.63 | 5 | 0.52 | 37.70 | 36.21 | 4.1 | stop wider than 4% |
| ROL | TI65 | 37.43 | 0.74 | 4 | 0.69 | 38.70 | 37.11 | 4.3 | stop wider than 4% |
| PLSE | DT | 47.77 | 0.74 | 5 | 0.65 | 49.96 | 46.82 | 6.7 | stop wider than 4% |
| EPAM | DT/TI65/MDT | 163.07 | 0.85 | 4 | 0.78 | 168.22 | 161.77 | 4.0 | failed compress |
| TU | TI65 | 10.46 | 0.96 | 3 | 0.96 | 10.84 | 10.40 | 4.2 | failed compress |
| SARO | TI65 | 28.09 | 0.76 | 6 | 0.79 | 28.47 | 27.73 | 2.7 | failed compress |
| CSL | TI65 | 411.94 | 1.06 | 3 | 0.79 | 416.77 | 406.04 | 2.6 | failed compress |
| MAS | TI65 | 86.12 | 1.04 | 4 | 0.87 | 87.84 | 85.68 | 2.5 | failed compress |
| KTB | TI65 | 83.23 | 0.87 | 4 | 0.79 | 84.98 | 81.72 | 4.0 | failed compress |

## 9. Open model plans (0)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.


## 10. Model record

- Scorecard: 22 plans in 60 sessions (2026-09-04 to 2026-12-01): 5 settled (2 wins, 3 losses, 0 even), 0 open, 0 pending, 1 uncertain, 13 not filled, 3 unmeasured; sum of R 0.43.
- Readable as a rate: **no** (needs 20 settled); win rate n/a, average R n/a, median R n/a. These are model plans walked on bars, not trades, and no edge is established.
- How it is counted: from bars alone, a model and not a brokerage record: a daily bar books a fill only at the next open at or over the trigger and at or under the limit; a day that reaches the trigger after the open is read again from that session's retained minute bars, which book a fill in the first 30 minutes at the trigger (or the crossing minute's open over it), none after it, and leave a crossing minute that cannot order the fill against the limit or the stop uncertain; without those minutes such a day, whether or not its low also reached the stop, and an open past the limit or under the skip line that could still have filled are uncertain, counted here and in no rate; a fill at the open whose day then reaches the stop is booked at exactly the stop; the published stop is one R on the whole position, every sale weighted by the whole shares it sold; with complete bars, settled by day 5
- The model record counts 22 tickets issued from 2026-10-08 through 2026-11-13: 17 distinct setups, and 5 tickets that issued a setup again on a later night.
- By ticket: 5 settled, 1 uncertain, 13 not filled, 3 missing or stale bars. By setup: 5 settled, 1 uncertain, 9 not filled, 2 missing or stale bars.
- Issued more than once: OGN anticipation 2 times (2026-10-27 to 2026-10-28); MFIC anticipation 4 times (2026-11-09 to 2026-11-13); UTZ anticipation 2 times (2026-11-10 to 2026-11-11). No ticket that was later issued again has a fill known, so re-issues raise the ticket counts and add nothing to the sum of R.
- The 5 settled tickets sum to +0.43R (2 wins, 3 losses, 0 breakeven). Below 20 settled tickets the record prints no rate.
- The tickets were sized against 3 model accounts: $10,000 at 0.5% risk (2 tickets, 1 settled, +0.41R, +$2.24 in model dollars); $2,000 at 0.5% risk (8 tickets, 1 settled, +3.02R, +$5.25 in model dollars); $30,000 at 0.5% risk (12 tickets, 3 settled, -3.00R, -$90.63 in model dollars).
- A sum of R is not a sum of dollars: R counts each ticket as one unit whatever its size. The settled tickets sum to +0.43R and to -$83.14 in model dollars.
- 3 settled tickets ended on a stop. As the model books them, a stop first reached inside a session at exactly the stop price, the sum is -3.00R (-$90.63). With the same exits at the stop day's close it is -4.66R (-$140.78): what holding to the close would have been, not a fill estimate. At the stop day's low, a worst-case bound, it is -5.78R (-$174.64).
- Under those readings the settled sum is +0.43R as booked, -1.23R at the closes and -2.35R at the lows.
- VIK 2026-11-04: the retained minute bars first reach the stop at 09:58 ET, in a minute that opened at $88.26 with a low of $88.09; at that low the ticket reads -1.03R.
- 2 settled tickets held 1 share and sold it whole at the half-sale step, because 1 share cannot be halved: SN +0.41R, EXEL +3.02R. Walked over the same bars at 2 shares: SN +0.22R, EXEL +2.62R. With those readings the settled sum is -0.16R.
- 1 ticket is uncertain: the bars cannot say whether it filled, and it is in no sum. MCS 2026-10-28 reads -0.91R if filled at its $28.75 limit and -0.88R if filled at its $28.47 trigger. These are bounds, not results.
- 3 counted tickets were withdrawn by a later run of their own session and stay in the record and in these counts: MG 2026-10-08, SN 2026-10-08 (settled, +0.41R), ZIM 2026-10-09.
- Model-record block (version 1): 22 tickets; settled 5, open 0, pending 0, uncertain 1, not_filled 13, unmeasured 3, unreadable 0, unscored 0; sum of R 0.43. Computed by the evening run from that run's fetched bars; its ticket count, bucket counts and sum of R are held to the record's scorecard, the rest is carried as computed.
- Model record, definitions: A ticket is one night's order for one stock. The scorecard counts every retained ticket once.
- Model record, definitions: A setup is a chain of tickets of one ticker and kind: a ticket continues the chain when it was issued within 5 sessions after the ticket before it and that one has no fill known (not filled, awaiting its first session, or without bars). A setup's bucket is its last ticket's.
- Model record, definitions: An era is the tickets sized against one model account (equity and risk percent).
- Model record, definitions: R is a settled ticket's model result over its risk at the model entry (the entry less the published stop, on the whole position), every sale weighted by the whole shares it sold. It counts each ticket as one unit whatever its size.
- Model record, definitions: Model dollars are a settled ticket's sale prices less its model entry, times the shares sold.
- Model record, limits: A model from bars alone, not a brokerage record: no fees, spread, slippage, tax or real execution is measured, and nothing here knows what anyone holds.
- Model record, limits: Minute bars are retained only for a first day the daily bar could not place, so a stop day usually has its daily bar alone and its range stays between that day's low and the stop.
- Model record, limits: A ticket's account is the publishing record's own, the previous brief's for the same evidence id, or the seed read off the publications in git; an account none of them gives is not guessed.
- Model-record tables: not printed here, to keep this file within its bound; brief.json carries every one.
- Pick ledger (picks.json): 22 picks over 17 distinct tickers; repeated: MFIC x4, OGN x2, UTZ x2; by kind anticipation 19, burst 3; by regime at the pick yellow 22; picks in the scorecard window 22 against 22 plans counted. A pick is one published model ticket; the same stock listed on several nights is several picks, and each counts as its own plan in the scorecard. Picks made under different archived accounts are sized differently; a pick carries its shares, not the account it was sized for.

| picked | ticker | kind | regime | shares | trigger | limit | stop |
|---|---|---|---|---|---|---|---|
| 2026-11-13 | MFIC | anticipation | yellow | 96 | 10.42 | 10.52 | 10.13 |
| 2026-11-13 | HZO | anticipation | yellow | 105 | 52.94 | 53.47 | 52.76 |
| 2026-11-13 | CBC | anticipation | yellow | 26 | 38.81 | 39.20 | 37.81 |
| 2026-11-13 | CART | anticipation | yellow | 16 | 59.82 | 60.42 | 58.20 |
| 2026-11-11 | UTZ | anticipation | yellow | 375 | 14.29 | 14.43 | 14.23 |
| 2026-11-11 | MFIC | anticipation | yellow | 117 | 10.44 | 10.54 | 10.22 |
| 2026-11-10 | UTZ | anticipation | yellow | 375 | 14.29 | 14.43 | 14.23 |
| 2026-11-10 | MFIC | anticipation | yellow | 110 | 10.44 | 10.54 | 10.20 |
| 2026-11-09 | MFIC | anticipation | yellow | 104 | 10.44 | 10.54 | 10.18 |
| 2026-11-04 | VIK | burst | yellow | 10 | 91.17 | 91.84 | 88.17 |
| 2026-11-04 | RCBC | burst | yellow | 15 | 60.38 | 61.38 | 58.93 |
| 2026-11-04 | HQY | burst | yellow | 8 | 108.84 | 110.53 | 106.11 |
| 2026-11-02 | ESRT | anticipation | yellow | 12 | 5.12 | 5.17 | 4.97 |
| 2026-10-29 | QGEN | anticipation | yellow | 1 | 50.87 | 51.38 | 50.10 |
| 2026-10-29 | PSNL | anticipation | yellow | 4 | 16.15 | 16.31 | 15.80 |
| 2026-10-28 | OGN | anticipation | yellow | 22 | 13.82 | 13.96 | 13.74 |
| 2026-10-28 | MCS | anticipation | yellow | 2 | 28.47 | 28.75 | 27.64 |
| 2026-10-27 | OGN | anticipation | yellow | 22 | 13.82 | 13.96 | 13.74 |
| 2026-10-27 | EXEL | anticipation | yellow | 1 | 65.65 | 66.31 | 63.91 |
| 2026-10-09 | ZIM | anticipation | yellow | 2 | 30.38 | 30.68 | 29.66 |
| 2026-10-08 | SN | anticipation | yellow | 1 | 186.50 | 188.37 | 181.10 |
| 2026-10-08 | MG | anticipation | yellow | 16 | 21.09 | 21.30 | 20.52 |

## 11. Event registry and coverage

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-11-25, 6 days before the measured session 2026-12-01. None of its 6 unresolved entries is past its review date (next due 2026-12-02). 1 of the 708 listed rows (694 bursts, 4 setting up, 10 also quiet) are in the registry: BWIN (setting up, known_event). A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 705 listed names, an earnings date was read for 22 and SEC filings for 28 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2026-12-17); PRTH (cash_acquisition, announced 2026-09-21, review due 2026-12-17); ARX (cash_acquisition, announced 2026-08-13, review due 2026-12-17); BWIN (cash_acquisition, announced 2026-09-14, review due 2026-12-17); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2026-12-02); CCC (cash_acquisition, announced 2026-10-15, review due 2026-12-17).
- Listed and in the registry: **BWIN** (setting up, `known_event`): Known cash-acquisition event: Baldwin announced an acquisition by affiliates of Sequence Holdings and the Dell Family Office for $32.50 per share in cash, expected at announcement to close in the first quarter of 2027. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket. Source: Baldwin to be acquired by Sequence Holdings and Dell Family Office (2026-09-14) https://www.sec.gov/Archives/edgar/data/1781755/000095010326013874/dp253297_ex9901.htm.
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `not_applicable`; 0 ticket rows; 677 of 705 listed names had nothing read (an earnings date read for 22, SEC filings for 28).
- Not checked by SpicyStock: company news and press releases, announced earnings dates, offerings and shelf takedowns, FDA and trial dates, halts outside the morning check, delisting notices beyond 8-K item 3.01 on the names checked, index changes, lockup expiries, ex-dividend dates.

## 12. Rules

- Rules digest `aef306d5749b`; without the universe membership identity `68b9425552cc` (membership identity `5b4dd3eaba5d5550`): the record's digest nests the universe membership identity, so it moves on any night the selection's membership moves; `digest_without_membership` is the same digest with that identity removed, and moves only when an archived rule changes.
- pipeline: trade_grades ["A+", "A"], yellow_grades ["A+"], max_reads 12, reader_policy "accepted_required_v1", reader_refusal_fraction 0.25, reader_refusal_min 1, stale_tolerance_fraction 0.01, stale_sessions_max 5, min_coverage_fraction 0.5
- plan: entry_below_pct 2.0, entry_above_pct 4.0, skip_gap_pct 8.0, entry_window_minutes 30, assumed_slippage_pct 1.0, limit_rule "stop_constrained", sizing_basis "order_limit", max_stop_pct 4.0, ideal_stop_pct 2.0, stop_risk_multiplier 0.5, gain_ceiling_pct 15.0, extension_hazard_pct 20.0, hazard_multiplier 0.5, sell_half_pct 8.0, abnormal_day_pct 10.0, gap_exit_pct 20.0, sell_half_day 3, no_progress_day 3, trail_from_day 3, final_exit_day 5, allocation_policy "combined_stages_reserved_principal_v1"
- admission: version 1, policy "burst_route_or_dollar_expansion_v1"
- grading: reader_request_version 3
- record: scorecard_min_plans 20, scorecard_sessions 60

## 13. Bounds

- brief.json: 14 candidates in detail, 0 compact, 0 moved to the tail for size. Tickets and reviewed names are always detailed; of the rest, in the stated order, the largest multiple of 4 (or all) is detailed that keeps brief.json within 250000 bytes, and the others are compact rows; only if none can be detailed are compact rows cut, to the largest multiple of 10 that fits, the rest moving to the research tail.
- This file: 14 in detail, 0 compact rows, 0 compact rows left out, 0 research-tail names not named; reviewed names in their short form: no; model-record tables printed: no. Rule: tickets and reviewed names always in detail; then, to stay within 80000 bytes, the model-record tables are given up first, then the other names' detail (largest multiple of 2 that fits), then tail names (multiple of 50), then the reviewed names' check measurements and all but a cut reason of their reader sentences (the short form), then compact rows (multiple of 5); brief.json carries what this file leaves out.
- Research tail: 680 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

## 14. What this file does not establish

- This is a model's output from one provider's daily bars. This brief places and observes no order, and SpicyStock reads no brokerage account, balance, position or fill.
- No price here is a live quote. A candidate's prices are the measured session's bar as published; an open plan's, the pick ledger's and the model record's are the earlier sessions' the rows name. Check the current price, spread and halt state before acting.
- A grade is a checklist score over daily bars and, where a review is recorded, one chart reader's judgement. It is not a forecast.
- The model record establishes no edge. Its counts are model plans walked on bars, not trades; read `scorecard.readable` and its counts before any rate, and a sum of R is not a sum of dollars.
- A model fill at the open assumes a buy stop-limit order already resting at the broker before the open. Whether the broker accepts that order for a burst ticket, whose buy stop is the last close, is unconfirmed.
- A stop reached inside a session is booked at exactly the stop price. A real stop order fills at the next available price, which can be worse, and a gap through the stop loses more.
- Research levels are never tickets. For a burst they are what the record's own plan rule gives for the recorded bar at the archived model account; for a setting-up row they are the record's own plan, which the plan rule may have refused (`plan_rule_eligible` false) or left without shares. No chart review accepted them unless the row's reader state says so.
- A model ticket is sized for the archived model account (`account`), not for the reader's account. Shares, cost and risk are planned price-to-stop arithmetic at the limit, not a maximum loss.
- The market regime is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction. The scaling of its count thresholds, the admission rule, the checklist weights and the chart reader are this project's own rules (knowledge/method.md says whose number each is), and the record does not establish that the gate improves outcomes.
- SpicyStock reads no company news. Earnings and SEC 8-K items are read from SEC filings for published tickets, and under the candidate checks (`service.candidate_checks`) as flags for the night's other candidates up to its bound: a projected date is an estimate, never an announced date, unknown is never clear, and filings are not news coverage.
- The event registry is a hand-kept list of known cash acquisitions. A stock that is not in it has not been cleared: issuer news, offerings, guidance and other corporate events are not checked.
- One provider's bars as of the run's fetch; a session's volume can be revised afterwards. The universe is the selection named in `service.universe`, not point-in-time membership, and a stock named stale had no bar for the session: its inputs are unknown, not a measured non-match.
- Whether the broker accepts the printed order form (a day buy stop-limit with a one-triggers-the-other sell stop) is unconfirmed; see knowledge/broker-fidelity.md.
- Rows are bounded. `bounds` states every list that was cut, how many rows were left out and the rule that chose the kept ones; the canonical record carries every row.
- This brief is bound to one publication by the SHA-256 and byte length in `identity.canonical`. Whether a newer publication exists is not in this file: apply `service.freshness_rule` with your own clock.
