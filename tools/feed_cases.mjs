/* The site's page (docs/index.html): the Signal & Health Feed.

   Each case serves one published record, with its own companion files, through
   the routes the page itself asks, and holds what is drawn and what is copied
   to that record. The committed files are one case; the rest are the
   pipeline's own fixtures, or one of them with a field moved. */
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const json = async (name) => JSON.parse(await readFile(path.join(ROOT, name), 'utf8'));
const copyOf = (v) => JSON.parse(JSON.stringify(v));
const FILES = ['reader.json', 'data.json', 'morning.json', 'orders-morning.json', 'brief.json'];
const BARS = /^agent\/sessions\/[^/]+\/bars\.json$/;
const HEADINGS = ['Ticker', 'Grade / Setup', 'Trigger / Pivot', 'Stop %', 'Morning Status', 'Withheld / Flag Reason'];
// what the owner asked to be gone from the page, wherever it would be drawn
const REMOVED = /my setups|public-model outcomes|open model plans|how to read spicystock|one burst at a time|sizing assumptions|reader review|\d shares\b/i;

export async function checkFeed({ browser, base, check, eq, shotsDir }) {
  async function open(files, { now, width = 1280, theme = 'dark', hash = '', storage = null, noClipboard = false } = {}) {
    const context = await browser.newContext({ viewport: { width, height: 900 }, colorScheme: theme, permissions: ['clipboard-read', 'clipboard-write'] });
    const page = await context.newPage(), errors = [], asked = [];
    await context.route(/fonts\.g(oogleapis|static)\.com/, (r) => r.fulfill({ status: 200, contentType: 'text/css', body: '' }));
    page.on('pageerror', (e) => errors.push('pageerror: ' + e.message));
    page.on('console', (m) => { if (['error', 'warning'].includes(m.type())) errors.push(`${m.type()}: ${m.text()}`); });
    page.on('request', (r) => asked.push(new URL(r.url()).pathname.replace(/^\/docs\//, '')));
    if (files) await context.route((u) => FILES.includes(u.pathname.replace('/docs/', '')) || BARS.test(u.pathname.replace('/docs/', '')), (route) => {
      const body = files[new URL(route.request().url()).pathname.replace('/docs/', '')];
      return body === undefined ? route.fulfill({ status: 404, body: '' }) : route.fulfill({ contentType: 'application/json', body: typeof body === 'string' ? body : JSON.stringify(body) });
    });
    if (now) await page.clock.setFixedTime(new Date(now));
    if (storage) await context.addInitScript((s) => { for (const [k, v] of Object.entries(s)) localStorage.setItem(k, v); }, storage);
    if (noClipboard) await context.addInitScript(() => { navigator.clipboard.writeText = () => Promise.reject(new Error('blocked')); });
    await page.goto(base + '/docs/' + hash, { waitUntil: 'load' });
    await page.waitForFunction(() => document.documentElement.dataset.feed, null, { timeout: 15000 });
    return { page, context, errors, asked, close: () => context.close() };
  }
  const tickers = (page, id) => page.locator(`#${id} tr[data-ticker]`).evaluateAll((els) => els.map((e) => e.dataset.ticker));
  const row = (page, id, t) => page.locator(`#${id} tr[data-ticker="${t}"]`);
  const cell = async (page, id, t, name) => (await row(page, id, t).locator(`.fd-${name}`).innerText()).replace(/\s+/g, ' ').trim();
  const bar = async (page) => (await page.locator('#health').innerText()).replace(/\s+/g, ' ');
  const flagged = (page, label) => page.locator('.fd-health__item', { hasText: label }).getAttribute('data-tone');
  const clipboard = (page) => page.evaluate(() => navigator.clipboard.readText());
  // the stock the chart panel says it shows, once its chart is drawn
  const charted = async (page, t) => { await page.waitForFunction((x) => document.querySelector('#chart .sc-chart') && document.getElementById('chart').dataset.chart === x, t, { timeout: 5000 }).catch(() => {}); return (await page.locator('#chart h2').allInnerTexts())[0]; };
  const facts = (page) => page.locator('.fd-facts [data-fact]').evaluateAll((els) => Object.fromEntries(els.map((e) => [e.dataset.fact, e.querySelector('dd').innerText.replace(/\s+/g, ' ').trim()])));
  const marked = (page) => page.locator('.is-picked').evaluateAll((els) => els.map((e) => e.dataset.ticker));
  const wrap = (record, sha = 'a'.repeat(64)) => ({ projection_version: 1, canonical: { sha256: sha }, data: record });

  /* the committed publication, exactly as Pages serves it */
  {
    const record = (await json('docs/reader.json')).data, canonical = await json('docs/data.json');
    const four = canonical.bursts.filter((b) => ['burst', 'both'].includes(b.scan) && b.close >= 5);
    const top = four.filter((b) => ['A+', 'A'].includes(b.grade)).map((b) => b.ticker), coils = canonical.watchlist.top.map((w) => w.ticker);
    for (const [width, theme] of [[1280, 'dark'], [1280, 'light'], [390, 'dark'], [390, 'light'], [320, 'dark'], [820, 'light']]) {
      const at = `live ${width} ${theme}`, o = await open(null, { width, theme }), { page } = o;
      eq(`${at}: loads with no console error or warning`, o.errors, []);
      check(`${at}: nothing scrolls sideways`, await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      eq(`${at}: 4% bursts are data.json's A+ / A at $5 and up`, await tickers(page, 'bursts'), top);
      eq(`${at}: tight anticipation is watchlist.top`, await tickers(page, 'tight'), coils);
      if (shotsDir) await page.screenshot({ path: path.join(shotsDir, `feed-${width}-${theme}.png`), fullPage: true });
      if (width !== 1280 || theme !== 'dark') { await o.close(); continue; }
      eq(`${at}: asks for the compact record and its companions, once each`, FILES.map((f) => o.asked.filter((a) => a === f).length), [1, 0, 1, 1, 1]);
      eq(`${at}: loads its own two assets and the chart's`, o.asked.filter((a) => /^[\w-]+\.(js|css)$/.test(a)).sort(), ['app-chart.js', 'feed.css', 'feed.js']);
      eq(`${at}: the footer links the rules page`, await page.locator('.fd-foot a:visible').evaluateAll((els) => els.map((e) => e.getAttribute('href'))), ['strategy.html']);
      const b = canonical.breadth, text = (await page.locator('.fd-metrics').innerText()).replace(/\s+/g, ' ');
      eq(`${at}: breadth prints the record's six figures`, text, `4% up ${b.up4.toLocaleString('en-US')} 4% down ${b.down4.toLocaleString('en-US')} 5-day ratio ${b.ratio_5d.toFixed(2)} 10-day ratio ${b.ratio_10d.toFixed(2)} Up 50% / month ${b.up50_month.toLocaleString('en-US')} Above 40MA ${b.pct_above_40ma.toFixed(1)}%`);
      eq(`${at}: the light is the record's`, await page.locator('#light').innerText(), b.regime.verdict.toUpperCase());
      eq(`${at}: status pill`, (await page.locator('#run-status').innerText()).split(' ')[0].toLowerCase(), record.run.status);
      check(`${at}: the removed sections are gone`, !REMOVED.test(await page.locator('body').innerText()));
      eq(`${at}: both tables carry the six columns`, await page.locator('.fd-table').evaluateAll((ts) => ts.map((t) => [...t.querySelectorAll('thead th')].map((x) => x.textContent))), Array((top.length ? 1 : 0) + (coils.length ? 1 : 0)).fill(HEADINGS));
      check(`${at}: the first stock's chart is drawn beside the tables`, await charted(page, [...top, ...coils][0]) === [...top, ...coils][0] && await page.evaluate(() => document.getElementById('chart').getBoundingClientRect().left > document.getElementById('bursts').getBoundingClientRect().right));
      await page.locator('[data-view="all"]').first().click();
      eq(`${at}: All shows every 4% burst at $5 and up`, await tickers(page, 'bursts'), four.map((x) => x.ticker));
      await page.locator('[data-view="all"]').nth(1).click();
      // every stock either table can list has a chart, whichever file carries its bars
      const listed = await page.locator('.fd-pick').count(), blank = [];
      for (let i = 0; i < listed; i++) {
        const button = page.locator('.fd-pick').nth(i), t = await button.innerText();
        await button.click();
        if (await charted(page, t) !== t || !(await page.locator('#chart svg.sc-chart__svg, #chart .sc-chart svg').count())) blank.push(t);
      }
      eq(`${at}: every listed stock has a chart`, [listed, blank], [four.length + canonical.watchlist.top.length + canonical.watchlist.also_quiet.length, []]);
      eq(`${at}: the agent feed's bars are asked for once`, o.asked.filter((a) => BARS.test(a)).length, 1);
      eq(`${at}: one chart is alive after them all`, await page.evaluate(() => SCStock.liveCharts()), 1);
      eq(`${at}: still no console error`, o.errors, []);
      await o.close();
    }
  }

  /* the pipeline's full night, with the morning check that belongs to it */
  const full = await json('tests/fixtures/page/full.json');
  full.run.run_id = 'synthetic-morning-full';   // the run those morning fixtures were made for
  const morning = await json('tests/fixtures/morning/observed.json'), orders = await json('tests/fixtures/orders/morning/observed.json'), pending = await json('tests/fixtures/orders/morning/pending.json');
  const sha = morning.publication.data_sha256, files = { 'reader.json': wrap(full, sha), 'brief.json': {}, 'morning.json': morning, 'orders-morning.json': orders };
  const AFTER = '2026-09-11T14:05:00Z', EVENING = '2026-09-10T23:00:00Z';
  {
    const o = await open(files, { now: AFTER }), { page } = o;
    eq('full: A+ / A 4% bursts in rank order, the dollar-only name left out', await tickers(page, 'bursts'), ['AAPL', 'AMD', 'NVDA', 'TSLA']);
    eq('full: a ticket shows its buy stop and its stop from the limit', [await cell(page, 'bursts', 'AAPL', 'trigger'), await cell(page, 'bursts', 'AAPL', 'stop')], ['$124.33', '3.99%']);
    eq('full: a cancelled ticket says so, why, and on what quote', await cell(page, 'bursts', 'AAPL', 'morning'), 'CANCEL night not cleared to trade, held by evening checks, already through the trigger · $125.00 × $125.02');
    eq('full: the ticket is marked', await cell(page, 'bursts', 'AAPL', 'why'), 'ticket SEC 8-K item 1.01 · earnings due in the hold');
    eq('full: no stop inside 4% is never a number', await cell(page, 'bursts', 'TSLA', 'stop'), '>4%');
    check('full: a name past the slot cap says the cap', /slot cap/.test(await cell(page, 'bursts', 'AMD', 'why')));
    eq('full: a name without a ticket has no morning decision', await cell(page, 'bursts', 'AMD', 'morning'), '—');
    check('full: the morning check time is Chicago time', (await bar(page)).includes('Morning Fri, 9/11, 8:35 AM CT'), await bar(page));

    await page.locator('#bursts [data-copy]').click();
    eq('copy: bursts, comma-separated with no spaces', await clipboard(page), 'AAPL,AMD,NVDA,TSLA');
    check('copy: the button confirms', /^Copied 4/.test(await page.locator('#bursts [data-copy]').innerText()));
    await page.locator('#tight [data-copy]').click();
    eq('copy: tight anticipation', await clipboard(page), 'COIL');
    await page.locator('#copy-all').click();
    eq('copy all: both tables', await clipboard(page), 'AAPL,AMD,NVDA,TSLA,COIL');
    await page.locator('#bursts [data-view="all"]').click();
    eq('toggle: focus stays on the pressed view', await page.evaluate(() => document.activeElement.dataset.view), 'all');
    await page.locator('#copy-all').click();
    eq('copy all: copies the rows on screen', await clipboard(page), 'AAPL,AMD,NVDA,TSLA,PLUG,COIL');
    eq('full: no error', o.errors, []);
    await o.close();
  }
  {
    const both = copyOf(full); both.watchlist.top[0].ticker = 'AMD';
    const o = await open({ 'reader.json': wrap(both) }, { now: EVENING });
    await o.page.locator('#copy-all').click();
    eq('copy all: a ticker in both tables is copied once', await clipboard(o.page), 'AAPL,AMD,NVDA,TSLA');
    await o.close();
    const blocked = await open(files, { now: AFTER, noClipboard: true });
    await blocked.page.locator('#copy-all').click();
    eq('copy: falls back when the clipboard API is refused', [await clipboard(blocked.page), /^Copied 5/.test(await blocked.page.locator('#copy-all').innerText())], ['AAPL,AMD,NVDA,TSLA,COIL', true]);
    await blocked.close();
  }
  {
    const go = copyOf(orders); go.tickets[0].decision = 'go'; go.tickets[0].reasons = [];
    let o = await open({ ...files, 'orders-morning.json': go }, { now: AFTER });
    check('morning: a go is a GO', (await cell(o.page, 'bursts', 'AAPL', 'morning')).startsWith('GO'));
    await o.close();
    // the evening writes a pending file; this morning's receipt is still last night's
    const last = copyOf(morning); last.publication.run_id = 'the-night-before';
    o = await open({ ...files, 'morning.json': last, 'orders-morning.json': { ...pending, data_sha256: sha } }, { now: EVENING });
    eq('morning: before the check, pending and due, unflagged', [await cell(o.page, 'bursts', 'AAPL', 'morning'), (await bar(o.page)).includes('Morning due for Fri, 9/11'), await flagged(o.page, 'Morning')], ['check pending', true, 'ok']);
    await o.close();
    o = await open({ ...files, 'morning.json': last, 'orders-morning.json': { ...orders, data_sha256: 'b'.repeat(64) } }, { now: AFTER });
    eq('morning: another record\'s go/cancel is never shown', await cell(o.page, 'bursts', 'AAPL', 'morning'), 'check pending');
    eq('morning: a check that never ran is flagged once the window ends', [(await bar(o.page)).includes('Morning no check for Fri, 9/11'), await flagged(o.page, 'Morning')], [true, 'danger']);
    await o.close();
    o = await open({ 'reader.json': wrap(full, sha), 'morning.json': morning }, { now: AFTER });
    check('morning: a receipt alone shows its price and claims no decision', /^last \$125\.00 no go\/cancel published$/.test(await cell(o.page, 'bursts', 'AAPL', 'morning')), await cell(o.page, 'bursts', 'AAPL', 'morning'));
    await o.close();
  }

  /* health flags */
  {
    const listed = (fetched, kind = 'directory_cache') => { const r = copyOf(full); r.run.universe = { ...r.run.universe, source_kind: kind, fetched_at: fetched }; return { 'reader.json': wrap(r) }; };
    for (const [name, data, want, words] of [
      ['listings from the session itself', listed('2026-09-10T22:20:00Z', 'directory_live'), 'ok', 'Nasdaq list Thu, 9/10'],
      ['listings fetched after midnight UTC belong to the New York day', listed('2026-09-11T01:00:00Z', 'directory_live'), 'ok', 'Nasdaq list Thu, 9/10'],
      ['listings one session old', listed('2026-09-09T22:20:00Z'), 'warn', 'Wed, 9/9 · 1 session old'],
      ['listings three sessions old, Labor Day not counted', listed('2026-09-04T22:20:00Z'), 'danger', 'Fri, 9/4 · 3 sessions old'],
      ['a seed list in place of the directory', listed(null, 'seed'), 'danger', 'not the Nasdaq directory'],
    ]) {
      const o = await open(data, { now: EVENING });
      eq(`health: ${name}`, [await flagged(o.page, 'Nasdaq list'), (await bar(o.page)).includes(words)], [want, true]);
      await o.close();
    }
    for (const [name, now, want, words] of [
      ['the evening it is published', EVENING, 'ok', 'Evening Thu, 9/10, 5:30 PM CT'],
      ['the next session closed and tonight\'s run is still due', '2026-09-11T21:00:00Z', 'ok', 'Evening Thu, 9/10, 5:30 PM CT Morning'],
      ['past the evening\'s retry slot', '2026-09-12T01:00:00Z', 'warn', '1 session behind'],
      ['the weekend after a missed Friday', '2026-09-12T14:00:00Z', 'warn', '1 session behind'],
      ['past the next open', '2026-09-14T14:00:00Z', 'danger', '1 session behind'],
      ['days later, before an open', '2026-09-16T12:00:00Z', 'danger', '3 sessions behind'],
    ]) {
      const o = await open({ 'reader.json': wrap(full) }, { now });
      eq(`health: ${name}`, [await flagged(o.page, 'Evening'), (await bar(o.page)).includes(words)], [want, true]);
      await o.close();
    }
    const partial = await json('tests/fixtures/page/partial.json'), o = await open({ 'reader.json': wrap(partial) }, { now: EVENING, width: 390 });
    eq('health: thin coverage is flagged and never rounded up', [await flagged(o.page, 'Bars'), (await bar(o.page)).includes('Bars 65.6%')], ['danger', true]);
    await o.page.locator('#run-status summary').click();
    check('health: the pill opens to the run\'s own problem', (await o.page.locator('.fd-pill__body').innerText()).includes(partial.run.problems[0].message));
    check('health: the open problem stays on a phone screen', await o.page.locator('.fd-pill__body').evaluate((e) => { const r = e.getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth; }));
    eq('an empty scan says so and copies nothing', [await o.page.locator('#bursts .fd-empty').innerText(), await o.page.locator('#bursts [data-copy]').isDisabled()], ['No A+ or A 4% bursts in this scan.', true]);
    await o.close();
  }

  /* the light, the gate, and a name's levels without a ticket */
  for (const [variant, light] of [['full', 'GREEN'], ['yellow', 'YELLOW'], ['red', 'RED']]) {
    const data = await json(`tests/fixtures/page/${variant}.json`), o = await open({ 'reader.json': wrap(data) }, { now: EVENING });
    eq(`${variant}: the light`, [await o.page.locator('#light').innerText(), await o.page.locator('.fd-light').getAttribute('data-light')], [light, light.toLowerCase()]);
    check(`${variant}: the gate names each condition`, /paper only/i.test(await o.page.locator('#gate').innerText()) && (await o.page.locator('#gate li').count()) === data.run.go_live.criteria.length);
    if (variant === 'red') check('red: every burst says the light refuses it', (await o.page.locator('#bursts .fd-why').allInnerTexts()).every((t) => t.includes('RED light: no new longs')));
    await o.close();
  }
  {
    const ready = copyOf(full); ready.run.go_live.ready = true;
    Object.assign(ready.bursts.find((b) => b.ticker === 'PLUG'), { grade: 'A', grade_mechanical: 'A+' });
    const levels = { identity: { run_id: full.run.run_id, published_at: full.run.published_at }, candidates: { detailed: [{ ticker: 'PLUG', research_levels: { trigger: 12.34, stop: 11.9, limit: 12.4, stop_pct_at_limit: 4.03 } }] } };
    let o = await open({ 'reader.json': wrap(ready), 'brief.json': levels }, { now: EVENING });
    eq('gate: ready is said', (await o.page.locator('#gate .sc-chip').innerText()).toLowerCase(), 'go-live ready');
    eq('a burst without a ticket takes the brief\'s levels', [await cell(o.page, 'bursts', 'PLUG', 'trigger'), await cell(o.page, 'bursts', 'PLUG', 'stop')], ['$12.34', '4.03%']);
    await row(o.page, 'bursts', 'PLUG').click();
    eq('and its card says them too', await facts(o.page), { close: `$${ready.bursts.find((b) => b.ticker === 'PLUG').close.toFixed(2)}`, trigger: '$12.34', limit: '$12.40', stop: '$11.90 4.03%', morning: '—' });
    check('and says the chart review moved its grade', (await cell(o.page, 'bursts', 'PLUG', 'why')).includes('chart review A+ → A'));
    await o.close();
    levels.identity.published_at = '2026-09-09T22:30:00+00:00';
    o = await open({ 'reader.json': wrap(ready), 'brief.json': levels }, { now: EVENING });
    eq('another night\'s brief gives no levels', await cell(o.page, 'bursts', 'PLUG', 'trigger'), '—');
    await o.close();
  }

  /* links the mail and the brief already carry */
  {
    let o = await open(files, { now: AFTER, hash: '#/explore/bursts/PLUG' });
    eq('link: a lower grade opens the full list and is marked', [await row(o.page, 'bursts', 'PLUG').getAttribute('class'), (await tickers(o.page, 'bursts')).length], ['is-picked', 5]);
    await o.page.evaluate(() => { location.hash = '#/explore/setting-up/COIL'; });
    await o.page.waitForFunction(() => document.querySelector('#tight tr[data-ticker="COIL"]').classList.contains('is-picked'));
    eq('link: the mark moves with the hash', await o.page.locator('.is-picked').count(), 1);
    eq('link: the chart follows', await charted(o.page, 'COIL'), 'COIL');
    await o.page.evaluate(() => { location.hash = '#/explore/bursts/MSFT'; });
    await o.page.waitForFunction(() => document.getElementById('note').textContent.includes('MSFT'));
    check('link: a dollar-scan name says why it has no row', /dollar scan only/.test(await o.page.locator('#note').innerText()));
    await o.close();
  }

  /* the chart: one stock at a time, picked from either table */
  {
    const o = await open(files, { now: AFTER }), { page } = o, dates = (t) => (full.bursts.find((b) => b.ticker === t).series || []).slice(-60);
    eq('chart: opens on the first row', [await charted(page, 'AAPL'), await marked(page)], ['AAPL', ['AAPL']]);
    const a = full.bursts.find((b) => b.ticker === 'AAPL'), g = await page.evaluate(() => { const x = document.querySelector('#chart .sc-chart').geometry(); return { n: x.n, last: x.bars[x.n - 1].date, close: x.lastClose, burst: x.burst && x.burst.date, trigger: x.trigger.price, stop: x.stop.price, base: x.box && [x.box.low, x.box.high] }; });
    const framed = dates('AAPL').findIndex((x) => x.date === a.quality.base.start);
    eq('chart: draws the record\'s bars and the row\'s own levels', g, { n: 30, last: full.run.session, close: a.close, burst: full.run.session, trigger: a.plan.entry_ref, stop: a.plan.stop, base: [a.quality.base.low, a.quality.base.high] });
    eq('card: the row\'s own figures', await facts(page), { close: `$${a.close.toFixed(2)}`, trigger: `$${a.plan.entry_ref.toFixed(2)}`, limit: `$${a.plan.limit.toFixed(2)}`, stop: `$${a.plan.stop.toFixed(2)} 3.99%`, morning: await cell(page, 'bursts', 'AAPL', 'morning') });
    eq('card: grade, ticket and reason', [(await page.locator('.fd-chart__head .sc-chip').allInnerTexts()), (await page.locator('.fd-chart__why').innerText()).includes('earnings due in the hold')], [['A+', 'ticket'], true]);
    check('chart: zoomed, the whole base is in view with a run-up before it', framed > 30 && dates('AAPL').length - 30 < framed);
    await page.locator('#chart [data-set="all"]').click();
    eq('chart: 60 days shows them all, on the same chart', await page.evaluate(() => [document.querySelector('#chart .sc-chart').geometry().n, SCStock.liveCharts()]), [dates('AAPL').length, 1]);
    await page.locator('#chart [data-set="base"]').click();
    eq('chart: and back', await page.evaluate(() => document.querySelector('#chart .sc-chart').geometry().n), 30);
    await row(page, 'bursts', 'NVDA').locator('.fd-why').click();
    eq('chart: a click anywhere on a row picks it', [await charted(page, 'NVDA'), await marked(page)], ['NVDA', ['NVDA']]);
    await row(page, 'bursts', 'TSLA').locator('.fd-pick').focus();
    await page.keyboard.press('ArrowDown');
    eq('chart: the down arrow flips on into the next table', [await charted(page, 'COIL'), await page.evaluate(() => document.activeElement.textContent)], ['COIL', 'COIL']);
    await page.keyboard.press('ArrowUp');
    eq('chart: and the up arrow back', await charted(page, 'TSLA'), 'TSLA');
    eq('chart: a stock with no stop inside 4% draws none', [await page.evaluate(() => document.querySelector('#chart .sc-chart').geometry().stop), (await page.locator('.fd-chart__why').innerText()).includes('no stop fits inside 4%')], [null, true]);
    await page.locator('#chart [data-set="line"]').click();
    await row(page, 'bursts', 'AAPL').locator('.fd-pick').click(); await charted(page, 'AAPL');
    eq('chart: the chosen view holds for the next stock', [await page.locator('#chart .sc-chart').getAttribute('data-mode'), await page.locator('#chart [aria-pressed="true"]').allInnerTexts()], ['line', ['Base', 'Line']]);
    await page.locator('#tight [data-view="all"]').click();
    eq('chart: stays on its stock when a table is redrawn', [await marked(page), await page.evaluate(() => SCStock.liveCharts())], [['AAPL'], 1]);
    await page.setViewportSize({ width: 390, height: 844 });
    await page.waitForFunction(() => document.querySelector('.fd-chartrow .sc-chart'));
    eq('chart: a narrowed window moves it under its row', await page.locator('.fd-chartrow').evaluate((e) => e.previousSibling.dataset.ticker), 'AAPL');
    eq('chart: no error', o.errors, []);
    await o.close();
  }
  // a computer's screen is one screen: a list that scrolls and a card that fills the rest of it
  for (const [width, height] of [[1280, 720], [1440, 900], [1920, 1080], [820, 1100]]) {
    const o = await open(null, { width }), { page } = o, at = `one screen ${width}x${height}`;
    await page.setViewportSize({ width, height });
    await page.locator('#bursts [data-view="all"]').click();
    await page.waitForFunction(() => { const c = document.getElementById('chart').getBoundingClientRect(), v = document.querySelector('#chart svg.sc-chart__svg, #chart .sc-chart svg'); return v && c.bottom - v.getBoundingClientRect().bottom < 70; }, null, { timeout: 5000 }).catch(() => {});
    const m = await page.evaluate(() => { const box = (q) => document.querySelector(q).getBoundingClientRect(), card = box('#chart'), pane = box('.fd-lists'), foot = box('.fd-foot'), svg = document.querySelector('#chart .sc-chart svg').getBoundingClientRect(), list = document.querySelector('.fd-lists');
      return { page: document.documentElement.scrollHeight - innerHeight, sides: innerWidth - card.right, gap: card.left - pane.right, under: foot.top - card.bottom, level: Math.abs(card.bottom - pane.bottom), chart: card.bottom - svg.bottom, wide: svg.width / card.width, scrolls: list.scrollHeight > list.clientHeight, card: document.getElementById('chart').scrollHeight - document.getElementById('chart').clientHeight }; });
    check(`${at}: nothing below the fold, and no empty space around or in the card`, m.page <= 0 && m.sides <= 16 && m.gap <= 16 && m.under <= 1 && m.level < 1 && m.chart < 70 && m.wide > 0.9 && m.card <= 0, JSON.stringify(m));
    check(`${at}: the list scrolls on its own`, m.scrolls);
    const last = page.locator('#bursts .fd-pick').last(), t = await last.innerText();
    await last.scrollIntoViewIfNeeded();
    const was = await page.evaluate(() => document.querySelector('.fd-lists').scrollTop);
    await last.click();
    eq(`${at}: choosing far down the list keeps the place and fills the card`, [await charted(page, t), await page.evaluate(() => document.querySelector('.fd-lists').scrollTop) === was && was > 0], [t, true]);
    if (shotsDir) await page.screenshot({ path: path.join(shotsDir, `feed-screen-${width}.png`) });
    eq(`${at}: no error`, o.errors, []);
    await o.close();
  }
  for (const width of [390, 320]) {
    const o = await open(files, { now: AFTER, width }), { page } = o;
    eq(`chart ${width}: a phone opens with none, and says how`, [await page.locator('#chart').isVisible(), await page.locator('#note').innerText()], [false, 'Tap a stock to open its chart.']);
    await row(page, 'bursts', 'AAPL').locator('.fd-grade').click();
    eq(`chart ${width}: a tap opens it under the row`, [await charted(page, 'AAPL'), await page.locator('.fd-chartrow').evaluate((e) => e.previousSibling.dataset.ticker)], ['AAPL', 'AAPL']);
    check(`chart ${width}: it fits the screen`, await page.evaluate(() => { const r = document.querySelector('#chart .sc-chart').getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth && r.width > innerWidth * 0.75 && document.documentElement.scrollWidth <= innerWidth; }));
    if (shotsDir) await page.screenshot({ path: path.join(shotsDir, `feed-chart-${width}.png`), fullPage: true });
    // Chromium holds the row by itself; a browser without scroll anchoring needs the page to
    await page.addStyleTag({ content: '* { overflow-anchor: none !important; }' });
    const tsla = row(page, 'bursts', 'TSLA'); await tsla.scrollIntoViewIfNeeded();
    const before = (await tsla.boundingBox()).y; await tsla.locator('.fd-pick').click(); await charted(page, 'TSLA');
    check(`chart ${width}: the tapped row stays under the finger`, Math.abs((await tsla.boundingBox()).y - before) < 2, [before, (await tsla.boundingBox()).y]);
    await tsla.locator('.fd-pick').click();
    eq(`chart ${width}: a second tap closes it`, [await page.locator('#chart').isVisible(), await page.locator('.fd-chartrow').count(), await marked(page), await page.evaluate(() => SCStock.liveCharts())], [false, 0, [], 0]);
    eq(`chart ${width}: no error`, o.errors, []);
    await o.close();
  }
  {
    // no bars in the record: the agent feed's are used only when they are this record's
    const bare = copyOf(full), night = bare.run.session, at = `agent/sessions/${night}/bars.json`;
    for (const b of bare.bursts) b.series = [];
    const bars = { session: night, source: { data_sha256: sha }, axis: ['2026-09-08', '2026-09-09', night], tickers: { AAPL: { n: 2, rows: [[1, 3, 1, 2, 100], [2, 4, 2, 3, 200]] } } };
    let o = await open({ ...files, 'reader.json': wrap(bare, sha), [at]: bars }, { now: AFTER });
    await charted(o.page, 'AAPL');
    eq('chart: the agent feed\'s bars land on their own dates', await o.page.evaluate(() => document.querySelector('#chart .sc-chart').geometry().bars.map((b) => [b.date, b.o, b.h, b.l, b.c, b.v])), [['2026-09-09', 1, 3, 1, 2, 100], [night, 2, 4, 2, 3, 200]]);
    await row(o.page, 'bursts', 'AMD').click();
    await o.page.waitForFunction(() => /No price bars/.test(document.getElementById('chart').innerText));
    check('chart: a stock with no bars anywhere says so', /No price bars were published for AMD\./.test(await o.page.locator('#chart').innerText()));
    await o.close();
    const served = { ...files, 'reader.json': wrap(bare, sha), [at]: { ...bars, source: { data_sha256: 'c'.repeat(64) } } };
    o = await open(served, { now: AFTER });
    await o.page.locator('#chart button', { hasText: 'Retry' }).waitFor();
    check('chart: another record\'s bars are never drawn', /did not load/.test(await o.page.locator('#chart').innerText()) && !(await o.page.locator('#chart .sc-chart').count()));
    served[at] = bars; await o.page.locator('#chart button', { hasText: 'Retry' }).click();
    eq('chart: retry draws it', await charted(o.page, 'AAPL'), 'AAPL');
    eq('chart: the tables never waited for it', await tickers(o.page, 'bursts'), ['AAPL', 'AMD', 'NVDA', 'TSLA']);
    await o.close();
  }

  /* what the page does when a file is missing */
  {
    let o = await open({ 'data.json': full }, { now: EVENING });
    eq('data.json alone is enough', await tickers(o.page, 'bursts'), ['AAPL', 'AMD', 'NVDA', 'TSLA']);
    await o.close();
    const served = {}; o = await open(served, { now: EVENING });
    check('no record: the bar says so and offers a retry', /feed not loaded/i.test(await bar(o.page)) && await o.page.locator('.fd-retry').isVisible());
    served['data.json'] = full; await o.page.locator('.fd-retry').click();
    await o.page.waitForFunction(() => document.documentElement.dataset.feed === 'ready');
    eq('no record: retry draws the feed', await tickers(o.page, 'tight'), ['COIL']);
    await o.close();
  }
  {
    // trades and setups saved by the earlier page can still be reached, and only where there are some
    let o = await open(files, { now: AFTER });
    check('no saved records: no link to the earlier page', !(await o.page.locator('#desk-link').isVisible()));
    await o.close();
    o = await open(files, { now: AFTER, storage: { 'spicystock:handoff:v1': JSON.stringify({ version: 4, items: [{}] }) } });
    check('saved records: the footer links the page that reads them', await o.page.locator('#desk-link').isVisible());
    await o.close();
  }
}
