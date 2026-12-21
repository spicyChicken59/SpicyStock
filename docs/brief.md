# SpicyStock daily brief: measured Mon 21 Dec 2026, plans for Tue 22 Dec 2026

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate YELLOW: size multiplier 0.5; 3 published model tickets for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "No new burst tickets. Reader review incomplete."

## 1. Identity and binding

- Measured session: 2026-12-21 (open); plans are for **2026-12-22**, entry window 2026-12-22T09:30:00-05:00 to 2026-12-22T10:00:00-05:00 (America/New_York), full session closes 2026-12-22T16:00:00-05:00.
- Published 2026-12-21T23:20:33.010070+00:00 (run 50923842147, evening); rules version `6297a0070471`.
- Canonical record `data.json`: 9,831,937 bytes, SHA-256 `9f0bd17354f9935b84e35d8a3636a767875ea9cc373324f86283ef6d01c4a88f`.
- `picks.json`: 52,500 bytes, SHA-256 `9f9456a1080ceef99d2b5232383b3e2526e130657862f8e05bd4be08b1cfeaf7`.
- This file renders `brief.json` (186,717 bytes, SHA-256 `31e06d9a3543e19265ca1655a18fffd76c7b8d9a1eec6a827b4de19967b601e5`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/50923842147.

## 2. Service state

- Run status: **degraded**; problems: universe_cached: Live listings refresh unavailable; using Nasdaq listings captured 2026-12-16 (maximum age seven days).; mail delivered.
- Delivery: Published 6:20 PM ET on Mon 21 Dec, 125.6 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Tue 22 Dec, 9:30 AM ET). (slot `after_primary`, 125.6 minutes after completion).
- Next publication (`service.expected`): the next session is 2026-12-22; it completes at 2026-12-22T16:15:00-05:00; primary slot 2026-12-22T18:16:00-05:00; retry slot 2026-12-22T20:16:00-05:00; recovery limit 2026-12-23T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2026-12-22; entry window 2026-12-22T09:30:00-05:00 to 2026-12-22T10:00:00-05:00; the morning collection starts at 2026-12-22T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-12-21T23:20:33.010070+00:00; 4,726 of 4,744 intended stocks ready (acceptance `degraded`); 3,505 measured, 18 stale.
- Stale tolerance: `tolerated` (18 stale against a limit of 47). Stale: ANGH, ARBB, AYTU, BGM, BMHL, BRID, CHMI, CHNR, CNEY, ELLO, GLE, GRNQ, GSIW, IRDM, MGN, MKTX, PFX, TANH.
- Seed: None of the 18 stale stocks is on the seed alone; each is in the directory this run selected from.
- Follow-up: The 2026-12-18 publication's 14 stocks without a bar, read again from this run's split-adjusted fetch at each of the 2 sessions missed (2026-12-17 to 2026-12-18), one reading per stock and session, 16 readings in all: 12 readings now carry the session's bar (12 with zero volume); 7 would not have been listed; 5 fall under the $3 session-close policy; 4 readings still find no bar for the session. A late bar is the bar the provider served at this run's check; it never becomes a signal, plan or ticket.
- Minute bars: No plan's first day needed its minute bars tonight; minute bars are retained for 7 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-12-21T23:20:33.010070+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 2 of 2 reads accepted, verdict `complete`. Chart reader cost: 2 calls for 2 names, 2 replies; 17,381 input tokens (9,261 uncached, 4,060 written to the cache, 4,060 read from it) and 1,409 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 0 feasible, 2 requested of 12; selected: BUUU (research_ranked), TM (research_rotating).
- Admission: 449 reaction candidates, 71 admitted to the trade band and the chart reads (71 by the 4% scan, 0 by the dollar scan on a range-expansion, higher-volume day); 378 came through the dollar scan alone without one and are research only. Of the 50 mechanical A-band names without a veto, 6 are admitted and 44 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `checked`): Earnings, estimated from SEC results filings for 3 tickets: 1 overdue, so any day; 1 already reported this quarter; 1 not established. An estimate warns and never withholds a ticket. SEC current reports (8-K) in the 14 days before the signal or since: 1 with other items only; 1 with none; 1 foreign (6-K, no items); a material item names a kind of event and withholds nothing.
- Candidate checks (flags only) for 21 of 21 names: 3 tickets, 2 listed setups, 2 reviewed bursts, 4 discovery-admitted A+/A bursts, 10 also-quiet coils. SEC merger, tender or deal filings flagged for 3 (CKX, NVRI, MWH); a material 8-K item for 3 (CKX, NVRI, MWH); earnings reported after the signal, estimated in or near the hold window, or overdue for 1 (CART); the iex bar differs past the cross-check tolerance (a flag, no block) for 18 (STN, CART, ZIM and 15 more). Unknown, and unknown is never clear: the earnings date of 11. A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a YELLOW market: 449 reaction candidates discovered, 0 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 448 mechanical grade below the regime's admitted band, 1 dollar scan alone, without a range-expansion, higher-volume day. Anticipation: 800 momentum names, 306 quiet, 16 passing the coil checks, 5 listed, 3 tickets. Listed setups stopped at: 1 known corporate event, 1 ticket withheld: stop rule at the limit. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: NYT came closest at A+ 10.0: dollar scan alone, without a range-expansion, higher-volume day: research only, no ticket and no chart read.

## 3. Market regime

- Verdict **YELLOW** for 2026-12-21: size multiplier 0.50; grades the regime admits to a ticket: A+. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: 10-session ratio 1.29 (1937 up, 1498 down) < 2.0: not an ideal time for swing longs
- Recorded reason: up 50% in a month: 62 > the scaled hot mark of 10.8 (20 of 6,500): high bullishness, a pullback is likely
- Counts over 3,505 measured stocks (4,744 intended, 4,726 with a session bar, 1,221 under the $3.00 session close floor): up 4% 71, down 4% 37; up/down 25% in a quarter 840/797; up/down 25% in a month 314/44; up/down 50% in a month 62/8; up/down 13% in 34 days 1,189/1,334; 39.4% above the 40-day average.
- Ratios: 5-session 2.74 (1,239 up, 453 down, unrounded 2.7351); 10-session 1.29 (1,937 up, 1,498 down, unrounded 1.2931). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 3,505 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 37 | at or over | 377.5 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 1.29 | under | 1 | 1, not scaled | no | no | no |
| ratio_5d_red | red | ratio_5d 2.74 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | no | no | no |
| ratio_10d_yellow | yellow | ratio_10d 1.29 | under | 2 | 2, not scaled | yes | yes | no |
| up50_month_hot | yellow | up50_month 62 | over | 10.8 | 20 of 6,500 | yes | yes | no |

- GREEN needs all five rules quiet: fewer than 377.5 names down 4% today (it is 37); a 10-session ratio at or over 2 (it is 1.29: 1,937 up against 1,498 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 2.74, with 37 down against 71 up); and no more than 10.8 names up 50% in a month (it is 62).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: no (the 10-session ratio is 0.29 from the red line and -0.71 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-12-08 102/125 r10 1.38; 2026-12-09 263/67 r10 1.46; 2026-12-10 45/479 r10 0.97; 2026-12-11 217/243 r10 0.94; 2026-12-14 71/131 r10 0.81; 2026-12-15 90/189 r10 0.68; 2026-12-16 280/99 r10 0.73; 2026-12-17 475/22 r10 0.93; 2026-12-18 323/106 r10 1.10; 2026-12-21 71/37 r10 1.29.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $3,142.51 of the configured $30,000.00; 3 of 4 slots.
- Cut: ZIM (anticipation, withheld): Known cash-acquisition event: ZIM announced an agreement for Hapag-Lloyd to acquire its shares for $35.00 in cash. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket. The manual review is overdue; new entries remain withheld pending a source review.
- Cut: VRSN (anticipation, withheld): ticket withheld: at the $339.27 limit, the highest fill the ticket permits, the stop $323.03 is 4.79% away, past his 4% line; the setup stands, the ticket does not

## 5. Published model tickets (3)

Every ticket here is a MODEL ticket sized for the model account in section 4; SpicyStock places no order. Order kind `buy_stop_limit_oto`: a day buy stop-limit whose fill triggers a good-til-cancelled sell stop (one-triggers-the-other). The record's action word is a legacy word for an eligible ticket and never means a market-on-open order: the order is `order_as_written`. Where the buy stop is `equal` the last close, a broker takes a buy stop only above the current price, so the order can be entered as written only while the stock trades under its last close. Price states are the words of the morning receipt's rows[].price_checks: where a price sits against the ticket's lines, never an entry or a cancellation instruction. The dated lines are the model's own schedule.

### STN · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 10 STN stop-limit: stop $91.31 limit $92.22, day · OTO sell 10 STN stop-loss $88.56 GTC`
- levels (record): trigger $91.31; limit $92.22; stop $88.56 (lowest low of the last 3 sessions, 3.97% under the limit); gap check above $92.48; sell-half $98.61; risk a share at the limit $3.66; model size 10 shares, $922.20 cost, $36.60 risk (multiplier 0.25); at full size 20 shares, $1,844.40.
- Order entry: kind `buy_stop_limit_oto`; 10 shares; last close $90.67; the buy stop is `above` the last close; an open over $92.48 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $90.67 (over $92.48) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $88.56; `below_entry_floor` over $88.56 to under $91.31; `within_published_band` from $91.31 through $92.22; `above_limit` over $92.22.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $90.67
- Sizing: sized at the $92.22 limit, the highest fill the ticket permits: 10 shares put $36.60 between that fill and the $88.56 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $88.56), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $92.22 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $92.22 later in the day: cancel it rather than let it.
- Term: The sell stop at $88.56 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-22): buy only if it trades through $91.31 (limit $92.22) in the first 30 minutes; the sell stop at $88.56 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-22): if same or next day, the price reaches $98.61 (+8% from $91.31): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-22): at the close of day 1: the stop rises to the entry day's low if that is above $88.56.
- Day 2 (2026-12-23): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-24): at the day 3 close: sell at least half at the close. If day 3 closes at or below $91.31: exit: no follow-through.
- Day 4 (2026-12-28): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-29): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: Earnings date not established: a foreign issuer files its results on forms that carry no results item. Check the company's announcement before entry.
- SEC current reports: Recent SEC current reports: a foreign issuer's reports (6-K) carry no item codes, so none was read. SEC filings are not news coverage.

### YUMC · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 19 YUMC stop-limit: stop $52.61 limit $53.14, day · OTO sell 19 YUMC stop-loss $51.21 GTC`
- levels (record): trigger $52.61; limit $53.14; stop $51.21 (lowest low of the last 3 sessions, 3.63% under the limit); gap check above $52.59; sell-half $56.82; risk a share at the limit $1.93; model size 19 shares, $1,009.66 cost, $36.67 risk (multiplier 0.25); at full size 38 shares, $2,019.32.
- Order entry: kind `buy_stop_limit_oto`; 19 shares; last close $51.56; the buy stop is `above` the last close; an open over $52.59 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $51.56 (over $52.59) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $51.21; `below_entry_floor` over $51.21 to under $52.61; `within_published_band` from $52.61 through $53.14; `above_limit` over $53.14.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $51.56
- Sizing: sized at the $53.14 limit, the highest fill the ticket permits: 19 shares put $36.67 between that fill and the $51.21 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $51.21), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $53.14 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $53.14 later in the day: cancel it rather than let it.
- Term: The sell stop at $51.21 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-22): buy only if it trades through $52.61 (limit $53.14) in the first 30 minutes; the sell stop at $51.21 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-22): if same or next day, the price reaches $56.82 (+8% from $52.61): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-22): at the close of day 1: the stop rises to the entry day's low if that is above $51.21.
- Day 2 (2026-12-23): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-24): at the day 3 close: sell at least half at the close. If day 3 closes at or below $52.61: exit: no follow-through.
- Day 4 (2026-12-28): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-29): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: This quarter's results were filed 3 Nov 2026; the next earnings report is not estimated inside this ticket's hold window Tue 22 Dec–Tue 29 Dec (an inference from filing history, not clearance).
- SEC current reports: Recent SEC current reports: 1 (8-K) filed in the 14 days before the signal or since, items 5.02 (Departure of Directors or Certain Officers; Election of Directors; Appointment of Certain Officers; Compensatory Arrangements of Certain Officers); of those read, none is a material agreement (1.01), a bankruptcy (1.03), a completed acquisition or disposition (2.01), a delisting notice (3.01) or a change in control (5.01). SEC filings are not news coverage.

### CART · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 21 CART stop-limit: stop $57.08 limit $57.65, day · OTO sell 21 CART stop-loss $55.89 GTC`
- levels (record): trigger $57.08; limit $57.65; stop $55.89 (lowest low of the last 3 sessions, 3.05% under the limit); gap check above $57.40; sell-half $61.65; risk a share at the limit $1.76; model size 21 shares, $1,210.65 cost, $36.96 risk (multiplier 0.25); at full size 42 shares, $2,421.30.
- Order entry: kind `buy_stop_limit_oto`; 21 shares; last close $56.27; the buy stop is `above` the last close; an open over $57.40 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $56.27 (over $57.40) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $55.89; `below_entry_floor` over $55.89 to under $57.08; `within_published_band` from $57.08 through $57.65; `above_limit` over $57.65.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $56.27
- Sizing: sized at the $57.65 limit, the highest fill the ticket permits: 21 shares put $36.96 between that fill and the $55.89 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $55.89), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $57.65 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $57.65 later in the day: cancel it rather than let it.
- Term: The sell stop at $55.89 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-22): buy only if it trades through $57.08 (limit $57.65) in the first 30 minutes; the sell stop at $55.89 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-22): if same or next day, the price reaches $61.65 (+8% from $57.08): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-22): at the close of day 1: the stop rises to the entry day's low if that is above $55.89.
- Day 2 (2026-12-23): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-24): at the day 3 close: sell at least half at the close. If day 3 closes at or below $57.08: exit: no follow-through.
- Day 4 (2026-12-28): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-29): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: Earnings were estimated about Mon 9 Nov (±7 days), from last year's results filing of 10 Nov 2025, accepted before that day's open, and no results filing has come since: a report could come any day, including inside this ticket's hold window Tue 22 Dec–Tue 29 Dec. An estimate from SEC filings, not an announced date: check the company's announcement before entry.
- SEC current reports: Recent SEC current reports: none (8-K) filed in the 14 days before the signal or since. SEC filings are not news coverage.

## 6. Admitted trade-band candidates (6 of 50 in the band; 449 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2026-12-22, day 2 = 2026-12-23, day 3 = 2026-12-24, day 4 = 2026-12-28, day 5 = 2026-12-29. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 10 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (6 of 6 listed: every ticket and reviewed name, then the first 4 others)

### TM · Toyota Motor Corporation Common Stock · rank 50 · A 8.00, final B · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $217.56 (5.48% from $206.25), open $213.40, high $217.63, low $212.49; volume 407,274 (1.30x the prior session, 1.23x its 50-session average), dollar volume $88.6M; 3.1% over its 20-session average; route both (burst_route); flags foreign.
- Checks: **2** up_run=1 up_closes=1 prior_day_pct=1.92 · **L+** er=0.56 r2=0.71 leg_sessions=25 leg_gain_pct=20.2 · **Y+** breakouts_in_move=0 sessions_since_move_start=55 gain_since_move_start_pct=19.9 · **N** prior_day_pct=1.92 prior_range_pct=1.6 negative=no narrow=yes median_range_pct=1.1 · **Cx** base_sessions=30 breakdowns=0 bursts_in_base=0 giveback=0.5 tightness=1.17 base_volume_vs_leg=0.95 base_volume_vs_avg=0.97 · **H+** close_pos=0.99 close_above_open=yes · **RE+** vs_prior_5=1.41 vs_prior_10=1.41 bar_range_pct=2.4 · **VOLx** volume_vs_prior=1.3 volume_vs_avg50=1.23 volume_rank_60=8 cv_required=yes. Base 2026-11-06 to 2026-12-18, $201.29 to $221.53; extension: close 3.1% vs its 20-SMA, 4.9% over 20 sessions; prior breakouts worked 0 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, B 6.5 (research_rotating); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The mechanical grade is A (8.0) but two recorded FAILs pull it down: C fails on a 30-session base (outside the 3–20 window) with giveback of 0.5 and tightness of 1.17, and VOL fails because the extended base triggers the catalyst-volume requirement that 1.23× the 50-session average does not satisfy. Visually the shaded base region confirms the problem — it spans roughly seven weeks of wide, overlapping red and green bars that drift sideways with no real tightening, and the giveback of half the prior leg is visible as the base sitting well below the leg's high. The signal bar itself is clean (close_pos 0.99, gap-up with follow-through), but the loose, overlong base is the decisive flaw.
  - Reader's main risk (commentary): A 30-session base with 50% giveback and above-average volume means the consolidation never truly tightened, so follow-through buyers may be thin.
  - Reader's entry note (not the ticket): Skip if the open gaps above the signal close by more than 1% or if the first 30 minutes show a fade back below the prior day's close near 206.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $217.78; limit $221.34; stop $212.49 (burst_low, 4.00% under the limit); day-2 line $226.26; skip if it opens under $213.21; sell-half $237.32; risk a share at the limit $8.85; model size 4 shares, $885.36 cost, $35.40 risk (multiplier 0.25); at full size 8 shares, $1,770.72.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### BUUU · BUUU Group Limited Class A Ordinary Share · rank 178 · A 8.00, final skip · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.43 (32.43% from $2.59), open $2.57, high $3.64, low $2.57; volume 691,167 (2.22x the prior session, 1.37x its 50-session average), dollar volume $2.4M; -5.3% over its 20-session average; route burst (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-15.64 · **L** er=0.39 r2=0.73 leg_sessions=56 leg_gain_pct=167.4 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=32.4 · **N** prior_day_pct=-15.64 prior_range_pct=23.9 negative=yes narrow=no median_range_pct=18.9 · **Cx** base_sessions=32 breakdowns=17 bursts_in_base=8 giveback=1.02 tightness=1.52 base_volume_vs_leg=0.33 base_volume_vs_avg=0.6 · **H** close_pos=0.8 close_above_open=yes · **RE+** vs_prior_5=1.31 vs_prior_10=1.31 bar_range_pct=31.2 · **VOLx** volume_vs_prior=2.22 volume_vs_avg50=1.37 volume_rank_60=21 cv_required=yes. Base 2026-11-04 to 2026-12-18, $2.37 to $8.10; extension: close -5.3% vs its 20-SMA, 4.3% over 20 sessions; price under $5: explosive, wider stops; gain of 32.43% is 15% or more: the worst cell in the only event study, a 36% win rate and -9.3% at 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, skip 4.2 (research_ranked); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The shaded base region spanning November 4 through December 18 is visibly a declining channel with wide, overlapping bars, 17 recorded 4% breakdowns, 8 bursts inside the base, and a giveback of 1.02x the prior leg — the stock essentially retraced the entire prior advance inside the 'consolidation.' The base is 32 sessions long (outside Bonde's 3–20 window), the tightness ratio of 1.52 confirms the bars were wider than the leg, and volume on the burst day failed the catalyst-volume threshold required for a base this long. The prior leg itself ran 167% over 56 sessions into a peak near $8 and the burst day closes at $3.43, well below that peak, meaning the entire base is a distribution phase with massive overhead supply.
  - Reader's main risk (commentary): The base is a 32-session declining distribution with 17 breakdowns and full giveback of the prior leg, making any follow-through extremely unlikely.
  - Reader's entry note (not the ticket): Skip if the open gaps below the burst-day close of $3.43 or if the first 30 minutes show no buying interest above the open, confirming the base breakdown pattern continues.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.45; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $3.57; skip if it opens under $3.36.
- Plan rule refusal: ticket withheld: no limit above the $3.45 buy stop keeps a stop inside his 4% line — the burst day's low $2.57 caps the limit at $2.67, at or under that buy stop; the bar's midpoint $3.10 caps the limit at $3.22, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### CKX · CKX Lands Inc. Common Stock · rank 11 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $16.35 (11.83% from $14.62), open $14.90, high $16.49, low $14.76; volume 107,843 (10.73x the prior session, 0.37x its 50-session average), dollar volume $1.8M; 12.8% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.28 · **L** er=0.63 r2=0.08 leg_sessions=21 leg_gain_pct=59.1 · **Y** breakouts_in_move=1 sessions_since_move_start=49 gain_since_move_start_pct=58.6 · **N** prior_day_pct=-1.28 prior_range_pct=7.7 negative=yes narrow=no median_range_pct=5.8 · **Cx** base_sessions=28 breakdowns=5 bursts_in_base=3 giveback=0.86 tightness=2.95 base_volume_vs_leg=0.14 base_volume_vs_avg=0.29 · **H+** close_pos=0.92 close_above_open=yes · **RE+** vs_prior_5=1.38 vs_prior_10=1.23 bar_range_pct=10.6 · **VOLx** volume_vs_prior=10.73 volume_vs_avg50=0.37 volume_rank_60=7 cv_required=yes. Base 2026-11-10 to 2026-12-18, $12.40 to $24.74; extension: close 12.8% vs its 20-SMA, 27.7% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $16.37; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $17.00; skip if it opens under $16.02.
- Plan rule refusal: ticket withheld: no limit above the $16.37 buy stop keeps a stop inside his 4% line — the burst day's low $14.76 caps the limit at $15.37, at or under that buy stop; the bar's midpoint $15.62 caps the limit at $16.27, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### ERII · Energy Recovery Inc. Common Stock · rank 20 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $7.43 (6.91% from $6.95), open $6.96, high $7.43, low $6.88; volume 2,265,918 (1.83x the prior session, 2.65x its 50-session average), dollar volume $16.8M; 5.2% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.71 · **L** er=0.37 r2=0.63 leg_sessions=15 leg_gain_pct=11.3 · **Y+** breakouts_in_move=0 sessions_since_move_start=20 gain_since_move_start_pct=14.8 · **N+** prior_day_pct=-0.71 prior_range_pct=2.6 negative=yes narrow=no median_range_pct=3.3 · **Cx** base_sessions=28 breakdowns=1 bursts_in_base=1 giveback=0.88 tightness=1.11 base_volume_vs_leg=0.82 base_volume_vs_avg=0.97 · **H+** close_pos=0.98 close_above_open=yes · **RE+** vs_prior_5=1.7 vs_prior_10=1.7 bar_range_pct=7.5 · **VOL+** volume_vs_prior=1.83 volume_vs_avg50=2.65 volume_rank_60=1 cv_required=yes. Base 2026-11-10 to 2026-12-18, $6.42 to $7.72; extension: close 5.2% vs its 20-SMA, 14.8% over 20 sessions; prior breakouts worked 2 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $7.45; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $7.73; skip if it opens under $7.28.
- Plan rule refusal: ticket withheld: no limit above the $7.45 buy stop keeps a stop inside his 4% line — the burst day's low $6.88 caps the limit at $7.16, at or under that buy stop; the bar's midpoint $7.15 caps the limit at $7.44, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### HUN · Huntsman Corporation Common Stock · rank 25 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $8.21 (6.90% from $7.68), open $7.60, high $8.26, low $7.58; volume 4,372,806 (1.13x the prior session, 1.55x its 50-session average), dollar volume $35.9M; -3.8% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.39 · **L+** er=0.65 r2=0.82 leg_sessions=16 leg_gain_pct=23.3 · **Y+** breakouts_in_move=0 sessions_since_move_start=3 gain_since_move_start_pct=13.7 · **N** prior_day_pct=-0.39 prior_range_pct=5.2 negative=yes narrow=no median_range_pct=3.8 · **Cx** base_sessions=33 breakdowns=5 bursts_in_base=3 giveback=1.42 tightness=1.21 base_volume_vs_leg=0.9 base_volume_vs_avg=0.97 · **H+** close_pos=0.93 close_above_open=yes · **RE** vs_prior_5=1.26 vs_prior_10=0.82 bar_range_pct=8.3 · **VOL** volume_vs_prior=1.13 volume_vs_avg50=1.55 volume_rank_60=6 cv_required=yes. Base 2026-11-03 to 2026-12-18, $7.08 to $10.20; extension: close -3.8% vs its 20-SMA, -1.8% over 20 sessions; prior breakouts worked 2 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $8.23; limit $8.25; stop $7.92 (half_range, 4.00% under the limit); day-2 line $8.54; skip if it opens under $8.05; sell-half $8.91; risk a share at the limit $0.33; model size 113 shares, $932.25 cost, $37.29 risk (multiplier 0.25); at full size 227 shares, $1,872.75.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### USDE · StablecoinX Inc. Class A Common Stock · rank 43 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $5.16 (5.74% from $4.88), open $4.95, high $5.23, low $4.68; volume 1,285,046 (1.07x the prior session, 1.27x its 50-session average), dollar volume $6.6M; 19.9% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-4.87 · **L** er=0.17 r2=0.7 leg_sessions=60 leg_gain_pct=414.1 · **Y** breakouts_in_move=1 sessions_since_move_start=20 gain_since_move_start_pct=47 · **N+** prior_day_pct=-4.87 prior_range_pct=9.6 negative=yes narrow=no median_range_pct=11.7 · **Cx** base_sessions=37 breakdowns=15 bursts_in_base=14 giveback=0.84 tightness=0.83 base_volume_vs_leg=0.19 base_volume_vs_avg=0.99 · **H** close_pos=0.87 close_above_open=yes · **REx** vs_prior_5=0.69 vs_prior_10=0.59 bar_range_pct=10.7 · **VOLx** volume_vs_prior=1.07 volume_vs_avg50=1.27 volume_rank_60=20 cv_required=yes. Base 2026-10-28 to 2026-12-18, $3.28 to $11.05; extension: close 19.9% vs its 20-SMA, 47.0% over 20 sessions; prior breakouts worked 2 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $5.18; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $5.37; skip if it opens under $5.06.
- Plan rule refusal: ticket withheld: no limit above the $5.18 buy stop keeps a stop inside his 4% line — the burst day's low $4.68 caps the limit at $4.87, at or under that buy stop; the bar's midpoint $4.96 caps the limit at $5.16, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### 6b. Compact rows (0 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. 

## 7. Research tail (443 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (44): NYT, PAG, CME, AEE, AFG, APD, ATO, AUGO, CE, CENX, CNI, CNK, CP, CPK, DHR, EGP, ELS, EMN, ESNT, EVRG, FTH, HIG, IOSP, LAMR, LII, NOVT, ODC, OGS, OLN, PLSE, RACE, RGA, RIO, RSG, SCHL, SHOP, TKR, TXT, UNH, WPM, WSO, XPO, Z, ZG
- mechanical grade B, below the trade band (68): FWONA, ADC, AZO, BIOA, BXC, CB, CI, CPT, ESS, FSV, GPC, JNJ, LEA, NHI, TNDM, CBOE, CRS, GKOS, AAPL, AEM, AIR, AN, ARE, ARMK, BMY, BRVE, CDNA, CGON, CHRW, COAG, CPRT, CRC, DIS, DORM, DXCM, ESTA, GATX, GD, GHM, GTX, HWM, IMKTA, JOB, LHX, LTC, MCD, NBIX, NDSN, NSC, ODFL, OSIS, OUT, PBLS, PODD, POWI, R, RBC, RGLD, SLVM, SNAP, STFS, TKO, USLM, VSNT, WAT, WELL, WLDN, XYL
- mechanical grade C, below the trade band (59): ALB, CORT, PMN, ABG, ABT, AMPH, ARQT, AXSM, CMPR, ECG, GILD, MSGR, MTD, OBX, PRAX, RHLD, SAM, WCN, ACHC, ALV, AMSF, AMZN, BYND, CAR, COMP, CSGP, DASH, DBD, DERM, EG, ERIE, FCFS, GRMN, GVA, HON, LAD, LMT, LQDT, MAIN, MANE, MDA, NOC, NTRA, OTIS, PFG, PFSI, PJT, PLNT, SCM, SLG, SMX, SPOT, STEP, THO, TPR, TW, UNP, VGNT, VMC
- quality veto: up_days (109): ABBV, ECL, FDX, LIN, JXN, SCHW, ATI, GRDN, CARG, CVX, FCX, HLNE, IQV, ORA, UPS, VMI, WWD, ITW, PRU, WTW, ADI, BC, BDC, BJRI, CAH, CALX, CPSH, CRUS, CW, DAC, ESAB, GM, GTLB, HNGE, IR, ISRG, JEF, KKR, LB, LOPE, MA, MEOH, OLED, PSX, RS, SCI, SNA, SPXC, THC, TMO, TYG, WS, XOM, IDXX, STC, AMT, DTM, FSLR, HCA, MPC, VLO, W, BLK, BLNK, BWXT, CSW, FTAI, FTNT, HRI, HUM, INTC, JBTM, JLL, LSCC, MCO, MFP, MRAM, NET, NTGR, PACS, PII, RBRK, RIVN, SPGI, SUPN, TDY, TEL, TIGO, TPG, TXN, VRT, VSEC, CAT, KALU, NFLX, SCCO, CSCO, APTV, ABNB, ASTS, CARS, CEG, CSBR, ECO, FEIM, ONDS, AGX, LMND, WCT
- quality veto: not_linear (65): A, CMI, DVA, FOXA, FUL, HXL, IMAX, IMTX, MAA, REAX, SUI, SXT, TWLO, UCAR, BLSM, LSTR, MATX, MEDP, MRNA, MSGK, CHWY, AGCO, CURX, FOX, FSCO, INBX, MLYS, MTCH, OSCR, PAHC, RETO, RTX, SAH, SPTX, STLD, TPL, UHT, VRTX, VVVV, RBLX, CLNN, COIN, HAE, MGA, PS, SDGR, MAIR, MRCY, ARXS, CF, CMC, GE, LNG, NTR, RNR, SND, UHS, EOG, GENI, RGEN, SAIL, SNOW, U, WBTN, CHPT
- mechanical grade skip, below the trade band (51): TRUP, BBNX, JAGX, MSAI, OPXS, RWAY, GCT, HII, NEM, OKE, STAA, AGLT, AJG, ANGX, ARES, BX, CRH, CTEV, DE, DGNX, EUDA, EVC, EZGO, FLUT, FRHC, HAWK, HRMY, LYNX, MLM, MUX, QXL, SBAC, SKYW, SLQT, TPC, TSAT, VC, VCYT, ALG, FVRR, MDGL, STLA, GPI, TMUS, AVAV, AXON, EPAM, XE, ZTS, PDYN, EAT
- quality veto: up_days, not_linear (47): APO, CNC, COP, LECO, MELI, V, BIO, HSIC, JPM, SMWB, BA, CHRD, ELV, EXPE, HPQ, ONEW, RDDT, VST, WBI, WMB, HCC, IDCC, MDB, PRM, ALNY, AMR, CBRS, ELMT, FET, HUBB, ICLR, MCHP, MYRG, NRG, P, PAYS, PRLB, QMCO, SAIA, SDRL, TLN, XGN, XMTR, AVGO, CRL, PRIM, TEM

## 8. Setting up (anticipation): 5 listed, 10 also quiet

Of 800 momentum names, 306 quiet, 16 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### STN · Stantec Inc Common Stock · listed 1 · TICKET (order and schedule in section 5)

- Measured: close $90.67 (0.57% today); setups TI65, MDT; compress 0.65, tight days 3, quiet days 7, volume ratio 0.61, ADR 2.3%, extension 1.02; box $88.09 to $91.22 over 8 sessions (2026-12-10 to 2026-12-21).
- Its order, levels, event state and earnings warning are in section 5.

### YUMC · Yum China Holdings Inc. Common Stock · listed 2 · TICKET (order and schedule in section 5)

- Measured: close $51.56 (-0.08% today); setups TI65; compress 0.74, tight days 4, quiet days 6, volume ratio 0.75, ADR 2.1%, extension 0.99; box $51.21 to $52.56 over 4 sessions (2026-12-16 to 2026-12-21).
- Its order, levels, event state and earnings warning are in section 5.

### ZIM · ZIM Integrated Shipping Services Ltd. Ordinary Shares · listed 3 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $33.12 (0.85% today); setups TI65; compress 0.72, tight days 3, quiet days 5, volume ratio 0.90, ADR 2.0%, extension 1.05; box $31.71 to $33.14 over 5 sessions (2026-12-15 to 2026-12-21).
- research levels (record; no order is offered at them): trigger $33.17; limit $33.50; stop $32.42 (lowest low of the last 3 sessions, 3.22% under the limit); gap check above $33.78; sell-half $35.82; risk a share at the limit $1.08; the plan rule refused it, so no model size is stated.
- No ticket: Known cash-acquisition event: ZIM announced an agreement for Hapag-Lloyd to acquire its shares for $35.00 in cash. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket. The manual review is overdue; new entries remain withheld pending a source review. (stage `event`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $33.12
- Event registry: review_required; review overdue.

### VRSN · VeriSign Inc. Common Stock · listed 4 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $332.69 (0.61% today); setups TI65; compress 0.74, tight days 4, quiet days 5, volume ratio 0.98, ADR 2.7%, extension 1.02; box $320.00 to $335.58 over 6 sessions (2026-12-14 to 2026-12-21).
- research levels (record; no order is offered at them): trigger $335.91; limit $339.27; stop $323.03 (lowest low of the last 3 sessions, 4.79% under the limit); gap check above $339.34; sell-half $362.78; risk a share at the limit $16.24; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $339.27 limit, the highest fill the ticket permits, the stop $323.03 is 4.79% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $332.69
- Event registry: not_in_registry.

### CART · Maplebear Inc. Common Stock · listed 5 · TICKET (order and schedule in section 5)

- Measured: close $56.27 (-0.11% today); setups TI65; compress 0.46, tight days 3, quiet days 5, volume ratio 0.53, ADR 1.5%, extension 0.99; box $55.59 to $57.02 over 10 sessions (2026-12-08 to 2026-12-21).
- Its order, levels, event state and earnings warning are in section 5.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| PTC | DT/TI65/MDT | 196.57 | 0.30 | 4 | 1.07 | 197.35 | 195.60 | 0.9 | outside the top 5 |
| LQDA | DT/TI65 | 64.41 | 0.55 | 3 | 0.60 | 68.49 | 63.34 | 8.1 | stop wider than 4% |
| PCOR | DT/TI65/MDT | 74.56 | 0.74 | 3 | 0.84 | 76.14 | 71.44 | 6.6 | stop wider than 4% |
| LFST | DT/TI65/MDT | 15.16 | 0.66 | 8 | 0.74 | 15.32 | 14.56 | 5.2 | stop wider than 4% |
| MANE | TI65/MDT | 147.35 | 0.69 | 4 | 1.18 | 152.12 | 143.93 | 5.7 | stop wider than 4% |
| NVRI | TI65 | 23.73 | 0.70 | 3 | 0.67 | 24.45 | 23.26 | 5.1 | stop wider than 4% |
| MMED | TI65 | 20.12 | 0.75 | 4 | 0.51 | 21.22 | 19.70 | 7.7 | stop wider than 4% |
| MWH | TI65 | 29.22 | 0.72 | 3 | 0.76 | 29.63 | 28.06 | 5.6 | stop wider than 4% |
| TU | TI65 | 9.81 | 0.70 | 3 | 0.56 | 9.93 | 9.54 | 4.1 | stop wider than 4% |
| JJSF | TI65 | 90.67 | 0.75 | 4 | 1.22 | 93.74 | 89.37 | 4.9 | stop wider than 4% |

## 9. Open model plans (3)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.

- **CART** (anticipation, picked 2026-12-18, yellow): status `not_filled`, day 1; trigger $57.17, limit $57.74, stop $55.59; 17 shares (17 remaining); last close $56.27 on 2026-12-21. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-21): never reached the $57.17 trigger (high $56.48): the day order expired. Nothing to hold."
- **PERI** (anticipation, picked 2026-12-18, yellow): status `not_filled`, day 1; trigger $11.72, limit $11.84, stop $11.59; 150 shares (150 remaining); last close $11.18 on 2026-12-21. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-21): never reached the $11.72 trigger (high $11.27): the day order expired. Nothing to hold."
- **RYTM** (anticipation, picked 2026-12-18, yellow): status `not_filled`, day 1; trigger $129.13, limit $130.42, stop $127.41; 12 shares (12 remaining); last close $127.93 on 2026-12-21. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-21): never reached the $129.13 trigger (high $128.10): the day order expired. Nothing to hold."

## 10. Model record

- Scorecard: 40 plans in 60 sessions (2026-09-25 to 2026-12-21): 6 settled (2 wins, 4 losses, 0 even), 0 open, 3 pending, 1 uncertain, 24 not filled, 6 unmeasured; sum of R -0.02.
- Readable as a rate: **no** (needs 20 settled); win rate n/a, average R n/a, median R n/a. These are model plans walked on bars, not trades, and no edge is established.
- How it is counted: from bars alone, a model and not a brokerage record: a daily bar books a fill only at the next open at or over the trigger and at or under the limit; a day that reaches the trigger after the open is read again from that session's retained minute bars, which book a fill in the first 30 minutes at the trigger (or the crossing minute's open over it), none after it, and leave a crossing minute that cannot order the fill against the limit or the stop uncertain; without those minutes such a day, whether or not its low also reached the stop, and an open past the limit or under the skip line that could still have filled are uncertain, counted here and in no rate; a fill at the open whose day then reaches the stop is booked at exactly the stop; the published stop is one R on the whole position, every sale weighted by the whole shares it sold; with complete bars, settled by day 5
- The model record counts 40 tickets issued from 2026-10-08 through 2026-12-21: 33 distinct setups, and 7 tickets that issued a setup again on a later night.
- By ticket: 6 settled, 3 awaiting first session, 1 uncertain, 24 not filled, 6 missing or stale bars. By setup: 6 settled, 3 awaiting first session, 1 uncertain, 19 not filled, 4 missing or stale bars.
- Issued more than once: OGN anticipation 2 times (2026-10-27 to 2026-10-28); MFIC anticipation 4 times (2026-11-09 to 2026-11-13); UTZ anticipation 2 times (2026-11-10 to 2026-11-11); AWK anticipation 2 times (2026-12-08 to 2026-12-09); CART anticipation 2 times (2026-12-18 to 2026-12-21). No ticket that was later issued again has a fill known, so re-issues raise the ticket counts and add nothing to the sum of R.
- The 6 settled tickets sum to -0.02R (2 wins, 4 losses, 0 breakeven). Below 20 settled tickets the record prints no rate.
- The tickets were sized against 3 model accounts: $10,000 at 0.5% risk (2 tickets, 1 settled, +0.41R, +$2.24 in model dollars); $2,000 at 0.5% risk (8 tickets, 1 settled, +3.02R, +$5.25 in model dollars); $30,000 at 0.5% risk (30 tickets, 4 settled, -3.45R, -$102.60 in model dollars).
- A sum of R is not a sum of dollars: R counts each ticket as one unit whatever its size. The settled tickets sum to -0.02R and to -$95.11 in model dollars.
- 4 settled tickets ended on a stop. As the model books them, a stop first reached inside a session at exactly the stop price, the sum is -3.45R (-$102.60). With the same exits at the stop day's close it is -5.51R (-$163.37): what holding to the close would have been, not a fill estimate. At the stop day's low, a worst-case bound, it is -6.85R (-$203.08).
- Under those readings the settled sum is -0.02R as booked, -2.08R at the closes and -3.42R at the lows.
- VIK 2026-11-04: the retained minute bars first reach the stop at 09:58 ET, in a minute that opened at $88.26 with a low of $88.09; at that low the ticket reads -1.03R.
- 2 settled tickets held 1 share and sold it whole at the half-sale step, because 1 share cannot be halved: SN +0.41R, EXEL +3.02R. Walked over the same bars at 2 shares: SN +0.22R, EXEL +2.62R. With those readings the settled sum is -0.61R.
- 1 ticket is uncertain: the bars cannot say whether it filled, and it is in no sum. MCS 2026-10-28 reads -0.91R if filled at its $28.75 limit and -0.88R if filled at its $28.47 trigger. These are bounds, not results.
- 3 counted tickets were withdrawn by a later run of their own session and stay in the record and in these counts: MG 2026-10-08, SN 2026-10-08 (settled, +0.41R), ZIM 2026-10-09.
- Model-record block (version 1): 40 tickets; settled 6, open 0, pending 3, uncertain 1, not_filled 24, unmeasured 6, unreadable 0, unscored 0; sum of R -0.02. Computed by the evening run from that run's fetched bars; its ticket count, bucket counts and sum of R are held to the record's scorecard, the rest is carried as computed.
- Model record, definitions: A ticket is one night's order for one stock. The scorecard counts every retained ticket once.
- Model record, definitions: A setup is a chain of tickets of one ticker and kind: a ticket continues the chain when it was issued within 5 sessions after the ticket before it and that one has no fill known (not filled, awaiting its first session, or without bars). A setup's bucket is its last ticket's.
- Model record, definitions: An era is the tickets sized against one model account (equity and risk percent).
- Model record, definitions: R is a settled ticket's model result over its risk at the model entry (the entry less the published stop, on the whole position), every sale weighted by the whole shares it sold. It counts each ticket as one unit whatever its size.
- Model record, definitions: Model dollars are a settled ticket's sale prices less its model entry, times the shares sold.
- Model record, limits: A model from bars alone, not a brokerage record: no fees, spread, slippage, tax or real execution is measured, and nothing here knows what anyone holds.
- Model record, limits: Minute bars are retained only for a first day the daily bar could not place, so a stop day usually has its daily bar alone and its range stays between that day's low and the stop.
- Model record, limits: A ticket's account is the publishing record's own, the previous brief's for the same evidence id, or the seed read off the publications in git; an account none of them gives is not guessed.
- Model-record tables: not printed here, to keep this file within its bound; brief.json carries every one.
- Pick ledger (picks.json): 40 picks over 31 distinct tickers; repeated: MFIC x4, CART x3, AWK x2, OGN x2, PERI x2, UTZ x2; by kind anticipation 37, burst 3; by regime at the pick yellow 40; picks in the scorecard window 40 against 40 plans counted. A pick is one published model ticket; the same stock listed on several nights is several picks, and each counts as its own plan in the scorecard. Picks made under different archived accounts are sized differently; a pick carries its shares, not the account it was sized for.

| picked | ticker | kind | regime | shares | trigger | limit | stop |
|---|---|---|---|---|---|---|---|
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
| 2026-10-09 | ZIM | anticipation | yellow | 2 | 30.38 | 30.68 | 29.66 |
| 2026-10-08 | SN | anticipation | yellow | 1 | 186.50 | 188.37 | 181.10 |
| 2026-10-08 | MG | anticipation | yellow | 16 | 21.09 | 21.30 | 20.52 |

## 11. Event registry and coverage

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-11-25, 26 days before the measured session 2026-12-21. 6 of 6 unresolved entries are past their review date: ZIM 19 days, ARX 4 days, BWIN 4 days, CCC 4 days, MG 4 days, PRTH 4 days. Each stays blocked for a SpicyStock ticket; this record does not establish its current status. 1 of the 464 listed rows (449 bursts, 5 setting up, 10 also quiet) are in the registry: ZIM (setting up, review_required). A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 463 listed names, an earnings date was read for 10 and SEC filings for 21 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2026-12-17); PRTH (cash_acquisition, announced 2026-09-21, review due 2026-12-17); ARX (cash_acquisition, announced 2026-08-13, review due 2026-12-17); BWIN (cash_acquisition, announced 2026-09-14, review due 2026-12-17); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2026-12-02); CCC (cash_acquisition, announced 2026-10-15, review due 2026-12-17).
- Listed and in the registry: **ZIM** (setting up, `review_required`): Known cash-acquisition event: ZIM announced an agreement for Hapag-Lloyd to acquire its shares for $35.00 in cash. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket. The manual review is overdue; new entries remain withheld pending a source review. Source: ZIM to be acquired by Hapag-Lloyd for $35.00 per share in cash (2026-02-16) https://investors.zim.com/news/news-details/2026/ZIM-to-be-Acquired-by-Hapag-Lloyd-for-35-00-per-Share-in-Cash-at-Aggregate-Cash-Consideration-of-Approximately-4-2-Billion-New-Israeli-Company-New-ZIM-to-Acquire-Portion-of-ZIMs-Business/default.aspx. Source: ZIM Form 6-K: Israeli approval application and revised proposal (2026-09-30) https://www.sec.gov/Archives/edgar/data/1654126/000117891326004656/zk2636172.htm. Source: ZIM raises full-year 2026 guidance; identifies pending Hapag-Lloyd transaction (2026-10-06) https://www.sec.gov/Archives/edgar/data/1654126/000117891326004724/exhibit_99-1.htm.
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `checked`; 3 ticket rows; 442 of 463 listed names had nothing read (an earnings date read for 10, SEC filings for 21).
- Not checked by SpicyStock: company news and press releases, announced earnings dates, offerings and shelf takedowns, FDA and trial dates, halts outside the morning check, delisting notices beyond 8-K item 3.01 on the names checked, index changes, lockup expiries, ex-dividend dates.

## 12. Rules

- Rules digest `6297a0070471`; without the universe membership identity `68b9425552cc` (membership identity `94d1627dafafca5e`): the record's digest nests the universe membership identity, so it moves on any night the selection's membership moves; `digest_without_membership` is the same digest with that identity removed, and moves only when an archived rule changes.
- pipeline: trade_grades ["A+", "A"], yellow_grades ["A+"], max_reads 12, reader_policy "accepted_required_v1", reader_refusal_fraction 0.25, reader_refusal_min 1, stale_tolerance_fraction 0.01, stale_sessions_max 5, min_coverage_fraction 0.5
- plan: entry_below_pct 2.0, entry_above_pct 4.0, skip_gap_pct 8.0, entry_window_minutes 30, assumed_slippage_pct 1.0, limit_rule "stop_constrained", sizing_basis "order_limit", max_stop_pct 4.0, ideal_stop_pct 2.0, stop_risk_multiplier 0.5, gain_ceiling_pct 15.0, extension_hazard_pct 20.0, hazard_multiplier 0.5, sell_half_pct 8.0, abnormal_day_pct 10.0, gap_exit_pct 20.0, sell_half_day 3, no_progress_day 3, trail_from_day 3, final_exit_day 5, allocation_policy "combined_stages_reserved_principal_v1"
- admission: version 1, policy "burst_route_or_dollar_expansion_v1"
- grading: reader_request_version 3
- record: scorecard_min_plans 20, scorecard_sessions 60

## 13. Bounds

- brief.json: 6 candidates in detail, 0 compact, 0 moved to the tail for size. Tickets and reviewed names are always detailed; of the rest, in the stated order, the largest multiple of 4 (or all) is detailed that keeps brief.json within 250000 bytes, and the others are compact rows; only if none can be detailed are compact rows cut, to the largest multiple of 10 that fits, the rest moving to the research tail.
- This file: 6 in detail, 0 compact rows, 0 compact rows left out, 0 research-tail names not named; reviewed names in their short form: no; model-record tables printed: no. Rule: tickets and reviewed names always in detail; then, to stay within 80000 bytes, the model-record tables are given up first, then the other names' detail (largest multiple of 2 that fits), then tail names (multiple of 50), then the reviewed names' check measurements and all but a cut reason of their reader sentences (the short form), then compact rows (multiple of 5); brief.json carries what this file leaves out.
- Research tail: 443 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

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
