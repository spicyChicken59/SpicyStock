# SpicyStock daily brief: measured Fri 11 Dec 2026, plans for Mon 14 Dec 2026

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate RED: size multiplier 0.0; 0 published model tickets for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "Stand aside."

## 1. Identity and binding

- Measured session: 2026-12-11 (open); plans are for **2026-12-14**, entry window 2026-12-14T09:30:00-05:00 to 2026-12-14T10:00:00-05:00 (America/New_York), full session closes 2026-12-14T16:00:00-05:00.
- Published 2026-12-11T23:20:27.272366+00:00 (run 48896909004, evening); rules version `e079fae65249`.
- Canonical record `data.json`: 10,741,602 bytes, SHA-256 `f7d48773e6b5f7239221d7e35bab0e747b68c9d4abf861e6429c8f911f5ac0fc`.
- `picks.json`: 44,551 bytes, SHA-256 `51ed899c00e5b76c8e784708d1756ac5a016fc60a75a9ffd374be946ae380e8f`.
- This file renders `brief.json` (235,431 bytes, SHA-256 `8f1ccc7015085e5c16e05ec8d77f23a4e2b15303b47cf461aeeab52278c77918`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/48896909004.

## 2. Service state

- Run status: **ok**; problems: none; mail delivered.
- Delivery: Published 6:20 PM ET on Fri 11 Dec, 125.5 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Mon 14 Dec, 9:30 AM ET). (slot `after_primary`, 125.5 minutes after completion).
- Next publication (`service.expected`): the next session is 2026-12-14; it completes at 2026-12-14T16:15:00-05:00; primary slot 2026-12-14T18:16:00-05:00; retry slot 2026-12-14T20:16:00-05:00; recovery limit 2026-12-15T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2026-12-14; entry window 2026-12-14T09:30:00-05:00 to 2026-12-14T10:00:00-05:00; the morning collection starts at 2026-12-14T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-12-11T23:20:27.272366+00:00; 4,731 of 4,744 intended stocks ready (acceptance `degraded`); 3,471 measured, 13 stale.
- Stale tolerance: `tolerated` (13 stale against a limit of 47). Stale: ANGH, BRID, CLPS, CUB, EEIQ, ELLO, GRAN, KELYB, MAYS, OGN, OPTT, RDIB, TRSG.
- Seed: None of the 13 stale stocks is on the seed alone; each is in the directory this run selected from.
- Follow-up: The 2026-12-10 publication's 14 stocks without a 2026-12-10 bar, read again from this run's split-adjusted fetch: 14 now carry a 2026-12-10 bar (14 with zero volume); 8 would not have been listed; 6 fall under the $3 session-close policy. A late bar is the bar the provider served at this run's check; it never becomes a signal, plan or ticket.
- Minute bars: No plan's first day needed its minute bars tonight; minute bars are retained for 7 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-12-11T23:20:27.272366+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 2 of 2 reads accepted, verdict `complete`. Chart reader cost: 2 calls for 2 names, 2 replies; 17,215 input tokens (9,095 uncached, 4,060 written to the cache, 4,060 read from it) and 815 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 0 feasible, 2 requested of 12; selected: CRVL (research_ranked), WD (research_rotating).
- Admission: 582 reaction candidates, 243 admitted to the trade band and the chart reads (214 by the 4% scan, 29 by the dollar scan on a range-expansion, higher-volume day); 339 came through the dollar scan alone without one and are research only. Of the 85 mechanical A-band names without a veto, 47 are admitted and 38 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `not_applicable`): Earnings: no ticket to check.
- Candidate checks (flags only) for 62 of 62 names: 5 listed setups, 2 reviewed bursts, 45 discovery-admitted A+/A bursts, 10 also-quiet coils. SEC merger, tender or deal filings flagged for 8 (MCK, XRN, ARKO and 5 more); a material 8-K item for 3 (MCK, XRN, BCPC); earnings reported after the signal, estimated in or near the hold window, or overdue for 1 (ORMP); the iex bar differs past the cross-check tolerance (a flag, no block) for 57 (IDXX, DIS, LLYVK and 54 more). Unknown, and unknown is never clear: the earnings date of 9. A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a RED market: 582 reaction candidates discovered, 0 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 582 market gate: the regime admits no new longs. Anticipation: 912 momentum names, 317 quiet, 15 passing the coil checks, 5 listed, 0 tickets. Listed setups stopped at: 5 market gate: the regime admits no new longs. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: CRVL came closest at A 10.0.

## 3. Market regime

- Verdict **RED** for 2026-12-11: size multiplier 0.00; grades the regime admits to a ticket: none. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: 10-session ratio 0.92 (1615 up, 1755 down) < 1.0: more breakdowns than breakouts
- Counts over 3,471 measured stocks (4,744 intended, 4,731 with a session bar, 1,260 under the $3.00 session close floor): up 4% 214, down 4% 240; up/down 25% in a quarter 641/899; up/down 25% in a month 69/168; up/down 50% in a month 13/14; up/down 13% in 34 days 937/1,579; 31.9% above the 40-day average.
- Ratios: 5-session 0.56 (676 up, 1,208 down, unrounded 0.5596); 10-session 0.92 (1,615 up, 1,755 down, unrounded 0.9202). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 3,471 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 240 | at or over | 373.8 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 0.92 | under | 1 | 1, not scaled | yes | yes | no |
| ratio_5d_red | red | ratio_5d 0.56 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | no | no | no |
| ratio_10d_yellow | yellow | ratio_10d 0.92 | under | 2 | 2, not scaled | yes | no | yes |
| up50_month_hot | yellow | up50_month 13 | over | 10.7 | 20 of 6,500 | yes | no | yes |

- GREEN needs all five rules quiet: fewer than 373.8 names down 4% today (it is 240); a 10-session ratio at or over 2 (it is 0.92: 1,615 up against 1,755 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 0.56, with 240 down against 214 up); and no more than 10.7 names up 50% in a month (it is 13).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: no (the 10-session ratio is -0.08 from the red line and -1.08 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-11-30 291/130 r10 0.65; 2026-12-01 228/66 r10 0.87; 2026-12-02 161/70 r10 1.00; 2026-12-03 175/122 r10 1.04; 2026-12-04 84/159 r10 1.20; 2026-12-07 67/301 r10 1.70; 2026-12-08 97/119 r10 1.36; 2026-12-09 254/67 r10 1.44; 2026-12-10 44/481 r10 0.95; 2026-12-11 214/240 r10 0.92.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $0.00 of the configured $30,000.00; 0 of 4 slots.
- Cut: IDXX (anticipation, withheld): ticket withheld: at the $736.42 limit, the highest fill the ticket permits, the stop $701.88 is 4.69% away, past his 4% line; the setup stands, the ticket does not
- Cut: DIS (anticipation, no_new_longs): breadth sizes new positions at zero tonight
- Cut: LLYVK (anticipation, withheld): ticket withheld: at the $117.28 limit, the highest fill the ticket permits, the stop $112.16 is 4.37% away, past his 4% line; the setup stands, the ticket does not
- Cut: MCD (anticipation, withheld): ticket withheld: at the $291.89 limit, the highest fill the ticket permits, the stop $279.35 is 4.3% away, past his 4% line; the setup stands, the ticket does not
- Cut: MCK (anticipation, no_new_longs): breadth sizes new positions at zero tonight

## 5. Published model tickets (0)

None. The record published no model ticket for the applicable session.

## 6. Admitted trade-band candidates (47 of 85 in the band; 582 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2026-12-14, day 2 = 2026-12-15, day 3 = 2026-12-16, day 4 = 2026-12-17, day 5 = 2026-12-18. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 53 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (12 of 47 listed: every ticket and reviewed name, then the first 10 others)

### CRVL · CorVel Corp. Common Stock · rank 3 · A+ 10.00, final A · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $89.42 (1.27% from $88.30), open $88.39, high $89.95, low $85.33; volume 342,592 (3.34x the prior session, 1.87x its 50-session average), dollar volume $30.6M; -0.5% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.44 · **L** er=0.37 r2=0.96 leg_sessions=60 leg_gain_pct=33.8 · **Y+** breakouts_in_move=0 sessions_since_move_start=60 gain_since_move_start_pct=26.8 · **N+** prior_day_pct=-1.44 prior_range_pct=1.6 negative=yes narrow=yes median_range_pct=2.7 · **C** base_sessions=4 breakdowns=0 bursts_in_base=0 giveback=0.25 tightness=0.89 base_volume_vs_leg=0.66 base_volume_vs_avg=0.72 · **H** close_pos=0.89 close_above_open=yes · **RE+** vs_prior_5=1.41 vs_prior_10=1.33 bar_range_pct=5.2 · **VOL+** volume_vs_prior=3.34 volume_vs_avg50=1.87 volume_rank_60=3 cv_required=no. Base 2026-12-07 to 2026-12-10, $87.97 to $95.04; extension: close -0.5% vs its 20-SMA, 3.4% over 20 sessions; prior breakouts worked 0 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, A 8.5 (research_ranked); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The chart shows a clean, persistent stair-step advance from September through early December with high R2 (0.96), and the 4-session base is visibly tight and orderly in the shaded region near the highs. The signal bar is a genuine range-expansion day with volume nearly 3.4x the prior session and a close near the high (0.89 close position). The one visual concern is that the tightness proxy (0.89) just misses the A+ threshold of 0.70, and the base sits at the top of a 60-session, 33% move — the move is mature even if the trend-age check passes — which warrants a one-notch trim from the mechanical A+.
  - Reader's main risk (commentary): The stock has run 33.8% over 60 sessions and the base is forming at the very top of that range, so any broad market softness could trigger a sharper pullback than the tight base implies.
  - Reader's entry note (not the ticket): Skip if CRVL opens below the prior session's close (~88.30) or gaps up more than 1.5% above the signal close, leaving the base high well behind.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN yes, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $89.51; limit $91.29; stop $87.64 (half_range, 4.00% under the limit); day-2 line $93.00; skip if it opens under $87.63; sell-half $97.53; risk a share at the limit $3.65; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 20 shares, $1,825.80; at the YELLOW size 10 shares, $912.90; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### WD · Walker & Dunlop Inc Common Stock · rank 94 · A 8.50, final B · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $45.82 (5.92% from $43.26), open $43.26, high $46.47, low $43.26; volume 629,360 (1.48x the prior session, 1.14x its 50-session average), dollar volume $28.8M; 8.8% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.9 · **L+** er=0.41 r2=0.89 leg_sessions=35 leg_gain_pct=40 · **Yx** breakouts_in_move=6 sessions_since_move_start=38 gain_since_move_start_pct=44.7 · **N+** prior_day_pct=-1.9 prior_range_pct=2.4 negative=yes narrow=no median_range_pct=3.8 · **C** base_sessions=3 breakdowns=0 bursts_in_base=0 giveback=0.2 tightness=0.74 base_volume_vs_leg=0.87 base_volume_vs_avg=0.84 · **H** close_pos=0.8 close_above_open=yes · **RE+** vs_prior_5=1.71 vs_prior_10=1.63 bar_range_pct=7 · **VOL** volume_vs_prior=1.48 volume_vs_avg50=1.14 volume_rank_60=16 cv_required=no. Base 2026-12-08 to 2026-12-10, $42.31 to $44.99; extension: close 8.8% vs its 20-SMA, 18.7% over 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, B 6.5 (research_rotating); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The Y check is a hard FAIL with 6 prior breakouts in this move and a 44.7% gain since move start — the chart confirms this visually: WD has made a persistent stair-step advance from the October lows through December with multiple distinct pushes visible, making today's burst the seventh attempt out of an already extended move. The base itself is tight and orderly (3 sessions, low giveback, no breakdowns), and the signal bar is honest, but the trend maturity is the single most decisive flaw. Prior breakouts worked only 1 of 4, reinforcing the exhaustion concern.
  - Reader's main risk (commentary): Seven breakouts into a 44.7% move with a 25% success rate on prior breakouts means follow-through odds are materially degraded.
  - Reader's entry note (not the ticket): Skip if WD opens below the prior close (~43.26) or gaps up more than 1% above the signal close, signaling an overextended open with no room for the plan.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $45.87; limit $46.72; stop $44.86 (half_range, 3.98% under the limit); day-2 line $47.65; skip if it opens under $44.90; sell-half $49.98; risk a share at the limit $1.86; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 40 shares, $1,868.80; at the YELLOW size 20 shares, $934.40; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### TCMD · Tactile Systems Technology Inc. Common Stock · rank 1 · A+ 10.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $28.08 (5.01% from $26.74), open $26.98, high $28.25, low $26.82; volume 590,696 (2.91x the prior session, 2.64x its 50-session average), dollar volume $16.6M; 3.3% over its 20-session average; route both (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.59 · **L** er=0.31 r2=0.87 leg_sessions=42 leg_gain_pct=28.5 · **Y** breakouts_in_move=1 sessions_since_move_start=50 gain_since_move_start_pct=29.3 · **N+** prior_day_pct=-2.59 prior_range_pct=3 negative=yes narrow=no median_range_pct=3.2 · **C** base_sessions=8 breakdowns=0 bursts_in_base=0 giveback=0.27 tightness=0.79 base_volume_vs_leg=0.86 base_volume_vs_avg=0.88 · **H** close_pos=0.88 close_above_open=yes · **RE+** vs_prior_5=1.7 vs_prior_10=1.09 bar_range_pct=5.1 · **VOL+** volume_vs_prior=2.91 volume_vs_avg50=2.64 volume_rank_60=2 cv_required=no. Base 2026-12-01 to 2026-12-10, $26.67 to $28.72; extension: close 3.3% vs its 20-SMA, 4.7% over 20 sessions; prior breakouts worked 1 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band pass, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $28.11; limit $28.68; stop $27.54 (half_range, 3.97% under the limit); day-2 line $29.20; skip if it opens under $27.52; sell-half $30.63; risk a share at the limit $1.14; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 65 shares, $1,864.20; at the YELLOW size 32 shares, $917.76; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### XRN · Chiron Real Estate Inc. Common Stock · rank 2 · A+ 10.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $35.09 (9.11% from $32.16), open $32.95, high $35.44, low $32.95; volume 456,212 (2.77x the prior session, 2.12x its 50-session average), dollar volume $16M; 18.7% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.5 · **L+** er=0.79 r2=0.9 leg_sessions=11 leg_gain_pct=30.8 · **Y** breakouts_in_move=1 sessions_since_move_start=14 gain_since_move_start_pct=37.8 · **N+** prior_day_pct=-0.5 prior_range_pct=2.6 negative=yes narrow=no median_range_pct=3.5 · **C** base_sessions=3 breakdowns=0 bursts_in_base=0 giveback=0.33 tightness=0.84 base_volume_vs_leg=0.6 base_volume_vs_avg=0.83 · **H** close_pos=0.86 close_above_open=yes · **RE** vs_prior_5=1.39 vs_prior_10=0.69 bar_range_pct=7.1 · **VOL+** volume_vs_prior=2.77 volume_vs_avg50=2.12 volume_rank_60=2 cv_required=no. Base 2026-12-08 to 2026-12-10, $31.77 to $34.94; extension: close 18.7% vs its 20-SMA, 32.0% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band pass, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $35.13; limit $35.62; stop $34.20 (half_range, 3.99% under the limit); day-2 line $36.49; skip if it opens under $34.39; sell-half $38.28; risk a share at the limit $1.42; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 52 shares, $1,852.24; at the YELLOW size 26 shares, $926.12; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### WWD · Woodward Inc. Common Stock · rank 5 · A 10.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $366.84 (4.25% from $351.87), open $354.20, high $369.46, low $353.32; volume 742,444 (1.06x the prior session, 0.96x its 50-session average), dollar volume $272.4M; 5.7% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-4.57 · **L** er=0.28 r2=0.71 leg_sessions=29 leg_gain_pct=22.6 · **Y** breakouts_in_move=1 sessions_since_move_start=34 gain_since_move_start_pct=20.8 · **N** prior_day_pct=-4.57 prior_range_pct=3.8 negative=yes narrow=no median_range_pct=3 · **C** base_sessions=5 breakdowns=1 bursts_in_base=0 giveback=0.27 tightness=0.8 base_volume_vs_leg=0.62 base_volume_vs_avg=0.7 · **H** close_pos=0.84 close_above_open=yes · **RE** vs_prior_5=1.16 vs_prior_10=0.79 bar_range_pct=4.4 · **VOL** volume_vs_prior=1.06 volume_vs_avg50=0.96 volume_rank_60=24 cv_required=no. Base 2026-12-04 to 2026-12-10, $349.70 to $373.69; extension: close 5.7% vs its 20-SMA, 10.5% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $367.21; limit $368.04; stop $353.32 (burst_low, 4.00% under the limit); day-2 line $381.51; skip if it opens under $359.50; sell-half $397.48; risk a share at the limit $14.72; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 5 shares, $1,840.20; at the YELLOW size 2 shares, $736.08; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### FWRD · Forward Air Corporation Common Stock · rank 8 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $22.25 (4.95% from $21.20), open $21.20, high $22.58, low $20.89; volume 922,626 (2.44x the prior session, 2.01x its 50-session average), dollar volume $20.5M; 10.9% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-6.07 · **L** er=0.29 r2=0.7 leg_sessions=52 leg_gain_pct=57.6 · **Yx** breakouts_in_move=3 sessions_since_move_start=58 gain_since_move_start_pct=52.5 · **N** prior_day_pct=-6.07 prior_range_pct=5.9 negative=yes narrow=no median_range_pct=5.7 · **C** base_sessions=6 breakdowns=1 bursts_in_base=0 giveback=0.31 tightness=0.85 base_volume_vs_leg=0.87 base_volume_vs_avg=0.9 · **H** close_pos=0.8 close_above_open=yes · **RE** vs_prior_5=1.29 vs_prior_10=0.45 bar_range_pct=7.6 · **VOL** volume_vs_prior=2.44 volume_vs_avg50=2.01 volume_rank_60=5 cv_required=no. Base 2026-12-03 to 2026-12-10, $20.97 to $24.04; extension: close 10.9% vs its 20-SMA, 29.7% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $22.27; limit $22.63; stop $21.73 (half_range, 3.98% under the limit); day-2 line $23.14; skip if it opens under $21.80; sell-half $24.27; risk a share at the limit $0.90; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 83 shares, $1,878.29; at the YELLOW size 41 shares, $927.83; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### SGHT · Sight Sciences Inc. Common Stock · rank 9 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $13.09 (6.60% from $12.28), open $12.25, high $13.11, low $12.00; volume 854,864 (3.60x the prior session, 2.05x its 50-session average), dollar volume $11.2M; 13.2% over its 20-session average; route burst (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.31 · **L** er=0.28 r2=0.79 leg_sessions=56 leg_gain_pct=53.5 · **Yx** breakouts_in_move=6 sessions_since_move_start=41 gain_since_move_start_pct=58.7 · **N+** prior_day_pct=-2.31 prior_range_pct=3.1 negative=yes narrow=no median_range_pct=5.1 · **C** base_sessions=3 breakdowns=0 bursts_in_base=0 giveback=0.2 tightness=0.76 base_volume_vs_leg=0.96 base_volume_vs_avg=0.95 · **H+** close_pos=0.98 close_above_open=yes · **RE+** vs_prior_5=1.13 vs_prior_10=1.13 bar_range_pct=8.5 · **VOL** volume_vs_prior=3.6 volume_vs_avg50=2.05 volume_rank_60=5 cv_required=no. Base 2026-12-08 to 2026-12-10, $12.09 to $13.13; extension: close 13.2% vs its 20-SMA, 19.1% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $13.11; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $13.61; skip if it opens under $12.83.
- Plan rule refusal: ticket withheld: no limit above the $13.11 buy stop keeps a stop inside his 4% line — the burst day's low $12.00 caps the limit at $12.50, at or under that buy stop; the bar's midpoint $12.55 caps the limit at $13.07, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### AAL · American Airlines Group Inc. Common Stock · rank 12 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $12.92 (9.31% from $11.82), open $12.45, high $13.07, low $12.26; volume 89,877,374 (1.36x the prior session, 1.46x its 50-session average), dollar volume $1161.2M; 3.2% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.31 · **L+** er=0.42 r2=0.82 leg_sessions=17 leg_gain_pct=20.8 · **Y** breakouts_in_move=1 sessions_since_move_start=3 gain_since_move_start_pct=12 · **N** prior_day_pct=-2.31 prior_range_pct=4.7 negative=yes narrow=no median_range_pct=3.4 · **Cx** base_sessions=21 breakdowns=3 bursts_in_base=2 giveback=1.15 tightness=1.15 base_volume_vs_leg=0.94 base_volume_vs_avg=0.98 · **H** close_pos=0.81 close_above_open=yes · **RE+** vs_prior_5=1.15 vs_prior_10=1.15 bar_range_pct=6.3 · **VOL+** volume_vs_prior=1.36 volume_vs_avg50=1.46 volume_rank_60=1 cv_required=no. Base 2026-11-11 to 2026-12-10, $11.22 to $14.36; extension: close 3.2% vs its 20-SMA, -2.9% over 20 sessions; prior breakouts worked 2 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $12.94; limit $13.18; stop $12.66 (half_range, 3.95% under the limit); day-2 line $13.44; skip if it opens under $12.66; sell-half $14.09; risk a share at the limit $0.52; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 144 shares, $1,897.92; at the YELLOW size 72 shares, $948.96; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### ACCV · Accelevation Holdings Corp. Class A Ordinary Shares · rank 13 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $11.28 (4.44% from $10.80), open $10.80, high $11.32, low $10.16; volume 6,310,776 (6.45x the prior session, 3.96x its 50-session average), dollar volume $71.2M; 2.6% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.88 · **L+** er=1 r2=0.94 leg_sessions=6 leg_gain_pct=24 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=4.4 · **N+** prior_day_pct=-2.88 prior_range_pct=12 negative=yes narrow=no median_range_pct=12.8 · **Cx** base_sessions=29 breakdowns=10 bursts_in_base=11 giveback=1.68 tightness=1.33 base_volume_vs_leg=0.87 base_volume_vs_avg=0.83 · **H+** close_pos=0.97 close_above_open=yes · **REx** vs_prior_5=0.68 vs_prior_10=0.68 bar_range_pct=10.3 · **VOL+** volume_vs_prior=6.45 volume_vs_avg50=3.96 volume_rank_60=3 cv_required=yes. Base 2026-10-30 to 2026-12-10, $8.80 to $15.68; extension: close 2.6% vs its 20-SMA, -7.6% over 20 sessions; prior breakouts worked 2 of 3 (closed higher 3 sessions later, last 4 in 60 sessions); first leg of 24.0% in 6 sessions: his '15% plus in 10 days or less'.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $11.30; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $11.73; skip if it opens under $11.05.
- Plan rule refusal: ticket withheld: no limit above the $11.30 buy stop keeps a stop inside his 4% line — the burst day's low $10.16 caps the limit at $10.58, at or under that buy stop; the bar's midpoint $10.74 caps the limit at $11.18, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### ADNT · Adient plc Ordinary Shares · rank 16 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $14.93 (6.49% from $14.02), open $14.15, high $15.05, low $14.11; volume 1,504,264 (1.47x the prior session, 1.23x its 50-session average), dollar volume $22.5M; -0.6% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-4.56 · **L** er=0.29 r2=0.56 leg_sessions=13 leg_gain_pct=6.5 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=6.5 · **N** prior_day_pct=-4.56 prior_range_pct=4.9 negative=yes narrow=no median_range_pct=4.2 · **Cx** base_sessions=38 breakdowns=4 bursts_in_base=1 giveback=2.12 tightness=1.06 base_volume_vs_leg=1.42 base_volume_vs_avg=1.08 · **H** close_pos=0.87 close_above_open=yes · **RE+** vs_prior_5=1.29 vs_prior_10=1.15 bar_range_pct=6.3 · **VOLx** volume_vs_prior=1.47 volume_vs_avg50=1.23 volume_rank_60=14 cv_required=yes. Base 2026-10-19 to 2026-12-10, $14.02 to $18.73; extension: close -0.6% vs its 20-SMA, -5.6% over 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $14.95; limit $15.18; stop $14.58 (half_range, 3.95% under the limit); day-2 line $15.53; skip if it opens under $14.63; sell-half $16.29; risk a share at the limit $0.60; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 125 shares, $1,897.50; at the YELLOW size 62 shares, $941.16; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### AFYA · Afya Limited Class A Common Shares · rank 17 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $11.13 (7.43% from $10.36), open $10.70, high $11.14, low $10.60; volume 200,946 (1.25x the prior session, 0.52x its 50-session average), dollar volume $2.2M; 4.2% over its 20-session average; route burst (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-5.22 · **L+** er=0.77 r2=0.81 leg_sessions=16 leg_gain_pct=27.7 · **Y** breakouts_in_move=1 sessions_since_move_start=14 gain_since_move_start_pct=16.8 · **N** prior_day_pct=-5.22 prior_range_pct=5 negative=yes narrow=no median_range_pct=4.3 · **Cx** base_sessions=36 breakdowns=5 bursts_in_base=2 giveback=1.59 tightness=1.68 base_volume_vs_leg=0.8 base_volume_vs_avg=0.92 · **H+** close_pos=0.98 close_above_open=yes · **REx** vs_prior_5=0.63 vs_prior_10=0.63 bar_range_pct=4.9 · **VOLx** volume_vs_prior=1.25 volume_vs_avg50=0.52 volume_rank_60=34 cv_required=yes. Base 2026-10-21 to 2026-12-10, $9.47 to $15.25; extension: close 4.2% vs its 20-SMA, 7.7% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $11.15; limit $11.32; stop $10.87 (half_range, 3.98% under the limit); day-2 line $11.58; skip if it opens under $10.91; sell-half $12.14; risk a share at the limit $0.45; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 166 shares, $1,879.12; at the YELLOW size 83 shares, $939.56; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### ALMS · Alumis Inc. Common Stock · rank 18 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $4.19 (27.36% from $3.29), open $3.40, high $4.27, low $3.33; volume 7,079,907 (1.89x the prior session, 3.68x its 50-session average), dollar volume $29.7M; -6.0% over its 20-session average; route burst (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-21.1 · **L** er=0.36 r2=0.67 leg_sessions=12 leg_gain_pct=13.7 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=27.4 · **N** prior_day_pct=-21.1 prior_range_pct=24.6 negative=yes narrow=no median_range_pct=8.1 · **Cx** base_sessions=29 breakdowns=10 bursts_in_base=3 giveback=3.29 tightness=1.34 base_volume_vs_leg=0.89 base_volume_vs_avg=0.93 · **H+** close_pos=0.91 close_above_open=yes · **REx** vs_prior_5=0.91 vs_prior_10=0.91 bar_range_pct=22.4 · **VOL+** volume_vs_prior=1.89 volume_vs_avg50=3.68 volume_rank_60=1 cv_required=yes. Base 2026-10-30 to 2026-12-10, $3.19 to $7.24; extension: close -6.0% vs its 20-SMA, -31.6% over 20 sessions; price under $5: explosive, wider stops; gain of 27.36% is 15% or more: the worst cell in the only event study, a 36% win rate and -9.3% at 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $4.21; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $4.36; skip if it opens under $4.11.
- Plan rule refusal: ticket withheld: no limit above the $4.21 buy stop keeps a stop inside his 4% line — the burst day's low $3.33 caps the limit at $3.46, at or under that buy stop; the bar's midpoint $3.80 caps the limit at $3.95, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### 6b. Compact rows (35 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. Every row stopped at stage `market` (market gate: the regime admits no new longs) unless its ticker carries another in brackets. 

| ticker | gain % | vol x | $ vol M | ext % | grade | checks | trigger | limit | stop | sell-half | risk/sh | shares |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| APPS | 4.27 | 1.62 | 16.5 | 10.3 | A 8 | 2+ L+ Y N+ Cx H+ REx VOLx | 7.59 | 7.66 | 7.36M | 8.26 | 0.3 | 0/250 |
| ARKO | 6.25 | 2.61 | 5.1 | -2.3 | A 8 | 2+ L+ Y+ N Cx H+ RE+ VOL+ | 3.42 | withheld | n/a | n/a | n/a | n/a |
| ATS | 4.98 | 1.17 | 3.7 | -0.5 | A 8 | 2+ L Y+ N+ Cx H REx VOLx | 17.51 | 17.91 | 17.2M | 19.07 | 0.71 | 0/105 |
| BCPC | 3.79 | 3.57 | 125 | -1.4 | A 8 | 2+ L Y+ N Cx H+ RE+ VOL+ | 163.57 | 165.09 | 158.49L | 178.24 | 6.6 | 0/11 |
| BKD | 5.61 | 1.48 | 66.6 | 7.8 | A 8 | 2+ L+ Y N Cx H REx VOLx | 9.99 | 10.13 | 9.73M | 10.88 | 0.4 | 0/187 |
| CBNA | 2.08 | 3.29 | 7.4 | -1.6 | A 8 | 2+ L Y+ N+ Cx H RE+ VOL+ | 51.03 | 51.93 | 49.86M | 55.61 | 2.07 | 0/36 |
| CDRE | 5.27 | 1.8 | 20.2 | 4.1 | A 8 | 2+ L+ Y N+ Cx H RE VOL | 33 | 33.59 | 32.25M | 35.96 | 1.34 | 0/55 |
| CIA | 5.57 | 5.83 | 1.5 | 4.1 | A 8 | 2+ L Y+ N+ Cx H+ RE+ VOL+ | 3.43 | withheld | n/a | n/a | n/a | n/a |
| CMRC | 5.33 | 3.15 | 5.3 | -1.4 | A 8 | 2+ L Y+ N Cx H+ REx VOL+ | 3.38 | 3.4 | 3.27M | 3.66 | 0.13 | 0/576 |
| DHX | 7.77 | 13.3 | 18.3 | 5.3 | A 8 | 2+ L Y+ N Cx H+ RE+ VOL+ | 4.18 | withheld | n/a | n/a | n/a | n/a |
| DRTS | 5.18 | 1.65 | 8.2 | 2.4 | A 8 | 2+ L Y+ N+ Cx H+ RE+ VOL | 12.4 | 12.54 | 12.04M | 13.5 | 0.5 | 0/150 |
| EBAY | 4.14 | 1.3 | 792.5 | -6.1 | A 8 | 2+ L Y+ N Cx H REx VOL+ | 105.73 | 107.02 | 102.74L | 115.21 | 4.28 | 0/17 |
| EIKN | 6.48 | 2.84 | 3.6 | -7.4 | A 8 | 2+ L+ Y+ N Cx H+ REx VOL | 4.95 | withheld | n/a | n/a | n/a | n/a |
| EVLV | 8.48 | 1.67 | 21.2 | 23.2 | A 8 | 2+ L+ Y N+ Cx H+ RE+ VOL | 5.52 | withheld | n/a | n/a | n/a | n/a |
| FOA | 6.77 | 3.97 | 1.9 | -0 | A 8 | 2+ L+ Y+ N+ Cx H+ REx VOL+ | 9.64 | 9.78 | 9.39M | 10.5 | 0.39 | 0/192 |
| GMED | 6.21 | 1.71 | 180 | 7.8 | A 8 | 2+ L Y+ N Cx H+ RE+ VOLx | 78.22 | 79.32 | 76.15M | 85.23 | 3.17 | 0/23 |
| JBI | 4.39 | 2.39 | 13.6 | -1.6 | A 8 | 2+ L Y N Cx H+ REx VOL | 3.59 | 3.64 | 3.5M | 3.9 | 0.14 | 0/535 |
| JOBY | 4.56 | 1.17 | 75.7 | -7.2 | A 8 | 2+ L+ Y+ N Cx H+ REx VOLx | 3.69 | 3.77 | 3.62M | 4.01 | 0.15 | 0/500 |
| LIFE | 7.91 | 5.76 | 301.1 | 11.5 | A 8 | 2+ L Y+ N Cx H+ RE+ VOL+ | 38.36 | withheld | n/a | n/a | n/a | n/a |
| META | 5.85 | 1.5 | 15318 | 9.4 | A 8 | 2+ L Y+ N Cx H+ REx VOLx | 688.03 | 688.05 | 660.53L | 743.09 | 27.52 | 0/2 |
| MNRO | 13.03 | 1.53 | 19.4 | -13.7 | A 8 | 2+ L Y+ N+ Cx H+ RE VOL+ | 6.96 | withheld | n/a | n/a | n/a | n/a |
| NSSC | 4.35 | 1.37 | 11.6 | 5 | A 8 | 2+ L+ Y+ N Cx H+ RE VOLx | 32.41 | 33.03 | 31.71M | 35.32 | 1.32 | 0/56 |
| OFIX | 5.03 | 1.44 | 4.1 | -5.6 | A 8 | 2+ L Y+ N Cx H REx VOLx | 6.07 | 6.11 | 5.87M | 6.6 | 0.24 | 0/312 |
| OPHC | 4.77 | 13.28 | 10.4 | -5.6 | A 8 | 2+ L+ Y+ N Cx H+ RE+ VOL+ | 7.71 | withheld | n/a | n/a | n/a | n/a |
| OPRX | 5.44 | 8.48 | 16 | -0.9 | A 8 | 2+ L Y N Cx H+ REx VOL+ | 7.19 | 7.27 | 6.98M | 7.82 | 0.29 | 0/258 |
| ORMP | 6.56 | 2.77 | 3 | 2.3 | A 8 | 2+ L Y+ N Cx H RE+ VOL+ | 3.92 | 3.93 | 3.78M | 4.24 | 0.15 | 0/500 |
| POWI | 4.29 | 1.08 | 26.5 | -4.3 | A 8 | 2+ L+ Y+ N Cx H+ REx VOLx | 40.41 | 41.16 | 39.52M | 44.03 | 1.64 | 0/45 |
| PSMT | 4.74 | 2.38 | 65.6 | 4.9 | A 8 | 2+ L+ Y+ N Cx H+ RE+ VOL | 180.99 | 184.05 | 176.69M | 197.23 | 7.36 | 0/10 |
| RBC | 5.07 | 2.04 | 171.5 | 3.5 | A 8 | 2+ L+ Y+ N Cx H+ RE+ VOL | 509.44 | 518.15 | 497.43M | 555.14 | 20.72 | 0/3 |
| SMTC | 4.85 | 1.01* | 143.3 | 1.9 | A 8 | 2+ L Y N+ Cx H+ REx VOLx | 104.3 | 105.52 | 101.3M | 113.66 | 4.22 | 0/17 |
| UCTT | 5.74 | 2.1 | 69.5 | -9.9 | A 8 | 2+ L+ Y+ N Cx H+ REx VOLx | 34.83 | 35.38 | 33.97M | 37.96 | 1.41 | 0/53 |
| XMAX | 4.04 | 3.62 | 6 | 4.7 | A 8 | 2+ L+ Y N+ Cx H REx VOLx | 6.71 | 6.82 | 6.55M | 7.3 | 0.27 | 0/277 |
| XPEL | 4.03 | 1.7 | 9.1 | 0.4 | A 8 | 2+ L+ Y+ N+ Cx H REx VOLx | 38.51 | 38.59 | 37.05L | 41.68 | 1.54 | 0/48 |
| XPER | 8.74 | 7.4 | 9.1 | -0.4 | A 8 | 2+ L+ Y N Cx H+ RE+ VOL+ | 5.62 | withheld | n/a | n/a | n/a | n/a |
| ZSQR | 79.64 | 14.89 | 4.6 | 51.1 | A 8 | 2+ L Y N Cx H+ RE+ VOL+ | 3.02 | withheld | n/a | n/a | n/a | n/a |

## 7. Research tail (535 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (38): SOLS, ENSG, EXPO, TBBB, TRNS, ADBE, ADI, ALRM, ALV, AWR, AXTI, CARG, CRUS, CSW, DFTX, FG, FNWD, FSLR, GRC, HROW, KKR, MEI, MKSI, MU, NDSN, NXT, OSIS, PBH, PLTR, STM, TEL, TKO, TTWO, VGNT, VICR, VRT, WAB, XPO
- mechanical grade B, below the trade band (206): CHH, IBEX, ITT, MRSH, ASND, BMRN, ENLT, MA, PFGC, WH, ANT, CAR, IPAR, PRG, SKY, SWIM, KIDS, RXST, SYNA, ALKS, ALLE, ASLE, ATEN, ATMU, BATRK, CTAS, CXT, DXCM, FHI, HOFT, HXL, INSP, JBL, LEA, LTGO, MBLY, MMSI, NOVT, OI, OLED, PKE, PLSE, RELY, ROAD, SVV, TBBK, TDY, VCTR, VRSN, AXGN, BGS, BIIB, BMI, CR, CSL, CVCO, DLTR, GCT, HEI, ITRI, MIRM, TFX, TLS, ADEA, AER, ALH, ALIT, AMD, AMZN, AORT, APH, ARQT, ATI, AUC, AVY, BAFN, BDX, BKNG, BSP, BURL, BYD, CAL, CARS, CBOE, CDNA, CHRW, CMCO, COR, CPS, CRTO, CSCO, CTRN, CTS, DASH, DCI, DCTH, DIOD, DORM, ENOV, ENTG, ESAB, ESTA, FBYD, FDXF, FERG, FFIV, FISN, FLO, FMX, FNKO, FOXF, FWONA, GDDY, GM, GS, GVA, HAS, HCA, HWM, IART, IDT, IEP, IEX, ISRG, ITG, JBLU, JNJ, KMX, KNF, LBTYA, LBTYK, LFUS, LGIH, LHX, LII, LITE, LLY, LOAR, LPLA, LYV, MAGN, MATX, MDT, MELI, MFP, MIDD, MLAB, MPWR, MSA, MSFT, MSGK, MSI, NBIX, NUAI, OBIO, OFLX, ORCL, PEN, PH, PHAT, PLX, PRCT, PROF, PTCT, PTGX, RACE, RDWR, REAL, REFI, RGCO, RGNX, RIVN, RPM, RSVR, SBC, SEZL, SGC, SMID, SPB, SPG, SPGI, SPRY, SSD, STX, SW, TKR, TMDX, TSLA, UAL, ULS, UNP, UPBD, URI, VCEL, VVVV, WAT, WDC, WFG, WING, WLK, WMS, WRBY, WSM, WTW, YSS, ZG
- mechanical grade C, below the trade band (94): FIX, ICHR, TTMI, ALSN, CAMP, DD, DIN, DNTH, DPC, ETSY, HAPN, IPGP, IR, KNSA, MANE, NAVN, NPK, PAL, PRAX, SENS, WLFC, GKOS, RHLD, SPHR, CABO, ESE, FLEX, GIL, AAON, AGL, AIR, ALGN, ALGT, ALK, ANET, ANNX, ARES, ARHS, AYI, BLK, BOOT, BX, CD, DAL, EVR, EXP, FTNT, GSIT, HLI, HRI, ICUI, INTU, KPLT, LAD, LASR, LPX, LULU, LYCA, MCO, MLM, MMM, MSGR, MTZ, NFE, OLLI, OXM, PEPG, PFSI, PPG, PPLI, PRLD, PVLA, R, REGN, RL, RMIX, RRX, SAM, SLG, SMPL, SNN, SYK, SYRE, TDG, TXN, ULCC, ULTA, VMC, VSEC, WSO, WST, Z, ZBH, ZIP
- quality veto: not_linear (155): VSTS, CVLT, LINC, TATT, ACLS, AFRM, AGX, AIT, AMAT, AMR, AMWL, ASTH, BBCP, CAMT, CNMD, CPSS, DCO, DGII, FCFS, FIGR, FORR, FSS, GH, GOOG, GOOGL, KEYS, KLAC, KLIC, LMAT, MATV, MCHP, MGA, NVMI, ON, PRAA, PRM, RAL, RMBS, ROG, ROK, SAIA, SBMT, SEVN, SHOP, STNE, SWKS, SXT, TER, TSEM, TXG, WIX, CPA, AUGO, AVT, BDSX, CHEF, EMR, ENVA, EXPE, FELE, HUBB, INTC, JCI, LRCX, MTCH, NPO, NVDA, QCOM, RMD, STLN, SXI, AAMI, AEIS, AGCO, AIIO, ALAB, ARW, ARXS, BAP, BBNX, CACI, CHWY, CIEN, CLH, CLS, CMI, COHR, CORT, DAVE, DLR, EME, EXPD, FLR, FORM, FUL, GE, GENC, GLW, HONA, HQ, HQI, HSIC, IMA, JBHT, JPM, KRSA, KVHI, LECO, LMB, LSCC, MS, MTSI, NC, OKTA, ONTO, PED, Q, RDDT, RDNT, SAIL, SANM, SFIX, SGI, SITM, SUJA, TMCI, TRNO, V, VECO, VEEA, VIAV, WTS, XGN, XPOF, BR, AIN, MRVL, NVT, PRLB, SAH, STUB, ZETA, AMG, APPF, CDNS, CVNA, DKS, EL, FEIM, FN, NVEC, QLYS, KOD, CHPT, VAC
- quality veto: up_days (6): RYTM, NFLX, MMYT, AVGO, ESLT, GRND
- mechanical grade skip, below the trade band (33): AGLT, ARTV, ASYS, CGEM, CW, DCH, DY, ENS, ODC, PLXS, PSQL, SPXC, STRL, TFII, UNF, VMI, CBRS, MDGL, MUX, AN, DG, IRTC, MIND, THC, CRS, DUOL, EAT, GRPN, KMT, NCT, ABG, GPI, IAM
- quality veto: up_days, not_linear (3): SPCX, ATRO, PI

## 8. Setting up (anticipation): 5 listed, 10 also quiet

Of 912 momentum names, 317 quiet, 15 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### IDXX · IDEXX Laboratories Inc. Common Stock · listed 1 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $710.58 (0.42% today); setups TI65, MDT; compress 0.59, tight days 3, quiet days 7, volume ratio 0.71, ADR 2.3%, extension 1.01; box $701.88 to $728.42 over 5 sessions (2026-12-07 to 2026-12-11).
- research levels (record; no order is offered at them): trigger $729.13; limit $736.42; stop $701.88 (lowest low of the last 3 sessions, 4.69% under the limit); gap check above $724.79; sell-half $787.46; risk a share at the limit $34.54; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $736.42 limit, the highest fill the ticket permits, the stop $701.88 is 4.69% away, past his 4% line; the setup stands, the ticket does not (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $710.58
- Event registry: not_in_registry.

### DIS · Walt Disney Company (The) Common Stock · listed 2 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $131.70 (-0.54% today); setups TI65, MDT; compress 0.67, tight days 5, quiet days 7, volume ratio 1.11, ADR 2.3%, extension 1.04; box $128.03 to $133.89 over 9 sessions (2026-12-01 to 2026-12-11).
- research levels (record; no order is offered at them): trigger $134.02; limit $135.36; stop $131.54 (lowest low of the last 3 sessions, 2.82% under the limit); gap check above $134.33; sell-half $144.74; risk a share at the limit $3.82; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 19 shares, $2,571.84; at the YELLOW size 9 shares, $1,218.24; no new longs: the size multiplier is 0.
- No ticket: breadth sizes new positions at zero tonight (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $131.70
- Event registry: not_in_registry.

### LLYVK · Liberty Live Holdings Inc. Series C Liberty Live Group Common Stock · listed 3 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $114.33 (0.80% today); setups TI65; compress 0.62, tight days 5, quiet days 7, volume ratio 1.28, ADR 2.5%, extension 1.04; box $109.10 to $116.01 over 9 sessions (2026-12-01 to 2026-12-11).
- research levels (record; no order is offered at them): trigger $116.12; limit $117.28; stop $112.16 (lowest low of the last 3 sessions, 4.37% under the limit); gap check above $116.62; sell-half $125.41; risk a share at the limit $5.12; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $117.28 limit, the highest fill the ticket permits, the stop $112.16 is 4.37% away, past his 4% line; the setup stands, the ticket does not (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $114.33
- Event registry: not_in_registry.

### MCD · McDonald's Corporation Common Stock · listed 4 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $283.78 (0.16% today); setups TI65; compress 0.74, tight days 4, quiet days 7, volume ratio 0.65, ADR 1.8%, extension 1.02; box $279.35 to $288.72 over 6 sessions (2026-12-04 to 2026-12-11).
- research levels (record; no order is offered at them): trigger $289.00; limit $291.89; stop $279.35 (lowest low of the last 3 sessions, 4.30% under the limit); gap check above $289.46; sell-half $312.12; risk a share at the limit $12.54; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $291.89 limit, the highest fill the ticket permits, the stop $279.35 is 4.3% away, past his 4% line; the setup stands, the ticket does not (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $283.78
- Event registry: not_in_registry.

### MCK · McKesson Corporation Common Stock · listed 5 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $1,071.00 (-0.98% today); setups TI65; compress 0.65, tight days 3, quiet days 5, volume ratio 0.91, ADR 2.0%, extension 1.00; box $1,064.14 to $1,095.08 over 6 sessions (2026-12-04 to 2026-12-11).
- research levels (record; no order is offered at them): trigger $1,096.15; limit $1,107.11; stop $1,064.33 (lowest low of the last 3 sessions, 3.86% under the limit); gap check above $1,092.42; sell-half $1,183.84; risk a share at the limit $42.78; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 1 shares, $1,107.11; at the YELLOW size 0 shares, $0.00; no new longs: the size multiplier is 0.
- No ticket: breadth sizes new positions at zero tonight (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $1,071.00
- Event registry: not_in_registry.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| FOX | TI65 | 63.19 | 0.74 | 3 | 1.19 | 64.67 | 62.87 | 2.9 | outside the top 5 |
| BBIO | TI65 | 89.86 | 0.68 | 4 | 0.62 | 92.08 | 87.61 | 5.1 | stop wider than 4% |
| IRON | DT/TI65 | 82.68 | 0.74 | 3 | 0.44 | 87.44 | 81.46 | 7.3 | stop wider than 4% |
| CAE | TI65 | 29.29 | 0.73 | 4 | 1.50 | 30.21 | 29.01 | 4.1 | stop wider than 4% |
| FTDR | DT/TI65 | 92.66 | 0.68 | 4 | 0.68 | 95.90 | 91.47 | 4.8 | stop wider than 4% |
| ELVN | DT/TI65 | 49.13 | 0.75 | 4 | 0.66 | 51.54 | 48.15 | 7.0 | stop wider than 4% |
| HII | TI65 | 308.67 | 0.69 | 3 | 0.80 | 315.94 | 302.70 | 4.4 | stop wider than 4% |
| VVX | TI65 | 80.77 | 0.72 | 4 | 0.67 | 84.52 | 80.07 | 5.6 | stop wider than 4% |
| ASMB | TI65 | 23.49 | 0.72 | 5 | 0.95 | 25.23 | 23.34 | 8.1 | stop wider than 4% |
| RZLT | DT/TI65 | 4.20 | 0.69 | 6 | 1.13 | 4.45 | 4.08 | 9.1 | stop wider than 4% |

## 9. Open model plans (8)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.

- **ALH** (anticipation, picked 2026-12-04, red): status `not_filled`, day 1; trigger $26.70, limit $26.97, stop $25.89; 34 shares (34 remaining); last close $26.00 on 2026-12-07. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-07): never reached the $26.70 trigger (high $26.49): the day order expired. Nothing to hold."
- **DRI** (anticipation, picked 2026-12-04, red): status `not_filled`, day 1; trigger $247.07, limit $249.54, stop $239.58; 3 shares (3 remaining); last close $238.34 on 2026-12-07. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-07): never reached the $247.07 trigger (high $245.91): the day order expired. Nothing to hold."
- **PERI** (anticipation, picked 2026-12-04, red): status `not_filled`, day 1; trigger $11.37, limit $11.48, stop $11.18; 125 shares (125 remaining); last close $11.31 on 2026-12-07. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-07): never reached the $11.37 trigger (high $11.33): the day order expired. Nothing to hold."
- **MAR** (anticipation, picked 2026-12-07, red): status `not_filled`, day 1; trigger $429.82, limit $434.12, stop $422.08; 3 shares (3 remaining); last close $432.09 on 2026-12-08. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-08): minute bars: the $429.82 trigger was not reached in the first 30 minutes (its high in them $427.39); the day reached it at 10:27 ET, after the plan cancels the day order. Nothing to hold."
- **AWK** (anticipation, picked 2026-12-08, red): status `not_filled`, day 1; trigger $159.46, limit $161.05, stop $156.49; 8 shares (8 remaining); last close $157.17 on 2026-12-09. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-09): never reached the $159.46 trigger (high $157.81): the day order expired. Nothing to hold."
- **CLX** (anticipation, picked 2026-12-08, red): status `stopped`, day 2; trigger $114.88, limit $115.89, stop $113.55; 9 shares (0 remaining); last close $112.37 on 2026-12-10; result -1.16%. The record's own sentence for its model plan, not an instruction to the reader: "Day 2: 9 CLX stopped at $113.55 (-1.2%)."
- **AWK** (anticipation, picked 2026-12-09, red): status `not_filled`, day 1; trigger $159.46, limit $161.05, stop $155.89; 7 shares (7 remaining); last close $158.11 on 2026-12-10. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-10): never reached the $159.46 trigger (high $158.50): the day order expired. Nothing to hold."
- **IDXX** (anticipation, picked 2026-12-09, red): status `not_filled`, day 1; trigger $730.57, limit $737.88, stop $714.22; 1 shares (1 remaining); last close $707.59 on 2026-12-10. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-10): never reached the $730.57 trigger (high $712.84): the day order expired. Nothing to hold."

## 10. Model record

- Scorecard: 34 plans in 60 sessions (2026-09-17 to 2026-12-11): 6 settled (2 wins, 4 losses, 0 even), 0 open, 0 pending, 1 uncertain, 23 not filled, 4 unmeasured; sum of R -0.02.
- Readable as a rate: **no** (needs 20 settled); win rate n/a, average R n/a, median R n/a. These are model plans walked on bars, not trades, and no edge is established.
- How it is counted: from bars alone, a model and not a brokerage record: a daily bar books a fill only at the next open at or over the trigger and at or under the limit; a day that reaches the trigger after the open is read again from that session's retained minute bars, which book a fill in the first 30 minutes at the trigger (or the crossing minute's open over it), none after it, and leave a crossing minute that cannot order the fill against the limit or the stop uncertain; without those minutes such a day, whether or not its low also reached the stop, and an open past the limit or under the skip line that could still have filled are uncertain, counted here and in no rate; a fill at the open whose day then reaches the stop is booked at exactly the stop; the published stop is one R on the whole position, every sale weighted by the whole shares it sold; with complete bars, settled by day 5
- The model record counts 34 tickets issued from 2026-10-08 through 2026-12-09: 28 distinct setups, and 6 tickets that issued a setup again on a later night.
- By ticket: 6 settled, 1 uncertain, 23 not filled, 4 missing or stale bars. By setup: 6 settled, 1 uncertain, 18 not filled, 3 missing or stale bars.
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
- Model-record block (version 1): 34 tickets; settled 6, open 0, pending 0, uncertain 1, not_filled 23, unmeasured 4, unreadable 0, unscored 0; sum of R -0.02. Computed by the evening run from that run's fetched bars; its ticket count, bucket counts and sum of R are held to the record's scorecard, the rest is carried as computed.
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

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-11-25, 16 days before the measured session 2026-12-11. 1 of 6 unresolved entries are past their review date: ZIM 9 days. Each stays blocked for a SpicyStock ticket; this record does not establish its current status. None of the 597 listed rows (582 bursts, 5 setting up, 10 also quiet) is in the registry. A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 597 listed names, an earnings date was read for 53 and SEC filings for 62 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2026-12-17); PRTH (cash_acquisition, announced 2026-09-21, review due 2026-12-17); ARX (cash_acquisition, announced 2026-08-13, review due 2026-12-17); BWIN (cash_acquisition, announced 2026-09-14, review due 2026-12-17); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2026-12-02); CCC (cash_acquisition, announced 2026-10-15, review due 2026-12-17).
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `not_applicable`; 0 ticket rows; 535 of 597 listed names had nothing read (an earnings date read for 53, SEC filings for 62).
- Not checked by SpicyStock: company news and press releases, announced earnings dates, offerings and shelf takedowns, FDA and trial dates, halts outside the morning check, delisting notices beyond 8-K item 3.01 on the names checked, index changes, lockup expiries, ex-dividend dates.

## 12. Rules

- Rules digest `e079fae65249`; without the universe membership identity `68b9425552cc` (membership identity `4aa2d9292b6e8e64`): the record's digest nests the universe membership identity, so it moves on any night the selection's membership moves; `digest_without_membership` is the same digest with that identity removed, and moves only when an archived rule changes.
- pipeline: trade_grades ["A+", "A"], yellow_grades ["A+"], max_reads 12, reader_policy "accepted_required_v1", reader_refusal_fraction 0.25, reader_refusal_min 1, stale_tolerance_fraction 0.01, stale_sessions_max 5, min_coverage_fraction 0.5
- plan: entry_below_pct 2.0, entry_above_pct 4.0, skip_gap_pct 8.0, entry_window_minutes 30, assumed_slippage_pct 1.0, limit_rule "stop_constrained", sizing_basis "order_limit", max_stop_pct 4.0, ideal_stop_pct 2.0, stop_risk_multiplier 0.5, gain_ceiling_pct 15.0, extension_hazard_pct 20.0, hazard_multiplier 0.5, sell_half_pct 8.0, abnormal_day_pct 10.0, gap_exit_pct 20.0, sell_half_day 3, no_progress_day 3, trail_from_day 3, final_exit_day 5, allocation_policy "combined_stages_reserved_principal_v1"
- admission: version 1, policy "burst_route_or_dollar_expansion_v1"
- grading: reader_request_version 3
- record: scorecard_min_plans 20, scorecard_sessions 60

## 13. Bounds

- brief.json: 18 candidates in detail, 29 compact, 0 moved to the tail for size. Tickets and reviewed names are always detailed; of the rest, in the stated order, the largest multiple of 4 (or all) is detailed that keeps brief.json within 250000 bytes, and the others are compact rows; only if none can be detailed are compact rows cut, to the largest multiple of 10 that fits, the rest moving to the research tail.
- This file: 12 in detail, 35 compact rows, 0 compact rows left out, 0 research-tail names not named; reviewed names in their short form: no; model-record tables printed: no. Rule: tickets and reviewed names always in detail; then, to stay within 80000 bytes, the model-record tables are given up first, then the other names' detail (largest multiple of 2 that fits), then tail names (multiple of 50), then the reviewed names' check measurements and all but a cut reason of their reader sentences (the short form), then compact rows (multiple of 5); brief.json carries what this file leaves out.
- Research tail: 535 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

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
