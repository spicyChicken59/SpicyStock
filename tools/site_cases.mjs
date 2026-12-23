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
  async function open({ record = null, orders = null, brief = null, now, width = 1280, height = 900, theme = 'dark', hash = '', storage = null, noClipboard = false } = {}) {
    const context = await browser.newContext({ viewport: { width, height }, colorScheme: theme, permissions: ['clipboard-read', 'clipboard-write'] });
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
      await context.route('**/docs/brief.json*', (r) => r.fulfill({ contentType: 'application/json', body: JSON.stringify(brief ? { identity: { canonical: { sha256: brief.sha || sha } }, candidates: brief.candidates } : {}) }));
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
      await page.locator('[data-copy-tickers="setting-up"]').click();
      await page.waitForFunction(() => /^Copied/.test(document.querySelector('[data-copy-tickers="setting-up"]').textContent));
      eq(`${at}: its Copy copies the setting-up list`, (await clipboard(page)).split(','), want);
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
    await page.locator('[data-copy-tickers="bursts"]').click();
    await page.waitForFunction(() => /^Copied/.test(document.querySelector('[data-copy-tickers="bursts"]').textContent));
    eq('copy: the list on screen, comma-separated', await clipboard(page), list.join(','));
    await page.locator('[data-copy-tickers="both"]').click();
    await page.waitForFunction(() => /^Copied/.test(document.querySelector('[data-copy-tickers="both"]').textContent));
    eq('copy: both lists, each name once', await clipboard(page), [...new Set(list.concat(other))].join(','));
    await page.locator('#lens [data-lens="all"]').click();
    eq('copy: the button counts the list as filtered', await say(page, '[data-copy-tickers="bursts"]'), `Copy · ${full.bursts.length}`);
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

  /* the front page: both lists beside the chosen stock, on one screen */
  console.log('-- site: the front page');
  {
    const night = structuredClone(full), noPlan = night.bursts.find((b) => b.scan !== 'dollar' && !night.trades.includes(b.ticker));
    noPlan.plan = null;   // what a yellow night writes for a name its light does not admit
    const levels = { trigger: 101.11, limit: 103.22, stop: 99.33, stop_pct_at_limit: 3.77 };
    const brief = { candidates: { detailed: [{ ticker: noPlan.ticker, research_levels: levels }], compact: [] } };
    const level = (page, key) => say(page, `#detail .ss-levels [data-level="${key}"] dd`);
    for (const [width, height, theme] of [[1389, 868, 'dark'], [1280, 800, 'light'], [1920, 1080, 'dark']]) {
      const o = await open({ record: night, brief, now: EVENING, width, height, theme, hash: '#/explore/bursts/' + noPlan.ticker }), { page } = o, at = `front ${width}`;
      await page.waitForSelector('#detail .ss-levels[data-levels="derived"]');
      const box = await page.evaluate(() => {
        const r = (s) => { const b = document.querySelector(s).getBoundingClientRect(); return { top: b.top, bottom: b.bottom, left: b.left, right: b.right }; };
        return { bursts: r('[data-feed="bursts"]'), setting: r('[data-feed="setting-up"]'), detail: r('#detail'), chart: r('#chart-mount svg'), high: innerHeight,
          spill: [...document.querySelectorAll('#pick-list, .ss-peek-list')].map((e) => e.getBoundingClientRect().bottom - e.parentNode.getBoundingClientRect().bottom) };
      });
      check(`${at}: both lists and the stock fit the first screen`, box.setting.bottom <= box.high && box.detail.bottom <= box.high && box.detail.left >= box.bursts.right, box);
      check(`${at}: the lists stand one over the other and neither spills`, box.setting.top >= box.bursts.bottom && box.spill.every((n) => n <= 0), box);
      check(`${at}: the chart is on it too`, box.chart.bottom <= box.high + 24, box);
      eq(`${at}: the two lists hold both stages`, [await page.locator('#pick-list .ss-pick').count(), await page.locator('.ss-peek-list .ss-peek').count()],
        await page.evaluate(() => [Number(document.querySelector('#lens [aria-pressed="true"]').dataset.count), SCStock.model.stages['setting-up'].length]));
      eq(`${at}: the light's numbers are the record's`, await page.locator('#light-numbers dd').allInnerTexts(),
        [String(night.breadth.up4), String(night.breadth.down4), night.breadth.ratio_5d.toFixed(2), night.breadth.ratio_10d.toFixed(2), String(night.breadth.up50_month), night.breadth.pct_above_40ma.toFixed(1) + '%']);
      eq(`${at}: a stock without a plan shows the brief's levels`, [await level(page, 'trigger'), await level(page, 'limit'), await level(page, 'stop')], ['$101.11', '$103.22', '$99.33 3.77%']);
      check(`${at}: and says they are not an order`, /No ticket|withheld/i.test(await say(page, '#detail .ss-levels__why')) && /not an order/.test(await say(page, '#detail .ss-levels__why')) && !(await page.locator('#detail [data-copy]').count()));
      if (width === 1389) {
        await page.evaluate((t) => { location.hash = '#/explore/bursts/' + t; }, burst);
        await page.locator('#detail [data-to-order]').waitFor();
        const plan = night.bursts.find((b) => b.ticker === burst).plan;
        eq(`${at}: a ticket's prices and size are its plan's`, [await level(page, 'trigger'), await level(page, 'limit'), await level(page, 'size')], ['$' + plan.entry_ref.toFixed(2), '$' + plan.limit.toFixed(2), plan.shares + ' sh']);
        check(`${at}: a ticket's chart is on the first screen, its order under it`, await page.evaluate(() => { const y = (q) => document.querySelector(q).getBoundingClientRect(); return y('#chart-mount svg').bottom <= innerHeight + 24 && y('#detail .ss-action').top >= y('#chart-mount svg').bottom; }));
        await page.locator('#detail [data-to-order]').click();
        check(`${at}: See the order goes to its copy control`, await page.evaluate(() => document.activeElement.closest('.ss-action') !== null));
        await page.waitForFunction(() => { const a = document.querySelector('#detail .ss-action').getBoundingClientRect(); return a.top >= 0 && a.bottom <= innerHeight; }, null, { timeout: 5000 });
        await page.evaluate((t) => { location.hash = '#/explore/bursts/' + t; }, noPlan.ticker);
        await page.waitForFunction((t) => document.getElementById('detail-h2').textContent === t, noPlan.ticker);
        await page.locator('#pick-list .ss-pick[aria-pressed="true"]').focus();
        const order = await page.evaluate(() => [...document.querySelectorAll('#pick-list .ss-pick')].map((e) => e.dataset.ticker).concat([...document.querySelectorAll('.ss-peek')].map((e) => e.dataset.peek)));
        const bursts = await page.locator('#pick-list .ss-pick').count(), shown = () => page.evaluate(() => [document.getElementById('detail-h2').textContent, document.activeElement.dataset.ticker]);
        while ((await shown())[0] !== order[0]) await page.keyboard.press('ArrowUp');
        for (let i = 1; i < order.length; i++) {
          await page.keyboard.press('ArrowDown');
          eq(`${at}: arrow down ${i} ${i === bursts ? 'crosses into Setting up' : 'flips the chart'} and keeps the keyboard`, await shown(), [order[i], order[i]]);
        }
        await page.keyboard.press('ArrowDown');
        eq(`${at}: the last row is the end`, await shown(), [order.at(-1), order.at(-1)]);
        await page.locator('.ss-peek').first().click();
        eq(`${at}: a row in the other list opens its stock`, await shown(), [order[0], order[0]]);
        await page.locator('#lens [data-lens="four"]').click();
        eq(`${at}: the 4% filter keeps the 4% scan at $5 and up`, await page.locator('#pick-list .ss-pick').evaluateAll((els) => els.map((e) => e.dataset.ticker)),
          await page.evaluate(() => SCStock.model.stages.bursts.filter((c) => ['burst', 'both'].includes(c.row.scan) && c.row.close >= 5).map((c) => c.ticker)));
      }
      if (shotsDir) await page.screenshot({ path: path.join(shotsDir, `front-${width}-${theme}.png`) });
      eq(`${at}: no console error or warning`, o.errors, []);
      await o.close();
    }
    const old = await open({ record: night, brief: { ...brief, sha: 'c'.repeat(64) }, now: EVENING, hash: '#/explore/bursts/' + noPlan.ticker });
    await old.page.waitForTimeout(600);
    eq('a brief for another record lends no level', [await level(old.page, 'trigger'), await level(old.page, 'stop')], ['—', '—']);
    await old.close();
    const phone = await open({ record: night, brief, now: EVENING, width: 390, height: 844, hash: '#/explore/bursts/' + noPlan.ticker });
    const seen = await phone.page.evaluate(() => { const y = (s) => document.querySelector(s).getBoundingClientRect().top; return { search: y('#search'), row: y('#pick-list .ss-pick'), light: y('#light') }; });
    check('phone: the light, the search and the first stock are on the first screen', seen.light < seen.search && seen.search < 844 && seen.row < 844, seen);
    await phone.close();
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
