# SpicyStock daily brief: measured Tue 15 Dec 2026, plans for Wed 16 Dec 2026

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate RED: size multiplier 0.0; 0 published model tickets for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "Stand aside."

## 1. Identity and binding

- Measured session: 2026-12-15 (open); plans are for **2026-12-16**, entry window 2026-12-16T09:30:00-05:00 to 2026-12-16T10:00:00-05:00 (America/New_York), full session closes 2026-12-16T16:00:00-05:00.
- Published 2026-12-15T23:20:34.913493+00:00 (run 49672621989, evening); rules version `fdd2593c4734`.
- Canonical record `data.json`: 7,655,245 bytes, SHA-256 `e4d463b817603088b72c92a0a11b5ce20cc5ab63f2211e2b82ad7f9236419f28`.
- `picks.json`: 44,551 bytes, SHA-256 `51ed899c00e5b76c8e784708d1756ac5a016fc60a75a9ffd374be946ae380e8f`.
- This file renders `brief.json` (185,298 bytes, SHA-256 `321666838564592412fbdfa5e191910d29e39d78f81650e34a1496fc459edb0c`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/49672621989.

## 2. Service state

- Run status: **ok**; problems: none; mail delivered.
- Delivery: Published 6:20 PM ET on Tue 15 Dec, 125.6 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Wed 16 Dec, 9:30 AM ET). (slot `after_primary`, 125.6 minutes after completion).
- Next publication (`service.expected`): the next session is 2026-12-16; it completes at 2026-12-16T16:15:00-05:00; primary slot 2026-12-16T18:16:00-05:00; retry slot 2026-12-16T20:16:00-05:00; recovery limit 2026-12-17T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2026-12-16; entry window 2026-12-16T09:30:00-05:00 to 2026-12-16T10:00:00-05:00; the morning collection starts at 2026-12-16T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-12-15T23:20:34.913493+00:00; 4,728 of 4,742 intended stocks ready (acceptance `degraded`); 3,461 measured, 14 stale.
- Stale tolerance: `tolerated` (14 stale against a limit of 47). Stale: BEBE, BGM, CLPS, DIT, ELLO, IOR, KELYB, LUD, MGN, PFX, RDIB, SENEB, TLIH, WLYB.
- Seed: None of the 14 stale stocks is on the seed alone; each is in the directory this run selected from.
- Follow-up: The 2026-12-14 publication's 14 stocks without a bar, read again from this run's split-adjusted fetch at each of the 2 sessions missed (2026-12-11 to 2026-12-14), one reading per stock and session, 15 readings in all: 13 readings now carry the session's bar (13 with zero volume); none of them would have been listed; 1 stock is not in this run's selection, so its missed bars are unknown (2 readings). A late bar is the bar the provider served at this run's check; it never becomes a signal, plan or ticket.
- Minute bars: No plan's first day needed its minute bars tonight; minute bars are retained for 7 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-12-15T23:20:34.913493+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 2 of 2 reads accepted, verdict `complete`. Chart reader cost: 2 calls for 2 names, 2 replies; 17,271 input tokens (9,151 uncached, 4,060 written to the cache, 4,060 read from it) and 1,366 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 0 feasible, 2 requested of 12; selected: EGG (research_ranked), ELVA (research_rotating).
- Admission: 174 reaction candidates, 99 admitted to the trade band and the chart reads (91 by the 4% scan, 8 by the dollar scan on a range-expansion, higher-volume day); 75 came through the dollar scan alone without one and are research only. Of the 16 mechanical A-band names without a veto, 13 are admitted and 3 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `not_applicable`): Earnings: no ticket to check.
- Candidate checks (flags only) for 26 of 26 names: 3 listed setups, 2 reviewed bursts, 11 discovery-admitted A+/A bursts, 10 also-quiet coils. SEC merger, tender or deal filings flagged for 6 (KNTK, FFIV, RYTM and 3 more); a material 8-K item for 3 (FFIV, RYTM, MOD); the iex bar differs past the cross-check tolerance (a flag, no block) for 24 (LLYVK, JAN, KNTK and 21 more). Unknown, and unknown is never clear: the earnings date of 8. A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a RED market: 174 reaction candidates discovered, 0 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 174 market gate: the regime admits no new longs. Anticipation: 812 momentum names, 252 quiet, 8 passing the coil checks, 3 listed, 0 tickets. Listed setups stopped at: 3 market gate: the regime admits no new longs. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: CBOE came closest at A 10.0: dollar scan alone, without a range-expansion, higher-volume day: research only, no ticket and no chart read.

## 3. Market regime

- Verdict **RED** for 2026-12-15: size multiplier 0.00; grades the regime admits to a ticket: none. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: 10-session ratio 0.68 (1253 up, 1845 down) < 1.0: more breakdowns than breakouts
- Counts over 3,461 measured stocks (4,742 intended, 4,728 with a session bar, 1,267 under the $3.00 session close floor): up 4% 91, down 4% 181; up/down 25% in a quarter 576/992; up/down 25% in a month 84/125; up/down 50% in a month 27/17; up/down 13% in 34 days 802/1,785; 24.7% above the 40-day average.
- Ratios: 5-session 0.62 (668 up, 1,085 down, unrounded 0.6157); 10-session 0.68 (1,253 up, 1,845 down, unrounded 0.6791). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 3,461 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 181 | at or over | 372.7 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 0.68 | under | 1 | 1, not scaled | yes | yes | no |
| ratio_5d_red | red | ratio_5d 0.62 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | no | no | no |
| ratio_10d_yellow | yellow | ratio_10d 0.68 | under | 2 | 2, not scaled | yes | no | yes |
| up50_month_hot | yellow | up50_month 27 | over | 10.6 | 20 of 6,500 | yes | no | yes |

- GREEN needs all five rules quiet: fewer than 372.7 names down 4% today (it is 181); a 10-session ratio at or over 2 (it is 0.68: 1,253 up against 1,845 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 0.62, with 181 down against 91 up); and no more than 10.6 names up 50% in a month (it is 27).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: no (the 10-session ratio is -0.32 from the red line and -1.32 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-12-02 161/69 r10 1.00; 2026-12-03 174/121 r10 1.04; 2026-12-04 84/154 r10 1.21; 2026-12-07 68/298 r10 1.72; 2026-12-08 98/118 r10 1.38; 2026-12-09 254/66 r10 1.46; 2026-12-10 43/476 r10 0.95; 2026-12-11 213/237 r10 0.93; 2026-12-14 67/125 r10 0.80; 2026-12-15 91/181 r10 0.68.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $0.00 of the configured $30,000.00; 0 of 4 slots.
- Cut: LLYVK (anticipation, no_new_longs): breadth sizes new positions at zero tonight
- Cut: JAN (anticipation, withheld): ticket withheld: at the $36.07 limit, the highest fill the ticket permits, the stop $34.35 is 4.77% away, past his 4% line; the setup stands, the ticket does not
- Cut: KNTK (anticipation, no_new_longs): breadth sizes new positions at zero tonight

## 5. Published model tickets (0)

None. The record published no model ticket for the applicable session.

## 6. Admitted trade-band candidates (13 of 16 in the band; 174 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2026-12-16, day 2 = 2026-12-17, day 3 = 2026-12-18, day 4 = 2026-12-21, day 5 = 2026-12-22. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 13 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (13 of 13 listed: every ticket and reviewed name, then the first 11 others)

### EGG · Enigmatig Limited Class A Ordinary Shares · rank 15 · A 8.50, final B · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $13.27 (11.23% from $11.93), open $11.85, high $13.43, low $11.85; volume 1,124,530 (8.65x the prior session, 7.46x its 50-session average), dollar volume $14.9M; 25.7% over its 20-session average; route both (burst_route); flags foreign.
- Checks: **2** up_run=1 up_closes=1 prior_day_pct=1.79 · **L+** er=0.47 r2=0.83 leg_sessions=58 leg_gain_pct=351.9 · **Yx** breakouts_in_move=5 sessions_since_move_start=57 gain_since_move_start_pct=397 · **N** prior_day_pct=1.79 prior_range_pct=1.7 negative=no narrow=yes median_range_pct=11.7 · **C** base_sessions=3 breakdowns=0 bursts_in_base=0 giveback=0.26 tightness=0.33 base_volume_vs_leg=2.64 base_volume_vs_avg=3.94 · **H+** close_pos=0.9 close_above_open=yes · **REx** vs_prior_5=0.45 vs_prior_10=0.45 bar_range_pct=11.9 · **VOL** volume_vs_prior=8.65 volume_vs_avg50=7.46 volume_rank_60=4 cv_required=no. Base 2026-12-10 to 2026-12-14, $11.50 to $14.69; extension: close 25.7% vs its 20-SMA, 96.3% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, B 6.5 (research_ranked); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): Two recorded FAILs weigh heavily: Y records breakouts_in_move=5 (today would be the sixth push of a 397% move from the September start), and RE records vs_prior_5=0.45 meaning the burst bar is less than half the width of the largest bar in the prior five sessions — the burst is not a genuine range expansion against recent volatility. The chart confirms both: the November–December run shows repeated visible pushes with multiple prior breakout bars clearly wider than today's signal bar, and the 58-session, 352% leg is visibly extended well above all moving averages.
  - Reader's main risk (commentary): A sixth breakout in a 397% move with no range expansion means late-trend buyers absorb supply from every prior breakout participant.
  - Reader's entry note (not the ticket): Skip if the open gaps above the base high of 14.69 or if the first 30 minutes show a fade back below the prior close of 11.93.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $13.29; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $13.80; skip if it opens under $13.00.
- Plan rule refusal: ticket withheld: no limit above the $13.29 buy stop keeps a stop inside his 4% line — the burst day's low $11.85 caps the limit at $12.34, at or under that buy stop; the bar's midpoint $12.64 caps the limit at $13.16, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### ELVA · Electrovaya Inc. Common Shares · rank 95 · A 8.00, final skip · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.41 (9.65% from $3.11), open $2.61, high $3.53, low $2.56; volume 2,261,586 (2.04x the prior session, 4.91x its 50-session average), dollar volume $7.7M; -7.2% over its 20-session average; route burst (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-5.18 · **L** er=0.47 r2=0.14 leg_sessions=9 leg_gain_pct=13.4 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=9.6 · **N+** prior_day_pct=-5.18 prior_range_pct=7.7 negative=yes narrow=no median_range_pct=8.4 · **Cx** base_sessions=32 breakdowns=13 bursts_in_base=7 giveback=3.22 tightness=1.63 base_volume_vs_leg=1.09 base_volume_vs_avg=1.02 · **H** close_pos=0.88 close_above_open=yes · **RE+** vs_prior_5=1.58 vs_prior_10=1.58 bar_range_pct=28.4 · **VOL+** volume_vs_prior=2.04 volume_vs_avg50=4.91 volume_rank_60=1 cv_required=yes. Base 2026-10-29 to 2026-12-14, $3.05 to $5.92; extension: close -7.2% vs its 20-SMA, -15.0% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, skip 2.0 (research_rotating); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The chart shows ELVA in a persistent multi-month downtrend from $8 to under $3.50, and the shaded base region spanning roughly October 29 through December 14 is visibly a declining, wide, choppy consolidation — not an orderly tight base. The C check records a hard FAIL with 32 sessions (outside the 3–20 window), 13 four-percent breakdowns, giveback of 3.22, and tightness of 1.63, all of which are confirmed by the chart showing repeated wide overlapping bars and a base that is essentially a continuation of the downtrend. The signal bar itself opened with a large gap down (gap_pct –16.1%) and recovered, making it gap-dominated rather than a clean burst out of a tight consolidation.
  - Reader's main risk (commentary): The base is a 32-session declining mess with 13 breakdowns and massive giveback, sitting inside a long downtrend with heavy overhead supply from months of prior trading above current price.
  - Reader's entry note (not the ticket): Skip at the open if price gaps below the prior close of $3.11 or opens weak with no buying interest in the first 15 minutes, confirming the gap-down nature of the signal bar.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.43; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $3.55; skip if it opens under $3.34.
- Plan rule refusal: ticket withheld: no limit above the $3.43 buy stop keeps a stop inside his 4% line — the burst day's low $2.56 caps the limit at $2.66, at or under that buy stop; the bar's midpoint $3.04 caps the limit at $3.16, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### KRYS · Krystal Biotech Inc. Common Stock · rank 2 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $362.46 (2.46% from $353.76), open $356.45, high $365.70, low $347.58; volume 350,176 (1.70x the prior session, 1.26x its 50-session average), dollar volume $126.9M; 5.6% over its 20-session average; route dollar (dollar_expansion); flags biotech.
- Checks: **2+** up_run=0 up_closes=2 prior_day_pct=0.21 · **L+** er=0.5 r2=0.78 leg_sessions=24 leg_gain_pct=22.4 · **Yx** breakouts_in_move=2 sessions_since_move_start=30 gain_since_move_start_pct=22.5 · **N** prior_day_pct=0.21 prior_range_pct=1.6 negative=no narrow=yes median_range_pct=3.3 · **C** base_sessions=6 breakdowns=0 bursts_in_base=0 giveback=0.19 tightness=0.73 base_volume_vs_leg=0.81 base_volume_vs_avg=0.87 · **H** close_pos=0.82 close_above_open=yes · **RE+** vs_prior_5=1.47 vs_prior_10=1.32 bar_range_pct=5 · **VOL** volume_vs_prior=1.7 volume_vs_avg50=1.26 volume_rank_60=11 cv_required=no. Base 2026-12-07 to 2026-12-14, $350.45 to $366.87; extension: close 5.6% vs its 20-SMA, 21.7% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $362.82; limit $371.50; stop $356.64 (half_range, 4.00% under the limit); day-2 line $376.96; skip if it opens under $355.21; sell-half $395.37; risk a share at the limit $14.86; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 5 shares, $1,857.50; at the YELLOW size 2 shares, $743.00; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### MIRM · Mirum Pharmaceuticals Inc. Common Stock · rank 3 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $112.20 (4.47% from $107.40), open $107.74, high $112.63, low $106.55; volume 949,381 (1.59x the prior session, 1.34x its 50-session average), dollar volume $106.5M; 6.7% over its 20-session average; route both (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.13 · **L** er=0.37 r2=0.81 leg_sessions=39 leg_gain_pct=36.4 · **Yx** breakouts_in_move=3 sessions_since_move_start=49 gain_since_move_start_pct=41.6 · **N** prior_day_pct=-1.13 prior_range_pct=3.4 negative=yes narrow=no median_range_pct=3 · **C** base_sessions=10 breakdowns=0 bursts_in_base=0 giveback=0.18 tightness=0.67 base_volume_vs_leg=1.04 base_volume_vs_avg=1.02 · **H+** close_pos=0.93 close_above_open=yes · **RE+** vs_prior_5=1.59 vs_prior_10=1.29 bar_range_pct=5.4 · **VOL** volume_vs_prior=1.59 volume_vs_avg50=1.34 volume_rank_60=14 cv_required=no. Base 2026-12-01 to 2026-12-14, $105.85 to $111.82; extension: close 6.7% vs its 20-SMA, 22.5% over 20 sessions; prior breakouts worked 0 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $112.31; limit $114.15; stop $109.59 (half_range, 3.99% under the limit); day-2 line $116.69; skip if it opens under $109.96; sell-half $122.39; risk a share at the limit $4.56; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 16 shares, $1,826.40; at the YELLOW size 8 shares, $913.20; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### S · SentinelOne Inc. Class A Common Stock · rank 4 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $31.83 (4.95% from $30.33), open $30.94, high $32.04, low $29.70; volume 10,903,446 (1.28x the prior session, 0.86x its 50-session average), dollar volume $347.1M; 16.1% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.38 · **L+** er=0.76 r2=0.83 leg_sessions=15 leg_gain_pct=59.2 · **Yx** breakouts_in_move=2 sessions_since_move_start=19 gain_since_move_start_pct=50.5 · **N** prior_day_pct=-2.38 prior_range_pct=6.6 negative=yes narrow=no median_range_pct=5.2 · **C** base_sessions=4 breakdowns=1 bursts_in_base=0 giveback=0.29 tightness=0.92 base_volume_vs_leg=0.68 base_volume_vs_avg=0.83 · **H+** close_pos=0.91 close_above_open=yes · **RE** vs_prior_5=1.12 vs_prior_10=0.65 bar_range_pct=7.4 · **VOL** volume_vs_prior=1.28 volume_vs_avg50=0.86 volume_rank_60=26 cv_required=no. Base 2026-12-09 to 2026-12-14, $30.26 to $34.19; extension: close 16.1% vs its 20-SMA, 45.0% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $31.86; limit $32.15; stop $30.87 (half_range, 3.98% under the limit); day-2 line $33.10; skip if it opens under $31.19; sell-half $34.72; risk a share at the limit $1.28; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 58 shares, $1,864.70; at the YELLOW size 29 shares, $932.35; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### DERM · Journey Medical Corporation Common Stock · rank 5 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.79 (12.80% from $3.36), open $3.37, high $3.88, low $3.37; volume 518,719 (3.08x the prior session, 1.97x its 50-session average), dollar volume $2M; 8.8% over its 20-session average; route burst (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.59 · **L+** er=0.7 r2=0.56 leg_sessions=7 leg_gain_pct=12.7 · **Y+** breakouts_in_move=0 sessions_since_move_start=6 gain_since_move_start_pct=21.1 · **N** prior_day_pct=-0.59 prior_range_pct=8.3 negative=yes narrow=no median_range_pct=7.7 · **Cx** base_sessions=31 breakdowns=7 bursts_in_base=3 giveback=3.18 tightness=1.4 base_volume_vs_leg=1.64 base_volume_vs_avg=1.14 · **H** close_pos=0.82 close_above_open=yes · **RE** vs_prior_5=1.52 vs_prior_10=0.77 bar_range_pct=13.5 · **VOL+** volume_vs_prior=3.08 volume_vs_avg50=1.97 volume_rank_60=3 cv_required=yes. Base 2026-10-30 to 2026-12-14, $3.00 to $5.48; extension: close 8.8% vs its 20-SMA, 2.4% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 0 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.81; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $3.94; skip if it opens under $3.71.
- Plan rule refusal: ticket withheld: no limit above the $3.81 buy stop keeps a stop inside his 4% line — the burst day's low $3.37 caps the limit at $3.51, at or under that buy stop; the bar's midpoint $3.62 caps the limit at $3.77, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### EQIX · Equinix Inc. Common Stock REIT · rank 6 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $1,020.18 (4.27% from $978.43), open $999.45, high $1,025.95, low $992.04; volume 614,363 (1.54x the prior session, 0.93x its 50-session average), dollar volume $626.8M; 1.9% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.75 · **L** er=0.36 r2=0.69 leg_sessions=15 leg_gain_pct=12.1 · **Y+** breakouts_in_move=0 sessions_since_move_start=37 gain_since_move_start_pct=7.1 · **N+** prior_day_pct=-0.75 prior_range_pct=2.3 negative=yes narrow=no median_range_pct=2.8 · **Cx** base_sessions=22 breakdowns=1 bursts_in_base=0 giveback=0.87 tightness=0.99 base_volume_vs_leg=0.87 base_volume_vs_avg=1.04 · **H** close_pos=0.83 close_above_open=yes · **REx** vs_prior_5=0.77 vs_prior_10=0.77 bar_range_pct=3.3 · **VOLx** volume_vs_prior=1.54 volume_vs_avg50=0.93 volume_rank_60=30 cv_required=yes. Base 2026-11-12 to 2026-12-14, $950.81 to $1,079.12; extension: close 1.9% vs its 20-SMA, -2.2% over 20 sessions; prior breakouts worked 1 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $1,021.20; limit $1,033.37; stop $992.04 (burst_low, 4.00% under the limit); day-2 line $1,060.99; skip if it opens under $999.78; sell-half $1,112.81; risk a share at the limit $41.33; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 1 shares, $1,033.37; at the YELLOW size 0 shares, $0.00; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### FFIV · F5 Inc. Common Stock · rank 7 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $410.68 (4.18% from $394.22), open $397.77, high $413.70, low $385.71; volume 1,297,772 (1.02x the prior session, inside the near-volume band, 1.26x its 50-session average), dollar volume $533M; 15.5% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.19 · **L** er=0.23 r2=0.79 leg_sessions=48 leg_gain_pct=21.6 · **Y** breakouts_in_move=1 sessions_since_move_start=16 gain_since_move_start_pct=35.1 · **N** prior_day_pct=-1.19 prior_range_pct=5.3 negative=yes narrow=no median_range_pct=4.8 · **Cx** base_sessions=33 breakdowns=5 bursts_in_base=4 giveback=1.8 tightness=1.63 base_volume_vs_leg=2.3 base_volume_vs_avg=1.22 · **H** close_pos=0.89 close_above_open=yes · **REx** vs_prior_5=0.86 vs_prior_10=0.6 bar_range_pct=6.8 · **VOLx** volume_vs_prior=1.02 volume_vs_avg50=1.26 volume_rank_60=14 cv_required=yes. Base 2026-10-28 to 2026-12-14, $299.24 to $472.03; extension: close 15.5% vs its 20-SMA, 34.8% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $411.09; limit $416.35; stop $399.70 (half_range, 4.00% under the limit); day-2 line $427.11; skip if it opens under $402.47; sell-half $447.97; risk a share at the limit $16.65; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 4 shares, $1,665.40; at the YELLOW size 2 shares, $832.70; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### FLUT · Flutter Entertainment plc Ordinary Shares · rank 8 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $70.58 (5.14% from $67.13), open $67.60, high $71.34, low $67.49; volume 2,029,078 (1.52x the prior session, 0.76x its 50-session average), dollar volume $143.2M; 1.3% over its 20-session average; route both (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.28 · **L** er=0.35 r2=0.68 leg_sessions=15 leg_gain_pct=12.8 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=5.1 · **N+** prior_day_pct=-1.28 prior_range_pct=3.5 negative=yes narrow=no median_range_pct=4.3 · **Cx** base_sessions=28 breakdowns=4 bursts_in_base=2 giveback=1.39 tightness=1.06 base_volume_vs_leg=0.98 base_volume_vs_avg=0.98 · **H** close_pos=0.8 close_above_open=yes · **RE** vs_prior_5=1.08 vs_prior_10=0.82 bar_range_pct=5.5 · **VOLx** volume_vs_prior=1.52 volume_vs_avg50=0.76 volume_rank_60=41 cv_required=yes. Base 2026-11-04 to 2026-12-14, $66.19 to $89.00; extension: close 1.3% vs its 20-SMA, -10.8% over 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $70.65; limit $72.30; stop $69.41 (half_range, 4.00% under the limit); day-2 line $73.40; skip if it opens under $69.17; sell-half $76.99; risk a share at the limit $2.89; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 25 shares, $1,807.50; at the YELLOW size 12 shares, $867.60; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### GOSS · Gossamer Bio Inc. Common Stock · rank 10 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $8.68 (10.86% from $7.83), open $7.82, high $8.78, low $7.74; volume 328,230 (1.14x the prior session, 1.38x its 50-session average), dollar volume $2.8M; -17.7% over its 20-session average; route burst (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-8.21 · **L** er=0.32 r2=0.69 leg_sessions=29 leg_gain_pct=56.3 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=10.9 · **N** prior_day_pct=-8.21 prior_range_pct=11.5 negative=yes narrow=no median_range_pct=9.3 · **Cx** base_sessions=11 breakdowns=6 bursts_in_base=1 giveback=1.11 tightness=1.38 base_volume_vs_leg=1.5 base_volume_vs_avg=1.27 · **H+** close_pos=0.9 close_above_open=yes · **RE** vs_prior_5=1.04 vs_prior_10=0.4 bar_range_pct=12 · **VOL** volume_vs_prior=1.14 volume_vs_avg50=1.38 volume_rank_60=15 cv_required=no. Base 2026-11-30 to 2026-12-14, $7.62 to $14.29; extension: close -17.7% vs its 20-SMA, -20.9% over 20 sessions; prior breakouts worked 0 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $8.70; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $9.03; skip if it opens under $8.51.
- Plan rule refusal: ticket withheld: no limit above the $8.70 buy stop keeps a stop inside his 4% line — the burst day's low $7.74 caps the limit at $8.06, at or under that buy stop; the bar's midpoint $8.26 caps the limit at $8.60, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### LWLG · Lightwave Logic Inc. Common Stock · rank 12 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.05 (4.45% from $2.92), open $2.90, high $3.07, low $2.90; volume 2,666,696 (1.13x the prior session, 0.70x its 50-session average), dollar volume $8.1M; 0.3% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.68 · **L** er=0.32 r2=0.62 leg_sessions=11 leg_gain_pct=16.4 · **Y** breakouts_in_move=1 sessions_since_move_start=16 gain_since_move_start_pct=17.8 · **N** prior_day_pct=-1.68 prior_range_pct=9.6 negative=yes narrow=no median_range_pct=7.9 · **Cx** base_sessions=29 breakdowns=12 bursts_in_base=6 giveback=2.05 tightness=1.5 base_volume_vs_leg=1.25 base_volume_vs_avg=1.03 · **H** close_pos=0.88 close_above_open=yes · **REx** vs_prior_5=0.58 vs_prior_10=0.58 bar_range_pct=5.6 · **VOLx** volume_vs_prior=1.13 volume_vs_avg50=0.7 volume_rank_60=43 cv_required=yes. Base 2026-11-03 to 2026-12-14, $2.41 to $5.12; extension: close 0.3% vs its 20-SMA, -0.3% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.07; limit $3.10; stop $2.98 (half_range, 3.87% under the limit); day-2 line $3.17; skip if it opens under $2.99; sell-half $3.33; risk a share at the limit $0.12; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 625 shares, $1,937.50; at the YELLOW size 312 shares, $967.20; no new longs: the size multiplier is 0.
- No ticket: market gate: the regime admits no new longs (stage `market`).

### MNRO · Monro Inc. Common Stock · rank 13 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $7.00 (7.53% from $6.51), open $6.54, high $7.11, low $6.25; volume 2,886,918 (1.95x the prior session, 2.20x its 50-session average), dollar volume $20.2M; -8.7% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-6.2 · **L** er=0.16 r2=0.66 leg_sessions=50 leg_gain_pct=25.8 · **Y** breakouts_in_move=1 sessions_since_move_start=3 gain_since_move_start_pct=14 · **N** prior_day_pct=-6.2 prior_range_pct=10.8 negative=yes narrow=no median_range_pct=8.8 · **Cx** base_sessions=36 breakdowns=13 bursts_in_base=5 giveback=2.52 tightness=1.65 base_volume_vs_leg=1.64 base_volume_vs_avg=1.19 · **H** close_pos=0.87 close_above_open=yes · **REx** vs_prior_5=0.88 vs_prior_10=0.86 bar_range_pct=12.3 · **VOL+** volume_vs_prior=1.95 volume_vs_avg50=2.2 volume_rank_60=2 cv_required=yes. Base 2026-10-23 to 2026-12-14, $5.88 to $14.47; extension: close -8.7% vs its 20-SMA, -33.5% over 20 sessions; prior breakouts worked 0 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $7.02; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $7.28; skip if it opens under $6.86.
- Plan rule refusal: ticket withheld: no limit above the $7.02 buy stop keeps a stop inside his 4% line — the burst day's low $6.25 caps the limit at $6.51, at or under that buy stop; the bar's midpoint $6.68 caps the limit at $6.95, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### TOYO · TOYO Co. Ltd Ordinary Shares · rank 14 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.51 (20.21% from $2.92), open $2.97, high $3.55, low $2.96; volume 959,166 (2.41x the prior session, 1.85x its 50-session average), dollar volume $3.4M; -0.0% over its 20-session average; route burst (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-3.95 · **L+** er=0.67 r2=0.84 leg_sessions=10 leg_gain_pct=42.3 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=20.2 · **N** prior_day_pct=-3.95 prior_range_pct=12 negative=yes narrow=no median_range_pct=7 · **Cx** base_sessions=24 breakdowns=9 bursts_in_base=2 giveback=1.46 tightness=1.51 base_volume_vs_leg=0.67 base_volume_vs_avg=1.04 · **H+** close_pos=0.93 close_above_open=yes · **RE+** vs_prior_5=1.4 vs_prior_10=1.4 bar_range_pct=16.8 · **VOL+** volume_vs_prior=2.41 volume_vs_avg50=1.85 volume_rank_60=3 cv_required=yes. Base 2026-11-10 to 2026-12-14, $2.86 to $5.56; extension: close 0.0% vs its 20-SMA, -16.8% over 20 sessions; price under $5: explosive, wider stops; gain of 20.21% is 15% or more: the worst cell in the only event study, a 36% win rate and -9.3% at 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions); first leg of 42.3% in 10 sessions: his '15% plus in 10 days or less'.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.53; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $3.65; skip if it opens under $3.44.
- Plan rule refusal: ticket withheld: no limit above the $3.53 buy stop keeps a stop inside his 4% line — the burst day's low $2.96 caps the limit at $3.08, at or under that buy stop; the bar's midpoint $3.25 caps the limit at $3.38, at or under that buy stop; the setup stands, the ticket does not
- No ticket: market gate: the regime admits no new longs (stage `market`).

### 6b. Compact rows (0 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. 

## 7. Research tail (161 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (3): CBOE, FTI, IRM
- mechanical grade B, below the trade band (44): AJG, CASY, MSGR, AXS, DOX, FMX, GO, MITK, RBRK, ZM, BRBR, XERS, ADIG, AIP, AMBA, ANDG, ATEX, ATRO, AVRX, BYND, CSV, DDOG, ELE, ESTA, FIZZ, HUM, IMMR, INFQ, IRDM, LIFE, MCB, NTRA, OCUL, PLAY, PTGX, RACE, RBC, RNTZ, TWLO, VSAT, WEST, WOLF, WPM, YOU
- mechanical grade C, below the trade band (35): LMND, CAMP, CD, CELC, DT, HNGE, MPU, ORCL, PRAX, RDWR, SBAC, SPOT, FENC, ALMR, AMD, AMT, BNAI, CDW, CEG, COCO, CPA, DTM, ETON, ILMN, INSP, IRLA, JBL, NET, NTAP, PANW, REED, RLMD, SEPN, SN, WFRD
- quality veto: not_linear (42): ELMT, FF, FRNM, PARR, RDDT, CLH, CLPR, CRWD, CVLT, DLR, DRUG, LSAK, MOH, TDW, TWST, VICR, XGN, FSLY, OKTA, RBLX, SANM, BB, AVZO, CBRS, CRWV, GENI, SMHI, UHS, VNCE, VST, XRPN, XXI, ZS, AQST, BBNX, GH, LUNG, OFRM, RLAY, SHOP, TLN, SWBI
- mechanical grade skip, below the trade band (31): FIX, IMXI, LQDA, PPCB, RGTI, DFTX, FRHC, ANT, LFTO, ARAY, FLEX, FRVO, MANE, PODD, QNT, TKO, TRXB, VCYT, FN, HUT, IONQ, SHAZ, URGN, FLNC, XNDU, YAAS, AMLX, NUAI, SYRE, AMRO, WYFI
- quality veto: up_days (2): PVLA, NANO
- quality veto: up_days, not_linear (4): ANGO, SPCX, BNED, FFTT

## 8. Setting up (anticipation): 3 listed, 10 also quiet

Of 812 momentum names, 252 quiet, 8 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### LLYVK · Liberty Live Holdings Inc. Series C Liberty Live Group Common Stock · listed 1 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $113.23 (-0.26% today); setups TI65; compress 0.62, tight days 5, quiet days 7, volume ratio 1.45, ADR 2.4%, extension 1.02; box $111.62 to $116.01 over 10 sessions (2026-12-02 to 2026-12-15).
- research levels (record; no order is offered at them): trigger $116.12; limit $117.28; stop $112.78 (lowest low of the last 3 sessions, 3.84% under the limit); gap check above $115.49; sell-half $125.41; risk a share at the limit $4.50; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 16 shares, $1,876.48; at the YELLOW size 8 shares, $938.24; no new longs: the size multiplier is 0.
- No ticket: breadth sizes new positions at zero tonight (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $113.23
- Event registry: not_in_registry.

### JAN · Janus Living Inc. Class A-1 Common Stock · listed 2 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $34.98 (-0.43% today); setups TI65; compress 0.68, tight days 4, quiet days 7, volume ratio 0.91, ADR 2.7%, extension 1.03; box $33.72 to $35.68 over 9 sessions (2026-12-03 to 2026-12-15).
- research levels (record; no order is offered at them): trigger $35.71; limit $36.07; stop $34.35 (lowest low of the last 3 sessions, 4.77% under the limit); gap check above $35.68; sell-half $38.57; risk a share at the limit $1.72; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $36.07 limit, the highest fill the ticket permits, the stop $34.35 is 4.77% away, past his 4% line; the setup stands, the ticket does not (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $34.98
- Event registry: not_in_registry.

### KNTK · Kinetik Holdings Inc. Class A Common Stock · listed 3 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $56.71 (-0.56% today); setups TI65; compress 0.52, tight days 5, quiet days 7, volume ratio 0.88, ADR 2.5%, extension 1.00; box $56.54 to $57.77 over 3 sessions (2026-12-11 to 2026-12-15).
- research levels (record; no order is offered at them): trigger $57.83; limit $58.41; stop $56.53 (lowest low of the last 3 sessions, 3.22% under the limit); gap check above $57.84; sell-half $62.46; risk a share at the limit $1.88; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.00); at full size 39 shares, $2,277.99; at the YELLOW size 19 shares, $1,109.79; no new longs: the size multiplier is 0.
- No ticket: breadth sizes new positions at zero tonight (stage `market`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $56.71
- Event registry: not_in_registry.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| RYTM | TI65/MDT | 127.58 | 0.59 | 7 | 3.18 | 129.13 | 122.51 | 5.4 | stop wider than 4% |
| ICLR | DT/TI65 | 197.27 | 0.67 | 4 | 0.67 | 206.56 | 195.15 | 5.8 | stop wider than 4% |
| ASMB | TI65 | 23.51 | 0.75 | 4 | 0.85 | 25.04 | 23.08 | 8.5 | stop wider than 4% |
| SDGR | DT | 22.67 | 0.63 | 5 | 0.70 | 24.56 | 21.44 | 14.6 | stop wider than 4% |
| XMAX | DT | 6.61 | 0.66 | 7 | 0.57 | 6.83 | 6.26 | 9.1 | stop wider than 4% |
| MOD | DT/TI65/MDT | 253.20 | 0.60 | 5 | 3.22 | 254.61 | 252.75 | 0.7 | failed extension |
| EDHL | DT/TI65/MDT | 8.23 | 1.02 | 7 | 1.00 | 8.51 | 8.11 | 4.9 | failed compress |
| KPLT | DT/TI65/MDT | 9.21 | 0.87 | 4 | 1.00 | 10.60 | 8.58 | 23.5 | failed compress |
| PRVA | TI65 | 26.66 | 0.87 | 5 | 0.98 | 27.67 | 26.61 | 4.0 | failed compress |
| LFST | DT/TI65/MDT | 14.70 | 0.64 | 6 | 0.80 | 14.96 | 14.16 | 5.6 | failed up_run |

## 9. Open model plans (4)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.

- **AWK** (anticipation, picked 2026-12-08, red): status `not_filled`, day 1; trigger $159.46, limit $161.05, stop $156.49; 8 shares (8 remaining); last close $157.17 on 2026-12-09. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-09): never reached the $159.46 trigger (high $157.81): the day order expired. Nothing to hold."
- **CLX** (anticipation, picked 2026-12-08, red): status `stopped`, day 2; trigger $114.88, limit $115.89, stop $113.55; 9 shares (0 remaining); last close $112.37 on 2026-12-10; result -1.16%. The record's own sentence for its model plan, not an instruction to the reader: "Day 2: 9 CLX stopped at $113.55 (-1.2%)."
- **AWK** (anticipation, picked 2026-12-09, red): status `not_filled`, day 1; trigger $159.46, limit $161.05, stop $155.89; 7 shares (7 remaining); last close $158.11 on 2026-12-10. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-10): never reached the $159.46 trigger (high $158.50): the day order expired. Nothing to hold."
- **IDXX** (anticipation, picked 2026-12-09, red): status `not_filled`, day 1; trigger $730.57, limit $737.88, stop $714.22; 1 shares (1 remaining); last close $707.59 on 2026-12-10. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-10): never reached the $730.57 trigger (high $712.84): the day order expired. Nothing to hold."

## 10. Model record

- Scorecard: 34 plans in 60 sessions (2026-09-21 to 2026-12-15): 6 settled (2 wins, 4 losses, 0 even), 0 open, 0 pending, 1 uncertain, 21 not filled, 6 unmeasured; sum of R -0.02.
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

Model record, plans (30 of 34 rows, 12 of 34 columns; brief.json carries every one):

| picked | ticker | kind | shares | bucket | r | model_usd | issued_equity | account_basis | issue_no | issues | withdrawn |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-10-08 | MG | anticipation | 16 | not_filled | n/a | n/a | 10000 | seed | 1 | 1 | yes |
| 2026-10-08 | SN | anticipation | 1 | settled | 0.41 | 2.24 | 10000 | seed | 1 | 1 | yes |
| 2026-10-09 | ZIM | anticipation | 2 | not_filled | n/a | n/a | 2000 | seed | 1 | 1 | yes |
| 2026-10-27 | EXEL | anticipation | 1 | settled | 3.02 | 5.25 | 2000 | seed | 1 | 1 | no |
| 2026-10-27 | OGN | anticipation | 22 | unmeasured | n/a | n/a | 2000 | seed | 1 | 2 | no |
| 2026-10-28 | MCS | anticipation | 2 | uncertain | n/a | n/a | 2000 | seed | 1 | 1 | no |
| 2026-10-28 | OGN | anticipation | 22 | unmeasured | n/a | n/a | 2000 | seed | 2 | 2 | no |
| 2026-10-29 | PSNL | anticipation | 4 | unmeasured | n/a | n/a | 2000 | seed | 1 | 1 | no |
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
| 2026-11-13 | HZO | anticipation | 105 | unmeasured | n/a | n/a | 30000 | seed | 1 | 1 | no |
| 2026-11-13 | MFIC | anticipation | 96 | not_filled | n/a | n/a | 30000 | seed | 4 | 4 | no |
| 2026-12-02 | ICE | anticipation | 5 | not_filled | n/a | n/a | 30000 | carried | 1 | 1 | no |
| 2026-12-02 | SIGI | anticipation | 9 | not_filled | n/a | n/a | 30000 | carried | 1 | 1 | no |
| 2026-12-02 | SYNA | anticipation | 11 | not_filled | n/a | n/a | 30000 | carried | 1 | 1 | no |
| 2026-12-03 | MDLZ | anticipation | 16 | not_filled | n/a | n/a | 30000 | carried | 1 | 1 | no |
| 2026-12-04 | ALH | anticipation | 34 | not_filled | n/a | n/a | 30000 | carried | 1 | 1 | no |
| 2026-12-04 | DRI | anticipation | 3 | not_filled | n/a | n/a | 30000 | carried | 1 | 1 | no |
| 2026-12-04 | PERI | anticipation | 125 | not_filled | n/a | n/a | 30000 | carried | 1 | 1 | no |
| 2026-12-07 | MAR | anticipation | 3 | not_filled | n/a | n/a | 30000 | carried | 1 | 1 | no |

Model record, setups (28 of 28 rows; brief.json carries every one):

| ticker | kind | bucket | r | issues | tickets | setup | first | last | changed |
|---|---|---|---|---|---|---|---|---|---|
| MG | anticipation | not_filled | n/a | 1 | ["2026-10-08"] | anticipation:MG:2026-10-08 | 2026-10-08 | 2026-10-08 | [] |
| SN | anticipation | settled | 0.41 | 1 | ["2026-10-08"] | anticipation:SN:2026-10-08 | 2026-10-08 | 2026-10-08 | [] |
| ZIM | anticipation | not_filled | n/a | 1 | ["2026-10-09"] | anticipation:ZIM:2026-10-09 | 2026-10-09 | 2026-10-09 | [] |
| EXEL | anticipation | settled | 3.02 | 1 | ["2026-10-27"] | anticipation:EXEL:2026-10-27 | 2026-10-27 | 2026-10-27 | [] |
| OGN | anticipation | unmeasured | n/a | 2 | ["2026-10-27","2026-10-28"] | anticipation:OGN:2026-10-27 | 2026-10-27 | 2026-10-28 | [[]] |
| MCS | anticipation | uncertain | n/a | 1 | ["2026-10-28"] | anticipation:MCS:2026-10-28 | 2026-10-28 | 2026-10-28 | [] |
| PSNL | anticipation | unmeasured | n/a | 1 | ["2026-10-29"] | anticipation:PSNL:2026-10-29 | 2026-10-29 | 2026-10-29 | [] |
| QGEN | anticipation | not_filled | n/a | 1 | ["2026-10-29"] | anticipation:QGEN:2026-10-29 | 2026-10-29 | 2026-10-29 | [] |
| ESRT | anticipation | not_filled | n/a | 1 | ["2026-11-02"] | anticipation:ESRT:2026-11-02 | 2026-11-02 | 2026-11-02 | [] |
| HQY | burst | settled | -1 | 1 | ["2026-11-04"] | burst:HQY:2026-11-04 | 2026-11-04 | 2026-11-04 | [] |
| RCBC | burst | settled | -1 | 1 | ["2026-11-04"] | burst:RCBC:2026-11-04 | 2026-11-04 | 2026-11-04 | [] |
| VIK | burst | settled | -1 | 1 | ["2026-11-04"] | burst:VIK:2026-11-04 | 2026-11-04 | 2026-11-04 | [] |
| MFIC | anticipation | not_filled | n/a | 4 | ["2026-11-09","2026-11-10","2026-11-11","2026-11-13"] | anticipation:MFIC:2026-11-09 | 2026-11-09 | 2026-11-13 | [["stop","shares"],["stop","shares"],["trigger","limit","stop","shares"]] |
| UTZ | anticipation | unmeasured | n/a | 2 | ["2026-11-10","2026-11-11"] | anticipation:UTZ:2026-11-10 | 2026-11-10 | 2026-11-11 | [[]] |
| CART | anticipation | not_filled | n/a | 1 | ["2026-11-13"] | anticipation:CART:2026-11-13 | 2026-11-13 | 2026-11-13 | [] |
| CBC | anticipation | not_filled | n/a | 1 | ["2026-11-13"] | anticipation:CBC:2026-11-13 | 2026-11-13 | 2026-11-13 | [] |
| HZO | anticipation | unmeasured | n/a | 1 | ["2026-11-13"] | anticipation:HZO:2026-11-13 | 2026-11-13 | 2026-11-13 | [] |
| ICE | anticipation | not_filled | n/a | 1 | ["2026-12-02"] | anticipation:ICE:2026-12-02 | 2026-12-02 | 2026-12-02 | [] |
| SIGI | anticipation | not_filled | n/a | 1 | ["2026-12-02"] | anticipation:SIGI:2026-12-02 | 2026-12-02 | 2026-12-02 | [] |
| SYNA | anticipation | not_filled | n/a | 1 | ["2026-12-02"] | anticipation:SYNA:2026-12-02 | 2026-12-02 | 2026-12-02 | [] |
| MDLZ | anticipation | not_filled | n/a | 1 | ["2026-12-03"] | anticipation:MDLZ:2026-12-03 | 2026-12-03 | 2026-12-03 | [] |
| ALH | anticipation | not_filled | n/a | 1 | ["2026-12-04"] | anticipation:ALH:2026-12-04 | 2026-12-04 | 2026-12-04 | [] |
| DRI | anticipation | not_filled | n/a | 1 | ["2026-12-04"] | anticipation:DRI:2026-12-04 | 2026-12-04 | 2026-12-04 | [] |
| PERI | anticipation | not_filled | n/a | 1 | ["2026-12-04"] | anticipation:PERI:2026-12-04 | 2026-12-04 | 2026-12-04 | [] |
| MAR | anticipation | not_filled | n/a | 1 | ["2026-12-07"] | anticipation:MAR:2026-12-07 | 2026-12-07 | 2026-12-07 | [] |
| AWK | anticipation | not_filled | n/a | 2 | ["2026-12-08","2026-12-09"] | anticipation:AWK:2026-12-08 | 2026-12-08 | 2026-12-09 | [["stop","shares"]] |
| CLX | anticipation | settled | -0.45 | 1 | ["2026-12-08"] | anticipation:CLX:2026-12-08 | 2026-12-08 | 2026-12-08 | [] |
| IDXX | anticipation | not_filled | n/a | 1 | ["2026-12-09"] | anticipation:IDXX:2026-12-09 | 2026-12-09 | 2026-12-09 | [] |

Model record, eras (3 of 3 rows, 12 of 17 columns; brief.json carries every one):

| model_usd | issued_equity | label | tickets | settled | sum_r | risk_pct | from | through | setups | buckets | wins |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2.24 | 10000 | $10,000 at 0.5% risk | 2 | 1 | 0.41 | 0.5 | 2026-10-08 | 2026-10-08 | 2 | {"settled":1,"open":0,"pending":0,"uncertain":0,"not_filled":1,"unmeasured":0,"… | 1 |
| 5.25 | 2000 | $2,000 at 0.5% risk | 8 | 1 | 3.02 | 0.5 | 2026-10-09 | 2026-11-02 | 7 | {"settled":1,"open":0,"pending":0,"uncertain":1,"not_filled":3,"unmeasured":3,"… | 1 |
| -102.6 | 30000 | $30,000 at 0.5% risk | 24 | 4 | -3.45 | 0.5 | 2026-11-04 | 2026-12-09 | 19 | {"settled":4,"open":0,"pending":0,"uncertain":0,"not_filled":17,"unmeasured":3,… | 0 |
- stops.labels.booked: what the model books: a stop first reached inside a session at exactly the stop price, and a session that opens at or under the stop at its open
- stops.labels.at_close: the same exit at that session's close: what holding to the close would have been, and not a fill estimate
- stops.labels.at_low: the same exit at that session's low: a worst-case bound for a stop order filled that day
- stops.labels.minute: where that session's minute bars are retained, the first minute at or under the stop: a stop order filled inside that minute would be between its low and the stop
- stops.count: 4
- stops.unexamined: 0
- stops.sum_r: booked -3.45, at_close -5.51, at_low -6.85
- stops.sum_usd: booked -102.6, at_close -163.37, at_low -203.08
- stops.settled_sum_r: booked -0.02, at_close -2.08, at_low -3.42

Model record, stops (4 of 4 rows, 12 of 15 columns; brief.json carries every one):

| picked | ticker | kind | shares | r | date | day | event | stopped_shares | entry | stop_price | close |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-04 | HQY | burst | 8 | {"booked":-1.0,"at_close":-1.7,"at_low":-2.04} | 2026-11-05 | 1 | stopped | 8 | 109.92 | 106.11 | 103.46 |
| 2026-11-04 | RCBC | burst | 15 | {"booked":-1.0,"at_close":-1.29,"at_low":-1.46} | 2026-11-05 | 1 | stopped | 15 | 60.94 | 58.93 | 58.34 |
| 2026-11-04 | VIK | burst | 10 | {"booked":-1.0,"at_close":-1.67,"at_low":-2.28} | 2026-11-05 | 1 | stopped | 10 | 91.17 | 88.17 | 86.16 |
| 2026-12-08 | CLX | anticipation | 9 | {"booked":-0.45,"at_close":-0.85,"at_low":-1.07} | 2026-12-10 | 2 | stopped | 9 | 114.88 | 113.55 | 112.37 |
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

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-11-25, 20 days before the measured session 2026-12-15. 1 of 6 unresolved entries are past their review date: ZIM 13 days. Each stays blocked for a SpicyStock ticket; this record does not establish its current status. None of the 187 listed rows (174 bursts, 3 setting up, 10 also quiet) is in the registry. A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 187 listed names, an earnings date was read for 18 and SEC filings for 26 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2026-12-17); PRTH (cash_acquisition, announced 2026-09-21, review due 2026-12-17); ARX (cash_acquisition, announced 2026-08-13, review due 2026-12-17); BWIN (cash_acquisition, announced 2026-09-14, review due 2026-12-17); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2026-12-02); CCC (cash_acquisition, announced 2026-10-15, review due 2026-12-17).
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `not_applicable`; 0 ticket rows; 161 of 187 listed names had nothing read (an earnings date read for 18, SEC filings for 26).
- Not checked by SpicyStock: company news and press releases, announced earnings dates, offerings and shelf takedowns, FDA and trial dates, halts outside the morning check, delisting notices beyond 8-K item 3.01 on the names checked, index changes, lockup expiries, ex-dividend dates.

## 12. Rules

- Rules digest `fdd2593c4734`; without the universe membership identity `68b9425552cc` (membership identity `e5edcc67ef0917ab`): the record's digest nests the universe membership identity, so it moves on any night the selection's membership moves; `digest_without_membership` is the same digest with that identity removed, and moves only when an archived rule changes.
- pipeline: trade_grades ["A+", "A"], yellow_grades ["A+"], max_reads 12, reader_policy "accepted_required_v1", reader_refusal_fraction 0.25, reader_refusal_min 1, stale_tolerance_fraction 0.01, stale_sessions_max 5, min_coverage_fraction 0.5
- plan: entry_below_pct 2.0, entry_above_pct 4.0, skip_gap_pct 8.0, entry_window_minutes 30, assumed_slippage_pct 1.0, limit_rule "stop_constrained", sizing_basis "order_limit", max_stop_pct 4.0, ideal_stop_pct 2.0, stop_risk_multiplier 0.5, gain_ceiling_pct 15.0, extension_hazard_pct 20.0, hazard_multiplier 0.5, sell_half_pct 8.0, abnormal_day_pct 10.0, gap_exit_pct 20.0, sell_half_day 3, no_progress_day 3, trail_from_day 3, final_exit_day 5, allocation_policy "combined_stages_reserved_principal_v1"
- admission: version 1, policy "burst_route_or_dollar_expansion_v1"
- grading: reader_request_version 3
- record: scorecard_min_plans 20, scorecard_sessions 60

## 13. Bounds

- brief.json: 13 candidates in detail, 0 compact, 0 moved to the tail for size. Tickets and reviewed names are always detailed; of the rest, in the stated order, the largest multiple of 4 (or all) is detailed that keeps brief.json within 250000 bytes, and the others are compact rows; only if none can be detailed are compact rows cut, to the largest multiple of 10 that fits, the rest moving to the research tail.
- This file: 13 in detail, 0 compact rows, 0 compact rows left out, 0 research-tail names not named; reviewed names in their short form: no; model-record tables printed: yes. Rule: tickets and reviewed names always in detail; then, to stay within 80000 bytes, the model-record tables are given up first, then the other names' detail (largest multiple of 2 that fits), then tail names (multiple of 50), then the reviewed names' check measurements and all but a cut reason of their reader sentences (the short form), then compact rows (multiple of 5); brief.json carries what this file leaves out.
- Research tail: 161 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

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
