# SpicyStock daily brief: measured Wed 2 Dec 2026, plans for Thu 3 Dec 2026

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate YELLOW: size multiplier 0.5; 3 published model tickets for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "No new burst tickets. Reader review incomplete."

## 1. Identity and binding

- Measured session: 2026-12-02 (open); plans are for **2026-12-03**, entry window 2026-12-03T09:30:00-05:00 to 2026-12-03T10:00:00-05:00 (America/New_York), full session closes 2026-12-03T16:00:00-05:00.
- Published 2026-12-02T23:20:39.473046+00:00 (run 46993618870, evening); rules version `ac70d92ab04b`.
- Canonical record `data.json`: 10,481,085 bytes, SHA-256 `96c206f3ab36b7785d23d3460e96fb82844f719b10131ced7684880efbffc5f7`.
- `picks.json`: 32,633 bytes, SHA-256 `c745104ed5773fb86fb7aa94442d636b5cabf9c61ca1305740f86c7e03f9735f`.
- This file renders `brief.json` (215,968 bytes, SHA-256 `0d30499cd12ee8c0fe103d57c263b17ec7c12ed5a6158b87a88968fc7171872f`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/46993618870.

## 2. Service state

- Run status: **ok**; problems: none; mail delivered.
- Delivery: Published 6:20 PM ET on Wed 2 Dec, 125.7 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Thu 3 Dec, 9:30 AM ET). (slot `after_primary`, 125.7 minutes after completion).
- Next publication (`service.expected`): the next session is 2026-12-03; it completes at 2026-12-03T16:15:00-05:00; primary slot 2026-12-03T18:16:00-05:00; retry slot 2026-12-03T20:16:00-05:00; recovery limit 2026-12-04T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2026-12-03; entry window 2026-12-03T09:30:00-05:00 to 2026-12-03T10:00:00-05:00; the morning collection starts at 2026-12-03T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-12-02T23:20:39.473046+00:00; 4,739 of 4,749 intended stocks ready (acceptance `degraded`); 3,539 measured, 9 stale.
- Stale tolerance: `tolerated` (9 stale against a limit of 47). Stale: APLM, BEBE, BGM, BMHL, INCR, LEGO, MBBC, TECH, TRAD.
- Seed: None of the 9 stale stocks is on the seed alone; each is in the directory this run selected from.
- Follow-up: The 2026-12-01 publication's 12 stocks without a 2026-12-01 bar, read again from this run's split-adjusted fetch: 10 now carry a 2026-12-01 bar (10 with zero volume); 8 would not have been listed; 2 fall under the $3 session-close policy; 2 are not in this run's selection, so their 2026-12-01 bars are unknown. A late bar is the bar the provider served at this run's check; it never becomes a signal, plan or ticket.
- Minute bars: No plan's first day needed its minute bars tonight; minute bars are retained for 5 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-12-02T23:20:39.473046+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 2 of 2 reads accepted, verdict `complete`. Chart reader cost: 2 calls for 2 names, 2 replies; 17,255 input tokens (9,135 uncached, 4,060 written to the cache, 4,060 read from it) and 968 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 0 feasible, 2 requested of 12; selected: AMRX (research_ranked), WEX (research_rotating).
- Admission: 643 reaction candidates, 191 admitted to the trade band and the chart reads (173 by the 4% scan, 18 by the dollar scan on a range-expansion, higher-volume day); 452 came through the dollar scan alone without one and are research only. Of the 79 mechanical A-band names without a veto, 16 are admitted and 63 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `checked`): Earnings, estimated from SEC results filings for 3 tickets: 3 already reported this quarter. An estimate warns and never withholds a ticket. SEC current reports (8-K) in the 14 days before the signal or since: 3 with none; a material item names a kind of event and withholds nothing.
- Candidate checks (flags only) for 31 of 31 names: 3 tickets, 2 listed setups, 2 reviewed bursts, 14 discovery-admitted A+/A bursts, 10 also-quiet coils. SEC merger, tender or deal filings flagged for 4 (BWIN, WEX, QSR and 1 more); a material 8-K item for 2 (WEX, QSR); the iex bar differs past the cross-check tolerance (a flag, no block) for 27 (ICE, SYNA, FNF and 24 more). Unknown, and unknown is never clear: the earnings date of 4. A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a YELLOW market: 643 reaction candidates discovered, 0 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 635 mechanical grade below the regime's admitted band, 8 dollar scan alone, without a range-expansion, higher-volume day. Anticipation: 934 momentum names, 355 quiet, 11 passing the coil checks, 5 listed, 3 tickets. Listed setups stopped at: 1 known corporate event, 1 ticket withheld: stop rule at the limit. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: ALLE came closest at A 10.0: dollar scan alone, without a range-expansion, higher-volume day: research only, no ticket and no chart read.

## 3. Market regime

- Verdict **YELLOW** for 2026-12-02: size multiplier 0.50; grades the regime admits to a ticket: A+. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: 10-session ratio 1.03 (1806 up, 1745 down) < 2.0: not an ideal time for swing longs
- Recorded reason: up 50% in a month: 26 > the scaled hot mark of 10.9 (20 of 6,500): high bullishness, a pullback is likely
- Counts over 3,539 measured stocks (4,749 intended, 4,739 with a session bar, 1,200 under the $3.00 session close floor): up 4% 173, down 4% 74; up/down 25% in a quarter 886/803; up/down 25% in a month 139/143; up/down 50% in a month 26/10; up/down 13% in 34 days 1,490/1,106; 46.2% above the 40-day average.
- Ratios: 5-session 2.96 (963 up, 325 down, unrounded 2.9631); 10-session 1.03 (1,806 up, 1,745 down, unrounded 1.035). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 3,539 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 74 | at or over | 381.1 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 1.03 | under | 1 | 1, not scaled | no | no | no |
| ratio_5d_red | red | ratio_5d 2.96 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | no | no | no |
| ratio_10d_yellow | yellow | ratio_10d 1.03 | under | 2 | 2, not scaled | yes | yes | no |
| up50_month_hot | yellow | up50_month 26 | over | 10.9 | 20 of 6,500 | yes | yes | no |

- GREEN needs all five rules quiet: fewer than 381.1 names down 4% today (it is 74); a 10-session ratio at or over 2 (it is 1.03: 1,806 up against 1,745 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 2.96, with 74 down against 173 up); and no more than 10.9 names up 50% in a month (it is 26).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: yes (the 10-session ratio is 0.03 from the red line and -0.97 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-11-18 162/176 r10 0.62; 2026-11-19 47/352 r10 0.75; 2026-11-20 32/733 r10 0.51; 2026-11-23 341/33 r10 0.44; 2026-11-24 261/126 r10 0.52; 2026-11-25 189/51 r10 0.50; 2026-11-27 44/6 r10 0.55; 2026-11-30 308/130 r10 0.66; 2026-12-01 249/64 r10 0.90; 2026-12-02 173/74 r10 1.03.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $3,192.45 of the configured $30,000.00; 3 of 4 slots.
- Cut: FNF (anticipation, withheld): ticket withheld: at the $46.25 limit, the highest fill the ticket permits, the stop $44.29 is 4.24% away, past his 4% line; the setup stands, the ticket does not
- Cut: BWIN (anticipation, withheld): Known cash-acquisition event: Baldwin announced an acquisition by affiliates of Sequence Holdings and the Dell Family Office for $32.50 per share in cash, expected at announcement to close in the first quarter of 2027. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket.

## 5. Published model tickets (3)

Every ticket here is a MODEL ticket sized for the model account in section 4; SpicyStock places no order. Order kind `buy_stop_limit_oto`: a day buy stop-limit whose fill triggers a good-til-cancelled sell stop (one-triggers-the-other). The record's action word is a legacy word for an eligible ticket and never means a market-on-open order: the order is `order_as_written`. Where the buy stop is `equal` the last close, a broker takes a buy stop only above the current price, so the order can be entered as written only while the stock trades under its last close. Price states are the words of the morning receipt's rows[].price_checks: where a price sits against the ticket's lines, never an entry or a cancellation instruction. The dated lines are the model's own schedule.

### ICE · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 5 ICE stop-limit: stop $181.74 limit $183.56, day · OTO sell 5 ICE stop-loss $177.07 GTC`
- levels (record): trigger $181.74; limit $183.56; stop $177.07 (lowest low of the last 3 sessions, 3.54% under the limit); gap check above $183.46; sell-half $196.28; risk a share at the limit $6.49; model size 5 shares, $917.80 cost, $32.45 risk (multiplier 0.25); at full size 11 shares, $2,019.16.
- Order entry: kind `buy_stop_limit_oto`; 5 shares; last close $179.86; the buy stop is `above` the last close; an open over $183.46 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $179.86 (over $183.46) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $177.07; `below_entry_floor` over $177.07 to under $181.74; `within_published_band` from $181.74 through $183.56; `above_limit` over $183.56.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $179.86
- Sizing: sized at the $183.56 limit, the highest fill the ticket permits: 5 shares put $32.45 between that fill and the $177.07 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $177.07), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $183.56 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $183.56 later in the day: cancel it rather than let it.
- Term: The sell stop at $177.07 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-03): buy only if it trades through $181.74 (limit $183.56) in the first 30 minutes; the sell stop at $177.07 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-03): if same or next day, the price reaches $196.28 (+8% from $181.74): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-03): at the close of day 1: the stop rises to the entry day's low if that is above $177.07.
- Day 2 (2026-12-04): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-07): at the day 3 close: sell at least half at the close. If day 3 closes at or below $181.74: exit: no follow-through.
- Day 4 (2026-12-08): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-09): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: This quarter's results were filed 29 Oct 2026; the next earnings report is not estimated inside this ticket's hold window Thu 3 Dec–Wed 9 Dec (an inference from filing history, not clearance).
- SEC current reports: Recent SEC current reports: none (8-K) filed in the 14 days before the signal or since. SEC filings are not news coverage.

### SIGI · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 9 SIGI stop-limit: stop $105.88 limit $106.94, day · OTO sell 9 SIGI stop-loss $102.86 GTC`
- levels (record): trigger $105.88; limit $106.94; stop $102.86 (lowest low of the last 3 sessions, 3.82% under the limit); gap check above $106.00; sell-half $114.35; risk a share at the limit $4.08; model size 9 shares, $962.46 cost, $36.72 risk (multiplier 0.25); at full size 18 shares, $1,924.92.
- Order entry: kind `buy_stop_limit_oto`; 9 shares; last close $103.92; the buy stop is `above` the last close; an open over $106.00 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $103.92 (over $106.00) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $102.86; `below_entry_floor` over $102.86 to under $105.88; `within_published_band` from $105.88 through $106.94; `above_limit` over $106.94.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $103.92
- Sizing: sized at the $106.94 limit, the highest fill the ticket permits: 9 shares put $36.72 between that fill and the $102.86 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $102.86), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $106.94 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $106.94 later in the day: cancel it rather than let it.
- Term: The sell stop at $102.86 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-03): buy only if it trades through $105.88 (limit $106.94) in the first 30 minutes; the sell stop at $102.86 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-03): if same or next day, the price reaches $114.35 (+8% from $105.88): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-03): at the close of day 1: the stop rises to the entry day's low if that is above $102.86.
- Day 2 (2026-12-04): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-07): at the day 3 close: sell at least half at the close. If day 3 closes at or below $105.88: exit: no follow-through.
- Day 4 (2026-12-08): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-09): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: This quarter's results were filed 22 Oct 2026; the next earnings report is not estimated inside this ticket's hold window Thu 3 Dec–Wed 9 Dec (an inference from filing history, not clearance).
- SEC current reports: Recent SEC current reports: none (8-K) filed in the 14 days before the signal or since. SEC filings are not news coverage.

### SYNA · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 11 SYNA stop-limit: stop $118.11 limit $119.29, day · OTO sell 11 SYNA stop-loss $115.95 GTC`
- levels (record): trigger $118.11; limit $119.29; stop $115.95 (lowest low of the last 3 sessions, 2.80% under the limit); gap check above $118.76; sell-half $127.56; risk a share at the limit $3.34; model size 11 shares, $1,312.19 cost, $36.74 risk (multiplier 0.25); at full size 22 shares, $2,624.38.
- Order entry: kind `buy_stop_limit_oto`; 11 shares; last close $116.43; the buy stop is `above` the last close; an open over $118.76 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $116.43 (over $118.76) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $115.95; `below_entry_floor` over $115.95 to under $118.11; `within_published_band` from $118.11 through $119.29; `above_limit` over $119.29.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $116.43
- Sizing: sized at the $119.29 limit, the highest fill the ticket permits: 11 shares put $36.74 between that fill and the $115.95 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $115.95), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $119.29 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $119.29 later in the day: cancel it rather than let it.
- Term: The sell stop at $115.95 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2026-12-03): buy only if it trades through $118.11 (limit $119.29) in the first 30 minutes; the sell stop at $115.95 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2026-12-03): if same or next day, the price reaches $127.56 (+8% from $118.11): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2026-12-03): at the close of day 1: the stop rises to the entry day's low if that is above $115.95.
- Day 2 (2026-12-04): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2026-12-07): at the day 3 close: sell at least half at the close. If day 3 closes at or below $118.11: exit: no follow-through.
- Day 4 (2026-12-08): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2026-12-09): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: This quarter's results were filed 5 Nov 2026; the next earnings report is not estimated inside this ticket's hold window Thu 3 Dec–Wed 9 Dec (an inference from filing history, not clearance).
- SEC current reports: Recent SEC current reports: none (8-K) filed in the 14 days before the signal or since. SEC filings are not news coverage.

## 6. Admitted trade-band candidates (16 of 79 in the band; 643 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2026-12-03, day 2 = 2026-12-04, day 3 = 2026-12-07, day 4 = 2026-12-08, day 5 = 2026-12-09. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 68 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (10 of 16 listed: every ticket and reviewed name, then the first 8 others)

### AMRX · Amneal Pharmaceuticals Inc. Class A Common Stock · rank 16 · A 8.50 · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $23.18 (6.53% from $21.76), open $21.76, high $23.19, low $21.67; volume 2,575,437 (1.06x the prior session, 0.77x its 50-session average), dollar volume $59.7M; 8.5% over its 20-session average; route both (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=1 prior_day_pct=0.09 · **L** er=0.26 r2=0.57 leg_sessions=51 leg_gain_pct=30 · **Y** breakouts_in_move=1 sessions_since_move_start=55 gain_since_move_start_pct=39.2 · **Nx** prior_day_pct=0.09 prior_range_pct=2.7 negative=no narrow=no median_range_pct=3.6 · **C** base_sessions=4 breakdowns=0 bursts_in_base=0 giveback=0.26 tightness=0.81 base_volume_vs_leg=0.48 base_volume_vs_avg=0.52 · **H+** close_pos=0.99 close_above_open=yes · **RE+** vs_prior_5=1.5 vs_prior_10=1.38 bar_range_pct=6.6 · **VOL** volume_vs_prior=1.06 volume_vs_avg50=0.77 volume_rank_60=35 cv_required=no. Base 2026-11-25 to 2026-12-01, $20.98 to $22.56; extension: close 8.5% vs its 20-SMA, 14.7% over 20 sessions; prior breakouts worked 2 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, A 8.0 (research_ranked); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The burst bar closes at 99% of its range with no gap, a clean strong close on modest but sufficient volume above the prior session, and the 4-session base is tight and orderly with no breakdowns or bursts inside. The N check records a FAIL because the prior day was neither negative nor narrow, which is the one mechanical deduction keeping this from A+. The prior leg is 51 sessions long with R2 of 0.57, passing linearity but on the lower end, and the trend is young at one prior breakout.
  - Reader's main risk (commentary): Volume rank of 35 out of 60 and volume only 77% of the 50-session average means institutional conviction on the burst day is modest, leaving the move vulnerable to a quick fade if broader market softens.
  - Reader's entry note (not the ticket): Skip if AMRX opens below the prior close of 21.76 or gaps up more than 1% above the signal close of 23.18, leaving no room for the plan's risk parameters.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN yes, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $23.20; limit $23.36; stop $22.43 (half_range, 3.98% under the limit); day-2 line $24.11; skip if it opens under $22.72; sell-half $25.23; risk a share at the limit $0.93; model size 40 shares, $934.40 cost, $37.20 risk (multiplier 0.25); at full size 80 shares, $1,868.80.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### WEX · WEX Inc. common stock · rank 208 · A 8.00, final C · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $191.74 (6.23% from $180.50), open $182.36, high $191.91, low $180.78; volume 777,274 (1.55x the prior session, 1.36x its 50-session average), dollar volume $149M; 5.7% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=1 prior_day_pct=0.1 · **L+** er=0.73 r2=0.86 leg_sessions=17 leg_gain_pct=17.1 · **Y** breakouts_in_move=1 sessions_since_move_start=43 gain_since_move_start_pct=13.7 · **N** prior_day_pct=0.1 prior_range_pct=1.3 negative=no narrow=yes median_range_pct=3 · **Cx** base_sessions=26 breakdowns=1 bursts_in_base=0 giveback=0.82 tightness=1.17 base_volume_vs_leg=1.14 base_volume_vs_avg=1.04 · **H+** close_pos=0.98 close_above_open=yes · **RE+** vs_prior_5=1.53 vs_prior_10=1.53 bar_range_pct=5.8 · **VOLx** volume_vs_prior=1.55 volume_vs_avg50=1.36 volume_rank_60=7 cv_required=yes. Base 2026-10-26 to 2026-12-01, $173.08 to $198.63; extension: close 5.7% vs its 20-SMA, 5.4% over 20 sessions; prior breakouts worked 0 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, C 5.5 (research_rotating); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The checklist records two hard failures: C fails because the base is 26 sessions (outside the 3–20 window), gave back 0.82 of the prior leg, and has tightness of 1.17 against a 1.0 threshold; VOL fails because the extended base triggers the catalyst-volume requirement and volume ranked only 7th of the last 60 sessions at 1.36× the 50-session average against the required 1.5×. Visually the shaded base region confirms the problem: the consolidation spans roughly five weeks with wide, overlapping red and green bars that drift lower from the ~198 high to the ~173 low before recovering, which is a declining, loose structure rather than a tight shelf. These two recorded FAILs are the decisive quality drag and the chart confirms rather than contradicts them.
  - Reader's main risk (commentary): A 26-session base that gave back 82% of the prior leg with above-average volume and no confirmed catalyst means the consolidation is structurally weak and the burst may not sustain.
  - Reader's entry note (not the ticket): Skip if the open gaps more than 1% above the signal close or if the first 30 minutes show a fade back below the prior day's close (~180.50).
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $191.93; limit $194.10; stop $186.34 (half_range, 4.00% under the limit); day-2 line $199.41; skip if it opens under $187.91; sell-half $209.15; risk a share at the limit $7.76; model size 4 shares, $776.40 cost, $31.04 risk (multiplier 0.25); at full size 9 shares, $1,746.90.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### PCTY · Paylocity Holding Corporation Common Stock · rank 18 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $183.71 (4.58% from $175.67), open $176.94, high $183.86, low $176.94; volume 891,139 (1.28x the prior session, 1.34x its 50-session average), dollar volume $163.7M; 3.8% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.71 · **L+** er=0.44 r2=0.87 leg_sessions=47 leg_gain_pct=30.2 · **Yx** breakouts_in_move=2 sessions_since_move_start=45 gain_since_move_start_pct=29.2 · **N** prior_day_pct=-1.71 prior_range_pct=3.2 negative=yes narrow=no median_range_pct=2.8 · **C** base_sessions=10 breakdowns=0 bursts_in_base=0 giveback=0.32 tightness=0.98 base_volume_vs_leg=0.75 base_volume_vs_avg=0.79 · **H+** close_pos=0.98 close_above_open=yes · **REx** vs_prior_5=0.88 vs_prior_10=0.88 bar_range_pct=3.8 · **VOL** volume_vs_prior=1.28 volume_vs_avg50=1.34 volume_rank_60=9 cv_required=no. Base 2026-11-17 to 2026-12-01, $170.86 to $185.92; extension: close 3.8% vs its 20-SMA, 7.4% over 20 sessions; prior breakouts worked 1 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $183.89; limit $184.31; stop $176.94 (burst_low, 4.00% under the limit); day-2 line $191.06; skip if it opens under $180.04; sell-half $199.05; risk a share at the limit $7.37; model size 5 shares, $921.55 cost, $36.85 risk (multiplier 0.25); at full size 10 shares, $1,843.10.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### PRCT · PROCEPT BioRobotics Corporation Common Stock · rank 19 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $26.55 (6.20% from $25.00), open $25.03, high $26.59, low $24.86; volume 1,443,513 (1.64x the prior session, 1.09x its 50-session average), dollar volume $38.3M; 11.0% over its 20-session average; route both (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.46 · **L** er=0.34 r2=0.88 leg_sessions=37 leg_gain_pct=45.1 · **Yx** breakouts_in_move=3 sessions_since_move_start=43 gain_since_move_start_pct=56 · **N+** prior_day_pct=-1.46 prior_range_pct=2.8 negative=yes narrow=no median_range_pct=5.1 · **C** base_sessions=6 breakdowns=0 bursts_in_base=0 giveback=0.27 tightness=0.72 base_volume_vs_leg=0.71 base_volume_vs_avg=0.72 · **H+** close_pos=0.98 close_above_open=yes · **REx** vs_prior_5=0.89 vs_prior_10=0.71 bar_range_pct=6.5 · **VOL** volume_vs_prior=1.64 volume_vs_avg50=1.09 volume_rank_60=21 cv_required=no. Base 2026-11-23 to 2026-12-01, $23.93 to $26.54; extension: close 11.0% vs its 20-SMA, 31.6% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $26.58; limit $26.80; stop $25.73 (half_range, 3.99% under the limit); day-2 line $27.61; skip if it opens under $26.02; sell-half $28.94; risk a share at the limit $1.07; model size 35 shares, $938.00 cost, $37.45 risk (multiplier 0.25); at full size 70 shares, $1,876.00.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### TW · Tradeweb Markets Inc. Class A Common Stock · rank 21 · A 8.50 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $131.91 (2.41% from $128.80), open $128.54, high $132.38, low $128.54; volume 967,253 (1.13x the prior session, 0.66x its 50-session average), dollar volume $127.6M; 2.4% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=1 prior_day_pct=0.43 · **L+** er=0.68 r2=0.97 leg_sessions=40 leg_gain_pct=33 · **Yx** breakouts_in_move=2 sessions_since_move_start=50 gain_since_move_start_pct=32.3 · **N** prior_day_pct=0.43 prior_range_pct=1.3 negative=no narrow=yes median_range_pct=2.2 · **C** base_sessions=10 breakdowns=0 bursts_in_base=0 giveback=0.25 tightness=0.88 base_volume_vs_leg=0.83 base_volume_vs_avg=0.86 · **H** close_pos=0.88 close_above_open=yes · **RE+** vs_prior_5=1.32 vs_prior_10=1 bar_range_pct=2.9 · **VOL** volume_vs_prior=1.13 volume_vs_avg50=0.66 volume_rank_60=51 cv_required=no. Base 2026-11-17 to 2026-12-01, $125.64 to $134.59; extension: close 2.4% vs its 20-SMA, 4.9% over 20 sessions; prior breakouts worked 2 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $132.04; limit $133.89; stop $128.54 (burst_low, 4.00% under the limit); day-2 line $137.19; skip if it opens under $129.27; sell-half $143.89; risk a share at the limit $5.35; model size 7 shares, $937.23 cost, $37.45 risk (multiplier 0.25); at full size 14 shares, $1,874.46.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### BDSX · Biodesix Inc. Common Stock · rank 30 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $8.87 (4.11% from $8.52), open $8.50, high $9.00, low $8.30; volume 143,950 (1.37x the prior session, 0.78x its 50-session average), dollar volume $1.3M; -11.4% over its 20-session average; route burst (burst_route); flags biotech.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.58 · **L** er=0.15 r2=0.82 leg_sessions=56 leg_gain_pct=41.1 · **Y+** breakouts_in_move=0 sessions_since_move_start=7 gain_since_move_start_pct=17.3 · **N** prior_day_pct=-0.58 prior_range_pct=13.1 negative=yes narrow=no median_range_pct=11 · **Cx** base_sessions=39 breakdowns=11 bursts_in_base=5 giveback=2.09 tightness=1.32 base_volume_vs_leg=1.88 base_volume_vs_avg=1.08 · **H** close_pos=0.81 close_above_open=yes · **REx** vs_prior_5=0.6 vs_prior_10=0.6 bar_range_pct=7.9 · **VOLx** volume_vs_prior=1.37 volume_vs_avg50=0.78 volume_rank_60=18 cv_required=yes. Base 2026-10-07 to 2026-12-01, $7.24 to $29.99; extension: close -11.4% vs its 20-SMA, -57.9% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $8.89; limit $9.01; stop $8.65 (half_range, 4.00% under the limit); day-2 line $9.22; skip if it opens under $8.69; sell-half $9.68; risk a share at the limit $0.36; model size 104 shares, $937.04 cost, $37.44 risk (multiplier 0.25); at full size 208 shares, $1,874.08.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### BMO · Bank Of Montreal Common Stock · rank 32 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $162.81 (4.13% from $156.36), open $156.23, high $163.26, low $153.45; volume 1,195,779 (1.43x the prior session, 1.81x its 50-session average), dollar volume $194.7M; -2.0% over its 20-session average; route both (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.42 · **L** er=0.28 r2=0.85 leg_sessions=21 leg_gain_pct=7.3 · **Y+** breakouts_in_move=0 sessions_since_move_start=7 gain_since_move_start_pct=4.2 · **N** prior_day_pct=-1.42 prior_range_pct=2.9 negative=yes narrow=no median_range_pct=2 · **Cx** base_sessions=17 breakdowns=0 bursts_in_base=0 giveback=1.2 tightness=1.14 base_volume_vs_leg=0.89 base_volume_vs_avg=0.93 · **H+** close_pos=0.95 close_above_open=yes · **RE+** vs_prior_5=2.07 vs_prior_10=1.94 bar_range_pct=6 · **VOL** volume_vs_prior=1.43 volume_vs_avg50=1.81 volume_rank_60=8 cv_required=no. Base 2026-11-06 to 2026-12-01, $155.66 to $178.91; extension: close -2.0% vs its 20-SMA, -5.2% over 20 sessions.
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $162.97; limit $164.94; stop $158.35 (half_range, 4.00% under the limit); day-2 line $169.32; skip if it opens under $159.55; sell-half $177.60; risk a share at the limit $6.59; model size 5 shares, $824.70 cost, $32.95 risk (multiplier 0.25); at full size 11 shares, $1,814.34.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### BUUU · BUUU Group Limited Class A Ordinary Share · rank 33 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.77 (10.23% from $3.42), open $3.32, high $3.80, low $3.10; volume 132,250 (1.80x the prior session, 0.16x its 50-session average), dollar volume $0.5M; -15.9% over its 20-session average; route burst (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-7.82 · **L** er=0.39 r2=0.73 leg_sessions=56 leg_gain_pct=167.4 · **Y** breakouts_in_move=1 sessions_since_move_start=7 gain_since_move_start_pct=14.6 · **N+** prior_day_pct=-7.82 prior_range_pct=15.2 negative=yes narrow=no median_range_pct=21.4 · **Cx** base_sessions=19 breakdowns=11 bursts_in_base=5 giveback=1.02 tightness=1.71 base_volume_vs_leg=0.45 base_volume_vs_avg=0.51 · **H+** close_pos=0.96 close_above_open=yes · **REx** vs_prior_5=0.63 vs_prior_10=0.54 bar_range_pct=18.6 · **VOL** volume_vs_prior=1.8 volume_vs_avg50=0.16 volume_rank_60=53 cv_required=no. Base 2026-11-04 to 2026-12-01, $2.37 to $8.10; extension: close -15.9% vs its 20-SMA, -48.9% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 1 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.79; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $3.92; skip if it opens under $3.69.
- Plan rule refusal: ticket withheld: no limit above the $3.79 buy stop keeps a stop inside his 4% line — the burst day's low $3.10 caps the limit at $3.22, at or under that buy stop; the bar's midpoint $3.45 caps the limit at $3.59, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### CACI · CACI International Inc. Class A Common Stock · rank 34 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $679.13 (7.72% from $630.48), open $645.62, high $681.83, low $643.88; volume 247,055 (1.25x the prior session, 1.09x its 50-session average), dollar volume $167.8M; 8.6% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=1 prior_day_pct=0.59 · **L+** er=0.68 r2=0.87 leg_sessions=20 leg_gain_pct=16.9 · **Y+** breakouts_in_move=0 sessions_since_move_start=39 gain_since_move_start_pct=16.7 · **N** prior_day_pct=0.59 prior_range_pct=1.4 negative=no narrow=yes median_range_pct=3.5 · **Cx** base_sessions=19 breakdowns=2 bursts_in_base=1 giveback=0.97 tightness=1.23 base_volume_vs_leg=0.81 base_volume_vs_avg=0.86 · **H+** close_pos=0.93 close_above_open=yes · **RE+** vs_prior_5=1.3 vs_prior_10=1.3 bar_range_pct=5.6 · **VOL** volume_vs_prior=1.25 volume_vs_avg50=1.09 volume_rank_60=26 cv_required=no. Base 2026-11-04 to 2026-12-01, $578.90 to $694.01; extension: close 8.6% vs its 20-SMA, -0.1% over 20 sessions; prior breakouts worked 2 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $679.81; limit $690.47; stop $662.86 (half_range, 4.00% under the limit); day-2 line $706.30; skip if it opens under $665.55; sell-half $740.79; risk a share at the limit $27.61; model size 1 shares, $690.47 cost, $27.61 risk (multiplier 0.25); at full size 2 shares, $1,380.94.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### KRT · Karat Packaging Inc. Common Stock · rank 49 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $35.17 (5.52% from $33.33), open $33.17, high $35.45, low $33.17; volume 254,314 (1.03x the prior session, inside the near-volume band, 1.12x its 50-session average), dollar volume $8.9M; -0.1% over its 20-session average; route both (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.26 · **L** er=0.39 r2=0.81 leg_sessions=59 leg_gain_pct=41.7 · **Y+** breakouts_in_move=0 sessions_since_move_start=7 gain_since_move_start_pct=18.9 · **N+** prior_day_pct=-2.26 prior_range_pct=3.2 negative=yes narrow=no median_range_pct=5.1 · **Cx** base_sessions=35 breakdowns=4 bursts_in_base=1 giveback=1.46 tightness=1.49 base_volume_vs_leg=1.46 base_volume_vs_avg=1.05 · **H** close_pos=0.88 close_above_open=yes · **REx** vs_prior_5=0.82 vs_prior_10=0.82 bar_range_pct=6.5 · **VOLx** volume_vs_prior=1.03 volume_vs_avg50=1.12 volume_rank_60=18 cv_required=yes. Base 2026-10-13 to 2026-12-01, $29.50 to $56.06; extension: close -0.1% vs its 20-SMA, -32.6% over 20 sessions; prior breakouts worked 1 of 2 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $35.21; limit $35.73; stop $34.31 (half_range, 3.97% under the limit); day-2 line $36.58; skip if it opens under $34.47; sell-half $38.36; risk a share at the limit $1.42; model size 26 shares, $928.98 cost, $36.92 risk (multiplier 0.25); at full size 52 shares, $1,857.96.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### 6b. Compact rows (6 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. Every row stopped at stage `grade` (mechanical grade below the regime's admitted band) unless its ticker carries another in brackets. 

| ticker | gain % | vol x | $ vol M | ext % | grade | checks | trigger | limit | stop | sell-half | risk/sh | shares |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| QSR | 4.08 | 1.52 | 245.1 | 3.3 | A 8 | 2+ L+ Y N Cx H+ RE+ VOL | 78.46 | 78.79 | 75.64L | 85.09 | 3.15 | 11/23 |
| QURE | 12.12 | 2.99 | 56.4 | 10.5 | A 8 | 2+ L Y N+ Cx H RE VOL | 24.44 | withheld | n/a | n/a | n/a | n/a |
| SBC | 4.87 | 1.5 | 1.8 | 8.5 | A 8 | 2+ L Y N+ Cx H+ REx VOL | 6.26 | 6.33 | 6.08M | 6.8 | 0.25 | 150/300 |
| TNET | 5.19 | 1.09 | 17.6 | -0 | A 8 | 2+ L+ Y+ N Cx H+ REx VOLx | 64.91 | 66.1 | 63.46M | 70.74 | 2.64 | 14/28 |
| TPB | 4.4 | 1.13 | 27.8 | -10.6 | A 8 | 2+ L Y N Cx H REx VOL | 48.24 | 49.28 | 47.31M | 52.56 | 1.97 | 19/38 |
| UHAL | 3.21 | 1.41 | 9.1 | 0.6 | A 8 | 2+ L+ Y+ N+ Cx H+ RE VOL | 55.69 | 56.02 | 53.78L | 60.5 | 2.24 | 16/33 |

## 7. Research tail (627 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (63): CAH, CHD, KNSL, MCD, PGNY, PSA, ADP, VLTO, ALLE, EXR, PFGC, PG, AWK, FSV, AJG, MORN, TBBB, TYL, AEM, AEP, AGL, ANDG, ASND, AUGO, AXON, BJ, CL, CM, CNXN, CPAY, CRWD, CVS, CXT, DRI, ENSG, GH, HCSG, HNGE, IBM, JAZZ, LII, LTH, MDT, MRSH, MSI, NOC, NSP, PBH, PM, RACE, RDVT, RY, SCI, SO, SPCX, TMO, TRV, TXG, UNH, USFD, VEEV, VTR, WK
- mechanical grade B, below the trade band (129): BDX, DTE, USPH, CCEP, CINF, MCK, MTD, DMRA, DGX, CHTR, VVV, WTW, AMGN, APD, AXP, COST, CRDO, ECL, IDT, IMRX, IRTC, LMT, MAAS, MNST, NVS, OKTA, PNW, RVTY, SPTX, TD, WAT, WELL, APPN, CASY, SRRK, STE, TGT, ULTA, ABT, ACN, AD, AKAN, ALL, ARQT, AYI, AZN, BKD, BLKB, BRO, BSY, CB, CERT, COO, COR, COUR, CYTK, DHR, DLTR, DOCU, DT, DY, ELVN, ETON, EYE, FDS, FROG, FTDR, GRAL, GRDN, GUER, GVA, HAE, HALO, HAS, HEI, HHS, HII, HLI, HQY, HURN, IBKR, IBN, ILMN, IQV, J, JKHY, JMKE, KBR, KFRC, KMB, KRYS, LIF, LLY, LW, MA, MATX, MNPR, MRNA, MSGE, MSGK, MTN, NSC, NSIT, NTRS, NTSK, NVCR, PAYC, PLUS, POOL, PRG, PVLA, RBRK, RETO, RGEN, RNG, RPRX, SI, SJM, SPGI, STAA, SXTP, TENB, TEVA, TRI, TWST, TXRH, VYLR, WSO, ZS
- mechanical grade C, below the trade band (79): DSGX, EXPO, FCN, NUVB, PSMT, RVMD, TFX, XRN, ADPT, APPS, BHC, BTSG, DTM, EFX, EXPD, GDDY, HON, HUM, KLRA, LAR, LIVN, MCO, NBIX, NEE, OIG, PJT, QLYS, SIG, SMX, SPSC, UTHR, VCEL, CBOE, LQDA, AXSM, KYTX, TIL, WRLD, YARW, AMLX, ANTX, AZR, BBIO, BIIB, BOX, CAR, CLMB, CP, DCI, EQIX, FAC, FTRE, GATX, H, ICFI, INGN, KNTK, KROS, KYMR, LFTO, MPU, NRC, NWL, ODFL, ORKA, REGN, SAIC, SN, STN, SYRE, TARS, TGTX, TMUS, TRDA, ULS, VITL, VRSK, VVX, WING
- quality veto: up_days (148): LH, CME, FWONA, DAC, DASH, MSCI, PBA, TRP, TYG, UVV, VERA, RTX, ADTN, AGX, APC, BAND, BN, BRVE, DCO, DDOG, FTNT, FWONK, GEV, HOOD, HROW, IRM, ITRN, ITT, LITE, LXU, LYV, METC, MRVL, MWH, NEO, PRIM, PTRN, RAL, RXST, SMMT, STRL, SUNB, TDG, TWLO, VCYT, WLDN, ATI, BWXT, CGON, CLMT, DELL, EIKN, NTGR, P, SEI, SMTC, VICR, VLO, AAON, AFRM, AMBQ, AMRC, ATEX, AVLN, CDNA, CLS, CLYM, CW, DYN, ENLT, ENS, ENTG, ENTX, FER, FIX, FLS, GCT, GS, GTLB, GWW, HAWK, HXL, KEX, KGS, LAES, MKSI, MPC, MRCY, MTZ, MU, MYRG, NOVT, NTRA, PBLS, PLXS, POWL, R, RBC, RIOT, RMBS, ROIV, SEPN, SNDK, SPOT, TDY, TEM, TKO, TSAT, URI, VRSN, VSTM, WATT, XNCR, AVAV, CRS, QBTS, QNT, AXGN, BE, LSCC, PSIX, RCL, SCTX, TRXB, UPS, VSEC, AMD, CIEN, CR, FFTT, FOFO, GNRC, LOAR, MGN, MLAB, PRAX, PRME, ANT, GOVX, NERV, NRG, PMN, TFII, WQEY, CBRS, BYND, TNXP, TSHA
- quality veto: not_linear (88): COKE, A, MANH, BNS, CHEF, CNR, ELV, EZGO, FCFS, FRHC, HPQ, LGND, MUSA, MUX, NHC, NUCL, PCVX, SEIC, SILC, SNDX, STRA, SUI, TDS, UNFI, V, WDAY, BLLN, CRL, EXPE, GPRE, LAKE, TASK, TVTX, APPF, ARQQ, AVZO, BDC, BFRG, BIO, CARR, CYRX, DLR, ENVA, EPM, FIRY, FLGT, FUBO, IDYA, KLAR, MDGL, MEDP, MTB, PANW, PBT, PLTR, PTGX, SHC, SIGA, SKE, SXT, TFIN, VOGX, VRTX, CRCL, KNSA, MOVE, SHOP, SHW, SRZN, SUJA, ALMR, BRKR, DAVE, FIVN, GRML, HHH, IMC, NEOG, NTR, RCUS, VGAS, WTS, ABSI, CRSP, TRGP, OBIO, UEIC, AESI
- mechanical grade skip, below the trade band (34): BGDE, EAT, GDHG, JEM, MSA, MSLE, QSPC, SWMR, WCT, CARL, CING, FRPT, IDXX, RL, SEZL, SGHT, LYCA, SNDA, TECX, ANRO, CAMP, CROX, FATN, INTU, SG, TTAN, VC, YSWY, APMD, TWG, USGO, GYRE, ALMS, PSQL
- quality veto: up_days, not_linear (86): QUIT, AMSC, ASTS, CAVA, CEG, COHU, CORT, ECG, FTK, HUT, INFQ, LIME, LLYVA, MP, OSIS, PI, TTMI, WGS, WYFI, AAOI, AEHR, ECHO, IREN, MXL, PWR, RUM, SITM, SNOW, SYM, TSLA, USAR, VST, AMG, ANET, ARCB, BB, BEAM, CBIO, CCJ, COHR, CRML, CRNC, CRWV, CSTL, CXW, DRUG, EME, ETN, FCEL, FEIM, IONQ, KEYS, KOD, LB, MBX, NBIS, OUST, PENG, PRLB, RKLB, ROG, SAIA, SDGR, SHAZ, SNX, UMAC, URGN, VCTR, VKTX, VMI, VRT, WCC, WMB, XPO, MTSI, OPTX, ALAB, ARXS, DPC, EL, HWM, ICLR, LNG, ONTO, SANM, TLN

## 8. Setting up (anticipation): 5 listed, 10 also quiet

Of 934 momentum names, 355 quiet, 11 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### ICE · Intercontinental Exchange Inc. Common Stock · listed 1 · TICKET (order and schedule in section 5)

- Measured: close $179.86 (0.62% today); setups TI65; compress 0.71, tight days 4, quiet days 6, volume ratio 0.90, ADR 2.0%, extension 1.02; box $174.36 to $181.56 over 5 sessions (2026-11-25 to 2026-12-02).
- Its order, levels, event state and earnings warning are in section 5.

### SIGI · Selective Insurance Group Inc. Common Stock · listed 2 · TICKET (order and schedule in section 5)

- Measured: close $103.92 (0.62% today); setups TI65; compress 0.64, tight days 5, quiet days 7, volume ratio 0.69, ADR 2.3%, extension 1.01; box $98.44 to $105.78 over 10 sessions (2026-11-18 to 2026-12-02).
- Its order, levels, event state and earnings warning are in section 5.

### FNF · Fidelity National Financial Inc. Common Stock · listed 3 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $45.36 (0.38% today); setups TI65; compress 0.74, tight days 3, quiet days 6, volume ratio 1.91, ADR 2.9%, extension 1.03; box $43.53 to $45.74 over 6 sessions (2026-11-24 to 2026-12-02).
- research levels (record; no order is offered at them): trigger $45.79; limit $46.25; stop $44.29 (lowest low of the last 3 sessions, 4.24% under the limit); gap check above $46.27; sell-half $49.45; risk a share at the limit $1.96; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $46.25 limit, the highest fill the ticket permits, the stop $44.29 is 4.24% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $45.36
- Event registry: not_in_registry.

### SYNA · Synaptics Incorporated Common Stock $0.001 Par Value · listed 4 · TICKET (order and schedule in section 5)

- Measured: close $116.43 (-0.34% today); setups DT, TI65; compress 0.50, tight days 3, quiet days 2, volume ratio 1.31, ADR 1.0%, extension 0.99; box $115.09 to $117.99 over 10 sessions (2026-11-18 to 2026-12-02).
- Its order, levels, event state and earnings warning are in section 5.

### BWIN · The Baldwin Insurance Group Inc. Class A Common Stock · listed 5 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $32.20 (-0.06% today); setups DT; compress 0.40, tight days 3, quiet days 1, volume ratio 0.43, ADR 0.4%, extension 1.00; box $32.16 to $32.40 over 5 sessions (2026-11-25 to 2026-12-02).
- research levels (record; no order is offered at them): trigger $32.43; limit $32.75; stop $32.16 (lowest low of the last 3 sessions, 1.80% under the limit); gap check above $32.84; sell-half $35.02; risk a share at the limit $0.59; the plan rule refused it, so no model size is stated.
- No ticket: Known cash-acquisition event: Baldwin announced an acquisition by affiliates of Sequence Holdings and the Dell Family Office for $32.50 per share in cash, expected at announcement to close in the first quarter of 2027. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket. (stage `event`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $32.20
- Event registry: known_event.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| HSHP | DT | 16.03 | 0.74 | 3 | 0.81 | 16.16 | 15.76 | 2.5 | outside the top 5 |
| DINO | DT | 91.35 | 0.63 | 5 | 0.87 | 93.41 | 87.88 | 6.3 | stop wider than 4% |
| DIN | TI65 | 37.04 | 0.59 | 5 | 0.50 | 37.70 | 36.21 | 4.1 | stop wider than 4% |
| PLSE | DT | 48.19 | 0.70 | 6 | 0.65 | 49.96 | 46.82 | 6.7 | stop wider than 4% |
| FSLY | DT | 17.68 | 0.71 | 4 | 0.65 | 18.34 | 16.55 | 10.8 | stop wider than 4% |
| EPC | DT | 28.74 | 0.75 | 3 | 1.01 | 29.32 | 27.88 | 5.2 | stop wider than 4% |
| TU | TI65 | 10.41 | 0.96 | 4 | 0.81 | 10.84 | 10.37 | 4.5 | failed compress |
| CSL | TI65 | 411.13 | 0.91 | 4 | 0.84 | 416.77 | 406.04 | 2.6 | failed compress |
| TMDX | TI65/MDT | 96.41 | 0.77 | 5 | 0.60 | 99.10 | 94.01 | 5.4 | failed compress |
| FBIN | TI65 | 49.32 | 0.86 | 4 | 0.82 | 50.77 | 48.52 | 4.6 | failed compress |

## 9. Open model plans (0)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.


## 10. Model record

- Scorecard: 25 plans in 60 sessions (2026-09-08 to 2026-12-02): 5 settled (2 wins, 3 losses, 0 even), 0 open, 3 pending, 1 uncertain, 12 not filled, 4 unmeasured; sum of R 0.43.
- Readable as a rate: **no** (needs 20 settled); win rate n/a, average R n/a, median R n/a. These are model plans walked on bars, not trades, and no edge is established.
- How it is counted: from bars alone, a model and not a brokerage record: a daily bar books a fill only at the next open at or over the trigger and at or under the limit; a day that reaches the trigger after the open is read again from that session's retained minute bars, which book a fill in the first 30 minutes at the trigger (or the crossing minute's open over it), none after it, and leave a crossing minute that cannot order the fill against the limit or the stop uncertain; without those minutes such a day, whether or not its low also reached the stop, and an open past the limit or under the skip line that could still have filled are uncertain, counted here and in no rate; a fill at the open whose day then reaches the stop is booked at exactly the stop; the published stop is one R on the whole position, every sale weighted by the whole shares it sold; with complete bars, settled by day 5
- The model record counts 25 tickets issued from 2026-10-08 through 2026-12-02: 20 distinct setups, and 5 tickets that issued a setup again on a later night.
- By ticket: 5 settled, 3 awaiting first session, 1 uncertain, 12 not filled, 4 missing or stale bars. By setup: 5 settled, 3 awaiting first session, 1 uncertain, 8 not filled, 3 missing or stale bars.
- Issued more than once: OGN anticipation 2 times (2026-10-27 to 2026-10-28); MFIC anticipation 4 times (2026-11-09 to 2026-11-13); UTZ anticipation 2 times (2026-11-10 to 2026-11-11). No ticket that was later issued again has a fill known, so re-issues raise the ticket counts and add nothing to the sum of R.
- The 5 settled tickets sum to +0.43R (2 wins, 3 losses, 0 breakeven). Below 20 settled tickets the record prints no rate.
- The tickets were sized against 3 model accounts: $10,000 at 0.5% risk (2 tickets, 1 settled, +0.41R, +$2.24 in model dollars); $2,000 at 0.5% risk (8 tickets, 1 settled, +3.02R, +$5.25 in model dollars); $30,000 at 0.5% risk (15 tickets, 3 settled, -3.00R, -$90.63 in model dollars).
- A sum of R is not a sum of dollars: R counts each ticket as one unit whatever its size. The settled tickets sum to +0.43R and to -$83.14 in model dollars.
- 3 settled tickets ended on a stop. As the model books them, a stop first reached inside a session at exactly the stop price, the sum is -3.00R (-$90.63). With the same exits at the stop day's close it is -4.66R (-$140.78): what holding to the close would have been, not a fill estimate. At the stop day's low, a worst-case bound, it is -5.78R (-$174.64).
- Under those readings the settled sum is +0.43R as booked, -1.23R at the closes and -2.35R at the lows.
- VIK 2026-11-04: the retained minute bars first reach the stop at 09:58 ET, in a minute that opened at $88.26 with a low of $88.09; at that low the ticket reads -1.03R.
- 2 settled tickets held 1 share and sold it whole at the half-sale step, because 1 share cannot be halved: SN +0.41R, EXEL +3.02R. Walked over the same bars at 2 shares: SN +0.22R, EXEL +2.62R. With those readings the settled sum is -0.16R.
- 1 ticket is uncertain: the bars cannot say whether it filled, and it is in no sum. MCS 2026-10-28 reads -0.91R if filled at its $28.75 limit and -0.88R if filled at its $28.47 trigger. These are bounds, not results.
- 3 counted tickets were withdrawn by a later run of their own session and stay in the record and in these counts: MG 2026-10-08, SN 2026-10-08 (settled, +0.41R), ZIM 2026-10-09.
- Model-record block (version 1): 25 tickets; settled 5, open 0, pending 3, uncertain 1, not_filled 12, unmeasured 4, unreadable 0, unscored 0; sum of R 0.43. Computed by the evening run from that run's fetched bars; its ticket count, bucket counts and sum of R are held to the record's scorecard, the rest is carried as computed.
- Model record, definitions: A ticket is one night's order for one stock. The scorecard counts every retained ticket once.
- Model record, definitions: A setup is a chain of tickets of one ticker and kind: a ticket continues the chain when it was issued within 5 sessions after the ticket before it and that one has no fill known (not filled, awaiting its first session, or without bars). A setup's bucket is its last ticket's.
- Model record, definitions: An era is the tickets sized against one model account (equity and risk percent).
- Model record, definitions: R is a settled ticket's model result over its risk at the model entry (the entry less the published stop, on the whole position), every sale weighted by the whole shares it sold. It counts each ticket as one unit whatever its size.
- Model record, definitions: Model dollars are a settled ticket's sale prices less its model entry, times the shares sold.
- Model record, limits: A model from bars alone, not a brokerage record: no fees, spread, slippage, tax or real execution is measured, and nothing here knows what anyone holds.
- Model record, limits: Minute bars are retained only for a first day the daily bar could not place, so a stop day usually has its daily bar alone and its range stays between that day's low and the stop.
- Model record, limits: A ticket's account is the publishing record's own, the previous brief's for the same evidence id, or the seed read off the publications in git; an account none of them gives is not guessed.
- Model-record tables: not printed here, to keep this file within its bound; brief.json carries every one.
- Pick ledger (picks.json): 25 picks over 20 distinct tickers; repeated: MFIC x4, OGN x2, UTZ x2; by kind anticipation 22, burst 3; by regime at the pick yellow 25; picks in the scorecard window 25 against 25 plans counted. A pick is one published model ticket; the same stock listed on several nights is several picks, and each counts as its own plan in the scorecard. Picks made under different archived accounts are sized differently; a pick carries its shares, not the account it was sized for.

| picked | ticker | kind | regime | shares | trigger | limit | stop |
|---|---|---|---|---|---|---|---|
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

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-11-25, 7 days before the measured session 2026-12-02. None of its 6 unresolved entries is past its review date (next due 2026-12-02). 1 of the 658 listed rows (643 bursts, 5 setting up, 10 also quiet) are in the registry: BWIN (setting up, known_event). A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 658 listed names, an earnings date was read for 27 and SEC filings for 31 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2026-12-17); PRTH (cash_acquisition, announced 2026-09-21, review due 2026-12-17); ARX (cash_acquisition, announced 2026-08-13, review due 2026-12-17); BWIN (cash_acquisition, announced 2026-09-14, review due 2026-12-17); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2026-12-02); CCC (cash_acquisition, announced 2026-10-15, review due 2026-12-17).
- Listed and in the registry: **BWIN** (setting up, `known_event`): Known cash-acquisition event: Baldwin announced an acquisition by affiliates of Sequence Holdings and the Dell Family Office for $32.50 per share in cash, expected at announcement to close in the first quarter of 2027. Deal pricing and a possible deal break are outside this momentum strategy; no new entry ticket. Source: Baldwin to be acquired by Sequence Holdings and Dell Family Office (2026-09-14) https://www.sec.gov/Archives/edgar/data/1781755/000095010326013874/dp253297_ex9901.htm.
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `checked`; 3 ticket rows; 627 of 658 listed names had nothing read (an earnings date read for 27, SEC filings for 31).
- Not checked by SpicyStock: company news and press releases, announced earnings dates, offerings and shelf takedowns, FDA and trial dates, halts outside the morning check, delisting notices beyond 8-K item 3.01 on the names checked, index changes, lockup expiries, ex-dividend dates.

## 12. Rules

- Rules digest `ac70d92ab04b`; without the universe membership identity `68b9425552cc` (membership identity `4a5d7588460b0e5d`): the record's digest nests the universe membership identity, so it moves on any night the selection's membership moves; `digest_without_membership` is the same digest with that identity removed, and moves only when an archived rule changes.
- pipeline: trade_grades ["A+", "A"], yellow_grades ["A+"], max_reads 12, reader_policy "accepted_required_v1", reader_refusal_fraction 0.25, reader_refusal_min 1, stale_tolerance_fraction 0.01, stale_sessions_max 5, min_coverage_fraction 0.5
- plan: entry_below_pct 2.0, entry_above_pct 4.0, skip_gap_pct 8.0, entry_window_minutes 30, assumed_slippage_pct 1.0, limit_rule "stop_constrained", sizing_basis "order_limit", max_stop_pct 4.0, ideal_stop_pct 2.0, stop_risk_multiplier 0.5, gain_ceiling_pct 15.0, extension_hazard_pct 20.0, hazard_multiplier 0.5, sell_half_pct 8.0, abnormal_day_pct 10.0, gap_exit_pct 20.0, sell_half_day 3, no_progress_day 3, trail_from_day 3, final_exit_day 5, allocation_policy "combined_stages_reserved_principal_v1"
- admission: version 1, policy "burst_route_or_dollar_expansion_v1"
- grading: reader_request_version 3
- record: scorecard_min_plans 20, scorecard_sessions 60

## 13. Bounds

- brief.json: 16 candidates in detail, 0 compact, 0 moved to the tail for size. Tickets and reviewed names are always detailed; of the rest, in the stated order, the largest multiple of 4 (or all) is detailed that keeps brief.json within 250000 bytes, and the others are compact rows; only if none can be detailed are compact rows cut, to the largest multiple of 10 that fits, the rest moving to the research tail.
- This file: 10 in detail, 6 compact rows, 0 compact rows left out, 0 research-tail names not named; reviewed names in their short form: no; model-record tables printed: no. Rule: tickets and reviewed names always in detail; then, to stay within 80000 bytes, the model-record tables are given up first, then the other names' detail (largest multiple of 2 that fits), then tail names (multiple of 50), then the reviewed names' check measurements and all but a cut reason of their reader sentences (the short form), then compact rows (multiple of 5); brief.json carries what this file leaves out.
- Research tail: 627 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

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
