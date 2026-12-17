# SpicyStock daily brief: measured Thu 17 Dec 2026, plans for Fri 18 Dec 2026

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate RED: size multiplier 0.0; 0 published model tickets for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "Stand aside."

## 1. Identity and binding

- Measured session: 2026-12-17 (open); plans are for **2026-12-18**, entry window 2026-12-18T09:30:00-05:00 to 2026-12-18T10:00:00-05:00 (America/New_York), full session closes 2026-12-18T16:00:00-05:00.
- Published 2026-12-17T23:20:36.681687+00:00 (run 50181932425, evening); rules version `6297a0070471`.
- Canonical record `data.json`: 14,908,081 bytes, SHA-256 `e4dec44eb4f0b15d4e387b9fa534b2216bf9a441b0b619e21ad6c2bbe589785a`.
- `picks.json`: 44,551 bytes, SHA-256 `51ed899c00e5b76c8e784708d1756ac5a016fc60a75a9ffd374be946ae380e8f`.
- This file renders `brief.json` (241,604 bytes, SHA-256 `0f403baca2e0b6f56a10ca3c7f2ee38edd5b4909cab17784ced65d91ae718926`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/50181932425.

## 2. Service state

- Run status: **degraded**; problems: universe_cached: Live listings refresh unavailable; using Nasdaq listings captured 2026-12-16 (maximum age seven days).; mail delivered.
- Delivery: Published 6:20 PM ET on Thu 17 Dec, 125.6 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Fri 18 Dec, 9:30 AM ET). (slot `after_primary`, 125.6 minutes after completion).
- Next publication (`service.expected`): the next session is 2026-12-18; it completes at 2026-12-18T16:15:00-05:00; primary slot 2026-12-18T18:16:00-05:00; retry slot 2026-12-18T20:16:00-05:00; recovery limit 2026-12-21T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2026-12-18; entry window 2026-12-18T09:30:00-05:00 to 2026-12-18T10:00:00-05:00; the morning collection starts at 2026-12-18T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-12-17T23:20:36.681687+00:00; 4,733 of 4,744 intended stocks ready (acceptance `degraded`); 3,495 measured, 11 stale.
- Stale tolerance: `tolerated` (11 stale against a limit of 47). Stale: AYTU, BEBE, BMHL, CHNR, IRDM, KELYB, LIVE, MGN, NCEW, PETZ, PLRZ.
- Seed: None of the 11 stale stocks is on the seed alone; each is in the directory this run selected from.
- Follow-up: The 2026-12-16 publication's 11 stocks without a 2026-12-16 bar, read again from this run's split-adjusted fetch: 11 now carry a 2026-12-16 bar (11 with zero volume); 9 would not have been listed; 2 fall under the $3 session-close policy. A late bar is the bar the provider served at this run's check; it never becomes a signal, plan or ticket.
- Minute bars: No plan's first day needed its minute bars tonight; minute bars are retained for 7 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-12-17T23:20:36.681687+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 2 of 2 reads accepted, verdict `complete`. Chart reader cost: 2 calls for 2 names, 2 replies; 17,299 input tokens (9,179 uncached, 4,060 written to the cache, 4,060 read from it) and 924 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 0 feasible, 2 requested of 12; selected: AD (research_ranked), KWY (research_rotating).
- Admission: 1164 reaction candidates, 480 admitted to the trade band and the chart reads (470 by the 4% scan, 10 by the dollar scan on a range-expansion, higher-volume day); 684 came through the dollar scan alone without one and are research only. Of the 185 mechanical A-band names without a veto, 37 are admitted and 148 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `not_applicable`): Earnings: no ticket to check.
- Candidate checks (flags only) for 50 of 50 names: 3 listed setups, 2 reviewed bursts, 35 discovery-admitted A+/A bursts, 10 also-quiet coils. SEC merger, tender or deal filings flagged for 6 (RYTM, AD, RARE and 3 more); a material 8-K item for 2 (RYTM, AD); the iex bar differs past the cross-check tolerance (a flag, no block) for 45 (RYTM, PERI, ZIM and 42 more). Unknown, and unknown is never clear: the earnings date of 13. A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a RED market: 1164 reaction candidates discovered, 0 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 1164 market gate: the regime admits no new longs. Anticipation: 805 momentum names, 240 quiet, 11 passing the coil checks, 3 listed, 0 tickets. Listed setups stopped at: 3 market gate: the regime admits no new longs. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: CON came closest at A+ 10.0: dollar scan alone, without a range-expansion, higher-volume day: research only, no ticket and no chart read.

## 3. Market regime

- Verdict **RED** for 2026-12-17: size multiplier 0.00; grades the regime admits to a ticket: none. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: 10-session ratio 0.93 (1686 up, 1809 down) < 1.0: more breakdowns than breakouts
- Counts over 3,495 measured stocks (4,744 intended, 4,733 with a session bar, 1,238 under the $3.00 session close floor): up 4% 470, down 4% 20; up/down 25% in a quarter 766/827; up/down 25% in a month 132/75; up/down 50% in a month 29/11; up/down 13% in 34 days 1,067/1,480; 34.1% above the 40-day average.
- Ratios: 5-session 1.67 (1,125 up, 675 down, unrounded 1.6667); 10-session 0.93 (1,686 up, 1,809 down, unrounded 0.932). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 3,495 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 20 | at or over | 376.4 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 0.93 | under | 1 | 1, not scaled | yes | yes | no |
| ratio_5d_red | red | ratio_5d 1.67 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | no | no | no |
| ratio_10d_yellow | yellow | ratio_10d 0.93 | under | 2 | 2, not scaled | yes | no | yes |
| up50_month_hot | yellow | up50_month 29 | over | 10.8 | 20 of 6,500 | yes | no | yes |

- GREEN needs all five rules quiet: fewer than 376.4 names down 4% today (it is 20); a 10-session ratio at or over 2 (it is 0.93: 1,686 up against 1,809 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 1.67, with 20 down against 470 up); and no more than 10.8 names up 50% in a month (it is 29).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: no (the 10-session ratio is -0.07 from the red line and -1.07 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-12-04 87/161 r10 1.21; 2026-12-07 67/306 r10 1.71; 2026-12-08 101/123 r10 1.37; 2026-12-09 261/66 r10 1.45; 2026-12-10 45/478 r10 0.96; 2026-12-11 214/245 r10 0.93; 2026-12-14 69/128 r10 0.80; 2026-12-15 92/185 r10 0.68; 2026-12-16 280/97 r10 0.73; 2026-12-17 470/20 r10 0.93.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $0.00 of the configured $30,000.00; 0 of 4 slots.
- Cut: RYTM (anticipation, no_new_longs): breadth sizes new positions at zero tonight
- Cut: PERI (anticipation, no_new_longs): breadth sizes new positions at zero tonight
- Cut: ZIM (anticipation, withheld): Known cash-acquisition event: ZIM announced an agreement for Hapag-Lloyd to acquire its shares for $35.00 in cash. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket. The manual review is overdue; new entries remain withheld pending a source review.

## 5. Published model tickets (0)

None. The record published no model ticket for the applicable session.

## 6. Admitted trade-band candidates (37 of 185 in the band; 1,164 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2026-12-18, day 2 = 2026-12-21, day 3 = 2026-12-22, day 4 = 2026-12-23, day 5 = 2026-12-24. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 127 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (12 of 37 listed: every ticket and reviewed name, then the first 10 others)

### AD · Array Digital Infrastructure Inc. Common Shares · rank 8 · A 8.50 · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $37.41 (8.25% from $34.56), open $35.86, high $37.57, low $35.51; volume 535,949 (2.09x the prior session, 1.54x its 50-session average), dollar volume $20M; 19.0% over its 20-session average; route both (burst_route).
- Checks: **2** up_run=1 up_closes=1 prior_day_pct=1.08 · **L+** er=0.67 r2=0.9 leg_sessions=16 leg_gain_pct=30 · **Y** breakouts_in_move=1 sessions_since_move_start=19 gain_since_move_start_pct=40.3 · **Nx** prior_day_pct=1.08 prior_range_pct=2.8 negative=no narrow=no median_range_pct=3.9 · **C** base_sessions=3 breakdowns=0 bursts_in_base=0 giveback=0.16 tightness=0.82 base_volume_vs_leg=0.77 base_volume_vs_avg=0.86 · **H+** close_pos=0.92 close_above_open=yes · **RE+** vs_prior_5=1.28 vs_prior_10=1.06 bar_range_pct=5.5 · **VOL** volume_vs_prior=2.09 volume_vs_avg50=1.54 volume_rank_60=8 cv_required=no. Base 2026-12-14 to 2026-12-16, $33.79 to $35.31; extension: close 19.0% vs its 20-SMA, 38.6% over 20 sessions; prior breakouts worked 2 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, A 8.2 (research_ranked); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The burst bar is large, closes near its high (close_pos 0.92), and volume is more than double the prior session on a 16-session linear leg (R2=0.90, ER=0.67) that gained 30%. The 3-session base is tight and orderly with no breakdowns or bursts inside, and the shaded box on the chart confirms a compact, shallow consolidation. The one recorded defect is N-FAIL (the prior day was up 1.08% and not narrow), which costs the A+ but does not disqualify the setup.
  - Reader's main risk (commentary): The move is already 40% from its start and the close sits 19% above the 20-SMA, so extension risk is real if the broader market softens.
  - Reader's entry note (not the ticket): Skip if the open gaps more than 1% above the burst close (37.41) or if the stock opens below the base high (~35.31) and shows no immediate buying interest in the first 15 minutes.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN yes, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $37.45; limit $38.06; stop $36.54 (half_range, 3.99% under the limit); day-2 line $38.91; skip if it opens under $36.66; sell-half $40.80; risk a share at the limit $1.52; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 49 shares, $1,864.94; at the YELLOW size 24 shares, $913.44; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### KWY · Kingsway Corporation Common Stock · rank 705 · A 8.00, final skip · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $7.87 (5.92% from $7.43), open $7.42, high $7.90, low $7.25; volume 483,317 (1.85x the prior session, 6.92x its 50-session average), dollar volume $3.8M; -4.0% over its 20-session average; route burst (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-7.01 · **L** er=0.3 r2=0.79 leg_sessions=27 leg_gain_pct=10.3 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=5.9 · **N** prior_day_pct=-7.01 prior_range_pct=7.9 negative=yes narrow=no median_range_pct=4.8 · **Cx** base_sessions=31 breakdowns=4 bursts_in_base=2 giveback=2.1 tightness=1.56 base_volume_vs_leg=2.1 base_volume_vs_avg=1.27 · **H+** close_pos=0.95 close_above_open=yes · **RE+** vs_prior_5=1.05 vs_prior_10=1.05 bar_range_pct=8.3 · **VOL+** volume_vs_prior=1.85 volume_vs_avg50=6.92 volume_rank_60=1 cv_required=yes. Base 2026-11-03 to 2026-12-16, $7.38 to $10.40; extension: close -4.0% vs its 20-SMA, -4.8% over 20 sessions; prior breakouts worked 1 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, skip 4.5 (research_rotating); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The consolidation box spans 31 sessions with 4 recorded 4%-plus breakdowns and a giveback of 2.1x the leg — the chart confirms this: the shaded region from early November through mid-December is a visible downtrend with wide, overlapping red bars, multiple sharp drops, and two counter-trend bursts inside it, not a tight sideways base. The prior leg itself (late September to early November) is a declining move, not an upward advance, so the burst is coming off a declining base within a larger downtrend. The signal bar closes near its high on massive volume, but it is a bounce off multi-month lows inside a deteriorating structure, not a burst from an orderly consolidation.
  - Reader's main risk (commentary): The base is a 31-session declining channel with four breakdowns and heavy giveback; any follow-through is likely to be absorbed by overhead supply from the entire base region above.
  - Reader's entry note (not the ticket): Skip if the open is below the burst-day close of 7.87 or if the first 30 minutes show any reversal back into the prior session's range.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $7.89; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $8.18; skip if it opens under $7.71.
- Plan rule refusal: ticket withheld: no limit above the $7.89 buy stop keeps a stop inside his 4% line — the burst day's low $7.25 caps the limit at $7.55, at or under that buy stop; the bar's midpoint $7.58 caps the limit at $7.89, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### IRWD · Ironwood Pharmaceuticals Inc. Class A Common Stock · rank 13 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $6.20 (5.26% from $5.89), open $5.86, high $6.24, low $5.76; volume 4,136,449 (1.50x the prior session, 1.46x its 50-session average), dollar volume $25.6M; 10.3% over its 20-session average; route burst (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.81 · **L+** er=0.86 r2=0.77 leg_sessions=22 leg_gain_pct=77.7 · **Yx** breakouts_in_move=3 sessions_since_move_start=32 gain_since_move_start_pct=79.2 · **N+** prior_day_pct=-2.81 prior_range_pct=2.9 negative=yes narrow=no median_range_pct=4.6 · **C** base_sessions=10 breakdowns=0 bursts_in_base=0 giveback=0.28 tightness=0.79 base_volume_vs_leg=0.86 base_volume_vs_avg=1.11 · **H+** close_pos=0.92 close_above_open=yes · **RE+** vs_prior_5=1.22 vs_prior_10=1.22 bar_range_pct=7.7 · **VOL** volume_vs_prior=1.5 volume_vs_avg50=1.46 volume_rank_60=9 cv_required=no. Base 2026-12-03 to 2026-12-16, $5.60 to $6.44; extension: close 10.4% vs its 20-SMA, 29.7% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $6.22; limit $6.25; stop $6.00 (half_range, 4.00% under the limit); day-2 line $6.45; skip if it opens under $6.08; sell-half $6.75; risk a share at the limit $0.25; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 300 shares, $1,875.00; at the YELLOW size 150 shares, $937.50; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### RARE · Ultragenyx Pharmaceutical Inc. Common Stock · rank 15 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $19.69 (6.09% from $18.56), open $18.80, high $19.70, low $18.74; volume 1,808,734 (1.06x the prior session, 0.55x its 50-session average), dollar volume $35.6M; 6.7% over its 20-session average; route burst (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.32 · **L** er=0.25 r2=0.83 leg_sessions=60 leg_gain_pct=52.4 · **Yx** breakouts_in_move=5 sessions_since_move_start=57 gain_since_move_start_pct=36.6 · **N+** prior_day_pct=-2.32 prior_range_pct=3.2 negative=yes narrow=no median_range_pct=3.8 · **C** base_sessions=5 breakdowns=0 bursts_in_base=0 giveback=0.24 tightness=0.83 base_volume_vs_leg=0.47 base_volume_vs_avg=0.59 · **H+** close_pos=0.99 close_above_open=yes · **REx** vs_prior_5=0.89 vs_prior_10=0.52 bar_range_pct=4.9 · **VOL** volume_vs_prior=1.06 volume_vs_avg50=0.55 volume_rank_60=51 cv_required=no. Base 2026-12-10 to 2026-12-16, $18.03 to $19.69; extension: close 6.7% vs its 20-SMA, 11.1% over 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $19.71; limit $20.02; stop $19.22 (half_range, 4.00% under the limit); day-2 line $20.48; skip if it opens under $19.30; sell-half $21.48; risk a share at the limit $0.80; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 93 shares, $1,861.86; at the YELLOW size 46 shares, $920.92; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### SOLS · Solstice Advanced Materials Inc. Common Stock · rank 16 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $73.68 (4.38% from $70.59), open $71.84, high $73.83, low $71.71; volume 1,877,457 (1.22x the prior session, 0.89x its 50-session average), dollar volume $138.3M; 8.4% over its 20-session average; route both (burst_route).
- Checks: **2** up_run=1 up_closes=2 prior_day_pct=2.95 · **L** er=0.47 r2=0.42 leg_sessions=21 leg_gain_pct=31.8 · **Y+** breakouts_in_move=0 sessions_since_move_start=29 gain_since_move_start_pct=33.9 · **Nx** prior_day_pct=2.95 prior_range_pct=3 negative=no narrow=no median_range_pct=4.1 · **C** base_sessions=8 breakdowns=1 bursts_in_base=0 giveback=0.33 tightness=0.85 base_volume_vs_leg=0.75 base_volume_vs_avg=0.75 · **H+** close_pos=0.93 close_above_open=yes · **REx** vs_prior_5=0.5 vs_prior_10=0.5 bar_range_pct=2.9 · **VOL** volume_vs_prior=1.22 volume_vs_avg50=0.89 volume_rank_60=31 cv_required=no. Base 2026-12-07 to 2026-12-16, $67.22 to $73.36; extension: close 8.4% vs its 20-SMA, 12.3% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $73.75; limit $74.69; stop $71.71 (burst_low, 3.99% under the limit); day-2 line $76.63; skip if it opens under $72.21; sell-half $80.37; risk a share at the limit $2.98; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 25 shares, $1,867.25; at the YELLOW size 12 shares, $896.28; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### ADIG · ADI Global Distribution Inc. Common Stock · rank 18 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $9.37 (8.32% from $8.65), open $8.69, high $9.52, low $8.54; volume 1,576,956 (1.11x the prior session, 1.52x its 50-session average), dollar volume $14.8M; -0.3% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-7.39 · **L+** er=0.56 r2=0.92 leg_sessions=18 leg_gain_pct=28.6 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=8.3 · **N** prior_day_pct=-7.39 prior_range_pct=10.9 negative=yes narrow=no median_range_pct=8.1 · **Cx** base_sessions=24 breakdowns=7 bursts_in_base=5 giveback=2.38 tightness=1.78 base_volume_vs_leg=3.5 base_volume_vs_avg=1.58 · **H** close_pos=0.85 close_above_open=yes · **REx** vs_prior_5=0.96 vs_prior_10=0.7 bar_range_pct=10.5 · **VOL** volume_vs_prior=1.11 volume_vs_avg50=1.52 volume_rank_60=11 cv_required=yes. Base 2026-11-12 to 2026-12-16, $8.51 to $19.84; extension: close -0.3% vs its 20-SMA, 4.1% over 20 sessions; prior breakouts worked 0 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $9.39; limit $9.40; stop $9.03 (half_range, 3.94% under the limit); day-2 line $9.74; skip if it opens under $9.18; sell-half $10.15; risk a share at the limit $0.37; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 202 shares, $1,898.80; at the YELLOW size 101 shares, $949.40; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### AGEN · Agenus Inc. Common Stock · rank 23 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $7.56 (12.67% from $6.71), open $6.82, high $7.74, low $6.77; volume 977,942 (2.01x the prior session, 1.33x its 50-session average), dollar volume $7.4M; 12.0% over its 20-session average; route burst (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.89 · **L+** er=0.77 r2=0.88 leg_sessions=9 leg_gain_pct=27.8 · **Y** breakouts_in_move=1 sessions_since_move_start=17 gain_since_move_start_pct=27.3 · **N+** prior_day_pct=-2.89 prior_range_pct=5.5 negative=yes narrow=no median_range_pct=6.5 · **Cx** base_sessions=8 breakdowns=2 bursts_in_base=0 giveback=0.57 tightness=0.79 base_volume_vs_leg=0.68 base_volume_vs_avg=0.74 · **H** close_pos=0.81 close_above_open=yes · **RE+** vs_prior_5=1.86 vs_prior_10=1.38 bar_range_pct=12.8 · **VOL** volume_vs_prior=2.01 volume_vs_avg50=1.33 volume_rank_60=15 cv_required=no. Base 2026-12-07 to 2026-12-16, $6.56 to $7.83; extension: close 12.0% vs its 20-SMA, 18.1% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions); first leg of 27.8% in 9 sessions: his '15% plus in 10 days or less'.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $7.58; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $7.86; skip if it opens under $7.41.
- Plan rule refusal: ticket withheld: no limit above the $7.58 buy stop keeps a stop inside his 4% line — the burst day's low $6.77 caps the limit at $7.05, at or under that buy stop; the bar's midpoint $7.25 caps the limit at $7.55, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### AMSF · AMERISAFE Inc. Common Stock · rank 27 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $16.60 (5.06% from $15.80), open $15.76, high $16.66, low $15.66; volume 371,486 (1.04x the prior session, inside the near-volume band, 0.89x its 50-session average), dollar volume $6.2M; -5.6% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.69 · **L+** er=0.72 r2=0.85 leg_sessions=14 leg_gain_pct=14.2 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=5.1 · **N+** prior_day_pct=-0.69 prior_range_pct=2.4 negative=yes narrow=no median_range_pct=3 · **Cx** base_sessions=38 breakdowns=2 bursts_in_base=0 giveback=3.26 tightness=1.41 base_volume_vs_leg=1.12 base_volume_vs_avg=1.03 · **H+** close_pos=0.94 close_above_open=yes · **RE+** vs_prior_5=1.4 vs_prior_10=1.4 bar_range_pct=6 · **VOLx** volume_vs_prior=1.04 volume_vs_avg50=0.89 volume_rank_60=37 cv_required=yes. Base 2026-10-23 to 2026-12-16, $15.57 to $26.61; extension: close -5.6% vs its 20-SMA, -12.3% over 20 sessions; prior breakouts worked 0 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $16.62; limit $16.83; stop $16.16 (half_range, 3.98% under the limit); day-2 line $17.26; skip if it opens under $16.27; sell-half $18.11; risk a share at the limit $0.67; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 111 shares, $1,868.13; at the YELLOW size 55 shares, $925.65; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### ASM · Avino Silver & Gold Mines Ltd. Common Shares (Canada) · rank 31 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.96 (7.61% from $3.68), open $3.77, high $3.97, low $3.73; volume 3,258,825 (1.35x the prior session, 0.88x its 50-session average), dollar volume $12.9M; 2.1% over its 20-session average; route burst (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.81 · **L** er=0.54 r2=0.3 leg_sessions=6 leg_gain_pct=6.8 · **Y** breakouts_in_move=1 sessions_since_move_start=18 gain_since_move_start_pct=15.1 · **N** prior_day_pct=-0.81 prior_range_pct=5.2 negative=yes narrow=no median_range_pct=4.7 · **Cx** base_sessions=39 breakdowns=11 bursts_in_base=6 giveback=4.59 tightness=1.1 base_volume_vs_leg=1.18 base_volume_vs_avg=1.06 · **H+** close_pos=0.96 close_above_open=yes · **REx** vs_prior_5=0.84 vs_prior_10=0.84 bar_range_pct=6.1 · **VOLx** volume_vs_prior=1.35 volume_vs_avg50=0.88 volume_rank_60=29 cv_required=yes. Base 2026-10-22 to 2026-12-16, $3.22 to $5.24; extension: close 2.1% vs its 20-SMA, 2.6% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.98; limit $4.01; stop $3.85 (half_range, 3.99% under the limit); day-2 line $4.12; skip if it opens under $3.88; sell-half $4.32; risk a share at the limit $0.16; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 468 shares, $1,876.68; at the YELLOW size 234 shares, $938.34; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### AUC · ATIF Holdings Limited Ordinary Shares · rank 34 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.70 (34.06% from $2.76), open $2.68, high $3.87, low $2.39; volume 149,401 (1.36x the prior session, 1.20x its 50-session average), dollar volume $0.6M; -40.6% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-17.86 · **L+** er=0.85 r2=0.9 leg_sessions=5 leg_gain_pct=58 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=34.1 · **N** prior_day_pct=-17.86 prior_range_pct=28.6 negative=yes narrow=no median_range_pct=13.8 · **Cx** base_sessions=20 breakdowns=8 bursts_in_base=2 giveback=1.68 tightness=2.03 base_volume_vs_leg=4.2 base_volume_vs_avg=2.12 · **H** close_pos=0.89 close_above_open=yes · **REx** vs_prior_5=0.68 vs_prior_10=0.68 bar_range_pct=40 · **VOL** volume_vs_prior=1.36 volume_vs_avg50=1.2 volume_rank_60=7 cv_required=no. Base 2026-11-18 to 2026-12-16, $2.43 to $8.80; extension: close -40.6% vs its 20-SMA, -54.3% over 20 sessions; price under $5: explosive, wider stops; gain of 34.06% is 15% or more: the worst cell in the only event study, a 36% win rate and -9.3% at 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions); first leg of 58.0% in 5 sessions: his '15% plus in 10 days or less'.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.72; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $3.85; skip if it opens under $3.63.
- Plan rule refusal: ticket withheld: no limit above the $3.72 buy stop keeps a stop inside his 4% line — the burst day's low $2.39 caps the limit at $2.48, at or under that buy stop; the bar's midpoint $3.13 caps the limit at $3.26, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### BRSP · BrightSpire Capital Inc. Class A Common Stock · rank 43 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.09 (5.82% from $2.92), open $2.93, high $3.12, low $2.92; volume 1,884,966 (1.12x the prior session, 0.90x its 50-session average), dollar volume $5.8M; -4.2% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-3.31 · **L** er=0.37 r2=0.66 leg_sessions=7 leg_gain_pct=1.9 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=5.8 · **N** prior_day_pct=-3.31 prior_range_pct=3.8 negative=yes narrow=no median_range_pct=3.7 · **Cx** base_sessions=34 breakdowns=3 bursts_in_base=4 giveback=3 tightness=1.74 base_volume_vs_leg=0.82 base_volume_vs_avg=0.99 · **H** close_pos=0.85 close_above_open=yes · **REx** vs_prior_5=0.86 vs_prior_10=0.7 bar_range_pct=6.5 · **VOLx** volume_vs_prior=1.12 volume_vs_avg50=0.9 volume_rank_60=27 cv_required=yes. Base 2026-10-29 to 2026-12-16, $2.91 to $3.90; extension: close -4.2% vs its 20-SMA, -9.6% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 0 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.11; limit $3.14; stop $3.02 (half_range, 3.82% under the limit); day-2 line $3.21; skip if it opens under $3.03; sell-half $3.37; risk a share at the limit $0.12; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 625 shares, $1,962.50; at the YELLOW size 312 shares, $979.68; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### BXMT · Blackstone Mortgage Trust Inc. Common Stock · rank 44 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $10.95 (8.52% from $10.09), open $9.98, high $10.97, low $9.98; volume 6,943,407 (2.01x the prior session, 1.97x its 50-session average), dollar volume $76M; 4.3% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.89 · **L+** er=0.54 r2=0.87 leg_sessions=12 leg_gain_pct=12.3 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=8.5 · **N** prior_day_pct=-2.89 prior_range_pct=3.4 negative=yes narrow=no median_range_pct=3.1 · **Cx** base_sessions=28 breakdowns=0 bursts_in_base=1 giveback=1.09 tightness=1.15 base_volume_vs_leg=0.75 base_volume_vs_avg=0.94 · **H+** close_pos=0.98 close_above_open=yes · **RE+** vs_prior_5=2.65 vs_prior_10=1.55 bar_range_pct=9 · **VOL** volume_vs_prior=2.01 volume_vs_avg50=1.97 volume_rank_60=4 cv_required=yes. Base 2026-11-06 to 2026-12-16, $9.99 to $11.92; extension: close 4.3% vs its 20-SMA, 3.3% over 20 sessions; prior breakouts worked 0 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $10.97; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $11.39; skip if it opens under $10.73.
- Plan rule refusal: ticket withheld: no limit above the $10.97 buy stop keeps a stop inside his 4% line — the burst day's low $9.98 caps the limit at $10.39, at or under that buy stop; the bar's midpoint $10.48 caps the limit at $10.91, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### 6b. Compact rows (25 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. Every row stopped at stage `market` (market gate: the regime admits no new longs) unless its ticker carries another in brackets. 

| ticker | gain % | vol x | $ vol M | ext % | grade | checks | trigger | limit | stop | sell-half | risk/sh | shares |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BYD | 3.55 | 1.04* | 69.7 | -0.3 | A 8 | 2+ L Y N Cx H+ RE+ VOL | 76.01 | 77.31 | 74.22M | 82.83 | 3.09 | 0/24 |
| DFH | 11.13 | 1.13 | 17.2 | -25.7 | A 8 | 2+ L+ Y+ N Cx H+ REx VOL | 7.21 | withheld | n/a | n/a | n/a | n/a |
| DKNG | 8.15 | 1.16 | 192.9 | 0.1 | A 8 | 2+ L+ Y+ N Cx H+ RE+ VOLx | 17 | withheld | n/a | n/a | n/a | n/a |
| DMRA | 6.29 | 6.54 | 93.8 | 25.1 | A 8 | 2+ L+ Y N+ Cx H+ REx VOL+ | 33.99 | 34.1 | 32.74M | 36.83 | 1.36 | 0/27 |
| EIKN | 17.78 | 1.47 | 2.9 | -1.4 | A 8 | 2+ L+ Y+ N Cx H+ REx VOLx | 5.12 | withheld | n/a | n/a | n/a | n/a |
| GILT | 4.65 | 2.05 | 6.9 | -1.9 | A 8 | 2+ L+ Y+ N Cx H+ REx VOLx | 4.97 | 5.07 | 4.87M | 5.4 | 0.2 | 0/375 |
| GOSS | 9.83 | 1.1 | 1.9 | -8 | A 8 | 2+ L Y N+ Cx H RE VOL | 9.52 | withheld | n/a | n/a | n/a | n/a |
| HPP | 16.42 | 1.25 | 9.5 | 3.7 | A 8 | 2+ L+ Y+ N+ Cx H RE+ VOLx | 7.96 | withheld | n/a | n/a | n/a | n/a |
| MITT | 11.7 | 3.09 | 8.5 | 0.9 | A 8 | 2+ L+ Y+ N Cx H+ RE+ VOL+ | 4.03 | withheld | n/a | n/a | n/a | n/a |
| OCUL | 5.66 | 1.66 | 29.7 | 0 | A 8 | 2+ L+ Y+ N Cx H+ REx VOL | 5.81 | 5.89 | 5.66M | 6.32 | 0.23 | 0/326 |
| REA | 16.72 | 2.3 | 1.7 | -5.3 | A 8 | 2+ L+ Y+ N Cx H+ REx VOL+ | 3.58 | withheld | n/a | n/a | n/a | n/a |
| RGNX | 13.53 | 1.65 | 14 | -2.2 | A 8 | 2+ L+ Y+ N Cx H REx VOL | 7.32 | 7.33 | 7.04M | 7.92 | 0.29 | 0/258 |
| RNA | 14.42 | 2.06 | 3.7 | 2.7 | A 8 | 2+ L+ Y+ N Cx H+ RE+ VOL | 7.24 | withheld | n/a | n/a | n/a | n/a |
| RYAM | 6.8 | 1.04* | 4.1 | -3.1 | A 8 | 2+ L+ Y+ N+ Cx H REx VOLx | 4.89 | 4.92 | 4.73M | 5.31 | 0.19 | 0/394 |
| SII | 4.59 | 1.33 | 13.2 | 0.4 | A 8 | 2+ L+ Y+ N+ Cx H+ REx VOLx | 101.05 | 101.29 | 97.24L | 109.39 | 4.05 | 0/18 |
| SKE | 5.08 | 2.13 | 30 | 1.7 | A 8 | 2+ L+ Y N+ Cx H+ REx VOL | 29.01 | 29.59 | 28.41M | 31.61 | 1.18 | 0/63 |
| SPB | 3.9 | 1.09 | 45.4 | -6.8 | A 8 | 2+ L+ Y+ N+ Cx H+ RE+ VOL | 71.45 | 72.37 | 69.48M | 77.86 | 2.89 | 0/25 |
| SYM | 4.17 | 1.61 | 191.1 | -8.7 | A 8 | 2+ L+ Y+ N+ Cx H RE VOL+ | 32.75 | 33.19 | 31.87M | 35.69 | 1.32 | 0/56 |
| TASK | 6.7 | 6.53 | 9.2 | 3.8 | A 8 | 2+ L Y N+ Cx H+ RE+ VOL+ | 9.89 | 9.94 | 9.55M | 10.74 | 0.39 | 0/192 |
| TDAY | 5.51 | 1.08 | 11.2 | -0.4 | A 8 | 2+ L+ Y N Cx H+ REx VOLx | 6.34 | 6.4 | 6.15M | 6.89 | 0.25 | 0/300 |
| UNIT | 17.68 | 1.71 | 25.7 | 7.9 | A 8 | 2+ L Y N+ Cx H+ RE+ VOLx | 4.28 | withheld | n/a | n/a | n/a | n/a |
| WHWK | 7.67 | 1.41 | 0.7 | 1.2 | A 8 | 2+ L+ Y+ N+ Cx H+ REx VOLx | 3.11 | 3.12 | 3M | 3.37 | 0.12 | 0/625 |
| WK | 4.07 | 1.08 | 73.2 | -3.5 | A 8 | 2+ L+ Y+ N+ Cx H+ REx VOLx | 64.3 | 65.25 | 62.64M | 70.07 | 2.61 | 0/28 |
| XYL | 4.3 | 1.34 | 324.5 | -1.8 | A 8 | 2+ L+ Y N+ Cx H+ RE+ VOLx | 94.78 | 95.98 | 92.15M | 103.29 | 3.83 | 0/19 |
| ZVRA | 5.42 | 2.16 | 9.5 | 3.7 | A 8 | 2+ L+ Y N+ Cx H+ RE VOLx | 9.74 | 9.89 | 9.5M | 10.61 | 0.39 | 0/192 |

## 7. Research tail (1,127 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (148): CON, COR, PLMR, DEO, ITT, VZ, MCK, AJG, ATI, DGX, DPZ, PG, ABM, ADUS, AEE, AEP, AFG, AGO, ALL, ALV, AMZN, APD, ARMK, ATNI, ATO, AVY, AWK, AXP, AZN, AZO, BKNG, BLDR, BOKF, CB, CG, CHDN, CI, CINF, CMPR, CMS, CNI, CNO, COF, CP, CPT, CSX, CVS, CXT, CYTK, DASH, DE, DMAC, DOX, DSGX, DTE, DUK, EHC, EMN, ENSG, EVRG, FANG, FERG, FIS, FLUT, FRT, GATX, GBX, GPC, HIG, HII, HON, HURN, HXL, IMNM, IMO, INDB, IPAR, J, JAZZ, JOE, KNF, KNSL, LEA, LIF, LRN, LTC, LVS, MAIN, MAR, MCD, MCY, MDLZ, MET, MGRC, MHO, MSGK, MTH, NEM, NHI, NNI, NOW, NSC, NSSC, NVS, O, ODFL, OGS, OKE, PBH, PH, PM, PNC, PNTG, POST, PRKS, PSMT, RBC, REG, ROCK, SBUX, SCHW, SFBS, SKWD, SKYW, SMP, SNA, SO, SPG, SPNT, TEAM, TOL, TRGP, TRV, TTWO, TXT, UFPI, UNP, USLM, UVE, WAY, WEC, WLFC, WLK, WM, WMT, WTFC, XOM, XPO
- mechanical grade B, below the trade band (295): BCO, PFGC, ASND, CBOE, CME, ICE, LIVN, INDP, AMGN, AVEX, CARL, FCN, LH, WEN, HWM, PLX, WD, AAPL, ACGL, AFL, AU, BMO, BUR, CCB, CVX, DBD, DHI, DORM, DRTS, EBS, EG, EIX, FNF, GWRE, KBH, LIFE, LMT, LNT, LYB, MSFT, MZTI, NBIX, OMC, PRI, PRU, RC, RRR, SPSC, SR, SRE, SWMR, CHTR, CLMB, CLX, CR, EXPO, IDXX, MNKD, RHLD, WWD, MMYT, AAOI, ABBV, ABG, ADAM, ADBE, ADI, ADSK, AEM, AHR, ALEC, ALGT, ALHC, ALIT, ALLE, ALMU, AMAT, AMPL, AN, AON, AOS, APEI, APPS, ARQQ, ARRY, ASO, ASTE, ASTS, AVAV, AVBP, AWR, AXON, AXTI, BBNX, BFAM, BL, BLNK, BNY, BRO, BWXT, BXP, CAH, CASY, CBRE, CBRL, CE, CHRW, CLB, COKE, COST, CPAY, CRH, CSCO, CSW, CTAS, CTNM, CVI, CW, DAL, DD, DDOG, DINO, DOV, DRI, DXCM, DXPE, ECL, EFOR, EGP, ELF, EME, ENPH, EPAM, ERIE, ESS, ETON, ETR, EXP, FEAM, FND, FSLR, GD, GL, GLXY, GNE, GNK, GPI, GRRR, GWW, HALO, HCA, HD, HEI, HELE, HGV, HLT, HSY, IA, IBEX, IDA, IDR, IDT, IDYA, INFU, ITW, JAN, JBTM, JILL, KAI, KDP, KFRC, KKR, KLAC, KMB, KROS, KRYS, LAD, LADR, LAW, LEN, LFUS, LGIH, LHX, LII, LLY, LOPE, LOW, LQDT, LRMR, LULU, LZM, MA, MAMA, MAN, MATX, MEI, MGM, MIDD, MNDY, MO, MPC, MRX, MSI, MSM, MUX, NOC, NP, NSIT, NSP, OBX, OMF, ONDS, OPLN, ORA, ORLY, OSIS, OSK, PBF, PEG, PEP, PFG, PFSI, PGR, PHM, PNR, PODD, PPCB, PSX, PTLO, QNT, RACE, RCBC, RDVT, RGA, RIGL, RJET, RJF, RLMD, ROOT, ROP, RS, RUN, SA, SBC, SCHL, SENS, SGP, SI, SKY, SKYD, SLB, SLG, SN, SPRY, SRTA, SWK, SYF, SYK, TARS, TDY, TEL, TGB, THO, TKR, TMO, TMUS, TNET, TRN, TROW, TSLA, TXN, UAL, ULTA, UMAC, UNH, UTL, VLO, VLTO, VOR, VOYA, VSTM, WAB, WCC, WDFC, WEX, WFC, WHR, WPM, WSC, WVE, WYNN, XE, XNCR, XRN, ZTS
- mechanical grade C, below the trade band (224): AUR, CCS, DMC, EVLV, FMC, GUT, IBKR, IE, JBSS, LEU, LTBR, MCRI, MPLT, NLST, NMAX, OBIO, QSPC, RIO, STDN, TFII, UEC, UNF, ACCV, AII, AMP, AX, CAMP, CASK, CHKP, CPA, CSGP, CUBI, CWH, CXDO, FBYD, FDXF, FIZZ, FRHC, FRO, FTDR, GOLF, GSHD, HLNE, HSTM, INSW, ISRG, KMX, KXIN, LIN, MELI, NTLA, NTRS, PDFS, PL, PLNT, PPG, PSA, PTRN, RH, RKLB, SPTX, TAP, TEN, TRDA, TRT, TSHA, TTAN, URI, VC, VRTS, WAL, WAT, WELL, WOR, WTW, AKAM, REGN, BG, CRSP, LIME, MGTX, NNE, ACDC, ADP, AEHR, AFCG, AIR, ALC, AMBQ, AMSC, ANET, ANGI, AOSL, APMD, ARES, ATEX, ATLC, AURA, AVGO, BAND, BDC, BFH, BGIN, BHE, BLK, BLMN, BNAI, BOOT, BR, BRVE, BX, CDNL, CENX, CMCO, COCO, CTRN, CVEO, D, DFIN, DG, DIOD, DNA, DTIL, EEFT, ENR, EQPT, ESAB, EXR, EXTR, FBNC, FDX, FISV, FTAI, FWRD, GENB, GFF, GMRS, GS, GXO, H, IAM, IBP, INIO, INTC, INTU, ITRI, JLL, KGEI, KSS, KYMR, LB, LPTH, LYEL, MANE, MASS, MAZE, META, MGNI, MHK, MKSI, MMM, MOBI, MPWR, MRAM, MRNA, MTZ, MWH, NEE, NOVT, NUE, NVTS, NXST, OLED, OLLI, OLMA, ONTO, OOMA, OPRX, PACS, PAL, PAYX, PLTR, POET, POWI, PRAX, PTON, PWR, QTTB, QTWO, RBRK, REF, RIG, RMIX, RSG, SHAK, SIG, SILC, SPGI, SPIR, SRPT, STX, SVCO, TCX, TDG, TGTX, THC, TIC, TPG, TRAX, TREO, TRI, TRNS, TRXB, TSAT, TSCO, USDE, VCTR, VIK, VRT, VSH, WDC, WHD, WING, WWW
- quality veto: not_linear (256): CACI, AIT, ANDE, ARCB, BKV, BLSM, BMNR, BNTC, CIM, CLW, COIN, COP, CRCL, CRM, CRSR, CTVA, DVA, EAF, EOG, GBFH, GE, GGB, HQ, HSBC, IFF, INCY, IOT, JBHT, JPM, LPLA, MAA, MGA, PLD, PS, RNR, SHOP, SPCX, SPT, TGS, TRNO, UFCS, UVV, VOGX, VRTX, WBTN, WDAY, XXI, ZBIO, VSTS, ATEC, CF, FDMT, GRBK, LSTR, MSTR, MTB, PCVX, STTK, SVRA, VTOL, DYN, AA, AGPU, APO, ARCT, ARW, ASTH, ASYS, AVAH, AVT, BA, BTGO, BULL, CAKE, CAMT, CDNS, CHPT, CLOV, CNC, CRDO, DELL, DK, DKS, ELV, EPC, ERO, ESI, EXPE, FELE, FET, FSS, GLW, GOOG, GOOGL, HBM, HCC, HCI, HIMS, HOOD, HRMY, HUBB, HUBG, INBX, KODK, KRMD, LDOS, LECO, LMAT, LOGI, LRCX, MEDP, MLYS, MS, MYE, NGVT, NPO, NUTX, NVDA, NVGS, NVMI, OFS, ON, ORIC, OUST, PARR, PENG, PHAT, Q, QCOM, ROK, RXRX, SAH, SAIL, SB, SCCO, SDRL, SHW, SKIL, SMCI, SNEX, STLN, STRA, SUJA, SXI, TDS, TECK, TEX, TPL, UMC, V, VAC, VIRT, VNO, VTR, WBI, ZBRA, ZD, ZUMZ, RBLX, ABCL, AFRM, CMI, CNXC, CRNC, ECHO, ENVA, HHH, KEYS, LNG, MTRX, ODTX, OSCR, PI, QSR, ROG, SAIA, SCTX, SPWR, SUNB, UNM, UPST, WTS, YHGJ, ALNT, AMG, APPF, ASPE, AVX, BCAX, COHR, COHU, CRWD, DAVE, EDRY, EVH, EXPD, FLS, FORM, FTK, GFS, IOND, JCI, KALU, KRSA, LGND, LTRX, MCHP, MTSI, NREF, NTCT, NXPI, RMD, SDGR, SIF, SITM, SJT, SNPS, SNX, SSNC, STC, TEM, TER, VIAV, ZETA, ACB, ACLS, AWI, CIEN, DLR, HPE, IBM, KLIC, MYRG, TTI, ALAB, CBRS, FPS, GENC, MRVL, MXL, NNBR, OCC, RDDT, RMBS, SNDK, TWST, VECO, VICR, XMTR, ZS, CLNN, ELMT, ABLV, CRWV, FRNM, SABS
- quality veto: up_days (45): ENLT, CCJ, CSV, ATTO, CEG, HNGE, IRMD, NTAP, WOLF, GPRE, CCI, FEIM, ORCL, LSCC, ACRS, ALMR, AMT, CBIO, COAG, EFXT, FENC, FLEX, FROG, IRLA, JBL, LFTO, LITE, NET, SYRE, XENE, ADTN, ANT, KARD, TROO, ANRO, MAAS, RUM, AVR, CHEF, IMTX, NANO, XNDU, LGN, NBIS, WYFI
- mechanical grade skip, below the trade band (139): ACMR, ADRX, AGLT, ALB, ALG, AMKR, APTV, AXSM, BBGI, BFLY, C, CAT, CLPT, CRS, EAT, ENS, ETN, GBC, KN, KWR, LNC, MPTI, NAVI, NCT, NKTR, NN, PMN, QUBT, STE, STT, TSSI, USAR, VMI, WERN, AGL, APH, BJRI, CXW, DLTR, FRPT, GNRC, HRI, INTA, JKHY, MU, RFIL, ROAD, WW, ZIP, MSGR, AIIO, BRUN, DFSC, DY, HNRG, OKLO, PKOH, RGTI, RVMD, SION, ABNB, AMBA, AMD, AVRX, AYI, BHVN, BLZE, CDW, CROX, CSL, CTY, DNTH, DPC, ECG, EFX, ENTG, FTNT, HMH, MCO, MFP, NFE, NTSK, PANW, PCTY, PTGX, RIOT, RYZ, SAM, SEZL, TOYO, UPBD, UPS, UTHR, VRCA, VSEC, ADUR, ALGM, APLD, CGEM, DOCN, DUOL, INOD, IONQ, KYTX, LCID, MOVE, PLXS, QBTS, RAPP, RCUS, TSEM, TTMI, URGN, VATE, VPG, WATT, YARW, FN, SANM, TYRA, AEIS, AGX, HUM, NRGV, OCS, OPTX, SHAZ, ALM, AMPX, AVTX, CIFR, CLSK, FIX, HY, ICHR, IREN, KGS, STRL, HUT
- quality veto: up_days, not_linear (20): HONA, CORT, GLBS, MDB, MRVI, QMCO, BE, BLSH, CULP, ESLT, OABI, VST, GEV, UHS, FRVO, GH, KLRA, P, SMTC, TLN

## 8. Setting up (anticipation): 3 listed, 10 also quiet

Of 805 momentum names, 240 quiet, 11 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### RYTM · Rhythm Pharmaceuticals Inc. Common Stock · listed 1 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $127.82 (-0.15% today); setups TI65, MDT; compress 0.36, tight days 4, quiet days 7, volume ratio 3.58, ADR 3.3%, extension 1.06; box $122.51 to $129.00 over 5 sessions (2026-12-11 to 2026-12-17).
- research levels (record; no order is offered at them): trigger $129.13; limit $130.42; stop $127.03 (lowest low of the last 3 sessions, 2.60% under the limit); gap check above $130.38; sell-half $139.46; risk a share at the limit $3.39; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 22 shares, $2,869.24; at the YELLOW size 11 shares, $1,434.62; no new longs: the size multiplier is 0.
- No ticket: breadth sizes new positions at zero tonight (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $127.82
- Event registry: not_in_registry.

### PERI · Perion Network Ltd. Ordinary Shares · listed 2 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $11.61 (0.00% today); setups TI65, MDT; compress 0.37, tight days 5, quiet days 6, volume ratio 2.32, ADR 0.9%, extension 1.03; box $11.59 to $11.70 over 3 sessions (2026-12-15 to 2026-12-17).
- research levels (record; no order is offered at them): trigger $11.72; limit $11.84; stop $11.59 (lowest low of the last 3 sessions, 2.11% under the limit); gap check above $11.84; sell-half $12.66; risk a share at the limit $0.25; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 300 shares, $3,552.00; at the YELLOW size 150 shares, $1,776.00; no new longs: the size multiplier is 0.
- No ticket: breadth sizes new positions at zero tonight (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $11.61
- Event registry: not_in_registry.

### ZIM · ZIM Integrated Shipping Services Ltd. Ordinary Shares · listed 3 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $32.65 (-0.37% today); setups TI65; compress 0.68, tight days 3, quiet days 6, volume ratio 0.90, ADR 2.2%, extension 1.04; box $31.61 to $32.91 over 8 sessions (2026-12-08 to 2026-12-17).
- research levels (record; no order is offered at them): trigger $32.94; limit $33.27; stop $31.71 (lowest low of the last 3 sessions, 4.69% under the limit); gap check above $33.30; sell-half $35.58; risk a share at the limit $1.56; the plan rule refused it, so no model size is stated.
- No ticket: Known cash-acquisition event: ZIM announced an agreement for Hapag-Lloyd to acquire its shares for $35.00 in cash. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket. The manual review is overdue; new entries remain withheld pending a source review. (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $32.65
- Event registry: review_required; review overdue.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| TREE | TI65/MDT | 39.98 | 0.58 | 5 | 0.69 | 41.64 | 39.06 | 6.6 | stop wider than 4% |
| TU | TI65 | 9.60 | 0.74 | 4 | 0.53 | 9.98 | 9.54 | 4.6 | stop wider than 4% |
| ONT | TI65 | 21.68 | 0.58 | 3 | 0.68 | 22.83 | 21.07 | 8.4 | stop wider than 4% |
| PRVA | TI65 | 27.22 | 0.75 | 6 | 1.32 | 27.34 | 26.22 | 4.3 | stop wider than 4% |
| GRDN | DT/TI65/MDT | 51.77 | 0.68 | 4 | 0.99 | 53.36 | 50.01 | 6.7 | stop wider than 4% |
| AMTM | TI65 | 24.19 | 0.70 | 4 | 1.05 | 25.42 | 24.03 | 5.8 | stop wider than 4% |
| LFST | DT/TI65 | 14.69 | 0.60 | 7 | 0.90 | 15.12 | 14.47 | 4.5 | stop wider than 4% |
| CGON | DT/TI65 | 78.57 | 0.71 | 4 | 0.78 | 81.44 | 75.42 | 8.0 | stop wider than 4% |
| PRCT | TI65/MDT | 28.72 | 0.90 | 4 | 0.96 | 30.28 | 28.31 | 7.0 | failed compress |
| BBIO | TI65/MDT | 92.11 | 0.67 | 7 | 1.17 | 92.95 | 90.00 | 3.3 | failed up_run |

## 9. Open model plans (0)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.


## 10. Model record

- Scorecard: 34 plans in 60 sessions (2026-09-23 to 2026-12-17): 6 settled (2 wins, 4 losses, 0 even), 0 open, 0 pending, 1 uncertain, 21 not filled, 6 unmeasured; sum of R -0.02.
- Readable as a rate: **no** (needs 20 settled); win rate n/a, average R n/a, median R n/a. These are model plans walked on bars, not trades, and no edge is established.
- How it is counted: from bars alone, a model and not a brokerage record: a daily bar books a fill only at the next open at or over the trigger and at or under the limit; a day that reaches the trigger after the open is read again from that session's retained minute bars, which book a fill in the first 30 minutes at the trigger (or the crossing minute's open over it), none after it, and leave a crossing minute that cannot order the fill against the limit or the stop uncertain; without those minutes such a day, whether or not its low also reached the stop, and an open past the limit or under the skip line that could still have filled are uncertain, counted here and in no rate; a fill at the open whose day then reaches the stop is booked at exactly the stop; the published stop is one R on the whole position, every sale weighted by the whole shares it sold; with complete bars, settled by day 5
- The model record counts 34 tickets issued from 2026-10-08 through 2026-12-09: 28 distinct setups, and 6 tickets that issued a setup again on a later night.
- By ticket: 6 settled, 1 uncertain, 21 not filled, 6 missing or stale bars. By setup: 6 settled, 1 uncertain, 17 not filled, 4 missing or stale bars.
- Issued more than once: OGN anticipation 2 times (2026-10-27 to 2026-10-28); MFIC anticipation 4 times (2026-11-09 to 2026-11-13); UTZ anticipation 2 times (2026-11-10 to 2026-11-11); AWK anticipation 2 times (2026-12-08 to 2026-12-09). No ticket that was later issued again has a fill known, so re-issues raise the ticket counts and add nothing to the sum of R.
- The 6 settled tickets sum to -0.02R (2 wins, 4 losses, 0 breakeven). Below 20 settled tickets the record prints no rate.
- The tickets were sized against 3 model accounts: $10,000 at 0.5% risk (2 tickets, 1 settled, +0.41R, +$2.24 in model dollars); $2,000 at 0.5% risk (8 tickets, 1 settled, +3.02R, +$5.25 in model dollars); $30,000 at 0.5% risk (24 tickets, 4 settled, -3.45R, -$102.60 in model dollars).
- A sum of R is not a sum of dollars: R counts each ticket as one unit whatever its size. The settled tickets sum to -0.02R and to -$95.11 in model dollars.
- 4 settled tickets ended on a stop. As the model books them, a stop first reached inside a session at exactly the stop price, the sum is -3.45R (-$102.60). With the same exits at the stop day's close it is -5.51R (-$163.37): what holding to the close would have been, not a fill estimate. At the stop day's low, a worst-case bound, it is -6.85R (-$203.08).
- Under those readings the settled sum is -0.02R as booked, -2.08R at the closes and -3.42R at the lows.
- VIK 2026-11-04: the retained minute bars first reach the stop at 09:58 ET, in a minute that opened at $88.26 with a low of $88.09; at that low the ticket reads -1.03R.
- 2 settled tickets held 1 share and sold it whole at the half-sale step, because 1 share cannot be halved: SN +0.41R, EXEL +3.02R. Walked over the same bars at 2 shares: SN +0.22R, EXEL +2.62R. With those readings the settled sum is -0.61R.
- 1 ticket is uncertain: the bars cannot say whether it filled, and it is in no sum. MCS 2026-10-28 reads -0.91R if filled at its $28.75 limit and -0.88R if filled at its $28.47 trigger. These are bounds, not results.
- 3 counted tickets were withdrawn by a later run of their own session and stay in the record and in these counts: MG 2026-10-08, SN 2026-10-08 (settled, +0.41R), ZIM 2026-10-09.
- Model-record block (version 1): 34 tickets; settled 6, open 0, pending 0, uncertain 1, not_filled 21, unmeasured 6, unreadable 0, unscored 0; sum of R -0.02. Computed by the evening run from that run's fetched bars; its ticket count, bucket counts and sum of R are held to the record's scorecard, the rest is carried as computed.
- Model record, definitions: A ticket is one night's order for one stock. The scorecard counts every retained ticket once.
- Model record, definitions: A setup is a chain of tickets of one ticker and kind: a ticket continues the chain when it was issued within 5 sessions after the ticket before it and that one has no fill known (not filled, awaiting its first session, or without bars). A setup's bucket is its last ticket's.
- Model record, definitions: An era is the tickets sized against one model account (equity and risk percent).
- Model record, definitions: R is a settled ticket's model result over its risk at the model entry (the entry less the published stop, on the whole position), every sale weighted by the whole shares it sold. It counts each ticket as one unit whatever its size.
- Model record, definitions: Model dollars are a settled ticket's sale prices less its model entry, times the shares sold.
- Model record, limits: A model from bars alone, not a brokerage record: no fees, spread, slippage, tax or real execution is measured, and nothing here knows what anyone holds.
- Model record, limits: Minute bars are retained only for a first day the daily bar could not place, so a stop day usually has its daily bar alone and its range stays between that day's low and the stop.
- Model record, limits: A ticket's account is the publishing record's own, the previous brief's for the same evidence id, or the seed read off the publications in git; an account none of them gives is not guessed.
- Model-record tables: not printed here, to keep this file within its bound; brief.json carries every one.
- Pick ledger (picks.json): 34 picks over 28 distinct tickers; repeated: MFIC x4, AWK x2, OGN x2, UTZ x2; by kind anticipation 31, burst 3; by regime at the pick yellow 34; picks in the scorecard window 34 against 34 plans counted. A pick is one published model ticket; the same stock listed on several nights is several picks, and each counts as its own plan in the scorecard. Picks made under different archived accounts are sized differently; a pick carries its shares, not the account it was sized for.

| picked | ticker | kind | regime | shares | trigger | limit | stop |
|---|---|---|---|---|---|---|---|
| 2026-12-09 | IDXX | anticipation | yellow | 1 | 730.57 | 737.88 | 714.22 |
| 2026-12-09 | AWK | anticipation | yellow | 7 | 159.46 | 161.05 | 155.89 |
| 2026-12-08 | CLX | anticipation | yellow | 9 | 114.74 | 115.89 | 111.94 |
| 2026-12-08 | AWK | anticipation | yellow | 8 | 159.46 | 161.05 | 156.49 |
| 2026-12-07 | MAR | anticipation | yellow | 3 | 429.82 | 434.12 | 422.08 |
| 2026-12-04 | PERI | anticipation | yellow | 125 | 11.37 | 11.48 | 11.18 |
| 2026-12-04 | DRI | anticipation | yellow | 3 | 247.07 | 249.54 | 239.58 |
| 2026-12-04 | ALH | anticipation | yellow | 34 | 26.70 | 26.97 | 25.89 |
| 2026-12-03 | MDLZ | anticipation | yellow | 16 | 67.61 | 68.29 | 66.03 |
| 2026-12-02 | SYNA | anticipation | yellow | 11 | 118.11 | 119.29 | 115.95 |
| 2026-12-02 | SIGI | anticipation | yellow | 9 | 105.88 | 106.94 | 102.86 |
| 2026-12-02 | ICE | anticipation | yellow | 5 | 181.74 | 183.56 | 177.07 |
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

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-11-25, 22 days before the measured session 2026-12-17. 1 of 6 unresolved entries are past their review date: ZIM 15 days. Each stays blocked for a SpicyStock ticket; this record does not establish its current status. 1 of the 1177 listed rows (1164 bursts, 3 setting up, 10 also quiet) are in the registry: ZIM (setting up, review_required). A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 1177 listed names, an earnings date was read for 37 and SEC filings for 50 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2026-12-17); PRTH (cash_acquisition, announced 2026-09-21, review due 2026-12-17); ARX (cash_acquisition, announced 2026-08-13, review due 2026-12-17); BWIN (cash_acquisition, announced 2026-09-14, review due 2026-12-17); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2026-12-02); CCC (cash_acquisition, announced 2026-10-15, review due 2026-12-17).
- Listed and in the registry: **ZIM** (setting up, `review_required`): Known cash-acquisition event: ZIM announced an agreement for Hapag-Lloyd to acquire its shares for $35.00 in cash. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket. The manual review is overdue; new entries remain withheld pending a source review. Source: ZIM to be acquired by Hapag-Lloyd for $35.00 per share in cash (2026-02-16) https://investors.zim.com/news/news-details/2026/ZIM-to-be-Acquired-by-Hapag-Lloyd-for-35-00-per-Share-in-Cash-at-Aggregate-Cash-Consideration-of-Approximately-4-2-Billion-New-Israeli-Company-New-ZIM-to-Acquire-Portion-of-ZIMs-Business/default.aspx. Source: ZIM Form 6-K: Israeli approval application and revised proposal (2026-09-30) https://www.sec.gov/Archives/edgar/data/1654126/000117891326004656/zk2636172.htm. Source: ZIM raises full-year 2026 guidance; identifies pending Hapag-Lloyd transaction (2026-10-06) https://www.sec.gov/Archives/edgar/data/1654126/000117891326004724/exhibit_99-1.htm.
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `not_applicable`; 0 ticket rows; 1,127 of 1,177 listed names had nothing read (an earnings date read for 37, SEC filings for 50).
- Not checked by SpicyStock: company news and press releases, announced earnings dates, offerings and shelf takedowns, FDA and trial dates, halts outside the morning check, delisting notices beyond 8-K item 3.01 on the names checked, index changes, lockup expiries, ex-dividend dates.

## 12. Rules

- Rules digest `6297a0070471`; without the universe membership identity `68b9425552cc` (membership identity `94d1627dafafca5e`): the record's digest nests the universe membership identity, so it moves on any night the selection's membership moves; `digest_without_membership` is the same digest with that identity removed, and moves only when an archived rule changes.
- pipeline: trade_grades ["A+", "A"], yellow_grades ["A+"], max_reads 12, reader_policy "accepted_required_v1", reader_refusal_fraction 0.25, reader_refusal_min 1, stale_tolerance_fraction 0.01, stale_sessions_max 5, min_coverage_fraction 0.5
- plan: entry_below_pct 2.0, entry_above_pct 4.0, skip_gap_pct 8.0, entry_window_minutes 30, assumed_slippage_pct 1.0, limit_rule "stop_constrained", sizing_basis "order_limit", max_stop_pct 4.0, ideal_stop_pct 2.0, stop_risk_multiplier 0.5, gain_ceiling_pct 15.0, extension_hazard_pct 20.0, hazard_multiplier 0.5, sell_half_pct 8.0, abnormal_day_pct 10.0, gap_exit_pct 20.0, sell_half_day 3, no_progress_day 3, trail_from_day 3, final_exit_day 5, allocation_policy "combined_stages_reserved_principal_v1"
- admission: version 1, policy "burst_route_or_dollar_expansion_v1"
- grading: reader_request_version 3
- record: scorecard_min_plans 20, scorecard_sessions 60

## 13. Bounds

- brief.json: 22 candidates in detail, 15 compact, 0 moved to the tail for size. Tickets and reviewed names are always detailed; of the rest, in the stated order, the largest multiple of 4 (or all) is detailed that keeps brief.json within 250000 bytes, and the others are compact rows; only if none can be detailed are compact rows cut, to the largest multiple of 10 that fits, the rest moving to the research tail.
- This file: 12 in detail, 25 compact rows, 0 compact rows left out, 0 research-tail names not named; reviewed names in their short form: no; model-record tables printed: no. Rule: tickets and reviewed names always in detail; then, to stay within 80000 bytes, the model-record tables are given up first, then the other names' detail (largest multiple of 2 that fits), then tail names (multiple of 50), then the reviewed names' check measurements and all but a cut reason of their reader sentences (the short form), then compact rows (multiple of 5); brief.json carries what this file leaves out.
- Research tail: 1127 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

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
