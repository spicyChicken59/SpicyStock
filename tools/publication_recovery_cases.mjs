/* Publication recovery over actual local HTTP stalls and producer fixtures;
   the non-cooperative transport is an explicitly isolated boundary control. */
import { createServer } from 'node:http';
import { readFile, mkdir } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '..'), NOW = '2026-09-11T13:35:00Z';
const DEADLINE = 15000;
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2' };
const waitOutcome = (page, state) => page.waitForFunction(want => document.querySelector('#refresh-said')?.dataset.outcome === want, state, { timeout: DEADLINE + 6000 });
// The outcome a read settled on, whatever it is: a case that expects a refusal then fails by name
// when the page accepted the bytes, instead of waiting out a deadline for an outcome that never comes.
const settled = async page => {
  await page.waitForFunction(() => { const o = document.querySelector('#refresh-said')?.dataset.outcome; return !!o && o !== 'checking'; }, null, { timeout: DEADLINE + 6000 });
  return page.evaluate(() => document.querySelector('#refresh-said').dataset.outcome);
};
async function closed(request) {
  let timer;
  try {
    return await Promise.race([request.whenClosed.then(() => true), new Promise(resolve => { timer = setTimeout(() => resolve(false), 1000); })]);
  } finally { clearTimeout(timer); }
}

export async function checkPublicationRecovery({ browser, check, eq, shotsDir }) {
  console.log('-- publication recovery: bounded real HTTP reads, and the latest attempt');
  const raw = await readFile(path.join(ROOT, 'tests/fixtures/page/full.json'));
  const next = await readFile(path.join(ROOT, 'tests/fixtures/page/next.json'));
  const cases = new Map(), held = new Set(), tabs = new Set();
  let serial = 0;
  const server = createServer(async (req, res) => {
    const url = new URL(req.url, 'http://local');
    try {
      if (url.pathname.startsWith('/recovery-publication/')) {
        const control = cases.get(url.pathname), step = control.steps.shift() || { kind: 'good' };
        const request = { kind: step.kind, at: performance.now(), closed: false };
        control.requests.push(request);
        request.whenClosed = new Promise(resolve => res.once('close', () => { request.closed = true; held.delete(res); resolve(); }));
        if (step.kind === 'headers' || step.kind === 'body') {
          held.add(res);
          if (step.kind === 'body') { res.writeHead(200, { 'content-type': 'application/json' }); res.write(raw.subarray(0, 100)); }
          return;
        }
        if (step.kind === 'http') { res.writeHead(503); res.end('Controlled unavailable publication.'); return; }
        const body = step.kind === 'malformed' ? Buffer.from('{') : step.kind === 'shape' ? Buffer.from(JSON.stringify({ ...JSON.parse(raw), bursts: {} })) : step.kind === 'utf8' ? Buffer.from([0xff])
          : step.kind === 'bom' ? Buffer.concat([Buffer.from([0xef, 0xbb, 0xbf]), raw])
          // the accepted bytes padded with JSON whitespace past the download bound: only the size rule refuses them
          : step.kind === 'oversize' ? Buffer.concat([raw, Buffer.alloc(32 * 1024 * 1024 + 1 - raw.length, 32)]) : step.body || raw;
        res.writeHead(200, { 'content-type': 'application/json', 'content-length': body.length }); res.end(body); return;
      }
      const override = url.pathname === '/docs/app.js' ? process.env.SCSTOCK_APP : null;
      const file = path.join(ROOT, decodeURIComponent(url.pathname));
      const body = await readFile(override || file);
      res.writeHead(200, { 'content-type': mime[path.extname(file)] || 'application/octet-stream' }); res.end(body);
    } catch { res.writeHead(404); res.end('not found'); }
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const base = 'http://127.0.0.1:' + server.address().port;
  async function launch(steps, options = {}) {
    const source = '/recovery-publication/' + (++serial) + '.json', control = { steps, requests: [] };
    cases.set(source, control);
    const context = await browser.newContext({ viewport: { width: options.width || 1280, height: 900 }, reducedMotion: 'reduce', colorScheme: 'dark' });
    const page = await context.newPage(), errors = [], resourceErrors = [], expected = [];
    tabs.add(context);
    page.on('pageerror', error => errors.push(error.message));
    page.on('console', message => { if (message.type() === 'error') resourceErrors.push(message.text()); });
    const allowed = url => url === base + source || url.startsWith(base + source + '?') || /\/charts\/[A-Z.]+\.png$/.test(url);
    page.on('response', response => { if (response.status() >= 400 && allowed(response.url())) expected.push(response.url()); });
    page.on('requestfailed', request => { if (allowed(request.url())) expected.push(request.url()); else errors.push(request.url() + ' ' + request.failure()?.errorText); });
    await page.route('**/*', route => new URL(route.request().url()).origin === base ? route.continue() : route.fulfill({ status: 200, contentType: 'text/plain', body: '' }));
    await page.addInitScript(source => { window.SCStock = { dataUrl: source, now: '2026-09-11T13:35:00Z' }; }, source);
    if (options.beforeLoad) await options.beforeLoad(page, source);
    await page.goto(base + '/docs/index.html#/explore/setting-up/COIL', { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => !!document.querySelector('#check-updates'));
    return { page, context, control, source, errors: () => {
      let budget = expected.length;
      return errors.concat(resourceErrors.filter(error => { if (budget && /^Failed to load resource/.test(error)) { budget--; return false; } return true; }));
    } };
  }
  const close = async tab => { tabs.delete(tab.context); await tab.context.close(); };
  // with no accepted record the page offers no candidate, chart or model
  const nothing = page => page.evaluate(() => !SCStock.data && !SCStock.model && !document.querySelector('#pick-list .ss-pick, #detail .sc-chart--stock'));
  try {
    const good = await launch([{ kind: 'good' }]);
    await waitOutcome(good.page, 'loaded');
    eq('publication deadline is the named fifteen-second bound', await good.page.evaluate(() => SCStock.PUBLICATION_TIMEOUT_MS), DEADLINE);
    eq('the accepted record is bound to its exact bytes', await good.page.evaluate(() => SCStock.canonicalHash), sha(raw));
    await close(good);

    // Both real socket faults start together. Neither response is fulfilled
    // by a fetch mock: the server must observe the application close it.
    await Promise.all(['headers', 'body'].map(async (kind, index) => {
      // Both instants of the deadline are read on the page's own clock: the
      // publication fetch as it is issued and the timeout as it renders. The
      // server's receipt lags the page by the route hop, which a loaded runner
      // stretches past the allowance while the page's own deadline is exact.
      const tab = await launch([{ kind }], { width: index ? 1280 : 390, beforeLoad: (page, source) => page.addInitScript(source => {
        const native = window.fetch;
        window.fetch = function(url) {
          if (window.__publicationFetchAt === undefined && String(url).startsWith(source)) window.__publicationFetchAt = performance.now();
          return native.apply(this, arguments);
        };
        new MutationObserver(() => {
          if (window.__publicationTimeoutAt === undefined && document.querySelector('#refresh-said')?.dataset.outcome === 'timeout') window.__publicationTimeoutAt = performance.now();
        }).observe(document, { subtree: true, childList: true, attributes: true, attributeFilter: ['data-outcome'] });
      }, source) }), { page, control } = tab;
      check(kind + ': pending startup shows no candidate', await nothing(page));
      await waitOutcome(page, 'timeout');
      const elapsed = await page.evaluate(() => window.__publicationTimeoutAt - window.__publicationFetchAt);
      check(kind + ': timeout covers headers and entire body within deadline allowance', elapsed >= DEADLINE - 300 && elapsed <= DEADLINE + 5000, elapsed);
      check(kind + ': timeout closes the actual server connection', await closed(control.requests[0]));
      check(kind + ': timed-out startup shows no candidate', await nothing(page));
      await page.locator('#check-updates').focus();
      eq(kind + ': retry is keyboard reachable', await page.evaluate(() => document.activeElement.id), 'check-updates');
      if (shotsDir) { await mkdir(shotsDir, { recursive: true }); await page.screenshot({ path: path.join(shotsDir, 'recovery-timeout-' + (index ? 1280 : 390) + '.png') }); }
      await page.keyboard.press('Enter'); await waitOutcome(page, 'loaded');
      await page.waitForFunction(() => !!SCStock.canonicalHash);
      eq(kind + ': successful retry binds original publication bytes', await page.evaluate(() => SCStock.canonicalHash), sha(raw));
      eq(kind + ': browser errors', tab.errors(), []);
      await close(tab);
    }));

    for (const kind of ['http', 'malformed', 'shape', 'render-fault', 'utf8', 'bom', 'oversize']) {
      const tab = await launch([{ kind }], { beforeLoad: kind === 'render-fault' ? async page => {
        const source = await readFile(path.join(ROOT, 'docs/app-home.js'), 'utf8');
        await page.route('**/app-home.js', route => route.fulfill({ contentType: 'text/javascript', body: source + '\n' +
          '{ const numbers = SCStock.home.numbers; SCStock.home.numbers = function() { SCStock.home.numbers = numbers; throw Error("Controlled initial renderer failure."); }; }' }));
      } : undefined }), { page } = tab;
      const outcome = await settled(page);
      eq(kind + ': the refused read settles as failed', outcome, 'failed');
      eq(kind + ': initial failure is explicitly unavailable, including a partial render', await page.getAttribute('html', 'data-ss-rendered'), 'error');
      check(kind + ': startup refusal retains usable retry', await page.locator('#check-updates').isVisible() && !(await page.locator('#check-updates').isDisabled()));
      check(kind + ': startup refusal shows no candidate', await nothing(page));
      if (outcome !== 'failed') { await close(tab); continue; }   // accepted, so the retry below has nothing to recover
      if (kind === 'render-fault') {
        await page.evaluate(() => new Promise(resolve => {
          window.addEventListener('hashchange', () => resolve(), { once: true });
          window.location.hash = '#/explore/bursts';
        }));
        // The unavailable page hides this control; its handler must also
        // refuse the partial model if an already-queued click reaches it.
        await page.locator('#choose-open').evaluate(node => node.click());
        eq('partial initial render cannot reveal stale candidates through navigation or chooser', await page.evaluate(() => [document.querySelectorAll('#pick-list .ss-pick').length, document.querySelector('#chooser').open, document.querySelector('#detail').textContent.startsWith('Nothing to show')]), [0, false, true]);
      }
      await page.locator('#check-updates').click(); await waitOutcome(page, 'loaded');
      await page.waitForFunction(() => !!SCStock.canonicalHash);
      eq(kind + ': retry uses exact accepted bytes', await page.evaluate(() => SCStock.canonicalHash), sha(raw));
      eq(kind + ': refused-read browser errors', tab.errors(), []);
      await close(tab);
    }

    const revision = Buffer.concat([Buffer.from(' '), raw]);
    const refresh = await launch([{ kind: 'good' }, { kind: 'body' }, { kind: 'headers' }, { kind: 'good' }, { kind: 'good', body: revision }, { kind: 'good', body: next }, { kind: 'good' }]);
    const p = refresh.page;
    await waitOutcome(p, 'loaded');
    await p.locator('#search').fill('CO');
    await p.evaluate(() => { window.__selected = document.querySelector('#detail').dataset.selected; window.__oldData = SCStock.data; SCStock.checkUpdates(); });
    await waitOutcome(p, 'timeout');
    check('refresh timeout closes its stalled body', await closed(refresh.control.requests[1]));
    eq('refresh timeout preserves the record, the selection and the search', await p.evaluate(() => [SCStock.data === window.__oldData, document.querySelector('#detail').dataset.selected === window.__selected, document.querySelector('#search').value]), [true, true, 'CO']);
    await p.evaluate(() => SCStock.checkUpdates());
    // The server must be holding this request on its 'headers' step before the
    // next press supersedes it: a press that lands first aborts a request the
    // server never saw, and the stall falls to the replacement instead. Wait on
    // the server's own receipt, bounded by the page's deadline.
    for (const until = Date.now() + DEADLINE; refresh.control.requests.length < 3 && Date.now() < until;) await new Promise(resolve => setTimeout(resolve, 10));
    await p.evaluate(() => SCStock.checkUpdates()); await waitOutcome(p, 'unchanged');
    check('new refresh aborts the superseded headers request', await closed(refresh.control.requests[2]));
    
    await p.evaluate(() => SCStock.checkUpdates()); await waitOutcome(p, 'revised');
    await p.waitForFunction(want => SCStock.canonicalHash === want, sha(revision));
    eq('same-session revision keeps the search', await p.locator('#search').inputValue(), 'CO');
    await p.evaluate(() => SCStock.checkUpdates()); await waitOutcome(p, 'newer');
    await p.evaluate(() => SCStock.checkUpdates()); await waitOutcome(p, 'older');
    eq('older retry retains the accepted newer producer session', await p.evaluate(() => SCStock.data.run.session), JSON.parse(next).run.session);
    eq('refresh browser errors', refresh.errors(), []);
    await close(refresh);

    // Abort-ignoring promises isolate latest-attempt guards from cancellation.
    // Real abort/cancellation is established separately by the socket cases.
    for (const late of ['success', 'failure']) {
      const tab = await launch([{ kind: 'good' }], { beforeLoad: async (page, source) => {
        await page.addInitScript(({ source, raw }) => {
          const native = window.fetch; let first = true;
          window.fetch = function(url, options) {
            if (String(url).startsWith(source) && first) {
              first = false; window.__lateSignal = options.signal;
              return new Promise((resolve, reject) => { window.__lateSuccess = () => resolve(new Response('  ' + raw, { status: 200 })); window.__lateFailure = () => reject(Error('Controlled late failure.')); });
            }
            return native.apply(this, arguments);
          };
        }, { source, raw: raw.toString('utf8') });
      } });
      await tab.page.locator('#check-updates').click(); await waitOutcome(tab.page, 'loaded');
      await tab.page.waitForFunction(() => !!SCStock.canonicalHash);
      eq(late + ': newer startup attempt aborts old signal', await tab.page.evaluate(() => window.__lateSignal.aborted), true);
      await tab.page.evaluate(kind => kind === 'success' ? window.__lateSuccess() : window.__lateFailure(), late);
      await tab.page.waitForTimeout(200);
      eq(late + ': late startup outcome cannot replace successful retry', await tab.page.evaluate(() => [SCStock.canonicalHash, document.querySelector('#refresh-said').dataset.outcome]), [sha(raw), 'loaded']);
      eq(late + ': late-outcome browser errors', tab.errors(), []);
      await close(tab);
    }
  } finally {
    for (const context of tabs) await context.close();
    for (const response of held) response.destroy();
    server.closeAllConnections(); await new Promise(resolve => server.close(resolve));
  }
}
