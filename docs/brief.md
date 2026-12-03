# SpicyStock daily brief: measured Thu 3 Dec 2026, plans for Fri 4 Dec 2026

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate YELLOW: size multiplier 0.5; 1 published model ticket for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "No new burst tickets. Reader review incomplete."

## 1. Identity and binding

- Measured session: 2026-12-03 (open); plans are for **2026-12-04**, entry window 2026-12-04T09:30:00-05:00 to 2026-12-04T10:00:00-05:00 (America/New_York), full session closes 2026-12-04T16:00:00-05:00.
- Published 2026-12-03T23:20:39.446362+00:00 (run 47226318385, evening); rules version `a561d37097f9`.
- Canonical record `data.json`: 11,582,972 bytes, SHA-256 `f4f51a4f2ec38962cd83c739442da78e8242c2312d2f938ffac08ec560856596`.
- `picks.json`: 33,964 bytes, SHA-256 `36da54b656706fb928a3586f704a8aacde857b719a3237e0417f50e9aaa81e12`.
- This file renders `brief.json` (241,175 bytes, SHA-256 `7aa20562b3adfde10e7b0d05287dd74374a9c5f07c563fdb5de4b9c6e7cc9f6c`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/47226318385.

## 2. Service state

- Run status: **ok**; problems: none; mail delivered.
- Delivery: Published 6:20 PM ET on Thu 3 Dec, 125.7 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Fri 4 Dec, 9:30 AM ET). (slot `after_primary`, 125.7 minutes after completion).
- Next publication (`service.expected`): the next session is 2026-12-04; it completes at 2026-12-04T16:15:00-05:00; primary slot 2026-12-04T18:16:00-05:00; retry slot 2026-12-04T20:16:00-05:00; recovery limit 2026-12-07T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2026-12-04; entry window 2026-12-04T09:30:00-05:00 to 2026-12-04T10:00:00-05:00; the morning collection starts at 2026-12-04T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-12-03T23:20:39.446362+00:00; 4,735 of 4,747 intended stocks ready (acceptance `degraded`); 3,534 measured, 12 stale.
- Stale tolerance: `tolerated` (12 stale against a limit of 47). Stale: APLM, ATGL, BGM, DIT, GSIW, HBNB, KELYB, LEGO, MAYS, OPTT, PMA, RDIB.
- Seed: None of the 12 stale stocks is on the seed alone; each is in the directory this run selected from.
- Follow-up: The 2026-12-02 publication's 9 stocks without a 2026-12-02 bar, read again from this run's split-adjusted fetch: 8 now carry a 2026-12-02 bar (8 with zero volume); none of them would have been listed; 1 is not in this run's selection, so its 2026-12-02 bar is unknown. A late bar is the bar the provider served at this run's check; it never becomes a signal, plan or ticket.
- Minute bars: No plan's first day needed its minute bars tonight; minute bars are retained for 5 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-12-03T23:20:39.446362+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 2 of 2 reads accepted, verdict `complete`. Chart reader cost: 2 calls for 2 names, 2 replies; 17,328 input tokens (9,208 uncached, 4,060 written to the cache, 4,060 read from it) and 962 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 0 feasible, 2 requested of 12; selected: JAN (research_ranked), FFIV (research_rotating).
- Admission: 811 reaction candidates, 237 admitted to the trade band and the chart reads (194 by the 4% scan, 43 by the dollar scan on a range-expansion, higher-volume day); 574 came through the dollar scan alone without one and are research only. Of the 154 mechanical A-band names without a veto, 36 are admitted and 118 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `checked`): Earnings, estimated from SEC results filings for 1 ticket: 1 already reported this quarter. An estimate warns and never withholds a ticket. SEC current reports (8-K) in the 14 days before the signal or since: 1 with other items only; a material item names a kind of event and withholds nothing.
- Candidate checks (flags only) for 51 of 51 names: 1 ticket, 4 listed setups, 2 reviewed bursts, 34 discovery-admitted A+/A bursts, 10 also-quiet coils. SEC merger, tender or deal filings flagged for 8 (KTB, VIR, JAN and 5 more); earnings reported after the signal, estimated in or near the hold window, or overdue for 3 (ABM, AP, SLDE); the iex bar differs past the cross-check tolerance (a flag, no block) for 45 (DIN, KTB, MD and 42 more). Unknown, and unknown is never clear: the earnings date of 6. A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a YELLOW market: 811 reaction candidates discovered, 0 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 811 mechanical grade below the regime's admitted band. Anticipation: 1047 momentum names, 413 quiet, 14 passing the coil checks, 5 listed, 1 ticket. Listed setups stopped at: 4 ticket withheld: stop rule at the limit. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: ADP came closest at A 10.0: dollar scan alone, without a range-expansion, higher-volume day: research only, no ticket and no chart read.

## 3. Market regime

- Verdict **YELLOW** for 2026-12-03: size multiplier 0.50; grades the regime admits to a ticket: A+. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: 10-session ratio 1.08 (1825 up, 1694 down) < 2.0: not an ideal time for swing longs
- Recorded reason: up 50% in a month: 30 > the scaled hot mark of 10.9 (20 of 6,500): high bullishness, a pullback is likely
- Counts over 3,534 measured stocks (4,747 intended, 4,735 with a session bar, 1,201 under the $3.00 session close floor): up 4% 193, down 4% 127; up/down 25% in a quarter 928/791; up/down 25% in a month 120/165; up/down 50% in a month 30/17; up/down 13% in 34 days 1,538/1,105; 48.0% above the 40-day average.
- Ratios: 5-session 2.41 (961 up, 398 down, unrounded 2.4146); 10-session 1.08 (1,825 up, 1,694 down, unrounded 1.0773). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 3,534 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 127 | at or over | 380.6 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 1.08 | under | 1 | 1, not scaled | no | no | no |
| ratio_5d_red | red | ratio_5d 2.41 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | no | no | no |
| ratio_10d_yellow | yellow | ratio_10d 1.08 | under | 2 | 2, not scaled | yes | yes | no |
| up50_month_hot | yellow | up50_month 30 | over | 10.9 | 20 of 6,500 | yes | yes | no |

- GREEN needs all five rules quiet: fewer than 380.6 names down 4% today (it is 127); a 10-session ratio at or over 2 (it is 1.08: 1,825 up against 1,694 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 2.41, with 127 down against 193 up); and no more than 10.9 names up 50% in a month (it is 30).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: no (the 10-session ratio is 0.08 from the red line and -0.92 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-11-19 46/353 r10 0.75; 2026-11-20 32/734 r10 0.52; 2026-11-23 340/32 r10 0.44; 2026-11-24 259/126 r10 0.52; 2026-11-25 187/51 r10 0.50; 2026-11-27 42/5 r10 0.55; 2026-11-30 308/127 r10 0.66; 2026-12-01 246/65 r10 0.89; 2026-12-02 172/74 r10 1.03; 2026-12-03 193/127 r10 1.08.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $1,092.64 of the configured $30,000.00; 1 of 4 slots.
- Cut: DIN (anticipation, withheld): ticket withheld: at the $38.08 limit, the highest fill the ticket permits, the stop $36.38 is 4.46% away, past his 4% line; the setup stands, the ticket does not
- Cut: KTB (anticipation, withheld): ticket withheld: at the $85.28 limit, the highest fill the ticket permits, the stop $81.72 is 4.17% away, past his 4% line; the setup stands, the ticket does not
- Cut: VIR (anticipation, withheld): ticket withheld: at the $10.46 limit, the highest fill the ticket permits, the stop $9.96 is 4.78% away, past his 4% line; the setup stands, the ticket does not
- Cut: MD (anticipation, withheld): ticket withheld: at the $30.31 limit, the highest fill the ticket permits, the stop $29.09 is 4.03% away, past his 4% line; the setup stands, the ticket does not

## 5. Published model tickets (1)

Every ticket here is a MODEL ticket sized for the model account in section 4; SpicyStock places no order. Order kind `buy_stop_limit_oto`: a day buy stop-limit whose fill triggers a good-til-cancelled sell stop (one-triggers-the-other). The record's action word is a legacy word for an eligible ticket and never means a market-on-open order: the order is `order_as_written`. Where the buy stop is `equal` the last close, a broker takes a buy stop only above the current price, so the order can be entered as written only while the stock trades under its last close. Price states are the words of the morning receipt's rows[].price_checks: where a price sits against the ticket's lines, never an entry or a cancellation instruction. The dated lines are the model's own schedule.

### MDLZ · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 16 MDLZ stop-limit: stop $67.61 limit $68.29, day · OTO sell 16 MDLZ stop-loss $66.03 GTC`
- levels (record): trigger $67.61; limit $68.29; stop $66.03 (lowest low of the last 3 sessions, 3.31% under the limit); gap check above $67.79; sell-half $73.02; risk a share at the limit $2.26; model size 16 shares, $1,092.64 cost, $36.16 risk (multiplier 0.25); at full size 33 shares, $2,253.57.
- Order entry: kind `buy_stop_limit_oto`; 16 shares; last close $66.46; the buy stop is `above` the last close; an open over $67.79 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $66.46 (over $67.79) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $66.03; `below_entry_floor` over $66.03 to under $67.61; `within_published_band` from $67.61 through $68.29; `above_limit` over $68.29.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $66.46
- Sizing: sized at the $68.29 limit, the highest fill the ticket permits: 16 shares put $36.16 between that fill and the $66.03 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $66.03), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $68.29 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $68.29 later in the day: cancel it rather than let it.
- Term: The sell stop at $66.03 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-04): buy only if it trades through $67.61 (limit $68.29) in the first 30 minutes; the sell stop at $66.03 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-04): if same or next day, the price reaches $73.02 (+8% from $67.61): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-04): at the close of day 1: the stop rises to the entry day's low if that is above $66.03.
- Day 2 (2026-12-07): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-08): at the day 3 close: sell at least half at the close. If day 3 closes at or below $67.61: exit: no follow-through.
- Day 4 (2026-12-09): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-10): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: This quarter's results were filed 29 Oct 2026; the next earnings report is not estimated inside this ticket's hold window Fri 4 Dec–Thu 10 Dec (an inference from filing history, not clearance).
- SEC current reports: Recent SEC current reports: 1 (8-K) filed in the 14 days before the signal or since, items 5.02 (Departure of Directors or Certain Officers; Election of Directors; Appointment of Certain Officers; Compensatory Arrangements of Certain Officers); of those read, none is a material agreement (1.01), a bankruptcy (1.03), a completed acquisition or disposition (2.01), a delisting notice (3.01) or a change in control (5.01). SEC filings are not news coverage.

## 6. Admitted trade-band candidates (36 of 154 in the band; 811 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2026-12-04, day 2 = 2026-12-07, day 3 = 2026-12-08, day 4 = 2026-12-09, day 5 = 2026-12-10. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 123 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (12 of 36 listed: every ticket and reviewed name, then the first 10 others)

### JAN · Janus Living Inc. Class A-1 Common Stock · rank 153 · A 9.00, final B · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $35.00 (2.94% from $34.00), open $33.84, high $35.01, low $33.72; volume 3,256,875 (1.71x the prior session, 1.22x its 50-session average), dollar volume $114M; 7.0% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2** up_run=1 up_closes=1 prior_day_pct=1.04 · **L+** er=0.54 r2=0.76 leg_sessions=23 leg_gain_pct=23.6 · **Y+** breakouts_in_move=0 sessions_since_move_start=25 gain_since_move_start_pct=27.9 · **N** prior_day_pct=1.04 prior_range_pct=1.5 negative=no narrow=yes median_range_pct=3 · **C~** base_sessions=2 breakdowns=0 bursts_in_base=0 giveback=0.18 tightness=0.58 base_volume_vs_leg=0.58 base_volume_vs_avg=0.87 · **H+** close_pos=0.99 close_above_open=yes · **RE** vs_prior_5=1.09 vs_prior_10=0.7 bar_range_pct=3.7 · **VOL** volume_vs_prior=1.71 volume_vs_avg50=1.22 volume_rank_60=9 cv_required=no. Base 2026-12-01 to 2026-12-02, $33.06 to $34.52; extension: close 7.0% vs its 20-SMA, 16.4% over 20 sessions; prior breakouts worked 3 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, B 7.5 (research_ranked); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The mechanical grade is A but the base is only two sessions long, which is outside Bonde's 3–20 session requirement and recorded as a PARTIAL on C; two bars is not enough consolidation to call this a proper quiet rest before a burst. The signal bar itself is clean — closing at 99% of its range, above the open, with decent volume — and the prior 23-session leg is linear and young, but the consolidation is too shallow in time to give confidence in the setup.
  - Reader's main risk (commentary): A two-session base provides almost no evidence of supply absorption, so any broad market softness could immediately reverse the move.
  - Reader's entry note (not the ticket): Skip if the open is below the burst bar's close (~$35.00) or if the first 30 minutes show no follow-through buying above the prior session's high.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $35.04; limit $35.12; stop $33.72 (burst_low, 3.99% under the limit); day-2 line $36.40; skip if it opens under $34.30; sell-half $37.93; risk a share at the limit $1.40; model size 26 shares, $913.12 cost, $36.40 risk (multiplier 0.25); at full size 53 shares, $1,861.36.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### FFIV · F5 Inc. Common Stock · rank 450 · A 8.00, final skip · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $391.90 (18.14% from $331.72), open $356.01, high $399.48, low $355.00; volume 2,853,657 (5.66x the prior session, 3.44x its 50-session average), dollar volume $1118.3M; 22.1% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.47 · **L** er=0.34 r2=0.89 leg_sessions=37 leg_gain_pct=25.4 · **Y+** breakouts_in_move=0 sessions_since_move_start=8 gain_since_move_start_pct=28.9 · **N+** prior_day_pct=-0.47 prior_range_pct=2.2 negative=yes narrow=no median_range_pct=3.2 · **Cx** base_sessions=36 breakdowns=5 bursts_in_base=2 giveback=1.72 tightness=1.24 base_volume_vs_leg=1.88 base_volume_vs_avg=1.16 · **H** close_pos=0.83 close_above_open=yes · **RE+** vs_prior_5=2.69 vs_prior_10=2.02 bar_range_pct=11.3 · **VOL+** volume_vs_prior=5.66 volume_vs_avg50=3.44 volume_rank_60=2 cv_required=yes. Base 2026-10-13 to 2026-12-02, $299.24 to $483.30; extension: close 22.1% vs its 20-SMA, 18.9% over 20 sessions; gain of 18.14% is 15% or more: the worst cell in the only event study, a 36% win rate and -9.3% at 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, skip 4.5 (research_rotating); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The C check is a hard FAIL with five 4%-plus breakdowns inside a 36-session base, giveback of 1.72 times the leg, and tightness of 1.24 — the shaded box on the chart confirms a wide, volatile consolidation that declined from ~475 to ~300 before bouncing, which is a downtrend with a bounce rather than an orderly tight base. The burst bar itself is dominated by a large overnight gap (~7.3%) with only an 11.3% total range, and the move is already 28.9% off the move start in 8 sessions with a gain of 18.14% on the signal day — the worst cell in the event study. Massive overhead supply from prior trading between 400 and 475 sits directly above the close.
  - Reader's main risk (commentary): Five breakdowns and 1.72 giveback inside a 36-session declining base mean the consolidation is structurally unsound, and the burst bar gaps into heavy overhead supply from months of prior trading above 400.
  - Reader's entry note (not the ticket): Skip if the open is below the burst close of 391.90 or if price immediately stalls under the 400 level where months of prior overhead supply begins.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $392.29; limit $392.95; stop $377.24 (half_range, 4.00% under the limit); day-2 line $407.58; skip if it opens under $384.06; sell-half $424.39; risk a share at the limit $15.71; model size 1 shares, $392.95 cost, $15.71 risk (multiplier 0.12); at full size 2 shares, $785.90.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### CCEP · Coca-Cola Europacific Partners plc Ordinary Shares · rank 21 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $121.00 (2.15% from $118.45), open $117.83, high $121.11, low $117.40; volume 1,535,934 (1.04x the prior session, inside the near-volume band, 0.88x its 50-session average), dollar volume $185.8M; 2.9% over its 20-session average; route dollar (dollar_expansion); flags foreign.
- Checks: **2** up_run=1 up_closes=1 prior_day_pct=2.16 · **L** er=0.36 r2=0.91 leg_sessions=39 leg_gain_pct=19.6 · **Y+** breakouts_in_move=0 sessions_since_move_start=50 gain_since_move_start_pct=21.4 · **Nx** prior_day_pct=2.16 prior_range_pct=2.1 negative=no narrow=no median_range_pct=1.8 · **C** base_sessions=11 breakdowns=0 bursts_in_base=0 giveback=0.3 tightness=0.95 base_volume_vs_leg=0.97 base_volume_vs_avg=0.98 · **H+** close_pos=0.97 close_above_open=yes · **RE+** vs_prior_5=1.35 vs_prior_10=1.35 bar_range_pct=3.1 · **VOL** volume_vs_prior=1.04 volume_vs_avg50=0.88 volume_rank_60=32 cv_required=no. Base 2026-11-17 to 2026-12-02, $114.01 to $120.41; extension: close 2.9% vs its 20-SMA, 4.5% over 20 sessions.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $121.12; limit $122.29; stop $117.40 (burst_low, 4.00% under the limit); day-2 line $125.84; skip if it opens under $118.58; sell-half $131.99; risk a share at the limit $4.89; model size 7 shares, $856.03 cost, $34.23 risk (multiplier 0.25); at full size 15 shares, $1,834.35.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### NABL · N-able Inc. Common Stock · rank 29 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $5.53 (7.59% from $5.14), open $5.12, high $5.62, low $5.10; volume 5,043,542 (4.20x the prior session, 3.25x its 50-session average), dollar volume $27.9M; 11.3% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.34 · **L** er=0.3 r2=0.67 leg_sessions=50 leg_gain_pct=40.1 · **Yx** breakouts_in_move=2 sessions_since_move_start=53 gain_since_move_start_pct=44 · **N+** prior_day_pct=-1.34 prior_range_pct=3.9 negative=yes narrow=no median_range_pct=4.6 · **C+** base_sessions=3 breakdowns=0 bursts_in_base=0 giveback=0.24 tightness=0.65 base_volume_vs_leg=0.62 base_volume_vs_avg=0.78 · **H** close_pos=0.83 close_above_open=yes · **RE+** vs_prior_5=1.27 vs_prior_10=1.27 bar_range_pct=9.4 · **VOL+** volume_vs_prior=4.2 volume_vs_avg50=3.25 volume_rank_60=2 cv_required=no. Base 2026-11-30 to 2026-12-02, $5.04 to $5.44; extension: close 11.3% vs its 20-SMA, 9.1% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $5.55; limit $5.58; stop $5.36 (half_range, 3.94% under the limit); day-2 line $5.75; skip if it opens under $5.42; sell-half $6.03; risk a share at the limit $0.22; model size 170 shares, $948.60 cost, $37.40 risk (multiplier 0.25); at full size 340 shares, $1,897.20.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### PLMR · Palomar Holdings Inc. Common stock · rank 31 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $167.91 (0.38% from $167.27), open $165.20, high $168.28, low $163.28; volume 277,390 (1.11x the prior session, 0.98x its 50-session average), dollar volume $46.6M; 3.8% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2** up_run=1 up_closes=2 prior_day_pct=1.47 · **L+** er=0.46 r2=0.92 leg_sessions=42 leg_gain_pct=36.3 · **Y+** breakouts_in_move=0 sessions_since_move_start=47 gain_since_move_start_pct=36.5 · **Nx** prior_day_pct=1.47 prior_range_pct=2.7 negative=no narrow=no median_range_pct=2.7 · **C+** base_sessions=5 breakdowns=0 bursts_in_base=0 giveback=0.12 tightness=0.62 base_volume_vs_leg=0.95 base_volume_vs_avg=0.96 · **H+** close_pos=0.93 close_above_open=yes · **RE** vs_prior_5=1.11 vs_prior_10=0.55 bar_range_pct=3 · **VOL** volume_vs_prior=1.11 volume_vs_avg50=0.98 volume_rank_60=22 cv_required=no. Base 2026-11-25 to 2026-12-02, $163.42 to $169.32; extension: close 3.8% vs its 20-SMA, 16.6% over 20 sessions; prior breakouts worked 2 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $168.08; limit $170.08; stop $163.28 (burst_low, 4.00% under the limit); day-2 line $174.63; skip if it opens under $164.55; sell-half $183.16; risk a share at the limit $6.80; model size 5 shares, $850.40 cost, $34.00 risk (multiplier 0.25); at full size 11 shares, $1,870.88.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### ABM · ABM Industries Incorporated Common Stock · rank 35 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $54.74 (0.87% from $54.27), open $53.64, high $54.78, low $53.19; volume 579,769 (1.43x the prior session, 1.54x its 50-session average), dollar volume $31.7M; 0.7% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.2 · **L** er=0.29 r2=0.71 leg_sessions=47 leg_gain_pct=15.6 · **Y+** breakouts_in_move=0 sessions_since_move_start=45 gain_since_move_start_pct=13.8 · **N** prior_day_pct=-0.2 prior_range_pct=2 negative=yes narrow=no median_range_pct=1.9 · **Cx** base_sessions=18 breakdowns=0 bursts_in_base=0 giveback=0.36 tightness=0.89 base_volume_vs_leg=0.73 base_volume_vs_avg=0.91 · **H+** close_pos=0.97 close_above_open=yes · **RE** vs_prior_5=1.45 vs_prior_10=0.91 bar_range_pct=2.9 · **VOL** volume_vs_prior=1.43 volume_vs_avg50=1.54 volume_rank_60=6 cv_required=no. Base 2026-11-06 to 2026-12-02, $52.10 to $55.70; extension: close 0.7% vs its 20-SMA, 0.0% over 20 sessions.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $54.79; limit $55.40; stop $53.19 (burst_low, 3.99% under the limit); day-2 line $56.93; skip if it opens under $53.65; sell-half $59.71; risk a share at the limit $2.21; model size 16 shares, $886.40 cost, $35.36 risk (multiplier 0.25); at full size 33 shares, $1,828.20.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### ACLS · Axcelis Technologies Inc. Common Stock · rank 37 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $110.75 (5.35% from $105.13), open $107.20, high $112.09, low $105.13; volume 314,079 (1.07x the prior session, 0.80x its 50-session average), dollar volume $34.8M; 8.3% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-4.68 · **L+** er=0.6 r2=0.94 leg_sessions=16 leg_gain_pct=33.4 · **Y+** breakouts_in_move=0 sessions_since_move_start=19 gain_since_move_start_pct=23.1 · **N+** prior_day_pct=-4.68 prior_range_pct=4.1 negative=yes narrow=no median_range_pct=5.5 · **Cx** base_sessions=39 breakdowns=10 bursts_in_base=6 giveback=1.57 tightness=1.12 base_volume_vs_leg=1.07 base_volume_vs_avg=1.02 · **H** close_pos=0.81 close_above_open=yes · **REx** vs_prior_5=0.7 vs_prior_10=0.7 bar_range_pct=6.3 · **VOLx** volume_vs_prior=1.07 volume_vs_avg50=0.8 volume_rank_60=35 cv_required=yes. Base 2026-10-08 to 2026-12-02, $82.03 to $139.05; extension: close 8.3% vs its 20-SMA, 20.2% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $110.86; limit $113.13; stop $108.61 (half_range, 4.00% under the limit); day-2 line $115.18; skip if it opens under $108.53; sell-half $120.81; risk a share at the limit $4.52; model size 8 shares, $905.04 cost, $36.16 risk (multiplier 0.25); at full size 16 shares, $1,810.08.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### AP · Ampco-Pittsburgh Corporation Common Stock · rank 46 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $7.34 (11.72% from $6.57), open $6.63, high $7.48, low $6.63; volume 182,638 (1.57x the prior session, 1.58x its 50-session average), dollar volume $1.3M; 12.0% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.38 · **L** er=0.36 r2=0.73 leg_sessions=21 leg_gain_pct=19.9 · **Y** breakouts_in_move=1 sessions_since_move_start=6 gain_since_move_start_pct=25.3 · **N+** prior_day_pct=-2.38 prior_range_pct=6.5 negative=yes narrow=no median_range_pct=8 · **Cx** base_sessions=35 breakdowns=9 bursts_in_base=9 giveback=2.24 tightness=1.53 base_volume_vs_leg=1.45 base_volume_vs_avg=1.09 · **H** close_pos=0.84 close_above_open=yes · **RE** vs_prior_5=1.15 vs_prior_10=0.66 bar_range_pct=11.6 · **VOL** volume_vs_prior=1.57 volume_vs_avg50=1.58 volume_rank_60=5 cv_required=yes. Base 2026-10-14 to 2026-12-02, $5.54 to $9.43; extension: close 12.0% vs its 20-SMA, 6.2% over 20 sessions; prior breakouts worked 2 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $7.36; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $7.63; skip if it opens under $7.19.
- Plan rule refusal: ticket withheld: no limit above the $7.36 buy stop keeps a stop inside his 4% line — the burst day's low $6.63 caps the limit at $6.90, at or under that buy stop; the bar's midpoint $7.05 caps the limit at $7.34, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### APAM · Artisan Partners Asset Management Inc. Class A Common Stock · rank 47 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $36.07 (2.38% from $35.23), open $34.76, high $36.08, low $34.48; volume 630,585 (1.17x the prior session, 0.53x its 50-session average), dollar volume $22.7M; -1.2% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.65 · **L+** er=0.62 r2=0.87 leg_sessions=18 leg_gain_pct=27.3 · **Y** breakouts_in_move=1 sessions_since_move_start=36 gain_since_move_start_pct=15.4 · **N+** prior_day_pct=-0.65 prior_range_pct=1.9 negative=yes narrow=yes median_range_pct=3.3 · **Cx** base_sessions=18 breakdowns=2 bursts_in_base=0 giveback=0.77 tightness=1.22 base_volume_vs_leg=0.79 base_volume_vs_avg=0.85 · **H+** close_pos=0.99 close_above_open=yes · **RE** vs_prior_5=1.33 vs_prior_10=0.77 bar_range_pct=4.4 · **VOL** volume_vs_prior=1.17 volume_vs_avg50=0.53 volume_rank_60=52 cv_required=no. Base 2026-11-06 to 2026-12-02, $33.13 to $40.93; extension: close -1.2% vs its 20-SMA, -10.9% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $36.11; limit $36.75; stop $35.28 (half_range, 4.00% under the limit); day-2 line $37.51; skip if it opens under $35.35; sell-half $39.34; risk a share at the limit $1.47; model size 25 shares, $918.75 cost, $36.75 risk (multiplier 0.25); at full size 51 shares, $1,874.25.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### ARKO · ARKO Corp. Common Stock · rank 49 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.50 (5.42% from $3.32), open $3.28, high $3.52, low $3.23; volume 838,709 (1.25x the prior session, 1.20x its 50-session average), dollar volume $2.9M; -5.1% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.35 · **L+** er=0.59 r2=0.86 leg_sessions=11 leg_gain_pct=14.9 · **Y** breakouts_in_move=1 sessions_since_move_start=8 gain_since_move_start_pct=9 · **N+** prior_day_pct=-2.35 prior_range_pct=5.4 negative=yes narrow=no median_range_pct=5.5 · **Cx** base_sessions=14 breakdowns=3 bursts_in_base=2 giveback=1.66 tightness=1.59 base_volume_vs_leg=0.8 base_volume_vs_avg=1.09 · **H+** close_pos=0.93 close_above_open=yes · **RE** vs_prior_5=1.12 vs_prior_10=0.49 bar_range_pct=8.3 · **VOL** volume_vs_prior=1.25 volume_vs_avg50=1.2 volume_rank_60=20 cv_required=no. Base 2026-11-12 to 2026-12-02, $3.11 to $4.34; extension: close -5.1% vs its 20-SMA, -13.4% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 1 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.52; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $3.64; skip if it opens under $3.43.
- Plan rule refusal: ticket withheld: no limit above the $3.52 buy stop keeps a stop inside his 4% line — the burst day's low $3.23 caps the limit at $3.36, at or under that buy stop; the bar's midpoint $3.38 caps the limit at $3.52, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### AX · Axos Financial Inc. Common Stock · rank 52 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $84.54 (-1.23% from $85.59), open $83.25, high $84.81, low $81.32; volume 484,630 (1.53x the prior session, 1.48x its 50-session average), dollar volume $41M; -4.7% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.67 · **L** er=0.21 r2=0.74 leg_sessions=28 leg_gain_pct=7.2 · **Y+** breakouts_in_move=0 sessions_since_move_start=8 gain_since_move_start_pct=0.1 · **N+** prior_day_pct=-0.67 prior_range_pct=2 negative=yes narrow=no median_range_pct=2.3 · **Cx** base_sessions=18 breakdowns=0 bursts_in_base=0 giveback=0.99 tightness=0.99 base_volume_vs_leg=0.76 base_volume_vs_avg=0.85 · **H+** close_pos=0.92 close_above_open=yes · **RE** vs_prior_5=1.71 vs_prior_10=0.89 bar_range_pct=4.1 · **VOL** volume_vs_prior=1.53 volume_vs_avg50=1.48 volume_rank_60=5 cv_required=no. Base 2026-11-06 to 2026-12-02, $84.12 to $98.00; extension: close -4.7% vs its 20-SMA, -10.6% over 20 sessions; prior breakouts worked 0 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $84.62; limit $84.70; stop $81.32 (burst_low, 3.99% under the limit); day-2 line $87.92; skip if it opens under $82.85; sell-half $91.48; risk a share at the limit $3.38; model size 11 shares, $931.70 cost, $37.18 risk (multiplier 0.25); at full size 22 shares, $1,863.40.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### BANF · BancFirst Corporation Common Stock · rank 53 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $117.44 (-0.29% from $117.78), open $115.00, high $117.68, low $113.26; volume 338,594 (1.87x the prior session, 1.98x its 50-session average), dollar volume $39.8M; -1.2% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.02 · **L+** er=0.41 r2=0.94 leg_sessions=42 leg_gain_pct=15.7 · **Y+** breakouts_in_move=0 sessions_since_move_start=45 gain_since_move_start_pct=11.6 · **N** prior_day_pct=-2.02 prior_range_pct=3.1 negative=yes narrow=no median_range_pct=2 · **Cx** base_sessions=3 breakdowns=0 bursts_in_base=0 giveback=0.31 tightness=1.19 base_volume_vs_leg=1.39 base_volume_vs_avg=1.36 · **H+** close_pos=0.95 close_above_open=yes · **RE+** vs_prior_5=1.23 vs_prior_10=1.23 bar_range_pct=3.8 · **VOL** volume_vs_prior=1.87 volume_vs_avg50=1.98 volume_rank_60=4 cv_required=no. Base 2026-11-30 to 2026-12-02, $117.50 to $123.50; extension: close -1.2% vs its 20-SMA, 2.1% over 20 sessions.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $117.56; limit $117.97; stop $113.26 (burst_low, 3.99% under the limit); day-2 line $122.14; skip if it opens under $115.09; sell-half $127.41; risk a share at the limit $4.71; model size 7 shares, $825.79 cost, $32.97 risk (multiplier 0.25); at full size 15 shares, $1,769.55.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### 6b. Compact rows (24 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. Every row stopped at stage `grade` (mechanical grade below the regime's admitted band) unless its ticker carries another in brackets. 

| ticker | gain % | vol x | $ vol M | ext % | grade | checks | trigger | limit | stop | sell-half | risk/sh | shares |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BANR | -0.47 | 1.13 | 25.2 | -1.5 | A 8 | 2+ L+ Y+ N+ Cx H+ RE VOL | 68.13 | 68.97 | 66.22L | 74.24 | 2.75 | 13/27 |
| BETA | 5.28 | 1.16 | 34.2 | -9.2 | A 8 | 2+ L+ Y N+ Cx H+ REx VOL | 19.17 | 19.29 | 18.52M | 20.83 | 0.77 | 48/97 |
| BJRI | 3.49 | 1.05* | 24.3 | 9.4 | A 8 | 2+ L+ Y N+ Cx H+ RE VOL | 64.74 | 65.36 | 62.75M | 70.56 | 2.61 | 14/28 |
| CPS | 4.2 | 1.45 | 8.2 | -0.3 | A 8 | 2+ L Y+ N+ Cx H RE+ VOL | 18.37 | 18.6 | 17.86M | 20.01 | 0.74 | 50/101 |
| ECOR | 6.58 | 1.01* | 0.8 | -3.7 | A 8 | 2+ L Y N Cx H RE VOLx | 5.53 | withheld | n/a | n/a | n/a | n/a |
| ENTG | 11.13 | 1.92 | 731.7 | 20.5 | A 8 | 2+ L+ Y N+ Cx H+ REx VOLx | 170.95 | withheld | n/a | n/a | n/a | n/a |
| FLUT | 5.12 | 1.53 | 185.9 | -5 | A 8 | 2+ L Y N+ Cx H+ REx VOL | 71.13 | 72 | 69.12M | 77.51 | 2.88 | 13/26 |
| FMBH | -1.21 | 1.8 | 10 | -4.8 | A 8 | 2+ L Y+ N+ Cx H+ RE+ VOL | 47.27 | 47.83 | 45.92M | 51.51 | 1.91 | 19/39 |
| GIB | 1.13 | 1.49 | 41 | 2.9 | A 8 | 2 L+ Y N Cx H RE+ VOL | 84.37 | 85.38 | 81.97L | 91.94 | 3.41 | 10/21 |
| GT | 4.76 | 1.25 | 71.6 | -12.6 | A 8 | 2+ L Y+ N Cx H+ RE+ VOL+ | 3.33 | withheld | n/a | n/a | n/a | n/a |
| HRB | 4.82 | 1.54 | 144.3 | -3.5 | A 8 | 2+ L+ Y N Cx H+ RE+ VOL+ | 46.77 | 46.92 | 45.05M | 50.67 | 1.87 | 20/40 |
| JXN | -1.64 | 1.47 | 73 | -2.4 | A 8 | 2+ L Y+ N+ Cx H RE VOL | 130.19 | 132.21 | 126.93L | 141.87 | 5.28 | 7/14 |
| LINC | 4.19 | 1.12 | 29 | 11.4 | A 8 | 2+ L+ Y N+ Cx H+ REx VOL | 24.63 | 24.95 | 23.96M | 26.85 | 0.99 | 37/75 |
| MNRO | 9.97 | 1.17 | 12.6 | -20 | A 8 | 2+ L Y+ N Cx H+ RE VOL | 7.52 | withheld | n/a | n/a | n/a | n/a |
| MPWR | 6.31 | 1.39 | 1088.5 | 10.8 | A 8 | 2+ L+ Y N+ Cx H+ REx VOL | 1459.55 | 1478.75 | 1419.6M | 1590.48 | 59.15 | 0/1 |
| RJF | 0.59 | 1.11 | 187.4 | -0.9 | A 8 | 2+ L Y N Cx H+ RE+ VOL | 162.26 | 165.33 | 158.72M | 176.82 | 6.61 | 5/11 |
| ROAD | 4.01 | 1.18 | 38.1 | 2.2 | A 8 | 2+ L+ Y+ N+ Cx H REx VOL | 78.7 | 80.53 | 77.31M | 85.76 | 3.22 | 11/23 |
| ROOT | 3.45 | 1.09 | 7 | 1.1 | A 8 | 2+ L+ Y N+ Cx H+ RE VOL | 42.94 | 43.39 | 41.66M | 46.8 | 1.73 | 21/43 |
| SLDE | 4 | 1.74 | 38 | -3.4 | A 8 | 2+ L Y N Cx H+ RE+ VOLx | 24.72 | 25.02 | 24.02M | 26.95 | 1 | 37/75 |
| SNDK | 12.27 | 1.26 | 15181.4 | 4 | A 8 | 2+ L Y+ N+ Cx H REx VOL+ | 101.22 | 102.38 | 98.29M | 110.3 | 4.09 | 9/18 |
| STM | 5.78 | 1.57 | 460 | 3.8 | A 8 | 2+ L+ Y+ N+ Cx H+ REx VOLx | 44.86 | 45.76 | 43.93M | 48.89 | 1.83 | 20/40 |
| TOST | 1.57 | 1.18 | 391 | 4.5 | A 8 | 2+ L+ Y N+ Cx H+ RE VOL | 35.67 | 35.82 | 34.39M | 38.69 | 1.43 | 26/52 |
| TSSI | 7.94 | 2.39 | 8.2 | -3.8 | A 8 | 2+ L Y+ N+ Cx H+ REx VOL | 5.46 | withheld | n/a | n/a | n/a | n/a |
| VRTS | 2.53 | 1.15 | 13.2 | -3.8 | A 8 | 2+ L Y+ N+ Cx H+ RE VOL | 111.95 | 113.88 | 109.33M | 122 | 4.55 | 8/16 |

## 7. Research tail (775 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (118): ADP, AWK, BDX, BYD, CHD, DPZ, EXR, MZTI, PG, ROP, STZ, WEC, WTW, LIN, MRSH, WELL, AHR, ALLE, CAH, CASY, CLX, FSV, HD, IBP, IPAR, MCD, MTD, PFGC, PSA, VLTO, WD, ACIW, ADI, ADUS, AII, ALL, ALV, AMP, AMRZ, AN, APOG, ARMK, ATO, BG, BROS, BWA, CCB, CHDN, CI, CNK, CNS, CPK, CRUS, DEO, DORM, DRI, ECL, ED, EMN, EPR, ESS, GL, GM, GOLF, HCA, HLNE, IOSP, IP, ITW, JEF, KFY, KKR, KNF, KO, LAD, LOPE, LPLA, LTC, MA, MAIN, MBIN, MC, MCRI, MHO, MKC, NHI, NOC, NUE, OHI, ON, OSK, PAYX, PB, PEN, PFG, PHIN, PNW, Q, RACE, RPM, SCL, SF, SKYW, SMP, SNA, SPB, SPG, TJX, TNC, TPL, TROW, UMBF, VTR, W, WMS, WST, WWD, YETI
- mechanical grade B, below the trade band (188): COST, AON, BMI, CDW, CHKP, CSL, IDXX, PNR, RGA, TGLS, USFD, ADBE, AIZ, AMAT, AVY, CB, CEVA, CHRW, CTAS, CVSA, DE, DKNG, EHC, FMX, GEHC, GMED, GRMN, HPE, HUBB, HZN, IMKTA, INOD, KLAC, LAMR, LEA, LEU, LHX, MGRC, NTNX, PBF, PKG, SMTC, SSD, UAL, VECO, ZM, AJG, CHH, CHTR, MCK, PRCT, TYL, EIX, LOW, TDC, ABG, AGL, AIT, ALSN, AMD, AOS, APG, ARDT, ARW, AXON, AYI, AZO, BAH, BDSX, BLDR, BLK, BOOT, BRBR, BURL, CACI, CASH, CDRE, CE, CHSN, CM, CMG, COR, CPAY, CRH, CSCO, CSW, CTS, CVLG, CVS, DAL, DD, DG, DHR, DINO, EFOR, EMR, ENSG, ETR, EVR, EXEL, EXP, FERG, FHI, FND, FPS, FSLR, GCO, GD, GRDN, GS, GSHD, HALO, HII, HRI, HTO, IBM, ICFI, INTT, IT, ITRI, JJSF, JLL, KLIC, KMB, KRMN, LFST, LII, LPX, LTH, LUV, MELI, MHK, MLM, MPC, MSGR, MSI, MU, NKE, NTAP, NVMI, NYT, OC, ODFL, ONON, ORCL, PAVS, PAYC, PCAR, PH, PJT, PM, PMCB, PODD, POWI, PRGS, PRK, PS, PVH, RGR, RMBS, RSI, RY, SAM, SCI, SGHC, SHAK, SJM, SPGI, STEP, SYF, SYK, TEL, THC, TKR, TPG, TPR, TRV, UFPI, UHAL, USLM, VIK, VMET, WAB, WFC, WSM, XYL, ZBH, ZTS
- mechanical grade C, below the trade band (108): TW, ACCV, BBIO, BIIB, BKR, BRSP, REGN, AEO, APD, BJ, CMCL, CNXN, CVLT, CXT, GWRE, KPLT, KR, LASR, PHM, PLUS, RYZ, TXN, VIRT, VMC, WMK, FCN, PCOR, ACHC, ACN, AEIS, ARES, ATMU, BBTX, BMO, BTG, BX, CALM, CCTG, CDNS, CG, COAG, COCO, CRWD, DFIN, DLTR, DNUT, EQIX, ERIE, ETSY, FDS, FIP, FN, GHM, GNRC, GPN, HEI, HLI, HON, HSY, HURN, ILMN, IQV, ISRG, J, KLRA, LDOS, LIVN, LMT, LTGO, MAAS, MAS, MCO, MDWD, MMS, NET, NFE, NOA, NTCT, NTSK, OKTA, PACS, PCTY, POOL, QLYS, RBRK, RCL, RHI, RHLD, RMIX, RRX, RUSHA, SBC, SNPS, SRE, TENB, TLS, TPB, TRNS, TXRH, UNH, UTHR, VEEV, VITL, VVX, VYLR, WDFC, WS, WSO
- quality veto: up_days (97): ORA, DAC, DNLI, FDX, GWW, LLYVA, NEXN, CBOE, CELC, AER, BAM, BRVE, CHYM, CLMT, CRS, CWEN, DASH, ENS, GXO, HXL, ITRN, ITT, LIFE, MATX, P, RBC, RL, SOLS, SU, SUNB, TDG, URI, TFII, ARDX, GATX, HOOD, KEX, TDY, ALGM, ALLT, ATI, BN, CR, CVEO, DELL, FDXF, FLS, FTAI, FTNT, GEV, HQ, LITE, LOAR, LPTH, MKSI, MOBI, MRVL, MSCI, MYRG, NOVT, OWL, PSX, RAL, SKYA, SMMT, STI, TSLA, UPS, VICR, VLO, WLDN, WVE, C, QS, AIR, QUIK, SCTX, ANT, AVAV, CIFR, AAON, ADTN, LSCC, MRCY, PSN, R, TAC, TRXB, VSEC, ITG, QNT, CBRS, QBTS, SLS, GOVX, HWM, XNDU
- quality veto: not_linear (162): SAIL, COKE, AAMI, AGCO, ALG, APO, APTV, BHF, BRUN, CRM, DAN, ERO, FR, FUL, GOLD, GOOGL, GPC, HCI, HLIO, HONA, HUBG, IMAX, IRDM, JBHT, KOPN, KREF, LECO, LNN, LSTR, MCHP, MGA, MLI, MTB, MTCH, NBIS, PDFS, QCOM, QCRH, RDDT, RRR, SEIC, SWKS, USNA, V, VATE, VGNT, AWI, AMKR, BBNX, BNS, DGII, FORM, FSLY, GOOG, GPOR, HLIT, IDCC, INTC, JPM, LRCX, MAIR, MEC, NDSN, NVDA, OTTR, ROK, SPXC, STLD, TER, TEX, EPAM, MANH, AEHR, ALHC, ANDE, ASPE, ASTH, AXTI, BIO, BIRK, CAMT, CARR, CAT, CELH, CHEF, CMI, CNC, COHR, CTSH, DK, DVA, ELV, EXPE, FRHC, GLW, GSIT, IEX, IONS, IPGP, JAZZ, LFUS, LMAT, MH, MOD, MS, MXL, NHC, NVTS, NXPI, OSCR, PIPR, RDNT, RGEN, RMD, ROG, ROST, SAIQ, SFM, SGI, SHW, SITM, SNX, SRPT, STX, SUI, TSEM, UHS, UNFI, WYY, TYRA, ALNY, DECK, DKS, MTSI, RDWR, ALAB, ARMP, BDC, CHRN, DIOD, ENVA, EZGO, FCFS, IBKR, LINK, MOH, NEWP, NUTX, NXDT, ONTO, PCVX, SANM, SILC, SXT, BBY, AEYE, ARQQ, KRSA, MDGL, PANW, SHOP, SRZN
- quality veto: up_days, not_linear (45): WTS, OSIS, TKO, AEVA, ARCB, CAVA, ELF, JCI, MP, PI, QUBT, SAIA, VCTR, VMI, WYFI, XPO, BWXT, CORT, FEIM, OXLC, PARR, AMG, ARXS, BEAM, BLZE, CEG, COHU, CRWV, CXW, EME, EROC, FLR, INFQ, IONQ, RGTI, RKLB, TEM, TLN, WCC, WQEY, UMAC, AVEX, ICLR, LAES, TATT
- mechanical grade skip, below the trade band (57): CBT, DUOL, ESE, NUVB, RNAC, SGLY, SNEX, WDC, YSS, AOUT, CLMB, CROX, DCI, EXPD, NPK, NTHI, QSR, SITE, WEX, ADRX, STT, XRN, ACRS, CARL, FRPT, INTU, KRYS, LULU, MTN, NSC, NSIT, SA, SAIC, SEZL, SN, TGT, UIS, ULS, VC, WING, ZS, AGLT, AKAM, ALB, EAT, IAM, KWR, LAR, QXL, LYCA, SMX, STN, TREO, TTEC, GIXI, EDBL, PSQL

## 8. Setting up (anticipation): 5 listed, 10 also quiet

Of 1,047 momentum names, 413 quiet, 14 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### DIN · Dine Brands Global Inc. Common Stock · listed 1 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $36.98 (-0.16% today); setups TI65; compress 0.50, tight days 6, quiet days 7, volume ratio 0.55, ADR 3.9%, extension 1.00; box $35.19 to $37.66 over 9 sessions (2026-11-20 to 2026-12-03).
- research levels (record; no order is offered at them): trigger $37.70; limit $38.08; stop $36.38 (lowest low of the last 3 sessions, 4.46% under the limit); gap check above $37.72; sell-half $40.72; risk a share at the limit $1.70; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $38.08 limit, the highest fill the ticket permits, the stop $36.38 is 4.46% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $36.98
- Event registry: not_in_registry.

### KTB · Kontoor Brands Inc. Common Stock · listed 2 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $82.96 (0.07% today); setups TI65; compress 0.74, tight days 4, quiet days 6, volume ratio 0.74, ADR 4.5%, extension 1.02; box $78.73 to $84.36 over 10 sessions (2026-11-19 to 2026-12-03).
- research levels (record; no order is offered at them): trigger $84.44; limit $85.28; stop $81.72 (lowest low of the last 3 sessions, 4.17% under the limit); gap check above $84.62; sell-half $91.20; risk a share at the limit $3.56; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $85.28 limit, the highest fill the ticket permits, the stop $81.72 is 4.17% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $82.96
- Event registry: not_in_registry.

### VIR · Vir Biotechnology Inc. Common Stock · listed 3 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $10.21 (0.20% today); setups DT; compress 0.70, tight days 5, quiet days 5, volume ratio 0.77, ADR 6.1%, extension 0.98; box $9.22 to $10.34 over 6 sessions (2026-11-25 to 2026-12-03).
- research levels (record; no order is offered at them): trigger $10.36; limit $10.46; stop $9.96 (lowest low of the last 3 sessions, 4.78% under the limit); gap check above $10.41; sell-half $11.19; risk a share at the limit $0.50; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $10.46 limit, the highest fill the ticket permits, the stop $9.96 is 4.78% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $10.21
- Event registry: not_in_registry.

### MD · Pediatrix Medical Group Inc. Common Stock · listed 4 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $29.94 (0.44% today); setups TI65; compress 0.74, tight days 4, quiet days 6, volume ratio 0.79, ADR 2.9%, extension 0.97; box $29.09 to $29.98 over 3 sessions (2026-12-01 to 2026-12-03).
- research levels (record; no order is offered at them): trigger $30.01; limit $30.31; stop $29.09 (lowest low of the last 3 sessions, 4.03% under the limit); gap check above $30.54; sell-half $32.41; risk a share at the limit $1.22; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $30.31 limit, the highest fill the ticket permits, the stop $29.09 is 4.03% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $29.94
- Event registry: not_in_registry.

### MDLZ · Mondelez International Inc. Class A Common Stock · listed 5 · TICKET (order and schedule in section 5)

- Measured: close $66.46 (-0.75% today); setups TI65; compress 0.74, tight days 3, quiet days 6, volume ratio 0.85, ADR 1.9%, extension 1.00; box $66.03 to $67.54 over 4 sessions (2026-11-30 to 2026-12-03).
- Its order, levels, event state and earnings warning are in section 5.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| BWIN | DT | 32.25 | 0.40 | 3 | 0.44 | 32.43 | 32.16 | 0.8 | outside the top 5 |
| PSX | DT | 251.23 | 0.68 | 4 | 0.97 | 256.16 | 248.23 | 3.2 | outside the top 5 |
| CVE | DT | 28.42 | 0.72 | 3 | 0.64 | 29.15 | 28.17 | 3.5 | outside the top 5 |
| BC | TI65 | 73.40 | 0.73 | 5 | 0.90 | 75.67 | 72.66 | 4.1 | stop wider than 4% |
| TWLO | DT | 192.28 | 0.65 | 5 | 0.49 | 195.94 | 186.50 | 5.1 | stop wider than 4% |
| TMDX | TI65 | 95.77 | 0.75 | 5 | 0.68 | 99.10 | 92.29 | 7.4 | stop wider than 4% |
| PCG | TI65 | 14.64 | 0.59 | 3 | 0.94 | 14.76 | 14.16 | 4.2 | stop wider than 4% |
| DINO | DT | 91.39 | 0.65 | 5 | 0.88 | 93.44 | 89.80 | 4.1 | stop wider than 4% |
| DK | DT | 56.03 | 0.69 | 6 | 0.85 | 57.06 | 54.67 | 4.4 | stop wider than 4% |
| ENOV | TI65 | 27.21 | 0.76 | 4 | 0.65 | 28.02 | 26.34 | 6.4 | failed compress |

## 9. Open model plans (3)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.

- **ICE** (anticipation, picked 2026-12-02, yellow): status `not_filled`, day 1; trigger $181.74, limit $183.56, stop $177.07; 5 shares (5 remaining); last close $176.66 on 2026-12-03. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-03): never reached the $181.74 trigger (high $178.03): the day order expired. Nothing to hold."
- **SIGI** (anticipation, picked 2026-12-02, yellow): status `not_filled`, day 1; trigger $105.88, limit $106.94, stop $102.86; 9 shares (9 remaining); last close $102.37 on 2026-12-03. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-03): never reached the $105.88 trigger (high $103.50): the day order expired. Nothing to hold."
- **SYNA** (anticipation, picked 2026-12-02, yellow): status `not_filled`, day 1; trigger $118.11, limit $119.29, stop $115.95; 11 shares (11 remaining); last close $116.00 on 2026-12-03. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-03): never reached the $118.11 trigger (high $116.89): the day order expired. Nothing to hold."

## 10. Model record

- Scorecard: 26 plans in 60 sessions (2026-09-09 to 2026-12-03): 5 settled (2 wins, 3 losses, 0 even), 0 open, 1 pending, 1 uncertain, 15 not filled, 4 unmeasured; sum of R 0.43.
- Readable as a rate: **no** (needs 20 settled); win rate n/a, average R n/a, median R n/a. These are model plans walked on bars, not trades, and no edge is established.
- How it is counted: from bars alone, a model and not a brokerage record: a daily bar books a fill only at the next open at or over the trigger and at or under the limit; a day that reaches the trigger after the open is read again from that session's retained minute bars, which book a fill in the first 30 minutes at the trigger (or the crossing minute's open over it), none after it, and leave a crossing minute that cannot order the fill against the limit or the stop uncertain; without those minutes such a day, whether or not its low also reached the stop, and an open past the limit or under the skip line that could still have filled are uncertain, counted here and in no rate; a fill at the open whose day then reaches the stop is booked at exactly the stop; the published stop is one R on the whole position, every sale weighted by the whole shares it sold; with complete bars, settled by day 5
- The model record counts 26 tickets issued from 2026-10-08 through 2026-12-03: 21 distinct setups, and 5 tickets that issued a setup again on a later night.
- By ticket: 5 settled, 1 awaiting first session, 1 uncertain, 15 not filled, 4 missing or stale bars. By setup: 5 settled, 1 awaiting first session, 1 uncertain, 11 not filled, 3 missing or stale bars.
- Issued more than once: OGN anticipation 2 times (2026-10-27 to 2026-10-28); MFIC anticipation 4 times (2026-11-09 to 2026-11-13); UTZ anticipation 2 times (2026-11-10 to 2026-11-11). No ticket that was later issued again has a fill known, so re-issues raise the ticket counts and add nothing to the sum of R.
- The 5 settled tickets sum to +0.43R (2 wins, 3 losses, 0 breakeven). Below 20 settled tickets the record prints no rate.
- The tickets were sized against 3 model accounts: $10,000 at 0.5% risk (2 tickets, 1 settled, +0.41R, +$2.24 in model dollars); $2,000 at 0.5% risk (8 tickets, 1 settled, +3.02R, +$5.25 in model dollars); $30,000 at 0.5% risk (16 tickets, 3 settled, -3.00R, -$90.63 in model dollars).
- A sum of R is not a sum of dollars: R counts each ticket as one unit whatever its size. The settled tickets sum to +0.43R and to -$83.14 in model dollars.
- 3 settled tickets ended on a stop. As the model books them, a stop first reached inside a session at exactly the stop price, the sum is -3.00R (-$90.63). With the same exits at the stop day's close it is -4.66R (-$140.78): what holding to the close would have been, not a fill estimate. At the stop day's low, a worst-case bound, it is -5.78R (-$174.64).
- Under those readings the settled sum is +0.43R as booked, -1.23R at the closes and -2.35R at the lows.
- VIK 2026-11-04: the retained minute bars first reach the stop at 09:58 ET, in a minute that opened at $88.26 with a low of $88.09; at that low the ticket reads -1.03R.
- 2 settled tickets held 1 share and sold it whole at the half-sale step, because 1 share cannot be halved: SN +0.41R, EXEL +3.02R. Walked over the same bars at 2 shares: SN +0.22R, EXEL +2.62R. With those readings the settled sum is -0.16R.
- 1 ticket is uncertain: the bars cannot say whether it filled, and it is in no sum. MCS 2026-10-28 reads -0.91R if filled at its $28.75 limit and -0.88R if filled at its $28.47 trigger. These are bounds, not results.
- 3 counted tickets were withdrawn by a later run of their own session and stay in the record and in these counts: MG 2026-10-08, SN 2026-10-08 (settled, +0.41R), ZIM 2026-10-09.
- Model-record block (version 1): 26 tickets; settled 5, open 0, pending 1, uncertain 1, not_filled 15, unmeasured 4, unreadable 0, unscored 0; sum of R 0.43. Computed by the evening run from that run's fetched bars; its ticket count, bucket counts and sum of R are held to the record's scorecard, the rest is carried as computed.
- Model record, definitions: A ticket is one night's order for one stock. The scorecard counts every retained ticket once.
- Model record, definitions: A setup is a chain of tickets of one ticker and kind: a ticket continues the chain when it was issued within 5 sessions after the ticket before it and that one has no fill known (not filled, awaiting its first session, or without bars). A setup's bucket is its last ticket's.
- Model record, definitions: An era is the tickets sized against one model account (equity and risk percent).
- Model record, definitions: R is a settled ticket's model result over its risk at the model entry (the entry less the published stop, on the whole position), every sale weighted by the whole shares it sold. It counts each ticket as one unit whatever its size.
- Model record, definitions: Model dollars are a settled ticket's sale prices less its model entry, times the shares sold.
- Model record, limits: A model from bars alone, not a brokerage record: no fees, spread, slippage, tax or real execution is measured, and nothing here knows what anyone holds.
- Model record, limits: Minute bars are retained only for a first day the daily bar could not place, so a stop day usually has its daily bar alone and its range stays between that day's low and the stop.
- Model record, limits: A ticket's account is the publishing record's own, the previous brief's for the same evidence id, or the seed read off the publications in git; an account none of them gives is not guessed.
- Model-record tables: not printed here, to keep this file within its bound; brief.json carries every one.
- Pick ledger (picks.json): 26 picks over 21 distinct tickers; repeated: MFIC x4, OGN x2, UTZ x2; by kind anticipation 23, burst 3; by regime at the pick yellow 26; picks in the scorecard window 26 against 26 plans counted. A pick is one published model ticket; the same stock listed on several nights is several picks, and each counts as its own plan in the scorecard. Picks made under different archived accounts are sized differently; a pick carries its shares, not the account it was sized for.

| picked | ticker | kind | regime | shares | trigger | limit | stop |
|---|---|---|---|---|---|---|---|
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

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-11-25, 8 days before the measured session 2026-12-03. 1 of 6 unresolved entries are past their review date: ZIM 1 days. Each stays blocked for a SpicyStock ticket; this record does not establish its current status. 1 of the 826 listed rows (811 bursts, 5 setting up, 10 also quiet) are in the registry: BWIN (also quiet, known_event, not flagged on its row in the record). A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 823 listed names, an earnings date was read for 45 and SEC filings for 51 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2026-12-17); PRTH (cash_acquisition, announced 2026-09-21, review due 2026-12-17); ARX (cash_acquisition, announced 2026-08-13, review due 2026-12-17); BWIN (cash_acquisition, announced 2026-09-14, review due 2026-12-17); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2026-12-02); CCC (cash_acquisition, announced 2026-10-15, review due 2026-12-17).
- Listed and in the registry: **BWIN** (also quiet, `known_event`, not flagged on its row in the record): Known cash-acquisition event: Baldwin announced an acquisition by affiliates of Sequence Holdings and the Dell Family Office for $32.50 per share in cash, expected at announcement to close in the first quarter of 2027. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket. Source: Baldwin to be acquired by Sequence Holdings and Dell Family Office (2026-09-14) https://www.sec.gov/Archives/edgar/data/1781755/000095010326013874/dp253297_ex9901.htm.
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `checked`; 1 ticket rows; 772 of 823 listed names had nothing read (an earnings date read for 45, SEC filings for 51).
- Not checked by SpicyStock: company news and press releases, announced earnings dates, offerings and shelf takedowns, FDA and trial dates, halts outside the morning check, delisting notices beyond 8-K item 3.01 on the names checked, index changes, lockup expiries, ex-dividend dates.

## 12. Rules

- Rules digest `a561d37097f9`; without the universe membership identity `68b9425552cc` (membership identity `1837b2b75ac2df20`): the record's digest nests the universe membership identity, so it moves on any night the selection's membership moves; `digest_without_membership` is the same digest with that identity removed, and moves only when an archived rule changes.
- pipeline: trade_grades ["A+", "A"], yellow_grades ["A+"], max_reads 12, reader_policy "accepted_required_v1", reader_refusal_fraction 0.25, reader_refusal_min 1, stale_tolerance_fraction 0.01, stale_sessions_max 5, min_coverage_fraction 0.5
- plan: entry_below_pct 2.0, entry_above_pct 4.0, skip_gap_pct 8.0, entry_window_minutes 30, assumed_slippage_pct 1.0, limit_rule "stop_constrained", sizing_basis "order_limit", max_stop_pct 4.0, ideal_stop_pct 2.0, stop_risk_multiplier 0.5, gain_ceiling_pct 15.0, extension_hazard_pct 20.0, hazard_multiplier 0.5, sell_half_pct 8.0, abnormal_day_pct 10.0, gap_exit_pct 20.0, sell_half_day 3, no_progress_day 3, trail_from_day 3, final_exit_day 5, allocation_policy "combined_stages_reserved_principal_v1"
- admission: version 1, policy "burst_route_or_dollar_expansion_v1"
- grading: reader_request_version 3
- record: scorecard_min_plans 20, scorecard_sessions 60

## 13. Bounds

- brief.json: 22 candidates in detail, 14 compact, 0 moved to the tail for size. Tickets and reviewed names are always detailed; of the rest, in the stated order, the largest multiple of 4 (or all) is detailed that keeps brief.json within 250000 bytes, and the others are compact rows; only if none can be detailed are compact rows cut, to the largest multiple of 10 that fits, the rest moving to the research tail.
- This file: 12 in detail, 24 compact rows, 0 compact rows left out, 0 research-tail names not named; reviewed names in their short form: no; model-record tables printed: no. Rule: tickets and reviewed names always in detail; then, to stay within 80000 bytes, the model-record tables are given up first, then the other names' detail (largest multiple of 2 that fits), then tail names (multiple of 50), then the reviewed names' check measurements and all but a cut reason of their reader sentences (the short form), then compact rows (multiple of 5); brief.json carries what this file leaves out.
- Research tail: 775 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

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
