# SpicyStock daily brief: measured Thu 31 Dec 2026, plans for Mon 4 Jan 2027

> This is SpicyStock's daily brief: one evening publication's model output, derived from that publication's record and its pick ledger, with the model-record block the same evening run computed from its own bars carried in (section 10), and from nothing else, for an outside analyst to read in place of the full record.
> Check that it is current before using it: `status` must be `derived`, and the freshness rule in section 2 (`service.freshness_rule`) is applied with your own clock.
> Only the rows in section 5 (`tickets`) are published model tickets. Every other row is research only: its levels are reference arithmetic and SpicyStock offers no order for it.
> SpicyStock places, cancels and observes no order and reads no brokerage account. The owner decides and places every order.

**Model gate YELLOW: size multiplier 0.5; 3 published model tickets for the applicable session.** The record's own cover sentence, written for its model tickets and not an instruction to the reader: "No new burst tickets. Reader review incomplete."

## 1. Identity and binding

- Measured session: 2026-12-31 (open); plans are for **2027-01-04**, entry window 2027-01-04T09:30:00-05:00 to 2027-01-04T10:00:00-05:00 (America/New_York), full session closes 2027-01-04T16:00:00-05:00.
- Published 2026-12-31T23:20:36.753011+00:00 (run 53054532661, evening); rules version `8513f08059cf`.
- Canonical record `data.json`: 6,002,277 bytes, SHA-256 `694f9484d5157114b140ae4e1eb4c7dad156df45a438a13aeff5a8d9f3954f5b`.
- `picks.json`: 64,241 bytes, SHA-256 `cff0b9e1ccf5f41927caf08d680ddc9376cf162bdf5e21830b04a7c127ceb9e9`.
- This file renders `brief.json` (196,465 bytes, SHA-256 `52fc1b27645ecddb5800199c3fd6d103d1f4de506b8276b90bf62a0e4f490665`).
- Page https://spicychicken59.github.io/SpicyStock/ · record https://spicychicken59.github.io/SpicyStock/data.json · brief https://spicychicken59.github.io/SpicyStock/brief.json and https://spicychicken59.github.io/SpicyStock/brief.md · run log https://github.com/spicyChicken59/SpicyStock/actions/runs/53054532661.

## 2. Service state

- Run status: **ok**; problems: none; mail delivered.
- Delivery: Published 6:20 PM ET on Thu 31 Dec, 125.6 minutes after the measured session's completion (4:15 PM ET); after the primary slot (6:16 PM ET) and before the retry slot (8:16 PM ET); before the next session's open (Mon 4 Jan, 9:30 AM ET). (slot `after_primary`, 125.6 minutes after completion).
- Next publication (`service.expected`): the next session is 2027-01-04; it completes at 2027-01-04T16:15:00-05:00; primary slot 2027-01-04T18:16:00-05:00; retry slot 2027-01-04T20:16:00-05:00; recovery limit 2027-01-05T09:30:00-05:00.
- Freshness rule (states: `newest`, `not_due`, `pending`, `late`, `missing`):
  - Freshness is the reader's own computation: this file carries no clock. Compare your own clock, as an instant with its UTC offset, with the instants in `service.expected`, in this order, and stop at the first that holds.
  - 1. Before `completion_at`: `newest`. The next session has not completed, so no record of a later session can exist yet. The same session can still be published again, and a later run can withdraw a ticket: before acting on a ticket, fetch the file again and compare `identity.canonical.sha256` with the copy the plan was built on.
  - 2. Before `primary_slot_at`: `not_due`. The next session has completed and its evening run is not yet due.
  - 3. Before `retry_slot_at`: `pending`. The first scheduled slot has passed and the retry slot has not.
  - 4. Before `recovery_until`: `late`. Both scheduled slots have passed; a delayed run can still publish the next session until that instant.
  - 5. Otherwise: `missing`. The service does not publish a session after the session that follows it has opened. If this is still the newest file the site serves, the next session was not published and every ticket in this file is expired.
  - From step 2 on, fetch the file again before relying on it: a newer one may exist. A field that is null has its reason in `service.expected.unknown`; without the instant a step needs, freshness is unknown and the file is research only.
  - Freshness is not permission. A ticket applies only from `identity.entry_window.opens_at` to its `cutoff_at`; after the cutoff it is over, whatever state this rule gives.
- Morning check: plans are for 2027-01-04; entry window 2027-01-04T09:30:00-05:00 to 2027-01-04T10:00:00-05:00; the morning collection starts at 2027-01-04T09:00:00-05:00. Receipt https://spicychicken59.github.io/SpicyStock/morning.json: A morning receipt belongs to this publication only when its `publication.data_sha256` equals `identity.canonical.sha256`. One generated before `window_opens_at` carries no quote from inside the entry window. The receipt is not part of this file: it lands the next morning, if a morning check runs.
- Inputs: Alpaca `sip`, split-adjusted 1Day bars, read by the run that began 2026-12-31T23:20:36.753011+00:00; 4,708 of 4,724 intended stocks ready (acceptance `degraded`); 3,479 measured, 16 stale.
- Stale tolerance: `tolerated` (16 stale against a limit of 47). Stale: ACCL, ANGH, BEBE, CNEY, CUB, ELLO, GDEV, IOR, KMRK, LUD, MEGL, MGN, NCEW, RDIB, TANH, TLIH.
- Seed: None of the 16 stale stocks is on the seed alone; each is in the directory this run selected from.
- Follow-up: The 2026-12-30 publication's 16 stocks without a 2026-12-30 bar, read again from this run's split-adjusted fetch: 16 now carry a 2026-12-30 bar (16 with zero volume); 13 would not have been listed; 3 fall under the $3 session-close policy. A late bar is the bar the provider served at this run's check; it never becomes a signal, plan or ticket.
- Minute bars: No plan's first day needed its minute bars tonight; minute bars are retained for 9 plans' first days.
- What the inputs do not establish: Why a stale stock had no session bar is not established; its session inputs are unknown, not a measured non-match, until a later run reads the session again. These bars are the provider's as read by the run that began at 2026-12-31T23:20:36.753011+00:00; a session's volume can be revised afterwards, and this file does not measure by how much. One price source: nothing cross-checks a close, a volume or a split. Bars are adjusted as `service.inputs.basis.adjustment` says and for nothing else. The universe is the selection named in `service.universe`, as fetched; it does not establish which stocks were listed during the session, and the record does not name the stocks that entered or left since the previous publication.
- Chart reader (claude-sonnet-4-6): 3 of 3 reads accepted, verdict `complete`. Chart reader cost: 3 calls for 3 names, 3 replies; 25,900 input tokens (13,720 uncached, 4,060 written to the cache, 8,120 read from it) and 1,407 output tokens, under claude-sonnet-4-6. Token counts as the API reported them; the record carries no price.
- Review selection (`account_feasible_first_research_v2`): 1 feasible, 3 requested of 12; selected: BWXT (opportunity), APEI (research_ranked), HUN (research_rotating).
- Admission: 117 reaction candidates, 41 admitted to the trade band and the chart reads (37 by the 4% scan, 4 by the dollar scan on a range-expansion, higher-volume day); 76 came through the dollar scan alone without one and are research only. Of the 31 mechanical A-band names without a veto, 7 are admitted and 24 are not. Admission is read off the recorded discovery route and the checklist's own range-expansion and volume checks; it is never a grade, and the chart reader never sees a name it stops.
- Earnings and 8-K items (status `checked`): Earnings, estimated from SEC results filings for 3 tickets: 1 already reported this quarter; 1 estimated outside it; 1 not established. An estimate warns and never withholds a ticket. SEC current reports (8-K) in the 14 days before the signal or since: 1 with a material item; 1 with none; 1 foreign (6-K, no items); a material item names a kind of event and withholds nothing.
- Candidate checks (flags only) for 22 of 22 names: 3 tickets, 2 listed setups, 3 reviewed bursts, 4 discovery-admitted A+/A bursts, 10 also-quiet coils. SEC merger, tender or deal filings flagged for 1 (CPRT); a material 8-K item for 1 (CPRT); earnings reported after the signal, estimated in or near the hold window, or overdue for 1 (OLN); the iex bar differs past the cross-check tolerance (a flag, no block) for 20 (CMCSA, IBN, CPRT and 17 more). Unknown, and unknown is never clear: the earnings date of 1. A flag is for a reader: it changes no plan, ticket or order, and only the manual event registry withholds a ticket.
- Candidate funnel under a YELLOW market: 117 reaction candidates discovered, 1 potentially usable (mechanical grade in the admitted band, no veto, discovery admitted), 0 reaction tickets. Reaction candidates stopped at: 116 mechanical grade below the regime's admitted band, 1 review lowered the grade below the admitted band. Anticipation: 797 momentum names, 332 quiet, 183 passing the coil checks, 5 listed, 3 tickets. Listed setups stopped at: 2 ticket withheld: stop rule at the limit. A stage is where the record's own gates stopped a name; it is not a judgement of the setup and establishes no entry.
- Closest miss: BWXT came closest at B 10.0.

## 3. Market regime

- Verdict **YELLOW** for 2026-12-31: size multiplier 0.50; grades the regime admits to a ticket: A+. The light is SpicyStock's gate for its own model tickets: an input to weigh, not an instruction to the reader.
- Recorded reason: 10-session ratio 1.85 (1248 up, 674 down) < 2.0: not an ideal time for swing longs
- Recorded reason: up 50% in a month: 16 > the scaled hot mark of 10.7 (20 of 6,500): high bullishness, a pullback is likely
- Counts over 3,479 measured stocks (4,724 intended, 4,708 with a session bar, 1,229 under the $3.00 session close floor): up 4% 37, down 4% 65; up/down 25% in a quarter 699/864; up/down 25% in a month 61/93; up/down 50% in a month 16/11; up/down 13% in 34 days 866/1,274; 32.2% above the 40-day average.
- Ratios: 5-session 0.73 (257 up, 353 down, unrounded 0.728); 10-session 1.85 (1,248 up, 674 down, unrounded 1.8516). The rules compare the rounded number.

All five regime rules, in the order they are asked (universe 3,479 against a reference of 6,500). Count thresholds are the reference count times the stocks measured over the reference universe; that scaling is this project's own. Ratio thresholds are not scaled.

| rule | tier | measured | comparison | threshold tonight | reference | fired | decides | masked |
|---|---|---|---|---|---|---|---|---|
| down4_alarm | red | down4 65 | at or over | 374.7 | 700 of 6,500 | no | no | no |
| ratio_10d_red | red | ratio_10d 1.85 | under | 1 | 1, not scaled | no | no | no |
| ratio_5d_red | red | ratio_5d 0.73 | under, with more names down 4% than up 4% today | 0.5 | 0.5, not scaled | no | no | no |
| ratio_10d_yellow | yellow | ratio_10d 1.85 | under | 2 | 2, not scaled | yes | yes | no |
| up50_month_hot | yellow | up50_month 16 | over | 10.7 | 20 of 6,500 | yes | yes | no |

- GREEN needs all five rules quiet: fewer than 374.7 names down 4% today (it is 65); a 10-session ratio at or over 2 (it is 1.85: 1,248 up against 674 down); no 5-session ratio under 0.5 with more names down 4% than up 4% today (it is 0.73, with 65 down against 37 up); and no more than 10.7 names up 50% in a month (it is 16).
- Yellow by rounding (more ten-session breakdowns than breakouts while the rounded ratio is not under the red line): no. Near a line: no (the 10-session ratio is 0.85 from the red line and -0.15 from the yellow line; band 0.06, the band is this project's own label bound, the largest later re-reading of a published ratio seen through 17 November 2026; it is not a rule and gates nothing).

Breadth history (the newest 10 sessions of the record's own breadth history, each read again tonight over tonight's stocks: an earlier session's counts can differ from what its own night published): 2026-12-17 461/23 r10 0.92; 2026-12-18 314/104 r10 1.08; 2026-12-21 73/40 r10 1.27; 2026-12-22 54/110 r10 1.25; 2026-12-23 89/44 r10 1.15; 2026-12-24 38/4 r10 1.70; 2026-12-28 51/93 r10 1.82; 2026-12-29 71/60 r10 1.99; 2026-12-30 60/131 r10 2.11; 2026-12-31 37/65 r10 1.85.

## 4. Model account

- Model account (the model's configured sizing assumptions; not a brokerage balance): equity $30,000.00, risk 0.50% a trade, position cap 25.00%, 4 slots.
- Model allocation: next-session tickets would commit $3,887.92 of the configured $30,000.00; 3 of 4 slots.
- Cut: GDYN (anticipation, withheld): ticket withheld: at the $16.18 limit, the highest fill the ticket permits, the stop $15.42 is 4.7% away, past his 4% line; the setup stands, the ticket does not
- Cut: CASY (anticipation, withheld): ticket withheld: at the $800.19 limit, the highest fill the ticket permits, the stop $762.23 is 4.74% away, past his 4% line; the setup stands, the ticket does not

## 5. Published model tickets (3)

Every ticket here is a MODEL ticket sized for the model account in section 4; SpicyStock places no order. Order kind `buy_stop_limit_oto`: a day buy stop-limit whose fill triggers a good-til-cancelled sell stop (one-triggers-the-other). The record's action word is a legacy word for an eligible ticket and never means a market-on-open order: the order is `order_as_written`. Where the buy stop is `equal` the last close, a broker takes a buy stop only above the current price, so the order can be entered as written only while the stock trades under its last close. Price states are the words of the morning receipt's rows[].price_checks: where a price sits against the ticket's lines, never an entry or a cancellation instruction. The dated lines are the model's own schedule.

### CMCSA · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 39 CMCSA stop-limit: stop $27.71 limit $27.99, day · OTO sell 39 CMCSA stop-loss $27.05 GTC`
- levels (record): trigger $27.71; limit $27.99; stop $27.05 (lowest low of the last 3 sessions, 3.36% under the limit); gap check above $27.83; sell-half $29.93; risk a share at the limit $0.94; model size 39 shares, $1,091.61 cost, $36.66 risk (multiplier 0.25); at full size 79 shares, $2,211.21.
- Order entry: kind `buy_stop_limit_oto`; 39 shares; last close $27.28; the buy stop is `above` the last close; an open over $27.83 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $27.28 (over $27.83) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $27.05; `below_entry_floor` over $27.05 to under $27.71; `within_published_band` from $27.71 through $27.99; `above_limit` over $27.99.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $27.28
- Sizing: sized at the $27.99 limit, the highest fill the ticket permits: 39 shares put $36.66 between that fill and the $27.05 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $27.05), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $27.99 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $27.99 later in the day: cancel it rather than let it.
- Term: The sell stop at $27.05 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2027-01-04): buy only if it trades through $27.71 (limit $27.99) in the first 30 minutes; the sell stop at $27.05 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2027-01-04): if same or next day, the price reaches $29.93 (+8% from $27.71): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2027-01-04): at the close of day 1: the stop rises to the entry day's low if that is above $27.05.
- Day 2 (2027-01-05): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2027-01-06): at the day 3 close: sell at least half at the close. If day 3 closes at or below $27.71: exit: no follow-through.
- Day 4 (2027-01-07): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2027-01-08): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: The next earnings report is estimated about Thu 28 Jan (±7 days), from last year's results filing of 29 Jan 2026, accepted before that day's open: outside this ticket's hold window Mon 4 Jan–Fri 8 Jan (an inference, not clearance).
- SEC current reports: Recent SEC current reports: none (8-K) filed in the 14 days before the signal or since. SEC filings are not news coverage.

### IBN · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 44 IBN stop-limit: stop $37.24 limit $37.61, day · OTO sell 44 IBN stop-loss $36.77 GTC`
- levels (record): trigger $37.24; limit $37.61; stop $36.77 (lowest low of the last 3 sessions, 2.23% under the limit); gap check above $37.69; sell-half $40.22; risk a share at the limit $0.84; model size 44 shares, $1,654.84 cost, $36.96 risk (multiplier 0.25); at full size 89 shares, $3,347.29.
- Order entry: kind `buy_stop_limit_oto`; 44 shares; last close $36.95; the buy stop is `above` the last close; an open over $37.69 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $36.95 (over $37.69) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $36.77; `below_entry_floor` over $36.77 to under $37.24; `within_published_band` from $37.24 through $37.61; `above_limit` over $37.61.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $36.95
- Sizing: sized at the $37.61 limit, the highest fill the ticket permits: 44 shares put $36.96 between that fill and the $36.77 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $36.77), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $37.61 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $37.61 later in the day: cancel it rather than let it.
- Term: The sell stop at $36.77 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2027-01-04): buy only if it trades through $37.24 (limit $37.61) in the first 30 minutes; the sell stop at $36.77 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2027-01-04): if same or next day, the price reaches $40.22 (+8% from $37.24): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2027-01-04): at the close of day 1: the stop rises to the entry day's low if that is above $36.77.
- Day 2 (2027-01-05): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2027-01-06): at the day 3 close: sell at least half at the close. If day 3 closes at or below $37.24: exit: no follow-through.
- Day 4 (2027-01-07): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2027-01-08): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: Earnings date not established: a foreign issuer files its results on forms that carry no results item. Check the company's announcement before entry.
- SEC current reports: Recent SEC current reports: a foreign issuer's reports (6-K) carry no item codes, so none was read. SEC filings are not news coverage.

### CPRT · anticipation · watch · TICKET

- Order as the record wrote it: `Buy 33 CPRT stop-limit: stop $34.25 limit $34.59, day · OTO sell 33 CPRT stop-loss $33.46 GTC`
- levels (record): trigger $34.25; limit $34.59; stop $33.46 (lowest low of the last 3 sessions, 3.27% under the limit); gap check above $34.61; sell-half $36.99; risk a share at the limit $1.13; model size 33 shares, $1,141.47 cost, $37.29 risk (multiplier 0.25); at full size 66 shares, $2,282.94.
- Order entry: kind `buy_stop_limit_oto`; 33 shares; last close $33.93; the buy stop is `above` the last close; an open over $34.61 is gapped and the plan asks for a catalyst check before buying; record action word `place_buy_stop` (legacy).
- The record's gap rule: "an open more than 2% above $33.93 (over $34.61) is gapped: catalyst check before buying"
- Price states: `below_stop` at or under $33.46; `below_entry_floor` over $33.46 to under $34.25; `within_published_band` from $34.25 through $34.59; `above_limit` over $34.59.
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $33.93
- Sizing: sized at the $34.59 limit, the highest fill the ticket permits: 33 shares put $37.29 between that fill and the $33.46 stop, planned price-to-stop risk, not a maximum loss
- Resize: if your fill differs, shares = $37.50 / (fill - $33.46), and no more than $7,500.00 of stock
- Term: A day order rests until the close unless you cancel it. The plan's entry is the first 30 minutes: if it has not filled by then, cancel it yourself; SpicyStock places and cancels nothing.
- Term: An open above the $34.59 limit does not fill at the open, but the resting order stays live and can fill on a pullback under $34.59 later in the day: cancel it rather than let it.
- Term: The sell stop at $33.46 is attached the moment the buy fills (OTO), as a stop-market order; nothing is protected before the fill.
- Day 1 (2027-01-04): buy only if it trades through $34.25 (limit $34.59) in the first 30 minutes; the sell stop at $33.46 is live from the fill; cancel the day order yourself if it has not filled by the end of the first 30 minutes.
- Day 1 (2027-01-04): if same or next day, the price reaches $36.99 (+8% from $34.25): sell half and move the stop to 25-50 cents under that day's high.
- Day 1 (2027-01-04): at the close of day 1: the stop rises to the entry day's low if that is above $33.46.
- Day 2 (2027-01-05): if day 2 is green: do not move the stop to break-even before day 5 just because it is green.
- Day 3 (2027-01-06): at the day 3 close: sell at least half at the close. If day 3 closes at or below $34.25: exit: no follow-through.
- Day 4 (2027-01-07): raise the stop to each day's low (it never moves down); sell the rest into strength.
- Day 5 (2027-01-08): at the day 5 close: exit the remainder into strength.
- Event registry: not_in_registry.
- Earnings: This quarter's results were filed 1 Dec 2026; the next earnings report is not estimated inside this ticket's hold window Mon 4 Jan–Fri 8 Jan (an inference from filing history, not clearance).
- SEC current reports: Recent SEC current report: 8-K item 1.01 (Entry into a Material Definitive Agreement) filed 18 Dec 2026, accepted Fri 18 Dec 5:29 PM ET, before the signal session's close. An item names a kind of event, not what the filing says: read it before entry. A warning and not a refusal; only the manual event registry withholds a ticket. Other items filed in the 14 days before the signal or since: 2.03 (Creation of a Direct Financial Obligation or an Obligation under an Off-Balance Sheet Arrangement of a Registrant), 7.01 (Regulation FD Disclosure), 9.01 (Financial Statements and Exhibits).

## 6. Admitted trade-band candidates (7 of 31 in the band; 117 discovered)

Definition: reaction candidates whose mechanical grade is in the trade band (A+, A), with no quality veto, that the discovery admission admits; plus any other name with a published ticket or a selected chart review. Order: published tickets, then names selected for a chart review, then the rest; each in the record's rank order (grade, score descending, ticker). Model status: a row is `TICKET` only when the record published a model ticket for it (its order is in `tickets`); every other row is `RESEARCH ONLY: no SpicyStock ticket`. Later gates: the gates after the market gate, re-derived from the row's recorded fields so a RED night does not hide them; passing them is not a ticket: the stop rule, the event registry, sizing and the slot allocation follow, and the market gate stands.

Checklist, the same thresholds for every name. **2** not up two days in a row: up_run <= 1, counting days above +1.0%; veto at 3+ up closes of any size (weight 1.5). **L** linearity of the prior leg: ER >= 0.4 or R2 >= 0.55 (both for A+); failing is a veto (weight 2.0). **Y** young trend: first or second breakout: prior breakouts since the move started <= 1 (0 for A+) (weight 1.5). **N** narrow or negative day before: prior day negative or range < 2.0% (A+: negative and under its 20-session median range) (weight 1.5). **C** consolidation quality: base 3-20 sessions, breakdowns <= 1, giveback <= 0.34, tightness <= 1.0 (A+: 0 breakdowns, 0 bursts inside, giveback <= 0.25, tightness <= 0.7, base volume under the leg's and the 50-session average) (weight 2.0). **H** close near the high: close_pos >= 0.8 and close > open (A+ >= 0.9; partial from 0.7) (weight 1.5). **RE** range expansion: today's range over the largest of the prior 5 >= 1.0 (A+: also over the prior 10) (recorded, no weight). **VOL** higher volume: volume > prior session (A+: rank <= 3 of the last 60); a base over 21 sessions also needs >= 1.5x the 50-session average (recorded, no weight).
Check marks: letter then + (pass at the A+ level), nothing (pass), ~ (partial), x (fail), ? (not measured).

Hold days for a plan entered on the applicable session: day 1 = 2027-01-04, day 2 = 2027-01-05, day 3 = 2027-01-06, day 4 = 2027-01-07, day 5 = 2027-01-08. The model's exit rules (source B Bonde, P this project, T a third party's test): [B] when same or next day, the price reaches the sell-half level (+8% from the planned entry): sell half and move the stop to 25-50 cents under that day's high. [B] when any single day closes at or above the abnormal-close level (+10%): take at least partial profit and move the stop up to protect the rest. [B] when it opens at or above the gap-exit level (+20%) after entry: sell at the open (or pre-market). [B] when the close of day 1: the stop rises to the entry day's low if that is above the stop. [B] when day 3 close: sell at least half at the close. [B] when day 3 closes at or below the planned entry: exit: no follow-through. [P] when from the close of day 3: raise the stop to each day's low (it never moves down). [B] when day 5 close: exit the remainder into strength. [B] when the protective stop at the stop is a stop-market order, live intraday from the moment the buy fills: if it is somehow not filled, exit on any close below it. [T] when day 2 is green: do not move the stop to break-even before day 5 just because it is green (theStrat Lab EP9M backtest: the win rate collapses from 29.8% to 7.25%; delaying to day 5 restores it); the +8% raise above is a different rule.

Page for any ticker here: https://spicychicken59.github.io/SpicyStock/#/explore/bursts/<TICKER> (setting-up names: the same with `setting-up` in place of `bursts`). Near-volume band: 10 of the discovered bursts have a volume within 0.05 of the previous session's (the burst's volume is within this fraction of the previous session's, so its higher-volume check can flip on the provider's later corrections; the bound is this project's own label, not a rule).

### 6a. In detail (7 of 7 listed: every ticket and reviewed name, then the first 4 others)

### BWXT · BWX Technologies Inc. Common Stock · rank 29 · A+ 10.00, final B · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $137.60 (0.50% from $136.92), open $136.18, high $137.64, low $134.00; volume 782,972 (1.16x the prior session, 0.64x its 50-session average), dollar volume $107.7M; 2.9% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-1.62 · **L+** er=0.49 r2=0.78 leg_sessions=24 leg_gain_pct=30 · **Y** breakouts_in_move=1 sessions_since_move_start=27 gain_since_move_start_pct=26.8 · **N+** prior_day_pct=-1.62 prior_range_pct=2.6 negative=yes narrow=no median_range_pct=2.7 · **C+** base_sessions=3 breakdowns=0 bursts_in_base=0 giveback=0.17 tightness=0.54 base_volume_vs_leg=0.48 base_volume_vs_avg=0.46 · **H+** close_pos=0.99 close_above_open=yes · **RE** vs_prior_5=1 vs_prior_10=0.76 bar_range_pct=2.6 · **VOL** volume_vs_prior=1.16 volume_vs_avg50=0.64 volume_rank_60=50 cv_required=no. Base 2026-12-28 to 2026-12-30, $136.18 to $142.00; extension: close 2.9% vs its 20-SMA, 8.6% over 20 sessions; prior breakouts worked 1 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, B 6.5 (opportunity).
  - Reader's reason (commentary): The chart shows BWXT in a clear downtrend from September through late October, recovering from roughly $110 to $140 — the prior leg is real and measured as linear. However, the signal bar itself is a 0.5% close-to-close gain on below-average volume (volume_vs_avg50=0.64, volume_rank_60=50th percentile), and the chart shows the price is now pressing into a dense zone of prior trading from September–October between roughly $135–$145 where heavy red volume bars are visible, creating meaningful overhead supply. The three-bar base is tight and orderly, but the combination of a weak signal day and substantial overhead supply from the prior downtrend reduces conviction.
  - Reader's main risk (commentary): Dense overhead supply from the September–October distribution zone sits directly above the current price, and the signal day's volume is well below the 50-session average.
  - Reader's entry note (not the ticket): Skip if the open gaps below the prior session's close (~136.92) or if the first 30 minutes show no buying interest above the base high of 142.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $137.74; limit $139.58; stop $134.00 (burst_low, 4.00% under the limit); day-2 line $143.10; skip if it opens under $134.85; sell-half $150.10; risk a share at the limit $5.58; model size 6 shares, $837.48 cost, $33.48 risk (multiplier 0.25); at full size 13 shares, $1,814.54.
- No ticket: review lowered the grade below the admitted band (stage `review_downgraded`).

### APEI · American Public Education Inc. Common Stock · rank 30 · A 8.00, final B · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $48.59 (3.60% from $46.90), open $46.87, high $48.74, low $46.12; volume 306,113 (1.54x the prior session, 1.18x its 50-session average), dollar volume $14.9M; 6.1% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-2.72 · **L** er=0.38 r2=0.9 leg_sessions=36 leg_gain_pct=29.3 · **Y+** breakouts_in_move=0 sessions_since_move_start=37 gain_since_move_start_pct=30.3 · **N** prior_day_pct=-2.72 prior_range_pct=4.3 negative=yes narrow=no median_range_pct=3.7 · **Cx** base_sessions=1 breakdowns=0 bursts_in_base=0 giveback=0.14 tightness=0.96 base_volume_vs_leg=0.69 base_volume_vs_avg=0.76 · **H+** close_pos=0.94 close_above_open=yes · **RE** vs_prior_5=1.26 vs_prior_10=0.68 bar_range_pct=5.4 · **VOL** volume_vs_prior=1.54 volume_vs_avg50=1.18 volume_rank_60=14 cv_required=no. Base 2026-12-30 to 2026-12-30, $46.67 to $48.39; extension: close 6.1% vs its 20-SMA, 12.8% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, B 6.5 (research_ranked); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The single most decisive flaw is the recorded C FAIL: the base is only 1 session long, which is outside Bonde's required 3–20 session consolidation window, so there is no real consolidation to burst from. The signal bar itself is clean — closed at 94% of its range, above the open, with decent volume — but a one-bar 'base' means the setup lacks the quiet, orderly compression that gives the burst its edge. The prior leg is long (36 sessions, 29% gain) and the trend is young, but without a proper base the setup is structurally incomplete.
  - Reader's main risk (commentary): A one-session base provides no genuine consolidation; the burst is simply a recovery from the prior day's -2.7% decline rather than an expansion out of compression.
  - Reader's entry note (not the ticket): Skip if the open gaps more than 1% above the signal close or if the first 30 minutes show a fade back below the prior day's close (~46.90).
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $48.64; limit $49.40; stop $47.43 (half_range, 3.99% under the limit); day-2 line $50.53; skip if it opens under $47.62; sell-half $53.01; risk a share at the limit $1.97; model size 19 shares, $938.60 cost, $37.43 risk (multiplier 0.25); at full size 38 shares, $1,877.20.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### HUN · Huntsman Corporation Common Stock · rank 76 · A 8.00, final skip · reviewed · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $8.09 (6.59% from $7.59), open $7.70, high $8.12, low $7.66; volume 9,131,405 (1.45x the prior session, 2.99x its 50-session average), dollar volume $73.9M; -0.7% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-7.55 · **L+** er=0.45 r2=0.88 leg_sessions=19 leg_gain_pct=21.3 · **Y** breakouts_in_move=1 sessions_since_move_start=10 gain_since_move_start_pct=12 · **N** prior_day_pct=-7.55 prior_range_pct=8.3 negative=yes narrow=no median_range_pct=4 · **Cx** base_sessions=37 breakdowns=5 bursts_in_base=3 giveback=1.42 tightness=1.2 base_volume_vs_leg=0.9 base_volume_vs_avg=0.93 · **H+** close_pos=0.93 close_above_open=yes · **REx** vs_prior_5=0.69 vs_prior_10=0.69 bar_range_pct=5.7 · **VOL+** volume_vs_prior=1.45 volume_vs_avg50=2.99 volume_rank_60=1 cv_required=yes. Base 2026-11-06 to 2026-12-30, $7.08 to $10.18; extension: close -0.7% vs its 20-SMA, -11.3% over 20 sessions; prior breakouts worked 2 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: accepted, skip 4.5 (research_rotating); selection blockers: grade_not_admitted.
  - Reader's reason (commentary): The consolidation box spans 37 sessions with 5 four-percent breakdowns, 3 bursts inside the base, a giveback of 1.42x the prior leg, and tightness of 1.2 — every C metric fails badly, and the chart confirms it: the shaded region is a visible downtrend from ~10 to ~7.50 with wide, overlapping red bars and repeated undercuts, not a quiet consolidation. The burst bar's range is only 69% of the prior 5-bar maximum (RE FAIL), meaning the expansion is not genuine relative to recent volatility. Together these two hard FAILs make the plan wrong: there is no orderly base to burst from.
  - Reader's main risk (commentary): The 'base' is a declining channel with repeated breakdowns; any follow-through is likely to be absorbed by overhead supply from the entire consolidation range above.
  - Reader's entry note (not the ticket): Skip if the open is below the burst close of 8.09 or if the first 30 minutes show any reversal back toward the prior day's range.
- Later gates: GREEN band fail, YELLOW band fail, veto pass, admission pass, reader `accepted`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $8.11; limit $8.21; stop $7.89 (half_range, 3.90% under the limit); day-2 line $8.41; skip if it opens under $7.93; sell-half $8.82; risk a share at the limit $0.32; model size 117 shares, $960.57 cost, $37.44 risk (multiplier 0.25); at full size 234 shares, $1,921.14.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### BODI · The Beachbody Company Inc. Class A Common Stock · rank 7 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $3.75 (13.64% from $3.30), open $3.22, high $3.81, low $3.21; volume 261,331 (1.23x the prior session, 2.49x its 50-session average), dollar volume $1M; 70.1% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-4.35 · **L** er=0.45 r2=0.45 leg_sessions=11 leg_gain_pct=12.5 · **Y** breakouts_in_move=1 sessions_since_move_start=6 gain_since_move_start_pct=113.1 · **N** prior_day_pct=-4.35 prior_range_pct=23 negative=yes narrow=no median_range_pct=8.1 · **Cx** base_sessions=34 breakdowns=9 bursts_in_base=6 giveback=3.09 tightness=2.08 base_volume_vs_leg=7.44 base_volume_vs_avg=1.39 · **H+** close_pos=0.9 close_above_open=yes · **REx** vs_prior_5=0.45 vs_prior_10=0.45 bar_range_pct=16 · **VOL+** volume_vs_prior=1.23 volume_vs_avg50=2.49 volume_rank_60=3 cv_required=yes. Base 2026-11-11 to 2026-12-30, $1.73 to $5.10; extension: close 70.2% vs its 20-SMA, 66.7% over 20 sessions; price under $5: explosive, wider stops; prior breakouts worked 3 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $3.77; ticket withheld (no_room_above_the_trigger): no limit above the trigger keeps a structural stop inside the stop line; day-2 line $3.90; skip if it opens under $3.67.
- Plan rule refusal: ticket withheld: no limit above the $3.77 buy stop keeps a stop inside his 4% line — the burst day's low $3.21 caps the limit at $3.34, at or under that buy stop; the bar's midpoint $3.51 caps the limit at $3.65, at or under that buy stop; the setup stands, the ticket does not
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### DPZ · Domino's Pizza Inc Common Stock · rank 10 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $378.11 (-0.03% from $378.23), open $374.91, high $378.57, low $371.12; volume 320,297 (1.13x the prior session, 0.51x its 50-session average), dollar volume $121.1M; 2.7% over its 20-session average; route dollar (dollar_expansion).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-0.99 · **L+** er=0.41 r2=0.91 leg_sessions=53 leg_gain_pct=29.1 · **Y** breakouts_in_move=1 sessions_since_move_start=54 gain_since_move_start_pct=27.8 · **N+** prior_day_pct=-0.99 prior_range_pct=1.6 negative=yes narrow=yes median_range_pct=2.1 · **Cx** base_sessions=1 breakdowns=0 bursts_in_base=0 giveback=0.07 tightness=0.64 base_volume_vs_leg=0.42 base_volume_vs_avg=0.45 · **H+** close_pos=0.94 close_above_open=yes · **RE** vs_prior_5=1.05 vs_prior_10=0.56 bar_range_pct=2 · **VOL** volume_vs_prior=1.13 volume_vs_avg50=0.51 volume_rank_60=57 cv_required=no. Base 2026-12-30 to 2026-12-30, $377.30 to $384.27; extension: close 2.7% vs its 20-SMA, 7.6% over 20 sessions; prior breakouts worked 0 of 1 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $378.49; limit $386.58; stop $371.12 (burst_low, 4.00% under the limit); day-2 line $393.23; skip if it opens under $370.55; sell-half $412.44; risk a share at the limit $15.46; model size 2 shares, $773.16 cost, $30.92 risk (multiplier 0.25); at full size 4 shares, $1,546.32.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### KWY · Kingsway Corporation Common Stock · rank 23 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $7.26 (4.01% from $6.98), open $7.00, high $7.32, low $6.91; volume 217,796 (3.06x the prior session, 2.41x its 50-session average), dollar volume $1.6M; -7.0% over its 20-session average; route burst (burst_route); flags foreign.
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-5.16 · **L** er=0.29 r2=0.81 leg_sessions=29 leg_gain_pct=10.9 · **Y+** breakouts_in_move=0 sessions_since_move_start=1 gain_since_move_start_pct=4 · **N** prior_day_pct=-5.16 prior_range_pct=6.2 negative=yes narrow=no median_range_pct=4.8 · **Cx** base_sessions=38 breakdowns=5 bursts_in_base=3 giveback=2.47 tightness=1.62 base_volume_vs_leg=2.45 base_volume_vs_avg=1.16 · **H** close_pos=0.85 close_above_open=yes · **REx** vs_prior_5=0.9 vs_prior_10=0.53 bar_range_pct=5.6 · **VOL** volume_vs_prior=3.06 volume_vs_avg50=2.41 volume_rank_60=5 cv_required=yes. Base 2026-11-05 to 2026-12-30, $6.96 to $10.32; extension: close -7.0% vs its 20-SMA, -13.3% over 20 sessions; prior breakouts worked 1 of 3 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $7.28; limit $7.41; stop $7.12 (half_range, 3.91% under the limit); day-2 line $7.55; skip if it opens under $7.11; sell-half $7.92; risk a share at the limit $0.29; model size 129 shares, $955.89 cost, $37.41 risk (multiplier 0.25); at full size 258 shares, $1,911.78.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### OLN · Olin Corporation Common Stock · rank 27 · A 8.00 · candidate · RESEARCH ONLY: no SpicyStock ticket

- Bar: close $14.71 (5.98% from $13.88), open $14.04, high $14.80, low $14.04; volume 17,653,642 (2.57x the prior session, 4.62x its 50-session average), dollar volume $259.7M; -1.0% over its 20-session average; route burst (burst_route).
- Checks: **2+** up_run=0 up_closes=0 prior_day_pct=-7.22 · **L+** er=0.47 r2=0.84 leg_sessions=19 leg_gain_pct=22.8 · **Y+** breakouts_in_move=0 sessions_since_move_start=10 gain_since_move_start_pct=11.3 · **N** prior_day_pct=-7.22 prior_range_pct=7.5 negative=yes narrow=no median_range_pct=4 · **Cx** base_sessions=37 breakdowns=5 bursts_in_base=3 giveback=1.44 tightness=1.16 base_volume_vs_leg=0.83 base_volume_vs_avg=0.92 · **H** close_pos=0.88 close_above_open=yes · **REx** vs_prior_5=0.69 vs_prior_10=0.63 bar_range_pct=5.2 · **VOL+** volume_vs_prior=2.57 volume_vs_avg50=4.62 volume_rank_60=1 cv_required=yes. Base 2026-11-06 to 2026-12-30, $12.92 to $18.56; extension: close -1.0% vs its 20-SMA, -11.7% over 20 sessions; prior breakouts worked 3 of 4 (closed higher 3 sessions later, last 4 in 60 sessions).
- Chart reader: not_selected_budget; selection blockers: grade_not_admitted.
- Later gates: GREEN band pass, YELLOW band fail, veto pass, admission pass, reader `not_selected_budget`; all of them under GREEN no, under YELLOW no.
- research levels (derived; no order is offered at them): trigger $14.73; limit $15.02; stop $14.42 (half_range, 3.99% under the limit); day-2 line $15.30; skip if it opens under $14.42; sell-half $16.05; risk a share at the limit $0.60; model size 62 shares, $931.24 cost, $37.20 risk (multiplier 0.25); at full size 125 shares, $1,877.50.
- No ticket: mechanical grade below the regime's admitted band (stage `grade`).

### 6b. Compact rows (0 shown; 0 left out of this file; brief.json carries every one)

Every row here is RESEARCH ONLY (no SpicyStock ticket, no chart review). Research levels are derived from the recorded bar by the record's plan rules: `limit` is the highest fill the plan permits; stop basis L is the burst day's low, M the bar's midpoint; the day-2 line (too extended to enter) is the trigger plus the archived entry_above_pct and the skip-under line the trigger minus entry_below_pct (both exact in brief.json); `shares` is the model size under tonight's regime multiplier, then the same plan at full size; `refused` means the plan rule refused it; `*` after the volume ratio marks the near-volume band. 

## 7. Research tail (110 names)

Every other reaction candidate: RESEARCH ONLY, no SpicyStock ticket and no levels. Tickers in the record's rank order, grouped by the one reason; a ticker whose final grade differs from its mechanical grade shows both.

- not admitted: dollar_no_expansion (24): RMBS, SEPN, ADSK, AN, BANF, BG, DASH, DJCO, DXCM, DY, ETSY, FLUT, FSV, GCT, GDDY, HAS, INGR, IOSP, JXN, KWR, LAD, MCD, MNDY, PVH
- mechanical grade B, below the trade band (25): ANF, CLS, ESTA, FSLR, PODD, VSXY, WNW, APP, GH, CELC, CHRW, DMRC, FRPT, GORO, IRTC, JLL, LCU, LULU, MUSA, QDEL, RVTY, SPOT, TGTX, UNH, VRCA
- mechanical grade C, below the trade band (20): HBM, MELI, MMSI, WRLD, LFT, TARS, TYL, WING, RTB, STRA, ABG, ASM, EXP, GPI, KOD, MUX, NEGG, NXST, SCZM, TSLA
- quality veto: not_linear (22): PEN, AGX, CVU, BIO, CVSA, HCI, IOND, RMD, SAH, WEX, LOPE, DUOL, CPOP, FRMM, TECK, UHS, USGO, WCC, TGB, ETON, PED, PURR
- quality veto: up_days (4): ACN, CBOE, AOMC, WTF
- mechanical grade skip, below the trade band (14): ANDE, DAVE, ERO, FCX, IDCC, IE, JEM, SCCO, VTSI, ELRY, ARQQ, MDGL, SLS, DFSC
- quality veto: up_days, not_linear (1): SNOW

## 8. Setting up (anticipation): 5 listed, 10 also quiet

Of 797 momentum names, 332 quiet, 183 pass the coil checks. The record's own sentence over its list (the model's rule, not an instruction to the reader): "Buy only if it clears its trigger in the first 30 minutes on volume already above yesterday's pace; an open more than 2% above the close is gapped and needs a catalyst check before you buy."

### GDYN · Grid Dynamics Holdings Inc. Class A Common Stock · listed 1 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $15.67 (-0.63% today); setups DT, TI65, MDT; compress 0.51, tight days 5, quiet days 6, volume ratio 0.49, ADR 3.6%, extension 1.04; box $14.99 to $16.00 over 9 sessions (2026-12-18 to 2026-12-31).
- research levels (record; no order is offered at them): trigger $16.02; limit $16.18; stop $15.42 (lowest low of the last 3 sessions, 4.70% under the limit); gap check above $15.98; sell-half $17.30; risk a share at the limit $0.76; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $16.18 limit, the highest fill the ticket permits, the stop $15.42 is 4.7% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $15.67
- Event registry: not_in_registry.

### CMCSA · Comcast Corporation Class A Common Stock · listed 2 · TICKET (order and schedule in section 5)

- Measured: close $27.28 (-0.33% today); setups TI65; compress 0.48, tight days 6, quiet days 7, volume ratio 0.58, ADR 2.7%, extension 1.03; box $26.41 to $27.68 over 7 sessions (2026-12-22 to 2026-12-31).
- Its order, levels, event state and earnings warning are in section 5.

### IBN · ICICI Bank Limited Common Stock · listed 3 · TICKET (order and schedule in section 5)

- Measured: close $36.95 (0.11% today); setups TI65; compress 0.59, tight days 4, quiet days 7, volume ratio 0.63, ADR 1.5%, extension 1.00; box $36.27 to $37.20 over 10 sessions (2026-12-17 to 2026-12-31).
- Its order, levels, event state and earnings warning are in section 5.

### CPRT · Copart Inc. (DE) Common Stock · listed 4 · TICKET (order and schedule in section 5)

- Measured: close $33.93 (0.80% today); setups TI65; compress 0.43, tight days 6, quiet days 7, volume ratio 0.78, ADR 2.9%, extension 1.06; box $32.30 to $34.22 over 8 sessions (2026-12-21 to 2026-12-31).
- Its order, levels, event state and earnings warning are in section 5.

### CASY · Casey's General Stores Inc. Common Stock · listed 5 · RESEARCH ONLY: no SpicyStock ticket

- Measured: close $766.60 (-0.54% today); setups TI65; compress 0.68, tight days 5, quiet days 6, volume ratio 0.51, ADR 2.8%, extension 1.02; box $762.22 to $791.50 over 4 sessions (2026-12-28 to 2026-12-31).
- research levels (record; no order is offered at them): trigger $792.27; limit $800.19; stop $762.23 (lowest low of the last 3 sessions, 4.74% under the limit); gap check above $781.93; sell-half $855.65; risk a share at the limit $37.96; the plan rule refused it, so no model size is stated.
- No ticket: ticket withheld: at the $800.19 limit, the highest fill the ticket permits, the stop $762.23 is 4.74% away, past his 4% line; the setup stands, the ticket does not (stage `geometry`).
- Open-entry note (not the ticket): MOO/OPG at the open only for the top 2 names on the list, and only if it opens within +2% of $766.60
- Event registry: not_in_registry.

Also quiet (not listed; no plan; every row RESEARCH ONLY: no SpicyStock ticket):

| ticker | setups | close | compress | tight | vol ratio | trigger | stop | risk % | why not listed |
|---|---|---|---|---|---|---|---|---|---|
| THC | DT/TI65 | 304.44 | 0.44 | 6 | 0.50 | 313.12 | 301.00 | 4.0 | outside the top 5 |
| FOXA | TI65 | 73.55 | 0.44 | 4 | 0.57 | 74.68 | 73.35 | 1.8 | outside the top 5 |
| VZ | DT/TI65 | 51.16 | 0.43 | 7 | 0.49 | 51.73 | 50.69 | 2.1 | outside the top 5 |
| SIRI | TI65 | 33.10 | 0.48 | 6 | 0.51 | 33.87 | 32.75 | 3.4 | outside the top 5 |
| COKE | TI65 | 231.91 | 0.57 | 5 | 0.56 | 234.57 | 229.13 | 2.4 | outside the top 5 |
| EPAM | DT/TI65/MDT | 159.62 | 0.41 | 5 | 0.36 | 160.96 | 157.12 | 2.4 | outside the top 5 |
| MOH | DT/TI65 | 230.55 | 0.53 | 6 | 0.55 | 234.05 | 228.64 | 2.4 | outside the top 5 |
| VRSK | TI65 | 213.49 | 0.41 | 6 | 0.38 | 216.57 | 212.47 | 1.9 | outside the top 5 |
| GM | TI65 | 90.31 | 0.60 | 6 | 0.44 | 92.44 | 89.40 | 3.4 | outside the top 5 |
| CPAY | TI65 | 461.87 | 0.48 | 6 | 0.57 | 473.36 | 459.22 | 3.1 | outside the top 5 |

## 9. Open model plans (3)

Open MODEL plans walked on daily (and retained minute) bars; not holdings.

- **ARDT** (anticipation, picked 2026-12-30, yellow): status `not_filled`, day 1; trigger $18.55, limit $18.74, stop $18.00; 50 shares (50 remaining); last close $17.80 on 2026-12-31. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-31): never reached the $18.55 trigger (high $18.30): the day order expired. Nothing to hold."
- **BIP** (anticipation, picked 2026-12-30, yellow): status `not_filled`, day 1; trigger $51.87, limit $52.39, stop $50.73; 22 shares (22 remaining); last close $50.22 on 2026-12-31. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-31): never reached the $51.87 trigger (high $50.78): the day order expired. Nothing to hold."
- **PGNY** (anticipation, picked 2026-12-30, yellow): status `not_filled`, day 1; trigger $38.93, limit $39.32, stop $37.97; 27 shares (27 remaining); last close $38.43 on 2026-12-31. The record's own sentence for its model plan, not an instruction to the reader: "Day 1 (2026-12-31): never reached the $38.93 trigger (high $38.73): the day order expired. Nothing to hold."

## 10. Model record

- Scorecard: 49 plans in 60 sessions (2026-10-06 to 2026-12-31): 7 settled (3 wins, 4 losses, 0 even), 0 open, 3 pending, 1 uncertain, 32 not filled, 6 unmeasured; sum of R 0.48.
- Readable as a rate: **no** (needs 20 settled); win rate n/a, average R n/a, median R n/a. These are model plans walked on bars, not trades, and no edge is established.
- How it is counted: from bars alone, a model and not a brokerage record: a daily bar books a fill only at the next open at or over the trigger and at or under the limit; a day that reaches the trigger after the open is read again from that session's retained minute bars, which book a fill in the first 30 minutes at the trigger (or the crossing minute's open over it), none after it, and leave a crossing minute that cannot order the fill against the limit or the stop uncertain; without those minutes such a day, whether or not its low also reached the stop, and an open past the limit or under the skip line that could still have filled are uncertain, counted here and in no rate; a fill at the open whose day then reaches the stop is booked at exactly the stop; the published stop is one R on the whole position, every sale weighted by the whole shares it sold; with complete bars, settled by day 5
- The model record counts 49 tickets issued from 2026-10-08 through 2026-12-31: 41 distinct setups, and 8 tickets that issued a setup again on a later night.
- By ticket: 7 settled, 3 awaiting first session, 1 uncertain, 32 not filled, 6 missing or stale bars. By setup: 7 settled, 3 awaiting first session, 1 uncertain, 26 not filled, 4 missing or stale bars.
- Issued more than once: OGN anticipation 2 times (2026-10-27 to 2026-10-28); MFIC anticipation 4 times (2026-11-09 to 2026-11-13); UTZ anticipation 2 times (2026-11-10 to 2026-11-11); AWK anticipation 2 times (2026-12-08 to 2026-12-09); CART anticipation 2 times (2026-12-18 to 2026-12-21); STN anticipation 2 times (2026-12-21 to 2026-12-22). No ticket that was later issued again has a fill known, so re-issues raise the ticket counts and add nothing to the sum of R.
- The 7 settled tickets sum to +0.48R (3 wins, 4 losses, 0 breakeven). Below 20 settled tickets the record prints no rate.
- The tickets were sized against 3 model accounts: $10,000 at 0.5% risk (2 tickets, 1 settled, +0.41R, +$2.24 in model dollars); $2,000 at 0.5% risk (8 tickets, 1 settled, +3.02R, +$5.25 in model dollars); $30,000 at 0.5% risk (39 tickets, 5 settled, -2.95R, -$89.39 in model dollars).
- A sum of R is not a sum of dollars: R counts each ticket as one unit whatever its size. The settled tickets sum to +0.48R and to -$81.90 in model dollars.
- 5 settled tickets ended on a stop. As the model books them, a stop first reached inside a session at exactly the stop price, the sum is -2.95R (-$89.39). With the same exits at the stop day's close it is -4.98R (-$149.56): what holding to the close would have been, not a fill estimate. At the stop day's low, a worst-case bound, it is -6.45R (-$192.47).
- Under those readings the settled sum is +0.48R as booked, -1.55R at the closes and -3.02R at the lows.
- VIK 2026-11-04: the retained minute bars first reach the stop at 09:58 ET, in a minute that opened at $88.26 with a low of $88.09; at that low the ticket reads -1.03R.
- 2 settled tickets held 1 share and sold it whole at the half-sale step, because 1 share cannot be halved: SN +0.41R, EXEL +3.02R. Walked over the same bars at 2 shares: SN +0.22R, EXEL +2.62R. With those readings the settled sum is -0.11R.
- 1 ticket is uncertain: the bars cannot say whether it filled, and it is in no sum. MCS 2026-10-28 reads -0.91R if filled at its $28.75 limit and -0.88R if filled at its $28.47 trigger. These are bounds, not results.
- 3 counted tickets were withdrawn by a later run of their own session and stay in the record and in these counts: MG 2026-10-08, SN 2026-10-08 (settled, +0.41R), ZIM 2026-10-09.
- Model-record block (version 1): 49 tickets; settled 7, open 0, pending 3, uncertain 1, not_filled 32, unmeasured 6, unreadable 0, unscored 0; sum of R 0.48. Computed by the evening run from that run's fetched bars; its ticket count, bucket counts and sum of R are held to the record's scorecard, the rest is carried as computed.
- Model record, definitions: A ticket is one night's order for one stock. The scorecard counts every retained ticket once.
- Model record, definitions: A setup is a chain of tickets of one ticker and kind: a ticket continues the chain when it was issued within 5 sessions after the ticket before it and that one has no fill known (not filled, awaiting its first session, or without bars). A setup's bucket is its last ticket's.
- Model record, definitions: An era is the tickets sized against one model account (equity and risk percent).
- Model record, definitions: R is a settled ticket's model result over its risk at the model entry (the entry less the published stop, on the whole position), every sale weighted by the whole shares it sold. It counts each ticket as one unit whatever its size.
- Model record, definitions: Model dollars are a settled ticket's sale prices less its model entry, times the shares sold.
- Model record, limits: A model from bars alone, not a brokerage record: no fees, spread, slippage, tax or real execution is measured, and nothing here knows what anyone holds.
- Model record, limits: Minute bars are retained only for a first day the daily bar could not place, so a stop day usually has its daily bar alone and its range stays between that day's low and the stop.
- Model record, limits: A ticket's account is the publishing record's own, the previous brief's for the same evidence id, or the seed read off the publications in git; an account none of them gives is not guessed.

Model record, plans (30 of 49 rows, 12 of 34 columns; brief.json carries every one):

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

Model record, setups (30 of 41 rows; brief.json carries every one):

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
| -89.39 | 30000 | $30,000 at 0.5% risk | 39 | 5 | -2.95 | 0.5 | 2026-11-04 | 2026-12-31 | 32 | {"settled":5,"open":0,"pending":3,"uncertain":0,"not_filled":28,"unmeasured":3,… | 1 |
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
- Pick ledger (picks.json): 49 picks over 38 distinct tickers; repeated: MFIC x4, CART x3, AWK x2, OGN x2, PERI x2, STN x2, SYNA x2, UTZ x2; by kind anticipation 46, burst 3; by regime at the pick yellow 49; picks in the scorecard window 49 against 49 plans counted. A pick is one published model ticket; the same stock listed on several nights is several picks, and each counts as its own plan in the scorecard. Picks made under different archived accounts are sized differently; a pick carries its shares, not the account it was sized for.

| picked | ticker | kind | regime | shares | trigger | limit | stop |
|---|---|---|---|---|---|---|---|
| 2026-12-31 | IBN | anticipation | yellow | 44 | 37.24 | 37.61 | 36.77 |
| 2026-12-31 | CPRT | anticipation | yellow | 33 | 34.25 | 34.59 | 33.46 |
| 2026-12-31 | CMCSA | anticipation | yellow | 39 | 27.71 | 27.99 | 27.05 |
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

9 older picks left out (the newest 40 retained picks by pick date; picks.json carries every one).

## 11. Event registry and coverage

- Event registry (manual; known cash acquisitions only): 7 entries, last reviewed 2026-12-30, 1 days before the measured session 2026-12-31. None of its 6 unresolved entries is past its review date (next due 2027-01-06). None of the 132 listed rows (117 bursts, 5 setting up, 10 also quiet) is in the registry. A stock that is not in the registry has not been cleared: SpicyStock reads no company news; of the 132 listed names, an earnings date was read for 21 and SEC filings for 22 (the tickets', and the candidate checks' flags for up to 80 names; a check that could not read a name says unknown, never clear).
- Entries: MG (cash_acquisition, announced 2026-09-18, review due 2027-01-13); PRTH (cash_acquisition, announced 2026-09-21, review due 2027-01-14); ARX (cash_acquisition, announced 2026-08-13, review due 2027-01-06); BWIN (cash_acquisition, announced 2026-09-14, review due 2027-01-13); ACVA (cash_acquisition, announced 2026-09-10, review due 2026-11-25, ended 2026-10-16); ZIM (cash_acquisition, announced 2026-02-16, review due 2027-01-13); CCC (cash_acquisition, announced 2026-10-15, review due 2027-01-06).
- Status words: `known_event` = in the registry and blocked for a SpicyStock ticket; its manual review is current; `review_required` = in the registry and blocked for a SpicyStock ticket; its manual review is overdue; `not_in_registry` = not in the registry: NOT a clearance, nothing was checked.
- Earnings and 8-K check: status `checked`; 3 ticket rows; 110 of 132 listed names had nothing read (an earnings date read for 21, SEC filings for 22).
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
- Research tail: 110 named, 0 left out (the first 4000: the admitted trade-band names moved out for size, then the rest by the record's rank order). Open plans left out: 0. Stale names left out: 0. The evening run's model-record block is carried whole when its canonical encoding is within 60000 bytes and the brief still fits with it; past that bound it is carried reduced (each plan row keeps its identity, result and account; the setups table is left out), and not at all if that does not fit either; brief.md prints its sentences and, while they fit, the first 30 rows and 12 columns of each of its tables. A copied sentence over 900 characters is cut and ends with an ellipsis.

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
