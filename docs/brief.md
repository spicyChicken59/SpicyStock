# SpicyStock daily brief: measured Tue 29 Dec 2026, plans for Wed 30 Dec 2026

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate RED: size multiplier 0.0; 0 published model tickets for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "Stand aside."

## 1. Identity and binding

- Measured session: 2026-12-29 (open); plans are for **2026-12-30**, entry window 2026-12-30T09:30:00-05:00 to 2026-12-30T10:00:00-05:00 (America/New_York), full session closes 2026-12-30T16:00:00-05:00.
- Published 2026-12-29T23:20:45.630036+00:00 (run 52635640500, evening); rules version `354d7f2c34c4`.
- Canonical record `data.json`: 4,553,180 bytes, SHA-256 `23becc3717223876fc59a65593de7c7c3d1c0b7ecbaa585dc1119a1f42430396`.
- `picks.json`: 56,500 bytes, SHA-256 `484cf9e0294aeb71d7e121b13a693fa7bd16818db46cddfe613ca78a04692e4a`.
- This file renders `brief.json` (129,038 bytes, SHA-256 `f260e3d9ad6299185e1660f00bd5264348c863f5293f34fb444a9bbd32f55ab3`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/52635640500.

## 2. Service state

- Run status: **degraded**; problems: universe_cached: Live directory unavailable and no valid Nasdaq directory captured within seven days; using the curated seed; mail delivered.
- Delivery: Published 6:20 PM ET on Tue 29 Dec, 125.8 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Wed 30 Dec, 9:30 AM ET). (slot `after_primary`, 125.8 minutes after completion).
- Next publication (`service.expected`): the next session is 2026-12-30; it completes at 2026-12-30T16:15:00-05:00; primary slot 2026-12-30T18:16:00-05:00; retry slot 2026-12-30T20:16:00-05:00; recovery limit 2026-12-31T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2026-12-30; entry window 2026-12-30T09:30:00-05:00 to 2026-12-30T10:00:00-05:00; the morning collection starts at 2026-12-30T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-12-29T23:20:45.630036+00:00; 227 of 227 intended stocks ready (acceptance `ok`); 227 measured, 0 stale.
- Stale tolerance: `complete` (0 stale against a limit of 2).
- Minute bars: No plan's first day needed its minute bars tonight; minute bars are retained for 8 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-12-29T23:20:45.630036+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 1 of 1 reads accepted, verdict `complete`. Chart reader cost: 1 call for 1 name, 1 reply; 8,553 input tokens (4,493 uncached, 4,060 written to the cache, 0 read from it) and 291 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 0 feasible, 1 requested of 12; selected: CME (research_ranked).
- Admission: 44 reaction candidates, 1 admitted to the trade band and the chart reads (0 by the 4% scan, 1 by the dollar scan on a range-expansion, higher-volume day); 43 came through the dollar scan alone without one and are research only. Of the 9 mechanical A-band names without a veto, 1 is admitted and 8 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `not_applicable`): Earnings: no ticket to check.
- Candidate checks (flags only) for 16 of 16 names: 5 listed setups, 1 reviewed burst, 10 also-quiet coils. The iex bar differs past the cross-check tolerance (a flag, no block) for 13 (IDXX, PLTR, CMCSA and 10 more). A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a RED market: 44 reaction candidates discovered, 0 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 44 market gate: the regime admits no new longs. Anticipation: 64 momentum names, 42 quiet, 22 passing the coil checks, 5 listed, 0 tickets. Listed setups stopped at: 5 market gate: the regime admits no new longs. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: CME came closest at A 10.0.

## 3. Market regime

- Verdict **RED** for 2026-12-29: size multiplier 0.00; grades the regime admits to a ticket: none. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: 5-session ratio 0.25 (3 up, 12 down) < 0.5 with 1 down vs 0 up today: a fast selling phase
- Counts over 227 measured stocks (227 intended, 227 with a session bar, 0 under the $3.00 session close floor): up 4% 0, down 4% 1; up/down 25% in a quarter 34/26; up/down 25% in a month 5/0; up/down 50% in a month 0/0; up/down 13% in 34 days 51/38; 50.2% above the 40-day average.
- Ratios: 5-session 0.25 (3 up, 12 down, unrounded 0.25); 10-session 2.63 (79 up, 30 down, unrounded 2.6333). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 227 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 1 | at or over | 24.4 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 2.63 | under | 1 | 1, not scaled | no | no | no |
| ratio_5d_red | red | ratio_5d 0.25 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | yes | yes | no |
| ratio_10d_yellow | yellow | ratio_10d 2.63 | under | 2 | 2, not scaled | no | no | no |
| up50_month_hot | yellow | up50_month 0 | over | 0.7 | 20 of 6,500 | no | no | no |

- GREEN needs all five rules quiet: fewer than 24.4 names down 4% today (it is 1); a 10-session ratio at or over 2 (it is 2.63: 79 up against 30 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 0.25, with 1 down against 0 up); and no more than 0.7 names up 50% in a month (it is 0).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: no (the 10-session ratio is 1.63 from the red line and 0.63 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-12-15 4/11 r10 0.43; 2026-12-16 23/3 r10 0.59; 2026-12-17 31/1 r10 0.73; 2026-12-18 16/2 r10 0.94; 2026-12-21 2/1 r10 1.04; 2026-12-22 1/11 r10 0.86; 2026-12-23 2/0 r10 0.81; 2026-12-24 0/0 r10 1.50; 2026-12-28 0/0 r10 2.00; 2026-12-29 0/1 r10 2.63.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $0.00 of the configured $30,000.00; 6 of 4 slots (6 open model plans); $8,961.64 reserved for unfinished model plans.
- Cut: IDXX (anticipation, no_new_longs): breadth sizes new positions at zero tonight
- Cut: IBM (anticipation, no_new_longs): breadth sizes new positions at zero tonight
- Cut: PLTR (anticipation, withheld): ticket withheld: at the $213.29 limit, the highest fill the ticket permits, the stop $203.05 is 4.8% away, past his 4% line; the setup stands, the ticket does not
- Cut: CMCSA (anticipation, no_new_longs): breadth sizes new positions at zero tonight
- Cut: DIS (anticipation, no_new_longs): breadth sizes new positions at zero tonight

## 5. Published model tickets (0)

None. The record published no model ticket for the applicable session.

## 6. Admitted trade-band candidates (1 of 9 in the band; 44 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2026-12-30, day 2 = 2026-12-31, day 3 = 2027-01-04, day 4 = 2027-01-05, day 5 = 2027-01-06. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 6 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (1 of 1 listed: every ticket and reviewed name, then the first 0 others)

### CME · rank 2 · A 10.00 · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $323.66 (0.56% from $321.86), open $321.99, high $324.54, low $320.00; volume 1,210,726 (1.56x the prior session, 0.61x its 50-session average), dollar volume $391.9M; 1.9% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.03 · **L** er=0.37 r2=0.82 leg_sessions=48 leg_gain_pct=22.2 · **Y+** breakouts_in_move=0 sessions_since_move_start=60 gain_since_move_start_pct=23 · **N+** prior_day_pct=-0.03 prior_range_pct=0.6 negative=yes narrow=yes median_range_pct=1.4 · **C** base_sessions=14 breakdowns=0 bursts_in_base=0 giveback=0.31 tightness=0.66 base_volume_vs_leg=0.93 base_volume_vs_avg=0.94 · **H** close_pos=0.81 close_above_open=yes · **RE** vs_prior_5=1.17 vs_prior_10=0.61 bar_range_pct=1.4 · **VOL** volume_vs_prior=1.56 volume_vs_avg50=0.61 volume_rank_60=57 cv_required=no. Base 2026-12-08 to 2026-12-28, $304.27 to $324.49; extension: close 1.9% vs its 20-SMA, 2.0% over 20 sessions.
- Chart reader: accepted, A 8.0 (research_ranked); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): CME shows a clean 14-session consolidation box from roughly Dec 8–28 with orderly, relatively tight bars hugging the 20-day moving average, and the signal bar closes near its high with no upper tail concern. The prior leg from late September is a smooth stair-step advance of 22% over 48 sessions with high R2 (0.82), confirming genuine persistent buying rather than a gap-and-drift. The mechanical grade of A is confirmed; the setup does not reach A+ because giveback (0.31) slightly exceeds the A+ threshold, close_pos (0.81) misses the A+ 0.9 floor, and volume rank (57th of 60) is ordinary rather than elevated.
  - Reader's main risk (commentary): Volume on the burst day is well below the 50-session average (0.61x) and ranks only 57th of the last 60 sessions, meaning institutional conviction behind this particular bar is thin and follow-through is not guaranteed.
  - Reader's entry note (not the ticket): Skip if CME opens below the signal day's close (~323.66) or gaps up more than 1% above it, leaving no room within the plan's risk parameters.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN yes, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $323.98; limit $333.33; stop $320.00 (burst_low, 4.00% under the limit); day-2 line $336.61; skip if it opens under $317.19; sell-half $353.05; risk a share at the limit $13.33; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 5 shares, $1,666.65; at the YELLOW size 2 shares, $666.66; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### 6b. Compact rows (0 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. 

## 7. Research tail (43 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (8): MSI, COST, ECL, MAR, MPC, STZ, ULTA, VLO
- mechanical grade B, below the trade band (10): LLY, LMT, PLTR, ADSK, CEG, CSCO, DE, FANG, HCA, NOC
- mechanical grade C, below the trade band (4): CMI, RCL, ADI, PANW
- quality veto: up_days (12): MCD, JNJ, PH, SPG, ABBV, MMM, UNP, MCK, CVX, NUE, PWR, FTNT
- quality veto: not_linear (6): CDNS, WDAY, EOG, IBM, ROST, MPWR
- quality veto: up_days, not_linear (3): ELV, COP, STLD

## 8. Setting up (anticipation): 5 listed, 10 also quiet

Of 64 momentum names, 42 quiet, 22 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### IDXX · listed 1 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $729.25 (-0.12% today); setups TI65, MDT; compress 0.50, tight days 4, quiet days 6, volume ratio 0.40, ADR 1.9%, extension 1.02; box $702.52 to $735.00 over 7 sessions (2026-12-18 to 2026-12-29).
- research levels (record; no order is offered at them): trigger $735.73; limit $743.09; stop $724.52 (lowest low of the last 3 sessions, 2.50% under the limit); gap check above $743.84; sell-half $794.59; risk a share at the limit $18.57; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 4 shares, $2,972.36; at the YELLOW size 2 shares, $1,486.18; no new longs: the size multiplier is 0.
- No ticket: breadth sizes new positions at zero tonight (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $729.25
- Event registry: not_in_registry.

### IBM · listed 2 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $284.51 (0.97% today); setups TI65; compress 0.62, tight days 6, quiet days 6, volume ratio 0.52, ADR 3.2%, extension 1.04; box $273.81 to $285.78 over 7 sessions (2026-12-18 to 2026-12-29).
- research levels (record; no order is offered at them): trigger $286.06; limit $288.92; stop $280.99 (lowest low of the last 3 sessions, 2.74% under the limit); gap check above $290.20; sell-half $308.94; risk a share at the limit $7.93; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 9 shares, $2,600.28; at the YELLOW size 4 shares, $1,155.68; no new longs: the size multiplier is 0.
- No ticket: breadth sizes new positions at zero tonight (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $284.51
- Event registry: not_in_registry.

### PLTR · listed 3 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $208.53 (0.83% today); setups DT, TI65, MDT; compress 0.59, tight days 5, quiet days 6, volume ratio 0.64, ADR 3.8%, extension 1.09; box $194.15 to $210.97 over 7 sessions (2026-12-18 to 2026-12-29).
- research levels (record; no order is offered at them): trigger $211.18; limit $213.29; stop $203.05 (lowest low of the last 3 sessions, 4.80% under the limit); gap check above $212.70; sell-half $228.07; risk a share at the limit $10.24; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $213.29 limit, the highest fill the ticket permits, the stop $203.05 is 4.8% away, past his 4% line; the setup stands, the ticket does not (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $208.53
- Event registry: not_in_registry.

### CMCSA · listed 4 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $27.51 (-0.07% today); setups TI65; compress 0.70, tight days 5, quiet days 6, volume ratio 0.61, ADR 2.8%, extension 1.05; box $26.41 to $27.68 over 5 sessions (2026-12-22 to 2026-12-29).
- research levels (record; no order is offered at them): trigger $27.71; limit $27.99; stop $27.12 (lowest low of the last 3 sessions, 3.11% under the limit); gap check above $28.06; sell-half $29.93; risk a share at the limit $0.87; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 86 shares, $2,407.14; at the YELLOW size 43 shares, $1,203.57; no new longs: the size multiplier is 0.
- No ticket: breadth sizes new positions at zero tonight (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $27.51
- Event registry: not_in_registry.

### DIS · listed 5 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $135.50 (0.15% today); setups TI65, MDT; compress 0.75, tight days 4, quiet days 4, volume ratio 0.67, ADR 1.7%, extension 1.03; box $133.00 to $136.64 over 4 sessions (2026-12-23 to 2026-12-29).
- research levels (record; no order is offered at them): trigger $136.78; limit $138.15; stop $134.84 (lowest low of the last 3 sessions, 2.40% under the limit); gap check above $138.21; sell-half $147.72; risk a share at the limit $3.31; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 22 shares, $3,039.30; at the YELLOW size 11 shares, $1,519.65; no new longs: the size multiplier is 0.
- No ticket: breadth sizes new positions at zero tonight (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $135.50
- Event registry: not_in_registry.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| EW | TI65 | 105.30 | 0.48 | 4 | 0.48 | 107.52 | 105.12 | 2.3 | outside the top 5 |
| T | TI65 | 24.41 | 0.65 | 6 | 0.51 | 24.71 | 24.13 | 2.4 | outside the top 5 |
| AMZN | TI65 | 273.99 | 0.46 | 6 | 0.52 | 275.87 | 271.90 | 1.5 | outside the top 5 |
| VEEV | DT | 277.20 | 0.55 | 5 | 0.51 | 279.12 | 272.99 | 2.2 | outside the top 5 |
| META | TI65 | 722.07 | 0.52 | 4 | 0.47 | 745.36 | 719.61 | 3.6 | outside the top 5 |
| V | TI65 | 446.89 | 0.53 | 4 | 0.52 | 449.08 | 442.02 | 1.6 | outside the top 5 |
| NOC | TI65 | 582.75 | 0.71 | 3 | 0.57 | 591.58 | 577.03 | 2.5 | outside the top 5 |
| LMT | TI65 | 627.32 | 0.67 | 3 | 0.40 | 635.17 | 618.79 | 2.6 | outside the top 5 |
| PG | TI65 | 175.31 | 0.62 | 4 | 0.57 | 177.19 | 174.24 | 1.7 | outside the top 5 |
| MA | TI65 | 683.18 | 0.58 | 3 | 0.59 | 686.68 | 675.03 | 1.7 | outside the top 5 |

## 9. Open model plans (6)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.

- **CART** (anticipation, picked 2026-12-21, red): status `unmeasured`, day 0; trigger $57.08, limit $57.65, stop $55.89; 21 shares (21 remaining); last close n/a on None. The record's own sentence for its model plan, not an instruction to the reader: "No bars for CART tonight; follow the plan's own stop at $55.89 and its day-5 exit."
- **STN** (anticipation, picked 2026-12-21, red): status `unmeasured`, day 0; trigger $91.31, limit $92.22, stop $88.56; 10 shares (10 remaining); last close n/a on None. The record's own sentence for its model plan, not an instruction to the reader: "No bars for STN tonight; follow the plan's own stop at $88.56 and its day-5 exit."
- **YUMC** (anticipation, picked 2026-12-21, red): status `unmeasured`, day 0; trigger $52.61, limit $53.14, stop $51.21; 19 shares (19 remaining); last close n/a on None. The record's own sentence for its model plan, not an instruction to the reader: "No bars for YUMC tonight; follow the plan's own stop at $51.21 and its day-5 exit."
- **APG** (anticipation, picked 2026-12-22, red): status `unmeasured`, day 0; trigger $46.21, limit $46.67, stop $44.96; 21 shares (21 remaining); last close n/a on None. The record's own sentence for its model plan, not an instruction to the reader: "No bars for APG tonight; follow the plan's own stop at $44.96 and its day-5 exit."
- **STN** (anticipation, picked 2026-12-22, red): status `unmeasured`, day 0; trigger $91.31, limit $92.22, stop $88.88; 11 shares (11 remaining); last close n/a on None. The record's own sentence for its model plan, not an instruction to the reader: "No bars for STN tonight; follow the plan's own stop at $88.88 and its day-5 exit."
- **SYNA** (anticipation, picked 2026-12-22, red): status `unmeasured`, day 0; trigger $118.34, limit $119.52, stop $117.18; 32 shares (32 remaining); last close n/a on None. The record's own sentence for its model plan, not an instruction to the reader: "No bars for SYNA tonight; follow the plan's own stop at $117.18 and its day-5 exit."

## 10. Model record

- Scorecard: 43 plans in 60 sessions (2026-10-02 to 2026-12-29): 0 settled (0 wins, 0 losses, 0 even), 0 open, 0 pending, 0 uncertain, 4 not filled, 39 unmeasured; sum of R n/a.
- Readable as a rate: **no** (needs 20 settled); win rate n/a, average R n/a, median R n/a. These are model plans walked on bars, not trades, and no edge is established.
- How it is counted: from bars alone, a model and not a brokerage record: a daily bar books a fill only at the next open at or over the trigger and at or under the limit; a day that reaches the trigger after the open is read again from that session's retained minute bars, which book a fill in the first 30 minutes at the trigger (or the crossing minute's open over it), none after it, and leave a crossing minute that cannot order the fill against the limit or the stop uncertain; without those minutes such a day, whether or not its low also reached the stop, and an open past the limit or under the skip line that could still have filled are uncertain, counted here and in no rate; a fill at the open whose day then reaches the stop is booked at exactly the stop; the published stop is one R on the whole position, every sale weighted by the whole shares it sold; with complete bars, settled by day 5
- The model record counts 43 tickets issued from 2026-10-08 through 2026-12-22: 35 distinct setups, and 8 tickets that issued a setup again on a later night.
- By ticket: 4 not filled, 39 missing or stale bars. By setup: 4 not filled, 31 missing or stale bars.
- Issued more than once: OGN anticipation 2 times (2026-10-27 to 2026-10-28); MFIC anticipation 4 times (2026-11-09 to 2026-11-13); UTZ anticipation 2 times (2026-11-10 to 2026-11-11); AWK anticipation 2 times (2026-12-08 to 2026-12-09); CART anticipation 2 times (2026-12-18 to 2026-12-21); STN anticipation 2 times (2026-12-21 to 2026-12-22). No ticket that was later issued again has a fill known, so re-issues raise the ticket counts and add nothing to the sum of R.
- No ticket has settled, so there is no R to sum.
- The tickets were sized against 3 model accounts: $10,000 at 0.5% risk (2 tickets, none settled); $2,000 at 0.5% risk (8 tickets, none settled); $30,000 at 0.5% risk (33 tickets, none settled).
- 3 counted tickets were withdrawn by a later run of their own session and stay in the record and in these counts: MG 2026-10-08, SN 2026-10-08, ZIM 2026-10-09.
- Model-record block (version 1): 43 tickets; settled 0, open 0, pending 0, uncertain 0, not_filled 4, unmeasured 39, unreadable 0, unscored 0; sum of R n/a. Computed by the evening run from that run's fetched bars; its ticket count, bucket counts and sum of R are held to the record's scorecard, the rest is carried as computed.
- Model record, definitions: A ticket is one night's order for one stock. The scorecard counts every retained ticket once.
- Model record, definitions: A setup is a chain of tickets of one ticker and kind: a ticket continues the chain when it was issued within 5 sessions after the ticket before it and that one has no fill known (not filled, awaiting its first session, or without bars). A setup's bucket is its last ticket's.
- Model record, definitions: An era is the tickets sized against one model account (equity and risk percent).
- Model record, definitions: R is a settled ticket's model result over its risk at the model entry (the entry less the published stop, on the whole position), every sale weighted by the whole shares it sold. It counts each ticket as one unit whatever its size.
- Model record, definitions: Model dollars are a settled ticket's sale prices less its model entry, times the shares sold.
- Model record, limits: A model from bars alone, not a brokerage record: no fees, spread, slippage, tax or real execution is measured, and nothing here knows what anyone holds.
- Model record, limits: Minute bars are retained only for a first day the daily bar could not place, so a stop day usually has its daily bar alone and its range stays between that day's low and the stop.
- Model record, limits: A ticket's account is the publishing record's own, the previous brief's for the same evidence id, or the seed read off the publications in git; an account none of them gives is not guessed.

Model record, plans (30 of 43 rows, 12 of 34 columns; brief.json carries every one):

| picked | ticker | kind | shares | bucket | r | model_usd | issued_equity | account_basis | issue_no | issues | withdrawn |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-10-08 | MG | anticipation | 16 | unmeasured | n/a | n/a | 10000 | seed | 1 | 1 | yes |
| 2026-10-08 | SN | anticipation | 1 | unmeasured | n/a | n/a | 10000 | seed | 1 | 1 | yes |
| 2026-10-09 | ZIM | anticipation | 2 | unmeasured | n/a | n/a | 2000 | seed | 1 | 1 | yes |
| 2026-10-27 | EXEL | anticipation | 1 | unmeasured | n/a | n/a | 2000 | seed | 1 | 1 | no |
| 2026-10-27 | OGN | anticipation | 22 | unmeasured | n/a | n/a | 2000 | seed | 1 | 2 | no |
| 2026-10-28 | MCS | anticipation | 2 | unmeasured | n/a | n/a | 2000 | seed | 1 | 1 | no |
| 2026-10-28 | OGN | anticipation | 22 | unmeasured | n/a | n/a | 2000 | seed | 2 | 2 | no |
| 2026-10-29 | PSNL | anticipation | 4 | unmeasured | n/a | n/a | 2000 | seed | 1 | 1 | no |
| 2026-10-29 | QGEN | anticipation | 1 | unmeasured | n/a | n/a | 2000 | seed | 1 | 1 | no |
| 2026-11-02 | ESRT | anticipation | 12 | unmeasured | n/a | n/a | 2000 | seed | 1 | 1 | no |
| 2026-11-04 | HQY | burst | 8 | unmeasured | n/a | n/a | 30000 | seed | 1 | 1 | no |
| 2026-11-04 | RCBC | burst | 15 | unmeasured | n/a | n/a | 30000 | seed | 1 | 1 | no |
| 2026-11-04 | VIK | burst | 10 | unmeasured | n/a | n/a | 30000 | seed | 1 | 1 | no |
| 2026-11-09 | MFIC | anticipation | 104 | unmeasured | n/a | n/a | 30000 | seed | 1 | 4 | no |
| 2026-11-10 | MFIC | anticipation | 110 | unmeasured | n/a | n/a | 30000 | seed | 2 | 4 | no |
| 2026-11-10 | UTZ | anticipation | 375 | unmeasured | n/a | n/a | 30000 | seed | 1 | 2 | no |
| 2026-11-11 | MFIC | anticipation | 117 | unmeasured | n/a | n/a | 30000 | seed | 3 | 4 | no |
| 2026-11-11 | UTZ | anticipation | 375 | unmeasured | n/a | n/a | 30000 | seed | 2 | 2 | no |
| 2026-11-13 | CART | anticipation | 16 | unmeasured | n/a | n/a | 30000 | seed | 1 | 1 | no |
| 2026-11-13 | CBC | anticipation | 26 | unmeasured | n/a | n/a | 30000 | seed | 1 | 1 | no |
| 2026-11-13 | HZO | anticipation | 105 | unmeasured | n/a | n/a | 30000 | seed | 1 | 1 | no |
| 2026-11-13 | MFIC | anticipation | 96 | unmeasured | n/a | n/a | 30000 | seed | 4 | 4 | no |
| 2026-12-02 | ICE | anticipation | 5 | not_filled | n/a | n/a | 30000 | carried | 1 | 1 | no |
| 2026-12-02 | SIGI | anticipation | 9 | unmeasured | n/a | n/a | 30000 | carried | 1 | 1 | no |
| 2026-12-02 | SYNA | anticipation | 11 | unmeasured | n/a | n/a | 30000 | carried | 1 | 1 | no |
| 2026-12-03 | MDLZ | anticipation | 16 | not_filled | n/a | n/a | 30000 | carried | 1 | 1 | no |
| 2026-12-04 | ALH | anticipation | 34 | unmeasured | n/a | n/a | 30000 | carried | 1 | 1 | no |
| 2026-12-04 | DRI | anticipation | 3 | unmeasured | n/a | n/a | 30000 | carried | 1 | 1 | no |
| 2026-12-04 | PERI | anticipation | 125 | unmeasured | n/a | n/a | 30000 | carried | 1 | 1 | no |
| 2026-12-07 | MAR | anticipation | 3 | not_filled | n/a | n/a | 30000 | carried | 1 | 1 | no |

Model record, setups (30 of 35 rows; brief.json carries every one):

| ticker | kind | bucket | r | issues | tickets | setup | first | last | changed |
|---|---|---|---|---|---|---|---|---|---|
| MG | anticipation | unmeasured | n/a | 1 | ["2026-10-08"] | anticipation:MG:2026-10-08 | 2026-10-08 | 2026-10-08 | [] |
| SN | anticipation | unmeasured | n/a | 1 | ["2026-10-08"] | anticipation:SN:2026-10-08 | 2026-10-08 | 2026-10-08 | [] |
| ZIM | anticipation | unmeasured | n/a | 1 | ["2026-10-09"] | anticipation:ZIM:2026-10-09 | 2026-10-09 | 2026-10-09 | [] |
| EXEL | anticipation | unmeasured | n/a | 1 | ["2026-10-27"] | anticipation:EXEL:2026-10-27 | 2026-10-27 | 2026-10-27 | [] |
| OGN | anticipation | unmeasured | n/a | 2 | ["2026-10-27","2026-10-28"] | anticipation:OGN:2026-10-27 | 2026-10-27 | 2026-10-28 | [[]] |
| MCS | anticipation | unmeasured | n/a | 1 | ["2026-10-28"] | anticipation:MCS:2026-10-28 | 2026-10-28 | 2026-10-28 | [] |
| PSNL | anticipation | unmeasured | n/a | 1 | ["2026-10-29"] | anticipation:PSNL:2026-10-29 | 2026-10-29 | 2026-10-29 | [] |
| QGEN | anticipation | unmeasured | n/a | 1 | ["2026-10-29"] | anticipation:QGEN:2026-10-29 | 2026-10-29 | 2026-10-29 | [] |
| ESRT | anticipation | unmeasured | n/a | 1 | ["2026-11-02"] | anticipation:ESRT:2026-11-02 | 2026-11-02 | 2026-11-02 | [] |
| HQY | burst | unmeasured | n/a | 1 | ["2026-11-04"] | burst:HQY:2026-11-04 | 2026-11-04 | 2026-11-04 | [] |
| RCBC | burst | unmeasured | n/a | 1 | ["2026-11-04"] | burst:RCBC:2026-11-04 | 2026-11-04 | 2026-11-04 | [] |
| VIK | burst | unmeasured | n/a | 1 | ["2026-11-04"] | burst:VIK:2026-11-04 | 2026-11-04 | 2026-11-04 | [] |
| MFIC | anticipation | unmeasured | n/a | 4 | ["2026-11-09","2026-11-10","2026-11-11","2026-11-13"] | anticipation:MFIC:2026-11-09 | 2026-11-09 | 2026-11-13 | [["stop","shares"],["stop","shares"],["trigger","limit","stop","shares"]] |
| UTZ | anticipation | unmeasured | n/a | 2 | ["2026-11-10","2026-11-11"] | anticipation:UTZ:2026-11-10 | 2026-11-10 | 2026-11-11 | [[]] |
| CART | anticipation | unmeasured | n/a | 1 | ["2026-11-13"] | anticipation:CART:2026-11-13 | 2026-11-13 | 2026-11-13 | [] |
| CBC | anticipation | unmeasured | n/a | 1 | ["2026-11-13"] | anticipation:CBC:2026-11-13 | 2026-11-13 | 2026-11-13 | [] |
| HZO | anticipation | unmeasured | n/a | 1 | ["2026-11-13"] | anticipation:HZO:2026-11-13 | 2026-11-13 | 2026-11-13 | [] |
| ICE | anticipation | not_filled | n/a | 1 | ["2026-12-02"] | anticipation:ICE:2026-12-02 | 2026-12-02 | 2026-12-02 | [] |
| SIGI | anticipation | unmeasured | n/a | 1 | ["2026-12-02"] | anticipation:SIGI:2026-12-02 | 2026-12-02 | 2026-12-02 | [] |
| SYNA | anticipation | unmeasured | n/a | 1 | ["2026-12-02"] | anticipation:SYNA:2026-12-02 | 2026-12-02 | 2026-12-02 | [] |
| MDLZ | anticipation | not_filled | n/a | 1 | ["2026-12-03"] | anticipation:MDLZ:2026-12-03 | 2026-12-03 | 2026-12-03 | [] |
| ALH | anticipation | unmeasured | n/a | 1 | ["2026-12-04"] | anticipation:ALH:2026-12-04 | 2026-12-04 | 2026-12-04 | [] |
| DRI | anticipation | unmeasured | n/a | 1 | ["2026-12-04"] | anticipation:DRI:2026-12-04 | 2026-12-04 | 2026-12-04 | [] |
| PERI | anticipation | unmeasured | n/a | 1 | ["2026-12-04"] | anticipation:PERI:2026-12-04 | 2026-12-04 | 2026-12-04 | [] |
| MAR | anticipation | not_filled | n/a | 1 | ["2026-12-07"] | anticipation:MAR:2026-12-07 | 2026-12-07 | 2026-12-07 | [] |
| AWK | anticipation | unmeasured | n/a | 2 | ["2026-12-08","2026-12-09"] | anticipation:AWK:2026-12-08 | 2026-12-08 | 2026-12-09 | [["stop","shares"]] |
| CLX | anticipation | unmeasured | n/a | 1 | ["2026-12-08"] | anticipation:CLX:2026-12-08 | 2026-12-08 | 2026-12-08 | [] |
| IDXX | anticipation | not_filled | n/a | 1 | ["2026-12-09"] | anticipation:IDXX:2026-12-09 | 2026-12-09 | 2026-12-09 | [] |
| CART | anticipation | unmeasured | n/a | 2 | ["2026-12-18","2026-12-21"] | anticipation:CART:2026-12-18 | 2026-12-18 | 2026-12-21 | [["trigger","limit","stop","shares"]] |
| PERI | anticipation | unmeasured | n/a | 1 | ["2026-12-18"] | anticipation:PERI:2026-12-18 | 2026-12-18 | 2026-12-18 | [] |

Model record, eras (3 of 3 rows, 12 of 17 columns; brief.json carries every one):

| model_usd | issued_equity | label | tickets | settled | sum_r | risk_pct | from | through | setups | buckets | wins |
|---|---|---|---|---|---|---|---|---|---|---|---|
| n/a | 10000 | $10,000 at 0.5% risk | 2 | 0 | n/a | 0.5 | 2026-10-08 | 2026-10-08 | 2 | {"settled":0,"open":0,"pending":0,"uncertain":0,"not_filled":0,"unmeasured":2,"… | 0 |
| n/a | 2000 | $2,000 at 0.5% risk | 8 | 0 | n/a | 0.5 | 2026-10-09 | 2026-11-02 | 7 | {"settled":0,"open":0,"pending":0,"uncertain":0,"not_filled":0,"unmeasured":8,"… | 0 |
| n/a | 30000 | $30,000 at 0.5% risk | 33 | 0 | n/a | 0.5 | 2026-11-04 | 2026-12-22 | 26 | {"settled":0,"open":0,"pending":0,"uncertain":0,"not_filled":4,"unmeasured":29,… | 0 |
- stops.labels.booked: what the model books: a stop first reached inside a session at exactly the stop price, and a session that opens at or under the stop at its open
- stops.labels.at_close: the same exit at that session's close: what holding to the close would have been, and not a fill estimate
- stops.labels.at_low: the same exit at that session's low: a worst-case bound for a stop order filled that day
- stops.labels.minute: where that session's minute bars are retained, the first minute at or under the stop: a stop order filled inside that minute would be between its low and the stop
- stops.count: 0
- stops.unexamined: 0
- stops.sum_r: booked n/a, at_close n/a, at_low n/a
- stops.sum_usd: booked n/a, at_close n/a, at_low n/a
- stops.settled_sum_r: booked n/a, at_close n/a, at_low n/a
- Pick ledger (picks.json): 43 picks over 32 distinct tickers; repeated: MFIC x4, CART x3, AWK x2, OGN x2, PERI x2, STN x2, SYNA x2, UTZ x2; by kind anticipation 40, burst 3; by regime at the pick yellow 43; picks in the scorecard window 43 against 43 plans counted. A pick is one published model ticket; the same stock listed on several nights is several picks, and each counts as its own plan in the scorecard. Picks made under different archived accounts are sized differently; a pick carries its shares, not the account it was sized for.

| picked | ticker | kind | regime | shares | trigger | limit | stop |
|---|---|---|---|---|---|---|---|
| 2026-12-22 | SYNA | anticipation | yellow | 32 | 118.34 | 119.52 | 117.18 |
| 2026-12-22 | STN | anticipation | yellow | 11 | 91.31 | 92.22 | 88.88 |
| 2026-12-22 | APG | anticipation | yellow | 21 | 46.21 | 46.67 | 44.96 |
| 2026-12-21 | YUMC | anticipation | yellow | 19 | 52.61 | 53.14 | 51.21 |
| 2026-12-21 | STN | anticipation | yellow | 10 | 91.31 | 92.22 | 88.56 |
| 2026-12-21 | CART | anticipation | yellow | 21 | 57.08 | 57.65 | 55.89 |
| 2026-12-18 | RYTM | anticipation | yellow | 12 | 129.13 | 130.42 | 127.41 |
| 2026-12-18 | PERI | anticipation | yellow | 150 | 11.72 | 11.84 | 11.59 |
| 2026-12-18 | CART | anticipation | yellow | 17 | 57.17 | 57.74 | 55.59 |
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

3 older picks left out (the newest 40 retained picks by pick date; picks.json carries every one).

## 11. Event registry and coverage

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-11-25, 34 days before the measured session 2026-12-29. 6 of 6 unresolved entries are past their review date: ZIM 27 days, ARX 12 days, BWIN 12 days, CCC 12 days, MG 12 days, PRTH 12 days. Each stays blocked for a SpicyStock ticket; this record does not establish its current status. None of the 59 listed rows (44 bursts, 5 setting up, 10 also quiet) is in the registry. A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 55 listed names, an earnings date was read for 16 and SEC filings for 16 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2026-12-17); PRTH (cash_acquisition, announced 2026-09-21, review due 2026-12-17); ARX (cash_acquisition, announced 2026-08-13, review due 2026-12-17); BWIN (cash_acquisition, announced 2026-09-14, review due 2026-12-17); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2026-12-02); CCC (cash_acquisition, announced 2026-10-15, review due 2026-12-17).
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `not_applicable`; 0 ticket rows; 39 of 55 listed names had nothing read (an earnings date read for 16, SEC filings for 16).
- Not checked by SpicyStock: company news and press releases, announced earnings dates, offerings and shelf takedowns, FDA and trial dates, halts outside the morning check, delisting notices beyond 8-K item 3.01 on the names checked, index changes, lockup expiries, ex-dividend dates.

## 12. Rules

- Rules digest `354d7f2c34c4`; without the universe membership identity `68b9425552cc` (membership identity `727f3c9664f6a0eb`): the record's digest nests the universe membership identity, so it moves on any night the selection's membership moves; `digest_without_membership` is the same digest with that identity removed, and moves only when an archived rule changes.
- pipeline: trade_grades ["A+", "A"], yellow_grades ["A+"], max_reads 12, reader_policy "accepted_required_v1", reader_refusal_fraction 0.25, reader_refusal_min 1, stale_tolerance_fraction 0.01, stale_sessions_max 5, min_coverage_fraction 0.5
- plan: entry_below_pct 2.0, entry_above_pct 4.0, skip_gap_pct 8.0, entry_window_minutes 30, assumed_slippage_pct 1.0, limit_rule "stop_constrained", sizing_basis "order_limit", max_stop_pct 4.0, ideal_stop_pct 2.0, stop_risk_multiplier 0.5, gain_ceiling_pct 15.0, extension_hazard_pct 20.0, hazard_multiplier 0.5, sell_half_pct 8.0, abnormal_day_pct 10.0, gap_exit_pct 20.0, sell_half_day 3, no_progress_day 3, trail_from_day 3, final_exit_day 5, allocation_policy "combined_stages_reserved_principal_v1"
- admission: version 1, policy "burst_route_or_dollar_expansion_v1"
- grading: reader_request_version 3
- record: scorecard_min_plans 20, scorecard_sessions 60

## 13. Bounds

- brief.json: 1 candidates in detail, 0 compact, 0 moved to the tail for size. Tickets and reviewed names are always detailed; of the rest, in the stated order, the largest multiple of 4 (or all) is detailed that keeps brief.json within 250000 bytes, and the others are compact rows; only if none can be detailed are compact rows cut, to the largest multiple of 10 that fits, the rest moving to the research tail.
- This file: 1 in detail, 0 compact rows, 0 compact rows left out, 0 research-tail names not named; reviewed names in their short form: no; model-record tables printed: yes. Rule: tickets and reviewed names always in detail; then, to stay within 80000 bytes, the model-record tables are given up first, then the other names' detail (largest multiple of 2 that fits), then tail names (multiple of 50), then the reviewed names' check measurements and all but a cut reason of their reader sentences (the short form), then compact rows (multiple of 5); brief.json carries what this file leaves out.
- Research tail: 43 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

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
