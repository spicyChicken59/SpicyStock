/* The morning go / cancel, read from orders-morning.json, for docs/index.html.
   Decides nothing: it prints the file the morning run publishes, and only when
   that file names the record on screen. A cancel withdraws an order the page
   would otherwise offer; a go never adds one. */
(function (w) {
  'use strict';
  const S = w.SCStock = w.SCStock || {};
  const WORDS = {
    gap_above_limit: 'opened over the limit', gap_below_floor: 'under the floor or stop', trigger_crossed: 'already through the trigger',
    news_or_sec_flag: 'event or SEC flag', halted: 'halted', halt_unknown: 'halt status unknown', outside_entry_window: 'checked outside the entry window',
    price_unknown: 'price unreadable', stale_data: 'no fresh price', not_checked: 'not in the check', night_not_allowed: 'night not cleared to trade',
    ticket_not_go: 'held by the evening checks'
  };
  const RELOAD_AFTER_MS = 5 * 60 * 1000;   // a tab brought back asks again after this
  let file = null, asked = 0, epoch = 0, tell = () => {};
  const clock = new Intl.DateTimeFormat('en-US', { timeZone: 'America/Chicago', hour: 'numeric', minute: '2-digit' });

  // the file, when it is this record's; the digest can settle after the fetch
  function bound() {
    const facts = S.observations ? S.observations.facts() : {};
    return file && Array.isArray(file.tickets) && facts.canonicalHash && file.data_sha256 === facts.canonicalHash ? file : null;
  }
  function load() {
    const mine = ++epoch;
    asked = Date.now();
    return fetch('orders-morning.json', { cache: 'no-cache' }).then((r) => (r.ok ? r.json() : null)).catch(() => null).then((next) => {
      if (mine !== epoch) return;
      file = next && next.kind === 'orders_morning' ? next : null;
      tell();
    });
  }
  function of(c) {
    if (!c || c.status !== 'ticket') return null;
    const f = bound(), kind = c.stage === 'bursts' ? 'burst' : 'anticipation';
    if (!f || f.status === 'pending') return { decision: 'pending', word: 'check pending', tone: 'neutral', why: '' };
    const t = f.tickets.find((x) => x && x.symbol === c.ticker && String(x.ticket_id).split(':')[1] === kind);
    if (f.status !== 'checked' || !t) return { decision: 'none', word: 'no morning check', tone: 'warn', why: '' };
    if (t.decision === 'go') return { decision: 'go', word: 'morning: go', tone: 'good', why: '' };
    return { decision: 'cancel', word: 'morning: cancel', tone: 'danger',
      why: (t.reasons || []).map((k) => WORDS[k] || String(k).replace(/_/g, ' ')).join(', ') };
  }
  // the reason an order is withdrawn, or null
  function cancelled(c) {
    const m = of(c);
    return m && m.decision === 'cancel' ? 'The morning check cancelled this ticket' + (m.why ? ': ' + m.why : '') + '.' : null;
  }
  // the night in one line, for the market card and the next action
  function summary(tickets) {
    const f = bound(), said = tickets.map((c) => [c, of(c)]);
    const at = f && f.status === 'checked' && f.morning_generated_at ? clock.format(new Date(f.morning_generated_at)) + ' CT' : '';
    const named = (word) => said.filter(([, m]) => m.decision === word).map(([c]) => c.ticker);
    const go = named('go'), cancel = named('cancel');
    if (!tickets.length) return { state: 'none', word: 'nothing to check', tone: 'neutral', text: 'no tickets' };
    if (go.length || cancel.length) return { state: 'checked', word: go.length + ' go · ' + cancel.length + ' cancel', tone: go.length ? 'good' : 'danger',
      text: [go.length ? 'go ' + go.join(', ') : '', cancel.length ? 'cancel ' + cancel.join(', ') : '', at].filter(Boolean).join(' · ') };
    const pending = said.some(([, m]) => m.decision === 'pending');
    return { state: pending ? 'pending' : 'none', word: pending ? 'check pending' : 'no check ran', tone: pending ? 'neutral' : 'warn', text: tickets.map((c) => c.ticker).join(', ') };
  }

  /* ---- tickers for DeepVue ---- */
  async function copyText(text) {
    try { await w.navigator.clipboard.writeText(text); return true; } catch (e) { /* older or locked-down browsers */ }
    const d = w.document, box = d.createElement('textarea');
    box.value = text; box.readOnly = true; box.className = 'sc-sr-only'; d.body.append(box); box.select();
    let ok = false; try { ok = d.execCommand('copy'); } catch (e) { /* said by the button */ }
    box.remove(); return ok;
  }
  function copyButton(key, label, tickers) {
    const list = [...new Set(tickers)], b = w.document.createElement('button');
    b.type = 'button'; b.className = 'sc-btn sc-btn--secondary sc-btn--sm'; b.dataset.copyTickers = key;
    b.textContent = label + ' · ' + list.length; b.disabled = !list.length; b.title = list.join(', ');
    let reset;
    b.addEventListener('click', async () => {
      const ok = await copyText(list.join(','));
      b.focus();
      b.textContent = ok ? 'Copied ' + list.length + ' ✓' : 'Copy failed';
      w.clearTimeout(reset); reset = w.setTimeout(() => { b.textContent = label + ' · ' + list.length; }, 1800);
    });
    return b;
  }

  w.document.addEventListener('visibilitychange', () => { if (!w.document.hidden && asked && Date.now() - asked > RELOAD_AFTER_MS) load(); });
  S.confirm = { load, of, cancelled, summary, copyButton, onChange: (f) => { tell = f; } };
})(window);
