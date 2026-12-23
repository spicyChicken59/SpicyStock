/* Read a retained provenance-v1 frame for a chart, only on explicit request.
   This verifies source identity, not the full offline decision replay. The
   canonical type of every frame value is float64 (including whole volumes),
   as src/provenance.py source_object() records it. No strategy runs here. */
(function (w) {
  'use strict';
  const api = w.SCStock = w.SCStock || {};
  const MAX_BYTES = 256 * 1024, CHART_BARS = 120, CACHE_MAX = 64;
  const HEX = /^[a-f0-9]{64}$/, COLUMNS = ['Open', 'High', 'Low', 'Close', 'Volume'];
  const cache = new Map();
  const fail = message => { throw new Error(message); };
  function sourceReference(row, record) {
    const e = row && row.evidence, run = record && record.run, app = record && record.app;
    if (!e || !run || !app || !run.evidence) return null;
    const s = e.source;
    if (e.version !== 1 || run.evidence.version !== 1 || e.kind !== 'burst' || e.ticker !== row.ticker ||
        e.session !== run.session || e.rules_version !== app.rules_version ||
        !HEX.test(e.id) || !HEX.test(e.context_sha256) || e.context_sha256 !== run.evidence.context_sha256 ||
        !s || !HEX.test(s.sha256) || !Number.isSafeInteger(s.rows) || s.rows < 2 || s.rows > MAX_BYTES ||
        s.evaluated_session !== run.session || !run.calendar || s.previous_session !== run.calendar.previous_session) return null;
    return { sha256: s.sha256, rows: s.rows, evaluated_session: s.evaluated_session, previous_session: s.previous_session };
  }
  // Python float.hex(), directly from the IEEE-754 bits, including signed zero
  // and subnormals. Decimal text/rounding would change content identities.
  function floatHex(value) {
    const bits = new DataView(new ArrayBuffer(8)); bits.setFloat64(0, value);
    const hi = bits.getUint32(0), lo = bits.getUint32(4), exp = (hi >>> 20) & 2047;
    const fraction = (hi & 0xfffff).toString(16).padStart(5, '0') + lo.toString(16).padStart(8, '0');
    const sign = hi >>> 31 ? '-' : '';
    if (!exp && !(hi & 0xfffff) && !lo) return sign + '0x0.0p+0';
    const power = exp ? exp - 1023 : -1022;
    return sign + '0x' + (exp ? '1' : '0') + '.' + fraction + 'p' + (power >= 0 ? '+' : '') + power;
  }
  function canonicalFrame(frame) {
    if (!frame || Object.keys(frame).sort().join(',') !== 'columns,dates,type,values,version' ||
        frame.version !== 1 || frame.type !== 'frame' || JSON.stringify(frame.columns) !== JSON.stringify(COLUMNS) ||
        !Array.isArray(frame.dates) || frame.dates.length < 2 || !Array.isArray(frame.values) || frame.values.length !== 5)
      fail('Unsupported recorded source frame.');
    const dates = frame.dates;
    dates.forEach((date, i) => {
      if (typeof date !== 'string' || !/^\d{4}-\d\d-\d\d$/.test(date) ||
          !Number.isFinite(Date.parse(date)) || new Date(date).toISOString().slice(0, 10) !== date ||
          (i && date <= dates[i - 1])) fail('Recorded source dates are invalid.');
    });
    const list = values => ['list', values], str = value => ['str', value];
    const values = frame.values.map(column => {
      if (!Array.isArray(column) || column.length !== dates.length) fail('Recorded source dimensions do not match.');
      return list(column.map(value => {
        if (value === null) return ['null'];
        if (typeof value !== 'number' || !Number.isFinite(value)) fail('Recorded source contains an invalid number.');
        return ['float', floatHex(value)];
      }));
    });
    return JSON.stringify(['dict', [
      ['columns', list(COLUMNS.map(str))], ['dates', list(dates.map(str))], ['type', str('frame')],
      ['values', list(values)], ['version', ['int', '1']]
    ]]);
  }
  async function boundedBytes(stream) {
    if (!stream || !stream.getReader) fail('This browser cannot read recorded evidence safely.');
    const reader = stream.getReader(), chunks = []; let length = 0;
    try {
      while (true) {
        const { value, done } = await reader.read(); if (done) break;
        length += value.byteLength;
        if (length > MAX_BYTES) { await reader.cancel(); fail('Recorded source exceeds the supported size.'); }
        chunks.push(value);
      }
    } finally { reader.releaseLock(); }
    const bytes = new Uint8Array(length); let at = 0;
    chunks.forEach(chunk => { bytes.set(chunk, at); at += chunk.byteLength; });
    return bytes;
  }
  async function fetchFrame(key) {
    if (!w.crypto || !w.crypto.subtle || !w.DecompressionStream) fail('This browser cannot verify recorded charts. The setup remains readable.');
    const controller = new AbortController(), timer = w.setTimeout(() => controller.abort(), 12000);
    try {
      const response = await w.fetch('evidence/' + key + '.json.gz', {
        credentials: 'omit', referrerPolicy: 'no-referrer', redirect: 'error', signal: controller.signal
      });
      if (!response.ok) fail('The retained source could not be loaded. This does not mean the stock has no data.');
      if (Number(response.headers.get('content-length')) > MAX_BYTES) fail('Recorded source exceeds the supported size.');
      let bytes = await boundedBytes(response.body);
      // Hosts may serve .gz as a file or already decode Content-Encoding: gzip.
      if (bytes[0] === 0x1f && bytes[1] === 0x8b)
        bytes = await boundedBytes(new Blob([bytes]).stream().pipeThrough(new w.DecompressionStream('gzip')));
      const frame = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(bytes));
      const canonical = canonicalFrame(frame);
      const hash = await w.crypto.subtle.digest('SHA-256', new TextEncoder().encode(canonical));
      const actual = Array.from(new Uint8Array(hash), b => b.toString(16).padStart(2, '0')).join('');
      if (actual !== key) fail('Recorded source failed its integrity check. No chart was drawn.');
      return frame;
    } finally { w.clearTimeout(timer); }
  }
  async function loadSourceChart(row, record) {
    const ref = sourceReference(row, record);
    if (!ref) fail('No matching retained source reference is recorded for this setup.');
    if (!cache.has(ref.sha256)) {
      if (cache.size >= CACHE_MAX) cache.delete(cache.keys().next().value);
      const request = fetchFrame(ref.sha256); cache.set(ref.sha256, request);
      request.catch(() => { if (cache.get(ref.sha256) === request) cache.delete(ref.sha256); });
    }
    const frame = await cache.get(ref.sha256), dates = frame.dates;
    if (dates.length !== ref.rows || dates[dates.length - 1] !== ref.evaluated_session || dates[dates.length - 2] !== ref.previous_session)
      fail('Recorded source does not match this setup’s sessions or row count.');
    const from = Math.max(0, dates.length - CHART_BARS);
    return dates.slice(from).map((date, j) => {
      const i = from + j, v = frame.values;
      return { date, o: v[0][i], h: v[1][i], l: v[2][i], c: v[3][i], v: v[4][i] };
    });
  }
  api.sourceReference = sourceReference;
  api.loadSourceChart = loadSourceChart;
})(window);

/* SpicyStock — the page. Renders docs/data.json (schema_version 2) on the
   SpicyChicken system as one small application: Explore (the market in a
   line, then the stocks Setting up and the Bursts, one chosen stock at a
   time with its annotated chart, its conditions and its conditional
   ticket), Record (what the published model plans did), Market (Bonde's
   Market Monitor in full) and Method (the run and its assumptions).

   It computes exactly one thing of its own: the status chip, from
   run.session / run.session_state / run.expected_session / generated and
   the browser clock in ET — because a run that failed cannot write its own
   obituary. Every other number is printed, never derived from a rule:
   thresholds come out of the archived `rules` and `breadth.regime` blocks,
   sizes out of `plan`, sentences out of `cover`, `open_plans[]` and
   `breadth.regime.reasons[]`, verbatim. Two readings are re-read from fields
   the record archived, each held to its module and neither a decision: the
   five regime rules as the record's own inputs and thresholds give them
   (regimeRules(), withheld when they do not give the record's verdict), and
   whether a row the run built no plan for is in the record's archived event
   registry (registryMatch(), src/event_risk.py classify()'s interval rule).
   Selection, stage and view are page
   state, kept in the hash (#/explore/bursts/AAPL) so a link reloads and the
   Back button works; choosing a stock fetches nothing and grades nothing.

     SCStock.status(data, now)  -> {state, chip, tone, sentence, expected, behind}
     SCStock.render(data, now)  -> paints the page
     SCStock.navigate(hash)     -> routes inside the page
     SCStock.data               -> the record the page last rendered

   Needs sc-charts.js (SC.el, SC.svg, SC.ticks, SC.tooltip, SC.tableTwin)
   and app-chart.js (SCStock.chart, SCStock.chartGeometry). */
(function (w) {
  'use strict';
  const SCStock = w.SCStock = w.SCStock || {};
  const d = w.document;

  // Facts, not thresholds. Bonde's own 4% scan finds a median 239 names a
  // night over his ~6,500-stock universe (his Market Monitor sheet, 2026);
  // the order deadline is the desk's own clock, not a strategy number.
  const BONDE_MEDIAN_NIGHT = 239;
  const ORDERS_BY = '9:28 AM';
  // No fixed hour decides "pending" against "stale" here: the boundary is the
  // service's own recovery window, read off the record's calendar (the next
  // session's open) and its archived schedule policy (src/delivery.py). One
  // sentence per recovery policy key; tests/test_docs.py holds the two lists equal.
  const RECOVERY_WORDS = {
    next_session_open: 'A delayed or retried run may still publish a missed session until the next session opens; after that open the service does not publish it.'
  };
  const SLOTS = ['before_primary', 'after_primary', 'after_retry'];
  const ET = 'America/New_York';
  const REPO = 'spicyChicken59/SpicyStock';
  const RUNS_API = 'https://api.github.com/repos/' + REPO + '/actions/workflows/evening.yml/runs?per_page=1';
  const RUNS_URL = 'https://github.com/' + REPO + '/actions/workflows/evening.yml';
  const METHOD_URL = 'https://github.com/' + REPO + '/blob/main/knowledge/method.md';
  const DISCOVERY_SOURCES_URL = 'https://github.com/' + REPO + '/blob/main/knowledge/reaction-discovery.md';
  const RULEBOOK_URL = 'https://github.com/' + REPO + '/blob/main/knowledge/strategy.md';
  const RULE_SHEET_URL = 'https://github.com/' + REPO + '/blob/main/knowledge/rules.md';
  // The analyst's daily brief (src/brief.py), written beside the record by the
  // evening. Linked from the footer at run time only: docs/index.html names
  // neither file, because the publication gate reads every href off that page
  // and a night without the pair would fail it. The page does not ask whether
  // the files exist (no request is added to a page load), so each link says in
  // its title when it can be absent.
  const BRIEF_FILES = [['brief.md', 'analyst brief'], ['brief.json', 'brief.json']];
  const BRIEF_TITLE = 'Written by the evening run beside the record. Absent until the first evening run that writes it, and on a night it could not be written; then this link answers 404. Its identity block names the record it was derived from.';

  // One fixed sentence per problem kind, the same seven src/report.py mails
  // (tests/test_docs.py holds the two lists equal); the message the run
  // recorded never reaches the page.
  const PROBLEMS = {
    universe_cached: "The stock directory could not be refreshed; tonight's universe is the cached one.",
    coverage_thin: "Some inputs were missing, could not be evaluated or arrived late; a missing input is unknown, not a measured non-match.",
    claude_unavailable: "No usable chart-reader judgement; every grade tonight is the checklist's alone.",
    claude_partial: "Chart-reader judgements were accepted for some names; the rest are graded by the checklist alone.",
    chart_missing: "A chart did not render; the grade stands on the numbers.",
    email_failed: "The digest could not be delivered; the page is the record.",
    push_retried: "Committing the record took more than one push."
  };
  // One word per plan status, the same eleven src/report.py mails (tests/test_docs.py holds the two equal).
  const PLAN_STATUS = {
    hold: ['HOLD', 'good'], sell_half: ['SELL HALF', 'brand'], sell_into_strength: ['SELL INTO STRENGTH', 'brand'],
    exit: ['SELL', 'brand'], stopped: ['STOPPED', 'danger'], expired: ['EXPIRED', 'neutral'], pending: ['PENDING', 'neutral'],
    not_filled: ['NOT FILLED', 'neutral'], uncertain: ['UNCERTAIN', 'warn'], unreadable: ['UNREADABLE', 'warn'], unmeasured: ['UNMEASURED', 'warn']
  };
  // the statuses the model actually walked from a known fill; the others carry no position to draw
  const WALKED = ['hold', 'sell_half', 'sell_into_strength', 'exit', 'stopped', 'expired'];
  // why an A-quality plan has no ticket, as the budget's cut kinds spell it (src/plan.py CUT_KINDS)
  const CUT_WORDS = { withheld: 'ticket withheld', slot_cap: 'beyond the slot cap', equity: 'beyond the configured equity', no_shares: 'no whole share', no_new_longs: 'no new longs' };
  const CUT_TONE = { withheld: 'warn', slot_cap: 'neutral', equity: 'neutral', no_shares: 'neutral', no_new_longs: 'neutral' };
  const REGIME_TONE = { green: 'good', yellow: 'warn', red: 'danger' };
  // report.H1_READER_WAIT: the headline the run writes when an A+/A burst lacks an accepted review
  const READER_WAIT_H1 = 'No new burst tickets. Reader review incomplete.';
  const FLAG_WORDS = { gain_over_15: 'gain over 15%', wide_stop: 'stop past the line at the limit', position_capped: 'position capped', biotech: 'healthcare category flag', foreign: 'domicile category flag', dollar_breakout: '$ breakout', refused: 'ticket withheld', risk_halved: 'risk halved', extended: 'extended' };
  // The checklist's own keys (src/quality.py): 2 L Y N C H, then RE and VOL.
  const CRITERIA_SHORT = {
    two_days: 'up days', linearity: 'linear', young_trend: 'young', narrow_or_negative: 'quiet',
    consolidation: 'tight', close_near_high: 'close', range_expansion: 'range', volume: 'volume'
  };
  // A veto as the record measured it (src/quality.py assess()). `up_days` is
  // VETO_UP_DAYS or more consecutive RISING CLOSES of any size ending the
  // session before the burst: not the 2 check's count of days above +1%, which
  // a vetoed name can pass. The threshold is the record's own archived
  // rules.quality.veto_up_days; a record without one reads the module's
  // (tests/test_page_text.py holds VETO_UP_DAYS to quality.VETO_UP_DAYS).
  const VETO_UP_DAYS = 3;
  const COUNT_WORDS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'];
  const countWord = (n) => COUNT_WORDS[n] || String(n);
  const VETO_WORDS = { not_linear: 'the prior leg is not linear' };
  // One helper for every place a veto is printed. `q` is the row's quality
  // block: its two_days check carries the count the checklist measured
  // (values.up_closes), printed when the record has it and it is a veto's.
  function vetoWords(v, q, record) {
    if (v !== 'up_days') return VETO_WORDS[v] || words(v);
    const archived = ((((record || current || {}).rules || {}).quality || {}).veto_up_days);
    const need = Number.isInteger(archived) && archived > 0 ? archived : VETO_UP_DAYS;
    const two = ((q && q.checks) || []).find((x) => x && x.key === 'two_days');
    const closes = two && two.values ? two.values.up_closes : null;
    return Number.isInteger(closes) && closes >= need
      ? closes + ' rising closes in a row before the burst (' + countWord(need) + ' or more of any size refuse a setup)'
      : countWord(need) + ' or more rising closes in a row before the burst, of any size';
  }
  const vetoList = (vetoes, q, record) => (vetoes || []).map((v) => vetoWords(v, q, record)).join(', ');
  const STOP_BASIS = { burst_low: 'the burst day’s low', half_range: 'the burst bar’s midpoint' };
  // Two shells load this file. docs/index.html is the site. docs/desk.html also
  // carries the retired Morning desk and My setups, for a browser that still
  // holds something saved with them.
  const DESK = !!d.getElementById('morning-desk');
  if (!SCStock.morning) SCStock.morning = { render() {}, unavailable() {}, closeForInspection() {} };
  const STAGES = ['bursts', 'setting-up'];
  const STAGE_NAME = { bursts: 'Bursts', 'setting-up': 'Setting up' };
  // The lenses: four ways to narrow a stage, each a question asked of a field
  // the run wrote. `a` reads the archived grade against the record's own
  // trade grades; `ticket` reads the status the record gives the stock, which
  // is a fact ABOUT THE RECORD and never a permission -- a stale, failed,
  // pending or sample page still refuses every order, because the order is
  // offered by blocked(st) and the run's own fields, not by this list.
  // `following` reads this browser's shelf. Nothing here scans or grades.
  const LENSES = {
    bursts: [['a', 'A-quality', 'the A and A+ grades this record archived and admitted: the 4% scan, or the dollar scan on a range-expansion, higher-volume day'], ['all', 'All bursts', 'every burst the scan archived'],
      ['ticket', 'With ticket', 'a ticket written into the published record'], ['following', 'Saved in this scan', 'tonight’s candidates you already saved in this browser']],
    'setting-up': [['all', 'All setups', 'every coil the anticipation scans admitted'],
      ['ticket', 'With ticket', 'a ticket written into the published record'], ['following', 'Saved in this scan', 'tonight’s candidates you already saved in this browser']]
  };
  // The site's front page (docs/app-home.js, docs/app-home.css): both lists on
  // the left, the chosen stock on the right. docs/desk.html keeps the old one.
  const HOME = SCStock.home || null;
  const FOUR_MIN_PRICE = 5;   // the 4% lens leaves out bursts that closed under this many dollars
  if (!DESK) STAGES.forEach((s) => { LENSES[s] = LENSES[s].filter((l) => l[0] !== 'following'); });
  if (HOME) {
    LENSES.bursts.splice(1, 0, ['four', '4% scan', 'every burst the 4% scan found that closed at $' + FOUR_MIN_PRICE + ' or more, whatever its grade; the dollar scan’s own finds are under All']);
    const short = { a: 'A+ / A', four: '4%', all: 'All', ticket: 'Ticket' };
    STAGES.forEach((s) => LENSES[s].forEach((l) => { l[1] = short[l[0]]; }));
  }
  const LENS_WORDS = { a: 'A-quality', four: '4% scan, $5 and up', all: 'all', ticket: 'with a ticket', following: 'following' };
  // Sorting is presentation. It is offered where the record measures the key
  // for every row (the bursts' own session), never invented for the coils.
  const SORTS = [['rank', 'rank', 'the run’s own order'], ['gain', 'gain', 'the session’s gain, largest first'], ['volume', 'volume', 'volume against the previous session, largest first']];
  const SORT_WORDS = { rank: 'the run’s rank', gain: 'the session’s gain', volume: 'volume vs the previous session' };
  // Which recorded check is anchored to which stretch of chart. A check whose
  // evidence the record carries no dates for -- linearity, the trend's age,
  // the run of up days -- is NOT here: its words are shown and the anchor is
  // said to be unavailable, rather than a convincing region being invented.
  const CHECK_ANCHOR = { consolidation: 'base', close_near_high: 'burst', range_expansion: 'burst', volume: 'burst', narrow_or_negative: 'prior' };
  const ANCHOR_WORDS = { base: 'Base', burst: 'Burst day', prior: 'Prior day', box: 'Box' };
  const VIEWS = ['explore', 'setups', 'record', 'market', 'method'];
  const WD = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  // ---------------------------------------------------------------- helpers
  const SC = () => w.SC;
  const el = (tag, attrs, kids) => SC().el(tag, attrs, kids);
  const svg = (tag, attrs, kids) => SC().svg(tag, attrs, kids);
  const isNum = (v) => typeof v === 'number' && isFinite(v);
  const thousands = (s) => s.replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  const num = (v, dec) => isNum(v) ? thousands(v.toFixed(dec === undefined ? 0 : dec)) : '—';
  const usd = (v, dec) => isNum(v) ? (v < 0 ? '−' : '') + '$' + thousands(Math.abs(v).toFixed(dec === undefined ? 2 : dec)) : '—';
  const pct = (v, dec) => isNum(v) ? (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(dec === undefined ? 1 : dec) + '%' : '—';
  // How a printed number was arrived at (design system v2.13.0, §4h). Recorded
  // is the default and wears no class; these two are the other two answers, and
  // both are applied from what the RECORD says about a figure, never from a
  // computation this page has just done. Each wraps the VALUE and never the row
  // or the cell -- a slot styled by a descendant rule (`.sc-facts dd`, a `td`
  // under its table's own class) wins on specificity otherwise -- and the words
  // stay in the markup either way, because the mark is reinforcement and the
  // word is the meaning.
  // `unreported`: the source never supplied it. Mono, lowercase, its own size,
  // never tabular, so an absence cannot align or weigh like a measurement.
  const unreported = (words) => el('span', { 'class': 'sc-unreported', text: words });
  // `estimate`: derived from the run's stated assumptions. The ticket's own
  // terms -- the trigger, the limit, the stop, the day-2 line -- are exact and
  // are NEVER marked with it.
  const estimate = (figure) => el('span', { 'class': 'sc-estimate', text: figure });
  // The session's volume over the previous session's, read one way for every
  // consumer (the card, the detail line, the measurements, the map, the scan
  // table, the chart's burst label). The row's own field is the scan's
  // measurement and the canonical value; a record written before the dollar
  // scan carried it (run 46 and earlier) holds the same measurement at two
  // places in the checklist's burst block, and that stands in when the field
  // is null. A ratio is a finite number of zero or more -- zero is a value --
  // and anything else is missing, said to be missing, never invented.
  const RATIO_ROUNDING = 0.005 + 1e-9;   // a two-place copy of a four-place value sits within this of it
  function volumeRatio(b) {
    const own = b ? b.volume_vs_prior : null, q = b && b.quality && b.quality.burst ? b.quality.burst.volume_vs_prior : null;
    if (isNum(own) && own >= 0) return { value: own, source: 'scan', disagrees: isNum(q) && q >= 0 && Math.abs(own - q) > RATIO_ROUNDING ? q : null };
    if (isNum(q) && q >= 0) return { value: q, source: 'checklist', disagrees: null };
    return { value: null, source: null, disagrees: null };
  }
  const volumeTimes = (b) => { const v = volumeRatio(b).value; return isNum(v) ? v.toFixed(1) : '—'; };
  SCStock.volumeRatio = volumeRatio;
  const plain = (v) => isNum(v) ? String(v).replace(/\.0$/, '') : '—';
  const words = (s) => (s || '').replace(/_/g, ' ');
  const cap = (s) => s ? s.charAt(0).toUpperCase() + s.slice(1) : s;
  const text = (v) => typeof v === 'string' && v.trim() ? v.trim() : '';
  const sentence = (s) => { s = text(s); return s ? (/[.!?]$/.test(s) ? s : s + '.') : ''; };
  const firstSentence = (s) => { s = text(s); const m = /^(.+?[.!?])(\s|$)/.exec(s); return m ? m[1] : s; };
  const plural = (n, noun) => n + ' ' + noun + (n === 1 ? '' : 's');
  function parseISO(iso) {
    const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso || '');
    return m ? new Date(Date.UTC(+m[1], +m[2] - 1, +m[3], 12)) : null;
  }
  const toISO = (dt) => dt.toISOString().slice(0, 10);
  const dateWords = (iso) => { const dt = parseISO(iso); return dt ? WD[dt.getUTCDay()] + ' ' + dt.getUTCDate() + ' ' + MON[dt.getUTCMonth()] : (iso || '—'); };
  const dateShort = (iso) => { const dt = parseISO(iso); return dt ? dt.getUTCDate() + ' ' + MON[dt.getUTCMonth()] : (iso || '—'); };
  const dateMD = (iso) => (iso || '').slice(5, 10);
  function timeET(iso) {
    const dt = iso ? new Date(iso) : null;
    if (!dt || isNaN(dt.getTime())) return '—';
    return new Intl.DateTimeFormat('en-US', { timeZone: ET, hour: 'numeric', minute: '2-digit' }).format(dt) + ' ET';
  }
  function chip(text, tone, keepCase) {
    return el('span', { 'class': 'sc-chip sc-chip--' + (tone || 'neutral') + (keepCase ? ' sc-chip--case' : ''), text: text });
  }
  const empty = (text) => el('p', { 'class': 'sc-empty', text: text });
  function clear(node) { while (node && node.firstChild) node.removeChild(node.firstChild); return node; }
  const $ = (id) => d.getElementById(id);
  const reading = SCStock.reading;
  let readingReturn = null;
  const helpUI = reading.helpSystem((topic, from) => openReading(topic, from));
  const help = (topic, label) => helpUI.button(topic, label);
  function openReading(topic, from) {
    if (state.view !== 'method') {
      readingReturn = { hash: w.location.hash, view: state.view, record: current,
        page: w.scrollY, detail: $('detail').scrollTop, list: $('pick-list').scrollTop,
        rail: $('pick-list').scrollLeft, focus: from, topic,
        compare: $('compare').open, compareTop: $('compare').scrollTop };
      if ($('compare').open) { closeCompare(); afterCompareClose(); }
    }
    $('method-return').hidden = !readingReturn;
    navigate('#/method/' + topic);
  }
  function restoreReading(canon) {
    const back = readingReturn;
    if (!back || back.record !== current || canon !== back.hash) return;
    readingReturn = null; $('method-return').hidden = true;
    w.requestAnimationFrame(() => {
      $('detail').scrollTop = back.detail; $('pick-list').scrollTop = back.list; $('pick-list').scrollLeft = back.rail;
      if (back.compare) { openCompare(); $('compare').scrollTop = back.compareTop; }
      w.scrollTo(0, back.page);
      const focus = back.focus && back.focus.isConnected ? back.focus
        : (back.compare ? $('compare') : d).querySelector('[data-help-topic="' + back.topic + '"]');
      // Return to the task without immediately reopening the dismissed help.
      if (focus) { focus.focus({ preventScroll: true }); helpUI.dismiss(false); }
    });
  }
  $('method-return').addEventListener('click', () => { if (readingReturn) navigate(readingReturn.hash); });
  const by = (list, key) => { const m = {}; (list || []).forEach((x) => { if (x && x.ticker) m[x.ticker] = x; }); return m; };
  const narrow = () => !!(w.matchMedia && w.matchMedia('(max-width: 720px)').matches);

  // ---------------------------------------------------------------- ET clock
  function etParts(now) {
    const f = new Intl.DateTimeFormat('en-US', { timeZone: ET, weekday: 'short', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' });
    const p = {}; f.formatToParts(now).forEach((x) => { p[x.type] = x.value; });
    return { date: p.year + '-' + p.month + '-' + p.day, weekday: WD.indexOf(p.weekday), hour: (+p.hour) % 24, minute: +p.minute };
  }
  // Only the publication's versioned XNYS schedule answers session questions.
  // Outside its bounded range, freshness is unknown; no weekday fallback.
  function calendarOf(data) {
    const c = ((data || {}).run || {}).calendar, q = c && c.schedule;
    if (!c || c.exchange !== 'XNYS' || !c.library_version || !q || !Array.isArray(q.sessions)) return null;
    const rows = q.sessions;
    if (!rows.length || rows.some((r, i) => !r.session || !instant(r.opens_at) || !instant(r.closes_at) ||
        !instant(r.completion_at) || !(instant(r.opens_at) < instant(r.closes_at)) ||
        !(instant(r.closes_at) < instant(r.completion_at)) || (i && r.session <= rows[i - 1].session))) return null;
    return { basis: c, start: q.start, through: q.through, rows: rows };
  }
  SCStock.calendarOf = calendarOf;

  // ---------------------------------------------------------------- delivery
  // Where the publication fell against the service's own schedule, as the run
  // wrote it (`run.delivery`, src/delivery.py): read whole or not at all, so a
  // half-written block names no slot and no latency.
  function deliveryOf(data) {
    const b = data && data.run && data.run.delivery;
    const out = { present: false, known: false, sentence: null, slot: null, latency: null, beforeNextOpen: null, policy: null, faults: [] };
    if (b === null || b === undefined) return out;
    out.present = true;
    if (typeof b !== 'object' || Array.isArray(b)) { out.faults.push('run.delivery is neither absent nor an object'); return out; }
    const p = b.policy;
    if (!p || typeof p !== 'object' || Array.isArray(p)) out.faults.push('run.delivery.policy is not an object');
    else {
      if (!clockET(p.primary_et) || !clockET(p.retry_et)) out.faults.push('run.delivery.policy needs primary_et and retry_et as HH:MM');
      if (p.timezone !== ET) out.faults.push('run.delivery.policy.timezone is not the clock this page compares in');
      if (!RECOVERY_WORDS[p.recovery_until]) out.faults.push('run.delivery.policy.recovery_until is not a policy this page knows');
    }
    ['completion_at', 'published_at', 'primary_slot_at', 'retry_slot_at', 'next_open_at'].forEach((k) => {
      if (!instant(b[k])) out.faults.push('run.delivery.' + k + ' is not an ISO-8601 instant with an offset');
    });
    if (!isNum(b.latency_minutes)) out.faults.push('run.delivery.latency_minutes is not a number');
    if (typeof b.before_next_open !== 'boolean') out.faults.push('run.delivery.before_next_open is not a boolean');
    if (SLOTS.indexOf(b.slot) < 0) out.faults.push('run.delivery.slot is not one of ' + SLOTS.join(', '));
    if (!text(b.sentence)) out.faults.push('run.delivery.sentence is empty');
    if (out.faults.length) return out;
    out.known = true; out.sentence = b.sentence; out.slot = b.slot; out.latency = b.latency_minutes; out.beforeNextOpen = b.before_next_open;
    out.policy = { primaryEt: p.primary_et, retryEt: p.retry_et, recoveryUntil: p.recovery_until };
    return out;
  }
  SCStock.deliveryOf = deliveryOf;
  SCStock.RECOVERY_WORDS = RECOVERY_WORDS;
  // which of the service's slots the ET clock has passed on the night the
  // expected session's run is due: compared as ET wall clock through etParts(),
  // as every DATE comparison on this page is, against the policy's HH:MM words
  function slotPhase(dv, et, expected) {
    if (!dv.known) return null;
    const mins = (hhmm) => { const m = /^(\d\d):(\d\d)$/.exec(String(hhmm)); return (+m[1]) * 60 + (+m[2]); };
    const now = et.hour * 60 + et.minute;
    if (et.date < expected || (et.date === expected && now < mins(dv.policy.primaryEt))) return 'before_primary';
    if (et.date === expected && now < mins(dv.policy.retryEt)) return 'after_primary';
    return 'after_retry';
  }

  // ---------------------------------------------------------------- status
  function status(data, now) {
    const run = (data && data.run) || {};
    const at = now || new Date(), et = etParts(at), cal = calendarOf(data);
    const recordFor = run.expected_session || run.session || null;
    const session = run.session || null, sessionWords = session ? dateWords(session) : 'no session';
    if (run.status === 'failed' || !recordFor) return { expected: null, behind: null, session: session, state: 'failed', chip: 'no verdict', tone: 'danger', sentence: 'The run did not finish; nothing below is a verdict. Check the run log.' };
    if (!cal || et.date < cal.start || et.date > cal.through || recordFor < cal.start || recordFor > cal.through) {
      return { expected: null, behind: null, session: session, state: 'unknown', chip: 'calendar unavailable', tone: 'warn',
        sentence: 'This record has no exchange-calendar evidence covering this date. Freshness is unknown; research only. Its original timing is preserved.' };
    }
    const completed = cal.rows.filter((r) => instant(r.completion_at) <= at);
    const expected = completed.length ? completed[completed.length - 1].session : null;
    if (!expected || recordFor > expected) return { expected: expected, behind: null, session: session, state: 'unknown', chip: 'session not completed', tone: 'warn',
      sentence: 'The measured session is later than the calendar’s most recent completed session at this clock. Research only.' };
    const behind = recordFor && expected ? cal.rows.filter((r) => r.session > recordFor && r.session <= expected).length : 99;
    const today = cal.rows.find((r) => r.session === et.date);
    const base = { expected: expected, behind: behind, session: session };
    if (!recordFor || run.status === 'failed') {
      return Object.assign(base, { state: 'failed', chip: 'no verdict', tone: 'danger', sentence: 'The run did not finish; nothing below is a verdict. Check the run log.' });
    }
    if (behind >= 2) {
      return Object.assign(base, { state: 'stale2', chip: 'STALE · ' + behind + ' sessions behind', tone: 'danger', keepCase: true,
        sentence: 'The run has not published for ' + behind + ' sessions. Something is broken — check the run log; nothing below is a current plan.' });
    }
    if (behind === 1) {
      // The service's own recovery window decides pending against stale: the
      // evening guard admits a delayed or retried run for a missed session until
      // the NEXT session opens (evening.yml; rehearsed in tools/recovery_rehearsal.py),
      // so until that instant the session is pending, however late the clock
      // is, and after it the session will not be published. The instant is the
      // record's own calendar's; the slot words are its archived policy's.
      const idx = cal.rows.findIndex((r) => r.session === expected);
      const nextRow = idx >= 0 ? cal.rows[idx + 1] : null;
      const nextOpen = nextRow ? instant(nextRow.opens_at) : null;
      if (nextOpen && at < nextOpen) {
        const dv = deliveryOf(data), slot = slotPhase(dv, et, expected);
        const plans = 'What is below is ' + sessionWords + '’s plan — do not treat it as a new signal.';
        const until = 'until ' + dateWords(nextRow.session) + ' opens (' + timeET(nextRow.opens_at) + ')';
        let chip = 'tonight’s run pending', sentence;
        if (slot === 'before_primary') {
          sentence = 'Tonight’s run has not published yet; its first scheduled slot is ' + clockET(dv.policy.primaryEt) + '. ' + plans;
        } else if (slot === 'after_primary') {
          sentence = 'Tonight’s run has not published yet. Its ' + clockET(dv.policy.primaryEt) + ' slot has passed without a publication; the retry slot is ' + clockET(dv.policy.retryEt) + '. ' + plans;
        } else if (slot === 'after_retry') {
          chip = 'run pending · past both slots';
          sentence = 'No publication yet for ' + dateWords(expected) + '. Both scheduled slots (' + clockET(dv.policy.primaryEt) + ', ' + clockET(dv.policy.retryEt) +
            ') have passed; a delayed run can still publish it ' + until + ', after which it will not — check the run log. ' + plans;
        } else {
          sentence = 'The run for ' + dateWords(expected) + ' has not published yet; a delayed run can still publish it ' + until +
            '. This record does not carry the service’s schedule, so no slot is named. ' + plans;
        }
        return Object.assign(base, { state: 'pending', chip: chip, tone: 'info', slot: slot, sentence: sentence,
          recoverUntil: nextRow.opens_at, nextSession: nextRow.session });
      }
      return Object.assign(base, { state: 'stale1', chip: 'STALE · 1 session behind', tone: 'warn', keepCase: true,
        sentence: 'No run published for ' + dateWords(expected) +
          (nextRow ? ', and the service’s recovery window for it ended when ' + dateWords(nextRow.session) + ' opened (' + timeET(nextRow.opens_at) + '): it will not be published now' : '') +
          '. The calendar expected a session; check the run log. Do not place these orders.' });
    }
    if (!today && behind === 0 && run.status !== 'degraded') {
      return Object.assign(base, { state: 'closed', chip: 'market closed', tone: 'neutral',
        sentence: sessionWords + '’s plans stand; the market was closed on ' + dateWords(et.date) + ' on the recorded XNYS schedule. The next applicable session is ' + dateWords(cal.basis.applicable_session) + '.' });
    }
    if (run.status === 'degraded' || (run.problems && run.problems.length)) {
      const kinds = (run.problems || []).map((p) => p && p.kind).filter((k) => PROBLEMS[k]);
      return Object.assign(base, { state: 'degraded', chip: 'degraded · ' + dateShort(session), tone: 'warn',
        sentence: kinds.length ? kinds.map((k) => PROBLEMS[k]).join(' ') : 'The run published with a problem it did not name.', problems: kinds });
    }
    return Object.assign(base, { state: 'fresh', chip: 'fresh · ' + dateShort(session), tone: 'good', sentence: '' });
  }
  SCStock.status = status;
  SCStock.PROBLEM_SENTENCES = PROBLEMS;
  // a page in one of these states offers no order: the tickets are withheld from the reader's hand
  const BLOCKED = ['stale1', 'stale2', 'pending', 'failed', 'unknown'];
  const blocked = (st) => BLOCKED.indexOf(st.state) >= 0;

  // ---------------------------------------------------------------- the two clocks
  // A record carries two different facts about time, and `status()` above is
  // only the first of them: is this the newest record, and did the run
  // finish? PUBLICATION. The second is which session the published plans are
  // FOR and whether that session's entry window is still ahead, running or
  // over: ACTION TIMING, and nothing above knows it. A record can be
  // perfectly fresh and its window three hours gone; the page used to print
  // the first as though it settled the second, and told a reader at eleven
  // o'clock to place orders "before 9:28 AM".
  //
  // The run serializes the window (`run.timing`, src/timing.py) so the page
  // never reads a deadline out of an English instruction and never writes a
  // UTC offset of its own: the instants arrive with their offsets, and where
  // only a DATE is available the comparison is made in ET wall-clock terms
  // through `etParts()`, which asks the browser's own tz database.
  const PHASE_WORDS = { upcoming: 'upcoming', open: 'in progress', ended: 'ended', unknown: 'unavailable' };
  const PHASE_TONE = { upcoming: 'brand', open: 'good', ended: 'neutral', unknown: 'warn' };
  // one sentence per src/timing.py LIMITS key (tests/test_docs.py holds the two lists equal)
  const TIMING_LIMITS = {
    no_holiday_calendar: 'This historical record used weekday arithmetic without a holiday calendar; its original applicable date may be wrong.',
    regular_hours_assumed: 'This historical record assumed regular hours; shortened-session hours were not established.',
    exchange_schedule_may_change: 'Exchange schedules can change after publication; this record preserves the XNYS authority and version used.'
  };

  function instant(value) {
    if (typeof value !== 'string' || !value) return null;
    // an instant without an offset would be a different moment on every desk
    if (!/[+-]\d\d:?\d\d$|Z$/.test(value)) return null;
    const t = Date.parse(value);
    return isFinite(t) ? new Date(t) : null;
  }
  // The record's own timing block, read once and never inferred, and held to
  // its shape one level in -- the class this repository produces most often is
  // a structure read off disk whose shape nothing checked until a consumer
  // broke. A HALF-written window is worse than none: the page would compare
  // against it and get an answer. `faults` names what is wrong (empty for a
  // record that simply has no block, which is every record published before
  // the field existed), and `known` is false either way.
  function timingOf(data) {
    const t = (data && data.run && data.run.timing);
    const out = { known: false, present: false, faults: [], session: null, opens: null, cutoff: null,
      prepareBy: null, closes: null,
      window: ((((data || {}).rules || {}).plan || {}).entry_window) || 'entry window',
      windowMinutes: null, closedSession: null, basis: null, limits: [], et: {} };
    if (t === null || t === undefined) return out;
    out.present = true;
    if (typeof t !== 'object' || Array.isArray(t)) { out.faults.push('run.timing is neither absent nor an object'); return out; }
    out.session = text(t.applicable_session) ? t.applicable_session : null;
    out.opens = instant(t.opens_at); out.cutoff = instant(t.cutoff_at);
    out.prepareBy = instant(t.prepare_by); out.closes = instant(t.closes_at);
    out.closedSession = text(t.closed_session) ? t.closed_session : null;
    out.basis = text(t.basis) ? t.basis : null;
    out.limits = (t.limits || []).filter((k) => TIMING_LIMITS[k]);
    out.et = { opens: text(t.opens_et) ? t.opens_et : null, cutoff: text(t.cutoff_et) ? t.cutoff_et : null,
      prepareBy: text(t.prepare_by_et) ? t.prepare_by_et : null };
    if (text(t.window)) out.window = t.window;
    if (isNum(t.window_minutes)) out.windowMinutes = t.window_minutes;
    const day = (iso) => /^\d{4}-\d\d-\d\d$/.test(String(iso || ''));
    if (!day(out.session)) out.faults.push('run.timing.applicable_session is not a YYYY-MM-DD date');
    if (!day(t.measured_session)) out.faults.push('run.timing.measured_session is not a YYYY-MM-DD date');
    else if (day(out.session) && out.session <= t.measured_session) out.faults.push('run.timing.applicable_session is not after its measured_session');
    ['opens_at', 'cutoff_at', 'prepare_by', 'closes_at'].forEach((k) => {
      if (!instant(t[k])) out.faults.push('run.timing.' + k + ' is not an ISO-8601 instant with an offset');
    });
    if (out.opens && out.cutoff && out.cutoff <= out.opens) out.faults.push('run.timing.cutoff_at is not after its opens_at, so the window has no width');
    // the instant is serialized in market time, so its own date prefix is the
    // session it belongs to -- no zone arithmetic to get this wrong
    if (out.opens && day(out.session) && String(t.opens_at).slice(0, 10) !== out.session) out.faults.push('run.timing.opens_at is not on its own applicable_session');
    if (!clockET(t.opens_et) || !clockET(t.cutoff_et)) out.faults.push('run.timing needs opens_et and cutoff_et as HH:MM');
    if (!text(t.window) || !isNum(t.window_minutes)) out.faults.push('run.timing needs the window’s words and its whole number of minutes');
    if (!text(t.basis)) out.faults.push('run.timing.basis is missing');
    if (!Array.isArray(t.limits)) out.faults.push('run.timing.limits is not a list');
    out.known = !out.faults.length;
    return out;
  }
  // the shape check on its own, for a record offered to the page by an update
  // check: a block that IS there and is broken refuses the whole load, because
  // a run that wrote it wrong wrote something else wrong too
  const timingFaults = (data) => timingOf(data).faults;
  SCStock.timingFaults = timingFaults;
  // the same rule src/timing.py `phase()` pins: open from the bell up to but
  // NOT including the cutoff, because the window is the first N minutes and
  // at the cutoff the last of them is over
  function phaseOf(tm, now) {
    if (!tm || !tm.known) return 'unknown';
    const t = (now || new Date()).getTime();
    if (t < tm.opens.getTime()) return 'upcoming';
    return t < tm.cutoff.getTime() ? 'open' : 'ended';
  }
  const clockET = (hhmm, suffix) => { const m = /^(\d\d):(\d\d)$/.exec(String(hhmm || '')); if (!m) return null;
    const h = +m[1]; return ((h % 12) || 12) + ':' + m[2] + (suffix === false ? '' : (h < 12 ? ' AM' : ' PM') + ' ET'); };
  // "9:30-10:00 AM ET", the meridiem and the zone said once when both share them
  function windowWords(tm) {
    const a = tm.et.opens, b = tm.et.cutoff;
    if (!a || !b) return '—';
    const half = (s) => (+s.slice(0, 2)) < 12;
    return half(a) === half(b) ? clockET(a, false) + '\u2013' + clockET(b) : clockET(a) + '\u2013' + clockET(b);
  }

  // THE one answer to "may the reader act on tonight's tickets now?", and the
  // only place any surface asks it. Three different things can refuse, and
  // each keeps its own voice so the page never gives the wrong reason:
  //
  //   publication — stale, pending, failed: there is no current record
  //   timing      — the window is over, or the record does not say when it is
  //   the record  — red breadth, a withheld ticket, no whole share
  //
  // Timing NARROWS and never widens. `offered` is false whenever publication
  // says so, whatever the clock; a window that is open cannot make a stale
  // page actionable, and `unknown` is research only, never permission.
  function availability(data, now) {
    const at = now || new Date();
    const pub = status(data, now), tm = timingOf(data), ph = phaseOf(tm, at);
    const pubBlocked = blocked(pub);
    const timingBlocked = ph === 'ended' || ph === 'unknown';
    const av = { at: at, pub: pub, timing: tm, phase: ph, pubBlocked: pubBlocked, timingBlocked: timingBlocked,
      offered: !pubBlocked && !timingBlocked, reason: '', lead: '', word: PHASE_WORDS[ph], tone: PHASE_TONE[ph] };
    if (pubBlocked) {
      av.reason = 'The page is ' + stateWords(pub) + '. ' + sentence(pub.sentence);
      av.lead = 'not offered';
    } else if (ph === 'ended') {
      av.reason = 'The entry window for ' + dateWords(tm.session) + ' ended at ' + timeET(tm.cutoff.toISOString()) +
        '. The setup, its evidence and the ticket the record published stay readable; this is history now, not an order to place.';
      av.lead = 'window ended';
    } else if (ph === 'unknown') {
      av.reason = 'Entry timing unavailable — research only. This record does not say which session its plans are for, so the page will not name a deadline for them.';
      av.lead = 'timing unavailable';
    }
    return av;
  }
  SCStock.availability = availability;
  SCStock.timingOf = timingOf;

  // ---------------------------------------------------------------- masthead
  function renderStatus(data, st) {
    const slot = clear($('status-slot'));
    slot.appendChild(chip(st.chip, st.tone, st.keepCase));
    const line = clear($('status-line'));
    if (!st.sentence) { line.hidden = true; return; }
    const alarm = st.state !== 'closed';
    const block = el('div', { 'class': (alarm ? 'sc-notice' : 'sc-callout sc-callout--core') + ' ss-notice', 'data-state': st.state, role: alarm ? 'alert' : null });
    block.appendChild(el('div', { 'class': alarm ? 'sc-eyebrow' : 'sc-callout__label', text: st.state === 'degraded' ? 'degraded' : st.state === 'closed' ? 'market closed' : st.state === 'pending' ? 'pending' : st.state === 'failed' ? 'no verdict' : st.state === 'unknown' ? 'calendar unavailable' : 'stale' }));
    if (st.state === 'degraded') {
      (st.problems && st.problems.length ? st.problems : [null]).forEach((k) => block.appendChild(el('p', { text: k ? PROBLEMS[k] : st.sentence })));
    } else {
      const p = el('p');
      const parts = st.sentence.split('check the run log');
      p.appendChild(d.createTextNode(parts[0]));
      if (parts.length > 1) {
        p.appendChild(el('a', { href: RUNS_URL, target: '_blank', rel: 'noopener', text: 'check the run log' }));
        p.appendChild(d.createTextNode(parts[1]));
      }
      block.appendChild(p);
      if (parts.length > 1) block.appendChild(el('p', { 'class': 'ss-runlog', id: 'runlog', hidden: '' }));
    }
    line.appendChild(block);
    line.hidden = false;
  }

  // ---------------------------------------------------------------- the market, in a line
  function renderMarketBar(data, st) {
    const run = data.run || {}, cover = data.cover || {}, b = data.breadth || {}, reg = b.regime || {};
    // A reconciled completed selection can clarify the current reader-wait
    // headline; the dated original stays inspectable below. Ended or blocked
    // records keep their headline verbatim under the archived-verdict label:
    // their "Trade tomorrow." referred to the session the evening run named,
    // not a new instruction for the day the reader opens this page.
    const asPublished = av.phase === 'ended' || av.pubBlocked;
    $('cover-eyebrow').textContent = 'spicystock · ' + (run.session || '—') + ' · evening run' +
      (asPublished ? ' · the verdict as published' : '');
    $('cover-h1').textContent = cover.h1 || 'No verdict.';
    const selection = reviewSelectionFacts(data), review = selection && selection.detail;
    const readerWait = cover.h1 === READER_WAIT_H1;
    if (review && review.verdict === 'complete' && review.requested > 0 && !asPublished &&
        ['green', 'yellow'].includes(reg.verdict) && run.session_state === 'open' &&
        data.bursts.length > 0 && Array.isArray(data.trades) && data.trades.length === 0 && readerWait) {
      $('cover-h1').textContent = 'No new burst tickets. Selected ' + (review.opportunity ? '' : 'research ') + 'reviews complete.';
    }
    // The selection facts answer the reader-wait headline, so the cover carries
    // them only under it, as one collapsed line: any other night would lose its
    // stages and first stock below the first screen to a claim it never made,
    // and the Morning desk and Method hold the same facts for every record. The
    // dated original headline stays inside, beside the measured summary.
    let box = $('cover-review-box');
    if (!box) {
      box = el('details', { id: 'cover-review-box', 'class': 'ss-market__review' }, [
        el('summary', { id: 'cover-review-summary' }),
        el('p', { id: 'cover-review', 'class': 'sc-hint', 'data-review-selection': 'cover' }),
        el('p', { 'class': 'sc-hint' }, [el('strong', { id: 'cover-published-label' }), el('span', { text: ': ' }), el('span', { id: 'cover-published' })])]);
      $('cover-dek').after(box);
    }
    box.hidden = !readerWait;
    box.setAttribute('data-review-state', review ? 'reconciled' : 'unknown');
    $('cover-review-summary').textContent = review ? 'Chart reviews: ' +
      (review.requested ? num(review.accepted) + ' of ' + num(review.requested) + ' selected accepted' : 'none selected') +
      ' · ' + num(review.unreviewedQuality) + ' ' + review.unreviewedWord + ' not reviewed' : 'Chart reviews: selection not reconciled for this record';
    $('cover-review').textContent = review ? review.summary : 'Review selection and selected-batch completion are not reconciled for this record; the original verdict is shown.';
    $('cover-published-label').textContent = 'Original published verdict · ' + (run.session || 'session unknown');
    $('cover-published').textContent = (cover.h1 || 'No verdict recorded.') + ' ' + (cover.dek || 'No summary recorded.');
    const warning = inputWarning(run), cov = run.coverage || {}, a = cov.acceptance || {}, tol = tolerance(run);
    // the stale tail and the stocks with no bar before the session in the request window,
    // counted as the record counted them, then the one verdict the tolerance gave both
    const firstN = firstCount(tol), tail = [cov.stale ? num(cov.stale) + (cov.stale === 1 ? ' fetched frame was stale' : ' fetched frames were stale') : '',
      firstN ? num(firstN) + (firstN === 1 ? ' stock had no bar before ' : ' stocks had no bar before ') + dateWords(tol.evaluated) : ''].filter(Boolean);
    $('cover-dek').textContent = 'Found ' + num(run.bursts) + ' burst candidates. ' +
      (cov.version ? num(a.ready_stocks) + ' of ' + num(a.intended_stocks) + ' intended stocks had usable session bars.' +
        (a.status !== 'ok' ? ' Incomplete coverage.' : '') +
        (tail.length ? ' ' + tail.join('; ') + (tol && tol.verdict === 'tolerated' ? ', within the recorded tolerance.' : '.') : '') : warning);
    $('cover-original').textContent = 'Original published verdict · ' + (run.session || 'session unknown') + ': ' +
      (cover.h1 || 'not recorded') + ' ' + (cover.dek || 'No summary recorded.');
    // the coverage sentence the run stored, then the stale stocks by name, then
    // what the previous publication's stale stocks turned out to be: each the record's own words
    const follow = text((run.stale_followup || {}).sentence);
    // and which of the stale stocks the seed alone asked for, in the record's words
    const seedSaid = text((run.seed_stale || {}).sentence);
    $('cover-coverage').textContent = (warning || 'The record reports complete input coverage.') +
      (tol && Array.isArray(tol.names) && tol.names.length && cov.stale ? ' Without a ' + dateWords(tol.evaluated) + ' bar: ' + tol.names.join(', ') + '.' : '') +
      (firstNames(tol) ? ' No bar before ' + dateWords(tol.evaluated) + ' in the request window: ' + firstNames(tol).join(', ') + '.' : '') +
      (seedSaid ? ' ' + seedSaid : '') +
      (follow ? ' ' + follow : '');
    const facts = clear($('market-facts'));
    // the chip sits beside the LABEL, not after the value: it qualifies that
    // fact and says so by where it is, and the fact is two rows rather than
    // three -- which is what keeps the workspace on the first screen at 390 px
    const fact = (dt, kids, key, tag) => facts.appendChild(el('div', { 'data-fact': key || dt }, [
      el('dt', null, [el('span', { text: dt }), tag || null]), el('dd', null, kids)]));
    // The regime belongs to the VERDICT, which is what the h1 and the dek are:
    // the two facts beside them are about time, and a third about the market
    // both read as one list and cost the workspace its place on a phone.
    const size = reg.size_multiplier;
    const sizeWords = size === 1 ? 'full size' : size === 0 ? 'no new longs' : isNum(size) ? 'size at ' + (size * 100).toFixed(0) + '%' : '';
    const regimeLine = clear($('cover-regime'));
    if (HOME) renderLight(regimeLine, data, sizeWords);
    else {
      regimeLine.appendChild(chip((reg.verdict || 'unknown').toUpperCase(), REGIME_TONE[reg.verdict] || 'neutral', true));
      regimeLine.appendChild(el('span', { text: sizeWords + (isNum(b.ratio_10d) ? ' · 10-day ratio ' + plain(b.ratio_10d) : '') }));
    }
    regimeLine.appendChild(help('market', 'Market'));
    // The two facts, apart. "data through" is what was measured and when it
    // was published; the publication chip belongs HERE and covers this line
    // alone. "plan for" is the session the plans are for and where its entry
    // window stands, which no freshness chip can answer.
    const publishedAt = HOME && HOME.clockCT(run.published_at) ? HOME.clockCT(run.published_at) + ' CT' : timeET(run.published_at);
    fact(HOME ? 'evening' : 'data through', [el('span', { text: dateWords(run.session) + (run.session_state === 'closed' ? ' · closed on ' + dateWords(run.expected_session) : '') + ' · published ' + publishedAt })],
      'data', chip(st.chip, st.tone, st.keepCase));
    const tm = av.timing;
    fact('plan for', [el('span', { text: tm.known ? dateWords(tm.session) + ' · window ' + windowWords(tm) + (HOME ? ' (' + HOME.clockCT(tm.opens.toISOString()) + ' CT)' : '') : 'not recorded' })],
      'plan', chip(tm.known ? 'entry window ' + PHASE_WORDS[av.phase] : 'entry timing unavailable', tm.known ? PHASE_TONE[av.phase] : 'warn'));
    if (SCStock.confirm && !demo) {
      const m = SCStock.confirm.summary(STAGES.flatMap((s) => model.stages[s]).filter((c) => c.status === 'ticket'));
      fact('morning check', [el('span', { text: m.text })], 'morning', chip(m.word, m.tone));
    }
    if (HOME) {
      const bars = HOME.bars(run), dir = HOME.directory(run, dateWords);
      const plainOr = (x) => [x.tone ? chip(x.text, x.tone, true) : el('span', { text: x.text })];
      fact('bars', plainOr(bars), 'bars'); fact('Nasdaq list', plainOr(dir), 'directory');
    }
    $('cover-coverage').appendChild(help('data', 'Session & coverage'));
    $('cover-coverage').appendChild(help('window', 'Entry timing'));
    renderRefresh();
    const notice = $('demo-notice');
    if (notice) {
      clear(notice);
      if (demo) notice.appendChild(el('div', { 'class': 'sc-notice ss-demo', role: 'note' }, [el('p', { text: 'Do not trade sample data · offline fixture ' + String(data.fixture) + '.' })]));
      notice.hidden = !demo;
    }
    // the record's own call to action (Tomorrow's orders / Open model plans),
    // falling back to the model plans on a page that offers no order
    const links = clear($('market-links'));
    const offered = !!(av && av.offered), label = offered ? (cover.action_label || 'Open model plans') : 'Open model plans', target = offered ? (cover.action_target || '#hold') : '#hold';
    links.appendChild(el('a', { 'class': 'sc-link--quiet', id: 'cover-action', href: target, text: label }));
    // the two views these reach, spelled as the nav spells them: one line at
    // 390 px, which is what leaves room for the update control beside them
    links.appendChild(el('a', { 'class': 'sc-link--quiet', href: '#/market', text: 'market' }));
    links.appendChild(el('a', { 'class': 'sc-link--quiet', href: '#/method', text: 'method' }));
  }

  // the light, its date and size, the six numbers behind it, and whether the
  // go-live gate still holds the night to paper: each a field the run wrote
  function renderLight(line, data, sizeWords) {
    const b = data.breadth || {}, verdict = String((b.regime || {}).verdict || 'unknown');
    $('light').setAttribute('data-light', ['green', 'yellow', 'red'].indexOf(verdict) >= 0 ? verdict : 'unknown');
    line.appendChild(el('span', { 'class': 'ss-light__dot', 'aria-hidden': 'true' }));
    line.appendChild(el('strong', { 'class': 'ss-light__word', text: verdict.toUpperCase() }));
    line.appendChild(el('span', { 'class': 'ss-light__day', text: dateWords(b.date || (data.run || {}).session) + (sizeWords ? ' · ' + sizeWords : '') }));
    const g = HOME.gate(data.run || {}), box = clear($('light-gate'));
    box.appendChild(el('a', { 'class': 'ss-gate__link', href: '#/record', title: 'The go-live gate, in Record' }, [chip(g.ready ? 'go-live ready' : 'paper only', g.ready ? 'good' : 'neutral')]));
    if (g.criteria.length) box.appendChild(el('ul', null, g.criteria.map((c) => el('li', { 'data-met': String(c.met), text: (c.met ? '✓ ' : '✗ ') + c.text }))));
    const nums = clear($('light-numbers'));
    HOME.numbers(b).forEach((n) => nums.appendChild(el('div', null, [el('dt', { text: n[0] }), el('dd', { text: n[1] })])));
  }

  function barBasis(run) {
    const b = (run || {}).input_basis || {};
    return b.adjustment === 'split' ? 'split-adjusted (not dividend-adjusted)' : 'adjustment basis not recorded';
  }
  // the stale tolerance block a run wrote, or null for a record made before it
  // existed; the page reads its verdict and its words, and decides nothing
  function tolerance(run) {
    const t = (run || {}).input_tolerance;
    return t && typeof t === 'object' && typeof t.verdict === 'string' ? t : null;
  }
  // the stocks with no bar before the evaluated session in the request window, which the
  // block's third version counts beside the stale tail: a count of 0 for any
  // other block, and the names only when the record carried them
  function firstCount(tol) {
    const n = tol && tol.first_session_stocks;
    return tol && isNum(tol.version) && tol.version >= 3 && Number.isInteger(n) && n > 0 ? n : 0;
  }
  function firstNames(tol) {
    const names = firstCount(tol) ? tol.first_sessions : null;
    return Array.isArray(names) && names.length && names.every((n) => typeof n === 'string') ? names : null;
  }
  const TOLERANCE_WORDS = { other_exceptions: 'other gaps beside the stale frames',
    over_limit: 'more stale stocks than the limit', open_plan: 'an open model plan among them' };
  // a frame too far back, in the words of the rule the record archived: the first
  // version held every stale frame to the previous session; the second to a bound
  function toleranceWords(reason, data, tol) {
    if (reason === 'over_limit' && firstCount(tol)) return 'more stale stocks and stocks with no earlier bar than the limit';
    if (reason !== 'behind_more') return TOLERANCE_WORDS[reason] || words(reason);
    const n = ((data.rules || {}).pipeline || {}).stale_sessions_max;
    return isNum(n) ? 'not every stale frame ends within the ' + plain(n) + ' sessions before it on a readable date'
      : 'not every stale frame ends on the previous session';
  }
  function inputWarning(run) {
    const cov = (run || {}).coverage || {}, a = cov.acceptance || {}, tol = tolerance(run);
    if (!cov.version) return 'Input completeness was not recorded for this publication; an empty result does not establish that no setups existed.';
    if (a.status === 'ok') return '';
    if (tol && text(tol.sentence)) return tol.sentence;
    return 'Incomplete input coverage: ' + num(a.ready_stocks) + ' of ' + num(a.intended_stocks) +
      ' intended stocks had usable session bars. ' + num(cov.unfetched_budget) + ' fetch names were never attempted ' +
      '(fetch counts include the benchmark); stocks excluded by capacity: ' + num(a.capacity_excluded) + '; ' + num(cov.errors) +
      ' scan/quality errors occurred. Results describe only the evaluated subset.';
  }

  // A null plan does not identify a stage. Only a matching archived early
  // gate plus an explicit unattempted planning receipt establishes a skip.
  // Old/unknown policies are never upgraded to today's reader prerequisite.
  function planningWaitReasons(c, data) {
    const b = c.row, p = c.plan, e = b.evidence || {}, gate = e.gate || {}, planning = e.planning || {};
    const reasons = [], rules = ((data.rules || {}).pipeline || {}), reg = (data.breadth || {}).regime || {};
    const error = text(planning.error) || (gate.reason === 'plan_error'
      ? text(gate.detail) || 'the producer recorded a planner error without further detail' : '');
    if (p) {
      if (p.eligible === false) reasons.push('Plan produced but ineligible: ' + (text(p.reason) || 'the refusal reason is unavailable.'));
      else if (p.action === 'refused') reasons.push('Plan produced but withheld: ' + (text(p.reason) || 'the refusal reason is unavailable.'));
      if (isNum(p.shares)) reasons.push('Whole-share size: ' + plain(p.shares) + ' recorded under the published account assumptions.');
      if (p.action === 'no_new_longs') reasons.push('Plan permission: ' + (text(p.reason) || 'the recorded action permits no new longs.'));
    } else if (error) {
      reasons.push('Planning failed: ' + error + '. No executable levels were published; successful structural and sizing checks are not established.');
    } else if (planning.inputs && typeof planning.inputs === 'object' && !Array.isArray(planning.inputs)) {
      reasons.push('Planning was attempted, but its outcome is unavailable in this record. No executable levels were published.');
    } else {
      const allowed = reg.verdict === 'yellow' ? rules.yellow_grades : rules.trade_grades;
      const skips = {
        regime_gate: reg.verdict === 'red' || (reg.verdict === 'yellow' && Array.isArray(allowed) && !allowed.includes(b.grade)),
        quality_grade: Array.isArray(allowed) && !allowed.includes(b.grade),
        quality_veto: (b.vetoes || []).length > 0,
        route_not_admitted: !!(data.rules || {}).admission && admissionOf(b).admitted === false,
        reader_coverage: rules.reader_policy === 'accepted_required_v1' && readerCoverage(b).state !== 'accepted'
      };
      const labels = { regime_gate: 'market gate', quality_grade: 'quality-grade gate', quality_veto: 'quality veto', route_not_admitted: 'discovery admission gate', reader_coverage: 'accepted reader review prerequisite' };
      const skipped = e.version === 1 && planning.inputs === null && planning.error === null && skips[gate.reason];
      reasons.push(skipped
        ? 'Planning skipped at the recorded ' + labels[gate.reason] + '. Structural stop, whole-share size and allocation were not evaluated in this published plan path. No executable levels were published.'
        : 'Planning evidence unavailable: this record does not establish whether structural-stop or sizing checks were skipped, failed or completed. No executable levels were published.');
    }
    const cut = c.cut || (['slot_cap', 'equity', 'no_shares', 'withheld', 'no_new_longs'].includes(gate.reason) ? { kind: gate.reason, reason: gate.detail } : null);
    if (cut) reasons.push('Allocation: ' + (text(cut.reason) || CUT_WORDS[cut.kind] || words(cut.kind)) + '.');
    else if (p && c.status !== 'ticket') reasons.push('Allocation outcome: no ticket or allocation refusal was recorded for this candidate.');
    return reasons;
  }

  // Completion is a market-data buffer, not the evening publication time.
  // Use the existing status authority's pending/stale boundary; never mirror
  // a workflow cron here or promise when a future run will finish.
  function evaluationExplanation(data, at) {
    const run = data.run || {}, pub = status(data, at), cal = calendarOf(data);
    const published = instant(run.published_at);
    const lead = 'Next step: wait for a later validated record and inspect its gates again. ';
    const tail = ' Check for updates to re-read the publication. The next publication time is not established here; this page does not monitor prices or place orders.';
    if (pub.state === 'failed') return lead + 'The loaded run failed to provide a completed verdict. Check the run log; we cannot establish the next evaluation.' + tail;
    if (pub.state === 'unknown' || !cal) return lead + 'Archived calendar evidence is insufficient at this clock; we cannot establish the next evaluation session.' + tail;
    if (!published || published > at) return lead + 'Publication timing evidence is insufficient at this clock; we cannot establish the next evaluation.' + tail;
    const loaded = 'Loaded publication: ' + run.session + (pub.state === 'degraded' ? ' (degraded).' : '.');
    if (pub.state === 'pending') {
      // the recovery window is the calendar's and every pending record has it; the
      // slot clause is the record's archived policy's, and a record without one names no slot
      const late = pub.slot === 'after_retry';
      return lead + loaded + ' The ' + pub.expected + ' session has completed its market-data buffer and is awaiting its evening evaluation in the loaded record.' +
        (late ? ' Both scheduled evening slots have passed without its publication.' : '') +
        (pub.recoverUntil ? ' A delayed run can still publish it until ' + pub.nextSession + ' opens (' + timeET(pub.recoverUntil) + '), after which it will not be published' + (late ? '; check the run log.' : '.') : '') + tail;
    }
    if (pub.state === 'stale1' || pub.state === 'stale2') return lead + loaded + ' No publication for the completed ' + pub.expected + ' session is loaded. It may be delayed, missing or failed; check the run log. We cannot establish the next evaluation time.' + tail;
    const next = cal.rows.find(r => r.session > run.session);
    if (!next) return lead + loaded + ' The next market session is outside this archived calendar; we cannot establish the next evaluation session.' + tail;
    if (instant(next.closes_at) <= at) return lead + loaded + ' The ' + next.session + ' market session has closed; its market-data buffer has not completed. Its after-close evaluation has not published.' + tail;
    if (instant(next.opens_at) <= at) return lead + loaded + ' The ' + next.session + ' market session is still in progress. Its after-close evaluation has not published.' + tail;
    return lead + loaded + ' The next market session in the archived XNYS calendar is ' + next.session + '. Its after-close evaluation is still ahead.' + tail;
  }
  function refreshDecisionEvaluation(data, at) {
    const node = $('decision-gates').querySelector('[data-evaluation-next]');
    if (!node) return false;
    const said = evaluationExplanation(data, at);
    if (node.textContent === said) return false;
    node.textContent = said;
    return true;
  }

  // Recorded facts only: this view neither re-grades nor invents an entry band.
  function independentWaitReasons(c, data) {
    const reasons = [], b = c.row, reg = ((data.breadth || {}).regime || {});
    if (reg.verdict === 'red') reasons.push('Market permission: RED prevents new longs.');
    if (c.stage === 'bursts') {
      if ((b.vetoes || []).length) reasons.push('Quality veto: ' + vetoList(b.vetoes, b.quality, data) + '.');
      const grades = listRule(data, reg.verdict === 'yellow' ? 'yellow_grades' : 'trade_grades', reg.verdict === 'yellow' ? ['A+'] : ['A+', 'A']);
      if (!grades.includes(b.grade)) reasons.push('Final quality: ' + (b.grade || 'unknown') + '; the quality gate requires ' + grades.join('/') + ' before market permission.');
      const review = readerCoverage(b);
      if (review.state !== 'accepted') reasons.push('Review: ' + review.detail);
      if (review.state !== 'accepted' && ((b.claude || {}).error || '').includes('ReaderAuthorityError: evidence outside criterion authority')) {
        reasons.push('Recorded review rejection: a finding cited evidence outside the permitted criterion. A later valid review is required; this reply remains rejected.');
      }
    }
    reasons.push(...planningWaitReasons(c, data));
    return reasons;
  }

  function renderDecisionGates(data) {
    const slot = $('decision-gates'), rows = data.bursts || [], run = data.run || {};
    const cov = run.coverage || {}, a = cov.acceptance || {}, reg = (data.breadth || {}).regime || {};
    const accepted = rows.filter(b => readerCoverage(b).state === 'accepted');
    const band = listRule(data, 'trade_grades', ['A+', 'A']);
    const qualified = accepted.filter(b => band.includes(b.grade) && !(b.vetoes || []).length);
    const tickets = (data.trades || []).length;
    const settingUp = model ? model.stages['setting-up'] : [];
    const anticipationTickets = settingUp.filter(c => c.status === 'ticket').length;
    slot.hidden = tickets + anticipationTickets > 0;
    if (tickets + anticipationTickets) { clear(slot); return; }
    const host = el('details');
    host.appendChild(el('summary', { 'data-wait-summary': '', text: 'Why wait? Market ' + (reg.verdict || 'unknown').toUpperCase() +
      ' · ' + num(qualified.length) + ' accepted A/A+ · ' + num(accepted.length) + '/' + num((run.reads || {}).requested) + ' reviews accepted' }));
    host.appendChild(el('p', { 'data-population-status': '', text: cov.version
      ? num(a.ready_stocks) + ' of ' + num(a.intended_stocks) + ' intended stocks had session-ready inputs; ' + num(cov.scan_ready) + ' cleared the price filter. ' +
        (a.complete_intended === true ? 'The intended input population is complete. ' : 'The intended input population is incomplete. ') +
        (a.complete_evaluation === true ? 'Processing of the usable subset completed.' : 'Evaluation completeness is not established.')
      : 'Input population completeness is unknown for this record.' }));
    host.appendChild(el('p', { 'data-independent-gates': '', text: 'Independent gates: market ' + (reg.verdict || 'unknown').toUpperCase() +
      '; ' + num(accepted.length) + ' accepted reviews out of ' + num((run.reads || {}).requested) + ' selected; ' + num(qualified.length) +
      ' accepted, non-vetoed candidates in the A/A+ band. ' + num(tickets) + ' reaction tickets published. A completed scan does not grant market permission.' }));
    const top = (data.watchlist || {}).top, known = Array.isArray(top), quiet = settingUp.filter(c => c.quiet).length;
    const anticipation = el('section', { 'data-anticipation-wait': '', 'data-top-count': known ? top.length : 'unknown',
      'data-ticket-count': known ? anticipationTickets : 'unknown', 'data-quiet-count': quiet });
    anticipation.appendChild(el('h3', { 'class': 'sc-eyebrow', text: 'Anticipation baseline' }));
    anticipation.appendChild(el('p', { 'data-anticipation-counts': '', text: known
      ? num(anticipationTickets) + ' recorded tickets among ' + plural(top.length, 'top anticipation setup') + '. ' +
        (quiet ? plural(quiet, 'additional quiet name') + ' appear separately in Setting up. ' : '') + 'These are the original baseline decisions; wider-stop research does not change them.'
      : 'The anticipation shortlist was not recorded; its ticket count and refusal reasons are unknown.' }));
    if (known && top.length) anticipation.appendChild(el('ul', { 'class': 'ss-notes' }, top.map(row => {
      const candidate = settingUp.find(c => c.row === row && !c.quiet), plan = row && row.plan;
      const reason = !plan ? (candidate ? planningWaitReasons(candidate, data)[0] : 'No baseline plan was recorded; its refusal reason is unavailable.')
        : text(plan.reason) || (candidate && text(candidate.reason)) || 'No ticket was recorded; its refusal reason is unavailable.';
      return el('li', { 'data-anticipation-refusal': row && row.ticker || 'unknown' }, [
        el('strong', { text: (row && text(row.ticker) || 'Unknown symbol') + ' — ' }), d.createTextNode(cap(sentence(reason)))
      ]);
    })));
    host.appendChild(anticipation);
    host.appendChild(el('p', { 'class': 'sc-hint', 'data-evaluation-next': '', text: evaluationExplanation(data, nowAt()) }));
    host.appendChild(el('a', { href: '#/record', text: 'What the retained historical sample establishes' }));
    const previous = slot.querySelector('details');
    if (previous) repaint(previous, () => host);
    else slot.appendChild(host);
  }

  // ---------------------------------------------------------------- run strip (the method view)
  function stat(label, value, note, lead) {
    return el('div', { 'class': 'sc-stat' + (lead ? ' sc-stat--lead' : '') }, [
      el('dt', { 'class': 'sc-stat__label', text: label }),
      el('dd', { 'class': 'sc-stat__value', text: value }),
      el('dd', { 'class': 'sc-stat__note', text: note })
    ]);
  }
  function renderStrip(data) {
    const run = data.run || {}, cov = run.coverage || {}, g = run.graded || {}, reads = run.reads || {};
    const strip = clear($('run-strip'));
    strip.appendChild(stat('session', dateWords(run.session), run.session_state === 'closed' ? 'closed on ' + dateWords(run.expected_session) : 'evening run · ' + (run.status || '—')));
    const a = cov.acceptance || {};
    const tol = tolerance(run);
    strip.appendChild(stat('session bars ready', cov.version ? num(a.ready_stocks) + ' of ' + num(a.intended_stocks) : 'not recorded',
      cov.version ? num(cov.measured) + ' measured · ' + num(cov.unfetched_budget) + ' unfetched · ' +
        (tol && tol.verdict === 'tolerated' ? 'incomplete, tolerated' : (a.status || 'unknown')) : 'legacy record; completeness unknown'));
    strip.appendChild(stat('bursts', num(run.bursts), 'Bonde’s median night is ' + BONDE_MEDIAN_NIGHT));
    strip.appendChild(stat('graded', num(g.a) + ' A · ' + num(g.a_plus) + ' A+', num(g.b) + ' B · ' + num(g.c) + ' C · ' + num(g.skip) + ' skip'));
    strip.appendChild(stat('claude', num(reads.done) + ' of ' + num(reads.requested) + ' read', readsNote(reads)));
    const dv = deliveryOf(data);
    strip.appendChild(stat('published', timeET(run.published_at), (dv.known ? num(dv.latency) + ' min after completion · ' : '') + 'email ' + (run.email || '—')));
  }
  // the chart reader's shortfall by cause, in the record's own counts; a record
  // made before the reads carried causes keeps the note it was published under
  const READ_CAUSES = { refused: 'refused', format: 'unreadable', account: 'unread (account refused)', credit: 'unread (credit balance too low)', request: 'unread (request refused by the API)', transport: 'without a reply' };
  // the causes a reads block of each version counts, as reader_coverage.FAILURES_BY_VERSION
  // writes them: version 2 tells a request the API refused as invalid (HTTP 400) from an
  // answer that never came; version 1 had no word for it and counted it as transport
  const READ_FAILURES_BY_VERSION = { 1: ['refused', 'format', 'account', 'credit', 'transport'], 2: ['refused', 'format', 'account', 'credit', 'request', 'transport'] };
  // a request the API refused, as the grader names it: the SDK's own classes for a 400 and
  // a 413 whatever the body, the run's own outage sentence for a name never asked, and the
  // SDK's status prefix carried by another wrapper (grader.REQUEST_REFUSAL_LABELS/_MARKERS)
  const READ_REQUEST_LABELS = ['anthropic.BadRequestError', 'anthropic.RequestTooLargeError', 'src.RequestOutage'];
  const READ_REQUEST_MARKERS = ['error code: 400 -', 'error code: 413 -'];
  function readsNote(reads) {
    const c = reads.causes;
    if (reads.version && c && typeof c === 'object') {
      if (reads.verdict === 'complete') return 'chart + numbers, may only lower a grade';
      if (reads.verdict === 'not_asked') return 'nothing to read';
      if (reads.verdict === 'tolerated') return num(c.refused) + ' refused, within ' + num(reads.refusal_limit) + ' tolerated';
      const parts = Object.keys(READ_CAUSES).filter((k) => isNum(c[k]) && c[k] > 0).map((k) => num(c[k]) + ' ' + READ_CAUSES[k]);
      return parts.length ? parts.join(' · ') : 'unavailable';
    }
    return reads.unavailable_reason ? 'unavailable: ' + words(reads.unavailable_reason) : 'chart + numbers, may only lower a grade';
  }
  // the refused replies a night tolerates, as reader_coverage._limit() writes
  // it: the archived fraction, floored, and at least the archived floor (none
  // on a record made before it), the floor never reaching every read; a
  // night with no accepted read is unavailable whatever the limit
  function refusalLimit(requested, pipeline) {
    const minimum = pipeline.reader_refusal_min === undefined ? 0 : pipeline.reader_refusal_min;
    return Math.max(Math.floor(requested * pipeline.reader_refusal_fraction), Math.min(minimum, Math.max(requested - 1, 0)));
  }
  function reviewSelectionFacts(data) {
    const run = data.run || {}, s = run.review_selection, rules = data.rules || {}, policy = rules.review_selection;
    // the two archived policies this page reconciles: version 1 (10 Oct to 3 Nov 2026), whose research
    // pool was every infeasible mechanical A-band name, and version 2, which also blocks a name the
    // discovery admission stopped (route_not_admitted) and keeps it out of that pool
    const POLICIES = { 1: { name: 'account_feasible_first_research_v1', research_pool: 'infeasible mechanical pipeline.trade_grades', route: false },
      2: { name: 'account_feasible_first_research_v2', research_pool: 'infeasible mechanical pipeline.trade_grades, discovery admitted', route: true } };
    const archived = s && policy && Object.prototype.hasOwnProperty.call(POLICIES, s.version) ? POLICIES[s.version] : null;
    if (!s || !policy || !archived || policy.version !== s.version ||
        s.policy !== archived.name || policy.policy !== s.policy || s.session !== run.session) return null;
    const fields = ['discovered', 'feasible', 'research_pool', 'requested', 'max_reads', 'research_max', 'feasible_unselected', 'unused_capacity'];
    const count = (v) => Number.isSafeInteger(v) && v >= 0;
    const purposes = ['opportunity', 'research_ranked', 'research_rotating'], groups = s.by_purpose || {};
    if (!fields.every((k) => count(s[k])) || !purposes.every((k) => groups[k] && count(groups[k].requested)) ||
        !Array.isArray(data.bursts) || !Array.isArray(s.selected) ||
        s.selected.some((r) => !r || typeof r.ticker !== 'string' || !purposes.includes(r.purpose))) return null;
    const opportunity = groups.opportunity.requested, research = groups.research_ranked.requested + groups.research_rotating.requested;
    if (s.max_reads !== (rules.pipeline || {}).max_reads || s.research_max !== policy.research_max ||
        s.discovered !== (data.bursts || []).length || s.feasible + s.research_pool > s.discovered ||
        opportunity > s.feasible || research > s.research_pool || research > s.research_max ||
        opportunity + research !== s.requested || s.requested > s.max_reads ||
        s.feasible_unselected !== s.feasible - opportunity || s.unused_capacity !== s.max_reads - s.requested ||
        s.requested !== (run.reads || {}).requested || s.selected.length !== s.requested ||
        new Set(s.selected.map((r) => r.ticker)).size !== s.requested ||
        !purposes.every((p) => s.selected.filter((r) => r.purpose === p).length === groups[p].requested)) return null;
    const note = 'Before chart review, ' + num(s.feasible) + ' candidate' + (s.feasible === 1 ? '' : 's') +
      ' fit the current regime and individual model sizing. ' + num(opportunity) + ' opportunity / ' + num(research) +
      ' research reviews selected (' + num(s.requested) + ' of ' + num(s.max_reads) + ' available reads); ' +
      num(s.feasible_unselected) + ' feasible candidates left unreviewed. Final review and combined cash allocation still decide tickets.';
    // Selection counts alone do not prove a completed batch. Reconcile the
    // richer display against the rows and recorded reader outcomes; this is
    // a reading of archived facts, never another planner or order authority.
    const result = { note, detail: null }, reads = run.reads || {}, pipeline = rules.pipeline || {};
    const failures = Object.prototype.hasOwnProperty.call(READ_FAILURES_BY_VERSION, reads.version) ? READ_FAILURES_BY_VERSION[reads.version] : null;
    const blockers = ['grade_not_admitted', 'quality_veto'].concat(archived.route ? ['route_not_admitted'] : [], ['preview_unavailable', 'known_event', 'plan_withheld', 'no_whole_share', 'no_order']);
    const grades = ['A+', 'A', 'B', 'C', 'skip'], regime = ((data.breadth || {}).regime || {}).verdict;
    const semantics = { order: 'mechanical_grade,descending_score,ticker', rotation: 'sha256(policy|measured_session|ticker),ticker',
      research_pool: archived.research_pool, feasibility: 'private per-candidate plan before reader and combined allocation' };
    if (!Object.entries(semantics).every(([key, value]) => policy[key] === value) ||
        JSON.stringify(policy.grade_order) !== JSON.stringify(grades) || !count(policy.ranked_research) || policy.ranked_research > policy.research_max ||
        pipeline.reader_policy !== 'accepted_required_v1' || !failures ||
        (pipeline.reads_version === undefined ? reads.version !== 1 : pipeline.reads_version !== reads.version) ||
        !['green', 'yellow', 'red'].includes(regime) || !Array.isArray(pipeline.trade_grades) || !Array.isArray(pipeline.yellow_grades) ||
        !pipeline.trade_grades.every(g => grades.includes(g)) || !pipeline.yellow_grades.every(g => grades.includes(g)) ||
        !isNum(pipeline.reader_refusal_fraction) || pipeline.reader_refusal_fraction < 0 || pipeline.reader_refusal_fraction > 1 ||
        !(pipeline.reader_refusal_min === undefined || count(pipeline.reader_refusal_min)) ||
        !['requested', 'done', 'refusal_limit'].every(k => count(reads[k])) || !count(s.attempts) ||
        !reads.causes || Object.keys(reads.causes).length !== failures.length || !failures.every(k => count(reads.causes[k])) ||
        !Array.isArray(reads.refused_names) || !Array.isArray(reads.refused_admissible) ||
        !purposes.every(p => ['accepted', 'unaccepted', 'refused', 'attempts'].every(k => count(groups[p][k]))) ||
        !s.blockers || !blockers.every(k => count(s.blockers[k]))) return result;
    const selected = new Map(s.selected.map(r => [r.ticker, r.purpose])), seen = new Set();
    const actual = Object.fromEntries(purposes.map(p => [p, { requested: 0, accepted: 0, unaccepted: 0, refused: 0, attempts: 0 }]));
    const causes = Object.fromEntries(failures.map(k => [k, 0])), blocked = Object.fromEntries(blockers.map(k => [k, 0]));
    const refused = [], refusedAdmissible = [], admitted = regime === 'red' ? [] : regime === 'yellow' ? pipeline.yellow_grades : pipeline.trade_grades;
    let feasible = 0, pool = 0, unreviewedQuality = 0;
    for (const row of data.bursts) {
      const decision = row && row.review_selection, cl = row && row.claude;
      const sourceDecision = ((row || {}).evidence || {}).review_selection;
      if (!row || typeof row.ticker !== 'string' || seen.has(row.ticker) || !grades.includes(row.grade) || !grades.includes(row.grade_mechanical) ||
          !decision || decision.policy !== s.policy || typeof decision.feasible !== 'boolean' || typeof decision.research_pool !== 'boolean' ||
          typeof decision.selected !== 'boolean' || !Array.isArray(decision.blockers) ||
          new Set(decision.blockers).size !== decision.blockers.length || decision.blockers.some(k => !blockers.includes(k)) ||
          decision.feasible !== (decision.blockers.length === 0) || (decision.feasible && decision.research_pool) ||
          decision.selected !== selected.has(row.ticker) || !sourceDecision ||
          !['policy', 'feasible', 'blockers', 'research_pool', 'selected', 'purpose'].every(k => JSON.stringify(decision[k]) === JSON.stringify(sourceDecision[k])) ||
          decision.research_pool !== (!decision.feasible && pipeline.trade_grades.includes(row.grade_mechanical) && !decision.blockers.includes('route_not_admitted')) ||
          decision.blockers.includes('grade_not_admitted') !== !admitted.includes(row.grade_mechanical) ||
          !Array.isArray(row.vetoes) || decision.blockers.includes('quality_veto') !== (row.vetoes.length > 0) ||
          // under version 2 the route blocker is the row's own admission, re-derived here from its
          // discovery route and the checklist's RE and VOL checks and held to the block the run wrote
          (archived.route && (typeof routeAdmitted(row) !== 'boolean' || admissionOf(row).admitted !== routeAdmitted(row) ||
            decision.blockers.includes('route_not_admitted') !== !routeAdmitted(row)))) return result;
      seen.add(row.ticker);
      feasible += Number(decision.feasible); pool += Number(decision.research_pool);
      decision.blockers.forEach(k => { blocked[k] += 1; });
      const accepted = readerCoverage(row).state === 'accepted';
      if (!accepted && row.grade !== row.grade_mechanical) return result;
      // the A-band names still waiting on review: under version 2 only the admitted ones wait
      if (!accepted && ['A+', 'A'].includes(row.grade) && (!archived.route || routeAdmitted(row))) unreviewedQuality += 1;
      if (!decision.selected) {
        const purpose = decision.feasible ? 'budget_not_selected' : decision.research_pool ? 'research_cap_not_selected' : 'outside_research_pool';
        if (decision.purpose !== purpose || cl != null || row.reader_coverage !== 'not_selected_budget') return result;
        continue;
      }
      const purpose = selected.get(row.ticker);
      if (decision.purpose !== purpose || (purpose === 'opportunity' ? !decision.feasible : !decision.research_pool) ||
          !cl || !Array.isArray(cl.attempts) || !['claude', 'fallback'].includes(cl.source) ||
          accepted !== (cl.source === 'claude') || row.reader_coverage !== (accepted ? 'accepted' : 'fallback')) return result;
      const group = actual[purpose];
      group.requested += 1; group[accepted ? 'accepted' : 'unaccepted'] += 1; group.attempts += cl.attempts.length;
      if (!accepted) {
        if (typeof cl.error !== 'string') return result;
        const error = cl.error, lower = error.toLowerCase();
        const cause = /^src\.(DiscoveryConflict|ReaderAuthorityError):/.test(error) ? 'refused'
          : error.startsWith('src.ScoreFormatError:') ? 'format'
          : ['authenticationerror', 'permissiondeniederror', 'could not resolve authentication', 'invalid x-api-key', 'error code: 401', 'error code: 403'].some(v => lower.includes(v)) ? 'account'
          : lower.includes('credit balance is too low') ? 'credit'
          // a request the API refused as invalid (HTTP 400): its own cause from reads version 2,
          // folded into transport under version 1, which had no word for it
          : (READ_REQUEST_LABELS.some(l => error.startsWith(l + ':')) || READ_REQUEST_MARKERS.some(m => lower.includes(m)))
            ? (failures.includes('request') ? 'request' : 'transport') : 'transport';
        causes[cause] += 1;
        if (cause === 'refused') {
          group.refused += 1; refused.push(row.ticker);
          if (Array.isArray(row.vetoes) && !row.vetoes.length && admitted.includes(row.grade) && (!archived.route || routeAdmitted(row))) refusedAdmissible.push(row.ticker);
        }
      }
    }
    const accepted = purposes.reduce((n, p) => n + actual[p].accepted, 0), unaccepted = s.requested - accepted;
    if (feasible !== s.feasible || pool !== s.research_pool || selected.size !== purposes.reduce((n, p) => n + actual[p].requested, 0) ||
        !blockers.every(k => s.blockers[k] === blocked[k]) ||
        !purposes.every(p => Object.keys(actual[p]).every(k => groups[p][k] === actual[p][k])) ||
        s.attempts !== purposes.reduce((n, p) => n + actual[p].attempts, 0) || reads.done !== accepted ||
        !failures.every(k => reads.causes[k] === causes[k]) || reads.requested !== accepted + Object.values(causes).reduce((a, b) => a + b, 0) ||
        JSON.stringify(reads.refused_names) !== JSON.stringify(refused.sort()) ||
        JSON.stringify(reads.refused_admissible) !== JSON.stringify(refusedAdmissible.sort()) ||
        reads.refusal_limit !== refusalLimit(reads.requested, pipeline)) return result;
    const verdict = !reads.requested ? 'not_asked' : !accepted ? 'unavailable' : accepted === reads.requested ? 'complete'
      : unaccepted === causes.refused && causes.refused <= reads.refusal_limit && !refusedAdmissible.length ? 'tolerated' : 'partial';
    if (reads.verdict !== verdict) return result;
    const selection = 'Reaction candidates: ' + num(feasible) + ' fit the archived regime and individual model sizing before chart review. ' +
      num(opportunity) + ' opportunity / ' + num(research) + ' intentional research reviews selected.';
    const batch = !s.requested ? 'Selected batch: no chart reviews requested.' :
      'Selected batch: ' + num(accepted) + ' of ' + num(s.requested) + ' chart reviews accepted' +
      (verdict === 'complete' ? ' — complete.' : '; ' + num(unaccepted) + ' without an accepted review' +
        (causes.refused ? ' (' + num(causes.refused) + ' refused)' : '') + '. ' +
        (verdict === 'tolerated' ? 'Refusals are within the archived tolerance; those names still lack accepted review.' :
          verdict === 'unavailable' ? 'The selected reader batch is unavailable.' : 'The selected reader batch is incomplete.'));
    const unselected = s.discovered - s.requested;
    const unreviewedWord = archived.route ? 'admitted mechanical A+/A' : 'mechanical A+/A';
    const coverage = 'Broader coverage: ' + num(unselected) + ' of ' + num(s.discovered) + ' reaction candidates not selected; ' +
      num(unreviewedQuality) + ' ' + unreviewedWord + ' lack accepted review.';
    result.detail = { feasible, opportunity, research, requested: s.requested, accepted, unaccepted, refused: causes.refused,
      unselected, unreviewedQuality, unreviewedWord, verdict, selection, batch, coverage,
      summary: selection + ' ' + batch + ' ' + coverage + ' Selection is not ticket admission; anticipation is separate.' };
    return result;
  }
  SCStock.reviewSelectionFacts = reviewSelectionFacts;
  function reviewSelectionNote(data) { const facts = reviewSelectionFacts(data); return facts ? facts.note : ''; }
  // the run's coverage rule, quoted from the rules the record archived: a record
  // made before the stale tolerance keeps the sentence it was published under
  function coverageRule(data, a) {
    const rules = (data.rules || {}).pipeline || {}, f = rules.stale_tolerance_fraction, n = rules.stale_sessions_max;
    const floor = 'Coverage below ' + plain(+(100 * a.minimum_fraction).toFixed(4)) + '% refuses publication';
    if (!isNum(f)) return floor + '; any missing stocks or capacity cuts degrade it.';
    // a record from the rule's first version held every stale frame to the previous
    // session and read that session alone; one that archives a session bound says
    // the bound, and its follow-up reads every session each frame missed
    const ending = isNum(n) ? 'ending within the ' + plain(n) + ' sessions before it' : 'ending on the previous session';
    const reads = isNum(n) ? 'reads every session each of them missed again' : 'reads it again';
    // from the rule's third version a stock with no bar before the session in the
    // request window (every row dated the session, as on a listing's first day) is counted
    // beside the stale tail, against the same limit, and is not another gap
    const v = rules.input_tolerance_version, first = isNum(v) && v >= 3;
    return floor + '. A shortfall degrades the run unless its only gap is stale frames ' + ending +
      (first ? ' and stocks with no bar before the session in the run\u2019s request window' : '') + ' — at most ' +
      plain(+(100 * f).toFixed(4)) + '% of the intended stocks' + (first ? ' together' : '') +
      ', the benchmark outside that count as it is outside the denominator, and no open model plan among them; ' +
      'that tail is counted and named, the next session\u2019s run ' + reads +
      (first ? ' (a stock with no earlier bar missed none)' : '') + ', and it does not degrade the run.';
  }
  // ---------------------------------------------------------- source recovery
  // The bytes of the record on screen, hashed once per load, so a companion
  // receipt can be held to the publication it names and never to a look-alike.
  const recovery = { data: null, digest: null, receipt: null, line: null, lineData: null, askedLine: null };
  const RECOVERY_STATUSES = ['recovered', 'partial', 'nothing_recovered', 'provider_unavailable', 'inapplicable'];
  function bindRecoveryDigest(data, bytes, projection) {
    recovery.data = data;
    recovery.receipt = null;
    recovery.digest = (w.crypto && w.crypto.subtle && bytes
      ? w.crypto.subtle.digest('SHA-256', typeof bytes === 'string' ? new TextEncoder().encode(bytes) : bytes)
        .then(buf => Array.from(new Uint8Array(buf), n => n.toString(16).padStart(2, '0')).join(''))
      : Promise.reject(Object.assign(shownError('This browser cannot verify the record’s bytes.'), { state: 'unbound' })))
      .then(hex => ({ canonical: projection ? projection.canonicalSha : hex, reader: projection ? hex : null }));
    recovery.digest.catch(() => {});
  }
  // whole or not at all: a receipt bound to the record on screen by its bytes
  // and its identity, with a status and a sentence this page can print
  function recoveryOf(receipt, data, digest) {
    const out = { known: false, sentence: null, status: null, reason: null, why: null };
    if (!receipt || typeof receipt !== 'object' || Array.isArray(receipt)) { out.why = 'not an object'; return out; }
    if (receipt.schema_version !== 1) { out.why = 'unsupported schema'; return out; }
    if (!(receipt.dry_run === false || (receipt.dry_run === true && !!(data && data.fixture)))) { out.why = 'a rehearsal receipt'; return out; }
    const p = receipt.publication, run = (data && data.run) || {}, app = (data && data.app) || {};
    if (!p || typeof p !== 'object' || Array.isArray(p)) { out.why = 'no publication binding'; return out; }
    if (!digest || p.data_sha256 !== digest.canonical || (digest.reader && p.reader_sha256 !== digest.reader)) { out.why = 'another publication’s bytes'; return out; }
    if (p.context_sha256 !== (run.evidence || {}).context_sha256 || p.rules_version !== app.rules_version ||
        p.measured_session !== run.session || p.published_at !== run.published_at) { out.why = 'another publication’s identity'; return out; }
    if (RECOVERY_STATUSES.indexOf(receipt.status) < 0) { out.why = 'unknown status'; return out; }
    if (!(receipt.reason === null || text(receipt.reason))) { out.why = 'unreadable reason'; return out; }
    if (!text(receipt.sentence)) { out.why = 'no sentence'; return out; }
    out.known = true; out.sentence = receipt.sentence; out.status = receipt.status; out.reason = receipt.reason;
    return out;
  }
  SCStock.recoveryOf = recoveryOf;
  function loadRecovery(li, data) {
    const settle = (state, sentence) => {
      if (!w.document || !li.isConnected || current !== data) return;
      li.textContent = 'Recovery: ' + sentence;
      li.setAttribute('data-source-recovery', state);
    };
    if (recovery.data !== data || !recovery.digest) {
      settle('unbound', 'this record was handed to the page without its served bytes, so no receipt is read for it.');
      return;
    }
    if (!recovery.receipt) recovery.receipt = recoveryReceipt();
    Promise.all([recovery.digest, recovery.receipt]).then(([digest, receipt]) => {
      const r = recoveryOf(receipt, data, digest);
      if (r.known) settle(r.status, r.sentence);
      else settle('unbound', 'the published receipt is not bound to this record (' + r.why + '), so nothing of it is said here.');
    }).catch(error => settle(error && error.state || 'unbound', error && error.shown ? error.message : 'the receipt could not be read.'));
  }
  // The receipt is published the morning after the record it binds, so it is
  // read past the HTTP cache, as the other morning companions are. Only a 404
  // says no receipt was published; any other status, no answer or a body that
  // is not JSON says the receipt could not be read, and never that none exists.
  function recoveryReceipt() {
    const fail = (state, message) => Object.assign(shownError(message), { state });
    const ctl = w.AbortController ? new w.AbortController() : null;
    const timer = ctl ? w.setTimeout(() => ctl.abort(), Number(SCStock.evidenceTimeout) || EVIDENCE_TIMEOUT_MS) : 0;
    return w.fetch('source-recovery.json', { cache: 'no-store', credentials: 'omit', referrerPolicy: 'no-referrer',
      mode: 'same-origin', redirect: 'error', signal: ctl ? ctl.signal : undefined })
      .then(r => {
        if (r.status === 404) throw fail('absent', 'no receipt has been published beside this record.');
        if (!r.ok) throw fail('unreadable', 'the published receipt could not be read (HTTP ' + r.status + ').');
        return r.json().catch(() => { throw fail('unreadable', 'the published receipt could not be read (its body is not JSON).'); });
      }, () => { throw fail('unreadable', 'the published receipt could not be read (no answer).'); })
      .finally(() => { if (timer) w.clearTimeout(timer); });
  }
  // an update check that finds the record unchanged asks for the receipt again
  // while Method is shown: a receipt published since is read for the record on screen
  function refreshRecovery() {
    const li = recovery.line;
    if (state.view !== 'method' || !li || !li.isConnected || recovery.data !== recovery.lineData) return;
    recovery.receipt = null; recovery.askedLine = li;
    loadRecovery(li, recovery.lineData);
  }
  // What app.rules_version is a digest OF. pipeline.build_rules() nests the
  // selection's membership identity (rules.universe.identity) beside every
  // module's rules, so the digest moves on any night the membership moves as
  // well as when a rule changes; a record whose rules carry no identity is
  // said to digest its archived rules and nothing more.
  // Discovery, then the gates a burst ticket passes, each named only when this
  // record archived it: the admission rule (src/admission.py), the accepted
  // chart review (pipeline.reader_policy), the stop line at the limit
  // (plan.max_stop_pct on plan.sizing_basis) and the event registry.
  function gatesWords(data) {
    const rules = (data || {}).rules || {}, plan = rules.plan || {}, adm = rules.admission;
    const admitted = adm && typeof adm === 'object'
      ? ' A candidate only the Dollar scan found is admitted to a plan or a chart read only under the admission rule printed under Published run' +
        (Array.isArray(adm.dollar_checks) && adm.dollar_checks.join(',') === 'RE,VOL' ? ' (a range-expansion, higher-volume day)' : '') + '.'
      : '';
    const needs = ['a permitted market regime and a grade in the band it admits', 'no veto',
      (rules.pipeline || {}).reader_policy === 'accepted_required_v1' ? 'an accepted chart review' : '',
      isNum(plan.max_stop_pct) && plan.sizing_basis === 'order_limit' ? 'a stop within ' + plain(plan.max_stop_pct) + '% of its limit' : '',
      registryOf(data).present ? 'no entry in the event registry' : '',
      'a whole share', 'a free slot', 'valid publication'].filter(Boolean);
    return 'Discovery uses this record’s 4% breakout or Dollar breakout rules. A Dollar candidate can qualify below +4%; A-quality is judged after discovery.' + admitted +
      ' A grade is a weighted assessment, not a probability or an executable order. A burst ticket also needs ' + needs.join(', ') + ' and an unexpired entry window.';
  }
  function rulesDigestWords(data, lead) {
    const app = (data || {}).app || {}, identity = text((((data || {}).rules || {}).universe || {}).identity);
    const what = identity
      ? 'a digest of this record’s archived rules and its universe membership identity' + (lead ? ' (' + identity + ')' : '') + '; it moves on any night the membership moves'
      : 'a digest of this record’s archived rules';
    if (!lead) return what;
    return 'Rules ' + (app.rules_version || '—') + ': ' + what + '.' + (identity ? ' A changed digest can reflect membership alone; it does not by itself mean a rule changed.' : '');
  }
  function renderMethod(data) {
    renderStrip(data);
    const run = data.run || {}, uni = run.universe || {}, app = data.app || {}, acct = data.account || {};
    const meta = clear($('run-meta'));
    const line = (t) => meta.appendChild(el('li', { text: t }));
    line('Bars: Alpaca ' + String(run.feed || '').toUpperCase() + ', daily, ' + barBasis(run) + ', the request window sixteen minutes behind the clock; ' + num(uni.size) + ' selected stocks from ' + (uni.source || '—') + (uni.label ? ' (' + uni.label + ')' : '') + '.');
    // one provider, as of this run's fetch: nothing here cross-checks a bar
    line('One price source: these bars are ' + (text((run.input_basis || {}).provider) || 'Alpaca') + '’s as this run fetched them (the run’s own clock reads ' + (run.published_at || 'not recorded') +
      '). No second source cross-checks a close, a volume or a split, and the provider can revise a session’s bar afterwards; the next run reads the session again.').setAttribute('data-method-line', 'price-source');
    const cov = run.coverage || {}, a = cov.acceptance || {}, sel = uni.selection || {};
    line('Universe snapshot: ' + (uni.fetched_at || 'no directory timestamp recorded') +
      '; relative to scan session: ' + words(uni.snapshot_relation || 'unrecorded') +
      '. ' + (uni.membership_limit || 'This record does not establish historical point-in-time membership.'));
    if (sel.kind) {
      line('Selection: ' + num(sel.listed) + ' directory rows; ' + num(sel.security_admitted) + ' security-type admissions; ' +
        num(sel.security_excluded) + ' exclusions; ' + num(sel.duplicate_rows) + ' duplicate rows; ' +
        num((sel.seed_overrides || {}).count) + ' seed overrides; ' + num((sel.seed_added || {}).count) + ' seed additions; ' +
        num(sel.manual_admitted || 0) + ' directly selected; ' + num((sel.capacity_excluded || {}).count) + ' capacity exclusions.');
      const reasons = Object.entries(sel.exclusions || {}).map(([key, p]) => words(key) + ': ' + num(p.count));
      if (reasons.length) line('Classification exclusions: ' + reasons.join('; ') + '.');
    }
    if (cov.version) {
      line('Coverage / input basis: ' + num(a.ready_stocks) + ' of ' + num(a.intended_stocks) + ' intended stocks had usable session bars (' +
        (isNum(a.fraction) ? (100 * a.fraction).toFixed(1) + '%' : 'unknown') + '); acceptance ' + a.status +
        '. The benchmark is excluded from this denominator. ' + coverageRule(data, a));
      // the tolerance judges stale STOCKS, and from its third version the stocks whose
      // no bar before the session in the request window, on a degraded acceptance; a night with
      // neither, or one whose only stale frame is the benchmark, has nothing for it to say
      const tol = tolerance(run);
      const firstN = firstCount(tol), staleN = tol && isNum(tol.stale_stocks) ? tol.stale_stocks : 0;
      if (tol && tol.verdict !== 'complete' && (staleN > 0 || firstN > 0)) {
        const counted = [staleN > 0 ? num(staleN) + ' stale stock' + (staleN === 1 ? '' : 's') : '',
          firstN > 0 ? num(firstN) + (firstN === 1 ? ' stock' : ' stocks') + ' with no earlier bar' : ''].filter(Boolean).join(' and ');
        line('Stale tolerance: ' + (tol.verdict === 'tolerated' ? 'tolerated' : 'not tolerated') +
          ' — ' + counted + ' against a limit of ' + num(tol.limit) +
          (tol.verdict === 'not_tolerated' && Array.isArray(tol.reasons) ? ' (' + tol.reasons.map((r) => toleranceWords(r, data, tol)).join('; ') + ')' : '') + '.');
      }
      // the seed check before the follow-up, the order the cover and the mail print them in
      const seedLine = text((run.seed_stale || {}).sentence);
      if (seedLine) line('Seed check: ' + seedLine);
      const follow = text((run.stale_followup || {}).sentence);
      if (follow) line('Stale follow-up: ' + follow);
      line('Fetch, including benchmark: ' + num(cov.intended) + ' intended = ' + num(cov.requested) + ' requested + ' + num(cov.unfetched_budget) +
        ' budget-unfetched. Requested = ' + num(cov.with_bars) + ' returned + ' + num(cov.no_bars) + ' no bars + ' + num(cov.dropped) + ' failed after retry.');
      line('Returned frames: ' + num(cov.stale) + ' stale; ' + num(cov.gapped) + ' missing required previous session; ' + num(cov.unreadable) +
        ' unreadable; ' + num(cov.session_ready) + ' session-ready. ' + num(cov.duplicate_bars) + ' duplicate timestamps repaired (overlapping diagnostic).');
      line('Actual sessions: ' + Object.entries((cov.sessions || {}).latest_bar_dates || {}).map(([day, n]) => day + ': ' + num(n)).join('; ') +
        '. Expected ' + (run.expected_session || 'unknown') + '; evaluated ' + (run.session || 'unknown') + '.');
      line('Scan: ' + num(cov.price_excluded) + ' excluded by current-session price; ' + num(cov.scan_ready) + ' scan-ready; ' + num(cov.measured) +
        ' measured; ' + num(cov.errors) + ' scan/quality errors. Reaction matches: ' + Object.entries(cov.matched || {}).map(([k, n]) => k + ': ' + num(n)).join('; ') + '.');
    } else line(inputWarning(run));
    line('Graded by ' + (run.model || '—') + ' from the chart and the numbers; the model may only lower a grade, never raise it.');
    const refusalRule = (data.rules || {}).pipeline || {}, refusal = refusalRule.reader_refusal_fraction;
    const refusalMin = refusalRule.reader_refusal_min;
    if (isNum(refusal) && (refusalMin === undefined || (Number.isSafeInteger(refusalMin) && refusalMin >= 0))) {
      // the floor is quoted only when the record archived one: a record made
      // before it tolerated the fraction alone, and says that
      const past = refusalMin ? 'once they number more than both ' + plain(+(100 * refusal).toFixed(4)) + '% of the night’s reads and ' + plain(refusalMin)
        : 'past ' + plain(+(100 * refusal).toFixed(4)) + '% of the night’s reads';
      line('Chart reader: a reply refused by reader authority or the discovery contract leaves the mechanical grade standing and never earns a ticket; refusals degrade the run ' +
        past + ', when none is accepted, or when the refused name would otherwise have been planned. A reply that never arrived or could not be read always degrades it.');
    }
    const selectionNote = reviewSelectionNote(data);
    if (selectionNote) line(selectionNote);
    if (text((run.reads || {}).sentence)) line(run.reads.sentence);
    // what the reads cost, in the record's own sentence: calls, replies and
    // the API's token classes; the page prices nothing, because the record
    // archives no price
    if (text((run.reader_usage || {}).sentence)) line(run.reader_usage.sentence);
    // which candidates the trade band and the reads could consider, by discovery route, in the
    // record's own sentence, and the rule the record archived (src/admission.py): the page
    // re-derives nothing here and quotes no rule a record did not archive
    if (text((run.admission || {}).sentence)) line(run.admission.sentence);
    const admissionRule = (data.rules || {}).admission;
    if (admissionRule === undefined) line('Admission rule: this record predates the discovery admission; every graded name could be planned and read, the dollar scan’s days included.');
    else if (admissionRule && typeof admissionRule === 'object' && admissionRule.version === 1 && Array.isArray(admissionRule.dollar_checks) && admissionRule.dollar_checks.every((k) => typeof k === 'string')) line('Admission rule, as this record archived it: a name the 4% scan discovered is admitted; a name the dollar scan alone discovered is admitted only when its burst day passes the checklist’s ' + admissionRule.dollar_checks.join(' and ') + ' checks' + (admissionRule.dollar_checks.join(',') === 'RE,VOL' ? ' (a range at least the largest of the prior five sessions’ and volume above the previous session’s)' : '') + '. Admission is never a grade; a name it stops keeps its checklist grade as research and is sent to no chart reader.');
    else line('Admission rule: this record archives an admission rule in a shape this page cannot read.');
    // the minute bars read for first days a daily bar could not place, in the record's own sentence
    if (text((run.intraday || {}).sentence)) line('Minute bars: ' + run.intraday.sentence);
    // each ticket's earnings warning, in the record's own sentence; never a refusal
    if (run.earnings === undefined) line('Earnings: this record predates the earnings warning; no ticket’s report date was checked.');
    else if (text((run.earnings || {}).sentence)) line(run.earnings.sentence);
    else line('Earnings: this record carries an earnings block in a shape this page cannot read, so no ticket’s report date is said to be checked.');
    // the night's candidates read against SEC and the iex feed, as flags, in the record's
    // own sentence (src/candidate_checks.py); the page adds no flag of its own
    if (data.candidate_checks === undefined) line('Candidate checks: this record predates the candidate checks; no name beyond its tickets and listed setups was read against SEC or the iex feed.').setAttribute('data-method-line', 'candidate-checks');
    else if (text((data.candidate_checks || {}).sentence)) line(data.candidate_checks.sentence).setAttribute('data-method-line', 'candidate-checks');
    else line('Candidate checks: this record carries a candidate-checks block in a shape this page cannot read, so no candidate is said to be checked.').setAttribute('data-method-line', 'candidate-checks');
    // the manual registry of known deals, as this record archived it (registryLine)
    line(registryLine(data)).setAttribute('data-method-line', 'event-registry');
    line(rulesDigestWords(data, true)).setAttribute('data-method-line', 'rules-digest');
    line('Timing: ' + num(run.elapsed_seconds) + ' s for the run, ' + num(run.fetch_seconds) + ' s of it fetching; generated ' + (run.published_at || '—') + '.');
    // where THIS publication fell against the service's schedule, and what that
    // schedule is, both as the run archived them; the page adds no hour of its own
    const dv = deliveryOf(data);
    if (dv.known) {
      line('Delivery: ' + dv.sentence);
      line('Service schedule, as this record archived it: evening runs are scheduled at ' + clockET(dv.policy.primaryEt) + ' with a retry at ' + clockET(dv.policy.retryEt) +
        '. ' + RECOVERY_WORDS[dv.policy.recoveryUntil] + ' The page reads its pending and stale states from that window on the recorded calendar, not from a fixed hour.');
    } else if (dv.present) line('Delivery: this record carries a delivery block in a shape this page cannot read, so nothing is said of when it landed.');
    else line('Delivery: this record predates the delivery block; when it landed against the service’s schedule is not recorded.');
    // the publication's own named missing or stale stocks, asked for again
    // once before the next open (docs/source-recovery.json, src/source_recovery.py):
    // printed in the receipt's own sentence once its binding to THIS record's
    // bytes has been checked, and otherwise one sentence saying what is absent
    const recoveryLine = line('Recovery: reading the bound receipt…');
    recoveryLine.setAttribute('data-source-recovery', 'loading');
    recovery.line = recoveryLine; recovery.lineData = data;
    // what the record says about WHEN its plans apply, and what its calendar
    // could not read. Printed here rather than argued: the run wrote it.
    const calendar = run.calendar;
    line(calendar ? 'Exchange calendar: ' + calendar.exchange + ' (' + calendar.exchange_name + '), ' + calendar.library + ' ' + calendar.library_version +
      '. Measured ' + calendar.measured_session + '; previous ' + calendar.previous_session + '; next applicable ' + calendar.applicable_session +
      '. Completion policy: scheduled close plus ' + calendar.completion_buffer_minutes + ' minutes. Browser schedule ' + calendar.schedule.start + ' through ' + calendar.schedule.through + '.' :
      'Exchange-calendar provenance is unknown for this historical record; its original timing limitations still apply.');
    const tm = av.timing;
    if (tm.known) {
      line('The plans are for ' + dateWords(tm.session) + ', whose scheduled entry window is ' + windowWords(tm) +
        ' (' + tm.window + '), have the orders ready by ' + clockET(tm.et.prepareBy) + '. Times are ' +
        ((run.timing || {}).timezone || 'America/New_York') + ', carried with their offsets so no clock here guesses one.' +
        (tm.closedSession ? ' The market was closed on ' + dateWords(tm.closedSession) + ', so the plans dated for it apply to this session instead.' : ''));
      line('Scheduled exchange close: ' + ((run.timing || {}).closes_at || 'unknown') + ((run.timing || {}).shortened ? ' · shortened session.' : '.'));
      tm.limits.forEach((k) => line('Entry-timing limitation: ' + TIMING_LIMITS[k]));
    } else {
      line('This record does not say which session its plans are for' + (tm.present ? ' in a shape this page can read' : '') +
        ', so the page names no entry deadline for them: research only.');
    }
    (run.problems || []).forEach((p) => { if (p && PROBLEMS[p.kind]) line('Problem recorded (' + words(p.kind) + '): ' + PROBLEMS[p.kind]); });
    if (run.run_id) {
      const li = el('li', null, [el('a', { href: 'https://github.com/' + REPO + '/actions/runs/' + run.run_id, target: '_blank', rel: 'noopener', text: 'The run log for this record' }), d.createTextNode(' · '), el('a', { href: RUNS_URL, target: '_blank', rel: 'noopener', text: 'every evening run' })]);
      meta.appendChild(li);
    } else meta.appendChild(el('li', null, [el('a', { href: RUNS_URL, target: '_blank', rel: 'noopener', text: 'The evening runs on GitHub' })]));
    const body = clear($('method-body'));
    body.appendChild(el('p', { text: reading.terms.journey[1] }));
    body.appendChild(el('p', { text: 'Selected operating variant: after-close reaction review, then a conditional entry in the next exchange session’s first 30 minutes. Final daily measurements were not available at the signal day’s morning open. Anticipation is a separate route; its intraday price and volume pace require your own timely verification.' }));
    body.appendChild(el('p', null, [el('a', { href: '#/record', text: 'Read the historical validation and its limits' }), d.createTextNode(' · '), el('a', { href: 'input-truthfulness/2026-09-28-operating-contract.md', text: 'Operating contract v1 and source attribution' })]));
    body.appendChild(el('p', { 'data-method-role': '', text: 'SpicyStock is a view and a daily output: it lists candidates and what its rules say about them, and it places no order. An outside analyst and the owner decide what, if anything, to trade.' }));
    body.appendChild(el('p', { 'data-method-gates': '', text: gatesWords(data) }));
    body.appendChild(el('p', { text: 'Read colours locally: a passing criterion, a favourable market filter and a positive model outcome mean different things. None establishes that a stock is profitable or that a trade was placed. The definitions below explain each context.' }));
    body.appendChild(el('p', { 'class': 'sc-hint', text: 'SpicyStock implements the momentum-burst method with explicit choices. Some rules are primary-source formulas; others are later changes, community interpretations or implementation proxies. Rationale describes the method, not evidence of predictive accuracy.' }));
    body.appendChild(el('p', null, [el('a', { href: RULE_SHEET_URL, target: '_blank', rel: 'noopener', 'data-rule-sheet': '', text: 'Every rule the run applies, in order (knowledge/rules.md)' }), d.createTextNode(' · '), el('a', { href: METHOD_URL, target: '_blank', rel: 'noopener', text: 'Whose number each rule is (knowledge/method.md)' }), d.createTextNode(' · '), el('a', { href: RULEBOOK_URL, target: '_blank', rel: 'noopener', text: 'The detailed rulebook (knowledge/strategy.md)' }), d.createTextNode(' · '), el('a', { href: 'strategy.html', 'data-strategy-page': '', text: 'The strategy as the record\u2019s rules state it (strategy.html)' })]));
    body.appendChild(el('p', { 'class': 'sc-hint' }, [el('a', { href: DISCOVERY_SOURCES_URL, target: '_blank', rel: 'noopener', text: 'Current discovery sources' }), d.createTextNode(': primary 4% formula dated May 21, 2015; primary Dollar formula dated July 13, 2017. Precision and universe filters are SpicyStock choices. Historical records keep their recorded rules.')]));
    const topics = clear($('method-topics'));
    Object.entries(reading.terms).forEach(([key, term]) => {
      if (key === 'saved' && !DESK) return;
      topics.appendChild(el('details', { 'class': 'ss-method-topic', id: 'read-' + key }, [
        el('summary', { text: term[0] }), el('p', { text: term[1] }),
        el('p', null, el('a', { href: METHOD_URL, target: '_blank', rel: 'noopener', text: 'Rule authorship and source notes' }))
      ]));
    });
    if ($('saved-help')) clear($('saved-help')).appendChild(help('saved', 'What saving means'));
    clear($('outcome-help')).appendChild(help('outcomes', 'HOLD, STOPPED & R'));
    const notes = clear($('account-notes'));
    (acct.notes || []).forEach((n) => notes.appendChild(el('li', { text: n })));
    if (!(acct.notes || []).length) notes.appendChild(el('li', { text: 'No sizing notes were recorded.' }));
  }

  // ---------------------------------------------------------------- breadth (the market view)
  function delta(now, before, unit) {
    if (!isNum(now) || !isNum(before)) return 'vs yesterday not recorded';
    const diff = now - before;
    return (diff > 0 ? '▲ ' : diff < 0 ? '▼ ' : '· ') + num(Math.abs(diff)) + ' vs yesterday' + (unit || '');
  }
  // Whose number a Market Monitor note quotes. The two count notes print the
  // record's SCALED threshold (breadth.scaled_threshold(): the reading times
  // the stocks measured over the reference universe), which is SpicyStock's
  // number and not the reading itself, so each says what was scaled and to
  // what; the note's own text follows verbatim. src/breadth.py says of the
  // quarter reading that it is the field guide's wording, not yet checked
  // against Bonde's own, and the lead says that too.
  const SCALED_NOTES = {
    up50_month: ['up50_month_hot', 'The method notes quote Bonde’s reading as '],
    down25_quarter: ['down25_quarter_oversold', 'A field guide’s wording, not checked against Bonde’s own, gives ']
  };
  function noteLead(noteKey, rules, th) {
    const scaled = SCALED_NOTES[noteKey];
    if (!scaled) return 'Bonde: ';
    const reading = (rules || {})[scaled[0]];
    return isNum(reading) && isNum(th.reference_universe) && isNum(th.universe)
      ? scaled[1] + num(reading) + ' over ' + num(th.reference_universe) + ' stocks; SpicyStock scales it to the ' + num(th.universe) + ' measured: '
      : 'A threshold SpicyStock scaled to the stocks measured: ';
  }
  // The five regime rules as this record's own inputs and thresholds read
  // (src/breadth.py regime()): three red, two yellow, each fired or not. The
  // record's `reasons` list only the rules of the verdict's tier that fired
  // (every rule on a green night), so a scaled alarm that did not fire, or a
  // yellow rule under a red night, is printed nowhere else. Nothing is decided
  // here: when the rules read this way do not give the record's verdict, the
  // list is withheld and the record's reasons stand alone.
  function regimeRules(b) {
    const reg = b.regime || {}, th = reg.thresholds || {}, x = reg.inputs || {}, rules = b.rules || {};
    const need = [th.down4_alarm, th.ratio_10d_red, th.ratio_5d_red, th.ratio_10d_yellow, th.up50_month_hot, th.universe, th.reference_universe,
      x.down4, x.up4, x.up50_month, rules.down4_alarm, rules.up50_month_hot];
    if (!need.every(isNum)) return null;
    const ratio = (v) => v === null || v === undefined || isNum(v);
    if (!ratio(x.ratio_10d) || !ratio(x.ratio_5d)) return null;
    const scaled = (reading) => num(reading) + ' per ' + num(th.reference_universe) + ', over ' + num(th.universe) + ' measured';
    const sums = (up, down) => isNum(up) && isNum(down) ? ' (' + num(up) + ' up, ' + num(down) + ' down)' : '';
    const r10 = isNum(x.ratio_10d) ? plain(x.ratio_10d) + sums(x.up4_10d, x.down4_10d) : 'none' + sums(x.up4_10d, x.down4_10d);
    const r5 = isNum(x.ratio_5d) ? plain(x.ratio_5d) + sums(x.up4_5d, x.down4_5d) : 'none' + sums(x.up4_5d, x.down4_5d);
    const list = [
      ['red', 'down4_alarm', x.down4 >= th.down4_alarm,
        'names down 4% today: ' + num(x.down4) + ' against the scaled alarm of ' + plain(th.down4_alarm) + ' (' + scaled(rules.down4_alarm) + '); it fires at or over the alarm'],
      ['red', 'ratio_10d_red', isNum(x.ratio_10d) && x.ratio_10d < th.ratio_10d_red,
        '10-session ratio: ' + r10 + ' against ' + plain(th.ratio_10d_red) + '; it fires under it'],
      ['red', 'ratio_5d_red', isNum(x.ratio_5d) && x.ratio_5d < th.ratio_5d_red && x.down4 > x.up4,
        '5-session ratio: ' + r5 + ' against ' + plain(th.ratio_5d_red) + ', with ' + num(x.down4) + ' down and ' + num(x.up4) + ' up today; it fires under it only with more down than up today'],
      ['yellow', 'ratio_10d_yellow', isNum(x.ratio_10d) && x.ratio_10d < th.ratio_10d_yellow,
        '10-session ratio: ' + r10 + ' against ' + plain(th.ratio_10d_yellow) + '; it fires under it'],
      ['yellow', 'up50_month_hot', x.up50_month > th.up50_month_hot,
        'names up 50% in a month: ' + num(x.up50_month) + ' against the scaled hot mark of ' + plain(th.up50_month_hot) + ' (' + scaled(rules.up50_month_hot) + '); it fires over the mark']
    ];
    const tier = list.some((r) => r[0] === 'red' && r[2]) ? 'red' : list.some((r) => r[2]) ? 'yellow' : 'green';
    if (tier !== reg.verdict) return null;
    return el('div', { 'class': 'ss-regime-rules', 'data-regime-rules': '' }, [
      el('div', { 'class': 'sc-eyebrow', text: 'all five rules, read from this record’s inputs' }),
      el('ul', null, list.map((r) => el('li', { 'data-regime-rule': r[1], 'data-tier': r[0], 'data-fired': r[2] ? 'true' : 'false' },
        [chip(r[0] + (r[2] ? ' · fired' : ' · not fired'), r[2] ? REGIME_TONE[r[0]] : 'neutral'), d.createTextNode(' ' + r[3] + '.')]))),
      el('p', { 'class': 'sc-hint', text: 'Any red rule that fires makes the night red; otherwise any yellow rule makes it yellow; otherwise it is green. The two count thresholds are scaled by SpicyStock to the stocks measured that night; the ratios are not scaled.' })
    ]);
  }
  function renderBreadth(data) {
    const b = data.breadth || {}, reg = b.regime || {}, th = reg.thresholds || {}, hist = b.history || [];
    const prev = hist.length >= 2 ? hist[hist.length - 2] : {};
    const line = th.ratio_10d_yellow;
    const deck = clear($('breadth-deck'));
    deck.appendChild(stat('up 4% today', num(b.up4), delta(b.up4, prev.up4) + (isNum(b.universe) && b.universe && isNum(b.up4) ? ' · ' + (100 * b.up4 / b.universe).toFixed(1) + '% of ' + num(b.universe) : '')));
    deck.appendChild(stat('down 4% today', num(b.down4), delta(b.down4, prev.down4)));
    deck.appendChild(stat('5-day ratio', plain(b.ratio_5d), num(b.up4_5d) + ' up ÷ ' + num(b.down4_5d) + ' down, last 5 sessions'));
    deck.appendChild(stat('10-day ratio', plain(b.ratio_10d), 'Recorded filter line: ' + plain(line) + '. ' + (isNum(b.ratio_10d) && isNum(line) ? (b.ratio_10d >= line ? 'Above it.' : 'Below it.') : ''), true));

    const regime = clear($('regime'));
    const verdict = reg.verdict || 'unknown';
    const size = reg.size_multiplier;
    const sizeWords = size === 1 ? 'Full size.' : size === 0 ? 'No new longs.' : isNum(size) ? 'Size at ' + (size * 100).toFixed(0) + '%.' : '';
    regime.appendChild(el('div', { 'class': 'sc-callout__label', text: 'regime' }));
    regime.appendChild(el('div', { 'class': 'sc-callout__figure' }, [chip(verdict.toUpperCase(), REGIME_TONE[verdict] || 'neutral', true), el('span', { text: sizeWords })]));
    regime.appendChild(el('ul', null, (reg.reasons || []).map((r) => el('li', { text: r }))));
    const evaluated = regimeRules(b);
    if (evaluated) regime.appendChild(evaluated);
    regime.appendChild(help('market', 'How to read this filter'));

    renderRatioChart(data);

    const facts = clear($('breadth-facts'));
    const notes = {}; (b.notes || []).forEach((n) => { if (n && n.key) notes[n.key] = n.text; });
    const rules = b.rules || {};
    function factCard(title, hint, pairs, noteKey, extra) {
      const card = el('div', { 'class': 'sc-card' });
      card.appendChild(el('div', { 'class': 'sc-eyebrow', text: title }));
      card.appendChild(el('p', { 'class': 'sc-hint', text: hint }));
      card.appendChild(el('dl', { 'class': 'sc-facts' }, pairs.map((p) => el('div', null, [el('dt', { text: p[0] }), el('dd', { text: p[1] })]))));
      if (extra) card.appendChild(extra);
      if (notes[noteKey]) card.appendChild(el('p', { 'class': 'sc-note', 'data-note': noteKey, text: noteLead(noteKey, rules, th) + notes[noteKey] }));
      return card;
    }
    facts.appendChild(factCard('the quarter', num(rules.quarter_sessions) + ' sessions, names moving ' + plain(rules.quarter_move_pct) + '%',
      [['up 25%', num(b.up25_quarter)], ['down 25%', num(b.down25_quarter)]], 'down25_quarter',
      reg.oversold_extreme ? el('p', { 'class': 'sc-hint' }, [chip('oversold extreme', 'info'), ' down-25% count under the scaled ' + plain(th.down25_quarter_oversold)]) : null));
    facts.appendChild(factCard('the month', num(rules.month_sessions) + ' sessions, names moving ' + plain(rules.month_move_pct) + '% and ' + plain(rules.month_big_move_pct) + '%',
      [['up 25%', num(b.up25_month)], ['down 25%', num(b.down25_month)], ['up 50%', num(b.up50_month)], ['down 50%', num(b.down50_month)]], 'up50_month'));
    facts.appendChild(factCard('above the ' + plain(rules.ma_sessions) + '-day average', 'T2108, the share of stocks above it',
      [['above', isNum(b.pct_above_40ma) ? b.pct_above_40ma.toFixed(1) + '%' : '—'], ['measured over', num(b.universe) + ' stocks']], 'pct_above_40ma'));
  }

  // The 10-day ratio over the last 30 sessions: one series in the emphasis
  // tone, a dashed reference at the archived yellow line, a tooltip, and a
  // table twin. The viewBox is the measured width so text stays 10.5px.
  function renderRatioChart(data) {
    const b = data.breadth || {}, hist = (b.history || []).filter((h) => h && isNum(h.ratio_10d)), th = (b.regime || {}).thresholds || {};
    const line = th.ratio_10d_yellow, redLine = th.ratio_10d_red;
    const fig = clear($('ratio-chart'));
    const above = isNum(line) ? hist.filter((h) => h.ratio_10d >= line).length : null;
    const lo = hist.length ? Math.min.apply(null, hist.map((h) => h.ratio_10d)) : 0, hi = hist.length ? Math.max.apply(null, hist.map((h) => h.ratio_10d)) : 1;
    fig.appendChild(el('div', { 'class': 'sc-card__head' }, [
      el('div', null, [el('h3', { text: '10-day ratio, last ' + hist.length + ' sessions' }),
        el('p', { 'class': 'sc-hint', text: 'up 4% ÷ down 4% over ten sessions; ' + (above === null ? '' : 'above ' + plain(line) + ' on ' + above + ' of ' + hist.length + '.') })]),
      chip('one series', 'neutral')
    ]));
    const label = hist.length ? '10-day ratio over the last ' + hist.length + ' sessions, ' + lo.toFixed(2) + ' to ' + hi.toFixed(2) + (above === null ? '' : ', above ' + plain(line) + ' on ' + above + ' of ' + hist.length) + '. Arrow keys step the sessions; the table below lists the same numbers.' : 'No breadth history in this record.';
    const host = el('div', { 'class': 'sc-chart', role: 'group', tabindex: '0', 'aria-label': label });
    const stage = el('div', { 'class': 'sc-chart__stage', style: 'position:relative' });
    host.appendChild(stage);
    fig.appendChild(host);
    if (!hist.length) { stage.appendChild(empty((b.history || []).length ? 'No 10-day ratio yet: no name broke down 4% in the last ten sessions, so the ratio has no denominator.' : 'No breadth history in this record.')); return; }
    const tip = SC().tooltip(stage, { live: true, top: 6, flip: 0.55, offsetX: 14 });
    const state = { node: null, index: null, g: null };
    function geometry(W) {
      const H = 200, plot = { left: 40, right: W - 12, top: 14, bottom: H - 26 };
      let dlo = Math.min(lo, isNum(line) ? line : lo, isNum(redLine) ? redLine : lo), dhi = Math.max(hi, isNum(line) ? line : hi);
      const span = dhi - dlo || 1; dlo = Math.max(0, dlo - span * 0.15); dhi = dhi + span * 0.15;
      const tk = SC().ticks(dlo, dhi, 4);
      const x = (i) => Math.round((plot.left + (hist.length === 1 ? (plot.right - plot.left) / 2 : i / (hist.length - 1) * (plot.right - plot.left))) * 10) / 10;
      const y = (v) => Math.round((plot.bottom - (v - dlo) / (dhi - dlo) * (plot.bottom - plot.top)) * 10) / 10;
      return { W, H, plot, x, y, ticks: tk.ticks.filter((t) => t >= dlo && t <= dhi) };
    }
    function draw() {
      const W = Math.max(280, host.clientWidth || 640), g = geometry(W);
      state.g = g;
      const s = svg('svg', { viewBox: '0 0 ' + g.W + ' ' + g.H, width: g.W, height: g.H, 'aria-hidden': 'true', focusable: 'false' });
      g.ticks.forEach((t) => {
        s.appendChild(svg('line', { 'class': 'sc-chart__grid', x1: g.plot.left, x2: g.plot.right, y1: g.y(t), y2: g.y(t) }));
        s.appendChild(svg('text', { x: g.plot.left - 6, y: g.y(t) + 4, 'text-anchor': 'end' }, plain(t)));
      });
      if (isNum(line)) {
        s.appendChild(svg('line', { 'class': 'ss-ref', 'data-ref': 'yellow', x1: g.plot.left, x2: g.plot.right, y1: g.y(line), y2: g.y(line) }));
        s.appendChild(svg('text', { 'class': 'ss-ref-label', x: g.plot.right - 2, y: g.y(line) - 5, 'text-anchor': 'end' }, plain(line) + ' · Bonde’s line'));
      }
      let path = '';
      hist.forEach((h, i) => { path += (i ? 'L' : 'M') + g.x(i) + ',' + g.y(h.ratio_10d); });
      s.appendChild(svg('path', { 'class': 'sc-chart__series sc-chart__series--emphasis', d: path }));
      const marks = svg('g', { 'class': 'sc-chart__marker', style: '--sc-tone:var(--sc-chart-emphasis)' });
      hist.forEach((h, i) => marks.appendChild(svg('circle', { cx: g.x(i), cy: g.y(h.ratio_10d), r: i === hist.length - 1 ? 5 : 3.5 })));
      s.appendChild(marks);
      // x axis: first, middle, last session
      [0, Math.floor((hist.length - 1) / 2), hist.length - 1].forEach((i, k) => {
        s.appendChild(svg('text', { x: g.x(i), y: g.H - 8, 'text-anchor': k === 0 ? 'start' : k === 1 ? 'middle' : 'end' }, dateShort(hist[i].date)));
      });
      const cross = svg('g', { 'class': 'sc-chart__cross', visibility: 'hidden' }, [
        svg('line', { 'class': 'sc-chart__crosshair', x1: 0, x2: 0, y1: g.plot.top, y2: g.plot.bottom }),
        svg('circle', { 'class': 'sc-chart__marker', style: '--sc-tone:var(--sc-chart-emphasis)', r: 5, cx: 0, cy: 0 })
      ]);
      s.appendChild(cross);
      const hit = svg('rect', { 'class': 'sc-chart__hit', x: g.plot.left, y: g.plot.top, width: g.plot.right - g.plot.left, height: g.plot.bottom - g.plot.top });
      s.appendChild(hit);
      hit.addEventListener('pointermove', (e) => { const r = s.getBoundingClientRect(); const px = (e.clientX - r.left) * (g.W / (r.width || g.W)); focus(Math.round((px - g.plot.left) / ((g.plot.right - g.plot.left) / Math.max(1, hist.length - 1)))); });
      hit.addEventListener('pointerleave', () => clearFocus());
      if (state.node) stage.replaceChild(s, state.node); else stage.insertBefore(s, tip.node);
      state.node = s;
      if (state.index !== null) focus(state.index);
    }
    function focus(i) {
      i = Math.max(0, Math.min(hist.length - 1, i)); state.index = i;
      const h = hist[i], g = state.g, cross = state.node.querySelector('.sc-chart__cross');
      const cx = g.x(i), cy = g.y(h.ratio_10d), l = cross.querySelector('line'), c = cross.querySelector('circle');
      l.setAttribute('x1', cx); l.setAttribute('x2', cx); c.setAttribute('cx', cx); c.setAttribute('cy', cy);
      cross.setAttribute('visibility', 'visible');
      tip.show({ title: dateWords(h.date) + ' ' + h.date, rows: [
        { value: plain(h.ratio_10d), label: '10-day ratio', tone: 'chart-emphasis' },
        { value: num(h.up4), label: 'up 4%', tone: 'chart-context' },
        { value: num(h.down4), label: 'down 4%', tone: 'chart-context' }
      ], meta: isNum(line) ? (h.ratio_10d >= line ? 'at or above Bonde’s line' : 'below Bonde’s line') : '' }, { px: cx, py: 0 });
    }
    function clearFocus() { state.index = null; const cross = state.node && state.node.querySelector('.sc-chart__cross'); if (cross) cross.setAttribute('visibility', 'hidden'); tip.hide(); }
    host.addEventListener('keydown', (e) => {
      const start = state.index === null ? hist.length - 1 : state.index;
      if (e.key === 'ArrowLeft') focus(state.index === null ? start : start - 1);
      else if (e.key === 'ArrowRight') focus(state.index === null ? start : start + 1);
      else if (e.key === 'Home') focus(0); else if (e.key === 'End') focus(hist.length - 1);
      else if (e.key === 'Escape') clearFocus(); else return;
      e.preventDefault();
    });
    host.addEventListener('blur', clearFocus);
    draw();
    if (w.ResizeObserver) new w.ResizeObserver(() => { const W = Math.max(280, host.clientWidth || 640); if (state.g && Math.abs(W - state.g.W) >= 4) draw(); }).observe(host);
    const twin = el('div');
    SC().tableTwin(twin, { caption: '10-day ratio by session, oldest first', summary: 'table view · ' + hist.length + ' sessions',
      head: ['session', 'up 4%', 'down 4%', '10-day ratio'], rows: hist.map((h) => [h.date, num(h.up4), num(h.down4), plain(h.ratio_10d)]) });
    fig.appendChild(twin.firstChild);
    const ratioNote = (b.notes || []).find((n) => n && n.key === 'ratio_10d');
    fig.appendChild(el('figcaption', { 'class': 'sc-chart-caption' }, [
      el('p', { text: 'Counts over ' + num(b.universe) + ' common stocks with a bar on ' + dateWords(b.date) + '; ratio = Σ up 4% ÷ Σ down 4% over ' + plain((b.rules || {}).ratio_long_sessions) + ' sessions. The dashed line is the archived yellow threshold.' + (ratioNote ? ' Bonde: ' + ratioNote.text + '.' : '') }),
      el('p', { 'data-history-reread': '', text: 'The ' + plural(hist.length, 'session') + ' in this chart and its table are this run’s own re-reading over the stocks it measured on ' + dateWords(b.date) + ', so an earlier session’s counts can differ from what that night published. A published verdict is never recomputed.' })
    ]));
  }

  // ---------------------------------------------------------------- the ticket
  function ticket(o) {
    // Fidelity's field order: Action · Quantity · Symbol · Order type · Stop
    // price · Limit price · Time in force; then the conditional leg.
    if (!o) return null;
    const type = words(o.order_type || '').toUpperCase(), tif = String(o.time_in_force || '').toUpperCase();
    const parts = [type];
    if (isNum(o.stop_price)) parts.push('stop ' + usd(o.stop_price));
    if (isNum(o.limit_price)) parts.push('limit ' + usd(o.limit_price));
    parts.push(tif);
    const lines = [String(o.action || '').toUpperCase() + ' ' + num(o.quantity) + ' ' + (o.symbol || ''), parts.join(' · ')];
    if (o.then) {
      const t = o.then, cond = o.conditional === 'one_triggers_the_other' ? 'OTO' : words(o.conditional || '').toUpperCase();
      const tp = [words(t.order_type || '').toUpperCase()];
      if (isNum(t.stop_price)) tp.push('stop ' + usd(t.stop_price));
      if (isNum(t.limit_price)) tp.push('limit ' + usd(t.limit_price));
      tp.push(String(t.time_in_force || '').toUpperCase());
      lines.push('then ' + cond + ' → ' + String(t.action || '').toUpperCase() + ' ' + num(t.quantity) + ' ' + (o.symbol || '') + ' · ' + tp.join(' · '));
    }
    return lines;
  }
  // The guard every current-ticket action asks immediately before it acts:
  // null to go ahead, else the reason it is refused NOW. It re-reads the clock
  // rather than trusting the answer the surface was drawn with.
  //: the last refusal a copy control gave, so the reader is told it did not
  //: copy even though the surface it was on is rebuilt in the same breath
  let copyRefused = null;
  // the morning go / cancel's refusal (docs/app-confirm.js, on the site's shell alone), and the event check's
  const confirmed = (c) => (SCStock.confirm ? SCStock.confirm.cancelled(c) : null);
  const morningRefusal = (c) => confirmed(c) || SCStock.observations.refusal(c);
  function candidateAvailability(c) {
    const cancelled = confirmed(c);
    if (cancelled && av && av.offered) return Object.assign({}, av, { offered: false, reason: cancelled, lead: 'morning check: cancel', observationBlocked: true });
    const refusal = SCStock.observations.refusal(c);
    return refusal && av && av.offered ? Object.assign({}, av, { offered: false, reason: refusal, lead: SCStock.observations.facts().pending ? 'morning check pending' : 'morning event restriction', observationBlocked: true }) : av;
  }
  function copyGuard(plan) {
    if (!current || !current.run) return 'No record is loaded, so there is no ticket to copy.';
    const nowAv = clockPinned ? av : availability(current, new Date());
    if (!nowAv.offered) return nowAv.reason;
    const candidate = model && Object.values(model.stages).flat().find(c => c.plan === plan);
    if (!candidate) return 'This copy control belongs to an earlier publication. Inspect the current recorded plan before copying.';
    return morningRefusal(candidate);
  }
  // A copy is an ACTION, and the clock may have moved since the button was
  // drawn: a reader who opened the disclosure at 9:55 and copied at 10:02
  // would otherwise carry a ticket out of a window that closed in between. So
  // the guard is asked again here, immediately before the write, and a refusal
  // replaces the button with its reason rather than copying anyway.
  function copyButton(getText, pre, guard, label) {
    label = label || 'Copy';
    const btn = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'button', text: label, 'data-copy': '' });
    btn.addEventListener('click', () => {
      const refusal = guard ? guard() : null;
      if (refusal) {
        btn.disabled = true;
        btn.textContent = 'No longer offered';
        // recorded as page state first: catching the page up rebuilds the very
        // surface this button is in, so a note appended here would not survive
        copyRefused = { ticker: pre && pre.getAttribute('data-ticker'), text: 'Nothing was copied: ' + refusal };
        reclock();
        return;
      }
      const text = getText();
      const done = () => { btn.textContent = 'Copied'; setTimeout(() => { btn.textContent = label; }, 1600); };
      const fallback = () => {
        try { pre.hidden = false; const range = d.createRange(); range.selectNodeContents(pre); const sel = w.getSelection(); sel.removeAllRanges(); sel.addRange(range); btn.textContent = 'Selected — press Ctrl/Cmd+C'; setTimeout(() => { btn.textContent = label; }, 2400); } catch (e) { /* nothing to do */ }
      };
      if (w.navigator && w.navigator.clipboard && w.navigator.clipboard.writeText) w.navigator.clipboard.writeText(text).then(done, fallback);
      else fallback();
    });
    return btn;
  }
  // What the record published for a ticket the clock has withdrawn: the same
  // lines, printed and dated, with no copy control. A window that ended is
  // not a reason to hide what was published for it -- the reader may need to
  // read back an order already sitting in a broker -- but it is every reason
  // not to hand it over as something to place now.
  function recordedTicket(plan, avail, burst) {
    const lines = ticket(plan.order_json) || [];
    const wrap = el('div', { 'class': 'ss-order ss-order--history', 'data-recorded-ticket': plan.ticker || '' });
    wrap.appendChild(el('div', { 'class': 'ss-order__head' }, [
      el('span', { 'class': 'sc-eyebrow', style: 'margin:0', text: 'what the record published for ' + dateWords(avail.timing.session) }),
      chip(avail.lead, PHASE_TONE[avail.phase])]));
    const pre = el('pre', { 'class': 'ss-order__pre', 'data-recorded': '', 'data-ticker': plan.ticker || '' });
    lines.forEach((line, i) => { if (i) pre.appendChild(d.createTextNode('\n')); pre.appendChild(el('span', { text: line })); });
    wrap.appendChild(pre);
    wrap.appendChild(el('p', { 'class': 'ss-order__readback', text: 'History, not an order to place. ' + cancelLine() }));
    wrap.appendChild(partFillNote());
    if (burst) wrap.appendChild(buyStopNote());
    return wrap;
  }
  // the order, as written by the run: shown only when the plan carries one,
  // the page is not stale, pending or without a verdict, AND the session its
  // entry window belongs to has not had that window close
  function orderBlock(plan, extraHint, withheld, burst) {
    const lines = withheld ? null : ticket(plan.order_json);
    const wrap = el('div', { 'class': 'ss-order' });
    if (!lines) { wrap.appendChild(el('p', { 'class': 'sc-hint', text: extraHint || 'No order.' })); return wrap; }
    const pre = el('pre', { 'class': 'ss-order__pre', 'data-order': '', 'data-ticker': plan.ticker || '' });
    lines.forEach((line, i) => { if (i) pre.appendChild(d.createTextNode('\n')); pre.appendChild(el('span', { text: line })); });
    wrap.appendChild(el('div', { 'class': 'ss-order__head' }, [el('span', { 'class': 'sc-eyebrow', style: 'margin:0', text: 'the order, in Fidelity’s field order' }), copyButton(() => pre.textContent, pre, () => copyGuard(plan))]));
    wrap.appendChild(pre);
    if (plan.order_line) wrap.appendChild(el('p', { 'class': 'ss-order__readback', text: 'Read it back: ' + plan.order_line }));
    const terms = (plan.order_terms || []).filter((t) => typeof t === 'string' && t);
    if (terms.length) {
      wrap.appendChild(el('div', { 'class': 'sc-eyebrow', style: 'margin-top:10px', text: 'what the ticket enforces, and what it leaves to you' }));
      wrap.appendChild(el('ul', { 'class': 'ss-notes ss-order__terms' }, terms.map((t) => el('li', { text: t }))));
    }
    wrap.appendChild(partFillNote());
    if (burst) wrap.appendChild(buyStopNote());
    return wrap;
  }
  function stopWords(plan) {
    const basis = STOP_BASIS[plan.stop_basis] || (plan.stop_basis === 'max_stop' ? plain(plan.stop_pct) + '% under the limit (the bar does not support it)' : words(plan.stop_basis));
    return usd(plan.stop) + ' · ' + basis;
  }

  // ---------------------------------------------------------------- the chart panel: modes, ranges, preferences
  // One geometry, three drawings (app-chart.js `mode`) and three ranges. The
  // mode, the range and the close-line toggle are the reader's preferences,
  // kept in this browser and applied to every stock; a blocked store keeps
  // the defaults and still applies a choice for the session.
  const CHART_PREFS_KEY = 'spicystock:chart:v1';
  const CHART_MODES = ['setup', 'candles', 'line'];
  const MODE_WORDS = { setup: 'Setup', candles: 'Candles', line: 'Line' };
  const CHART_RANGES = ['setup', '60', '120'];
  const RANGE_WORDS = { setup: 'Setup range', '60': '60 sessions', '120': '120 sessions' };
  const SETUP_PAD_MIN = 8;          // sessions of context before the base in the Setup range (presentation)
  const SETUP_PAD_FRACTION = 0.6;   // or this share of the base's length, whichever is more (presentation)
  const prefs = { mode: 'setup', range: 'setup', closeLine: false };
  function loadPrefs() {
    try {
      const raw = w.localStorage && w.localStorage.getItem(CHART_PREFS_KEY), saved = raw ? JSON.parse(raw) : null;
      if (saved && CHART_MODES.indexOf(saved.mode) >= 0) prefs.mode = saved.mode;
      if (saved && CHART_RANGES.indexOf(String(saved.range)) >= 0) prefs.range = String(saved.range);
      if (saved && typeof saved.closeLine === 'boolean') prefs.closeLine = saved.closeLine;
    } catch (e) { /* a blocked or corrupt store keeps the defaults */ }
  }
  function savePrefs() { try { w.localStorage.setItem(CHART_PREFS_KEY, JSON.stringify(prefs)); } catch (e) { /* not remembered; still applied */ } }
  const idxOf = (series, date) => series.findIndex((x) => x && x.date === date);
  // the bars a range shows, with the words that disclose it. The Setup range
  // frames the base (the burst's base, the coil's box) with a short run of
  // context before it; without base dates it says so and shows 60 sessions.
  function rangeSlice(c, range) {
    const all = c.series, dates = c.stage === 'bursts' ? ((c.row.quality || {}).base || {}) : (c.row.box || {});
    if (range === 'setup') {
      const bs = dates.start ? idxOf(all, dates.start) : -1, be = dates.end ? idxOf(all, dates.end) : -1;
      if (bs >= 0 && be >= bs) {
        const pad = Math.max(SETUP_PAD_MIN, Math.round((be - bs + 1) * SETUP_PAD_FRACTION)), from = Math.max(0, bs - pad);
        return { series: all.slice(from), range: 'setup', note: 'the base and ' + plural(bs - from, 'session') + ' before it', fallback: false };
      }
      const series = all.slice(-60);
      return { series: series, range: 'setup', note: 'Setup range unavailable, no base dates recorded: the last ' + series.length + ' sessions', fallback: true };
    }
    const series = all.slice(-(+range));
    return { series: series, range: range, note: 'the last ' + series.length + ' sessions', fallback: false };
  }
  function chartOptionsFor(c, series, height) {
    const o = c.stage === 'bursts' ? burstChartOptions(c.row, series, height) : coilChartOptions(c.row, series, height);
    // a tonight's burst the run wrote no plan for shows the scanner's own levels; the words above the chart say they are no order
    const own = HOME && c.stage === 'bursts' && !c.plan && !text(c.signalSession) ? HOME.levels(c) : null;
    if (own && isNum(own.stop)) { o.stop = own.stop; o.trigger = own.trigger; o.entryLow = own.trigger; o.entryHigh = own.limit; }
    // Focus may end before the signal: never label its last candle a burst.
    if (c.stage === 'bursts') o.burstIndex = idxOf(series, signalDate(c));
    if (series.length && c.series.length && series[series.length - 1].date !== c.series[c.series.length - 1].date) o.futureSlots = 0;
    o.mode = prefs.mode; o.closeLine = prefs.closeLine; o.gutterLabels = true; o.head = false;
    // "tomorrow" is only true of a chart drawn from tonight's record; a saved
    // setup's chart is of a night that has already had its next session
    if (text(c.signalSession)) o.futureLabel = 'the session after →';
    return o;
  }
  function burstChartOptions(b, series, height) {
    const plan = b.plan || {}, q = b.quality || {}, base = q.base || {};
    const check = {}; (q.checks || []).forEach((c) => { if (c && c.key) check[c.key] = c; });
    let box = null;
    if (base.start && base.end && isNum(base.low) && isNum(base.high)) {
      let bs = idxOf(series, base.start), be = idxOf(series, base.end);
      if (be >= 0) { if (bs < 0) bs = 0; box = { start: bs, end: be, low: base.low, high: base.high, depthPct: base.depth_pct }; }
    }
    const up = check.two_days && check.two_days.values ? check.two_days.values.up_run : null;
    const rng = check.range_expansion ? check.range_expansion.value : null;
    return {
      ticker: b.ticker,
      card: true, compact: false, futureSlots: 6, targetRuler: true, ma: [], volumeAvg: 20,
      burstIndex: series.length - 1, box: box,
      // the buy stop is the trigger; the zone's top is the limit, its floor the skip line
      stop: plan.stop, trigger: plan.entry_ref, entryLow: plan.entry_low, entryHigh: plan.entry_high,
      targetLow: plan.targets ? plan.targets.low : null, targetHigh: plan.targets ? plan.targets.high : null, targetRef: plan.planned_entry,
      upDays: isNum(up) ? up : 0, breakdownIndexes: (base.breakdown_dates || []).map((d) => idxOf(series, d)).filter((i) => i >= 0),
      burstVolumeRatio: volumeRatio(b).value, rangeExpansion: isNum(rng) ? rng : null,
      ariaLabel: b.summary || null, height: height
    };
  }
  function coilChartOptions(c, series, height) {
    const plan = c.plan || {}, box = c.box || {};
    let bx = null;
    if (box.start && box.end && isNum(box.low) && isNum(box.high)) {
      let bs = idxOf(series, box.start), be = idxOf(series, box.end);
      if (be >= 0) { if (bs < 0) bs = 0; bx = { start: bs, end: be, low: box.low, high: box.high }; }
    }
    const t = plan.targets || {};
    return {
      ticker: c.ticker,
      card: true, compact: false, futureSlots: 6, targetRuler: true, ma: [], volumeAvg: 20,
      burstIndex: null, box: bx,
      stop: plan.stop, trigger: plan.trigger, entryLow: plan.trigger, entryHigh: plan.limit,
      targetLow: isNum(t.low) ? t.low : null, targetHigh: isNum(t.high) ? t.high : null, targetRef: plan.limit,
      ariaLabel: c.ticker + ' daily chart: a coil of ' + plain(box.sessions) + ' sessions between ' + usd(box.low) + ' and ' + usd(box.high) + (isNum(plan.trigger) ? ', buy stop at ' + usd(plan.trigger) + ' with the limit ' + usd(plan.limit) + ' and the stop ' + usd(plan.stop) : ', no ticket') + '. Use the arrow keys to step through the sessions; the table view below lists the same numbers.',
      height: height
    };
  }
  SCStock.chartOptions = burstChartOptions;

  // ---------------------------------------------------------------- the view model
  // A small adapter over the record, and the only place the page decides
  // which words describe a stock. Every status is read off a field the run
  // wrote (trades[], cash_budget.cut[].kind, plan.eligible, plan.action,
  // plan.shares, quality.vetoes, the grade against the archived
  // rules.pipeline.trade_grades); every sentence beside it is the record's
  // own. Nothing here scans, grades, sizes or fetches.
  const STATUS_WORDS = {
    ticket: ['ticket', 'good'], vetoed: ['vetoed', 'danger'], below_grade: ['no ticket', 'neutral'], not_admitted: ['no ticket', 'neutral'],
    route: ['dollar scan alone', 'neutral'],
    no_plan: ['no ticket', 'neutral'], no_order: ['no order', 'neutral'], watch: ['watch', 'neutral'],
    reader_required: ['research only', 'neutral'], existing_position: ['already reserved', 'neutral'],
    duplicate: ['duplicate setup', 'neutral']
  };
  function readerCoverage(b) {
    const cl = b.claude || {}, recorded = b.reader_coverage;
    const accepted = cl.source === 'claude' && ['A+', 'A', 'B', 'C', 'skip'].includes(b.grade) && cl.grade === b.grade && !cl.error;
    if (accepted) return { state: 'accepted', label: 'Reader reviewed',
      detail: 'Mechanical grade ' + (b.grade_mechanical || 'unknown') + '; reader-reviewed final grade ' + (b.grade || 'unknown') + '. Accepted review still needs market permission and the existing plan rules; it does not guarantee a ticket.' };
    const policy = ' Research only: an accepted reader review is required before a new burst plan. Missing review is not a measured setup failure.';
    if (recorded === 'fallback' || cl.source === 'fallback') return { state: 'fallback', label: 'Reader fallback',
      detail: 'Graded by the checklist alone; no usable chart-reader judgement. Selected for review, but the result was rejected or unavailable.' + policy };
    if (recorded === 'not_selected_budget' || cl.source === 'not_graded') return { state: 'not_selected_budget', label: 'Not reviewed · call budget',
      detail: 'Not selected within the reader call budget. The grade is mechanical only; reader judgement remains unknown.' + policy };
    return { state: 'unknown', label: b.claude === null ? 'Not reviewed' : 'Reader coverage unknown',
      detail: 'Graded by the checklist alone; no accepted reader review is recorded. The reason for missing coverage is not recorded; reader judgement remains unknown.' + policy };
  }
  function readerChip(b) {
    const coverage = readerCoverage(b), node = chip(coverage.label, 'neutral');
    node.setAttribute('data-reader-coverage', coverage.state);
    return node;
  }
  function statusWords(status) {
    if (CUT_WORDS[status]) return [CUT_WORDS[status], CUT_TONE[status] || 'neutral'];
    return STATUS_WORDS[status] || [words(status || 'no ticket'), 'neutral'];
  }
  // Fidelity's rule for a ticket's attached stop -- the OTO sell stop is
  // released only when the buy fills in full -- and SpicyStock's advice for a
  // part fill, each labelled (knowledge/broker-fidelity.md). Printed through
  // partFillNote() beside every order the page prints -- the ticket's terms,
  // its entry instruction and its dated schedule, which say the stop is live
  // from the fill -- and never inside them or a copied order;
  // report.BROKER_PART_FILL and the handoff's copy are held equal to it by
  // tests/test_docs.py.
  const BROKER_PART_FILL = 'Fidelity’s rule: an OTO’s sell stop is released only when the buy fills in full. SpicyStock’s advice: wherever a ticket, a plan or its dated schedule says the sell stop is attached at or live from the fill, that assumes a full fill; if the buy fills only in part, place a separate Sell Stop Loss, Good ’til Canceled, at the stop for the shares that filled, confirm Fidelity accepts it on shares bought that day, and check that no second sell stop remains for shares you do not hold.';
  const partFillNote = (extra) => el('p', { 'class': 'sc-hint ss-order__broker' + (extra ? ' ' + extra : ''), 'data-broker-part-fill': '', text: BROKER_PART_FILL });
  // Fidelity's stated rule for a buy stop -- entered above the current market
  // price -- and what it means for a BURST ticket, whose buy stop is the burst
  // session's close, or the close plus a cushion under the trigger rule the
  // record archived (src/plan.py burst_trigger()), each
  // labelled (knowledge/broker-fidelity.md, item 2). Printed through
  // buyStopNote() directly after partFillNote() wherever that prints for a
  // burst ticket, and never for a setting-up ticket, whose trigger sits above
  // its last close; never inside a ticket's terms or a copied order.
  // report.BROKER_BUY_STOP and the handoff's copy are held equal to it by
  // tests/test_broker_buy_stop.py.
  const BROKER_BUY_STOP = 'Fidelity’s rule: a buy stop or buy stop-limit order must be entered at a stop price above the current market price. SpicyStock’s advice: a burst ticket’s buy stop is the burst day’s close or a cushion over it (the trigger rule its record archived says which), so it can be entered as written only while the stock trades under the buy stop; which price Fidelity compares it with before the open (the close or a pre-market quote) is unconfirmed. Once the stock trades at or over the buy stop the ticket cannot be entered as written, and SpicyStock offers no other order; the model’s ‘filled at the open’ assumes the order was already resting before the open.';
  const buyStopNote = () => el('p', { 'class': 'sc-hint ss-order__broker', 'data-broker-buy-stop': '', text: BROKER_BUY_STOP });
  // Where a burst ticket's two notes sit on a screen the reader has opened
  // nothing on -- the Burst's action card and the decision summary's entry --
  // they ride under one native disclosure, closed, both in the DOM with their
  // attributes. Printed open, the second note pushed the card's Copy order off
  // the phone screen the card starts on: on the full fixture's ticket at
  // 390 px the control's top sat 602 px under the card's own top with the
  // part-fill note alone and past 844 px, a phone screen's height, with both
  // printed open. Every other site is under
  // something the reader opened themselves and prints the notes open. A
  // setting-up ticket has the one note and keeps it open, as before.
  const brokerNotesFold = () => el('details', { 'class': 'sc-disclosure ss-broker-notes', 'data-broker-notes': '' }, [
    el('summary', null, el('span', null, [d.createTextNode('Broker notes'), el('span', { 'class': 'sc-muted', text: ' · Fidelity’s part-fill and buy-stop rules' })])),
    el('div', { 'class': 'sc-disclosure__body' }, [partFillNote(), buyStopNote()])
  ]);
  // Saying there is no ticket, once. STATUS_WORDS already answers "no ticket"
  // for below_grade, not_admitted and no_plan and CUT_WORDS answers "ticket
  // withheld", so a sentence that leads with those words must not close with
  // them too: the page printed "for observation, no ticket: no ticket" on
  // thirteen fixture stock pages, and "No ticket tonight (no ticket)".
  const NO_TICKET = 'no ticket';
  // a reason that already opens with the words for "there is no ticket"
  const saysNoTicket = (s) => { s = text(s).toLowerCase(); return s.indexOf(NO_TICKET) === 0 || s.indexOf(CUT_WORDS.withheld) === 0; };
  // the record's own reason, else the status words -- but never the bare
  // words "no ticket", which every caller here has already said
  function noTicketWhy(c) {
    const own = text(c && c.reason);
    if (own) return own.replace(/[.]$/, '');
    const w = statusWords(c && c.status)[0];
    return w && w !== NO_TICKET ? w : '';
  }
  // `lead`, then the record's own reason -- or the reason alone when it
  // already leads with those words, so neither is said twice.
  function noTicketPhrase(lead, c) {
    const why = noTicketWhy(c);
    if (!why) return lead;
    return saysNoTicket(why) ? why : lead + ': ' + why;
  }
  // the long form, for the plan disclosure: the reason in full, once
  const noTicketLine = (c) => cap(sentence(noTicketPhrase('No ticket tonight', c)));
  // the short form, for the decision summary, which is a summary: the words
  // the card's chip already wears, with no parenthesis when they are the lead
  // itself. The reason in full belongs to the action area and the disclosure,
  // and the Following hint takes these same short words because it sits
  // directly under the action area that has just printed the reason.
  const noTicketLead = (c) => {
    const w = statusWords(c && c.status)[0];
    return 'No ticket tonight' + (w && w !== NO_TICKET ? ' (' + w + ')' : '') + '.';
  };
  const listRule = (data, key, fallback) => { const r = ((data.rules || {}).pipeline || {})[key]; return Array.isArray(r) && r.length ? r : fallback; };
  // bursts[].admission as src/admission.py wrote it: whether the trade band and the
  // chart reads could consider this name -- the 4% scan's route, or the dollar scan's
  // on a range-expansion, higher-volume day -- read whole or not at all. A record from
  // before the rule carries none and every graded name reads as admitted; a block in
  // a shape this page cannot read is neither admitted nor stopped. Never a grade.
  const ADMISSION_BASES = ['burst_route', 'dollar_expansion', 'dollar_no_expansion'];
  const ADMISSION_CHECKS = ['range_expansion', 'higher_volume'];
  function admissionOf(b) {
    const a = b && b.admission;
    if (a === undefined) return { present: false, admitted: null, basis: null, reason: '', expansion: null };
    const plain = (o) => !!o && typeof o === 'object' && !Array.isArray(o);
    const shown = plain(a) ? a.expansion : null;
    const ok = plain(a) && a.version === 1 && a.policy === 'burst_route_or_dollar_expansion_v1' && typeof a.route === 'string' &&
      ADMISSION_BASES.includes(a.basis) && typeof a.admitted === 'boolean' && a.admitted === (a.basis !== 'dollar_no_expansion') &&
      plain(shown) && ADMISSION_CHECKS.every((k) => shown[k] === true || shown[k] === false || shown[k] === null) &&
      typeof a.reason === 'string' && a.reason.trim() !== '';
    if (!ok) return { present: true, unreadable: true, admitted: null, basis: null, reason: '', expansion: null };
    return { present: true, admitted: a.admitted, basis: a.basis, reason: a.reason, expansion: shown };
  }
  // the same rule re-derived from the row's own route and checklist, for the Morning
  // desk's reconciliation of a version-2 selection: a reading, never a permission
  function routeAdmitted(b) {
    if (!b || typeof b.scan !== 'string') return null;
    if (b.scan === 'burst' || b.scan === 'both') return true;
    if (b.scan !== 'dollar') return null;
    const checks = ((b.quality || {}).checks || []);
    const passed = (letter) => { const c = checks.find((x) => x && x.letter === letter); return c ? c.passed === true : false; };
    return passed('RE') && passed('VOL');
  }
  function admissionWords(b) {
    const a = admissionOf(b);
    if (!a.present) return ' Admission: this record predates the discovery admission rule; every graded name could be planned and read, the dollar scan’s days included.';
    if (a.unreadable) return ' Admission: this record carries an admission block in a shape this page cannot read, so the name is neither read as admitted nor as stopped.';
    return ' Admission: ' + cap(a.reason) + '.';
  }
  // ------------------------------------------------- the record's archived event registry
  // The run applies its event registry only where it builds a plan
  // (src/pipeline.py _make_plans(), make_watchlist()), so a listed row with no
  // plan -- an unplanned burst, an also-quiet coil -- carries no event
  // evidence even when its ticker is in the registry the record archived.
  // registryMatch() mirrors src/event_risk.py classify() over that ARCHIVED
  // registry and the record's own session: the interval includes active_from
  // and excludes active_until, a source or a resolution published after the
  // session is not shown, and a passed review date never clears an entry. The
  // page adds no judgement: the reason is the registry's own, composed as
  // classify() composes it (tests/fixtures/event-registry/classify_parity.py
  // holds the two equal, the boundary days included).
  const DAY = /^\d{4}-\d{2}-\d{2}$/;
  const REGISTRY_SYMBOL = /^[A-Z][A-Z0-9.\-]*$/;
  const REGISTRY_LEAD = 'Known cash-acquisition event: ';
  const REGISTRY_OVERDUE = ' The manual review is overdue; new entries remain withheld pending a source review.';
  const REGISTRY_NONE = 'No applicable entry in the manual event registry; live news and other corporate events have not been cleared.';
  const isDay = (v) => typeof v === 'string' && DAY.test(v) && !!parseISO(v) && toISO(parseISO(v)) === v;
  // { present, readable, registry }: present is false for a record that
  // predates the registry; readable is false for a block the page will not
  // index into, which flags nothing and says so on the Method view.
  function registryOf(data) {
    const rules = (data && data.rules) || {};
    if (rules.event_risk === undefined) return { present: false, readable: false, registry: null };
    const reg = rules.event_risk && typeof rules.event_risk === 'object' ? rules.event_risk.registry : null;
    const readable = !!reg && typeof reg === 'object' && isDay(reg.reviewed_on) && Array.isArray(reg.events) && reg.events.every((e) =>
      !!e && typeof e === 'object' && typeof e.symbol === 'string' && typeof e.reason === 'string' && isDay(e.active_from) && isDay(e.review_due) &&
      (e.active_until === null || e.active_until === undefined || isDay(e.active_until)) &&
      Array.isArray(e.sources) && e.sources.every((x) => !!x && typeof x === 'object' && isDay(x.published_on)) &&
      (e.resolution === null || e.resolution === undefined || (typeof e.resolution === 'object' && isDay(e.resolution.published_on))));
    return { present: true, readable: readable, registry: readable ? reg : null };
  }
  function registryMatch(ticker, session, registry) {
    const symbol = typeof ticker === 'string' ? ticker.trim().toUpperCase() : '';
    if (!registry || !REGISTRY_SYMBOL.test(symbol) || !isDay(session)) return null;
    const matches = [];
    registry.events.forEach((event) => {
      if (event.symbol !== symbol || session < event.active_from) return;
      if (event.active_until !== null && event.active_until !== undefined && session >= event.active_until) return;
      const m = Object.assign({}, event);
      m.sources = event.sources.filter((x) => x.published_on <= session);
      m.evidence_as_of = m.sources.reduce((newest, x) => (newest === null || x.published_on > newest ? x.published_on : newest), null);
      if (m.resolution && m.resolution.published_on > session) { delete m.resolution; m.active_until = null; }
      m.review_overdue = session > event.review_due;
      matches.push(m);
    });
    const overdue = matches.some((m) => m.review_overdue);
    return { version: 1, registry_reviewed_on: registry.reviewed_on, session: session, symbol: symbol, blocked: matches.length > 0,
      status: overdue ? 'review_required' : matches.length ? 'known_event' : 'not_in_registry',
      reason: matches.length ? REGISTRY_LEAD + matches.map((m) => m.reason).join(' ') + (overdue ? REGISTRY_OVERDUE : '') : REGISTRY_NONE,
      matches: matches };
  }
  SCStock.registryMatch = registryMatch;
  // The Method view's one line for the registry: its entries, its last review
  // and how many of the entries in force at this record's session are past
  // their own review date. Counted from the archived registry and the
  // session, with no clock of the page's.
  function registryLine(data) {
    const r = registryOf(data), session = text(((data || {}).run || {}).session);
    if (!r.present) return 'Event registry: this record predates it; no list of known deals was archived with it.';
    if (!r.readable || !isDay(session)) return 'Event registry: this record archives a registry in a shape this page cannot read, so no listed stock is flagged from it.';
    const events = r.registry.events, n = events.length;
    const inForce = events.filter((e) => session >= e.active_from && !(e.active_until !== null && e.active_until !== undefined && session >= e.active_until));
    const overdue = inForce.filter((e) => session > e.review_due);
    const days = Math.round((parseISO(session) - parseISO(r.registry.reviewed_on)) / 86400000);
    const kind = events.every((e) => e.kind === 'cash_acquisition') ? 'known cash-acquisition ' : 'known-event ';
    const nextDue = inForce.map((e) => e.review_due).sort()[0];
    const state = !inForce.length ? 'none is in force at this session'
      : overdue.length ? overdue.length + ' of the ' + inForce.length + ' in force at this session ' + (overdue.length === 1 ? 'is past its review date and stays blocked' : 'are past their review dates and stay blocked')
        : 'none of the ' + inForce.length + ' in force at this session is past its review date (next due ' + nextDue + ')';
    return 'Event registry: ' + n + ' ' + kind + (n === 1 ? 'entry' : 'entries') + ', a manual list last reviewed ' + r.registry.reviewed_on +
      (days >= 0 ? ' (' + plural(days, 'day') + ' before this session)' : ' (after this session)') + '; ' + state +
      '. It is not a news screen: a stock that is not listed has not been cleared.';
  }

  function buildModel(data) {
    const trades = data.trades || [], cb = data.cash_budget || {}, cuts = {};
    (cb.cut || []).forEach((c) => { if (c && c.ticker && (!c.setup_kind || c.setup_kind === 'burst') && !cuts[c.ticker]) cuts[c.ticker] = c; });
    const reg = (data.breadth || {}).regime || {}, verdict = reg.verdict;
    const tradeGrades = listRule(data, 'trade_grades', ['A+', 'A']), yellowGrades = listRule(data, 'yellow_grades', ['A+']);
    // a row the run built no plan for carries no event evidence of its own:
    // its ticker is read against the record's archived registry (registryMatch)
    const archived = registryOf(data).registry, signalSession = text((data.run || {}).session);
    const dealOf = (ticker, plan) => { const m = plan ? null : registryMatch(ticker, signalSession, archived); return m && m.blocked ? m : null; };
    const bursts = (data.bursts || []).filter((b) => b && b.ticker).map((b, i) => {
      const plan = b.plan || null, q = b.quality || {}, vetoes = q.vetoes || b.vetoes || [], cut = cuts[b.ticker] || null, adm = admissionOf(b);
      let status, reason;
      if (trades.indexOf(b.ticker) >= 0 && plan && plan.order_json) { status = 'ticket'; reason = plan.order_line || ''; }
      else if (cut && cut.kind) { status = cut.kind; reason = cut.reason || ''; }
      else if (plan && plan.eligible === false) { status = 'withheld'; reason = plan.reason || ''; }
      else if (plan && plan.action === 'no_new_longs') { status = 'no_new_longs'; reason = plan.reason || 'breadth sizes new positions at zero tonight'; }
      else if (plan && plan.shares === 0) { status = 'no_shares'; reason = plan.reason || 'the size came to zero whole shares'; }
      else if (vetoes.length) { status = 'vetoed'; reason = 'veto: ' + vetoList(vetoes, q, data); }
      else if (tradeGrades.indexOf(b.grade) < 0) {
        const miss = (q.checks || []).find((c) => c && !c.pass);
        status = 'below_grade';
        reason = 'graded ' + (b.grade || '—') + ', under the ' + tradeGrades.join('/') + ' line' + (miss ? ' · misses ‘' + (miss.label || words(miss.key) || 'a check') + '’' : '');
      }
      // the discovery admission stopped it: the record's own reason, before the night's regime
      else if (adm.present && adm.admitted === false) { status = 'route'; reason = adm.reason; }
      else if (verdict === 'yellow' && yellowGrades.indexOf(b.grade) < 0) { status = 'not_admitted'; reason = 'a yellow night admits ' + yellowGrades.join('/') + ' only'; }
      else if (reg.size_multiplier === 0 || verdict === 'red') { status = 'no_new_longs'; reason = 'no new longs: breadth is ' + (verdict || 'red'); }
      else if (!plan && readerCoverage(b).state !== 'accepted') { status = 'reader_required'; reason = readerCoverage(b).label + ': accepted review required before a new plan. Mechanical evidence remains available for research.'; }
      else if (!plan) { status = 'no_plan'; reason = 'the run wrote no plan for this burst'; }
      else { status = 'no_order'; reason = plan.reason || 'no order was written for this plan'; }
      const flags = (b.flags || []).slice();
      (plan && plan.flags || []).forEach((f) => { if (flags.indexOf(f) < 0) flags.push(f); });
      return { id: 'bursts:' + b.ticker, stage: 'bursts', ticker: b.ticker, name: text(b.name), rank: isNum(b.rank) ? b.rank : i + 1,
        grade: b.grade || null, score: b.score, admitted: adm.admitted, status: status, reason: reason, cut: cut, plan: plan, deal: dealOf(b.ticker, plan), row: b, quiet: false, flags: flags,
        series: Array.isArray(b.series) ? b.series.filter((x) => x && x.date) : [],
        measures: [['gain', pct(b.gain_pct)], ['vol', isNum(volumeRatio(b).value) ? volumeTimes(b) + '×' : '—'], ['close', usd(b.close)]] };
    });
    const wl = data.watchlist || {};
    const coil = (r, i, quiet) => {
      const plan = quiet ? null : (r.plan || null), box = r.box || {};
      let status, reason;
      if (quiet) { status = 'watch'; reason = 'also quiet: on no list tonight, no plan and no ticket'; }
      else if (plan && plan.allocation && !plan.allocation.admitted && plan.action === 'refused' && plan.eligible !== false) { status = plan.allocation.reason || 'no_order'; reason = plan.reason || ''; }
      else if (plan && plan.eligible === false) { status = 'withheld'; reason = plan.reason || ''; }
      else if (plan && plan.action === 'no_new_longs') { status = 'no_new_longs'; reason = plan.reason || 'breadth sizes new positions at zero tonight; keep the alert, place nothing'; }
      else if (plan && plan.order_json) { status = 'ticket'; reason = plan.order_line || ''; }
      else if (plan && plan.shares === 0) { status = 'no_shares'; reason = plan.reason || 'the size came to zero whole shares'; }
      else if (plan) { status = 'no_order'; reason = plan.reason || 'no order was written for this plan'; }
      else { status = 'watch'; reason = 'on the list; the run wrote no plan for it'; }
      return { id: 'setting-up:' + r.ticker, stage: 'setting-up', ticker: r.ticker, name: text(r.name), rank: i + 1, grade: null, score: null,
        status: status, reason: reason, cut: null, plan: plan, deal: dealOf(r.ticker, plan), row: r, quiet: !!quiet, flags: plan && plan.flags ? plan.flags.slice() : [],
        series: Array.isArray(r.series) ? r.series.filter((x) => x && x.date) : [],
        measures: [['quiet', plain(r.quiet_days) + ' d'], ['range', plain(r.range_pct) + '%'], quiet ? ['close', usd(r.close)] : ['box', plain(box.sessions) + ' s']] };
    };
    const top = (wl.top || []).filter((r) => r && r.ticker), seen = {};
    top.forEach((r) => { seen[r.ticker] = true; });
    const settingUp = top.map((r, i) => coil(r, i, false))
      .concat((wl.also_quiet || []).filter((r) => r && r.ticker && !seen[r.ticker]).map((r, i) => coil(r, top.length + i, true)));
    const stages = { bursts: bursts, 'setting-up': settingUp }, byId = {};
    STAGES.forEach((s) => stages[s].forEach((c) => { byId[c.id] = c; }));
    const count = (list, f) => list.filter(f).length;
    return { stages: stages, byId: byId, defaultStage: bursts.length ? 'bursts' : settingUp.length ? 'setting-up' : 'bursts',
      tickets: { bursts: count(bursts, (c) => c.status === 'ticket'), 'setting-up': count(settingUp, (c) => c.status === 'ticket') },
      counts: wl.counts || {}, tradeGrades: tradeGrades };
  }
  // ------------------------------------------------- the one visible-candidate selector
  // The cards, the map, the counts, the previous/next stepper, the chooser's
  // stage groups and the search all read `visible(stage)`. One list, so the
  // map can never show a population the cards do not.
  const LENS_KEY = 'spicystock:lens:v1';
  const stored = { bursts: null, 'setting-up': null, sort: null };
  function loadLens() {
    try {
      const raw = w.localStorage && w.localStorage.getItem(LENS_KEY), saved = raw ? JSON.parse(raw) : null;
      if (!saved || typeof saved !== 'object') return;
      STAGES.forEach((s) => { if (LENSES[s].some((l) => l[0] === saved[s])) stored[s] = saved[s]; });
      if (SORTS.some((x) => x[0] === saved.sort)) stored.sort = saved.sort;
    } catch (e) { /* a blocked or corrupt store keeps the record's own default */ }
  }
  function saveLens() {
    try { w.localStorage.setItem(LENS_KEY, JSON.stringify({ bursts: stored.bursts, 'setting-up': stored['setting-up'], sort: stored.sort })); } catch (e) { /* not remembered; still applied */ }
  }
  // the lens a first visit opens on: A-quality when this record archived an
  // A or A+ burst, else every burst -- never an empty first screen
  // A-quality is an A or A+ this record archived whose discovery is admitted
  // (admissionOf(): a name the dollar scan alone found without a range-expansion,
  // higher-volume day is research only); a record from before the rule reads
  // every A as admitted, and a block the page cannot read hides nothing
  const aQuality = (c) => model.tradeGrades.indexOf(c.grade) >= 0 && c.admitted !== false;
  function defaultLens(stage) {
    if (stage !== 'bursts') return 'all';
    return model && model.stages.bursts.some(aQuality) ? 'a' : 'all';
  }
  const lensOf = (stage) => state.lens[stage] || defaultLens(stage);
  // the ids this browser's shelf holds for tonight's record, rebuilt only when
  // the shelf changes (a 400-burst stage asks this once per render, not 400 times)
  let followIndex = null;
  function followedIds() {
    if (followIndex) return followIndex;
    followIndex = {};
    try { SCStock.follow.list().forEach((it) => { if (it && it.id) followIndex[it.id] = true; }); } catch (e) { /* an unreadable shelf follows nothing */ }
    return followIndex;
  }
  const invalidateFollow = () => { followIndex = null; };
  function isFollowed(c) {
    const run = current.run || {}, app = current.app || {};
    // the identity is four fields, and this asks for them through the same
    // SCStock.follow.identity() the Follow button uses, so the two cannot drift
    try {
      return !!followedIds()[SCStock.follow.identity({ kind: c.stage === 'bursts' ? 'burst' : 'anticipation',
        ticker: c.ticker, session: run.session || '', rules_version: app.rules_version || '' })];
    } catch (e) { return false; }
  }
  function lensPass(c, lens) {
    if (lens === 'a') return aQuality(c);
    if (lens === 'four') return c.row.scan !== 'dollar' && isNum(c.row.close) && c.row.close >= FOUR_MIN_PRICE;
    if (lens === 'ticket') return c.status === 'ticket';
    if (lens === 'following') return isFollowed(c);
    return true;
  }
  const sortable = (stage) => stage === 'bursts';   // the coils record no session gain or volume ratio of their own
  const sortOf = (stage) => (sortable(stage) ? (stored.sort || state.sort || 'rank') : 'rank');
  // a missing measurement sorts last in either direction; it is never a zero
  function sorted(list, key) {
    if (key === 'rank') return list;
    const value = (c) => (key === 'gain' ? (isNum(c.row.gain_pct) ? c.row.gain_pct : null) : volumeRatio(c.row).value);
    return list.slice().sort((a, b) => {
      const va = value(a), vb = value(b);
      if (!isNum(va) && !isNum(vb)) return a.rank - b.rank;
      if (!isNum(va)) return 1;
      if (!isNum(vb)) return -1;
      return vb - va || a.rank - b.rank;
    });
  }
  const lensed = (stage) => (model.stages[stage] || []).filter((c) => lensPass(c, lensOf(stage)));
  function visible(stage) {
    return sorted(lensed(stage).filter((c) => matches(c, state.query)), sortOf(stage));
  }
  const lensCount = (stage, lens) => (model.stages[stage] || []).filter((c) => lensPass(c, lens)).length;
  // the state that decides which cards exist and in what order; the picks, the
  // map and the stepper are all rebuilt together when it changes
  const picksKey = () => state.stage + '|' + lensOf(state.stage) + '|' + sortOf(state.stage) + '|' + state.query;
  function setLens(stage, lens, remember) {
    state.lens[stage] = lens;
    if (remember) { stored[stage] = lens; saveLens(); }
  }
  const lensIsDefault = (stage) => lensOf(stage) === defaultLens(stage);
  const filtersActive = () => !lensIsDefault(state.stage) || !!state.query || sortOf(state.stage) !== 'rank';

  function pickReason(c) {
    if (c.stage === 'bursts') {
      const s = firstSentence(text(c.row.summary).replace(/^[A-Z0-9.\-]+:\s*/, ''));
      // A ticket's reason is its order line: never a card's summary.
      return s || (c.status === 'ticket' ? '' : sentence(c.reason)) || 'No summary recorded.';
    }
    const r = c.row, box = r.box || {};
    return (r.setups && r.setups.length ? r.setups.join(', ') + ' · ' : '') + (c.quiet ? 'also quiet · ' : '') + plain(r.quiet_days) + ' narrow-range days' + (isNum(box.low) && isNum(box.high) ? ' · box ' + usd(box.low) + '–' + usd(box.high) : '');
  }

  // ---------------------------------------------------------------- state and routes
  // The page's state is the hash: #/explore/<stage>/<TICKER>, #/record,
  // #/market, #/method. The selection is remembered per stage for the
  // session; a route without a symbol resolves to it, else to the stage's
  // first name, and the hash is rewritten to the resolved route (no new
  // history entry) so what is bookmarked is what is shown. The old
  // one-page anchors (#hold, #orders, #trade-X, #burst-X, #closest-miss,
  // #scan-details, #also-quiet) still land where they used to.
  const state = { view: 'explore', stage: null, selected: { bursts: null, 'setting-up': null }, query: '', range: 60, notice: '', picksKey: null, pickContext: null, detailKey: null, gesture: false,
    lens: { bursts: null, 'setting-up': null }, sort: 'rank', pins: [], pinAsk: null };
  let current = null, model = null, st = null, pendingNotice = '', pendingFocus = '', chooserOpener = null;
  //: the shared action-availability answer, recomputed on every render and on
  //: every clock re-reading. `st` is its publication half and stays what it
  //: was; every surface that offers an action asks this and nothing else.
  let av = null;
  //: whether a RECORD is on screen. `failed()` leaves `current` a stub so the
  //: Following shelf and a saved setup still read, and that stub has a `run`
  //: object -- so "is there a record" cannot be asked of `current` alone, and
  //: a clock re-reading over the no-record page would repaint the market bar
  //: with "No verdict." over the sentence saying the record could not be read.
  let loaded = false;
  //: the clock the page is reading. Injected (SCStock.now, or a Date handed to
  //: render) so a test pins an instant; when it is injected, the page does not
  //: move it on its own -- a pinned clock that ticked would be no pin at all.
  let clockAt = null, clockPinned = false;
  const nowAt = () => clockPinned ? new Date(clockAt.getTime()) : new Date();
  //: the route the reader was on before a saved setup was opened over it
  let lastHash = '';
  let demo = false;   // the record is a pipeline-written fixture over a synthetic market
  const LEGACY = {
    hold: { view: 'record', anchor: 'hold' }, record: { view: 'record', anchor: 'record-card' }, breadth: { view: 'market' }, method: { view: 'method' },
    orders: { view: 'explore', open: 'orders' }, scan: { view: 'explore', open: 'scan' }, 'scan-details': { view: 'explore', open: 'scan' },
    'closest-miss': { view: 'explore', open: 'scan', anchor: 'closest-miss' }, tomorrow: { view: 'explore', stage: 'bursts' }, trades: { view: 'explore', stage: 'bursts' },
    alerts: { view: 'explore', stage: 'setting-up' }, 'also-quiet': { view: 'explore', stage: 'setting-up' }, cover: { view: 'explore' }, main: { view: 'explore' }, next: { view: 'explore', anchor: 'next' },
    following: { view: 'setups', anchor: 'following' }
  };
  function parseHash(hash) {
    hash = String(hash || '').replace(/^#/, '');
    if (!hash || hash === '/') return { view: 'explore' };
    if (hash.charAt(0) === '/') {
      const parts = hash.split('/').filter(Boolean).map((p) => { try { return decodeURIComponent(p); } catch (e) { return p; } });
      // A SAVED setup is named by its own identity, not by a stage and a
      // ticker: the symbol may be in another stage tonight, under a newer
      // signal, or in no list at all. `keepView` leaves the reader's view,
      // lens and selection exactly where they were -- the sheet opens over
      // them and closing it puts them back.
      if (parts[0] === 'followed') return parts.length === 2 ? { followed: parts[1], keepView: true } : { view: 'explore', unknown: '#' + hash };
      if (parts[0] === 'following') return { view: 'setups' };
      if (VIEWS.indexOf(parts[0]) < 0) return { view: 'explore', unknown: '#' + hash };
      if (parts[0] === 'method' && parts.length === 2 && reading.terms[parts[1]]) return { view: 'method', topic: parts[1], anchor: 'read-' + parts[1] };
      // the walkthrough keeps its own path, as a reading topic does, so a bookmark reloads to it
      if (parts[0] === 'method' && parts.length === 2 && parts[1] === 'walkthrough') return { view: 'method', topic: 'walkthrough', anchor: 'walkthrough' };
      if (parts[0] !== 'explore') return parts.length > 1 ? { view: parts[0], unknown: '#' + hash } : { view: parts[0] };
      const out = { view: 'explore' };
      if (parts.length > 1) { if (STAGES.indexOf(parts[1]) < 0) return { view: 'explore', unknown: '#' + hash }; out.stage = parts[1]; }
      if (parts.length > 2) out.ticker = parts[2].toUpperCase();
      if (parts.length > 3) out.unknown = '#' + hash;
      return out;
    }
    if (LEGACY[hash]) return Object.assign({ legacy: true }, LEGACY[hash]);
    let m = /^(?:trade|burst)-([A-Za-z0-9.\-]+)$/.exec(hash);
    if (m) return { view: 'explore', stage: 'bursts', ticker: m[1].toUpperCase(), legacy: true };
    m = /^alert-([A-Za-z0-9.\-]+)$/.exec(hash);
    if (m) return { view: 'explore', stage: 'setting-up', ticker: m[1].toUpperCase(), legacy: true };
    return { view: 'explore', unknown: '#' + hash };
  }
  SCStock.parseHash = parseHash;
  function routeHash(stage, id) {
    const c = id && model && model.byId[id];
    return '#/explore/' + stage + (c ? '/' + encodeURIComponent(c.ticker) : '');
  }
  function navigate(hash) {
    if (w.location.hash === hash) applyRoute(parseHash(hash));
    else w.location.hash = hash;
  }
  SCStock.navigate = navigate;
  function inspectRecordedChart(request) {
    const refuse = reason => ({ ok: false, reason });
    const changed = 'This chart action belongs to another publication or unverified evidence. Reload the research and try again.';
    const hashes = SCStock.observations.facts(), run = current && current.run || {}, pub = request && request.publication;
    const digest = value => typeof value === 'string' && /^[a-f0-9]{64}$/.test(value);
    if (!current || !model || !request || !pub || request.kind !== 'anticipation' ||
        !digest(request.recordHash) || request.recordHash !== hashes.recordHash || request.projected !== hashes.projected ||
        !digest(pub.data_sha256) || pub.data_sha256 !== hashes.canonicalHash ||
        !digest(pub.reader_sha256) || pub.reader_projection_version !== 1 || (hashes.projected && pub.reader_sha256 !== hashes.recordHash) ||
        !digest(pub.context_sha256) || pub.context_sha256 !== (run.evidence || {}).context_sha256 ||
        pub.rules_version !== (current.app || {}).rules_version || String(pub.run_id) !== String(run.run_id) ||
        pub.measured_session !== run.session || pub.applicable_session !== (run.timing || {}).applicable_session || pub.published_at !== run.published_at)
      return refuse(changed);
    const rows = ((current.watchlist || {}).top || []).filter(row => row && row.ticker === request.ticker);
    if (rows.length !== 1) return refuse('The matching anticipation setup is unavailable in this publication.');
    const row = rows[0], evidence = row.evidence || {}, wanted = request.evidence || {}, source = evidence.source || {}, planning = evidence.planning || {};
    if (![wanted.id, wanted.source_sha256, wanted.plan_sha256].every(digest) || wanted.id !== evidence.id ||
        wanted.source_sha256 !== source.sha256 || wanted.plan_sha256 !== planning.output_sha256 ||
        evidence.kind !== request.kind || evidence.ticker !== request.ticker || evidence.session !== run.session ||
        evidence.context_sha256 !== pub.context_sha256 || evidence.rules_version !== pub.rules_version)
      return refuse(changed);
    const candidates = model.stages['setting-up'].filter(c => c.row === row && c.ticker === request.ticker && !c.quiet);
    if (candidates.length !== 1 || !candidates[0].series.length) return refuse('The matching recorded chart is unavailable in this publication.');
    const candidate = candidates[0], route = routeHash(candidate.stage, candidate.id);
    // Validate and route in one turn so an asynchronous hash event cannot
    // substitute a same-ticker chart from a newly loaded publication.
    try { if (w.location.hash !== route) w.history.pushState(null, '', route); }
    catch (_) { return refuse('The recorded chart could not be opened in this browser.'); }
    SCStock.morning.closeForInspection();
    revealExplicitCandidate(candidate);
    pendingFocus = 'explicit-detail'; state.gesture = true;
    applyRoute(parseHash(route));
    return { ok: true, reason: '' };
  }
  SCStock.inspectRecordedChart = inspectRecordedChart;
  const reducedMotion = () => !!(w.matchMedia && w.matchMedia('(prefers-reduced-motion: reduce)').matches);
  const scrollTo = (node) => { if (node && node.scrollIntoView) node.scrollIntoView({ block: 'start', behavior: reducedMotion() ? 'auto' : 'smooth' }); };
  const desktopCards = () => !narrow() && $('workspace').getAttribute('data-discover') === 'cards';
  // Reveal only within the owning scroller. scrollIntoView also moves the
  // document, which used to send the neighboring stock out of sight.
  function revealWithin(node, host, horizontal) {
    if (!node || !host || !host.clientHeight) return;
    const r = node.getBoundingClientRect(), box = host.getBoundingClientRect();
    const start = horizontal ? r.left : r.top, end = horizontal ? r.right : r.bottom;
    const low = (horizontal ? box.left + host.clientLeft : box.top + host.clientTop) + 4;
    const high = low + (horizontal ? host.clientWidth : host.clientHeight) - 8;
    const delta = start < low ? start - low : end > high ? Math.min(end - high, start - low) : 0;
    if (horizontal) host.scrollLeft += delta; else host.scrollTop += delta;
  }
  function revealPick(node) {
    if ($('workspace').getAttribute('data-discover') !== 'cards') return;
    revealWithin(node && (node.closest('.ss-pick-item') || node), $('pick-list'), narrow());
  }
  function revealSelectedPick() { revealPick($('pick-list').querySelector('.ss-pick[aria-pressed="true"]')); }
  function syncPaneMode() {
    const pane = desktopCards(), list = $('pick-list'), detail = $('detail');
    detail.tabIndex = pane ? 0 : -1;
    if (!pane) detail.scrollTop = 0;
    if (narrow()) list.scrollTop = 0; else list.scrollLeft = 0;
  }
  const savedHash = (id) => '#/followed/' + encodeURIComponent(id);
  // an old My setups link, on the shell that no longer has the view
  function toDesk(route) {
    if (DESK || !(route.followed || route.view === 'setups')) return false;
    w.location.replace('desk.html' + w.location.hash); return true;
  }
  function applyRoute(route, first) {
    // an old bookmark into a retired view opens the shell that still has it
    if (toDesk(route)) return;
    helpUI.dismiss(false);
    const previousView = state.view;
    if (route.followed && readingReturn && w.location.hash === readingReturn.hash) state.view = readingReturn.view;
    state.view = route.keepView && VIEWS.indexOf(state.view) >= 0 ? state.view : (VIEWS.indexOf(route.view) >= 0 ? route.view : 'explore');
    if (!model) { showView(false); if (route.followed) openSaved(route.followed, true); return; }
    state.notice = route.unknown ? 'There is no ' + route.unknown + ' on this page; showing ' + (route.view === 'explore' ? 'Explore' : cap(route.view)) + '.' : pendingNotice;
    pendingNotice = '';
    let canon = '#/' + state.view + (route.topic ? '/' + route.topic : '');
    if (state.view === 'explore') {
      let stage = route.stage || state.stage || model.defaultStage;
      const wasOn = state.selected[stage];   // before the route moves it: what the reader was already looking at
      if (route.ticker) {
        const here = stage + ':' + route.ticker;
        if (model.byId[here]) state.selected[stage] = here;
        else {
          const other = STAGES.filter((s) => s !== stage).find((s) => model.byId[s + ':' + route.ticker]);
          if (other) {
            state.notice = route.ticker + ' is not in ' + STAGE_NAME[stage] + ' tonight; it is in ' + STAGE_NAME[other] + ', shown instead.';
            stage = other; state.selected[other] = other + ':' + route.ticker;
          } else state.notice = 'No stock ' + route.ticker + ' in tonight’s record' + (model.stages[stage].length ? '; showing ' + STAGE_NAME[stage] + ' instead.' : '.');
        }
      }
      state.stage = stage;
      // A route that NAMES A STOCK THE READER IS NOT ALREADY ON is a request to
      // inspect that stock: when the lens hides it the lens widens, says so, and
      // is not written to storage -- so the next fresh visit still opens on the
      // reader's own choice. A route over the stock already chosen is a
      // re-render (a lens change, an unfollow) and must widen nothing: the page
      // jumped out of the Following lens the moment the last setup left it.
      const named = route.ticker ? model.byId[stage + ':' + route.ticker] : null;
      const asked = named && named.id !== wasOn ? named : null;
      // A named route (including Back) must be discoverable even when the
      // previous stock was being searched. Typing alone keeps its selection.
      if (asked && !matches(asked, state.query)) { state.query = ''; $('search').value = ''; }
      if (asked && !lensPass(asked, lensOf(stage))) {
        const was = lensOf(stage);
        setLens(stage, 'all', false);
        state.notice = (state.notice ? state.notice + ' ' : '') + asked.ticker + ' is outside the ' + LENS_WORDS[was] + ' lens; showing every ' + (stage === 'bursts' ? 'burst' : 'setup') + ' so it can be inspected.';
      }
      // The selection belongs to the LENS, not to the search box: a find-as-you-
      // type with no match narrows the cards and leaves the chosen stock alone,
      // while a lens that no longer holds it moves to the first it does hold.
      const inLens = sorted(lensed(stage), sortOf(stage));
      const sel = state.selected[stage] ? model.byId[state.selected[stage]] : null;
      if (!sel || inLens.indexOf(sel) < 0) state.selected[stage] = inLens.length ? inLens[0].id : null;
      canon = routeHash(stage, state.selected[stage]);
    }
    showView(!first && previousView !== state.view);
    if (state.view === 'explore') renderExplore();
    // Keep the opener node through a saved sheet's open/close route changes.
    // Store changes and record loads already refresh this destination.
    if (state.view === 'setups' && previousView !== 'setups') renderFollowing();
    if (state.view === 'setups') SCStock.reader.ensure();
    // the saved setup keeps its own hash, so a bookmark reopens it; every
    // other route is rewritten to the one it resolved to
    if (route.followed) canon = savedHash(route.followed);
    if (w.location.hash !== canon && w.history && w.history.replaceState) { try { w.history.replaceState(null, '', canon); } catch (e) { /* a file: URL may refuse */ } }
    if (!route.followed) lastHash = canon;
    if (route.followed) openSaved(route.followed, first); else closeSaved();
    if (route.open) { const det = $(route.open); if (det) det.open = true; if (route.open === 'scan') hydrateScan(); }
    if (route.topic) {
      const target = $('read-' + route.topic);
      if (target) { target.open = true; if (!first) target.querySelector('summary').focus({ preventScroll: true }); }
    }
    if (route.open || route.anchor) { const target = $(route.anchor || route.open); if (target) scrollTo(target); }
    if (previousView === 'method' && state.view !== 'method') restoreReading(canon);
  }
  function showView(scrollTop) {
    d.querySelectorAll('.ss-view').forEach((sec) => { sec.hidden = sec.getAttribute('data-view') !== state.view; });
    d.querySelectorAll('#nav a').forEach((a) => { if (a.getAttribute('data-view') === state.view) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
    d.documentElement.setAttribute('data-ss-view', state.view);
    if (scrollTop) w.scrollTo(0, 0);
    if (state.view === 'record') loadHistoricalEvidence();
    if (state.view === 'method') askRecovery();
  }
  // each Method line is settled once, the first time the Method view is shown
  // over it: a page that never opens Method never fetches the receipt, and a
  // line drawn again over the same served bytes reads the one already fetched
  function askRecovery() {
    const li = recovery.line;
    if (!li || !li.isConnected || recovery.askedLine === li) return;
    recovery.askedLine = li;
    loadRecovery(li, recovery.lineData);
  }

  // ---------------------------------------------------------------- the front page's two lists
  // One list is the working one (#pick-list, with its filters); the other shows
  // the same rows under its own remembered filter. Choosing a row there makes
  // that list the working one, in place.
  const feedOf = (stage) => $('stages').querySelector('[data-feed="' + stage + '"]');
  let peekKey = null, refocus = false;
  function rowWhy(c) {
    const l = HOME.levels(c), offered = c.status === 'ticket', bits = [];
    if (!offered) bits.push(c.quiet ? 'also quiet, on no list tonight' : noTicketWhy(c) || statusWords(c.status)[0]);
    if (l.noStop && !offered) bits.push('no stop fits inside 4%');
    if (c.deal) bits.push('known deal');
    return cap(bits.concat(HOME.flags(c, current)).join(' · '));
  }
  function rowBody(c) {
    const l = HOME.levels(c), b = c.row, burst = c.stage === 'bursts';
    const setup = burst ? pct(b.gain_pct) + ' · ' + volumeTimes(b) + '× vol' : plain(b.quiet_days) + ' quiet days';
    const lead = burst ? c.grade || '—' : (b.setups || []).join(' · ') || 'quiet';
    const why = rowWhy(c), sw = statusWords(c.status);
    // a plain "no ticket" is what every reason already says; any other status wears its chip
    const told = [NO_TICKET === sw[0] || sw[0] === 'watch' || (c.status !== 'ticket' && saysNoTicket(why)) ? null : chip(sw[0], sw[1]), morningChip(c)].filter(Boolean);
    return [
      el('span', { 'class': 'ss-pick__row' }, [
        el('span', { 'class': 'ss-pick__ticker sc-case', text: c.ticker }),
        el('span', { 'class': 'ss-pick__setup' }, [el('b', { text: lead }), ' ', el('small', { text: setup })]),
        el('span', { 'class': 'ss-pick__num', 'data-level': 'trigger', text: usd(l.trigger) }),
        el('span', { 'class': 'ss-pick__num', 'data-level': 'stop', text: HOME.stopWords(l) })]),
      el('span', { 'class': 'ss-pick__reason' }, told.concat([told.length && why ? ' ' : '', why]))];
  }
  function columnHead() {
    return el('div', { 'class': 'ss-cols', 'aria-hidden': 'true' }, ['Ticker', 'Grade / setup', 'Trigger', 'Stop %'].map((t) => el('span', { text: t })));
  }
  function placeFeeds() {
    const on = feedOf(state.stage), other = STAGES.find((s) => s !== state.stage), off = feedOf(other);
    if ($('pick-list').parentNode !== on || !on.querySelector('.ss-cols')) {
      d.querySelectorAll('#stages .ss-peek-list, #stages .ss-cols, #stages .ss-feed__lens').forEach((n) => n.remove());
      on.append($('lens'), columnHead(), $('pick-list'));
      off.append(el('div', { 'class': 'ss-feed__lens' }), columnHead(), el('div', { 'class': 'ss-peek-list', role: 'list', 'aria-label': STAGE_NAME[other] }));
      peekKey = null;
    }
    STAGES.forEach((s) => feedOf(s).setAttribute('data-active', String(s === state.stage)));
  }
  function renderPeek() {
    const stage = STAGES.find((s) => s !== state.stage), host = feedOf(stage).querySelector('.ss-peek-list'), lensBox = feedOf(stage).querySelector('.ss-feed__lens');
    const shown = visible(stage), key = stage + '|' + lensOf(stage) + '|' + sortOf(stage) + '|' + state.query + '|' + homeKey();
    if (key === peekKey) return;
    peekKey = key;
    const top = host.scrollTop;
    clear(lensBox).appendChild(lensTabs(stage, true));
    clear(host);
    if (!shown.length) host.appendChild(el('p', { 'class': 'sc-hint', text: state.query ? 'No match for ‘' + state.query + '’ here.' : model.stages[stage].length ? 'Nothing under this filter tonight.' : 'Nothing in ' + STAGE_NAME[stage] + ' tonight.' }));
    shown.forEach((c, i) => {
      const b = el('button', { 'class': 'ss-peek', type: 'button', 'data-peek': c.ticker, tabindex: i ? '-1' : '0' }, rowBody(c));
      b.addEventListener('click', () => flip(c));
      host.appendChild(el('div', { role: 'listitem', 'class': 'ss-peek-item' }, [b]));
    });
    host.scrollTop = top;
  }
  // the lists and the chart fill what the strip and the light leave of the window
  function fitWorkspace() {
    const ws = $('workspace');
    if (HOME && ws && !$('view-explore').hidden) ws.style.setProperty('--ss-top', Math.round(ws.getBoundingClientRect().top + w.scrollY) + 'px');
  }
  // choose a row and keep the keyboard on it, so the arrow keys flip the chart
  function flip(c) {
    refocus = true;
    const hash = routeHash(c.stage, c.id);
    try { if (w.location.hash !== hash) w.history.replaceState(null, '', hash); } catch (e) { /* a file: URL may refuse */ }
    applyRoute(parseHash(hash));
  }
  // what the brief and the morning file add to a row; a change redraws the lists and the levels
  const homeKey = () => (HOME ? JSON.stringify(STAGES.map((s) => model.stages[s].slice(0, 40).map((c) => [HOME.levels(c).stop, HOME.levels(c).source, (SCStock.confirm.of(c) || {}).decision]))) : '');
  let homeSeen = null;
  function refreshHome() {
    if (!HOME || !loaded || !model || !$('stages')) return;
    const key = homeKey();
    if (key === homeSeen) return;
    homeSeen = key; state.picksKey = null;
    if (state.view !== 'explore') { state.detailKey = null; return; }
    renderPicks();
    const c = model.byId[state.selected[state.stage]];
    if (c && !c.plan && HOME.levels(c).source === 'derived' && !$('detail').contains(d.activeElement)) { state.detailKey = null; renderDetail(); }
  }
  // the chosen stock's prices in one line above its chart
  function levelsRow(c) {
    const l = HOME.levels(c), why = rowWhy(c), m = SCStock.confirm && !demo ? SCStock.confirm.of(c) : null;
    const cell = (label, key, value, small) => el('div', { 'data-level': key }, [el('dt', { text: label }), el('dd', null, [value, small ? ' ' : null, small ? el('small', { text: small }) : null])]);
    const plan = c.plan || {}, offered = c.status === 'ticket' && candidateAvailability(c).offered;
    let order = null;
    if (offered) {
      order = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm ss-levels__order', type: 'button', 'data-to-order': '', text: 'See the order' });
      order.addEventListener('click', () => { const act = $('detail').querySelector('.ss-action'), to = act && act.querySelector('.ss-action__controls button, [data-open]'); if (to) to.focus({ preventScroll: true }); if (act) act.scrollIntoView({ block: 'center' }); });
    }
    return el('div', { 'class': 'ss-levels', 'data-levels': l.source }, [
      el('dl', null, [cell('close', 'close', usd(c.row.close)), cell('trigger / pivot', 'trigger', usd(l.trigger)), cell('limit', 'limit', usd(l.limit)),
        cell('stop', 'stop', l.noStop ? 'none inside 4%' : usd(l.stop), l.noStop ? '' : isNum(l.pct) ? l.pct.toFixed(2) + '%' : ''),
        offered && isNum(plan.shares) ? cell('size', 'size', num(plan.shares) + ' sh') : null,
        cell('morning check', 'morning', m ? m.word : '—', m && m.why ? m.why : ''), order]),
      c.status !== 'ticket' ? el('p', { 'class': 'ss-levels__why' }, [saysNoTicket(why) ? '' : el('strong', { text: 'No ticket. ' }), why ? sentence(why) : '',
        l.source === 'derived' && isNum(l.stop) ? ' These are the scanner’s own levels, not an order.' : '']) : null]);
  }

  // ---------------------------------------------------------------- Explore: the stages
  function buildStages() {
    const box = HOME ? null : clear($('stages'));
    STAGES.forEach((s) => {
      const list = model.stages[s], n = list.length, tickets = model.tickets[s];
      const sub = s === 'bursts'
        ? (n ? tickets + ' with a ticket · ' + (n - tickets) + ' without' : 'range-expansion days, graded')
        : (n ? tickets + ' with a ticket · ' + (n - tickets) + ' to watch' : 'quiet, coiled names inside momentum');
      // name, count and the sub are laid out by grid area, so the phone can put
      // the count beside the name and give the sub -- which is where the ticket
      // count is said -- the card's full width instead of dropping it
      const btn = el('button', { 'class': 'ss-stage', type: 'button', 'data-stage': s, 'data-count': String(n), 'aria-pressed': 'false', 'aria-controls': 'workspace' }, [
        el('span', { 'class': 'ss-stage__name', text: STAGE_NAME[s] }),
        el('span', { 'class': 'ss-stage__count' }, [d.createTextNode(String(n)), el('small', { text: n === 1 ? 'stock' : 'stocks' })]),
        el('span', { 'class': 'ss-stage__sub', text: sub })
      ]);
      btn.addEventListener('click', () => { state.gesture = true; navigate(routeHash(s, state.selected[s])); });
      if (HOME) clear(feedOf(s).querySelector('.ss-feed__head')).appendChild(btn); else box.appendChild(btn);
    });
  }
  function syncStages() {
    d.querySelectorAll('#stages .ss-stage').forEach((b) => b.setAttribute('aria-pressed', b.getAttribute('data-stage') === state.stage ? 'true' : 'false'));
  }
  function buildDatalist() {
    const list = clear($('ticker-options')), seen = {};
    STAGES.forEach((s) => model.stages[s].forEach((c) => { if (!seen[c.ticker]) { seen[c.ticker] = true; list.appendChild(el('option', { value: c.ticker, label: STAGE_NAME[s] })); } }));
  }
  function renderExplore() {
    fitWorkspace();
    syncStages();
    renderPicks();
    renderDetail();
  }

  // ---------------------------------------------------------------- Explore: the stocks in a stage
  const matches = (c, q) => !q || c.ticker.indexOf(q) >= 0 || (c.name && c.name.toUpperCase().indexOf(q) >= 0);
  function setQuery(q) { state.query = q; $('search').value = q; if (model && state.view === 'explore') { renderPicks(); renderDetail(); } }
  // this morning's go or cancel on a ticket, in the words its file gives
  function morningChip(c) {
    const m = SCStock.confirm && !demo ? SCStock.confirm.of(c) : null;
    if (!m) return null;
    const out = chip(m.word, m.tone);
    out.setAttribute('data-morning-decision', m.decision);
    if (m.why) out.title = m.why;
    return out;
  }
  function pickItem(c) {
    if (HOME) {
      const row = el('button', { 'class': 'ss-pick', type: 'button', 'data-id': c.id, 'data-ticker': c.ticker, 'data-status': c.status, 'data-rank': String(c.rank), 'aria-pressed': 'false', 'aria-controls': 'detail', tabindex: '-1' }, rowBody(c));
      if (c.deal) row.setAttribute('data-deal', c.deal.status);
      row.addEventListener('click', () => { state.gesture = true; navigate(routeHash(c.stage, c.id)); });
      row.addEventListener('focus', () => { d.querySelectorAll('#pick-list .ss-pick').forEach((p) => { p.tabIndex = p === row ? 0 : -1; }); });
      return el('div', { 'class': 'ss-pick-item', role: 'listitem' }, [row, el('div', { 'class': 'ss-pick__tools' }, [pinButton(c, 'card')])]);
    }
    // a row with no plan whose ticker is in the record's archived registry wears
    // the flag where its status chip sits (the status stays on data-status and
    // in the detail), so the card is no taller for it
    const sw = c.deal ? ['known deal', 'warn'] : statusWords(c.status);
    const btn = el('button', { 'class': 'ss-pick', type: 'button', 'data-id': c.id, 'data-ticker': c.ticker, 'data-status': c.status, 'data-rank': String(c.rank), 'aria-pressed': 'false', 'aria-controls': 'detail', tabindex: '-1' }, [
      el('span', { 'class': 'ss-pick__row' }, [
        el('span', { 'class': 'ss-pick__ticker sc-case', text: c.ticker }),
        c.grade ? chip(c.grade + (isNum(c.score) ? ' · ' + c.score.toFixed(1) : ''), 'brand', true) : null,
        c.stage === 'bursts' && readerCoverage(c.row).state !== 'accepted' ? readerChip(c.row) : null,
        chip(sw[0], sw[1]),
        morningChip(c)
      ]),
      el('span', { 'class': 'ss-pick__reason', text: pickReason(c) }),
      el('span', { 'class': 'ss-pick__measures' }, c.measures.map((m) => el('span', null, [m[0] + ' ', el('b', { text: m[1] })]))
        // the published rank stays a label of its own, whatever the cards are sorted by
        .concat([el('span', { 'class': 'ss-pick__rank', text: 'rank ' + plain(c.rank) })]))
    ]);
    if (c.deal) btn.setAttribute('data-deal', c.deal.status);
    btn.addEventListener('click', () => { state.gesture = true; navigate(routeHash(c.stage, c.id)); });
    btn.addEventListener('focus', () => { d.querySelectorAll('#pick-list .ss-pick').forEach((p) => { p.tabIndex = p === btn ? 0 : -1; }); });
    // the Compare toggle is a SIBLING of the selection button, never inside it:
    // pinning must not choose the stock, and choosing must not pin it
    return el('div', { 'class': 'ss-pick-item', role: 'listitem' }, [btn, el('div', { 'class': 'ss-pick__tools' }, [DESK ? saveButton(c) : null, pinButton(c, 'card')])]);
  }
  // ---- the lens row: four ways to narrow a stage, the counts, the reset
  function lensTabs(stage, peek) {
    const box = el('div', { 'class': 'sc-tabs ss-lens__tabs', role: 'group', 'aria-labelledby': peek ? null : 'lens-label', 'aria-label': peek ? 'Show in ' + STAGE_NAME[stage] : null });
    const now = lensOf(stage);
    LENSES[stage].forEach((l) => {
      const n = lensCount(stage, l[0]);
      const t = el('button', { 'class': 'sc-tab ss-lens__tab', type: 'button', 'data-lens': l[0], 'data-count': String(n),
        'aria-pressed': l[0] === now ? 'true' : 'false', title: l[2] }, [d.createTextNode(l[1]), el('small', { text: String(n) })]);
      t.addEventListener('click', () => {
        if (lensOf(stage) === l[0]) return;
        setLens(stage, l[0], true);
        state.notice = '';
        state.gesture = true;
        applyRoute(parseHash(w.location.hash));
      });
      box.appendChild(t);
    });
    return box;
  }
  function sortTabs(stage) {
    const box = el('div', { 'class': 'sc-tabs ss-lens__tabs', role: 'group', 'aria-labelledby': 'sort-label' });
    const now = sortOf(stage);
    SORTS.forEach((s) => {
      const t = el('button', { 'class': 'sc-tab', type: 'button', 'data-sort': s[0], 'aria-pressed': s[0] === now ? 'true' : 'false', title: s[2], text: s[1] });
      t.addEventListener('click', () => {
        if (sortOf(stage) === s[0]) return;
        state.sort = s[0]; stored.sort = s[0]; saveLens();
        state.gesture = true;
        applyRoute(parseHash(w.location.hash));
      });
      box.appendChild(t);
    });
    return box;
  }
  // Cards keeps the filters beside its search while the candidates scroll.
  // Desktop Map keeps the original full-width composition and stage band.
  const lensHome = () => (HOME ? null : narrow() || state.stage !== 'bursts' || discover !== 'map' ? $('picks').querySelector('.ss-picks__head') : $('stage-band'));
  function renderLens(stage) {
    const host = $('lens');
    if (!host) return;
    const held = host.contains(d.activeElement) ? focusKey(d.activeElement) : null;
    const home = lensHome();
    if (home && host.parentNode !== home) {
      if (home !== $('stage-band')) home.insertBefore(host, $('picks-status'));
      else home.appendChild(host);
    }
    clear(host);
    host.appendChild(el('div', { 'class': 'sc-field sc-field--group ss-lens__field' }, [
      el('span', { 'class': 'sc-field__label', id: 'lens-label', text: 'show' }), lensTabs(stage)]));
    if (sortable(stage)) host.appendChild(el('div', { 'class': 'sc-field sc-field--group ss-lens__field' }, [
      el('span', { 'class': 'sc-field__label', id: 'sort-label', text: 'sort' }), sortTabs(stage)]));
    if (filtersActive()) {
      const reset = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm ss-lens__reset', type: 'button', 'data-reset': '', text: 'Reset' });
      reset.addEventListener('click', () => {
        setLens(stage, defaultLens(stage), true);
        state.sort = 'rank'; stored.sort = 'rank'; saveLens();
        state.query = ''; $('search').value = '';
        state.notice = '';
        state.gesture = true;
        applyRoute(parseHash(w.location.hash));
      });
      host.appendChild(reset);
    }
    const back = held && host.querySelector(held);
    if (back) back.focus({ preventScroll: true });
  }
  // a lens with nothing in it says which lens, why, and offers one way out
  function emptyLens(stage, lens) {
    const box = el('div', { 'class': 'ss-picks__empty', 'data-empty': 'lens', 'data-lens': lens });
    const total = model.stages[stage].length, noun = stage === 'bursts' ? 'burst' : 'setup';
    const reg = ((current.breadth || {}).regime || {}).verdict;
    let why;
    if (lens === 'a') why = 'No ' + noun + ' in tonight’s record is graded ' + model.tradeGrades.join(' or ') + '. All ' + plural(total, noun) + ' are still here to inspect.';
    else if (lens === 'ticket') why = 'No ' + noun + ' carries a ticket in tonight’s record' + (reg === 'red' ? ': breadth is red, so the run wrote no order' : '') + '. All ' + plural(total, noun) + ' are still here to inspect.';
    else why = 'No saved setup matches this scan. My setups contains all your saved signals, including those absent or hidden here.';
    box.appendChild(el('p', { text: why + (inputWarning(current.run) ? ' ' + inputWarning(current.run) : '') }));
    const out = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'button', 'data-lens-out': 'all', text: 'Show all · ' + total });
    out.addEventListener('click', () => { setLens(stage, 'all', true); state.gesture = true; applyRoute(parseHash(w.location.hash)); });
    box.appendChild(out);
    return box;
  }
  function emptyStage(stage) {
    const box = el('div', { 'class': 'ss-picks__empty', 'data-empty': stage }), run = current.run || {}, counts = model.counts;
    const other = STAGES.find((s) => s !== stage), otherN = model.stages[other].length;
    let why;
    if (stage === 'bursts') {
      why = run.session_state === 'closed' ? 'The market was closed on ' + dateWords(run.expected_session || run.session) + '; no burst was scanned.'
        : isNum(run.bursts) && run.bursts > 0 ? 'The scan found ' + num(run.bursts) + ' bursts; none was archived with its checks.'
        : 'No burst tonight: the scan found no 4% range-expansion day on ' + dateWords(run.session) + '.';
    } else {
      why = 'Nothing setting up tonight.' + (isNum(counts.coiled) ? ' The anticipation scans found ' + num(counts.coiled) + ' quiet ' + (counts.coiled === 1 ? 'stock' : 'stocks') + ' inside momentum' + (isNum(counts.admitted) ? ', ' + num(counts.admitted) + ' admitted' : '') + '.' : '');
    }
    box.appendChild(el('p', { text: why + (inputWarning(run) ? ' ' + inputWarning(run) : '') }));
    if (otherN) {
      const b = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'button', text: 'See ' + STAGE_NAME[other] + ' · ' + otherN });
      b.addEventListener('click', () => { state.gesture = true; navigate(routeHash(other, state.selected[other])); });
      box.appendChild(b);
    }
    return box;
  }
  function noMatch(stage, q) {
    const box = el('div', { 'class': 'ss-picks__empty', 'data-empty': 'search' });
    const other = STAGES.find((s) => s !== stage), elsewhere = model.stages[other].filter((c) => matches(c, q));
    // a stock the LENS is hiding exists: say so and offer it, never "no such stock"
    const hidden = model.stages[stage].filter((c) => matches(c, q));
    if (hidden.length) {
      const one = hidden.find((c) => c.ticker === q) || hidden[0];
      box.setAttribute('data-empty', 'lens-hidden');
      box.appendChild(el('p', { text: (hidden.length === 1 ? one.ticker + ' is' : hidden.slice(0, 3).map((c) => c.ticker).join(', ') + (hidden.length > 3 ? ' and ' + (hidden.length - 3) + ' more are' : ' are')) + ' in ' + STAGE_NAME[stage] + ' tonight, hidden by the ' + LENS_WORDS[lensOf(stage)] + ' lens' + (one.grade ? ' (' + one.ticker + ' is graded ' + one.grade + ')' : '') + '.' }));
      const show = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'button', 'data-lens-out': 'all', text: 'Inspect ' + one.ticker + ' anyway' });
      show.addEventListener('click', () => {
        pendingNotice = one.ticker + ' is outside the ' + LENS_WORDS[lensOf(stage)] + ' lens; showing every ' + (stage === 'bursts' ? 'burst' : 'setup') + ' so it can be inspected.';
        setLens(stage, 'all', false); setQuery(''); state.gesture = true; navigate(routeHash(stage, one.id));
      });
      box.appendChild(show);
      const clearOnly = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', type: 'button', text: 'Clear search' });
      clearOnly.addEventListener('click', () => { setQuery(''); $('search').focus(); });
      box.appendChild(clearOnly);
      return box;
    }
    box.appendChild(el('p', { text: 'No stock matching ‘' + q + '’ in ' + STAGE_NAME[stage] + (elsewhere.length ? '; ' + elsewhere.slice(0, 3).map((c) => c.ticker).join(', ') + (elsewhere.length === 1 ? ' matches' : ' match') + ' in ' + STAGE_NAME[other] + '.' : ', or anywhere in tonight’s record.') }));
    if (elsewhere.length) {
      const b = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'button', text: 'Show ' + elsewhere[0].ticker + ' in ' + STAGE_NAME[other] });
      b.addEventListener('click', () => { pendingNotice = elsewhere[0].ticker + ' is in ' + STAGE_NAME[other] + ' tonight; switched from ' + STAGE_NAME[stage] + '.'; setQuery(''); state.gesture = true; navigate(routeHash(other, elsewhere[0].id)); });
      box.appendChild(b);
    }
    const clearBtn = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', type: 'button', text: 'Clear search' });
    clearBtn.addEventListener('click', () => { setQuery(''); $('search').focus(); });
    box.appendChild(clearBtn);
    return box;
  }
  // the tickers as DeepVue takes them: this list as it stands, or both lists under their own filters
  let copyKey = null;
  function renderCopy(shown) {
    const host = $('copy-tickers');
    if (!host || !SCStock.confirm) return;
    const here = shown.map((c) => c.ticker), both = STAGES.flatMap((s) => lensed(s)).map((c) => c.ticker);
    const key = STAGES.map((s) => visible(s).map((c) => c.ticker).join()).join('|') + '|' + here.join() + '|' + both.join();
    if (key === copyKey && host.childElementCount) return;   // a repaint must not swallow "Copied"
    copyKey = key;
    if (HOME) {
      clear(host).append(SCStock.confirm.copyButton('both', 'Copy both lists', both));
      STAGES.forEach((s) => {
        const head = feedOf(s).querySelector('.ss-feed__head'), old = head.querySelector('[data-copy-tickers]');
        if (old) old.remove();
        head.appendChild(SCStock.confirm.copyButton(s, 'Copy', visible(s).map((c) => c.ticker)));
      });
    } else clear(host).append(SCStock.confirm.copyButton('list', 'Copy these', here), SCStock.confirm.copyButton('both', 'Copy both lists', both));
  }
  function renderPicks() {
    const stage = state.stage, list = model.stages[stage], q = state.query, host = $('pick-list');
    const lens = lensOf(stage), inLens = lensed(stage), shown = visible(stage), key = picksKey();
    if (HOME) placeFeeds();
    renderLens(stage);
    renderDiscover(stage);
    // the stage's own total stays beside the subset, always
    $('picks-h2').textContent = STAGE_NAME[stage].toLowerCase() + ' · ' + shown.length + ' of ' + list.length;
    if (state.picksKey !== key) {
      const top = host.scrollTop, left = host.scrollLeft;
      const held = host.contains(d.activeElement) ? focusKey(d.activeElement) : null;
      clear(host);
      if (!list.length) host.appendChild(emptyStage(stage));
      else if (!inLens.length) host.appendChild(emptyLens(stage, lens));
      else if (!shown.length) host.appendChild(noMatch(stage, q));
      else shown.forEach((c) => host.appendChild(pickItem(c)));
      state.picksKey = key;
      host.scrollTop = top; host.scrollLeft = left;
      const back = held && host.querySelector(held);
      if (back) back.focus({ preventScroll: true });
    }
    const sel = model.byId[state.selected[stage]];
    let seenSelected = false;
    host.querySelectorAll('.ss-pick').forEach((b) => { const on = !!sel && b.getAttribute('data-id') === sel.id; b.setAttribute('aria-pressed', on ? 'true' : 'false'); b.tabIndex = on ? 0 : -1; if (on) seenSelected = true; });
    if (!seenSelected) { const firstPick = host.querySelector('.ss-pick'); if (firstPick) firstPick.tabIndex = 0; }
    // Which pins the lens hides is a reading of the CURRENT lens, so the tray
    // cannot be left behind by a change to it. It is redrawn only when what it
    // SHOWS has changed, because this runs on every search keystroke and a
    // rebuild under the reader would take the open replace-prompt with it.
    if (trayKey !== trayState()) renderTray();
    renderCopy(shown);
    if (HOME) renderPeek();
    syncPins();
    // The title and pressed filter already name the population and lens.
    // Keep selection position compact; a ticket's unavailable status remains
    // explicit here because a recorded ticket is not an offered order.
    const lensLine = lens === 'all' ? '' : ' · ' + LENS_WORDS[lens] + ' lens' + (lens === 'ticket' && av && !av.offered ? ', as the record wrote them — ' + av.lead + ', so no order is offered' : '');
    let status;
    if (!list.length) status = 'Nothing in ' + STAGE_NAME[stage] + ' tonight.';
    else if (!inLens.length) status = 'No ' + (stage === 'bursts' ? 'burst' : 'setup') + ' matches the ' + LENS_WORDS[lens] + ' lens; ' + plural(list.length, 'stock') + ' in ' + STAGE_NAME[stage] + '.';
    else if (q) status = shown.length + ' of ' + inLens.length + ' match ‘' + q + '’' + (shown.length ? '; Enter chooses the first.' : '.') + lensLine;
    else if (sel) status = sel.ticker + ' · ' + (shown.indexOf(sel) + 1) + ' of ' + shown.length + ' shown' + (lens === 'ticket' ? lensLine : '') + (sortOf(stage) === 'rank' ? '' : ' · sorted by ' + SORT_WORDS[sortOf(stage)]) + '.';
    else status = '';
    $('picks-status').textContent = (state.notice ? state.notice + ' ' : '') + status;
    // Selection, search, filter and sort changes reveal the selected card.
    // Invalidating/repainting the same list must not undo intentional browsing.
    const context = key + '|' + (sel ? sel.id : '');
    if (state.pickContext !== context) revealSelectedPick();
    state.pickContext = context;
    if (refocus) { refocus = false; const row = host.querySelector('.ss-pick[aria-pressed="true"]'); if (row) row.focus({ preventScroll: true }); }
  }
  function resolveSearch(q) {
    const stage = state.stage, here = model.stages[stage], hereMatch = here.filter((c) => matches(c, q));
    const exact = here.find((c) => c.ticker === q) || (hereMatch.length === 1 ? hereMatch[0] : null);
    if (exact) { setQuery(''); state.gesture = true; navigate(routeHash(stage, exact.id)); return; }
    const other = STAGES.find((s) => s !== stage), there = model.stages[other].filter((c) => matches(c, q));
    const found = model.stages[other].find((c) => c.ticker === q) || (there.length === 1 ? there[0] : null);
    if (found) { pendingNotice = found.ticker + ' is in ' + STAGE_NAME[other] + ' tonight; switched from ' + STAGE_NAME[stage] + '.'; setQuery(''); state.gesture = true; navigate(routeHash(other, found.id)); return; }
    state.query = q; renderPicks();
  }

  // ---------------------------------------------------------------- Explore: the chosen stock
  function detailEmpty(stage) {
    const box = el('div', { 'class': 'ss-chart-empty', 'data-detail': 'empty' });
    const cover = current.cover || {}, total = model.stages[stage].length, lens = lensOf(stage);
    if (total && !lensed(stage).length) {
      box.setAttribute('data-detail', 'lens');
      box.appendChild(el('strong', { text: 'Nothing matches the ' + LENS_WORDS[lens] + ' lens. ' }));
      box.appendChild(d.createTextNode('All ' + plural(total, 'stock') + ' in ' + STAGE_NAME[stage] + ' are still in the record; widen the lens beside the list to inspect them.'));
      return box;
    }
    box.appendChild(el('strong', { text: total ? 'Choose a stock. ' : 'Nothing to show for ' + STAGE_NAME[stage] + ' tonight. ' }));
    box.appendChild(d.createTextNode(total ? 'Its chart, its conditions and its conditional plan appear here.' : (cover.dek ? cover.dek + ' ' : '') + 'The market view has the breadth in full; the record view has the open model plans.'));
    return box;
  }
  function detailHead(c) {
    const b = c.row, run = current.run || {}, sw = statusWords(c.status), chips = [];
    if (c.grade) chips.push(chip(c.grade + (isNum(c.score) ? ' · ' + c.score.toFixed(1) : ''), 'brand', true));
    if (c.stage === 'bursts') chips.push(readerChip(b));
    chips.push(chip(sw[0], sw[1]));
    const go = morningChip(c); if (go) chips.push(go);
    // no plan and a ticker in the record's archived event registry (buildModel's dealOf)
    if (c.deal) { const flag = chip('known deal', 'warn'); flag.setAttribute('data-deal', c.deal.status); chips.push(flag); }
    if (c.stage === 'setting-up') (b.setups || []).forEach((s) => chips.push(chip(String(s), 'neutral', true)));
    c.flags.forEach((f) => chips.push(chip(FLAG_WORDS[f] || words(f), 'warn')));
    const last = run.session || null;
    const sub = c.stage === 'bursts'
      ? (c.name ? c.name + ' · ' : '') + usd(b.close) + ' · ' + pct(b.gain_pct) + ' on ' + volumeTimes(b) + '× prior-session volume' + (b.scan && b.scan !== 'burst' ? ' · ' + words(b.scan) + ' scan' : '') + ' · rank ' + plain(c.rank)
      : (c.name ? c.name + ' · ' : '') + usd(b.close) + ' · ' + plain(b.quiet_days) + ' narrow-range days · ' + plain(b.range_pct) + '% range' + (c.quiet ? ' · also quiet' : ' · rank ' + plain(c.rank));
    const back = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm ss-detail__back', type: 'button', text: '↑ all stocks' });
    back.addEventListener('click', () => { scrollTo($('stages')); const sel = $('pick-list').querySelector('.ss-pick[aria-pressed="true"]'); if (sel) sel.focus({ preventScroll: true }); else $('search').focus({ preventScroll: true }); });
    return el('header', { 'class': 'ss-detail__head' }, [
      el('div', null, [
        el('div', { 'class': 'sc-eyebrow', text: STAGE_NAME[c.stage].toLowerCase() + ' · ' + (c.stage === 'bursts' ? 'burst on ' + dateWords(last) : 'coiled through ' + dateWords(last)) }),
        el('h2', { 'class': 'ss-detail__h2 sc-case', id: 'detail-h2', text: c.ticker }),
        el('p', { 'class': 'sc-hint ss-detail__sub', text: sub })
      ]),
      el('div', { 'class': 'ss-detail__chips' }, chips.concat([back])),
      detailTools(c)
    ]);
  }
  // the stepper walks the SAME visible candidates the cards and the map show,
  // so "next" never lands on a stock the lens is hiding; the Compare toggle
  // stands beside it, independent of the card that chose this stock
  function detailTools(c) {
    const shown = visible(c.stage), at = shown.indexOf(c);
    const box = el('div', { 'class': 'ss-detail__tools' });
    const step = (delta, label, aria) => {
      const b = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm ss-step', type: 'button', 'data-step': delta > 0 ? 'next' : 'prev', 'aria-label': aria, text: label,
        disabled: at < 0 || at + delta < 0 || at + delta >= shown.length ? '' : null });
      b.addEventListener('click', () => { const n = shown[at + delta]; if (n) { state.gesture = true; navigate(routeHash(n.stage, n.id)); } });
      return b;
    };
    box.appendChild(step(-1, '‹', 'Previous stock in this list'));
    box.appendChild(el('span', { 'class': 'ss-step__where', 'data-where': '', text: at < 0 ? 'not in these matches' : (at + 1) + ' of ' + shown.length }));
    box.appendChild(step(1, '›', 'Next stock in this list'));
    box.appendChild(pinButton(c, 'detail'));
    return box;
  }
  // ------------------------------------------------- the recorded evidence, and where it sits
  // Every anchor below is a DATE the run archived, resolved against the bars
  // the record carries. Nothing is derived: a check with no recorded date
  // range -- linearity, the trend's age, the run of up days -- gets no anchor
  // and says so, rather than a convincing region being drawn for it.
  const checksOf = (c) => { const m = {}; (((c.row || {}).quality || {}).checks || []).forEach((x) => { if (x && x.key) m[x.key] = x; }); return m; };
  const vetoedCheck = (key, vetoes) => (key === 'two_days' && vetoes.indexOf('up_days') >= 0) || (key === 'linearity' && vetoes.indexOf('not_linear') >= 0);
  // the four words the checklist's own fields spell, plus the veto: one place,
  // read by the tiles, the scan cells and the evidence panel alike
  function checkVerdict(chk, vetoed) { return reading.verdict(chk, vetoed); }
  const VERDICT_TONE = { pass: 'good', partial: 'warn', fail: 'danger', veto: 'danger', 'not measured': 'neutral' };
  // the signal session: the session the record was PUBLISHED FOR, never the
  // last bar in the frame -- a later observation appended to the series would
  // otherwise move the burst day onto a candle that never burst
  // A SAVED setup carries its own session (`signalSession`), because the night
  // it was archived is not tonight; a candidate of the loaded record has none
  // and reads the run's.
  function signalDate(c) {
    const run = current.run || {};
    const s = text(c.signalSession) || text(run.session);
    return s && idxOf(c.series, s) >= 0 ? s : null;
  }
  function evidenceItems(c) {
    const items = [], series = c.series;
    if (c.stage === 'bursts') {
      const b = c.row, q = b.quality || {}, base = q.base || {}, chk = checksOf(c), vetoes = q.vetoes || [];
      if (text(base.start) && text(base.end)) {
        const bd = (base.breakdown_dates || []).length;
        items.push({ key: 'base', label: ANCHOR_WORDS.base, from: base.start, to: base.end, low: base.low, high: base.high,
          lede: 'The quiet range the burst came out of, as the run recorded it.',
          measured: (isNum(base.sessions) ? plain(base.sessions) + ' sessions' : 'sessions not recorded') + ' · ' + plain(base.depth_pct) + '% deep · ' + usd(base.low) + '–' + usd(base.high) + (bd ? ' · ' + plural(bd, 'breakdown') : ''),
          checks: ['consolidation'] });
      }
      const sig = signalDate(c);
      if (sig) {
        items.push({ key: 'burst', label: ANCHOR_WORDS.burst, from: sig, to: sig, low: b.low, high: b.high,
          lede: 'The range-expansion session the scan found — the signal itself.',
          measured: pct(b.gain_pct) + ' on ' + volumeTimes(b) + '× volume · open ' + usd(b.open) + ' · high ' + usd(b.high) + ' · low ' + usd(b.low) + ' · close ' + usd(b.close),
          checks: ['close_near_high', 'range_expansion', 'volume'] });
        // the previous trading OBSERVATION, one archived bar back, never the previous date
        const i = idxOf(series, sig);
        if (i > 0) {
          const p = series[i - 1];
          items.push({ key: 'prior', label: ANCHOR_WORDS.prior, from: p.date, to: p.date, low: p.l, high: p.h,
            lede: 'The session before the signal — the last bar that printed before it, not the previous calendar day.',
            measured: 'open ' + usd(p.o) + ' · high ' + usd(p.h) + ' · low ' + usd(p.l) + ' · close ' + usd(p.c),
            checks: ['narrow_or_negative'] });
        }
      }
      return items.map((it) => Object.assign(it, { rows: it.checks.map((k) => ({ key: k, check: chk[k], verdict: checkVerdict(chk[k], vetoedCheck(k, vetoes)) })) }));
    }
    const r = c.row, box = r.box || {};
    if (text(box.start) && text(box.end)) {
      items.push({ key: 'box', label: ANCHOR_WORDS.box, from: box.start, to: box.end, low: box.low, high: box.high,
        lede: 'The coil the buy stop sits over, as the anticipation scans measured it.',
        measured: (isNum(box.sessions) ? plain(box.sessions) + ' sessions' : 'sessions not recorded') + ' · ' + usd(box.low) + '–' + usd(box.high) + (isNum(box.spread) ? ' · spread ' + plain(box.spread) + '%' : ''),
        note: 'Anticipation names are measured, not graded: the record carries no pass or fail for a coil.', rows: [] });
    }
    return items;
  }
  // the first range that holds the whole anchor, so "show the recorded range"
  // names a range that works rather than moving the reader somewhere blind
  function rangeHolding(c, item) {
    return CHART_RANGES.find((r) => { const s = rangeSlice(c, r).series; return idxOf(s, item.from) >= 0 && idxOf(s, item.to) >= 0; }) || null;
  }

  // Presentation only: compact context around the whole evidence, independent
  // of Setup's broad padding. Expand evenly to 21 real observations where
  // available, shifting at a series boundary. No bars invented.
  function focusSlice(c, item) {
    const all = c.series, start = idxOf(all, item.from), end = idxOf(all, item.to);
    if (start < 0 || end < start) return null;
    const pad = 3;
    let from = Math.max(0, start - pad), to = Math.min(all.length, end + pad + 1);
    if (to - from < 21) {
      from = Math.max(0, from - Math.ceil((21 - (to - from)) / 2));
      to = Math.min(all.length, Math.max(to, from + 21));
      from = Math.max(0, Math.min(from, to - 21));
    }
    return { series: all.slice(from, to), range: 'focus', note: item.label.toLowerCase() + ' with nearby recorded sessions · temporary focus', fallback: false };
  }

  // on the front page the chart takes what its pane has left under the name and the prices
  const chartHeight = () => (narrow() ? 300 : HOME && desktopCards() ? Math.max(320, Math.min(470, Math.floor(($('workspace').clientHeight - 226) / 20) * 20)) : 400);
  // the plan's levels in one line beside the chart, the aim named even when it sits outside the visible range
  function referenceLine(c, g) {
    const plan = c.plan || {}, parts = [], burst = c.stage === 'bursts';
    const trig = burst ? plan.entry_ref : plan.trigger, lim = burst ? plan.entry_high : plan.limit;
    if (isNum(plan.stop)) parts.push('stop ' + usd(plan.stop));
    if (isNum(trig)) parts.push('trigger ' + usd(trig));
    if (isNum(lim)) parts.push('limit ' + usd(lim));
    if (burst && isNum(plan.day2_spent_above) && plan.day2_spent_above !== lim) parts.push('too extended over ' + usd(plan.day2_spent_above));
    if (burst && isNum(plan.entry_low) && isNum(trig) && Math.abs(plan.entry_low - trig) / trig > 0.005) parts.push('zone low ' + usd(plan.entry_low));
    const t = plan.targets || {};
    if (isNum(t.low) && isNum(t.high)) parts.push('aim +' + plain(t.low_pct) + '% ' + usd(t.low) + ' / +' + plain(t.high_pct) + '% ' + usd(t.high) + (g && g.target && g.target.offscale ? ' (outside the visible range)' : ''));
    const own = HOME && burst && !c.plan && !text(c.signalSession) ? HOME.levels(c) : null;
    if (own && isNum(own.stop)) return 'The scanner’s own levels, not an order: stop ' + usd(own.stop) + ' · trigger ' + usd(own.trigger) + ' · limit ' + usd(own.limit);
    return parts.length ? 'Levels: ' + parts.join(' · ') : 'No plan levels for this name.';
  }
  // One chart, owned by whoever built it. The host, its observers and its
  // tooltip belong to the returned handle, never to a page-wide variable, so
  // mounting a second chart cannot dispose the first.
  function mountChart(mount, c, height) {
    clear(mount);
    if (!c.series.length) {
      mount.style.minHeight = '';
      mount.appendChild(el('div', { 'class': 'ss-chart-empty', 'data-chart': 'unavailable' }, [
        el('strong', { text: 'Chart unavailable. ' }),
        'No usable browser bars or matching retained source reference are available for ' + c.ticker + ' in this record' + (c.quiet ? ': it is on no list, so the run kept only its measures' : '') + '. The grade stands on the numbers; the conditions below carry them.'
      ]));
      return null;
    }
    const slice = rangeSlice(c, prefs.range);
    mount.style.minHeight = height + 'px';
    const host = SCStock.chart(slice.series, chartOptionsFor(c, slice.series, height));
    host.setAttribute('data-sessions', String(slice.series.length));
    host.setAttribute('data-ticker', c.ticker);
    host.setAttribute('data-stage', c.stage);
    host.setAttribute('data-range', slice.range);
    mount.appendChild(host);
    return { host: host, slice: slice };
  }
  // ------------------------------------------------- the chart panel, one instance at a time
  // Every id it writes is namespaced by `idPrefix`, and the host it mounts is
  // this handle's own: two panels can stand side by side and neither disposes
  // the other. `onPrefs` lets an owner that drives several panels from one set
  // of controls (the comparison) hide the per-panel strip and redraw the rest.
  function chartPanel(c, opts) {
    opts = opts || {};
    const idp = opts.idPrefix || 'chart';
    const record = opts.record || current, run = record.run || {};
    let all = c.series, last = all.length ? all[all.length - 1] : null;
    // a saved setup brings the evidence the record carried the night it was
    // archived; a candidate of the loaded record has the run's own
    let evid = c.evidence && c.evidence.length ? c.evidence : evidenceItems(c);
    let live = null, host = null, chosen = null, focused = null, disposed = false;
    const normalHeight = () => opts.height || chartHeight();
    const panelHeight = () => focused && focused.magnify ? Math.round(normalHeight() * 1.3) : normalHeight();
    const panel = el('figure', { 'class': 'ss-chart-panel', 'data-panel': idp, 'data-ticker': c.ticker, 'data-mode': prefs.mode, 'data-range': prefs.range });
    const legendBox = el('div', { 'class': 'ss-chart-panel__legend' });
    const modeTabs = el('div', { 'class': 'sc-tabs', role: 'group', 'aria-labelledby': idp + '-view-label' });
    const rangeTabs = el('div', { 'class': 'sc-tabs', role: 'group', 'aria-labelledby': idp + '-range-label' });
    const toggleInput = el('input', { type: 'checkbox', checked: prefs.closeLine ? '' : null });
    const toggle = el('label', { 'class': 'ss-chart-panel__toggle', hidden: prefs.mode === 'candles' ? null : '' }, [toggleInput, 'close line']);
    // one header strip: the symbol, its last close and session; the mode and the range controls together; the legend for the mode
    const tools = el('div', { 'class': 'ss-chart-panel__tools' }, [
      // two segmented groups in one strip: each is captioned, and the caption is
      // the group's own name (aria-labelledby), because "setup" is a mode AND a
      // range and neither row could be told from the other without it
      el('div', { 'class': 'sc-field sc-field--group' }, [el('span', { 'class': 'sc-field__label', id: idp + '-view-label', text: 'view' }), modeTabs]),
      el('div', { 'class': 'sc-field sc-field--group' }, [el('span', { 'class': 'sc-field__label', id: idp + '-range-label', text: 'range' }), rangeTabs]),
      toggle]);
    if (opts.tools === false) tools.hidden = true;
    panel.appendChild(el('div', { 'class': 'ss-chart-panel__head' }, [
      el('div', { 'class': 'ss-chart-panel__id' }, [
        el('span', { 'class': 'sc-figure', text: c.ticker }),
        last && isNum(last.c) ? el('span', { 'class': 'ss-chart-panel__price', text: usd(last.c) }) : null,
        el('span', { 'class': 'sc-hint', text: last ? 'close ' + dateWords(last.date) : 'no bars archived' }),
        demo ? chip('demo data', 'warn') : null
      ]), tools
    ]));
    const mount = el('div', { 'class': 'ss-chart-mount', id: idp + '-mount' });
    const focusBar = el('div', { 'class': 'ss-chart-focus', hidden: '' });
    const focusLabel = el('span');
    const restore = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'button', 'data-evidence-restore': '', 'aria-controls': idp + '-mount' });
    restore.addEventListener('click', () => {
      focused = null; applySlice(rangeSlice(c, prefs.range));
      const back = explain.querySelector('[data-evidence-focus]') || rangeTabs.querySelector('[aria-pressed="true"]');
      if (back) back.focus({ preventScroll: true });
    });
    focusBar.appendChild(focusLabel); focusBar.appendChild(restore); panel.appendChild(focusBar);
    panel.appendChild(mount);
    // the chart's own key sits with the chart; the evidence controls and the
    // one explanation come directly under it, and the disclosure sentences last
    panel.appendChild(legendBox);
    const chartReading = el('p', { 'data-chart-reading': '' });
    panel.appendChild(el('div', { 'class': 'ss-chart-reading' }, [chartReading, help('chart', 'Read this chart')]));
    const evidenceRow = el('div', { 'class': 'ss-evidence', 'data-evidence-row': idp });
    const explain = el('div', { 'class': 'ss-evidence__explain', id: idp + '-evidence', role: 'status', 'aria-live': 'polite' });
    panel.appendChild(evidenceRow); panel.appendChild(explain);
    const rangeLine = el('p', { 'class': 'ss-chart-panel__range' }), refLine = el('p', { 'class': 'ss-chart-panel__refs', 'data-refs': '' });
    const sourceLine = el('p', { 'data-chart-source': '' });
    panel.appendChild(el('figcaption', { 'class': 'sc-chart-caption' }, [
      rangeLine, refLine,
      // a saved setup says where ITS bars came from; a candidate of the loaded record says where tonight's did
      sourceLine
    ]));
    function drawSource() {
      clear(sourceLine);
      sourceLine.appendChild(d.createTextNode((text(c.barsNote) || (all.length ? 'Alpaca ' + String(run.feed || '').toUpperCase() + ' daily bars, drawn from the same numbers as the plan' : 'No browser bars included for ' + c.ticker)) + '.'));
      if (c.row.chart) sourceLine.appendChild(el('a', { 'class': 'sc-link--quiet', href: c.row.chart, text: ' The chart the grader saw' }));
    }

    // the marker in the CURRENT slice: the anchor is dates, so a range change
    // rebinds it and a range that does not hold it draws nothing at all
    function markOf() {
      if (!chosen || !live) return null;
      const s = live.slice.series, from = idxOf(s, chosen.from), to = idxOf(s, chosen.to);
      if (from < 0 || to < 0) return null;
      return { from: from, to: to, low: chosen.low, high: chosen.high, label: chosen.label.toLowerCase() };
    }
    function paint() {
      if (!host) return;
      host.update({ highlight: markOf() });
    }
    function drawExplain() {
      clear(explain);
      evidenceRow.querySelectorAll('[data-anchor]').forEach((b) => b.setAttribute('aria-pressed', chosen && b.getAttribute('data-anchor') === chosen.key ? 'true' : 'false'));
      panel.setAttribute('data-evidence', chosen ? chosen.key : '');
      explain.hidden = !chosen;
      if (!chosen) return;
      const s = live ? live.slice.series : [], inRange = !!live && idxOf(s, chosen.from) >= 0 && idxOf(s, chosen.to) >= 0;
      const span = chosen.from === chosen.to ? dateWords(chosen.from) : dateWords(chosen.from) + ' – ' + dateWords(chosen.to);
      const head = el('div', { 'class': 'ss-evidence__head' }, [
        el('h4', { text: chosen.label }), el('span', { 'class': 'ss-evidence__dates', text: span }),
        el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', type: 'button', 'data-evidence-clear': '', text: 'Clear' })
      ]);
      head.querySelector('[data-evidence-clear]').addEventListener('click', () => { select(null); });
      if (focusSlice(c, chosen)) {
        const focus = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'button', 'data-evidence-focus': '',
          'aria-pressed': focused && focused.key === chosen.key ? 'true' : 'false', 'aria-controls': idp + '-mount', text: 'Focus evidence' });
        focus.addEventListener('click', () => {
          const slice = focusSlice(c, chosen), normal = rangeSlice(c, prefs.range);
          const height = normalHeight(), width = host.geometry().width;
          const before = SCStock.chartGeometry(normal.series, chartOptionsFor(c, normal.series, height), width, height);
          const after = SCStock.chartGeometry(slice.series, chartOptionsFor(c, slice.series, height), width, height);
          // The observation floor or a long base can prevent horizontal zoom.
          // Enlarge the actual SVG plot, keeping every price/level in its domain.
          // Always compare with the normal range, so repeats cannot compound.
          focused = Object.assign({}, chosen, { magnify: after.slot < before.slot * 1.25 });
          applySlice(slice);
          const button = explain.querySelector('[data-evidence-focus]'); if (button) button.focus({ preventScroll: true });
        });
        head.appendChild(focus);
      }
      explain.appendChild(head);
      explain.appendChild(el('p', { 'class': 'ss-evidence__lede', text: chosen.lede }));
      explain.appendChild(el('p', { 'class': 'ss-evidence__measured' }, [el('span', { 'class': 'sc-eyebrow', text: 'measured' }), el('span', { text: chosen.measured })]));
      (chosen.rows || []).forEach((r) => {
        const content = checkReading(r.check, record.rules);
        explain.appendChild(el('div', { 'class': 'ss-evidence__check', 'data-check': r.key, 'data-verdict': r.verdict }, [
          el('div', { 'class': 'ss-evidence__check-head' }, [el('strong', { text: content.info.title }), chip(r.verdict, VERDICT_TONE[r.verdict] || 'neutral')])
        ].concat(content.nodes)));
      });
      if (chosen.note) explain.appendChild(el('p', { 'class': 'sc-hint', text: chosen.note }));
      if (!all.length) explain.appendChild(el('p', { 'class': 'sc-hint', 'data-anchor-state': 'no-bars', text: 'No chart is loaded for ' + c.ticker + ', so this evidence has no chart to sit on. The numbers above are the record’s own.' }));
      else if (!inRange) {
        const r = rangeHolding(c, chosen);
        const p = el('p', { 'class': 'sc-hint', 'data-anchor-state': r ? 'out-of-range' : 'unanchored' }, [
          d.createTextNode(r ? 'These sessions are outside the range on screen. ' : 'These sessions are outside every range this chart offers, so they cannot be marked here. ')]);
        if (r) {
          const b = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'button', 'data-show-range': r, text: 'Show recorded range' });
          b.addEventListener('click', () => setRange(r));
          p.appendChild(b);
        }
        explain.appendChild(p);
      }
    }
    function select(key) {
      const next = key ? evid.find((x) => x.key === key) || null : null;
      chosen = next && chosen && chosen.key === next.key ? null : next;   // pressing the pressed one clears it
      paint();
      drawExplain();
    }
    function buildEvidence() {
      clear(evidenceRow);
      if (!evid.length) { evidenceRow.hidden = true; return; }
      evidenceRow.hidden = false;
      evidenceRow.appendChild(el('span', { 'class': 'sc-field__label', id: idp + '-evidence-label', text: 'show on chart' }));
      const group = el('div', { 'class': 'sc-tabs ss-evidence__tabs', role: 'group', 'aria-labelledby': idp + '-evidence-label' });
      evid.forEach((it) => {
        const b = el('button', { 'class': 'sc-tab', type: 'button', 'data-anchor': it.key, 'aria-pressed': 'false', 'aria-controls': idp + '-evidence', title: it.lede, text: it.label });
        b.addEventListener('click', () => select(it.key));
        group.appendChild(b);
      });
      evidenceRow.appendChild(group);
    }
    function disclose() {
      const g = host && host.geometry ? host.geometry() : null, series = live ? live.slice.series : [];
      rangeLine.textContent = series.length ? 'Showing ' + plural(series.length, 'session') + ', ' + dateShort(series[0].date) + ' – ' + dateShort(series[series.length - 1].date) + ' ' + String(series[series.length - 1].date).slice(0, 4) + ' · ' + live.slice.note + '.' : '';
      refLine.textContent = referenceLine(c, g);
      clear(legendBox); if (host && host.legend) legendBox.appendChild(host.legend());
      chartReading.textContent = (prefs.mode === 'line' ? 'Line joins recorded closes. ' :
        prefs.mode === 'candles' ? 'Hollow green: close ≥ open. Filled red: close < open. Body = open–close; wick = low–high. ' :
        'Hollow = close ≥ open; filled = close < open. Blue up, gray down; the signal candle and volume bar stay blue regardless of direction, not a passing verdict. ') +
        'Sessions × dollars; volume bars = shares. Plan levels are conditional, not forecasts.' +
        (prefs.mode === 'setup' && g && g.volAvg && g.volAvg.last ? ' “avg 20d” uses 20 plotted sessions including each current bar; it is not the checklist’s prior-volume comparison.' : '');
      panel.setAttribute('data-mode', prefs.mode); panel.setAttribute('data-range', prefs.range);
      panel.setAttribute('data-focus', focused ? focused.key : '');
      focusBar.hidden = !focused;
      focusLabel.textContent = focused ? 'Focused on ' + focused.label.toLowerCase() : '';
      restore.textContent = 'Back to ' + RANGE_WORDS[prefs.range].toLowerCase();
      toggle.hidden = prefs.mode !== 'candles';
      modeTabs.querySelectorAll('.sc-tab').forEach((t) => t.setAttribute('aria-pressed', t.getAttribute('data-mode') === prefs.mode ? 'true' : 'false'));
      rangeTabs.querySelectorAll('.sc-tab').forEach((t) => t.setAttribute('aria-pressed', !focused && t.getAttribute('data-range') === prefs.range ? 'true' : 'false'));
      if (toggleInput.checked !== prefs.closeLine) toggleInput.checked = prefs.closeLine;
    }
    function setMode(m) {
      prefs.mode = m; savePrefs();
      if (host) host.update({ mode: m, closeLine: prefs.closeLine, highlight: markOf() });
      disclose(); drawExplain();
      if (typeof opts.onPrefs === 'function') opts.onPrefs('mode', m, handle);
    }
    function applySlice(slice) {
      if (host) {
        live = { host: host, slice: slice };
        host.update(Object.assign({ series: slice.series }, chartOptionsFor(c, slice.series, panelHeight()), { highlight: markOf() }));
        host.setAttribute('data-sessions', String(slice.series.length)); host.setAttribute('data-range', slice.range);
      }
      disclose(); drawExplain();
    }
    function setRange(r) {
      focused = null; prefs.range = r; savePrefs();
      applySlice(rangeSlice(c, r));
      if (typeof opts.onPrefs === 'function') opts.onPrefs('range', r, handle);
    }
    function setCloseLine(on) {
      prefs.closeLine = !!on; savePrefs();
      if (host) host.update({ closeLine: prefs.closeLine });
      disclose();
      if (typeof opts.onPrefs === 'function') opts.onPrefs('closeLine', prefs.closeLine, handle);
    }
    CHART_MODES.forEach((m) => {
      const t = el('button', { 'class': 'sc-tab', type: 'button', 'data-mode': m, 'aria-pressed': m === prefs.mode ? 'true' : 'false', text: MODE_WORDS[m], disabled: all.length ? null : '' });
      t.addEventListener('click', () => setMode(m));
      modeTabs.appendChild(t);
    });
    CHART_RANGES.forEach((r) => {
      const t = el('button', { 'class': 'sc-tab', type: 'button', 'data-range': r, 'aria-pressed': r === prefs.range ? 'true' : 'false', 'aria-label': RANGE_WORDS[r], title: RANGE_WORDS[r], disabled: all.length ? null : '', text: r === 'setup' ? 'setup' : r });
      t.addEventListener('click', () => setRange(r));
      rangeTabs.appendChild(t);
    });
    toggleInput.addEventListener('change', () => setCloseLine(toggleInput.checked));
    live = mountChart(mount, c, panelHeight());
    host = live ? live.host : null;
    // Only the selected current candidate / explicitly opened comparison can
    // request this. Saved originals and recovery snapshots keep their own bars.
    if (!all.length && opts.recover && c.stage === 'bursts' && SCStock.sourceReference(c.row, record)) {
      const empty = clear(mount), status = el('p', { role: 'status', 'aria-live': 'polite', 'data-chart-load-status': '',
        text: 'This record kept its source evidence separately. Load its exact chart when you need it.' });
      const load = el('button', { 'class': 'sc-btn sc-btn--secondary', type: 'button', 'data-load-chart': '', text: 'Load recorded chart' });
      empty.appendChild(status); empty.appendChild(load); panel.setAttribute('data-chart-recovery', 'available');
      load.addEventListener('click', async () => {
        if (panel.getAttribute('data-chart-recovery') === 'loading') return;
        // Keep a keyboard user's place while loading; aria-disabled plus this
        // guard prevents duplicate work without blurring the focused button.
        load.setAttribute('aria-disabled', 'true'); load.textContent = 'Loading recorded chart…';
        panel.setAttribute('aria-busy', 'true'); panel.setAttribute('data-chart-recovery', 'loading');
        status.textContent = 'Loading and verifying recorded source evidence…';
        try {
          const series = await SCStock.loadSourceChart(c.row, record);
          if (disposed) return;
          c.series = series; all = series; last = all[all.length - 1];
          c.barsNote = 'Recorded source evidence · source hash verified · ' + barBasis(run) + ' · through ' + run.session + '. Chart displays up to 120 retained sessions; the original source values are preserved';
          evid = evidenceItems(c);
          const held = mount.contains(d.activeElement);
          live = mountChart(mount, c, panelHeight()); host = live ? live.host : null;
          panel.querySelectorAll('.sc-tab').forEach(button => { button.disabled = false; });
          const id = panel.querySelector('.ss-chart-panel__id');
          clear(id); id.appendChild(el('span', { 'class': 'sc-figure', text: c.ticker }));
          id.appendChild(el('span', { 'class': 'ss-chart-panel__price', text: usd(last.c) }));
          id.appendChild(el('span', { 'class': 'sc-hint', text: 'close ' + dateWords(last.date) }));
          if (demo) id.appendChild(chip('demo data', 'warn'));
          if (chosen) chosen = evid.find(item => item.key === chosen.key) || null;
          buildEvidence(); disclose(); drawExplain(); drawSource();
          panel.setAttribute('data-chart-recovery', 'loaded');
          if (held) modeTabs.querySelector('[aria-pressed="true"]').focus({ preventScroll: true });
          if (opts.onRecovery) opts.onRecovery();
        } catch (error) {
          if (disposed) return;
          panel.setAttribute('data-chart-recovery', 'failed');
          status.textContent = 'Chart unavailable. ' + (error && error.message || 'The retained source could not be verified.') + ' The setup, conditions and plan remain available.';
          load.setAttribute('aria-disabled', 'false'); load.textContent = 'Retry recorded chart';
        } finally { if (!disposed) panel.setAttribute('aria-busy', 'false'); }
      });
    }
    buildEvidence();
    disclose();
    drawExplain();
    drawSource();
    const handle = {
      node: panel, ticker: c.ticker, candidate: c,
      // an owner driving several panels: apply the shared choice without
      // re-emitting it, so two panels cannot chase each other round
      applyPrefs: function () {
        focused = null;
        if (!host) { disclose(); return; }
        const slice = rangeSlice(c, prefs.range);
        live = { host: host, slice: slice };
        host.update(Object.assign({ series: slice.series }, chartOptionsFor(c, slice.series, panelHeight()), { highlight: markOf() }));
        host.setAttribute('data-sessions', String(slice.series.length)); host.setAttribute('data-range', slice.range);
        disclose(); drawExplain();
      },
      showEvidence: function (key) { if (evid.some((x) => x.key === key) && (!chosen || chosen.key !== key)) select(key); },
      anchors: function () { return evid.map((x) => x.key); },
      dispose: function () { disposed = true; if (host && host.dispose) host.dispose(); host = null; live = null; }
    };
    return handle;
  }
  // the detail's own panel: the page-wide one, kept so renderDetail can drop it
  let detailPanel = null;
  function disposeChart() { if (detailPanel) { detailPanel.dispose(); detailPanel = null; } }
  function detailChart(c) {
    disposeChart();
    detailPanel = chartPanel(c, { idPrefix: 'chart', recover: true, record: current, onRecovery: () => {
      repaint($('detail').querySelector('.ss-decision'), () => decisionSummary(c));
      repaint($('disc-checklist'), () => discChecklist(c));
      repaint($('disc-provenance'), () => discProvenance(c));
    } });
    return detailPanel.node;
  }
  // a checklist tile and its evidence control are the same mechanism: one
  // anchor, selected in one place, drawn on one chart
  function showEvidenceFromCheck(key) {
    const anchor = CHECK_ANCHOR[key];
    if (!detailPanel || !anchor) return;
    detailPanel.showEvidence(anchor);
    scrollTo(detailPanel.node);
    const btn = detailPanel.node.querySelector('[data-anchor="' + anchor + '"]');
    if (btn) btn.focus({ preventScroll: true });
  }
  // ---------------------------------------------------------------- Compare: exactly two setups
  // Pinning is not selecting and not following: it navigates nowhere, saves
  // nothing and writes nothing. Two candidates of the SAME stage and the same
  // published record can be compared; a third asks which to replace rather
  // than dropping one silently, and a pin from the other stage is explained.
  const PIN_MAX = 2;
  const pinned = () => state.pins.filter((id) => model && model.byId[id]);
  const isPinned = (c) => state.pins.indexOf(c.id) >= 0;
  function pinButton(c, where) {
    const on = isPinned(c);
    const b = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm ss-pin', type: 'button', 'data-pin': c.id, 'data-ticker': c.ticker, 'data-pin-where': where,
      'aria-pressed': on ? 'true' : 'false', 'aria-label': (on ? 'Unpin ' : 'Pin ') + c.ticker + ' for comparison', text: on ? 'Pinned' : 'Compare' });
    b.addEventListener('click', (e) => { e.preventDefault(); e.stopPropagation(); togglePin(c); });
    return b;
  }
  function togglePin(c) {
    state.pinAsk = null;
    const at = state.pins.indexOf(c.id);
    if (at >= 0) state.pins.splice(at, 1);
    else {
      const held = pinned().map((id) => model.byId[id]);
      if (held.length && held[0].stage !== c.stage) state.pinAsk = { kind: 'stage', id: c.id };
      else if (held.length >= PIN_MAX) state.pinAsk = { kind: 'replace', id: c.id };
      else state.pins.push(c.id);
    }
    renderTray(); syncPins();
  }
  function unpin(id) {
    const at = state.pins.indexOf(id);
    if (at >= 0) state.pins.splice(at, 1);
    state.pinAsk = null;
    renderTray(); syncPins();
  }
  function syncPins() {
    d.querySelectorAll('.ss-pin').forEach((b) => {
      const on = state.pins.indexOf(b.getAttribute('data-pin')) >= 0;
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.textContent = on ? 'Pinned' : 'Compare';
      b.setAttribute('aria-label', (on ? 'Unpin ' : 'Pin ') + b.getAttribute('data-ticker') + ' for comparison');
    });
  }
  // everything the tray draws: the pins, whether each is inside its stage's
  // own lens, and the question it may be asking
  let trayKey = null;
  function trayState() {
    if (!model) return '';
    return pinned().map((id) => { const c = model.byId[id]; return c.id + (lensPass(c, lensOf(c.stage)) ? '+' : '-') + lensOf(c.stage); }).join(',')
      + '|' + (state.pinAsk ? state.pinAsk.kind + ':' + state.pinAsk.id : '');
  }
  function renderTray() {
    const tray = $('compare-tray');
    if (!tray || !model) return;
    trayKey = trayState();
    const held = pinned().map((id) => model.byId[id]);
    clear(tray);
    tray.hidden = !held.length && !state.pinAsk;
    tray.setAttribute('data-pins', String(held.length));
    if (tray.hidden) return;
    tray.appendChild(el('span', { 'class': 'sc-eyebrow ss-tray__label', text: 'compare' }));
    const chips = el('div', { 'class': 'ss-tray__pins' });
    held.forEach((c) => {
      // a pin the reader's own lens no longer shows: kept, and SAID -- a stock
      // in the comparison that is not in the list behind it is otherwise a
      // stock from nowhere
      const hiddenBy = lensPass(c, lensOf(c.stage)) ? null : lensOf(c.stage);
      const item = el('span', { 'class': 'ss-tray__pin', 'data-ticker': c.ticker, 'data-hidden-by': hiddenBy }, [
        el('b', { 'class': 'sc-case', text: c.ticker }),
        el('small', { text: STAGE_NAME[c.stage].toLowerCase() + ' · ' + statusWords(c.status)[0] + (hiddenBy ? ' · outside the ' + LENS_WORDS[hiddenBy] + ' lens' : '') })
      ]);
      const x = el('button', { 'class': 'ss-tray__drop', type: 'button', 'aria-label': 'Remove ' + c.ticker + ' from the comparison', text: '✕' });
      x.addEventListener('click', () => unpin(c.id));
      item.appendChild(x);
      chips.appendChild(item);
    });
    if (held.length < PIN_MAX) chips.appendChild(el('span', { 'class': 'ss-tray__slot', text: 'pin one more' }));
    tray.appendChild(chips);
    const go = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'button', id: 'compare-open', text: 'Compare 2', disabled: held.length === PIN_MAX ? null : '' });
    go.addEventListener('click', () => openCompare());
    tray.appendChild(go);
    const clr = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', type: 'button', 'data-tray-clear': '', text: 'Clear' });
    clr.addEventListener('click', () => { state.pins = []; state.pinAsk = null; renderTray(); syncPins(); });
    tray.appendChild(clr);
    // the pins the lens is hiding, named once, each with one click to it: the
    // pin is never dropped and never silently outside the list behind it
    const away = held.filter((c) => !lensPass(c, lensOf(c.stage)));
    if (away.length) {
      const note = el('div', { 'class': 'ss-tray__away', 'data-away': String(away.length) });
      note.appendChild(el('p', { text: away.map((c) => c.ticker).join(' and ') + (away.length === 1 ? ' is' : ' are') + ' pinned but outside the ' + LENS_WORDS[lensOf(away[0].stage)] + ' lens, so ' + (away.length === 1 ? 'it is' : 'they are') + ' not in the list behind this. ' + (away.length === 1 ? 'It stays' : 'They stay') + ' pinned; the comparison reads the record, not the lens.' }));
      away.forEach((c) => {
        const b = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', type: 'button', 'data-tray-show': c.ticker, text: 'Show ' + c.ticker });
        b.addEventListener('click', () => { state.gesture = true; navigate(routeHash(c.stage, c.id)); });
        note.appendChild(b);
      });
      tray.appendChild(note);
    }
    if (!state.pinAsk) return;
    // the third pin, and the cross-stage pin: explained, decided by the reader
    const asked = model.byId[state.pinAsk.id];
    const ask = el('div', { 'class': 'ss-tray__ask', role: 'group', 'data-ask': state.pinAsk.kind });
    if (state.pinAsk.kind === 'stage') {
      ask.appendChild(el('p', { text: 'A comparison holds two stocks from one stage and one published session. ' + asked.ticker + ' is in ' + STAGE_NAME[asked.stage] + '; the pair pinned is in ' + STAGE_NAME[held[0].stage] + '. Their fields are not the same measurements, so they are not put side by side.' }));
      const fresh = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'button', 'data-ask-action': 'restart', text: 'Start a new comparison with ' + asked.ticker });
      fresh.addEventListener('click', () => { state.pins = [asked.id]; state.pinAsk = null; renderTray(); syncPins(); });
      ask.appendChild(fresh);
    } else {
      ask.appendChild(el('p', { text: 'Two are already pinned. Which does ' + asked.ticker + ' replace?' }));
      held.forEach((c) => {
        const b = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'button', 'data-ask-action': 'replace', 'data-ticker': c.ticker, text: 'Replace ' + c.ticker });
        b.addEventListener('click', () => { state.pins = state.pins.map((id) => (id === c.id ? asked.id : id)); state.pinAsk = null; renderTray(); syncPins(); });
        ask.appendChild(b);
      });
    }
    const cancel = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', type: 'button', 'data-ask-action': 'cancel', text: 'Keep the pair' });
    cancel.addEventListener('click', () => { state.pinAsk = null; renderTray(); syncPins(); });
    ask.appendChild(cancel);
    tray.appendChild(ask);
  }

  // the aligned evidence: every value read off the same fields the card and
  // the detail read, so a number here can never differ from the one there
  function cmpFacts(c) {
    const burst = c.stage === 'bursts', b = c.row, plan = c.plan || {}, q = b.quality || {}, cl = b.claude || {};
    const base = burst ? (q.base || {}) : (b.box || {});
    const vr = burst ? volumeRatio(b) : null;
    const trig = burst ? plan.entry_ref : plan.trigger, lim = burst ? plan.entry_high : plan.limit;
    const why = burst ? sentence(firstSentence(text(b.summary).replace(/^[A-Z0-9.\-]+:\s*/, ''))) : pickReason(c);
    const available = candidateAvailability(c);
    return {
      grade: c.grade ? c.grade + (isNum(c.score) ? ' · ' + c.score.toFixed(1) : '') : null,
      provenance: burst ? readerCoverage(b).label + ' · mechanical ' + (b.grade_mechanical || 'unknown') + (readerCoverage(b).state === 'accepted' ? '; reviewed final ' + b.grade : '; reader judgement unknown') : 'measured, not graded',
      gain: burst ? (isNum(b.gain_pct) ? pct(b.gain_pct) : null) : (isNum(b.pct_change_today) ? pct(b.pct_change_today) : null),
      volume: burst ? (vr.value === null ? null : vr.value.toFixed(1) + '×' + (vr.source === 'checklist' ? ' (the checklist’s copy)' : '')) : (isNum(b.volume_ratio) ? b.volume_ratio.toFixed(2) + '×' : null),
      base: text(base.start) && text(base.end) ? (isNum(base.sessions) ? plain(base.sessions) + ' sessions' : 'sessions not recorded') + ' · ' + usd(base.low) + '–' + usd(base.high) + (burst && isNum(base.depth_pct) ? ' · ' + plain(base.depth_pct) + '% deep' : '') + ' · ' + dateShort(base.start) + '–' + dateShort(base.end) : null,
      trigger: isNum(trig) ? usd(trig) : null,
      limit: isNum(lim) ? usd(lim) : null,
      stop: isNum(plan.stop) ? stopWords(plan) : null,
      stopPct: isNum(plan.stop_pct) ? plain(plan.stop_pct) + '% under the ' + usd(plan.sizing_price || lim) + ' limit' : null,
      why: why || null,
      concern: stockRisk(c),
      screening: screeningWarnings(c, true).join(' ') || null,
      ticket: c.status === 'ticket'
        ? (available && !available.offered ? 'recorded for ' + dateWords(available.timing.session) + ', ' + available.lead + ' — ' + (text(plan.order_line) || 'a ticket in the record')
          : (text(plan.order_line) || 'a ticket in the record'))
        : cap(sentence(noTicketPhrase('No ticket', c)))
    };
  }
  function compareTable(a, b) {
    const fa = cmpFacts(a), fb = cmpFacts(b), burst = a.stage === 'bursts';
    const rows = [
      ['grade', 'grade'], ['provenance', 'graded by'],
      ['gain', burst ? 'session gain' : 'change today'],
      ['volume', burst ? 'volume vs previous session' : 'volume: recent ' + plain(((current.rules || {}).watchlist || {}).vol_dry_recent_sessions) + '-session average / ' + plain(((current.rules || {}).watchlist || {}).vol_dry_base_sessions) + '-session average'],
      ['base', burst ? 'base' : 'box'],
      ['trigger', 'trigger (buy stop)'], ['limit', 'ticket limit'], ['stop', 'stop'], ['stopPct', 'published stop distance'],
      ['why', 'main qualifying reason'], ['concern', 'stock-specific risk'], ['screening', 'screening warnings'], ['ticket', 'ticket']
    ].filter((r) => fa[r[0]] !== null || fb[r[0]] !== null);
    const table = el('table', { 'class': 'sc-table sc-table--compact ss-compare__table', id: 'compare-table' });
    table.appendChild(el('caption', { 'class': 'sc-sr-only', text: 'What the record says about ' + a.ticker + ' and ' + b.ticker + '. A marked row is one where the two differ; it does not say which is better.' }));
    table.appendChild(el('thead', null, el('tr', null, [el('th', { scope: 'col', text: '' }), el('th', { scope: 'col', 'class': 'sc-case', text: a.ticker }), el('th', { scope: 'col', 'class': 'sc-case', text: b.ticker })])));
    const body = el('tbody');
    rows.forEach((r) => {
      const va = fa[r[0]], vb = fb[r[0]];
      body.appendChild(el('tr', { 'data-fact': r[0], 'data-differs': va !== null && vb !== null && va !== vb ? 'true' : 'false' }, [
        el('th', { scope: 'row', text: r[1] }),
        el('td', { 'data-missing': va === null ? '' : null }, [va === null ? unreported('not recorded') : va]),
        el('td', { 'data-missing': vb === null ? '' : null }, [vb === null ? unreported('not recorded') : vb])
      ]));
    });
    table.appendChild(body);
    return table;
  }
  let comparePanels = [], compareReturn = null;
  function disposeCompare() {
    comparePanels.forEach((p) => p.dispose());
    comparePanels = [];
  }
  // one identity builder, used inside each side on a desktop and in the phone's
  // shared strip, so both symbols and both statuses stay on screen either way
  function compareId(c, side, tag) {
    const sw = statusWords(c.status);
    // the symbol and its chips on one line, the company name on a second that
    // never wraps: the two panels then start their charts at the same height,
    // whatever the record calls the company
    return el('div', { 'class': 'ss-compare__id', 'data-side': side, 'data-id-of': c.ticker }, [
      el('div', { 'class': 'ss-compare__id-row' }, [
        el('span', { 'class': 'ss-compare__tag', 'aria-hidden': 'true', text: tag || side.toUpperCase() }),
        el('h3', { 'class': 'sc-case', text: c.ticker }),
        c.grade ? chip(c.grade + (isNum(c.score) ? ' · ' + c.score.toFixed(1) : ''), 'brand', true) : null,
        chip(sw[0], sw[1])
      ]),
      el('p', { 'class': 'sc-hint ss-compare__name', text: c.name || '—' })
    ]);
  }
  function compareSide(c, side, idp, height) {
    const panel = chartPanel(c, { idPrefix: idp, tools: false, height: height, recover: true, record: current });
    comparePanels.push(panel);
    const box = el('section', { 'class': 'ss-compare__side', 'data-side': side, 'data-ticker': c.ticker, 'aria-label': c.ticker });
    box.appendChild(compareId(c, side));
    box.appendChild(panel.node);
    const actions = el('div', { 'class': 'ss-compare__actions' });
    const open = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'button', 'data-open-setup': c.ticker, text: 'Open setup' });
    open.addEventListener('click', () => { closeCompare(); pendingFocus = 'detail'; state.gesture = true; navigate(routeHash(c.stage, c.id)); });
    actions.appendChild(open);
    actions.appendChild(followBlock(c));
    box.appendChild(actions);
    return box;
  }
  function buildCompare(dlg, a, b) {
    disposeCompare();
    clear(dlg);
    const run = current.run || {};
    const wrap = el('div', { 'class': 'ss-compare__wrap' });
    const close = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', type: 'button', id: 'compare-close', text: 'Close' });
    close.addEventListener('click', () => closeCompare());
    wrap.appendChild(el('header', { 'class': 'ss-compare__head' }, [
      el('div', null, [
        el('div', { 'class': 'sc-eyebrow', text: STAGE_NAME[a.stage].toLowerCase() + ' · ' + dateWords(run.session) + (demo ? ' · demo data' : '') }),
        el('h2', { id: 'compare-h2' }, [el('span', { 'class': 'sc-case', text: a.ticker }), d.createTextNode(' and '), el('span', { 'class': 'sc-case', text: b.ticker })])
      ]), close]));
    // the common controls: one choice, both charts; each chart keeps its own
    // price scale and its own dates, because they are two different stocks
    const modeTabs = el('div', { 'class': 'sc-tabs', role: 'group', 'aria-labelledby': 'compare-view-label' });
    const rangeTabs = el('div', { 'class': 'sc-tabs', role: 'group', 'aria-labelledby': 'compare-range-label' });
    const abTabs = el('div', { 'class': 'sc-tabs ss-compare__ab', role: 'group', 'aria-labelledby': 'compare-ab-label' });
    const tools = el('div', { 'class': 'ss-compare__tools' }, [
      el('div', { 'class': 'sc-field sc-field--group' }, [el('span', { 'class': 'sc-field__label', id: 'compare-view-label', text: 'view' }), modeTabs]),
      el('div', { 'class': 'sc-field sc-field--group' }, [el('span', { 'class': 'sc-field__label', id: 'compare-range-label', text: 'range' }), rangeTabs]),
      el('div', { 'class': 'sc-field sc-field--group ss-compare__ab-field' }, [el('span', { 'class': 'sc-field__label', id: 'compare-ab-label', text: 'chart' }), abTabs])
    ]);
    wrap.appendChild(el('div', { 'class': 'ss-section-help' }, [el('p', { 'class': 'sc-hint', text: 'Compare recorded differences to choose what to inspect. Marked rows are differences, not recommendations; each chart has its own scale.' }), help('compare', 'Read this comparison')]));
    wrap.appendChild(tools);
    const height = narrow() ? 280 : 340;
    // the phone shows one chart at a time, so both identities ride above it
    const both = el('div', { 'class': 'ss-compare__both', 'data-active': 'a' }, [compareId(a, 'a'), compareId(b, 'b')]);
    wrap.appendChild(both);
    const panels = el('div', { 'class': 'ss-compare__panels', 'data-active': 'a' });
    panels.appendChild(compareSide(a, 'a', 'cmp-a', height));
    panels.appendChild(compareSide(b, 'b', 'cmp-b', height));
    wrap.appendChild(panels);
    wrap.appendChild(el('div', { 'class': 'sc-table-scroll ss-compare__facts' }, compareTable(a, b)));
    // the ticket row prints a recorded order line, so the broker's rule and the
    // advice for a part fill sit under the table whenever one is printed
    if ([a, b].some((c) => c.status === 'ticket' && text((c.plan || {}).order_line))) {
      wrap.appendChild(partFillNote());
      // a comparison pins two candidates of one stage: the buy-stop rule
      // follows only when the order line printed is a burst ticket's
      if ([a, b].some((c) => c.stage === 'bursts' && c.status === 'ticket' && text((c.plan || {}).order_line))) wrap.appendChild(buyStopNote());
    }
    wrap.appendChild(el('p', { 'class': 'sc-hint', text: 'Every value is the published record’s own, for ' + dateWords(run.session) + '. A marked row is one the two records differ on — it is not a verdict, and nothing here says which setup is better. Each chart keeps its own price scale and its own dates; the two are never drawn on one axis.' }));
    dlg.appendChild(wrap);
    function sync() {
      modeTabs.querySelectorAll('.sc-tab').forEach((t) => t.setAttribute('aria-pressed', t.getAttribute('data-mode') === prefs.mode ? 'true' : 'false'));
      rangeTabs.querySelectorAll('.sc-tab').forEach((t) => t.setAttribute('aria-pressed', t.getAttribute('data-range') === prefs.range ? 'true' : 'false'));
    }
    CHART_MODES.forEach((m) => {
      const t = el('button', { 'class': 'sc-tab', type: 'button', 'data-mode': m, 'aria-pressed': m === prefs.mode ? 'true' : 'false', text: MODE_WORDS[m] });
      t.addEventListener('click', () => { prefs.mode = m; savePrefs(); comparePanels.forEach((p) => p.applyPrefs()); sync(); });
      modeTabs.appendChild(t);
    });
    CHART_RANGES.forEach((r) => {
      const t = el('button', { 'class': 'sc-tab', type: 'button', 'data-range': r, 'aria-pressed': r === prefs.range ? 'true' : 'false', 'aria-label': RANGE_WORDS[r], title: RANGE_WORDS[r], text: r === 'setup' ? 'setup' : r });
      t.addEventListener('click', () => { prefs.range = r; savePrefs(); comparePanels.forEach((p) => p.applyPrefs()); sync(); });
      rangeTabs.appendChild(t);
    });
    // the phone shows one chart at a time; both symbols and both statuses stay
    [['a', a.ticker], ['b', b.ticker]].forEach((pair) => {
      const t = el('button', { 'class': 'sc-tab sc-tab--case', type: 'button', 'data-ab': pair[0], 'aria-pressed': pair[0] === 'a' ? 'true' : 'false', text: pair[1] });
      t.addEventListener('click', () => {
        panels.setAttribute('data-active', pair[0]);
        both.setAttribute('data-active', pair[0]);
        abTabs.querySelectorAll('.sc-tab').forEach((x) => x.setAttribute('aria-pressed', x.getAttribute('data-ab') === pair[0] ? 'true' : 'false'));
        comparePanels.forEach((p) => p.applyPrefs());   // a chart revealed at zero width re-measures
      });
      abTabs.appendChild(t);
    });
    sync();
    return close;
  }
  function openCompare() {
    const ids = pinned();
    const dlg = $('compare');
    if (!dlg || ids.length !== PIN_MAX) return;
    const a = model.byId[ids[0]], b = model.byId[ids[1]];
    compareReturn = { focus: d.activeElement, scroll: w.pageYOffset || w.scrollY || 0, mode: prefs.mode, range: prefs.range };
    const close = buildCompare(dlg, a, b);
    dlg.returnValue = '';
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
    close.focus();
  }
  function closeCompare() {
    const dlg = $('compare');
    if (!dlg) return;
    if (dlg.open && dlg.close) dlg.close('closed'); else dlg.removeAttribute('open');
  }
  // one teardown, whichever way the sheet was dismissed (button, Escape, backdrop)
  function afterCompareClose() {
    const dlg = $('compare'), back = compareReturn;
    disposeCompare();
    clear(dlg);
    compareReturn = null;
    if (!back) return;
    // the reader's earlier place: the same stock, the same lens, the same
    // scroll, the same focus -- and a mode or range changed in the sheet
    // applied to the detail's chart, because that choice is theirs everywhere
    if (model && state.view === 'explore' && (back.mode !== prefs.mode || back.range !== prefs.range)) { state.detailKey = null; renderDetail(); }
    if (back.focus && back.focus.isConnected && back.focus.focus) back.focus.focus({ preventScroll: true });
    w.scrollTo(0, back.scroll);
  }

  // ---------------------------------------------------------------- discovery: Cards | Map (Bursts only)
  // The map is an overview of the stage's bursts by the recorded session's
  // gain and volume ratio, on the page's one selection state; the cards and
  // the map are two views of the same list, and the choice is a preference
  // kept in this browser. Setting up is never mapped: its names have not burst.
  const DISCOVER_KEY = 'spicystock:discover:v1';
  let discover = 'cards', mapView = null, mapKey = null;
  function loadDiscover() { try { const v = w.localStorage && w.localStorage.getItem(DISCOVER_KEY); if (v === 'map' || v === 'cards') discover = v; } catch (e) { /* the default stands */ } }
  function saveDiscover() { try { w.localStorage.setItem(DISCOVER_KEY, discover); } catch (e) { /* not remembered */ } }
  function mapPoints() {
    // the same list the cards draw, in the same order: the map is the cards'
    // twin and can never plot a population the cards do not show
    return visible('bursts').map((c) => ({
      id: c.id, ticker: c.ticker, gain: isNum(c.row.gain_pct) ? c.row.gain_pct : null, volume: volumeRatio(c.row).value,
      grade: c.grade, score: c.score, rank: c.rank, statusWords: statusWords(c.status)[0], statusTone: statusWords(c.status)[1],
      source: c.row.claude && c.row.claude.source === 'claude' ? 'claude' : (c.row.quality && c.row.quality.checks ? 'checklist' : null),
      chartSeen: c.row.claude ? c.row.claude.chart_seen : null
    }));
  }
  function unmountMap() {
    if (mapView) { mapView.dispose(); mapView = null; }
    mapKey = null;
    const host = $('burst-map'); if (host) host.parentNode.removeChild(host);
  }
  function mountMap() {
    const ws = $('workspace'), run = current.run || {};
    let host = $('burst-map');
    // the map is redrawn whenever the visible set changes, and only then:
    // a cached map over a stale lens is the cards and the map disagreeing
    const key = picksKey();
    if (host && mapView && mapKey === key) { mapView.update(state.selected.bursts); return; }
    unmountMap();
    host = el('div', { id: 'burst-map' });
    const picks = $('picks'), head = picks ? picks.querySelector('.ss-picks__head') : null;
    if (head) picks.insertBefore(host, head.nextSibling); else ws.insertBefore(host, ws.firstChild);
    const lens = lensOf('bursts'), total = model.stages.bursts.length;
    mapView = SCStock.map.render(host, { points: mapPoints(), selectedId: state.selected.bursts, sessionWords: dateWords(run.session), demo: demo,
      subset: lens === 'all' && !state.query ? null : { total: total, words: LENS_WORDS[lens] + ' lens' + (state.query ? ' · ‘' + state.query + '’' : '') },
      onSelect: (id) => { state.gesture = true; navigate(routeHash('bursts', id)); },
      // the map's Compare toggle is the cards' own button, placed there: two
      // candidates can be pinned from the map the reader is already reading
      // without a detour through the cards to find them again
      control: (p, where) => { const c = model.byId[p.id]; return c ? pinButton(c, where) : null; } });
    mapKey = key;
  }
  function renderDiscover(stage) {
    const ctl = $('discover'), ws = $('workspace');
    if (!ctl || !ws) return;
    ctl.hidden = stage !== 'bursts';
    if (!ctl.childElementCount) {
      [['cards', 'Cards'], ['map', 'Map']].forEach((pair) => {
        const t = el('button', { 'class': 'sc-tab', type: 'button', 'data-discover': pair[0], 'aria-pressed': 'false', text: pair[1] });
        t.addEventListener('click', () => { discover = pair[0]; saveDiscover(); renderLens(state.stage); renderDiscover(state.stage); revealSelectedPick(); if (discover === 'map' && mapView) mapView.focusSelected(); });
        ctl.appendChild(t);
      });
    }
    ctl.querySelectorAll('.sc-tab').forEach((t) => t.setAttribute('aria-pressed', t.getAttribute('data-discover') === discover ? 'true' : 'false'));
    const mapMode = stage === 'bursts' && discover === 'map';
    ws.setAttribute('data-discover', mapMode ? 'map' : 'cards');
    if (mapMode) mountMap(); else unmountMap();
    syncPaneMode();
  }

  // ---------------------------------------------------------------- Following: a saved setup, in this browser
  // The button freezes the setup's own snapshot with its suggested whole-share
  // quantity AND the evidence the record carried for that signal -- the bars
  // up to the signal session and the dated anchors drawn on them -- so the
  // setup stays readable long after its record is gone. One optional
  // reference size is the reader's and changes nothing else. Every record
  // loaded afterwards contributes at most one observation per market date;
  // the original is never rewritten, and no sentence here says bought,
  // filled, held, sold or stopped out.
  function followEvidenceOf(c, record) {
    record = record || current;
    const run = record.run || {}, app = record.app || {}, sig = text(c.signalSession) || text(run.session);
    // only bars at or before the signal's own session: what was on the screen
    // that night, never a candle that printed after it
    const series = (c.series || []).filter((b) => b && text(b.date) && (!sig || b.date <= sig));
    if (!series.length) return null;
    return {
      series: series.slice(-SCStock.follow.EVIDENCE_BARS),
      anchors: evidenceItems(c).map((it) => ({ key: it.key, label: it.label, from: it.from, to: it.to, low: it.low, high: it.high, lede: it.lede, measured: it.measured })),
      from: { session: text(run.session), rules_version: text(app.rules_version) }
    };
  }
  function followSetupOf(c, record) {
    record = record || current;
    const run = record.run || {}, app = record.app || {}, plan = c.plan || {}, t = plan.targets || {}, b = c.row;
    const burst = c.stage === 'bursts';
    const hasTicket = c.status === 'ticket' && isNum(plan.shares) && plan.shares > 0;
    return {
      ticker: c.ticker, kind: burst ? 'burst' : 'anticipation', stage: c.stage, session: run.session || '', rules_version: app.rules_version || '',
      suggested_shares: hasTicket ? plan.shares : null,
      evidence: followEvidenceOf(c, record),
      provenance: record.provenance || { session: run.session, published_at: run.published_at, run_id: run.run_id, rules_version: app.rules_version },
      snapshot: {
        published_plan: hasTicket ? {order_json:plan.order_json,
          horizon_end:((plan.exit_schedule || []).slice(-1)[0] || {}).date || null} : null,
        evidence_ref: b.evidence ? { version: b.evidence.version, id: b.evidence.id, context_sha256: b.evidence.context_sha256, source_sha256: b.evidence.source.sha256, gate: b.evidence.gate,
          plan_sha256:(plan.evidence_ref || {}).plan_sha256 || null, pick_sha256:(plan.evidence_ref || {}).pick_sha256 || null } : null,
        timing: run.timing || null, calendar: run.calendar ? { exchange: run.calendar.exchange, library: run.calendar.library, library_version: run.calendar.library_version, measured: run.calendar.measured, applicable: run.calendar.applicable } : null,
        input_basis: run.input_basis || null, universe: run.universe ? { source: run.universe.source, fetched_at: run.universe.fetched_at, identity: run.universe.identity, snapshot_relation: run.universe.snapshot_relation } : null,
        name: c.name || '', close: isNum(b.close) ? b.close : null, close_date: run.session || '', grade: c.grade || null, score: isNum(c.score) ? c.score : null,
        status: c.status, status_words: statusWords(c.status)[0], scan: b.scan || null, reader_reason: text((b.claude || {}).reason),
        levels: { entry_low: burst ? plan.entry_low : plan.trigger, entry_high: burst ? plan.entry_high : plan.limit, trigger: burst ? plan.entry_ref : plan.trigger,
          limit: burst ? plan.entry_high : plan.limit, day2_spent_above: burst && isNum(plan.day2_spent_above) ? plan.day2_spent_above : null,
          stop: plan.stop, stop_basis: plan.stop_basis || null,
          target_low: t.low, target_high: t.high, target_low_pct: t.low_pct, target_high_pct: t.high_pct },
        order_line: text(plan.order_line), instruction: entryInstruction(plan), summary: burst ? sentence(firstSentence(text(b.summary).replace(/^[A-Z0-9.\-]+:\s*/, ''))) : pickReason(c),
        withheld_reason: c.status !== 'ticket' ? text(c.reason) : '',
        limitations: savedLimitations(c)
      }
    };
  }
  // what the record itself said this setup could NOT show, frozen with it: a
  // grade the checklist alone gave, a chart the reader never saw, a veto
  function savedLimitations(c) {
    const out = [], b = c.row || {}, cl = b.claude || {}, q = b.quality || {};
    if (c.stage === 'bursts') {
      if (readerCoverage(b).state !== 'accepted') out.push(readerCoverage(b).detail);
      else if (cl.chart_seen === false) out.push('the chart reader answered without a chart');
      (q.vetoes || []).forEach((v) => out.push('veto: ' + vetoWords(v, q)));
    } else out.push('anticipation names are measured, not graded: the record carries no pass or fail for a coil');
    // a row with no plan whose ticker was in that record's archived event registry
    if (c.deal) out.push('in that record’s event registry: ' + sentence(c.deal.reason));
    if (!(c.series || []).length) out.push('no browser bars were loaded for it, so no chart was saved');
    return out;
  }

  // ------------------------------------------------- what the loaded record can say about a saved symbol
  // Every dated bar the record carries for one ticker, in increasing order of
  // how much of the bar it holds, so the fullest source wins its date. Nothing
  // is fetched and nothing is derived: each entry is a number the run wrote.
  function recordBarsFor(ticker) {
    const run = current.run || {}, session = text(run.session), out = {};
    const put = (date, o, h, l, c, v, source, origin) => {
      if (!text(date) || !isNum(c)) return;
      out[date] = { date: date, o: isNum(o) ? o : null, h: isNum(h) ? h : null, l: isNum(l) ? l : null, c: c, v: isNum(v) ? v : null, source: source, from_session: origin || session };
    };
    const p = (current.open_plans || []).find((x) => x && x.ticker === ticker);
    if (p) put(text(p.last_date), null, null, null, p.last_close, null, 'the open model plan');
    const wl = current.watchlist || {}, r = (wl.top || []).concat(wl.also_quiet || []).find((x) => x && x.ticker === ticker);
    if (r) put(session, null, null, null, r.close, null, 'the record’s watchlist row');
    const b = (current.bursts || []).find((x) => x && x.ticker === ticker);
    if (b) put(session, b.open, b.high, b.low, b.close, b.volume, 'the record’s burst row');
    const ob = ((current.observations || {}).symbols || {})[ticker];
    if (ob) {
      (ob.history || []).forEach(b => put(text(b.date), b.o, b.h, b.l, b.c, b.v, 'public observation history', b.from_session));
      if (!(ob.history || []).length) put(text(ob.date), ob.o, ob.h, ob.l, ob.c, ob.v, 'the record’s observation block', ob.date < session ? ob.date : session);
    }
    STAGES.forEach((s) => {
      const cand = model ? model.byId[s + ':' + ticker] : null;
      (cand ? cand.series : []).forEach((x) => put(text(x.date), x.o, x.h, x.l, x.c, x.v, 'the record’s archived bars'));
    });
    return Object.keys(out).sort().map((k) => out[k]);
  }
  // Are the record's prices on the same footing as the ones this setup was
  // saved under? The bars are asked, not assumed: a session BOTH already hold
  // answers it. Same close, same basis. A different close on a session
  // EARLIER than the one being published means every earlier bar has been
  // re-priced since (a split does exactly that), and no comparison across it
  // would be honest. Nothing in common, and the answer is that we do not know.
  const BASIS_CENTS = 0.005;
  function basisOf(item, bars, session) {
    const known = {}, snap = item.snapshot || {};
    ((item.evidence || {}).series || []).forEach((b) => { known[b.date] = b.c; });
    (item.observations || []).forEach((o) => { known[o.date] = o.c; });
    if (text(snap.close_date) && isNum(snap.close)) known[snap.close_date] = snap.close;
    let seen = false;
    for (let i = 0; i < bars.length; i++) {
      const b = bars[i];
      if (!(b.date in known)) continue;
      if (Math.abs(known[b.date] - b.c) > BASIS_CENTS) { if (b.date < session) return 'adjusted'; }
      else seen = true;
    }
    return seen ? 'match' : 'unknown';
  }
  // A setup saved before this page saved charts can have its ORIGINAL chart
  // back -- but only from a record that IS that signal. `currentSetupFor().same`
  // compares the whole identity (kind, symbol, session and rules), so a newer
  // signal for the same ticker can never supply one, and an original already
  // saved is never replaced.
  async function recoverEvidence() {
    if (!model) return 0;
    let items = [];
    try { items = SCStock.follow.list(); } catch (e) { return 0; }
    let n = 0;
    for (const it of items) {
      if (it.evidence) continue;
      const cur = currentSetupFor(it);
      if (!cur || !cur.same) continue;
      const ev = followEvidenceOf(cur.candidate);
      if (ev && (await SCStock.follow.commit('attachEvidence', it.id, ev)).attached) n++;
    }
    if (n) invalidateFollow();
    return n;
  }
  // One pass per loaded record, over the whole shelf: a merge that changes
  // nothing writes nothing, which is what makes a re-render, a reload and a
  // theme change cost no observation.
  async function recordObservations() {
    const source = current, run = source.run || {}, app = source.app || {}, session = text(run.session);
    if (!session) return null;
    let items = [];
    try { items = SCStock.follow.list(); } catch (e) { return null; }
    const updates = [];
    if (SCStock.reader.mergeAllowed()) items.forEach((it) => {
      const bars = recordBarsFor(it.ticker);
      if (bars.length) updates.push({ id: it.id, bars: bars, from_session: session, from_rules: text(app.rules_version), basis: basisOf(it, bars, session) });
    });
    const res = updates.length ? await SCStock.follow.commit('observe', updates) : null;
    if (source !== current) return res;
    const plans = [];
    items.forEach(item => (current.open_plans || []).forEach(row => {
      if (SCStock.follow.matchesPlan(item, row)) plans.push({id:item.id, row, from_session:session, published_at:run.published_at, rules_version:app.rules_version});
    }));
    if (plans.length) await SCStock.follow.commit('observePlans', plans);
    if (res && res.changed) invalidateFollow();
    return res;
  }

  function researchCoverage() {
    const coverage = SCStock.reader.status();
    if (!coverage.projected || coverage.state === 'complete') return '';
    return ({ deferred: 'Public research coverage has not been loaded.', loading: 'Loading public research coverage…', unavailable: 'Public research coverage is unavailable. ' + coverage.reason })[coverage.state] + ' Your saved originals and earlier observations remain available.';
  }
  function researchControl() {
    const box = el('div', { 'data-research-coverage': SCStock.reader.status().state });
    const message = researchCoverage();
    if (!message) return box;
    box.appendChild(el('p', { 'class': 'sc-hint', text: message }));
    const button = el('button', { type: 'button', 'class': 'sc-btn sc-btn--secondary sc-btn--sm', 'data-research-load': '', text: SCStock.reader.status().state === 'unavailable' ? 'Retry public research' : 'Load public research' });
    button.disabled = SCStock.reader.status().state === 'loading';
    button.addEventListener('click', () => SCStock.reader.ensure()); box.appendChild(button);
    return box;
  }
  function refreshResearchViews() {
    renderFollowing(); followJump();
    // Only the dated research section changes: the saved original chart and
    // a half-written private annotation keep their nodes and focus.
    if (savedOpen) {
      const item = SCStock.follow.find(savedOpen), before = d.querySelector('#saved [data-saved="since"]');
      if (item && before) repaint(before, () => savedSinceSection(item));
      const original = d.querySelector('#saved [data-saved="signal"]');
      if (item && original && !savedPanel && savedCandidate(item)) repaint(original, () => savedSignalSection(item));
    }
  }

  // ------------------------------------------------- reading one saved setup
  // What is known about whether the two records priced this symbol the same
  // way, said in full where there is room (the saved detail) and in a few
  // words where there is not (the card), so neither place invents certainty.
  const BASIS_WORDS = {
    match: '',
    unknown: 'No session is recorded in both, so nothing confirms the two were priced the same way.',
    adjusted: 'A session recorded for this symbol now prints a different close, so the archive has been re-priced since the signal; the two prices are not comparable and no change is shown.'
  };
  const BASIS_SHORT = { match: '', unknown: 'basis not confirmed', adjusted: 'prices re-adjusted since; no change shown' };
  // Where the newest observation stands against the record ON SCREEN: it came
  // from it, from a record NEWER than it (the page is showing an older one
  // than this browser has already read), or from an earlier one and nothing
  // since. The reader is told which, because "latest" alone would be a claim
  // about the market rather than about what has been loaded here.
  const STAND_WORDS = { current: ['tonight’s record', 'neutral'], ahead: ['newer than this record', 'warn'],
    older: ['older than tonight', 'warn'], unknown: ['no record loaded', 'neutral'] };
  function observationState(item) {
    const snap = item.snapshot || {}, run = current.run || {}, session = text(run.session);
    const obs = item.observations || [], latest = obs.length ? obs[obs.length - 1] : null;
    const base = isNum(snap.close) && snap.close > 0 ? snap.close : null;
    const out = { latest: latest, count: obs.length, base: base, baseDate: text(snap.close_date) || item.session,
      stand: 'unknown', current: false, change: null, basis: latest ? latest.basis : null, limitation: '', coverage: '', brief: '' };
    if (!latest) {
      out.coverage = researchCoverage() || 'No later session has been observed for ' + item.ticker + ' in any record this page has loaded'
        + (session ? ', tonight’s included' : '') + '; the setup is shown as it was saved.';
      return out;   // the one line above already says it; a second would repeat it
    }
    const from = text(latest.from_session) || latest.date;
    out.stand = !session ? 'unknown' : latest.date === session ? 'current' : latest.date > session ? 'ahead' : 'older';
    out.current = out.stand === 'current';
    if (latest.basis === 'adjusted') out.limitation = BASIS_WORDS.adjusted;
    else if (base) out.change = (latest.c / base - 1) * 100;
    if (latest.basis === 'unknown') out.limitation = BASIS_WORDS.unknown;
    let short = '';
    if (out.stand === 'older') {
      out.coverage = researchCoverage() || 'Nothing newer: tonight’s record (' + dateWords(session) + ') carries no session for ' + item.ticker + ' after this one.';
      short = researchCoverage() ? 'public research coverage not loaded' : 'nothing newer in tonight’s record';
    } else if (out.stand === 'ahead') {
      out.coverage = 'This close came from the ' + dateWords(from) + ' record, which is newer than the one on screen (' + dateWords(session) + '); the page is showing an older record than this browser has already read.';
      short = 'from the ' + dateShort(from) + ' record; this page shows ' + dateShort(session);
    } else if (out.stand === 'unknown') {
      out.coverage = 'No record is loaded, so this is the newest observation this browser holds.';
      short = 'no record loaded';
    }
    // the card's one line: the caveat that must never be dropped, then what
    // is limited about this reading -- never the three paragraphs the saved
    // detail has room for
    out.brief = ['recorded closes, not your result', short, BASIS_SHORT[out.basis] || ''].filter(Boolean).join(' · ');
    return out;
  }
  // The open model plan the record keeps for THIS signal. A ticker alone is
  // not a signal: the plan must be for the same session and the same family,
  // and it must have been written under the rules this setup was saved under.
  // Anything else is named as another signal's and shown apart, never folded
  // into the saved plan.
  function modelUpdateOf(item) {
    const selection = SCStock.follow.selectedPlan(item);
    if (selection) {
      const exact = (current.open_plans || []).find(row => SCStock.follow.matchesPlan(item, row));
      const kept = item.model_observation;
      const useKept = kept && SCStock.follow.matchesPlan(item, kept.row) && (!exact || kept.from_session > text((current.run || {}).session) ||
        kept.from_session === text((current.run || {}).session) && text(kept.published_at) > text((current.run || {}).published_at));
      const row = useKept ? kept.row : exact;
      if (row) return {plan:row, matched:true, exact:true, through:row.last_date, from:useKept ? kept.from_session : text((current.run || {}).session), why:''};
      const end = ((item.snapshot || {}).published_plan || {}).horizon_end;
      const session = text((current.run || {}).session);
      return {plan:null, matched:false, why:!selection.reference ? 'Legacy plan identity is incomplete; no exact model outcome is linked.' : !session
        ? 'Source unavailable: no public record is loaded.' : session <= item.session
          ? 'Awaiting a later published model observation.' : end && session > end
            ? 'The public model window ended without an exact outcome loaded here. No result is inferred.'
            : 'No exact model outcome is available in this record. No fill or result is inferred.'};
    }
    const same = (current.open_plans || []).filter((o) => o && o.ticker === item.ticker);
    if (!same.length) return { plan: null, matched: false, why: '' };
    const exact = same.find((o) => text(o.picked) === item.session && text(o.kind) === item.kind);
    if (!exact) {
      const other = same[0];
      return { plan: null, matched: false, other: other,
        why: 'The record keeps an open model plan for ' + item.ticker + ', but it was picked ' + dateWords(text(other.picked)) + ' — a different signal from this one, so it is not this setup’s.' };
    }
    const reference = SCStock.follow.planReference(item.snapshot);
    if (reference && !SCStock.follow.sameReference(reference, exact.evidence_ref)) return {plan:null, matched:false,
      why:'The public model row has a different or missing plan identity. It is not linked to this saved publication.'};
    // The open plan row carries no rules digest of its own: its identity is the
    // evidence reference held above. Tonight's app.rules_version is NOT the
    // plan's rules -- it nests the universe membership identity and moves on
    // any night the directory's membership moves -- so it is never compared.
    return { plan: exact, matched: true, exact:!!reference, why: '' };
  }
  // is this symbol in the loaded record at all, and is it THIS signal?
  function currentSetupFor(item) {
    if (!model) return null;
    const c = model.byId[item.stage + ':' + item.ticker] || STAGES.map((s) => model.byId[s + ':' + item.ticker]).filter(Boolean)[0] || null;
    if (!c) return null;
    const run = current.run || {}, app = current.app || {};
    const id = SCStock.follow.identity({ kind: c.stage === 'bursts' ? 'burst' : 'anticipation', ticker: c.ticker,
      session: text(run.session), rules_version: text(app.rules_version) });
    const samePublication = !(item.provenance || {}).published_at || item.provenance.published_at === run.published_at;
    return { candidate: c, same: (id === item.id || item.id.startsWith(id + ':')) && samePublication, movedStage: c.stage !== item.stage };
  }
  // the archived status, said as the record's and dated, so it can never be
  // read as a ticket available now
  const archivedWords = (item) => (text((item.snapshot || {}).status_words) || 'no ticket') + ' · ' + dateShort(item.session) + ' record';
  let followStatus = null;
  // A count of prices, not of alerts. It says what the number is counted
  // against -- tonight's session -- because "3 updates" beside a stock list
  // would read as three new trades, which is the one thing it is not.
  function updatesSummary(items) {
    const session = text((current.run || {}).session);
    let fresh = 0, older = 0, ahead = 0, none = 0;
    items.forEach((it) => {
      const o = observationState(it);
      if (!o.latest) none++; else if (o.stand === 'current') fresh++; else if (o.stand === 'ahead') ahead++; else older++;
    });
    if (!items.length) return '';
    const parts = [];
    if (fresh) parts.push(fresh + (session ? ' with a close from ' + dateShort(session) : ' current'));
    if (ahead) parts.push(ahead + ' from a newer record');
    if (older) parts.push(older + ' older');
    if (none) parts.push(none + ' not seen since the signal');
    return parts.join(' · ');
  }
  function followJump() {
    const link = $('following-jump'), box = $('following-jump-box'), sum = $('following-updates');
    if (!link) return;
    let items = [];
    try { items = SCStock.follow.list(); } catch (e) { items = []; }
    link.textContent = 'My setups · ' + items.length;
    link.hidden = false;
    if (box) box.hidden = false;
    if (sum) {
      const words = updatesSummary(items);
      sum.textContent = words ? 'Latest: ' + words : '';
      sum.hidden = !words;
      sum.title = words ? 'Observed closes, counted against tonight’s record. Not alerts, not new trades and not buy signals.' : '';
    }
  }
  function setupForSave(c) {
    const setup = followSetupOf(c), existing = SCStock.follow.find(SCStock.follow.identity(setup));
    const pub = setup.provenance && setup.provenance.published_at;
    if (existing && pub && (existing.provenance || {}).published_at && existing.provenance.published_at !== pub) setup.revision_id = 'publication-' + pub;
    const before = ((existing || {}).snapshot || {}).evidence_ref, next = setup.snapshot.evidence_ref;
    if (before && next && before.id !== next.id) setup.revision_id = 'evidence-' + next.id;
    return setup;
  }
  function planSelectionControl(setup, item, savedDetail) {
    if ((setup.snapshot || {}).status !== 'ticket') return null;
    const selection = SCStock.follow.selectedPlan(item), id = item ? item.id : SCStock.follow.identity(setup);
    const box = el('div', {'class':'ss-plan-selection'});
    const button = el('button', {type:'button', 'class':'sc-btn sc-btn--secondary sc-btn--sm', 'data-select-plan':'',
      'aria-pressed':selection ? 'true' : 'false', text:selection ? savedDetail ? 'Clear plan selection' : 'Following plan · open' : 'I followed this plan'});
    const note = el('p', {'class':'sc-hint', role:'status', text:selection
      ? 'Selected ' + selection.selected_at + ' · your choice of plan, not an order or fill.'
      : 'Save this exact published plan as your choice to follow. No order, fill or actual quantity is recorded.'});
    button.addEventListener('click', async () => {
      if (selection && !savedDetail) {navigate(savedHash(id)); return;}
      button.disabled = true; box.setAttribute('aria-busy', 'true');
      const res = selection ? await SCStock.follow.commit('clearPlan', id)
        : await SCStock.follow.commit('selectPlan', setup, !!item);
      button.disabled = false; box.setAttribute('aria-busy', 'false');
      if (!res.ok) {note.textContent = res.error; recoveryDownload(box); button.focus({preventScroll:true}); return;}
      await recordObservations(); afterFollowChange(); renderDetailFollow();
      if (savedDetail) {openSaved(id, false); const control = d.querySelector('.ss-saved [data-select-plan]'); if (control) control.focus();}
      else {const control = d.querySelector('#detail [data-select-plan]'); if (control) control.focus({preventScroll:true});}
    });
    box.appendChild(button); box.appendChild(note); return box;
  }
  function planSelectionSummary(item) {
    const selection = SCStock.follow.selectedPlan(item);
    if (!selection) return null;
    const update = modelUpdateOf(item), row = update.plan, session = text((current.run || {}).session);
    return el('div', {'class':'ss-followed__group', 'data-following-plan':''}, [
      el('p', {'class':'sc-eyebrow', text:'Following plan · selected ' + dateWords(selection.selected_at.slice(0,10))}),
      el('p', {'data-personal-model-state':'', text:row ? 'Model plan: ' + (PLAN_STATUS[row.status] || [words(row.status).toUpperCase()])[0] + ' · evidence through ' + dateWords(row.last_date) : 'Model plan: not established'}),
      el('p', {'class':'sc-hint', 'data-plan-coverage':'', text:row ? (update.from < session ? 'No newer exact model observation. ' : update.from > session ? 'Saved outcome is newer than this loaded record. ' : st && ['stale1', 'stale2'].includes(st.state) ? 'The loaded publication is stale. ' : '') + 'Public model evidence, not your execution or P&L.' : update.why})
    ]);
  }
  function saveButton(c) {
    const setup = setupForSave(c), id = SCStock.follow.identity(setup), saved = SCStock.follow.find(id);
    const b = el('button', { type: 'button', 'class': 'sc-btn sc-btn--secondary sc-btn--sm', 'data-save-setup': c.ticker, text: saved ? 'Saved · open' : 'Save setup' });
    b.addEventListener('click', async () => {
      if (SCStock.follow.find(id)) { navigate(savedHash(id)); return; }
      b.disabled = true;
      const result = await SCStock.follow.commit('add', setup);
      b.disabled = false;
      if (!result.ok) { b.insertAdjacentElement('afterend', el('p', { role: 'alert', text: result.error })); return; }
      afterFollowChange(); renderDetailFollow();
      if (result.evidenceDropped) setFollowStatus('Setup saved, but its chart did not fit in browser storage. Original chart was not saved.');
      const replacement = [...d.querySelectorAll('[data-save-setup]')].find(x => x.dataset.saveSetup === c.ticker);
      if (replacement) replacement.focus();
    });
    return b;
  }
  const annotationDrafts = new Map();
  function amountText(amount) {
    const cents = amount && amount.currency === 'USD' && Number.isSafeInteger(amount.minor_units) ? amount.minor_units : null;
    return cents === null ? '' : String(Math.floor(cents / 100)) + '.' + String(cents % 100).padStart(2, '0');
  }
  function annotationForm(item) {
    const a = item.annotation || {}, form = el('form', { 'class': 'ss-annotation', novalidate: '' });
    const taken = el('input', { type: 'checkbox', id: 'setup-taken', checked: a.taken ? '' : null });
    const amount = el('input', { id: 'setup-amount', 'class': 'sc-input', type: 'text', inputmode: 'decimal', autocomplete: 'off', placeholder: 'Optional', value: annotationDrafts.has(item.id) ? annotationDrafts.get(item.id) : amountText(a.reference_amount) });
    const message = el('p', { 'class': 'sc-hint', role: 'status', 'data-annotation-status': '', text: annotationDrafts.has(item.id) ? 'Unsaved amount: save to keep this edit.' : '' });
    const submit = el('button', { type: 'submit', 'class': 'sc-btn sc-btn--secondary sc-btn--sm', text: 'Save amount' });
    const clearAmount = el('button', { type: 'button', 'class': 'sc-btn sc-btn--ghost sc-btn--sm', text: 'Clear amount' });
    if (Object.prototype.hasOwnProperty.call(a, 'taken')) form.appendChild(el('label', { 'class': 'ss-annotation__taken', for: 'setup-taken' }, [taken, ' Legacy note: I took this setup']));
    form.appendChild(el('label', { for: 'setup-amount', text: 'Reference amount (USD)' }));
    form.appendChild(el('div', { 'class': 'ss-annotation__amount' }, [amount, submit, clearAmount]));
    form.appendChild(el('p', { 'class': 'sc-hint', text: 'Optional, browser-local reference amount. Amounts do not imply shares, fills or personal P&L. A legacy setup note is preserved separately and is not converted into a plan selection or execution evidence.' }));
    form.appendChild(message);
    if (a.taken_marked_at) form.appendChild(el('p', { 'class': 'sc-hint', text: 'Indication marked at ' + a.taken_marked_at + ' (not a purchase date).' }));
    amount.addEventListener('input', () => annotationDrafts.set(item.id, amount.value));
    taken.addEventListener('change', async () => {
      const want = taken.checked;
      const res = await SCStock.follow.commit('setAnnotation', item.id, 'taken', want);
      message.textContent = res.ok ? 'Indication saved in this browser.' : res.error;
      if (!res.ok) taken.checked = !want;
      afterFollowChange();
    });
    const save = async () => {
      const draft = amount.value.trim(); annotationDrafts.set(item.id, draft);
      submit.disabled = true;
      const res = await SCStock.follow.commit('setAnnotation', item.id, 'amount', draft);
      submit.disabled = false;
      message.textContent = res.ok ? (draft ? 'Reference amount saved in this browser.' : 'Amount cleared; reference amount is unknown.') : res.error;
      if (!res.ok) recoveryDownload(form);
      if (res.ok) { annotationDrafts.delete(item.id); afterFollowChange(); }
    };
    form.addEventListener('submit', e => { e.preventDefault(); save(); });
    clearAmount.addEventListener('click', () => { amount.value = ''; save(); });
    return form;
  }

  // Public recovery is loaded only on request. No annotation, amount, saved
  // identity, or private selection is sent: index search happens in memory.
  let recoveryIndex = null, recoveryRequest = 0, recoveryPanel = null;
  // One digest-verified reader for the two read-only evidence stores the page
  // fetches on request: the rolling public archive under history/ (publicJSON,
  // for recovery) and the study's frozen case files under
  // historical-validation/ (studyJSON, for the Record view's frozen decisions).
  // The served bytes are bounded before they are hashed and the digest is
  // SHA-256 over those bytes; each store has its own words, because a missing
  // archive original and a missing frozen case are different facts.
  async function verifiedJSON(url, bound, digest, words) {
    const response = await fetch(url, { credentials: 'omit', referrerPolicy: 'no-referrer' });
    if (!response.ok) throw new Error(words.unavailable);
    const bytes = await response.arrayBuffer();
    if (bytes.byteLength > bound) throw new Error(words.oversize);
    if (digest) {
      const actual = [...new Uint8Array(await w.crypto.subtle.digest('SHA-256', bytes))].map(x => x.toString(16).padStart(2, '0')).join('');
      if (actual !== digest) throw new Error(words.corrupt);
    }
    return JSON.parse(new TextDecoder().decode(bytes));
  }
  const ARCHIVE_WORDS = { unavailable: 'This original is unavailable in the retained public archive.', oversize: 'Archive exceeds the supported bound.', corrupt: 'Archived source failed its integrity check. Nothing was saved.' };
  function publicJSON(path, digest) {
    if (!/^(?:index\.json|[a-f0-9]{40}\/(?:record|(?:burst|anticipation)-[A-Z0-9][A-Z0-9.-]{0,15})\.json)$/.test(path)) return Promise.reject(new Error('Invalid archive path.'));
    return verifiedJSON('history/' + path, path === 'index.json' ? 8 * 1024 * 1024 : 256 * 1024, digest, ARCHIVE_WORDS);
  }
  // The study's cases are read from historical-validation/<record>/..., byte
  // copies of the archive originals that the archive's 21-day window never
  // prunes (tools/freeze_validation_cases.py writes and --check holds them),
  // under the digests the study recorded; a case file the study carries no
  // digest for is not read, and the rolling archive is never asked for a case.
  const STUDY_WORDS = { unavailable: 'This frozen case is unavailable in the published study files.', oversize: 'Frozen case exceeds the supported bound.', corrupt: 'Frozen case failed its integrity check. Nothing was shown.' };
  function studyJSON(path, digest) {
    if (!/^[a-f0-9]{40}\/(?:record|burst-[A-Z0-9][A-Z0-9.-]{0,15})\.json$/.test(path)) return Promise.reject(new Error('Invalid study path.'));
    if (!/^[a-f0-9]{64}$/.test(digest || '')) return Promise.reject(new Error('The study names no digest for this case file.'));
    return verifiedJSON('historical-validation/' + path, 256 * 1024, digest, STUDY_WORDS);
  }
  // The two historical files load when the Record view is first shown, never
  // on another route: the findings are the largest file the page reads after
  // the record. A stalled request ends in a sentence rather than a spinner,
  // and a continuation whose block has left the page writes nothing. Tests
  // inject a shorter wait as SCStock.evidenceTimeout, as they inject the replay's
  // findingsInterval.
  const EVIDENCE_TIMEOUT_MS = 20000;
  let studyPromise = null, findingsPromise = null, evidencePending = null;
  function shownError(message) { const e = new Error(message); e.shown = true; return e; }
  function evidenceJSON(path, unavailable) {
    const ctl = w.AbortController ? new w.AbortController() : null;
    const timer = ctl ? w.setTimeout(() => ctl.abort(), Number(SCStock.evidenceTimeout) || EVIDENCE_TIMEOUT_MS) : 0;
    return fetch(path, { credentials: 'omit', signal: ctl ? ctl.signal : undefined })
      .then(r => { if (!r.ok) throw shownError(unavailable); return r.json(); })
      .catch(error => { throw error && error.shown ? error : shownError(unavailable); })
      .finally(() => { if (timer) w.clearTimeout(timer); });
  }
  // The October findings (docs/app-findings.js over docs/historical-findings.json):
  // the record replayed night by night, the owner's backtest, the fresh-bar
  // check of the red reading. The file is fetched here; the module reads
  // nothing and checks the file's shape before it draws.
  // while a file is in flight its host says so in one line and is marked busy;
  // the content or the one-sentence error replaces the line
  function evidenceLoading(host, text) {
    host.setAttribute('aria-busy', 'true');
    host.appendChild(el('p', { 'class': 'sc-hint', 'data-evidence-loading': '', text }));
  }
  function evidenceSettled(host) {
    host.removeAttribute('aria-busy');
    host.querySelectorAll('[data-evidence-loading]').forEach(n => n.remove());
  }
  function loadFindings(replay) {
    replay.dataset.findings = 'loading';
    evidenceLoading(replay, 'Loading the replay of the published nights…');
    if (!findingsPromise) findingsPromise = evidenceJSON('historical-findings.json', 'The validation findings did not load. Reload the page to try again.');
    findingsPromise.then(F => {
      if (!w.document || !replay.isConnected) return;
      const engine = SCStock.findings;
      const problem = engine ? engine.shapeProblem(F) : 'The replay module did not load.';
      if (problem) throw shownError(problem);
      evidenceSettled(replay);
      if (demo) replay.appendChild(el('p', { 'class': 'sc-note', 'data-findings-demo': '', text: 'This replay reads the public findings, not the sample record on this page.' }));
      if (!engine.mount(replay, F, { interval: SCStock.findingsInterval })) throw shownError('The replay could not be drawn.');
      engine.renderBacktest(replay, F);
      engine.renderRun6(replay, F);
      engine.renderReading(replay, F);
      replay.dataset.findings = 'ready';
    }).catch(error => {
      if (!w.document || !replay.isConnected) return;
      clear(replay);
      evidenceSettled(replay);
      replay.dataset.findings = 'error';
      replay.appendChild(el('p', { role: 'alert', text: error && error.shown ? error.message : 'The validation findings could not be read.' }));
    });
  }
  function renderHistoricalEvidence() {
    const host = $('historical-evidence');
    if (!host || host.dataset.loaded) return;
    host.dataset.loaded = 'true';
    host.appendChild(el('h2', { text: 'What historical validation establishes' }));
    host.appendChild(el('p', { text: 'No demonstrated trading edge. Below: the published record replayed night by night, the market the gate read against what the tickets it refused would have done; the owner’s backtest over the acquisition archive; the fresh-bar check of the red reading; then the three frozen decisions of the 28 September review. The Method walkthrough is a synthetic software control.' }));
    const replay = el('div', { 'class': 'ss-find-host', 'data-findings': 'waiting' });
    host.appendChild(replay);
    host.appendChild(el('h3', { 'class': 'ss-study__h3', text: 'Frozen decisions from the 28 September review' }));
    const cases = el('div', { 'class': 'ss-study__cases', 'data-study': 'waiting' });
    host.appendChild(cases);
    evidencePending = { replay, cases };
    if (state.view === 'record') loadHistoricalEvidence();
  }
  function loadHistoricalEvidence() {
    const pending = evidencePending;
    if (!pending) return;
    evidencePending = null;
    loadFindings(pending.replay);
    loadStudy(pending.cases);
  }
  function loadStudy(host) {
    host.dataset.study = 'loading';
    evidenceLoading(host, 'Loading the frozen decisions…');
    if (!studyPromise) studyPromise = evidenceJSON('historical-validation.json', 'The validation summary did not load. Reload the page to try again.');
    studyPromise.then(study => {
      if (!w.document || !host.isConnected) return;
      if (study.version !== 'historical-validation-v1') throw shownError('Unknown study version.');
      evidenceSettled(host);
      host.dataset.study = 'ready';
      host.appendChild(el('p', { 'data-study-population': '', text: study.from + ' through ' + study.through + ': ' +
        study.publications + ' publications across ' + study.unique_sessions + ' unique sessions; ' +
        num(study.unique_candidate_sessions) + ' unique candidate/session observations. Every publication was RED; zero accepted reviews finished in A/A+. Zero published reaction tickets and zero settled plans mean no cost-adjusted expectancy estimate.' }));
      host.appendChild(el('p', { 'class': 'sc-hint', text: study.selection }));
      host.appendChild(el('p', { 'class': 'sc-hint', text: 'Exact candidate-frame replay is supported for nine publications; four earlier publications lack complete sources. Candidate histories do not establish a point-in-time full universe. Daily bars do not prove first-30-minute stop-limit fills. Prospective reader request v2 still needs operational evidence.' }));
      host.appendChild(el('a', { href: 'input-truthfulness/2026-09-28-validation-review.md', text: 'Versioned findings, sources, reproducible commands and unmet gates' }));
      study.cases.forEach(example => {
        const card = el('article', { 'class': 'ss-study-case', 'data-study-case': example.ticker });
        card.appendChild(el('h3', { text: example.ticker + ' · ' + example.session + ' · historical wait case' }));
        const inspect = el('button', { type: 'button', 'class': 'sc-btn sc-btn--secondary', text: 'Inspect frozen decision', 'data-study-inspect': example.ticker });
        card.appendChild(inspect);
        inspect.addEventListener('click', async () => {
          inspect.disabled = true;
          try {
            const e = example.entry, s = example.source;
            const [context, evidence] = await Promise.all([studyJSON(e.source + '/record.json', s.context_sha256), studyJSON(e.path, e.sha256)]);
            if (evidence.source !== e.source || evidence.row.ticker !== example.ticker || context.run.session !== example.session || context.app.rules_version !== s.rules_version) throw new Error('Historical identity mismatch.');
            const historic = Object.assign({}, context, { bursts: [evidence.row], watchlist: { top: [], also_quiet: [] } });
            const c = buildModel(historic).byId['bursts:' + example.ticker]; c.signalSession = example.session;
            const preview = el('div', { 'data-study-original': example.ticker });
            originalStatus('Original decision: ', c, 'Rules ' + s.rules_version + '. Historical research only; no current order.').forEach((n) => preview.appendChild(n));
            preview.appendChild(el('p', { text: discoveryReason(evidence.row) }));
            preview.appendChild(el('p', { text: readerCoverage(evidence.row).detail }));
            preview.appendChild(el('ul', null, independentWaitReasons(c, historic).map(t => el('li', { text: t }))));
            if ((evidence.row.claude || {}).reason) preview.appendChild(originalReader(evidence.row.claude.reason));
            if (c.series.length) {
              // A historical link must never point to the rotating current PNG.
              const imageSha = (((c.row.evidence || {}).reader_input || {}).chart_sha256 || '');
              const chartCandidate = Object.assign({}, c, { row: Object.assign({}, c.row, {
                chart: /^[a-f0-9]{64}$/.test(imageSha) ? 'evidence/' + imageSha + '.png' : null
              }) });
              const panel = chartPanel(chartCandidate, { idPrefix: 'study-' + example.ticker, height: 280, record: historic });
              preview.appendChild(panel.node);
            }
            const reveal = el('details', { 'data-study-outcome': example.ticker }, [el('summary', { text: 'Reveal subsequent observation' })]);
            const obs = example.later_observation;
            reveal.appendChild(el('p', { text: obs && isNum(example.close_change_pct)
              ? example.next_session + ' close ' + usd(obs.bar.c) + ': ' + pct(example.close_change_pct) + ' from the signal close. Captured ' + obs.capture + '. This is a later price observation, not an entry, trade return or modeled fill. It was not used in the frozen decision.'
              : 'No next-session observation is retained for this case. Outcome remains unknown; no fill or return is inferred.' }));
            preview.appendChild(reveal);
            const save = el('button', { type: 'button', 'class': 'sc-btn sc-btn--ghost', text: 'Save original for research', 'data-study-save': example.ticker });
            save.addEventListener('click', async () => {
              const setup = followSetupOf(c, historic); setup.provenance = s;
              if (setup.evidence) setup.evidence.recovered = true;
              const result = await SCStock.follow.commit('add', setup);
              if (!result.ok) { save.textContent = result.error; return; }
              afterFollowChange(); navigate(savedHash(result.item.id));
            });
            if (DESK) preview.appendChild(save);
            card.appendChild(preview); inspect.hidden = true;
          } catch (error) {
            // one sentence per attempt: a second press replaces the last refusal rather than stacking it
            card.querySelectorAll('[role="alert"]').forEach(n => n.remove());
            card.appendChild(el('p', { role: 'alert', text: error.message })); inspect.disabled = false;
          }
        });
        host.appendChild(card);
      });
    }).catch(error => {
      if (!w.document || !host.isConnected) return;
      evidenceSettled(host);
      host.dataset.study = 'error';
      host.appendChild(el('p', { role: 'alert', text: error && error.shown ? error.message : 'The validation summary could not be read.' }));
    });
  }
  async function findEarlier(event) {
    event.preventDefault();
    const request = ++recoveryRequest, ticker = $('history-ticker').value.trim().toUpperCase();
    const status = $('history-status'), host = clear($('history-results'));
    if (recoveryPanel) { recoveryPanel.dispose(); recoveryPanel = null; }
    if (!/^[A-Z0-9][A-Z0-9.-]{0,15}$/.test(ticker)) { status.textContent = 'Enter a ticker such as ATEC or VICR.'; return; }
    status.textContent = 'Reading the public archive…';
    try {
      if (!recoveryIndex) recoveryIndex = await publicJSON('index.json');
      const index = recoveryIndex;
      if (index.version !== 1 || !Array.isArray(index.entries) || !Array.isArray(index.dates) || !index.records) throw new Error('This public archive version is unavailable.');
      if (request !== recoveryRequest) return;
      status.textContent = 'Available signal dates: ' + index.dates.join(', ') + '. Public window: ' + index.days + ' calendar days through ' + index.as_of + '. Local saves do not expire.';
      const cutoff = new Date(nowAt()); cutoff.setUTCDate(cutoff.getUTCDate() - index.days);
      const hits = index.entries.filter(e => e.ticker === ticker && index.records[e.source] && index.records[e.source].session >= cutoff.toISOString().slice(0, 10));
      if (!hits.length) { host.appendChild(el('p', { text: 'No retained published original found for ' + ticker + '. It may be unavailable or outside the public window; no recommendation was reconstructed.' })); return; }
      hits.forEach(entry => {
        const source = index.records[entry.source];
        const card = el('article', { 'class': 'ss-history__result', 'data-history-source': entry.source });
        card.appendChild(el('h3', { text: ticker + ' · ' + source.session + ' · ' + entry.kind }));
        card.appendChild(el('p', { 'class': 'sc-hint', text: 'Published grade: ' + (entry.grade || 'not graded') + (entry.scan ? ' · scan ' + entry.scan : '') + ' · ' + (entry.chart ? 'original chart available' : 'Original chart unavailable in this archived record') }));
        card.appendChild(el('p', { 'class': 'sc-hint ss-history__source', text: 'Published ' + source.published_at + ' · source ' + entry.source }));
        const inspect = el('button', { type: 'button', 'class': 'sc-btn sc-btn--secondary sc-btn--sm', text: 'Inspect original', 'data-history-inspect': entry.source });
        inspect.addEventListener('click', async () => {
          inspect.disabled = true;
          try {
            const [context, evidence] = await Promise.all([publicJSON(entry.source + '/record.json', source.context_sha256), publicJSON(entry.path, entry.sha256)]);
            if (request !== recoveryRequest) return;
            if (evidence.source !== entry.source || evidence.row.ticker !== ticker || evidence.kind !== entry.kind || context.run.session !== source.session || context.app.rules_version !== source.rules_version) throw new Error('Archive identity does not match the selected original.');
            const record = Object.assign({}, context, { bursts: evidence.kind === 'burst' ? [evidence.row] : [], watchlist: { top: evidence.kind === 'anticipation' && !evidence.quiet ? [evidence.row] : [], also_quiet: evidence.kind === 'anticipation' && evidence.quiet ? [evidence.row] : [] } });
            const c = buildModel(record).byId[(entry.kind === 'burst' ? 'bursts:' : 'setting-up:') + ticker];
            c.signalSession = source.session;
            const setup = followSetupOf(c, record);
            setup.provenance = source;
            if (setup.evidence) setup.evidence.recovered = true;
            const previous = SCStock.follow.find(SCStock.follow.identity(setup));
            if (previous && ((previous.provenance || {}).record_id !== source.record_id) && ((previous.provenance || {}).published_at !== source.published_at)) setup.revision_id = source.record_id;
            const preview = el('div', { 'class': 'ss-history__preview' });
            originalStatus('Original status: ', c, 'Signal close ' + usd(c.row.close) + ' on ' + source.session + '. Historical research only.').forEach((n) => preview.appendChild(n));
            preview.appendChild(el('p', { text: setup.snapshot.summary }));
            if (setup.snapshot.reader_reason) preview.appendChild(originalReader(setup.snapshot.reader_reason));
            if (recoveryPanel) recoveryPanel.dispose();
            if (c.series.length) { recoveryPanel = chartPanel(c, { idPrefix: 'recovery', height: 280 }); preview.appendChild(recoveryPanel.node); }
            else preview.appendChild(el('p', { text: 'Original chart unavailable in this archived record. No later chart is substituted.' }));
            const save = el('button', { type: 'button', 'class': 'sc-btn sc-btn--secondary', text: 'Save this original', 'data-history-save': ticker });
            save.addEventListener('click', async () => {
              const result = await SCStock.follow.commit('add', setup);
              if (!result.ok) { status.textContent = result.error; return; }
              await recordObservations(); afterFollowChange();
              if (result.evidenceDropped) status.textContent = 'Setup saved, but chart evidence did not fit; the chart was not saved.';
              navigate(savedHash(result.item.id));
            });
            preview.appendChild(save); card.querySelector('.ss-history__preview')?.remove(); card.appendChild(preview); save.focus();
          } catch (error) { status.textContent = error.message; } finally { inspect.disabled = false; }
        });
        card.appendChild(inspect); host.appendChild(card);
      });
    } catch (error) { status.textContent = error.message; }
  }
  if ($('history-search')) $('history-search').addEventListener('submit', findEarlier);

  function followBlock(c) {
    const setup = setupForSave(c), id = SCStock.follow.identity(setup), st0 = SCStock.follow.status();
    const item = SCStock.follow.find(id);
    const box = el('div', { 'class': 'sc-actionbar__more ss-follow', 'data-follow': item ? 'following' : 'not-following', 'data-follow-id': id });
    // The block this closure drew can be replaced under a commit it is still
    // waiting on: another tab's write reaches this one through the storage
    // event, whose listener redraws the detail block before the grant comes.
    // A redraw or a warning then lands on the block that IS in the document for
    // this setup; a block the reader has moved on from is left as it is.
    const live = () => (box.isConnected ? box : d.querySelector('#detail .ss-follow[data-follow-id="' + id + '"]'));
    const redraw = () => { const next = followBlock(c), cur = live(); if (cur && cur.parentNode) cur.parentNode.replaceChild(next, cur); return next; };
    const warn = (msg) => { const cur = live() || box; cur.querySelectorAll('.ss-follow__warn').forEach((x) => x.remove()); cur.appendChild(el('p', { 'class': 'ss-follow__warn', role: 'alert', text: msg })); recoveryDownload(cur); };
    if (!st0.available) {
      box.appendChild(chip('not saved', 'neutral'));
      warn(st0.error || 'Storage is blocked in this browser; nothing can be followed here.');
      return box;
    }
    const selection = planSelectionControl(setup, item, false);
    if (selection) box.appendChild(selection);
    if (!item) {
      const btn = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'button', text: 'Save setup', 'data-follow-action': 'add' });
      btn.addEventListener('click', async () => {
        const res = await SCStock.follow.commit('add', setup);
        if (!res.ok) { warn(res.error); return; }
        const next = redraw(); afterFollowChange();
        if (res.evidenceDropped) { next.appendChild(el('p', { role: 'alert', text: 'Setup saved, but chart evidence did not fit. Original chart was not saved.' })); }
        const focus = next.querySelector('a,button'); if (focus) focus.focus();
      });
      box.appendChild(btn);
      box.appendChild(el('p', { 'class': 'ss-follow__hint', text: setup.suggested_shares ? plural(setup.suggested_shares, 'share') + ' suggested by the plan · saved in this browser only' : (c.status === 'ticket' ? 'for observation, no size suggested' : 'for observation, ' + statusWords(c.status)[0] + ' · saved in this browser only') }));
      return box;
    }
    box.appendChild(chip('saved', 'good'));
    if (item.evidence_dropped) box.appendChild(el('p', { role: 'alert', text: 'Setup saved without chart evidence: browser storage was full.' }));
    const size = isNum(item.reference_shares) ? 'your reference size ' + plural(item.reference_shares, 'share') + (isNum(item.suggested_shares) ? ' (plan suggested ' + item.suggested_shares + ')' : '') : (isNum(item.suggested_shares) ? plural(item.suggested_shares, 'share') + ' suggested by the plan' : 'for observation, no size');
    box.appendChild(el('p', { 'class': 'ss-follow__hint', text: size + ' · saved in this browser, not a broker fill' }));
    const edit = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', type: 'button', text: 'Edit size', 'data-follow-action': 'edit' });
    const undo = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', type: 'button', text: 'Remove', 'data-follow-action': 'remove' });
    const link = el('a', { 'class': 'sc-link--quiet', href: '#following', text: 'Open My setups' });
    edit.addEventListener('click', () => {
      const form = el('form', { 'class': 'ss-follow__form', novalidate: '' });
      const input = el('input', { 'class': 'sc-input', type: 'number', min: '1', max: String(SCStock.follow.SHARES_MAX), step: '1', inputmode: 'numeric', value: String(isNum(item.reference_shares) ? item.reference_shares : (item.suggested_shares || 1)), 'aria-label': 'Your reference size in whole shares' });
      const save = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'submit', text: 'Save size' });
      const cancel = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', type: 'button', text: 'Cancel' });
      const clearBtn = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', type: 'button', text: 'Use the suggested size', hidden: isNum(item.reference_shares) ? null : '' });
      form.appendChild(input); form.appendChild(save); form.appendChild(clearBtn); form.appendChild(cancel);
      form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const n = input.value.trim() === '' ? NaN : Number(input.value);
        const res = await SCStock.follow.commit('setShares', id, Number.isInteger(n) ? n : NaN);
        if (!res.ok) { warn(res.error); return; }
        redraw(); afterFollowChange();
      });
      clearBtn.addEventListener('click', async () => { const res = await SCStock.follow.commit('setShares', id, null); if (!res.ok) { warn(res.error); return; } redraw(); afterFollowChange(); });
      cancel.addEventListener('click', () => { redraw(); });
      edit.replaceWith(form); input.focus();
    });
    undo.addEventListener('click', async () => { const res = await SCStock.follow.commit('remove', id); if (!res.ok) { warn(res.error); return; } redraw(); afterFollowChange(); });
    box.appendChild(edit); box.appendChild(undo); box.appendChild(link);
    const open = el('button', { type: 'button', 'class': 'sc-btn sc-btn--secondary sc-btn--sm', text: 'Open saved setup' });
    open.addEventListener('click', () => { closeCompare(); navigate(savedHash(id)); }); box.appendChild(open);
    return box;
  }
  // Date spacing remains honest even for old saved records with no calendar.
  function calendarDaysBetween(from, to) {
    const a = parseISO(from), b = parseISO(to);
    return a && b && b >= a ? Math.round((b - a) / 86400000) : 0;
  }
  const TRAIL_W = 240, TRAIL_H = 46;
  // The observed closes as dots at their own dates, with the signal close as
  // the baseline. Dots are NEVER joined: a line between two observations would
  // claim the sessions between them, which this page has not seen. One
  // observation draws one dot and says its value.
  function observedTrail(item, o) {
    const obs = item.observations || [];
    if (!obs.length || !isNum(o.base)) return null;
    const first = o.baseDate, last = obs[obs.length - 1].date;
    const span = Math.max(1, calendarDaysBetween(first, last));
    const values = [o.base].concat(obs.map((x) => x.c));
    let lo = Math.min.apply(null, values), hi = Math.max.apply(null, values);
    const pad = (hi - lo) * 0.18 || Math.max(0.01, hi * 0.01);
    lo -= pad; hi += pad;
    const x = (date) => 10 + calendarDaysBetween(first, date) / span * (TRAIL_W - 20);
    const y = (v) => Math.round((TRAIL_H - 9 - (v - lo) / (hi - lo) * (TRAIL_H - 18)) * 10) / 10;
    const kids = [
      svg('line', { 'class': 'ss-trail__base', x1: 2, x2: TRAIL_W - 2, y1: y(o.base), y2: y(o.base) }),
      svg('circle', { 'class': 'ss-trail__signal', cx: x(first), cy: y(o.base), r: 3 })
    ];
    obs.forEach((p) => {
      const dir = p.c > o.base ? 'up' : p.c < o.base ? 'down' : 'flat';
      kids.push(svg('circle', { 'class': 'ss-trail__dot', 'data-dir': dir, 'data-date': p.date, cx: x(p.date), cy: y(p.c), r: 3.2 }));
    });
    // the spoken label carries the prices, because a screen reader cannot see
    // the dots; the caption explains the drawing, and never repeats the number
    // printed directly above it
    const spoken = obs.length === 1
      ? 'One observed close, ' + usd(obs[0].c) + ' on ' + dateWords(obs[0].date) + ', against the ' + usd(o.base) + ' signal close.'
      : plural(obs.length, 'observed close') + ' from ' + usd(obs[0].c) + ' on ' + dateWords(obs[0].date) + ' to ' + usd(obs[obs.length - 1].c) + ' on ' + dateWords(last) + ', against the ' + usd(o.base) + ' signal close.';
    const caption = obs.length === 1
      ? 'One observed close against the ' + usd(o.base) + ' signal close (dashed).'
      : plural(obs.length, 'observed close') + ', ' + dateShort(obs[0].date) + ' to ' + dateShort(last) + ', against the ' + usd(o.base) + ' signal close (dashed). Calendar-date spacing; dates with no observation are left empty and the dots are not joined.';
    return el('figure', { 'class': 'ss-trail', 'data-points': String(obs.length) }, [
      svg('svg', { viewBox: '0 0 ' + TRAIL_W + ' ' + TRAIL_H, 'class': 'ss-trail__svg', role: 'img', 'aria-label': spoken, focusable: 'false' }, kids),
      el('figcaption', { 'class': 'sc-hint', text: caption })
    ]);
  }
  function followedCard(item) {
    const snap = item.snapshot || {}, lv = snap.levels || {}, o = observationState(item);
    const card = el('article', { 'class': 'ss-followed', 'data-follow-id': item.id, 'data-ticker': item.ticker,
      'data-observed': o.latest ? o.stand : 'none' });
    const open = el('button', { 'class': 'ss-followed__ticker sc-case', type: 'button', text: item.ticker, 'data-open-followed': item.id });
    open.addEventListener('click', () => { state.gesture = true; navigate(savedHash(item.id)); });
    // what was followed, and when its signal was
    card.appendChild(el('div', { 'class': 'ss-followed__row' }, [open,
      el('span', { 'class': 'ss-followed__meta', text: (item.kind === 'anticipation' ? 'setting up' : 'burst') + ' · signal ' + dateWords(item.session) }),
      el('div', { 'class': 'ss-followed__chips' }, [snap.grade ? chip('original ' + snap.grade, 'brand') : null, chip(archivedWords(item), snap.status === 'ticket' ? 'good' : 'neutral', true), item.demo ? chip('demo', 'warn') : null])]));
    // group one: the original, frozen
    const at = el('div', { 'class': 'ss-followed__group', 'data-group': 'signal' }, [el('span', { 'class': 'sc-eyebrow', text: 'at the signal' })]);
    const levels = [];
    if (isNum(snap.close)) levels.push('close ' + usd(snap.close));
    if (isNum(lv.trigger)) levels.push('trigger ' + usd(lv.trigger));
    if (isNum(lv.limit)) levels.push('limit ' + usd(lv.limit));
    // four prices, four rules: the limit is the executable one and the day-2
    // line is the outer extension threshold, so a card that saved both says both
    if (isNum(lv.day2_spent_above) && lv.day2_spent_above !== lv.limit) levels.push('too extended over ' + usd(lv.day2_spent_above));
    if (isNum(lv.stop)) levels.push('stop ' + usd(lv.stop));
    at.appendChild(el('p', { 'class': 'ss-followed__levels', text: levels.length ? levels.join(' · ') : 'no plan levels were recorded' }));
    at.appendChild(el('p', { 'class': 'ss-followed__size', text: isNum(item.reference_shares)
      ? 'your reference size ' + plural(item.reference_shares, 'share') + (isNum(item.suggested_shares) ? ' · plan suggested ' + item.suggested_shares : '')
      : (isNum(item.suggested_shares) ? plural(item.suggested_shares, 'share') + ' suggested by the plan' : 'observation only, no size') }));
    const annotation = item.annotation || {};
    if (annotation.taken) at.appendChild(el('p', { 'class': 'sc-hint', text: 'Legacy note: I took this setup (not execution evidence)' }));
    if (annotation.reference_amount) at.appendChild(el('p', { 'class': 'sc-hint', text: 'Reference amount: USD ' + amountText(annotation.reference_amount) }));
    card.appendChild(at);
    const selected = planSelectionSummary(item); if (selected) card.appendChild(selected);
    // group two: what has been seen since
    const since = el('div', { 'class': 'ss-followed__group', 'data-group': 'since' }, [el('span', { 'class': 'sc-eyebrow', text: 'since the signal' })]);
    if (o.latest) {
      since.appendChild(el('p', { 'class': 'ss-followed__latest' }, [
        el('strong', { text: usd(o.latest.c) }),
        el('span', { 'class': 'ss-followed__when', text: dateWords(o.latest.date) }),
        isNum(o.change) ? el('span', { 'class': 'ss-followed__move', 'data-dir': o.change > 0 ? 'up' : o.change < 0 ? 'down' : 'flat', text: pct(o.change) }) : null,
        chip(STAND_WORDS[o.stand][0], STAND_WORDS[o.stand][1]),
        o.latest.revised ? chip('revised', 'warn') : null
      ]));
      const trail = observedTrail(item, o);
      if (trail) since.appendChild(trail);
    } else {
      since.appendChild(el('p', { 'class': 'ss-followed__latest ss-followed__latest--none', text: 'No later close has been observed.' }));
    }
    // one line, not three paragraphs: the whole of it is said in the saved detail
    if (o.brief) since.appendChild(el('p', { 'class': 'sc-hint ss-followed__caveat', title: [o.limitation, o.coverage].filter(Boolean).join(' '), text: o.brief }));
    card.appendChild(since);
    if (text(snap.summary)) card.appendChild(el('p', { 'class': 'ss-followed__note' }, [el('span', { 'class': 'ss-followed__note-label', text: 'the record says' }), ' “' + snap.summary + '”']));
    const actions = el('div', { 'class': 'ss-followed__actions' });
    const openBtn = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'button', text: 'Open saved setup', 'data-open-saved': item.id });
    openBtn.addEventListener('click', () => open.click());
    const remove = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', type: 'button', text: 'Remove' });
    remove.addEventListener('click', async () => { const res = await SCStock.follow.commit('remove', item.id); if (!res.ok) { setFollowStatus(res.error); return; } if (state.view === 'explore') renderDetailFollow(); afterFollowChange(); });
    actions.appendChild(openBtn); actions.appendChild(remove);
    card.appendChild(actions);
    return card;
  }
  function recoveryDownload(host) {
    if (!SCStock.follow.pending() || host.querySelector('[data-storage-recovery]')) return;
    const button = el('button', { type: 'button', 'class': 'sc-btn sc-btn--secondary sc-btn--sm', 'data-storage-recovery': '', text: 'Download recovery copy' });
    button.addEventListener('click', () => {
      const pending = SCStock.follow.pending();
      const url = URL.createObjectURL(new Blob([JSON.stringify(pending, null, 2)], { type: 'application/json' }));
      const link = el('a', { href: url, download: 'spicystock-local-recovery.json' }); link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
    host.appendChild(button);
  }
  function setFollowStatus(msg) { const p = $('following-status'); if (!p) return; p.textContent = msg || ''; p.hidden = !msg; }
  function renderFollowing() {
    const list = $('following-list'), count = $('following-count');
    if (!list) return;
    clear(list);
    list.appendChild(researchControl());
    recoveryDownload($('following'));
    const st0 = SCStock.follow.status(), items = SCStock.follow.list();
    if (count) count.textContent = items.length ? plural(items.length, 'setup') + ' · saved in this browser' : 'saved in this browser';
    // a migration is reported for as long as the page is open, because the
    // store it happened to no longer says it did
    const mig = st0.migration && st0.migration.ok ? st0.migration.note : (st0.migration && st0.migration.error) || '';
    // EVERY problem the store reported, not the first: an entry set aside, an
    // observation dropped and an upgrade are three different things to have
    // been told about, and a list read twice must not lose any of them
    const notes = (st0.notes || []).filter((n) => n && n !== mig);
    const rest = notes.length ? notes : [st0.error && st0.error !== mig ? st0.error : ''];
    setFollowStatus([mig, st0.aside && rest.indexOf(st0.aside) < 0 ? st0.aside : ''].concat(rest).filter(Boolean).join(' '));
    if (!items.length) { list.appendChild(el('div', { 'class': 'ss-following__empty', text: st0.available ? 'No saved setups yet. Save a setup from Latest scan, or find an earlier published signal above. No amount or purchase information is needed.' : 'Nothing can be followed in this browser.' })); return; }
    items.slice().reverse().forEach((it) => list.appendChild(followedCard(it)));
  }
  // One refresh after any change to the shelf: the shelf itself, the jump
  // link, the lens counts (Following is a lens) and, when that lens is the one
  // in force, the list and the selection, since a stock just unfollowed leaves it.
  function afterFollowChange() {
    invalidateFollow();
    renderFollowing(); followJump();
    if (!model || state.view !== 'explore') return;
    state.picksKey = null;
    if (lensOf(state.stage) === 'following') applyRoute(parseHash(w.location.hash));
    else renderPicks();
  }
  // another tab followed, unfollowed or resized something: this one re-reads
  // the store rather than writing its own idea of the list over it
  SCStock.follow.onChange(() => { if (current) { invalidateFollow(); renderFollowing(); followJump(); if (savedOpen) openSaved(savedOpen, false); renderDetailFollow(); if (model && state.view === 'explore') { state.picksKey = null; renderPicks(); } } });
  // the chosen stock's follow block, redrawn after a change made from the shelf
  function renderDetailFollow() {
    const box = d.querySelector('#detail .ss-follow'), c = model && model.byId[state.selected[state.stage]];
    if (box && c) box.parentNode.replaceChild(followBlock(c), box);
  }

  // ------------------------------------------------- the saved setup's own detail
  // Keyed by the saved identity -- kind, ticker, signal session, rules -- and
  // never by tonight's stage and ticker, because the symbol may be in another
  // stage tonight, under a newer signal, or in no list at all. What it shows
  // is the record of the night it was saved: a ticket there is a ticket THERE,
  // and the only way to an order that could be placed is the current record's
  // own card, behind the freshness, regime and eligibility guards that offer it.
  let savedOpen = null, savedPanel = null, savedReturn = null;
  function savedCandidate(item) {
    const snap = item.snapshot || {}, lv = snap.levels || {}, ev = item.evidence;
    if (!ev || !(ev.series || []).length) return null;
    const plan = { stop: lv.stop, stop_basis: lv.stop_basis, entry_ref: lv.trigger, entry_low: lv.entry_low, entry_high: lv.limit,
      day2_spent_above: lv.day2_spent_above, planned_entry: null,
      targets: { low: lv.target_low, high: lv.target_high, low_pct: lv.target_low_pct, high_pct: lv.target_high_pct } };
    const anchors = ev.anchors || [], base = anchors.find((a) => a.key === 'base'), box = anchors.find((a) => a.key === 'box');
    const row = { ticker: item.ticker, close: snap.close, summary: snap.summary, plan: plan, chart: null,
      quality: { base: base ? { start: base.from, end: base.to, low: base.low, high: base.high, breakdown_dates: [] } : {}, checks: [], vetoes: [] },
      box: box ? { start: box.from, end: box.to, low: box.low, high: box.high } : {} };
    return { id: 'saved:' + item.id, stage: item.stage === 'setting-up' ? 'setting-up' : 'bursts', ticker: item.ticker, name: text(snap.name),
      grade: snap.grade || null, score: isNum(snap.score) ? snap.score : null, status: snap.status, reason: text(snap.withheld_reason),
      plan: plan, row: row, quiet: false, flags: [], series: ev.series, signalSession: item.session,
      barsNote: (ev.recovered
        ? 'The daily bars this browser recovered from the ' + dateWords(item.session) + ' record — the same signal this setup was saved from, matched on symbol, session and rules identity'
        : 'The daily bars this browser saved from the ' + dateWords(item.session) + ' record') + ', up to the signal session',
      evidence: anchors.map((a) => ({ key: a.key, label: text(a.label) || ANCHOR_WORDS[a.key] || a.key, from: a.from, to: a.to, low: a.low, high: a.high,
        lede: text(a.lede), measured: text(a.measured), rows: [] })) };
  }
  function savedFacts(item) {
    const snap = item.snapshot || {}, lv = snap.levels || {}, rows = [];
    const put = (k, v) => { if (v) rows.push([k, v]); };
    put('stage', (item.kind === 'anticipation' ? 'setting up' : 'burst') + ' · ' + dateWords(item.session));
    put('published', (item.provenance || {}).published_at || 'publication time not retained in this older save');
    put('source record', (item.provenance || {}).record_id || ((item.provenance || {}).run_id ? 'workflow run ' + item.provenance.run_id : 'source identifier not retained in this older save'));
    put('scan', snap.scan);
    put('grade', snap.grade ? snap.grade + (isNum(snap.score) ? ' · ' + snap.score.toFixed(1) : '') + ' in that record' : 'no grade was archived');
    put('signal close', isNum(snap.close) ? usd(snap.close) + ' on ' + dateWords(text(snap.close_date) || item.session) : '');
    put('trigger', isNum(lv.trigger) ? usd(lv.trigger) : '');
    put('limit', isNum(lv.limit) ? usd(lv.limit) : '');
    put('too extended over', isNum(lv.day2_spent_above) && lv.day2_spent_above !== lv.limit ? usd(lv.day2_spent_above) : '');
    put('stop', isNum(lv.stop) ? usd(lv.stop) + (STOP_BASIS[lv.stop_basis] ? ' · ' + STOP_BASIS[lv.stop_basis] : '') : '');
    put('aim', isNum(lv.target_low) && isNum(lv.target_high)
      ? [estimate(usd(lv.target_low) + '–' + usd(lv.target_high)), ' · estimated from the indicative entry']
      : '');
    put('size', isNum(item.reference_shares)
      ? 'your reference size ' + plural(item.reference_shares, 'share') + (isNum(item.suggested_shares) ? ' · the plan suggested ' + item.suggested_shares : '')
      : (isNum(item.suggested_shares) ? plural(item.suggested_shares, 'share') + ' suggested by that plan' : 'observation only, no size'));
    put('saved', text(item.saved_at) ? dateWords(item.saved_at.slice(0, 10)) + ' in this browser' : 'in this browser');
    return rows;
  }
  function savedSignalSection(item) {
    const snap = item.snapshot || {}, box = el('section', { 'class': 'ss-saved__section', 'data-saved': 'signal' });
    box.appendChild(el('h3', { 'class': 'sc-eyebrow', text: 'at the signal' }));
    box.appendChild(el('p', { 'class': 'ss-saved__lede', text: 'The ' + dateWords(item.session) + ' record as it stood, saved in this browser and never rewritten by a later one.' }));
    const c = savedCandidate(item);
    if (c) {
      savedPanel = chartPanel(c, { idPrefix: 'saved', height: narrow() ? 280 : 340 });
      box.appendChild(savedPanel.node);
    } else {
      box.appendChild(el('div', { 'class': 'ss-chart-empty', 'data-chart': 'unsaved' }, [
        el('strong', { text: item.evidence_dropped ? 'Original chart was not saved because browser storage was full. ' : item.provenance && item.provenance.record_id ? 'Original chart unavailable in this archived record. ' : 'Original chart was not saved. ' }),
        'This setup was kept before this page saved chart evidence, or the record carried no daily bars for ' + item.ticker + ' that night. The levels and the reasons below are the ones saved with it; no chart is reconstructed from a later record, because a later record is a different signal.'
      ]));
    }
    const dl = el('dl', { 'class': 'ss-saved__facts' });
    savedFacts(item).forEach((r) => dl.appendChild(el('div', null, [el('dt', { text: r[0] }),
      typeof r[1] === 'string' ? el('dd', { text: r[1] }) : el('dd', null, r[1])])));
    box.appendChild(dl);
    if (snap.reader_reason) box.appendChild(originalReader(snap.reader_reason));
    if (text(snap.summary)) box.appendChild(el('p', { 'class': 'ss-saved__quote' }, [el('span', { 'class': 'sc-eyebrow', text: 'the record said' }), ' “' + snap.summary + '”']));
    if (text(snap.withheld_reason)) box.appendChild(el('p', { 'class': 'ss-saved__quote', 'data-saved-reason': '' }, [el('span', { 'class': 'sc-eyebrow', text: 'no ticket, because' }), ' ' + cap(sentence(snap.withheld_reason))]));
    const lim = (snap.limitations || []).slice();
    if (lim.length) {
      box.appendChild(el('p', { 'class': 'sc-eyebrow', text: 'what that record could not show' }));
      box.appendChild(el('ul', { 'class': 'ss-saved__limits' }, lim.map((x) => el('li', { text: cap(x) }))));
    }
    if (text(snap.instruction) || text(snap.order_line)) {
      box.appendChild(el('div', { 'class': 'ss-saved__archived', 'data-archived-order': '' }, [
        el('span', { 'class': 'sc-eyebrow', text: 'the instruction in that record' }),
        el('p', { 'class': 'ss-saved__order', text: '“' + (text(snap.instruction) || text(snap.order_line)) + '”' }),
        el('p', { 'class': 'sc-hint', text: 'Recorded for ' + dateWords(item.session) + ' and shown as history. It is not an instruction for today, and no order can be placed from it here.' }),
        snap.status === 'ticket' ? partFillNote() : null,
        snap.status === 'ticket' && item.kind === 'burst' ? buyStopNote() : null
      ]));
    }
    return box;
  }
  function savedSinceSection(item) {
    const o = observationState(item), box = el('section', { 'class': 'ss-saved__section', 'data-saved': 'since' });
    box.appendChild(el('h3', { 'class': 'sc-eyebrow', text: 'since the signal' }));
    box.appendChild(researchControl());
    if (o.latest) {
      box.appendChild(el('p', { 'class': 'ss-saved__latest' }, [
        el('strong', { text: usd(o.latest.c) }), el('span', { 'class': 'ss-followed__when', text: dateWords(o.latest.date) }),
        isNum(o.change) ? el('span', { 'class': 'ss-followed__move', 'data-dir': o.change > 0 ? 'up' : o.change < 0 ? 'down' : 'flat', text: pct(o.change) + ' from the signal close' }) : null,
        chip(STAND_WORDS[o.stand][0], STAND_WORDS[o.stand][1])
      ]));
      const trail = observedTrail(item, o);
      if (trail) box.appendChild(trail);
    } else box.appendChild(el('p', { 'class': 'ss-saved__latest ss-saved__latest--none', text: 'No later close has been observed for ' + item.ticker + '.' }));
    if (o.limitation) box.appendChild(el('p', { 'class': 'sc-hint ss-saved__limit', text: o.limitation }));
    const horizon = (current.observations || {}).days || 21;
    const daysSince = (parseISO(text((current.run || {}).session)) - parseISO(item.session)) / 86400000;
    const coverage = !SCStock.reader.mergeAllowed() ? '' : daysSince > horizon ? 'The public observation window has ended. Your saved setup and last actual observation remain here.' : !recordBarsFor(item.ticker).length ? 'Not observed in the loaded record. This does not establish a delisting.' : '';
    if (coverage) box.appendChild(el('p', { 'class': 'sc-hint', text: coverage }));
    if (o.coverage) box.appendChild(el('p', { 'class': 'sc-hint ss-saved__limit', text: o.coverage }));
    if (o.count) {
      const head = ['session', 'close', 'against the signal', 'where it came from'];
      const rows = (item.observations || []).slice().reverse().map((ob) => [
        dateWords(ob.date) + (ob.revised ? ' · revised' : ''), usd(ob.c),
        o.basis === 'adjusted' || !isNum(o.base) ? 'not comparable' : pct((ob.c / o.base - 1) * 100),
        text(ob.source) + (text(ob.from_session) ? ' · ' + dateShort(ob.from_session) + ' record' : '')
      ]);
      box.appendChild(el('div', { 'class': 'sc-table-scroll ss-saved__obs' }, [
        el('table', { 'class': 'sc-table' }, [
          el('thead', null, [el('tr', null, head.map((h) => el('th', { text: h })))]),
          el('tbody', null, rows.map((r, i) => el('tr', { 'data-obs-row': String(i) }, r.map((v) => el('td', { text: v })))))
        ])
      ]));
      const revised = (item.observations || []).filter((ob) => ob.revised);
      if (revised.length) box.appendChild(el('p', { 'class': 'sc-hint', text: revised.length === 1
        ? 'One session was re-published with a different close and is marked revised: the same trading day read again on later bars, not a second day.'
        : revised.length + ' sessions were re-published with different closes and are marked revised: the same trading days read again on later bars, not further days.' }));
      box.appendChild(el('p', { 'class': 'sc-hint', text: 'At most ' + SCStock.follow.OBSERVATION_MAX + ' observed sessions are kept per setup, which is a limit on this list and not on how long a setup is held. Sessions no record here carried are simply missing; no price is filled in for them.' }));
    }
    const upd = modelUpdateOf(item);
    if (upd.plan && upd.matched) {
      const p = upd.plan;
      box.appendChild(el('div', { 'class': 'ss-saved__model', 'data-model-update': 'matched' }, [
        el('span', { 'class': 'sc-eyebrow', text: 'the model plan for this signal' }),
        el('p', null, [d.createTextNode('Day ' + plain(p.day) + ' · '), chip(PLAN_STATUS[p.status] ? PLAN_STATUS[p.status][0] : words(p.status), PLAN_STATUS[p.status] ? PLAN_STATUS[p.status][1] : 'neutral'),
          d.createTextNode(isNum(p.current_stop) ? ' · stop now ' + usd(p.current_stop) : '')]),
        text(p.instruction) ? el('p', { 'class': 'ss-saved__quote', text: '“' + p.instruction + '”' }) : null,
        el('p', { 'class': 'sc-hint', text: upd.exact ? 'The public model outcome matches the frozen evidence and plan identities. It is not your position or execution.' : 'Legacy model association by ticker, signal session and kind only; exact plan identity was not recorded. It is not your position or execution.' })
      ]));
    } else if (upd.why) {
      box.appendChild(el('div', { 'class': 'ss-saved__model', 'data-model-update': 'apart' }, [
        el('span', { 'class': 'sc-eyebrow', text: SCStock.follow.selectedPlan(item) ? 'model outcome coverage' : 'a model plan, but not this signal’s' }),
        el('p', { 'class': 'sc-hint', text: upd.why })
      ]));
    }
    return box;
  }
  function buildSaved(dlg, item, id) {
    disposeSaved();
    clear(dlg);
    // the identity on the sheet itself: a reader (and a check) can see WHICH
    // saved setup is open, which is the whole point of a sheet keyed by one
    const wrap = el('div', { 'class': 'ss-saved__wrap', 'data-saved-id': id });
    const close = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', type: 'button', id: 'saved-close', text: 'Close' });
    close.addEventListener('click', () => closeSaved());
    if (!item) {
      wrap.appendChild(el('header', { 'class': 'ss-saved__head' }, [
        el('div', null, [el('div', { 'class': 'sc-eyebrow', text: 'saved setup' }), el('h2', { id: 'saved-h2', text: 'Not saved in this browser' })]), close]));
      wrap.appendChild(el('p', { 'class': 'ss-saved__lede', 'data-saved-missing': '', text: 'This link names a setup saved in a browser, and this browser does not hold it. A followed setup lives in local storage and travels nowhere: not to the record, not to the repository, not to another device. Nothing is missing from the record — there is simply no local copy here.' }));
      wrap.appendChild(el('p', { 'class': 'sc-hint', text: 'The identity in the link is ' + id + '.' }));
      if (annotationDrafts.has(id)) wrap.appendChild(el('label', { text: 'Your unsaved reference amount (USD)' }, el('input', { 'class': 'sc-input', value: annotationDrafts.get(id), 'aria-label': 'Unsaved reference amount, available to copy' })));
      dlg.appendChild(wrap);
      return close;
    }
    const snap = item.snapshot || {};
    wrap.appendChild(el('header', { 'class': 'ss-saved__head' }, [
      el('div', null, [
        el('div', { 'class': 'sc-eyebrow', text: 'saved setup · ' + (item.kind === 'anticipation' ? 'setting up' : 'burst') + ' · signal ' + dateWords(item.session) }),
        el('h2', { id: 'saved-h2' }, [el('span', { 'class': 'sc-case', text: item.ticker }), text(snap.name) ? el('small', { 'class': 'ss-saved__name', text: snap.name }) : null])
      ]),
      el('div', { 'class': 'ss-saved__chips' }, [chip(archivedWords(item), snap.status === 'ticket' ? 'good' : 'neutral', true), item.demo ? chip('demo', 'warn') : null]),
      close]));
    wrap.appendChild(el('p', { 'class': 'ss-saved__note', text: cap((text(snap.status_words) || 'no ticket')) + ' in the ' + dateWords(item.session) + ' record — a fact about that record, not a ticket available now.' }));
    wrap.appendChild(el('p', { 'class': 'sc-hint', 'data-saved-input-basis': '', text: 'Original bars: ' + barBasis({ input_basis: snap.input_basis }) + '. Directory snapshot: ' + ((snap.universe || {}).fetched_at || 'not recorded') + '; historical membership is not established.' }));
    wrap.appendChild(el('p', { 'class': 'sc-hint', 'data-saved-timing': '', text: snap.calendar && snap.timing ? 'Original timing: ' + snap.timing.applicable_session + '; scheduled close ' + snap.timing.closes_at + '; ' + snap.calendar.exchange + ' / ' + snap.calendar.library + ' ' + snap.calendar.library_version + '. This saved evidence is not rewritten.' : 'Original exchange-calendar provenance is unknown; historical timing has not been recalculated.' }));
    const selection = planSelectionControl(item, item, true); if (selection) wrap.appendChild(selection);
    const selected = planSelectionSummary(item); if (selected) wrap.appendChild(selected);
    wrap.appendChild(annotationForm(item));
    wrap.appendChild(savedSignalSection(item));
    wrap.appendChild(savedSinceSection(item));
    const foot = el('div', { 'class': 'ss-saved__foot' });
    const cur = currentSetupFor(item);
    if (cur && cur.same) {
      const b = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'button', 'data-current-setup': cur.candidate.ticker, text: 'Open it in tonight’s record' });
      b.addEventListener('click', () => { pendingFocus = 'detail'; state.gesture = true; navigate(routeHash(cur.candidate.stage, cur.candidate.id)); });
      foot.appendChild(b);
      foot.appendChild(el('p', { 'class': 'sc-hint', text: 'This is the same signal tonight’s record carries, so the card there is this setup, live.' }));
    } else if (cur) {
      const b = el('button', { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', type: 'button', 'data-current-setup': cur.candidate.ticker, text: 'Current setup for ' + cur.candidate.ticker });
      b.addEventListener('click', () => { pendingFocus = 'detail'; state.gesture = true; navigate(routeHash(cur.candidate.stage, cur.candidate.id)); });
      foot.appendChild(b);
      foot.appendChild(el('p', { 'class': 'sc-hint', text: 'Tonight’s record carries a ' + (cur.movedStage ? STAGE_NAME[cur.candidate.stage].toLowerCase() + ' ' : '') + 'signal for ' + cur.candidate.ticker + ' from ' + dateWords(text((current.run || {}).session)) + '. It is a different signal with its own grade, its own levels and its own status; any ticket it carries is offered there, under tonight’s guards.' }));
    } else {
      foot.appendChild(el('p', { 'class': 'sc-hint', 'data-current-setup': 'none', text: model
        ? item.ticker + ' is on no list in tonight’s record, so there is no current setup to open. The saved one above is unaffected.'
        : 'No record is loaded, so there is no current setup to compare this with. The saved one above is unaffected: it lives in this browser.' }));
    }
    const remove = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', type: 'button', 'data-saved-remove': '', text: 'Remove from My setups' });
    remove.addEventListener('click', async () => {
      const res = await SCStock.follow.commit('remove', item.id);
      if (!res.ok) { foot.appendChild(el('p', { 'class': 'ss-follow__warn', role: 'alert', text: res.error })); return; }
      closeSaved(); if (state.view === 'explore') renderDetailFollow(); afterFollowChange();
    });
    foot.appendChild(remove);
    wrap.appendChild(foot);
    dlg.appendChild(wrap);
    return close;
  }
  function disposeSaved() { if (savedPanel) { savedPanel.dispose(); savedPanel = null; } }
  function openSaved(id, first) {
    const dlg = $('saved');
    if (!dlg) return;
    let item = null;
    try { item = SCStock.follow.find(id); } catch (e) { item = null; }
    // where the reader was: kept on the FIRST open, so re-reading the sheet
    // over a newer record does not overwrite it with the sheet's own route
    if (savedOpen !== id || !dlg.open) savedReturn = { focus: d.activeElement, scroll: w.pageYOffset || w.scrollY || 0, hash: first ? '' : lastHash };
    savedOpen = id;
    const active = d.activeElement, focused = active && dlg.contains(active) ? active.id : null;
    const selection = focused === 'setup-amount' ? [active.selectionStart, active.selectionEnd] : null;
    const close = buildSaved(dlg, item, id);
    if (focused && $(focused)) { $(focused).focus(); if (selection) $(focused).setSelectionRange(...selection); }
    if (!dlg.open) { if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', ''); close.focus(); }
    SCStock.reader.ensure();
  }
  function closeSaved() {
    const dlg = $('saved');
    if (!dlg) return;
    if (dlg.open && dlg.close) dlg.close('closed');
    else if (dlg.hasAttribute('open')) { dlg.removeAttribute('open'); afterSavedClose(); }
    else savedOpen = null;
  }
  // One teardown, whichever way the sheet was dismissed. Dismissed IN PLACE
  // (Close, Escape, the backdrop) the hash still names the sheet, so it is
  // taken back to the route the reader came from and their focus and scroll
  // with it; dismissed BY a route they asked for (tonight's card, another
  // saved setup) the new route owns both and nothing is restored over it.
  function afterSavedClose() {
    const dlg = $('saved'), b = savedReturn, wasOpen = savedOpen;
    savedOpen = null; savedReturn = null;
    disposeSaved();
    clear(dlg);
    if (!wasOpen || String(w.location.hash).indexOf('#/followed/') !== 0) return;
    const to = b && b.hash && b.hash.indexOf('#/followed/') !== 0 ? b.hash : '#/setups';
    if (w.location.hash !== to) w.location.hash = to;
    if (!b) return;
    if (b.focus && b.focus.isConnected && b.focus.focus) b.focus.focus({ preventScroll: true });
    w.scrollTo(0, b.scroll);
  }

  // An archived original's status sentence. A ticket's reason is its order
  // line, so the part-fill note follows it.
  function originalStatus(lead, c, tail) {
    const nodes = [el('p', { 'data-original-status': '', text: lead + statusWords(c.status)[0] + '. ' + c.reason + '. ' + tail })];
    if (c.status === 'ticket' && text(c.reason)) {
      nodes.push(partFillNote());
      if (c.stage === 'bursts') nodes.push(buyStopNote());
    }
    return nodes;
  }
  function entryInstruction(plan) {
    const s = ((plan || {}).exit_schedule || []).find((x) => x && (x.key === 'entry' || x.day === 1));
    return s && text(s.instruction) ? cap(sentence(s.instruction)) : '';
  }
  function firstText() { for (let i = 0; i < arguments.length; i++) { const v = arguments[i]; if (typeof v === 'string' && v.trim()) return v; if (Array.isArray(v) && v.length && typeof v[0] === 'string' && v[0].trim()) return v[0]; } return ''; }
  function readerAuthority() {
    return el('p', { 'class': 'sc-hint', text: 'Original chart-reader commentary is unverified. Recorded checklist criteria govern thresholds; only the published plan defines order terms.' });
  }
  function originalReader(reason) {
    return el('div', null, [readerAuthority(), el('p', { 'class': 'sc-hint', text: 'Original chart reader: ' + reason })]);
  }
  function readerRisk(cl) {
    return cl && cl.source === 'claude' && text(cl.key_risk) ? 'Unverified chart-reader commentary: ' + cl.key_risk : '';
  }
  // Flags are recorded screening warnings, never a substitute for an absent
  // stock-specific assessment. The publication does not carry each candidate's
  // directory row: explain the broad flag's scope without guessing its basis
  // from a ticker/name or borrowing a newer directory snapshot.
  function screeningWarnings(c, compact) {
    const warnings = [];
    if (c.flags.includes('biotech')) warnings.push(compact
      ? 'Broad healthcare flag; exact basis unavailable. It does not establish a biotechnology company or biotechnology-specific event risk.'
      : 'Broad healthcare screening warning. This flag can come from the Health Care sector or biotech, pharma or medicinal industry text; exact basis unavailable in this publication. It does not establish a biotechnology company classification or an assessed biotechnology-specific event risk.');
    if (c.flags.includes('foreign')) warnings.push(compact
      ? 'Domicile flag; exact basis unavailable. It does not establish a foreign domicile or stock-specific risk.'
      : 'Domicile screening warning. This flag can mean a non-US or unstated directory country; exact basis unavailable in this publication. It does not establish a foreign domicile or a stock-specific risk assessment.');
    return warnings;
  }
  function stockRisk(c) {
    const plan = c.plan || {}, reader = c.stage === 'bursts' ? readerRisk(c.row.claude) : '';
    const event = plan.event_risk;
    if (event && event.version === 1 && event.blocked === true && text(event.reason)) return 'Recorded corporate event: ' + sentence(event.reason);
    // no plan, so the run recorded no event evidence for this row: the page's
    // reading of the record's archived registry, in the registry's own words
    if (c.deal) return 'In this record’s event registry: ' + sentence(c.deal.reason);
    if (reader) return cap(sentence(reader));
    const risk = firstText(plan.stop_risk_reason, plan.hazards, plan.notes);
    return risk ? 'Plan-derived risk: ' + cap(sentence(risk))
      : 'Stock-specific risk unavailable: no accepted reader or plan risk was recorded for this publication.';
  }
  // A ticket's earnings warning as run.earnings wrote it (src/earnings_risk.py):
  // printed verbatim, an estimate from SEC results filings the page never
  // recomputes, a warning and never a refusal. A record from before the block,
  // or one whose row cannot be read, says the date was not checked, never clear.
  const EARNINGS_VERDICTS = ['reported_after_signal', 'estimate_inside', 'estimate_near', 'overdue', 'already_reported', 'estimate_outside', 'unknown'];
  function earningsOf(c) {
    const block = ((current || {}).run || {}).earnings;
    if (block === undefined) return { present: false, row: null };
    const rows = block && typeof block === 'object' && Array.isArray(block.rows) ? block.rows : [];
    const stage = c.stage === 'bursts' ? 'burst' : 'anticipation';
    const row = rows.find(r => r && typeof r === 'object' && r.stage === stage && r.ticker === c.ticker) || null;
    return { present: true, row: row && EARNINGS_VERDICTS.includes(row.verdict) && text(row.sentence) ? row : null };
  }
  function earningsLine(c) {
    if (c.status !== 'ticket') return '';
    const e = earningsOf(c);
    if (!e.present) return 'Earnings date not checked: this record predates the earnings warning. Check the company’s announcement before entry.';
    return e.row ? e.row.sentence : 'Earnings date not established: this record carries no readable earnings row for this ticket. Check the company’s announcement before entry.';
  }
  // The ticket's recent SEC current-report items, as run.earnings wrote them under
  // version 2 (src/earnings_risk.py items_of): printed verbatim under the earnings
  // sentence. A record from before the check says so; a row the page cannot read is
  // never read as no item. The page names no item of its own.
  function itemsLine(c) {
    if (c.status !== 'ticket') return '';
    const e = earningsOf(c);
    if (!e.present) return '';
    const block = ((current || {}).run || {}).earnings;
    if (e.row && e.row.items && typeof e.row.items === 'object' && text(e.row.items.sentence)) return e.row.items.sentence;
    if (block && typeof block === 'object' && block.version === 1) return 'Recent SEC current reports not checked: this record predates the check.';
    return 'Recent SEC current reports not established: this record carries no readable current-report row for this ticket.';
  }
  function riskSummary(c) {
    const plan = c.plan || {};
    return [stockRisk(c), earningsLine(c), itemsLine(c),
      !(c.stage === 'bursts' && readerRisk(c.row.claude)) && !firstText(plan.stop_risk_reason, plan.hazards, plan.notes)
        ? 'This does not mean no risk; inspect non-passing criteria and entry restrictions. Model prices omit slippage.' : '',
      c.series.length ? '' : (c.stage === 'bursts' && SCStock.sourceReference(c.row, current) ? 'Browser chart not loaded. Use Load recorded chart to inspect the retained source evidence.' : 'No bars are archived for this name, so there is no chart to read.')];
  }
  function discoveryReason(b) {
    const rec = b.discovery || {}, m = rec.measurements || {}, rules = rec.applicable_rules || {};
    if (rec.version !== 1 || !Array.isArray(rec.admitted_by)) return 'Discovery: ' + (b.scan ? words(b.scan) + ' scan' : 'route not recorded') + '. The detailed admission record is unavailable; the grade and ticket are separate.' + admissionWords(b);
    const facts = rec.admitted_by.map(key => {
      const r = rules[key] || {};
      if (key === 'dollar' && isNum(r.min_move) && isNum(r.min_volume_exclusive)) return 'Dollar discovery: close − open was ' + usd(m.dollar_move) + ' (recorded rule ≥ ' + usd(r.min_move) + '); volume ' + num(m.volume) + ' shares (rule > ' + num(r.min_volume_exclusive) + ').';
      if (key === 'burst' && isNum(r.min_ratio) && isNum(r.min_volume) && r.volume_above_prior === true) return '4% breakout discovery: close ' + usd(m.close) + ' vs prior close ' + usd(m.prev_close) + ' (recorded ratio ≥ ' + String(r.min_ratio) + '); volume ' + num(m.volume) + ' vs ' + num(m.prev_volume) + ' prior-session shares, with a ' + num(r.min_volume) + '-share minimum.';
      return 'Discovery route ' + key + ': recorded rule format is not recognised; inspect the original source.';
    });
    return facts.join(' ') + admissionWords(b);
  }
  function burstDecision(c) {
    const b = c.row, plan = c.plan || {}, q = b.quality || {}, cl = b.claude || {}, checks = q.checks || [];
    const passes = checks.filter((x) => checkVerdict(x) === 'pass').length, miss = checks.find((x) => x && checkVerdict(x) !== 'pass');
    const summary = sentence(firstSentence(text(b.summary).replace(/^[A-Z0-9.\-]+:\s*/, '')));
    const why = [discoveryReason(b), summary || 'No summary was recorded for this burst.',
      checks.length ? passes + ' of ' + checks.length + ' recorded criteria pass.' + (miss ? ' Inspect ' + (miss.label || words(miss.key) || 'the non-passing criterion') + ' below for its observed value, rule and local verdict.' : ' Each pass applies only to its own criterion.') : '',
      readerCoverage(b).detail];
    const entry = entryInstruction(plan);
    const need = c.status === 'ticket'
      ? [entry || (text(plan.order_line) ? sentence(plan.order_line) : 'The plan carries no entry instruction.')]
      : [c.plan ? noTicketLead(c) + ' The setup would need: ' + (entry || 'an entry the plan does not spell out.') : 'Wait for a new published plan. This record offers no entry: ' + sentence(c.reason)];
    const wait = c.plan
      ? [text(plan.pre_open_check) ? cap(sentence(plan.pre_open_check)) : '', isNum(plan.stop) ? 'Stop ' + stopWords(plan) + (plan.stop_basis !== 'max_stop' && isNum(plan.stop_pct) && isNum(plan.sizing_price) ? ' · ' + plain(plan.stop_pct) + '% under the ' + usd(plan.sizing_price) + ' limit' : '') + '.' : '']
      : [cap(sentence(c.reason))];
    const risk = riskSummary(c);
    return [['why', 'Why this stock?', why], ['need', 'What would need to happen?', need], ['wait', 'What invalidates it, or makes me wait?', wait], ['risk', 'Principal risk or limitation', risk]];
  }
  function coilDecision(c) {
    const r = c.row, plan = c.plan || {}, box = r.box || {}, wl = current.watchlist || {};
    const why = [(r.setups && r.setups.length ? r.setups.join(', ') + ': ' : '') + plain(r.quiet_days) + ' narrow-range days, ' + plain(r.range_pct) + '% range' + (isNum(box.sessions) ? ', a box of ' + plain(box.sessions) + ' sessions between ' + usd(box.low) + ' and ' + usd(box.high) : '') + (r.vol_dry ? ', volume dry' : '') + '.',
      c.quiet ? 'Also quiet: quiet inside momentum, on no list tonight.' : ''];
    const entry = entryInstruction(plan);
    const need = c.status === 'ticket'
      ? [entry || (text(plan.order_line) ? sentence(plan.order_line) : 'The plan carries no entry instruction.')]
      : [c.plan ? noTicketLead(c) + ' The setup would need: ' + (entry || sentence(wl.instruction) || 'an entry the plan does not spell out.') : (text(wl.instruction) ? sentence(wl.instruction) : 'The run wrote no plan for it.')];
    const wait = c.plan
      ? [text(plan.gap_rule) ? cap(sentence(plan.gap_rule)) : '', isNum(plan.stop) ? 'Stop ' + usd(plan.stop) + (text(plan.stop_basis) ? ' · ' + plan.stop_basis : '') + (isNum(plan.stop_pct) && isNum(plan.limit) ? ' · ' + plain(plan.stop_pct) + '% under the ' + usd(plan.limit) + ' limit' : '') + '.' : '']
      : [cap(sentence(c.reason))];
    const risk = riskSummary(c);
    return [['why', 'Why this stock?', why], ['need', 'What would need to happen?', need], ['wait', 'What invalidates it, or makes me wait?', wait], ['risk', 'Principal risk or limitation', risk]];
  }
  function decisionSummary(c) {
    const items = c.stage === 'bursts' ? burstDecision(c) : coilDecision(c);
    const section = el('section', { 'class': 'ss-decision', 'aria-label': 'Decision summary' }, items.map((it) =>
      el('div', { 'class': 'ss-decision__item', 'data-item': it[0] }, [el('h3', { 'class': 'sc-eyebrow', text: it[1] })].concat(it[2].filter(Boolean).map((p) => el('p', { text: p }))))));
    const warnings = screeningWarnings(c);
    const eventSources = corporateEventSources(c);
    if (eventSources) section.querySelector('[data-item="risk"]').appendChild(eventSources);
    if (warnings.length) section.querySelector('[data-item="risk"]').appendChild(el('div', { 'class': 'ss-screening-warnings' }, [
      el('h4', { 'class': 'sc-eyebrow', text: 'Recorded screening warnings' })
    ].concat(warnings.map(p => el('p', { text: p })))));
    section.querySelector('[data-item="why"]').appendChild(el('p', { id: 'candidate-guide', 'class': 'ss-reading-order' }, [
      d.createTextNode('Being listed or A-graded does not mean a ticket is available. '), help('discovery', 'Why listed?'), help('grade', 'Grade') ]));
    // A ticket's need item prints its entry instruction, or its order line,
    // whose sell stop is live from the fill: the part-fill note beside it --
    // unless this is a setting-up stock whose action bar, which follows the
    // summary on the same screen, offers that order with the note after it.
    // The bar's offer moves with the clock, so reclockDetail() repaints both.
    const need = c.plan || {};
    const barCarries = c.stage !== 'bursts' && !!(candidateAvailability(c) || {}).offered && !!text(need.order_line);
    if (c.status === 'ticket' && !barCarries && (entryInstruction(c.plan) || text(need.order_line)))
      section.querySelector('[data-item="need"]').appendChild(c.stage === 'bursts' ? brokerNotesFold() : partFillNote());
    if (c.status !== 'ticket') {
      const reasons = independentWaitReasons(c, current);
      section.querySelector('[data-item="wait"]').appendChild(el('ul', { 'data-all-blockers': '' }, reasons.map(p => el('li', { text: p }))));
    }
    return section;
  }
  function corporateEventSources(c) {
    const event = (c.plan || {}).event_risk || c.deal;
    if (!event || event.version !== 1 || event.blocked !== true) return null;
    const sources = el('details', { 'data-event-sources': '', 'class': 'sc-disclosure' }, [
      el('summary', { text: 'Corporate event sources · manual review' }),
      el('p', { 'class': 'sc-hint', text: 'Recorded registry review: ' + (text(event.registry_reviewed_on) || 'unknown') + '. This is a manual list of known events, not a live or complete news screen.' })
    ]);
    (Array.isArray(event.matches) ? event.matches : []).forEach(match => {
      if (!match || typeof match !== 'object') return;
      sources.appendChild(el('p', { text: (text(match.issuer) || c.ticker) + ' · evidence through ' + (text(match.evidence_as_of) || 'unknown') +
        ' · review due ' + (text(match.review_due) || 'unknown') + (match.review_overdue ? ' · overdue; entries remain withheld' : '') }));
      (Array.isArray(match.sources) ? match.sources : []).forEach(source => {
        if (!source || typeof source !== 'object') return;
        let url = null;
        try { const parsed = new URL(source.url); if (parsed.protocol === 'https:' && !parsed.username && !parsed.password) url = parsed.href; } catch (e) { /* an invalid link stays plain text */ }
        sources.appendChild(el('p', null, [
          url ? el('a', { href: url, target: '_blank', rel: 'noopener noreferrer', text: text(source.title) || 'Recorded source' }) : (text(source.title) || 'Recorded source; link unavailable'),
          d.createTextNode(' · ' + (text(source.published_on) || 'date unknown'))
        ]));
        if (text(source.quote)) sources.appendChild(el('blockquote', { text: source.quote }));
      });
    });
    return sources;
  }
  const stateWords = (s) => s.state === 'pending' ? 'waiting for the evening run' : s.state === 'failed' ? 'without a verdict' : s.state === 'unknown' ? 'without calendar evidence' : 'stale';
  function openDisclosure(id) {
    const det = $(id); if (!det) return;
    det.open = true; scrollTo(det);
    const s = det.querySelector('summary'); if (s) { s.tabIndex = 0; s.focus({ preventScroll: true }); }
  }
  function burstActionArea(c) {
    const available = candidateAvailability(c), offered = c.status === 'ticket' && available && available.offered, plan = c.plan || {}, tm = av.timing || {};
    const box = el('section', { 'class': 'sc-actionbar ss-action ss-action--burst', 'aria-label': 'Entry for this setup',
      'data-ticket': c.status === 'ticket' ? (offered ? 'order' : 'blocked') : c.status, 'data-window': av.phase });
    const head = el('div', { 'class': 'ss-action__head' }, [
      el('h3', { text: offered ? 'Conditional plan · ' + tm.session : 'No SpicyStock entry for this setup' }),
      help('ticket', 'Plan & ticket'),
      offered ? chip('stop-limit', 'good') : c.status === 'ticket' ? chip(available.lead, 'warn')
        : statusWords(c.status)[0] !== 'no ticket' ? chip(...statusWords(c.status)) : null
    ]);
    box.appendChild(head);
    if (offered) {
      const order = plan.order_json;
      const levels = el('dl', { 'class': 'ss-action__levels' });
      [ ['Buy stop / trigger', 'trigger', usd(order.stop_price)], ['Limit', 'limit', usd(order.limit_price)],
        ['Protective stop', 'stop', usd((order.then || {}).stop_price)], ['Suggested size', 'shares', num(order.quantity) + ' shares']
      ].forEach(([label, key, value]) => levels.appendChild(el('div', null, [el('dt', { text: label }), el('dd', { 'data-plan-value': key, text: value })])));
      box.appendChild(levels);
      box.appendChild(el('p', { 'class': 'ss-action__terms', text: 'Entry window ' + windowWords(tm) + ' · DAY buy stop-limit, then OTO protective stop GTC. Suggested shares are model sizing. SpicyStock places and cancels nothing.' }));
      const sizing = [];
      if (text(plan.stop_risk_reason)) sizing.push(sentence(plan.stop_risk_reason));
      if (plan.capped_by === 'position_cap') sizing.push('Suggested size is cut by the position cap.');
      if (isNum(plan.hazard_multiplier) && plan.hazard_multiplier < 1) sizing.push(...(plan.hazards || []).map(sentence));
      if (isNum((plan.multipliers || {}).regime) && plan.multipliers.regime < 1) sizing.push('Breadth size multiplier: ' + plain(plan.multipliers.regime) + '.');
      if (sizing.length) box.appendChild(el('p', { 'class': 'sc-hint ss-action__sizing', 'data-sizing-note': '', text: sizing.join(' ') }));
      // the card's Copy order hands the ticket over, so Fidelity's rules sit
      // just above it, under one disclosure, and are never inside the copied
      // lines
      box.appendChild(brokerNotesFold());
    } else {
      box.appendChild(el('p', { 'data-no-entry-reason': '', text: c.status === 'ticket' ? available.reason : cap(sentence(noTicketWhy(c) || 'The run did not publish a ticket.')) }));
    }
    const controls = el('div', { 'class': 'ss-action__controls' });
    if (offered) {
      const pre = el('pre', { 'class': 'ss-order__pre', hidden: '', 'data-ticker': c.ticker, text: (ticket(plan.order_json) || []).join('\n') });
      controls.appendChild(copyButton(() => pre.textContent, pre, () => copyGuard(plan), 'Copy order'));
      box.appendChild(pre);
    }
    const target = offered || c.status === 'ticket' ? 'disc-plan' : 'disc-checklist';
    const details = el('button', { 'class': 'sc-btn sc-btn--secondary', type: 'button', 'data-open': target,
      'aria-controls': target, 'aria-expanded': $(target) && $(target).open ? 'true' : 'false',
      text: offered ? 'Plan details' : c.status === 'ticket' ? 'Inspect recorded plan' : 'Inspect conditions' });
    details.addEventListener('click', () => { openDisclosure(target); details.setAttribute('aria-expanded', 'true'); });
    controls.appendChild(details); box.appendChild(controls);
    if (copyRefused && copyRefused.ticker === c.ticker)
      box.appendChild(el('p', { 'class': 'ss-action__refused', 'data-copy-refused': '', role: 'alert', text: copyRefused.text }));
    const own = recordTradeButton(c);
    if (own) box.appendChild(own);
    if (DESK) box.appendChild(followBlock(c));
    return box;
  }
  // A trade the reader made themselves on a listed name: one button that opens
  // the Morning desk's private section on a blank report bound to this record's
  // row (SCStock.handoffUI.openOwner). A ticketed name has its own draft and
  // report instead; a refusal is printed beside the button and nothing is saved.
  function recordTradeButton(c) {
    if (c.status === 'ticket' || !SCStock.handoffUI || typeof SCStock.handoffUI.openOwner !== 'function') return null;
    const wrap = el('div', { 'class': 'ss-action__own' });
    const btn = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', type: 'button', 'data-owner-trade': c.ticker, 'data-owner-stage': c.stage, text: 'Record a trade I made on this name' });
    const status = el('p', { 'class': 'sc-hint', 'data-owner-trade-status': '', role: 'status', hidden: '' });
    btn.addEventListener('click', () => {
      const facts = SCStock.observations && typeof SCStock.observations.facts === 'function' ? SCStock.observations.facts() : {};
      const result = SCStock.handoffUI.openOwner({ key: c.stage + ':' + c.ticker, expectedPublication: facts.canonicalHash || null });
      status.hidden = !!result.ok; status.textContent = result.ok ? '' : result.error;
    });
    wrap.appendChild(btn); wrap.appendChild(status);
    return wrap;
  }
  function actionArea(c) {
    if (c.stage === 'bursts') return burstActionArea(c);
    const available = candidateAvailability(c), sw = statusWords(c.status), offered = !!(available && available.offered), plan = c.plan || {};
    const tm = (av || {}).timing || {}, ph = (av || {}).phase || 'unknown';
    const box = el('div', { 'class': 'sc-actionbar ss-action', 'data-ticket': c.status === 'ticket' ? (offered ? 'order' : 'blocked') : c.status,
      'data-window': ph });
    let line, btn;
    if (c.status === 'ticket' && offered) {
      // the day the ticket is for, named: "tomorrow" is true for one evening
      // and wrong from the next midnight, on the very session it means
      const when = ph === 'open' ? 'inside ' + dateWords(tm.session) + '’s entry window, which runs to ' + timeET(tm.cutoff.toISOString())
        : 'on its own terms in ' + dateWords(tm.session) + '’s entry window';
      line = 'Conditional ticket: ' + (text(plan.order_line) ? plan.order_line : 'see the plan') + '. It fills only ' + when + '; nothing here is placed for you.';
      btn = el('button', { 'class': 'sc-btn sc-btn--secondary', type: 'button', text: 'View conditional plan', 'data-open': 'disc-plan' });
      box.appendChild(chip(sw[0], sw[1]));
    } else if (c.status === 'ticket') {
      // the recorded ticket stays inspectable; only placing it is withdrawn
      line = available.reason;
      btn = el('button', { 'class': 'sc-btn sc-btn--secondary', type: 'button',
        text: av.timingBlocked || available.observationBlocked ? 'Inspect the recorded ticket' : 'Inspect conditions',
        'data-open': av.timingBlocked || available.observationBlocked ? 'disc-plan' : 'disc-checklist' });
      box.appendChild(chip(available.lead, av.pubBlocked || available.observationBlocked ? 'warn' : PHASE_TONE[ph]));
    } else {
      line = (c.reason ? cap(sentence(c.reason)) : 'No ticket tonight.') + (c.plan ? ' The setup is kept here for inspection.' : '');
      btn = el('button', { 'class': 'sc-btn sc-btn--secondary', type: 'button', text: 'Inspect conditions', 'data-open': 'disc-checklist' });
      box.appendChild(chip(sw[0], sw[1]));
    }
    box.appendChild(el('p', { text: line }));
    if (copyRefused && copyRefused.ticker === c.ticker)
      box.appendChild(el('p', { 'class': 'ss-action__refused', 'data-copy-refused': '', role: 'alert', text: copyRefused.text }));
    btn.addEventListener('click', () => openDisclosure(btn.getAttribute('data-open')));
    box.appendChild(btn);
    // the bar prints the order line itself, so Fidelity's rule and the advice
    // for a part fill follow it on a row of their own
    if (c.status === 'ticket' && offered && text(plan.order_line))
      box.appendChild(partFillNote('ss-action__broker'));
    const own = recordTradeButton(c);
    if (own) box.appendChild(own);
    if (DESK) box.appendChild(followBlock(c));
    return box;
  }
  function disclosure(id, title, hint, kids) {
    const detail = el('details', { 'class': 'sc-disclosure', id: id }, [
      el('summary', null, [d.createTextNode(title), hint ? el('span', { 'class': 'sc-muted', text: ' · ' + hint }) : null]),
      el('div', { 'class': 'sc-disclosure__body' }, kids)
    ]);
    detail.addEventListener('toggle', () => {
      if (!detail.isConnected) return;
      d.querySelectorAll('[data-open="' + id + '"][aria-expanded]').forEach(button => button.setAttribute('aria-expanded', detail.open ? 'true' : 'false'));
    });
    return detail;
  }
  function factList(pairs) {
    const dl = el('dl', { 'class': 'sc-facts' });
    pairs.forEach((p) => { if (!p) return; dl.appendChild(el('div', { 'class': p[3] ? 'is-wide' : null }, [el('dt', { text: p[0] }), el('dd', null, [p[1], p[2] ? el('small', { text: p[2] }) : null])])); });
    return dl;
  }
  const VERDICT_GLYPH = { pass: '✓', partial: '~', fail: '✕', veto: '✕', 'not measured': '—' };
  const VERDICT_SIGNAL = { pass: 'good', partial: 'caution', fail: 'blocked', veto: 'blocked', 'not measured': null };
  // A check the record dated is a way ONTO the chart: the tile and the evidence
  // row are one mechanism, so "inspect the base" has a single implementation.
  // A check with no recorded dates stays a tile and is never made clickable --
  // and `offered` is THIS stock's own anchors, because a class of check the
  // record usually dates is not a promise that this record dated this one.
  function checkReading(chk, rules) {
    const info = reading.explain(chk, (rules || {}).quality);
    const raw = el('details', { 'class': 'ss-check__raw' }, [
      el('summary', { text: 'A+ criteria, formulas & recorded source' }),
      el('p', { text: info.plus || 'No recognised A+ interpretation for this record.' }),
      el('p', { text: 'Recorded A+ flag: ' + (!chk || typeof chk.a_plus !== 'boolean' ? 'not recorded' : chk.a_plus ? 'met' : 'not met') + '. This is separate from the ordinary criterion.' }),
      el('p', { text: 'Original criterion: ' + (chk && chk.threshold || 'not recorded') }),
      el('p', { text: 'Original measurements: ' + (chk && chk.display || 'not recorded') }),
      chk && chk.note ? el('p', { text: 'Recorded note: ' + chk.note }) : null,
      el('pre', { text: JSON.stringify(chk && chk.values || {}, null, 2) }),
      el('p', { text: 'Observed values, verdict and A+ flag are recorded fields. The explanation and method rationale are reader guidance; no verdict is recomputed here.' }),
      el('a', { href: METHOD_URL, target: '_blank', rel: 'noopener', text: 'Rule authorship and formulas' })
    ]);
    return { info, nodes: [
      el('p', { 'class': 'ss-check__observed' }, [el('strong', { text: 'Observed: ' }), info.observed]),
      el('p', { 'class': 'ss-check__rule' }, [el('strong', { text: 'Recorded rule: ' }), info.rule]),
      el('p', { 'class': 'ss-check__why', text: 'Why checked: ' + info.why }), raw
    ] };
  }
  function checkTile(chk, vetoed, offered) {
    const word = checkVerdict(chk, vetoed), tone = VERDICT_SIGNAL[word], glyph = VERDICT_GLYPH[word];
    const key = chk && CHECK_ANCHOR[chk.key] ? CHECK_ANCHOR[chk.key] : null;
    const anchor = key && offered && offered[key] ? key : null;
    const content = checkReading(chk, current.rules);
    const tile = el('div', { 'class': 'ss-check sc-signal' + (tone ? ' sc-signal--' + tone : ''),
      'data-check': chk ? chk.key : null, 'data-verdict': word }, [
      el('div', { 'class': 'ss-check__head' }, [el('h4', { text: content.info.title }),
        chip(glyph + ' ' + word, VERDICT_TONE[word] || 'neutral')])
    ].concat(content.nodes));
    if (anchor) {
      const button = el('button', { type: 'button', 'class': 'sc-btn sc-btn--secondary sc-btn--sm ss-check__show',
        'data-check-action': chk.key, 'data-anchor': anchor, text: 'Show ' + ANCHOR_WORDS[anchor] + ' evidence' });
      button.addEventListener('click', () => showEvidenceFromCheck(chk.key));
      tile.appendChild(button);
    } else tile.appendChild(el('p', { 'class': 'ss-check__unavailable', text: 'Chart evidence unavailable: no dated anchor was recorded for this criterion.' }));
    return tile;
  }
  // the coil's own dated evidence, on the same one mechanism as the tiles
  function boxValue(box) {
    const words_ = isNum(box.sessions) ? plain(box.sessions) + ' sessions · ' + usd(box.low) + '–' + usd(box.high) : '—';
    if (!(text(box.start) && text(box.end))) return words_;
    const btn = el('button', { 'class': 'ss-fact__show', type: 'button', 'data-anchor': 'box', text: 'show on chart' });
    btn.addEventListener('click', () => {
      if (!detailPanel) return;
      detailPanel.showEvidence('box');
      scrollTo(detailPanel.node);
      const b = detailPanel.node.querySelector('[data-anchor="box"]');
      if (b) b.focus({ preventScroll: true });
    });
    return el('span', { 'class': 'ss-fact__with-show' }, [el('span', { text: words_ }), btn]);
  }
  function discChecklist(c) {
    const kids = [];
    if (c.stage === 'bursts') {
      const b = c.row, q = b.quality || {}, base = q.base || {}, checks = q.checks || [], vetoes = q.vetoes || [];
      const passes = checks.filter((x) => checkVerdict(x) === 'pass').length;
      kids.push(el('div', { 'class': 'ss-section-help' }, [el('p', { 'class': 'sc-hint', text: checks.length ? passes + ' of ' + checks.length + ' recorded criteria pass. A pass applies to one item; a fail is a weakness, an explicit veto refuses the setup, and not measured stays unknown. Values may be rounded; the stored verdict governs.' : 'No checklist was archived for this burst.' }), help('checklist', 'How verdicts work')]));
      // the anchors THIS stock's record actually carries, so a tile is a way
      // onto the chart only where there is something for it to mark
      const offered = {}; evidenceItems(c).forEach((it) => { offered[it.key] = true; });
      if (checks.length) kids.push(el('div', { 'class': 'ss-checks' }, checks.map((x) => checkTile(x, vetoedCheck(x.key, vetoes), offered))));
      if (vetoes.length) kids.push(el('p', { 'class': 'sc-note', 'data-veto-note': '', text: 'Veto: ' + vetoList(vetoes, q) + '.' }));
      kids.push(el('div', { 'class': 'sc-eyebrow', text: 'the measurements' }));
      const vr = volumeRatio(b);
      const volumeNote = vr.source === 'checklist' ? ' · volume ratio read from the checklist’s block, the scan’s own field being empty in this record'
        : vr.source === null ? ' · volume ratio not recorded'
        : isNum(vr.disagrees) ? ' · the checklist’s block says ' + vr.disagrees.toFixed(2) + '× volume' : '';
      kids.push(factList([
        ['the burst', pct(b.gain_pct) + ' · ' + volumeTimes(b) + '× volume', 'open ' + usd(b.open) + ' · high ' + usd(b.high) + ' · low ' + usd(b.low) + ' · close ' + usd(b.close) + ' · prior close ' + usd(b.prev_close) + volumeNote],
        ['the base', isNum(base.sessions) ? plain(base.sessions) + ' sessions · ' + plain(base.depth_pct) + '% deep' : '—', base.start && base.end ? dateShort(base.start) + ' to ' + dateShort(base.end) + ' · ' + usd(base.low) + '–' + usd(base.high) + ((base.breakdown_dates || []).length ? ' · ' + plural(base.breakdown_dates.length, 'breakdown') : '') : ''],
        ['dollar volume', isNum(b.dollar_volume) ? usd(b.dollar_volume, 0) : '—', b.scan ? words(b.scan) + ' scan' : ''],
        ['extension', isNum(b.extension_pct) ? pct(b.extension_pct) : '—', 'close against its 20-session average'],
        ['grade', (b.grade || '—') + (isNum(b.score) ? ' · ' + b.score.toFixed(1) : ''), (b.grade_mechanical && b.grade_mechanical !== b.grade ? 'the checklist said ' + b.grade_mechanical : 'the checklist’s own grade') + (q.reclass ? ' · reclassified: ' + words(q.reclass) : '')]
      ]));
      if (q.notes && q.notes.length) kids.push(el('ul', { 'class': 'ss-notes' }, q.notes.map((n) => el('li', { text: n }))));
    } else {
      const r = c.row, box = r.box || {}, wl = current.watchlist || {}, rules = current.rules || {}, wr = rules.watchlist || {}, ar = rules.anticipation || {};
      kids.push(el('div', { 'class': 'ss-section-help' }, [el('p', { 'class': 'sc-hint', text: 'Setting up means a quieter candidate within established momentum. These are recorded measurements, not burst-checklist pass/fail grades.' }), help('anticipation', 'Setting up')]));
      kids.push(factList([
        ['setups', (r.setups || []).length ? r.setups.join(', ') : '—', (r.reasons_failed || []).length ? 'not: ' + r.reasons_failed.join(', ') : ''],
        ['quiet session', isNum(r.pct_change_today) ? String(r.pct_change_today) + '% vs previous close' : 'not measured', isNum((rules.quiet || {}).max_abs_pct) ? 'Recorded quiet rule: absolute close change ≤ ' + String(rules.quiet.max_abs_pct) + '%; separate from the narrow-range count below.' : 'Quiet threshold not recorded.'],
        ['narrow-range days', plain(r.quiet_days) + ' days', isNum(ar.narrow_lookback) && isNum(ar.range_norm_sessions) ? 'Count in the last ' + ar.narrow_lookback + ' sessions whose range percentage was below the median of the ' + ar.range_norm_sessions + ' sessions before that window.' : 'Comparison period not recorded.'],
        ['range', plain(r.range_pct) + '% of the session close', 'Range = (high − low) ÷ close. Recent ' + plain(wr.compress_recent_sessions) + '-session mean ' + plain(r.range_recent_pct) + '%; preceding ' + plain(wr.compress_base_sessions) + '-session mean ' + plain(r.range_base_pct) + '%. Prior ' + plain(wr.adr_sessions) + '-session average daily range (ADR): ' + plain(r.adr20_pct) + '%.'],
        ['tight today', typeof r.tight_today === 'boolean' ? (r.tight_today ? 'yes' : 'no') : 'not measured', isNum(wr.tight_fraction_exclusive) ? 'Range below ' + String(wr.tight_fraction_exclusive) + '× the prior ' + plain(wr.adr_sessions) + '-session ADR; recorded limit ' + plain(r.tight_limit_pct) + '%.' : 'Tightness criterion not recorded.'],
        ['the box', boxValue(box), box.start && box.end ? dateShort(box.start) + ' to ' + dateShort(box.end) + (isNum(box.spread) ? ' · spread ' + plain(box.spread) + '%' : '') : ''],
        ['volume', isNum(r.volume_ratio) ? String(r.volume_ratio) + '×' : 'not measured', 'Average of the recent ' + plain(wr.vol_dry_recent_sessions) + ' sessions ÷ average of the last ' + plain(wr.vol_dry_base_sessions) + '; both include the measured session. Dry means this ratio is below 1.'],
        ['momentum', isNum(r.ti65) ? 'TI65 ' + r.ti65.toFixed(3) : (isNum(r.extension) ? 'extension ' + r.extension.toFixed(2) : '—'), (isNum(r.up_run) ? plain(r.up_run) + ' up days in a row' : '') + (isNum(r.breakdowns) ? ' · ' + plural(r.breakdowns, 'breakdown') : '')],
        ['close', usd(r.close), isNum(r.pct_change_today) ? pct(r.pct_change_today) + ' today' : '']
      ]));
      if (text(wl.instruction)) kids.push(el('p', { 'class': 'sc-note', text: 'The list’s rule: ' + sentence(wl.instruction) }));
    }
    return disclosure('disc-checklist', 'Conditions and measurements', c.stage === 'bursts' ? 'the checklist' : 'the coil', kids);
  }
  function discPlan(c) {
    const plan = c.plan, acct = current.account || {}, rules = (current.rules || {}).plan || {}, kids = [el('div', { 'class': 'ss-section-help' }, [help('trigger', 'Trigger, limit & stop'), help('size', 'Model size')])];
    if (!plan) {
      kids.push(el('p', { 'class': 'sc-hint', text: 'No plan: ' + sentence(c.reason) + (c.stage === 'bursts' ? ' A grade, a plan and a ticket are three different things; this burst has the first.' : '') }));
      return disclosure('disc-plan', 'Conditional plan, sizing and order', 'none', kids);
    }
    const available = candidateAvailability(c), offered = !!(available && available.offered), withheld = c.status !== 'ticket' || !offered, t = plan.targets || {};
    if (c.stage === 'bursts' && withheld) kids.push(el('p', { 'class': 'sc-note', text: 'Recorded plan for inspection. No SpicyStock entry for this setup. ' + (c.status === 'ticket' ? available.reason : cap(sentence(noTicketWhy(c)))) }));
    if (c.stage === 'bursts') {
      // The band a ticket can fill in: from the buy stop, which buys nothing
      // under it, up to the limit. The row was "buy <skip line> – <limit>", a
      // range whose lower part the order cannot buy; the skip line keeps its
      // own row below. A setup the stop rule withheld (plan.eligible false)
      // has no limit a ticket could carry, and the row says so. The buy stop
      // is called the burst close only where it is the row's own close to the
      // cent (src/plan.py rounds the close once on the way in), and the close
      // plus its cushion where the plan carries the cushion it was set with
      // (the close_plus_cushion trigger rule: plan.burst_trigger()).
      const atClose = isNum(plan.trigger_cushion) && isNum(c.row.close) && isNum(plan.entry_ref) && Math.abs(plan.entry_ref - plan.trigger_cushion - c.row.close) <= 0.005 + 1e-9 ? ' (the burst close plus ' + usd(plan.trigger_cushion) + ')'
        : isNum(c.row.close) && isNum(plan.entry_ref) && Math.abs(plan.entry_ref - c.row.close) <= 0.005 + 1e-9 ? ' (the burst close)' : '';
      const limitNote = text(plan.limit_note) ? ' · ' + plan.limit_note : '';
      kids.push(factList([
        plan.eligible === false
          ? ['ticket fills', 'no ticket', 'the buy stop would be ' + usd(plan.entry_ref) + atClose + limitNote, true]
          : ['ticket fills', usd(plan.entry_ref) + ' – ' + usd(plan.entry_high), (plan.entry_window || '') + ' · a buy stop at ' + usd(plan.entry_ref) + atClose + ', limit ' + usd(plan.entry_high) + ' · under the buy stop the order waits and buys nothing' + limitNote, true],
        ['skip if it opens above', usd(plan.skip_if_open_above), 'day 2 is spent' + (isNum(plan.limit) && isNum(plan.skip_if_open_above) && plan.limit !== plan.skip_if_open_above ? ', the outer threshold and not the ' + usd(plan.limit) + ' ticket limit' : '') + '; a resting order could still fill on a pullback, so cancel it'],
        ['skip if it opens below', usd(plan.skip_if_open_below), 'the burst is failing; do not place it'],
        ['stop', stopWords(plan), 'judged at the ' + usd(plan.sizing_price) + ' limit · move it to your entry day’s low once filled', true],
        ['sized at', usd(plan.sizing_price), 'the limit, the highest fill the ticket permits · indicative entry ' + usd(plan.planned_entry) + (plan.planned_entry_capped ? ' (not a fill; the close +1% would sit over the limit, so it is the limit)' : ' (not a fill)'), true],
        ['risk per share', usd(plan.risk_per_share), 'limit − stop'],
        ['shares', num(plan.shares), plan.capped_by === 'position_cap' ? 'cut by the position cap' : 'from ' + usd(plan.risk_usd) + ' ÷ ' + usd(plan.risk_per_share)],
        ['position', usd(plan.position_usd), (isNum(plan.position_pct) ? plan.position_pct.toFixed(1) : '—') + '% of the configured ' + usd(acct.equity, 0)],
        ['planned risk', usd(plan.risk_usd), 'price-to-stop at the limit, not a maximum loss · budget ' + plain(acct.risk_pct) + '% of configured equity'],
        ['aim', '+' + plain(t.low_pct) + '% to +' + plain(t.high_pct) + '% by day ' + plain(rules.final_exit_day), usd(t.low) + ' – ' + usd(t.high) + ' from the indicative entry' + (t.note ? ' · ' + t.note : ''), true]
      ]));
    } else {
      kids.push(factList([
        ['trigger', usd(plan.trigger), 'a buy stop ' + (isNum(plan.trigger_cushion) ? usd(plan.trigger_cushion) + ' ' : '') + 'over the box high ' + usd(plan.box_high), true],
        ['limit', usd(plan.limit), 'the highest fill the ticket permits'],
        ['stop', usd(plan.stop), (text(plan.stop_basis) ? plan.stop_basis + ' · ' : '') + plain(plan.stop_pct) + '% under the limit'],
        ['sized at', usd(plan.sizing_price || plan.limit), text(plan.planned_entry_note) ? plan.planned_entry_note : 'the limit', true],
        ['risk per share', usd(plan.risk_per_share), 'limit − stop'],
        ['shares', plan.eligible === false ? '—' : num(plan.shares), plan.capped_by === 'position_cap' ? 'cut by the position cap' : 'from ' + usd(plan.risk_usd) + ' ÷ ' + usd(plan.risk_per_share)],
        ['position', usd(plan.position_usd), (isNum(plan.position_pct) ? plan.position_pct.toFixed(1) : '—') + '% of the configured ' + usd(acct.equity, 0)],
        ['planned risk', usd(plan.risk_usd), 'price-to-stop at the limit, not a maximum loss'],
        ['aim', '+' + plain(t.low_pct) + '% to +' + plain(t.high_pct) + '% by day ' + plain(rules.final_exit_day), usd(t.low) + ' – ' + usd(t.high) + ' from the trigger' + (t.note ? ' · ' + t.note : ''), true],
        text(plan.gap_rule) ? ['gap rule', cap(plan.gap_rule), text(plan.open_entry) ? plan.open_entry : '', true] : null
      ]));
    }
    if ((plan.flags && plan.flags.length) || (plan.notes && plan.notes.length) || (plan.hazards && plan.hazards.length)) {
      kids.push(el('div', { 'class': 'sc-eyebrow', text: 'hazards and notes' }));
      if (plan.flags && plan.flags.length) kids.push(el('div', { 'class': 'ss-hazards' }, plan.flags.map((f) => chip(FLAG_WORDS[f] || words(f), 'warn'))));
      const notes = (plan.hazards || []).concat(plan.notes || []);
      if (notes.length) kids.push(el('ul', { 'class': 'ss-notes' }, notes.map((n) => el('li', { text: n }))));
    }
    if (text(plan.sizing_note)) kids.push(el('p', { 'class': 'sc-note', text: cap(sentence(plan.sizing_note)) }));
    if (text(plan.resize_rule)) kids.push(el('p', { 'class': 'sc-note', text: cap(sentence(plan.resize_rule)) }));
    const hint = c.status === 'ticket' && !offered ? available.reason + (av.timingBlocked ? ' ' + cancelLine() : '')
      : c.status === 'ticket' ? 'No order line was written for this plan.'
      : noTicketLine(c) + ' The setup is kept here for inspection.';
    // the ticket the record published stays printed as history even when it is
    // no longer offered: withdrawing the COPY is not erasing the evidence
    if (c.status === 'ticket' && (av.timingBlocked || available.observationBlocked) && plan.order_json) kids.push(recordedTicket(plan, available, c.stage === 'bursts'));
    kids.push(orderBlock(plan, hint, withheld, c.stage === 'bursts'));
    return disclosure('disc-plan', 'Conditional plan, sizing and order', withheld ? (c.status === 'ticket' ? available.lead : statusWords(c.status)[0]) : 'sized at the limit', kids);
  }
  // Whose rule an exit is, in words (the marks of src/plan.py's own legend).
  // The break-even caution is a third party's test of a different setup
  // (plan.NO_BREAKEVEN_BEFORE_DAY: theStrat Lab's EP9M backtest), which this
  // build carried over without measuring it on bursts, and it says so.
  const EXIT_SOURCES = { B: 'Bonde, per the method notes', P: 'this build’s reading', T: 'a third party’s measurement, not Bonde’s', R: 'a regulation or a broker rule' };
  const EXIT_SOURCE_BY_RULE = { no_breakeven: 'a third party’s test of another setup, not measured on bursts' };
  const exitSource = (x) => EXIT_SOURCE_BY_RULE[x.key] || EXIT_SOURCES[x.source] || text(x.source);
  // The day-1 line of a burst plan's dated schedule (src/plan.py
  // dated_schedule()) reads "buy ... inside <skip line>-<limit>". The order is
  // a buy stop at the trigger, so it cannot fill under the trigger: the lower
  // figure is the price under which an OPEN is skipped. One sentence composed
  // from the plan's own fields, printed only when that line carries the figure.
  function entryBandNote(c, sched) {
    const plan = c.plan || {}, first = (sched || []).find((x) => x && x.key === 'entry');
    if (c.stage !== 'bursts' || c.status !== 'ticket' || !first || !isNum(plan.entry_ref) || !isNum(plan.limit) || !isNum(plan.entry_low)) return null;
    if (!(plan.entry_low < plan.entry_ref && plan.entry_ref < plan.limit) || text(first.instruction).indexOf(usd(plan.entry_low)) < 0) return null;
    return el('p', { 'class': 'sc-note', 'data-entry-band': '', text: 'The buy stop triggers at ' + usd(plan.entry_ref) + ' and can fill up to its ' + usd(plan.limit) + ' limit; ' + usd(plan.entry_low) + ' in the day-1 line is the skip line, not a buy price.' });
  }
  function discExits(c) {
    const plan = c.plan, kids = [];
    if (!plan) kids.push(el('p', { 'class': 'sc-hint', text: 'No plan, so no model exits.' }));
    else {
      const sched = plan.exit_schedule || [];
      const band = entryBandNote(c, sched);
      if (band) kids.push(band);
      if (sched.length) kids.push(el('ol', { 'class': 'sc-timeline' }, sched.map((s) => el('li', { 'class': 'sc-timeline__item' }, [
        el('div', { 'class': 'sc-timeline__stamp', text: dateWords(s.date) + ' · day ' + plain(s.day) }),
        el('div', { 'class': 'sc-timeline__body' }, [el('p', { text: cap(s.instruction || '') })])
      ]))));
      else kids.push(el('p', { 'class': 'sc-hint', text: 'The plan carries no dated schedule.' }));
      if (c.status === 'ticket' && entryInstruction(plan)) {
        kids.push(partFillNote());
        if (c.stage === 'bursts') kids.push(buyStopNote());
      }
      const exits = (plan.exits || []).filter((x) => x && (x.when || x.rule));
      if (exits.length) {
        kids.push(el('div', { 'class': 'sc-eyebrow', text: 'the rules the schedule follows' }));
        kids.push(el('ul', { 'class': 'ss-notes', 'data-exit-rules': '' }, exits.map((x) => el('li', { 'data-exit-rule': text(x.key), text: (x.when ? cap(x.when) + ': ' : '') + (x.rule || '') + (exitSource(x) ? ' (' + exitSource(x) + ')' : '') }))));
      }
    }
    kids.push(el('p', { 'class': 'sc-hint', text: 'Model guidance on daily bars: what the published ticket’s own rules would say on each day, not a record of a position.' }));
    return disclosure('disc-exits', 'Model exit guidance', plan && (plan.exit_schedule || []).length ? plural(plan.exit_schedule.length, 'dated step') : 'none', kids);
  }
  function discProvenance(c) {
    const b = c.row, run = current.run || {}, app = current.app || {}, cl = b.claude || null, kids = [];
    if (c.stage === 'bursts') kids.push(el('p', { 'class': 'sc-hint', 'data-reader-explanation': '', text: readerCoverage(b).detail }));
    const ev = b.evidence;
    kids.push(el('p', { 'class': 'sc-hint', 'data-plan-evidence': '', text: ev
      ? 'Evidence recorded · ' + dateWords(ev.session) + ' · ' + barBasis(run) + '. ' + (ev.gate.ticket ? 'A conditional ticket was published.' : 'No ticket: ' + String(ev.gate.reason || 'withheld').replace(/_/g, ' ') + '.')
      : run.evidence ? 'No decision receipt: this row is research only.' : 'Legacy evidence: a complete decision chain was not recorded.' }));
    if (ev) kids.push(el('details', null, [el('summary', { text: 'Technical evidence reference' }), el('p', { 'class': 'sc-hint ss-evidence-id', text: 'Schema ' + ev.version + ' · ' + ev.id })]));
    if (c.flags.length) kids.push(el('div', { 'data-recorded-flags': '' }, [
      el('p', null, [el('strong', { text: 'Recorded flags (raw): ' }), c.flags.join(', ')]),
      el('p', { 'class': 'sc-hint', text: 'Original publication/plan flags, preserved as recorded. Screening flags are not stock-specific risk assessments.' })
    ]));
    if (c.stage === 'bursts') {
      if (cl && cl.source === 'claude') {
        kids.push(el('div', { 'class': 'sc-insight' }, [
          el('div', { 'class': 'sc-eyebrow', text: (demo ? 'simulated chart-reader reply (fixture)' : 'claude read the chart') + (cl.agree === false ? ' · lowered the grade' : cl.agree === true ? ' · agreed' : '') }),
          demo ? el('p', { 'class': 'sc-hint', text: 'Sample data: this reply is scripted by the test doubles, not a live analysis of a real chart.' }) : null,
          readerAuthority(),
          el('p', { text: cl.reason || '' }),
          text(cl.key_risk) ? el('p', null, [el('strong', { text: 'Key risk: ' }), cl.key_risk]) : null,
          text(cl.entry_note) ? el('p', null, [el('strong', { text: 'At the open: ' }), cl.entry_note]) : null,
          el('p', { 'class': 'sc-hint', text: 'Model grade ' + (cl.returned_grade || cl.grade || '—') + (isNum(cl.score) ? ' · ' + cl.score.toFixed(1) : '') + (cl.chart_seen === false ? ' · read from the numbers alone, no chart' : '') })
        ]));
      } else if (cl && text(cl.error)) kids.push(el('p', { 'class': 'sc-hint ss-nomodel', text: 'Recorded reader error: ' + cl.error }));
    } else kids.push(el('p', { 'class': 'sc-hint', text: 'Anticipation names are measured, not graded: no chart reader, no letters.' }));
    kids.push(factList([
      ['bars', 'Alpaca ' + String(run.feed || '').toUpperCase() + ', daily, ' + barBasis(run), c.series.length ? plural(c.series.length, 'session') + ' archived through ' + dateWords(c.series[c.series.length - 1].date) : SCStock.sourceReference(b, current) ? 'browser chart not loaded; matching retained source reference is available' : 'no usable chart source in this record'],
      ['rules', app.rules_version || '—', rulesDigestWords(current, false)],
      ['run', (run.status || '—') + ' · ' + dateWords(run.session), 'published ' + timeET(run.published_at)],
      b.chart ? ['chart file', b.chart, 'the PNG the grader was shown, when the run rendered it'] : null
    ]));
    if (b.chart) kids.push(el('p', null, [el('a', { 'class': 'sc-link--quiet', href: b.chart, text: 'open the chart the grader saw' })]));
    return disclosure('disc-provenance', 'Provenance and the chart reader', c.stage === 'bursts' ? readerCoverage(b).label : 'measured', kids);
  }
  // the morning check quotes tickets alone; any other stock's box would only say it was not asked
  const quoted = (c) => DESK || c.status === 'ticket';
  function renderDetail() {
    const stage = state.stage, c = model.byId[state.selected[stage]], box = $('detail');
    const key = c ? c.id : 'none:' + stage;
    const changed = box.getAttribute('data-selected') !== (c ? c.id : '');
    const heldStep = box.contains(d.activeElement) ? d.activeElement.getAttribute('data-step') : null;
    if (state.detailKey !== key) {
      helpUI.dismiss(false);
      const top = box.scrollTop, opened = Array.from(box.querySelectorAll('details[open][id]')).map(n => n.id);
      state.detailKey = key;
      disposeChart();
      clear(box);
      box.setAttribute('data-selected', c ? c.id : '');
      if (!c) box.appendChild(detailEmpty(stage));
      else {
        box.appendChild(detailHead(c));
        // the front page shows the prices, then the chart, then the order; on a phone a burst's order comes before its chart
        const act = c.stage === 'bursts' && (!HOME || (c.status === 'ticket' && narrow()));
        if (HOME && !(act && candidateAvailability(c).offered)) box.appendChild(levelsRow(c));
        if (act) box.appendChild(actionArea(c));
        if (c.stage === 'bursts' && quoted(c) && (act || !HOME)) box.appendChild(SCStock.observations.detail(c));
        box.appendChild(detailChart(c));
        box.appendChild(decisionSummary(c));
        if (!act) box.appendChild(actionArea(c));
        if ((c.stage !== 'bursts' || (HOME && !act)) && quoted(c)) box.appendChild(SCStock.observations.detail(c));
        box.appendChild(discChecklist(c));
        box.appendChild(discPlan(c));
        box.appendChild(discExits(c));
        box.appendChild(discProvenance(c));
      }
      box.classList.remove('is-fresh');
      void box.offsetWidth;
      box.classList.add('is-fresh');
      if (!changed) opened.forEach(id => { const node = $(id); if (node && box.contains(node)) node.open = true; });
      box.scrollTop = changed ? 0 : top;
    }
    // the stepper counts the CURRENT visible list, so a lens or a search that
    // changed without changing the stock still says where this stock sits
    const tools = box.querySelector('.ss-detail__tools');
    if (tools && c) tools.parentNode.replaceChild(detailTools(c), tools);
    syncPins();
    if (heldStep) { const back = box.querySelector('[data-step="' + heldStep + '"]:not(:disabled)') || box; back.focus({ preventScroll: true }); }
    if (pendingFocus === 'detail' || pendingFocus === 'explicit-detail') {
      // An explicit stock/chart request starts at the stock, even when its
      // remembered pane was scrolled; ordinary routes keep their position.
      const explicit = pendingFocus === 'explicit-detail';
      pendingFocus = '';
      if (explicit) box.scrollTop = 0;
      box.focus({ preventScroll: true });
      const rect = box.getBoundingClientRect();
      if (explicit || !desktopCards() || rect.top < 0 || rect.top >= w.innerHeight) scrollTo(box);
    }
    else if (state.gesture && narrow() && c) scrollTo(box);
    else if (changed && state.gesture && desktopCards() && box.getBoundingClientRect().top < 0) scrollTo(box);
    state.gesture = false;
  }

  // ---------------------------------------------------------------- the tickets, as a disclosure
  function renderTickets(data) {
    const bursts = by(data.bursts || []), trades = (data.trades || []).map((t) => bursts[t]).filter(Boolean);
    const withOrders = trades.filter((b) => b.plan && b.plan.order_json), offered = !!(av && av.offered);
    const restricted = withOrders.filter(b => morningRefusal(model.byId['bursts:' + b.ticker]));
    const tm = av.timing, regime = ((data.breadth || {}).regime || {}).verdict;
    // the session, not "tomorrow": the sheet is read on the day it is for
    const forDay = tm.known ? dateWords(tm.session) + '’s tickets' : 'Tickets, session undated';
    $('orders-summary').textContent = forDay + ' · ' + (withOrders.length ? plural(withOrders.length, 'order') + (offered ? '' : ', ' + av.lead) : !DESK && model.tickets['setting-up'] ? 'none from bursts, ' + model.tickets['setting-up'] + ' setting up' : 'none') + (restricted.length ? ' · ' + restricted.length + ' withheld by the morning check' : '');
    const cb = data.cash_budget || {}, acct = data.account || {};
    const budget = clear($('budget'));
    budget.appendChild(el('strong', { text: cb.sentence || ('Model allocation: next-session tickets would commit ' + usd(cb.committed_usd, 0) + ' of the configured ' + usd(acct.equity, 0) + ' · ' + plain(cb.slots_used) + ' of ' + plain(cb.slots_max) + ' slots') }));
    if (isNum(cb.at_risk_usd)) budget.appendChild(d.createTextNode(' · ' + usd(cb.at_risk_usd, 0) + ' planned price-to-stop risk'));
    budget.appendChild(d.createTextNode(' · over the configured sizing assumptions, not a balance, settled cash or buying power'));
    restricted.forEach(b => budget.appendChild(el('p', { 'class': 'sc-note', text: b.ticker + ': ' + morningRefusal(model.byId['bursts:' + b.ticker]) })));
    // the cut's own reason already opens with "ticket withheld" when the stop
    // rule refused it, so the lead is dropped rather than said twice
    (cb.cut || []).forEach((c) => budget.appendChild(el('span', { 'class': 'sc-note',
      text: saysNoTicket(c.reason) ? c.ticker + ' — ' + c.reason : 'No ticket: ' + c.ticker + ' — ' + c.reason })));
    const sheet = clear($('orders-table'));
    const table = el('table', { 'class': 'sc-table sc-table--compact ss-orders', id: 'order-sheet' });
    table.appendChild(el('caption', { 'class': 'sc-sr-only', text: (tm.known ? dateWords(tm.session) + '’s orders' : 'The orders') + ' in Fidelity’s field order' }));
    table.appendChild(el('thead', null, el('tr', null, ['symbol', 'action', 'shares', 'type', 'stop (trigger)', 'limit', 'tif', 'then OTO sell stop', 'too extended over', 'planned risk'].map((h, i) => el('th', { scope: 'col', 'class': i >= 2 && i !== 3 && i !== 6 ? 'sc-num' : null, text: h })))));
    const body = el('tbody');
    const rows = offered ? withOrders.filter(b => restricted.indexOf(b) < 0) : [];
    rows.forEach((b) => {
      const o = b.plan.order_json, t = o.then || {};
      const name = el('button', { 'class': 'sc-signal-matrix__name', type: 'button', text: b.ticker, 'data-go': routeHash('bursts', 'bursts:' + b.ticker) });
      name.addEventListener('click', () => { pendingFocus = 'detail'; state.gesture = true; navigate(name.getAttribute('data-go')); });
      body.appendChild(el('tr', { 'data-ticker': b.ticker }, [
        el('th', { scope: 'row', 'class': 'sc-case' }, name), el('td', { text: String(o.action || '').toUpperCase() }),
        el('td', { 'class': 'sc-num', text: num(o.quantity) }), el('td', { text: words(o.order_type || '').toUpperCase() }),
        el('td', { 'class': 'sc-num', text: usd(o.stop_price) }), el('td', { 'class': 'sc-num', text: usd(o.limit_price) }),
        el('td', { text: String(o.time_in_force || '').toUpperCase() }), el('td', { 'class': 'sc-num', text: usd(t.stop_price) + ' ' + String(t.time_in_force || '').toUpperCase() }),
        el('td', { 'class': 'sc-num', text: usd(b.plan.skip_if_open_above) }), el('td', { 'class': 'sc-num', text: usd(b.plan.risk_usd) })
      ]));
    });
    if (!rows.length) body.appendChild(el('tr', { 'class': 'sc-empty' }, el('td', { colspan: '10', text: !offered && withOrders.length ? 'No orders offered: ' + av.reason : st && st.state === 'closed' ? 'No orders: the market was closed and the plans stand.' : regime === 'red' ? 'No orders: breadth is red.' : 'No orders for ' + (tm.known ? dateWords(tm.session) : 'the next session') + '.' })));
    table.appendChild(body);
    const committed = rows.reduce((a, b) => a + (b.plan.position_usd || 0), 0), risk = rows.reduce((a, b) => a + (b.plan.risk_usd || 0), 0);
    table.appendChild(el('tfoot', null, el('tr', null, el('td', { colspan: '10', text: plural(rows.length, 'order') + ' · ' + usd(committed, 0) + ' would be committed at the limits · ' + usd(risk, 0) + ' planned price-to-stop risk · ' + (isNum(acct.equity) && acct.equity ? (100 * committed / acct.equity).toFixed(1) : '—') + '% of the configured equity' }))));
    sheet.appendChild(table);
    // the sheet lists burst tickets only, so the buy-stop rule follows too
    if (rows.length) { sheet.appendChild(partFillNote()); sheet.appendChild(buyStopNote()); }
    rows.forEach(b => {
      const c = model.byId['bursts:' + b.ticker] || { status: '' };
      const words = earningsLine(c);
      if (words) sheet.appendChild(el('p', { 'class': 'sc-hint', 'data-earnings': b.ticker, text: b.ticker + ': ' + words }));
      const items = itemsLine(c);
      if (items) sheet.appendChild(el('p', { 'class': 'sc-hint', 'data-current-reports': b.ticker, text: b.ticker + ': ' + items }));
    });
    const notes = acct.notes || [];
    if (notes.length) sheet.appendChild(el('details', { 'class': 'sc-details' }, [el('summary', { text: 'the configured sizing assumptions this sheet follows' }), el('ul', { 'class': 'ss-notes' }, notes.map((n) => el('li', { text: n })))]));
  }

  // ---------------------------------------------------------------- the scan, as a disclosure
  // The closed matrix can contain tens of thousands of evidence nodes. Build
  // it only when opened, once per render; an update invalidates its old rows
  // even when the new publication has the same session or object identity.
  let scanRendered = false;
  function hydrateScan() {
    if (!loaded || !$('scan').open || scanRendered) return;
    renderScanRows(current);
    scanRendered = true;
  }
  function signalCell(c, vetoed) {
    const word = checkVerdict(c, vetoed), tone = VERDICT_SIGNAL[word];
    const info = reading.explain(c, (current.rules || {}).quality);
    return el('td', null, [el('span', { 'class': 'sc-signal' + (tone ? ' sc-signal--' + tone : '') }, [
      el('span', { 'class': 'sc-signal__glyph', 'aria-hidden': 'true', text: VERDICT_GLYPH[word] }),
      el('span', { 'class': 'sc-signal__label', text: word })]),
      el('details', { 'class': 'ss-signal-detail' }, [el('summary', { text: 'Read evidence' }),
        el('p', { text: 'Observed: ' + info.observed }), el('p', { text: 'Recorded rule: ' + info.rule }),
        el('p', { text: 'Original: ' + (c && c.display || 'not measured') + '. ' + (c && c.threshold || 'No rule recorded.') })])]);
  }
  // The candidate funnel is printed verbatim from the record's own block: the
  // run gave every discovered candidate one terminal stage and wrote the counts,
  // the labels and the sentence (src/funnel.py); the page adds no figure of its own.
  // The shape check one level in: every field the table, the sentence and the
  // matrix notes index into, and the row list whose stages name a label. A
  // block that fails any clause is absent as a whole; the page invents nothing
  // of it and crashes on nothing of it.
  function funnelBlock(data) {
    const fu = data && data.funnel;
    const plain = (o) => !!o && typeof o === 'object' && !Array.isArray(o);
    const count = (v) => Number.isInteger(v) && v >= 0;
    const counts = (o) => plain(o) && Object.keys(o).every((k) => count(o[k]));
    const rows = (r) => Array.isArray(r) && r.every((x) => plain(x) && typeof x.ticker === 'string' && typeof x.stage === 'string');
    const ok = plain(fu) && plain(fu.reaction) && plain(fu.anticipation) && counts(fu.reaction.stages) && counts(fu.anticipation.stages)
      && plain(fu.labels) && count(fu.reaction.discovered) && count(fu.anticipation.listed) && rows(fu.reaction.rows)
      && typeof fu.sentence === 'string' && fu.sentence.trim() !== '';
    return ok ? fu : null;
  }
  function renderFunnel(data) {
    const fu = funnelBlock(data), box = el('section', { 'class': 'ss-funnel', 'data-funnel': fu ? 'present' : 'absent' });
    box.appendChild(el('h3', { 'class': 'sc-eyebrow', text: 'where the candidates stopped' }));
    if (!fu) {
      box.appendChild(el('p', { 'class': 'sc-hint', 'data-funnel-note': '', text: 'This record does not carry a readable candidate funnel: where each candidate stopped was not archived by the rules that made it.' }));
      return box;
    }
    box.appendChild(el('p', { 'class': 'ss-funnel__sentence', 'data-funnel-sentence': '', text: fu.sentence }));
    const stages = Object.keys(fu.reaction.stages).concat(Object.keys(fu.anticipation.stages).filter((k) => !(k in fu.reaction.stages)));
    const rows = stages.filter((k) => (fu.reaction.stages[k] || 0) > 0 || (fu.anticipation.stages[k] || 0) > 0);
    const table = el('table', { 'class': 'sc-table ss-funnel__table', 'data-funnel-table': '' });
    table.appendChild(el('caption', { 'class': 'sc-sr-only', text: 'The candidate funnel: where the discovered reaction candidates and the listed anticipation setups ended, one terminal stage each, counted by the run; a ticket is the stage a candidate reached, not a stop.' }));
    table.appendChild(el('thead', null, el('tr', null, [el('th', { scope: 'col', text: 'stage' }), el('th', { scope: 'col', text: 'bursts' }), el('th', { scope: 'col', text: 'setups' })])));
    const tbody = el('tbody');
    // a count the block carries is printed as it is; a stage that is not one of
    // this family's is an empty cell, not an unreported one
    const cell = (v) => el('td', { 'class': 'ss-funnel__n', text: Number.isInteger(v) ? num(v) : '' });
    tbody.appendChild(el('tr', { 'data-funnel-row': 'discovered' }, [el('th', { scope: 'row', text: 'discovered bursts · listed setups' }), cell(fu.reaction.discovered), cell(fu.anticipation.listed)]));
    if (Number.isInteger(fu.reaction.potentially_usable) && fu.reaction.potentially_usable >= 0) tbody.appendChild(el('tr', { 'data-funnel-row': 'potentially_usable' }, [el('th', { scope: 'row', text: 'potentially usable: mechanical grade in the admitted band, no veto' + (Number.isInteger(fu.version) && fu.version >= 3 ? ', discovery admitted' : '') }), cell(fu.reaction.potentially_usable), cell(null)]));
    rows.forEach((k) => tbody.appendChild(el('tr', { 'data-funnel-row': k }, [
      el('th', { scope: 'row', text: text(fu.labels[k]) || words(k) }),
      cell(k in fu.reaction.stages ? fu.reaction.stages[k] : null), cell(k in fu.anticipation.stages ? fu.anticipation.stages[k] : null)
    ])));
    if (!rows.length) tbody.appendChild(el('tr', { 'data-funnel-row': 'none' }, [el('th', { scope: 'row', text: 'no candidate reached a gate' }), el('td', { 'class': 'ss-funnel__n', colspan: '2', text: 'none counted' })]));
    table.appendChild(tbody);
    box.appendChild(el('div', { 'class': 'sc-table-scroll' }, table));
    return box;
  }
  function renderScan(data) {
    scanRendered = false;
    const bursts = (data.bursts || []).filter((b) => b && b.ticker), trades = data.trades || [], body = clear($('scan-body')), run = data.run || {};
    const nCriteria = bursts.length && bursts[0].quality && bursts[0].quality.checks ? bursts[0].quality.checks.length : Object.keys(CRITERIA_SHORT).length;
    $('scan-summary').textContent = 'Everything the scan found · ' + (bursts.length ? plural(bursts.length, 'burst') : 'no burst');
    $('scan-lede').textContent = (funnelBlock(data) ? 'Where the candidates stopped, counted by the run; then every burst' : 'Every burst') + ' against its ' + nCriteria + ' recorded criteria. Read evidence for the observed value and rule; a name opens the full explanation above.' + (isNum(run.bursts) && run.bursts > bursts.length ? ' ' + bursts.length + ' of the ' + num(run.bursts) + ' bursts found are archived with their checks.' : '');
    const cm = data.closest_miss;
    if (cm && cm.sentence && !trades.length) body.appendChild(el('aside', { 'class': 'sc-callout sc-callout--core', id: 'closest-miss' }, [el('div', { 'class': 'sc-callout__label', text: 'closest miss' }), el('p', { 'class': 'sc-callout__figure', text: cm.sentence })]));
    body.appendChild(renderFunnel(data));
    if (!bursts.length) body.appendChild(empty('The scan found no burst.'));
    hydrateScan();
  }
  function renderScanRows(data) {
    const bursts = (data.bursts || []).filter((b) => b && b.ticker), trades = data.trades || [], body = $('scan-body'), run = data.run || {};
    if (!bursts.length) return;
    const nCriteria = bursts[0].quality && bursts[0].quality.checks ? bursts[0].quality.checks.length : Object.keys(CRITERIA_SHORT).length;
    const keys = Object.keys(CRITERIA_SHORT);
    const labels = {}; bursts.forEach((b) => ((b.quality || {}).checks || []).forEach((c) => { if (c && c.key && !labels[c.key]) labels[c.key] = c.label; }));
    // the stage of each ticker off the block's own rows, in a map with no prototype
    // so a ticker spelled like an Object property resolves to nothing
    const fu = funnelBlock(data), stageOf = Object.create(null);
    (fu ? fu.reaction.rows : []).forEach((r) => { stageOf[r.ticker] = r.stage; });
    const stopped = (t) => { const st = stageOf[t]; return fu && typeof st === 'string' && st && st !== 'ticket' ? ' · stopped at: ' + (text(fu.labels[st]) || words(st)) : ''; };
    body.appendChild(el('p', { 'class': 'sc-hint', id: 'scan-help', text: 'Jump to a criterion or swipe across. Keyboard: focus the table and use the arrow keys. Open Read evidence for the full measurements and recorded rule; select the stock for its rationale and source notes.' }));
    const scroll = el('div', { 'class': 'sc-table-scroll', 'data-sc-matrix-nav': '', tabindex: '0', role: 'region', 'aria-label': 'Every burst against the ' + nCriteria + ' criteria', 'aria-describedby': 'scan-help' });
    const table = el('table', { 'class': 'sc-table sc-signal-matrix', id: 'scan-table' });
    table.appendChild(el('caption', { 'class': 'sc-sr-only', text: 'Bursts found on ' + (run.session || '') + ' compared on this record’s ' + nCriteria + ' A-quality criteria. Green passes, amber is marginal, red fails or is vetoed, neutral was not measured.' }));
    const sortBtn = el('button', { 'class': 'sc-table__sort', type: 'button', text: 'grade · score' });
    const sortTh = el('th', { scope: 'col', 'class': 'is-sortable', 'aria-sort': 'descending' }, sortBtn);
    table.appendChild(el('thead', null, el('tr', null, [el('th', { scope: 'col', text: 'burst' })].concat(keys.map((k) => el('th', { scope: 'col', 'data-sc-label': CRITERIA_SHORT[k], text: labels[k] || words(k) }))).concat([sortTh]))));
    const tbody = el('tbody');
    bursts.forEach((b) => {
      const q = b.quality || {}, checks = {}; (q.checks || []).forEach((c) => { if (c && c.key) checks[c.key] = c; });
      const vetoes = q.vetoes || [];
      const tr = el('tr', { id: 'burst-' + b.ticker, 'data-ticker': b.ticker, 'data-score': isNum(b.score) ? String(b.score) : '' });
      const isTrade = trades.indexOf(b.ticker) >= 0;
      const name = el('button', { 'class': 'sc-signal-matrix__name', type: 'button', text: b.ticker, 'data-go': routeHash('bursts', 'bursts:' + b.ticker) });
      name.addEventListener('click', () => { pendingFocus = 'detail'; state.gesture = true; navigate(name.getAttribute('data-go')); });
      tr.appendChild(el('th', { scope: 'row' }, [name,
        el('span', { 'class': 'sc-signal-matrix__note', text: pct(b.gain_pct) + ' · ' + volumeTimes(b) + '× vol · ' + usd(b.close) + (b.scan === 'dollar' ? ' · $ scan' : '') })
      ]));
      keys.forEach((k) => tr.appendChild(signalCell(checks[k], (k === 'two_days' && vetoes.indexOf('up_days') >= 0) || (k === 'linearity' && vetoes.indexOf('not_linear') >= 0))));
      const miss = (q.checks || []).find((c) => c && !c.pass);
      const gradeNote = vetoes.length ? 'veto · ' + vetoList(vetoes, q) : q.reclass ? 'reclassified · ' + words(q.reclass) : miss ? 'first miss · ' + (miss.label || words(miss.key) || 'a check') : 'nothing missed';
      const gradeTone = b.grade === 'A+' || b.grade === 'A' ? 'brand' : 'neutral';
      tr.appendChild(el('td', { 'class': 'sc-signal-matrix__value' }, [chip((b.grade || '—') + (isNum(b.score) ? ' · ' + b.score.toFixed(1) : ''), gradeTone, true),
        el('span', { 'class': 'ss-grade-note', text: readerCoverage(b).label + ' · ' + gradeNote + (b.claude && b.claude.source === 'claude' && b.claude.agree === false ? ' · Claude lowered it' : '') + (isTrade ? ' · trade' : '') + stopped(b.ticker) })]));
      tbody.appendChild(tr);
    });
    table.appendChild(tbody);
    let dir = 'descending';
    function sort() {
      const rows = Array.from(tbody.children);
      rows.sort((a, b) => {
        const sa = a.dataset.score === '' ? -Infinity : +a.dataset.score, sb = b.dataset.score === '' ? -Infinity : +b.dataset.score;
        return dir === 'descending' ? sb - sa : sa - sb;
      });
      rows.forEach((r) => tbody.appendChild(r));
      sortTh.setAttribute('aria-sort', dir);
    }
    sortBtn.addEventListener('click', () => { dir = dir === 'descending' ? 'ascending' : 'descending'; sort(); });
    sort();
    scroll.appendChild(table);
    body.appendChild(scroll);
    body.appendChild(el('p', { 'class': 'sc-hint', text: 'Checklist only: green/pass meets that item’s recorded criterion; amber/partial is intermediate; red/fail is a weakness and red/veto an outright refusal. Not measured is unknown. None of these colours establishes a ticket, a fill or a profitable outcome.' }));
  }

  // ---------------------------------------------------------------- the record view
  function planRow(p, holdDays) {
    const words_ = PLAN_STATUS[p.status] || [words(String(p.status || '—')).toUpperCase(), 'neutral'];
    const row = el('article', { 'class': 'ss-plan', 'data-ticker': p.ticker, 'data-status': p.status || '' });
    row.appendChild(el('div', { 'class': 'ss-plan__row' }, [
      el('strong', { 'class': 'sc-case', text: p.ticker }), chip(words_[0], words_[1], true),
      el('span', { 'class': 'ss-plan__meta', text: 'day ' + plain(p.day) + (isNum(holdDays) ? ' of ' + plain(holdDays) : '') + ' · picked ' + dateMD(p.picked) + ' · ' + num(p.shares) + ' sh' })
    ]));
    const t = p.targets || {}, stop = isNum(p.current_stop) ? p.current_stop : p.stop, aim = isNum(t.high) ? t.high : null;
    // the bar runs from the stop to the aim; the entry marker is drawn only
    // while the entry still sits above the stop (a trailed stop can pass it),
    // and only for a plan the model walked from a known fill
    if (WALKED.indexOf(p.status) >= 0 && isNum(p.last_close) && isNum(stop) && aim !== null && aim > stop && isNum(t.low) && isNum(p.entry_ref)) {
      const pos = (v) => Math.max(0, Math.min(100, 100 * (v - stop) / (aim - stop)));
      const entryAbove = p.entry_ref > stop;
      const fig = el('figure', { 'class': 'sc-benchmark', style: '--sc-benchmark-position:' + pos(p.last_close).toFixed(1) + '%;' + (entryAbove ? '--sc-benchmark-reference:' + pos(p.entry_ref).toFixed(1) + '%;' : '') + '--sc-benchmark-band-start:' + pos(t.low).toFixed(1) + '%;--sc-benchmark-band-end:' + pos(t.high).toFixed(1) + '%' });
      fig.appendChild(el('figcaption', { 'class': 'sc-benchmark__head' }, [el('span', { 'class': 'sc-benchmark__label', text: 'last close · ' + dateShort(p.last_date) }), el('strong', { 'class': 'sc-benchmark__value', text: usd(p.last_close) })]));
      fig.appendChild(el('div', { 'class': 'sc-benchmark__track', 'aria-hidden': 'true' }, [el('span', { 'class': 'sc-benchmark__band' }), entryAbove ? el('span', { 'class': 'sc-benchmark__reference' }) : null, el('span', { 'class': 'sc-benchmark__point' })]));
      const scale = [['stop', stop], ['entry', p.entry_ref], ['aim', aim]].sort((a, b) => a[1] - b[1]);
      fig.appendChild(el('div', { 'class': 'sc-benchmark__scale', 'aria-hidden': 'true' }, scale.map((s) => el('span', { text: s[0] + ' ' + usd(s[1]) }))));
      fig.appendChild(el('p', { 'class': 'sc-benchmark__note', text: pct(p.unrealised_pct, 2) + ' from the ' + usd(p.entry_ref) + ' entry · band ' + usd(t.low) + '–' + usd(t.high) + ' · stop ' + usd(stop) + (entryAbove ? '' : ' (the stop has been trailed above the entry)') }));
      row.appendChild(fig);
    }
    row.appendChild(el('p', { 'class': 'sc-note ss-plan__instruction', text: p.instruction || '' }));
    if (p.status === 'uncertain') row.appendChild(el('p', { 'class': 'sc-hint', text: 'Uncertain: the bars cannot establish this fill, so the model holds no position here and scores none; it keeps its slot in the model allocation.' }));
    return row;
  }
  function tile(label, value, sub) {
    return el('div', { 'class': 'sc-tile' }, [el('div', { 'class': 'sc-tile__label', text: label }), el('div', { 'class': 'sc-tile__value sc-tile__value--sm', text: value }), el('div', { 'class': 'sc-tile__sub', text: sub })]);
  }
  // The one-minute bars that place a first-day fill (src/intraday.py,
  // record.replay()), named only for a record whose rules archive the rule:
  // rules.record.intraday_fill and the window in rules.intraday.
  function minuteBarWords(data) {
    const rules = (data || {}).rules || {}, policy = text((rules.record || {}).intraday_fill), minutes = (rules.intraday || {}).window_minutes;
    if (!policy) return '';
    return '; a first day the daily bar cannot place is read again from that session’s retained one-minute bars, which place a fill only inside the plan’s ' +
      (isNum(minutes) ? 'first ' + plain(minutes) + ' minutes' : 'entry window') + ' (rule ' + policy + ')';
  }
  function renderRecord(data) {
    const sc = data.scorecard || {}, card = clear($('record-card'));
    const settled = isNum(sc.settled) ? sc.settled : 0, minRead = sc.min_read, readable = sc.readable === true;
    const complete = sc.contract_version === 2, population = sc.population || {}, uncertain = sc.uncertain || 0;
    card.appendChild(el('div', { 'class': 'sc-card__head' }, [
      el('div', null, [el('h3', { text: 'Published model plans' }), el('p', { 'class': 'sc-hint', text: 'Published Burst and Anticipation plans. Personal selections never change this population; these are not your trading results.' })]),
      chip(readable ? 'readable' : 'not yet readable', readable ? 'neutral' : 'warn')
    ]));
    card.appendChild(el('p', { 'class': 'sc-note', 'data-scorecard-sample': '', text: readable
      ? num(settled) + ' settled plans in the rate denominator. Counts and modeled returns do not establish a trading edge.'
      : 'Small sample: ' + num(settled) + ' settled plans. Rates remain hidden until ' + plain(minRead) + ' settle; that threshold alone does not establish a trading edge.' }));
    if (!complete) card.appendChild(el('p', { 'class': 'sc-note', 'data-scorecard-legacy': '', text: 'Legacy scorecard: missing-observation coverage was not recorded, so the measured-plan total may be incomplete.' }));
    card.appendChild(el('dl', { 'class': 'sc-stat-strip sc-stat-strip--4 sc-stat-strip--instrument ss-scorecard-counts' }, [
      stat(complete ? 'published plans' : 'measured plans', num(sc.plans), 'retained tickets'),
      stat('resolved', num(sc.settled), 'scored result'),
      stat('open', num(sc.open), complete ? 'current bars' : 'as recorded'),
      stat('uncertain', num(uncertain), 'no rate')
    ]));
    card.appendChild(el('p', { 'class': 'sc-note', text: num(sc.wins) + ' wins · ' + num(sc.losses) + ' losses · ' + (isNum(sc.breakeven) ? num(sc.breakeven) : 'unknown') + ' breakeven among resolved plans.' }));
    card.appendChild(el('p', { 'class': 'sc-note', 'data-scorecard-accounting': '', text:
      num(sc.settled) + ' settled · ' + num(sc.open) + ' open · ' + num(uncertain) + ' uncertain · ' + num(sc.not_filled) + ' not filled · ' + num(sc.unreadable) + ' unreadable · ' + num(sc.unscored) + ' ended without a reconciled result' +
      (complete ? ' · ' + num(sc.pending) + ' awaiting first session · ' + num(sc.unmeasured) + ' missing or stale observations. Every retained ticket is counted once for each night it was issued: a setup issued again on a later night is a new ticket and is counted again, and a ticket a later run of the same session withdrew stays counted.' : '. Pending and missing observations: unknown.') }));
    const signedR = v => readable && isNum(v) ? (v > 0 ? '+' : '') + v.toFixed(2) : '—';
    card.appendChild(el('p', { 'class': 'sc-note', 'data-scorecard-rates': '' }, [
      el('strong', { text: 'Win rate ' + (readable && isNum(sc.win_rate) ? (100 * sc.win_rate).toFixed(0) + '%' : '—') + ' · Mean R ' + signedR(sc.avg_r) + ' · Median R ' + signedR(sc.median_r) }),
      el('br'), el('span', { text: num(sc.wins) + ' wins / ' + num(settled) + ' resolved plans, including breakeven. Mean and median use the same resolved plans.' })
    ]));
    const method = el('details', { 'class': 'sc-disclosure', 'data-scorecard-method': '' }, [el('summary', { text: 'Population and calculation' })]);
    const reasons = (sc.uncertain_reasons || []).filter(r => r && isNum(r.count) && r.words);
    if (uncertain || reasons.length) method.appendChild(el('p', { 'class': 'sc-note', id: 'scorecard-uncertain', text: num(uncertain) + ' uncertain, in no rate: ' + (reasons.length ? reasons.map(r => num(r.count) + ' ' + r.words).join('; ') : 'the bars could not establish the fill') + '.' }));
    method.appendChild(el('p', { 'class': 'sc-note', text: complete
      ? 'Signal sessions ' + population.from + ' through ' + population.through + ': the prior ' + plain(sc.sessions) + ' exchange sessions plus the current publication. ' + num(population.outside_window) + ' retained plans fall outside this window. New plans await their first session. Non-ticket setups and personal selections do not enter this population.'
      : 'This publication predates complete population accounting. Its archived counts are preserved.' }));
    if (population.at_capacity || population.problem) card.appendChild(el('p', { 'class': 'sc-note', 'data-scorecard-limit': '', text: 'Coverage limit: ' + (population.at_capacity ? 'the retained picks file is at capacity; earlier published plans may be absent. ' : '') + (population.problem || '') }));
    const basis = sc.input_basis || {};
    method.appendChild(el('p', { 'class': 'sc-note', 'data-scorecard-prices': '', text: 'Replay prices: ' + (basis.adjustment ? basis.adjustment + '-adjusted daily bars · ' + (basis.feed || 'feed unknown') : 'basis not recorded in this summary') + minuteBarWords(data) + '. Frozen original levels may differ after a later split; no automatic rebasing is inferred. Replay rules: ' + (sc.replay_rules_version || 'unknown') + '. Original plan rules and scan routes require their own publication; they are not inferred from current rules.' }));
    method.appendChild(el('p', { 'class': 'sc-note', text: 'SPY over matched entry-to-exit dates: ' + (readable ? pct(sc.spy_avg_pct, 2) : '—') + ' · ' + (isNum(sc.benchmark_pairs) ? num(sc.benchmark_pairs) + ' matched resolved plans' : 'pair count unknown') + '. A price comparison in percent, not portfolio performance or excess R. ' + (sc.note || '') }));
    method.appendChild(el('p', { 'class': 'sc-note', 'data-scorecard-booking': '', text: 'No fees, spread, slippage, tax or actual execution are measured. A stop first reached inside a session is booked at exactly the stop price, so a stop on the fill day is always exactly minus one R whatever that day’s low or close; only a session that opens at or under the stop is booked at its open. R is counted per ticket whatever its size, and whole-share sales make it depend on the share count (a one-share ticket sells whole at its half-sale), so a sum of R is not a sum of dollars. An expired unfilled order is not filled; an ended walk without reconciled sales remains unscored. R = 0 after the recorded two-decimal rounding is breakeven.' }));
    card.appendChild(method);
    card.appendChild(scorecardReading(data));
    card.appendChild(goLiveBlock(data));
    // fourteen nights of reliability, from nights[]: ok, degraded, closed, missing
    const nights = {}; (data.nights || []).forEach((x) => { if (x && x.session) nights[x.session] = x; });
    const end = (data.run || {}).expected_session || (data.run || {}).session;
    const cal = calendarOf(data);
    const days = cal && end ? cal.rows.filter((r) => r.session <= end).slice(-14).map((r) => r.session) : Object.keys(nights).sort().slice(-14);
    const counts = { ok: 0, degraded: 0, closed: 0, failed: 0, missing: 0 };
    const list = el('ol', { 'class': 'ss-nights', id: 'nights', 'aria-label': 'Recent recorded exchange sessions' }, days.map((iso) => {
      const nt = nights[iso], s = nt ? (counts[nt.status] !== undefined ? nt.status : 'ok') : 'missing';
      counts[s]++;
      return el('li', { 'class': 'ss-night is-' + s, 'data-session': iso, 'data-status': s, title: dateWords(iso) + ' · ' + s }, el('span', { 'class': 'sc-sr-only', text: dateWords(iso) + ' ' + s }));
    }));
    card.appendChild(el('div', { 'class': 'sc-eyebrow', style: 'margin-top:16px', text: cal ? 'the last fourteen exchange sessions' : 'recorded nights · calendar unknown' }));
    card.appendChild(list);
    card.appendChild(el('div', { 'class': 'ss-nights-key' }, [
      el('span', null, [el('i', { 'class': 'ss-night is-ok' }), counts.ok + ' ok']),
      el('span', null, [el('i', { 'class': 'ss-night is-degraded' }), counts.degraded + ' degraded']),
      el('span', null, [el('i', { 'class': 'ss-night is-closed' }), counts.closed + ' closed']),
      el('span', null, [el('i', { 'class': 'ss-night is-missing' }), (counts.missing + counts.failed) + ' missing'])
    ]));
  }
  // The scorecard read honestly (src/scorecard_reading.py): the record's own
  // sentences, verbatim, beside the scorecard's numbers, which it never moves.
  // A record from before the block, or one whose block is not readable, says so.
  function scorecardReading(data) {
    const block = data.scorecard_reading;
    const box = el('section', { 'class': 'ss-scorecard-reading', 'data-scorecard-reading': '', 'aria-label': 'The scorecard read honestly' },
      [el('div', { 'class': 'sc-eyebrow', style: 'margin-top:16px', text: 'the scorecard, read honestly' })]);
    const sentences = block && Array.isArray(block.sentences) ? block.sentences.filter((s) => typeof s === 'string' && s) : null;
    if (!block) {
      box.setAttribute('data-scorecard-reading', 'absent');
      box.appendChild(el('p', { 'class': 'sc-note', text: 'This record is from before the scorecard reading: distinct setups, model accounts and stop readings are not recorded with it.' }));
      return box;
    }
    if (!sentences || !sentences.length) {
      box.setAttribute('data-scorecard-reading', 'unreadable');
      box.appendChild(el('p', { 'class': 'sc-note', text: 'This record’s scorecard reading could not be read.' }));
      return box;
    }
    box.setAttribute('data-scorecard-reading', String(block.status || ''));
    sentences.forEach((s) => box.appendChild(el('p', { 'class': 'sc-note', 'data-scorecard-reading-sentence': '', text: s })));
    return box;
  }
  // The go-live gate the record computed (src/go_live.py): live or paper, and
  // each condition with what it has against what it needs, in its own words.
  function goLiveBlock(data) {
    const block = ((data && data.run) || {}).go_live;
    const box = el('section', { 'class': 'ss-go-live', 'data-go-live': '', 'aria-label': 'The go-live gate' },
      [el('div', { 'class': 'sc-eyebrow', style: 'margin-top:16px', text: 'the go-live gate' })]);
    const criteria = block && Array.isArray(block.criteria) ? block.criteria.filter((c) => c && typeof c.key === 'string') : null;
    if (!block) {
      box.setAttribute('data-go-live', 'absent');
      box.appendChild(el('p', { 'class': 'sc-note', text: 'This record is from before the go-live gate: its orders.json is paper only.' }));
      return box;
    }
    if (!criteria || !criteria.length || typeof block.sentence !== 'string') {
      box.setAttribute('data-go-live', 'unreadable');
      box.appendChild(el('p', { 'class': 'sc-note', text: 'This record’s go-live gate could not be read: treat its orders.json as paper only.' }));
      return box;
    }
    // live as orders.json reads the same block: ready, no reason left, every criterion met
    const live = block.ready === true && Array.isArray(block.reasons) && block.reasons.length === 0 && criteria.every((c) => c.met === true);
    box.setAttribute('data-go-live', live ? 'live' : 'paper');
    box.appendChild(el('p', { 'class': 'sc-note', 'data-go-live-sentence': '', text: block.sentence }));
    const list = el('ul', { 'class': 'sc-note' });
    criteria.forEach((c) => list.appendChild(el('li', { 'data-go-live-criterion': c.key,
      text: c.key.replace(/_/g, ' ') + ': ' + (c.met === true ? 'met' : 'not met') + (typeof c.detail === 'string' && c.detail ? ' (' + c.detail + ')' : '') })));
    box.appendChild(list);
    return box;
  }
  function renderRecordView(data) {
    const rules = data.rules || {}, holdDays = (rules.plan || {}).final_exit_day, window = (rules.record || {}).open_plan_sessions;
    const hold = clear($('hold-rows')), plans = data.open_plans || [], hint = $('hold-hint');
    if (hint) hint.textContent = 'Model plans from the last ' + (isNum(window) ? plain(window) : 'five') + ' sessions, walked from daily bars' + (text((rules.record || {}).intraday_fill) ? ', and from retained one-minute bars where a first day needs them,' : '') + ' by the published ticket’s own rules. SpicyStock does not know what you hold: if you took a plan, this is what its rules say next; if you did not, ignore its row. UNCERTAIN means the bars cannot say whether it filled.';
    if (!plans.length) hold.appendChild(empty('No open model plans. Nothing was picked in the last ' + (isNum(window) ? plain(window) : 'five') + ' sessions.'));
    plans.forEach((p) => { if (p && p.ticker) hold.appendChild(planRow(p, holdDays)); });
    renderRecord(data);
    renderHistoricalEvidence();
  }

  // ---------------------------------------------------------------- next
  // The one next action, and the surface the session-aware pass exists for:
  // it used to name the desk's 9:28 AM reminder at every hour of every day,
  // so a reader at eleven o'clock was told to act before a deadline ninety
  // minutes gone, on "tomorrow's" tickets, on the very day they were for.
  //
  // The order of refusal is publication, then the record's own safeguards,
  // then the clock -- timing narrows and never overrides, so a red night's
  // headline stays "no new longs" and the window's state is said beside it.
  function timingLine(tm, ph) {
    if (ph === 'unknown') return 'This record does not say which session its plans are for, so the page will not name a deadline for them.';
    const day = dateWords(tm.session), ends = timeET(tm.cutoff.toISOString());
    if (ph === 'ended') return 'The entry window for ' + day + ' ended at ' + ends + '; nothing here is an order to place now.';
    if (ph === 'open') return 'The scheduled entry window for ' + day + ' runs to ' + ends + '. This page reads the published record, not live prices: whether a trigger or a fill condition has been met is not verified here.';
    return 'The entry window for ' + day + ' opens at ' + timeET(tm.opens.toISOString()) + ' and runs to ' + ends + '.';
  }
  function cancelLine() {
    return 'If you submitted an order that did not fill, check or cancel it in your broker: SpicyStock places nothing and cancels nothing.';
  }
  function nextAction(data, s) {
    const result = nextActionCore(data, s), warning = inputWarning(data.run);
    if (SCStock.confirm && !demo && result[2] === 'orders') {
      const m = SCStock.confirm.summary(STAGES.flatMap((stage) => model.stages[stage]).filter((c) => c.status === 'ticket'));
      if (m.state === 'checked') result[1] = 'Morning check: ' + m.text + '. ' + result[1];
    }
    // the site's cover, banner and Method already carry the coverage sentence
    if (warning && DESK) result[1] += ' ' + warning;
    return result;
  }
  function nextActionCore(data, s) {
    // The same recorded ticket families used by the morning desk and stage
    // counts. An anticipation ticket remains a plan when no burst qualified.
    const orders = STAGES.reduce((count, stage) => count + model.tickets[stage], 0);
    const open = (data.open_plans || []).length, red = ((data.breadth || {}).regime || {}).verdict === 'red';
    if (blocked(s)) return ['Do not place these orders.', 'Wait for tonight’s run to publish, or check the run log. Nothing on this page is the next session’s plan.', 'stale'];
    const tm = av.timing, ph = av.phase, window = tm.window;
    const line = timingLine(tm, ph);
    const day = tm.known ? dateWords(tm.session) : null;
    const by_ = tm.prepareBy ? timeET(tm.prepareBy.toISOString()) : ORDERS_BY;
    // the record's own safeguards first, with the window's state beside them
    if (s.state === 'closed') return ['Plans unchanged. Check the open model plans.', s.sentence + ' ' + line, 'closed'];
    if (red) return ['No new longs.' + (open ? ' Review the open public-model plans.' : ' Wait for the next published scan.'), 'The recorded market filter refuses new entries. ' + (open ? 'Open model plans keep their recorded exit rules; they do not establish what you hold. ' : 'There are no open public-model plans in this record. ') + line, 'red'];
    if (ph === 'unknown') return ['Entry timing unavailable — research only.', line + ' Read the setups and the evidence; do not place an order from a page that cannot date it.', 'stale'];
    if (ph === 'ended') {
      return orders
        ? ['The entry window for ' + day + ' has ended.', 'The ' + plural(orders, 'ticket') + ' the record published for it ' + (orders === 1 ? 'stays' : 'stay') + ' readable as history, and ' + (orders === 1 ? 'is' : 'are') + ' no longer offered to place. ' + cancelLine(), 'ended']
        : ['The entry window for ' + day + ' has ended.', 'Nothing new was offered for it. ' + (open ? 'Review the open public-model plans and wait for the next run.' : 'Wait for the next published scan.'), 'ended'];
    }
    const waitingForReader = (data.bursts || []).some(b => ['A+', 'A'].includes(b.grade) && readerCoverage(b).state !== 'accepted');
    // What the ticket writes and what Fidelity is known to do with it, kept
    // apart: the OTO is the ticket's own form, the full-fill release is
    // Fidelity's stated rule, and whether Fidelity's ticket accepts this OTO --
    // or, when a burst ticket is among them, a buy stop at the last close --
    // is unconfirmed (knowledge/broker-fidelity.md).
    // a burst ticket whose buy stop is its own close: every one made before
    // plan.burst_trigger_rule; one made under close_plus_cushion sits above it
    const atClose = (data.bursts || []).some(b => (model.byId['bursts:' + b.ticker] || {}).status === 'ticket' && b.plan && b.plan.burst && isNum(b.plan.entry_ref) && b.plan.entry_ref <= b.plan.burst.close);
    const unconfirmed = 'Fidelity releases an OTO stop only when the buy fills in full, and whether Fidelity’s ticket accepts this OTO' + (atClose ? ', or a burst ticket’s buy stop at its last close,' : '') + ' is unconfirmed.';
    // Inside the window which price Fidelity compares a buy stop with is no
    // longer the question: once the stock trades at or over a burst ticket's
    // buy stop the order cannot be entered as written (broker-fidelity.md, U5).
    const unconfirmedOpen = 'Fidelity releases an OTO stop only when the buy fills in full, and whether Fidelity’s ticket accepts this OTO is unconfirmed.' + (model.tickets.bursts ? ' A burst ticket cannot be entered as written while the stock trades at or over its buy stop.' : '');
    if (!orders && waitingForReader) return ['No new burst ticket for ' + day + '.',
      'Mechanical A+/A candidates remain research only while accepted reader review is missing. This does not establish a setup failure. ' + (open ? 'Existing open model plans keep their recorded instructions. ' : '') + line, 'quiet'];
    if (ph === 'open') {
      return orders
        ? ['The entry window for ' + day + ' is in progress.', 'Review the ' + plural(orders, 'conditional ticket') + ' and each setup’s restrictions. If you submit an order, its sell stop is written as part of it (OTO): ' + unconfirmedOpen + ' Cancel any unfilled entry by the end of the ' + window + '. ' + line, 'orders']
        : ['Nothing new to place in ' + day + '’s window.', 'No setup qualified with a ticket. ' + line, 'quiet'];
    }
    if (orders) return ['Review ' + plural(orders, 'conditional ticket') + ' for ' + day + '.', 'If you choose to follow a plan, review its conditions and prepare before ' + by_ + '. Its sell stop is written as part of the order (OTO): ' + unconfirmed + ' Cancel an unfilled entry by the end of the ' + window + '. SpicyStock submits nothing. ' + line, 'orders'];
    if (open) return ['Nothing new to place for ' + day + '. Review the open public-model plans.', 'No setup qualified with a ticket tonight; the open model plans still carry their instructions. ' + line, 'quiet'];
    return ['No new entry offered for ' + day + '.', 'No setup qualified with a ticket and there are no open public-model plans. Come back after the next run. ' + line, 'quiet'];
  }
  function renderNext(data, s) {
    const n = nextAction(data, s);
    $('next-h3').textContent = n[0]; $('next-p').textContent = n[1];
    $('next').setAttribute('data-variant', n[2]);
  }

  // ---------------------------------------------------------------- footer
  function renderFooter(data) {
    const run = data.run || {}, uni = run.universe || {}, app = data.app || {};
    const foot = clear($('foot-line'));
    foot.appendChild(d.createTextNode('bars: Alpaca ' + String(run.feed || '').toUpperCase() + ', daily, ' + barBasis(run) + ', 16-minute holdback · universe: ' + (uni.source || '—') + ', ' + num(uni.size) + ' common stocks · graded by ' + (run.model || '—') + ' · rules ' + (app.rules_version || '—') + ' · run ' + (run.status || '—') + ' · '));
    if (run.run_id) { foot.appendChild(el('a', { href: 'https://github.com/' + REPO + '/actions/runs/' + run.run_id, target: '_blank', rel: 'noopener', text: 'run ' + run.run_id })); foot.appendChild(d.createTextNode(' · ')); }
    foot.appendChild(el('a', { href: RUNS_URL, target: '_blank', rel: 'noopener', text: 'dispatch' }));
    foot.appendChild(d.createTextNode(' · generated ' + (run.published_at ? timeET(run.published_at) : '—') + ' · paper prices, published daily bars, no slippage · not investment advice'));
    // the analyst's daily brief, when the evening wrote one beside the record
    BRIEF_FILES.forEach((f) => { foot.appendChild(d.createTextNode(' · ')); foot.appendChild(el('a', { href: f[0], 'data-brief': f[0], title: BRIEF_TITLE, text: f[1] })); });
  }

  // ---------------------------------------------------------------- live run log (optional; silent on failure)
  function liveRunLog() {
    const slot = $('runlog');
    if (!slot || !w.fetch) return;
    w.fetch(RUNS_API, { headers: { accept: 'application/vnd.github+json' } })
      .then((r) => (r && r.ok ? r.json() : null))
      .then((j) => {
        const run = j && j.workflow_runs && j.workflow_runs[0];
        if (!run || !run.status) return;
        const when = run.status === 'completed' ? run.updated_at : run.run_started_at || run.created_at;
        const word = run.status === 'completed'
          ? (run.conclusion === 'success' ? 'completed successfully' : words(run.conclusion) || 'completed (outcome unknown)')
          : words(run.status);
        const at = instant(when), dated = at ? ' on ' + dateWords(etParts(at).date) + ' at ' + timeET(when) : '';
        clear(slot);
        slot.appendChild(d.createTextNode('Latest evening workflow: ' + word + dated + '. A successful workflow may skip publication; check the record’s session above. '));
        slot.appendChild(el('a', { href: run.html_url || RUNS_URL, target: '_blank', rel: 'noopener', text: 'open log' }));
        slot.hidden = false;
      })
      .catch(() => { /* the static link stands */ });
  }

  // ---------------------------------------------------------------- the chooser
  // The chooser reaches EVERY stock in the record, which is what it is for --
  // so it is the one door that must say where the reader is going. A name the
  // stage's own lens hides is listed under its own heading, marked on the item
  // and ordered after the ones in the lens, because choosing it widens the
  // lens for that stock: saying so afterwards, once the page has already
  // moved, is telling the reader what happened rather than what will.
  function fillChooser(q) {
    const list = clear($('chooser-list')); let n = 0, away = 0, first = null, exact = null;
    STAGES.forEach((s) => {
      const items = model.stages[s].filter((c) => matches(c, q));
      if (!items.length) return;
      const lens = lensOf(s), inLens = items.filter((c) => lensPass(c, lens)), outside = items.filter((c) => !lensPass(c, lens));
      const group = (label, rows, out) => {
        if (!rows.length) return;
        list.appendChild(el('div', { 'class': 'sc-eyebrow ss-chooser__group', 'data-group': out ? 'outside' : 'in', text: label }));
        if (out) list.appendChild(el('p', { 'class': 'sc-hint ss-chooser__why', text: 'Choosing one of these shows every ' + (s === 'bursts' ? 'burst' : 'setup') + ' so it can be inspected; your ' + LENS_WORDS[lens] + ' lens is not changed for next time.' }));
        rows.forEach((c) => {
          n++; if (out) away++;
          const sw = statusWords(c.status);
          const b = el('button', { 'class': 'ss-chooser__item', type: 'button', 'data-id': c.id, 'data-in-lens': out ? 'false' : 'true',
            'aria-pressed': state.selected[s] === c.id ? 'true' : 'false' }, [
            el('b', { 'class': 'sc-case', text: c.ticker }),
            out ? el('em', { 'class': 'ss-chooser__away', text: 'outside the lens' }) : null,
            el('span', { text: pickReason(c) }), chip(sw[0], sw[1])
          ]);
          b.addEventListener('click', (e) => { e.preventDefault(); choose(c); });
          if (!first) first = b;
          if (c.ticker === q && (!exact || c.stage === state.stage)) exact = b;
          list.appendChild(b);
        });
      };
      const name = STAGE_NAME[s].toLowerCase();
      if (!outside.length) group(name + ' · ' + items.length, items, false);
      else {
        group(name + ' · ' + inLens.length + ' in the ' + LENS_WORDS[lens] + ' lens', inLens, false);
        group(name + ' · ' + outside.length + ' outside it', outside, true);
      }
    });
    $('chooser-status').textContent = n ? n + ' stock' + (n === 1 ? '' : 's') + (q ? ' match ‘' + q + '’' : ' in tonight’s record')
      + (away ? ', ' + away + ' of them outside the lens you are reading' : '') + (exact ? '; Enter opens ' + q + '.' : '; Enter chooses the first.')
      : 'No stock matching ‘' + q + '’ in tonight’s record.';
    return exact || first;
  }
  function openChooser() {
    const dlg = $('chooser');
    if (!dlg || !model) return;
    chooserOpener = d.activeElement;
    dlg.returnValue = '';
    $('chooser-search').value = '';
    fillChooser('');
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
    $('chooser-search').focus();
  }
  // Explicit inspection can reselect the remembered stock after a query or
  // background unfollow hides it. Ordinary route/store updates keep their lens.
  function revealExplicitCandidate(c) {
    readingReturn = null; $('method-return').hidden = true;
    const lens = lensOf(c.stage);
    if (!lensPass(c, lens)) {
      setLens(c.stage, 'all', false);
      pendingNotice = c.ticker + ' is outside the ' + LENS_WORDS[lens] + ' lens; showing every ' + (c.stage === 'bursts' ? 'burst' : 'setup') + ' so it can be inspected.';
    }
    setQuery('');
  }
  function choose(c) {
    const dlg = $('chooser');
    if (dlg.close) dlg.close('chosen'); else dlg.removeAttribute('open');
    revealExplicitCandidate(c);
    pendingFocus = 'explicit-detail'; state.gesture = true;
    navigate(routeHash(c.stage, c.id));
  }

  // ---------------------------------------------------------------- wiring (once)
  function wire() {
    if (SCStock.handoff) SCStock.handoff.onChange(() => {
      if (loaded && model && $('morning-desk')) SCStock.morning.render($('morning-desk'), current, av, model);
      else if (SCStock.handoffUI) SCStock.handoffUI.update();
    });
    SCStock.reader.onChange(async change => {
      if (!loaded || current !== change.data) return;
      if (change.state === 'complete') await recordObservations();
      if (current === change.data) refreshResearchViews();
    });
    SCStock.observations.onChange(() => {
      // A digest or fetch may settle after the window's DOM is disposed.
      if (!loaded || !model || !$('orders-summary')) return;
      SCStock.morning.render($('morning-desk'), current, av, model);
      refreshHome();
      if (SCStock.confirm) { renderMarketBar(current, st); renderNext(current, st); state.picksKey = null; if (state.view === 'explore') renderPicks(); reclockHead(); }
      reclockDetail(); renderTickets(current);
      if (comparePanels.length && state.pins.length === 2) reclockCompare();
    });
    if (HOME) {
      HOME.onChange(refreshHome);
      if (w.ResizeObserver) { const watch = new w.ResizeObserver(fitWorkspace); ['status-line', 'health', 'market-bar', 'decision-gates', 'compare-tray'].forEach((id) => { if ($(id)) watch.observe($(id)); }); }
    }
    if (SCStock.confirm) SCStock.confirm.onChange(() => {
      if (!loaded || !model || !$('orders-summary')) return;
      renderMarketBar(current, st); renderTickets(current); renderNext(current, st);
      state.picksKey = null;
      if (state.view === 'explore') renderPicks();
      reclockDetail(); reclockHead();
      if (comparePanels.length && state.pins.length === 2) reclockCompare();
    });
    $('scan').addEventListener('toggle', hydrateScan);
    // The clock, re-read where a page that was left alone comes back: a tab
    // brought forward, a window given focus, and a page the browser restored
    // from its back/forward cache -- which is served from a snapshot and would
    // otherwise show the words of whatever hour it was put away at.
    d.addEventListener('visibilitychange', () => { if (!d.hidden) reclock(); });
    w.addEventListener('focus', () => reclock());
    w.addEventListener('pageshow', () => reclock());
    const input = $('search');
    input.addEventListener('input', () => {
      state.query = input.value.trim().toUpperCase();
      if (model && state.view === 'explore') { renderPicks(); renderDetail(); }
    });
    $('search-form').addEventListener('submit', (e) => { e.preventDefault(); if (!model) return; const q = input.value.trim().toUpperCase(); if (q) resolveSearch(q); });
    $('pick-list').addEventListener('keydown', (e) => {
      const picks = Array.from($('pick-list').querySelectorAll('.ss-pick')), i = picks.indexOf(d.activeElement);
      if (i < 0) return;
      let j;
      if (e.key === 'ArrowDown' || e.key === 'ArrowRight') j = Math.min(picks.length - 1, i + 1);
      else if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') j = Math.max(0, i - 1);
      else if (e.key === 'Home') j = 0;
      else if (e.key === 'End') j = picks.length - 1;
      else return;
      e.preventDefault();
      picks[j].focus({ preventScroll: true });
      revealPick(picks[j]);
    });
    // the front page's arrows: up and down flip the chart, and run on from one list into the other
    if (HOME) $('stages').addEventListener('keydown', (e) => {
      const step = e.key === 'ArrowDown' ? 1 : e.key === 'ArrowUp' ? -1 : 0, row = d.activeElement && d.activeElement.closest && d.activeElement.closest('.ss-pick, .ss-peek');
      if (!step || !row || !model) return;
      const rows = STAGES.flatMap((s) => visible(s)), at = rows.findIndex((c) => c.ticker === (row.getAttribute('data-ticker') || row.getAttribute('data-peek')) && (c.stage === state.stage) === row.classList.contains('ss-pick'));
      e.preventDefault(); e.stopPropagation();
      if (rows[at + step]) flip(rows[at + step]);
    }, true);
    $('detail').addEventListener('focusin', (e) => {
      if (desktopCards() && e.target !== $('detail')) revealWithin(e.target, $('detail'), false);
    });
    $('choose-open').addEventListener('click', openChooser);
    const finder = $('find-stock');
    if (finder) finder.addEventListener('click', openChooser);
    const dlg = $('chooser'), cs = $('chooser-search');
    cs.addEventListener('input', () => { fillChooser(cs.value.trim().toUpperCase()); });
    cs.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); const first = fillChooser(cs.value.trim().toUpperCase()); if (first) first.click(); } });
    dlg.addEventListener('close', () => { if (dlg.returnValue !== 'chosen') { const back = chooserOpener && chooserOpener.focus ? chooserOpener : $('choose-open'); back.focus(); } chooserOpener = null; });
    dlg.addEventListener('click', (e) => { if (e.target === dlg && dlg.close) dlg.close('backdrop'); });
    // CSS owns pane sizing. Clear the old axis and reveal the chosen card once
    // at a breakpoint, never continuously during the reader's browsing.
    if (w.matchMedia) {
      const mq = w.matchMedia('(max-width: 720px)');
      const onBreak = () => { if (model && state.view === 'explore') { renderLens(state.stage); syncPaneMode(); revealSelectedPick(); } };
      if (mq.addEventListener) mq.addEventListener('change', onBreak);
      else if (mq.addListener) mq.addListener(onBreak);
    }
    w.addEventListener('resize', () => { if (model && state.view === 'explore') revealSelectedPick(); });
    // the comparison sheet: one teardown whichever way it was dismissed --
    // the Close button, Escape, or a press on the backdrop
    const cmp = $('compare');
    if (cmp) {
      cmp.addEventListener('close', afterCompareClose);
      cmp.addEventListener('click', (e) => { if (e.target === cmp) closeCompare(); });
    }
    // the saved setup's own sheet, dismissed the same three ways
    const sv = $('saved');
    if (sv) {
      sv.addEventListener('close', afterSavedClose);
      sv.addEventListener('click', (e) => { if (e.target === sv) closeSaved(); });
    }
    w.addEventListener('hashchange', () => applyRoute(parseHash(w.location.hash)));
  }

  // ---------------------------------------------------------------- the clock, re-read
  // A page left open crosses the deadline it is describing, so the answer is
  // re-read: on every render, when the tab becomes visible again, when the
  // window takes focus, when the browser restores the page from its back /
  // forward cache, and on a bounded tick while the tab is visible.
  //
  // What it does NOT do: re-render. The charts, the map, the lens, the
  // comparison, the saved sheet, the search box and the focus are all left
  // exactly where they are; only the surfaces whose words depend on the clock
  // are repainted, and only when the ANSWER changed. There is no countdown
  // and no cue that appears at the bell: a reader watching the page is told
  // the same thing a reader arriving is told.
  const CLOCK_TICK_MS = 30000;   // a bounded re-read while visible, not a countdown
  let clockTimer = null;
  function watchClock() {
    if (clockTimer) { w.clearInterval(clockTimer); clockTimer = null; }
    if (clockPinned) return;     // a pinned clock does not tick
    clockTimer = w.setInterval(() => { if (!d.hidden) reclock(); }, CLOCK_TICK_MS);
  }
  // the one re-reading. Returns true when something on the page changed.
  function reclock() {
    if (!loaded || !current || !current.run || clockPinned) return false;
    const next = availability(current, new Date());
    const same = av && next.phase === av.phase && next.pub.state === av.pub.state &&
      next.pub.chip === av.pub.chip && next.pub.sentence === av.pub.sentence && next.offered === av.offered;
    clockAt = next.at;
    av = next; st = av.pub; SCStock.state = st; SCStock.avail = av;
    // Market close can change this explanation without changing availability.
    const evaluationChanged = refreshDecisionEvaluation(current, next.at);
    SCStock.observations.clock(next.at);
    if (same) return evaluationChanged;
    // the clock-dependent surfaces, and nothing else: no chart is disposed, no
    // lens re-read, no comparison closed, no saved sheet dismissed, and the
    // detail's chart instance is left standing while the words beside it change
    renderStatus(current, st);
    SCStock.morning.render($('morning-desk'), current, av, model);
    renderMarketBar(current, st);
    renderTickets(current);
    renderNext(current, st);
    reclockDetail();
    renderFollowing();
    renderTray();
    if (comparePanels.length && state.pins.length === 2) reclockCompare();
    d.documentElement.setAttribute('data-ss-rendered', st.state);
    d.documentElement.setAttribute('data-ss-window', av.phase);
    return true;
  }
  SCStock.reclock = reclock;

  // The chosen stock's clock-dependent parts, in place. `renderDetail()` would
  // rebuild the whole panel and dispose the chart, which is exactly what a
  // reader mid-reading must not have happen; these three children carry every
  // word the clock touches (the decision summary's need item gives up its
  // part-fill note to a setting-up action bar only while the bar offers the
  // order).
  function reclockHead() {
    const head = $('detail') && $('detail').querySelector('.ss-detail__head'), c = model && state.stage ? model.byId[state.selected[state.stage]] : null;
    if (head && c) { repaint(head, () => detailHead(c)); syncPins(); }
  }
  function reclockDetail() {
    const box = $('detail'), c = model && state.stage ? model.byId[state.selected[state.stage]] : null;
    if (!box || !c) return;
    if (box.querySelector('.ss-levels')) repaint(box.querySelector('.ss-levels'), () => levelsRow(c));
    repaint(box.querySelector('.ss-decision'), () => decisionSummary(c));
    repaint(box.querySelector('.ss-action'), () => actionArea(c));
    repaint($('disc-plan'), () => discPlan(c));
  }
  // the comparison's fact table, whose ticket row says whether an order stands
  function reclockCompare() {
    const t = $('compare-table');
    if (!t) return;
    const a = model.byId[state.pins[0]], b = model.byId[state.pins[1]];
    if (a && b) repaint(t.parentNode, () => el('div', { 'class': 'sc-table-scroll ss-compare__facts' }, compareTable(a, b)));
  }
  // Swap a subtree for a freshly built one without taking the reader's place
  // with it: a disclosure that was open stays open, and whatever had focus is
  // found again by the attribute that identifies it.
  function repaint(node, build) {
    if (!node || !node.parentNode) return null;
    const held = node.contains(d.activeElement);
    const key = held ? focusKey(d.activeElement) : null;
    const wasOpen = node.tagName === 'DETAILS' ? node.open : null;
    // the broker notes' disclosure inside the subtree: one the reader opened
    // stays open in the replacement, read in document order
    const folds = Array.prototype.map.call(node.querySelectorAll('details[data-broker-notes]'), (x) => x.open);
    const next = build();
    node.parentNode.replaceChild(next, node);
    if (wasOpen !== null && 'open' in next) next.open = wasOpen;
    Array.prototype.forEach.call(next.querySelectorAll('details[data-broker-notes]'), (x, i) => { if (folds[i]) x.open = true; });
    if (!held) return next;
    // The control the reader was on may be the very one the clock withdrew --
    // a copy button on a window that closed is exactly that. Focus falls back
    // to the replacement itself rather than to the body, so the reader stays
    // where they were reading instead of at the top of the document.
    const back = (key && next.querySelector(key)) ||
      next.querySelector('summary, button, [href], input') || next;
    if (back.focus) {
      if (back === next && !next.hasAttribute('tabindex')) next.setAttribute('tabindex', '-1');
      back.focus({ preventScroll: true });
    }
    return next;
  }
  const FOCUS_KEYS = ['data-open', 'data-copy', 'data-follow', 'data-open-saved', 'data-pin', 'data-go', 'data-id', 'data-lens', 'data-sort'];
  function focusKey(node) {
    if (!node || !node.getAttribute) return null;
    for (let i = 0; i < FOCUS_KEYS.length; i++) {
      const a = FOCUS_KEYS[i];
      if (node.hasAttribute(a)) return '[' + a + '="' + String(node.getAttribute(a)).replace(/"/g, '\\"') + '"]';
    }
    return null;
  }

  // ---------------------------------------------------------------- check for updates
  // One control, beside the publication line it is about, that re-reads the
  // SAME static file the page booted from. It rescans nothing, grades nothing,
  // asks no provider, dispatches no workflow, sends no notification and polls
  // on no timer: a reader presses it, or it does not happen.
  //
  // The load is transactional. The bytes are parsed, held to the schema, the
  // run and the timing shape, and COMPARED against what is on screen before
  // anything is replaced; a record that is older than the one in front of the
  // reader is refused rather than applied backwards. Only the newest press
  // counts: an answer whose sequence is not the current one is dropped, so a
  // slow first response cannot land over a fast second.
  const UPDATE_SAID = {
    checking: 'Re-reading the published record…',
    unchanged: 'No newer record: this is still the published one.',
    older: 'The published file is for an earlier session than the one on screen, so it was not loaded. Nothing here changed.',
    failed: 'The published record could not be re-read. Nothing here changed.',
    timeout: 'The publication did not finish loading within 15 seconds. The existing record and your unsaved entries are still shown. Try again when ready.',
    invalid: 'The published file is not a record this page can read, so it was not loaded. Nothing here changed.'
  };
  const PUBLICATION_TIMEOUT_MS = 15000;
  let updateSeq = 0, updateBusy = false, updateSaid = '', updateOutcome = '', publicationAttempt = null;
  //: the bytes the page was last loaded from, so "unchanged" means the served
  //: file is identical and not merely stamped alike. A re-publish of the same
  //: session on later bars keeps its session, its published_at AND its rules
  //: digest, and moves only its numbers -- which is exactly the case a stamp of
  //: those fields cannot see, and one string comparison can. The bounded
  //: reader preserves BOM bytes and uses fatal UTF-8 decoding; accepted JSON
  //: therefore has a unique UTF-8 byte representation of this exact string.
  let rawRecord = null;
  // true when the served bytes are the record already on screen. Falls back to
  // re-serializing what is in memory for a page handed a record directly (a
  // test, a fixture), so the answer is exact either way.
  //
  // The cost of reading bytes rather than meaning: a re-publish that changed
  // only whitespace reads as a revision and is loaded. `report.write()` writes
  // one shape every time, so that is a re-run whose numbers came out the same
  // -- a re-render nobody is hurt by, and the price of never missing a
  // re-publish that DID move a number under an unchanged publish stamp.
  function sameBytes(raw) {
    if (rawRecord !== null) return raw === rawRecord;
    try { return !!current && raw === JSON.stringify(current); } catch (e) { return false; }
  }
  function renderRefresh() {
    const host = $('market-refresh');
    if (!host) return;
    // a clock re-reading repaints the bar around this control; a reader whose
    // finger is on the button keeps it
    const hadFocus = host.contains(d.activeElement);
    clear(host);
    // the control stays pressable while a check is in flight: a reader whose
    // first press is hanging must be able to try again, and the sequence number
    // below is what makes the newest answer the only one that can land
    const btn = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', type: 'button', id: 'check-updates',
      text: !loaded ? 'Retry publication' : updateBusy ? 'Checking…' : 'Check for updates', 'data-check': updateBusy ? 'busy' : '' });
    btn.addEventListener('click', checkUpdates);
    host.appendChild(btn);
    // at rest the control says what it does and nothing more; the outcome line
    // appears only once a check has actually answered
    btn.title = 'Re-reads the published record. Nothing is scanned or graded.';
    const line = el('p', { 'class': 'ss-refresh__said', id: 'refresh-said', role: 'status', 'aria-live': 'polite',
      'data-outcome': updateOutcome || null, text: updateSaid });
    if (!updateSaid) line.hidden = true;
    host.appendChild(line);
    if (hadFocus && !btn.disabled) btn.focus({ preventScroll: true });
  }
  function saidUpdate(outcome, message) {
    updateOutcome = outcome; updateSaid = message || UPDATE_SAID[outcome] || '';
    updateBusy = outcome === 'checking';
    renderRefresh();
  }
  function requestPublication(bustCache) {
    // One deadline spans headers and the entire bounded byte reader. Abort
    // superseded work, and still refuse late outcomes from a transport that
    // does not honour cancellation. Neither failure changes a loaded record.
    const seq = ++updateSeq;
    if (publicationAttempt) {
      publicationAttempt.controller.abort();
      w.clearTimeout(publicationAttempt.timer);
    }
    const attempt = { controller: new AbortController(), timer: null, timedOut: false, hadPublication: loaded };
    publicationAttempt = attempt;
    saidUpdate('checking', loaded ? null : 'Loading the published record…' + (DESK ? ' Saved private broker reports remain accessible.' : ''));
    const src = ((w.SCStock && w.SCStock.dataUrl) || 'reader.json');
    const url = bustCache ? src + (src.indexOf('?') >= 0 ? '&' : '?') + 'at=' + Date.now() : src;
    const deadline = new Promise((resolve, reject) => {
      attempt.timer = w.setTimeout(() => {
        attempt.timedOut = true;
        attempt.controller.abort();
        reject(new Error('Publication deadline exceeded.'));
      }, PUBLICATION_TIMEOUT_MS);
    });
    const reading = w.fetch(url, { cache: 'no-store', signal: attempt.controller.signal })
      .then(async response => {
        if (seq !== updateSeq || attempt.controller.signal.aborted) {
          if (response.body && !response.body.locked) await response.body.cancel().catch(() => {});
          throw new Error('Publication request was superseded.');
        }
        return SCStock.reader.read(response);
      });
    Promise.race([reading, deadline])
      .then(bytes => {
        if (seq !== updateSeq || attempt.controller.signal.aborted) return;
        const raw = SCStock.reader.decode(bytes);
        if (loaded) { applyUpdate(raw, bytes); return; }
        const { data, projection } = parsePublication(raw);
        bindRecoveryDigest(data, bytes, projection);
        // An injected clock is a pin; otherwise the page uses the real clock.
        render(data, w.SCStock.now ? new Date(w.SCStock.now) : null, null, projection);
        rawRecord = raw;
        SCStock.observations.bind(data, bytes, projection);
        saidUpdate('loaded', bustCache ? 'Publication loaded. Review its session and entry conditions.' : '');
      })
      .catch(() => {
        if (seq !== updateSeq) return;
        if (attempt.hadPublication) { saidUpdate(attempt.timedOut ? 'timeout' : 'failed'); return; }
        const kept = DESK ? '; your saved private reports are still available.' : '.';
        const message = attempt.timedOut
          ? 'The publication did not finish loading within 15 seconds. Retry when ready' + kept
          : 'The publication could not be read. Retry when ready' + kept;
        failed(message);
        saidUpdate(attempt.timedOut ? 'timeout' : 'failed', message);
      })
      .finally(() => {
        w.clearTimeout(attempt.timer);
        if (publicationAttempt === attempt) publicationAttempt = null;
      });
  }
  function checkUpdates() { requestPublication(true); }
  function parsePublication(raw) {
    const parsed = SCStock.reader.parse(raw, w.SCStock.dataUrl || 'reader.json'), next = parsed.data;
    if (!next || next.schema_version !== 2 || !next.run)
      throw new Error('Unsupported publication.');
    return parsed;
  }
  // the decision, with nothing replaced until every question is answered
  function applyUpdate(raw, bytes) {
    // identical bytes: nothing is parsed, nothing is rendered, and the
    // Following shelf is not asked to observe a session it already has
    if (sameBytes(raw)) { saidUpdate('unchanged'); refreshRecovery(); if (SCStock.confirm) SCStock.confirm.load(); return; }
    let next = null, projection = null;
    try { ({ data: next, projection } = SCStock.reader.parse(raw, w.SCStock.dataUrl || 'reader.json')); } catch (e) { saidUpdate(e instanceof SyntaxError ? 'failed' : 'invalid'); return; }
    if (!next || typeof next !== 'object' || next.schema_version !== 2 || !next.run ||
        !Array.isArray(next.bursts) || !next.run.session) { saidUpdate('invalid'); return; }
    if (timingFaults(next).length) { saidUpdate('invalid'); return; }
    const here = current && current.run ? current.run.session : null;
    const there = next.run.session;
    if (!here) { loadUpdate(raw, next, 'newer', 'A record loaded: ' + dateWords(there) + '.', projection, bytes); return; }
    if (there < here) { saidUpdate('older'); return; }
    // the same trading day, re-measured on later bars: a REVISION, not a new
    // session, and the word matters -- the reader's saved observations of that
    // date are revisions of it too, not a second day
    if (there === here) { loadUpdate(raw, next, 'revised', dateWords(there) + ' was re-published, so it was re-read: the same session on later bars, not a new one.', projection, bytes); return; }
    loadUpdate(raw, next, 'newer', 'A newer record loaded: ' + dateWords(there) + ' replaces ' + dateWords(here) + '.', projection, bytes);
  }
  // What a reader keeps across a load, and what they are TOLD they lost. The
  // record changes; the reader's own place in it, their private saves and
  // their preferences do not. A comparison pair is the one thing that cannot
  // survive: it was pinned from one published record and two names remapped
  // onto a different one would be a comparison nobody made.
  function loadUpdate(raw, next, outcome, message, projection, bytes) {
    const keep = {
      view: state.view, stage: state.stage, selected: Object.assign({}, state.selected),
      query: $('search') ? $('search').value : '', hash: String(w.location.hash || ''),
      pins: state.pins.slice(), scroll: w.pageYOffset || 0, sizeForm: openSizeForm(),
      savedOpen: savedOpen, comparing: !!(state.pins.length === 2 && $('compare') && $('compare').open)
    };
    bindRecoveryDigest(next, bytes, projection);
    render(next, clockPinned ? clockAt : null, keep, projection);
    rawRecord = raw;
    SCStock.observations.bind(next, bytes, projection);
    const lost = [];
    if (keep.pins.length) lost.push(keep.pins.length === 2 && keep.comparing
      ? 'The comparison was closed: a pinned pair belongs to the record it was pinned from.'
      : 'The pins were cleared: a pin belongs to the record it was made in.');
    if (keep.stage && keep.selected[keep.stage] && !(model.byId[keep.selected[keep.stage]]))
      lost.push('The stock you were on is not in this record.');
    saidUpdate(outcome, [message].concat(lost).join(' '));
  }
  // an open reference-size form, so a half-typed number survives the load
  function openSizeForm() {
    const form = d.querySelector('.ss-follow__form');
    if (!form) return null;
    const host = form.closest('[data-follow-id]'), input = form.querySelector('input');
    return host && input ? { id: host.getAttribute('data-follow-id'), value: input.value,
      focused: form.contains(d.activeElement) } : null;
  }
  function restoreSizeForm(want) {
    if (!want) return;
    const host = d.querySelector('[data-follow-id="' + String(want.id).replace(/"/g, '\\"') + '"]');
    const edit = host ? host.querySelector('[data-follow-action="edit"]') : null;
    if (!edit) return;
    edit.click();
    const input = host.querySelector('.ss-follow__form input');
    if (!input) return;
    input.value = want.value;
    if (want.focused) input.focus();
  }
  SCStock.checkUpdates = checkUpdates;
  SCStock.PUBLICATION_TIMEOUT_MS = PUBLICATION_TIMEOUT_MS;

  // ---------------------------------------------------------------- render
  function render(data, now, keep, projection) {
    helpUI.dismiss(false);
    if (current !== data) { readingReturn = null; $('method-return').hidden = true; }
    current = data; SCStock.data = data;
    SCStock.reader.attach(data, projection);
    demo = !!data.fixture;
    d.documentElement.setAttribute('data-ss-demo', demo ? 'true' : 'false');
    clockAt = now ? new Date(now) : new Date();
    clockPinned = !!now;
    copyRefused = null;
    loaded = true;
    // the bytes belong to the loader that read them; a record handed straight to
    // render() (a test, a fixture) has none, and `sameBytes()` says so
    rawRecord = null;
    av = availability(data, clockAt); st = av.pub; SCStock.state = st; SCStock.avail = av;
    model = buildModel(data); SCStock.model = model;
    SCStock.observations.reset(data, clockAt, clockPinned);
    SCStock.follow.setDemo(demo);
    invalidateFollow();
    unmountMap();
    closeCompare();
    disposeCompare();
    state.stage = null; state.selected = { bursts: null, 'setting-up': null }; state.query = ''; state.picksKey = null; state.pickContext = null; state.detailKey = null; state.notice = '';
    // a comparison belongs to one published record: a new one clears it, and
    // the lens the reader chose is re-read against the record now on screen
    state.pins = []; state.pinAsk = null;
    STAGES.forEach((s) => { state.lens[s] = stored[s]; });
    state.sort = stored.sort || 'rank';
    $('search').value = '';
    // An update check hands back the reader's place: the stage they were on,
    // the stock if the new record still carries it, and the ticker they had
    // typed. The lens and the chart's mode and range come out of this
    // browser's own store and were never the record's to reset. The pins are
    // NOT restored -- `loadUpdate()` says so out loud instead.
    if (keep) {
      if (keep.stage) state.stage = keep.stage;
      STAGES.forEach((s) => { const id = keep.selected && keep.selected[s]; if (id && model.byId[id]) state.selected[s] = id; });
      if (keep.query) { $('search').value = keep.query; state.query = keep.query.trim().toUpperCase(); }
    }
    renderStatus(data, st);
    SCStock.morning.render($('morning-desk'), data, av, model);
    renderMarketBar(data, st);
    renderDecisionGates(data);
    renderMethod(data);
    renderBreadth(data);
    buildStages();
    buildDatalist();
    renderTickets(data);
    renderScan(data);
    renderRecordView(data);
    renderNext(data, st);
    renderFooter(data);
    if (SCStock.confirm) SCStock.confirm.load();
    if (HOME) { homeSeen = null; HOME.load(); }
    const journal = $('research-journal');
    if (journal && SCStock.researchOutcomes) { if (journal.childElementCount < 2) journal.appendChild(SCStock.researchOutcomes.mount()); SCStock.researchOutcomes.update(data); }
    // one observation pass per loaded record, BEFORE the shelf is drawn, so
    // the card and the saved detail read the same saved history rather than
    // each re-deriving one from the record
    recoverEvidence().then(() => current === data ? recordObservations() : null).then(() => { if (current === data) refreshResearchViews(); });
    renderFollowing();
    followJump();
    renderTray();
    applyRoute(parseHash(keep && keep.hash ? keep.hash : w.location.hash), true);
    d.title = 'SpicyStock · ' + ((data.cover || {}).h1 || 'no verdict');
    if (w.SC && w.SC.reading && w.SC.reading.refresh) { try { w.SC.reading.refresh(); } catch (e) { /* optional */ } }
    d.documentElement.setAttribute('data-ss-rendered', st.state);
    d.documentElement.setAttribute('data-ss-window', av.phase);
    if (keep) { restoreSizeForm(keep.sizeForm); if (keep.scroll) w.scrollTo(0, keep.scroll); }
    watchClock();
    liveRunLog();
    const finder = $('find-stock');
    if (finder) finder.disabled = false;
    return st;
  }
  SCStock.render = render;

  function failed(message) {
    // A record that would not load erases nothing of the reader's own: the
    // saved setups are in this browser, not in the record, so the shelf still
    // reads and a bookmark into one still opens. `current` is a stub rather
    // than null so every reader of it -- the shelf, the saved sheet, its
    // chart -- has the shape it indexes into.
    current = { run: {}, app: {} };
    model = null; av = null; st = null;
    const finder = $('find-stock');
    if (finder) finder.disabled = true;
    SCStock.data = null; SCStock.avail = null; SCStock.model = null; SCStock.state = null;
    SCStock.reader.attach(current);
    SCStock.observations.reset(current);
    loaded = false;
    if (clockTimer) { w.clearInterval(clockTimer); clockTimer = null; }
    $('cover-h1').textContent = 'The record could not be read.';
    $('cover-dek').textContent = message;
    if ($('cover-review-box')) $('cover-review-box').hidden = true;
    clear($('status-slot')).appendChild(chip('no record', 'danger'));
    $('next-h3').textContent = 'Do not place any order from this page.';
    $('next-p').textContent = 'The published reader did not load; check the run log.';
    const noStages = el('div', { 'class': 'ss-picks__empty', 'data-empty': 'record', text: 'No record loaded: there are no stages to choose from.' });
    if (HOME) { STAGES.forEach((s) => clear(feedOf(s).querySelector('.ss-feed__head'))); feedOf('bursts').querySelector('.ss-feed__head').appendChild(noStages); }
    else clear($('stages')).appendChild(noStages);
    clear($('pick-list')).appendChild(el('div', { 'class': 'ss-picks__empty', 'data-empty': 'record', text: 'No record, no stocks.' }));
    clear($('detail')).appendChild(el('div', { 'class': 'ss-chart-empty', 'data-detail': 'error' }, [el('strong', { text: 'No record. ' }), 'The page could not read its publication, so there is nothing to explore. Check the run log; do not place any order from this page.']));
    $('picks-status').textContent = 'No record loaded.';
    $('orders-summary').textContent = 'Tomorrow’s tickets · none';
    $('scan-summary').textContent = 'Everything the scan found · no record';
    scanRendered = false;
    clear($('scan-body'));
    clear($('hold-rows')).appendChild(empty('No record loaded.'));
    renderFollowing(); followJump();
    const fl = $('following-list');
    if (fl && !fl.childElementCount) clear(fl).appendChild(el('div', { 'class': 'ss-following__empty', text: 'No record loaded, so nothing to observe.' }));
    clear($('record-card')).appendChild(empty('No record loaded.'));
    SCStock.morning.unavailable($('morning-desk'));
    applyRoute(parseHash(w.location.hash), true);
    d.documentElement.setAttribute('data-ss-rendered', 'error');
  }
  function boot() {
    if (toDesk(parseHash(w.location.hash))) return;   // before the record is downloaded, or it is downloaded twice
    loadPrefs();
    loadLens();
    loadDiscover();
    wire();
    // The method walkthrough (docs/app-method.js) reads no record: it is
    // mounted once, here, so it stands on the no-record page too. The
    // interval override is a test's, injected the way `now` and `dataUrl` are.
    if (SCStock.walkthrough && $('walkthrough-mount')) SCStock.walkthrough.mount($('walkthrough-mount'), { interval: SCStock.walkthroughInterval });
    SCStock.morning.unavailable($('morning-desk'));
    // what an earlier page saved lives in this browser alone; the older shell is its only reader
    const old = $('desk-link');
    try {
      if (old) old.hidden = !['spicystock:handoff:v1', 'spicystock:following:v1'].some((k) => { const v = JSON.parse(w.localStorage.getItem(k) || 'null'); return !!(v && Array.isArray(v.items) && v.items.length); });
    } catch (e) { /* no store to read: nothing was saved */ }
    requestPublication(false);
  }
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', boot); else boot();
})(window);
