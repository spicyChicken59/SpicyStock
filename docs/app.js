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

/* SpicyStock — the page. Renders docs/data.json (schema_version 2) as a small
   hash-routed application: the scan (the run's health, the market light, both
   lists and the chosen stock's chart), Market (Bonde's Market Monitor in
   full), Research (the studies) and Method (the walkthrough, the terms, the
   run). Charting, watchlists, sizing and trade tracking live in DeepVue and
   with the analyst, so nothing here sizes, saves or places an order.

   It computes one thing of its own: the status chip, from the record's session
   and the browser clock in ET, because a run that failed cannot say so itself.
   Every other number is printed from a field the run wrote. Two readings are
   re-read from archived fields, each held to its module and neither a
   decision: the five regime rules (regimeRules()) and whether a row without a
   plan is in the record's event registry (registryMatch()). Selection, stage
   and view are kept in the hash (#/explore/bursts/AAPL).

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
  // why an A-quality plan has no ticket, as the budget's cut kinds spell it (src/plan.py CUT_KINDS)
  const CUT_WORDS = { withheld: 'ticket withheld', slot_cap: 'beyond the slot cap', equity: 'beyond the configured equity', no_shares: 'no whole share', no_new_longs: 'no new longs' };
  const CUT_TONE = { withheld: 'warn', slot_cap: 'neutral', equity: 'neutral', no_shares: 'neutral', no_new_longs: 'neutral' };
  const vetoShort = (c) => { const q = c.row.quality || {}, v = q.vetoes || c.row.vetoes || [], two = (q.checks || []).find((x) => x && x.key === 'two_days'), n = two && two.values ? two.values.up_closes : null;
    return 'veto: ' + v.map((k) => (k === 'up_days' ? (isNum(n) ? n + ' rising closes into the burst' : 'rising closes into the burst') : k === 'not_linear' ? 'jagged run-up' : words(k))).join(', '); };
  const REGIME_TONE = { green: 'good', yellow: 'warn', red: 'danger' };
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
  const STAGES = ['bursts', 'setting-up'];
  const STAGE_NAME = { bursts: 'Bursts', 'setting-up': 'Setting up' };
  // The lenses: ways to narrow a stage, each a question asked of a field the
  // run wrote. `a` reads the archived grade against the record's own trade
  // grades; `ticket` is a fact about the record. Nothing here scans or grades.
  const FOUR_MIN_PRICE = 5;   // the 4% lens leaves out bursts that closed under this many dollars
  const LENSES = {
    bursts: [['a', 'A+ / A', 'the A and A+ grades this record archived and admitted: the 4% scan, or the dollar scan on a range-expansion, higher-volume day'],
      ['four', '4%', 'every burst the 4% scan found that closed at $' + FOUR_MIN_PRICE + ' or more, whatever its grade; the dollar scan’s own finds are under All'],
      ['all', 'All', 'every burst the scan archived'], ['ticket', 'Ticket', 'a ticket written into the published record']],
    'setting-up': [['all', 'All', 'every coil the anticipation scans admitted'], ['ticket', 'Ticket', 'a ticket written into the published record']]
  };
  const HOME = SCStock.home;   // docs/app-home.js: the light's numbers, the run's health, the scanner's levels
  const LENS_WORDS = { a: 'A-quality', four: '4% scan, $5 and up', all: 'all', ticket: 'with a ticket' };
  // Sorting is presentation. It is offered where the record measures the key
  // for every row (the bursts' own session), never invented for the coils.
  const SORTS = [['rank', 'rank', 'the run’s own order'], ['gain', 'gain', 'the session’s gain, largest first'], ['volume', 'volume', 'volume against the previous session, largest first']];
  // Which recorded check is anchored to which stretch of chart. A check whose
  // evidence the record carries no dates for -- linearity, the trend's age,
  // the run of up days -- is NOT here: its words are shown and the anchor is
  // said to be unavailable, rather than a convincing region being invented.
  const CHECK_ANCHOR = { consolidation: 'base', close_near_high: 'burst', range_expansion: 'burst', volume: 'burst', narrow_or_negative: 'prior' };
  const ANCHOR_WORDS = { base: 'Base', burst: 'Burst day', prior: 'Prior day', box: 'Box' };
  const VIEWS = ['explore', 'record', 'market', 'method'];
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
        sentence: 'The run has not published for ' + behind + ' sessions. Something is broken — check the run log; nothing below is current.' });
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
        const plans = 'What is below is ' + sessionWords + '’s scan, not a new one.';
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
          '. The calendar expected a session; check the run log.' });
    }
    if (!today && behind === 0 && run.status !== 'degraded') {
      return Object.assign(base, { state: 'closed', chip: 'market closed', tone: 'neutral',
        sentence: sessionWords + '’s scan stands; the market was closed on ' + dateWords(et.date) + ' on the recorded XNYS schedule. The next applicable session is ' + dateWords(cal.basis.applicable_session) + '.' });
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

  // ---------------------------------------------------------------- the two clocks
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
  const clockET = (hhmm, suffix) => { const m = /^(\d\d):(\d\d)$/.exec(String(hhmm || '')); if (!m) return null;
    const h = +m[1]; return ((h % 12) || 12) + ':' + m[2] + (suffix === false ? '' : (h < 12 ? ' AM' : ' PM') + ' ET'); };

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
    const run = data.run || {}, closed = run.session_state === 'closed';
    $('cover-h1').textContent = 'Scan for ' + dateWords(run.session);
    renderLight(data);
    const facts = clear($('market-facts'));
    // a chip qualifies the fact it sits beside; the masthead wears the run's own status
    const fact = (dt, text_, key, tag) => facts.appendChild(el('div', { 'data-fact': key }, [el('dt', null, [el('span', { text: dt }), tag || null]), text_ ? el('dd', { text: text_ }) : null]));
    const at = HOME.clockCT(run.published_at), tm = timingOf(data);
    fact('evening', dateWords(run.session) + (closed ? ' · closed on ' + dateWords(run.expected_session) : '') + ' · published ' + (at ? at + ' CT' : 'time not recorded') +
      (tm.known ? ' · for ' + dateWords(tm.session) : ''), 'data');
    if (!demo) {
      const m = SCStock.confirm.summary(STAGES.flatMap((s) => model.stages[s]).filter((c) => c.status === 'ticket'));
      fact('morning', m.text, 'morning', chip(m.word, m.tone));
    }
    [['bars', HOME.bars(run), 'bars'], ['Nasdaq list', HOME.directory(run, dateWords), 'directory']].forEach((x) =>
      fact(x[0], x[1].tone ? '' : x[1].text, x[2], x[1].tone ? chip(x[1].text, x[1].tone, true) : null));
    renderRefresh();
    const notice = clear($('demo-notice'));
    if (demo) notice.appendChild(el('div', { 'class': 'sc-notice ss-demo', role: 'note' }, [el('p', { text: 'Do not trade sample data · offline fixture ' + String(data.fixture) + '.' })]));
    notice.hidden = !demo;
  }

  // the light, the six numbers behind it, the rules that set it, and whether
  // the go-live gate still holds the night to paper: each a field the run wrote
  function renderLight(data) {
    const b = data.breadth || {}, reg = b.regime || {}, verdict = String(reg.verdict || 'unknown'), line = clear($('cover-regime'));
    const weak = HOME.unreliable(data);
    $('light').setAttribute('data-light', !weak && ['green', 'yellow', 'red'].indexOf(verdict) >= 0 ? verdict : 'unknown');
    if (weak) $('light').setAttribute('data-unreliable', ''); else $('light').removeAttribute('data-unreliable');
    line.appendChild(el('span', { 'class': 'ss-light__dot', 'aria-hidden': 'true' }));
    line.appendChild(el('strong', { 'class': 'ss-light__word', text: weak ? 'UNRELIABLE' : verdict.toUpperCase() }));
    line.appendChild(el('span', { 'class': 'ss-light__day', text: dateWords(b.date || (data.run || {}).session) }));
    const g = HOME.gate(data.run || {}), box = clear($('light-gate'));
    box.appendChild(chip(g.ready ? 'go-live ready' : 'paper only', g.ready ? 'good' : 'neutral'));
    if (g.criteria.length) box.appendChild(el('ul', { 'aria-label': 'Go-live gate' }, g.criteria.map((c) => el('li', { 'data-met': String(c.met), text: (c.met ? '✓ ' : '✗ ') + c.text }))));
    const nums = clear($('light-numbers'));
    HOME.numbers(b).forEach((n) => nums.appendChild(el('div', null, [el('dt', { text: n[0] }), el('dd', { text: n[1] })])));
    const why = clear($('light-why'));
    // the full-width row: the light's own line sits in an auto-width column and would widen with it
    if (weak) why.appendChild(el('span', { 'data-breadth-unreliable': '', text: weak.text }));
    (reg.reasons || []).forEach((r) => why.appendChild(el('span', { text: r })));
    why.appendChild(el('a', { 'class': 'sc-link--quiet', href: '#/market', text: 'All five rules' }));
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
  // ---------------------------------------------------------- the record's own bytes
  // Hashed once per load, so a companion file (the brief, the morning check) is
  // held to the record on screen and never to a look-alike.
  let bound = null;
  function bindRecord(data, bytes, projection) {
    bound = data;
    SCStock.canonicalHash = null;
    if (projection) { SCStock.canonicalHash = projection.canonicalSha; return; }
    if (!w.crypto || !w.crypto.subtle || !bytes) return;
    w.crypto.subtle.digest('SHA-256', typeof bytes === 'string' ? new TextEncoder().encode(bytes) : bytes).then((buf) => {
      if (bound !== data || !w.document) return;
      SCStock.canonicalHash = Array.from(new Uint8Array(buf), (n) => n.toString(16).padStart(2, '0')).join(''); refreshHome();
    }).catch(() => {});
  }
  function renderMethodLinks() {
    const box = clear($('method-links'));
    [['strategy.html', 'The full strategy, rule by rule', true], [RULE_SHEET_URL, 'Every rule in order'], [METHOD_URL, 'Whose number each rule is'], [RULEBOOK_URL, 'The grading rulebook']].forEach((l) =>
      box.appendChild(el('a', l[2] ? { 'class': 'sc-btn sc-btn--secondary sc-btn--sm', href: l[0], 'data-strategy-page': '', text: l[1] } : { 'class': 'sc-btn sc-btn--ghost sc-btn--sm', href: l[0], target: '_blank', rel: 'noopener', text: l[1] })));
    const topics = clear($('method-topics'));
    Object.entries(reading.terms).forEach(([key, term]) => topics.appendChild(el('details', { 'class': 'ss-method-topic', id: 'read-' + key }, [el('summary', { text: term[0] }), el('p', { text: term[1] })])));
  }
  function renderMethod(data) {
    renderStrip(data);
    const run = data.run || {}, a = (run.coverage || {}).acceptance || {}, reads = run.reads || {}, cost = run.reader_usage || {};
    const meta = clear($('run-meta'));
    const line = (t) => meta.appendChild(el('li', { text: t }));
    line('Prices are Alpaca’s daily bars, ' + barBasis(run) + '. No second source cross-checks them.');
    if (isNum(a.ready_stocks) && isNum(a.intended_stocks)) line(num(a.ready_stocks) + ' of ' + num(a.intended_stocks) + ' stocks had a usable bar for the session.' +
      (a.ready_stocks < a.intended_stocks ? ' The rest are unknown, not misses.' : ''));
    else line('How many stocks had usable bars was not recorded.');
    if (isNum(reads.requested) && reads.requested > 0) line('An AI model (' + (run.model || 'not recorded') + ') read ' + num(reads.done || 0) + ' of ' + num(reads.requested) + ' charts. It may lower a grade and never raise one.' +
      (isNum(cost.input_tokens) && isNum((cost.tokens || {}).output) ? ' ' + num(cost.input_tokens) + ' tokens in, ' + num(cost.tokens.output) + ' out.' : ''));
    if (isNum(run.elapsed_seconds)) line('The scan took ' + num(Math.round(run.elapsed_seconds)) + ' seconds.');
    (run.problems || []).forEach((p) => { if (p && PROBLEMS[p.kind]) line(PROBLEMS[p.kind]); });
    if (run.run_id) {
      const li = el('li', null, [el('a', { href: 'https://github.com/' + REPO + '/actions/runs/' + run.run_id, target: '_blank', rel: 'noopener', text: 'The run log for this record' }), d.createTextNode(' · '), el('a', { href: RUNS_URL, target: '_blank', rel: 'noopener', text: 'every evening run' })]);
      meta.appendChild(li);
    } else meta.appendChild(el('li', null, [el('a', { href: RUNS_URL, target: '_blank', rel: 'noopener', text: 'The evening runs on GitHub' })]));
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
    const weak = HOME.unreliable(data);
    regime.appendChild(el('div', { 'class': 'sc-callout__figure' }, [weak ? chip('UNRELIABLE', 'neutral', true) : chip(verdict.toUpperCase(), REGIME_TONE[verdict] || 'neutral', true), el('span', { text: sizeWords })]));
    if (weak) regime.appendChild(el('p', { 'class': 'sc-hint', 'data-breadth-unreliable': '', text: weak.text }));
    regime.appendChild(el('ul', null, (reg.reasons || []).map((r) => el('li', { text: r }))));
    const evaluated = regimeRules(b);
    if (evaluated) regime.appendChild(evaluated);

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
      null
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
    const own = c.stage === 'bursts' && !c.plan ? HOME.levels(c) : null;
    if (own && isNum(own.stop)) { o.stop = own.stop; o.trigger = own.trigger; o.entryLow = own.trigger; o.entryHigh = own.limit; }
    // Focus may end before the signal: never label its last candle a burst.
    if (c.stage === 'bursts') o.burstIndex = idxOf(series, signalDate(c));
    if (series.length && c.series.length && series[series.length - 1].date !== c.series[c.series.length - 1].date) o.futureSlots = 0;
    o.mode = prefs.mode; o.closeLine = prefs.closeLine; o.gutterLabels = true; o.head = false;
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
  function statusWords(status) {
    if (CUT_WORDS[status]) return [CUT_WORDS[status], CUT_TONE[status] || 'neutral'];
    return STATUS_WORDS[status] || [words(status || 'no ticket'), 'neutral'];
  }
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
  function lensPass(c, lens) {
    if (lens === 'a') return aQuality(c);
    if (lens === 'four') return c.row.scan !== 'dollar' && isNum(c.row.close) && c.row.close >= FOUR_MIN_PRICE;
    if (lens === 'ticket') return c.status === 'ticket';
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
  // lens, search and selection live in the hash and this browser's own store
  const state = { view: 'explore', stage: null, selected: { bursts: null, 'setting-up': null }, query: '', notice: '', picksKey: null, pickContext: null, detailKey: null, gesture: false,
    lens: { bursts: null, 'setting-up': null }, sort: 'rank', pins: [], pinAsk: null };
  let current = null, model = null, st = null, pendingNotice = '', pendingFocus = '', chooserOpener = null;
  //: whether a record is on screen; `failed()` leaves `current` a stub.
  let loaded = false;
  //: the clock the page is reading. Injected (SCStock.now, or a Date handed to
  //: render) so a test pins an instant; when it is injected, the page does not
  //: move it on its own -- a pinned clock that ticked would be no pin at all.
  let clockAt = null, clockPinned = false;
  let demo = false;   // the record is a pipeline-written fixture over a synthetic market
  // Old one-page anchors, and the views since retired: each lands on what replaced it.
  const LEGACY = {
    hold: { view: 'record' }, record: { view: 'record' }, breadth: { view: 'market' }, method: { view: 'method' },
    orders: { view: 'explore', stage: 'setting-up' }, scan: { view: 'explore', open: 'scan' }, 'scan-details': { view: 'explore', open: 'scan' },
    'closest-miss': { view: 'explore', open: 'scan' }, tomorrow: { view: 'explore', stage: 'bursts' }, trades: { view: 'explore', stage: 'bursts' },
    alerts: { view: 'explore', stage: 'setting-up' }, 'also-quiet': { view: 'explore', stage: 'setting-up' }, cover: { view: 'explore' }, main: { view: 'explore' }, next: { view: 'explore' },
    following: { view: 'explore' }
  };
  function parseHash(hash) {
    hash = String(hash || '').replace(/^#/, '');
    if (!hash || hash === '/') return { view: 'explore' };
    if (hash.charAt(0) === '/') {
      const parts = hash.split('/').filter(Boolean).map((p) => { try { return decodeURIComponent(p); } catch (e) { return p; } });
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
  function applyRoute(route, first) {
    helpUI.dismiss(false);
    const previousView = state.view;
    state.view = VIEWS.indexOf(route.view) >= 0 ? route.view : 'explore';
    if (!model) { showView(false); return; }
    state.notice = route.unknown ? 'There is no ' + route.unknown + ' on this page; showing ' + (route.view === 'explore' ? 'the scan' : cap(route.view)) + '.' : pendingNotice;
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
      // A route that names a stock the reader is not already on is a request to
      // inspect it: when the lens hides it the lens widens, says so, and is not
      // stored. A route over the stock already chosen is a re-render and widens nothing.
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
    if (w.location.hash !== canon && w.history && w.history.replaceState) { try { w.history.replaceState(null, '', canon); } catch (e) { /* a file: URL may refuse */ } }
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
  }

  // ---------------------------------------------------------------- the front page's two lists
  // One list is the working one (#pick-list, with its filters); the other shows
  // the same rows under its own remembered filter. Choosing a row there makes
  // that list the working one, in place.
  const feedOf = (stage) => $('stages').querySelector('[data-feed="' + stage + '"]');
  let peekKey = null, refocus = false;
  // What is particular to this stock, and only that: a published ticket the
  // levels stopped, a veto, a known deal, a filing or a report date. A rule
  // that holds for every stock tonight is the light's to say, once, at the top.
  function rowWhy(c) {
    const event = c.deal || (c.plan || {}).event_risk, bits = [];
    if (event && event.blocked) bits.push('known deal');
    else if (c.status === 'withheld') bits.push(/past his 4% line/.test(c.reason) || HOME.levels(c).noStop ? 'stop is over 4% away' : c.reason.replace(/^ticket withheld:\s*/, ''));
    else if (c.status === 'vetoed') bits.push(vetoShort(c));
    else if (CUT_WORDS[c.status] && c.status !== 'no_new_longs') bits.push(CUT_WORDS[c.status]);
    return cap(bits.concat(HOME.flags(c, current)).join(' · '));
  }
  function rowBody(c) {
    const l = HOME.levels(c), b = c.row, burst = c.stage === 'bursts';
    const setup = burst ? pct(b.gain_pct) + ' · ' + volumeTimes(b) + '× vol' : plain(b.quiet_days) + ' quiet days';
    const lead = burst ? c.grade || '—' : (b.setups || []).join(' · ') || 'quiet';
    const why = rowWhy(c), told = [c.status === 'ticket' ? chip('ticket', 'good') : null, morningChip(c)].filter(Boolean);
    return [
      el('span', { 'class': 'ss-pick__row' }, [
        el('span', { 'class': 'ss-pick__ticker sc-case', text: c.ticker }),
        el('span', { 'class': 'ss-pick__setup' }, [el('b', { text: lead }), ' ', el('small', { text: setup })]),
        el('span', { 'class': 'ss-pick__num', 'data-level': 'trigger', text: usd(l.trigger) }),
        el('span', { 'class': 'ss-pick__num', 'data-level': 'stop', text: HOME.stopWords(l) })]),
      told.length || why ? el('span', { 'class': 'ss-pick__reason' }, told.concat([told.length && why ? ' ' : '', why])) : null].filter(Boolean);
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
    if (ws && !$('view-explore').hidden) ws.style.setProperty('--ss-top', Math.round(ws.getBoundingClientRect().top + w.scrollY) + 'px');
  }
  // choose a row and keep the keyboard on it, so the arrow keys flip the chart
  function flip(c) {
    refocus = true;
    const hash = routeHash(c.stage, c.id);
    try { if (w.location.hash !== hash) w.history.replaceState(null, '', hash); } catch (e) { /* a file: URL may refuse */ }
    applyRoute(parseHash(hash));
  }
  // what the brief and the morning file add to a row; a change redraws the lists and the levels
  const homeKey = () => JSON.stringify(STAGES.map((s) => model.stages[s].slice(0, 40).map((c) => [HOME.levels(c).stop, HOME.levels(c).source, (SCStock.confirm.of(c) || {}).decision])));
  let homeSeen = null;
  function refreshHome() {
    if (!loaded || !model || !$('stages')) return;
    const key = homeKey();
    if (key === homeSeen) return;
    homeSeen = key; state.picksKey = null;
    renderMarketBar(current, st);
    if (state.view !== 'explore') { state.detailKey = null; return; }
    renderPicks();
    const c = model.byId[state.selected[state.stage]], box = $('detail');
    if (!c) return;
    if (!c.plan && HOME.levels(c).source === 'derived' && !box.contains(d.activeElement)) { state.detailKey = null; renderDetail(); return; }
    repaint(box.querySelector('.ss-detail__head'), () => detailHead(c)); syncPins();
    repaint(box.querySelector('.ss-levels'), () => levelsRow(c));
  }
  // the chosen stock's prices in one line above its chart
  function levelsRow(c) {
    const l = HOME.levels(c), why = rowWhy(c), m = demo ? null : SCStock.confirm.of(c);
    const cell = (label, key, value, small) => el('div', { 'data-level': key }, [el('dt', { text: label }), el('dd', null, [value, small ? ' ' : null, small ? el('small', { text: small }) : null])]);
    return el('div', { 'class': 'ss-levels', 'data-levels': l.source }, [
      el('dl', null, [cell('close', 'close', usd(c.row.close)), cell('trigger / pivot', 'trigger', usd(l.trigger)), cell('limit', 'limit', usd(l.limit)),
        cell('stop', 'stop', l.noStop ? 'none inside 4%' : usd(l.stop), l.noStop ? '' : isNum(l.pct) ? l.pct.toFixed(2) + '%' : ''),
        m ? cell('morning check', 'morning', m.word, m.why || '') : null]),
      why || l.source === 'derived' ? el('p', { 'class': 'ss-levels__why', text: (why ? sentence(why) + ' ' : '') + (l.source === 'derived' ? 'No ticket: these are the scan’s own levels.' : '') }) : null]);
  }

  // ---------------------------------------------------------------- Explore: the stages
  function buildStages() {
    STAGES.forEach((s) => {
      const n = model.stages[s].length;
      const btn = el('button', { 'class': 'ss-stage', type: 'button', 'data-stage': s, 'data-count': String(n), 'aria-pressed': 'false', 'aria-controls': 'workspace' }, [
        el('span', { 'class': 'ss-stage__name', text: STAGE_NAME[s] }),
        el('span', { 'class': 'ss-stage__count' }, [d.createTextNode(String(n)), el('small', { text: n === 1 ? 'stock' : 'stocks' })])]);
      btn.addEventListener('click', () => { state.gesture = true; navigate(routeHash(s, state.selected[s])); });
      clear(feedOf(s).querySelector('.ss-feed__head')).appendChild(btn);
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
  // this morning's go or cancel on a ticket; a check still to come is said once, in the strip
  function morningChip(c) {
    const m = demo ? null : SCStock.confirm.of(c);
    if (!m || m.decision === 'pending') return null;
    const out = chip(m.word, m.tone);
    out.setAttribute('data-morning-decision', m.decision);
    if (m.why) out.title = m.why;
    return out;
  }
  function pickItem(c) {
    const row = el('button', { 'class': 'ss-pick', type: 'button', 'data-id': c.id, 'data-ticker': c.ticker, 'data-status': c.status, 'data-rank': String(c.rank), 'aria-pressed': 'false', 'aria-controls': 'detail', tabindex: '-1' }, rowBody(c));
    if (c.deal) row.setAttribute('data-deal', c.deal.status);
    row.addEventListener('click', () => { state.gesture = true; navigate(routeHash(c.stage, c.id)); });
    row.addEventListener('focus', () => { d.querySelectorAll('#pick-list .ss-pick').forEach((p) => { p.tabIndex = p === row ? 0 : -1; }); });
    // the Compare toggle is a sibling of the selection button: pinning must not choose the stock
    return el('div', { 'class': 'ss-pick-item', role: 'listitem' }, [row, el('div', { 'class': 'ss-pick__tools' }, [pinButton(c, 'card')])]);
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
  function renderLens(stage) {
    const host = $('lens');
    const held = host.contains(d.activeElement) ? focusKey(d.activeElement) : null;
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
  // a lens with nothing in it says which lens, and offers one way out
  function emptyLens(stage, lens) {
    const box = el('div', { 'class': 'ss-picks__empty', 'data-empty': 'lens', 'data-lens': lens });
    const total = model.stages[stage].length, noun = stage === 'bursts' ? 'burst' : 'setup';
    box.appendChild(el('p', { text: lens === 'a' ? 'No ' + noun + ' tonight is graded ' + model.tradeGrades.join(' or ') + '.' : lens === 'ticket' ? 'No ' + noun + ' carries a ticket tonight.' : 'No ' + noun + ' matches this filter tonight.' }));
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
    box.appendChild(el('p', { text: why }));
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
  function renderCopy() {
    const both = STAGES.flatMap((s) => lensed(s)).map((c) => c.ticker), key = STAGES.map((s) => visible(s).map((c) => c.ticker).join()).join('|') + '|' + both.join(), host = $('copy-tickers');
    if (key === copyKey && host.childElementCount) return;   // a repaint must not swallow "Copied"
    copyKey = key;
    clear(host).append(SCStock.confirm.copyButton('both', 'Copy both lists', both));
    STAGES.forEach((s) => {
      const head = feedOf(s).querySelector('.ss-feed__head'), old = head.querySelector('[data-copy-tickers]');
      if (old) old.remove();
      head.appendChild(SCStock.confirm.copyButton(s, 'Copy', visible(s).map((c) => c.ticker)));
    });
  }
  function renderPicks() {
    const stage = state.stage, list = model.stages[stage], q = state.query, host = $('pick-list');
    const lens = lensOf(stage), inLens = lensed(stage), shown = visible(stage), key = picksKey();
    placeFeeds();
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
    renderCopy();
    renderPeek();
    syncPins();
    let status;
    if (!list.length) status = 'Nothing in ' + STAGE_NAME[stage] + ' tonight.';
    else if (!inLens.length) status = 'No ' + (stage === 'bursts' ? 'burst' : 'setup') + ' matches the ' + LENS_WORDS[lens] + ' lens; ' + plural(list.length, 'stock') + ' in ' + STAGE_NAME[stage] + '.';
    else if (q) status = shown.length + ' of ' + inLens.length + ' match ‘' + q + '’' + (shown.length ? '; Enter chooses the first.' : '.');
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
    const box = el('div', { 'class': 'ss-chart-empty', 'data-detail': 'empty' }), total = model.stages[stage].length;
    if (total && !lensed(stage).length) {
      box.setAttribute('data-detail', 'lens');
      box.appendChild(el('strong', { text: 'Nothing matches the ' + LENS_WORDS[lensOf(stage)] + ' lens. ' }));
      box.appendChild(d.createTextNode('All ' + plural(total, 'stock') + ' in ' + STAGE_NAME[stage] + ' are still in the record.'));
      return box;
    }
    box.appendChild(el('strong', { text: total ? 'Choose a stock to see its chart.' : 'Nothing in ' + STAGE_NAME[stage] + ' tonight.' }));
    return box;
  }
  function detailHead(c) {
    const b = c.row, last = (current.run || {}).session || null, chips = [];
    if (c.grade) chips.push(chip(c.grade + (isNum(c.score) ? ' · ' + c.score.toFixed(1) : ''), 'brand', true));
    if (c.stage === 'setting-up') (b.setups || []).forEach((s) => chips.push(chip(String(s), 'neutral', true)));
    if (c.status === 'ticket') chips.push(chip('ticket', 'good'));
    const go = morningChip(c); if (go) chips.push(go);
    if (c.deal) { const flag = chip('known deal', 'warn'); flag.setAttribute('data-deal', c.deal.status); chips.push(flag); }
    const sub = (c.name ? c.name + ' · ' : '') + (c.stage === 'bursts'
      ? pct(b.gain_pct) + ' on ' + volumeTimes(b) + '× prior-session volume · rank ' + plain(c.rank)
      : plain(b.quiet_days) + ' narrow-range days · ' + plain(b.range_pct) + '% range' + (c.quiet ? ' · also quiet' : ' · rank ' + plain(c.rank)));
    const back = el('button', { 'class': 'sc-btn sc-btn--ghost sc-btn--sm ss-detail__back', type: 'button', text: '↑ all stocks' });
    back.addEventListener('click', () => { scrollTo($('stages')); const sel = $('pick-list').querySelector('.ss-pick[aria-pressed="true"]'); if (sel) sel.focus({ preventScroll: true }); else $('search').focus({ preventScroll: true }); });
    return el('header', { 'class': 'ss-detail__head' }, [
      el('div', null, [
        el('div', { 'class': 'sc-eyebrow', text: c.stage === 'bursts' ? 'burst on ' + dateWords(last) : 'coiled through ' + dateWords(last) }),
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
  function signalDate(c) {
    const run = current.run || {};
    const s = text(run.session);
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

  const chartHeight = () => (narrow() ? 300 : desktopCards() ? Math.max(320, Math.min(520, Math.floor(($('workspace').clientHeight - 190) / 20) * 20)) : 400);
  // the levels behind a chart shown without the prices row above it
  function referenceLine(c) {
    const l = HOME.levels(c), parts = [['trigger', l.trigger], ['limit', l.limit], ['stop', l.stop]].filter((p) => isNum(p[1])).map((p) => p[0] + ' ' + usd(p[1]));
    return parts.length ? 'Levels: ' + parts.join(' · ') : 'No levels for this name.';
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
        'No usable browser bars or matching retained source reference are available for ' + c.ticker + ' in this record' + (c.quiet ? ': it is on no list, so the run kept only its measures' : '') + '. The grade stands on the numbers; the checks below carry them.'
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
    let evid = evidenceItems(c);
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
    panel.appendChild(help('chart', 'Read this chart'));
    const evidenceRow = el('div', { 'class': 'ss-evidence', 'data-evidence-row': idp });
    const explain = el('div', { 'class': 'ss-evidence__explain', id: idp + '-evidence', role: 'status', 'aria-live': 'polite' });
    panel.appendChild(evidenceRow); panel.appendChild(explain);
    const rangeLine = el('p', { 'class': 'ss-chart-panel__range' }), refLine = el('p', { 'class': 'ss-chart-panel__refs', 'data-refs': '' });
    const sourceLine = el('p', { 'data-chart-source': '' });
    panel.appendChild(el('figcaption', { 'class': 'sc-chart-caption' }, [
      rangeLine, refLine,
      sourceLine
    ]));
    function drawSource() {
      clear(sourceLine);
      sourceLine.appendChild(d.createTextNode(text(c.barsNote) ? c.barsNote + '.' : ''));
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
      const series = live ? live.slice.series : [];
      rangeLine.textContent = series.length ? 'Showing ' + plural(series.length, 'session') + ', ' + dateShort(series[0].date) + ' – ' + dateShort(series[series.length - 1].date) + ' ' + String(series[series.length - 1].date).slice(0, 4) + ' · ' + live.slice.note + '.' : '';
      refLine.textContent = opts.levels === false ? '' : referenceLine(c);
      clear(legendBox); if (host && host.legend) legendBox.appendChild(host.legend());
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
          status.textContent = 'Chart unavailable. ' + (error && error.message || 'The retained source could not be verified.') + ' The grade and its checks are below.';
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
    detailPanel = chartPanel(c, { idPrefix: 'chart', recover: true, record: current, levels: false, onRecovery: () => repaint($('checklist'), () => checklist(c)) });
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

  // the levels a candidate carries, for a comparison: the plan's, else the scanner's own
  function cmpFacts(c) {
    const burst = c.stage === 'bursts', b = c.row, q = b.quality || {}, base = burst ? (q.base || {}) : (b.box || {}), l = HOME.levels(c), vr = burst ? volumeRatio(b) : null;
    return {
      grade: c.grade ? c.grade + (isNum(c.score) ? ' · ' + c.score.toFixed(1) : '') : null,
      gain: isNum(burst ? b.gain_pct : b.pct_change_today) ? pct(burst ? b.gain_pct : b.pct_change_today) : null,
      volume: burst ? (vr.value === null ? null : vr.value.toFixed(1) + '×' + (vr.source === 'checklist' ? ' (the checklist’s copy)' : '')) : (isNum(b.volume_ratio) ? b.volume_ratio.toFixed(2) + '×' : null),
      base: text(base.start) && text(base.end) ? (isNum(base.sessions) ? plain(base.sessions) + ' sessions' : 'sessions not recorded') + ' · ' + usd(base.low) + '–' + usd(base.high) + (burst && isNum(base.depth_pct) ? ' · ' + plain(base.depth_pct) + '% deep' : '') + ' · ' + dateShort(base.start) + '–' + dateShort(base.end) : null,
      trigger: isNum(l.trigger) ? usd(l.trigger) : null,
      limit: isNum(l.limit) ? usd(l.limit) : null,
      stop: l.noStop ? 'none inside 4%' : isNum(l.stop) ? usd(l.stop) + (isNum(l.pct) ? ' · ' + l.pct.toFixed(2) + '%' : '') : null,
      ticket: c.status === 'ticket' ? 'yes' : 'no',
      note: rowWhy(c) || null
    };
  }
  function compareTable(a, b) {
    const fa = cmpFacts(a), fb = cmpFacts(b), burst = a.stage === 'bursts';
    const rows = [
      ['grade', 'grade'], ['gain', burst ? 'session gain' : 'change today'],
      ['volume', burst ? 'volume vs previous session' : 'volume: recent ' + plain(((current.rules || {}).watchlist || {}).vol_dry_recent_sessions) + '-session average / ' + plain(((current.rules || {}).watchlist || {}).vol_dry_base_sessions) + '-session average'],
      ['base', burst ? 'base' : 'box'], ['trigger', 'trigger / pivot'], ['limit', 'limit'], ['stop', 'stop'], ['ticket', 'ticket'], ['note', 'watch for']
    ].filter((r) => fa[r[0]] !== null || fb[r[0]] !== null);
    const table = el('table', { 'class': 'sc-table sc-table--compact ss-compare__table', id: 'compare-table' });
    table.appendChild(el('caption', { 'class': 'sc-sr-only', text: 'What the record says about ' + a.ticker + ' and ' + b.ticker + '. A marked row is one where the two differ; it does not say which is better.' }));
    table.appendChild(el('thead', null, el('tr', null, [el('th', { scope: 'col', text: '' }), el('th', { scope: 'col', 'class': 'sc-case', text: a.ticker }), el('th', { scope: 'col', 'class': 'sc-case', text: b.ticker })])));
    const body = el('tbody');
    rows.forEach((r) => {
      const va = fa[r[0]], vb = fb[r[0]], cell = (v) => el('td', { 'data-missing': v === null ? '' : null }, [v === null ? unreported(r[0] === 'note' ? 'nothing' : 'not recorded') : v]);
      body.appendChild(el('tr', { 'data-fact': r[0], 'data-differs': va !== null && vb !== null && va !== vb ? 'true' : 'false' }, [el('th', { scope: 'row', text: r[1] }), cell(va), cell(vb)]));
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
    wrap.appendChild(el('div', { 'class': 'ss-section-help' }, [help('compare', 'Read this comparison')]));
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
    wrap.appendChild(el('p', { 'class': 'sc-hint', text: 'A marked row is one the two differ on, not a verdict. Each chart keeps its own price scale and dates.' }));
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

  // The two historical files load when the Record view is first shown, never
  // on another route: the findings are the largest file the page reads after
  // the record. A stalled request ends in a sentence rather than a spinner,
  // and a continuation whose block has left the page writes nothing. Tests
  // inject a shorter wait as SCStock.evidenceTimeout, as they inject the replay's
  // findingsInterval.
  const EVIDENCE_TIMEOUT_MS = 20000;
  let findingsPromise = null, evidencePending = null;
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
      const fine = el('details', { 'class': 'sc-disclosure ss-find__fine', id: 'research-detail' }, [el('summary', { text: 'How to read these numbers, and the reports behind them' })]);
      engine.renderReading(fine, F);
      engine.renderRun6(fine, F);
      replay.appendChild(fine);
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
    if (host.dataset.loaded) return;
    host.dataset.loaded = 'true';
    const replay = el('div', { 'class': 'ss-find-host', 'data-findings': 'waiting' });
    host.appendChild(replay);
    evidencePending = replay;
    if (state.view === 'record') loadHistoricalEvidence();
  }
  function loadHistoricalEvidence() {
    const pending = evidencePending;
    evidencePending = null;
    if (pending) loadFindings(pending);
  }

  function factList(pairs) {
    const dl = el('dl', { 'class': 'sc-facts' });
    pairs.forEach((p) => { if (!p) return; dl.appendChild(el('div', { 'class': p[3] ? 'is-wide' : null }, [el('dt', { text: p[0] }), el('dd', null, [p[1], p[2] ? el('small', { text: p[2] }) : null])])); });
    return dl;
  }
  const VERDICT_GLYPH = { pass: '✓', partial: '~', fail: '✕', veto: '✕', 'not measured': '—' };
  const VERDICT_SIGNAL = { pass: 'good', partial: 'caution', fail: 'blocked', veto: 'blocked', 'not measured': null };
  // One check: the question, the verdict, what was measured. A check the
  // record dated is a way onto the chart.
  function checkReading(chk, rules) {
    const info = reading.explain(chk, (rules || {}).quality);
    return { info, nodes: [el('p', { 'class': 'ss-check__observed', text: info.observed })] };
  }
  function checkTile(chk, vetoed, offered) {
    const word = checkVerdict(chk, vetoed), tone = VERDICT_SIGNAL[word], key = CHECK_ANCHOR[chk.key], anchor = key && offered[key] ? key : null;
    const content = checkReading(chk, current.rules);
    const tile = el('div', { 'class': 'ss-check sc-signal' + (tone ? ' sc-signal--' + tone : ''), 'data-check': chk.key, 'data-verdict': word, title: 'The rule: ' + content.info.rule }, [
      el('div', { 'class': 'ss-check__head' }, [el('h4', { text: content.info.title }), chip(VERDICT_GLYPH[word] + ' ' + word, VERDICT_TONE[word] || 'neutral')])
    ].concat(content.nodes));
    if (anchor) {
      const button = el('button', { type: 'button', 'class': 'ss-fact__show', 'data-check-action': chk.key, 'data-anchor': anchor, text: 'show on chart', 'aria-label': 'Show the ' + ANCHOR_WORDS[anchor].toLowerCase() + ' on the chart' });
      button.addEventListener('click', () => showEvidenceFromCheck(chk.key));
      tile.appendChild(button);
    }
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
  // why the burst got its grade, or what the coil measured
  function checklist(c) {
    const box = el('section', { 'class': 'ss-why', id: 'checklist' });
    if (c.stage === 'bursts') {
      const q = c.row.quality || {}, checks = (q.checks || []).filter((x) => x && x.key), vetoes = q.vetoes || [];
      const offered = {}; evidenceItems(c).forEach((it) => { offered[it.key] = true; });
      box.appendChild(el('h3', { text: 'Why it is graded ' + (c.grade || '—') }));
      if (vetoes.length) box.appendChild(el('p', { 'class': 'sc-note', 'data-veto-note': '', text: 'Veto: ' + vetoList(vetoes, q) + '.' }));
      box.appendChild(checks.length ? el('div', { 'class': 'ss-checks' }, checks.map((x) => checkTile(x, vetoedCheck(x.key, vetoes), offered))) : empty('No checklist was archived for this burst.'));
      return box;
    }
    const r = c.row, b = r.box || {};
    box.appendChild(el('h3', { text: 'How tight the coil is' }));
    box.appendChild(factList([
      ['the box', boxValue(b), b.start && b.end ? dateShort(b.start) + ' to ' + dateShort(b.end) + (isNum(b.spread) ? ' · spread ' + plain(b.spread) + '%' : '') : ''],
      ['narrow-range days', plain(r.quiet_days), isNum(r.pct_change_today) ? 'last session ' + pct(r.pct_change_today) : ''],
      ['daily range', plain(r.range_recent_pct) + '%', 'was ' + plain(r.range_base_pct) + '%'],
      ['volume', isNum(r.volume_ratio) ? String(r.volume_ratio) + '×' : 'not measured', 'recent sessions against the base; under 1 is drying up'],
      ['momentum', isNum(r.ti65) ? 'TI65 ' + r.ti65.toFixed(3) : isNum(r.extension) ? 'extension ' + r.extension.toFixed(2) : '—', isNum(r.up_run) ? plain(r.up_run) + ' up days in a row' : '']
    ]));
    return box;
  }
  function renderDetail() {
    const stage = state.stage, c = model.byId[state.selected[stage]], box = $('detail');
    const key = c ? c.id : 'none:' + stage;
    const changed = box.getAttribute('data-selected') !== (c ? c.id : '');
    const heldStep = box.contains(d.activeElement) ? d.activeElement.getAttribute('data-step') : null;
    if (state.detailKey !== key) {
      helpUI.dismiss(false);
      const top = box.scrollTop;
      state.detailKey = key;
      disposeChart();
      clear(box);
      box.setAttribute('data-selected', c ? c.id : '');
      if (c) [detailHead(c), levelsRow(c), detailChart(c), checklist(c)].forEach((n) => box.appendChild(n));
      else box.appendChild(detailEmpty(stage));
      box.classList.remove('is-fresh');
      void box.offsetWidth;
      box.classList.add('is-fresh');
      box.scrollTop = changed ? 0 : top;
    }
    // the stepper counts the CURRENT visible list, so a lens or a search that
    // changed without changing the stock still says where this stock sits
    const tools = box.querySelector('.ss-detail__tools');
    if (tools && c) tools.parentNode.replaceChild(detailTools(c), tools);
    syncPins();
    if (heldStep) { const back = box.querySelector('[data-step="' + heldStep + '"]:not(:disabled)') || box; back.focus({ preventScroll: true }); }
    if (pendingFocus) {
      pendingFocus = '';
      box.scrollTop = 0;
      box.focus({ preventScroll: true });
      scrollTo(box);
    }
    else if (state.gesture && narrow() && c) scrollTo(box);
    else if (changed && state.gesture && desktopCards() && box.getBoundingClientRect().top < 0) scrollTo(box);
    state.gesture = false;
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
    const word = checkVerdict(c, vetoed), tone = VERDICT_SIGNAL[word], info = reading.explain(c, (current.rules || {}).quality);
    return el('td', { title: info.observed }, [el('span', { 'class': 'sc-signal' + (tone ? ' sc-signal--' + tone : '') }, [
      el('span', { 'class': 'sc-signal__glyph', 'aria-hidden': 'true', text: VERDICT_GLYPH[word] }),
      el('span', { 'class': 'sc-signal__label', text: word })])]);
  }
  function renderScan(data) {
    scanRendered = false;
    const bursts = (data.bursts || []).filter((b) => b && b.ticker), body = clear($('scan-body')), run = data.run || {};
    $('scan-summary').textContent = 'Everything the scan found · ' + (bursts.length ? plural(bursts.length, 'burst') + ' against ' + Object.keys(CRITERIA_SHORT).length + ' checks' : 'no burst');
    $('scan-lede').textContent = isNum(run.bursts) && run.bursts > bursts.length ? bursts.length + ' of the ' + num(run.bursts) + ' bursts found are archived with their checks.' : '';
    if (!bursts.length) body.appendChild(empty('The scan found no burst.'));
    hydrateScan();
  }
  function renderScanRows(data) {
    const bursts = (data.bursts || []).filter((b) => b && b.ticker), trades = data.trades || [], body = $('scan-body'), run = data.run || {};
    if (!bursts.length) return;
    const nCriteria = bursts[0].quality && bursts[0].quality.checks ? bursts[0].quality.checks.length : Object.keys(CRITERIA_SHORT).length;
    const keys = Object.keys(CRITERIA_SHORT);
    const labels = {}; bursts.forEach((b) => ((b.quality || {}).checks || []).forEach((c) => { if (c && c.key && !labels[c.key]) labels[c.key] = c.label; }));
    body.appendChild(el('p', { 'class': 'sc-hint', id: 'scan-help', text: 'Hover a cell for what was measured; choose a stock to open it. Keyboard: focus the table and use the arrow keys.' }));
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
        el('span', { 'class': 'ss-grade-note', text: gradeNote + (isTrade ? ' · ticket' : '') })]));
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
  }

  // ---------------------------------------------------------------- footer
  function renderFooter(data) {
    const run = data.run || {}, uni = run.universe || {}, app = data.app || {};
    const foot = clear($('foot-line'));
    foot.appendChild(d.createTextNode('Published snapshot, not live prices. Levels without a ticket are the scanner’s own, not orders. Not investment advice. · Alpaca ' + String(run.feed || '').toUpperCase() + ' daily bars, ' + num(uni.size) + ' common stocks · rules ' + (app.rules_version || '—') + ' · '));
    if (run.run_id) { foot.appendChild(el('a', { href: 'https://github.com/' + REPO + '/actions/runs/' + run.run_id, target: '_blank', rel: 'noopener', text: 'run ' + run.run_id })); foot.appendChild(d.createTextNode(' · ')); }
    foot.appendChild(el('a', { href: RUNS_URL, target: '_blank', rel: 'noopener', text: 'every run' }));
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
    pendingFocus = 'detail'; state.gesture = true;
    navigate(routeHash(c.stage, c.id));
  }

  // ---------------------------------------------------------------- wiring (once)
  function wire() {
    HOME.onChange(refreshHome); SCStock.confirm.onChange(refreshHome);
    if (w.ResizeObserver) { const watch = new w.ResizeObserver(fitWorkspace); ['status-line', 'health', 'market-bar', 'compare-tray'].forEach((id) => watch.observe($(id))); }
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
    // the arrows: up and down flip the chart, and run on from one list into the other
    $('stages').addEventListener('keydown', (e) => {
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
    w.addEventListener('hashchange', () => applyRoute(parseHash(w.location.hash)));
  }

  // ---------------------------------------------------------------- the clock, re-read
  // A page left open crosses the deadline it is describing, so the answer is
  // re-read: on every render, when the tab becomes visible again, when the
  // window takes focus, when the browser restores the page from its back /
  // forward cache, and on a bounded tick while the tab is visible.
  //
  const CLOCK_TICK_MS = 30000;   // a bounded re-read while visible, not a countdown
  let clockTimer = null;
  function watchClock() {
    if (clockTimer) { w.clearInterval(clockTimer); clockTimer = null; }
    if (clockPinned) return;     // a pinned clock does not tick
    clockTimer = w.setInterval(() => { if (!d.hidden) reclock(); }, CLOCK_TICK_MS);
  }
  // the page's one re-reading of the clock. Returns true when something changed.
  function reclock() {
    if (!loaded || !current || !current.run || clockPinned) return false;
    const next = status(current, new Date());
    clockAt = new Date();
    if (st && next.state === st.state && next.chip === st.chip && next.sentence === st.sentence) return false;
    st = next; SCStock.state = st;
    renderStatus(current, st);
    renderMarketBar(current, st);
    d.documentElement.setAttribute('data-ss-rendered', st.state);
    return true;
  }
  SCStock.reclock = reclock;

  // Swap a subtree for a freshly built one without taking the reader's place
  // with it: whatever had focus is found again by the attribute that identifies it.
  function repaint(node, build) {
    if (!node || !node.parentNode) return null;
    const held = node.contains(d.activeElement), key = held ? focusKey(d.activeElement) : null, next = build();
    node.parentNode.replaceChild(next, node);
    if (!held) return next;
    const back = (key && next.querySelector(key)) || next.querySelector('summary, button, [href], input') || next;
    if (back === next && !next.hasAttribute('tabindex')) next.setAttribute('tabindex', '-1');
    back.focus({ preventScroll: true });
    return next;
  }
  const FOCUS_KEYS = ['data-pin', 'data-step', 'data-go', 'data-id', 'data-lens', 'data-sort', 'data-check-action'];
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
    timeout: 'The publication did not finish loading within 15 seconds. The record on screen is still shown. Try again when ready.',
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
    saidUpdate('checking', loaded ? null : 'Loading the published record…');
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
        bindRecord(data, bytes, projection);
        // An injected clock is a pin; otherwise the page uses the real clock.
        render(data, w.SCStock.now ? new Date(w.SCStock.now) : null);
        rawRecord = raw;
        saidUpdate('loaded', bustCache ? 'Publication loaded.' : '');
      })
      .catch(() => {
        if (seq !== updateSeq) return;
        if (attempt.hadPublication) { saidUpdate(attempt.timedOut ? 'timeout' : 'failed'); return; }
        const message = attempt.timedOut
          ? 'The publication did not finish loading within 15 seconds. Try again when ready.'
          : 'The publication could not be read. Try again when ready.';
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
    // identical bytes: nothing is parsed and nothing is rendered
    if (sameBytes(raw)) { saidUpdate('unchanged'); SCStock.confirm.load(); return; }
    let next = null, projection = null;
    try { ({ data: next, projection } = SCStock.reader.parse(raw, w.SCStock.dataUrl || 'reader.json')); } catch (e) { saidUpdate(e instanceof SyntaxError ? 'failed' : 'invalid'); return; }
    if (!next || typeof next !== 'object' || next.schema_version !== 2 || !next.run ||
        !Array.isArray(next.bursts) || !next.run.session) { saidUpdate('invalid'); return; }
    if (timingFaults(next).length) { saidUpdate('invalid'); return; }
    const here = current && current.run ? current.run.session : null;
    const there = next.run.session;
    if (!here) { loadUpdate(raw, next, 'newer', 'A record loaded: ' + dateWords(there) + '.', projection, bytes); return; }
    if (there < here) { saidUpdate('older'); return; }
    // the same trading day, re-measured on later bars a revision, not a new session
    if (there === here) { loadUpdate(raw, next, 'revised', dateWords(there) + ' was re-published, so it was re-read: the same session on later bars, not a new one.', projection, bytes); return; }
    loadUpdate(raw, next, 'newer', 'A newer record loaded: ' + dateWords(there) + ' replaces ' + dateWords(here) + '.', projection, bytes);
  }
  function loadUpdate(raw, next, outcome, message, projection, bytes) {
    const keep = {
      stage: state.stage, selected: Object.assign({}, state.selected), query: $('search').value, hash: String(w.location.hash || ''),
      pins: state.pins.slice(), scroll: w.pageYOffset || 0, comparing: !!(state.pins.length === 2 && $('compare').open)
    };
    bindRecord(next, bytes, projection);
    render(next, clockPinned ? clockAt : null, keep);
    rawRecord = raw;
    const lost = [];
    if (keep.pins.length) lost.push(keep.pins.length === 2 && keep.comparing
      ? 'The comparison was closed: a pinned pair belongs to the record it was pinned from.'
      : 'The pins were cleared: a pin belongs to the record it was made in.');
    if (keep.stage && keep.selected[keep.stage] && !(model.byId[keep.selected[keep.stage]]))
      lost.push('The stock you were on is not in this record.');
    saidUpdate(outcome, [message].concat(lost).join(' '));
  }
  SCStock.checkUpdates = checkUpdates;
  SCStock.PUBLICATION_TIMEOUT_MS = PUBLICATION_TIMEOUT_MS;

  // ---------------------------------------------------------------- render
  function render(data, now, keep) {
    helpUI.dismiss(false);
    if (current !== data) { readingReturn = null; $('method-return').hidden = true; }
    current = data; SCStock.data = data;
    if (bound !== data) SCStock.canonicalHash = null;   // handed over without its served bytes: no companion file binds to it
    demo = !!data.fixture;
    d.documentElement.setAttribute('data-ss-demo', demo ? 'true' : 'false');
    clockAt = now ? new Date(now) : new Date();
    clockPinned = !!now;
    loaded = true;
    // the bytes belong to the loader that read them; a record handed straight to
    // render() (a test, a fixture) has none, and `sameBytes()` says so
    rawRecord = null;
    st = status(data, clockAt); SCStock.state = st;
    model = buildModel(data); SCStock.model = model;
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
    // An update check hands back the reader's place: the stage, the stock if
    // the new record still carries it, and the ticker they had typed. The pins
    // are not restored, and loadUpdate() says so.
    if (keep) {
      if (keep.stage) state.stage = keep.stage;
      STAGES.forEach((s) => { const id = keep.selected && keep.selected[s]; if (id && model.byId[id]) state.selected[s] = id; });
      if (keep.query) { $('search').value = keep.query; state.query = keep.query.trim().toUpperCase(); }
    }
    renderStatus(data, st);
    renderMarketBar(data, st);
    renderMethod(data);
    renderBreadth(data);
    buildStages();
    copyKey = null; peekKey = null;
    buildDatalist();
    renderScan(data);
    renderHistoricalEvidence();
    renderFooter(data);
    homeSeen = null; SCStock.confirm.load(); HOME.load();
    renderTray();
    applyRoute(parseHash(keep && keep.hash ? keep.hash : w.location.hash), true);
    d.title = 'SpicyStock · ' + (HOME.unreliable(data) ? 'UNRELIABLE' : String(((data.breadth || {}).regime || {}).verdict || 'no light').toUpperCase()) + ' · ' + dateWords((data.run || {}).session);
    d.documentElement.setAttribute('data-ss-rendered', st.state);
    if (keep && keep.scroll) w.scrollTo(0, keep.scroll);
    watchClock();
    liveRunLog();
    return st;
  }
  SCStock.render = render;

  function failed(message) {
    current = { run: {}, app: {} };
    model = null; st = null;
    SCStock.data = null; SCStock.model = null; SCStock.state = null;
    loaded = false;
    if (clockTimer) { w.clearInterval(clockTimer); clockTimer = null; }
    $('cover-h1').textContent = 'The record could not be read.';
    clear($('status-slot')).appendChild(chip('no record', 'danger'));
    const line = clear($('status-line'));
    line.appendChild(el('div', { 'class': 'sc-notice ss-notice', 'data-state': 'error', role: 'alert' }, [el('p', null, [el('strong', { text: 'The record could not be read. ' }), message])]));
    line.hidden = false;
    clear($('pick-list')).appendChild(el('div', { 'class': 'ss-picks__empty', 'data-empty': 'record', text: 'No record, no stocks.' }));
    clear($('detail')).appendChild(el('div', { 'class': 'ss-chart-empty', 'data-detail': 'error', text: 'Nothing to show until the record loads.' }));
    $('scan-summary').textContent = 'Everything the scan found · no record';
    scanRendered = false;
    clear($('scan-body'));
    applyRoute(parseHash(w.location.hash), true);
    d.documentElement.setAttribute('data-ss-rendered', 'error');
  }
  function boot() {
    loadPrefs();
    loadLens();
    loadDiscover();
    wire();
    renderMethodLinks();
    // The method walkthrough and the studies read no record, so both stand on
    // the no-record page too. The interval override is a test's.
    SCStock.walkthrough.mount($('walkthrough-mount'), { interval: SCStock.walkthroughInterval });
    renderHistoricalEvidence();
    requestPublication(false);
  }
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', boot); else boot();
})(window);
