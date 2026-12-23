# SpicyStock product goal

Set 9 October 2026; continuation expanded by Mo on 10 October 2026.
This is the active product goal and release sequence.

Build a dependable morning workspace for an educated first real-money trade,
then make that preparation repeatable. Mo uses **two Fidelity IRAs read as one
$30,000 model account** (Mo, 4 November 2026: "about 30k to play with"; a
**$2,000 cash account** before that date, which every publication measured
before it keeps) and **America/Chicago** time. The broker is **Fidelity** (Mo,
17 October 2026); `knowledge/broker-fidelity.md` maps a ticket onto its order
entry and records the first actual orders. The desired
personal outcome is a first profitable trade; product acceptance is based on
verifiable data, usable decisions and accurately measured outcomes, not a
promise that a particular trade will win.

A useful morning can end in a conditional trade or an explained wait. Publish
the best supported opportunities available each session; do not manufacture a
daily ticket by dropping a market, data, event or account constraint. A more
speculative idea may be useful research when its added risks, missing evidence
and experimental status are explicit.

## The layered setup — 19 November 2026

Mo, 19 November 2026: "From now on we have a layered approach. An external
agent actually helps me analyze the burst outputs from spicystock and make
trading decisions. You just serve as my view and my daily output. With some
functionalities like me saving a setup and watching it change over days."

This supersedes the parts of the goal above and below that make SpicyStock
the place a trade is decided. The layers:

1. **SpicyStock** is the view and the daily output. Each evening it publishes
   the record, the page and a compact brief for an outside reader
   (`docs/brief.json`, `docs/brief.md`): the model tickets, the candidates as
   research rows, the market gate rule by rule, the event registry's age, the
   model's own record, and a fixed list of what none of it establishes. It
   keeps My setups: saving a setup and watching it change over days (retired
   from the site on 23 December 2026, with the Morning desk; `docs/desk.html`
   still reads what a browser saved, and Mo keeps his lists in DeepVue). It
   recommends nothing to buy and reads no account.
2. **An outside analyst** (a bot such as Grok or Muse, run by Mo) takes the
   brief, researches the candidates, looks at Mo's Fidelity account, sizes
   and recommends, and keeps the trade ledger. Its instructions are
   `docs/analyst/prompt.md`, with `docs/analyst/bootstrap.md` (the short
   note a bot is given first) and `docs/analyst/README.md` (the owner's
   guide).
3. **Mo** decides and places every order.

What follows from it for this repository: product work is now measured by
whether the daily output is correct, complete, on time and honest about its
limits, and whether the view is usable. Proving an edge, testing a ticket at
Fidelity and broad event coverage are the outer layers' work, supported here
by what the record and the brief say plainly. The eleven gaps of the
19 November audit, what was corrected and what remains the owner's or the
analyst's are in CLAUDE.md's checkpoint of that date.

## Current release reconciliation — 18 October 2026

[PR #185](https://github.com/spicyChicken59/SpicyStock/pull/185) and
[PR #186](https://github.com/spicyChicken59/SpicyStock/pull/186) are merged and
publicly verified. The first adds bounded SEC acquisition-form review warnings;
the second prepares a durable morning service, bounded private collection worker,
trusted publication synchronization and optional browser reader. The compact
[acquisition release receipt](release-evidence/2026-10-18-pr185/acceptance.json)
and [service release receipt](release-evidence/2026-10-18-pr186/acceptance.json)
retain exact reviewed/merged identities, all seven successful hosted checks per
release, deployments and public acceptance. The final service release passed
4,953 Python tests, 47 public asset comparisons and 78 phone/desktop browser
checks. These dated results supersede earlier pending-release notes below.

The service endpoint remains unconfigured; production still reads its static
receipt. No host, durable volume, scheduler, TLS route or provider secret bindings
were provisioned. The current public record is RED with zero plans, unknown
settled cash and a morning receipt belonging to another publication. Dependable
on-time delivery, broader issuer-news/future-earnings coverage and actual
expected-session validation remain open. No actual trade or profitable result
is claimed. See the [deployment handoff](docs/operations/morning-deployment.md)
for the prepared bring-up procedure.

The prepared service now also retains bounded operational history and offers a
[read-only session report](docs/operations/morning-service-report.md). It keeps
source revisions, collection outcomes, provider attempts and original receipt
bytes, while declaring migration and retention gaps. Local commit time remains
separate from public arrival; a no-ticket morning does not establish quote
coverage. The [scoped implementation evidence](release-evidence/2026-10-18-morning-operations/prepared.json)
records the offline controls without claiming live-session acceptance.

| Remaining dependency | Affected acceptance | Pending validation |
| --- | --- | --- |
| Identified hosting account/project, durable storage, scheduler, HTTPS route and worker-only provider bindings with confirmed entitlement/cost | Required results 1 and 4; milestones 2 and 5 | Activate the reviewed endpoint, measure actual pre-open arrival and in-window expiry, and verify restart and provider-failure behavior on that host. |
| Authorized sources and access for current issuer news and future earnings | Required results 1 and 2; milestone 2 | Retain source timestamps, coverage and exclusions for applicable candidates; unavailable coverage cannot become clearance. Since 1 November 2026 each ticket carries an earnings date estimated from SEC results filings, a warning and never a refusal (`src/earnings_risk.py`); an announced-date source and issuer news remain open. |
| Actual expected-session observations after deployment | Required result 4; milestone 5 | Review ten consecutive expected sessions using publication evidence, worker history, independent public-arrival measurements and measured usage/costs, including no-ticket sessions. |
| Owner/broker evidence for settled cash, available Fidelity order terms and any actual executions | Required results 2 and 5; milestone 4 | Verify account facts at Fidelity; compute actual results only from reported entry, exit, quantity and costs. Real orders require separate explicit instruction. |

## Morning host deployed — 31 October 2026

Part of the first row of the table above is in place: the owner deployed the
morning host on Railway (one service, a durable volume, US East, worker enabled with the
existing Alpaca pair, automatic deploys off), and its HTTPS route was read from
outside: `/healthz` 200, `/morning.json` 503 with no receipt yet (a weekend), CORS
for the site's origin alone, and every other method, path and query refused. The
site's endpoint tag names that route once its release is reviewed. What is still
open: the first in-window receipt (Monday 2 November 2026, 8:00 to 9:00 AM CT, when
the worker first may ask the provider anything, so entitlement is unconfirmed until
then), ten consecutive expected sessions with measured pre-open arrival and expiry,
restart and provider-failure behaviour on that host, and measured usage against the
$20 plan. See the
[Railway runbook](docs/operations/morning-railway.md).

## Release status — 9 October 2026

Milestone 1's core changes are merged in
[PR #107](https://github.com/spicyChicken59/SpicyStock/pull/107) and deployed to
[SpicyStock](https://spicychicken59.github.io/SpicyStock/).
The [real production publication](https://github.com/spicyChicken59/SpicyStock/actions/runs/37928234562)
demonstrates $2,000 / 0.5% sizing and shared allocation, with all 732 retained evidence
objects verified. Public browser acceptance passed at phone and desktop sizes,
with the matching account, Chicago timing, unknown settled cash, zero available
orders and readable MG exclusion evidence. **Milestone 1 is complete.**
It offers zero tickets: the recorded market, event, stop and
whole-share constraints remain binding. Its partial reader warning remains
visible. The first actual successful trade has not been evidenced in this
session.

[PR #112](https://github.com/spicyChicken59/SpicyStock/pull/112) shipped deferred
rendering of the closed scan matrix. The combined morning/reader release in
[PR #114](https://github.com/spicyChicken59/SpicyStock/pull/114) is also deployed.
It adds exact-publication-bound, dated IEX quote/trade observations, explicitly
delayed SIP volume, Nasdaq halt evidence, retained known event exclusions,
visible expiry and guarded publication. Its compact reader reduces the initial
artifact from 14,918,679 to 5,606,909 bytes while deferring retained observations.

Hosted tests, real IEX/delayed-SIP and Nasdaq diagnostics, all 28 public files,
and phone/desktop browser acceptance passed. The [dated release evidence](release-evidence/2026-10-09-morning/acceptance.json)
retains the exact identities and results. The real production morning receipt
was collected after the October 9 cutoff: it correctly reports no quote rows,
zero eligible orders and no entry authority. No pre-open delivery or actual
successful trade is claimed.

Milestone **2: a verified morning check** remains in progress. Reliable on-time
delivery and broader issuer-news/earnings coverage remain open. Two best-effort
pre-open Actions attempts cannot supply dependable sub-minute quotes during the
entry window. The server-side delivery proposal is recorded in #108; an existing
hosting account has not been identified. Broker confirmation, outstanding on 9
October, is closed: the broker is Fidelity (17 October 2026).
Keep the milestone 3 candidate-funnel and sizing studies separate from evidence
that a real-money strategy has an established edge.

Track the remaining work in the [GitHub milestone](https://github.com/spicyChicken59/SpicyStock/milestone/1):
verified morning data [#108](https://github.com/spicyChicken59/SpicyStock/issues/108),
opportunity coverage [#109](https://github.com/spicyChicken59/SpicyStock/issues/109),
first-trade walkthrough [#110](https://github.com/spicyChicken59/SpicyStock/issues/110),
and daily operations [#111](https://github.com/spicyChicken59/SpicyStock/issues/111).

## Release update — 10 October 2026

[PR #115](https://github.com/spicyChicken59/SpicyStock/pull/115) is released.
The [production rerun](https://github.com/spicyChicken59/SpicyStock/actions/runs/38033614291)
supersedes the October 9 ZIM ticket with a dated, source-backed cash-acquisition
refusal. It publishes zero tickets for October 12 and preserves the original
model pick as historical research. The $188.37 reserved for an unfinished SN
model plan is not Mo's balance, holding or settled cash.

[Durable acceptance evidence](release-evidence/2026-10-10-zim/acceptance.json)
records the checked head, merge and publication commits, source digests, 3,376
hosted Python tests, 11,204 page checks, 378 chart checks and passing native
jobs. Actual public acceptance passed 135 checks at phone and desktop sizes,
with 31 exact public-file hashes. All 17,415 prior immutable evidence/history
objects retain their bytes; provenance passes for 484 setups.

The rerun completed all 12 requested reviews. That is a complete requested
batch, not complete opportunity coverage: 467 of 479 discovered reaction
candidates were not selected for review. One intended stock still lacks a
usable current-session input. The retained morning receipt belongs to an older
publication and is visibly unavailable for the new scan. On-time delivery,
broader issuer-news/earnings coverage and the first actual trade remain open.
The separate status correction is also pending release; this acceptance does
not validate the older banner's statement that October 9 was closed.

Issue [#124](https://github.com/spicyChicken59/SpicyStock/issues/124) has a locally
verified completed-result extension to the private broker handoff. Actual
reported entry and exit averages, quantities, costs and times determine its
result only after the position and remaining entry order are reconciled.
Partial or incomplete reports remain unknown; original model outcomes stay
separate. Legacy records are read without rewriting them, and an explicit save
upgrades their schema. Synthetic rehearsals establish the implementation, not
an actual owner result. Hosted and public acceptance for this extension remain
outstanding; it is not claimed shipped here.

The subsequent [cash-preview and issuer-reader release](https://github.com/spicyChicken59/SpicyStock/pull/121)
is merged and deployed. Its [scoped production receipt](release-evidence/2026-10-10-cash-issuer/acceptance.json)
records two completed research reviews out of twelve available reads, zero
reaction candidates passing the pre-review regime/grade gate, zero tickets,
484 verified source-bound setups, and 187 actual public UI checks on desktop
and phone. Personal cash input remains local and does not become broker cash.

The actual issuer receipt was manually collected and reports unavailable after
a failed SEC identity request; MG/ZIM's known-event evidence remains readable.
Automatic triggering required the separately tracked workflow-path fix (#128 /
#129). Actual public review also found the weekend guidance defect (#131).
These release results do not establish fresh filing coverage, on-time morning
quotes or an actual personal trade. The dated checkpoint records each limitation.

The [HTTP diagnostic release](https://github.com/spicyChicken59/SpicyStock/pull/135)
is also merged and deployed. Its [dated acceptance](release-evidence/2026-10-10-issuer-diagnostics/acceptance.json)
records the reviewed head, all seven hosted gates, 183 actual public checks and
37 exact public-file matches. The existing legacy receipt correctly shows an
unknown HTTP status, unknown issuer identity/index coverage and no new filings.
One initial external Google Fonts CORS failure remains in the evidence; a fresh
run with the unchanged strict checks passed. The diagnostic release by itself
does not establish a cause for the older SEC failure or new source availability.

The separately authorized final daily [issuer collection](https://github.com/spicyChicken59/SpicyStock/actions/runs/38040893686)
then recorded **HTTP 403 during SEC ticker mapping**. Its publisher and Pages
deployment succeeded; a second 183-check public verification matched all 37
files and inspected the actual typed error at both screen sizes. One request
returned no filing content or captured bytes. The reason for denial is unknown.
The three permitted UTC-day production collection starts are exhausted; the
source access problem remains open while independent product work continues.

[Whole-share personal exit guidance](https://github.com/spicyChicken59/SpicyStock/pull/139)
is merged and publicly verified. The [dated receipt](release-evidence/2026-10-10-whole-share-exits/acceptance.json)
separates 59 actual public checks and all 37 required file matches from 80
synthetic private checks for one/three-share drafts. Partial-exit reference
arithmetic now identifies feasible whole shares while actual holdings, execution
timing, fractional-share support and unreported results retain their uncertainty.
No actual personal trade or profit is established by these rehearsals.

## Operating contract

- Use the existing SpicyChicken design system and GitHub Pages deployment.
- Keep provider credentials in server-side repository secrets. The browser
  receives public research and stores optional private notes locally.
- The product does not place broker orders. Broker quotes, spread, order terms,
  available settled cash and actual fills need explicit confirmation.
- For the first release, scheduled model sizing used $2,000 equity, 0.5% base
  risk ($10 before strategy reductions), a 25% per-name cap ($500), and the
  existing four-slot ceiling. From the 4 November 2026 session it is $30,000
  equity at the same 0.5% ($150 before reductions) and 25% cap ($7,500), the
  owner's word; the percentage is a one-line change in `evening.yml` if the
  owner moves it inside Bonde's 0.25-1% band. These are model limits, not
  observed buying power. A stop price does not cap the loss from a gap or slippage.
- Cash-account preparation uses settled cash. Do not infer it from equity or
  immediately recycle expected sale proceeds. Settlement guidance must name
  its basis; the broker remains the source of the actual available amount.
- Label source, session, observation time, coverage and missing fields. Keep
  historical publications immutable, including their old account assumptions.
- Apply one cash/slot allocation across reaction and anticipation plans.
  Keep uncertain model positions occupied until their disposition is known.
- Make known corporate-action risks explicit and withhold affected momentum
  tickets. A bounded manual event list is not comprehensive news coverage.
- Save every strategy change with its rules identity. Evaluate new ideas on
  retained data before presenting their performance as live experience.

## Milestones and acceptance

### 1. Trustworthy morning preparation — accepted 9 October 2026

Deliver a compact morning desk, opened from the masthead, with Chicago session times, publication and
entry-window status, separate reaction/anticipation counts, the reason for
waiting, cash-account preparation and a visible sizing mismatch when an older
publication uses a different account. Settled cash begins unknown. Checkboxes
record preparation only; they cannot authorize a withheld setup.

Repair the first audit's concrete defects: shared allocation omits anticipation
plans; a verified takeover appears as a momentum setup; delayed scheduled jobs
can use the wrong session or repeat work; production sizing assumes $10,000.

Acceptance: pipeline and provenance agree on both types of ticket and total
commitment; cash/slots are never double-spent; known excluded events carry a
source and reason; delayed schedules cannot publish the next incomplete session
or overwrite newer evidence; phone and desktop show the same actionable state;
tests and public asset verification pass. A subsequent real publication must
demonstrate the new $2,000 sizing before this is accepted on live data (it did,
on 9 October 2026; the $30,000 sizing of 4 November 2026 awaits its first
publication the same way).

### 2. A verified morning check

Add a secure read-only morning data refresh with explicit provider entitlements,
quote/bar times and delays. Validate price against trigger, limit and stop;
display spread and liquidity where the feed supports them. Check issuer news,
earnings, corporate actions and trading halts against named sources. Show
missing coverage as a reason to verify or wait. Do not label delayed SIP or a
single-venue quote as consolidated real-time data.

Reduce the initial publication payload as part of this milestone. The starting
JSON is about 14.79 MB before transport compression; keep the first morning
decision fast while loading detailed retained evidence on demand.

Acceptance: an on-time refresh before the normal 8:30 a.m. Chicago open, visible
staleness during the entry window, actual halt/event test cases, provider outage
behavior, no client credentials, and a reproducible decision for each retained
candidate. The broker was confirmed as Fidelity on 17 October 2026; its
instructions say which facts are Fidelity's own words and which are unconfirmed.

### 3. Better opportunity coverage

Measure the complete candidate funnel: discovery, mechanical quality, review
selection, accepted review, event checks, valid entry geometry, whole-share
size, allocation and eventual outcome. Prioritize scarce reviews for candidates
that could produce a usable plan under the current regime and account, while
preserving enough retained evidence to detect selection bias.

Study less restrictive or alternative setups as separately identified research.
Report sample size, hold period, uncertainty, drawdown and costs; compare against
the unchanged baseline on separate evaluation periods. Do not equate a visual
grade with a probability of profit or increase the daily trade count as a goal
in itself.

Acceptance: explain where each potentially usable candidate was lost, quantify
review spend and coverage, reproduce proposed improvements, and promote only
an explicitly reviewed strategy version. A small account must be tested with
whole shares and realistic entry/exit costs.

The first real-provider rehearsal confirms that review acceptance alone is not
the bottleneck. HAE's rejected reply attempted a C grade and cited paths outside
the allowed evidence contract. Even without that review refusal, its $2,000
model has only $1.25 effective risk after the existing market, burst and stop
reductions, below its $4.84 risk per share. Constrain reader citations to the
actual allowed paths and account for whole-share viability when studying review
selection; never turn invalid evidence into a trade merely to fill the list.

### 4. First-trade walkthrough and review

Provide one coherent journey from a qualified setup to broker verification,
quantity, maximum planned cost, stop, cancellation conditions and dated exit
plan. Support optional private capture of the owner's actual order/fill/exit
without treating a clicked button as execution. Keep actual results separate
from daily-bar model outcomes. A user-reported winning trade only becomes a
recorded successful trade after its actual entry, exit, quantity and costs are
provided.

Acceptance: an end-to-end rehearsal with a realistic $2,000 cash balance;
invalid or unconfirmed cash cannot produce a ready state; original evidence
remains available through the trade's life; realized P&L is reproducible from
reported executions. The owner executes the real-money trade at the broker.

### 5. Dependable daily operation

Track publication and morning-refresh success, delivery latency, provider
coverage, unresolved event checks, review acceptance, eligible/allocated
tickets and subsequent outcomes. Put a readable service state on the site.
Make recovery idempotent and keep monitoring independent of signal quality.

Acceptance: ten consecutive expected sessions with verified publication and
morning checks, a rehearsed provider/reader failure, bounded costs, and an
outcome review based on settled observations. Daily preparation is the service
commitment; daily profits and daily tickets are not.

## Starting evidence

The 8 October publication, inspected on 9 October, contains 730 discovered
reaction candidates, 12 requested chart reviews and 11 accepted reviews. It
publishes zero reaction tickets and two anticipation plans. Its $10,000 account
assumptions do not match the owner's account. The shared cash-budget block
reports no allocation even though those anticipation plans reserve model funds.
MG is among them despite a documented pending cash transaction. The publication
is degraded; the existing browser can still offer valid unaffected plans under
that state, so degraded must not be confused with universally blocked.

The repository's retained research is not evidence of a proven edge. Its
published counterfactual and historical findings remain the performance source
until new, separately identified results are produced. Closing this goal means
shipping the milestones and reviewing actual experience, not marking an
unobserved financial outcome complete.

## Registered opportunity experiment

[PR #134](https://github.com/spicyChicken59/SpicyStock/pull/134) released
`anticipation_stop_width_4_to_5_v1`, a separately labelled
comparison for October 12 through November 6. It keeps the production strategy
and $2,000 / 0.5% account, changing only an anticipation research cap from 4% to
5%. Original levels, risk reductions, known-event exclusions and baseline-first
shared allocation remain. Dated empty/refused cohorts and actual generation
times are retained alongside possible fits. Actual public acceptance passed
261 checks and matched all 37 required files. The first dated cohort retains
five rows, with KE one share and PSNL three shares as hypothetical sizing fits;
MG/ZIM keep their event exclusions and SN its occupied-model/whole-share refusal.
The [release evidence](release-evidence/2026-10-10-stop-research/acceptance.json)
records the exact publication and scoped verification. It establishes no
strategy return, personal fill or successful trade.

## Personal trade reporting — released 10 October 2026

[PR #126](https://github.com/spicyChicken59/SpicyStock/pull/126) is deployed and
verified on the actual public site. It retains optional private broker drafts,
cumulative entry/exit reports and reproducible completed results using reported
prices and actual fees. All seven exact-head checks passed; public acceptance
matched 32 original files and passed 56 phone/desktop checks. A separate synthetic
private rehearsal passed 17 checks for legacy storage, gains, losses and unknown
fees. Those examples are not Mo's executions or evidence of a successful trade.
The [scoped release receipt](release-evidence/2026-10-10-personal-results/acceptance.json)
records the exact release, checks and remaining limitations.

Milestone 4's reporting foundation is available. Broker-specific preparation,
an actual eligible live opportunity and the first reported real trade remain
open. Whole-share exit clarity is tracked in #137; dated research follow-through
from already retained observations is tracked in #136. Automatic issuer
collection and closed-session/retry corrections are released in #132. Its
actual morning-to-issuer-to-Pages cycle passed; the SEC request itself remains
unavailable. The [recovery release receipt](release-evidence/2026-10-10-recovery/acceptance.json)
separates automatic delivery from missing source coverage.

Issue #136 follows the frozen cohorts using already retained observations. Its
dated snapshots keep original exclusions, share quantities, capture times and
revisions. Conditional daily-bar results remain separate from personal trades;
missing observations remain missing, and the initial October 12 cohort remains
pending. There is no portfolio result or win-rate claim. Hosted and public
acceptance are recorded in the checkpoint when completed.

## Continuation

Mo explicitly authorizes an ongoing loop: choose the next useful deliverable,
build it, test it, obtain independent review, merge the verified head, check the
published result, and choose the next milestone. Continue until Mo manually
stops the work. The decision standard is practical progress toward informed
morning trades with trustworthy data and a clear strategy, including labelled
experiments where useful. Ordinary trading uncertainty is not a reason to
stall; successful tests and attractive setups are not a promise of profit.

Resume unfinished work before opening competing changes. Prefer the most
valuable deliverable that available access can complete; a missing hosting or
broker decision must not block independent improvements. Keep required checks,
credential boundaries, immutable evidence and existing shared allocation intact.
Record each release's changes, tests, production evidence and next step in
`CLAUDE.md`; keep this goal and the README accurate. Do not mark the financial
outcome achieved without actual reported executions.

The ChatGPT task **Build SpicyStock milestones**, created 10 October 2026,
requests hourly continuation in America/Chicago. Each run must check current
instructions and concurrent work, resume the existing milestone, and report a
concrete access/runtime blocker if it cannot proceed. This is scheduled
continuation, not a continuously running process or a guarantee that a future
runtime has the same workspace. The repository's market-data workflows retain
their own schedules. No broker execution, paid infrastructure, or new outbound
messages are authorized by this development loop.


## Research follow-through released — 10 October 2026

[PR #140](https://github.com/spicyChicken59/SpicyStock/pull/140) is deployed.
The frozen research journal retains the original cohort and later dated
observations separately from private trade reports. Actual public acceptance
passed 127 checks with all 40 public files matched and phone/desktop views
inspected. KE and PSNL are currently pending with zero observed sessions;
MG, ZIM and SN are excluded, and no result or personal trade is inferred.
[Release evidence](release-evidence/2026-10-10-research-follow-through/acceptance.json)
records the exact checked head and public release. The first actual successful
trade, timely live-data delivery and broader issuer coverage remain open.

## Issuer clarity, chart inspection and independent reports released

[PR #145](https://github.com/spicyChicken59/SpicyStock/pull/145) is deployed and
publicly verified, incorporating reviewed [#141](https://github.com/spicyChicken59/SpicyStock/pull/141)
and [#143](https://github.com/spicyChicken59/SpicyStock/pull/143). Issuer labels now
reconcile with retained identity, index and document evidence. The Morning desk
shows the original anticipation refusals, and research rows open their exact
recorded charts. A trade executed independently from a verified research idea
can start a blank private report without first creating an admitted entry draft.
Explicit actual fill facts are required for its first save; no order, cash
reservation or inferred model execution is created.

All seven checks passed on the exact merged head. Three separate actual public
runs passed 189 issuer, 147 inspection and 163 blank-report checks, each matching
all 40 public files; all 30 phone/desktop screenshots were inspected. The
[combined release receipt](release-evidence/2026-10-10-independent-reports/acceptance.json)
keeps actual public checks, synthetic local controls and source limitations
separate. SEC mapping still reports HTTP 403 with an unknown cause and no new
filings. The published scan still has zero baseline tickets; the research cohort
remains pending/excluded. No personal execution or successful trade is claimed.

Private backup/restore is prepared in #147. The next bounded opportunity-funnel
step, #148, explains intentional research selection separately from selected
review completion and broader coverage. Morning delivery, issuer access and
broker-specific preparation remain open.

The review-clarity implementation for #148 is locally verified: selected-batch
completion and wider candidate coverage are shown independently, with the
original dated verdict retained. Its preparation evidence records 349 browser,
77 independent and 2,124 compatibility controls; hosted and public release checks
are still pending. The next first-trade workflow improvement, #149, preserves
access to a blank actual-fill report from a verified older journal entry after
a new scan arrives. Neither change creates a ticket or infers a personal trade.

Issue #149 is now locally verified with 76 model, 128 dedicated browser and 41
independent browser controls. Actual-fill reports can begin from a verified
retained original after publication replacement, preserving original identity
and unknown broker facts. Required hosted and public acceptance remain pending.
The next data milestone, #151, gives current registered research ideas separate
dated IEX observations. It preserves admitted-ticket rules and does not present
quotes as event clearance, timely execution evidence or a demonstrated edge.

[Private backup and restore](https://github.com/spicyChicken59/SpicyStock/pull/147)
is released. All seven checks passed and actual public acceptance matched all
40 files. Sixty-eight checks kept real private storage empty and cash unknown;
45 separately labelled synthetic checks verified exact-byte download, preview,
restore and re-export. Seven phone/desktop views were inspected. The
[release receipt](release-evidence/2026-10-10-private-backup/acceptance.json)
retains both scopes without claiming an actual personal trade.

## Current release reconciliation — 12 October 2026

[Review clarity and journal reports #153](https://github.com/spicyChicken59/SpicyStock/pull/153),
[research observations #154](https://github.com/spicyChicken59/SpicyStock/pull/154),
[the candidate funnel #155](https://github.com/spicyChicken59/SpicyStock/pull/155),
[review usage and whole-share feasibility #156](https://github.com/spicyChicken59/SpicyStock/pull/156)
and [the evidence review #157](https://github.com/spicyChicken59/SpicyStock/pull/157)
are merged and deployed. They supersede the pending descriptions above.
The current release at `c759a1e6` passed 107 actual public checks, with all
41 required files matching and 14 phone/desktop captures inspected.
The [reconciliation receipt](release-evidence/2026-10-12-public-reconciliation/acceptance.json)
separates hosted checks, public behavior and independent review findings.

KE and PSNL still have no published dated research quotes: the actual optional
file returns HTTP 404 and the site clearly shows unavailable evidence. The
original hypothetical sizes, zero baseline tickets, pending research outcomes
and unknown personal cash remain intact. No morning delivery or actual personal
execution is inferred. #109's analysis deliverables are complete; an established
trading edge is not claimed. #108, #110 and #111 remain open.

The current correction, [#159](https://github.com/spicyChicken59/SpicyStock/issues/159),
addresses reproduced discrepancies in the research request budget, timestamp
precision, spread validation and request-count wording. Its implementation and
synthetic verification remain separate from an actual applicable quote receipt.
Service-health work in #158 has another active builder; the independent timing
and malformed-history findings are retained without overlapping source edits.


## Current continuation — 13 October 2026

PRs #158, #160 and #161 add service history, deterministic failure/recovery
rehearsals and pending/stale recovery guidance. The October 12 evening record
now archives actual review usage, candidate funnel and delivery timing.
Monday's 13:20/13:28 UTC morning schedules started more than eight hours late;
the guards skipped collection after the window ended. A successful workflow
conclusion does not establish timely morning coverage. No actual successful
personal trade is recorded. Issue #159 remains the active quote-fidelity fix,
rebased over these releases; its earlier local checks are historical evidence
until final current-source and hosted/public acceptance complete. Improving
actual morning delivery remains open under #108 and #111.


PR #162 also repairs a release-gate failure exposed by the new evening data:
the dated October 12 evidence review now retains and verifies its original
research inputs, leaving the current journal free to advance. Historical
results and verdicts are unchanged. Local replay, mutation and independent
checks pass; hosted checks and actual release verification remain pending.
The isolated next deliverables are truthful service-arrival reporting (#163)
and a reliable first-screen stock finder (#164). Neither is claimed released.


## Verified release and current navigation milestone — 13 October 2026

[PR #162](https://github.com/spicyChicken59/SpicyStock/pull/162) is merged and
publicly verified. Its [release receipt](release-evidence/2026-10-13-observation-fidelity/acceptance.json)
records seven passing checks at the reviewed head, 129 actual public checks,
46 matching files and 16 inspected phone/desktop captures. The research quote
receipt was still unavailable; no timely quote or actual personal trade is
inferred. The later main test outcome is retained in the adjacent postmerge
receipt. These results supersede the pending #162 descriptions above.

Subsequent releases #165–#168 add bounded source recovery, corrected service
history, a measured schedule-reliability report and minute evidence for model
first-day ambiguity. The [current reconciliation](release-evidence/2026-10-13-evening-reconciliation/acceptance.json)
matched 52 actual public files to `7e40716e`; its separate completed-main check
receipt preserves the later passing tests. Both optional research and recovery
receipts still returned 404. No new public browser acceptance or timely morning
collection is claimed by that HTTP audit.

Issue #164 is locally verified: first-screen stock finding, exact-ticker Enter,
recovery from incompatible search/lens state, and explicit chart navigation on
phone and desktop, including from Method help. Its
[preparation evidence](release-evidence/2026-10-13-stock-finder/prepared.json)
records current-source tests, independent review and mutation controls. Hosted
checks and actual public acceptance remain pending. Service-policy PR #169 is
owned by a concurrent builder; local #163 preparations stay unpublished.
The next bounded UI milestone refreshes newly published research quotes through
the visible reload controls. Actual delivery reliability and the first personal
trade remain open under #108, #110 and #111.


PR #170 remains unreleased after its first hosted browser run found six
compact-layout failures at tablet widths. A reproduced CSS correction keeps
the first-screen stock finder and all guidance within the existing height
limit, with 307 local reading/finder checks passing. Its
[repair evidence](release-evidence/2026-10-13-stock-finder/compact-repair.json)
preserves the original failed checks separately. Fresh review, hosted gates
and actual public verification are still required. The following milestone
will pair research quote reload with the repository-owner workflow handoff.

PR #169 subsequently merged as `bf266a6e`. The existing stock-finder PR #170
is reconciled over it, preserving its reviewed behavior and correcting the
service report's description of a skipped malformed revision. Its
[reconciliation evidence](release-evidence/2026-10-13-stock-finder/main-reconciliation.json)
records 110 affected Python/documentation tests, 307 browser checks and a
fresh service-history replay. Completed checks from the previous head are
retained separately; the reconciled head still needs final review, fresh
required gates and actual public acceptance.


## Current reconciliation — 15 October 2026

The existing finder PR #170 now incorporates merged #171 and the latest published
October 14/15 record. Its [current preparation](release-evidence/2026-10-15-stock-finder/prepared.json)
retains completed prior-head checks separately from fresh local and independent
review. Final commit review, fresh hosted gates and public acceptance remain
pending. The actual publication still has zero tickets and a red market; the
available source-recovery receipt belongs to the previous publication. No current
morning quote coverage or actual personal trade is recorded. The next bounded
deliverable remains research quote reload and the repository-owner handoff.


## Independent Chicago broker-time helper preparation — 15 October 2026

The optional **Enter Chicago time** helper is now prepared directly on published
main `145716b7`, independently of the pending combined morning workflow. It
starts blank for each of the five broker-event fields, previews the entered
America/Chicago time with its UTC offset and instant, refuses the spring clock
gap, and requires an explicit occurrence choice for the repeated autumn hour.
Apply changes only the chosen unsaved field; Cancel preserves entries. Existing
explicit-offset entry, save validation, chronology, quantity and private-storage
rules remain intact. The helper infers no broker execution or event time.

The original [local preparation](release-evidence/2026-10-15-broker-time/prepared.json)
and its failure/review receipts retain their original `2c8c3ca8` base and scope.
The [direct-main reconciliation](release-evidence/2026-10-15-broker-time/main-reconciliation.json)
records current-base verification separately. The broker UI, CSS, test helper
and smoke registration retain the exact reviewed `600fb098` bytes; README adds
only the broker helper paragraph. Current-main fixtures, the newer recovery
receipt, published history, provider/strategy source, workflows, configuration
and pinned design system are unchanged. The combined morning candidate's code,
fixture changes and collection-window behavior are not included in this release.

Automatic approval review separately blocked publishing a regenerated synthetic
fixture for that combined morning candidate; this broker-only work neither
uploads that fixture nor retries the rejected action. Its fresh required hosted
gates, reviewed exact-head merge, existing deployment and actual public
acceptance remain outstanding. README describes the optional unsaved helper;
`.env.example` remains accurate and unchanged. Timely morning observations,
confirmed broker facts and Mo's first actual successful trade remain open.


[Finder PR #170](https://github.com/spicyChicken59/SpicyStock/pull/170) is already
shipped: reviewed head `b30cbdf6` passed all seven required checks and merged as
`8c251c1f`. Its actual public verification passed 297 checks with 58 matching
files, superseding the earlier pending finder notes. The separate local morning
candidate `66e92a57` retains the full acceptance receipts and the blocked fixture
publication checkpoint; no remote PR exists for that candidate. Those combined
changes are not a dependency of this broker-only release. These implementation
and release checks do not establish a personal execution or profitable trade.


The broker candidate's first publication attempt was stopped by automatic
approval review because the mutation receipt included raw synthetic broker/order
records inside assertion diagnostics. The rejected full receipt is preserved
locally at `19dcb98c` and is not retried. The
[evidence minimization](release-evidence/2026-10-15-broker-time/evidence-minimization.json)
replaces raw detail strings in both mutation receipts with byte counts and
SHA-256 digests, retaining every control/result name, count, assertion status
and source/log hash. Runtime, test code, fixtures and README are unchanged;
prior checks are not claimed rerun. Original source reviews keep their original
scope. Fresh documentation, secret-scan and independent exact-head checks are
required before publishing this smaller receipt; hosted gates and actual public
acceptance remain outstanding. The separate combined-morning fixture upload
remains blocked and is not included in this independent broker release.


## Current reconciliation — 23 October 2026

The owner's claude.ai task dispatched `morning.yml` at 13:23 UTC (8:23 CT): the
first morning check inside its window, with both receipts committed 88 and 94
seconds after the dispatch was created. It had nothing to quote, because the 22 October record is RED with no
admitted plan; the ten-session acceptance still needs a night with one. The
chart reader had been empty for two nights: the unpinned Anthropic SDK took
2.1.0 on 21 and 22 October, whose API version refuses the `temperature` the
grader sends, and every review was an HTTP 400 counted as `transport`.
[PR #190](https://github.com/spicyChicken59/SpicyStock/pull/190) holds the SDK
below 2.0 and reads the version off the wire in CI; whether the API answers
again is tonight's run's to show. Moving to the new API version means grading
at default sampling, an owner's decision that is recorded and not made.

The paused Codex handoff (`codex/issuer-transaction-review`) is reconciled onto
`main` rather than merged: merger and tender-offer forms, their amendments,
explicit zero/unknown states, the omitted count and each filing's retained
index source live under the shipped `acquisition_review` block as its version 2,
with version 1 and absent blocks still readable and every published receipt
replayed; and the four manual preparation checks now belong to one plan,
proved through a real clock crossing rather than the control that timed out.
No ticket, quote, broker fact or trade follows from either change.

## First actual trades, 4 November 2026

Mo placed his first real trades on 4 November 2026, in two Fidelity IRAs, on
three names the 3 November publication listed as mechanical grade A under a
YELLOW market that admits A+ alone: none carried a SpicyStock ticket, and none
was reviewed by the chart reader. Each was a separate limit buy and a GTC sell
stop-loss, not the OTO ticket the plan disclosure prints; one limit buy was
cancelled and re-entered higher before it filled, two filled under their
limit and one at it. The quantities, prices and account labels are Mo's own and stay
off this repository: the page's **Record a trade I made on this name** keeps
them in his browser alone, bound to the publication's row, with the model's
sell-half level and day-3/day-5 sessions beside them as reference arithmetic
that decides nothing (`tools/private_results.py` re-derives the same figures
from the downloaded backup). This is the first observed owner execution; it is
not a SpicyStock ticket's fill, not a model outcome, and establishes no result
until the trades are closed and reported.
