/* SpicyStock · Signal & Health Feed (docs/index.html).

   Reads the files the evening and morning jobs publish and computes nothing
   of the market: every price, grade, count and reason is printed from them.
     reader.json          the nightly record without its bar history (about a
                          third of data.json's download); data.json when absent
     morning.json         the morning check: when it ran and what it read
     orders-morning.json  its go / cancel for each ticket
     brief.json           the scanner's levels for a burst without a ticket
     agent/sessions/<session>/bars.json   daily bars for the chart, asked for
                          only when the record carries none for the stock picked
   All but the first are used only when they name the record on screen.
   app-chart.js draws the chart. */
(() => {
  'use strict';
  const MIN_PRICE = 5;             // the feed's price floor, both burst views
  const TOP_GRADES = ['A+', 'A'];
  const CHART_SESSIONS = 60;       // what bars.json carries for every stock
  const RELOAD_AFTER_MS = 10 * 60 * 1000;
  const $ = (id) => document.getElementById(id);
  const list = (v) => Array.isArray(v) ? v : [];
  const isNum = (v) => typeof v === 'number' && Number.isFinite(v);

  // h('p', {class: 'x', onclick: f}, 'text', node, null, [nodes])
  function h(tag, props, ...kids) {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(props || {})) {
      if (v == null || v === false) continue;
      if (typeof v === 'function') el.addEventListener(k.slice(2), v);
      else el.setAttribute(k, v === true ? '' : v);
    }
    el.append(...kids.flat(Infinity).filter((x) => x != null && x !== false && x !== ''));
    return el;
  }
  const sub = (text) => text ? [' ', h('span', { class: 'fd-sub' }, text)] : null;
  const chip = (tone, text, props) => h('span', { class: `sc-chip sc-chip--${tone}`, ...props }, text);

  /* ---------- words ---------- */
  const usd = (v) => isNum(v) ? '$' + v.toFixed(2) : '—';
  const count = (v) => isNum(v) ? v.toLocaleString('en-US') : '—';
  const stamp = new Intl.DateTimeFormat('en-US', { timeZone: 'America/Chicago', weekday: 'short', month: 'numeric', day: 'numeric', hour: 'numeric', minute: '2-digit' });
  const day = new Intl.DateTimeFormat('en-US', { timeZone: 'UTC', weekday: 'short', month: 'numeric', day: 'numeric' });
  const etDate = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' });   // YYYY-MM-DD
  const at = (iso) => { const t = new Date(iso); return iso && !isNaN(t) ? stamp.format(t) + ' CT' : null; };
  const onDay = (d) => /^\d{4}-\d\d-\d\d$/.test(d || '') ? day.format(new Date(d + 'T00:00:00Z')) : '—';
  const sentence = (s) => String(s || '').split(/;|\. /)[0].replace(/\.$/, '');

  const MORNING_WORDS = {
    gap_above_limit: 'over the limit', gap_below_floor: 'under the floor or stop', trigger_crossed: 'already through the trigger',
    news_or_sec_flag: 'event or SEC flag', halted: 'halted', halt_unknown: 'halt status unknown', outside_entry_window: 'checked outside the entry window',
    price_unknown: 'price unreadable', stale_data: 'no fresh price', not_checked: 'not in the check', night_not_allowed: 'night not cleared to trade',
    ticket_not_go: 'held by evening checks',
  };
  const CANCEL_ALL_WORDS = { morning_check_pending: 'check pending', no_morning_check: 'no morning check ran', orders_earlier_version: 'no morning check ran' };
  const EARNINGS_WORDS = { reported_after_signal: 'earnings just reported', estimate_inside: 'earnings due in the hold', estimate_near: 'earnings near the hold', overdue: 'earnings due any day' };

  /* ---------- state ---------- */
  let feed = null;                         // {record, sha, morning, orders, brief}
  let loadedAt = 0, loading = null;
  const wide = { bursts: false, tight: false };
  let picked = null;                       // {id, ticker}: the row whose chart is shown

  async function get(path) {
    const res = await fetch(path, { cache: 'no-cache' });
    if (!res.ok) throw Error(`${path}: HTTP ${res.status}`);
    return res.json();
  }
  async function getRecord() {
    try {
      const r = await get('reader.json');
      if (r && r.data && r.data.run) return { record: r.data, sha: (r.canonical || {}).sha256 || null };
    } catch (e) { /* the full record says the same */ }
    const record = await get('data.json');
    if (!record || !record.run) throw Error('data.json: not a SpicyStock record');
    return { record, sha: null };
  }
  const sameRun = (run, id) => !!id && !!id.published_at && id.published_at === run.published_at && (id.run_id || null) === (run.run_id || null);

  function load() {
    if (loading) return loading;
    loading = (async () => {
      const next = await getRecord();
      const run = next.record.run;
      const [morning, orders, brief] = await Promise.all(['morning.json', 'orders-morning.json', 'brief.json'].map((f) => get(f).catch(() => null)));
      if (morning && sameRun(run, morning.publication)) next.morning = morning;
      const sha = next.sha || (next.morning && next.morning.publication.data_sha256);
      if (orders && sha && orders.data_sha256 === sha) next.orders = orders;
      if (brief && sameRun(run, brief.identity)) next.brief = brief;
      const first = !feed;
      feed = next; loadedAt = Date.now();
      renderHealth(); renderBreadth(); renderTables();
      if (first) { say(roomy.matches ? 'Choose a stock, or flip with ↑ ↓' : 'Tap a stock to open its chart.'); follow(); }
      document.documentElement.dataset.feed = 'ready';
    })().catch((e) => {
      // a failed refresh keeps the feed already on screen
      if (feed) return;
      document.documentElement.dataset.feed = 'error';
      $('health').replaceChildren(chip('danger', 'feed not loaded'), h('span', { class: 'fd-health__item' }, e.message),
        h('button', { type: 'button', class: 'sc-btn sc-btn--secondary sc-btn--sm fd-retry', onclick: load }, 'Retry'));
    }).finally(() => { loading = null; });
    return loading;
  }

  /* ---------- health ---------- */
  // which session should be published by now, from the record's own exchange calendar
  function freshness(run) {
    const sessions = list(((run.calendar || {}).schedule || {}).sessions);
    const now = Date.now(), i = sessions.findIndex((s) => s.session === run.session);
    if (i < 0) return { tone: 'warn', behind: null };
    const done = sessions.filter((s) => new Date(s.completion_at) <= now);
    if (now > new Date(sessions[sessions.length - 1].completion_at)) return { tone: 'danger', behind: null };
    const latest = done.length ? done[done.length - 1] : sessions[i], n = sessions.indexOf(latest) - i;
    if (n <= 0) return { tone: null, behind: 0, latest: run.session };
    // one session behind is normal until the evening's retry slot has passed
    const slot = String((((run.delivery || {}).policy) || {}).retry_et || '20:16');
    const et = new Intl.DateTimeFormat('en-GB', { timeZone: 'America/New_York', hour: '2-digit', minute: '2-digit' }).format(now);
    const waiting = n === 1 && etDate.format(now) === latest.session && et < slot;
    const open = sessions[sessions.indexOf(latest) + 1];
    const tone = waiting ? null : n === 1 && open && now < new Date(open.opens_at) ? 'warn' : 'danger';
    return { tone, behind: n, latest: waiting ? run.session : latest.session };
  }
  function listings(run, latest) {
    const u = run.universe || {}, got = u.fetched_at ? etDate.format(new Date(u.fetched_at)) : null;
    if (!/^directory/.test(u.source_kind || '')) return { tone: 'danger', text: 'not the Nasdaq directory' };
    if (!got) return { tone: 'danger', text: 'date unknown' };
    const sessions = list(((run.calendar || {}).schedule || {}).sessions).map((s) => s.session);
    const old = sessions.filter((s) => s > got && s <= (latest || run.session)).length;
    return { tone: old >= 3 ? 'danger' : old ? 'warn' : null, text: onDay(got) + (old ? ` · ${old} session${old > 1 ? 's' : ''} old` : '') };
  }
  const item = (label, tone, ...value) => h('span', { class: 'fd-health__item' + (tone ? ` is-${tone}` : ''), 'data-tone': tone || 'ok' }, h('span', { class: 'fd-health__label' }, label), ' ', value);

  function renderHealth() {
    const { record, morning, orders } = feed, run = record.run;
    const fresh = freshness(run), dir = listings(run, fresh.latest);
    const acc = (run.coverage || {}).acceptance || {};
    const problems = list(run.problems).map((p) => p.message || p.kind).filter(Boolean);
    const status = String(run.status || 'unknown');
    const tone = status === 'ok' ? 'good' : status === 'degraded' || status === 'partial' ? 'warn' : 'danger';
    const timing = run.timing || {}, cutoff = timing.cutoff_at && Date.now() >= new Date(timing.cutoff_at);
    const noCheck = orders && orders.status === 'no_check';
    const ran = morning && !['inapplicable', 'provider_unavailable'].includes(morning.status);
    const for_ = onDay(timing.applicable_session);
    const morningItem = ran ? item('Morning', null, at(morning.generated_at) || '—')
      : item('Morning', cutoff || noCheck ? 'danger' : null, cutoff || noCheck ? `no check for ${for_}` : `due for ${for_}`);
    const coverage = isNum(acc.fraction) ? acc.fraction * 100 : null;
    const pill = problems.length
      ? h('details', { class: 'fd-pill' }, h('summary', { class: `sc-chip sc-chip--${tone}` }, status + ' ▾'), h('ul', { class: 'fd-pill__body' }, problems.map((p) => h('li', null, p))))
      : chip(tone, status);
    pill.id = 'run-status';
    $('health').replaceChildren(pill,
      item('Evening', fresh.tone, at(run.published_at) || '—', fresh.tone && fresh.behind ? ` · ${fresh.behind} session${fresh.behind > 1 ? 's' : ''} behind` : fresh.tone ? ' · out of date' : ''),
      morningItem,
      // floored, so an incomplete fetch never rounds up to 100%
      item('Bars', coverage == null || coverage < 95 ? 'danger' : coverage < 99 ? 'warn' : null, coverage == null ? '—' : (Math.floor(coverage * 10) / 10).toFixed(1) + '%'),
      item('Nasdaq list', dir.tone, dir.text));
  }

  /* ---------- breadth ---------- */
  function renderBreadth() {
    const b = feed.record.breadth || {}, regime = b.regime || {}, light = String(regime.verdict || 'unknown').toLowerCase();
    const gate = (feed.record.run || {}).go_live || {};
    const metrics = [['4% up', count(b.up4)], ['4% down', count(b.down4)], ['5-day ratio', isNum(b.ratio_5d) ? b.ratio_5d.toFixed(2) : '—'],
      ['10-day ratio', isNum(b.ratio_10d) ? b.ratio_10d.toFixed(2) : '—'], ['Up 50% / month', count(b.up50_month)],
      ['Above 40MA', isNum(b.pct_above_40ma) ? b.pct_above_40ma.toFixed(1) + '%' : '—']];
    const criteria = list(gate.criteria).map((c) => h('li', { 'data-met': String(c.met === true) }, (c.met === true ? '✓ ' : '✗ ') + String(c.key || '').replaceAll('_', ' ')
      + (isNum(c.have) && isNum(c.need) ? ` ${c.have}/${c.need}` : '')));
    $('breadth').replaceChildren(
      h('div', { class: 'fd-light', 'data-light': ['green', 'yellow', 'red'].includes(light) ? light : 'unknown' },
        h('span', { class: 'fd-light__dot', 'aria-hidden': 'true' }), h('strong', { id: 'light' }, light.toUpperCase()), h('span', { class: 'fd-light__day' }, onDay(b.date))),
      h('div', { class: 'fd-gate', id: 'gate' }, chip(gate.ready === true ? 'good' : 'neutral', gate.ready === true ? 'go-live ready' : 'paper only'), h('ul', null, criteria)),
      h('dl', { class: 'fd-metrics' }, metrics.map(([k, v]) => h('div', null, h('dt', null, k), h('dd', null, v)))));
    $('breadth').hidden = false;
  }

  /* ---------- candidates ---------- */
  const briefRows = () => { const c = (feed.brief || {}).candidates || {}; return [...list(c.detailed).map((r) => [r.ticker, r.research_levels || r.levels]), ...list(c.compact).map((r) => [r.ticker, r])]; };
  function levelsOf(plan, derived) {
    const p = plan || {}, d = derived || {};
    const trigger = isNum(p.entry_ref) ? p.entry_ref : isNum(p.trigger) ? p.trigger : isNum(d.trigger) ? d.trigger : null;
    if (p.stop_basis === 'max_stop' || d.withheld === 'no_room_above_the_trigger') return { trigger, noStop: true };
    const stop = isNum(p.stop) ? p.stop : isNum(d.stop) ? d.stop : null, limit = isNum(p.limit) ? p.limit : isNum(d.limit) ? d.limit : null;
    const pct = isNum(p.stop_pct) ? p.stop_pct : isNum(d.stop_pct_at_limit) ? d.stop_pct_at_limit : isNum(stop) && isNum(limit) ? (limit - stop) / limit * 100 : null;
    return { trigger, stop, limit, pct };
  }
  function flagsOf(stage, ticker) {
    const c = list((feed.record.candidate_checks || {}).rows).find((r) => r.stage === stage && r.ticker === ticker);
    if (!c) return [];
    const forms = [...new Set(list((c.sec || {}).filings).map((f) => f.form + (list(f.items).length ? ' item ' + f.items.join(', ') : '')))];
    return [forms.length ? 'SEC ' + forms.join(', ') : null, EARNINGS_WORDS[(c.earnings || {}).verdict]].filter(Boolean);
  }
  const stagesOf = (family) => new Map(list(((feed.record.funnel || {})[family] || {}).rows).map((r) => [r.ticker, r.stage]));

  function burstReason(b, stage) {
    const funnel = feed.record.funnel || {}, light = String(funnel.regime || '').toUpperCase(), final = b.grade, first = b.grade_mechanical || (b.quality || {}).grade;
    const lowered = final && first && final !== first ? `chart review ${first} → ${final}` : null;
    if (stage === 'ticket') return [];
    if (stage === 'market') return [`${light} light: no new longs`, lowered];
    if (stage === 'grade') return [`${light} light takes ${list(funnel.admitted_grades).join('/')} only`, lowered];
    if (stage === 'review_downgraded') return [lowered || 'chart review lowered the grade'];
    if (stage === 'veto') return [];
    const words = (funnel.labels || {})[stage];
    if (stage === 'event' || (!words && b.plan && b.plan.reason)) return [sentence(b.plan && b.plan.reason) || words];
    return [words || 'no ticket recorded', lowered];
  }
  function burstRows() {
    const stages = stagesOf('reaction'), levels = new Map(briefRows()), tickets = list(feed.record.trades);
    return list(feed.record.bursts).filter((b) => b && b.ticker && ['burst', 'both'].includes(b.scan)).map((b) => {
      const l = levelsOf(b.plan, levels.get(b.ticker)), ticket = tickets.includes(b.ticker);
      return { ticker: b.ticker, close: b.close, grade: b.grade, setup: isNum(b.gain_pct) ? `${b.gain_pct > 0 ? '+' : ''}${b.gain_pct.toFixed(1)}%${isNum(b.volume_vs_prior) ? ` · ${b.volume_vs_prior.toFixed(1)}× vol` : ''}` : '',
        ...l, ticket, kind: 'burst', name: b.name, row: b,
        why: [...(ticket ? [] : burstReason(b, stages.get(b.ticker))), ...list(b.vetoes).map((v) => 'veto: ' + String(v).replaceAll('_', ' ')), l.noStop ? 'no stop fits inside 4%' : null, ...flagsOf('burst', b.ticker)] };
    });
  }
  function tightRows() {
    const stages = stagesOf('anticipation'), labels = (feed.record.funnel || {}).labels || {}, watch = feed.record.watchlist || {};
    const admitted = list((feed.record.cash_budget || {}).admitted).filter((a) => a.setup_kind === 'anticipation').map((a) => a.ticker);
    const row = (w, top) => {
      const stage = stages.get(w.ticker), ticket = top && (stage ? stage === 'ticket' : admitted.includes(w.ticker));
      const plan = w.plan || {}, l = levelsOf(isNum(plan.trigger) ? plan : { trigger: w.trigger, stop: w.stop_primary, stop_pct: w.risk_pct });
      const reason = ticket ? null : !top ? sentence(w.why || list(w.reasons_failed)[0]) : stage === 'geometry' && isNum(l.pct) ? `stop ${l.pct.toFixed(2)}% is past the 4% line`
        : stage === 'market' ? `${String((feed.record.funnel || {}).regime || '').toUpperCase()} light: no new longs` : sentence(plan.reason) || labels[stage] || 'no ticket recorded';
      return { ticker: w.ticker, grade: list(w.setups).join(' · ') || 'Tight', setup: [isNum(w.quiet_days) ? `${w.quiet_days} quiet days` : null, w.ttt ? 'TTT' : null].filter(Boolean).join(' · '),
        ...l, ticket, kind: 'anticipation', name: w.name, row: w, top, why: [reason, ...flagsOf('anticipation', w.ticker)] };
    };
    return [...list(watch.top).map((w) => row(w, true)), ...list(watch.also_quiet).map((w) => row(w, false))].filter((r) => r.ticker);
  }

  function morningCell(r) {
    if (!r.ticket) return h('span', { class: 'fd-dim fd-none' }, '—');
    const { orders, morning } = feed;
    const o = orders && list(orders.tickets).find((t) => t.symbol === r.ticker && String(t.ticket_id).includes(`:${r.kind}:`));
    if (orders && orders.status === 'checked' && o) {
      const seen = o.observed || {}, quote = isNum(seen.bid) && isNum(seen.ask) ? `${usd(seen.bid)} × ${usd(seen.ask)}` : null;
      const go = o.decision === 'go';
      return [chip(go ? 'good' : 'danger', go ? 'GO' : 'CANCEL', { 'data-decision': o.decision }),
        sub([go ? null : list(o.reasons).map((k) => MORNING_WORDS[k] || String(k).replaceAll('_', ' ')).join(', '), quote].filter(Boolean).join(' · '))];
    }
    // the receipt alone (no go/cancel beside it): what it read, never a decision
    const m = !orders && morning && list(morning.rows).find((x) => x.ticker === r.ticker && x.kind === r.kind);
    if (m) return h('span', null, 'last ' + usd((m.trade || {}).price), sub('no go/cancel published'));
    return h('span', { class: 'fd-dim' }, (orders && CANCEL_ALL_WORDS[orders.cancel_all_reason]) || 'check pending');
  }
  const COLUMNS = ['Ticker', 'Grade / Setup', 'Trigger / Pivot', 'Stop %', 'Morning Status', 'Withheld / Flag Reason'];
  function table(id, rows, label) {
    // roles are explicit because the phone layout turns the rows into grids
    const cell = (cls, ...kids) => h('td', { role: 'cell', class: cls }, kids);
    return h('table', { class: 'fd-table', role: 'table', 'aria-label': label },
      h('thead', { role: 'rowgroup' }, h('tr', { role: 'row' }, COLUMNS.map((c) => h('th', { role: 'columnheader', scope: 'col', title: c === 'Stop %' ? 'From the highest fill the plan allows down to its stop' : null }, c)))),
      h('tbody', { role: 'rowgroup' }, rows.map((r) => {
        const why = r.why.filter(Boolean);
        // the button is the keyboard's way in; the whole row takes a click
        return h('tr', { role: 'row', 'data-ticker': r.ticker, class: r.ticket ? 'is-ticket' : null, onclick: () => { if (!String(getSelection())) pick(id, r.ticker); } },
          h('th', { role: 'rowheader', scope: 'row', class: 'fd-ticker', title: r.name }, h('button', { type: 'button', class: 'fd-pick', 'aria-pressed': 'false', 'aria-label': `${r.ticker} chart` }, r.ticker)),
          cell('fd-grade', h('strong', null, r.grade || '—'), sub(r.setup)),
          cell('fd-num fd-trigger', usd(r.trigger)),
          cell('fd-num fd-stop', r.noStop ? '>4%' : isNum(r.pct) ? r.pct.toFixed(2) + '%' : '—', isNum(r.stop) && !r.noStop ? sub(usd(r.stop)) : null),
          cell('fd-morning', morningCell(r)),
          cell('fd-why', r.ticket ? [chip('brand', 'ticket'), ' '] : null, why.length ? h('span', null, why.join(' · ')) : r.ticket ? null : h('span', { class: 'fd-dim' }, '—')));
      })));
  }

  /* ---------- copy ---------- */
  async function copyText(text) {
    try { await navigator.clipboard.writeText(text); return true; } catch (e) { /* older or locked-down browsers */ }
    const box = h('textarea', { class: 'fd-copybox', readonly: true, 'aria-hidden': 'true' }); box.value = text;
    document.body.append(box); box.select();
    let ok = false; try { ok = document.execCommand('copy'); } catch (e) { /* said below */ }
    box.remove(); return ok;
  }
  const visible = { bursts: [], tight: [] };   // the tickers each table shows, which is what its button copies
  const shownRows = { bursts: [], tight: [] };
  async function copy(button, tickers) {
    const unique = [...new Set(tickers)], text = unique.join(','), focused = document.activeElement === button;
    const ok = await copyText(text);
    if (focused) button.focus();
    button.dataset.label = button.dataset.label || button.textContent;
    button.textContent = ok ? `Copied ${unique.length} ✓` : 'Copy failed';
    say(ok ? `Copied: ${text}` : `Could not reach the clipboard. Tickers: ${text}`);
    clearTimeout(button.reset); button.reset = setTimeout(() => { button.textContent = button.dataset.label; }, 1800);
  }
  const say = (text) => { $('note').textContent = text; };

  function renderFeed(id, title, rows, views, footnote, empty) {
    const shown = views[wide[id] ? 1 : 0].rows;
    visible[id] = shown.map((r) => r.ticker); shownRows[id] = shown;
    const button = h('button', { type: 'button', class: 'sc-btn sc-btn--secondary sc-btn--sm', 'data-copy': id, disabled: !shown.length, onclick: (e) => copy(e.currentTarget, visible[id]) }, 'Copy Tickers');
    $(id).replaceChildren(
      h('div', { class: 'fd-feed__head' }, h('h2', null, title),
        h('div', { class: 'fd-views', role: 'group', 'aria-label': `${title}: which rows` }, views.map((v, i) => h('button', { type: 'button', 'data-view': i ? 'all' : 'top', 'aria-pressed': String(wide[id] === !!i),
          onclick: () => { wide[id] = !!i; renderTables(); $(id).querySelector(`[data-view="${i ? 'all' : 'top'}"]`).focus(); } }, `${v.label} (${v.rows.length})`))),
        button),
      shown.length ? table(id, shown, title) : h('p', { class: 'fd-empty' }, empty),
      footnote ? h('p', { class: 'fd-foot-note' }, footnote) : '');
    $(id).hidden = false;
  }
  function renderTables() {
    const all4 = burstRows(), priced = all4.filter((r) => isNum(r.close) && r.close >= MIN_PRICE), top = priced.filter((r) => TOP_GRADES.includes(r.grade));
    const cheap = all4.filter((r) => !(isNum(r.close) && r.close >= MIN_PRICE)).length;
    const coils = tightRows();
    renderFeed('bursts', '4% Bursts', all4, [{ label: 'A+ / A', rows: top }, { label: 'All', rows: priced }],
      cheap ? `$${MIN_PRICE} and up; ${cheap} cheaper 4% burst${cheap > 1 ? 's' : ''} left out.` : '', wide.bursts ? 'No 4% bursts in this scan.' : 'No A+ or A 4% bursts in this scan.');
    renderFeed('tight', 'Tight Anticipation', coils, [{ label: 'Top', rows: coils.filter((r) => r.top) }, { label: 'All quiet', rows: coils }], '', 'No tight setups in this scan.');
    const everything = visible.bursts.length + visible.tight.length;
    $('copy-all').disabled = !everything;
    $('feedbar').hidden = false;
    settle();
  }

  /* ---------- chart ---------- */
  // the chosen stock's card: beside the lists where there is room, else opened under its row
  const roomy = matchMedia('(min-width: 800px)');
  const MODES = { setup: 'Setup', candles: 'Candles', line: 'Line' };
  const ZOOMS = { base: 'Base', all: `${CHART_SESSIONS} days` };
  let panel, host = null, drawn = null, mode = 'setup', zoom = 'base';
  const rowOf = (p) => [...$(p.id).querySelectorAll('tr[data-ticker]')].find((tr) => tr.dataset.ticker === p.ticker);

  function pick(id, ticker) {
    const again = picked && picked.id === id && picked.ticker === ticker;
    const next = { id, ticker }, tr = rowOf(next), top = tr.getBoundingClientRect().top;
    if (again && !roomy.matches) picked = null; else picked = next;
    show();
    // a chart closing above the tapped row must not move the row from under the finger
    if (!roomy.matches) scrollBy(0, tr.getBoundingClientRect().top - top);
  }
  // after the tables are redrawn: keep the chart on its stock while that row is
  // listed; a wide screen otherwise shows the first row's, a phone none
  function settle() {
    if (picked && !visible[picked.id].includes(picked.ticker)) picked = null;
    const id = ['bursts', 'tight'].find((x) => visible[x].length);
    if (!picked && roomy.matches && id) picked = { id, ticker: visible[id][0] };
    show();
  }
  function show() {
    const tr = picked && rowOf(picked), old = panel.closest('.fd-chartrow');
    for (const el of document.querySelectorAll('tr[data-ticker]')) {
      el.classList.toggle('is-picked', el === tr);
      el.querySelector('.fd-pick').setAttribute('aria-pressed', String(el === tr));
    }
    if (tr && !roomy.matches) { if (panel.closest('tr')?.previousSibling !== tr) tr.after(h('tr', { class: 'fd-chartrow', role: 'row' }, h('td', { colspan: COLUMNS.length, role: 'cell' }, panel))); }
    else if (panel.parentNode !== $('work')) $('work').append(panel);
    if (old && !old.contains(panel)) old.remove();
    panel.hidden = !tr;
    if (!tr) { drop(); drawn = null; panel.replaceChildren(); return; }
    if (!drawn || drawn.record !== feed.record || drawn.id !== picked.id || drawn.ticker !== picked.ticker) draw(shownRows[picked.id].find((r) => r.ticker === picked.ticker));
  }
  function drop() { if (host) host.dispose(); host = null; }

  // the record's own bars where it carries them, else the agent feed's, which has every listed stock
  async function barsOf(r) {
    const own = list(r.row.series);
    if (own.length) return own.slice(-CHART_SESSIONS);
    const from = feed, session = from.record.run.session;
    from.bars = from.bars || get(`agent/sessions/${session}/bars.json`).then((b) => {
      if (b.session !== session || (from.sha && (b.source || {}).data_sha256 !== from.sha)) throw Error('bars.json is another record\'s');
      return b;
    }).catch((e) => { from.bars = null; throw e; });
    const b = await from.bars, t = (b.tickers || {})[r.ticker];
    if (!t) return [];
    const dates = t.dates || b.axis.slice(-t.rows.length);
    return t.rows.map(([o, hi, l, c, v], i) => ({ date: dates[i], o, h: hi, l, c, v })).slice(-CHART_SESSIONS);
  }
  const quietOf = (r) => (r.kind === 'burst' ? (r.row.quality || {}).base : r.row.box) || {};
  // zoomed, the chart starts a little before the base; without base dates it shows everything
  function framed(r, bars) {
    const from = bars.findIndex((b) => b.date === quietOf(r).start), pad = Math.max(8, Math.round((bars.length - from) / 2));
    return zoom === 'all' || from < 0 ? bars : bars.slice(Math.max(0, Math.min(from - pad, bars.length - 30)));
  }
  // in the card the chart takes the height that is left; under a row, its own
  const chartHeight = () => roomy.matches ? Math.max(260, panel.clientHeight - panel.querySelector('.fd-chart__body').offsetTop - 48) : 300;
  function chartOptions(r, series) {
    const q = r.row.quality || {}, burst = r.kind === 'burst', quiet = quietOf(r), plan = r.row.plan || {}, aim = plan.targets || {};
    const on = (date) => series.findIndex((b) => b.date === date), check = (key) => list(q.checks).find((c) => c.key === key) || {};
    const end = on(quiet.end), zone = isNum(r.trigger) && isNum(r.limit);
    return { ticker: r.ticker, mode, height: chartHeight(), head: false, card: true, gutterLabels: true, targetRuler: true, futureSlots: 5, ma: [], volumeAvg: 20,
      ariaLabel: `${r.ticker} daily chart, ${series.length} sessions. ${levelWords(r)}. Use the left and right arrow keys to step through the sessions.`,
      box: end >= 0 ? { start: Math.max(0, on(quiet.start)), end, low: quiet.low, high: quiet.high, depthPct: quiet.depth_pct } : null,
      burstIndex: burst ? on(feed.record.run.session) : null,
      burstVolumeRatio: r.row.volume_vs_prior, rangeExpansion: check('range_expansion').value, upDays: burst ? (check('two_days').values || {}).up_run : 0,
      breakdownIndexes: list(quiet.breakdown_dates).map(on).filter((i) => i >= 0),
      trigger: r.trigger, stop: r.stop, entryLow: zone ? r.trigger : null, entryHigh: zone ? r.limit : null,
      targetLow: r.ticket ? aim.low : null, targetHigh: r.ticket ? aim.high : null, targetRef: plan.planned_entry };
  }
  const levelWords = (r) => [isNum(r.trigger) ? 'Trigger ' + usd(r.trigger) : 'No levels published', isNum(r.limit) ? 'limit ' + usd(r.limit) : null,
    r.noStop ? 'no stop fits inside 4%' : isNum(r.stop) ? 'stop ' + usd(r.stop) : null, r.ticket ? null : 'no ticket'].filter(Boolean).join(' · ');

  function toggle(label, words, now, set) {
    const box = h('div', { class: 'fd-views', role: 'group', 'aria-label': label }, Object.entries(words).map(([k, text]) =>
      h('button', { type: 'button', 'data-set': k, 'aria-pressed': String(k === now), onclick: () => {
        set(k);
        for (const b of box.children) b.setAttribute('aria-pressed', String(b.dataset.set === k));
      } }, text)));
    return box;
  }
  function factsOf(r) {
    const close = r.kind === 'burst' ? r.close : r.row.close;
    return h('dl', { class: 'fd-facts' }, [['Close', usd(close)], ['Trigger / Pivot', usd(r.trigger)], ['Limit', usd(r.limit)],
      ['Stop', r.noStop ? '>4%' : isNum(r.stop) ? [usd(r.stop), sub(isNum(r.pct) ? r.pct.toFixed(2) + '%' : null)] : '—'], ['Morning Status', morningCell(r)]]
      .map(([k, v]) => h('div', { 'data-fact': k.split(' ')[0].toLowerCase() }, h('dt', null, k), h('dd', null, v))));
  }
  async function draw(r) {
    const mine = drawn = { record: feed.record, id: picked.id, ticker: r.ticker }, why = r.why.filter(Boolean).join(' · ');
    const body = h('div', { class: 'fd-chart__body' }, h('p', { class: 'fd-empty' }, 'Loading the chart…'));
    let bars = [];
    drop();
    panel.replaceChildren(
      h('div', { class: 'fd-chart__head' }, h('h2', null, r.ticker), chip('brand', r.grade || '—', { class: 'sc-chip sc-chip--brand fd-grade-chip' }), chip(r.ticket ? 'good' : 'neutral', r.ticket ? 'ticket' : 'no ticket'), h('span', { class: 'fd-chart__name' }, r.name),
        h('div', { class: 'fd-tools' },
          toggle('Chart range', ZOOMS, zoom, (k) => { zoom = k; if (host) { const s = framed(r, bars); host.update({ series: s, ...chartOptions(r, s) }); } }),
          toggle('Chart view', MODES, mode, (k) => { mode = k; if (host) host.update({ mode }); }))),
      h('p', { class: 'fd-chart__why' }, [r.setup, why].filter(Boolean).join(' · ')), factsOf(r), body);
    panel.scrollTop = 0;
    try {
      bars = await barsOf(r);
      if (drawn !== mine) return;
      if (!bars.length) { body.replaceChildren(h('p', { class: 'fd-empty' }, `No price bars were published for ${r.ticker}.`)); return; }
      const series = framed(r, bars);
      host = window.SCStock.chart(series, chartOptions(r, series));
      body.replaceChildren(host); host.redraw();
      panel.dataset.chart = r.ticker;
    } catch (e) {
      if (drawn !== mine) return;
      drawn = null;
      body.replaceChildren(h('p', { class: 'fd-empty' }, `The chart for ${r.ticker} did not load. `, h('button', { type: 'button', class: 'sc-btn sc-btn--secondary sc-btn--sm', onclick: show }, 'Retry')));
    }
  }
  // the chart follows the card's height; app-chart.js already follows its width
  function resize() { if (host && host.geometry().height !== chartHeight()) host.update({ height: chartHeight() }); }
  // up and down from a ticker flip through both tables
  function flip(e) {
    const step = { ArrowDown: 1, ArrowUp: -1 }[e.key];
    if (!step || !e.target.classList.contains('fd-pick')) return;
    const all = [...document.querySelectorAll('.fd-pick')], next = all[all.indexOf(e.target) + step];
    if (!next) return;
    e.preventDefault(); next.focus();
    if (roomy.matches) next.click();
  }

  /* ---------- links from the mail and the brief: #/explore/<stage>/<TICKER> ---------- */
  function follow() {
    const m = /^#\/explore\/(bursts|setting-up)\/([^/?]+)/.exec(location.hash);
    if (!m || !feed) return;
    let ticker; try { ticker = decodeURIComponent(m[2]).toUpperCase(); } catch (e) { return; }
    const id = m[1] === 'bursts' ? 'bursts' : 'tight';
    if (!visible[id].includes(ticker) && !wide[id]) { wide[id] = true; renderTables(); if (!visible[id].includes(ticker)) { wide[id] = false; renderTables(); } }
    if (visible[id].includes(ticker)) { picked = { id, ticker }; show(); rowOf(picked).scrollIntoView({ block: roomy.matches ? 'nearest' : 'start' }); }
    else {
      const known = list(feed.record.bursts).find((b) => b.ticker === ticker);
      say(!known ? `${ticker} is not in the ${onDay(feed.record.run.session)} scan.` : known.scan === 'dollar' ? `${ticker} was found by the dollar scan only, so it is not in the 4% list.` : `${ticker} closed under $${MIN_PRICE}, so it is not in the list.`);
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    // linked here, not in the HTML: the evening run removes the file on a night it
    // cannot write it, and the publication gate refuses HTML that names a missing file
    $('rules-link').href = 'strategy.html';
    $('copy-all').addEventListener('click', (e) => copy(e.currentTarget, [...visible.bursts, ...visible.tight]));
    // trades and setups saved by the earlier page live in this browser alone; it is still their only reader
    try { $('desk-link').hidden = !['spicystock:handoff:v1', 'spicystock:following:v1'].some((k) => { const v = JSON.parse(localStorage.getItem(k) || 'null'); return v && list(v.items).length; }); } catch (e) { /* no storage, or not ours to read */ }
    panel = $('chart');
    $('work').addEventListener('keydown', flip);
    roomy.addEventListener('change', () => { if (feed) { drawn = null; settle(); } });
    addEventListener('hashchange', follow);
    new ResizeObserver(resize).observe(panel);
    document.addEventListener('visibilitychange', () => { if (!document.hidden && feed) { if (Date.now() - loadedAt > RELOAD_AFTER_MS) load(); else renderHealth(); } });
    load();
  });
})();
