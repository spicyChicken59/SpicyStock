/* The strategy page's wide tables on a phone (docs/strategy.html, src/strategy_page.py). A table wider than
   its column scrolls inside its own named scroller; above it the page shows "scroll → for the rest of this
   table" while, and only while, that table is wider than its scroller, and the clipped right edge fades into
   the page until the reader reaches the table's end. The hint follows the measurement, never a list of
   tables: which tables overflow depends on the width and on the font the browser drew. Lane B: this suite
   writes no scratch record and reads no clipboard. */
import { mkdir } from 'node:fs/promises';
import path from 'node:path';

const HINT = 'scroll → for the rest of this table';
const WIDTHS = [320, 390, 1280];

// every scroller's measurement and its hint, as the reader sees them
const read = (page) => page.evaluate(() => [...document.querySelectorAll('.sc-table-scroll')].map((s) => {
  const h = s.previousElementSibling;
  const isHint = !!h && h.hasAttribute('data-scroll-hint');
  const box = isHint ? h.getBoundingClientRect() : null;
  return {
    label: s.getAttribute('aria-label'),
    over: s.scrollWidth > s.clientWidth,
    clipped: s.classList.contains('is-clipped'),
    hint: isHint,
    shown: isHint && !h.hidden && getComputedStyle(h).display !== 'none' && box.height > 0,
    text: isHint ? h.textContent : null,
    ariaHidden: isHint ? h.getAttribute('aria-hidden') : null,
    region: s.getAttribute('role') === 'region' && s.getAttribute('tabindex') === '0' && !!s.getAttribute('aria-label'),
  };
}));

async function open(browser, base, width, scheme) {
  const page = await browser.newPage({ viewport: { width, height: 800 }, colorScheme: scheme });
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(`${base}/docs/strategy.html`);
  await page.waitForLoadState('load');
  await page.evaluate(() => document.fonts.ready);
  return { page, errors };
}

export async function checkStrategyPage({ browser, base, check, eq, shotsDir }) {
  console.log('-- the strategy page: a table wider than its column says so, and only then');
  for (const scheme of ['dark', 'light']) {
    for (const width of WIDTHS) {
      const where = `strategy ${width} ${scheme}`;
      const { page, errors } = await open(browser, base, width, scheme);
      const rows = await read(page);
      check(`${where}: the page has its tables`, rows.length > 0, String(rows.length));
      check(`${where}: nothing scrolls sideways`, await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1));
      check(`${where}: every table is a named scroller the keyboard reaches`, rows.every((r) => r.region), JSON.stringify(rows.filter((r) => !r.region).map((r) => r.label)));
      check(`${where}: every scroller has its hint just above it`, rows.every((r) => r.hint), JSON.stringify(rows.filter((r) => !r.hint).map((r) => r.label)));
      eq(`${where}: every hint says the same words`, [...new Set(rows.map((r) => r.text))], [HINT]);
      check(`${where}: no hint is read aloud`, rows.every((r) => r.ariaHidden === 'true'));
      const wrong = rows.filter((r) => r.shown !== r.over).map((r) => `${r.label}: over ${r.over}, shown ${r.shown}`);
      check(`${where}: a hint shows exactly where its table is wider than its scroller`, wrong.length === 0, JSON.stringify(wrong));
      const fade = rows.filter((r) => r.clipped !== r.over).map((r) => `${r.label}: over ${r.over}, clipped ${r.clipped}`);
      check(`${where}: the clipped edge fades exactly where more lies to the right`, fade.length === 0, JSON.stringify(fade));
      if (width === 320) {
        // the check above must have something to hold at a phone's width
        check(`${where}: a phone's width has a table that scrolls sideways`, rows.some((r) => r.over), JSON.stringify(rows.map((r) => r.label)));
        const at = rows.findIndex((r) => r.over);
        const scroller = page.locator('.sc-table-scroll').nth(at);
        await scroller.evaluate((el) => { el.scrollLeft = el.scrollWidth; el.dispatchEvent(new Event('scroll')); });
        await page.waitForFunction((i) => !document.querySelectorAll('.sc-table-scroll')[i].classList.contains('is-clipped'), at, { timeout: 5000 }).catch(() => {});
        const end = (await read(page))[at];
        check(`${where}: at the table's right end the fade is gone`, !end.clipped, JSON.stringify(end));
        check(`${where}: at the table's right end the hint still says it scrolls`, end.shown, JSON.stringify(end));
        await scroller.evaluate((el) => { el.scrollLeft = 0; el.dispatchEvent(new Event('scroll')); });
        await page.waitForFunction((i) => document.querySelectorAll('.sc-table-scroll')[i].classList.contains('is-clipped'), at, { timeout: 5000 }).catch(() => {});
        check(`${where}: back at its start the fade returns`, (await read(page))[at].clipped);
        if (shotsDir) {
          await mkdir(shotsDir, { recursive: true });
          await page.locator('[data-scroll-hint]').nth(at).evaluate((el) => el.scrollIntoView({ block: 'start' }));
          await page.screenshot({ path: path.join(shotsDir, `strategy-${width}-${scheme}.png`) });
        }
        // the page re-measures when the window changes: wide enough, every hint goes
        await page.setViewportSize({ width: 1280, height: 800 });
        await page.waitForFunction(() => [...document.querySelectorAll('.sc-table-scroll')].every((s) => {
          const h = s.previousElementSibling;
          return h.hidden === !(s.scrollWidth > s.clientWidth);
        }), null, { timeout: 5000 }).catch(() => {});
        const wide = (await read(page)).filter((r) => r.shown !== r.over).map((r) => r.label);
        check(`${where}: widened to 1280 the hints follow the new measurement`, wide.length === 0, JSON.stringify(wide));
      }
      eq(`${where}: no page error`, errors, []);
      await page.close();
    }
  }
}
