# SpicyStock daily brief: measured Tue 22 Dec 2026, plans for Wed 23 Dec 2026

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate YELLOW: size multiplier 0.5; 3 published model tickets for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "No new burst tickets. Reader review incomplete."

## 1. Identity and binding

- Measured session: 2026-12-22 (open); plans are for **2026-12-23**, entry window 2026-12-23T09:30:00-05:00 to 2026-12-23T10:00:00-05:00 (America/New_York), full session closes 2026-12-23T16:00:00-05:00.
- Published 2026-12-22T23:20:37.370168+00:00 (run 51196250617, evening); rules version `6297a0070471`.
- Canonical record `data.json`: 8,695,713 bytes, SHA-256 `fe4ee60d65bb23d06d6e929939d81e6135ff57f8ff320b38d752418f6c689480`.
- `picks.json`: 56,500 bytes, SHA-256 `484cf9e0294aeb71d7e121b13a693fa7bd16818db46cddfe613ca78a04692e4a`.
- This file renders `brief.json` (198,328 bytes, SHA-256 `3cd693b8c54c0de3cc2f8eec3e624591093cec468b28764562dc632cd7e2ea49`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/51196250617.

## 2. Service state

- Run status: **degraded**; problems: universe_cached: Live listings refresh unavailable; using Nasdaq listings captured 2026-12-16 (maximum age seven days).; mail delivered.
- Delivery: Published 6:20 PM ET on Tue 22 Dec, 125.6 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Wed 23 Dec, 9:30 AM ET). (slot `after_primary`, 125.6 minutes after completion).
- Next publication (`service.expected`): the next session is 2026-12-23; it completes at 2026-12-23T16:15:00-05:00; primary slot 2026-12-23T18:16:00-05:00; retry slot 2026-12-23T20:16:00-05:00; recovery limit 2026-12-24T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2026-12-23; entry window 2026-12-23T09:30:00-05:00 to 2026-12-23T10:00:00-05:00; the morning collection starts at 2026-12-23T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-12-22T23:20:37.370168+00:00; 4,724 of 4,744 intended stocks ready (acceptance `degraded`); 3,500 measured, 20 stale.
- Stale tolerance: `tolerated` (20 stale against a limit of 47). Stale: AUBN, AYTU, BGM, BOLD, CHMI, CNEY, CPHC, CRIS, HTLM, IOTR, IRDM, MFI, MGN, MKTX, NCEW, SENEB, SORA, TANH, TRAD, XPON.
- Seed: None of the 20 stale stocks is on the seed alone; each is in the directory this run selected from.
- Follow-up: The 2026-12-21 publication's 18 stocks without a bar, read again from this run's split-adjusted fetch at each of the 3 sessions missed (2026-12-17 to 2026-12-21), one reading per stock and session, 22 readings in all: 14 readings now carry the session's bar (14 with zero volume); 12 would not have been listed; 2 fall under the $3 session-close policy; 8 readings still find no bar for the session. A late bar is the bar the provider served at this run's check; it never becomes a signal, plan or ticket.
- Minute bars: 1 plan had a first day the daily bar could not place without minute bars; 1 asked for, 1 fetched, 1 stored; minute bars are retained for 8 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-12-22T23:20:37.370168+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 2 of 2 reads accepted, verdict `complete`. Chart reader cost: 2 calls for 2 names, 2 replies; 17,400 input tokens (9,280 uncached, 4,060 written to the cache, 4,060 read from it) and 1,342 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 0 feasible, 2 requested of 12; selected: ALOY (research_ranked), PESI (research_rotating).
- Admission: 303 reaction candidates, 56 admitted to the trade band and the chart reads (53 by the 4% scan, 3 by the dollar scan on a range-expansion, higher-volume day); 247 came through the dollar scan alone without one and are research only. Of the 39 mechanical A-band names without a veto, 8 are admitted and 31 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `checked`): Earnings, estimated from SEC results filings for 3 tickets: 1 already reported this quarter; 1 estimated outside it; 1 not established. An estimate warns and never withholds a ticket. SEC current reports (8-K) in the 14 days before the signal or since: 2 with none; 1 foreign (6-K, no items); a material item names a kind of event and withholds nothing.
- Candidate checks (flags only) for 23 of 23 names: 3 tickets, 2 listed setups, 2 reviewed bursts, 6 discovery-admitted A+/A bursts, 10 also-quiet coils. SEC merger, tender or deal filings flagged for 4 (APG, SGRY, ITT and 1 more); the iex bar differs past the cross-check tolerance (a flag, no block) for 19 (APG, SYNA, STN and 16 more). Unknown, and unknown is never clear: the earnings date of 1. A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a YELLOW market: 303 reaction candidates discovered, 0 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 303 mechanical grade below the regime's admitted band. Anticipation: 785 momentum names, 292 quiet, 22 passing the coil checks, 5 listed, 3 tickets. Listed setups stopped at: 2 ticket withheld: stop rule at the limit. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: CBOE came closest at A 10.0: dollar scan alone, without a range-expansion, higher-volume day: research only, no ticket and no chart read.

## 3. Market regime

- Verdict **YELLOW** for 2026-12-22: size multiplier 0.50; grades the regime admits to a ticket: A+. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: 10-session ratio 1.26 (1870 up, 1482 down) < 2.0: not an ideal time for swing longs
- Recorded reason: up 50% in a month: 36 > the scaled hot mark of 10.8 (20 of 6,500): high bullishness, a pullback is likely
- Counts over 3,500 measured stocks (4,744 intended, 4,724 with a session bar, 1,224 under the $3.00 session close floor): up 4% 53, down 4% 110; up/down 25% in a quarter 811/818; up/down 25% in a month 168/47; up/down 50% in a month 36/6; up/down 13% in 34 days 1,091/1,346; 38.4% above the 40-day average.
- Ratios: 5-session 3.18 (1,191 up, 375 down, unrounded 3.176); 10-session 1.26 (1,870 up, 1,482 down, unrounded 1.2618). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 3,500 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 110 | at or over | 376.9 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 1.26 | under | 1 | 1, not scaled | no | no | no |
| ratio_5d_red | red | ratio_5d 3.18 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | no | no | no |
| ratio_10d_yellow | yellow | ratio_10d 1.26 | under | 2 | 2, not scaled | yes | yes | no |
| up50_month_hot | yellow | up50_month 36 | over | 10.8 | 20 of 6,500 | yes | yes | no |

- GREEN needs all five rules quiet: fewer than 376.9 names down 4% today (it is 110); a 10-session ratio at or over 2 (it is 1.26: 1,870 up against 1,482 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 3.18, with 110 down against 53 up); and no more than 10.8 names up 50% in a month (it is 36).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: no (the 10-session ratio is 0.26 from the red line and -0.74 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-12-09 259/65 r10 1.47; 2026-12-10 45/478 r10 0.97; 2026-12-11 214/244 r10 0.94; 2026-12-14 70/131 r10 0.81; 2026-12-15 91/189 r10 0.68; 2026-12-16 277/100 r10 0.73; 2026-12-17 470/21 r10 0.93; 2026-12-18 318/104 r10 1.09; 2026-12-21 73/40 r10 1.28; 2026-12-22 53/110 r10 1.26.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $5,819.13 of the configured $30,000.00; 3 of 4 slots.
- Cut: SGRY (anticipation, withheld): ticket withheld: at the $27.74 limit, the highest fill the ticket permits, the stop $26.42 is 4.76% away, past his 4% line; the setup stands, the ticket does not
- Cut: ITT (anticipation, withheld): ticket withheld: at the $233.21 limit, the highest fill the ticket permits, the stop $223.65 is 4.1% away, past his 4% line; the setup stands, the ticket does not

## 5. Published model tickets (3)

Every ticket here is a MODEL ticket sized for the model account in section 4; SpicyStock places no order. Order kind `buy_stop_limit_oto`: a day buy stop-limit whose fill triggers a good-til-cancelled sell stop (one-triggers-the-other). The record's action word is a legacy word for an eligible ticket and never means a market-on-open order: the order is `order_as_written`. Where the buy stop is `equal` the last close, a broker takes a buy stop only above the current price, so the order can be entered as written only while the stock trades under its last close. Price states are the words of the morning receipt's rows[].price_checks: where a price sits against the ticket's lines, never an entry or a cancellation instruction. The dated lines are the model's own schedule.

### APG · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 21 APG stop-limit: stop $46.21 limit $46.67, day · OTO sell 21 APG stop-loss $44.96 GTC`
- levels (record): trigger $46.21; limit $46.67; stop $44.96 (lowest low of the last 3 sessions, 3.66% under the limit); gap check above $46.81; sell-half $49.91; risk a share at the limit $1.71; model size 21 shares, $980.07 cost, $35.91 risk (multiplier 0.25); at full size 43 shares, $2,006.81.
- Order entry: kind `buy_stop_limit_oto`; 21 shares; last close $45.89; the buy stop is `above` the last close; an open over $46.81 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $45.89 (over $46.81) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $44.96; `below_entry_floor` over $44.96 to under $46.21; `within_published_band` from $46.21 through $46.67; `above_limit` over $46.67.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $45.89
- Sizing: sized at the $46.67 limit, the highest fill the ticket permits: 21 shares put $35.91 between that fill and the $44.96 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $44.96), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $46.67 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $46.67 later in the day: cancel it rather than let it.
- Term: The sell stop at $44.96 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-23): buy only if it trades through $46.21 (limit $46.67) in the first 30 minutes; the sell stop at $44.96 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-23): if same or next day, the price reaches $49.91 (+8% from $46.21): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-23): at the close of day 1: the stop rises to the entry day's low if that is above $44.96.
- Day 2 (2026-12-24): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-28): at the day 3 close: sell at least half at the close. If day 3 closes at or below $46.21: exit: no follow-through.
- Day 4 (2026-12-29): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-30): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: The next earnings report is estimated about Tue 16 Feb (±7 days), from last year's results filing of 17 Feb 2026, accepted before that day's open: outside this ticket's hold window Wed 23 Dec–Wed 30 Dec (an inference, not clearance).
- SEC current reports: Recent SEC current reports: none (8-K) filed in the 14 days before the signal or since. SEC filings are not news coverage.

### SYNA · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 32 SYNA stop-limit: stop $118.34 limit $119.52, day · OTO sell 32 SYNA stop-loss $117.18 GTC`
- levels (record): trigger $118.34; limit $119.52; stop $117.18 (lowest low of the last 3 sessions, 1.96% under the limit); gap check above $119.95; sell-half $127.81; risk a share at the limit $2.34; model size 32 shares, $3,824.64 cost, $74.88 risk (multiplier 0.50); at full size 62 shares, $7,410.24.
- Order entry: kind `buy_stop_limit_oto`; 32 shares; last close $117.60; the buy stop is `above` the last close; an open over $119.95 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $117.60 (over $119.95) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $117.18; `below_entry_floor` over $117.18 to under $118.34; `within_published_band` from $118.34 through $119.52; `above_limit` over $119.52.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $117.60
- Sizing: sized at the $119.52 limit, the highest fill the ticket permits: 32 shares put $74.88 between that fill and the $117.18 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $75.00 / (fill - $117.18), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $119.52 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $119.52 later in the day: cancel it rather than let it.
- Term: The sell stop at $117.18 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-23): buy only if it trades through $118.34 (limit $119.52) in the first 30 minutes; the sell stop at $117.18 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-23): if same or next day, the price reaches $127.81 (+8% from $118.34): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-23): at the close of day 1: the stop rises to the entry day's low if that is above $117.18.
- Day 2 (2026-12-24): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-28): at the day 3 close: sell at least half at the close. If day 3 closes at or below $118.34: exit: no follow-through.
- Day 4 (2026-12-29): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-30): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: This quarter's results were filed 5 Nov 2026; the next earnings report is not estimated inside this ticket's hold window Wed 23 Dec–Wed 30 Dec (an inference from filing history, not clearance).
- SEC current reports: Recent SEC current reports: none (8-K) filed in the 14 days before the signal or since. SEC filings are not news coverage.

### STN · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 11 STN stop-limit: stop $91.31 limit $92.22, day · OTO sell 11 STN stop-loss $88.88 GTC`
- levels (record): trigger $91.31; limit $92.22; stop $88.88 (lowest low of the last 3 sessions, 3.62% under the limit); gap check above $91.92; sell-half $98.61; risk a share at the limit $3.34; model size 11 shares, $1,014.42 cost, $36.74 risk (multiplier 0.25); at full size 22 shares, $2,028.84.
- Order entry: kind `buy_stop_limit_oto`; 11 shares; last close $90.12; the buy stop is `above` the last close; an open over $91.92 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $90.12 (over $91.92) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $88.88; `below_entry_floor` over $88.88 to under $91.31; `within_published_band` from $91.31 through $92.22; `above_limit` over $92.22.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $90.12
- Sizing: sized at the $92.22 limit, the highest fill the ticket permits: 11 shares put $36.74 between that fill and the $88.88 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $88.88), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $92.22 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $92.22 later in the day: cancel it rather than let it.
- Term: The sell stop at $88.88 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-23): buy only if it trades through $91.31 (limit $92.22) in the first 30 minutes; the sell stop at $88.88 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-23): if same or next day, the price reaches $98.61 (+8% from $91.31): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-23): at the close of day 1: the stop rises to the entry day's low if that is above $88.88.
- Day 2 (2026-12-24): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-28): at the day 3 close: sell at least half at the close. If day 3 closes at or below $91.31: exit: no follow-through.
- Day 4 (2026-12-29): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-30): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: Earnings date not established: a foreign issuer files its results on forms that carry no results item. Check the company's announcement before entry.
- SEC current reports: Recent SEC current reports: a foreign issuer's reports (6-K) carry no item codes, so none was read. SEC filings are not news coverage.

## 6. Admitted trade-band candidates (8 of 39 in the band; 303 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2026-12-23, day 2 = 2026-12-24, day 3 = 2026-12-28, day 4 = 2026-12-29, day 5 = 2026-12-30. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 48 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (8 of 8 listed: every ticket and reviewed name, then the first 6 others)

### ALOY · REalloys Inc. Common Stock · rank 127 · A 8.00, final skip · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.95 (15.16% from $3.43), open $3.42, high $4.05, low $3.40; volume 3,439,897 (2.52x the prior session, 1.73x its 50-session average), dollar volume $13.6M; 0.5% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-3.65 · **L** er=0.47 r2=0.42 leg_sessions=12 leg_gain_pct=16.2 · **Y** breakouts_in_move=1 sessions_since_move_start=4 gain_since_move_start_pct=22.7 · **N** prior_day_pct=-3.65 prior_range_pct=13.7 negative=yes narrow=no median_range_pct=8.2 · **Cx** base_sessions=36 breakdowns=15 bursts_in_base=9 giveback=2.72 tightness=1.36 base_volume_vs_leg=1.02 base_volume_vs_avg=1.01 · **H** close_pos=0.85 close_above_open=yes · **RE+** vs_prior_5=1.2 vs_prior_10=1.2 bar_range_pct=16.5 · **VOL** volume_vs_prior=2.52 volume_vs_avg50=1.73 volume_rank_60=4 cv_required=yes. Base 2026-10-30 to 2026-12-21, $3.14 to $7.52; extension: close 0.5% vs its 20-SMA, -2.0% over 20 sessions; price under $5: explosive, wider stops; gain of 15.16% is 15% or more: the worst cell in the only event study, a 36% win rate and -9.3% at 20 sessions; prior breakouts worked 2 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, skip 4.5 (research_ranked); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The C check is a hard FAIL with 15 four-percent breakdowns inside a 36-session base, a giveback of 2.72 (threshold 0.34), and tightness of 1.36 (threshold 1.0) — the shaded box on the chart confirms a wide, declining consolidation that spans from roughly $7.50 down to $3.14, with repeated wide overlapping red bars and multiple bursts inside the base. The base is not a quiet consolidation but a prolonged downtrend with bounces, and the 15.16% burst-day gain falls in the worst event-study cell (36% win rate, -9.3% at 20 sessions). These combined defects make the plan structurally unsound.
  - Reader's main risk (commentary): The base is a multi-month downtrend with 15 breakdowns and extreme giveback; any follow-through is likely to be absorbed by overhead supply from the entire prior decline.
  - Reader's entry note (not the ticket): Skip at the open if price gaps down below the burst-day close of $3.95 or opens weak with no buying interest in the first 30 minutes.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.97; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $4.11; skip if it opens under $3.87.
- Plan rule refusal: ticket withheld: no limit above the $3.97 buy stop keeps a stop inside his 4% line — the burst day's low $3.40 caps the limit at $3.54, at or under that buy stop; the bar's midpoint $3.72 caps the limit at $3.87, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### PESI · Perma-Fix Environmental Services Inc. Common Stock · rank 134 · A 8.00, final skip · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $12.90 (10.26% from $11.70), open $11.70, high $13.23, low $11.62; volume 346,276 (1.51x the prior session, 1.22x its 50-session average), dollar volume $4.5M; 3.7% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.93 · **L+** er=0.5 r2=0.66 leg_sessions=18 leg_gain_pct=32.1 · **Y+** breakouts_in_move=0 sessions_since_move_start=7 gain_since_move_start_pct=13.1 · **N** prior_day_pct=-1.93 prior_range_pct=6.4 negative=yes narrow=no median_range_pct=5.9 · **Cx** base_sessions=27 breakdowns=8 bursts_in_base=3 giveback=1.11 tightness=1.12 base_volume_vs_leg=0.78 base_volume_vs_avg=0.87 · **H** close_pos=0.8 close_above_open=yes · **RE+** vs_prior_5=1.95 vs_prior_10=1.79 bar_range_pct=12.5 · **VOLx** volume_vs_prior=1.51 volume_vs_avg50=1.22 volume_rank_60=19 cv_required=yes. Base 2026-11-12 to 2026-12-21, $11.24 to $16.41; extension: close 3.7% vs its 20-SMA, -1.8% over 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, skip 4.5 (research_rotating); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The base is catastrophically loose: 27 sessions (outside the 3–20 window), 8 four-percent breakdowns inside it, a giveback of 1.11x the prior leg, and tightness of 1.12 — every consolidation quality metric fails badly. The chart confirms this: the shaded box from mid-November through late December shows wide, overlapping red and green bars with repeated large swings, a declining drift from ~16 to ~12, and no orderly compression at any point. Volume also fails the catalyst-volume requirement for a base this long (1.22x the 50-session average vs. the required 1.5x), and prior breakouts worked only 1 of 4 times.
  - Reader's main risk (commentary): The base is a multi-week downtrend with repeated large breakdowns, not a consolidation, so any follow-through is structurally unsupported.
  - Reader's entry note (not the ticket): Skip at the open if price gaps below the burst-day close of 12.90 or opens weak with no buying interest in the first 15 minutes, confirming the base's structural failure.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $12.92; limit $12.94; stop $12.43 (half_range, 3.94% under the limit); day-2 line $13.42; skip if it opens under $12.64; sell-half $13.98; risk a share at the limit $0.51; model size 73 shares, $944.62 cost, $37.23 risk (multiplier 0.25); at full size 147 shares, $1,902.18.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### AMRX · Amneal Pharmaceuticals Inc. Class A Common Stock · rank 8 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $22.96 (5.13% from $21.84), open $22.05, high $23.01, low $21.95; volume 2,500,147 (1.17x the prior session, 0.79x its 50-session average), dollar volume $57.4M; 4.6% over its 20-session average; route both (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.32 · **L** er=0.29 r2=0.67 leg_sessions=58 leg_gain_pct=38.1 · **Y+** breakouts_in_move=0 sessions_since_move_start=5 gain_since_move_start_pct=12 · **N+** prior_day_pct=-0.32 prior_range_pct=2.6 negative=yes narrow=no median_range_pct=3 · **Cx** base_sessions=11 breakdowns=1 bursts_in_base=0 giveback=0.49 tightness=0.9 base_volume_vs_leg=0.73 base_volume_vs_avg=0.78 · **H+** close_pos=0.95 close_above_open=yes · **REx** vs_prior_5=0.82 vs_prior_10=0.63 bar_range_pct=4.6 · **VOL** volume_vs_prior=1.17 volume_vs_avg50=0.79 volume_rank_60=32 cv_required=no. Base 2026-12-07 to 2026-12-21, $20.26 to $23.88; extension: close 4.6% vs its 20-SMA, 4.8% over 20 sessions; prior breakouts worked 1 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $22.98; limit $23.41; stop $22.48 (half_range, 3.97% under the limit); day-2 line $23.88; skip if it opens under $22.50; sell-half $25.05; risk a share at the limit $0.93; model size 40 shares, $936.40 cost, $37.20 risk (multiplier 0.25); at full size 80 shares, $1,872.80.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### CYPH · Cypherpunk Technologies Inc. Common Stock · rank 11 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $10.79 (15.88% from $9.32), open $9.04, high $11.14, low $8.63; volume 4,424,302 (4.00x the prior session, 3.29x its 50-session average), dollar volume $47.8M; -21.5% over its 20-session average; route both (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-12.32 · **L** er=0.23 r2=0.55 leg_sessions=54 leg_gain_pct=414 · **Y+** breakouts_in_move=0 sessions_since_move_start=5 gain_since_move_start_pct=18.3 · **N** prior_day_pct=-12.32 prior_range_pct=17.7 negative=yes narrow=no median_range_pct=10.4 · **Cx** base_sessions=36 breakdowns=15 bursts_in_base=8 giveback=0.93 tightness=0.94 base_volume_vs_leg=0.95 base_volume_vs_avg=1.04 · **H** close_pos=0.86 close_above_open=yes · **RE+** vs_prior_5=1.31 vs_prior_10=1.14 bar_range_pct=23.2 · **VOL+** volume_vs_prior=4 volume_vs_avg50=3.29 volume_rank_60=1 cv_required=yes. Base 2026-10-30 to 2026-12-21, $8.42 to $35.60; extension: close -21.4% vs its 20-SMA, -32.9% over 20 sessions; gain of 15.88% is 15% or more: the worst cell in the only event study, a 36% win rate and -9.3% at 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $10.81; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $11.22; skip if it opens under $10.57.
- Plan rule refusal: ticket withheld: no limit above the $10.81 buy stop keeps a stop inside his 4% line — the burst day's low $8.63 caps the limit at $8.98, at or under that buy stop; the bar's midpoint $9.89 caps the limit at $10.30, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### EQT · EQT Corporation Common Stock · rank 13 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $48.40 (4.42% from $46.35), open $46.94, high $48.71, low $46.90; volume 10,240,195 (1.21x the prior session, 1.16x its 50-session average), dollar volume $495.6M; -2.4% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.24 · **L+** er=0.5 r2=0.85 leg_sessions=21 leg_gain_pct=15.8 · **Y+** breakouts_in_move=0 sessions_since_move_start=4 gain_since_move_start_pct=6.4 · **N+** prior_day_pct=-1.24 prior_range_pct=2.4 negative=yes narrow=no median_range_pct=2.8 · **Cx** base_sessions=37 breakdowns=1 bursts_in_base=2 giveback=1.31 tightness=1.14 base_volume_vs_leg=0.96 base_volume_vs_avg=0.96 · **H** close_pos=0.83 close_above_open=yes · **REx** vs_prior_5=0.8 vs_prior_10=0.8 bar_range_pct=3.7 · **VOLx** volume_vs_prior=1.21 volume_vs_avg50=1.16 volume_rank_60=11 cv_required=yes. Base 2026-10-29 to 2026-12-21, $45.33 to $57.30; extension: close -2.4% vs its 20-SMA, 0.0% over 20 sessions; prior breakouts worked 2 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $48.45; limit $48.85; stop $46.90 (burst_low, 3.99% under the limit); day-2 line $50.34; skip if it opens under $47.43; sell-half $52.76; risk a share at the limit $1.95; model size 19 shares, $928.15 cost, $37.05 risk (multiplier 0.25); at full size 38 shares, $1,856.30.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### EXE · Expand Energy Corporation Common Stock · rank 15 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $85.89 (4.96% from $81.83), open $83.20, high $86.16, low $82.86; volume 3,438,196 (1.12x the prior session, 1.01x its 50-session average), dollar volume $295.3M; 2.1% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.41 · **L+** er=0.6 r2=0.91 leg_sessions=20 leg_gain_pct=12.5 · **Y+** breakouts_in_move=0 sessions_since_move_start=4 gain_since_move_start_pct=7.1 · **N** prior_day_pct=-1.41 prior_range_pct=2.4 negative=yes narrow=no median_range_pct=2.2 · **Cx** base_sessions=38 breakdowns=0 bursts_in_base=1 giveback=1.32 tightness=1.07 base_volume_vs_leg=1.02 base_volume_vs_avg=0.98 · **H+** close_pos=0.92 close_above_open=yes · **RE+** vs_prior_5=1.58 vs_prior_10=1.03 bar_range_pct=3.8 · **VOLx** volume_vs_prior=1.12 volume_vs_avg50=1.01 volume_rank_60=22 cv_required=yes. Base 2026-10-28 to 2026-12-21, $79.65 to $94.92; extension: close 2.1% vs its 20-SMA, 6.3% over 20 sessions; prior breakouts worked 2 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $85.98; limit $86.31; stop $82.86 (burst_low, 4.00% under the limit); day-2 line $89.33; skip if it opens under $84.17; sell-half $93.21; risk a share at the limit $3.45; model size 10 shares, $863.10 cost, $34.50 risk (multiplier 0.25); at full size 21 shares, $1,812.51.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### IIPR · Innovative Industrial Properties Inc. Common Stock · rank 17 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $44.93 (4.59% from $42.96), open $44.02, high $45.09, low $43.66; volume 482,136 (1.02x the prior session, inside the near-volume band, 1.36x its 50-session average), dollar volume $21.7M; -1.8% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-3.11 · **L** er=0.27 r2=0.69 leg_sessions=23 leg_gain_pct=10 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=4.6 · **N** prior_day_pct=-3.11 prior_range_pct=5.2 negative=yes narrow=no median_range_pct=2.6 · **Cx** base_sessions=31 breakdowns=0 bursts_in_base=0 giveback=1.89 tightness=1.18 base_volume_vs_leg=1.06 base_volume_vs_avg=1.03 · **H** close_pos=0.89 close_above_open=yes · **REx** vs_prior_5=0.58 vs_prior_10=0.58 bar_range_pct=3.2 · **VOLx** volume_vs_prior=1.02 volume_vs_avg50=1.36 volume_rank_60=9 cv_required=yes. Base 2026-11-06 to 2026-12-21, $42.45 to $57.33; extension: close -1.8% vs its 20-SMA, -5.2% over 20 sessions; prior breakouts worked 1 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $44.97; limit $45.47; stop $43.66 (burst_low, 3.98% under the limit); day-2 line $46.73; skip if it opens under $44.03; sell-half $49.01; risk a share at the limit $1.81; model size 20 shares, $909.40 cost, $36.20 risk (multiplier 0.25); at full size 41 shares, $1,864.27.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### QDEL · QuidelOrtho Corporation Common Stock · rank 27 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $8.49 (6.79% from $7.95), open $7.70, high $8.53, low $7.70; volume 5,022,187 (1.09x the prior session, 1.75x its 50-session average), dollar volume $42.6M; 2.3% over its 20-session average; route burst (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.69 · **L** er=0.33 r2=0.75 leg_sessions=31 leg_gain_pct=38.8 · **Y** breakouts_in_move=1 sessions_since_move_start=6 gain_since_move_start_pct=15 · **N** prior_day_pct=-2.69 prior_range_pct=9.7 negative=yes narrow=no median_range_pct=9.4 · **Cx** base_sessions=32 breakdowns=12 bursts_in_base=6 giveback=1.65 tightness=1.55 base_volume_vs_leg=1.47 base_volume_vs_avg=1.12 · **H+** close_pos=0.95 close_above_open=yes · **REx** vs_prior_5=0.82 vs_prior_10=0.48 bar_range_pct=9.8 · **VOL+** volume_vs_prior=1.09 volume_vs_avg50=1.75 volume_rank_60=3 cv_required=yes. Base 2026-11-05 to 2026-12-21, $6.71 to $14.85; extension: close 2.3% vs its 20-SMA, -2.1% over 20 sessions; prior breakouts worked 1 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $8.51; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $8.83; skip if it opens under $8.32.
- Plan rule refusal: ticket withheld: no limit above the $8.51 buy stop keeps a stop inside his 4% line — the burst day's low $7.70 caps the limit at $8.02, at or under that buy stop; the bar's midpoint $8.12 caps the limit at $8.45, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### 6b. Compact rows (0 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. 

## 7. Research tail (295 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (31): CBOE, COR, MOD, APPN, BR, PCOR, AMAT, AZN, COST, DHI, ESS, HAS, KBH, LRCX, LULU, LYV, MCK, MHO, MTH, NNI, PAYC, RDVT, SF, SWX, TEVA, TSLA, TTWO, VEEV, VRSN, VSAT, WAB
- mechanical grade B, below the trade band (53): ANDG, AZO, CPAY, MSCI, PCAR, TOL, VRA, EGG, VRDN, ADBE, ADP, AGYS, ALSN, AMRZ, BBTX, BE, CASY, CBIO, CELH, CHRW, COO, CPK, CTS, DFSC, EBAY, FICO, FRMM, GDDY, GILD, IA, IBTA, KBR, KRRO, LIFE, MNDY, MU, NUE, PRGS, PSA, QTWO, REA, RGLD, RMBS, RRC, STX, TARS, TEN, TKR, TREX, TSAT, TXN, UPBD, WELL
- mechanical grade C, below the trade band (34): CRS, LBGJ, CCS, DOCN, GLW, RVMD, SEPN, STT, UNF, AXGN, CELC, SHOP, SKIL, ACN, ADSK, AEM, ASST, AUGO, CIGL, CING, EOLS, FEAM, FRHC, GLIBK, JKHY, MANE, MBX, PEPG, RGR, TKO, UUUU, VSNT, WPM, WYY
- quality veto: up_days (86): CPA, ITT, CAH, CBRE, FDX, MA, MSI, OSK, RY, MSA, CR, AMZN, ATI, CSW, DAL, DE, GRC, IRM, JLL, LII, NOC, VMI, AER, BAND, COLL, CP, FRO, HCA, INSW, LEA, LFUS, MPC, NAT, PBF, PH, RACE, SNA, TDY, TIGO, UNP, URI, VLO, WCC, WWD, CAT, CVX, FLO, GCO, GEV, AMPH, AVEX, BLK, BWXT, ECO, FSLR, FTNT, LSCC, META, NEM, NTAP, PLTR, POWL, PWR, RBRK, RNG, RS, SMC, TTEC, UI, VPG, WFRD, ETN, GOOG, GOOGL, SCCO, NXST, PANW, AKAM, CEG, PLNT, MELI, MP, NVT, RDDT, USAR, ZONE
- quality veto: not_linear (45): AAMI, ARW, BFC, CAKE, CLH, CMI, EGP, EXPD, HCI, JCI, LGND, LNN, LPG, MED, MSGK, MSTR, QCOM, ROK, WTS, LPLA, SEIC, ORKA, SITM, AIT, CNR, DAVE, ECPG, FOXA, MATX, MTSI, NXPI, RBC, SANM, SMTC, SNDK, STLD, SUI, WIX, COKE, FLS, APPF, MRNA, OMER, RGEN, KODK
- quality veto: up_days, not_linear (33): JBHT, EXPE, GPOR, JPM, V, LECO, RAL, AMR, CMC, DELL, ENVA, ESLT, HCC, HPE, MDB, OKTA, PBT, SAIA, THC, GE, SNOW, TEX, ANET, AVGO, COP, HOOD, ICLR, MCHP, P, PS, RFIL, TLN, VST
- mechanical grade skip, below the trade band (13): AOMC, BAP, NCI, SIF, MLM, RHLD, TM, CBT, MSGR, GENC, GFUZ, EZGO, SPOT

## 8. Setting up (anticipation): 5 listed, 10 also quiet

Of 785 momentum names, 292 quiet, 22 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### APG · APi Group Corporation Common Stock · listed 1 · TICKET (order and schedule in section 5)

- Measured: close $45.89 (-0.15% today); setups TI65; compress 0.71, tight days 5, quiet days 5, volume ratio 0.98, ADR 3.2%, extension 1.01; box $43.06 to $46.16 over 5 sessions (2026-12-16 to 2026-12-22).
- Its order, levels, event state and earnings warning are in section 5.

### SYNA · Synaptics Incorporated Common Stock $0.001 Par Value · listed 2 · TICKET (order and schedule in section 5)

- Measured: close $117.60 (-0.09% today); setups DT; compress 0.43, tight days 3, quiet days 7, volume ratio 0.85, ADR 0.9%, extension 1.01; box $116.50 to $118.22 over 5 sessions (2026-12-16 to 2026-12-22).
- Its order, levels, event state and earnings warning are in section 5.

### SGRY · Surgery Partners Inc. Common Stock · listed 3 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $27.01 (-0.84% today); setups DT, TI65, MDT; compress 0.56, tight days 4, quiet days 3, volume ratio 0.51, ADR 1.4%, extension 1.03; box $26.42 to $27.44 over 3 sessions (2026-12-18 to 2026-12-22).
- research levels (record; no order is offered at them): trigger $27.47; limit $27.74; stop $26.42 (lowest low of the last 3 sessions, 4.76% under the limit); gap check above $27.55; sell-half $29.67; risk a share at the limit $1.32; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $27.74 limit, the highest fill the ticket permits, the stop $26.42 is 4.76% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $27.01
- Event registry: not_in_registry.

### STN · Stantec Inc Common Stock · listed 4 · TICKET (order and schedule in section 5)

- Measured: close $90.12 (-0.61% today); setups TI65, MDT; compress 0.68, tight days 4, quiet days 7, volume ratio 0.59, ADR 2.3%, extension 1.01; box $88.09 to $91.22 over 9 sessions (2026-12-10 to 2026-12-22).
- Its order, levels, event state and earnings warning are in section 5.

### ITT · ITT Inc. Common Stock · listed 5 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $229.35 (-0.14% today); setups TI65; compress 0.74, tight days 4, quiet days 5, volume ratio 0.98, ADR 2.8%, extension 1.02; box $219.62 to $230.67 over 4 sessions (2026-12-17 to 2026-12-22).
- research levels (record; no order is offered at them): trigger $230.90; limit $233.21; stop $223.65 (lowest low of the last 3 sessions, 4.10% under the limit); gap check above $233.94; sell-half $249.37; risk a share at the limit $9.56; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $233.21 limit, the highest fill the ticket permits, the stop $223.65 is 4.1% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $229.35
- Event registry: not_in_registry.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| PTC | DT/MDT | 196.26 | 0.30 | 4 | 1.05 | 197.20 | 195.60 | 0.8 | outside the top 5 |
| ATI | DT/TI65 | 215.07 | 0.54 | 5 | 0.88 | 216.75 | 207.64 | 4.4 | stop wider than 4% |
| PRCT | TI65/MDT | 29.94 | 0.71 | 4 | 0.87 | 30.62 | 28.62 | 7.0 | stop wider than 4% |
| LQDA | DT/TI65 | 64.05 | 0.52 | 3 | 0.57 | 68.49 | 63.33 | 8.1 | stop wider than 4% |
| RHLD | DT/TI65/MDT | 178.72 | 0.68 | 5 | 1.08 | 180.68 | 170.42 | 6.0 | stop wider than 4% |
| GPGI | TI65/MDT | 17.23 | 0.63 | 3 | 0.99 | 17.26 | 16.56 | 4.2 | stop wider than 4% |
| CPNG | TI65 | 18.37 | 0.70 | 4 | 0.94 | 18.58 | 17.43 | 6.6 | stop wider than 4% |
| CVNA | TI65 | 81.02 | 0.57 | 4 | 0.83 | 81.84 | 77.54 | 5.5 | stop wider than 4% |
| KNSA | DT/TI65/MDT | 104.32 | 0.60 | 5 | 0.55 | 107.20 | 103.02 | 4.1 | stop wider than 4% |
| GRDN | DT/TI65/MDT | 53.07 | 0.68 | 3 | 0.93 | 53.75 | 50.57 | 6.3 | stop wider than 4% |

## 9. Open model plans (6)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.

- **CART** (anticipation, picked 2026-12-18, yellow): status `not_filled`, day 1; trigger $57.17, limit $57.74, stop $55.59; 17 shares (17 remaining); last close $56.27 on 2026-12-21. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-21): never reached the $57.17 trigger (high $56.48): the day order expired. Nothing to hold."
- **PERI** (anticipation, picked 2026-12-18, yellow): status `not_filled`, day 1; trigger $11.72, limit $11.84, stop $11.59; 150 shares (150 remaining); last close $11.18 on 2026-12-21. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-21): never reached the $11.72 trigger (high $11.27): the day order expired. Nothing to hold."
- **RYTM** (anticipation, picked 2026-12-18, yellow): status `not_filled`, day 1; trigger $129.13, limit $130.42, stop $127.41; 12 shares (12 remaining); last close $127.93 on 2026-12-21. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-21): never reached the $129.13 trigger (high $128.10): the day order expired. Nothing to hold."
- **CART** (anticipation, picked 2026-12-21, yellow): status `not_filled`, day 1; trigger $57.08, limit $57.65, stop $55.89; 21 shares (21 remaining); last close $56.33 on 2026-12-22. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-22): never reached the $57.08 trigger (high $56.66): the day order expired. Nothing to hold."
- **STN** (anticipation, picked 2026-12-21, yellow): status `not_filled`, day 1; trigger $91.31, limit $92.22, stop $88.56; 10 shares (10 remaining); last close $90.12 on 2026-12-22. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-22): never reached the $91.31 trigger (high $91.08): the day order expired. Nothing to hold."
- **YUMC** (anticipation, picked 2026-12-21, yellow): status `not_filled`, day 1; trigger $52.61, limit $53.14, stop $51.21; 19 shares (19 remaining); last close $52.76 on 2026-12-22. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-22): minute bars: the $52.61 trigger was not reached in the first 30 minutes (its high in them $52.47); the day reached it at 12:11 ET, after the plan cancels the day order. Nothing to hold."

## 10. Model record

- Scorecard: 43 plans in 60 sessions (2026-09-28 to 2026-12-22): 6 settled (2 wins, 4 losses, 0 even), 0 open, 3 pending, 1 uncertain, 27 not filled, 6 unmeasured; sum of R -0.02.
- Readable as a rate: **no** (needs 20 settled); win rate n/a, average R n/a, median R n/a. These are model plans walked on bars, not trades, and no edge is established.
- How it is counted: from bars alone, a model and not a brokerage record: a daily bar books a fill only at the next open at or over the trigger and at or under the limit; a day that reaches the trigger after the open is read again from that session's retained minute bars, which book a fill in the first 30 minutes at the trigger (or the crossing minute's open over it), none after it, and leave a crossing minute that cannot order the fill against the limit or the stop uncertain; without those minutes such a day, whether or not its low also reached the stop, and an open past the limit or under the skip line that could still have filled are uncertain, counted here and in no rate; a fill at the open whose day then reaches the stop is booked at exactly the stop; the published stop is one R on the whole position, every sale weighted by the whole shares it sold; with complete bars, settled by day 5
- The model record counts 43 tickets issued from 2026-10-08 through 2026-12-22: 35 distinct setups, and 8 tickets that issued a setup again on a later night.
- By ticket: 6 settled, 3 awaiting first session, 1 uncertain, 27 not filled, 6 missing or stale bars. By setup: 6 settled, 3 awaiting first session, 1 uncertain, 21 not filled, 4 missing or stale bars.
- Issued more than once: OGN anticipation 2 times (2026-10-27 to 2026-10-28); MFIC anticipation 4 times (2026-11-09 to 2026-11-13); UTZ anticipation 2 times (2026-11-10 to 2026-11-11); AWK anticipation 2 times (2026-12-08 to 2026-12-09); CART anticipation 2 times (2026-12-18 to 2026-12-21); STN anticipation 2 times (2026-12-21 to 2026-12-22). No ticket that was later issued again has a fill known, so re-issues raise the ticket counts and add nothing to the sum of R.
- The 6 settled tickets sum to -0.02R (2 wins, 4 losses, 0 breakeven). Below 20 settled tickets the record prints no rate.
- The tickets were sized against 3 model accounts: $10,000 at 0.5% risk (2 tickets, 1 settled, +0.41R, +$2.24 in model dollars); $2,000 at 0.5% risk (8 tickets, 1 settled, +3.02R, +$5.25 in model dollars); $30,000 at 0.5% risk (33 tickets, 4 settled, -3.45R, -$102.60 in model dollars).
- A sum of R is not a sum of dollars: R counts each ticket as one unit whatever its size. The settled tickets sum to -0.02R and to -$95.11 in model dollars.
- 4 settled tickets ended on a stop. As the model books them, a stop first reached inside a session at exactly the stop price, the sum is -3.45R (-$102.60). With the same exits at the stop day's close it is -5.51R (-$163.37): what holding to the close would have been, not a fill estimate. At the stop day's low, a worst-case bound, it is -6.85R (-$203.08).
- Under those readings the settled sum is -0.02R as booked, -2.08R at the closes and -3.42R at the lows.
- VIK 2026-11-04: the retained minute bars first reach the stop at 09:58 ET, in a minute that opened at $88.26 with a low of $88.09; at that low the ticket reads -1.03R.
- 2 settled tickets held 1 share and sold it whole at the half-sale step, because 1 share cannot be halved: SN +0.41R, EXEL +3.02R. Walked over the same bars at 2 shares: SN +0.22R, EXEL +2.62R. With those readings the settled sum is -0.61R.
- 1 ticket is uncertain: the bars cannot say whether it filled, and it is in no sum. MCS 2026-10-28 reads -0.91R if filled at its $28.75 limit and -0.88R if filled at its $28.47 trigger. These are bounds, not results.
- 3 counted tickets were withdrawn by a later run of their own session and stay in the record and in these counts: MG 2026-10-08, SN 2026-10-08 (settled, +0.41R), ZIM 2026-10-09.
- Model-record block (version 1): 43 tickets; settled 6, open 0, pending 3, uncertain 1, not_filled 27, unmeasured 6, unreadable 0, unscored 0; sum of R -0.02. Computed by the evening run from that run's fetched bars; its ticket count, bucket counts and sum of R are held to the record's scorecard, the rest is carried as computed.
- Model record, definitions: A ticket is one night's order for one stock. The scorecard counts every retained ticket once.
- Model record, definitions: A setup is a chain of tickets of one ticker and kind: a ticket continues the chain when it was issued within 5 sessions after the ticket before it and that one has no fill known (not filled, awaiting its first session, or without bars). A setup's bucket is its last ticket's.
- Model record, definitions: An era is the tickets sized against one model account (equity and risk percent).
- Model record, definitions: R is a settled ticket's model result over its risk at the model entry (the entry less the published stop, on the whole position), every sale weighted by the whole shares it sold. It counts each ticket as one unit whatever its size.
- Model record, definitions: Model dollars are a settled ticket's sale prices less its model entry, times the shares sold.
- Model record, limits: A model from bars alone, not a brokerage record: no fees, spread, slippage, tax or real execution is measured, and nothing here knows what anyone holds.
- Model record, limits: Minute bars are retained only for a first day the daily bar could not place, so a stop day usually has its daily bar alone and its range stays between that day's low and the stop.
- Model record, limits: A ticket's account is the publishing record's own, the previous brief's for the same evidence id, or the seed read off the publications in git; an account none of them gives is not guessed.
- Model-record tables: not printed here, to keep this file within its bound; brief.json carries every one.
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

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-11-25, 27 days before the measured session 2026-12-22. 6 of 6 unresolved entries are past their review date: ZIM 20 days, ARX 5 days, BWIN 5 days, CCC 5 days, MG 5 days, PRTH 5 days. Each stays blocked for a SpicyStock ticket; this record does not establish its current status. None of the 318 listed rows (303 bursts, 5 setting up, 10 also quiet) is in the registry. A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 315 listed names, an earnings date was read for 22 and SEC filings for 23 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2026-12-17); PRTH (cash_acquisition, announced 2026-09-21, review due 2026-12-17); ARX (cash_acquisition, announced 2026-08-13, review due 2026-12-17); BWIN (cash_acquisition, announced 2026-09-14, review due 2026-12-17); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2026-12-02); CCC (cash_acquisition, announced 2026-10-15, review due 2026-12-17).
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `checked`; 3 ticket rows; 292 of 315 listed names had nothing read (an earnings date read for 22, SEC filings for 23).
- Not checked by SpicyStock: company news and press releases, announced earnings dates, offerings and shelf takedowns, FDA and trial dates, halts outside the morning check, delisting notices beyond 8-K item 3.01 on the names checked, index changes, lockup expiries, ex-dividend dates.

## 12. Rules

- Rules digest `6297a0070471`; without the universe membership identity `68b9425552cc` (membership identity `94d1627dafafca5e`): the record's digest nests the universe membership identity, so it moves on any night the selection's membership moves; `digest_without_membership` is the same digest with that identity removed, and moves only when an archived rule changes.
- pipeline: trade_grades ["A+", "A"], yellow_grades ["A+"], max_reads 12, reader_policy "accepted_required_v1", reader_refusal_fraction 0.25, reader_refusal_min 1, stale_tolerance_fraction 0.01, stale_sessions_max 5, min_coverage_fraction 0.5
- plan: entry_below_pct 2.0, entry_above_pct 4.0, skip_gap_pct 8.0, entry_window_minutes 30, assumed_slippage_pct 1.0, limit_rule "stop_constrained", sizing_basis "order_limit", max_stop_pct 4.0, ideal_stop_pct 2.0, stop_risk_multiplier 0.5, gain_ceiling_pct 15.0, extension_hazard_pct 20.0, hazard_multiplier 0.5, sell_half_pct 8.0, abnormal_day_pct 10.0, gap_exit_pct 20.0, sell_half_day 3, no_progress_day 3, trail_from_day 3, final_exit_day 5, allocation_policy "combined_stages_reserved_principal_v1"
- admission: version 1, policy "burst_route_or_dollar_expansion_v1"
- grading: reader_request_version 3
- record: scorecard_min_plans 20, scorecard_sessions 60

## 13. Bounds

- brief.json: 8 candidates in detail, 0 compact, 0 moved to the tail for size. Tickets and reviewed names are always detailed; of the rest, in the stated order, the largest multiple of 4 (or all) is detailed that keeps brief.json within 250000 bytes, and the others are compact rows; only if none can be detailed are compact rows cut, to the largest multiple of 10 that fits, the rest moving to the research tail.
- This file: 8 in detail, 0 compact rows, 0 compact rows left out, 0 research-tail names not named; reviewed names in their short form: no; model-record tables printed: no. Rule: tickets and reviewed names always in detail; then, to stay within 80000 bytes, the model-record tables are given up first, then the other names' detail (largest multiple of 2 that fits), then tail names (multiple of 50), then the reviewed names' check measurements and all but a cut reason of their reader sentences (the short form), then compact rows (multiple of 5); brief.json carries what this file leaves out.
- Research tail: 295 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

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
