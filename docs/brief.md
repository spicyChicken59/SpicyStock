# SpicyStock daily brief: measured Fri 4 Dec 2026, plans for Mon 7 Dec 2026

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate YELLOW: size multiplier 0.5; 3 published model tickets for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "No new burst tickets. Reader review incomplete."

## 1. Identity and binding

- Measured session: 2026-12-04 (open); plans are for **2026-12-07**, entry window 2026-12-07T09:30:00-05:00 to 2026-12-07T10:00:00-05:00 (America/New_York), full session closes 2026-12-07T16:00:00-05:00.
- Published 2026-12-04T23:20:37.655891+00:00 (run 47445859437, evening); rules version `9ec4fca58d21`.
- Canonical record `data.json`: 7,919,420 bytes, SHA-256 `9527392c7ce3fc564e8069558cf4ccaa4a84d8379f0560b4c7b0728ce180de0a`.
- `picks.json`: 37,864 bytes, SHA-256 `61533a086b6ef4c56f0dcb728e928e684be7f8ab87bbfdb26d394aae64c454ae`.
- This file renders `brief.json` (215,133 bytes, SHA-256 `8cba88bd5718d81bd7eb7a26003b93bba01bec539eaea934bebdbe4de110b8a7`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/47445859437.

## 2. Service state

- Run status: **ok**; problems: none; mail delivered.
- Delivery: Published 6:20 PM ET on Fri 4 Dec, 125.6 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Mon 7 Dec, 9:30 AM ET). (slot `after_primary`, 125.6 minutes after completion).
- Next publication (`service.expected`): the next session is 2026-12-07; it completes at 2026-12-07T16:15:00-05:00; primary slot 2026-12-07T18:16:00-05:00; retry slot 2026-12-07T20:16:00-05:00; recovery limit 2026-12-08T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2026-12-07; entry window 2026-12-07T09:30:00-05:00 to 2026-12-07T10:00:00-05:00; the morning collection starts at 2026-12-07T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-12-04T23:20:37.655891+00:00; 4,733 of 4,746 intended stocks ready (acceptance `degraded`); 3,521 measured, 13 stale.
- Stale tolerance: `tolerated` (13 stale against a limit of 47). Stale: APLM, BEBE, BGM, BMHL, IOR, LEGO, MAYS, MDRR, MFI, MGIH, NCEW, OPTT, PMA.
- Seed: None of the 13 stale stocks is on the seed alone; each is in the directory this run selected from.
- Follow-up: The 2026-12-03 publication's 12 stocks without a 2026-12-03 bar, read again from this run's split-adjusted fetch: 12 now carry a 2026-12-03 bar (12 with zero volume); 10 would not have been listed; 2 fall under the $3 session-close policy. A late bar is the bar the provider served at this run's check; it never becomes a signal, plan or ticket.
- Minute bars: 1 plan had a first day the daily bar could not place without minute bars; 1 asked for, 1 fetched, 1 stored; minute bars are retained for 6 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-12-04T23:20:37.655891+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 2 of 2 reads accepted, verdict `complete`. Chart reader cost: 2 calls for 2 names, 2 replies; 17,217 input tokens (9,097 uncached, 4,060 written to the cache, 4,060 read from it) and 970 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 0 feasible, 2 requested of 12; selected: MZTI (research_ranked), NP (research_rotating).
- Admission: 342 reaction candidates, 113 admitted to the trade band and the chart reads (90 by the 4% scan, 23 by the dollar scan on a range-expansion, higher-volume day); 229 came through the dollar scan alone without one and are research only. Of the 41 mechanical A-band names without a veto, 15 are admitted and 26 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `checked`): Earnings, estimated from SEC results filings for 3 tickets: 1 estimated near it; 2 not established. An estimate warns and never withholds a ticket. SEC current reports (8-K) in the 14 days before the signal or since: 1 with other items only; 1 with none; 1 foreign (6-K, no items); a material item names a kind of event and withholds nothing.
- Candidate checks (flags only) for 30 of 30 names: 3 tickets, 2 listed setups, 2 reviewed bursts, 13 discovery-admitted A+/A bursts, 10 also-quiet coils. SEC merger, tender or deal filings flagged for 4 (VIR, NP, SBAC and 1 more); a material 8-K item for 1 (NP); earnings reported after the signal, estimated in or near the hold window, or overdue for 2 (DRI, ARKR); the iex bar differs past the cross-check tolerance (a flag, no block) for 28 (PERI, ALH, DRI and 25 more). Unknown, and unknown is never clear: the earnings date of 5; the iex bar of 1. A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a YELLOW market: 342 reaction candidates discovered, 0 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 341 mechanical grade below the regime's admitted band, 1 dollar scan alone, without a range-expansion, higher-volume day. Anticipation: 1053 momentum names, 409 quiet, 22 passing the coil checks, 5 listed, 3 tickets. Listed setups stopped at: 2 ticket withheld: stop rule at the limit. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: BCO came closest at A+ 10.0: dollar scan alone, without a range-expansion, higher-volume day: research only, no ticket and no chart read.

## 3. Market regime

- Verdict **YELLOW** for 2026-12-04: size multiplier 0.50; grades the regime admits to a ticket: A+. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: 10-session ratio 1.24 (1841 up, 1490 down) < 2.0: not an ideal time for swing longs
- Recorded reason: up 50% in a month: 39 > the scaled hot mark of 10.8 (20 of 6,500): high bullishness, a pullback is likely
- Counts over 3,521 measured stocks (4,746 intended, 4,733 with a session bar, 1,212 under the $3.00 session close floor): up 4% 90, down 4% 162; up/down 25% in a quarter 866/810; up/down 25% in a month 174/112; up/down 50% in a month 39/16; up/down 13% in 34 days 1,441/1,149; 46.3% above the 40-day average.
- Ratios: 5-session 1.80 (992 up, 550 down, unrounded 1.8036); 10-session 1.24 (1,841 up, 1,490 down, unrounded 1.2356). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 3,521 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 162 | at or over | 379.2 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 1.24 | under | 1 | 1, not scaled | no | no | no |
| ratio_5d_red | red | ratio_5d 1.8 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | no | no | no |
| ratio_10d_yellow | yellow | ratio_10d 1.24 | under | 2 | 2, not scaled | yes | yes | no |
| up50_month_hot | yellow | up50_month 39 | over | 10.8 | 20 of 6,500 | yes | yes | no |

- GREEN needs all five rules quiet: fewer than 379.2 names down 4% today (it is 162); a 10-session ratio at or over 2 (it is 1.24: 1,841 up against 1,490 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 1.8, with 162 down against 90 up); and no more than 10.8 names up 50% in a month (it is 39).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: no (the 10-session ratio is 0.24 from the red line and -0.76 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-11-20 29/728 r10 0.51; 2026-11-23 338/32 r10 0.44; 2026-11-24 257/124 r10 0.51; 2026-11-25 185/51 r10 0.49; 2026-11-27 40/5 r10 0.55; 2026-11-30 305/126 r10 0.66; 2026-12-01 241/65 r10 0.89; 2026-12-02 167/71 r10 1.02; 2026-12-03 189/126 r10 1.07; 2026-12-04 90/162 r10 1.24.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $3,100.60 of the configured $30,000.00; 3 of 4 slots.
- Cut: RBA (anticipation, withheld): ticket withheld: at the $98.86 limit, the highest fill the ticket permits, the stop $94.62 is 4.29% away, past his 4% line; the setup stands, the ticket does not
- Cut: VIR (anticipation, withheld): ticket withheld: at the $10.50 limit, the highest fill the ticket permits, the stop $10.04 is 4.38% away, past his 4% line; the setup stands, the ticket does not

## 5. Published model tickets (3)

Every ticket here is a MODEL ticket sized for the model account in section 4; SpicyStock places no order. Order kind `buy_stop_limit_oto`: a day buy stop-limit whose fill triggers a good-til-cancelled sell stop (one-triggers-the-other). The record's action word is a legacy word for an eligible ticket and never means a market-on-open order: the order is `order_as_written`. Where the buy stop is `equal` the last close, a broker takes a buy stop only above the current price, so the order can be entered as written only while the stock trades under its last close. Price states are the words of the morning receipt's rows[].price_checks: where a price sits against the ticket's lines, never an entry or a cancellation instruction. The dated lines are the model's own schedule.

### PERI · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 125 PERI stop-limit: stop $11.37 limit $11.48, day · OTO sell 125 PERI stop-loss $11.18 GTC`
- levels (record): trigger $11.37; limit $11.48; stop $11.18 (lowest low of the last 3 sessions, 2.61% under the limit); gap check above $11.46; sell-half $12.28; risk a share at the limit $0.30; model size 125 shares, $1,435.00 cost, $37.50 risk (multiplier 0.25); at full size 250 shares, $2,870.00.
- Order entry: kind `buy_stop_limit_oto`; 125 shares; last close $11.24; the buy stop is `above` the last close; an open over $11.46 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $11.24 (over $11.46) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $11.18; `below_entry_floor` over $11.18 to under $11.37; `within_published_band` from $11.37 through $11.48; `above_limit` over $11.48.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $11.24
- Sizing: sized at the $11.48 limit, the highest fill the ticket permits: 125 shares put $37.50 between that fill and the $11.18 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $11.18), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $11.48 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $11.48 later in the day: cancel it rather than let it.
- Term: The sell stop at $11.18 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-07): buy only if it trades through $11.37 (limit $11.48) in the first 30 minutes; the sell stop at $11.18 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-07): if same or next day, the price reaches $12.28 (+8% from $11.37): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-07): at the close of day 1: the stop rises to the entry day's low if that is above $11.18.
- Day 2 (2026-12-08): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-09): at the day 3 close: sell at least half at the close. If day 3 closes at or below $11.37: exit: no follow-through.
- Day 4 (2026-12-10): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-11): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: Earnings date not established: a foreign issuer files its results on forms that carry no results item. Check the company's announcement before entry.
- SEC current reports: Recent SEC current reports: a foreign issuer's reports (6-K) carry no item codes, so none was read. SEC filings are not news coverage.

### ALH · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 34 ALH stop-limit: stop $26.70 limit $26.97, day · OTO sell 34 ALH stop-loss $25.89 GTC`
- levels (record): trigger $26.70; limit $26.97; stop $25.89 (lowest low of the last 3 sessions, 4.00% under the limit); gap check above $26.74; sell-half $28.84; risk a share at the limit $1.08; model size 34 shares, $916.98 cost, $36.72 risk (multiplier 0.25); at full size 69 shares, $1,860.93.
- Order entry: kind `buy_stop_limit_oto`; 34 shares; last close $26.22; the buy stop is `above` the last close; an open over $26.74 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $26.22 (over $26.74) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $25.89; `below_entry_floor` over $25.89 to under $26.70; `within_published_band` from $26.70 through $26.97; `above_limit` over $26.97.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $26.22
- Sizing: sized at the $26.97 limit, the highest fill the ticket permits: 34 shares put $36.72 between that fill and the $25.89 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $25.89), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $26.97 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $26.97 later in the day: cancel it rather than let it.
- Term: The sell stop at $25.89 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-07): buy only if it trades through $26.70 (limit $26.97) in the first 30 minutes; the sell stop at $25.89 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-07): if same or next day, the price reaches $28.84 (+8% from $26.70): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-07): at the close of day 1: the stop rises to the entry day's low if that is above $25.89.
- Day 2 (2026-12-08): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-09): at the day 3 close: sell at least half at the close. If day 3 closes at or below $26.70: exit: no follow-through.
- Day 4 (2026-12-10): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-11): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: Earnings date not established: its results filings (8-K item 2.02) begin less than 416 days before the signal. Check the company's announcement before entry.
- SEC current reports: Recent SEC current reports: none (8-K) filed in the 14 days before the signal or since. SEC filings are not news coverage.

### DRI · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 3 DRI stop-limit: stop $247.07 limit $249.54, day · OTO sell 3 DRI stop-loss $239.58 GTC`
- levels (record): trigger $247.07; limit $249.54; stop $239.58 (lowest low of the last 3 sessions, 3.99% under the limit); gap check above $247.99; sell-half $266.84; risk a share at the limit $9.96; model size 3 shares, $748.62 cost, $29.88 risk (multiplier 0.25); at full size 7 shares, $1,746.78.
- Order entry: kind `buy_stop_limit_oto`; 3 shares; last close $243.13; the buy stop is `above` the last close; an open over $247.99 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $243.13 (over $247.99) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $239.58; `below_entry_floor` over $239.58 to under $247.07; `within_published_band` from $247.07 through $249.54; `above_limit` over $249.54.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $243.13
- Sizing: sized at the $249.54 limit, the highest fill the ticket permits: 3 shares put $29.88 between that fill and the $239.58 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $239.58), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $249.54 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $249.54 later in the day: cancel it rather than let it.
- Term: The sell stop at $239.58 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-07): buy only if it trades through $247.07 (limit $249.54) in the first 30 minutes; the sell stop at $239.58 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-07): if same or next day, the price reaches $266.84 (+8% from $247.07): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-07): at the close of day 1: the stop rises to the entry day's low if that is above $239.58.
- Day 2 (2026-12-08): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-09): at the day 3 close: sell at least half at the close. If day 3 closes at or below $247.07: exit: no follow-through.
- Day 4 (2026-12-10): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-11): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: Earnings estimated about Thu 17 Dec (±7 days), from last year's results filing of 18 Dec 2025, accepted before that day's open: its range reaches this ticket's hold window Mon 7 Dec–Fri 11 Dec. An estimate from SEC filings, not an announced date: check the company's announcement before entry.
- SEC current reports: Recent SEC current reports: 1 (8-K) filed in the 14 days before the signal or since, items 5.02 (Departure of Directors or Certain Officers; Election of Directors; Appointment of Certain Officers; Compensatory Arrangements of Certain Officers), 9.01 (Financial Statements and Exhibits); of those read, none is a material agreement (1.01), a bankruptcy (1.03), a completed acquisition or disposition (2.01), a delisting notice (3.01) or a change in control (5.01). SEC filings are not news coverage.

## 6. Admitted trade-band candidates (15 of 41 in the band; 342 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2026-12-07, day 2 = 2026-12-08, day 3 = 2026-12-09, day 4 = 2026-12-10, day 5 = 2026-12-11. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 30 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (10 of 15 listed: every ticket and reviewed name, then the first 8 others)

### MZTI · The Marzetti Company Common Stock · rank 6 · A 8.50 · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $118.10 (3.92% from $113.64), open $113.64, high $118.78, low $113.64; volume 377,162 (1.35x the prior session, 1.08x its 50-session average), dollar volume $44.5M; 6.9% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=1 prior_day_pct=0.47 · **L** er=0.22 r2=0.61 leg_sessions=42 leg_gain_pct=15.5 · **Y** breakouts_in_move=1 sessions_since_move_start=46 gain_since_move_start_pct=19.1 · **Nx** prior_day_pct=0.47 prior_range_pct=2.7 negative=no narrow=no median_range_pct=3.1 · **C** base_sessions=4 breakdowns=0 bursts_in_base=0 giveback=0.24 tightness=0.79 base_volume_vs_leg=0.82 base_volume_vs_avg=0.84 · **H** close_pos=0.87 close_above_open=yes · **RE** vs_prior_5=1.63 vs_prior_10=0.92 bar_range_pct=4.4 · **VOL** volume_vs_prior=1.35 volume_vs_avg50=1.08 volume_rank_60=25 cv_required=no. Base 2026-11-30 to 2026-12-03, $110.77 to $115.04; extension: close 6.9% vs its 20-SMA, 8.8% over 20 sessions; prior breakouts worked 1 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, A 8.0 (research_ranked); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The burst bar on December 4 is a clean, wide-range green candle closing near its high (close_pos 0.87) with no upper tail concern, opening at the prior close and driving straight to a new high — exactly the honest expansion Bonde wants. The four-session base shaded in the chart is tight and orderly with no wide overlapping bars visible, and the prior leg from late September through late November is a genuine stair-step advance with reasonable linearity (R2=0.61). The single recorded defect is N-FAIL (the prior day was up and not narrow), which is a known quality cost already reflected in the mechanical A grade.
  - Reader's main risk (commentary): Volume rank of 25 out of 60 is mediocre and the move is already 19% from its start, so follow-through buying may be thin if the broader market softens.
  - Reader's entry note (not the ticket): Skip if the open gaps more than 1% above the December 4 close (~$118.10) or if the first 30 minutes show a fade back below the base high (~$115.04).
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN yes, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $118.22; limit $118.37; stop $113.64 (burst_low, 4.00% under the limit); day-2 line $122.82; skip if it opens under $115.74; sell-half $127.84; risk a share at the limit $4.73; model size 7 shares, $828.59 cost, $33.11 risk (multiplier 0.25); at full size 15 shares, $1,775.55.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### NP · Neptune Insurance Holdings Inc. Class A Common Stock · rank 164 · A 8.00, final skip · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $27.39 (4.94% from $26.10), open $26.57, high $27.53, low $26.29; volume 3,476,689 (1.86x the prior session, 5.44x its 50-session average), dollar volume $95.2M; -2.3% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.5 · **L+** er=0.41 r2=0.77 leg_sessions=19 leg_gain_pct=8.8 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=4.9 · **N+** prior_day_pct=-0.5 prior_range_pct=3.2 negative=yes narrow=no median_range_pct=3.6 · **Cx** base_sessions=31 breakdowns=0 bursts_in_base=0 giveback=1.35 tightness=1.01 base_volume_vs_leg=1.38 base_volume_vs_avg=1.12 · **H** close_pos=0.89 close_above_open=yes · **REx** vs_prior_5=0.81 vs_prior_10=0.81 bar_range_pct=4.6 · **VOL+** volume_vs_prior=1.86 volume_vs_avg50=5.44 volume_rank_60=1 cv_required=yes. Base 2026-10-21 to 2026-12-03, $25.16 to $30.38; extension: close -2.3% vs its 20-SMA, -1.9% over 20 sessions.
- Chart reader: accepted, skip 4.5 (research_rotating); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): Two hard FAIL checks — C and RE — are the decisive factors. The base is 31 sessions long (outside the 3–20 window), gave back 1.35× the prior leg gain, and the tightness ratio of 1.01 confirms the wide, overlapping bars visible in the shaded box from late October through early December; the base is effectively a declining drift, not a tight consolidation. The burst bar's range of 4.6% is only 0.81× the largest of the prior five bars, meaning there is no genuine range expansion on the signal day.
  - Reader's main risk (commentary): The base is a prolonged, loose downtrend with heavy giveback and no real range expansion on the burst bar, making follow-through unlikely.
  - Reader's entry note (not the ticket): Skip if the open is below the burst day's close of 27.39 or if the first 30 minutes show no buying interest after the prior session's heavy-volume gap up.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $27.42; limit $28.03; stop $26.91 (half_range, 4.00% under the limit); day-2 line $28.49; skip if it opens under $26.84; sell-half $29.87; risk a share at the limit $1.12; model size 33 shares, $924.99 cost, $36.96 risk (multiplier 0.25); at full size 66 shares, $1,849.98.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### ARKR · Ark Restaurants Corp. Common Stock · rank 9 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $4.60 (9.00% from $4.22), open $4.09, high $4.65, low $3.96; volume 152,696 (41.52x the prior session, 45.28x its 50-session average), dollar volume $0.7M; 3.7% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.86 · **L+** er=0.94 r2=0.74 leg_sessions=11 leg_gain_pct=14.6 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=9 · **N** prior_day_pct=-1.86 prior_range_pct=4.3 negative=yes narrow=no median_range_pct=0 · **Cx** base_sessions=23 breakdowns=3 bursts_in_base=1 giveback=1.32 tightness=0.7 base_volume_vs_leg=0.77 base_volume_vs_avg=0.57 · **H+** close_pos=0.93 close_above_open=yes · **RE+** vs_prior_5=2.03 vs_prior_10=2.03 bar_range_pct=15 · **VOL+** volume_vs_prior=41.52 volume_vs_avg50=45.28 volume_rank_60=1 cv_required=yes. Base 2026-11-02 to 2026-12-03, $4.12 to $5.11; extension: close 3.7% vs its 20-SMA, -2.1% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 0 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $4.62; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $4.78; skip if it opens under $4.51.
- Plan rule refusal: ticket withheld: no limit above the $4.62 buy stop keeps a stop inside his 4% line — the burst day's low $3.96 caps the limit at $4.12, at or under that buy stop; the bar's midpoint $4.30 caps the limit at $4.47, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### ATRC · AtriCure Inc. Common Stock · rank 10 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $66.02 (23.89% from $53.29), open $55.99, high $67.23, low $55.35; volume 2,331,485 (4.23x the prior session, 2.85x its 50-session average), dollar volume $153.9M; 17.4% over its 20-session average; route both (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.66 · **L** er=0.34 r2=0.73 leg_sessions=59 leg_gain_pct=50.7 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=23.9 · **N+** prior_day_pct=-1.66 prior_range_pct=3.2 negative=yes narrow=no median_range_pct=4.5 · **Cx** base_sessions=20 breakdowns=2 bursts_in_base=0 giveback=0.6 tightness=1.08 base_volume_vs_leg=0.61 base_volume_vs_avg=0.8 · **H+** close_pos=0.9 close_above_open=yes · **RE+** vs_prior_5=3.4 vs_prior_10=3.4 bar_range_pct=18 · **VOL+** volume_vs_prior=4.23 volume_vs_avg50=2.85 volume_rank_60=2 cv_required=no. Base 2026-11-05 to 2026-12-03, $52.22 to $66.02; extension: close 17.4% vs its 20-SMA, 7.7% over 20 sessions; gain of 23.89% is 15% or more: the worst cell in the only event study, a 36% win rate and -9.3% at 20 sessions; prior breakouts worked 1 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $66.09; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $68.66; skip if it opens under $64.70.
- Plan rule refusal: ticket withheld: no limit above the $66.09 buy stop keeps a stop inside his 4% line — the burst day's low $55.35 caps the limit at $57.65, at or under that buy stop; the bar's midpoint $61.29 caps the limit at $63.84, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### CMC · Commercial Metals Company Common Stock · rank 12 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $61.81 (4.73% from $59.02), open $59.20, high $61.93, low $59.05; volume 928,703 (1.08x the prior session, 0.83x its 50-session average), dollar volume $57.4M; 3.1% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=1 prior_day_pct=0.67 · **L** er=0.41 r2=0.51 leg_sessions=13 leg_gain_pct=5.4 · **Y+** breakouts_in_move=0 sessions_since_move_start=9 gain_since_move_start_pct=13.5 · **N** prior_day_pct=0.67 prior_range_pct=1.4 negative=no narrow=yes median_range_pct=3.2 · **Cx** base_sessions=34 breakdowns=3 bursts_in_base=1 giveback=1.74 tightness=1.16 base_volume_vs_leg=0.88 base_volume_vs_avg=0.96 · **H+** close_pos=0.96 close_above_open=yes · **RE** vs_prior_5=1.52 vs_prior_10=0.98 bar_range_pct=4.7 · **VOLx** volume_vs_prior=1.08 volume_vs_avg50=0.83 volume_rank_60=45 cv_required=yes. Base 2026-10-16 to 2026-12-03, $54.08 to $69.50; extension: close 3.1% vs its 20-SMA, -0.7% over 20 sessions; prior breakouts worked 1 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $61.87; limit $63.01; stop $60.49 (half_range, 4.00% under the limit); day-2 line $64.28; skip if it opens under $60.57; sell-half $67.42; risk a share at the limit $2.52; model size 14 shares, $882.14 cost, $35.28 risk (multiplier 0.25); at full size 29 shares, $1,827.29.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### ENSG · The Ensign Group Inc. Common Stock · rank 19 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $193.42 (2.99% from $187.81), open $189.50, high $193.58, low $188.60; volume 326,275 (1.26x the prior session, 0.93x its 50-session average), dollar volume $63.1M; 5.1% over its 20-session average; route dollar (dollar_expansion); flags biotech.
- Checks: **2** up_run=1 up_closes=2 prior_day_pct=0.3 · **L** er=0.22 r2=0.74 leg_sessions=29 leg_gain_pct=11.2 · **Y** breakouts_in_move=1 sessions_since_move_start=41 gain_since_move_start_pct=14.3 · **N** prior_day_pct=0.3 prior_range_pct=1.8 negative=no narrow=yes median_range_pct=2.2 · **Cx** base_sessions=12 breakdowns=0 bursts_in_base=0 giveback=0.71 tightness=1.03 base_volume_vs_leg=0.85 base_volume_vs_avg=0.89 · **H+** close_pos=0.97 close_above_open=yes · **RE** vs_prior_5=1 vs_prior_10=0.74 bar_range_pct=2.6 · **VOL** volume_vs_prior=1.26 volume_vs_avg50=0.93 volume_rank_60=30 cv_required=no. Base 2026-11-17 to 2026-12-03, $174.79 to $190.33; extension: close 5.1% vs its 20-SMA, 6.0% over 20 sessions; prior breakouts worked 0 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $193.61; limit $196.45; stop $188.60 (burst_low, 4.00% under the limit); day-2 line $201.16; skip if it opens under $189.55; sell-half $210.98; risk a share at the limit $7.85; model size 4 shares, $785.80 cost, $31.40 risk (multiplier 0.25); at full size 9 shares, $1,768.05.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### ESNT · Essent Group Ltd. Common Shares · rank 20 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $65.40 (2.96% from $63.52), open $64.47, high $65.67, low $63.83; volume 636,174 (1.18x the prior session, 0.83x its 50-session average), dollar volume $41.6M; 1.0% over its 20-session average; route dollar (dollar_expansion); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.35 · **L+** er=0.44 r2=0.92 leg_sessions=27 leg_gain_pct=18.5 · **Y+** breakouts_in_move=0 sessions_since_move_start=46 gain_since_move_start_pct=12.9 · **N** prior_day_pct=-2.35 prior_range_pct=2.3 negative=yes narrow=no median_range_pct=2.2 · **Cx** base_sessions=19 breakdowns=1 bursts_in_base=0 giveback=0.64 tightness=1.14 base_volume_vs_leg=0.75 base_volume_vs_avg=0.84 · **H** close_pos=0.85 close_above_open=yes · **RE** vs_prior_5=1.04 vs_prior_10=0.93 bar_range_pct=2.8 · **VOL** volume_vs_prior=1.18 volume_vs_avg50=0.83 volume_rank_60=38 cv_required=no. Base 2026-11-06 to 2026-12-03, $62.78 to $71.84; extension: close 1.0% vs its 20-SMA, -4.7% over 20 sessions.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $65.47; limit $66.48; stop $63.83 (burst_low, 3.99% under the limit); day-2 line $68.02; skip if it opens under $64.09; sell-half $71.33; risk a share at the limit $2.65; model size 14 shares, $930.72 cost, $37.10 risk (multiplier 0.25); at full size 28 shares, $1,861.44.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### F · Ford Motor Company Common Stock · rank 21 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $11.98 (5.83% from $11.32), open $11.55, high $11.98, low $11.54; volume 76,555,289 (1.15x the prior session, 1.69x its 50-session average), dollar volume $917.1M; 0.9% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.31 · **L+** er=0.58 r2=0.84 leg_sessions=8 leg_gain_pct=9.4 · **Y** breakouts_in_move=1 sessions_since_move_start=9 gain_since_move_start_pct=7.3 · **N** prior_day_pct=-1.31 prior_range_pct=2.8 negative=yes narrow=no median_range_pct=2.7 · **Cx** base_sessions=20 breakdowns=1 bursts_in_base=1 giveback=1.37 tightness=1.13 base_volume_vs_leg=0.99 base_volume_vs_avg=1.09 · **H+** close_pos=1 close_above_open=yes · **REx** vs_prior_5=0.5 vs_prior_10=0.5 bar_range_pct=3.7 · **VOL+** volume_vs_prior=1.15 volume_vs_avg50=1.69 volume_rank_60=3 cv_required=no. Base 2026-11-05 to 2026-12-03, $11.04 to $12.86; extension: close 0.9% vs its 20-SMA, -4.4% over 20 sessions; prior breakouts worked 1 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $12.00; limit $12.02; stop $11.54 (burst_low, 3.99% under the limit); day-2 line $12.46; skip if it opens under $11.74; sell-half $12.98; risk a share at the limit $0.48; model size 78 shares, $937.56 cost, $37.44 risk (multiplier 0.25); at full size 156 shares, $1,875.12.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### FPI · Farmland Partners Inc. Common Stock · rank 23 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $10.28 (11.86% from $9.19), open $9.60, high $10.42, low $9.60; volume 2,160,769 (1.96x the prior session, 2.35x its 50-session average), dollar volume $22.2M; 10.3% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.82 · **L** er=0.19 r2=0.68 leg_sessions=53 leg_gain_pct=12.8 · **Y+** breakouts_in_move=0 sessions_since_move_start=24 gain_since_move_start_pct=21.9 · **N** prior_day_pct=-1.82 prior_range_pct=5.4 negative=yes narrow=no median_range_pct=2.5 · **Cx** base_sessions=35 breakdowns=3 bursts_in_base=0 giveback=1.67 tightness=1.48 base_volume_vs_leg=1.51 base_volume_vs_avg=1.03 · **H** close_pos=0.83 close_above_open=yes · **RE+** vs_prior_5=1 vs_prior_10=1 bar_range_pct=8 · **VOL+** volume_vs_prior=1.96 volume_vs_avg50=2.35 volume_rank_60=2 cv_required=yes. Base 2026-10-15 to 2026-12-03, $8.28 to $10.77; extension: close 10.3% vs its 20-SMA, 17.2% over 20 sessions.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $10.30; limit $10.42; stop $10.01 (half_range, 3.93% under the limit); day-2 line $10.69; skip if it opens under $10.07; sell-half $11.21; risk a share at the limit $0.41; model size 91 shares, $948.22 cost, $37.31 risk (multiplier 0.25); at full size 182 shares, $1,896.44.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### INSP · Inspire Medical Systems Inc. Common Stock · rank 24 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $60.31 (6.54% from $56.61), open $57.17, high $60.40, low $56.62; volume 632,964 (1.06x the prior session, 0.86x its 50-session average), dollar volume $38.2M; 3.4% over its 20-session average; route both (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.58 · **L** er=0.23 r2=0.66 leg_sessions=60 leg_gain_pct=45.3 · **Y+** breakouts_in_move=0 sessions_since_move_start=4 gain_since_move_start_pct=11.4 · **N** prior_day_pct=-0.58 prior_range_pct=5.7 negative=yes narrow=no median_range_pct=3.8 · **Cx** base_sessions=29 breakdowns=2 bursts_in_base=2 giveback=0.85 tightness=0.98 base_volume_vs_leg=0.83 base_volume_vs_avg=0.89 · **H+** close_pos=0.98 close_above_open=yes · **RE+** vs_prior_5=1.11 vs_prior_10=1.05 bar_range_pct=6.3 · **VOLx** volume_vs_prior=1.06 volume_vs_avg50=0.86 volume_rank_60=33 cv_required=yes. Base 2026-10-23 to 2026-12-03, $52.32 to $73.29; extension: close 3.4% vs its 20-SMA, -9.3% over 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $60.37; limit $60.94; stop $58.51 (half_range, 3.99% under the limit); day-2 line $62.72; skip if it opens under $59.10; sell-half $65.78; risk a share at the limit $2.43; model size 15 shares, $914.10 cost, $36.45 risk (multiplier 0.25); at full size 30 shares, $1,828.20.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### 6b. Compact rows (5 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. Every row stopped at stage `grade` (mechanical grade below the regime's admitted band) unless its ticker carries another in brackets. 

| ticker | gain % | vol x | $ vol M | ext % | grade | checks | trigger | limit | stop | sell-half | risk/sh | shares |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NUE | 4.28 | 1.08 | 310.9 | 7.7 | A 8 | 2 L+ Y N Cx H+ REx VOLx | 274.43 | 279.67 | 268.49M | 299.05 | 11.18 | 3/6 |
| OPRT | 7.76 | 1.18 | 5.6 | 1.5 | A 8 | 2+ L Y N Cx H+ RE+ VOL | 11.41 | 11.43 | 10.98M | 12.34 | 0.45 | 83/166 |
| SBAC | 4.58 | 1.04* | 144.8 | 1 | A 8 | 2+ L+ Y N+ Cx H+ RE+ VOL | 181.88 | 182.28 | 174.99L | 196.86 | 7.29 | 5/10 |
| SEG | 4.13 | 1.41 | 2 | -1.6 | A 8 | 2+ L Y+ N+ Cx H REx VOL | 19.67 | 19.75 | 18.96L | 21.33 | 0.79 | 47/94 |
| VEEV | 2.71 | 1.47 | 775.8 | -2.7 | A 8 | 2+ L+ Y+ N+ Cx H+ RE+ VOL | 275 | withheld | n/a | n/a | n/a | n/a |

## 7. Research tail (327 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (26): BCO, MCK, MTD, USPH, TMDX, PGNY, ACM, BRC, CON, DHR, DOCS, DXCM, EGP, EHC, FANG, INSW, IQV, NTRA, OKE, PNW, RS, RVTY, SLGL, TMO, VTR, YUMC
- mechanical grade B, below the trade band (70): EW, CHD, MIDD, ULTA, BV, CMPR, CNS, DGX, FWONK, GM, GRAL, IRTC, LYV, OMCL, WST, CVCO, GILD, MIRM, TFX, SPHR, ALVO, AMGN, AMT, ARW, ATEX, BATRK, BKNG, BOX, BTSG, CCI, CHDN, CI, CLAR, COO, COR, CSCO, CTAS, CTY, CVNA, DFTX, DOCU, FFIV, HAE, HNGE, HQY, JAKK, LAB, LH, LIVN, LLY, MELI, MRNA, MSGK, MSM, NBIX, PBF, PBLS, PD, PLSE, PTCT, PUBM, RPM, SPGI, TPC, TPL, VGNT, VRSN, VSXY, WAY, YOU
- mechanical grade C, below the trade band (52): MSGR, NLST, SKY, BJRI, CVSA, DORM, FA, FLYW, VCEL, AXSM, ACIW, AD, ADSK, ALC, AXON, AZR, BNAI, CBRL, CCTG, COSM, CVLT, DE, DG, EFOR, ETON, FDS, GKOS, GOLF, GRDN, HALO, HCA, INTU, JBS, KR, LMT, LYEL, MDLN, MSGE, MU, NET, NPO, NTAP, PAYC, PRAX, RHLD, SJM, SNDK, SXI, TEL, TREE, WAT, ZBH
- quality veto: not_linear (70): A, CPA, RBLX, ANF, BAP, ENVA, LB, LECO, MEDP, MTDR, STLD, TRGP, TXG, VRTX, ZBRA, GENI, TTWO, RDWR, S, AAMI, AGEN, BRKR, CRL, CSTL, DOCN, DRUG, EXPE, GORO, JAGX, MDB, NUTX, RMD, SHOP, SNOW, USNA, VLGEA, WDAY, WLTH, KRSA, APPF, DGII, PTGX, AMC, ASTH, AVAH, CHPT, EROK, FSLY, GPC, IDCC, IMAX, INCY, INTA, NNBR, RDDT, RDNT, SWKS, UNFI, XMTR, ASPE, INNV, KNSA, OCS, VAI, VIRT, SILC, MDGL, MOH, PANW, TYRA
- quality veto: up_days (48): TTC, SITE, STZ, DAC, EQIX, EXEL, REGN, RGLD, MNST, WAB, CASY, ATI, CACI, FBYD, FTNT, GWW, LRN, MATX, MEOH, USLM, GUER, ICFI, NEM, FIZZ, ATEN, CALY, CARL, COGT, ESAB, HROW, KXIN, LITE, MOBI, NSIT, OBIO, ODTX, SMMT, SN, STI, WPM, GCT, SGHT, CDW, IRLA, LSCC, ANT, BYND, GOVX
- mechanical grade skip, below the trade band (44): AA, EAT, GSIW, UNF, CHKP, THC, WELL, WS, ZIP, ZTS, ALG, AEM, AGL, AUGO, BAH, BHC, CIEN, CNXN, FROG, HRB, LII, PACS, RBRK, SGP, SI, TPB, VOR, VPG, WDFC, AMRO, NCI, QXL, WDC, STAA, AKAM, BBCI, MRDN, ACN, EHGO, KRYS, DUOL, MNTN, NUVB, VRCA
- quality veto: up_days, not_linear (17): TKO, IOT, MTA, PARR, XPO, RAL, WTS, AMG, ANET, BBY, IDAI, SCCO, SPWR, TEM, WMB, ICLR, PRLB

## 8. Setting up (anticipation): 5 listed, 10 also quiet

Of 1,053 momentum names, 409 quiet, 22 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### PERI · Perion Network Ltd. Ordinary Shares · listed 1 · TICKET (order and schedule in section 5)

- Measured: close $11.24 (0.09% today); setups TI65; compress 0.39, tight days 3, quiet days 3, volume ratio 0.69, ADR 1.2%, extension 1.00; box $11.12 to $11.35 over 8 sessions (2026-11-24 to 2026-12-04).
- Its order, levels, event state and earnings warning are in section 5.

### ALH · Alliance Laundry Holdings Inc. Common Stock · listed 2 · TICKET (order and schedule in section 5)

- Measured: close $26.22 (-0.49% today); setups TI65; compress 0.62, tight days 5, quiet days 7, volume ratio 1.51, ADR 3.3%, extension 1.06; box $25.49 to $26.67 over 6 sessions (2026-11-27 to 2026-12-04).
- Its order, levels, event state and earnings warning are in section 5.

### RBA · RB Global Inc. Common Stock · listed 3 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $95.87 (0.26% today); setups TI65; compress 0.74, tight days 4, quiet days 6, volume ratio 0.61, ADR 2.5%, extension 1.01; box $93.76 to $97.78 over 6 sessions (2026-11-27 to 2026-12-04).
- research levels (record; no order is offered at them): trigger $97.88; limit $98.86; stop $94.62 (lowest low of the last 3 sessions, 4.29% under the limit); gap check above $97.79; sell-half $105.71; risk a share at the limit $4.24; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $98.86 limit, the highest fill the ticket permits, the stop $94.62 is 4.29% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $95.87
- Event registry: not_in_registry.

### VIR · Vir Biotechnology Inc. Common Stock · listed 4 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $10.14 (-0.69% today); setups DT; compress 0.65, tight days 6, quiet days 6, volume ratio 0.76, ADR 6.0%, extension 0.97; box $9.22 to $10.38 over 7 sessions (2026-11-25 to 2026-12-04).
- research levels (record; no order is offered at them): trigger $10.40; limit $10.50; stop $10.04 (lowest low of the last 3 sessions, 4.38% under the limit); gap check above $10.34; sell-half $11.23; risk a share at the limit $0.46; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $10.50 limit, the highest fill the ticket permits, the stop $10.04 is 4.38% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $10.14
- Event registry: not_in_registry.

### DRI · Darden Restaurants Inc. Common Stock · listed 5 · TICKET (order and schedule in section 5)

- Measured: close $243.13 (-0.35% today); setups TI65; compress 0.75, tight days 3, quiet days 7, volume ratio 0.91, ADR 2.6%, extension 1.03; box $231.95 to $246.83 over 8 sessions (2026-11-24 to 2026-12-04).
- Its order, levels, event state and earnings warning are in section 5.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| MDLZ | TI65 | 66.53 | 0.74 | 3 | 0.97 | 67.81 | 66.03 | 2.7 | outside the top 5 |
| LHX | TI65 | 270.15 | 0.71 | 5 | 0.67 | 273.69 | 264.72 | 3.4 | outside the top 5 |
| BWIN | DT | 32.23 | 0.44 | 3 | 0.62 | 32.43 | 32.16 | 0.8 | outside the top 5 |
| PSX | DT | 251.83 | 0.65 | 4 | 0.98 | 256.16 | 247.20 | 3.6 | outside the top 5 |
| CXW | DT | 32.29 | 0.67 | 5 | 0.63 | 33.13 | 30.75 | 7.7 | stop wider than 4% |
| AXGN | DT/TI65/MDT | 63.27 | 0.67 | 6 | 0.76 | 64.93 | 61.50 | 5.6 | stop wider than 4% |
| CBLL | DT/TI65/MDT | 29.53 | 0.69 | 3 | 1.16 | 30.38 | 28.75 | 5.7 | stop wider than 4% |
| CAE | TI65 | 28.84 | 0.67 | 6 | 1.28 | 29.21 | 28.01 | 4.3 | stop wider than 4% |
| MANE | TI65 | 134.98 | 0.75 | 4 | 0.58 | 138.38 | 131.13 | 5.5 | stop wider than 4% |
| ESTA | TI65 | 70.45 | 0.74 | 5 | 0.56 | 73.17 | 68.91 | 6.2 | stop wider than 4% |

## 9. Open model plans (4)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.

- **ICE** (anticipation, picked 2026-12-02, yellow): status `not_filled`, day 1; trigger $181.74, limit $183.56, stop $177.07; 5 shares (5 remaining); last close $176.66 on 2026-12-03. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-03): never reached the $181.74 trigger (high $178.03): the day order expired. Nothing to hold."
- **SIGI** (anticipation, picked 2026-12-02, yellow): status `not_filled`, day 1; trigger $105.88, limit $106.94, stop $102.86; 9 shares (9 remaining); last close $102.37 on 2026-12-03. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-03): never reached the $105.88 trigger (high $103.50): the day order expired. Nothing to hold."
- **SYNA** (anticipation, picked 2026-12-02, yellow): status `not_filled`, day 1; trigger $118.11, limit $119.29, stop $115.95; 11 shares (11 remaining); last close $116.00 on 2026-12-03. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-03): never reached the $118.11 trigger (high $116.89): the day order expired. Nothing to hold."
- **MDLZ** (anticipation, picked 2026-12-03, yellow): status `not_filled`, day 1; trigger $67.61, limit $68.29, stop $66.03; 16 shares (16 remaining); last close $66.53 on 2026-12-04. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-04): minute bars: the $67.61 trigger was not reached in the first 30 minutes (its high in them $67.26); the day reached it at 10:23 ET, after the plan cancels the day order. Nothing to hold."

## 10. Model record

- Scorecard: 29 plans in 60 sessions (2026-09-10 to 2026-12-04): 5 settled (2 wins, 3 losses, 0 even), 0 open, 3 pending, 1 uncertain, 16 not filled, 4 unmeasured; sum of R 0.43.
- Readable as a rate: **no** (needs 20 settled); win rate n/a, average R n/a, median R n/a. These are model plans walked on bars, not trades, and no edge is established.
- How it is counted: from bars alone, a model and not a brokerage record: a daily bar books a fill only at the next open at or over the trigger and at or under the limit; a day that reaches the trigger after the open is read again from that session's retained minute bars, which book a fill in the first 30 minutes at the trigger (or the crossing minute's open over it), none after it, and leave a crossing minute that cannot order the fill against the limit or the stop uncertain; without those minutes such a day, whether or not its low also reached the stop, and an open past the limit or under the skip line that could still have filled are uncertain, counted here and in no rate; a fill at the open whose day then reaches the stop is booked at exactly the stop; the published stop is one R on the whole position, every sale weighted by the whole shares it sold; with complete bars, settled by day 5
- The model record counts 29 tickets issued from 2026-10-08 through 2026-12-04: 24 distinct setups, and 5 tickets that issued a setup again on a later night.
- By ticket: 5 settled, 3 awaiting first session, 1 uncertain, 16 not filled, 4 missing or stale bars. By setup: 5 settled, 3 awaiting first session, 1 uncertain, 12 not filled, 3 missing or stale bars.
- Issued more than once: OGN anticipation 2 times (2026-10-27 to 2026-10-28); MFIC anticipation 4 times (2026-11-09 to 2026-11-13); UTZ anticipation 2 times (2026-11-10 to 2026-11-11). No ticket that was later issued again has a fill known, so re-issues raise the ticket counts and add nothing to the sum of R.
- The 5 settled tickets sum to +0.43R (2 wins, 3 losses, 0 breakeven). Below 20 settled tickets the record prints no rate.
- The tickets were sized against 3 model accounts: $10,000 at 0.5% risk (2 tickets, 1 settled, +0.41R, +$2.24 in model dollars); $2,000 at 0.5% risk (8 tickets, 1 settled, +3.02R, +$5.25 in model dollars); $30,000 at 0.5% risk (19 tickets, 3 settled, -3.00R, -$90.63 in model dollars).
- A sum of R is not a sum of dollars: R counts each ticket as one unit whatever its size. The settled tickets sum to +0.43R and to -$83.14 in model dollars.
- 3 settled tickets ended on a stop. As the model books them, a stop first reached inside a session at exactly the stop price, the sum is -3.00R (-$90.63). With the same exits at the stop day's close it is -4.66R (-$140.78): what holding to the close would have been, not a fill estimate. At the stop day's low, a worst-case bound, it is -5.78R (-$174.64).
- Under those readings the settled sum is +0.43R as booked, -1.23R at the closes and -2.35R at the lows.
- VIK 2026-11-04: the retained minute bars first reach the stop at 09:58 ET, in a minute that opened at $88.26 with a low of $88.09; at that low the ticket reads -1.03R.
- 2 settled tickets held 1 share and sold it whole at the half-sale step, because 1 share cannot be halved: SN +0.41R, EXEL +3.02R. Walked over the same bars at 2 shares: SN +0.22R, EXEL +2.62R. With those readings the settled sum is -0.16R.
- 1 ticket is uncertain: the bars cannot say whether it filled, and it is in no sum. MCS 2026-10-28 reads -0.91R if filled at its $28.75 limit and -0.88R if filled at its $28.47 trigger. These are bounds, not results.
- 3 counted tickets were withdrawn by a later run of their own session and stay in the record and in these counts: MG 2026-10-08, SN 2026-10-08 (settled, +0.41R), ZIM 2026-10-09.
- Model-record block (version 1): 29 tickets; settled 5, open 0, pending 3, uncertain 1, not_filled 16, unmeasured 4, unreadable 0, unscored 0; sum of R 0.43. Computed by the evening run from that run's fetched bars; its ticket count, bucket counts and sum of R are held to the record's scorecard, the rest is carried as computed.
- Model record, definitions: A ticket is one night's order for one stock. The scorecard counts every retained ticket once.
- Model record, definitions: A setup is a chain of tickets of one ticker and kind: a ticket continues the chain when it was issued within 5 sessions after the ticket before it and that one has no fill known (not filled, awaiting its first session, or without bars). A setup's bucket is its last ticket's.
- Model record, definitions: An era is the tickets sized against one model account (equity and risk percent).
- Model record, definitions: R is a settled ticket's model result over its risk at the model entry (the entry less the published stop, on the whole position), every sale weighted by the whole shares it sold. It counts each ticket as one unit whatever its size.
- Model record, definitions: Model dollars are a settled ticket's sale prices less its model entry, times the shares sold.
- Model record, limits: A model from bars alone, not a brokerage record: no fees, spread, slippage, tax or real execution is measured, and nothing here knows what anyone holds.
- Model record, limits: Minute bars are retained only for a first day the daily bar could not place, so a stop day usually has its daily bar alone and its range stays between that day's low and the stop.
- Model record, limits: A ticket's account is the publishing record's own, the previous brief's for the same evidence id, or the seed read off the publications in git; an account none of them gives is not guessed.
- Model-record tables: not printed here, to keep this file within its bound; brief.json carries every one.
- Pick ledger (picks.json): 29 picks over 24 distinct tickers; repeated: MFIC x4, OGN x2, UTZ x2; by kind anticipation 26, burst 3; by regime at the pick yellow 29; picks in the scorecard window 29 against 29 plans counted. A pick is one published model ticket; the same stock listed on several nights is several picks, and each counts as its own plan in the scorecard. Picks made under different archived accounts are sized differently; a pick carries its shares, not the account it was sized for.

| picked | ticker | kind | regime | shares | trigger | limit | stop |
|---|---|---|---|---|---|---|---|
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

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-11-25, 9 days before the measured session 2026-12-04. 1 of 6 unresolved entries are past their review date: ZIM 2 days. Each stays blocked for a SpicyStock ticket; this record does not establish its current status. 1 of the 357 listed rows (342 bursts, 5 setting up, 10 also quiet) are in the registry: BWIN (also quiet, known_event, not flagged on its row in the record). A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 357 listed names, an earnings date was read for 25 and SEC filings for 30 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2026-12-17); PRTH (cash_acquisition, announced 2026-09-21, review due 2026-12-17); ARX (cash_acquisition, announced 2026-08-13, review due 2026-12-17); BWIN (cash_acquisition, announced 2026-09-14, review due 2026-12-17); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2026-12-02); CCC (cash_acquisition, announced 2026-10-15, review due 2026-12-17).
- Listed and in the registry: **BWIN** (also quiet, `known_event`, not flagged on its row in the record): Known cash-acquisition event: Baldwin announced an acquisition by affiliates of Sequence Holdings and the Dell Family Office for $32.50 per share in cash, expected at announcement to close in the first quarter of 2027. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket. Source: Baldwin to be acquired by Sequence Holdings and Dell Family Office (2026-09-14) https://www.sec.gov/Archives/edgar/data/1781755/000095010326013874/dp253297_ex9901.htm.
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `checked`; 3 ticket rows; 327 of 357 listed names had nothing read (an earnings date read for 25, SEC filings for 30).
- Not checked by SpicyStock: company news and press releases, announced earnings dates, offerings and shelf takedowns, FDA and trial dates, halts outside the morning check, delisting notices beyond 8-K item 3.01 on the names checked, index changes, lockup expiries, ex-dividend dates.

## 12. Rules

- Rules digest `9ec4fca58d21`; without the universe membership identity `68b9425552cc` (membership identity `4f3565551439124c`): the record's digest nests the universe membership identity, so it moves on any night the selection's membership moves; `digest_without_membership` is the same digest with that identity removed, and moves only when an archived rule changes.
- pipeline: trade_grades ["A+", "A"], yellow_grades ["A+"], max_reads 12, reader_policy "accepted_required_v1", reader_refusal_fraction 0.25, reader_refusal_min 1, stale_tolerance_fraction 0.01, stale_sessions_max 5, min_coverage_fraction 0.5
- plan: entry_below_pct 2.0, entry_above_pct 4.0, skip_gap_pct 8.0, entry_window_minutes 30, assumed_slippage_pct 1.0, limit_rule "stop_constrained", sizing_basis "order_limit", max_stop_pct 4.0, ideal_stop_pct 2.0, stop_risk_multiplier 0.5, gain_ceiling_pct 15.0, extension_hazard_pct 20.0, hazard_multiplier 0.5, sell_half_pct 8.0, abnormal_day_pct 10.0, gap_exit_pct 20.0, sell_half_day 3, no_progress_day 3, trail_from_day 3, final_exit_day 5, allocation_policy "combined_stages_reserved_principal_v1"
- admission: version 1, policy "burst_route_or_dollar_expansion_v1"
- grading: reader_request_version 3
- record: scorecard_min_plans 20, scorecard_sessions 60

## 13. Bounds

- brief.json: 15 candidates in detail, 0 compact, 0 moved to the tail for size. Tickets and reviewed names are always detailed; of the rest, in the stated order, the largest multiple of 4 (or all) is detailed that keeps brief.json within 250000 bytes, and the others are compact rows; only if none can be detailed are compact rows cut, to the largest multiple of 10 that fits, the rest moving to the research tail.
- This file: 10 in detail, 5 compact rows, 0 compact rows left out, 0 research-tail names not named; reviewed names in their short form: no; model-record tables printed: no. Rule: tickets and reviewed names always in detail; then, to stay within 80000 bytes, the model-record tables are given up first, then the other names' detail (largest multiple of 2 that fits), then tail names (multiple of 50), then the reviewed names' check measurements and all but a cut reason of their reader sentences (the short form), then compact rows (multiple of 5); brief.json carries what this file leaves out.
- Research tail: 327 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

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
