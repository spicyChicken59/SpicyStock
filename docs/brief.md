# SpicyStock daily brief: measured Wed 9 Dec 2026, plans for Thu 10 Dec 2026

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate YELLOW: size multiplier 0.5; 2 published model tickets for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "No new burst tickets. Reader review incomplete."

## 1. Identity and binding

- Measured session: 2026-12-09 (open); plans are for **2026-12-10**, entry window 2026-12-10T09:30:00-05:00 to 2026-12-10T10:00:00-05:00 (America/New_York), full session closes 2026-12-10T16:00:00-05:00.
- Published 2026-12-09T23:20:48.333250+00:00 (run 48429427882, evening); rules version `fff20eaae6d1`.
- Canonical record `data.json`: 11,658,277 bytes, SHA-256 `ca919dd4edd22b14c3891a96d61fe6c4b766cd209972ffdb7c37bcc81901c23c`.
- `picks.json`: 44,551 bytes, SHA-256 `51ed899c00e5b76c8e784708d1756ac5a016fc60a75a9ffd374be946ae380e8f`.
- This file renders `brief.json` (232,271 bytes, SHA-256 `8d8bd00734acea80a83acce82b09cb7a89a3f0747e4a82282fceef4156119839`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/48429427882.

## 2. Service state

- Run status: **ok**; problems: none; mail delivered.
- Delivery: Published 6:20 PM ET on Wed 9 Dec, 125.8 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Thu 10 Dec, 9:30 AM ET). (slot `after_primary`, 125.8 minutes after completion).
- Next publication (`service.expected`): the next session is 2026-12-10; it completes at 2026-12-10T16:15:00-05:00; primary slot 2026-12-10T18:16:00-05:00; retry slot 2026-12-10T20:16:00-05:00; recovery limit 2026-12-11T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2026-12-10; entry window 2026-12-10T09:30:00-05:00 to 2026-12-10T10:00:00-05:00; the morning collection starts at 2026-12-10T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-12-09T23:20:48.333250+00:00; 4,727 of 4,745 intended stocks ready (acceptance `degraded`); 3,492 measured, 17 stale.
- Stale tolerance: `tolerated` (17 stale against a limit of 47). Stale: APLM, BEBE, BGM, BRLS, CHNR, DIT, INTJ, KELYB, LEGO, LUD, MGRT, OPTT, PFX, PHOE, PLUT, RPID, SENEB.
- Seed: None of the 17 stale stocks is on the seed alone; each is in the directory this run selected from.
- Follow-up: The 2026-12-08 publication's 14 stocks without a 2026-12-08 bar, read again from this run's split-adjusted fetch: 14 now carry a 2026-12-08 bar (14 with zero volume); 8 would not have been listed; 6 fall under the $3 session-close policy. A late bar is the bar the provider served at this run's check; it never becomes a signal, plan or ticket.
- Minute bars: No plan's first day needed its minute bars tonight; minute bars are retained for 7 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-12-09T23:20:48.333250+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 2 of 2 reads accepted, verdict `complete`. Chart reader cost: 2 calls for 2 names, 2 replies; 17,240 input tokens (9,120 uncached, 4,060 written to the cache, 4,060 read from it) and 983 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 0 feasible, 2 requested of 12; selected: PFGC (research_ranked), VRA (research_rotating).
- Admission: 712 reaction candidates, 294 admitted to the trade band and the chart reads (259 by the 4% scan, 35 by the dollar scan on a range-expansion, higher-volume day); 418 came through the dollar scan alone without one and are research only. Of the 123 mechanical A-band names without a veto, 50 are admitted and 73 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `checked`): Earnings, estimated from SEC results filings for 2 tickets: 2 already reported this quarter. An estimate warns and never withholds a ticket. SEC current reports (8-K) in the 14 days before the signal or since: 2 with other items only; a material item names a kind of event and withholds nothing.
- Candidate checks (flags only) for 65 of 65 names: 2 tickets, 3 listed setups, 2 reviewed bursts, 48 discovery-admitted A+/A bursts, 10 also-quiet coils. SEC merger, tender or deal filings flagged for 10 (ITT, CVEO, FWDI and 7 more); a material 8-K item for 3 (ITT, CVEO, UAL); earnings reported after the signal, estimated in or near the hold window, or overdue for 7 (FWDI, IA, MU and 4 more); the iex bar differs past the cross-check tolerance (a flag, no block) for 55 (IDXX, IIIV, PLMR and 52 more). Unknown, and unknown is never clear: the earnings date of 18. A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a YELLOW market: 712 reaction candidates discovered, 0 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 709 mechanical grade below the regime's admitted band, 3 dollar scan alone, without a range-expansion, higher-volume day. Anticipation: 1000 momentum names, 398 quiet, 27 passing the coil checks, 5 listed, 2 tickets. Listed setups stopped at: 3 ticket withheld: stop rule at the limit. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: BMRN came closest at A+ 10.0: dollar scan alone, without a range-expansion, higher-volume day: research only, no ticket and no chart read.

## 3. Market regime

- Verdict **YELLOW** for 2026-12-09: size multiplier 0.50; grades the regime admits to a ticket: A+. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: 10-session ratio 1.46 (1609 up, 1102 down) < 2.0: not an ideal time for swing longs
- Recorded reason: up 50% in a month: 16 > the scaled hot mark of 10.7 (20 of 6,500): high bullishness, a pullback is likely
- Counts over 3,492 measured stocks (4,745 intended, 4,727 with a session bar, 1,235 under the $3.00 session close floor): up 4% 259, down 4% 68; up/down 25% in a quarter 795/794; up/down 25% in a month 73/132; up/down 50% in a month 16/18; up/down 13% in 34 days 1,221/1,232; 42.6% above the 40-day average.
- Ratios: 5-session 0.88 (692 up, 786 down, unrounded 0.8804); 10-session 1.46 (1,609 up, 1,102 down, unrounded 1.4601). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 3,492 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 68 | at or over | 376.1 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 1.46 | under | 1 | 1, not scaled | no | no | no |
| ratio_5d_red | red | ratio_5d 0.88 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | no | no | no |
| ratio_10d_yellow | yellow | ratio_10d 1.46 | under | 2 | 2, not scaled | yes | yes | no |
| up50_month_hot | yellow | up50_month 16 | over | 10.7 | 20 of 6,500 | yes | yes | no |

- GREEN needs all five rules quiet: fewer than 376.1 names down 4% today (it is 68); a 10-session ratio at or over 2 (it is 1.46: 1,609 up against 1,102 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 0.88, with 68 down against 259 up); and no more than 10.7 names up 50% in a month (it is 16).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: no (the 10-session ratio is 0.46 from the red line and -0.54 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-11-25 179/49 r10 0.49; 2026-11-27 39/5 r10 0.54; 2026-11-30 297/128 r10 0.65; 2026-12-01 237/65 r10 0.88; 2026-12-02 165/69 r10 1.02; 2026-12-03 177/129 r10 1.05; 2026-12-04 86/161 r10 1.21; 2026-12-07 68/308 r10 1.72; 2026-12-08 102/120 r10 1.38; 2026-12-09 259/68 r10 1.46.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $1,865.23 of the configured $30,000.00; 3 of 4 slots (1 open model plan); $1,043.01 reserved for unfinished model plans.
- Cut: IIIV (anticipation, withheld): ticket withheld: at the $20.91 limit, the highest fill the ticket permits, the stop $20.01 is 4.3% away, past his 4% line; the setup stands, the ticket does not
- Cut: PLMR (anticipation, withheld): ticket withheld: at the $175.91 limit, the highest fill the ticket permits, the stop $168.30 is 4.33% away, past his 4% line; the setup stands, the ticket does not
- Cut: ITT (anticipation, withheld): ticket withheld: at the $236.27 limit, the highest fill the ticket permits, the stop $226.49 is 4.14% away, past his 4% line; the setup stands, the ticket does not

## 5. Published model tickets (2)

Every ticket here is a MODEL ticket sized for the model account in section 4; SpicyStock places no order. Order kind `buy_stop_limit_oto`: a day buy stop-limit whose fill triggers a good-til-cancelled sell stop (one-triggers-the-other). The record's action word is a legacy word for an eligible ticket and never means a market-on-open order: the order is `order_as_written`. Where the buy stop is `equal` the last close, a broker takes a buy stop only above the current price, so the order can be entered as written only while the stock trades under its last close. Price states are the words of the morning receipt's rows[].price_checks: where a price sits against the ticket's lines, never an entry or a cancellation instruction. The dated lines are the model's own schedule.

### IDXX · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 1 IDXX stop-limit: stop $730.57 limit $737.88, day · OTO sell 1 IDXX stop-loss $714.22 GTC`
- levels (record): trigger $730.57; limit $737.88; stop $714.22 (lowest low of the last 3 sessions, 3.21% under the limit); gap check above $733.86; sell-half $789.02; risk a share at the limit $23.66; model size 1 shares, $737.88 cost, $23.66 risk (multiplier 0.25); at full size 3 shares, $2,213.64.
- Order entry: kind `buy_stop_limit_oto`; 1 shares; last close $719.47; the buy stop is `above` the last close; an open over $733.86 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $719.47 (over $733.86) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $714.22; `below_entry_floor` over $714.22 to under $730.57; `within_published_band` from $730.57 through $737.88; `above_limit` over $737.88.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $719.47
- Sizing: sized at the $737.88 limit, the highest fill the ticket permits: 1 shares put $23.66 between that fill and the $714.22 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $714.22), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $737.88 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $737.88 later in the day: cancel it rather than let it.
- Term: The sell stop at $714.22 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-10): buy only if it trades through $730.57 (limit $737.88) in the first 30 minutes; the sell stop at $714.22 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-10): if same or next day, the price reaches $789.02 (+8% from $730.57): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-10): at the close of day 1: the stop rises to the entry day's low if that is above $714.22.
- Day 2 (2026-12-11): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-14): at the day 3 close: sell at least half at the close. If day 3 closes at or below $730.57: exit: no follow-through.
- Day 4 (2026-12-15): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-16): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: This quarter's results were filed 2 Nov 2026; the next earnings report is not estimated inside this ticket's hold window Thu 10 Dec–Wed 16 Dec (an inference from filing history, not clearance).
- SEC current reports: Recent SEC current reports: 1 (8-K) filed in the 14 days before the signal or since, items 8.01 (Other Events), 9.01 (Financial Statements and Exhibits); of those read, none is a material agreement (1.01), a bankruptcy (1.03), a completed acquisition or disposition (2.01), a delisting notice (3.01) or a change in control (5.01). SEC filings are not news coverage.

### AWK · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 7 AWK stop-limit: stop $159.46 limit $161.05, day · OTO sell 7 AWK stop-loss $155.89 GTC`
- levels (record): trigger $159.46; limit $161.05; stop $155.89 (lowest low of the last 3 sessions, 3.20% under the limit); gap check above $160.31; sell-half $172.22; risk a share at the limit $5.16; model size 7 shares, $1,127.35 cost, $36.12 risk (multiplier 0.25); at full size 14 shares, $2,254.70.
- Order entry: kind `buy_stop_limit_oto`; 7 shares; last close $157.17; the buy stop is `above` the last close; an open over $160.31 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $157.17 (over $160.31) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $155.89; `below_entry_floor` over $155.89 to under $159.46; `within_published_band` from $159.46 through $161.05; `above_limit` over $161.05.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $157.17
- Sizing: sized at the $161.05 limit, the highest fill the ticket permits: 7 shares put $36.12 between that fill and the $155.89 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $155.89), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $161.05 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $161.05 later in the day: cancel it rather than let it.
- Term: The sell stop at $155.89 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-10): buy only if it trades through $159.46 (limit $161.05) in the first 30 minutes; the sell stop at $155.89 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-10): if same or next day, the price reaches $172.22 (+8% from $159.46): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-10): at the close of day 1: the stop rises to the entry day's low if that is above $155.89.
- Day 2 (2026-12-11): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-14): at the day 3 close: sell at least half at the close. If day 3 closes at or below $159.46: exit: no follow-through.
- Day 4 (2026-12-15): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-16): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: This quarter's results were filed 28 Oct 2026; the next earnings report is not estimated inside this ticket's hold window Thu 10 Dec–Wed 16 Dec (an inference from filing history, not clearance).
- SEC current reports: Recent SEC current reports: 2 (8-K) filed in the 14 days before the signal or since, items 8.01 (Other Events), 9.01 (Financial Statements and Exhibits); of those read, none is a material agreement (1.01), a bankruptcy (1.03), a completed acquisition or disposition (2.01), a delisting notice (3.01) or a change in control (5.01). SEC filings are not news coverage.

## 6. Admitted trade-band candidates (50 of 123 in the band; 712 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2026-12-10, day 2 = 2026-12-11, day 3 = 2026-12-14, day 4 = 2026-12-15, day 5 = 2026-12-16. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 67 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (8 of 50 listed: every ticket and reviewed name, then the first 6 others)

### PFGC · Performance Food Group Company Common Stock · rank 123 · A 9.00, final B · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $112.04 (1.49% from $110.40), open $110.28, high $112.60, low $109.80; volume 1,277,700 (1.32x the prior session, 0.83x its 50-session average), dollar volume $143.2M; 1.4% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.4 · **L** er=0.29 r2=0.87 leg_sessions=58 leg_gain_pct=25.5 · **Y+** breakouts_in_move=0 sessions_since_move_start=60 gain_since_move_start_pct=25.9 · **N** prior_day_pct=-0.4 prior_range_pct=2.1 negative=yes narrow=no median_range_pct=2.1 · **C~** base_sessions=2 breakdowns=0 bursts_in_base=0 giveback=0.21 tightness=0.92 base_volume_vs_leg=0.6 base_volume_vs_avg=0.61 · **H** close_pos=0.8 close_above_open=yes · **RE+** vs_prior_5=1 vs_prior_10=1 bar_range_pct=2.5 · **VOL** volume_vs_prior=1.32 volume_vs_avg50=0.83 volume_rank_60=32 cv_required=no. Base 2026-12-07 to 2026-12-08, $108.29 to $113.44; extension: close 1.4% vs its 20-SMA, 0.9% over 20 sessions; prior breakouts worked 1 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, B 7.5 (research_ranked); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The mechanical grade is A but the consolidation is only two bars, which is outside Bonde's 3–20 session minimum and recorded as a PARTIAL on C; visually the base region (Dec 7–8) shows just two narrow candles that barely constitute a recognizable consolidation pattern. The prior leg is long at 58 sessions with a low ER of 0.29, meaning the advance was not particularly smooth despite a high R2, and the signal bar's range expansion just barely ties the prior 5 and 10 bars at exactly 1.0x rather than exceeding them. Volume is below the 50-session average at 0.83x and ranks only 32nd of the last 60 sessions, which is ordinary rather than compelling.
  - Reader's main risk (commentary): A two-session base is too shallow to establish genuine institutional accumulation, and any weakness at tomorrow's open would leave no meaningful consolidation floor to lean against.
  - Reader's entry note (not the ticket): Skip if the open is below the Dec 8 close or if the first 30 minutes show no buying interest above 111.50, as the two-bar base offers no reliable support level.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $112.15; limit $114.37; stop $109.80 (burst_low, 4.00% under the limit); day-2 line $116.52; skip if it opens under $109.80; sell-half $122.21; risk a share at the limit $4.57; model size 8 shares, $914.96 cost, $36.56 risk (multiplier 0.25); at full size 16 shares, $1,829.92.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### VRA · Vera Bradley Inc. Common Stock · rank 423 · A 8.00, final skip · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $5.29 (10.67% from $4.78), open $4.76, high $5.29, low $4.71; volume 755,219 (1.48x the prior session, 1.50x its 50-session average), dollar volume $4M; -11.1% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-9.3 · **L+** er=0.55 r2=0.94 leg_sessions=43 leg_gain_pct=156.9 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=10.7 · **N** prior_day_pct=-9.3 prior_range_pct=12.3 negative=yes narrow=no median_range_pct=6.9 · **Cx** base_sessions=18 breakdowns=4 bursts_in_base=2 giveback=0.67 tightness=1.2 base_volume_vs_leg=0.54 base_volume_vs_avg=0.88 · **H+** close_pos=1 close_above_open=yes · **REx** vs_prior_5=0.89 vs_prior_10=0.89 bar_range_pct=11 · **VOL** volume_vs_prior=1.48 volume_vs_avg50=1.5 volume_rank_60=6 cv_required=no. Base 2026-11-12 to 2026-12-08, $4.67 to $8.36; extension: close -11.1% vs its 20-SMA, -34.0% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, skip 4.5 (research_rotating); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The base is visibly a declining structure: from the November peak near $8.36 the shaded consolidation region shows a staircase of lower highs and lower lows with four recorded 4% breakdowns, a giveback of 0.67 of the prior leg, and tightness of 1.2 — the box is not a quiet pause but a distribution phase. The RE check also fails (burst bar is only 89% of the widest prior-5 bar), meaning the signal day itself lacks the range expansion that defines a momentum burst. Together these two hard FAILs make the plan structurally unsound.
  - Reader's main risk (commentary): The base is a downtrend with repeated breakdowns, not a consolidation, so any follow-through is likely to be absorbed by overhead supply from the entire November–December decline.
  - Reader's entry note (not the ticket): Skip if the open is below the burst-day close of $5.29 or if the first 30 minutes show a fade back toward the prior-day range, confirming the base breakdown pattern continues.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $5.31; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $5.50; skip if it opens under $5.18.
- Plan rule refusal: ticket withheld: no limit above the $5.31 buy stop keeps a stop inside his 4% line — the burst day's low $4.71 caps the limit at $4.90, at or under that buy stop; the bar's midpoint $5.00 caps the limit at $5.20, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### NCLH · Norwegian Cruise Line Holdings Ltd. Ordinary Shares · rank 11 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $19.07 (5.07% from $18.15), open $18.14, high $19.12, low $18.07; volume 14,740,236 (1.55x the prior session, 0.75x its 50-session average), dollar volume $281.1M; 6.4% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.49 · **L** er=0.23 r2=0.75 leg_sessions=53 leg_gain_pct=35.6 · **Yx** breakouts_in_move=3 sessions_since_move_start=57 gain_since_move_start_pct=35.1 · **N+** prior_day_pct=-0.49 prior_range_pct=2.5 negative=yes narrow=no median_range_pct=3.5 · **C** base_sessions=4 breakdowns=0 bursts_in_base=0 giveback=0.27 tightness=0.78 base_volume_vs_leg=0.56 base_volume_vs_avg=0.58 · **H+** close_pos=0.95 close_above_open=yes · **RE** vs_prior_5=1.25 vs_prior_10=0.71 bar_range_pct=5.5 · **VOL** volume_vs_prior=1.55 volume_vs_avg50=0.75 volume_rank_60=48 cv_required=no. Base 2026-12-03 to 2026-12-08, $18.00 to $19.60; extension: close 6.4% vs its 20-SMA, 3.0% over 20 sessions; prior breakouts worked 0 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $19.09; limit $19.36; stop $18.59 (half_range, 3.98% under the limit); day-2 line $19.83; skip if it opens under $18.69; sell-half $20.80; risk a share at the limit $0.77; model size 48 shares, $929.28 cost, $36.96 risk (multiplier 0.25); at full size 97 shares, $1,877.92.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### TBBB · BBB Foods Inc. Class A Common Shares · rank 13 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $66.22 (2.24% from $64.77), open $64.73, high $66.22, low $63.55; volume 1,278,915 (1.46x the prior session, 1.22x its 50-session average), dollar volume $84.7M; -1.2% over its 20-session average; route dollar (dollar_expansion); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-3.34 · **L+** er=0.47 r2=0.86 leg_sessions=54 leg_gain_pct=44.2 · **Yx** breakouts_in_move=2 sessions_since_move_start=59 gain_since_move_start_pct=31.4 · **N** prior_day_pct=-3.34 prior_range_pct=3.5 negative=yes narrow=no median_range_pct=2.5 · **C** base_sessions=16 breakdowns=0 bursts_in_base=0 giveback=0.27 tightness=0.96 base_volume_vs_leg=1.23 base_volume_vs_avg=1.03 · **H+** close_pos=1 close_above_open=yes · **RE+** vs_prior_5=1.14 vs_prior_10=1.08 bar_range_pct=4 · **VOL** volume_vs_prior=1.46 volume_vs_avg50=1.22 volume_rank_60=17 cv_required=no. Base 2026-11-16 to 2026-12-08, $64.31 to $70.26; extension: close -1.2% vs its 20-SMA, -2.4% over 20 sessions; prior breakouts worked 2 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $66.29; limit $67.58; stop $64.88 (half_range, 4.00% under the limit); day-2 line $68.87; skip if it opens under $64.90; sell-half $72.23; risk a share at the limit $2.70; model size 13 shares, $878.54 cost, $35.10 risk (multiplier 0.25); at full size 27 shares, $1,824.66.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### AAL · American Airlines Group Inc. Common Stock · rank 16 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $12.10 (4.85% from $11.54), open $11.51, high $12.12, low $11.47; volume 70,788,412 (1.05x the prior session, inside the near-volume band, 1.15x its 50-session average), dollar volume $856.5M; -4.4% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.54 · **L+** er=0.42 r2=0.82 leg_sessions=17 leg_gain_pct=20.8 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=4.9 · **N** prior_day_pct=-1.54 prior_range_pct=5.5 negative=yes narrow=no median_range_pct=3.1 · **Cx** base_sessions=19 breakdowns=3 bursts_in_base=1 giveback=1.15 tightness=1.12 base_volume_vs_leg=0.92 base_volume_vs_avg=0.97 · **H+** close_pos=0.97 close_above_open=yes · **REx** vs_prior_5=0.98 vs_prior_10=0.93 bar_range_pct=5.4 · **VOL** volume_vs_prior=1.05 volume_vs_avg50=1.15 volume_rank_60=17 cv_required=no. Base 2026-11-11 to 2026-12-08, $11.22 to $14.36; extension: close -4.4% vs its 20-SMA, -14.2% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $12.12; limit $12.28; stop $11.79 (half_range, 3.99% under the limit); day-2 line $12.58; skip if it opens under $11.86; sell-half $13.20; risk a share at the limit $0.49; model size 76 shares, $933.28 cost, $37.24 risk (multiplier 0.25); at full size 153 shares, $1,878.84.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### AEM · Agnico Eagle Mines Limited Common Stock · rank 20 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $185.25 (2.98% from $179.89), open $182.38, high $185.53, low $176.46; volume 2,239,643 (1.15x the prior session, 1.06x its 50-session average), dollar volume $414.9M; 8.1% over its 20-session average; route dollar (dollar_expansion); flags foreign.
- Checks: **2+** up_run=0 up_closes=1 prior_day_pct=0.12 · **L+** er=0.85 r2=0.92 leg_sessions=7 leg_gain_pct=21.4 · **Y+** breakouts_in_move=0 sessions_since_move_start=12 gain_since_move_start_pct=22.4 · **N** prior_day_pct=0.12 prior_range_pct=1.8 negative=no narrow=yes median_range_pct=3 · **Cx** base_sessions=20 breakdowns=5 bursts_in_base=2 giveback=1.34 tightness=1.07 base_volume_vs_leg=0.9 base_volume_vs_avg=1.16 · **H+** close_pos=0.97 close_above_open=yes · **RE** vs_prior_5=1.58 vs_prior_10=0.55 bar_range_pct=4.9 · **VOL** volume_vs_prior=1.15 volume_vs_avg50=1.06 volume_rank_60=17 cv_required=no. Base 2026-11-10 to 2026-12-08, $147.80 to $202.24; extension: close 8.1% vs its 20-SMA, -2.7% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions); first leg of 21.4% in 7 sessions: his '15% plus in 10 days or less'.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $185.44; limit $188.54; stop $181.00 (half_range, 4.00% under the limit); day-2 line $192.66; skip if it opens under $181.54; sell-half $202.07; risk a share at the limit $7.54; model size 4 shares, $754.16 cost, $30.16 risk (multiplier 0.25); at full size 9 shares, $1,696.86.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### AEP · American Electric Power Company Inc. Common Stock · rank 21 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $127.67 (1.17% from $126.19), open $125.76, high $128.06, low $124.45; volume 5,362,665 (2.16x the prior session, 1.50x its 50-session average), dollar volume $684.7M; -0.1% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.69 · **L+** er=0.42 r2=0.94 leg_sessions=27 leg_gain_pct=10.8 · **Y+** breakouts_in_move=0 sessions_since_move_start=53 gain_since_move_start_pct=8.6 · **N** prior_day_pct=-1.69 prior_range_pct=1.8 negative=yes narrow=yes median_range_pct=1.6 · **Cx** base_sessions=26 breakdowns=0 bursts_in_base=0 giveback=0.55 tightness=1.13 base_volume_vs_leg=1.02 base_volume_vs_avg=1.01 · **H** close_pos=0.89 close_above_open=yes · **RE+** vs_prior_5=1.4 vs_prior_10=1.4 bar_range_pct=2.8 · **VOL** volume_vs_prior=2.16 volume_vs_avg50=1.5 volume_rank_60=9 cv_required=yes. Base 2026-11-02 to 2026-12-08, $123.72 to $132.17; extension: close -0.1% vs its 20-SMA, -0.1% over 20 sessions.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $127.80; limit $129.63; stop $124.45 (burst_low, 4.00% under the limit); day-2 line $132.78; skip if it opens under $125.12; sell-half $139.27; risk a share at the limit $5.18; model size 7 shares, $907.41 cost, $36.26 risk (multiplier 0.25); at full size 14 shares, $1,814.82.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### AU · AngloGold Ashanti PLC Ordinary Shares · rank 25 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $83.90 (3.77% from $80.85), open $82.69, high $84.27, low $80.43; volume 3,215,658 (1.37x the prior session, 1.25x its 50-session average), dollar volume $269.8M; 3.3% over its 20-session average; route dollar (dollar_expansion); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.2 · **L+** er=0.92 r2=0.93 leg_sessions=7 leg_gain_pct=24.5 · **Y+** breakouts_in_move=0 sessions_since_move_start=12 gain_since_move_start_pct=15.8 · **N** prior_day_pct=-1.2 prior_range_pct=3.6 negative=yes narrow=no median_range_pct=3.2 · **Cx** base_sessions=20 breakdowns=4 bursts_in_base=2 giveback=1.3 tightness=1.19 base_volume_vs_leg=0.83 base_volume_vs_avg=1.08 · **H+** close_pos=0.9 close_above_open=yes · **RE** vs_prior_5=1.28 vs_prior_10=0.53 bar_range_pct=4.6 · **VOL** volume_vs_prior=1.37 volume_vs_avg50=1.25 volume_rank_60=16 cv_required=no. Base 2026-11-10 to 2026-12-08, $71.60 to $100.44; extension: close 3.3% vs its 20-SMA, -10.6% over 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions); first leg of 24.5% in 7 sessions: his '15% plus in 10 days or less'.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $83.98; limit $85.78; stop $82.35 (half_range, 4.00% under the limit); day-2 line $87.26; skip if it opens under $82.22; sell-half $91.52; risk a share at the limit $3.43; model size 10 shares, $857.80 cost, $34.30 risk (multiplier 0.25); at full size 21 shares, $1,801.38.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### 6b. Compact rows (42 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. Every row stopped at stage `grade` (mechanical grade below the regime's admitted band) unless its ticker carries another in brackets. 

| ticker | gain % | vol x | $ vol M | ext % | grade | checks | trigger | limit | stop | sell-half | risk/sh | shares |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CASY | 2.42 | 1.38 | 631.9 | 4.6 | A 8 | 2+ L Y+ N Cx H+ RE+ VOL | 738.65 | withheld | n/a | n/a | n/a | n/a |
| CCCC | 8.49 | 1.26 | 9.3 | 13.9 | A 8 | 2+ L+ Y N+ Cx H+ RE VOL | 3.47 | withheld | n/a | n/a | n/a | n/a |
| CVEO | 4.3 | 1.09 | 3.5 | 1.8 | A 8 | 2+ L+ Y N+ Cx H+ REx VOLx | 34.68 | 34.96 | 33.57L | 37.76 | 1.39 | 26/53 |
| DC | 4.99 | 1.22 | 5.9 | -0.2 | A 8 | 2+ L+ Y+ N Cx H REx VOL | 4.44 | 4.5 | 4.32M | 4.82 | 0.18 | 208/416 |
| EQPT | 6.66 | 1.2 | 38.8 | 12.8 | A 8 | 2+ L+ Y N+ Cx H+ REx VOL | 17.95 | 18.13 | 17.41M | 19.56 | 0.72 | 52/104 |
| EVLV | 5.14 | 1.23 | 12 | 16.9 | A 8 | 2+ L+ Y+ N Cx H+ REx VOL | 5.13 | 5.19 | 4.99M | 5.57 | 0.2 | 187/375 |
| FWDI | 9.57 | 1.1 | 7.5 | -18.5 | A 8 | 2+ L Y+ N Cx H+ REx VOLx | 3.11 | 3.12 | 3M | 3.37 | 0.12 | 312/625 |
| GRRR | 6.5 | 2.15 | 11.8 | -7.6 | A 8 | 2+ L+ Y N Cx H+ RE VOLx | 6.74 | withheld | n/a | n/a | n/a | n/a |
| HY | 4.02 | 1.57 | 13.4 | -8 | A 8 | 2+ L Y N Cx H+ REx VOL | 18.39 | 18.8 | 18.05M | 20.03 | 0.75 | 50/100 |
| IA | 4.33 | 1.17 | 3.2 | 5.3 | A 8 | 2+ L+ Y+ N Cx H RE VOL | 20.76 | 21.22 | 20.38M | 22.63 | 0.84 | 44/89 |
| KMT | 7.53 | 2.37 | 62.4 | 2.1 | A 8 | 2+ L Y N+ Cx H+ RE+ VOL | 23.45 | 23.6 | 22.66M | 25.49 | 0.94 | 39/79 |
| KODK | 7.47 | 2.16 | 13.2 | 0.9 | A 8 | 2+ L+ Y N+ Cx H+ RE+ VOL | 8.22 | 8.3 | 7.97M | 8.94 | 0.33 | 113/227 |
| LXU | 5.05 | 1.17 | 7.5 | 2.5 | A 8 | 2+ L Y N+ Cx H+ RE+ VOL | 10.22 | 10.38 | 9.97M | 11.12 | 0.41 | 91/182 |
| MSB | 8.3 | 1.18 | 2.4 | -2.6 | A 8 | 2+ L+ Y+ N Cx H RE+ VOL | 14.38 | withheld | n/a | n/a | n/a | n/a |
| MU | 11.11 | 1.97 | 36915.7 | 4.8 | A 8 | 2+ L+ Y+ N+ Cx H+ RE+ VOL | 739.82 | withheld | n/a | n/a | n/a | n/a |
| MWH | 4.22 | 5.62 | 312.3 | 2.1 | A 8 | 2+ L Y N+ Cx H REx VOL+ | 28.43 | 28.54 | 27.4L | 30.82 | 1.14 | 32/65 |
| MYRG | 4.64 | 1.62 | 67.9 | 4 | A 8 | 2+ L Y N Cx H+ RE VOLx | 288.73 | 292.18 | 280.5M | 314.63 | 11.68 | 3/6 |
| NEM | 2.89 | 1.5 | 742.9 | 6.2 | A 8 | 2+ L+ Y+ N+ Cx H+ RE VOL | 114.69 | 114.95 | 110.36L | 124.15 | 4.59 | 8/16 |
| NEXA | 4.05 | 1.53 | 8.9 | 0.5 | A 8 | 2+ L+ Y N Cx H REx VOLx | 10.82 | 11.05 | 10.61M | 11.78 | 0.44 | 85/170 |
| NTLA | 5.66 | 1.3 | 46.6 | 5.1 | A 8 | 2+ L+ Y+ N+ Cx H REx VOLx | 11.04 | 11.2 | 10.76M | 12.02 | 0.44 | 85/170 |
| NU | 8.49 | 1.89 | 1539.7 | 5.9 | A 8 | 2+ L+ Y N+ Cx H+ RE VOLx | 13.05 | 13.32 | 12.79M | 14.21 | 0.53 | 70/141 |
| OMER | 10.36 | 1.12 | 16.3 | 1.4 | A 8 | 2+ L Y N+ Cx H+ RE VOLx | 15.25 | withheld | n/a | n/a | n/a | n/a |
| PH | 2.12 | 1.06 | 448.2 | 3.4 | A 8 | 2+ L Y+ N+ Cx H+ RE VOL | 966.87 | 976.72 | 937.66L | 1053.6 | 39.06 | 0/1 |
| PPIH | 25.85 | 5.64 | 10.1 | 20.5 | A 8 | 2+ L Y+ N+ Cx H+ RE+ VOL+ | 33.14 | withheld | n/a | n/a | n/a | n/a |
| PRSU | 5.93 | 1.7 | 16.9 | 0.2 | A 8 | 2+ L Y+ N Cx H+ RE+ VOLx | 51.68 | 51.85 | 49.78M | 56 | 2.07 | 18/36 |
| PXED | 4.04 | 2.77 | 6 | 3.4 | A 8 | 2+ L+ Y+ N Cx H REx VOL+ | 20.13 | 20.59 | 19.77M | 21.93 | 0.82 | 45/91 |
| RFIL | 9.73 | 1.95 | 1.2 | 2.9 | A 8 | 2+ L+ Y N+ Cx H+ RE+ VOLx | 7.35 | withheld | n/a | n/a | n/a | n/a |
| RGLD | 2.72 | 1.07 | 157.1 | 8 | A 8 | 2+ L Y+ N+ Cx H RE VOL | 271.51 | 272.67 | 261.77L | 294.48 | 10.9 | 3/6 |
| ROCK | 5.76 | 1.16 | 15.7 | -1.5 | A 8 | 2+ L+ Y+ N Cx H+ REx VOLx | 29.43 | 29.7 | 28.52M | 32.07 | 1.18 | 31/63 |
| RUN | 5.82 | 1.38 | 75 | -1.5 | A 8 | 2+ L+ Y+ N Cx H RE VOLx | 7.29 | 7.39 | 7.1M | 7.93 | 0.29 | 129/258 |
| SEI | 6.13 | 1.1 | 106.8 | 6.9 | A 8 | 2+ L Y N+ Cx H+ REx VOLx | 68.97 | 69.15 | 66.39M | 74.68 | 2.76 | 13/27 |
| SKM | 4.07 | 1.65 | 77.6 | 3.3 | A 8 | 2+ L+ Y+ N+ Cx H RE VOL | 31.23 | 31.93 | 30.66M | 34.03 | 1.27 | 29/59 |
| SKYW | 5.64 | 1.25 | 29.2 | -0.7 | A 8 | 2+ L+ Y+ N Cx H+ REx VOLx | 80.97 | 82.11 | 78.83M | 88.24 | 3.28 | 11/22 |
| SMTC | 4.08 | 1.11 | 125.6 | -0.3 | A 8 | 2+ L Y+ N+ Cx H+ REx VOLx | 104.15 | 105.6 | 101.38M | 113.5 | 4.22 | 8/17 |
| STRZ | 5.61 | 1.27 | 3.2 | 1.4 | A 8 | 2+ L+ Y N+ Cx H+ REx VOL | 25.25 | 25.54 | 24.52M | 27.51 | 1.02 | 36/73 |
| TSAT | 7.11 | 2.18 | 8.8 | 9.8 | A 8 | 2+ L+ Y+ N+ Cx H+ REx VOL | 48.55 | 48.83 | 46.88M | 52.74 | 1.95 | 19/38 |
| UAL | 5.2 | 1.36 | 595.6 | -0.9 | A 8 | 2+ L+ Y N Cx H+ RE+ VOL | 106.43 | 107.79 | 103.48M | 115.97 | 4.31 | 8/17 |
| VOR | 11.93 | 1.82 | 41.4 | 17 | A 8 | 2+ L+ Y+ N Cx H+ REx VOL | 23.95 | withheld | n/a | n/a | n/a | n/a |
| VOXR | 4.38 | 2.24 | 3.5 | 5.8 | A 8 | 2+ L+ Y N+ Cx H+ RE VOL | 4.55 | 4.61 | 4.43M | 4.95 | 0.18 | 208/416 |
| WDC | 5.56 | 1.34 | 1593 | 4.9 | A 8 | 2+ L+ Y N+ Cx H+ REx VOLx | 315.44 | 317.54 | 304.84M | 342.94 | 12.7 | 2/5 |
| WPM | 3.67 | 2.12 | 300.3 | 11.5 | A 8 | 2+ L+ Y N+ Cx H+ RE VOL | 143.76 | 146.66 | 140.8M | 156.66 | 5.86 | 6/12 |
| WULF | 5.97 | 1.23 | 526.9 | -3.4 | A 8 | 2+ L+ Y N+ Cx H+ REx VOL | 11.21 | 11.29 | 10.84M | 12.19 | 0.45 | 83/166 |

## 7. Research tail (662 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (73): BMRN, JAZZ, LIVN, HON, ALKS, SOLS, BBIO, CAR, CVCO, CWST, PNR, WWD, XNCR, ABBV, ADI, ADUS, AGIO, ALV, ASO, AZO, BCPC, CEG, CRDO, CRUS, CTAS, DBD, DCI, DE, DINO, EEFT, EPAC, EQIX, ETR, FAF, FIX, FTV, GIC, HALO, HCA, HII, HOV, HUBB, IFS, IRM, JBL, KRC, LEA, MCY, MOV, MPC, MSM, NHI, NKE, NOVT, NRG, PBF, PLXS, PRKS, PWR, RBC, RPM, SCL, SMCI, SPG, STM, SXI, TJX, TPR, URBN, URI, VGNT, VLO, VRTS
- mechanical grade B, below the trade band (201): WM, ICE, TW, ALSN, CMG, COMP, DD, ITRI, KNSA, POOL, PTGX, SWIM, TFX, XPO, AN, ASH, CHRW, CPK, CSIQ, DORM, FANG, GOLF, ITW, KARD, LIN, MSTR, NAKA, ONDS, ORLY, PRI, PSX, RACE, SRE, HWM, MAZE, NAVN, PRCH, PSN, IBP, KRYS, AEIS, AEVA, AIP, ALGT, ALK, AMD, AMT, ARW, ARWR, AS, ASST, AVBP, AVGO, AVY, BDC, BHE, BKNG, BNAI, BOOM, BOOT, BXP, BYND, CCI, CHSN, CI, CLS, CMCO, CNI, COCO, COLM, CRH, CRI, CSQR, CVS, DAL, DELL, DFH, DHI, DNTH, DOV, DTIL, ELVA, ENTG, EOLS, ESAB, EXP, EYE, FIVE, FN, FRVO, FSLR, FTAI, FTDR, FTI, GE, GIII, GL, GNRC, GPI, GVA, GWW, HGV, HOOD, HURN, HYMC, IEX, IPGP, JBTM, JLL, JOE, JXN, KEX, KLIC, KN, KNF, KTOS, LASR, LEN, LFUS, LH, LHX, LII, LITE, LOW, LULU, LUMN, MATX, METC, MGRC, MHO, MIND, MLM, MOS, MPWR, MRVL, MRX, MTH, NBIX, NPK, NRIX, NSIT, NTAP, NUE, NUS, NVCT, NXT, NYT, ODFL, ORC, OSIS, OSK, PGEN, PHM, PKG, PLSE, PLTR, POWI, POWL, PPTA, PRME, PSMT, QXO, RGR, RIG, RIOT, RMBS, ROAD, SBAC, SBET, SEPN, SKT, SKY, SLG, SVCO, TANH, TDG, THC, THO, TKR, TOL, TPL, TXN, ULCC, UPBD, USLM, VAC, VC, VCYT, VKTX, VMC, VNO, VRT, VTOL, WAB, WCC, WHD, WMS, WOR, WSM, XGN, YOU
- mechanical grade C, below the trade band (96): ALB, AVTX, CAT, CDNL, CLSK, CORZ, CUE, FCN, FMC, KYTX, LPTH, MPLT, POET, RVMD, RYTM, UCTT, UI, VELO, VMI, ACLS, AMLX, AMRC, ATEX, ATMU, EWTX, GS, MMM, SIG, SITE, SPHR, SPTX, TRAX, WLDN, CR, TGLS, AKAM, TRNS, ABG, ABNB, AEHL, AIR, ANGX, ANRO, ARQ, ARQT, AURA, AVAV, AYI, BE, BURL, CCL, CIEN, CPRI, CSW, CTS, DIOD, DPC, EXE, FERG, GD, GEV, GOVX, HCKT, HE, HPE, HUM, IOND, IRD, KRMN, LBRX, LOAR, LSAK, LYEL, MANE, MNPR, NE, OC, OLLI, ORCL, P, PLAY, PRAX, RCL, RL, SPRY, STFS, SUNB, SYRE, TDY, TPC, U, UNH, VIA, WLFC, WSO, YSS
- quality veto: up_days (14): FWONA, FWONK, DPZ, MA, BATRK, CSCO, HAS, MDLN, TBBK, INSW, AXON, BLSH, MSGE, TKO
- quality veto: not_linear (224): RAL, RTX, ATI, AWI, CPA, FLS, MIR, MSA, TLN, AAOI, ACMR, AEHR, AGX, AMKR, ANDE, ARCB, AUGO, AVIR, AXTI, BCC, BLBD, BTU, CLFD, CMCL, CNC, CNR, COHR, COHU, CORT, DAR, DECK, DK, DLR, DVA, ECG, ELV, EME, EOG, EROC, EXPE, FEIM, FELE, FSS, GLW, GRBK, GTX, HCC, HCI, HUBG, ICHR, INCY, INTC, KLAC, KLAR, LB, LBRT, LE, LECO, LGND, LRCX, MARA, MCHP, MKSI, MOVE, MUSA, MXL, NBIS, NUTX, ON, OTTR, OUST, PARR, RLAY, ROG, ROK, SCCO, SHOO, SIF, SNDK, SNX, SSRM, STLD, STRL, SWBI, SWKS, SXT, TER, UVV, WTS, AIRO, BMNR, BULL, CRWV, DY, LNN, NVDA, Q, ROST, MRCY, TTWO, ACTG, AGCO, AIN, AIT, ALAB, ALM, ALNT, AMAT, AMC, AMR, AMSC, AYA, BAP, BEAM, BWXT, CHEF, CLH, CLYM, CTRI, DOCN, DYN, ENS, EPM, ETN, FFTT, FLEX, FPS, GFS, GLXY, GTE, HONA, HUT, IDCC, IESC, IMAX, IMMR, IREN, JCI, JPM, KALU, KEYS, MAIR, MBX, MOH, MP, MRAM, MTZ, NPO, NVT, NXPI, OCC, PENG, PI, PRM, PURR, QCOM, QUAD, RUM, SAIA, SDRL, SHW, SITM, SPCX, SUJA, TEX, TSEM, TXG, UA, UHS, VSH, VST, WBI, WOLF, ABTC, ANAB, AVT, CHRD, GRML, LSCC, ODC, PBT, TTMI, ABSI, AMG, APO, BLZE, BTDR, BW, CEVA, CHPT, CMI, COIN, CRL, DCO, DXPE, FORM, FRHC, GPOR, HLIO, INBX, KGS, KRSA, MDB, MTSI, NGS, ONTO, PAL, PRIM, PRLB, SANM, SMHI, UMAC, VIRT, WIX, ZBIO, APH, ATRO, ECHO, PDS, VIAV, ACCV, CRCL, FAC, ADTN
- quality veto: up_days, not_linear (3): V, RBLX, SHOP
- mechanical grade skip, below the trade band (51): AGLT, ALG, AMPX, ANT, CBRS, CIFR, CRS, ESE, FLNC, INOD, KWR, NANO, PL, SHAZ, SPXC, STX, TFII, UNF, VIK, VNDA, XE, YARW, ANET, BIIB, QMCO, QNT, RRX, TGTX, CW, USAR, AADX, AMBQ, ARES, BLK, BNED, CHWY, HEI, HRI, MOD, SNPS, DERM, FISN, IONQ, LEU, LGN, MDGL, QUBT, SLS, CHTR, AAON, GYRE

## 8. Setting up (anticipation): 5 listed, 10 also quiet

Of 1,000 momentum names, 398 quiet, 27 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### IIIV · i3 Verticals Inc. Class A Common Stock · listed 1 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $20.31 (-0.05% today); setups TI65; compress 0.66, tight days 5, quiet days 6, volume ratio 0.56, ADR 4.1%, extension 1.03; box $19.59 to $20.68 over 4 sessions (2026-12-04 to 2026-12-09).
- research levels (record; no order is offered at them): trigger $20.70; limit $20.91; stop $20.01 (lowest low of the last 3 sessions, 4.30% under the limit); gap check above $20.72; sell-half $22.36; risk a share at the limit $0.90; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $20.91 limit, the highest fill the ticket permits, the stop $20.01 is 4.3% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $20.31
- Event registry: not_in_registry.

### IDXX · IDEXX Laboratories Inc. Common Stock · listed 2 · TICKET (order and schedule in section 5)

- Measured: close $719.47 (-0.39% today); setups TI65, MDT; compress 0.67, tight days 3, quiet days 7, volume ratio 0.75, ADR 2.4%, extension 1.02; box $714.22 to $729.85 over 4 sessions (2026-12-04 to 2026-12-09).
- Its order, levels, event state and earnings warning are in section 5.

### PLMR · Palomar Holdings Inc. Common stock · listed 3 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $171.43 (0.76% today); setups TI65, MDT; compress 0.71, tight days 3, quiet days 6, volume ratio 0.75, ADR 2.7%, extension 1.04; box $168.30 to $174.00 over 4 sessions (2026-12-04 to 2026-12-09).
- research levels (record; no order is offered at them): trigger $174.17; limit $175.91; stop $168.30 (lowest low of the last 3 sessions, 4.33% under the limit); gap check above $174.86; sell-half $188.10; risk a share at the limit $7.61; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $175.91 limit, the highest fill the ticket permits, the stop $168.30 is 4.33% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $171.43
- Event registry: not_in_registry.

### ITT · ITT Inc. Common Stock · listed 4 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $230.44 (0.64% today); setups TI65; compress 0.62, tight days 4, quiet days 7, volume ratio 1.02, ADR 3.0%, extension 1.05; box $223.54 to $233.70 over 7 sessions (2026-12-01 to 2026-12-09).
- research levels (record; no order is offered at them): trigger $233.93; limit $236.27; stop $226.49 (lowest low of the last 3 sessions, 4.14% under the limit); gap check above $235.05; sell-half $252.64; risk a share at the limit $9.78; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $236.27 limit, the highest fill the ticket permits, the stop $226.49 is 4.14% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $230.44
- Event registry: not_in_registry.

### AWK · American Water Works Company Inc. Common Stock · listed 5 · TICKET (order and schedule in section 5)

- Measured: close $157.17 (-0.23% today); setups TI65; compress 0.65, tight days 5, quiet days 7, volume ratio 0.84, ADR 1.8%, extension 1.03; box $155.89 to $159.30 over 4 sessions (2026-12-04 to 2026-12-09).
- Its order, levels, event state and earnings warning are in section 5.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| PCG | TI65 | 14.33 | 0.75 | 4 | 0.91 | 14.64 | 14.16 | 3.4 | outside the top 5 |
| CART | TI65 | 56.67 | 0.48 | 3 | 0.43 | 57.29 | 56.02 | 2.3 | outside the top 5 |
| AZN | DT/TI65 | 188.46 | 0.68 | 4 | 0.67 | 191.26 | 187.28 | 2.1 | outside the top 5 |
| A | TI65 | 182.74 | 0.75 | 5 | 0.70 | 186.50 | 180.56 | 3.3 | outside the top 5 |
| PBA | TI65 | 52.29 | 0.70 | 5 | 0.58 | 52.57 | 51.61 | 1.9 | outside the top 5 |
| BWIN | DT | 32.20 | 0.37 | 3 | 0.65 | 32.33 | 32.17 | 0.5 | outside the top 5 |
| GCT | DT/TI65/MDT | 70.95 | 0.69 | 5 | 0.72 | 73.18 | 68.85 | 6.3 | stop wider than 4% |
| ASND | TI65 | 273.82 | 0.71 | 6 | 0.83 | 286.42 | 273.23 | 4.8 | stop wider than 4% |
| PEPG | DT/TI65/MDT | 4.32 | 0.70 | 7 | 0.38 | 4.53 | 4.10 | 10.5 | stop wider than 4% |
| ONT | DT/TI65/MDT | 24.22 | 0.71 | 3 | 0.68 | 25.32 | 23.96 | 5.7 | stop wider than 4% |

## 9. Open model plans (10)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.

- **ICE** (anticipation, picked 2026-12-02, yellow): status `not_filled`, day 1; trigger $181.74, limit $183.56, stop $177.07; 5 shares (5 remaining); last close $176.66 on 2026-12-03. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-03): never reached the $181.74 trigger (high $178.03): the day order expired. Nothing to hold."
- **SIGI** (anticipation, picked 2026-12-02, yellow): status `not_filled`, day 1; trigger $105.88, limit $106.94, stop $102.86; 9 shares (9 remaining); last close $102.37 on 2026-12-03. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-03): never reached the $105.88 trigger (high $103.50): the day order expired. Nothing to hold."
- **SYNA** (anticipation, picked 2026-12-02, yellow): status `not_filled`, day 1; trigger $118.11, limit $119.29, stop $115.95; 11 shares (11 remaining); last close $116.00 on 2026-12-03. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-03): never reached the $118.11 trigger (high $116.89): the day order expired. Nothing to hold."
- **MDLZ** (anticipation, picked 2026-12-03, yellow): status `not_filled`, day 1; trigger $67.61, limit $68.29, stop $66.03; 16 shares (16 remaining); last close $66.53 on 2026-12-04. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-04): minute bars: the $67.61 trigger was not reached in the first 30 minutes (its high in them $67.26); the day reached it at 10:23 ET, after the plan cancels the day order. Nothing to hold."
- **ALH** (anticipation, picked 2026-12-04, yellow): status `not_filled`, day 1; trigger $26.70, limit $26.97, stop $25.89; 34 shares (34 remaining); last close $26.00 on 2026-12-07. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-07): never reached the $26.70 trigger (high $26.49): the day order expired. Nothing to hold."
- **DRI** (anticipation, picked 2026-12-04, yellow): status `not_filled`, day 1; trigger $247.07, limit $249.54, stop $239.58; 3 shares (3 remaining); last close $238.34 on 2026-12-07. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-07): never reached the $247.07 trigger (high $245.91): the day order expired. Nothing to hold."
- **PERI** (anticipation, picked 2026-12-04, yellow): status `not_filled`, day 1; trigger $11.37, limit $11.48, stop $11.18; 125 shares (125 remaining); last close $11.31 on 2026-12-07. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-07): never reached the $11.37 trigger (high $11.33): the day order expired. Nothing to hold."
- **MAR** (anticipation, picked 2026-12-07, yellow): status `not_filled`, day 1; trigger $429.82, limit $434.12, stop $422.08; 3 shares (3 remaining); last close $432.09 on 2026-12-08. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-08): minute bars: the $429.82 trigger was not reached in the first 30 minutes (its high in them $427.39); the day reached it at 10:27 ET, after the plan cancels the day order. Nothing to hold."
- **AWK** (anticipation, picked 2026-12-08, yellow): status `not_filled`, day 1; trigger $159.46, limit $161.05, stop $156.49; 8 shares (8 remaining); last close $157.17 on 2026-12-09. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-09): never reached the $159.46 trigger (high $157.81): the day order expired. Nothing to hold."
- **CLX** (anticipation, picked 2026-12-08, yellow): status `hold`, day 1; trigger $114.88, limit $115.89, stop $113.55; 9 shares (9 remaining); last close $114.94 on 2026-12-09. The record's own sentence for its model plan, not an instruction to the reader: "Day 1: hold 9 CLX with the stop at $113.55 (closed $114.94, +0.1%)."

## 10. Model record

- Scorecard: 34 plans in 60 sessions (2026-09-15 to 2026-12-09): 5 settled (2 wins, 3 losses, 0 even), 1 open, 2 pending, 1 uncertain, 21 not filled, 4 unmeasured; sum of R 0.43.
- Readable as a rate: **no** (needs 20 settled); win rate n/a, average R n/a, median R n/a. These are model plans walked on bars, not trades, and no edge is established.
- How it is counted: from bars alone, a model and not a brokerage record: a daily bar books a fill only at the next open at or over the trigger and at or under the limit; a day that reaches the trigger after the open is read again from that session's retained minute bars, which book a fill in the first 30 minutes at the trigger (or the crossing minute's open over it), none after it, and leave a crossing minute that cannot order the fill against the limit or the stop uncertain; without those minutes such a day, whether or not its low also reached the stop, and an open past the limit or under the skip line that could still have filled are uncertain, counted here and in no rate; a fill at the open whose day then reaches the stop is booked at exactly the stop; the published stop is one R on the whole position, every sale weighted by the whole shares it sold; with complete bars, settled by day 5
- The model record counts 34 tickets issued from 2026-10-08 through 2026-12-09: 28 distinct setups, and 6 tickets that issued a setup again on a later night.
- By ticket: 5 settled, 1 open, 2 awaiting first session, 1 uncertain, 21 not filled, 4 missing or stale bars. By setup: 5 settled, 1 open, 2 awaiting first session, 1 uncertain, 16 not filled, 3 missing or stale bars.
- Issued more than once: OGN anticipation 2 times (2026-10-27 to 2026-10-28); MFIC anticipation 4 times (2026-11-09 to 2026-11-13); UTZ anticipation 2 times (2026-11-10 to 2026-11-11); AWK anticipation 2 times (2026-12-08 to 2026-12-09). No ticket that was later issued again has a fill known, so re-issues raise the ticket counts and add nothing to the sum of R.
- The 5 settled tickets sum to +0.43R (2 wins, 3 losses, 0 breakeven). Below 20 settled tickets the record prints no rate.
- The tickets were sized against 3 model accounts: $10,000 at 0.5% risk (2 tickets, 1 settled, +0.41R, +$2.24 in model dollars); $2,000 at 0.5% risk (8 tickets, 1 settled, +3.02R, +$5.25 in model dollars); $30,000 at 0.5% risk (24 tickets, 3 settled, -3.00R, -$90.63 in model dollars).
- A sum of R is not a sum of dollars: R counts each ticket as one unit whatever its size. The settled tickets sum to +0.43R and to -$83.14 in model dollars.
- 3 settled tickets ended on a stop. As the model books them, a stop first reached inside a session at exactly the stop price, the sum is -3.00R (-$90.63). With the same exits at the stop day's close it is -4.66R (-$140.78): what holding to the close would have been, not a fill estimate. At the stop day's low, a worst-case bound, it is -5.78R (-$174.64).
- Under those readings the settled sum is +0.43R as booked, -1.23R at the closes and -2.35R at the lows.
- VIK 2026-11-04: the retained minute bars first reach the stop at 09:58 ET, in a minute that opened at $88.26 with a low of $88.09; at that low the ticket reads -1.03R.
- 2 settled tickets held 1 share and sold it whole at the half-sale step, because 1 share cannot be halved: SN +0.41R, EXEL +3.02R. Walked over the same bars at 2 shares: SN +0.22R, EXEL +2.62R. With those readings the settled sum is -0.16R.
- 1 ticket is uncertain: the bars cannot say whether it filled, and it is in no sum. MCS 2026-10-28 reads -0.91R if filled at its $28.75 limit and -0.88R if filled at its $28.47 trigger. These are bounds, not results.
- 3 counted tickets were withdrawn by a later run of their own session and stay in the record and in these counts: MG 2026-10-08, SN 2026-10-08 (settled, +0.41R), ZIM 2026-10-09.
- Model-record block (version 1): 34 tickets; settled 5, open 1, pending 2, uncertain 1, not_filled 21, unmeasured 4, unreadable 0, unscored 0; sum of R 0.43. Computed by the evening run from that run's fetched bars; its ticket count, bucket counts and sum of R are held to the record's scorecard, the rest is carried as computed.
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

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-11-25, 14 days before the measured session 2026-12-09. 1 of 6 unresolved entries are past their review date: ZIM 7 days. Each stays blocked for a SpicyStock ticket; this record does not establish its current status. 1 of the 727 listed rows (712 bursts, 5 setting up, 10 also quiet) are in the registry: BWIN (also quiet, known_event, not flagged on its row in the record). A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 727 listed names, an earnings date was read for 47 and SEC filings for 65 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2026-12-17); PRTH (cash_acquisition, announced 2026-09-21, review due 2026-12-17); ARX (cash_acquisition, announced 2026-08-13, review due 2026-12-17); BWIN (cash_acquisition, announced 2026-09-14, review due 2026-12-17); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2026-12-02); CCC (cash_acquisition, announced 2026-10-15, review due 2026-12-17).
- Listed and in the registry: **BWIN** (also quiet, `known_event`, not flagged on its row in the record): Known cash-acquisition event: Baldwin announced an acquisition by affiliates of Sequence Holdings and the Dell Family Office for $32.50 per share in cash, expected at announcement to close in the first quarter of 2027. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket. Source: Baldwin to be acquired by Sequence Holdings and Dell Family Office (2026-09-14) https://www.sec.gov/Archives/edgar/data/1781755/000095010326013874/dp253297_ex9901.htm.
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `checked`; 2 ticket rows; 662 of 727 listed names had nothing read (an earnings date read for 47, SEC filings for 65).
- Not checked by SpicyStock: company news and press releases, announced earnings dates, offerings and shelf takedowns, FDA and trial dates, halts outside the morning check, delisting notices beyond 8-K item 3.01 on the names checked, index changes, lockup expiries, ex-dividend dates.

## 12. Rules

- Rules digest `fff20eaae6d1`; without the universe membership identity `68b9425552cc` (membership identity `bfd7cfab4746d481`): the record's digest nests the universe membership identity, so it moves on any night the selection's membership moves; `digest_without_membership` is the same digest with that identity removed, and moves only when an archived rule changes.
- pipeline: trade_grades ["A+", "A"], yellow_grades ["A+"], max_reads 12, reader_policy "accepted_required_v1", reader_refusal_fraction 0.25, reader_refusal_min 1, stale_tolerance_fraction 0.01, stale_sessions_max 5, min_coverage_fraction 0.5
- plan: entry_below_pct 2.0, entry_above_pct 4.0, skip_gap_pct 8.0, entry_window_minutes 30, assumed_slippage_pct 1.0, limit_rule "stop_constrained", sizing_basis "order_limit", max_stop_pct 4.0, ideal_stop_pct 2.0, stop_risk_multiplier 0.5, gain_ceiling_pct 15.0, extension_hazard_pct 20.0, hazard_multiplier 0.5, sell_half_pct 8.0, abnormal_day_pct 10.0, gap_exit_pct 20.0, sell_half_day 3, no_progress_day 3, trail_from_day 3, final_exit_day 5, allocation_policy "combined_stages_reserved_principal_v1"
- admission: version 1, policy "burst_route_or_dollar_expansion_v1"
- grading: reader_request_version 3
- record: scorecard_min_plans 20, scorecard_sessions 60

## 13. Bounds

- brief.json: 14 candidates in detail, 36 compact, 0 moved to the tail for size. Tickets and reviewed names are always detailed; of the rest, in the stated order, the largest multiple of 4 (or all) is detailed that keeps brief.json within 250000 bytes, and the others are compact rows; only if none can be detailed are compact rows cut, to the largest multiple of 10 that fits, the rest moving to the research tail.
- This file: 8 in detail, 42 compact rows, 0 compact rows left out, 0 research-tail names not named; reviewed names in their short form: no; model-record tables printed: no. Rule: tickets and reviewed names always in detail; then, to stay within 80000 bytes, the model-record tables are given up first, then the other names' detail (largest multiple of 2 that fits), then tail names (multiple of 50), then the reviewed names' check measurements and all but a cut reason of their reader sentences (the short form), then compact rows (multiple of 5); brief.json carries what this file leaves out.
- Research tail: 662 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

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
