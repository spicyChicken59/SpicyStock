# SpicyStock daily brief: measured Mon 30 Nov 2026, plans for Tue 1 Dec 2026

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate RED: size multiplier 0.0; 0 published model tickets for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "Stand aside."

## 1. Identity and binding

- Measured session: 2026-11-30 (open); plans are for **2026-12-01**, entry window 2026-12-01T09:30:00-05:00 to 2026-12-01T10:00:00-05:00 (America/New_York), full session closes 2026-12-01T16:00:00-05:00.
- Published 2026-11-30T23:20:45.077087+00:00 (run 46535649006, evening); rules version `cd1b04f0e323`.
- Canonical record `data.json`: 10,104,039 bytes, SHA-256 `1e33cbbaa5fc3d60d981cc68839c9dd1e2c441b0bcfbd54d515ada9887503697`.
- `picks.json`: 28,615 bytes, SHA-256 `7f232ab84aca7c3438f70c8110325660b3a40a339fb12f30d502883089b146b0`.
- This file renders `brief.json` (151,336 bytes, SHA-256 `2d39c0d7a112f3a1fb919bba1c80089b51d24b0105745dc81609079d730b29b2`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/46535649006.

## 2. Service state

- Run status: **degraded**; problems: coverage_thin: stale tolerance not met (other_exceptions): Incomplete input coverage: 4743 of 4753 intended stocks had usable session bars. 0 fetch names were never attempted (fetch counts include the benchmark); s…; mail delivered.
- Delivery: Published 6:20 PM ET on Mon 30 Nov, 125.8 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Tue 1 Dec, 9:30 AM ET). (slot `after_primary`, 125.8 minutes after completion).
- Next publication (`service.expected`): the next session is 2026-12-01; it completes at 2026-12-01T16:15:00-05:00; primary slot 2026-12-01T18:16:00-05:00; retry slot 2026-12-01T20:16:00-05:00; recovery limit 2026-12-02T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2026-12-01; entry window 2026-12-01T09:30:00-05:00 to 2026-12-01T10:00:00-05:00; the morning collection starts at 2026-12-01T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-11-30T23:20:45.077087+00:00; 4,743 of 4,753 intended stocks ready (acceptance `degraded`); 3,522 measured, 9 stale.
- Stale tolerance: `not_tolerated` (9 stale against a limit of 47). Stale: ACCL, BLIV, KELYB, LEGO, MGRT, PFX, PHOE, TOVX, TRSG.
- Seed: None of the 9 stale stocks is on the seed alone; each is in the directory this run selected from.
- Follow-up: The 2026-11-27 publication's 24 stocks without a 2026-11-27 bar, read again from this run's split-adjusted fetch: 23 now carry a 2026-11-27 bar (23 with zero volume); 14 would not have been listed; 9 fall under the $3 session-close policy; 1 still has no 2026-11-27 bar. A late bar is the bar the provider served at this run's check; it never becomes a signal, plan or ticket.
- Minute bars: No plan's first day needed its minute bars tonight; minute bars are retained for 5 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-11-30T23:20:45.077087+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 2 of 2 reads accepted, verdict `complete`. Chart reader cost: 2 calls for 2 names, 2 replies; 17,198 input tokens (9,078 uncached, 4,060 written to the cache, 4,060 read from it) and 939 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 0 feasible, 2 requested of 12; selected: WEN (research_ranked), TXT (research_rotating).
- Admission: 494 reaction candidates, 311 admitted to the trade band and the chart reads (305 by the 4% scan, 6 by the dollar scan on a range-expansion, higher-volume day); 183 came through the dollar scan alone without one and are research only. Of the 20 mechanical A-band names without a veto, 9 are admitted and 11 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `not_applicable`): Earnings: no ticket to check.
- Candidate checks (flags only) for 22 of 22 names: 3 listed setups, 2 reviewed bursts, 7 discovery-admitted A+/A bursts, 10 also-quiet coils. SEC merger, tender or deal filings flagged for 3 (WEN, TXT, EW); a material 8-K item for 2 (TXT, EW); the iex bar differs past the cross-check tolerance (a flag, no block) for 20 (PCG, LH, FDS and 17 more). Unknown, and unknown is never clear: the earnings date of 3. A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a RED market: 494 reaction candidates discovered, 0 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 494 market gate: the regime admits no new longs. Anticipation: 836 momentum names, 277 quiet, 3 passing the coil checks, 3 listed, 0 tickets. Listed setups stopped at: 3 market gate: the regime admits no new longs. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: CME came closest at skip 10.0: dollar scan alone, without a range-expansion, higher-volume day: research only, no ticket and no chart read.

## 3. Market regime

- Verdict **RED** for 2026-11-30: size multiplier 0.00; grades the regime admits to a ticket: none. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: 10-session ratio 0.66 (1478 up, 2241 down) < 1.0: more breakdowns than breakouts
- Counts over 3,522 measured stocks (4,753 intended, 4,743 with a session bar, 1,221 under the $3.00 session close floor): up 4% 305, down 4% 124; up/down 25% in a quarter 706/848; up/down 25% in a month 110/197; up/down 50% in a month 16/17; up/down 13% in 34 days 1,377/1,205; 44.3% above the 40-day average.
- Ratios: 5-session 3.35 (1,126 up, 336 down, unrounded 3.3512); 10-session 0.66 (1,478 up, 2,241 down, unrounded 0.6595). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 3,522 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 124 | at or over | 379.3 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 0.66 | under | 1 | 1, not scaled | yes | yes | no |
| ratio_5d_red | red | ratio_5d 3.35 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | no | no | no |
| ratio_10d_yellow | yellow | ratio_10d 0.66 | under | 2 | 2, not scaled | yes | no | yes |
| up50_month_hot | yellow | up50_month 16 | over | 10.8 | 20 of 6,500 | yes | no | yes |

- GREEN needs all five rules quiet: fewer than 379.3 names down 4% today (it is 124); a 10-session ratio at or over 2 (it is 0.66: 1,478 up against 2,241 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 3.35, with 124 down against 305 up); and no more than 10.8 names up 50% in a month (it is 16).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: no (the 10-session ratio is -0.34 from the red line and -1.34 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-11-16 53/440 r10 0.87; 2026-11-17 60/213 r10 0.79; 2026-11-18 162/174 r10 0.62; 2026-11-19 47/352 r10 0.75; 2026-11-20 30/726 r10 0.51; 2026-11-23 338/32 r10 0.44; 2026-11-24 257/125 r10 0.52; 2026-11-25 187/50 r10 0.50; 2026-11-27 39/5 r10 0.55; 2026-11-30 305/124 r10 0.66.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $0.00 of the configured $30,000.00; 0 of 4 slots.
- Cut: PCG (anticipation, no_new_longs): breadth sizes new positions at zero tonight
- Cut: LH (anticipation, withheld): ticket withheld: at the $383.04 limit, the highest fill the ticket permits, the stop $366.83 is 4.23% away, past his 4% line; the setup stands, the ticket does not
- Cut: FDS (anticipation, withheld): ticket withheld: at the $329.89 limit, the highest fill the ticket permits, the stop $315.70 is 4.3% away, past his 4% line; the setup stands, the ticket does not

## 5. Published model tickets (0)

None. The record published no model ticket for the applicable session.

## 6. Admitted trade-band candidates (9 of 20 in the band; 494 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2026-12-01, day 2 = 2026-12-02, day 3 = 2026-12-03, day 4 = 2026-12-04, day 5 = 2026-12-07. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 4 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (9 of 9 listed: every ticket and reviewed name, then the first 7 others)

### WEN · Wendy's Company (The) Common Stock · rank 2 · A+ 10.00, final A · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $9.18 (4.91% from $8.75), open $8.69, high $9.23, low $8.52; volume 8,508,833 (2.80x the prior session, 1.26x its 50-session average), dollar volume $78.1M; 10.0% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.35 · **L+** er=0.57 r2=0.85 leg_sessions=33 leg_gain_pct=46.1 · **Y** breakouts_in_move=1 sessions_since_move_start=39 gain_since_move_start_pct=50.5 · **N+** prior_day_pct=-1.35 prior_range_pct=3.2 negative=yes narrow=no median_range_pct=3.5 · **C** base_sessions=6 breakdowns=0 bursts_in_base=0 giveback=0.21 tightness=0.89 base_volume_vs_leg=0.75 base_volume_vs_avg=0.79 · **H+** close_pos=0.93 close_above_open=yes · **RE+** vs_prior_5=1.97 vs_prior_10=1.4 bar_range_pct=7.7 · **VOL** volume_vs_prior=2.8 volume_vs_avg50=1.26 volume_rank_60=8 cv_required=no. Base 2026-11-19 to 2026-11-27, $8.35 to $9.01; extension: close 10.0% vs its 20-SMA, 27.3% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, A 8.5 (research_ranked); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The six-session base in the shaded box is visibly tight and orderly with no wide overlapping bars, and the burst bar closes near its high with a 7.7% range on nearly 3x prior volume. The one downgrade from the mechanical A+ is the tightness proxy at 0.89 — close to the 1.0 ceiling but not failing — combined with a volume rank of 8 (not top-3) and a move that is already 50.5% from start with one prior breakout in the leg, meaning the trend is not as fresh as a zero-breakout A+. The prior leg from early October is a genuine stair-step advance with good linearity (ER 0.57, R² 0.85), so the leg shape is sound.
  - Reader's main risk (commentary): The move is already 50% extended from its October start and the 20-SMA extension note (10% above, 27.3% over 20 sessions) means any broad market softness could accelerate a mean-reversion flush.
  - Reader's entry note (not the ticket): Skip if WEN opens below the burst-day close of 9.18 or gaps up more than 1% above it on weak pre-market volume, signaling either overnight reversal or an overextended open with no room for the plan's risk parameters.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN yes, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $9.20; limit $9.25; stop $8.88 (half_range, 4.00% under the limit); day-2 line $9.55; skip if it opens under $9.00; sell-half $9.99; risk a share at the limit $0.37; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 202 shares, $1,868.50; at the YELLOW size 101 shares, $934.25; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### TXT · Textron Inc. Common Stock · rank 90 · A 8.00, final C · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $83.13 (1.22% from $82.13), open $82.02, high $83.24, low $80.08; volume 13,009,870 (12.31x the prior session, 6.95x its 50-session average), dollar volume $1081.5M; -0.7% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2** up_run=1 up_closes=1 prior_day_pct=1.55 · **L+** er=0.69 r2=0.67 leg_sessions=17 leg_gain_pct=19.8 · **Y+** breakouts_in_move=0 sessions_since_move_start=37 gain_since_move_start_pct=13.8 · **N** prior_day_pct=1.55 prior_range_pct=1.1 negative=no narrow=yes median_range_pct=3 · **Cx** base_sessions=20 breakdowns=0 bursts_in_base=0 giveback=0.59 tightness=1.47 base_volume_vs_leg=1.11 base_volume_vs_avg=1.03 · **H+** close_pos=0.97 close_above_open=yes · **RE** vs_prior_5=1.19 vs_prior_10=0.68 bar_range_pct=3.8 · **VOL+** volume_vs_prior=12.31 volume_vs_avg50=6.95 volume_rank_60=1 cv_required=no. Base 2026-10-30 to 2026-11-27, $79.26 to $89.90; extension: close -0.7% vs its 20-SMA, -3.0% over 20 sessions; prior breakouts worked 1 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, C 5.5 (research_rotating); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The C check is a hard FAIL: giveback of 0.59 (threshold 0.34) and tightness of 1.47 (threshold 1.0) confirm what the chart shows — the shaded base region from late October through late November is wide and overlapping, with bars ranging across roughly 10 points ($80–$90) and no sustained compression, making this a loose, declining consolidation rather than an orderly pause. The signal bar itself is clean (close_pos 0.97, massive volume), but the base it is breaking out of is structurally defective. The prior leg is linear and the trend is young, but those positives cannot overcome a base that gave back more than half the leg's gain in a wide, choppy range.
  - Reader's main risk (commentary): The base gave back 59% of the prior leg gain with tightness 1.47x, meaning any follow-through must fight through overhead supply distributed across the entire consolidation range up to $90.
  - Reader's entry note (not the ticket): Skip if TXT opens below the burst bar's close of 83.13 or shows a gap down into the middle of the base range, confirming distribution rather than accumulation.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $83.21; limit $83.41; stop $80.08 (burst_low, 3.99% under the limit); day-2 line $86.46; skip if it opens under $81.47; sell-half $90.08; risk a share at the limit $3.33; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 22 shares, $1,835.02; at the YELLOW size 11 shares, $917.51; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### EDHL · Everbright Digital Holding Limited Ordinary Shares · rank 3 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $7.79 (8.65% from $7.17), open $7.16, high $7.88, low $7.13; volume 2,128,575 (5.45x the prior session, 3.12x its 50-session average), dollar volume $16.6M; 16.8% over its 20-session average; route burst (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.97 · **L+** er=0.47 r2=0.87 leg_sessions=53 leg_gain_pct=84.4 · **Yx** breakouts_in_move=3 sessions_since_move_start=57 gain_since_move_start_pct=99.2 · **N+** prior_day_pct=-0.97 prior_range_pct=2.4 negative=yes narrow=no median_range_pct=3.9 · **C+** base_sessions=4 breakdowns=0 bursts_in_base=0 giveback=0.1 tightness=0.49 base_volume_vs_leg=0.87 base_volume_vs_avg=0.92 · **H** close_pos=0.88 close_above_open=yes · **RE+** vs_prior_5=2.59 vs_prior_10=1.17 bar_range_pct=9.6 · **VOL** volume_vs_prior=5.45 volume_vs_avg50=3.12 volume_rank_60=6 cv_required=no. Base 2026-11-23 to 2026-11-27, $7.00 to $7.37; extension: close 16.8% vs its 20-SMA, 31.6% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $7.81; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $8.10; skip if it opens under $7.63.
- Plan rule refusal: ticket withheld: no limit above the $7.81 buy stop keeps a stop inside his 4% line — the burst day's low $7.13 caps the limit at $7.42, at or under that buy stop; the bar's midpoint $7.50 caps the limit at $7.81, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### BRUN · Boost Run Inc. Class A Common Stock · rank 4 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $4.28 (18.89% from $3.60), open $3.65, high $4.40, low $3.60; volume 4,130,977 (1.90x the prior session, 1.19x its 50-session average), dollar volume $17.7M; -19.4% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-3.74 · **L** er=0.42 r2=0.12 leg_sessions=14 leg_gain_pct=21.7 · **Y+** breakouts_in_move=0 sessions_since_move_start=5 gain_since_move_start_pct=20.2 · **N+** prior_day_pct=-3.74 prior_range_pct=10.3 negative=yes narrow=no median_range_pct=13.1 · **Cx** base_sessions=39 breakdowns=19 bursts_in_base=10 giveback=3.55 tightness=1.31 base_volume_vs_leg=1.78 base_volume_vs_avg=1.13 · **H** close_pos=0.85 close_above_open=yes · **RE** vs_prior_5=1.01 vs_prior_10=0.81 bar_range_pct=18.7 · **VOLx** volume_vs_prior=1.9 volume_vs_avg50=1.19 volume_rank_60=16 cv_required=yes. Base 2026-10-05 to 2026-11-27, $3.34 to $17.46; extension: close -19.4% vs its 20-SMA, -39.9% over 20 sessions; price under $5: explosive, wider stops; gain of 18.89% is 15% or more: the worst cell in the only event study, a 36% win rate and -9.3% at 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $4.30; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $4.45; skip if it opens under $4.19.
- Plan rule refusal: ticket withheld: no limit above the $4.30 buy stop keeps a stop inside his 4% line — the burst day's low $3.60 caps the limit at $3.75, at or under that buy stop; the bar's midpoint $4.00 caps the limit at $4.16, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### HAS · Hasbro Inc. Common Stock · rank 9 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $112.06 (2.72% from $109.09), open $108.61, high $112.90, low $107.55; volume 2,922,814 (2.19x the prior session, 1.28x its 50-session average), dollar volume $327.5M; -4.5% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.35 · **L+** er=0.68 r2=0.91 leg_sessions=36 leg_gain_pct=43.3 · **Y** breakouts_in_move=1 sessions_since_move_start=47 gain_since_move_start_pct=29.5 · **N** prior_day_pct=-1.35 prior_range_pct=2.6 negative=yes narrow=no median_range_pct=2.5 · **Cx** base_sessions=11 breakdowns=0 bursts_in_base=0 giveback=0.42 tightness=0.97 base_volume_vs_leg=0.91 base_volume_vs_avg=0.92 · **H** close_pos=0.84 close_above_open=yes · **RE+** vs_prior_5=1.26 vs_prior_10=1.26 bar_range_pct=4.8 · **VOL** volume_vs_prior=2.19 volume_vs_avg50=1.28 volume_rank_60=10 cv_required=no. Base 2026-11-12 to 2026-11-27, $108.20 to $124.62; extension: close -4.5% vs its 20-SMA, -5.9% over 20 sessions; prior breakouts worked 2 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $112.17; limit $114.81; stop $110.22 (half_range, 4.00% under the limit); day-2 line $116.54; skip if it opens under $109.82; sell-half $122.23; risk a share at the limit $4.59; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 16 shares, $1,836.96; at the YELLOW size 8 shares, $918.48; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### OCUL · Ocular Therapeutix Inc. Common Stock · rank 11 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $6.15 (4.77% from $5.87), open $5.91, high $6.17, low $5.78; volume 2,731,868 (1.62x the prior session, 0.81x its 50-session average), dollar volume $16.8M; -2.3% over its 20-session average; route burst (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-3.77 · **L+** er=0.73 r2=0.82 leg_sessions=7 leg_gain_pct=8.6 · **Y** breakouts_in_move=1 sessions_since_move_start=5 gain_since_move_start_pct=10.4 · **N** prior_day_pct=-3.77 prior_range_pct=8.2 negative=yes narrow=no median_range_pct=6.2 · **Cx** base_sessions=33 breakdowns=7 bursts_in_base=4 giveback=2.3 tightness=1.22 base_volume_vs_leg=0.78 base_volume_vs_avg=0.88 · **H+** close_pos=0.95 close_above_open=yes · **REx** vs_prior_5=0.68 vs_prior_10=0.68 bar_range_pct=6.3 · **VOLx** volume_vs_prior=1.62 volume_vs_avg50=0.81 volume_rank_60=32 cv_required=yes. Base 2026-10-13 to 2026-11-27, $5.54 to $7.75; extension: close -2.3% vs its 20-SMA, -11.8% over 20 sessions; prior breakouts worked 0 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $6.17; limit $6.21; stop $5.97 (half_range, 3.86% under the limit); day-2 line $6.40; skip if it opens under $6.03; sell-half $6.71; risk a share at the limit $0.24; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 312 shares, $1,937.52; at the YELLOW size 156 shares, $968.76; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### PHAT · Phathom Pharmaceuticals Inc. Common Stock · rank 12 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $6.19 (10.93% from $5.58), open $5.62, high $6.31, low $5.47; volume 1,818,717 (4.76x the prior session, 1.17x its 50-session average), dollar volume $11.3M; 11.1% over its 20-session average; route burst (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.06 · **L+** er=0.58 r2=0.7 leg_sessions=8 leg_gain_pct=10.4 · **Y** breakouts_in_move=1 sessions_since_move_start=5 gain_since_move_start_pct=32.8 · **N+** prior_day_pct=-1.06 prior_range_pct=3.9 negative=yes narrow=no median_range_pct=8.5 · **Cx** base_sessions=31 breakdowns=7 bursts_in_base=4 giveback=2.62 tightness=1.64 base_volume_vs_leg=1.13 base_volume_vs_avg=1.07 · **H** close_pos=0.86 close_above_open=yes · **REx** vs_prior_5=0.64 vs_prior_10=0.64 bar_range_pct=13.6 · **VOLx** volume_vs_prior=4.76 volume_vs_avg50=1.17 volume_rank_60=14 cv_required=yes. Base 2026-10-15 to 2026-11-27, $4.58 to $7.72; extension: close 11.2% vs its 20-SMA, 7.8% over 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $6.21; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $6.44; skip if it opens under $6.07.
- Plan rule refusal: ticket withheld: no limit above the $6.21 buy stop keeps a stop inside his 4% line — the burst day's low $5.47 caps the limit at $5.69, at or under that buy stop; the bar's midpoint $5.89 caps the limit at $6.13, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### RLMD · Relmada Therapeutics Inc. Common Stock · rank 14 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.06 (8.13% from $2.83), open $2.86, high $3.10, low $2.82; volume 1,873,166 (2.99x the prior session, 1.20x its 50-session average), dollar volume $5.7M; -13.6% over its 20-session average; route burst (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.08 · **L** er=0.36 r2=0.84 leg_sessions=21 leg_gain_pct=35.8 · **Y** breakouts_in_move=1 sessions_since_move_start=5 gain_since_move_start_pct=16.8 · **N+** prior_day_pct=-2.08 prior_range_pct=7.8 negative=yes narrow=no median_range_pct=9.4 · **Cx** base_sessions=9 breakdowns=4 bursts_in_base=3 giveback=1.32 tightness=2.02 base_volume_vs_leg=1.13 base_volume_vs_avg=1.22 · **H** close_pos=0.86 close_above_open=yes · **REx** vs_prior_5=0.46 vs_prior_10=0.44 bar_range_pct=9.2 · **VOL** volume_vs_prior=2.99 volume_vs_avg50=1.2 volume_rank_60=14 cv_required=no. Base 2026-11-16 to 2026-11-27, $2.54 to $4.71; extension: close -13.6% vs its 20-SMA, -14.5% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.08; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $3.18; skip if it opens under $3.00.
- Plan rule refusal: ticket withheld: no limit above the $3.08 buy stop keeps a stop inside his 4% line — the burst day's low $2.82 caps the limit at $2.93, at or under that buy stop; the bar's midpoint $2.96 caps the limit at $3.08, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### SLGL · Sol-Gel Technologies Ltd. Ordinary Shares · rank 16 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $193.84 (253.85% from $54.78), open $169.93, high $195.00, low $149.99; volume 2,631,242 (30.92x the prior session, 62.93x its 50-session average), dollar volume $510M; 197.4% over its 20-session average; route both (burst_route); flags biotech, foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-4.4 · **L+** er=0.54 r2=0.88 leg_sessions=12 leg_gain_pct=27.6 · **Y+** breakouts_in_move=0 sessions_since_move_start=8 gain_since_move_start_pct=266.9 · **N** prior_day_pct=-4.4 prior_range_pct=13.6 negative=yes narrow=no median_range_pct=7.1 · **Cx** base_sessions=37 breakdowns=6 bursts_in_base=1 giveback=1.36 tightness=1.01 base_volume_vs_leg=0.88 base_volume_vs_avg=0.97 · **H+** close_pos=0.97 close_above_open=yes · **RE+** vs_prior_5=1.71 vs_prior_10=1.71 bar_range_pct=23.2 · **VOL+** volume_vs_prior=30.92 volume_vs_avg50=62.93 volume_rank_60=1 cv_required=yes. Base 2026-10-07 to 2026-11-27, $50.61 to $79.50; extension: close 197.4% vs its 20-SMA, 183.6% over 20 sessions; gain of 253.85% is 15% or more: the worst cell in the only event study, a 36% win rate and -9.3% at 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $194.03; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $201.59; skip if it opens under $189.96.
- Plan rule refusal: ticket withheld: no limit above the $194.03 buy stop keeps a stop inside his 4% line — the burst day's low $149.99 caps the limit at $156.23, at or under that buy stop; the bar's midpoint $172.50 caps the limit at $179.68, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### 6b. Compact rows (0 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. 

## 7. Research tail (485 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (11): MTD, ECO, FDX, FMX, GE, JBTM, RAL, SJM, TPR, VLO, WHR
- mechanical grade B, below the trade band (70): CBOE, CHH, MCK, MSGR, AGL, FENC, ULTA, AAON, APUS, BE, CLS, CRWD, CV, CW, DASH, DCTH, DDOG, DOCN, ENTG, ESE, GEV, GH, GRAL, GS, HLNE, HOOD, HUM, IBTA, ILMN, IOND, ITT, JACK, KLIC, KRMN, LAKE, LEU, LITE, LPLA, LSTR, LYEL, MASS, MGRC, MPC, MYRG, NEO, NET, NTGR, NUTX, NVAX, OLLI, PESI, PH, PLAY, RBC, RGEN, RXRX, SCTX, SG, SGML, SUNB, TATT, TEM, TRXB, URI, USEA, VCYT, VRSK, VSAT, VSTM, ZS
- mechanical grade C, below the trade band (85): AKTS, COGT, KOD, RVMD, AEIS, BWXT, CABO, DINO, DY, FN, GTES, JBL, OCC, POWL, QMCO, R, RELL, SOLS, TWST, VECO, VICR, WAT, ABTC, ACMR, ADPT, ADTN, AIP, AMAT, AMBQ, AMZN, APP, ARAY, ATI, BETA, BJRI, BKSY, BLMN, CEVA, CGON, CRDO, CSQR, DELL, EFXT, EVER, FDS, FFIV, FICO, FROG, HYMC, INTT, KLAC, LIFE, LMND, LSCC, LUMN, LYNX, MAX, MKSI, MPWR, MRNA, MU, NTHI, NUE, NVMI, OPRX, ORCL, PLXS, PRME, REAL, REPL, RGLD, RMNI, RVTY, SIG, SNDK, SPCX, TBCH, TDG, TH, TPL, TYRA, VSEC, VSXY, WING, WLDN
- quality veto: up_days (66): CME, LION, TRP, NXST, BA, DIS, DRI, IMO, LII, LMT, MSM, NFLX, UNH, VRSN, LHX, SPGI, TKO, SHAK, AOMR, ATEX, ECOR, GENB, GTN, MELI, MLM, NTRA, SBUX, SPHR, SPOT, TIGO, TRIP, TTWO, XGN, VVVV, AXON, BAM, FTNT, PSIX, WDFC, CRAI, ARES, BEPC, FOSL, GWRE, OBX, QTTB, SPRY, SSP, ARCO, HUCK, LENZ, QNT, STRO, UNIT, ANGX, AVLN, MNPR, PEPG, ADRX, VNDA, BOOT, PRAX, ETRA, IMUX, WQEY, XRN
- quality veto: not_linear (167): AESI, AIRO, CRSP, DVA, FOX, IEX, JBSS, LECO, LTRX, NCT, PCVX, STDN, WIX, MRK, RSVR, TRGP, EPAM, KRSA, AMPX, APH, AVBP, AVIR, BEAM, BLLN, BLZE, CIFR, COYA, CRWV, ECHO, EME, EPRX, EROC, EXPE, FDMT, FLGT, FOXA, GALT, GOOG, GOOGL, GRML, INIO, INSG, INTC, MOH, NNE, NVDA, ORIC, OWLT, PENG, PKOH, PRLB, SEIC, SMR, STX, TTMI, VST, WDC, WGS, WOLF, WT, WULF, WYFI, PBLS, ALNT, APLD, COHR, FORM, FSLY, LWLG, MP, MRAM, MTSI, NVT, ONTO, PANW, PL, PTGX, SANM, XE, ADEA, AEHR, AEYE, AKAM, ALAB, ALOY, ATRO, AVGO, BAP, BLSM, BRKR, BTDR, CAT, CCJ, COHU, CRL, CSTL, CTKB, DXPE, EAF, FCEL, FGC, FLEX, GILT, GLW, HWM, IPGP, IREN, KEYS, LUNR, MXL, NBIS, NN, OM, PAGS, PDFS, PDYN, PI, POET, PWR, RDW, RIOT, RKLB, SDGR, SHAZ, SILC, SNOW, SPIR, TER, UCTT, VCTR, VIAV, VRT, WCC, WW, WWD, AMR, ARCB, CAKE, EQPT, HUT, KOPN, MDGL, RGTI, UMAC, XPO, ALMU, AMSC, ANET, ASTS, AXTI, CELH, DIOD, IESC, IONQ, MDB, MRX, OUST, QUBT, SITM, VELO, XMTR, GHM, OSS, TLN, ARQQ, NXPI, ZIP
- mechanical grade skip, below the trade band (70): AIIO, CGEM, CORZ, CRS, CTY, GLSI, IAM, SLS, WWB, AEVA, AIR, AVX, CBIO, CIEN, GXO, QUIK, RCL, TRNS, VPG, ACCV, OCS, BIP, CDNS, DMRC, FPS, FTAI, GPI, HPE, LIND, MEC, META, MSTR, OKTA, P, SEI, SMTC, SNPS, STRL, VSH, WPM, WSC, XPOF, YOU, AADX, ANT, AVAV, BW, HCAI, SWMR, TNXP, VTSI, WLFC, AOSL, FDXF, LASR, AGLT, CBRS, QBTS, BNAI, EVR, QLYS, RHLD, TENB, WATT, NRG, RETO, SAIQ, TARA, LYCA, PSQL
- quality veto: up_days, not_linear (16): BORR, CAVA, ELF, FGI, INBX, LNG, PACK, RDDT, SMMT, TBN, VMI, ANF, BB, EL, VKTX, ICLR

## 8. Setting up (anticipation): 3 listed, 10 also quiet

Of 836 momentum names, 277 quiet, 3 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### PCG · Pacific Gas & Electric Co. Common Stock · listed 1 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $14.32 (-0.76% today); setups TI65; compress 0.60, tight days 3, quiet days 5, volume ratio 0.63, ADR 2.5%, extension 1.05; box $13.94 to $14.51 over 4 sessions (2026-11-24 to 2026-11-30).
- research levels (record; no order is offered at them): trigger $14.53; limit $14.68; stop $14.14 (lowest low of the last 3 sessions, 3.68% under the limit); gap check above $14.61; sell-half $15.69; risk a share at the limit $0.54; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 138 shares, $2,025.84; at the YELLOW size 69 shares, $1,012.92; no new longs: the size multiplier is 0.
- No ticket: breadth sizes new positions at zero tonight (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $14.32
- Event registry: not_in_registry.

### LH · Labcorp Holdings Inc. Common Stock · listed 2 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $370.44 (0.01% today); setups TI65; compress 0.71, tight days 4, quiet days 6, volume ratio 0.88, ADR 2.2%, extension 1.01; box $363.00 to $378.88 over 10 sessions (2026-11-16 to 2026-11-30).
- research levels (record; no order is offered at them): trigger $379.25; limit $383.04; stop $366.83 (lowest low of the last 3 sessions, 4.23% under the limit); gap check above $377.85; sell-half $409.59; risk a share at the limit $16.21; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $383.04 limit, the highest fill the ticket permits, the stop $366.83 is 4.23% away, past his 4% line; the setup stands, the ticket does not (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $370.44
- Event registry: not_in_registry.

### FDS · FactSet Research Systems Inc. Common Stock · listed 3 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $321.34 (-0.55% today); setups TI65; compress 0.73, tight days 4, quiet days 4, volume ratio 0.51, ADR 3.1%, extension 0.98; box $310.51 to $326.30 over 4 sessions (2026-11-24 to 2026-11-30).
- research levels (record; no order is offered at them): trigger $326.62; limit $329.89; stop $315.70 (lowest low of the last 3 sessions, 4.30% under the limit); gap check above $327.77; sell-half $352.75; risk a share at the limit $14.19; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $329.89 limit, the highest fill the ticket permits, the stop $315.70 is 4.3% away, past his 4% line; the setup stands, the ticket does not (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $321.34
- Event registry: not_in_registry.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| LIVN | TI65 | 94.61 | 0.93 | 4 | 0.68 | 95.89 | 92.14 | 4.1 | failed compress |
| EW | TI65 | 104.94 | 0.85 | 4 | 0.82 | 108.10 | 104.60 | 3.3 | failed compress |
| MCK | TI65/MDT | 1,076.64 | 1.00 | 3 | 0.95 | 1,093.38 | 1,066.27 | 2.5 | failed compress |
| NI | TI65 | 45.02 | 0.82 | 4 | 0.84 | 45.47 | 44.80 | 1.5 | failed compress |
| SBH | TI65 | 18.36 | 0.86 | 4 | 0.82 | 18.90 | 17.66 | 7.0 | failed compress |
| VCEL | DT/TI65/MDT | 61.05 | 0.84 | 3 | 0.93 | 62.35 | 58.66 | 6.3 | failed compress |
| GKOS | DT/TI65/MDT | 262.21 | 0.87 | 3 | 0.56 | 267.08 | 248.00 | 7.7 | failed compress |
| AXGN | DT/TI65/MDT | 61.11 | 0.75 | 4 | 0.62 | 61.26 | 57.38 | 6.8 | failed extension |
| CRCT | DT/TI65/MDT | 8.90 | 1.15 | 3 | 1.17 | 9.21 | 8.43 | 9.3 | failed compress |
| KIDS | DT/TI65/MDT | 33.84 | 1.10 | 3 | 0.65 | 34.19 | 31.29 | 9.3 | failed compress |

## 9. Open model plans (0)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.


## 10. Model record

- Scorecard: 22 plans in 60 sessions (2026-09-03 to 2026-11-30): 5 settled (2 wins, 3 losses, 0 even), 0 open, 0 pending, 1 uncertain, 14 not filled, 2 unmeasured; sum of R 0.43.
- Readable as a rate: **no** (needs 20 settled); win rate n/a, average R n/a, median R n/a. These are model plans walked on bars, not trades, and no edge is established.
- How it is counted: from bars alone, a model and not a brokerage record: a daily bar books a fill only at the next open at or over the trigger and at or under the limit; a day that reaches the trigger after the open is read again from that session's retained minute bars, which book a fill in the first 30 minutes at the trigger (or the crossing minute's open over it), none after it, and leave a crossing minute that cannot order the fill against the limit or the stop uncertain; without those minutes such a day, whether or not its low also reached the stop, and an open past the limit or under the skip line that could still have filled are uncertain, counted here and in no rate; a fill at the open whose day then reaches the stop is booked at exactly the stop; the published stop is one R on the whole position, every sale weighted by the whole shares it sold; with complete bars, settled by day 5
- The model record counts 22 tickets issued from 2026-10-08 through 2026-11-13: 17 distinct setups, and 5 tickets that issued a setup again on a later night.
- By ticket: 5 settled, 1 uncertain, 14 not filled, 2 missing or stale bars. By setup: 5 settled, 1 uncertain, 10 not filled, 1 missing or stale bars.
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
- Model-record block (version 1): 22 tickets; settled 5, open 0, pending 0, uncertain 1, not_filled 14, unmeasured 2, unreadable 0, unscored 0; sum of R 0.43. Computed by the evening run from that run's fetched bars; its ticket count, bucket counts and sum of R are held to the record's scorecard, the rest is carried as computed.
- Model record, definitions: A ticket is one night's order for one stock. The scorecard counts every retained ticket once.
- Model record, definitions: A setup is a chain of tickets of one ticker and kind: a ticket continues the chain when it was issued within 5 sessions after the ticket before it and that one has no fill known (not filled, awaiting its first session, or without bars). A setup's bucket is its last ticket's.
- Model record, definitions: An era is the tickets sized against one model account (equity and risk percent).
- Model record, definitions: R is a settled ticket's model result over its risk at the model entry (the entry less the published stop, on the whole position), every sale weighted by the whole shares it sold. It counts each ticket as one unit whatever its size.
- Model record, definitions: Model dollars are a settled ticket's sale prices less its model entry, times the shares sold.
- Model record, limits: A model from bars alone, not a brokerage record: no fees, spread, slippage, tax or real execution is measured, and nothing here knows what anyone holds.
- Model record, limits: Minute bars are retained only for a first day the daily bar could not place, so a stop day usually has its daily bar alone and its range stays between that day's low and the stop.
- Model record, limits: A ticket's account is the publishing record's own, the previous brief's for the same evidence id, or the seed read off the publications in git; an account none of them gives is not guessed.

Model record, plans (22 of 22 rows, 12 of 34 columns; brief.json carries every one):

| picked | ticker | kind | shares | bucket | r | model_usd | issued_equity | account_basis | issue_no | issues | withdrawn |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-10-08 | MG | anticipation | 16 | not_filled | n/a | n/a | 10000 | seed | 1 | 1 | yes |
| 2026-10-08 | SN | anticipation | 1 | settled | 0.41 | 2.24 | 10000 | seed | 1 | 1 | yes |
| 2026-10-09 | ZIM | anticipation | 2 | not_filled | n/a | n/a | 2000 | seed | 1 | 1 | yes |
| 2026-10-27 | EXEL | anticipation | 1 | settled | 3.02 | 5.25 | 2000 | seed | 1 | 1 | no |
| 2026-10-27 | OGN | anticipation | 22 | not_filled | n/a | n/a | 2000 | seed | 1 | 2 | no |
| 2026-10-28 | MCS | anticipation | 2 | uncertain | n/a | n/a | 2000 | seed | 1 | 1 | no |
| 2026-10-28 | OGN | anticipation | 22 | not_filled | n/a | n/a | 2000 | seed | 2 | 2 | no |
| 2026-10-29 | PSNL | anticipation | 4 | not_filled | n/a | n/a | 2000 | seed | 1 | 1 | no |
| 2026-10-29 | QGEN | anticipation | 1 | not_filled | n/a | n/a | 2000 | seed | 1 | 1 | no |
| 2026-11-02 | ESRT | anticipation | 12 | not_filled | n/a | n/a | 2000 | seed | 1 | 1 | no |
| 2026-11-04 | HQY | burst | 8 | settled | -1 | -30.48 | 30000 | seed | 1 | 1 | no |
| 2026-11-04 | RCBC | burst | 15 | settled | -1 | -30.15 | 30000 | seed | 1 | 1 | no |
| 2026-11-04 | VIK | burst | 10 | settled | -1 | -30 | 30000 | seed | 1 | 1 | no |
| 2026-11-09 | MFIC | anticipation | 104 | not_filled | n/a | n/a | 30000 | seed | 1 | 4 | no |
| 2026-11-10 | MFIC | anticipation | 110 | not_filled | n/a | n/a | 30000 | seed | 2 | 4 | no |
| 2026-11-10 | UTZ | anticipation | 375 | unmeasured | n/a | n/a | 30000 | seed | 1 | 2 | no |
| 2026-11-11 | MFIC | anticipation | 117 | not_filled | n/a | n/a | 30000 | seed | 3 | 4 | no |
| 2026-11-11 | UTZ | anticipation | 375 | unmeasured | n/a | n/a | 30000 | seed | 2 | 2 | no |
| 2026-11-13 | CART | anticipation | 16 | not_filled | n/a | n/a | 30000 | seed | 1 | 1 | no |
| 2026-11-13 | CBC | anticipation | 26 | not_filled | n/a | n/a | 30000 | seed | 1 | 1 | no |
| 2026-11-13 | HZO | anticipation | 105 | not_filled | n/a | n/a | 30000 | seed | 1 | 1 | no |
| 2026-11-13 | MFIC | anticipation | 96 | not_filled | n/a | n/a | 30000 | seed | 4 | 4 | no |

Model record, setups (17 of 17 rows; brief.json carries every one):

| ticker | kind | bucket | r | issues | tickets | setup | first | last | changed |
|---|---|---|---|---|---|---|---|---|---|
| MG | anticipation | not_filled | n/a | 1 | ["2026-10-08"] | anticipation:MG:2026-10-08 | 2026-10-08 | 2026-10-08 | [] |
| SN | anticipation | settled | 0.41 | 1 | ["2026-10-08"] | anticipation:SN:2026-10-08 | 2026-10-08 | 2026-10-08 | [] |
| ZIM | anticipation | not_filled | n/a | 1 | ["2026-10-09"] | anticipation:ZIM:2026-10-09 | 2026-10-09 | 2026-10-09 | [] |
| EXEL | anticipation | settled | 3.02 | 1 | ["2026-10-27"] | anticipation:EXEL:2026-10-27 | 2026-10-27 | 2026-10-27 | [] |
| OGN | anticipation | not_filled | n/a | 2 | ["2026-10-27","2026-10-28"] | anticipation:OGN:2026-10-27 | 2026-10-27 | 2026-10-28 | [[]] |
| MCS | anticipation | uncertain | n/a | 1 | ["2026-10-28"] | anticipation:MCS:2026-10-28 | 2026-10-28 | 2026-10-28 | [] |
| PSNL | anticipation | not_filled | n/a | 1 | ["2026-10-29"] | anticipation:PSNL:2026-10-29 | 2026-10-29 | 2026-10-29 | [] |
| QGEN | anticipation | not_filled | n/a | 1 | ["2026-10-29"] | anticipation:QGEN:2026-10-29 | 2026-10-29 | 2026-10-29 | [] |
| ESRT | anticipation | not_filled | n/a | 1 | ["2026-11-02"] | anticipation:ESRT:2026-11-02 | 2026-11-02 | 2026-11-02 | [] |
| HQY | burst | settled | -1 | 1 | ["2026-11-04"] | burst:HQY:2026-11-04 | 2026-11-04 | 2026-11-04 | [] |
| RCBC | burst | settled | -1 | 1 | ["2026-11-04"] | burst:RCBC:2026-11-04 | 2026-11-04 | 2026-11-04 | [] |
| VIK | burst | settled | -1 | 1 | ["2026-11-04"] | burst:VIK:2026-11-04 | 2026-11-04 | 2026-11-04 | [] |
| MFIC | anticipation | not_filled | n/a | 4 | ["2026-11-09","2026-11-10","2026-11-11","2026-11-13"] | anticipation:MFIC:2026-11-09 | 2026-11-09 | 2026-11-13 | [["stop","shares"],["stop","shares"],["trigger","limit","stop","shares"]] |
| UTZ | anticipation | unmeasured | n/a | 2 | ["2026-11-10","2026-11-11"] | anticipation:UTZ:2026-11-10 | 2026-11-10 | 2026-11-11 | [[]] |
| CART | anticipation | not_filled | n/a | 1 | ["2026-11-13"] | anticipation:CART:2026-11-13 | 2026-11-13 | 2026-11-13 | [] |
| CBC | anticipation | not_filled | n/a | 1 | ["2026-11-13"] | anticipation:CBC:2026-11-13 | 2026-11-13 | 2026-11-13 | [] |
| HZO | anticipation | not_filled | n/a | 1 | ["2026-11-13"] | anticipation:HZO:2026-11-13 | 2026-11-13 | 2026-11-13 | [] |

Model record, eras (3 of 3 rows, 12 of 17 columns; brief.json carries every one):

| model_usd | issued_equity | label | tickets | settled | sum_r | risk_pct | from | through | setups | buckets | wins |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2.24 | 10000 | $10,000 at 0.5% risk | 2 | 1 | 0.41 | 0.5 | 2026-10-08 | 2026-10-08 | 2 | {"settled":1,"open":0,"pending":0,"uncertain":0,"not_filled":1,"unmeasured":0,"… | 1 |
| 5.25 | 2000 | $2,000 at 0.5% risk | 8 | 1 | 3.02 | 0.5 | 2026-10-09 | 2026-11-02 | 7 | {"settled":1,"open":0,"pending":0,"uncertain":1,"not_filled":6,"unmeasured":0,"… | 1 |
| -90.63 | 30000 | $30,000 at 0.5% risk | 12 | 3 | -3 | 0.5 | 2026-11-04 | 2026-11-13 | 8 | {"settled":3,"open":0,"pending":0,"uncertain":0,"not_filled":7,"unmeasured":2,"… | 0 |
- stops.labels.booked: what the model books: a stop first reached inside a session at exactly the stop price, and a session that opens at or under the stop at its open
- stops.labels.at_close: the same exit at that session's close: what holding to the close would have been, and not a fill estimate
- stops.labels.at_low: the same exit at that session's low: a worst-case bound for a stop order filled that day
- stops.labels.minute: where that session's minute bars are retained, the first minute at or under the stop: a stop order filled inside that minute would be between its low and the stop
- stops.count: 3
- stops.unexamined: 0
- stops.sum_r: booked -3, at_close -4.66, at_low -5.78
- stops.sum_usd: booked -90.63, at_close -140.78, at_low -174.64
- stops.settled_sum_r: booked 0.43, at_close -1.23, at_low -2.35

Model record, stops (3 of 3 rows, 12 of 15 columns; brief.json carries every one):

| picked | ticker | kind | shares | r | date | day | event | stopped_shares | entry | stop_price | close |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-04 | HQY | burst | 8 | {"booked":-1.0,"at_close":-1.7,"at_low":-2.04} | 2026-11-05 | 1 | stopped | 8 | 109.92 | 106.11 | 103.46 |
| 2026-11-04 | RCBC | burst | 15 | {"booked":-1.0,"at_close":-1.29,"at_low":-1.46} | 2026-11-05 | 1 | stopped | 15 | 60.94 | 58.93 | 58.34 |
| 2026-11-04 | VIK | burst | 10 | {"booked":-1.0,"at_close":-1.67,"at_low":-2.28} | 2026-11-05 | 1 | stopped | 10 | 91.17 | 88.17 | 86.16 |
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

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-11-25, 5 days before the measured session 2026-11-30. None of its 6 unresolved entries is past its review date (next due 2026-12-02). None of the 507 listed rows (494 bursts, 3 setting up, 10 also quiet) is in the registry. A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 505 listed names, an earnings date was read for 19 and SEC filings for 22 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2026-12-17); PRTH (cash_acquisition, announced 2026-09-21, review due 2026-12-17); ARX (cash_acquisition, announced 2026-08-13, review due 2026-12-17); BWIN (cash_acquisition, announced 2026-09-14, review due 2026-12-17); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2026-12-02); CCC (cash_acquisition, announced 2026-10-15, review due 2026-12-17).
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `not_applicable`; 0 ticket rows; 483 of 505 listed names had nothing read (an earnings date read for 19, SEC filings for 22).
- Not checked by SpicyStock: company news and press releases, announced earnings dates, offerings and shelf takedowns, FDA and trial dates, halts outside the morning check, delisting notices beyond 8-K item 3.01 on the names checked, index changes, lockup expiries, ex-dividend dates.

## 12. Rules

- Rules digest `cd1b04f0e323`; without the universe membership identity `68b9425552cc` (membership identity `b8f0861a49f7dde6`): the record's digest nests the universe membership identity, so it moves on any night the selection's membership moves; `digest_without_membership` is the same digest with that identity removed, and moves only when an archived rule changes.
- pipeline: trade_grades ["A+", "A"], yellow_grades ["A+"], max_reads 12, reader_policy "accepted_required_v1", reader_refusal_fraction 0.25, reader_refusal_min 1, stale_tolerance_fraction 0.01, stale_sessions_max 5, min_coverage_fraction 0.5
- plan: entry_below_pct 2.0, entry_above_pct 4.0, skip_gap_pct 8.0, entry_window_minutes 30, assumed_slippage_pct 1.0, limit_rule "stop_constrained", sizing_basis "order_limit", max_stop_pct 4.0, ideal_stop_pct 2.0, stop_risk_multiplier 0.5, gain_ceiling_pct 15.0, extension_hazard_pct 20.0, hazard_multiplier 0.5, sell_half_pct 8.0, abnormal_day_pct 10.0, gap_exit_pct 20.0, sell_half_day 3, no_progress_day 3, trail_from_day 3, final_exit_day 5, allocation_policy "combined_stages_reserved_principal_v1"
- admission: version 1, policy "burst_route_or_dollar_expansion_v1"
- grading: reader_request_version 3
- record: scorecard_min_plans 20, scorecard_sessions 60

## 13. Bounds

- brief.json: 9 candidates in detail, 0 compact, 0 moved to the tail for size. Tickets and reviewed names are always detailed; of the rest, in the stated order, the largest multiple of 4 (or all) is detailed that keeps brief.json within 250000 bytes, and the others are compact rows; only if none can be detailed are compact rows cut, to the largest multiple of 10 that fits, the rest moving to the research tail.
- This file: 9 in detail, 0 compact rows, 0 compact rows left out, 0 research-tail names not named; reviewed names in their short form: no; model-record tables printed: yes. Rule: tickets and reviewed names always in detail; then, to stay within 80000 bytes, the model-record tables are given up first, then the other names' detail (largest multiple of 2 that fits), then tail names (multiple of 50), then the reviewed names' check measurements and all but a cut reason of their reader sentences (the short form), then compact rows (multiple of 5); brief.json carries what this file leaves out.
- Research tail: 485 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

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
