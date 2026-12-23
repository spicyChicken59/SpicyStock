/* Reading aids only. Never scores a stock or changes a recorded verdict.
   Measurement definitions: src/quality.py and src/watchlist.py.
   Rationale and authorship: knowledge/method.md, knowledge/strategy.md,
   knowledge/reaction-discovery.md; every rule in order: knowledge/rules.md.
   Rules always belong to the loaded record. */
(function (w) {
  'use strict';
  const S = w.SCStock = w.SCStock || {};
  const terms = {
    momentum: ['Momentum burst', 'A sharp one-day move out of a quiet base. The 4% scan finds stocks up at least 4% on more volume than the day before; the dollar scan finds stocks that closed at least 90 cents over their open. Bonde’s observation is that such moves often run three to five days.'],
    anticipation: ['Setting up', 'A stock that already ran and has gone quiet: a few narrow days in a tight box. The trigger sits just over the box. These are measured, not graded.'],
    grade: ['Grade', 'A weighted score over the checks below. A+ and A are the top bands. A grade says how closely the burst matches the method, not how likely it is to work.'],
    checklist: ['The checks', 'Pass means the check met its recorded rule. Partial is in between. Fail is a weakness. A veto rules the setup out whatever the score. Not measured means unknown.'],
    market: ['Market light', 'Five breadth rules read off every stock measured that night: three can turn it red, two yellow, and green needs all five quiet. The two count thresholds are scaled to the number of stocks measured; the ratios are not.'],
    base: ['Base', 'The pause before the burst. Giveback is how much of the earlier run it gave up. Tightness compares its daily ranges with the sessions before it.'],
    volume: ['Volume ratio', 'The burst day’s volume divided by the previous session’s.'],
    range: ['Range expansion', 'The day’s high-to-low range, as a share of its close, against the widest of the days before it.'],
    data: ['Fresh or stale', 'The page is a snapshot from the evening run, not live prices. The strip at the top says when it ran, how many stocks had bars, and how old the Nasdaq list is.'],
    chart: ['Reading the chart', 'Candles are hollow when the close is at or over the open. Blue is up and gray is down in Setup; the burst day stays blue. The box is the base. The shaded band runs from the trigger to the limit, with the stop below. The aim marks are 8% and 20%, not forecasts.'],
    map: ['Reading the map', 'Left to right is the day’s gain; bottom to top is the volume ratio, on a compressed scale. Filled circles were also read by the chart reader; hollow ones have the checklist grade alone.'],
    compare: ['Comparing two stocks', 'Marked rows are where the two differ, not which is better. Each chart keeps its own prices and dates.']
  };
  const number = x => typeof x === 'number' && Number.isFinite(x);
  const val = (x, unit = '') => number(x) ? String(x) + unit : 'not measured';
  const pc = x => number(x) ? String(Number((x * 100).toPrecision(15))) + '%' : 'not measured';
  const bool = (x, yes, no) => x === true ? yes : x === false ? no : 'not measured';
  const clean = s => String(s || '').replace(/(\d+)\.0+(?!\d)/g, '$1').replace(/\s+/g, ' ').trim();
  const titles = {
    two_days: 'Fresh, not already running?', linearity: 'Was the run-up smooth?',
    young_trend: 'Early in the move?', narrow_or_negative: 'Quiet the day before?',
    consolidation: 'Was the base tight?', close_near_high: 'Closed near the high?',
    range_expansion: 'Did the range expand?', volume: 'Did volume rise?'
  };
  function verdict(check, vetoed) {
    if (vetoed) return 'veto';
    if (!check) return 'not measured';
    const recorded = String(check.status || '').toLowerCase();
    if (recorded === 'unmeasured' || recorded === 'not measured') return 'not measured';
    if (recorded === 'pass' || recorded === 'fail' || recorded === 'partial') return recorded;
    if (recorded) return 'not measured';
    if (check.partial === true || check.marginal === true) return 'partial';
    return check.pass === true ? 'pass' : check.pass === false ? 'fail' : 'not measured';
  }
  function explain(check, rules) {
    const c = check || {}, v = c.values || {}, q = rules || {};
    const out = { title: titles[c.key] || c.label || 'Recorded criterion', observed: c.display || 'not measured in this record',
      rule: c.threshold || 'not recorded', known: false };
    let expected, observed, rule;
    const n = k => val(q[k]), p = k => pc(q[k]);
    switch (c.key) {
      case 'two_days':
        expected = `up_run <= ${n('max_up_run')}, counting days above +${n('up_day_pct_exclusive')}%; veto at ${n('veto_up_days')}+ up closes of any size`;
        observed = `Up ${val(v.up_run)} days in a row over +${n('up_day_pct_exclusive')}% before the burst; ${val(v.up_closes)} rising closes of any size.`;
        rule = `At most ${n('max_up_run')} counted up sessions; ${n('veto_up_days')} or more consecutive rising closes is a veto. Small non-negative days do not add to or break the first count.`;
        break;
      case 'linearity':
        expected = `ER >= ${n('min_er')} or R2 >= ${n('min_r2')} (both for A+); failing is a veto`;
        observed = `Trend fit ${val(v.r2)}, efficiency ${val(v.er)}, over a ${val(v.leg_sessions)}-session run of ${val(v.leg_gain_pct, '%')}.`;
        rule = `ER ≥ ${n('min_er')} OR R² ≥ ${n('min_r2')}. Failure is a veto.`;
        break;
      case 'young_trend':
        expected = `prior breakouts since the move started <= ${n('max_prior_breakouts')} (0 for A+)`;
        observed = `Breakouts before this one: ${val(v.breakouts_in_move)}. The move is ${val(v.sessions_since_move_start)} sessions old, up ${val(v.gain_since_move_start_pct, '%')}.`;
        rule = `At most ${n('max_prior_breakouts')} prior breakouts since that move start.`;
        break;
      case 'narrow_or_negative':
        expected = `prior day negative or range < ${n('narrow_range_pct_exclusive')}% (A+: negative and under its ${n('narrow_norm_sessions')}-session median range)`;
        observed = `Closed ${val(v.prior_day_pct, '%')} with a ${val(v.prior_range_pct, '%')} range; ${val(v.median_range_pct, '%')} is usual.`;
        rule = `Prior close below its previous close OR range < ${n('narrow_range_pct_exclusive')}% of its close.`;
        break;
      case 'consolidation':
        expected = `base ${n('base_min')}-${n('base_max')} sessions, breakdowns <= ${n('max_breakdowns')}, giveback <= ${n('max_giveback')}, tightness <= ${n('max_tightness')} (A+: 0 breakdowns, 0 bursts inside, giveback <= ${n('a_plus_max_giveback')}, tightness <= ${n('a_plus_max_tightness')}, base volume under the leg's and the ${n('volume_avg_sessions')}-session average)`;
        observed = `${val(v.base_sessions)} sessions, breakdowns ${val(v.breakdowns)}, gave back ${pc(v.giveback)} of the run, daily range ${val(v.tightness, '×')} normal.`;
        rule = `${n('base_min')}–${n('base_max')} sessions; breakdowns ≤ ${n('max_breakdowns')}; giveback ≤ ${p('max_giveback')}; range ratio ≤ ${n('max_tightness')}×.`;
        break;
      case 'close_near_high':
        expected = `close_pos >= ${n('min_close_pos')} and close > open (A+ >= ${n('a_plus_close_pos')}; partial from ${n('partial_close_pos')})`;
        observed = `Closed ${pc(v.close_pos)} of the way up the day’s range, ${bool(v.close_above_open, 'above its open', 'at or below its open')}.`;
        rule = `At least ${p('min_close_pos')} of that low-to-high range AND close above open.`;
        break;
      case 'range_expansion':
        expected = `today's range over the largest of the prior ${n('re_window')} >= ${n('min_range_expansion')} (A+: also over the prior ${n('re_window_long')})`;
        observed = `${val(v.bar_range_pct, '%')} range, ${val(v.vs_prior_5, '×')} the widest of the prior ${n('re_window')} sessions.`;
        rule = `Range ratio ≥ ${n('min_range_expansion')}× versus the largest of the prior ${n('re_window')} sessions.`;
        break;
      case 'volume':
        expected = `volume > prior session (A+: rank <= ${n('a_plus_max_volume_rank')} of the last ${n('volume_rank_sessions')}); a base over ${n('cv_base_sessions_exclusive')} sessions also needs >= ${n('cv_min_volume')}x the ${n('volume_avg_sessions')}-session average`;
        observed = `${val(v.volume_vs_prior, '×')} the prior session, ${val(v.volume_vs_avg50, '×')} the ${n('volume_avg_sessions')}-session average.`;
        rule = `More volume than the prior session. A base over ${n('cv_base_sessions_exclusive')} sessions also requires ≥ ${n('cv_min_volume')}× the prior ${n('volume_avg_sessions')}-session average (burst excluded).`;
        break;
    }
    // Do not apply today's defaults to an older or unfamiliar record. Matching
    // the archived expression and required bases recognises a format, not a score.
    const bases = { consolidation: ['tightness_norm_sessions'], volume: [], linearity: [], young_trend: [], two_days: [], narrow_or_negative: [], close_near_high: [], range_expansion: [] };
    if (expected && !expected.includes('not measured') && (bases[c.key] || []).every(k => number(q[k])) && clean(expected) === clean(c.threshold)) {
      Object.assign(out, { observed, rule, known: true });
    }
    return out;
  }
  function helpSystem(onRead) {
    const d = w.document;
    let trigger = null, popup = null, explicit = false, timer = null, returning = null;
    const make = (tag, text, cls) => { const e = d.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; };
    function dismiss(back) {
      w.clearTimeout(timer);
      const old = trigger;
      if (old) old.setAttribute('aria-expanded', 'false');
      if (popup) { if (popup.hidePopover && popup.matches(':popover-open')) popup.hidePopover(); popup.remove(); }
      trigger = popup = null; explicit = false;
      if (back && old && old.isConnected) { returning = old; old.focus({ preventScroll: true }); w.setTimeout(() => { returning = null; }, 0); }
    }
    function position() {
      if (!trigger || !popup) return;
      const r = trigger.getBoundingClientRect();
      if (!trigger.isConnected || r.bottom < 0 || r.top > w.innerHeight) { dismiss(false); return; }
      for (let parent = trigger.parentElement; parent && parent !== d.body; parent = parent.parentElement) {
        if (/auto|scroll|hidden|clip/.test(w.getComputedStyle(parent).overflowY)) {
          const clip = parent.getBoundingClientRect();
          if (r.bottom <= clip.top || r.top >= clip.bottom) { dismiss(false); return; }
        }
      }
      const edge = 12, gap = 8;
      // CSS text enlargement scales top-layer coordinates as well as content.
      const scale = popup.getBoundingClientRect().width / popup.offsetWidth || 1;
      popup.style.maxWidth = (w.innerWidth - 2 * edge) / scale + 'px';
      popup.style.maxHeight = (w.innerHeight - 2 * edge) / scale + 'px';
      const p = popup.getBoundingClientRect();
      const top = r.bottom + gap + p.height <= w.innerHeight - edge ? r.bottom + gap : Math.max(edge, r.top - p.height - gap);
      popup.style.top = Math.round(top / scale) + 'px';
      popup.style.left = Math.round(Math.max(edge, Math.min(r.left, w.innerWidth - p.width - edge)) / scale) + 'px';
    }
    function deferClose() {
      w.clearTimeout(timer);
      if (!explicit) timer = w.setTimeout(() => {
        if (popup && !popup.matches(':hover') && !popup.contains(d.activeElement) && trigger && !trigger.matches(':hover') && d.activeElement !== trigger) dismiss(false);
      }, 250);
    }
    function open(button, deliberate) {
      w.clearTimeout(timer);
      if (returning === button) return;
      if (trigger === button && popup) { if (deliberate) { explicit = true; popup.querySelector('button').focus(); } return; }
      dismiss(false); trigger = button; explicit = !!deliberate;
      const topic = button.dataset.helpTopic, term = terms[topic];
      popup = make('aside', '', 'ss-help-popover'); popup.id = 'ss-reading-help';
      popup.setAttribute('role', 'region'); popup.setAttribute('aria-labelledby', 'ss-help-heading'); popup.setAttribute('popover', 'manual');
      const title = make('strong', term[0]); title.id = 'ss-help-heading';
      const close = make('button', 'Close', 'sc-btn sc-btn--ghost sc-btn--sm'); close.type = 'button'; close.setAttribute('aria-label', 'Close help'); close.addEventListener('click', () => dismiss(true));
      const head = make('div', '', 'ss-help-popover__head'); head.append(title, close);
      const more = make('a', 'Read more in Method'); more.href = '#/method/' + topic;
      more.addEventListener('click', e => { e.preventDefault(); const from = trigger; dismiss(false); onRead(topic, from); });
      popup.append(head, make('p', term[1]), more);
      popup.addEventListener('pointerenter', () => w.clearTimeout(timer)); popup.addEventListener('pointerleave', deferClose);
      popup.addEventListener('focusin', () => w.clearTimeout(timer)); popup.addEventListener('focusout', deferClose);
      (button.closest('dialog[open]') || d.body).appendChild(popup);
      if (popup.showPopover) popup.showPopover();
      button.setAttribute('aria-expanded', 'true'); position();
      if (deliberate) close.focus();
    }
    function button(topic, label) {
      const b = make('button', (label || terms[topic][0]) + ' ?', 'ss-help'); b.type = 'button';
      b.dataset.helpTopic = topic; b.setAttribute('aria-label', 'Help: ' + (label || terms[topic][0]));
      b.setAttribute('aria-expanded', 'false'); b.setAttribute('aria-controls', 'ss-reading-help');
      b.addEventListener('pointerenter', e => { if (e.pointerType !== 'touch') open(b, false); });
      b.addEventListener('pointerleave', deferClose); b.addEventListener('focus', () => open(b, false)); b.addEventListener('blur', deferClose);
      b.addEventListener('click', e => { e.preventDefault(); e.stopPropagation(); if (trigger === b && explicit) dismiss(true); else open(b, true); });
      return b;
    }
    d.addEventListener('keydown', e => { if (e.key === 'Escape' && popup) { e.preventDefault(); e.stopImmediatePropagation(); dismiss(true); } }, true);
    d.addEventListener('pointerdown', e => { if (popup && !popup.contains(e.target) && trigger !== e.target && !trigger.contains(e.target)) dismiss(false); }, true);
    d.addEventListener('scroll', position, true); w.addEventListener('resize', position);
    return { button, dismiss };
  }
  S.reading = { terms, verdict, explain, helpSystem };
})(window);
