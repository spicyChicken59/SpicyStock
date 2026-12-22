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
    if (files) await context.route((u) => FILES.includes(u.pathname.replace('/docs/', '')), (route) => {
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
      eq(`${at}: loads its own two assets and no module of the earlier page`, o.asked.filter((a) => /^[\w-]+\.(js|css)$/.test(a)).sort(), ['feed.css', 'feed.js']);
      eq(`${at}: the footer links the rules page`, await page.locator('.fd-foot a:visible').evaluateAll((els) => els.map((e) => e.getAttribute('href'))), ['strategy.html']);
      const b = canonical.breadth, text = (await page.locator('.fd-metrics').innerText()).replace(/\s+/g, ' ');
      eq(`${at}: breadth prints the record's six figures`, text, `4% up ${b.up4.toLocaleString('en-US')} 4% down ${b.down4.toLocaleString('en-US')} 5-day ratio ${b.ratio_5d.toFixed(2)} 10-day ratio ${b.ratio_10d.toFixed(2)} Up 50% / month ${b.up50_month.toLocaleString('en-US')} Above 40MA ${b.pct_above_40ma.toFixed(1)}%`);
      eq(`${at}: the light is the record's`, await page.locator('#light').innerText(), b.regime.verdict.toUpperCase());
      eq(`${at}: status pill`, (await page.locator('#run-status').innerText()).split(' ')[0].toLowerCase(), record.run.status);
      check(`${at}: the removed sections are gone`, !REMOVED.test(await page.locator('body').innerText()));
      eq(`${at}: both tables carry the six columns`, await page.locator('table').evaluateAll((ts) => ts.map((t) => [...t.querySelectorAll('thead th')].map((x) => x.textContent))), Array((top.length ? 1 : 0) + (coils.length ? 1 : 0)).fill(HEADINGS));
      await page.locator('[data-view="all"]').first().click();
      eq(`${at}: All shows every 4% burst at $5 and up`, await tickers(page, 'bursts'), four.map((x) => x.ticker));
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
    eq('full: a ticket shows its buy stop and its stop from the limit', [await cell(page, 'bursts', 'AAPL', 'trigger'), await cell(page, 'bursts', 'AAPL', 'stop')], ['$124.33', '3.99% $121.42']);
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
    eq('a burst without a ticket takes the brief\'s levels', [await cell(o.page, 'bursts', 'PLUG', 'trigger'), await cell(o.page, 'bursts', 'PLUG', 'stop')], ['$12.34', '4.03% $11.90']);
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
    eq('link: a lower grade opens the full list and is marked', [await row(o.page, 'bursts', 'PLUG').getAttribute('class'), (await tickers(o.page, 'bursts')).length], ['is-target', 5]);
    await o.page.evaluate(() => { location.hash = '#/explore/setting-up/COIL'; });
    await o.page.waitForFunction(() => document.querySelector('#tight tr[data-ticker="COIL"]').classList.contains('is-target'));
    eq('link: the mark moves with the hash', await o.page.locator('.is-target').count(), 1);
    await o.page.evaluate(() => { location.hash = '#/explore/bursts/MSFT'; });
    await o.page.waitForFunction(() => document.getElementById('note').textContent.includes('MSFT'));
    check('link: a dollar-scan name says why it has no row', /dollar scan only/.test(await o.page.locator('#note').innerText()));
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
