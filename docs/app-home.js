/* The front page's own readings: the run's health in one
   strip, the market light with its numbers, and the scanner's levels for a stock
   without a ticket. Prints fields the run wrote and brief.json's derived levels;
   scans, grades and sizes nothing. docs/app.js places what this returns. */
(function (w) {
  'use strict';
  const S = w.SCStock = w.SCStock || {};
  const isNum = (v) => typeof v === 'number' && isFinite(v);
  const list = (v) => (Array.isArray(v) ? v : []);
  const usd = (v) => (isNum(v) ? '$' + v.toFixed(2) : '—');
  const count = (v) => (isNum(v) ? v.toLocaleString('en-US') : '—');
  const ct = new Intl.DateTimeFormat('en-US', { timeZone: 'America/Chicago', hour: 'numeric', minute: '2-digit' });
  const etDate = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' });   // YYYY-MM-DD
  const clockCT = (iso) => { const t = new Date(iso || NaN); return isNaN(t) ? null : ct.format(t); };

  /* ---- brief.json: the levels the scanner's own planner gives a stock it wrote no plan for ---- */
  let brief = null, asked = 0, tell = () => {};
  function bound() {
    return brief && S.canonicalHash && ((brief.identity || {}).canonical || {}).sha256 === S.canonicalHash ? brief : null;
  }
  function load() {
    const mine = ++asked;
    return fetch('brief.json', { cache: 'no-cache' }).then((r) => (r.ok ? r.json() : null)).catch(() => null).then((next) => {
      if (mine !== asked) return;
      brief = next && next.candidates ? next : null;
      tell();
    });
  }
  function derived(ticker) {
    const c = (bound() || {}).candidates || {};
    const row = list(c.detailed).find((r) => r && r.ticker === ticker);
    return row ? row.research_levels || row.levels || null : list(c.compact).find((r) => r && r.ticker === ticker) || null;
  }
  // {trigger, limit, stop, pct, noStop, source}: the record's plan, else its watchlist row, else the brief's
  function levels(c) {
    const p = c.plan || {}, burst = c.stage === 'bursts';
    const recorded = isNum(p.entry_ref) || isNum(p.trigger);
    const o = recorded ? p : burst ? derived(c.ticker) || {} : { trigger: c.row.trigger, stop: c.row.stop_primary, stop_pct: c.row.risk_pct };
    const pick = (...v) => { const n = v.find(isNum); return n === undefined ? null : n; };
    const trigger = pick(o.entry_ref, o.trigger), source = recorded ? 'record' : 'derived';
    if (o.stop_basis === 'max_stop' || o.withheld === 'no_room_above_the_trigger') return { trigger, limit: null, stop: null, pct: null, noStop: true, source };
    const stop = pick(o.stop), limit = pick(o.limit);
    const pct = pick(o.stop_pct, o.stop_pct_at_limit, isNum(stop) && isNum(limit) ? (limit - stop) / limit * 100 : null);
    return { trigger, limit, stop, pct, noStop: false, source };
  }
  const stopWords = (l) => (l.noStop ? '>4%' : isNum(l.pct) ? l.pct.toFixed(2) + '%' : '—');

  /* ---- why a row has no ticket, and what the filings and the calendar say of it ---- */
  const EARNINGS = { reported_after_signal: 'earnings just reported', estimate_inside: 'earnings due in the hold', estimate_near: 'earnings near the hold', overdue: 'earnings due any day' };
  function flags(c, record) {
    const kind = c.stage === 'bursts' ? 'burst' : 'anticipation';
    const row = list((record.candidate_checks || {}).rows).find((r) => r && r.stage === kind && r.ticker === c.ticker);
    if (!row) return [];
    const forms = [...new Set(list((row.sec || {}).filings).map((f) => f.form + (list(f.items).length ? ' item ' + f.items.join(', ') : '')))];
    return [forms.length ? 'SEC ' + forms.join(', ') : null, EARNINGS[(row.earnings || {}).verdict]].filter(Boolean);
  }

  /* ---- the run's health: bars fetched, and the age of the stock directory ---- */
  function bars(run) {
    const f = ((run.coverage || {}).acceptance || {}).fraction;
    if (!isNum(f)) return { tone: 'warn', text: 'not recorded' };
    // floored, so an incomplete fetch never rounds up to 100%
    return { tone: f < .95 ? 'danger' : f < .99 ? 'warn' : null, text: (Math.floor(f * 1000) / 10).toFixed(1) + '%' };
  }
  function directory(run, dayWords) {
    const u = run.universe || {}, got = u.fetched_at && !isNaN(new Date(u.fetched_at)) ? etDate.format(new Date(u.fetched_at)) : null;
    if (!/^directory/.test(u.source_kind || '')) return { tone: 'danger', text: 'not the live Nasdaq list' };
    if (!got) return { tone: 'danger', text: 'date unknown' };
    const old = list(((run.calendar || {}).schedule || {}).sessions).filter((s) => s.session > got && s.session <= run.session).length;
    return { tone: old >= 3 ? 'danger' : old ? 'warn' : null, text: dayWords(got) + (old ? ' · ' + old + ' session' + (old > 1 ? 's' : '') + ' old' : '') };
  }

  /* ---- the light's numbers ---- */
  function numbers(b) {
    const two = (v) => (isNum(v) ? v.toFixed(2) : '—');
    return [['4% up', count(b.up4)], ['4% down', count(b.down4)], ['5-day ratio', two(b.ratio_5d)], ['10-day ratio', two(b.ratio_10d)],
      ['Up 50% / mo', count(b.up50_month)], ['Above 40MA', isNum(b.pct_above_40ma) ? b.pct_above_40ma.toFixed(1) + '%' : '—']];
  }
  function gate(run) {
    const g = run.go_live || {};
    return { ready: g.ready === true, criteria: list(g.criteria).map((c) => ({ met: c.met === true, text: String(c.key || '').replace(/_/g, ' ') + (isNum(c.have) && isNum(c.need) ? ' ' + c.have + '/' + c.need : '') })) };
  }

  /* ---- breadth measured on the seed list: a small sample, not a market reading ---- */
  // The verdict and its size rule stand as the run wrote them (the plan obeys
  // them); the page only refuses to show a 227-stock count as a normal light.
  function unreliable(data) {
    const u = ((data.run || {}).universe) || {}, b = data.breadth || {}, verdict = (b.regime || {}).verdict;
    if (u.source_kind !== 'seed') return null;
    return { text: 'Unreliable: measured on ' + (isNum(b.universe) ? count(b.universe) + ' ' : '') + 'seed-list stocks, not the live Nasdaq list' +
      (typeof verdict === 'string' ? '. The rules still apply its ' + verdict + ' reading.' : '.') };
  }

  S.home = { load, levels, stopWords, flags, bars, directory, numbers, gate, unreliable, clockCT, usd, onChange: (f) => { tell = f; } };
})(window);
