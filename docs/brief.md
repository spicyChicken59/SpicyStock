# SpicyStock daily brief: measured Fri 18 Dec 2026, plans for Mon 21 Dec 2026

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate YELLOW: size multiplier 0.5; 3 published model tickets for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "No new burst tickets. Reader review incomplete."

## 1. Identity and binding

- Measured session: 2026-12-18 (open); plans are for **2026-12-21**, entry window 2026-12-21T09:30:00-05:00 to 2026-12-21T10:00:00-05:00 (America/New_York), full session closes 2026-12-21T16:00:00-05:00.
- Published 2026-12-18T23:20:39.932023+00:00 (run 50409321483, evening); rules version `6297a0070471`.
- Canonical record `data.json`: 13,659,600 bytes, SHA-256 `3c46429ee7979e5148aad1be1ffa5e7231f43f80af412d3199f87b17208489b3`.
- `picks.json`: 48,509 bytes, SHA-256 `f91534619e66642937be7be9ed020cc05127d845aef587c5556e7802b512db77`.
- This file renders `brief.json` (244,615 bytes, SHA-256 `8052eaa0e1779094b6dda9635c4d63c85a252d212dd8bfc8a5be744af598a905`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/50409321483.

## 2. Service state

- Run status: **degraded**; problems: universe_cached: Live listings refresh unavailable; using Nasdaq listings captured 2026-12-16 (maximum age seven days).; mail delivered.
- Delivery: Published 6:20 PM ET on Fri 18 Dec, 125.7 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Mon 21 Dec, 9:30 AM ET). (slot `after_primary`, 125.7 minutes after completion).
- Next publication (`service.expected`): the next session is 2026-12-21; it completes at 2026-12-21T16:15:00-05:00; primary slot 2026-12-21T18:16:00-05:00; retry slot 2026-12-21T20:16:00-05:00; recovery limit 2026-12-22T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2026-12-21; entry window 2026-12-21T09:30:00-05:00 to 2026-12-21T10:00:00-05:00; the morning collection starts at 2026-12-21T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-12-18T23:20:39.932023+00:00; 4,730 of 4,744 intended stocks ready (acceptance `degraded`); 3,502 measured, 14 stale.
- Stale tolerance: `tolerated` (14 stale against a limit of 47). Stale: APLM, AYTU, BGM, BMHL, CNEY, GLE, HTLM, IRDM, KELYB, LUD, MGN, MKTX, SNTG, TRSG.
- Seed: None of the 14 stale stocks is on the seed alone; each is in the directory this run selected from.
- Follow-up: The 2026-12-17 publication's 11 stocks without a 2026-12-17 bar, read again from this run's split-adjusted fetch: 9 now carry a 2026-12-17 bar (9 with zero volume); 8 would not have been listed; 1 falls under the $3 session-close policy; 2 still have no 2026-12-17 bar. A late bar is the bar the provider served at this run's check; it never becomes a signal, plan or ticket.
- Minute bars: No plan's first day needed its minute bars tonight; minute bars are retained for 7 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-12-18T23:20:39.932023+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 3 of 3 reads accepted, verdict `complete`. Chart reader cost: 3 calls for 3 names, 3 replies; 25,866 input tokens (13,686 uncached, 4,060 written to the cache, 8,120 read from it) and 1,466 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 1 feasible, 3 requested of 12; selected: GRND (opportunity), AMTM (research_ranked), AQST (research_rotating).
- Admission: 937 reaction candidates, 383 admitted to the trade band and the chart reads (323 by the 4% scan, 60 by the dollar scan on a range-expansion, higher-volume day); 554 came through the dollar scan alone without one and are research only. Of the 49 mechanical A-band names without a veto, 18 are admitted and 31 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `checked`): Earnings, estimated from SEC results filings for 3 tickets: 1 overdue, so any day; 1 already reported this quarter; 1 not established. An estimate warns and never withholds a ticket. SEC current reports (8-K) in the 14 days before the signal or since: 1 with a material item; 1 with none; 1 foreign (6-K, no items); a material item names a kind of event and withholds nothing.
- Candidate checks (flags only) for 33 of 33 names: 3 tickets, 2 listed setups, 3 reviewed bursts, 15 discovery-admitted A+/A bursts, 10 also-quiet coils. SEC merger, tender or deal filings flagged for 4 (RYTM, HPK, NVRI and 1 more); a material 8-K item for 3 (RYTM, NVRI, NUS); earnings reported after the signal, estimated in or near the hold window, or overdue for 2 (CART, MANH); the iex bar differs past the cross-check tolerance (a flag, no block) for 33 (RYTM, PERI, CART and 30 more). Unknown, and unknown is never clear: the earnings date of 6. A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a YELLOW market: 937 reaction candidates discovered, 1 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 936 mechanical grade below the regime's admitted band, 1 review lowered the grade below the admitted band. Anticipation: 787 momentum names, 226 quiet, 12 passing the coil checks, 5 listed, 3 tickets. Listed setups stopped at: 1 known corporate event, 1 ticket withheld: stop rule at the limit. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: ACM came closest at B 9.2: dollar scan alone, without a range-expansion, higher-volume day: research only, no ticket and no chart read.

## 3. Market regime

- Verdict **YELLOW** for 2026-12-18: size multiplier 0.50; grades the regime admits to a ticket: A+. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: 10-session ratio 1.1 (1926 up, 1755 down) < 2.0: not an ideal time for swing longs
- Recorded reason: up 50% in a month: 39 > the scaled hot mark of 10.8 (20 of 6,500): high bullishness, a pullback is likely
- Counts over 3,502 measured stocks (4,744 intended, 4,730 with a session bar, 1,228 under the $3.00 session close floor): up 4% 324, down 4% 102; up/down 25% in a quarter 825/802; up/down 25% in a month 166/55; up/down 50% in a month 39/12; up/down 13% in 34 days 1,139/1,371; 38.2% above the 40-day average.
- Ratios: 5-session 2.30 (1,232 up, 535 down, unrounded 2.3028); 10-session 1.10 (1,926 up, 1,755 down, unrounded 1.0974). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 3,502 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 102 | at or over | 377.1 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 1.1 | under | 1 | 1, not scaled | no | no | no |
| ratio_5d_red | red | ratio_5d 2.3 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | no | no | no |
| ratio_10d_yellow | yellow | ratio_10d 1.1 | under | 2 | 2, not scaled | yes | yes | no |
| up50_month_hot | yellow | up50_month 39 | over | 10.8 | 20 of 6,500 | yes | yes | no |

- GREEN needs all five rules quiet: fewer than 377.1 names down 4% today (it is 102); a 10-session ratio at or over 2 (it is 1.1: 1,926 up against 1,755 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 2.3, with 102 down against 324 up); and no more than 10.8 names up 50% in a month (it is 39).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: no (the 10-session ratio is 0.1 from the red line and -0.9 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-12-07 69/303 r10 1.73; 2026-12-08 100/127 r10 1.38; 2026-12-09 260/66 r10 1.46; 2026-12-10 47/479 r10 0.96; 2026-12-11 218/245 r10 0.94; 2026-12-14 70/130 r10 0.81; 2026-12-15 89/186 r10 0.68; 2026-12-16 279/96 r10 0.73; 2026-12-17 470/21 r10 0.93; 2026-12-18 324/102 r10 1.10.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $4,322.62 of the configured $30,000.00; 3 of 4 slots.
- Cut: BBIO (anticipation, withheld): ticket withheld: at the $93.94 limit, the highest fill the ticket permits, the stop $90.00 is 4.19% away, past his 4% line; the setup stands, the ticket does not
- Cut: ZIM (anticipation, withheld): Known cash-acquisition event: ZIM announced an agreement for Hapag-Lloyd to acquire its shares for $35.00 in cash. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket. The manual review is overdue; new entries remain withheld pending a source review.

## 5. Published model tickets (3)

Every ticket here is a MODEL ticket sized for the model account in section 4; SpicyStock places no order. Order kind `buy_stop_limit_oto`: a day buy stop-limit whose fill triggers a good-til-cancelled sell stop (one-triggers-the-other). The record's action word is a legacy word for an eligible ticket and never means a market-on-open order: the order is `order_as_written`. Where the buy stop is `equal` the last close, a broker takes a buy stop only above the current price, so the order can be entered as written only while the stock trades under its last close. Price states are the words of the morning receipt's rows[].price_checks: where a price sits against the ticket's lines, never an entry or a cancellation instruction. The dated lines are the model's own schedule.

### RYTM · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 12 RYTM stop-limit: stop $129.13 limit $130.42, day · OTO sell 12 RYTM stop-loss $127.41 GTC`
- levels (record): trigger $129.13; limit $130.42; stop $127.41 (lowest low of the last 3 sessions, 2.31% under the limit); gap check above $130.10; sell-half $139.46; risk a share at the limit $3.01; model size 12 shares, $1,565.04 cost, $36.12 risk (multiplier 0.25); at full size 24 shares, $3,130.08.
- Order entry: kind `buy_stop_limit_oto`; 12 shares; last close $127.55; the buy stop is `above` the last close; an open over $130.10 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $127.55 (over $130.10) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $127.41; `below_entry_floor` over $127.41 to under $129.13; `within_published_band` from $129.13 through $130.42; `above_limit` over $130.42.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $127.55
- Sizing: sized at the $130.42 limit, the highest fill the ticket permits: 12 shares put $36.12 between that fill and the $127.41 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $127.41), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $130.42 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $130.42 later in the day: cancel it rather than let it.
- Term: The sell stop at $127.41 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-21): buy only if it trades through $129.13 (limit $130.42) in the first 30 minutes; the sell stop at $127.41 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-21): if same or next day, the price reaches $139.46 (+8% from $129.13): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-21): at the close of day 1: the stop rises to the entry day's low if that is above $127.41.
- Day 2 (2026-12-22): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-23): at the day 3 close: sell at least half at the close. If day 3 closes at or below $129.13: exit: no follow-through.
- Day 4 (2026-12-24): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-28): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: This quarter's results were filed 3 Nov 2026; the next earnings report is not estimated inside this ticket's hold window Mon 21 Dec–Mon 28 Dec (an inference from filing history, not clearance).
- SEC current reports: Recent SEC current report: 8-K item 1.01 (Entry into a Material Definitive Agreement) filed 15 Dec 2026, accepted Tue 15 Dec 6:01 AM ET, before the signal session's close. An item names a kind of event, not what the filing says: read it before entry. A warning and not a refusal; only the manual event registry withholds a ticket. Other items filed in the 14 days before the signal or since: 8.01 (Other Events), 9.01 (Financial Statements and Exhibits).

### PERI · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 150 PERI stop-limit: stop $11.72 limit $11.84, day · OTO sell 150 PERI stop-loss $11.59 GTC`
- levels (record): trigger $11.72; limit $11.84; stop $11.59 (lowest low of the last 3 sessions, 2.11% under the limit); gap check above $11.87; sell-half $12.66; risk a share at the limit $0.25; model size 150 shares, $1,776.00 cost, $37.50 risk (multiplier 0.25); at full size 300 shares, $3,552.00.
- Order entry: kind `buy_stop_limit_oto`; 150 shares; last close $11.64; the buy stop is `above` the last close; an open over $11.87 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $11.64 (over $11.87) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $11.59; `below_entry_floor` over $11.59 to under $11.72; `within_published_band` from $11.72 through $11.84; `above_limit` over $11.84.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $11.64
- Sizing: sized at the $11.84 limit, the highest fill the ticket permits: 150 shares put $37.50 between that fill and the $11.59 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $11.59), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $11.84 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $11.84 later in the day: cancel it rather than let it.
- Term: The sell stop at $11.59 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-21): buy only if it trades through $11.72 (limit $11.84) in the first 30 minutes; the sell stop at $11.59 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-21): if same or next day, the price reaches $12.66 (+8% from $11.72): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-21): at the close of day 1: the stop rises to the entry day's low if that is above $11.59.
- Day 2 (2026-12-22): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-23): at the day 3 close: sell at least half at the close. If day 3 closes at or below $11.72: exit: no follow-through.
- Day 4 (2026-12-24): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-28): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: Earnings date not established: a foreign issuer files its results on forms that carry no results item. Check the company's announcement before entry.
- SEC current reports: Recent SEC current reports: a foreign issuer's reports (6-K) carry no item codes, so none was read. SEC filings are not news coverage.

### CART · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 17 CART stop-limit: stop $57.17 limit $57.74, day · OTO sell 17 CART stop-loss $55.59 GTC`
- levels (record): trigger $57.17; limit $57.74; stop $55.59 (lowest low of the last 3 sessions, 3.72% under the limit); gap check above $57.46; sell-half $61.74; risk a share at the limit $2.15; model size 17 shares, $981.58 cost, $36.55 risk (multiplier 0.25); at full size 34 shares, $1,963.16.
- Order entry: kind `buy_stop_limit_oto`; 17 shares; last close $56.33; the buy stop is `above` the last close; an open over $57.46 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $56.33 (over $57.46) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $55.59; `below_entry_floor` over $55.59 to under $57.17; `within_published_band` from $57.17 through $57.74; `above_limit` over $57.74.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $56.33
- Sizing: sized at the $57.74 limit, the highest fill the ticket permits: 17 shares put $36.55 between that fill and the $55.59 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $55.59), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $57.74 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $57.74 later in the day: cancel it rather than let it.
- Term: The sell stop at $55.59 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-21): buy only if it trades through $57.17 (limit $57.74) in the first 30 minutes; the sell stop at $55.59 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-21): if same or next day, the price reaches $61.74 (+8% from $57.17): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-21): at the close of day 1: the stop rises to the entry day's low if that is above $55.59.
- Day 2 (2026-12-22): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-23): at the day 3 close: sell at least half at the close. If day 3 closes at or below $57.17: exit: no follow-through.
- Day 4 (2026-12-24): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-28): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: Earnings were estimated about Mon 9 Nov (±7 days), from last year's results filing of 10 Nov 2025, accepted before that day's open, and no results filing has come since: a report could come any day, including inside this ticket's hold window Mon 21 Dec–Mon 28 Dec. An estimate from SEC filings, not an announced date: check the company's announcement before entry.
- SEC current reports: Recent SEC current reports: none (8-K) filed in the 14 days before the signal or since. SEC filings are not news coverage.

## 6. Admitted trade-band candidates (18 of 49 in the band; 937 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2026-12-21, day 2 = 2026-12-22, day 3 = 2026-12-23, day 4 = 2026-12-24, day 5 = 2026-12-28. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 33 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (7 of 18 listed: every ticket and reviewed name, then the first 4 others)

### GRND · Grindr Inc. Common Stock · rank 51 · A+ 9.00, final B · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $18.46 (7.20% from $17.22), open $17.33, high $18.68, low $17.26; volume 3,357,212 (1.44x the prior session, 1.74x its 50-session average), dollar volume $62M; 18.5% over its 20-session average; route both (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.05 · **L+** er=0.42 r2=0.76 leg_sessions=32 leg_gain_pct=38.3 · **Y** breakouts_in_move=1 sessions_since_move_start=34 gain_since_move_start_pct=45.9 · **N+** prior_day_pct=-2.05 prior_range_pct=2.7 negative=yes narrow=no median_range_pct=4.8 · **C~** base_sessions=2 breakdowns=0 bursts_in_base=0 giveback=0.19 tightness=0.64 base_volume_vs_leg=1.17 base_volume_vs_avg=1.18 · **H** close_pos=0.85 close_above_open=yes · **RE+** vs_prior_5=1.4 vs_prior_10=1.4 bar_range_pct=7.7 · **VOL** volume_vs_prior=1.44 volume_vs_avg50=1.74 volume_rank_60=5 cv_required=no. Base 2026-12-16 to 2026-12-17, $17.07 to $18.14; extension: close 18.5% vs its 20-SMA, 31.9% over 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, B 7.5 (opportunity).
  - Reader's reason (commentary): The base is only 2 sessions long, which is outside Bonde's 3–20 session requirement and recorded as a PARTIAL on C; visually the shaded box covers just two bars, confirming the measurement. The prior leg from late October through mid-December is a genuine stair-step advance with good linearity, and the burst bar itself closes near its high with solid range expansion, but the ultra-short consolidation means there is almost no evidence of genuine supply absorption before the breakout. The move is also 45.9% off its start with the close already 18.5% above the 20-SMA, adding extension risk on top of the base defect.
  - Reader's main risk (commentary): A two-session base provides almost no consolidation evidence, and the stock is already extended well above its moving averages after a 38% leg, leaving little margin if the burst fails to follow through.
  - Reader's entry note (not the ticket): Skip if the open gaps more than 1% above the signal close of 18.46 or if the first 30 minutes show a fade back below the prior day's high around 17.60.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $18.48; limit $18.71; stop $17.97 (half_range, 3.96% under the limit); day-2 line $19.20; skip if it opens under $18.09; sell-half $20.13; risk a share at the limit $0.74; model size 50 shares, $935.50 cost, $37.00 risk (multiplier 0.25); at full size 101 shares, $1,889.71.
- No ticket: review lowered the grade below the admitted band (stage `review_downgraded`).

### AMTM · Amentum Holdings Inc. Common Stock · rank 52 · A 8.50, final B · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $25.52 (5.50% from $24.19), open $24.20, high $25.59, low $24.20; volume 3,772,854 (1.29x the prior session, 1.54x its 50-session average), dollar volume $96.3M; 5.0% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.12 · **L** er=0.32 r2=0.78 leg_sessions=48 leg_gain_pct=39.8 · **Yx** breakouts_in_move=4 sessions_since_move_start=56 gain_since_move_start_pct=40.8 · **N+** prior_day_pct=-0.12 prior_range_pct=1.8 negative=yes narrow=yes median_range_pct=3.2 · **C** base_sessions=8 breakdowns=0 bursts_in_base=0 giveback=0.25 tightness=0.69 base_volume_vs_leg=1.09 base_volume_vs_avg=1.05 · **H+** close_pos=0.95 close_above_open=yes · **RE+** vs_prior_5=1.69 vs_prior_10=1.64 bar_range_pct=5.4 · **VOL** volume_vs_prior=1.29 volume_vs_avg50=1.54 volume_rank_60=6 cv_required=no. Base 2026-12-08 to 2026-12-17, $24.03 to $26.10; extension: close 5.0% vs its 20-SMA, 21.4% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, B 6.5 (research_ranked); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The single most decisive factor is the Y FAIL: today would be the fifth breakout of a move that started 56 sessions ago with a 40.8% gain, meaning the trend is visibly mature and repeated pushes out of a rising channel are visible on the chart from late October through December. The base itself is tight and orderly (8 sessions, no breakdowns, tightness 0.69) and the signal bar is clean (close_pos 0.95, no upper tail), but a fifth breakout attempt in a 56-session, 40%-gain move is the textbook 'third-day buyer becomes the bag holder' concern at a larger scale.
  - Reader's main risk (commentary): Five breakouts into a 40% move means late-stage momentum with diminishing follow-through odds, as confirmed by the prior-breakout note showing only 2 of 4 worked.
  - Reader's entry note (not the ticket): Skip if AMTM gaps up more than 1% above the signal close at the open, or if it opens below the signal day's midpoint (~24.86) and shows no immediate buying interest in the first 30 minutes.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $25.55; limit $25.92; stop $24.89 (half_range, 3.97% under the limit); day-2 line $26.54; skip if it opens under $25.01; sell-half $27.84; risk a share at the limit $1.03; model size 36 shares, $933.12 cost, $37.08 risk (multiplier 0.25); at full size 72 shares, $1,866.24.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### AQST · Aquestive Therapeutics Inc. Common Stock · rank 449 · A 8.00, final skip · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $4.26 (4.93% from $4.06), open $4.05, high $4.30, low $4.05; volume 3,633,809 (1.03x the prior session, inside the near-volume band, 1.45x its 50-session average), dollar volume $15.5M; 8.0% over its 20-session average; route burst (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.25 · **L+** er=0.61 r2=0.64 leg_sessions=17 leg_gain_pct=31.2 · **Y+** breakouts_in_move=0 sessions_since_move_start=19 gain_since_move_start_pct=23.1 · **N** prior_day_pct=-0.25 prior_range_pct=5.9 negative=yes narrow=no median_range_pct=5.3 · **Cx** base_sessions=2 breakdowns=1 bursts_in_base=0 giveback=0.56 tightness=1.82 base_volume_vs_leg=1.71 base_volume_vs_avg=1.62 · **H** close_pos=0.84 close_above_open=yes · **REx** vs_prior_5=0.41 vs_prior_10=0.41 bar_range_pct=5.9 · **VOL** volume_vs_prior=1.03 volume_vs_avg50=1.45 volume_rank_60=9 cv_required=no. Base 2026-12-16 to 2026-12-17, $3.98 to $4.72; extension: close 8.0% vs its 20-SMA, 15.1% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, skip 4.5 (research_rotating); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The consolidation is only 2 sessions long — outside Bonde's minimum of 3 — and gave back 0.56 of the prior leg with a tightness ratio of 1.82, meaning the base is wide and loose rather than quiet and orderly. The range-expansion check also fails hard: the burst bar's range is only 41% of the largest bar in the prior 5 and 10 sessions, so there is no genuine expansion out of compression. Together, a structurally invalid base and a non-expanding burst bar make this plan wrong.
  - Reader's main risk (commentary): A 2-session base with 56% giveback and no range expansion means there is no real consolidation to burst from, and prior breakouts in this name worked only 1 of 4 times.
  - Reader's entry note (not the ticket): Skip if the open is below the burst day's close of 4.26 or if the first 30 minutes show no buying interest above the prior day's high.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $4.28; limit $4.34; stop $4.17 (half_range, 3.92% under the limit); day-2 line $4.43; skip if it opens under $4.17; sell-half $4.64; risk a share at the limit $0.17; model size 220 shares, $954.80 cost, $37.40 risk (multiplier 0.25); at full size 441 shares, $1,913.94.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### BAH · Booz Allen Hamilton Holding Corporation Common Stock · rank 2 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $107.10 (4.92% from $102.08), open $102.41, high $108.28, low $102.21; volume 5,849,384 (2.70x the prior session, 2.70x its 50-session average), dollar volume $626.5M; 9.9% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.57 · **L+** er=0.55 r2=0.76 leg_sessions=47 leg_gain_pct=62.1 · **Yx** breakouts_in_move=4 sessions_since_move_start=54 gain_since_move_start_pct=59 · **N+** prior_day_pct=-0.57 prior_range_pct=2.6 negative=yes narrow=no median_range_pct=3.4 · **C** base_sessions=7 breakdowns=0 bursts_in_base=0 giveback=0.28 tightness=0.93 base_volume_vs_leg=1.17 base_volume_vs_avg=1.14 · **H** close_pos=0.81 close_above_open=yes · **RE+** vs_prior_5=1.39 vs_prior_10=1.12 bar_range_pct=5.7 · **VOL+** volume_vs_prior=2.7 volume_vs_avg50=2.7 volume_rank_60=1 cv_required=no. Base 2026-12-09 to 2026-12-17, $99.82 to $112.59; extension: close 9.9% vs its 20-SMA, 29.6% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $107.21; limit $109.63; stop $105.25 (half_range, 4.00% under the limit); day-2 line $111.38; skip if it opens under $104.96; sell-half $116.82; risk a share at the limit $4.38; model size 8 shares, $877.04 cost, $35.04 risk (multiplier 0.25); at full size 17 shares, $1,863.71.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### VZ · Verizon Communications Inc. Common Stock · rank 6 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $50.11 (3.38% from $48.47), open $48.76, high $50.11, low $48.55; volume 71,909,682 (3.60x the prior session, 2.89x its 50-session average), dollar volume $3603.4M; 4.7% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2** up_run=1 up_closes=2 prior_day_pct=1.34 · **L** er=0.33 r2=0.82 leg_sessions=41 leg_gain_pct=17 · **Y+** breakouts_in_move=0 sessions_since_move_start=49 gain_since_move_start_pct=20.3 · **Nx** prior_day_pct=1.34 prior_range_pct=2.2 negative=no narrow=no median_range_pct=1.9 · **C** base_sessions=8 breakdowns=0 bursts_in_base=0 giveback=0.27 tightness=0.95 base_volume_vs_leg=0.85 base_volume_vs_avg=0.87 · **H+** close_pos=1 close_above_open=yes · **RE+** vs_prior_5=1.24 vs_prior_10=1.03 bar_range_pct=3.1 · **VOL+** volume_vs_prior=3.6 volume_vs_avg50=2.89 volume_rank_60=2 cv_required=no. Base 2026-12-08 to 2026-12-17, $47.22 to $49.56; extension: close 4.7% vs its 20-SMA, 9.6% over 20 sessions.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $50.16; limit $50.57; stop $48.55 (burst_low, 3.99% under the limit); day-2 line $52.11; skip if it opens under $49.11; sell-half $54.62; risk a share at the limit $2.02; model size 18 shares, $910.26 cost, $36.36 risk (multiplier 0.25); at full size 37 shares, $1,871.09.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### AAPL · Apple Inc. Common Stock · rank 7 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $337.76 (2.75% from $328.73), open $331.72, high $338.80, low $326.33; volume 146,541,676 (2.34x the prior session, 3.26x its 50-session average), dollar volume $49495.9M; -2.1% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=1 prior_day_pct=0.66 · **L** er=0.22 r2=0.78 leg_sessions=60 leg_gain_pct=15.2 · **Y+** breakouts_in_move=0 sessions_since_move_start=2 gain_since_move_start_pct=3.4 · **N** prior_day_pct=0.66 prior_range_pct=1.5 negative=no narrow=yes median_range_pct=1.9 · **Cx** base_sessions=23 breakdowns=0 bursts_in_base=0 giveback=0.7 tightness=0.96 base_volume_vs_leg=1.03 base_volume_vs_avg=0.98 · **H+** close_pos=0.92 close_above_open=yes · **RE+** vs_prior_5=1.32 vs_prior_10=1.16 bar_range_pct=3.7 · **VOL+** volume_vs_prior=2.34 volume_vs_avg50=3.26 volume_rank_60=1 cv_required=yes. Base 2026-11-16 to 2026-12-17, $323.20 to $360.83; extension: close -2.1% vs its 20-SMA, -3.3% over 20 sessions; prior breakouts worked 1 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $338.10; limit $339.92; stop $326.33 (burst_low, 4.00% under the limit); day-2 line $351.27; skip if it opens under $331.00; sell-half $367.11; risk a share at the limit $13.59; model size 2 shares, $679.84 cost, $27.18 risk (multiplier 0.25); at full size 5 shares, $1,699.60.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### AOMR · Angel Oak Mortgage REIT Inc. Common Stock · rank 9 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $4.90 (9.62% from $4.47), open $4.54, high $4.92, low $4.49; volume 400,257 (1.02x the prior session, inside the near-volume band, 2.42x its 50-session average), dollar volume $2M; -4.1% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.19 · **L+** er=0.43 r2=0.59 leg_sessions=9 leg_gain_pct=5.7 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=9.6 · **N** prior_day_pct=-2.19 prior_range_pct=4.7 negative=yes narrow=no median_range_pct=4.6 · **Cx** base_sessions=37 breakdowns=8 bursts_in_base=3 giveback=5.85 tightness=1.99 base_volume_vs_leg=2.12 base_volume_vs_avg=1.14 · **H+** close_pos=0.95 close_above_open=yes · **RE+** vs_prior_5=1.09 vs_prior_10=1.09 bar_range_pct=8.8 · **VOL+** volume_vs_prior=1.02 volume_vs_avg50=2.42 volume_rank_60=3 cv_required=yes. Base 2026-10-27 to 2026-12-17, $4.44 to $7.48; extension: close -4.1% vs its 20-SMA, -10.4% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 0 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $4.92; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $5.10; skip if it opens under $4.80.
- Plan rule refusal: ticket withheld: no limit above the $4.92 buy stop keeps a stop inside his 4% line — the burst day's low $4.49 caps the limit at $4.67, at or under that buy stop; the bar's midpoint $4.71 caps the limit at $4.90, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### 6b. Compact rows (11 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. Every row stopped at stage `grade` (mechanical grade below the regime's admitted band) unless its ticker carries another in brackets. 

| ticker | gain % | vol x | $ vol M | ext % | grade | checks | trigger | limit | stop | sell-half | risk/sh | shares |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ARKO | 5.31 | 5.2 | 19.9 | 0.7 | A 8 | 2+ L+ Y N Cx H REx VOL+ | 3.39 | withheld | n/a | n/a | n/a | n/a |
| B | 0.7 | 2.4 | 699.4 | -1.4 | A 8 | 2 L+ Y N Cx H RE+ VOL+ | 34.67 | 35.53 | 34.11M | 37.79 | 1.42 | 26/52 |
| EMBC | 6.23 | 1.84 | 13.4 | -0.9 | A 8 | 2+ L Y N Cx H+ REx VOL | 7.52 | 7.56 | 7.26M | 8.16 | 0.3 | 125/250 |
| ESTC | 3.69 | 1.59 | 342.9 | -1.2 | A 8 | 2+ L Y N Cx H+ RE VOL | 79.52 | 80.22 | 77.02M | 86.64 | 3.2 | 11/23 |
| GECC | 5.68 | 1.01* | 0.6 | 0.9 | A 8 | 2+ L+ Y+ N Cx H RE+ VOL | 5.04 | 5.12 | 4.92M | 5.48 | 0.2 | 187/375 |
| HLP | 11.35 | 1.19 | 0.3 | -1.4 | A 8 | 2+ L+ Y+ N Cx H RE+ VOLx | 3.16 | withheld | n/a | n/a | n/a | n/a |
| HPK | 10 | 1.05* | 5.2 | -3.2 | A 8 | 2+ L Y+ N Cx H+ REx VOLx | 6.95 | withheld | n/a | n/a | n/a | n/a |
| INSE | 10.15 | 3.97 | 3 | 5.5 | A 8 | 2+ L+ Y N Cx H+ RE+ VOLx | 3.71 | withheld | n/a | n/a | n/a | n/a |
| MANH | 3.78 | 1.82 | 347.2 | -2.7 | A 8 | 2+ L Y+ N+ Cx H RE+ VOL+ | 241.99 | 247.52 | 237.62M | 263.7 | 9.9 | 3/7 |
| RPAY | 5.57 | 2.82 | 4.8 | -8.4 | A 8 | 2+ L Y+ N Cx H REx VOL | 3.43 | 3.45 | 3.32M | 3.72 | 0.13 | 288/576 |
| YOU | 5.07 | 2.69 | 207.5 | 0.8 | A 8 | 2+ L+ Y+ N+ Cx H REx VOL+ | 54.92 | 55.83 | 53.6M | 59.85 | 2.23 | 16/33 |

## 7. Research tail (919 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (31): DIS, CON, GKOS, PGNY, ALRM, BBW, BRC, COST, CVX, CW, DOCU, DTM, EBAY, EIG, ENB, EQT, ESTA, EXE, GD, GILD, KBR, LHX, MC, NDSN, OR, RGLD, RPM, TIGO, TRP, VSAT, XOM
- mechanical grade B, below the trade band (180): ACM, CME, LLYVK, PG, DPZ, FWONA, ICE, LLYVA, MRSH, ATI, BCO, BEPC, SNDA, AGYS, ED, IEX, LAMR, MAR, RACE, SCL, STRW, TDY, TPR, USFD, VSNT, VSXY, AVEX, CBOE, CHTR, CPA, GRDN, HAWK, ITT, PRG, PSN, STN, TRUP, VCEL, ABM, ACHC, ACI, ADBE, ADIG, AGI, AGIO, AII, AIZ, ALOY, ALV, ANDG, APA, ASTS, ATMU, ATNI, AVPT, BCPC, BETA, BKNG, BKSY, CAH, CAR, CDRE, CHD, CMCSA, CNX, COKE, CRI, CVSA, DBD, DIN, DORM, DRS, EEFT, EG, ELVA, EME, EUDA, EVR, FA, FANG, FC, FCX, FIVE, FUBO, G, GCT, GILT, GO, GVA, HII, HON, ICFI, IMO, IPI, IRTC, IT, ITRN, ITW, JNJ, JOBY, KNTK, KRMN, KTOS, LIN, LMT, LOAR, LUNR, LYV, MA, MARA, MCD, MCK, MDA, METCB, MIAX, MSCI, MSFT, MTD, MUSA, NAVN, NDAQ, NE, NEM, NEXT, NOC, NRC, NSC, NSIT, NSSC, PAYC, PBH, PCAR, PEP, PH, PM, PNC, PRDO, PRGO, PRI, PYPL, RCL, RDW, RIVN, RL, RSG, SAIC, SCM, SEPN, SIGI, SIND, SLB, SLDE, SOFI, SOLV, SPGI, SPOT, STEP, STRZ, STZ, SU, SUPN, TDC, TKO, TM, TPC, TRIP, TSLA, UNP, URI, USPH, VEEV, VGNT, VIA, VNT, VOYG, VRSN, WST, YSS, YSWY, ZDGE
- mechanical grade C, below the trade band (220): GDYN, REGN, SN, BWA, CASY, FCFS, NTH, SCCO, TSAT, AEM, AMCX, AMZN, AN, AU, BALY, BMI, CHDN, DAL, ECL, GM, GPN, ICUI, INFQ, JAZZ, LIFE, MMS, NABL, NTRS, PAR, PLUS, PVH, RICK, ROP, SA, SBAC, SKYW, SOBO, SYY, TGT, TRGP, TW, ULS, WGS, CLMB, META, PCOR, PUBM, TENB, WWD, OOMA, ABNB, ACMR, ACN, ADI, ADP, ADUS, ALGN, ALIT, ALL, ALSN, AMAT, AMP, APEI, ARQQ, ASC, AUGO, AVAV, AXON, AXP, BBY, BETR, BKD, BL, BLK, BNY, BRO, BTSG, BWXT, CALM, CALX, CHKP, CMG, COF, CSCO, CSL, CTEV, CTRN, CVI, CWST, DAC, DCBO, DCO, DD, DE, DMRC, DRI, DSGX, DTIL, ECO, EHC, ELF, ENSG, ETON, ETSY, EVC, FCNCA, FDS, FEAM, FLOC, FLUT, FLY, FRO, FSLR, FTAI, GDDY, GPC, GS, GWW, HCA, HEI, HRI, HURN, IBP, INOD, INSP, INSW, IQV, ISRG, J, JXN, KKR, KLAC, LAD, LAES, LAKE, LBRT, LOPE, LOW, LRCX, LZM, MCO, MITK, MLM, MOBI, MSI, MZTI, NAT, NCLH, NEE, NNI, NUAI, NXST, OKE, OLLI, ONDS, OSIS, PACS, PATK, PAYX, PHIN, PL, PLNT, POOL, PTLO, PUMP, QNT, QTWO, RES, RJET, RJF, RKLB, ROC, ROOT, RS, RSKD, SBUX, SCSC, SIG, SII, SILC, SPIR, SPSC, SSMR, STE, STNG, SWK, SYM, TATT, TBI, TCX, TDG, TEL, THO, TMUS, TPG, TREO, TRNS, TRV, TTAN, TTWO, TXRH, TYL, UAL, ULTA, UMAC, UNFI, UNIT, USLM, UUUU, VG, VITL, VRT, VVX, WDFC, WLDN, WOR, WPM, WS, WWB, XE
- quality veto: up_days (89): ASND, KNSA, SCZM, AKAM, S, APP, BAND, CLF, GTLB, HNGE, NVTS, OSPN, PLAY, PLTR, QDEL, RIG, SLGL, WFRD, WULF, AAON, CCI, DT, GEV, ADEA, AEHR, AIP, AMD, AMT, ANT, ARAY, ATEN, CEG, CRWV, EQIX, FEIM, FIX, FORM, GSIT, IBTA, ILMN, LASR, LFTO, LGN, MU, NTAP, ORCL, RBRK, REED, RIOT, SEI, STM, BTDR, CLS, CORZ, IREN, LMND, ANET, AVGO, FLEX, HUM, ATER, BB, BE, CDW, EXTR, FFIV, FN, FTNT, GNRC, KD, LCU, LITE, LSCC, NET, NTSK, PANW, PRLD, PSQL, RDWR, SANM, TLS, WOLF, HUT, IONQ, NBIS, WCT, AEIS, WYFI, XNDU
- quality veto: not_linear (180): AVZO, CCSI, COP, DAN, FLXS, NWCL, PAHC, PPC, RNR, RTX, STLD, SWKS, TCPC, LINC, ATRC, BLBD, CVLT, NTR, SJM, WMB, AA, AGCO, AIRO, AMR, BA, BAP, BURL, CACI, CAVA, CHRD, CLH, CMC, CNR, COIN, CRCL, CRGY, CRK, DKS, EOG, GE, GPOR, GRDX, HCC, HRMY, MBLY, MSTR, NESR, NEU, NWPX, OTTR, PMTS, PTEN, RMD, ROST, SECZ, SEIC, SHOP, SMWB, SNOW, SSNC, V, VTOL, WBTN, ZBIO, ARW, CF, DK, EL, EMR, HNI, NGVT, ROK, TEX, UFPT, VOGX, CVNA, MAIR, MIR, MRCY, RBLX, AMRO, APPF, ASPN, AVNW, BIO, BSP, CACC, CHPT, CLFD, CNXC, DELL, DGII, ECPG, ELV, EXPE, FOUR, HCI, HP, HUBB, IDCC, IOND, JACK, JBHT, LPG, LPLA, NHC, NUTX, NVDA, ON, PAYS, PI, PVLA, RAL, RXRX, SAIA, SAIL, SDRL, SEDG, SGI, SPCX, STRA, SWBI, SXC, TXG, U, UHS, XPRO, GENI, KEYS, LDOS, LOGI, MELI, QCOM, SUJA, VIRT, ZBRA, ALNY, AVT, BW, CDNS, CNXN, COHR, CRL, DAVE, EE, ENVA, FLR, FLS, FTK, HOOD, IBM, IMC, JCI, LMB, MYRG, NPO, OC, OUST, PENG, PRLB, QLYS, QSR, QUIK, RELL, ROG, SHW, SMCI, SNDK, SNPS, SRZN, WBI, XMTR, SNX, UI, AMG, CIEN, FET, FSS, JUNS, NVEC
- mechanical grade skip, below the trade band (176): AUR, BTU, DCH, LEU, LNN, METC, MP, NNE, QSPC, RGR, SBMT, SMR, ATEX, BWLP, CVCO, DLTR, DNA, DOV, DY, ELVN, EPAM, EXLS, HCKT, IBEX, JKHY, LFUS, NXT, PPG, RDVT, RHI, SMC, TEN, TRXB, VLO, WCC, ZTS, CR, RHLD, KALU, AADX, ACDC, ADSK, AEVA, AEYE, AJG, ALGT, AMBQ, AMRC, AON, AOSL, APH, ARES, AX, AXTI, AYI, BDC, BFH, BGIN, BHE, BJRI, BLZE, BOOM, BOOT, BX, COCO, CPAY, CSW, DXPE, EFOR, ESE, FBYD, FRHC, GPI, HOST, INTC, INTU, ITRI, JBTM, JLL, KFRC, KMX, KPLT, KRUS, LB, LUMN, MAN, MANE, MASS, MEOH, MFP, MHK, MMM, MPC, MPWR, MRX, NUE, PBF, PSIX, PSX, QVCG, R, REAL, RELY, RH, RPD, RUN, SEZL, SPXC, TMDX, TTD, TTMI, TXN, UCTT, VC, VPG, VSEC, W, WEX, WING, AGLT, AP, AXSM, BKR, CABO, CDLR, CVU, DOCN, GBC, GIXI, GLW, GOOG, GOOGL, KWR, MSM, OKLO, QBTS, QUBT, RGTI, TSSI, UTI, WRLD, CCL, FRMM, IA, KSS, MTSI, POWL, SHAK, BFLY, C, ETN, GIL, UBER, FLNT, PWR, RFIL, STRL, AESI, AMPX, BRUN, CAT, EAT, FPS, IBKR, IESC, LCID, LUCK, MOVE, NN, PLXS, TH, AGX, DUOL, GRPN, NVT, SITM
- quality veto: up_days, not_linear (43): ECHO, AMWL, APLD, BLSH, ESLT, FIVN, FRD, HPE, LTRX, RDDT, SUNB, TWST, VST, BVS, CHEF, CRWD, DLR, ELMT, FSLY, HONA, JLHL, MCHP, NRG, NVMI, OKTA, P, PRIM, TDW, TLN, YDES, ZETA, ALAB, CBRS, MRVL, NXPI, RMBS, SFIX, AZR, JBL, QMCO, SMTC, TEM, ZS

## 8. Setting up (anticipation): 5 listed, 10 also quiet

Of 787 momentum names, 226 quiet, 12 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### RYTM · Rhythm Pharmaceuticals Inc. Common Stock · listed 1 · TICKET (order and schedule in section 5)

- Measured: close $127.55 (-0.21% today); setups TI65, MDT; compress 0.30, tight days 5, quiet days 7, volume ratio 3.63, ADR 3.0%, extension 1.05; box $122.51 to $129.00 over 6 sessions (2026-12-11 to 2026-12-18).
- Its order, levels, event state and earnings warning are in section 5.

### BBIO · BridgeBio Pharma Inc. Common Stock · listed 2 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $92.05 (-0.07% today); setups TI65, MDT; compress 0.71, tight days 7, quiet days 6, volume ratio 1.35, ADR 3.3%, extension 1.04; box $89.04 to $92.92 over 6 sessions (2026-12-11 to 2026-12-18).
- research levels (record; no order is offered at them): trigger $93.01; limit $93.94; stop $90.00 (lowest low of the last 3 sessions, 4.19% under the limit); gap check above $93.89; sell-half $100.45; risk a share at the limit $3.94; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $93.94 limit, the highest fill the ticket permits, the stop $90.00 is 4.19% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $92.05
- Event registry: not_in_registry.

### PERI · Perion Network Ltd. Ordinary Shares · listed 3 · TICKET (order and schedule in section 5)

- Measured: close $11.64 (0.26% today); setups TI65, MDT; compress 0.39, tight days 5, quiet days 6, volume ratio 2.36, ADR 0.8%, extension 1.03; box $11.59 to $11.70 over 4 sessions (2026-12-15 to 2026-12-18).
- Its order, levels, event state and earnings warning are in section 5.

### ZIM · ZIM Integrated Shipping Services Ltd. Ordinary Shares · listed 4 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $32.84 (0.58% today); setups TI65; compress 0.68, tight days 3, quiet days 6, volume ratio 0.92, ADR 2.0%, extension 1.05; box $31.71 to $32.93 over 4 sessions (2026-12-15 to 2026-12-18).
- research levels (record; no order is offered at them): trigger $32.96; limit $33.29; stop $32.20 (lowest low of the last 3 sessions, 3.27% under the limit); gap check above $33.50; sell-half $35.60; risk a share at the limit $1.09; the plan rule refused it, so no model size is stated.
- No ticket: Known cash-acquisition event: ZIM announced an agreement for Hapag-Lloyd to acquire its shares for $35.00 in cash. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket. The manual review is overdue; new entries remain withheld pending a source review. (stage `event`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $32.84
- Event registry: review_required; review overdue.

### CART · Maplebear Inc. Common Stock · listed 5 · TICKET (order and schedule in section 5)

- Measured: close $56.33 (0.09% today); setups TI65; compress 0.46, tight days 3, quiet days 5, volume ratio 0.52, ADR 1.5%, extension 0.99; box $55.59 to $57.11 over 10 sessions (2026-12-07 to 2026-12-18).
- Its order, levels, event state and earnings warning are in section 5.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| SYNA | DT | 117.80 | 0.41 | 3 | 0.92 | 118.34 | 116.50 | 1.6 | outside the top 5 |
| SMMT | DT/TI65/MDT | 23.44 | 0.68 | 5 | 0.70 | 24.97 | 22.35 | 11.7 | stop wider than 4% |
| RHLD | TI65/MDT | 173.34 | 0.72 | 4 | 1.13 | 175.17 | 163.34 | 7.2 | stop wider than 4% |
| GPGI | TI65/MDT | 16.92 | 0.64 | 3 | 1.08 | 17.12 | 15.97 | 7.2 | stop wider than 4% |
| PBLS | TI65 | 35.41 | 0.60 | 3 | 2.06 | 36.29 | 33.06 | 9.8 | stop wider than 4% |
| HAE | DT/TI65/MDT | 133.04 | 0.73 | 3 | 1.13 | 135.07 | 126.95 | 6.4 | stop wider than 4% |
| NVRI | TI65 | 23.71 | 0.70 | 3 | 0.63 | 24.36 | 23.36 | 4.3 | stop wider than 4% |
| NUS | TI65 | 5.18 | 0.30 | 7 | 2.08 | 5.31 | 5.16 | 2.9 | failed extension |
| BMRN | TI65 | 65.35 | 0.87 | 5 | 1.03 | 66.30 | 64.55 | 2.7 | failed compress |
| XERS | DT/TI65/MDT | 20.60 | 0.84 | 4 | 1.03 | 20.86 | 19.90 | 4.8 | failed compress |

## 9. Open model plans (0)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.


## 10. Model record

- Scorecard: 37 plans in 60 sessions (2026-09-24 to 2026-12-18): 6 settled (2 wins, 4 losses, 0 even), 0 open, 3 pending, 1 uncertain, 21 not filled, 6 unmeasured; sum of R -0.02.
- Readable as a rate: **no** (needs 20 settled); win rate n/a, average R n/a, median R n/a. These are model plans walked on bars, not trades, and no edge is established.
- How it is counted: from bars alone, a model and not a brokerage record: a daily bar books a fill only at the next open at or over the trigger and at or under the limit; a day that reaches the trigger after the open is read again from that session's retained minute bars, which book a fill in the first 30 minutes at the trigger (or the crossing minute's open over it), none after it, and leave a crossing minute that cannot order the fill against the limit or the stop uncertain; without those minutes such a day, whether or not its low also reached the stop, and an open past the limit or under the skip line that could still have filled are uncertain, counted here and in no rate; a fill at the open whose day then reaches the stop is booked at exactly the stop; the published stop is one R on the whole position, every sale weighted by the whole shares it sold; with complete bars, settled by day 5
- The model record counts 37 tickets issued from 2026-10-08 through 2026-12-18: 31 distinct setups, and 6 tickets that issued a setup again on a later night.
- By ticket: 6 settled, 3 awaiting first session, 1 uncertain, 21 not filled, 6 missing or stale bars. By setup: 6 settled, 3 awaiting first session, 1 uncertain, 17 not filled, 4 missing or stale bars.
- Issued more than once: OGN anticipation 2 times (2026-10-27 to 2026-10-28); MFIC anticipation 4 times (2026-11-09 to 2026-11-13); UTZ anticipation 2 times (2026-11-10 to 2026-11-11); AWK anticipation 2 times (2026-12-08 to 2026-12-09). No ticket that was later issued again has a fill known, so re-issues raise the ticket counts and add nothing to the sum of R.
- The 6 settled tickets sum to -0.02R (2 wins, 4 losses, 0 breakeven). Below 20 settled tickets the record prints no rate.
- The tickets were sized against 3 model accounts: $10,000 at 0.5% risk (2 tickets, 1 settled, +0.41R, +$2.24 in model dollars); $2,000 at 0.5% risk (8 tickets, 1 settled, +3.02R, +$5.25 in model dollars); $30,000 at 0.5% risk (27 tickets, 4 settled, -3.45R, -$102.60 in model dollars).
- A sum of R is not a sum of dollars: R counts each ticket as one unit whatever its size. The settled tickets sum to -0.02R and to -$95.11 in model dollars.
- 4 settled tickets ended on a stop. As the model books them, a stop first reached inside a session at exactly the stop price, the sum is -3.45R (-$102.60). With the same exits at the stop day's close it is -5.51R (-$163.37): what holding to the close would have been, not a fill estimate. At the stop day's low, a worst-case bound, it is -6.85R (-$203.08).
- Under those readings the settled sum is -0.02R as booked, -2.08R at the closes and -3.42R at the lows.
- VIK 2026-11-04: the retained minute bars first reach the stop at 09:58 ET, in a minute that opened at $88.26 with a low of $88.09; at that low the ticket reads -1.03R.
- 2 settled tickets held 1 share and sold it whole at the half-sale step, because 1 share cannot be halved: SN +0.41R, EXEL +3.02R. Walked over the same bars at 2 shares: SN +0.22R, EXEL +2.62R. With those readings the settled sum is -0.61R.
- 1 ticket is uncertain: the bars cannot say whether it filled, and it is in no sum. MCS 2026-10-28 reads -0.91R if filled at its $28.75 limit and -0.88R if filled at its $28.47 trigger. These are bounds, not results.
- 3 counted tickets were withdrawn by a later run of their own session and stay in the record and in these counts: MG 2026-10-08, SN 2026-10-08 (settled, +0.41R), ZIM 2026-10-09.
- Model-record block (version 1): 37 tickets; settled 6, open 0, pending 3, uncertain 1, not_filled 21, unmeasured 6, unreadable 0, unscored 0; sum of R -0.02. Computed by the evening run from that run's fetched bars; its ticket count, bucket counts and sum of R are held to the record's scorecard, the rest is carried as computed.
- Model record, definitions: A ticket is one night's order for one stock. The scorecard counts every retained ticket once.
- Model record, definitions: A setup is a chain of tickets of one ticker and kind: a ticket continues the chain when it was issued within 5 sessions after the ticket before it and that one has no fill known (not filled, awaiting its first session, or without bars). A setup's bucket is its last ticket's.
- Model record, definitions: An era is the tickets sized against one model account (equity and risk percent).
- Model record, definitions: R is a settled ticket's model result over its risk at the model entry (the entry less the published stop, on the whole position), every sale weighted by the whole shares it sold. It counts each ticket as one unit whatever its size.
- Model record, definitions: Model dollars are a settled ticket's sale prices less its model entry, times the shares sold.
- Model record, limits: A model from bars alone, not a brokerage record: no fees, spread, slippage, tax or real execution is measured, and nothing here knows what anyone holds.
- Model record, limits: Minute bars are retained only for a first day the daily bar could not place, so a stop day usually has its daily bar alone and its range stays between that day's low and the stop.
- Model record, limits: A ticket's account is the publishing record's own, the previous brief's for the same evidence id, or the seed read off the publications in git; an account none of them gives is not guessed.
- Model-record tables: not printed here, to keep this file within its bound; brief.json carries every one.
- Pick ledger (picks.json): 37 picks over 29 distinct tickers; repeated: MFIC x4, AWK x2, CART x2, OGN x2, PERI x2, UTZ x2; by kind anticipation 34, burst 3; by regime at the pick yellow 37; picks in the scorecard window 37 against 37 plans counted. A pick is one published model ticket; the same stock listed on several nights is several picks, and each counts as its own plan in the scorecard. Picks made under different archived accounts are sized differently; a pick carries its shares, not the account it was sized for.

| picked | ticker | kind | regime | shares | trigger | limit | stop |
|---|---|---|---|---|---|---|---|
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

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-11-25, 23 days before the measured session 2026-12-18. 6 of 6 unresolved entries are past their review date: ZIM 16 days, ARX 1 days, BWIN 1 days, CCC 1 days, MG 1 days, PRTH 1 days. Each stays blocked for a SpicyStock ticket; this record does not establish its current status. 1 of the 952 listed rows (937 bursts, 5 setting up, 10 also quiet) are in the registry: ZIM (setting up, review_required). A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 951 listed names, an earnings date was read for 27 and SEC filings for 33 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2026-12-17); PRTH (cash_acquisition, announced 2026-09-21, review due 2026-12-17); ARX (cash_acquisition, announced 2026-08-13, review due 2026-12-17); BWIN (cash_acquisition, announced 2026-09-14, review due 2026-12-17); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2026-12-02); CCC (cash_acquisition, announced 2026-10-15, review due 2026-12-17).
- Listed and in the registry: **ZIM** (setting up, `review_required`): Known cash-acquisition event: ZIM announced an agreement for Hapag-Lloyd to acquire its shares for $35.00 in cash. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket. The manual review is overdue; new entries remain withheld pending a source review. Source: ZIM to be acquired by Hapag-Lloyd for $35.00 per share in cash (2026-02-16) https://investors.zim.com/news/news-details/2026/ZIM-to-be-Acquired-by-Hapag-Lloyd-for-35-00-per-Share-in-Cash-at-Aggregate-Cash-Consideration-of-Approximately-4-2-Billion-New-Israeli-Company-New-ZIM-to-Acquire-Portion-of-ZIMs-Business/default.aspx. Source: ZIM Form 6-K: Israeli approval application and revised proposal (2026-09-30) https://www.sec.gov/Archives/edgar/data/1654126/000117891326004656/zk2636172.htm. Source: ZIM raises full-year 2026 guidance; identifies pending Hapag-Lloyd transaction (2026-10-06) https://www.sec.gov/Archives/edgar/data/1654126/000117891326004724/exhibit_99-1.htm.
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `checked`; 3 ticket rows; 918 of 951 listed names had nothing read (an earnings date read for 27, SEC filings for 33).
- Not checked by SpicyStock: company news and press releases, announced earnings dates, offerings and shelf takedowns, FDA and trial dates, halts outside the morning check, delisting notices beyond 8-K item 3.01 on the names checked, index changes, lockup expiries, ex-dividend dates.

## 12. Rules

- Rules digest `6297a0070471`; without the universe membership identity `68b9425552cc` (membership identity `94d1627dafafca5e`): the record's digest nests the universe membership identity, so it moves on any night the selection's membership moves; `digest_without_membership` is the same digest with that identity removed, and moves only when an archived rule changes.
- pipeline: trade_grades ["A+", "A"], yellow_grades ["A+"], max_reads 12, reader_policy "accepted_required_v1", reader_refusal_fraction 0.25, reader_refusal_min 1, stale_tolerance_fraction 0.01, stale_sessions_max 5, min_coverage_fraction 0.5
- plan: entry_below_pct 2.0, entry_above_pct 4.0, skip_gap_pct 8.0, entry_window_minutes 30, assumed_slippage_pct 1.0, limit_rule "stop_constrained", sizing_basis "order_limit", max_stop_pct 4.0, ideal_stop_pct 2.0, stop_risk_multiplier 0.5, gain_ceiling_pct 15.0, extension_hazard_pct 20.0, hazard_multiplier 0.5, sell_half_pct 8.0, abnormal_day_pct 10.0, gap_exit_pct 20.0, sell_half_day 3, no_progress_day 3, trail_from_day 3, final_exit_day 5, allocation_policy "combined_stages_reserved_principal_v1"
- admission: version 1, policy "burst_route_or_dollar_expansion_v1"
- grading: reader_request_version 3
- record: scorecard_min_plans 20, scorecard_sessions 60

## 13. Bounds

- brief.json: 18 candidates in detail, 0 compact, 0 moved to the tail for size. Tickets and reviewed names are always detailed; of the rest, in the stated order, the largest multiple of 4 (or all) is detailed that keeps brief.json within 250000 bytes, and the others are compact rows; only if none can be detailed are compact rows cut, to the largest multiple of 10 that fits, the rest moving to the research tail.
- This file: 7 in detail, 11 compact rows, 0 compact rows left out, 0 research-tail names not named; reviewed names in their short form: no; model-record tables printed: no. Rule: tickets and reviewed names always in detail; then, to stay within 80000 bytes, the model-record tables are given up first, then the other names' detail (largest multiple of 2 that fits), then tail names (multiple of 50), then the reviewed names' check measurements and all but a cut reason of their reader sentences (the short form), then compact rows (multiple of 5); brief.json carries what this file leaves out.
- Research tail: 919 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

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
