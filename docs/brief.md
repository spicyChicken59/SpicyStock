# SpicyStock daily brief: measured Tue 8 Dec 2026, plans for Wed 9 Dec 2026

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate YELLOW: size multiplier 0.5; 2 published model tickets for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "No new burst tickets. Reader review incomplete."

## 1. Identity and binding

- Measured session: 2026-12-08 (open); plans are for **2026-12-09**, entry window 2026-12-09T09:30:00-05:00 to 2026-12-09T10:00:00-05:00 (America/New_York), full session closes 2026-12-09T16:00:00-05:00.
- Published 2026-12-08T23:20:41.762179+00:00 (run 48185623653, evening); rules version `0424315f7649`.
- Canonical record `data.json`: 8,876,150 bytes, SHA-256 `c37f65abe1cc17b8ac9f5d6766eb7e8c2d0fba3fd7c40353ea5806d03cbca65d`.
- `picks.json`: 41,875 bytes, SHA-256 `8e69c5d8432cade8a7f637f3a8d20c01bf7ce79466e759a1cd8ff16632f19bf4`.
- This file renders `brief.json` (239,939 bytes, SHA-256 `a423390d9fe52d68559fc99dc7579e819ff20a82ef01a8159dca019d7e25a047`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/48185623653.

## 2. Service state

- Run status: **ok**; problems: none; mail delivered.
- Delivery: Published 6:20 PM ET on Tue 8 Dec, 125.7 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Wed 9 Dec, 9:30 AM ET). (slot `after_primary`, 125.7 minutes after completion).
- Next publication (`service.expected`): the next session is 2026-12-09; it completes at 2026-12-09T16:15:00-05:00; primary slot 2026-12-09T18:16:00-05:00; retry slot 2026-12-09T20:16:00-05:00; recovery limit 2026-12-10T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2026-12-09; entry window 2026-12-09T09:30:00-05:00 to 2026-12-09T10:00:00-05:00; the morning collection starts at 2026-12-09T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-12-08T23:20:41.762179+00:00; 4,730 of 4,744 intended stocks ready (acceptance `degraded`); 3,490 measured, 14 stale.
- Stale tolerance: `tolerated` (14 stale against a limit of 47). Stale: AUBN, BEBE, BRLS, BTBD, CPBI, CUB, KUST, LEGO, MAYS, MDRR, OPTT, RAND, SORA, TRSG.
- Seed: None of the 14 stale stocks is on the seed alone; each is in the directory this run selected from.
- Follow-up: The 2026-12-07 publication's 12 stocks without a 2026-12-07 bar, read again from this run's split-adjusted fetch: 12 now carry a 2026-12-07 bar (12 with zero volume); 10 would not have been listed; 2 fall under the $3 session-close policy. A late bar is the bar the provider served at this run's check; it never becomes a signal, plan or ticket.
- Minute bars: 1 plan had a first day the daily bar could not place without minute bars; 1 asked for, 1 fetched, 1 stored; minute bars are retained for 7 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-12-08T23:20:41.762179+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 3 of 3 reads accepted, verdict `complete`. Chart reader cost: 3 calls for 3 names, 3 replies; 25,837 input tokens (13,657 uncached, 4,060 written to the cache, 8,120 read from it) and 1,097 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 1 feasible, 3 requested of 12; selected: MITK (opportunity), CME (research_ranked), TDG (research_rotating).
- Admission: 412 reaction candidates, 126 admitted to the trade band and the chart reads (102 by the 4% scan, 24 by the dollar scan on a range-expansion, higher-volume day); 286 came through the dollar scan alone without one and are research only. Of the 86 mechanical A-band names without a veto, 20 are admitted and 66 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `checked`): Earnings, estimated from SEC results filings for 2 tickets: 2 already reported this quarter. An estimate warns and never withholds a ticket. SEC current reports (8-K) in the 14 days before the signal or since: 1 with other items only; 1 with none; a material item names a kind of event and withholds nothing.
- Candidate checks (flags only) for 35 of 35 names: 2 tickets, 3 listed setups, 3 reviewed bursts, 17 discovery-admitted A+/A bursts, 10 also-quiet coils. SEC merger, tender or deal filings flagged for 2 (ITT, SARO); a material 8-K item for 2 (ITT, SARO); earnings reported after the signal, estimated in or near the hold window, or overdue for 5 (MITK, MANH, CART and 2 more); the iex bar differs past the cross-check tolerance (a flag, no block) for 28 (AWK, PLMR, ITT and 25 more). Unknown, and unknown is never clear: the earnings date of 5. A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a YELLOW market: 412 reaction candidates discovered, 1 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 411 mechanical grade below the regime's admitted band, 1 review lowered the grade below the admitted band. Anticipation: 1019 momentum names, 379 quiet, 31 passing the coil checks, 5 listed, 2 tickets. Listed setups stopped at: 3 ticket withheld: stop rule at the limit. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: CME came closest at A 10.0.

## 3. Market regime

- Verdict **YELLOW** for 2026-12-08: size multiplier 0.50; grades the regime admits to a ticket: A+. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: 10-session ratio 1.39 (1593 up, 1149 down) < 2.0: not an ideal time for swing longs
- Recorded reason: up 50% in a month: 16 > the scaled hot mark of 10.7 (20 of 6,500): high bullishness, a pullback is likely
- Counts over 3,490 measured stocks (4,744 intended, 4,730 with a session bar, 1,240 under the $3.00 session close floor): up 4% 102, down 4% 120; up/down 25% in a quarter 746/854; up/down 25% in a month 72/183; up/down 50% in a month 16/17; up/down 13% in 34 days 1,166/1,323; 39.6% above the 40-day average.
- Ratios: 5-session 0.77 (598 up, 779 down, unrounded 0.7677); 10-session 1.39 (1,593 up, 1,149 down, unrounded 1.3864). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 3,490 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 120 | at or over | 375.8 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 1.39 | under | 1 | 1, not scaled | no | no | no |
| ratio_5d_red | red | ratio_5d 0.77 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | no | no | no |
| ratio_10d_yellow | yellow | ratio_10d 1.39 | under | 2 | 2, not scaled | yes | yes | no |
| up50_month_hot | yellow | up50_month 16 | over | 10.7 | 20 of 6,500 | yes | yes | no |

- GREEN needs all five rules quiet: fewer than 375.8 names down 4% today (it is 120); a 10-session ratio at or over 2 (it is 1.39: 1,593 up against 1,149 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 0.77, with 120 down against 102 up); and no more than 10.7 names up 50% in a month (it is 16).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: no (the 10-session ratio is 0.39 from the red line and -0.61 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-11-24 250/123 r10 0.52; 2026-11-25 175/48 r10 0.50; 2026-11-27 39/5 r10 0.55; 2026-11-30 295/128 r10 0.66; 2026-12-01 236/66 r10 0.88; 2026-12-02 162/70 r10 1.02; 2026-12-03 180/126 r10 1.06; 2026-12-04 87/161 r10 1.22; 2026-12-07 67/302 r10 1.73; 2026-12-08 102/120 r10 1.39.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $2,331.41 of the configured $30,000.00; 2 of 4 slots.
- Cut: PLMR (anticipation, withheld): ticket withheld: at the $175.91 limit, the highest fill the ticket permits, the stop $168.30 is 4.33% away, past his 4% line; the setup stands, the ticket does not
- Cut: ITT (anticipation, withheld): ticket withheld: at the $236.27 limit, the highest fill the ticket permits, the stop $226.49 is 4.14% away, past his 4% line; the setup stands, the ticket does not
- Cut: RRC (anticipation, withheld): ticket withheld: at the $51.22 limit, the highest fill the ticket permits, the stop $48.85 is 4.63% away, past his 4% line; the setup stands, the ticket does not

## 5. Published model tickets (2)

Every ticket here is a MODEL ticket sized for the model account in section 4; SpicyStock places no order. Order kind `buy_stop_limit_oto`: a day buy stop-limit whose fill triggers a good-til-cancelled sell stop (one-triggers-the-other). The record's action word is a legacy word for an eligible ticket and never means a market-on-open order: the order is `order_as_written`. Where the buy stop is `equal` the last close, a broker takes a buy stop only above the current price, so the order can be entered as written only while the stock trades under its last close. Price states are the words of the morning receipt's rows[].price_checks: where a price sits against the ticket's lines, never an entry or a cancellation instruction. The dated lines are the model's own schedule.

### CLX · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 9 CLX stop-limit: stop $114.74 limit $115.89, day · OTO sell 9 CLX stop-loss $111.94 GTC`
- levels (record): trigger $114.74; limit $115.89; stop $111.94 (lowest low of the last 3 sessions, 3.41% under the limit); gap check above $115.66; sell-half $123.92; risk a share at the limit $3.95; model size 9 shares, $1,043.01 cost, $35.55 risk (multiplier 0.25); at full size 18 shares, $2,086.02.
- Order entry: kind `buy_stop_limit_oto`; 9 shares; last close $113.39; the buy stop is `above` the last close; an open over $115.66 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $113.39 (over $115.66) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $111.94; `below_entry_floor` over $111.94 to under $114.74; `within_published_band` from $114.74 through $115.89; `above_limit` over $115.89.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $113.39
- Sizing: sized at the $115.89 limit, the highest fill the ticket permits: 9 shares put $35.55 between that fill and the $111.94 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $111.94), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $115.89 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $115.89 later in the day: cancel it rather than let it.
- Term: The sell stop at $111.94 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-09): buy only if it trades through $114.74 (limit $115.89) in the first 30 minutes; the sell stop at $111.94 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-09): if same or next day, the price reaches $123.92 (+8% from $114.74): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-09): at the close of day 1: the stop rises to the entry day's low if that is above $111.94.
- Day 2 (2026-12-10): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-11): at the day 3 close: sell at least half at the close. If day 3 closes at or below $114.74: exit: no follow-through.
- Day 4 (2026-12-14): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-15): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: This quarter's results were filed 2 Nov 2026; the next earnings report is not estimated inside this ticket's hold window Wed 9 Dec–Tue 15 Dec (an inference from filing history, not clearance).
- SEC current reports: Recent SEC current reports: none (8-K) filed in the 14 days before the signal or since. SEC filings are not news coverage.

### AWK · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 8 AWK stop-limit: stop $159.46 limit $161.05, day · OTO sell 8 AWK stop-loss $156.49 GTC`
- levels (record): trigger $159.46; limit $161.05; stop $156.49 (lowest low of the last 3 sessions, 2.83% under the limit); gap check above $160.68; sell-half $172.22; risk a share at the limit $4.56; model size 8 shares, $1,288.40 cost, $36.48 risk (multiplier 0.25); at full size 16 shares, $2,576.80.
- Order entry: kind `buy_stop_limit_oto`; 8 shares; last close $157.53; the buy stop is `above` the last close; an open over $160.68 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $157.53 (over $160.68) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $156.49; `below_entry_floor` over $156.49 to under $159.46; `within_published_band` from $159.46 through $161.05; `above_limit` over $161.05.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $157.53
- Sizing: sized at the $161.05 limit, the highest fill the ticket permits: 8 shares put $36.48 between that fill and the $156.49 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $156.49), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $161.05 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $161.05 later in the day: cancel it rather than let it.
- Term: The sell stop at $156.49 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-09): buy only if it trades through $159.46 (limit $161.05) in the first 30 minutes; the sell stop at $156.49 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-09): if same or next day, the price reaches $172.22 (+8% from $159.46): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-09): at the close of day 1: the stop rises to the entry day's low if that is above $156.49.
- Day 2 (2026-12-10): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-11): at the day 3 close: sell at least half at the close. If day 3 closes at or below $159.46: exit: no follow-through.
- Day 4 (2026-12-14): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-15): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: This quarter's results were filed 28 Oct 2026; the next earnings report is not estimated inside this ticket's hold window Wed 9 Dec–Tue 15 Dec (an inference from filing history, not clearance).
- SEC current reports: Recent SEC current reports: 2 (8-K) filed in the 14 days before the signal or since, items 8.01 (Other Events), 9.01 (Financial Statements and Exhibits); of those read, none is a material agreement (1.01), a bankruptcy (1.03), a completed acquisition or disposition (2.01), a delisting notice (3.01) or a change in control (5.01). SEC filings are not news coverage.

## 6. Admitted trade-band candidates (20 of 86 in the band; 412 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2026-12-09, day 2 = 2026-12-10, day 3 = 2026-12-11, day 4 = 2026-12-14, day 5 = 2026-12-15. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 49 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (11 of 20 listed: every ticket and reviewed name, then the first 8 others)

### CME · CME Group Inc. Class A Common Stock · rank 1 · A 10.00 · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $322.59 (0.74% from $320.22), open $318.45, high $323.30, low $316.94; volume 1,826,332 (1.17x the prior session, 0.92x its 50-session average), dollar volume $589.2M; 2.6% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=2 prior_day_pct=0.25 · **L+** er=0.42 r2=0.81 leg_sessions=45 leg_gain_pct=23.5 · **Y+** breakouts_in_move=0 sessions_since_move_start=48 gain_since_move_start_pct=23.1 · **N** prior_day_pct=0.25 prior_range_pct=1.4 negative=no narrow=yes median_range_pct=1.9 · **C** base_sessions=3 breakdowns=0 bursts_in_base=0 giveback=0.12 tightness=0.79 base_volume_vs_leg=0.79 base_volume_vs_avg=0.81 · **H** close_pos=0.89 close_above_open=yes · **RE** vs_prior_5=1.05 vs_prior_10=0.69 bar_range_pct=2 · **VOL** volume_vs_prior=1.17 volume_vs_avg50=0.92 volume_rank_60=31 cv_required=no. Base 2026-12-03 to 2026-12-07, $316.76 to $324.28; extension: close 2.6% vs its 20-SMA, 5.9% over 20 sessions.
- Chart reader: accepted, A 8.0 (research_ranked); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): CME shows a clean 45-session leg with strong linearity (R2=0.81) rising from ~$270 to ~$320, followed by a tight 3-session base with minimal giveback (0.12) and no breakdowns, and the signal bar closed near its high (close_pos=0.89) above the open on modestly higher volume. The base is visually orderly with narrow, non-overlapping bars in the shaded region near recent highs. The mechanical grade of A is confirmed; the setup does not reach A+ because tightness (0.79) and close_pos (0.89) fall just short of A+ thresholds, and volume rank (31/60) is ordinary.
  - Reader's main risk (commentary): Volume is only modestly above prior and below the 50-session average, meaning institutional conviction on the burst day is not exceptional, which could limit follow-through.
  - Reader's entry note (not the ticket): Skip if CME opens below the signal day's close of $322.59 or gaps up more than 1% above the base high of $324.28, leaving no room for the plan's risk parameters.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN yes, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $322.91; limit $330.14; stop $316.94 (burst_low, 4.00% under the limit); day-2 line $335.49; skip if it opens under $316.14; sell-half $351.89; risk a share at the limit $13.20; model size 2 shares, $660.28 cost, $26.40 risk (multiplier 0.25); at full size 5 shares, $1,650.70.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### MITK · Mitek Systems Inc. Common Stock · rank 86 · A+ 9.00, final B · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $19.77 (7.62% from $18.37), open $18.60, high $19.85, low $18.45; volume 670,526 (1.70x the prior session, 1.14x its 50-session average), dollar volume $13.3M; 11.0% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-3.82 · **L+** er=0.83 r2=0.92 leg_sessions=9 leg_gain_pct=23.1 · **Y+** breakouts_in_move=0 sessions_since_move_start=11 gain_since_move_start_pct=29.1 · **N** prior_day_pct=-3.82 prior_range_pct=6.8 negative=yes narrow=no median_range_pct=4.8 · **C~** base_sessions=2 breakdowns=0 bursts_in_base=0 giveback=0.31 tightness=0.99 base_volume_vs_leg=0.74 base_volume_vs_avg=0.82 · **H+** close_pos=0.94 close_above_open=yes · **RE** vs_prior_5=1.04 vs_prior_10=0.81 bar_range_pct=7.1 · **VOL** volume_vs_prior=1.7 volume_vs_avg50=1.14 volume_rank_60=17 cv_required=no. Base 2026-12-04 to 2026-12-07, $18.16 to $19.57; extension: close 11.0% vs its 20-SMA, 6.9% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions); first leg of 23.1% in 9 sessions: his '15% plus in 10 days or less'.
- Chart reader: accepted, B 7.5 (opportunity).
  - Reader's reason (commentary): The mechanical grade is A+ but the base is only 2 sessions long — outside Bonde's 3-to-20 minimum — and the chart confirms it: the shaded consolidation box covers just two bars before the burst, which is too short to establish the orderly, quiet compression the setup requires. The burst bar itself is clean (close near the high, above open, decent range expansion), and the prior leg is genuinely linear, but the two-bar base is the single decisive structural flaw visible in both the numbers and the chart.
  - Reader's main risk (commentary): A two-session base provides almost no evidence of supply absorption; the move could reverse quickly if sellers who bought during the prior leg's run-up use this burst as an exit.
  - Reader's entry note (not the ticket): Skip if the open gaps more than 1% above the burst close (19.77) or if the first 30 minutes show a fade back below the prior day's high near 19.00.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $19.79; limit $19.94; stop $19.15 (half_range, 3.96% under the limit); day-2 line $20.56; skip if it opens under $19.37; sell-half $21.54; risk a share at the limit $0.79; model size 47 shares, $937.18 cost, $37.13 risk (multiplier 0.25); at full size 94 shares, $1,874.36.
- No ticket: review lowered the grade below the admitted band (stage `review_downgraded`).

### TDG · Transdigm Group Incorporated Common Stock · rank 208 · A 8.00, final C · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $1,207.92 (1.18% from $1,193.88), open $1,190.96, high $1,210.00, low $1,177.72; volume 251,482 (1.16x the prior session, 0.68x its 50-session average), dollar volume $303.8M; 1.7% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.89 · **L** er=0.29 r2=0.73 leg_sessions=39 leg_gain_pct=13.9 · **Y** breakouts_in_move=1 sessions_since_move_start=57 gain_since_move_start_pct=12.3 · **N** prior_day_pct=-1.89 prior_range_pct=2.2 negative=yes narrow=no median_range_pct=2.2 · **Cx** base_sessions=18 breakdowns=0 bursts_in_base=0 giveback=0.83 tightness=1.12 base_volume_vs_leg=0.9 base_volume_vs_avg=0.95 · **H+** close_pos=0.94 close_above_open=yes · **RE** vs_prior_5=1.23 vs_prior_10=0.56 bar_range_pct=2.7 · **VOL** volume_vs_prior=1.16 volume_vs_avg50=0.68 volume_rank_60=53 cv_required=no. Base 2026-11-11 to 2026-12-07, $1,106.50 to $1,263.40; extension: close 1.7% vs its 20-SMA, -0.9% over 20 sessions; prior breakouts worked 0 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, C 5.5 (research_rotating); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The C check is a hard FAIL with giveback of 0.83 — the base retraced 83% of the prior leg, which is the single most decisive flaw: the consolidation is not a tight pause but a near-complete round-trip. Looking at the shaded base region on the chart (Nov 11 – Dec 7), the bars are wide and overlapping, with multiple large red candles that confirm the measured giveback; this is not the shallow, orderly rest Bonde requires. The signal bar itself is clean (close_pos 0.94, above open), but it is launching from a structurally compromised base.
  - Reader's main risk (commentary): A base that gave back 83% of the leg means there is almost no compressed energy to release, and any follow-through is likely to stall at the prior highs near 1263.
  - Reader's entry note (not the ticket): Skip if the open gaps below the prior session's close (~1193) or if the first 30 minutes show a fade back under 1190, confirming the burst bar has no follow-through.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $1,209.13; limit $1,226.79; stop $1,177.72 (burst_low, 4.00% under the limit); day-2 line $1,256.24; skip if it opens under $1,183.76; sell-half $1,317.60; risk a share at the limit $49.07; model size 0 shares, $0.00 cost, $0.00 risk (multiplier 0.25); at full size 1 shares, $1,226.79; the $37.50 risk budget cannot buy one share at a $49.07 stop.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### AXP · American Express Company Common Stock · rank 13 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $309.88 (0.47% from $308.43), open $308.81, high $311.21, low $302.40; volume 2,575,395 (1.13x the prior session, 0.87x its 50-session average), dollar volume $798.1M; -1.4% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.2 · **L** er=0.22 r2=0.79 leg_sessions=32 leg_gain_pct=7.6 · **Y+** breakouts_in_move=0 sessions_since_move_start=11 gain_since_move_start_pct=2.7 · **N+** prior_day_pct=-0.2 prior_range_pct=1.3 negative=yes narrow=yes median_range_pct=2 · **Cx** base_sessions=21 breakdowns=0 bursts_in_base=0 giveback=0.92 tightness=1.06 base_volume_vs_leg=0.81 base_volume_vs_avg=0.89 · **H** close_pos=0.85 close_above_open=yes · **RE** vs_prior_5=1.04 vs_prior_10=0.78 bar_range_pct=2.8 · **VOL** volume_vs_prior=1.13 volume_vs_avg50=0.87 volume_rank_60=39 cv_required=no. Base 2026-11-06 to 2026-12-07, $300.90 to $343.88; extension: close -1.4% vs its 20-SMA, -4.4% over 20 sessions.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $310.19; limit $315.00; stop $302.40 (burst_low, 4.00% under the limit); day-2 line $322.28; skip if it opens under $303.68; sell-half $338.02; risk a share at the limit $12.60; model size 2 shares, $630.00 cost, $25.20 risk (multiplier 0.25); at full size 5 shares, $1,575.00.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### BKD · Brookdale Senior Living Inc. Common Stock · rank 14 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $9.66 (7.21% from $9.01), open $9.01, high $9.67, low $8.86; volume 7,755,187 (1.24x the prior session, 1.11x its 50-session average), dollar volume $74.9M; 5.5% over its 20-session average; route burst (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-5.46 · **L+** er=0.59 r2=0.81 leg_sessions=8 leg_gain_pct=13.4 · **Y+** breakouts_in_move=0 sessions_since_move_start=13 gain_since_move_start_pct=12.5 · **N** prior_day_pct=-5.46 prior_range_pct=6.3 negative=yes narrow=no median_range_pct=4.2 · **Cx** base_sessions=21 breakdowns=3 bursts_in_base=1 giveback=1.48 tightness=1.41 base_volume_vs_leg=1.35 base_volume_vs_avg=1.23 · **H+** close_pos=0.99 close_above_open=yes · **RE+** vs_prior_5=1.33 vs_prior_10=1.33 bar_range_pct=8.4 · **VOL** volume_vs_prior=1.24 volume_vs_avg50=1.11 volume_rank_60=14 cv_required=no. Base 2026-11-06 to 2026-12-07, $8.51 to $11.44; extension: close 5.5% vs its 20-SMA, 3.8% over 20 sessions; prior breakouts worked 1 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $9.68; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $10.05; skip if it opens under $9.47.
- Plan rule refusal: ticket withheld: no limit above the $9.68 buy stop keeps a stop inside his 4% line — the burst day's low $8.86 caps the limit at $9.22, at or under that buy stop; the bar's midpoint $9.27 caps the limit at $9.65, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### BKSY · BlackSky Technology Inc. Class A Common Stock · rank 15 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $16.07 (6.92% from $15.03), open $15.51, high $16.12, low $15.09; volume 1,306,220 (1.51x the prior session, 1.24x its 50-session average), dollar volume $21M; -16.0% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-6.53 · **L+** er=0.84 r2=0.91 leg_sessions=8 leg_gain_pct=44.8 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=6.9 · **N+** prior_day_pct=-6.53 prior_range_pct=7.7 negative=yes narrow=no median_range_pct=8 · **Cx** base_sessions=17 breakdowns=7 bursts_in_base=3 giveback=1.18 tightness=1.35 base_volume_vs_leg=0.77 base_volume_vs_avg=1.03 · **H+** close_pos=0.95 close_above_open=yes · **REx** vs_prior_5=0.83 vs_prior_10=0.5 bar_range_pct=6.4 · **VOL** volume_vs_prior=1.51 volume_vs_avg50=1.24 volume_rank_60=9 cv_required=no. Base 2026-11-12 to 2026-12-07, $14.62 to $24.92; extension: close -16.0% vs its 20-SMA, -32.8% over 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions); first leg of 44.8% in 8 sessions: his '15% plus in 10 days or less'.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $16.09; limit $16.26; stop $15.61 (half_range, 4.00% under the limit); day-2 line $16.71; skip if it opens under $15.75; sell-half $17.53; risk a share at the limit $0.65; model size 57 shares, $926.82 cost, $37.05 risk (multiplier 0.25); at full size 115 shares, $1,869.90.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### CIGL · Concorde International Group Ltd Class A Ordinary Shares · rank 20 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $5.26 (35.57% from $3.88), open $3.96, high $5.48, low $3.84; volume 1,339,677 (6.93x the prior session, 4.55x its 50-session average), dollar volume $7M; 23.2% over its 20-session average; route both (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-41.92 · **L** er=0.35 r2=0.75 leg_sessions=10 leg_gain_pct=106.9 · **Y** breakouts_in_move=1 sessions_since_move_start=12 gain_since_move_start_pct=101.5 · **N** prior_day_pct=-41.92 prior_range_pct=136.6 negative=yes narrow=no median_range_pct=23.9 · **Cx** base_sessions=2 breakdowns=1 bursts_in_base=1 giveback=0.91 tightness=5.22 base_volume_vs_leg=0.14 base_volume_vs_avg=0.53 · **H** close_pos=0.87 close_above_open=yes · **REx** vs_prior_5=0.23 vs_prior_10=0.23 bar_range_pct=31.2 · **VOL+** volume_vs_prior=6.93 volume_vs_avg50=4.55 volume_rank_60=2 cv_required=no. Base 2026-12-04 to 2026-12-07, $3.16 to $9.00; extension: close 23.2% vs its 20-SMA, 59.4% over 20 sessions; gain of 35.57% is 15% or more: the worst cell in the only event study, a 36% win rate and -9.3% at 20 sessions; prior breakouts worked 2 of 3 (closed higher 3 sessions later, last 4 in 60 sessions); first leg of 106.9% in 10 sessions: his '15% plus in 10 days or less'.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $5.28; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $5.47; skip if it opens under $5.15.
- Plan rule refusal: ticket withheld: no limit above the $5.28 buy stop keeps a stop inside his 4% line — the burst day's low $3.84 caps the limit at $4.00, at or under that buy stop; the bar's midpoint $4.66 caps the limit at $4.85, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### DOLE · Dole plc Ordinary Shares · rank 26 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $13.49 (4.98% from $12.85), open $12.77, high $13.49, low $12.65; volume 2,534,984 (1.80x the prior session, 2.05x its 50-session average), dollar volume $34.2M; 2.2% over its 20-session average; route burst (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.08 · **L** er=0.36 r2=0.65 leg_sessions=31 leg_gain_pct=12.3 · **Y+** breakouts_in_move=0 sessions_since_move_start=10 gain_since_move_start_pct=9.2 · **N+** prior_day_pct=-0.08 prior_range_pct=1.6 negative=yes narrow=yes median_range_pct=2.6 · **Cx** base_sessions=16 breakdowns=1 bursts_in_base=0 giveback=1.19 tightness=1.22 base_volume_vs_leg=1.21 base_volume_vs_avg=1.16 · **H+** close_pos=1 close_above_open=yes · **RE+** vs_prior_5=2.38 vs_prior_10=1.55 bar_range_pct=6.2 · **VOL+** volume_vs_prior=1.8 volume_vs_avg50=2.05 volume_rank_60=2 cv_required=no. Base 2026-11-13 to 2026-12-07, $12.23 to $14.50; extension: close 2.2% vs its 20-SMA, -3.5% over 20 sessions; prior breakouts worked 1 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $13.51; limit $13.61; stop $13.07 (half_range, 3.97% under the limit); day-2 line $14.03; skip if it opens under $13.22; sell-half $14.70; risk a share at the limit $0.54; model size 69 shares, $939.09 cost, $37.26 risk (multiplier 0.25); at full size 138 shares, $1,878.18.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### ESTC · Elastic N.V. Ordinary Shares · rank 29 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $84.84 (6.58% from $79.60), open $80.73, high $85.32, low $79.93; volume 4,977,085 (2.37x the prior session, 2.43x its 50-session average), dollar volume $422.3M; 2.4% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.57 · **L** er=0.25 r2=0.66 leg_sessions=60 leg_gain_pct=52.9 · **Y+** breakouts_in_move=0 sessions_since_move_start=11 gain_since_move_start_pct=13.4 · **N+** prior_day_pct=-0.57 prior_range_pct=2.5 negative=yes narrow=no median_range_pct=4.7 · **Cx** base_sessions=27 breakdowns=5 bursts_in_base=2 giveback=0.85 tightness=1.21 base_volume_vs_leg=0.94 base_volume_vs_avg=1.08 · **H+** close_pos=0.91 close_above_open=yes · **RE+** vs_prior_5=1.14 vs_prior_10=1.02 bar_range_pct=6.4 · **VOL+** volume_vs_prior=2.37 volume_vs_avg50=2.43 volume_rank_60=3 cv_required=yes. Base 2026-10-29 to 2026-12-07, $72.50 to $107.48; extension: close 2.4% vs its 20-SMA, -6.0% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $84.92; limit $86.06; stop $82.62 (half_range, 4.00% under the limit); day-2 line $88.23; skip if it opens under $83.14; sell-half $92.55; risk a share at the limit $3.44; model size 10 shares, $860.60 cost, $34.40 risk (multiplier 0.25); at full size 21 shares, $1,807.26.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### FTNT · Fortinet Inc. Common Stock · rank 32 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $184.56 (9.60% from $168.39), open $169.88, high $186.37, low $169.88; volume 10,629,579 (1.35x the prior session, 2.01x its 50-session average), dollar volume $1961.8M; 31.1% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-5.53 · **L** er=0.22 r2=0.64 leg_sessions=55 leg_gain_pct=27.2 · **Y** breakouts_in_move=1 sessions_since_move_start=21 gain_since_move_start_pct=55.3 · **N** prior_day_pct=-5.53 prior_range_pct=9 negative=yes narrow=no median_range_pct=4.5 · **Cx** base_sessions=38 breakdowns=7 bursts_in_base=5 giveback=1.47 tightness=1.27 base_volume_vs_leg=1.33 base_volume_vs_avg=1.13 · **H** close_pos=0.89 close_above_open=yes · **REx** vs_prior_5=0.99 vs_prior_10=0.99 bar_range_pct=8.9 · **VOL** volume_vs_prior=1.35 volume_vs_avg50=2.01 volume_rank_60=5 cv_required=yes. Base 2026-10-14 to 2026-12-07, $118.62 to $197.13; extension: close 31.1% vs its 20-SMA, 50.7% over 20 sessions; prior breakouts worked 2 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $184.74; limit $185.54; stop $178.12 (half_range, 4.00% under the limit); day-2 line $191.94; skip if it opens under $180.87; sell-half $200.38; risk a share at the limit $7.42; model size 2 shares, $371.08 cost, $14.84 risk (multiplier 0.12); at full size 5 shares, $927.70.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### GE · GE Aerospace Common Stock · rank 36 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $334.71 (0.63% from $332.61), open $333.50, high $334.92, low $324.41; volume 3,583,014 (1.07x the prior session, 0.76x its 50-session average), dollar volume $1199.3M; 1.7% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.25 · **L** er=0.37 r2=0.88 leg_sessions=15 leg_gain_pct=15.8 · **Y+** breakouts_in_move=0 sessions_since_move_start=31 gain_since_move_start_pct=17.2 · **N+** prior_day_pct=-1.25 prior_range_pct=1.9 negative=yes narrow=yes median_range_pct=2.5 · **Cx** base_sessions=16 breakdowns=0 bursts_in_base=0 giveback=0.58 tightness=0.95 base_volume_vs_leg=0.7 base_volume_vs_avg=0.83 · **H+** close_pos=0.98 close_above_open=yes · **RE** vs_prior_5=1.24 vs_prior_10=0.76 bar_range_pct=3.1 · **VOL** volume_vs_prior=1.07 volume_vs_avg50=0.76 volume_rank_60=44 cv_required=no. Base 2026-11-13 to 2026-12-07, $306.02 to $343.59; extension: close 1.7% vs its 20-SMA, -0.2% over 20 sessions; prior breakouts worked 0 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $335.04; limit $337.92; stop $324.41 (burst_low, 4.00% under the limit); day-2 line $348.10; skip if it opens under $328.02; sell-half $364.95; risk a share at the limit $13.51; model size 2 shares, $675.84 cost, $27.02 risk (multiplier 0.25); at full size 5 shares, $1,689.60.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### 6b. Compact rows (9 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. Every row stopped at stage `grade` (mechanical grade below the regime's admitted band) unless its ticker carries another in brackets. 

| ticker | gain % | vol x | $ vol M | ext % | grade | checks | trigger | limit | stop | sell-half | risk/sh | shares |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HAS | 2.67 | 1.04* | 359.1 | 1.4 | A 8 | 2 L+ Y N Cx H RE+ VOL | 117.2 | 120.01 | 115.21M | 127.71 | 4.8 | 7/15 |
| KNF | 2.62 | 1.06 | 28.5 | -0.4 | A 8 | 2+ L Y N+ Cx H+ RE VOL | 53.39 | 54.29 | 52.12M | 58.18 | 2.17 | 17/34 |
| LAZ | 7.16 | 1.72 | 97.2 | 2.6 | A 8 | 2+ L+ Y N Cx H+ RE+ VOL | 39.72 | withheld | n/a | n/a | n/a | n/a |
| MANH | 2.68 | 1.53 | 130.6 | 3.7 | A 8 | 2+ L Y+ N Cx H RE VOL | 263.07 | 265.72 | 255.1L | 286.68 | 10.62 | 3/7 |
| NE | 3.11 | 1.38 | 81.4 | 2.5 | A 8 | 2 L+ Y+ N Cx H RE VOL | 40.77 | 41.14 | 39.5L | 44.43 | 1.64 | 22/45 |
| NIQ | 6.03 | 1.14 | 27.1 | 3.8 | A 8 | 2+ L+ Y+ N Cx H+ REx VOL | 18.47 | 18.72 | 17.98M | 20.12 | 0.74 | 50/101 |
| RKLB | 4.86 | 1.07 | 678.4 | 3.1 | A 8 | 2+ L+ Y N+ Cx H+ REx VOL | 57.2 | 57.86 | 55.55M | 62.33 | 2.31 | 16/32 |
| WLY | 13.33 | 1.86 | 51.1 | 10.2 | A 8 | 2+ L+ Y+ N Cx H+ RE+ VOL+ | 53.37 | withheld | n/a | n/a | n/a | n/a |
| ZM | 7.56 | 1.86 | 433.3 | 5.3 | A 8 | 2+ L+ Y+ N Cx H+ RE VOLx | 95.8 | 96.35 | 92.5M | 104.06 | 3.85 | 9/19 |

## 7. Research tail (392 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (66): ICE, SIGI, HLT, HON, WWD, AON, AXGN, TGLS, ABBV, ADBE, AGYS, BNY, CASY, CBRE, CHH, CNK, CNXN, COR, CTAS, CVSA, DRS, ELF, FERG, FSV, FWONA, FWONK, GD, GEV, HPE, HQY, ITW, LAMR, LMT, LOPE, LPLA, LRN, MAR, MDLZ, MELI, MNDY, NDSN, NPO, NTRA, NTRS, OKE, ORCL, P, PFG, PNTG, RBRK, ROAD, ROOT, RRR, RY, SNDA, SPCX, TD, TDY, TSLA, UHAL, UMBF, VCTR, VRT, VZ, WFRD, WTW
- mechanical grade B, below the trade band (122): NDAQ, LYV, MCK, IDXX, MLAB, AMPL, AVEX, CAH, APEI, ARE, BBW, CAI, CB, CLS, CNM, DELL, EGP, ISRG, IT, KFY, LTH, MA, MTN, NSIT, NTNX, OSIS, PSMT, RDVT, SIG, SPSC, VLTO, VRSN, WLDN, WLK, WMS, WMT, LFTO, PLNT, PRCH, AAPL, AKAM, AMGN, AMZN, ANDG, APP, APPN, AVAV, BAND, BFH, BKNG, BLK, BR, BROS, BTSG, BURL, BWLP, CDNS, CRE, DDOG, DGX, DOCU, DT, ECO, EVR, FANG, FFIV, FIVE, FOSL, FROG, GEN, GTLB, H, HEI, HLI, HNGE, HSY, HUBS, ICUI, IMO, IPAR, IQV, JNJ, KRT, KVYO, LDOS, LOAR, LPG, MHO, MSCI, MSFT, MSGK, MSI, NOW, NTSK, OC, PGR, PJT, PM, PMCB, PODD, RCEL, RCL, RGLD, RL, RYTM, SNPS, SPGI, T, TEAM, TGTX, TPB, TTD, TWLO, ULS, USDE, UTHR, UTI, VAI, VCEL, VRSK, VVX, WK
- mechanical grade C, below the trade band (73): BHF, CW, EZGO, LEU, LUMN, NESR, NET, PSN, RPD, SCHW, ASO, ATLC, CSGP, DHR, DSGX, FDS, INTA, OLLI, RHLD, RRX, TENB, TMO, UIS, WING, SSP, GSIT, STT, AAON, ACN, ADP, ADSK, AEYE, ANT, BIIB, CHKP, CMCSA, CPNG, CPRT, CRTO, DFIN, DLTR, DXCM, EFX, FLNT, FLUT, FRO, GRAL, GWRE, IDT, ILMN, INSW, INTU, KVHI, LAB, LUNG, MANU, OLED, PANW, QNT, RACE, RDWR, RSKD, SAIC, SAM, SENS, SMX, STNG, TEN, TRI, TRMD, ULTA, WCN, YEXT
- quality veto: up_days (22): KO, OUT, PG, CBOE, CCEP, DPZ, ATEN, AXON, COKE, NEXN, OOMA, PAYC, WELL, GIB, CSCO, GSHD, MAX, REGN, ZTS, BAH, MMS, DUOL
- quality veto: not_linear (93): MSA, TTWO, EL, ATI, ALNT, BLLN, BWXT, CMI, DVA, ETN, EXTR, FET, GH, HCI, HONA, IBM, IOT, JBHT, KEYS, MDB, PAHC, PDFS, RC, RDNT, RGEN, ROK, RUSHA, STX, TDW, TRGP, UNFI, V, WDAY, BB, CHEF, DOCN, FIVN, MRK, SJM, SPWR, TXG, WMB, AMG, APPF, ARXS, BAP, BIO, CRM, CRWD, CVLT, DBI, DBX, ENSG, ENVA, FRHC, FSLY, IBKR, LNG, OKTA, PI, PLTR, PRLB, QLYS, RMD, SANM, SITM, SMHI, SNOW, TWST, UFPT, VIAV, VST, WIX, ZBIO, AZ, CRL, DKS, ECHO, SAIL, SHOP, ZETA, BBNX, DAVE, FOX, SPT, ZS, SMWB, SONO, ALNY, FOXA, IONQ, RBLX, RPGL
- mechanical grade skip, below the trade band (12): AXSM, MOD, BNED, SPOT, MORN, CHTR, CVNA, MCO, PCTY, QNST, WYNN, RNG
- quality veto: up_days, not_linear (4): CACI, FIRY, S, USNA

## 8. Setting up (anticipation): 5 listed, 10 also quiet

Of 1,019 momentum names, 379 quiet, 31 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### CLX · Clorox Company (The) Common Stock · listed 1 · TICKET (order and schedule in section 5)

- Measured: close $113.39 (-0.25% today); setups TI65; compress 0.71, tight days 6, quiet days 7, volume ratio 0.65, ADR 3.1%, extension 1.04; box $109.24 to $114.63 over 4 sessions (2026-12-03 to 2026-12-08).
- Its order, levels, event state and earnings warning are in section 5.

### PLMR · Palomar Holdings Inc. Common stock · listed 2 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $170.13 (-0.29% today); setups TI65, MDT; compress 0.71, tight days 4, quiet days 6, volume ratio 0.80, ADR 2.8%, extension 1.04; box $168.30 to $174.00 over 3 sessions (2026-12-04 to 2026-12-08).
- research levels (record; no order is offered at them): trigger $174.17; limit $175.91; stop $168.30 (lowest low of the last 3 sessions, 4.33% under the limit); gap check above $173.53; sell-half $188.10; risk a share at the limit $7.61; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $175.91 limit, the highest fill the ticket permits, the stop $168.30 is 4.33% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $170.13
- Event registry: not_in_registry.

### ITT · ITT Inc. Common Stock · listed 3 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $228.97 (-0.31% today); setups TI65; compress 0.69, tight days 5, quiet days 6, volume ratio 0.97, ADR 3.1%, extension 1.05; box $223.54 to $233.70 over 6 sessions (2026-12-01 to 2026-12-08).
- research levels (record; no order is offered at them): trigger $233.93; limit $236.27; stop $226.49 (lowest low of the last 3 sessions, 4.14% under the limit); gap check above $233.55; sell-half $252.64; risk a share at the limit $9.78; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $236.27 limit, the highest fill the ticket permits, the stop $226.49 is 4.14% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $228.97
- Event registry: not_in_registry.

### RRC · Range Resources Corporation Common Stock · listed 4 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $49.62 (0.22% today); setups TI65; compress 0.73, tight days 4, quiet days 5, volume ratio 1.05, ADR 2.9%, extension 0.99; box $48.85 to $50.66 over 3 sessions (2026-12-04 to 2026-12-08).
- research levels (record; no order is offered at them): trigger $50.71; limit $51.22; stop $48.85 (lowest low of the last 3 sessions, 4.63% under the limit); gap check above $50.61; sell-half $54.77; risk a share at the limit $2.37; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $51.22 limit, the highest fill the ticket permits, the stop $48.85 is 4.63% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $49.62
- Event registry: not_in_registry.

### AWK · American Water Works Company Inc. Common Stock · listed 5 · TICKET (order and schedule in section 5)

- Measured: close $157.53 (-0.92% today); setups TI65; compress 0.70, tight days 4, quiet days 7, volume ratio 0.81, ADR 1.8%, extension 1.04; box $156.49 to $159.30 over 3 sessions (2026-12-04 to 2026-12-08).
- Its order, levels, event state and earnings warning are in section 5.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| MMM | TI65 | 191.49 | 0.73 | 3 | 0.81 | 194.69 | 189.59 | 2.7 | outside the top 5 |
| CART | TI65 | 56.51 | 0.48 | 3 | 0.41 | 57.29 | 56.10 | 2.1 | outside the top 5 |
| AZN | DT/TI65 | 188.16 | 0.74 | 4 | 0.65 | 191.26 | 187.44 | 2.0 | outside the top 5 |
| A | TI65 | 184.04 | 0.66 | 6 | 0.74 | 186.50 | 180.64 | 3.2 | outside the top 5 |
| PBA | TI65 | 52.02 | 0.70 | 4 | 0.59 | 52.46 | 51.44 | 2.0 | outside the top 5 |
| OGN | DT | 13.93 | 0.67 | 6 | 1.46 | 13.99 | 13.93 | 0.4 | outside the top 5 |
| AS | TI65 | 29.92 | 0.74 | 5 | 0.65 | 31.18 | 29.53 | 5.6 | stop wider than 4% |
| IA | DT | 19.88 | 0.65 | 5 | 0.76 | 20.56 | 19.65 | 4.6 | stop wider than 4% |
| SARO | TI65 | 29.39 | 0.65 | 3 | 1.25 | 30.11 | 28.75 | 4.7 | stop wider than 4% |
| AHCO | TI65 | 7.65 | 0.65 | 5 | 0.56 | 8.01 | 7.58 | 5.7 | stop wider than 4% |

## 9. Open model plans (8)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.

- **ICE** (anticipation, picked 2026-12-02, yellow): status `not_filled`, day 1; trigger $181.74, limit $183.56, stop $177.07; 5 shares (5 remaining); last close $176.66 on 2026-12-03. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-03): never reached the $181.74 trigger (high $178.03): the day order expired. Nothing to hold."
- **SIGI** (anticipation, picked 2026-12-02, yellow): status `not_filled`, day 1; trigger $105.88, limit $106.94, stop $102.86; 9 shares (9 remaining); last close $102.37 on 2026-12-03. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-03): never reached the $105.88 trigger (high $103.50): the day order expired. Nothing to hold."
- **SYNA** (anticipation, picked 2026-12-02, yellow): status `not_filled`, day 1; trigger $118.11, limit $119.29, stop $115.95; 11 shares (11 remaining); last close $116.00 on 2026-12-03. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-03): never reached the $118.11 trigger (high $116.89): the day order expired. Nothing to hold."
- **MDLZ** (anticipation, picked 2026-12-03, yellow): status `not_filled`, day 1; trigger $67.61, limit $68.29, stop $66.03; 16 shares (16 remaining); last close $66.53 on 2026-12-04. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-04): minute bars: the $67.61 trigger was not reached in the first 30 minutes (its high in them $67.26); the day reached it at 10:23 ET, after the plan cancels the day order. Nothing to hold."
- **ALH** (anticipation, picked 2026-12-04, yellow): status `not_filled`, day 1; trigger $26.70, limit $26.97, stop $25.89; 34 shares (34 remaining); last close $26.00 on 2026-12-07. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-07): never reached the $26.70 trigger (high $26.49): the day order expired. Nothing to hold."
- **DRI** (anticipation, picked 2026-12-04, yellow): status `not_filled`, day 1; trigger $247.07, limit $249.54, stop $239.58; 3 shares (3 remaining); last close $238.34 on 2026-12-07. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-07): never reached the $247.07 trigger (high $245.91): the day order expired. Nothing to hold."
- **PERI** (anticipation, picked 2026-12-04, yellow): status `not_filled`, day 1; trigger $11.37, limit $11.48, stop $11.18; 125 shares (125 remaining); last close $11.31 on 2026-12-07. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-07): never reached the $11.37 trigger (high $11.33): the day order expired. Nothing to hold."
- **MAR** (anticipation, picked 2026-12-07, yellow): status `not_filled`, day 1; trigger $429.82, limit $434.12, stop $422.08; 3 shares (3 remaining); last close $432.09 on 2026-12-08. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-08): minute bars: the $429.82 trigger was not reached in the first 30 minutes (its high in them $427.39); the day reached it at 10:27 ET, after the plan cancels the day order. Nothing to hold."

## 10. Model record

- Scorecard: 32 plans in 60 sessions (2026-09-14 to 2026-12-08): 5 settled (2 wins, 3 losses, 0 even), 0 open, 2 pending, 1 uncertain, 20 not filled, 4 unmeasured; sum of R 0.43.
- Readable as a rate: **no** (needs 20 settled); win rate n/a, average R n/a, median R n/a. These are model plans walked on bars, not trades, and no edge is established.
- How it is counted: from bars alone, a model and not a brokerage record: a daily bar books a fill only at the next open at or over the trigger and at or under the limit; a day that reaches the trigger after the open is read again from that session's retained minute bars, which book a fill in the first 30 minutes at the trigger (or the crossing minute's open over it), none after it, and leave a crossing minute that cannot order the fill against the limit or the stop uncertain; without those minutes such a day, whether or not its low also reached the stop, and an open past the limit or under the skip line that could still have filled are uncertain, counted here and in no rate; a fill at the open whose day then reaches the stop is booked at exactly the stop; the published stop is one R on the whole position, every sale weighted by the whole shares it sold; with complete bars, settled by day 5
- The model record counts 32 tickets issued from 2026-10-08 through 2026-12-08: 27 distinct setups, and 5 tickets that issued a setup again on a later night.
- By ticket: 5 settled, 2 awaiting first session, 1 uncertain, 20 not filled, 4 missing or stale bars. By setup: 5 settled, 2 awaiting first session, 1 uncertain, 16 not filled, 3 missing or stale bars.
- Issued more than once: OGN anticipation 2 times (2026-10-27 to 2026-10-28); MFIC anticipation 4 times (2026-11-09 to 2026-11-13); UTZ anticipation 2 times (2026-11-10 to 2026-11-11). No ticket that was later issued again has a fill known, so re-issues raise the ticket counts and add nothing to the sum of R.
- The 5 settled tickets sum to +0.43R (2 wins, 3 losses, 0 breakeven). Below 20 settled tickets the record prints no rate.
- The tickets were sized against 3 model accounts: $10,000 at 0.5% risk (2 tickets, 1 settled, +0.41R, +$2.24 in model dollars); $2,000 at 0.5% risk (8 tickets, 1 settled, +3.02R, +$5.25 in model dollars); $30,000 at 0.5% risk (22 tickets, 3 settled, -3.00R, -$90.63 in model dollars).
- A sum of R is not a sum of dollars: R counts each ticket as one unit whatever its size. The settled tickets sum to +0.43R and to -$83.14 in model dollars.
- 3 settled tickets ended on a stop. As the model books them, a stop first reached inside a session at exactly the stop price, the sum is -3.00R (-$90.63). With the same exits at the stop day's close it is -4.66R (-$140.78): what holding to the close would have been, not a fill estimate. At the stop day's low, a worst-case bound, it is -5.78R (-$174.64).
- Under those readings the settled sum is +0.43R as booked, -1.23R at the closes and -2.35R at the lows.
- VIK 2026-11-04: the retained minute bars first reach the stop at 09:58 ET, in a minute that opened at $88.26 with a low of $88.09; at that low the ticket reads -1.03R.
- 2 settled tickets held 1 share and sold it whole at the half-sale step, because 1 share cannot be halved: SN +0.41R, EXEL +3.02R. Walked over the same bars at 2 shares: SN +0.22R, EXEL +2.62R. With those readings the settled sum is -0.16R.
- 1 ticket is uncertain: the bars cannot say whether it filled, and it is in no sum. MCS 2026-10-28 reads -0.91R if filled at its $28.75 limit and -0.88R if filled at its $28.47 trigger. These are bounds, not results.
- 3 counted tickets were withdrawn by a later run of their own session and stay in the record and in these counts: MG 2026-10-08, SN 2026-10-08 (settled, +0.41R), ZIM 2026-10-09.
- Model-record block (version 1): 32 tickets; settled 5, open 0, pending 2, uncertain 1, not_filled 20, unmeasured 4, unreadable 0, unscored 0; sum of R 0.43. Computed by the evening run from that run's fetched bars; its ticket count, bucket counts and sum of R are held to the record's scorecard, the rest is carried as computed.
- Model record, definitions: A ticket is one night's order for one stock. The scorecard counts every retained ticket once.
- Model record, definitions: A setup is a chain of tickets of one ticker and kind: a ticket continues the chain when it was issued within 5 sessions after the ticket before it and that one has no fill known (not filled, awaiting its first session, or without bars). A setup's bucket is its last ticket's.
- Model record, definitions: An era is the tickets sized against one model account (equity and risk percent).
- Model record, definitions: R is a settled ticket's model result over its risk at the model entry (the entry less the published stop, on the whole position), every sale weighted by the whole shares it sold. It counts each ticket as one unit whatever its size.
- Model record, definitions: Model dollars are a settled ticket's sale prices less its model entry, times the shares sold.
- Model record, limits: A model from bars alone, not a brokerage record: no fees, spread, slippage, tax or real execution is measured, and nothing here knows what anyone holds.
- Model record, limits: Minute bars are retained only for a first day the daily bar could not place, so a stop day usually has its daily bar alone and its range stays between that day's low and the stop.
- Model record, limits: A ticket's account is the publishing record's own, the previous brief's for the same evidence id, or the seed read off the publications in git; an account none of them gives is not guessed.
- Model-record tables: not printed here, to keep this file within its bound; brief.json carries every one.
- Pick ledger (picks.json): 32 picks over 27 distinct tickers; repeated: MFIC x4, OGN x2, UTZ x2; by kind anticipation 29, burst 3; by regime at the pick yellow 32; picks in the scorecard window 32 against 32 plans counted. A pick is one published model ticket; the same stock listed on several nights is several picks, and each counts as its own plan in the scorecard. Picks made under different archived accounts are sized differently; a pick carries its shares, not the account it was sized for.

| picked | ticker | kind | regime | shares | trigger | limit | stop |
|---|---|---|---|---|---|---|---|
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

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-11-25, 13 days before the measured session 2026-12-08. 1 of 6 unresolved entries are past their review date: ZIM 6 days. Each stays blocked for a SpicyStock ticket; this record does not establish its current status. None of the 427 listed rows (412 bursts, 5 setting up, 10 also quiet) is in the registry. A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 427 listed names, an earnings date was read for 30 and SEC filings for 35 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2026-12-17); PRTH (cash_acquisition, announced 2026-09-21, review due 2026-12-17); ARX (cash_acquisition, announced 2026-08-13, review due 2026-12-17); BWIN (cash_acquisition, announced 2026-09-14, review due 2026-12-17); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2026-12-02); CCC (cash_acquisition, announced 2026-10-15, review due 2026-12-17).
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `checked`; 2 ticket rows; 392 of 427 listed names had nothing read (an earnings date read for 30, SEC filings for 35).
- Not checked by SpicyStock: company news and press releases, announced earnings dates, offerings and shelf takedowns, FDA and trial dates, halts outside the morning check, delisting notices beyond 8-K item 3.01 on the names checked, index changes, lockup expiries, ex-dividend dates.

## 12. Rules

- Rules digest `0424315f7649`; without the universe membership identity `68b9425552cc` (membership identity `9a1948f24e045a52`): the record's digest nests the universe membership identity, so it moves on any night the selection's membership moves; `digest_without_membership` is the same digest with that identity removed, and moves only when an archived rule changes.
- pipeline: trade_grades ["A+", "A"], yellow_grades ["A+"], max_reads 12, reader_policy "accepted_required_v1", reader_refusal_fraction 0.25, reader_refusal_min 1, stale_tolerance_fraction 0.01, stale_sessions_max 5, min_coverage_fraction 0.5
- plan: entry_below_pct 2.0, entry_above_pct 4.0, skip_gap_pct 8.0, entry_window_minutes 30, assumed_slippage_pct 1.0, limit_rule "stop_constrained", sizing_basis "order_limit", max_stop_pct 4.0, ideal_stop_pct 2.0, stop_risk_multiplier 0.5, gain_ceiling_pct 15.0, extension_hazard_pct 20.0, hazard_multiplier 0.5, sell_half_pct 8.0, abnormal_day_pct 10.0, gap_exit_pct 20.0, sell_half_day 3, no_progress_day 3, trail_from_day 3, final_exit_day 5, allocation_policy "combined_stages_reserved_principal_v1"
- admission: version 1, policy "burst_route_or_dollar_expansion_v1"
- grading: reader_request_version 3
- record: scorecard_min_plans 20, scorecard_sessions 60

## 13. Bounds

- brief.json: 20 candidates in detail, 0 compact, 0 moved to the tail for size. Tickets and reviewed names are always detailed; of the rest, in the stated order, the largest multiple of 4 (or all) is detailed that keeps brief.json within 250000 bytes, and the others are compact rows; only if none can be detailed are compact rows cut, to the largest multiple of 10 that fits, the rest moving to the research tail.
- This file: 11 in detail, 9 compact rows, 0 compact rows left out, 0 research-tail names not named; reviewed names in their short form: no; model-record tables printed: no. Rule: tickets and reviewed names always in detail; then, to stay within 80000 bytes, the model-record tables are given up first, then the other names' detail (largest multiple of 2 that fits), then tail names (multiple of 50), then the reviewed names' check measurements and all but a cut reason of their reader sentences (the short form), then compact rows (multiple of 5); brief.json carries what this file leaves out.
- Research tail: 392 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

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
