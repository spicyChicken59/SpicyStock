# SpicyStock daily brief: measured Wed 30 Dec 2026, plans for Thu 31 Dec 2026

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate YELLOW: size multiplier 0.5; 3 published model tickets for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "No new burst tickets. Reader review incomplete."

## 1. Identity and binding

- Measured session: 2026-12-30 (open); plans are for **2026-12-31**, entry window 2026-12-31T09:30:00-05:00 to 2026-12-31T10:00:00-05:00 (America/New_York), full session closes 2026-12-31T16:00:00-05:00.
- Published 2026-12-30T23:20:50.244134+00:00 (run 52860888448, evening); rules version `8513f08059cf`.
- Canonical record `data.json`: 6,476,492 bytes, SHA-256 `6fb8826cc682d7a5abaad5ebf2afa8aeeb0039e18ce0702d8a000cef7a4dbe9b`.
- `picks.json`: 60,393 bytes, SHA-256 `8b3439c102b51b585b46c18ce3cd1e1d874b0725bfbb41cbbbdf498e4384cd79`.
- This file renders `brief.json` (192,023 bytes, SHA-256 `013cf4efce02c31a00e9d6da027cfa101b303548baaf5434933f067c6d53a12c`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/52860888448.

## 2. Service state

- Run status: **ok**; problems: none; mail delivered.
- Delivery: Published 6:20 PM ET on Wed 30 Dec, 125.8 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Thu 31 Dec, 9:30 AM ET). (slot `after_primary`, 125.8 minutes after completion).
- Next publication (`service.expected`): the next session is 2026-12-31; it completes at 2026-12-31T16:15:00-05:00; primary slot 2026-12-31T18:16:00-05:00; retry slot 2026-12-31T20:16:00-05:00; recovery limit 2027-01-04T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2026-12-31; entry window 2026-12-31T09:30:00-05:00 to 2026-12-31T10:00:00-05:00; the morning collection starts at 2026-12-31T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-12-30T23:20:50.244134+00:00; 4,708 of 4,724 intended stocks ready (acceptance `degraded`); 3,479 measured, 16 stale.
- Stale tolerance: `tolerated` (16 stale against a limit of 47). Stale: ACCL, BEBE, BGM, CNEY, ELLO, IOR, KELYB, LEGO, LSE, MAYS, MGN, PHOE, SENEB, SFWL, TANH, TRSG.
- Seed: None of the 16 stale stocks is on the seed alone; each is in the directory this run selected from.
- Minute bars: 1 plan had a first day the daily bar could not place without minute bars; 1 asked for, 1 fetched, 1 stored; minute bars are retained for 9 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-12-30T23:20:50.244134+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 2 of 2 reads accepted, verdict `complete`. Chart reader cost: 2 calls for 2 names, 2 replies; 17,200 input tokens (9,080 uncached, 4,060 written to the cache, 4,060 read from it) and 899 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 0 feasible, 2 requested of 12; selected: BB (research_ranked), SNAP (research_rotating).
- Admission: 143 reaction candidates, 74 admitted to the trade band and the chart reads (60 by the 4% scan, 14 by the dollar scan on a range-expansion, higher-volume day); 69 came through the dollar scan alone without one and are research only. Of the 19 mechanical A-band names without a veto, 7 are admitted and 12 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `checked`): Earnings, estimated from SEC results filings for 3 tickets: 1 estimated near it; 1 already reported this quarter; 1 not established. An estimate warns and never withholds a ticket. SEC current reports (8-K) in the 14 days before the signal or since: 2 with none; 1 foreign (6-K, no items); a material item names a kind of event and withholds nothing.
- Candidate checks (flags only) for 22 of 22 names: 3 tickets, 2 listed setups, 2 reviewed bursts, 5 discovery-admitted A+/A bursts, 10 also-quiet coils. SEC merger, tender or deal filings flagged for 4 (APP, SNAP, FGC and 1 more); a material 8-K item for 3 (APP, SNAP, FGC); earnings reported after the signal, estimated in or near the hold window, or overdue for 2 (PGNY, FGC); the iex bar differs past the cross-check tolerance (a flag, no block) for 18 (ARDT, BIP, PGNY and 15 more). Unknown, and unknown is never clear: the earnings date of 7. A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a YELLOW market: 143 reaction candidates discovered, 0 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 143 mechanical grade below the regime's admitted band. Anticipation: 754 momentum names, 305 quiet, 168 passing the coil checks, 5 listed, 3 tickets. Listed setups stopped at: 2 ticket withheld: stop rule at the limit. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: DRI came closest at skip 9.2: dollar scan alone, without a range-expansion, higher-volume day: research only, no ticket and no chart read.

## 3. Market regime

- Verdict **YELLOW** for 2026-12-30: size multiplier 0.50; grades the regime admits to a ticket: A+. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: up 50% in a month: 17 > the scaled hot mark of 10.7 (20 of 6,500): high bullishness, a pullback is likely
- Counts over 3,479 measured stocks (4,724 intended, 4,708 with a session bar, 1,229 under the $3.00 session close floor): up 4% 60, down 4% 129; up/down 25% in a quarter 746/824; up/down 25% in a month 78/79; up/down 50% in a month 17/10; up/down 13% in 34 days 909/1,248; 36.0% above the 40-day average.
- Ratios: 5-session 0.93 (309 up, 331 down, unrounded 0.9335); 10-session 2.12 (1,486 up, 700 down, unrounded 2.1229). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 3,479 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 129 | at or over | 374.7 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 2.12 | under | 1 | 1, not scaled | no | no | no |
| ratio_5d_red | red | ratio_5d 0.93 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | no | no | no |
| ratio_10d_yellow | yellow | ratio_10d 2.12 | under | 2 | 2, not scaled | no | no | no |
| up50_month_hot | yellow | up50_month 17 | over | 10.7 | 20 of 6,500 | yes | yes | no |

- GREEN needs all five rules quiet: fewer than 374.7 names down 4% today (it is 129); a 10-session ratio at or over 2 (it is 2.12: 1,486 up against 700 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 0.93, with 129 down against 60 up); and no more than 10.7 names up 50% in a month (it is 17).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: no (the 10-session ratio is 1.12 from the red line and 0.12 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-12-16 277/97 r10 0.72; 2026-12-17 460/22 r10 0.92; 2026-12-18 316/103 r10 1.08; 2026-12-21 72/38 r10 1.28; 2026-12-22 52/109 r10 1.26; 2026-12-23 89/45 r10 1.16; 2026-12-24 38/3 r10 1.71; 2026-12-28 52/94 r10 1.83; 2026-12-29 70/60 r10 2.00; 2026-12-30 60/129 r10 2.12.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $3,151.22 of the configured $30,000.00; 3 of 4 slots.
- Cut: APP (anticipation, withheld): ticket withheld: at the $515.28 limit, the highest fill the ticket permits, the stop $491.50 is 4.61% away, past his 4% line; the setup stands, the ticket does not
- Cut: TRUP (anticipation, withheld): ticket withheld: at the $40.58 limit, the highest fill the ticket permits, the stop $38.83 is 4.31% away, past his 4% line; the setup stands, the ticket does not

## 5. Published model tickets (3)

Every ticket here is a MODEL ticket sized for the model account in section 4; SpicyStock places no order. Order kind `buy_stop_limit_oto`: a day buy stop-limit whose fill triggers a good-til-cancelled sell stop (one-triggers-the-other). The record's action word is a legacy word for an eligible ticket and never means a market-on-open order: the order is `order_as_written`. Where the buy stop is `equal` the last close, a broker takes a buy stop only above the current price, so the order can be entered as written only while the stock trades under its last close. Price states are the words of the morning receipt's rows[].price_checks: where a price sits against the ticket's lines, never an entry or a cancellation instruction. The dated lines are the model's own schedule.

### ARDT · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 50 ARDT stop-limit: stop $18.55 limit $18.74, day · OTO sell 50 ARDT stop-loss $18.00 GTC`
- levels (record): trigger $18.55; limit $18.74; stop $18.00 (lowest low of the last 3 sessions, 3.95% under the limit); gap check above $18.60; sell-half $20.03; risk a share at the limit $0.74; model size 50 shares, $937.00 cost, $37.00 risk (multiplier 0.25); at full size 101 shares, $1,892.74.
- Order entry: kind `buy_stop_limit_oto`; 50 shares; last close $18.24; the buy stop is `above` the last close; an open over $18.60 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $18.24 (over $18.60) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $18.00; `below_entry_floor` over $18.00 to under $18.55; `within_published_band` from $18.55 through $18.74; `above_limit` over $18.74.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $18.24
- Sizing: sized at the $18.74 limit, the highest fill the ticket permits: 50 shares put $37.00 between that fill and the $18.00 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $18.00), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $18.74 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $18.74 later in the day: cancel it rather than let it.
- Term: The sell stop at $18.00 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-31): buy only if it trades through $18.55 (limit $18.74) in the first 30 minutes; the sell stop at $18.00 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-31): if same or next day, the price reaches $20.03 (+8% from $18.55): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-31): at the close of day 1: the stop rises to the entry day's low if that is above $18.00.
- Day 2 (2027-01-04): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2027-01-05): at the day 3 close: sell at least half at the close. If day 3 closes at or below $18.55: exit: no follow-through.
- Day 4 (2027-01-06): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2027-01-07): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: This quarter's results were filed 4 Nov 2026; the next earnings report is not estimated inside this ticket's hold window Thu 31 Dec–Thu 7 Jan (an inference from filing history, not clearance).
- SEC current reports: Recent SEC current reports: none (8-K) filed in the 14 days before the signal or since. SEC filings are not news coverage.

### BIP · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 22 BIP stop-limit: stop $51.87 limit $52.39, day · OTO sell 22 BIP stop-loss $50.73 GTC`
- levels (record): trigger $51.87; limit $52.39; stop $50.73 (lowest low of the last 3 sessions, 3.17% under the limit); gap check above $51.93; sell-half $56.02; risk a share at the limit $1.66; model size 22 shares, $1,152.58 cost, $36.52 risk (multiplier 0.25); at full size 45 shares, $2,357.55.
- Order entry: kind `buy_stop_limit_oto`; 22 shares; last close $50.91; the buy stop is `above` the last close; an open over $51.93 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $50.91 (over $51.93) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $50.73; `below_entry_floor` over $50.73 to under $51.87; `within_published_band` from $51.87 through $52.39; `above_limit` over $52.39.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $50.91
- Sizing: sized at the $52.39 limit, the highest fill the ticket permits: 22 shares put $36.52 between that fill and the $50.73 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $50.73), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $52.39 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $52.39 later in the day: cancel it rather than let it.
- Term: The sell stop at $50.73 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-31): buy only if it trades through $51.87 (limit $52.39) in the first 30 minutes; the sell stop at $50.73 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-31): if same or next day, the price reaches $56.02 (+8% from $51.87): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-31): at the close of day 1: the stop rises to the entry day's low if that is above $50.73.
- Day 2 (2027-01-04): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2027-01-05): at the day 3 close: sell at least half at the close. If day 3 closes at or below $51.87: exit: no follow-through.
- Day 4 (2027-01-06): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2027-01-07): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: Earnings date not established: the SEC filings read for it begin less than 416 days before the signal. Check the company's announcement before entry.
- SEC current reports: Recent SEC current reports: a foreign issuer's reports (6-K) carry no item codes, so none was read. SEC filings are not news coverage.

### PGNY · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 27 PGNY stop-limit: stop $38.93 limit $39.32, day · OTO sell 27 PGNY stop-loss $37.97 GTC`
- levels (record): trigger $38.93; limit $39.32; stop $37.97 (lowest low of the last 3 sessions, 3.43% under the limit); gap check above $39.37; sell-half $42.04; risk a share at the limit $1.35; model size 27 shares, $1,061.64 cost, $36.45 risk (multiplier 0.25); at full size 55 shares, $2,162.60.
- Order entry: kind `buy_stop_limit_oto`; 27 shares; last close $38.60; the buy stop is `above` the last close; an open over $39.37 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $38.60 (over $39.37) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $37.97; `below_entry_floor` over $37.97 to under $38.93; `within_published_band` from $38.93 through $39.32; `above_limit` over $39.32.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $38.60
- Sizing: sized at the $39.32 limit, the highest fill the ticket permits: 27 shares put $36.45 between that fill and the $37.97 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $37.97), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $39.32 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $39.32 later in the day: cancel it rather than let it.
- Term: The sell stop at $37.97 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-31): buy only if it trades through $38.93 (limit $39.32) in the first 30 minutes; the sell stop at $37.97 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-31): if same or next day, the price reaches $42.04 (+8% from $38.93): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-31): at the close of day 1: the stop rises to the entry day's low if that is above $37.97.
- Day 2 (2027-01-04): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2027-01-05): at the day 3 close: sell at least half at the close. If day 3 closes at or below $38.93: exit: no follow-through.
- Day 4 (2027-01-06): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2027-01-07): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: Earnings estimated about Mon 11 Jan (±7 days), from last year's results filing of 12 Jan 2026, accepted before that day's open: its range reaches this ticket's hold window Thu 31 Dec–Thu 7 Jan. An estimate from SEC filings, not an announced date: check the company's announcement before entry.
- SEC current reports: Recent SEC current reports: none (8-K) filed in the 14 days before the signal or since. SEC filings are not news coverage.

## 6. Admitted trade-band candidates (7 of 19 in the band; 143 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2026-12-31, day 2 = 2027-01-04, day 3 = 2027-01-05, day 4 = 2027-01-06, day 5 = 2027-01-07. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 5 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (7 of 7 listed: every ticket and reviewed name, then the first 5 others)

### SNAP · Snap Inc. Class A Common Stock · rank 20 · A 8.00, final B · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $5.90 (5.73% from $5.58), open $5.58, high $5.95, low $5.54; volume 33,895,030 (1.34x the prior session, 0.89x its 50-session average), dollar volume $200M; 6.3% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.41 · **L** er=0.42 r2=0.37 leg_sessions=22 leg_gain_pct=29.2 · **Y** breakouts_in_move=1 sessions_since_move_start=26 gain_since_move_start_pct=29.7 · **N+** prior_day_pct=-1.41 prior_range_pct=2.5 negative=yes narrow=no median_range_pct=4.8 · **Cx** base_sessions=4 breakdowns=0 bursts_in_base=0 giveback=0.37 tightness=0.55 base_volume_vs_leg=0.69 base_volume_vs_avg=0.58 · **H** close_pos=0.88 close_above_open=yes · **RE+** vs_prior_5=1.25 vs_prior_10=1.25 bar_range_pct=6.9 · **VOL** volume_vs_prior=1.34 volume_vs_avg50=0.89 volume_rank_60=34 cv_required=no. Base 2026-12-23 to 2026-12-29, $5.47 to $6.03; extension: close 6.3% vs its 20-SMA, -0.7% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, B 6.5 (research_rotating); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The single most decisive factor is the recorded C FAIL: the 4-session base gave back 0.37 of the prior leg, exceeding the 0.34 threshold, and visually the shaded box shows the consolidation sitting well below the leg's peak with bars that retrace a meaningful portion of the November–December advance. The burst bar itself is honest — closed near the high, above the open, with genuine range expansion — but the excessive giveback in the base is a real quality defect that prevents A-grade confirmation. Volume on the burst day is only 0.89x the 50-session average and ranks 34th of 60, which is contextually soft even though it cleared the prior session.
  - Reader's main risk (commentary): The base gave back too much of the prior leg and SNAP remains well below its October highs, meaning any stall on follow-through quickly erases the setup's edge.
  - Reader's entry note (not the ticket): Skip if SNAP opens below the burst day's close of 5.90 or gaps up more than 1% above it without holding early strength in the first 30 minutes.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $5.92; limit $5.98; stop $5.75 (half_range, 3.85% under the limit); day-2 line $6.14; skip if it opens under $5.78; sell-half $6.44; risk a share at the limit $0.23; model size 163 shares, $974.74 cost, $37.49 risk (multiplier 0.25); at full size 326 shares, $1,949.48.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### BB · BlackBerry Limited Common Stock · rank 47 · A 8.50, final C · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $14.46 (11.66% from $12.95), open $13.67, high $14.67, low $13.53; volume 44,476,455 (2.79x the prior session, 3.03x its 50-session average), dollar volume $643.1M; 22.4% over its 20-session average; route burst (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.69 · **L+** er=0.68 r2=0.83 leg_sessions=20 leg_gain_pct=63.7 · **Yx** breakouts_in_move=4 sessions_since_move_start=26 gain_since_move_start_pct=86.1 · **N+** prior_day_pct=-0.69 prior_range_pct=2.3 negative=yes narrow=no median_range_pct=5.3 · **C** base_sessions=6 breakdowns=0 bursts_in_base=1 giveback=0.17 tightness=0.66 base_volume_vs_leg=1.05 base_volume_vs_avg=1.15 · **H** close_pos=0.82 close_above_open=yes · **RE** vs_prior_5=1.61 vs_prior_10=0.42 bar_range_pct=7.9 · **VOL+** volume_vs_prior=2.79 volume_vs_avg50=3.03 volume_rank_60=2 cv_required=no. Base 2026-12-21 to 2026-12-29, $12.62 to $13.62; extension: close 22.4% vs its 20-SMA, 44.0% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, C 5.5 (research_ranked); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The Y check is a hard FAIL: this is already the fifth breakout of a move that has gained 86% in 26 sessions, and the chart confirms it — four visible prior pushes out of the Nov 20 base before today's burst, with the 20-SMA now 22% below price. The base itself is visually acceptable (tight, 6 sessions), and the burst bar is honest with a close near the high, but the trend is plainly exhausted at this stage. A move this extended with this many prior breakouts is exactly what Bonde calls 'the third-day buyer becomes the bag holder.'
  - Reader's main risk (commentary): Five breakouts into an 86% move means late-cycle buyers absorb supply from earlier entrants; follow-through probability is materially lower than a first or second breakout.
  - Reader's entry note (not the ticket): Skip if tomorrow opens with a gap above today's close of 14.46 or if the first 30 minutes show a fade back below the base high near 13.62.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $14.48; limit $14.68; stop $14.10 (half_range, 3.95% under the limit); day-2 line $15.04; skip if it opens under $14.17; sell-half $15.77; risk a share at the limit $0.58; model size 32 shares, $469.76 cost, $18.56 risk (multiplier 0.12); at full size 64 shares, $939.52.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### HAWK · HawkEye 360 Inc. Common Stock · rank 4 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $22.35 (4.00% from $21.49), open $21.29, high $22.36, low $21.12; volume 2,027,602 (2.73x the prior session, 1.09x its 50-session average), dollar volume $45.3M; 10.3% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.69 · **L** er=0.38 r2=0.83 leg_sessions=42 leg_gain_pct=97.1 · **Yx** breakouts_in_move=7 sessions_since_move_start=47 gain_since_move_start_pct=91.5 · **N+** prior_day_pct=-0.69 prior_range_pct=4 negative=yes narrow=no median_range_pct=5.6 · **C** base_sessions=5 breakdowns=0 bursts_in_base=0 giveback=0.16 tightness=0.75 base_volume_vs_leg=0.71 base_volume_vs_avg=0.75 · **H+** close_pos=0.99 close_above_open=yes · **REx** vs_prior_5=0.8 vs_prior_10=0.54 bar_range_pct=5.5 · **VOL** volume_vs_prior=2.73 volume_vs_avg50=1.09 volume_rank_60=16 cv_required=no. Base 2026-12-22 to 2026-12-29, $21.31 to $23.29; extension: close 10.3% vs its 20-SMA, 15.5% over 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $22.37; limit $22.64; stop $21.74 (half_range, 3.98% under the limit); day-2 line $23.24; skip if it opens under $21.90; sell-half $24.38; risk a share at the limit $0.90; model size 41 shares, $928.24 cost, $36.90 risk (multiplier 0.25); at full size 83 shares, $1,879.12.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### COYA · Coya Therapeutics Inc. Common Stock · rank 6 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.03 (7.45% from $2.82), open $2.84, high $3.04, low $2.76; volume 286,436 (1.72x the prior session, 2.10x its 50-session average), dollar volume $0.9M; -3.3% over its 20-session average; route burst (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-3.75 · **L** er=0.45 r2=0.41 leg_sessions=17 leg_gain_pct=37.7 · **Y** breakouts_in_move=1 sessions_since_move_start=37 gain_since_move_start_pct=7.8 · **N+** prior_day_pct=-3.75 prior_range_pct=5 negative=yes narrow=no median_range_pct=6.5 · **Cx** base_sessions=20 breakdowns=3 bursts_in_base=1 giveback=0.93 tightness=0.92 base_volume_vs_leg=0.43 base_volume_vs_avg=0.57 · **H+** close_pos=0.96 close_above_open=yes · **RE+** vs_prior_5=1.59 vs_prior_10=1.26 bar_range_pct=9.2 · **VOL** volume_vs_prior=1.72 volume_vs_avg50=2.1 volume_rank_60=4 cv_required=no. Base 2026-12-01 to 2026-12-29, $2.81 to $4.01; extension: close -3.3% vs its 20-SMA, -17.9% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.05; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $3.15; skip if it opens under $2.97.
- Plan rule refusal: ticket withheld: no limit above the $3.05 buy stop keeps a stop inside his 4% line — the burst day's low $2.76 caps the limit at $2.87, at or under that buy stop; the bar's midpoint $2.90 caps the limit at $3.02, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### CTY · City Therapeutics Inc. Common Stock · rank 7 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $22.73 (9.86% from $20.69), open $20.35, high $22.89, low $20.25; volume 303,846 (2.52x the prior session, 0.87x its 50-session average), dollar volume $6.9M; -11.8% over its 20-session average; route both (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-9.33 · **L** er=0.3 r2=0.78 leg_sessions=31 leg_gain_pct=82.8 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=9.9 · **N+** prior_day_pct=-9.33 prior_range_pct=11.2 negative=yes narrow=no median_range_pct=13.3 · **Cx** base_sessions=7 breakdowns=3 bursts_in_base=1 giveback=0.76 tightness=1.21 base_volume_vs_leg=1.27 base_volume_vs_avg=1.3 · **H+** close_pos=0.94 close_above_open=yes · **REx** vs_prior_5=0.43 vs_prior_10=0.43 bar_range_pct=11.6 · **VOL** volume_vs_prior=2.52 volume_vs_avg50=0.87 volume_rank_60=24 cv_required=no. Base 2026-12-18 to 2026-12-29, $19.72 to $31.89; extension: close -11.8% vs its 20-SMA, -14.0% over 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $22.75; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $23.64; skip if it opens under $22.28.
- Plan rule refusal: ticket withheld: no limit above the $22.75 buy stop keeps a stop inside his 4% line — the burst day's low $20.25 caps the limit at $21.09, at or under that buy stop; the bar's midpoint $21.57 caps the limit at $22.46, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### FGC · FG Communities Holdings Inc. Common Stock · rank 9 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $4.64 (23.73% from $3.75), open $3.77, high $4.84, low $3.63; volume 168,967 (1.41x the prior session, 2.39x its 50-session average), dollar volume $0.8M; -5.5% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-6.02 · **L** er=0.27 r2=0.55 leg_sessions=20 leg_gain_pct=39.7 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=23.7 · **N+** prior_day_pct=-6.02 prior_range_pct=8.3 negative=yes narrow=no median_range_pct=14.9 · **Cx** base_sessions=20 breakdowns=9 bursts_in_base=4 giveback=1.37 tightness=1.38 base_volume_vs_leg=1.33 base_volume_vs_avg=1.19 · **H** close_pos=0.83 close_above_open=yes · **RE** vs_prior_5=1.76 vs_prior_10=0.72 bar_range_pct=26.1 · **VOL+** volume_vs_prior=1.41 volume_vs_avg50=2.39 volume_rank_60=3 cv_required=no. Base 2026-12-01 to 2026-12-29, $3.74 to $7.10; extension: close -5.5% vs its 20-SMA, -23.8% over 20 sessions; price under $5: explosive, wider stops; gain of 23.73% is 15% or more: the worst cell in the only event study, a 36% win rate and -9.3% at 20 sessions; prior breakouts worked 0 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $4.66; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $4.83; skip if it opens under $4.55.
- Plan rule refusal: ticket withheld: no limit above the $4.66 buy stop keeps a stop inside his 4% line — the burst day's low $3.63 caps the limit at $3.78, at or under that buy stop; the bar's midpoint $4.23 caps the limit at $4.40, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### GRDX · GridAI Power Corp. Common Stock · rank 10 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.21 (5.94% from $3.03), open $3.07, high $3.24, low $3.00; volume 116,942 (1.36x the prior session, 0.99x its 50-session average), dollar volume $0.4M; -2.6% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-5.61 · **L** er=0.26 r2=0.82 leg_sessions=44 leg_gain_pct=94.1 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=5.9 · **N** prior_day_pct=-5.61 prior_range_pct=9.6 negative=yes narrow=no median_range_pct=8.3 · **Cx** base_sessions=32 breakdowns=7 bursts_in_base=4 giveback=1.12 tightness=1.22 base_volume_vs_leg=1.22 base_volume_vs_avg=1.05 · **H** close_pos=0.87 close_above_open=yes · **REx** vs_prior_5=0.78 vs_prior_10=0.57 bar_range_pct=7.5 · **VOLx** volume_vs_prior=1.36 volume_vs_avg50=0.99 volume_rank_60=20 cv_required=yes. Base 2026-11-12 to 2026-12-29, $2.36 to $5.99; extension: close -2.6% vs its 20-SMA, -14.2% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.23; limit $3.25; stop $3.12 (half_range, 4.00% under the limit); day-2 line $3.34; skip if it opens under $3.15; sell-half $3.50; risk a share at the limit $0.13; model size 288 shares, $936.00 cost, $37.44 risk (multiplier 0.25); at full size 576 shares, $1,872.00.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### 6b. Compact rows (0 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. 

## 7. Research tail (136 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (12): TKO, CARL, FRHC, PSN, ESE, GWRE, HQY, LHX, LMT, NOC, SXT, TW
- mechanical grade B, below the trade band (28): ESLT, CRAI, ALLT, CLMB, BH, RAIL, CBRL, DOCU, GD, IT, PSMT, AXON, PLTR, ULCC, WDC, NTAP, ABT, CHSN, FCFS, KYMR, MSFT, PRAX, RCL, RTX, SAIC, TPB, WLFC, WOLF
- mechanical grade C, below the trade band (24): AVPT, BLZE, GEN, APP, CRS, NET, P, ALGT, CGNT, NDLS, PLAY, RDVT, AFYA, ARQQ, AVAV, BLNK, DFSC, FDS, HEI, LNG, PBT, RGC, SPOT, VVX
- quality veto: up_days (25): DRI, BAH, CBOE, DT, CVLT, ICFI, NTSK, OSPN, SAIL, ACN, ADP, EPAM, ESTC, MANH, PWR, RDWR, TENB, CUE, MWG, RBRK, S, SPHR, CHKP, FTNT, MLCI
- quality veto: not_linear (23): ARW, CACI, GRMN, NTNX, SNX, JBS, MRCY, FRNM, HII, HXL, INSP, PRIM, SWMR, TPL, XRPN, GPOR, FROG, FSLY, MRNA, SUJA, LDOS, DDOG, OKTA
- mechanical grade skip, below the trade band (18): ATEN, CSCO, MDB, ONCY, PANW, SRI, STRL, JLHL, NABL, AGL, DFLI, MITK, NTRA, RPD, SMX, USEA, MSAI, STX
- quality veto: up_days, not_linear (6): PAYC, JACK, NWCL, CYPH, QLYS, ZS

## 8. Setting up (anticipation): 5 listed, 10 also quiet

Of 754 momentum names, 305 quiet, 168 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### APP · Applovin Corporation Class A Common Stock · listed 1 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $495.14 (0.24% today); setups DT, TI65, MDT; compress 0.44, tight days 7, quiet days 7, volume ratio 0.52, ADR 5.2%, extension 1.09; box $447.16 to $509.68 over 8 sessions (2026-12-18 to 2026-12-30).
- research levels (record; no order is offered at them): trigger $510.18; limit $515.28; stop $491.50 (lowest low of the last 3 sessions, 4.61% under the limit); gap check above $505.04; sell-half $550.99; risk a share at the limit $23.78; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $515.28 limit, the highest fill the ticket permits, the stop $491.50 is 4.61% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $495.14
- Event registry: not_in_registry.

### ARDT · Ardent Health Inc. Common Stock · listed 2 · TICKET (order and schedule in section 5)

- Measured: close $18.24 (-0.11% today); setups DT, TI65, MDT; compress 0.44, tight days 5, quiet days 7, volume ratio 0.58, ADR 3.3%, extension 1.05; box $17.11 to $18.53 over 9 sessions (2026-12-17 to 2026-12-30).
- Its order, levels, event state and earnings warning are in section 5.

### BIP · Brookfield Infrastructure Partners Inc. Class A Subordinate Voting Shares · listed 3 · TICKET (order and schedule in section 5)

- Measured: close $50.91 (-0.14% today); setups TI65, MDT; compress 0.70, tight days 5, quiet days 6, volume ratio 0.76, ADR 2.8%, extension 1.06; box $48.50 to $51.82 over 5 sessions (2026-12-23 to 2026-12-30).
- Its order, levels, event state and earnings warning are in section 5.

### TRUP · Trupanion Inc. Common Stock · listed 4 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $39.12 (-0.81% today); setups DT, TI65, MDT; compress 0.61, tight days 4, quiet days 5, volume ratio 0.38, ADR 3.1%, extension 1.02; box $38.83 to $40.14 over 5 sessions (2026-12-23 to 2026-12-30).
- research levels (record; no order is offered at them): trigger $40.18; limit $40.58; stop $38.83 (lowest low of the last 3 sessions, 4.31% under the limit); gap check above $39.90; sell-half $43.39; risk a share at the limit $1.75; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $40.58 limit, the highest fill the ticket permits, the stop $38.83 is 4.31% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $39.12
- Event registry: not_in_registry.

### PGNY · Progyny Inc. Common Stock · listed 5 · TICKET (order and schedule in section 5)

- Measured: close $38.60 (0.08% today); setups DT, TI65, MDT; compress 0.62, tight days 4, quiet days 6, volume ratio 0.59, ADR 2.8%, extension 1.04; box $37.51 to $38.89 over 7 sessions (2026-12-21 to 2026-12-30).
- Its order, levels, event state and earnings warning are in section 5.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| CPNG | TI65 | 18.15 | 0.42 | 6 | 0.70 | 18.58 | 17.97 | 3.4 | outside the top 5 |
| TAC | TI65 | 15.38 | 0.52 | 4 | 1.01 | 15.70 | 15.34 | 2.3 | outside the top 5 |
| CDW | DT/TI65/MDT | 189.61 | 0.50 | 5 | 0.48 | 191.54 | 186.45 | 2.7 | outside the top 5 |
| IBM | TI65 | 285.59 | 0.53 | 7 | 0.43 | 288.87 | 281.21 | 2.7 | outside the top 5 |
| CMCSA | TI65 | 27.37 | 0.52 | 6 | 0.59 | 27.71 | 27.18 | 1.9 | outside the top 5 |
| IBN | TI65 | 36.91 | 0.65 | 3 | 0.56 | 37.24 | 36.77 | 1.3 | outside the top 5 |
| BATRK | TI65 | 59.64 | 0.50 | 6 | 0.67 | 59.78 | 58.89 | 1.5 | outside the top 5 |
| THC | DT/TI65 | 306.51 | 0.47 | 6 | 0.54 | 315.74 | 305.52 | 3.3 | outside the top 5 |
| MSI | TI65 | 573.65 | 0.55 | 6 | 0.45 | 577.16 | 568.00 | 1.6 | outside the top 5 |
| EROK | TI65 | 23.26 | 0.44 | 5 | 0.37 | 23.66 | 22.95 | 3.1 | outside the top 5 |

## 9. Open model plans (3)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.

- **APG** (anticipation, picked 2026-12-22, yellow): status `stopped`, day 4; trigger $46.21, limit $46.67, stop $46.76; 21 shares (0 remaining); last close $46.81 on 2026-12-29; result 1.17%. The record's own sentence for its model plan, not an instruction to the reader: "Day 4: opened at $46.75, under the $46.76 stop: 10 APG stopped at the open (+1.2%)."
- **STN** (anticipation, picked 2026-12-22, yellow): status `not_filled`, day 1; trigger $91.31, limit $92.22, stop $88.88; 11 shares (11 remaining); last close $90.47 on 2026-12-23. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-23): never reached the $91.31 trigger (high $91.03): the day order expired. Nothing to hold."
- **SYNA** (anticipation, picked 2026-12-22, yellow): status `not_filled`, day 1; trigger $118.34, limit $119.52, stop $117.18; 32 shares (32 remaining); last close $117.35 on 2026-12-23. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-23): never reached the $118.34 trigger (high $117.58): the day order expired. Nothing to hold."

## 10. Model record

- Scorecard: 46 plans in 60 sessions (2026-10-05 to 2026-12-30): 7 settled (3 wins, 4 losses, 0 even), 0 open, 3 pending, 1 uncertain, 29 not filled, 6 unmeasured; sum of R 0.48.
- Readable as a rate: **no** (needs 20 settled); win rate n/a, average R n/a, median R n/a. These are model plans walked on bars, not trades, and no edge is established.
- How it is counted: from bars alone, a model and not a brokerage record: a daily bar books a fill only at the next open at or over the trigger and at or under the limit; a day that reaches the trigger after the open is read again from that session's retained minute bars, which book a fill in the first 30 minutes at the trigger (or the crossing minute's open over it), none after it, and leave a crossing minute that cannot order the fill against the limit or the stop uncertain; without those minutes such a day, whether or not its low also reached the stop, and an open past the limit or under the skip line that could still have filled are uncertain, counted here and in no rate; a fill at the open whose day then reaches the stop is booked at exactly the stop; the published stop is one R on the whole position, every sale weighted by the whole shares it sold; with complete bars, settled by day 5
- The model record counts 46 tickets issued from 2026-10-08 through 2026-12-30: 38 distinct setups, and 8 tickets that issued a setup again on a later night.
- By ticket: 7 settled, 3 awaiting first session, 1 uncertain, 29 not filled, 6 missing or stale bars. By setup: 7 settled, 3 awaiting first session, 1 uncertain, 23 not filled, 4 missing or stale bars.
- Issued more than once: OGN anticipation 2 times (2026-10-27 to 2026-10-28); MFIC anticipation 4 times (2026-11-09 to 2026-11-13); UTZ anticipation 2 times (2026-11-10 to 2026-11-11); AWK anticipation 2 times (2026-12-08 to 2026-12-09); CART anticipation 2 times (2026-12-18 to 2026-12-21); STN anticipation 2 times (2026-12-21 to 2026-12-22). No ticket that was later issued again has a fill known, so re-issues raise the ticket counts and add nothing to the sum of R.
- The 7 settled tickets sum to +0.48R (3 wins, 4 losses, 0 breakeven). Below 20 settled tickets the record prints no rate.
- The tickets were sized against 3 model accounts: $10,000 at 0.5% risk (2 tickets, 1 settled, +0.41R, +$2.24 in model dollars); $2,000 at 0.5% risk (8 tickets, 1 settled, +3.02R, +$5.25 in model dollars); $30,000 at 0.5% risk (36 tickets, 5 settled, -2.95R, -$89.39 in model dollars).
- A sum of R is not a sum of dollars: R counts each ticket as one unit whatever its size. The settled tickets sum to +0.48R and to -$81.90 in model dollars.
- 5 settled tickets ended on a stop. As the model books them, a stop first reached inside a session at exactly the stop price, the sum is -2.95R (-$89.39). With the same exits at the stop day's close it is -4.98R (-$149.56): what holding to the close would have been, not a fill estimate. At the stop day's low, a worst-case bound, it is -6.45R (-$192.47).
- Under those readings the settled sum is +0.48R as booked, -1.55R at the closes and -3.02R at the lows.
- VIK 2026-11-04: the retained minute bars first reach the stop at 09:58 ET, in a minute that opened at $88.26 with a low of $88.09; at that low the ticket reads -1.03R.
- 2 settled tickets held 1 share and sold it whole at the half-sale step, because 1 share cannot be halved: SN +0.41R, EXEL +3.02R. Walked over the same bars at 2 shares: SN +0.22R, EXEL +2.62R. With those readings the settled sum is -0.11R.
- 1 ticket is uncertain: the bars cannot say whether it filled, and it is in no sum. MCS 2026-10-28 reads -0.91R if filled at its $28.75 limit and -0.88R if filled at its $28.47 trigger. These are bounds, not results.
- 3 counted tickets were withdrawn by a later run of their own session and stay in the record and in these counts: MG 2026-10-08, SN 2026-10-08 (settled, +0.41R), ZIM 2026-10-09.
- Model-record block (version 1): 46 tickets; settled 7, open 0, pending 3, uncertain 1, not_filled 29, unmeasured 6, unreadable 0, unscored 0; sum of R 0.48. Computed by the evening run from that run's fetched bars; its ticket count, bucket counts and sum of R are held to the record's scorecard, the rest is carried as computed.
- Model record, definitions: A ticket is one night's order for one stock. The scorecard counts every retained ticket once.
- Model record, definitions: A setup is a chain of tickets of one ticker and kind: a ticket continues the chain when it was issued within 5 sessions after the ticket before it and that one has no fill known (not filled, awaiting its first session, or without bars). A setup's bucket is its last ticket's.
- Model record, definitions: An era is the tickets sized against one model account (equity and risk percent).
- Model record, definitions: R is a settled ticket's model result over its risk at the model entry (the entry less the published stop, on the whole position), every sale weighted by the whole shares it sold. It counts each ticket as one unit whatever its size.
- Model record, definitions: Model dollars are a settled ticket's sale prices less its model entry, times the shares sold.
- Model record, limits: A model from bars alone, not a brokerage record: no fees, spread, slippage, tax or real execution is measured, and nothing here knows what anyone holds.
- Model record, limits: Minute bars are retained only for a first day the daily bar could not place, so a stop day usually has its daily bar alone and its range stays between that day's low and the stop.
- Model record, limits: A ticket's account is the publishing record's own, the previous brief's for the same evidence id, or the seed read off the publications in git; an account none of them gives is not guessed.

Model record, plans (30 of 46 rows, 12 of 34 columns; brief.json carries every one):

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

Model record, setups (30 of 38 rows; brief.json carries every one):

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
| CART | anticipation | not_filled | n/a | 2 | ["2026-12-18","2026-12-21"] | anticipation:CART:2026-12-18 | 2026-12-18 | 2026-12-21 | [["trigger","limit","stop","shares"]] |
| PERI | anticipation | not_filled | n/a | 1 | ["2026-12-18"] | anticipation:PERI:2026-12-18 | 2026-12-18 | 2026-12-18 | [] |

Model record, eras (3 of 3 rows, 12 of 17 columns; brief.json carries every one):

| model_usd | issued_equity | label | tickets | settled | sum_r | risk_pct | from | through | setups | buckets | wins |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2.24 | 10000 | $10,000 at 0.5% risk | 2 | 1 | 0.41 | 0.5 | 2026-10-08 | 2026-10-08 | 2 | {"settled":1,"open":0,"pending":0,"uncertain":0,"not_filled":1,"unmeasured":0,"… | 1 |
| 5.25 | 2000 | $2,000 at 0.5% risk | 8 | 1 | 3.02 | 0.5 | 2026-10-09 | 2026-11-02 | 7 | {"settled":1,"open":0,"pending":0,"uncertain":1,"not_filled":3,"unmeasured":3,"… | 1 |
| -89.39 | 30000 | $30,000 at 0.5% risk | 36 | 5 | -2.95 | 0.5 | 2026-11-04 | 2026-12-30 | 29 | {"settled":5,"open":0,"pending":3,"uncertain":0,"not_filled":25,"unmeasured":3,… | 1 |
- stops.labels.booked: what the model books: a stop first reached inside a session at exactly the stop price, and a session that opens at or under the stop at its open
- stops.labels.at_close: the same exit at that session's close: what holding to the close would have been, and not a fill estimate
- stops.labels.at_low: the same exit at that session's low: a worst-case bound for a stop order filled that day
- stops.labels.minute: where that session's minute bars are retained, the first minute at or under the stop: a stop order filled inside that minute would be between its low and the stop
- stops.count: 5
- stops.unexamined: 0
- stops.sum_r: booked -2.95, at_close -4.98, at_low -6.45
- stops.sum_usd: booked -89.39, at_close -149.56, at_low -192.47
- stops.settled_sum_r: booked 0.48, at_close -1.55, at_low -3.02

Model record, stops (5 of 5 rows, 12 of 15 columns; brief.json carries every one):

| picked | ticker | kind | shares | r | date | day | event | stopped_shares | entry | stop_price | close |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-04 | HQY | burst | 8 | {"booked":-1.0,"at_close":-1.7,"at_low":-2.04} | 2026-11-05 | 1 | stopped | 8 | 109.92 | 106.11 | 103.46 |
| 2026-11-04 | RCBC | burst | 15 | {"booked":-1.0,"at_close":-1.29,"at_low":-1.46} | 2026-11-05 | 1 | stopped | 15 | 60.94 | 58.93 | 58.34 |
| 2026-11-04 | VIK | burst | 10 | {"booked":-1.0,"at_close":-1.67,"at_low":-2.28} | 2026-11-05 | 1 | stopped | 10 | 91.17 | 88.17 | 86.16 |
| 2026-12-08 | CLX | anticipation | 9 | {"booked":-0.45,"at_close":-0.85,"at_low":-1.07} | 2026-12-10 | 2 | stopped | 9 | 114.88 | 113.55 | 112.37 |
| 2026-12-22 | APG | anticipation | 21 | {"booked":0.5,"at_close":0.53,"at_low":0.4} | 2026-12-29 | 4 | stopped_at_open | 10 | 46.21 | 46.75 | 46.81 |
- Pick ledger (picks.json): 46 picks over 35 distinct tickers; repeated: MFIC x4, CART x3, AWK x2, OGN x2, PERI x2, STN x2, SYNA x2, UTZ x2; by kind anticipation 43, burst 3; by regime at the pick yellow 46; picks in the scorecard window 46 against 46 plans counted. A pick is one published model ticket; the same stock listed on several nights is several picks, and each counts as its own plan in the scorecard. Picks made under different archived accounts are sized differently; a pick carries its shares, not the account it was sized for.

| picked | ticker | kind | regime | shares | trigger | limit | stop |
|---|---|---|---|---|---|---|---|
| 2026-12-30 | PGNY | anticipation | yellow | 27 | 38.93 | 39.32 | 37.97 |
| 2026-12-30 | BIP | anticipation | yellow | 22 | 51.87 | 52.39 | 50.73 |
| 2026-12-30 | ARDT | anticipation | yellow | 50 | 18.55 | 18.74 | 18.00 |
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

6 older picks left out (the newest 40 retained picks by pick date; picks.json carries every one).

## 11. Event registry and coverage

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-12-30, 0 days before the measured session 2026-12-30. None of its 6 unresolved entries is past its review date (next due 2027-01-06). None of the 158 listed rows (143 bursts, 5 setting up, 10 also quiet) is in the registry. A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 157 listed names, an earnings date was read for 15 and SEC filings for 22 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2027-01-13); PRTH (cash_acquisition, announced 2026-09-21, review due 2027-01-14); ARX (cash_acquisition, announced 2026-08-13, review due 2027-01-06); BWIN (cash_acquisition, announced 2026-09-14, review due 2027-01-13); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2027-01-13); CCC (cash_acquisition, announced 2026-10-15, review due 2027-01-06).
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `checked`; 3 ticket rows; 135 of 157 listed names had nothing read (an earnings date read for 15, SEC filings for 22).
- Not checked by SpicyStock: company news and press releases, announced earnings dates, offerings and shelf takedowns, FDA and trial dates, halts outside the morning check, delisting notices beyond 8-K item 3.01 on the names checked, index changes, lockup expiries, ex-dividend dates.

## 12. Rules

- Rules digest `8513f08059cf`; without the universe membership identity `50790cb9e378` (membership identity `668840f0b4693eae`): the record's digest nests the universe membership identity, so it moves on any night the selection's membership moves; `digest_without_membership` is the same digest with that identity removed, and moves only when an archived rule changes.
- pipeline: trade_grades ["A+", "A"], yellow_grades ["A+"], max_reads 12, reader_policy "accepted_required_v1", reader_refusal_fraction 0.25, reader_refusal_min 1, stale_tolerance_fraction 0.01, stale_sessions_max 5, min_coverage_fraction 0.5
- plan: entry_below_pct 2.0, entry_above_pct 4.0, skip_gap_pct 8.0, entry_window_minutes 30, assumed_slippage_pct 1.0, limit_rule "stop_constrained", sizing_basis "order_limit", max_stop_pct 4.0, ideal_stop_pct 2.0, stop_risk_multiplier 0.5, gain_ceiling_pct 15.0, extension_hazard_pct 20.0, hazard_multiplier 0.5, sell_half_pct 8.0, abnormal_day_pct 10.0, gap_exit_pct 20.0, sell_half_day 3, no_progress_day 3, trail_from_day 3, final_exit_day 5, allocation_policy "combined_stages_reserved_principal_v1"
- admission: version 1, policy "burst_route_or_dollar_expansion_v1"
- grading: reader_request_version 3
- record: scorecard_min_plans 20, scorecard_sessions 60

## 13. Bounds

- brief.json: 7 candidates in detail, 0 compact, 0 moved to the tail for size. Tickets and reviewed names are always detailed; of the rest, in the stated order, the largest multiple of 4 (or all) is detailed that keeps brief.json within 250000 bytes, and the others are compact rows; only if none can be detailed are compact rows cut, to the largest multiple of 10 that fits, the rest moving to the research tail.
- This file: 7 in detail, 0 compact rows, 0 compact rows left out, 0 research-tail names not named; reviewed names in their short form: no; model-record tables printed: yes. Rule: tickets and reviewed names always in detail; then, to stay within 80000 bytes, the model-record tables are given up first, then the other names' detail (largest multiple of 2 that fits), then tail names (multiple of 50), then the reviewed names' check measurements and all but a cut reason of their reader sentences (the short form), then compact rows (multiple of 5); brief.json carries what this file leaves out.
- Research tail: 136 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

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
