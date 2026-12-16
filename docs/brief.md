# SpicyStock daily brief: measured Wed 16 Dec 2026, plans for Thu 17 Dec 2026

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate RED: size multiplier 0.0; 0 published model tickets for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "Stand aside."

## 1. Identity and binding

- Measured session: 2026-12-16 (open); plans are for **2026-12-17**, entry window 2026-12-17T09:30:00-05:00 to 2026-12-17T10:00:00-05:00 (America/New_York), full session closes 2026-12-17T16:00:00-05:00.
- Published 2026-12-16T23:20:35.258324+00:00 (run 49930345627, evening); rules version `6297a0070471`.
- Canonical record `data.json`: 12,200,131 bytes, SHA-256 `3b65247f891695a090871ea9e41ab56d83f65ec999908afc4a94e228409b65a4`.
- `picks.json`: 44,551 bytes, SHA-256 `51ed899c00e5b76c8e784708d1756ac5a016fc60a75a9ffd374be946ae380e8f`.
- This file renders `brief.json` (233,053 bytes, SHA-256 `f85e6aa9c6d958bf4fd1d3a53dcd2ce2881b96488479814f179aa398143e0c97`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/49930345627.

## 2. Service state

- Run status: **ok**; problems: none; mail delivered.
- Delivery: Published 6:20 PM ET on Wed 16 Dec, 125.6 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Thu 17 Dec, 9:30 AM ET). (slot `after_primary`, 125.6 minutes after completion).
- Next publication (`service.expected`): the next session is 2026-12-17; it completes at 2026-12-17T16:15:00-05:00; primary slot 2026-12-17T18:16:00-05:00; retry slot 2026-12-17T20:16:00-05:00; recovery limit 2026-12-18T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2026-12-17; entry window 2026-12-17T09:30:00-05:00 to 2026-12-17T10:00:00-05:00; the morning collection starts at 2026-12-17T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-12-16T23:20:35.258324+00:00; 4,733 of 4,744 intended stocks ready (acceptance `degraded`); 3,459 measured, 11 stale.
- Stale tolerance: `tolerated` (11 stale against a limit of 47). Stale: BEBE, BRLS, IOR, KELYB, LSTA, LUD, MGN, NCEW, PETZ, PHOE, WLYB.
- Seed: None of the 11 stale stocks is on the seed alone; each is in the directory this run selected from.
- Follow-up: The 2026-12-15 publication's 14 stocks without a 2026-12-15 bar, read again from this run's split-adjusted fetch: 14 now carry a 2026-12-15 bar (14 with zero volume); 13 would not have been listed; 1 falls under the $3 session-close policy. A late bar is the bar the provider served at this run's check; it never becomes a signal, plan or ticket.
- Minute bars: No plan's first day needed its minute bars tonight; minute bars are retained for 7 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-12-16T23:20:35.258324+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 1 of 2 reads accepted, verdict `tolerated`; refused: DGX. Chart reader: 1 of 2 judgements accepted. 1 reply (DGX) refused by reader authority or the discovery contract, within this run's tolerance of 1; that name stays research only, without a ticket. Chart reader cost: 2 calls for 2 names, 2 replies; 17,174 input tokens (9,054 uncached, 4,060 written to the cache, 4,060 read from it) and 788 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 0 feasible, 2 requested of 12; selected: DGX (research_ranked), NYT (research_rotating).
- Admission: 753 reaction candidates, 313 admitted to the trade band and the chart reads (274 by the 4% scan, 39 by the dollar scan on a range-expansion, higher-volume day); 440 came through the dollar scan alone without one and are research only. Of the 165 mechanical A-band names without a veto, 52 are admitted and 113 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `not_applicable`): Earnings: no ticket to check.
- Candidate checks (flags only) for 67 of 67 names: 5 listed setups, 2 reviewed bursts, 50 discovery-admitted A+/A bursts, 10 also-quiet coils. SEC merger, tender or deal filings flagged for 7 (RYTM, DMRC, ECOR and 4 more); a material 8-K item for 4 (RYTM, ECOR, MOD and 1 more); earnings reported after the signal, estimated in or near the hold window, or overdue for 6 (DLTR, CLMT, CUBE and 3 more); the iex bar differs past the cross-check tolerance (a flag, no block) for 58 (RYTM, PERI, JAN and 55 more). Unknown, and unknown is never clear: the earnings date of 10. A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a RED market: 753 reaction candidates discovered, 0 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 753 market gate: the regime admits no new longs. Anticipation: 785 momentum names, 257 quiet, 12 passing the coil checks, 5 listed, 0 tickets. Listed setups stopped at: 5 market gate: the regime admits no new longs. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: DGX came closest at A+ 10.0: accepted reader review missing; mechanical grade retained for research, not a measured setup failure.

## 3. Market regime

- Verdict **RED** for 2026-12-16: size multiplier 0.00; grades the regime admits to a ticket: none. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: 10-session ratio 0.73 (1360 up, 1866 down) < 1.0: more breakdowns than breakouts
- Counts over 3,459 measured stocks (4,744 intended, 4,733 with a session bar, 1,274 under the $3.00 session close floor): up 4% 273, down 4% 94; up/down 25% in a quarter 615/933; up/down 25% in a month 103/88; up/down 50% in a month 25/14; up/down 13% in 34 days 838/1,722; 26.7% above the 40-day average.
- Ratios: 5-session 0.62 (684 up, 1,111 down, unrounded 0.6157); 10-session 0.73 (1,360 up, 1,866 down, unrounded 0.7288). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 3,459 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 94 | at or over | 372.5 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 0.73 | under | 1 | 1, not scaled | yes | yes | no |
| ratio_5d_red | red | ratio_5d 0.62 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | no | no | no |
| ratio_10d_yellow | yellow | ratio_10d 0.73 | under | 2 | 2, not scaled | yes | no | yes |
| up50_month_hot | yellow | up50_month 25 | over | 10.6 | 20 of 6,500 | yes | no | yes |

- GREEN needs all five rules quiet: fewer than 372.5 names down 4% today (it is 94); a 10-session ratio at or over 2 (it is 0.73: 1,360 up against 1,866 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 0.62, with 94 down against 273 up); and no more than 10.6 names up 50% in a month (it is 25).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: no (the 10-session ratio is -0.27 from the red line and -1.27 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-12-03 171/122 r10 1.04; 2026-12-04 84/154 r10 1.20; 2026-12-07 68/296 r10 1.72; 2026-12-08 99/118 r10 1.38; 2026-12-09 254/65 r10 1.46; 2026-12-10 43/474 r10 0.96; 2026-12-11 210/237 r10 0.93; 2026-12-14 66/124 r10 0.80; 2026-12-15 92/182 r10 0.68; 2026-12-16 273/94 r10 0.73.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $0.00 of the configured $30,000.00; 0 of 4 slots.
- Cut: RYTM (anticipation, no_new_longs): breadth sizes new positions at zero tonight
- Cut: PERI (anticipation, no_new_longs): breadth sizes new positions at zero tonight
- Cut: JAN (anticipation, withheld): ticket withheld: at the $36.08 limit, the highest fill the ticket permits, the stop $34.62 is 4.05% away, past his 4% line; the setup stands, the ticket does not
- Cut: LLYVK (anticipation, withheld): ticket withheld: at the $117.28 limit, the highest fill the ticket permits, the stop $111.81 is 4.66% away, past his 4% line; the setup stands, the ticket does not
- Cut: JJSF (anticipation, withheld): ticket withheld: at the $94.68 limit, the highest fill the ticket permits, the stop $90.49 is 4.43% away, past his 4% line; the setup stands, the ticket does not

## 5. Published model tickets (0)

None. The record published no model ticket for the applicable session.

## 6. Admitted trade-band candidates (52 of 165 in the band; 753 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2026-12-17, day 2 = 2026-12-18, day 3 = 2026-12-21, day 4 = 2026-12-22, day 5 = 2026-12-23. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 84 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (14 of 52 listed: every ticket and reviewed name, then the first 12 others)

### DGX · Quest Diagnostics Incorporated Common Stock · rank 1 · A+ 10.00 · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $268.56 (2.18% from $262.82), open $261.44, high $270.08, low $260.46; volume 1,193,057 (1.34x the prior session, 1.19x its 50-session average), dollar volume $320.4M; 1.3% over its 20-session average; route dollar (dollar_expansion); flags biotech.
- Checks: **2+** up_run=0 up_closes=1 prior_day_pct=0.13 · **L+** er=0.41 r2=0.93 leg_sessions=43 leg_gain_pct=19.2 · **Y+** breakouts_in_move=0 sessions_since_move_start=49 gain_since_move_start_pct=18.3 · **N** prior_day_pct=0.13 prior_range_pct=1.6 negative=no narrow=yes median_range_pct=1.9 · **C** base_sessions=6 breakdowns=0 bursts_in_base=0 giveback=0.24 tightness=0.78 base_volume_vs_leg=0.96 base_volume_vs_avg=0.95 · **H** close_pos=0.84 close_above_open=yes · **RE+** vs_prior_5=1.8 vs_prior_10=1.57 bar_range_pct=3.6 · **VOL** volume_vs_prior=1.34 volume_vs_avg50=1.19 volume_rank_60=11 cv_required=no. Base 2026-12-08 to 2026-12-15, $262.42 to $274.88; extension: close 1.3% vs its 20-SMA, 4.8% over 20 sessions.
- Chart reader: fallback; selection blockers: grade_not_admitted; error: src.ReaderAuthorityError: measured defect requires a recorded FAIL or PARTIAL.
- Later gates: GREEN band pass, YELLOW band pass, veto pass, admission pass, reader `fallback`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $268.83; limit $271.31; stop $260.46 (burst_low, 4.00% under the limit); day-2 line $279.30; skip if it opens under $263.19; sell-half $292.95; risk a share at the limit $10.85; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 6 shares, $1,627.86; at the YELLOW size 3 shares, $813.93; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### NYT · New York Times Company (The) Common Stock · rank 170 · A+ 9.00, final B · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $74.41 (2.89% from $72.32), open $71.67, high $74.51, low $71.32; volume 2,036,957 (1.62x the prior session, 0.94x its 50-session average), dollar volume $151.6M; 3.7% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.24 · **L** er=0.22 r2=0.74 leg_sessions=57 leg_gain_pct=19.4 · **Y+** breakouts_in_move=0 sessions_since_move_start=59 gain_since_move_start_pct=20.2 · **N** prior_day_pct=-2.24 prior_range_pct=4.1 negative=yes narrow=no median_range_pct=2.6 · **C~** base_sessions=2 breakdowns=0 bursts_in_base=0 giveback=0.16 tightness=0.95 base_volume_vs_leg=0.66 base_volume_vs_avg=0.74 · **H+** close_pos=0.97 close_above_open=yes · **RE+** vs_prior_5=1.05 vs_prior_10=1.05 bar_range_pct=4.3 · **VOL** volume_vs_prior=1.62 volume_vs_avg50=0.94 volume_rank_60=28 cv_required=no. Base 2026-12-14 to 2026-12-15, $72.29 to $74.79; extension: close 3.7% vs its 20-SMA, 0.8% over 20 sessions; prior breakouts worked 1 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, B 7.5 (research_rotating); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The signal bar itself is clean — closes at 97% of its range, above the open, with a 4.3% bar range and volume 1.62x the prior session — but the base is only two sessions long, which is outside Bonde's 3–20 session requirement and recorded as a PARTIAL. Visually the two-bar consolidation shows two tight, orderly candles near the highs, but two sessions is simply too short to establish the quiet absorption the method requires. The prior leg (57 sessions, 19.4% gain, ER 0.22) is long and gradual rather than a sharp stair-step advance, which is a mild concern for persistence.
  - Reader's main risk (commentary): A two-session base provides almost no evidence of genuine supply absorption, and the low ER (0.22) on a 57-session leg means the prior advance was slow and grinding rather than a clean momentum move.
  - Reader's entry note (not the ticket): Skip if NYT opens below the signal day's close of 74.41 or gaps up more than 1% above it, leaving no room within the plan's risk parameters.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $74.48; limit $75.94; stop $72.91 (half_range, 3.99% under the limit); day-2 line $77.39; skip if it opens under $72.92; sell-half $81.16; risk a share at the limit $3.03; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 24 shares, $1,822.56; at the YELLOW size 12 shares, $911.28; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### DPZ · Domino's Pizza Inc Common Stock · rank 6 · A 9.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $362.06 (0.55% from $360.06), open $351.07, high $364.09, low $351.07; volume 657,284 (1.14x the prior session, 0.90x its 50-session average), dollar volume $238M; 1.0% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.65 · **L** er=0.34 r2=0.93 leg_sessions=55 leg_gain_pct=26.2 · **Y** breakouts_in_move=1 sessions_since_move_start=57 gain_since_move_start_pct=23.9 · **N** prior_day_pct=-1.65 prior_range_pct=2.2 negative=yes narrow=no median_range_pct=2.2 · **C~** base_sessions=2 breakdowns=0 bursts_in_base=0 giveback=0.13 tightness=0.74 base_volume_vs_leg=0.8 base_volume_vs_avg=0.8 · **H** close_pos=0.84 close_above_open=yes · **RE+** vs_prior_5=1.64 vs_prior_10=1.12 bar_range_pct=3.6 · **VOL** volume_vs_prior=1.14 volume_vs_avg50=0.9 volume_rank_60=29 cv_required=no. Base 2026-12-14 to 2026-12-15, $359.95 to $371.82; extension: close 1.0% vs its 20-SMA, 3.5% over 20 sessions; prior breakouts worked 0 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $362.42; limit $365.69; stop $351.07 (burst_low, 4.00% under the limit); day-2 line $376.54; skip if it opens under $354.82; sell-half $394.93; risk a share at the limit $14.62; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 5 shares, $1,828.45; at the YELLOW size 2 shares, $731.38; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### CAR · Avis Budget Group Inc. Common Stock · rank 9 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $137.21 (2.28% from $134.15), open $132.96, high $137.79, low $130.37; volume 1,297,770 (5.45x the prior session, 3.11x its 50-session average), dollar volume $178.1M; 0.6% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.12 · **L+** er=0.54 r2=0.88 leg_sessions=29 leg_gain_pct=45.1 · **Yx** breakouts_in_move=2 sessions_since_move_start=39 gain_since_move_start_pct=39.5 · **N+** prior_day_pct=-2.12 prior_range_pct=3.6 negative=yes narrow=no median_range_pct=5.2 · **C** base_sessions=10 breakdowns=1 bursts_in_base=0 giveback=0.33 tightness=0.8 base_volume_vs_leg=0.62 base_volume_vs_avg=0.7 · **H+** close_pos=0.92 close_above_open=yes · **RE** vs_prior_5=1.29 vs_prior_10=0.82 bar_range_pct=5.4 · **VOL+** volume_vs_prior=5.45 volume_vs_avg50=3.11 volume_rank_60=1 cv_required=no. Base 2026-12-02 to 2026-12-15, $132.32 to $149.53; extension: close 0.6% vs its 20-SMA, 10.1% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $137.35; limit $139.66; stop $134.08 (half_range, 4.00% under the limit); day-2 line $142.70; skip if it opens under $134.47; sell-half $149.67; risk a share at the limit $5.58; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 13 shares, $1,815.58; at the YELLOW size 6 shares, $837.96; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### DLTR · Dollar Tree Inc. Common Stock · rank 10 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $146.71 (3.04% from $142.38), open $141.55, high $147.45, low $140.53; volume 2,372,103 (1.24x the prior session, 1.05x its 50-session average), dollar volume $348M; 0.2% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.43 · **L** er=0.31 r2=0.9 leg_sessions=48 leg_gain_pct=38.1 · **Yx** breakouts_in_move=3 sessions_since_move_start=52 gain_since_move_start_pct=30.8 · **N** prior_day_pct=-2.43 prior_range_pct=3.9 negative=yes narrow=no median_range_pct=3.2 · **C** base_sessions=14 breakdowns=0 bursts_in_base=0 giveback=0.34 tightness=0.98 base_volume_vs_leg=0.99 base_volume_vs_avg=1.02 · **H** close_pos=0.89 close_above_open=yes · **RE+** vs_prior_5=1.18 vs_prior_10=1.07 bar_range_pct=4.7 · **VOL** volume_vs_prior=1.24 volume_vs_avg50=1.05 volume_rank_60=16 cv_required=no. Base 2026-11-25 to 2026-12-15, $141.52 to $156.99; extension: close 0.2% vs its 20-SMA, 5.0% over 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $146.86; limit $149.98; stop $143.99 (half_range, 3.99% under the limit); day-2 line $152.58; skip if it opens under $143.78; sell-half $160.03; risk a share at the limit $5.99; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 12 shares, $1,799.76; at the YELLOW size 6 shares, $899.88; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### EDHL · Everbright Digital Holding Limited Ordinary Shares · rank 11 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $8.70 (5.71% from $8.23), open $8.25, high $8.74, low $8.20; volume 1,533,846 (2.62x the prior session, 1.66x its 50-session average), dollar volume $13.3M; 13.4% over its 20-session average; route burst (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=1 prior_day_pct=0.37 · **L+** er=0.44 r2=0.92 leg_sessions=60 leg_gain_pct=76.1 · **Yx** breakouts_in_move=2 sessions_since_move_start=54 gain_since_move_start_pct=74 · **N** prior_day_pct=0.37 prior_range_pct=1.2 negative=no narrow=yes median_range_pct=3.6 · **C** base_sessions=4 breakdowns=0 bursts_in_base=0 giveback=0.09 tightness=0.42 base_volume_vs_leg=1.23 base_volume_vs_avg=1.01 · **H+** close_pos=0.93 close_above_open=yes · **REx** vs_prior_5=0.64 vs_prior_10=0.41 bar_range_pct=6.2 · **VOL** volume_vs_prior=2.62 volume_vs_avg50=1.66 volume_rank_60=12 cv_required=no. Base 2026-12-10 to 2026-12-15, $8.07 to $8.49; extension: close 13.4% vs its 20-SMA, 26.8% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $8.72; limit $8.82; stop $8.47 (half_range, 3.97% under the limit); day-2 line $9.05; skip if it opens under $8.53; sell-half $9.49; risk a share at the limit $0.35; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 214 shares, $1,887.48; at the YELLOW size 107 shares, $943.74; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### TYL · Tyler Technologies Inc. Common Stock · rank 14 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $402.98 (1.18% from $398.28), open $392.24, high $405.44, low $384.34; volume 1,055,945 (1.34x the prior session, 1.48x its 50-session average), dollar volume $425.5M; -2.8% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-3.13 · **L** er=0.36 r2=0.82 leg_sessions=48 leg_gain_pct=34.8 · **Yx** breakouts_in_move=2 sessions_since_move_start=55 gain_since_move_start_pct=27.4 · **N** prior_day_pct=-3.13 prior_range_pct=3.9 negative=yes narrow=no median_range_pct=2.8 · **C** base_sessions=7 breakdowns=0 bursts_in_base=0 giveback=0.32 tightness=0.76 base_volume_vs_leg=0.87 base_volume_vs_avg=0.88 · **H** close_pos=0.88 close_above_open=yes · **RE+** vs_prior_5=1.33 vs_prior_10=1.33 bar_range_pct=5.2 · **VOL** volume_vs_prior=1.34 volume_vs_avg50=1.48 volume_rank_60=9 cv_required=no. Base 2026-12-07 to 2026-12-15, $396.66 to $437.36; extension: close -2.8% vs its 20-SMA, -1.6% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $403.38; limit $411.34; stop $394.89 (half_range, 4.00% under the limit); day-2 line $419.10; skip if it opens under $394.92; sell-half $439.57; risk a share at the limit $16.45; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 4 shares, $1,645.36; at the YELLOW size 2 shares, $822.68; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### ADP · Automatic Data Processing Inc. Common Stock · rank 17 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $304.89 (1.39% from $300.71), open $296.68, high $305.62, low $294.51; volume 2,593,446 (1.23x the prior session, 1.20x its 50-session average), dollar volume $790.7M; -2.3% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.49 · **L** er=0.37 r2=0.81 leg_sessions=46 leg_gain_pct=24.4 · **Y** breakouts_in_move=1 sessions_since_move_start=52 gain_since_move_start_pct=18.3 · **N** prior_day_pct=-2.49 prior_range_pct=3 negative=yes narrow=no median_range_pct=1.5 · **Cx** base_sessions=6 breakdowns=0 bursts_in_base=0 giveback=0.37 tightness=0.9 base_volume_vs_leg=0.9 base_volume_vs_avg=0.9 · **H+** close_pos=0.93 close_above_open=yes · **RE+** vs_prior_5=1.2 vs_prior_10=1.2 bar_range_pct=3.6 · **VOL** volume_vs_prior=1.23 volume_vs_avg50=1.2 volume_rank_60=11 cv_required=no. Base 2026-12-08 to 2026-12-15, $300.64 to $327.22; extension: close -2.3% vs its 20-SMA, -1.1% over 20 sessions; prior breakouts worked 0 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $305.19; limit $306.78; stop $294.51 (burst_low, 4.00% under the limit); day-2 line $317.09; skip if it opens under $298.79; sell-half $331.32; risk a share at the limit $12.27; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 6 shares, $1,840.68; at the YELLOW size 3 shares, $920.34; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### ALMU · Aeluma Inc. Common Stock · rank 21 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $4.67 (6.62% from $4.38), open $4.59, high $4.73, low $4.29; volume 575,151 (1.42x the prior session, 0.85x its 50-session average), dollar volume $2.7M; -12.5% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-5.81 · **L** er=0.47 r2=0.2 leg_sessions=6 leg_gain_pct=13.8 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=6.6 · **N+** prior_day_pct=-5.81 prior_range_pct=9.8 negative=yes narrow=no median_range_pct=10.4 · **Cx** base_sessions=30 breakdowns=12 bursts_in_base=7 giveback=2.28 tightness=1.63 base_volume_vs_leg=0.75 base_volume_vs_avg=0.9 · **H** close_pos=0.86 close_above_open=yes · **REx** vs_prior_5=0.7 vs_prior_10=0.7 bar_range_pct=9.4 · **VOLx** volume_vs_prior=1.42 volume_vs_avg50=0.85 volume_rank_60=28 cv_required=yes. Base 2026-11-03 to 2026-12-15, $4.37 to $8.33; extension: close -12.5% vs its 20-SMA, -17.8% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $4.69; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $4.86; skip if it opens under $4.58.
- Plan rule refusal: ticket withheld: no limit above the $4.69 buy stop keeps a stop inside his 4% line — the burst day's low $4.29 caps the limit at $4.46, at or under that buy stop; the bar's midpoint $4.51 caps the limit at $4.69, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### AMSC · American Superconductor Corporation Common Stock · rank 23 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $24.81 (5.89% from $23.43), open $24.37, high $24.91, low $23.42; volume 686,396 (1.11x the prior session, 0.82x its 50-session average), dollar volume $17M; 5.7% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.51 · **L+** er=0.92 r2=0.86 leg_sessions=6 leg_gain_pct=12.2 · **Y** breakouts_in_move=1 sessions_since_move_start=17 gain_since_move_start_pct=28.7 · **N+** prior_day_pct=-0.51 prior_range_pct=4 negative=yes narrow=no median_range_pct=5.7 · **Cx** base_sessions=32 breakdowns=8 bursts_in_base=7 giveback=2.06 tightness=1.45 base_volume_vs_leg=1.23 base_volume_vs_avg=1.02 · **H+** close_pos=0.93 close_above_open=yes · **REx** vs_prior_5=0.75 vs_prior_10=0.75 bar_range_pct=6 · **VOLx** volume_vs_prior=1.11 volume_vs_avg50=0.82 volume_rank_60=32 cv_required=yes. Base 2026-10-30 to 2026-12-15, $18.70 to $29.21; extension: close 5.7% vs its 20-SMA, 12.0% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $24.83; limit $25.16; stop $24.16 (half_range, 3.97% under the limit); day-2 line $25.80; skip if it opens under $24.31; sell-half $27.06; risk a share at the limit $1.00; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 75 shares, $1,887.00; at the YELLOW size 37 shares, $930.92; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### ARKO · ARKO Corp. Common Stock · rank 24 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.24 (5.54% from $3.07), open $3.10, high $3.25, low $2.95; volume 954,103 (1.84x the prior session, 1.32x its 50-session average), dollar volume $3.1M; -3.7% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-8.63 · **L+** er=0.59 r2=0.86 leg_sessions=11 leg_gain_pct=14.9 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=5.5 · **N** prior_day_pct=-8.63 prior_range_pct=11.4 negative=yes narrow=no median_range_pct=5.6 · **Cx** base_sessions=23 breakdowns=5 bursts_in_base=4 giveback=1.76 tightness=1.59 base_volume_vs_leg=0.77 base_volume_vs_avg=1.03 · **H+** close_pos=0.97 close_above_open=yes · **REx** vs_prior_5=0.82 vs_prior_10=0.82 bar_range_pct=9.3 · **VOLx** volume_vs_prior=1.84 volume_vs_avg50=1.32 volume_rank_60=12 cv_required=yes. Base 2026-11-12 to 2026-12-15, $3.04 to $4.34; extension: close -3.7% vs its 20-SMA, -17.3% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.26; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $3.37; skip if it opens under $3.18.
- Plan rule refusal: ticket withheld: no limit above the $3.26 buy stop keeps a stop inside his 4% line — the burst day's low $2.95 caps the limit at $3.07, at or under that buy stop; the bar's midpoint $3.10 caps the limit at $3.22, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### AXTI · AXT Inc Common Stock · rank 26 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $35.26 (11.30% from $31.68), open $33.60, high $35.51, low $33.14; volume 7,865,001 (1.63x the prior session, 0.77x its 50-session average), dollar volume $277.3M; 0.6% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.25 · **L** er=0.46 r2=0.25 leg_sessions=9 leg_gain_pct=25.1 · **Y+** breakouts_in_move=0 sessions_since_move_start=17 gain_since_move_start_pct=15.3 · **N+** prior_day_pct=-2.25 prior_range_pct=7.6 negative=yes narrow=no median_range_pct=9.4 · **Cx** base_sessions=33 breakdowns=14 bursts_in_base=9 giveback=2.57 tightness=1.23 base_volume_vs_leg=1.06 base_volume_vs_avg=1.03 · **H** close_pos=0.89 close_above_open=yes · **REx** vs_prior_5=0.57 vs_prior_10=0.57 bar_range_pct=6.7 · **VOLx** volume_vs_prior=1.63 volume_vs_avg50=0.77 volume_rank_60=40 cv_required=yes. Base 2026-10-29 to 2026-12-15, $27.61 to $65.20; extension: close 0.6% vs its 20-SMA, -3.2% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions); first leg of 25.1% in 9 sessions: his '15% plus in 10 days or less'.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $35.30; limit $35.76; stop $34.33 (half_range, 4.00% under the limit); day-2 line $36.67; skip if it opens under $34.55; sell-half $38.46; risk a share at the limit $1.43; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 52 shares, $1,859.52; at the YELLOW size 26 shares, $929.76; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### BDX · Becton Dickinson and Company Common Stock · rank 28 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $207.59 (1.78% from $203.96), open $201.93, high $208.35, low $200.50; volume 2,027,772 (1.23x the prior session, 1.11x its 50-session average), dollar volume $420.9M; -2.9% over its 20-session average; route dollar (dollar_expansion); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.12 · **L** er=0.37 r2=0.89 leg_sessions=55 leg_gain_pct=25.4 · **Y** breakouts_in_move=1 sessions_since_move_start=52 gain_since_move_start_pct=17.4 · **N** prior_day_pct=-2.12 prior_range_pct=3 negative=yes narrow=no median_range_pct=2 · **Cx** base_sessions=13 breakdowns=0 bursts_in_base=0 giveback=0.4 tightness=0.98 base_volume_vs_leg=0.87 base_volume_vs_avg=0.9 · **H+** close_pos=0.9 close_above_open=yes · **RE+** vs_prior_5=1.23 vs_prior_10=1.23 bar_range_pct=3.8 · **VOL** volume_vs_prior=1.23 volume_vs_avg50=1.11 volume_rank_60=15 cv_required=no. Base 2026-11-27 to 2026-12-15, $203.71 to $222.78; extension: close -2.9% vs its 20-SMA, -3.6% over 20 sessions; prior breakouts worked 1 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $207.80; limit $208.85; stop $200.50 (burst_low, 4.00% under the limit); day-2 line $215.89; skip if it opens under $203.44; sell-half $225.56; risk a share at the limit $8.35; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 8 shares, $1,670.80; at the YELLOW size 4 shares, $835.40; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### BHE · Benchmark Electronics Inc. Common Stock · rank 30 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $59.33 (5.33% from $56.33), open $58.64, high $59.60, low $57.30; volume 333,272 (1.21x the prior session, 0.87x its 50-session average), dollar volume $19.8M; 0.8% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.6 · **L+** er=0.76 r2=0.86 leg_sessions=5 leg_gain_pct=9.9 · **Y+** breakouts_in_move=0 sessions_since_move_start=17 gain_since_move_start_pct=6.7 · **N+** prior_day_pct=-0.6 prior_range_pct=3 negative=yes narrow=no median_range_pct=3.5 · **Cx** base_sessions=32 breakdowns=6 bursts_in_base=2 giveback=2.33 tightness=1.36 base_volume_vs_leg=0.6 base_volume_vs_avg=0.96 · **H** close_pos=0.88 close_above_open=yes · **REx** vs_prior_5=0.78 vs_prior_10=0.78 bar_range_pct=3.9 · **VOLx** volume_vs_prior=1.21 volume_vs_avg50=0.87 volume_rank_60=38 cv_required=yes. Base 2026-10-30 to 2026-12-15, $52.73 to $74.40; extension: close 0.8% vs its 20-SMA, -3.1% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $59.39; limit $59.68; stop $57.30 (burst_low, 3.99% under the limit); day-2 line $61.70; skip if it opens under $58.14; sell-half $64.45; risk a share at the limit $2.38; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 31 shares, $1,850.08; at the YELLOW size 15 shares, $895.20; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### 6b. Compact rows (38 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. Every row stopped at stage `market` (market gate: the regime admits no new longs) unless its ticker carries another in brackets. 

| ticker | gain % | vol x | $ vol M | ext % | grade | checks | trigger | limit | stop | sell-half | risk/sh | shares |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BKE | 2.08 | 1.34 | 33.7 | -6.2 | A 8 | 2+ L+ Y+ N Cx H RE VOL+ | 39.27 | 39.61 | 38.03L | 42.78 | 1.58 | 0/47 |
| BRVE | 10.37 | 1.48 | 29.2 | 34.8 | A 8 | 2+ L+ Y N Cx H+ REx VOL | 35.28 | withheld | n/a | n/a | n/a | n/a |
| CALX | 6.53 | 1.2 | 42.4 | -4.8 | A 8 | 2+ L Y+ N Cx H+ RE+ VOLx | 31.53 | 31.78 | 30.51M | 34.32 | 1.27 | 0/59 |
| CERT | 9.89 | 1.51 | 30.7 | 0.7 | A 8 | 2+ L Y+ N+ Cx H+ RE+ VOLx | 10.91 | withheld | n/a | n/a | n/a | n/a |
| CLMT | 4.53 | 1.2 | 45.7 | -8.1 | A 8 | 2+ L Y+ N+ Cx H+ REx VOLx | 26.81 | 27.1 | 26.02M | 29.21 | 1.08 | 0/69 |
| CPAY | 4 | 1.02* | 413.7 | -0 | A 8 | 2+ L Y+ N+ Cx H+ REx VOL+ | 450.47 | 458.65 | 440.31M | 490.88 | 18.34 | 0/4 |
| CUBE | 2.39 | 1.5 | 152.7 | -2.6 | A 8 | 2+ L+ Y N Cx H+ RE+ VOL+ | 43.24 | 43.35 | 41.62L | 46.82 | 1.73 | 0/43 |
| DHR | 4.2 | 1.03* | 1063.2 | 1.6 | A 8 | 2+ L Y+ N+ Cx H+ RE+ VOLx | 231.47 | 235.95 | 226.52M | 252.23 | 9.43 | 0/7 |
| DMRC | 10.31 | 1.4 | 1.7 | -26.4 | A 8 | 2+ L+ Y+ N Cx H+ REx VOL | 3.98 | withheld | n/a | n/a | n/a | n/a |
| ECG | 6.14 | 1.09 | 53.6 | 2.7 | A 8 | 2+ L+ Y N+ Cx H+ REx VOLx | 86.15 | 87.46 | 83.97M | 93.87 | 3.49 | 0/21 |
| ECO | 4.79 | 1.26 | 49.8 | -6.3 | A 8 | 2+ L Y+ N Cx H REx VOLx | 76.44 | 77.08 | 74L | 83.25 | 3.08 | 0/24 |
| ECOR | 26.42 | 4.24 | 1.3 | -0.3 | A 8 | 2+ L Y+ N+ Cx H RE VOL | 4.71 | withheld | n/a | n/a | n/a | n/a |
| ELS | 0.58 | 1.48 | 112.8 | -0.7 | A 8 | 2+ L Y+ N Cx H RE+ VOL | 62.07 | 63.11 | 60.59L | 67.64 | 2.52 | 0/29 |
| ENPH | 4.47 | 1.2 | 67 | -2.6 | A 8 | 2+ L+ Y+ N+ Cx H+ REx VOLx | 20.59 | 20.91 | 20.08M | 22.44 | 0.83 | 0/90 |
| ETRA | 26.68 | 2.63 | 9.7 | 20.1 | A 8 | 2+ L Y+ N Cx H+ RE VOL | 10.94 | withheld | n/a | n/a | n/a | n/a |
| FBYD | 43.07 | 2.2 | 4.2 | 35.1 | A 8 | 2+ L Y+ N+ Cx H+ RE VOL+ | 5.9 | withheld | n/a | n/a | n/a | n/a |
| FLNG | 5.91 | 1.03* | 25.8 | -10.7 | A 8 | 2+ L+ Y+ N Cx H+ REx VOL+ | 20.28 | 20.63 | 19.81M | 22.1 | 0.82 | 0/91 |
| HOFT | 5 | 1.38 | 2.3 | -8.2 | A 8 | 2+ L+ Y N Cx H REx VOL+ | 12.4 | withheld | n/a | n/a | n/a | n/a |
| LBRT | 7.93 | 1.95 | 80.9 | -7.9 | A 8 | 2+ L+ Y+ N+ Cx H REx VOL | 11.31 | 11.45 | 11M | 12.31 | 0.45 | 0/166 |
| LFUS | 4.64 | 1.1 | 70.1 | -0.7 | A 8 | 2+ L+ Y+ N+ Cx H+ REx VOLx | 376.83 | 385.09 | 369.69M | 410.63 | 15.4 | 0/4 |
| MASS | 7.57 | 1.65 | 2 | 1.4 | A 8 | 2+ L Y N+ Cx H+ REx VOLx | 9.82 | 9.91 | 9.52M | 10.69 | 0.39 | 0/192 |
| NOVT | 6.81 | 1.28 | 74.6 | 8.9 | A 8 | 2+ L+ Y+ N+ Cx H+ RE+ VOLx | 129.48 | 131.57 | 126.31M | 141.09 | 5.26 | 0/14 |
| NSIT | 5.61 | 1.81 | 83.9 | 1.7 | A 8 | 2+ L Y+ N+ Cx H+ REx VOLx | 163.59 | 166.02 | 159.38M | 178.26 | 6.64 | 0/11 |
| PHIN | 1.78 | 1.09 | 25.9 | -2.3 | A 8 | 2+ L+ Y N Cx H+ RE VOL | 68.28 | 68.46 | 65.73L | 73.94 | 2.73 | 0/27 |
| POWI | 7.63 | 1.02* | 31.6 | 3.1 | A 8 | 2+ L+ Y N+ Cx H RE+ VOLx | 43.22 | 43.98 | 42.23M | 47.1 | 1.75 | 0/42 |
| PUMP | 8.45 | 1.23 | 36.2 | -6.2 | A 8 | 2+ L+ Y+ N+ Cx H+ RE+ VOLx | 6.05 | 6.1 | 5.86M | 6.58 | 0.24 | 0/312 |
| PWP | 4.21 | 1.26 | 25.8 | -12 | A 8 | 2+ L+ Y+ N Cx H+ REx VOLx | 10.18 | 10.19 | 9.79M | 11.01 | 0.4 | 0/187 |
| PWR | 4.25 | 1.25 | 1063.4 | -0.8 | A 8 | 2+ L Y N+ Cx H+ REx VOL | 606.62 | 618.21 | 593.49M | 661.04 | 24.72 | 0/3 |
| RNGR | 6.83 | 1.12 | 4.5 | -3.5 | A 8 | 2+ L+ Y+ N Cx H+ RE+ VOL | 10.5 | 10.65 | 10.23M | 11.43 | 0.42 | 0/178 |
| RVLV | 4.74 | 1.18 | 26.8 | 7.1 | A 8 | 2+ L Y N Cx H REx VOLx | 21.02 | 21.47 | 20.62M | 22.91 | 0.85 | 0/88 |
| SHOE | 9.82 | 1.91 | 22.1 | -0.9 | A 8 | 2+ L Y+ N+ Cx H+ RE+ VOL+ | 11.31 | withheld | n/a | n/a | n/a | n/a |
| TBI | 5.72 | 1.65 | 6.8 | 1.6 | A 8 | 2+ L+ Y N Cx H+ REx VOL+ | 11.66 | 11.78 | 11.31M | 12.7 | 0.47 | 0/159 |
| TMO | 5.4 | 1.16 | 1660.2 | 1.4 | A 8 | 2+ L Y+ N Cx H+ RE+ VOLx | 699.15 | 704.79 | 676.6M | 761.17 | 28.19 | 0/2 |
| UCTT | 11.99 | 1.34 | 47.6 | 1.8 | A 8 | 2+ L+ Y N+ Cx H REx VOLx | 38.06 | 38.39 | 36.86M | 41.46 | 1.53 | 0/49 |
| VRT | 7.67 | 1.43 | 1239.2 | -0.7 | A 8 | 2+ L+ Y+ N+ Cx H REx VOLx | 181.31 | 182.06 | 174.78L | 196.62 | 7.28 | 0/10 |
| W | 4.86 | 1.21 | 241.1 | -3.4 | A 8 | 2+ L Y+ N Cx H RE VOLx | 93.35 | 95.03 | 91.23M | 101.73 | 3.8 | 0/19 |
| WOR | 19.61 | 2.6 | 81.8 | 12.6 | A 8 | 2+ L Y+ N+ Cx H RE+ VOL+ | 65.01 | 65.38 | 62.77M | 70.61 | 2.61 | 0/14 |
| WTW | 1.84 | 1.86 | 427.8 | -1.5 | A 8 | 2+ L Y N+ Cx H+ RE+ VOL+ | 342.34 | 348.4 | 334.47M | 373.05 | 13.93 | 0/5 |

## 7. Research tail (701 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (113): LH, EW, VLTO, VRSN, USPH, APPN, GRDN, IDXX, ABT, ADBE, AER, AGM, AGYS, AMP, AX, BDC, BFH, BWFG, CARG, CHRW, CM, COKE, CPK, CPT, CRUS, CTRN, CVX, DCO, DIN, DOCU, DOV, DSGX, DXCM, EBAY, ECL, EGP, ESAB, ESE, EWBC, EXR, FHI, FIVE, FSLR, FTV, FWONA, GCO, GILD, GRAL, GRMN, GS, GWW, HAS, HCA, HMN, HQY, HUBS, IBEX, IDA, INSW, IQV, IT, JBTM, KEX, KFRC, KFY, KR, LAMR, LEA, LOPE, MAN, MANH, MATX, META, MIDD, MPC, MRNA, MSCI, MSM, MTD, NEM, NXT, ODD, PAYX, PEP, PH, PNC, PNFP, PSA, PSX, RJF, RS, SCI, SCSC, SPG, SPGI, STRA, SUPN, SWK, TEL, TEN, TIGO, TJX, TNET, TPR, TROW, TWFG, ULTA, VCTR, VEEV, VLO, WCC, WEX, WSM
- mechanical grade B, below the trade band (216): CHD, ITT, MA, USFD, WELL, AMGN, COR, MRSH, PG, RSG, WM, CR, FCN, GKOS, REGN, TFX, WDFC, MCK, ABBV, ADI, AFL, APOG, ATR, BALL, BCPC, BFAM, BWXT, CAI, CBNA, CBRE, CHH, COST, CSW, CTAS, EEFT, ESS, EXEL, GD, GEHC, GM, GMED, HALO, HOV, ITW, KMX, KNSL, LB, LE, LMT, MC, MELI, MKSI, MO, NEO, NSP, ORLY, PANL, PAYC, PLUS, PRU, PYPL, RBA, RGLD, SIGI, SNA, SSD, STNG, TXN, UAA, UNH, URBN, WAL, ASND, BIIB, CHTR, CSL, HEI, PRG, SOLS, STE, UNFI, MGNI, ABM, ADUS, ADV, AEHR, AGL, AIP, AIR, AIZ, ALC, ALL, ALLE, AMAT, AMBQ, APH, ASC, ASO, AXON, AZO, BBY, BC, BDSX, BLK, BLKB, BMI, BNY, BOOT, BR, BTSG, CAH, CCEP, CDNA, CGON, CL, CRI, D, DINO, DRI, EFX, EG, ENOV, EQIX, EQPT, ESTC, ETR, EVR, FCNCA, FDS, FICO, FISN, FRPT, FTRE, GDDY, GLBE, GLSI, GOLF, GTLB, HLT, HRB, IDT, INGM, INTC, IR, IRM, ISRG, ITG, JILL, JKHY, JLL, KPLT, LAD, LGIH, LIN, LUMN, LW, MAR, MCD, MFP, MMM, MNDY, MORN, MRAM, MSGK, MSI, MTZ, MUSA, MWH, MYGN, NEE, NRC, NTNX, NVS, NX, OPRX, PAY, PCTY, PEG, PGR, PII, PKG, PLTR, POST, PRI, RBRK, RDVT, RELY, RGA, RH, RMIX, ROP, RVTY, RY, SEZL, SIG, SPOT, STM, STX, SYBT, TATT, TDC, TGLS, TGTX, TKNO, TRV, VERA, VSEC, VSH, VSXY, WAT, WDC, WLY, WPM, WST, WULF, XPER
- mechanical grade C, below the trade band (106): ADRX, AESI, AGX, AMKR, APTV, BWA, DY, ETN, ICHR, LUCK, RHLD, TDG, TTMI, UBER, WGS, ABNB, ADSK, ALSN, AOSL, ATEN, AYI, COLM, CTY, DFIN, ETSY, HLI, MCO, MNST, MPWR, MU, NTAP, ONTO, POWL, RHI, TGT, TRI, UTHR, VIK, VMC, WWW, AJG, MIRM, C, IESC, KGS, PLXS, TSEM, ACHC, ADPT, ALGN, ALGT, ALKS, AMD, ANET, AON, ARAY, ARWR, AVLN, AVRX, BAND, CCI, CEG, CROX, CRTO, CTKB, DD, DG, DIBS, DIOD, DNTH, DT, ENTG, ERIE, EXTR, FN, FROG, GNRC, GPN, HOG, IBTA, ILMN, INIO, KTB, KYMR, LASR, LOW, LPTH, MHK, MSGR, PANW, PBLS, PVH, QTWO, RL, RRX, SAM, SBAC, SHAK, SHAZ, SHIM, TDOC, THC, TPB, TRU, VRSK, WCN
- quality veto: not_linear (187): EE, VTR, A, AAMI, AFRM, AGPU, ANF, AUGO, AVNW, AVT, BA, BBSI, BIRK, CLOV, CNMD, COHU, DAN, DAVE, DELL, DLO, ENVA, FCFS, FET, GLW, GOOG, GOOGL, GTE, GVAI, HPQ, HUBB, IDCC, JPM, KE, LECO, LMAT, LOGI, LPG, MAA, MEDP, MS, MYE, NFLX, NUTX, NVDA, NWL, OSCR, OSUR, PENG, PTEN, Q, QCOM, RAL, RMD, ROK, ROST, SEDG, SEIC, SKIL, SMCI, SNX, TFIN, TPL, TTRX, UPST, VVVV, ZBRA, AIT, ARW, BIO, CAKE, CAMT, CHRD, CNC, DECK, DKS, EDRY, ELV, EMR, EXPD, HBCP, JCI, KEYS, PAHC, PI, SSNC, STLD, SUI, V, WDAY, WTS, ZD, LDOS, ALNY, AMG, APPF, AZ, BAP, BLLN, BRKR, BURL, CIEN, CLS, CRDO, CRL, CSTL, CTRI, CVLT, EVH, EXK, EXPE, EYE, FPS, GENC, GEV, GFS, HONA, HPE, HSHP, HSIC, ICLR, KLIC, LGND, LOVE, LRCX, MB, MTB, MXL, NHC, NVMI, OCC, ON, ORKA, OWLT, P, PEN, QUIK, SCTX, SHOO, SITM, SNDK, SONO, TEM, TH, TITN, TRMB, TWST, UMC, VECO, VICR, VRTX, XMTR, ACLS, ASPE, DLR, FLS, LEE, MTSI, MYRG, NL, NNBR, RELL, SOPH, TER, ABTC, ALAB, AWI, BE, BW, CBRS, CRWV, IBM, MCHP, MOH, MRVI, NRG, NTCT, NVT, OC, PRIM, RGEN, RMBS, SHW, MRVL, UHS, CEVA, FORM, NXPI
- quality veto: up_days (25): AMT, LOAR, JBL, AXGN, ADTN, ATTO, HAE, NTRA, TRVI, XENE, DFTX, LITE, PVLA, SEPN, TKO, FRVO, LSCC, FLEX, MANE, TCMD, TVTX, CHEF, LGN, EROC, WYFI
- mechanical grade skip, below the trade band (46): ALGM, APLD, CIFR, DOCN, DUOL, FIX, LMND, LNN, STRL, AKTS, AVPT, BORR, EVMN, HUM, IRTC, KARD, PRAX, RDWR, SEI, AMPX, LAR, MDGL, ALMR, CDW, FFIV, GHRS, HNGE, ICUI, IMMR, NTSK, PTGX, RSVR, SOLV, AVTX, FCEL, FLNC, HCAI, HUT, NBIS, VPG, MAAS, REED, TECX, HY, IRLA, AEIS
- quality veto: up_days, not_linear (8): PLD, ATRC, TXG, KOD, ESLT, GH, UFPT, OFRM

## 8. Setting up (anticipation): 5 listed, 10 also quiet

Of 785 momentum names, 257 quiet, 12 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### RYTM · Rhythm Pharmaceuticals Inc. Common Stock · listed 1 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $128.01 (0.34% today); setups TI65, MDT; compress 0.50, tight days 6, quiet days 6, volume ratio 3.48, ADR 3.9%, extension 1.06; box $122.51 to $129.00 over 4 sessions (2026-12-11 to 2026-12-16).
- research levels (record; no order is offered at them): trigger $129.13; limit $130.42; stop $126.78 (lowest low of the last 3 sessions, 2.79% under the limit); gap check above $130.57; sell-half $139.46; risk a share at the limit $3.64; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 20 shares, $2,608.40; at the YELLOW size 10 shares, $1,304.20; no new longs: the size multiplier is 0.
- No ticket: breadth sizes new positions at zero tonight (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $128.01
- Event registry: not_in_registry.

### PERI · Perion Network Ltd. Ordinary Shares · listed 2 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $11.61 (-0.51% today); setups TI65, MDT; compress 0.35, tight days 6, quiet days 6, volume ratio 2.11, ADR 1.2%, extension 1.03; box $11.60 to $11.78 over 3 sessions (2026-12-14 to 2026-12-16).
- research levels (record; no order is offered at them): trigger $11.80; limit $11.92; stop $11.60 (lowest low of the last 3 sessions, 2.68% under the limit); gap check above $11.84; sell-half $12.74; risk a share at the limit $0.32; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 234 shares, $2,789.28; at the YELLOW size 117 shares, $1,394.64; no new longs: the size multiplier is 0.
- No ticket: breadth sizes new positions at zero tonight (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $11.61
- Event registry: not_in_registry.

### JAN · Janus Living Inc. Class A-1 Common Stock · listed 3 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $35.07 (0.26% today); setups TI65; compress 0.71, tight days 3, quiet days 7, volume ratio 0.93, ADR 2.7%, extension 1.03; box $33.72 to $35.68 over 10 sessions (2026-12-03 to 2026-12-16).
- research levels (record; no order is offered at them): trigger $35.72; limit $36.08; stop $34.62 (lowest low of the last 3 sessions, 4.05% under the limit); gap check above $35.77; sell-half $38.58; risk a share at the limit $1.46; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $36.08 limit, the highest fill the ticket permits, the stop $34.62 is 4.05% away, past his 4% line; the setup stands, the ticket does not (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $35.07
- Event registry: not_in_registry.

### LLYVK · Liberty Live Holdings Inc. Series C Liberty Live Group Common Stock · listed 4 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $113.12 (-0.10% today); setups TI65; compress 0.68, tight days 5, quiet days 7, volume ratio 1.40, ADR 2.3%, extension 1.02; box $111.62 to $116.01 over 10 sessions (2026-12-03 to 2026-12-16).
- research levels (record; no order is offered at them): trigger $116.12; limit $117.28; stop $111.81 (lowest low of the last 3 sessions, 4.66% under the limit); gap check above $115.38; sell-half $125.41; risk a share at the limit $5.47; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $117.28 limit, the highest fill the ticket permits, the stop $111.81 is 4.66% away, past his 4% line; the setup stands, the ticket does not (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $113.12
- Event registry: not_in_registry.

### JJSF · J & J Snack Foods Corp. Common Stock · listed 5 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $91.51 (0.15% today); setups TI65; compress 0.75, tight days 4, quiet days 4, volume ratio 1.20, ADR 3.4%, extension 0.98; box $89.30 to $93.65 over 7 sessions (2026-12-08 to 2026-12-16).
- research levels (record; no order is offered at them): trigger $93.74; limit $94.68; stop $90.49 (lowest low of the last 3 sessions, 4.43% under the limit); gap check above $93.34; sell-half $101.24; risk a share at the limit $4.19; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $94.68 limit, the highest fill the ticket permits, the stop $90.49 is 4.43% away, past his 4% line; the setup stands, the ticket does not (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $91.51
- Event registry: not_in_registry.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| KNTK | TI65 | 56.66 | 0.48 | 6 | 0.88 | 57.83 | 56.32 | 2.7 | outside the top 5 |
| TREE | TI65 | 39.62 | 0.62 | 5 | 0.69 | 41.64 | 39.07 | 6.6 | stop wider than 4% |
| ONT | TI65 | 21.75 | 0.59 | 3 | 0.72 | 22.83 | 21.52 | 6.1 | stop wider than 4% |
| ADMA | TI65/MDT | 12.51 | 0.73 | 3 | 0.86 | 12.96 | 12.30 | 5.4 | stop wider than 4% |
| ARLO | TI65 | 13.90 | 0.74 | 3 | 0.73 | 14.40 | 13.62 | 5.7 | stop wider than 4% |
| APPS | DT | 7.50 | 0.73 | 3 | 0.53 | 7.81 | 7.15 | 9.2 | stop wider than 4% |
| HTFL | DT | 41.68 | 0.74 | 3 | 0.84 | 43.78 | 40.56 | 7.9 | stop wider than 4% |
| MOD | DT/TI65/MDT | 253.09 | 0.35 | 6 | 1.54 | 254.61 | 252.73 | 0.7 | failed extension |
| NUS | TI65 | 5.17 | 0.45 | 5 | 2.33 | 5.31 | 5.17 | 2.7 | failed extension |
| HELP | DT | 8.14 | 0.53 | 6 | 0.44 | 8.67 | 7.80 | 11.2 | failed up_run |

## 9. Open model plans (2)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.

- **AWK** (anticipation, picked 2026-12-09, red): status `not_filled`, day 1; trigger $159.46, limit $161.05, stop $155.89; 7 shares (7 remaining); last close $158.11 on 2026-12-10. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-10): never reached the $159.46 trigger (high $158.50): the day order expired. Nothing to hold."
- **IDXX** (anticipation, picked 2026-12-09, red): status `not_filled`, day 1; trigger $730.57, limit $737.88, stop $714.22; 1 shares (1 remaining); last close $707.59 on 2026-12-10. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-10): never reached the $730.57 trigger (high $712.84): the day order expired. Nothing to hold."

## 10. Model record

- Scorecard: 34 plans in 60 sessions (2026-09-22 to 2026-12-16): 6 settled (2 wins, 4 losses, 0 even), 0 open, 0 pending, 1 uncertain, 21 not filled, 6 unmeasured; sum of R -0.02.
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

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-11-25, 21 days before the measured session 2026-12-16. 1 of 6 unresolved entries are past their review date: ZIM 14 days. Each stays blocked for a SpicyStock ticket; this record does not establish its current status. None of the 768 listed rows (753 bursts, 5 setting up, 10 also quiet) is in the registry. A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 768 listed names, an earnings date was read for 57 and SEC filings for 67 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2026-12-17); PRTH (cash_acquisition, announced 2026-09-21, review due 2026-12-17); ARX (cash_acquisition, announced 2026-08-13, review due 2026-12-17); BWIN (cash_acquisition, announced 2026-09-14, review due 2026-12-17); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2026-12-02); CCC (cash_acquisition, announced 2026-10-15, review due 2026-12-17).
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `not_applicable`; 0 ticket rows; 701 of 768 listed names had nothing read (an earnings date read for 57, SEC filings for 67).
- Not checked by SpicyStock: company news and press releases, announced earnings dates, offerings and shelf takedowns, FDA and trial dates, halts outside the morning check, delisting notices beyond 8-K item 3.01 on the names checked, index changes, lockup expiries, ex-dividend dates.

## 12. Rules

- Rules digest `6297a0070471`; without the universe membership identity `68b9425552cc` (membership identity `94d1627dafafca5e`): the record's digest nests the universe membership identity, so it moves on any night the selection's membership moves; `digest_without_membership` is the same digest with that identity removed, and moves only when an archived rule changes.
- pipeline: trade_grades ["A+", "A"], yellow_grades ["A+"], max_reads 12, reader_policy "accepted_required_v1", reader_refusal_fraction 0.25, reader_refusal_min 1, stale_tolerance_fraction 0.01, stale_sessions_max 5, min_coverage_fraction 0.5
- plan: entry_below_pct 2.0, entry_above_pct 4.0, skip_gap_pct 8.0, entry_window_minutes 30, assumed_slippage_pct 1.0, limit_rule "stop_constrained", sizing_basis "order_limit", max_stop_pct 4.0, ideal_stop_pct 2.0, stop_risk_multiplier 0.5, gain_ceiling_pct 15.0, extension_hazard_pct 20.0, hazard_multiplier 0.5, sell_half_pct 8.0, abnormal_day_pct 10.0, gap_exit_pct 20.0, sell_half_day 3, no_progress_day 3, trail_from_day 3, final_exit_day 5, allocation_policy "combined_stages_reserved_principal_v1"
- admission: version 1, policy "burst_route_or_dollar_expansion_v1"
- grading: reader_request_version 3
- record: scorecard_min_plans 20, scorecard_sessions 60

## 13. Bounds

- brief.json: 18 candidates in detail, 34 compact, 0 moved to the tail for size. Tickets and reviewed names are always detailed; of the rest, in the stated order, the largest multiple of 4 (or all) is detailed that keeps brief.json within 250000 bytes, and the others are compact rows; only if none can be detailed are compact rows cut, to the largest multiple of 10 that fits, the rest moving to the research tail.
- This file: 14 in detail, 38 compact rows, 0 compact rows left out, 0 research-tail names not named; reviewed names in their short form: no; model-record tables printed: no. Rule: tickets and reviewed names always in detail; then, to stay within 80000 bytes, the model-record tables are given up first, then the other names' detail (largest multiple of 2 that fits), then tail names (multiple of 50), then the reviewed names' check measurements and all but a cut reason of their reader sentences (the short form), then compact rows (multiple of 5); brief.json carries what this file leaves out.
- Research tail: 701 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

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
