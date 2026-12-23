/* The site's own shell (docs/index.html): what it added for DeepVue, and what
   it retired. Everything it shares with docs/desk.html is held by the other
   suites, most of which open it. */
import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const json = async (name) => JSON.parse(await readFile(path.join(ROOT, name), 'utf8'));
const RETIRED = /my setups|morning desk|save setup|record a trade|settled cash shown|broker reports/i;
const EVENING = '2026-09-10T23:00:00Z', OPEN = '2026-09-11T13:35:00Z';

export async function checkSite({ browser, base, check, eq, shotsDir }) {
  // record: null serves the committed files; else it is served with its own go / cancel file
  async function open({ record = null, orders = null, now, width = 1280, theme = 'dark', hash = '', storage = null, noClipboard = false } = {}) {
    const context = await browser.newContext({ viewport: { width, height: 900 }, colorScheme: theme, permissions: ['clipboard-read', 'clipboard-write'] });
    const page = await context.newPage(), errors = [], asked = [];
    page.on('pageerror', (e) => errors.push('pageerror: ' + e.message));
    page.on('console', (m) => { if (['error', 'warning'].includes(m.type())) errors.push(m.type() + ': ' + m.text()); });
    page.on('request', (r) => asked.push(r.url()));
    await context.route(/fonts\.g(oogleapis|static)\.com/, (r) => r.fulfill({ status: 200, contentType: 'text/css', body: '' }));
    await context.route(/api\.github\.com/, (r) => r.fulfill({ contentType: 'application/json', body: '{"workflow_runs":[]}' }));
    const state = { orders };
    if (record) {
      const body = JSON.stringify(record), sha = createHash('sha256').update(body).digest('hex');
      await context.route('**/docs/site-case.json*', (r) => r.fulfill({ contentType: 'application/json', body }));
      await context.route('**/docs/orders-morning.json*', (r) => (state.orders ? r.fulfill({ contentType: 'application/json', body: JSON.stringify({ kind: 'orders_morning', data_sha256: sha, morning_generated_at: '2026-09-11T13:22:00Z', ...state.orders }) }) : r.fulfill({ contentType: 'application/json', body: '{}' })));
      await context.route('**/docs/morning.json*', (r) => r.fulfill({ contentType: 'application/json', body: '{}' }));
    }
    await context.addInitScript(({ url, now, storage, noClipboard }) => {
      window.SCStock = url ? { dataUrl: url, now } : {};
      for (const [k, v] of Object.entries(storage || {})) localStorage.setItem(k, v);
      if (noClipboard) navigator.clipboard.writeText = () => Promise.reject(new Error('blocked'));
    }, { url: record ? 'site-case.json' : null, now, storage, noClipboard });
    await page.goto(base + '/docs/' + hash, { waitUntil: 'load' });
    await page.waitForFunction(() => document.documentElement.dataset.ssRendered, null, { timeout: 20000 });
    return { page, errors, asked, state, close: () => context.close() };
  }
  const say = async (page, sel) => (await page.locator(sel).first().innerText()).replace(/\s+/g, ' ').trim();
  const decisions = (page) => page.locator('#pick-list [data-morning-decision]').evaluateAll((els) => els.map((e) => [e.closest('.ss-pick').dataset.ticker, e.dataset.morningDecision, e.title]));
  const settled = (page, want) => page.waitForFunction((w) => document.querySelector(`#pick-list [data-morning-decision="${w}"]`), want, { timeout: 8000 }).then(() => true, () => false);
  const clipboard = (page) => page.evaluate(() => navigator.clipboard.readText());

  /* the committed publication: every view, with nothing retired left on it */
  console.log('-- site: the committed publication');
  const live = await json('docs/reader.json');
  for (const [width, theme] of [[1280, 'dark'], [390, 'light'], [320, 'dark']]) {
    const o = await open({ width, theme }), { page } = o, at = `live ${width} ${theme}`;
    eq(`${at}: the views`, await page.locator('#nav a').allInnerTexts(), ['Latest scan', 'Record', 'Market', 'Method']);
    for (const view of ['explore', 'record', 'market', 'method']) {
      await page.evaluate((v) => { location.hash = '#/' + v; }, view);
      await page.waitForFunction((v) => document.documentElement.dataset.ssView === v && !document.getElementById('view-' + v).hidden, view);
      const words = await page.locator('body').innerText();
      check(`${at}: ${view} names nothing retired`, !RETIRED.test(words), (words.match(RETIRED) || [])[0]);
      check(`${at}: ${view} does not scroll sideways`, await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      if (shotsDir) await page.screenshot({ path: path.join(shotsDir, `site-${view}-${width}-${theme}.png`) });
    }
    check(`${at}: Record keeps the replay, the backtest and the experiment`, await page.locator('#record-card').count() === 1 && await page.locator('#historical-evidence').count() === 1 && await page.locator('#research-journal [data-research-outcomes]').count() === 1);
    check(`${at}: Method keeps the walkthrough`, await page.locator('#walkthrough-mount svg').count() > 0);
    check(`${at}: the older shell is not linked in a browser that saved nothing`, await page.locator('#desk-link').isHidden());
    eq(`${at}: no console error or warning`, o.errors.filter((e) => !/Failed to load resource/.test(e)), []);
    if (width === 1280) {
      await page.evaluate(() => { location.hash = '#/record'; });
      await page.locator('#research-journal summary').first().click();
      await page.waitForFunction(() => document.querySelector('#research-journal [data-outcome-body]').childElementCount > 0, null, { timeout: 20000 });
      const journal = await page.locator('#research-journal').innerText();
      check(`${at}: the experiment's journal opens and offers no trade report`, /2026-/.test(journal) && !(await page.locator('[data-outcome-report]').count()));
      const want = live.data.watchlist.top.concat(live.data.watchlist.also_quiet || []).map((x) => x.ticker);
      await page.evaluate(() => { location.hash = '#/explore/setting-up'; });
      await page.waitForFunction(() => document.querySelector('#stages [data-stage="setting-up"][aria-pressed="true"]'));
      await page.locator('[data-copy-tickers="list"]').click();
      await page.waitForFunction(() => /^Copied/.test(document.querySelector('[data-copy-tickers="list"]').textContent));
      eq(`${at}: Copy these copies the setting-up list`, (await clipboard(page)).split(','), want);
    }
    await o.close();
  }

  /* the pipeline's own full night, as a real record */
  console.log('-- site: go / cancel and the ticker buttons');
  const full = await json('tests/fixtures/page/full.json'); delete full.fixture;
  full.watchlist.top = (await json('tests/fixtures/page/notrade.json')).watchlist.top;   // the coil that kept its ticket
  const burst = full.trades[0], coil = full.watchlist.top[0].ticker;
  const row = (kind, t, decision, reasons = []) => ({ symbol: t, ticket_id: `2026-09-10:${kind}:${t}`, decision, reasons });
  const pending = { status: 'pending', tickets: [row('burst', burst, 'cancel', ['morning_check_pending']), row('anticipation', coil, 'cancel', ['morning_check_pending'])] };
  {
    const o = await open({ record: full, orders: pending, now: EVENING, hash: '#/explore/bursts/' + burst }), { page } = o;
    check('evening: a ticket waits for its check', await settled(page, 'pending'));
    eq('evening: only the ticket carries it', await decisions(page), [[burst, 'pending', '']]);
    check('evening: the market card names what is waiting', new RegExp(`check pending ${burst}, ${coil}`).test(await say(page, '[data-fact="morning"]')), await say(page, '[data-fact="morning"]'));
    eq('evening: a pending check withdraws nothing', await page.locator('#detail .ss-action').getAttribute('data-ticket'), 'order');
    const list = await page.locator('#pick-list .ss-pick').evaluateAll((els) => els.map((e) => e.dataset.ticker));
    const other = await page.evaluate(() => SCStock.model.stages['setting-up'].map((c) => c.ticker));
    await page.locator('[data-copy-tickers="list"]').click();
    await page.waitForFunction(() => /^Copied/.test(document.querySelector('[data-copy-tickers="list"]').textContent));
    eq('copy: the list on screen, comma-separated', await clipboard(page), list.join(','));
    await page.locator('[data-copy-tickers="both"]').click();
    await page.waitForFunction(() => /^Copied/.test(document.querySelector('[data-copy-tickers="both"]').textContent));
    eq('copy: both lists, each name once', await clipboard(page), [...new Set(list.concat(other))].join(','));
    await page.locator('#lens [data-lens="all"]').click();
    eq('copy: the button counts the list as filtered', await say(page, '[data-copy-tickers="list"]'), `Copy these · ${full.bursts.length}`);
    // the morning run publishes; the reader presses Check for updates
    o.state.orders = { status: 'checked', tickets: [row('burst', burst, 'cancel', ['gap_above_limit', 'halted']), row('anticipation', coil, 'go')] };
    await page.locator('#market-refresh button').first().click();
    check('morning: the button brings the decision in', await settled(page, 'cancel'));
    eq('morning: the cancel says why', await decisions(page), [[burst, 'cancel', 'opened over the limit, halted']]);
    eq('morning: a cancel withdraws the order', await page.locator('#detail .ss-action').getAttribute('data-ticket'), 'blocked');
    eq('morning: and prints the reason', await say(page, '#detail [data-no-entry-reason]'), 'The morning check cancelled this ticket: opened over the limit, halted.');
    check('morning: no control copies a cancelled order', !(await page.locator('#detail [data-copy]').count()));
    check('morning: the card counts both, in Chicago time', /1 go · 1 cancel go COIL · cancel AAPL · 8:22 AM CT/.test(await say(page, '[data-fact="morning"]')), await say(page, '[data-fact="morning"]'));
    check('morning: the next action leads with it', (await say(page, '#next-p')).startsWith(`Morning check: go ${coil} · cancel ${burst} · 8:22 AM CT. `), await say(page, '#next-p'));
    await page.evaluate((t) => { location.hash = '#/explore/setting-up/' + t; }, coil);
    check('morning: a go is said on its own stock', await settled(page, 'go'));
    eq('morning: a go keeps the order as published', await page.locator('#detail .ss-action').getAttribute('data-ticket'), 'order');
    eq('full night: no console error or warning', o.errors, []);
    await o.close();
  }
  for (const [name, orders, word] of [
    ['a file for another record', { ...pending, data_sha256: 'b'.repeat(64), status: 'checked', tickets: [row('burst', burst, 'go')] }, 'pending'],
    ['a morning that ran no check', { status: 'no_check', tickets: [row('burst', burst, 'cancel', ['no_morning_check'])] }, 'none'],
    ['a ticket the check left out', { status: 'checked', tickets: [] }, 'none'],
    ['a same-name ticket of the other kind', { status: 'checked', tickets: [row('anticipation', burst, 'go')] }, 'none'],
    ['no file at all', null, 'pending']]) {
    const o = await open({ record: full, orders, now: OPEN, hash: '#/explore/bursts/' + burst });
    await settled(o.page, word); await o.page.waitForTimeout(150);
    eq(`${name} is never a go`, await decisions(o.page), [[burst, word, '']]);
    await o.close();
  }

  /* what the retired parts leave behind */
  console.log('-- site: retired routes and saved work');
  {
    const o = await open({ hash: '#/setups' });
    await o.page.waitForURL('**/docs/desk.html#/setups');
    await o.page.waitForFunction(() => !document.getElementById('view-setups').hidden);
    check('an old My setups bookmark opens the page that has it', true);
    // only the site reads the morning file, and only once a record has loaded
    const asked = []; o.page.on('request', (r) => asked.push(new URL(r.url()).pathname));
    await o.page.goto(o.page.url().replace('desk.html', 'index.html'));
    await o.page.waitForURL('**/docs/desk.html#/setups');
    await o.page.waitForFunction(() => document.documentElement.hasAttribute('data-ss-rendered'));
    eq('and jumps before downloading the record for a page nobody sees', asked.filter((p) => p.endsWith('/orders-morning.json')).length, 0);
    await o.close();
    const saved = await open({ storage: { 'spicystock:handoff:v1': JSON.stringify({ version: 4, items: [{}] }) } });
    eq('a browser with saved work is shown the way to it', [await saved.page.locator('#desk-link').isVisible(), await saved.page.locator('#desk-link').getAttribute('href')], [true, 'desk.html#/setups']);
    await saved.close();
    const lens = await open({ storage: { 'spicystock:lens:v1': JSON.stringify({ bursts: 'following', 'setting-up': 'following' }) } });
    check('a remembered saved-only filter falls back to a list with stocks', await lens.page.locator('#pick-list .ss-pick').count() > 0 && !(await lens.page.locator('[data-lens="following"]').count()));
    await lens.close();
    const blocked = await open({ record: full, orders: pending, now: EVENING, noClipboard: true });
    await blocked.page.locator('[data-copy-tickers="both"]').click();
    await blocked.page.waitForFunction(() => /^Cop(ied|y failed)/.test(document.querySelector('[data-copy-tickers="both"]').textContent));
    check('a refused clipboard falls back or says so', true);
    await blocked.close();
  }
}
