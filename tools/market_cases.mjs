/* The Market view: the five rules of the light as the record's own inputs and
   thresholds give them, fired or not, and whose number each note quotes. Held
   to an independent reading of the record, never to the page's own source. */
import { mkdir, readFile } from 'node:fs/promises';
import path from 'node:path';

const NOW = '2026-09-10T22:31:00Z';
const FIXTURES = path.resolve('tests/fixtures/page');

const clone = (d) => JSON.parse(JSON.stringify(d));
const num = (v) => String(v).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
const plain = (v) => String(v).replace(/\.0$/, '');

// a record served from memory in place of a fixture, so a shape the generator
// never writes can be put in front of the page
function routed(name, record) {
  const body = JSON.stringify(record);
  return { url: `/pagetext-${name}.json`, beforeLoad: (p) => p.route(`**/pagetext-${name}.json`, (route) => route.fulfill({ contentType: 'application/json', body })) };
}
// textContent, so a closed disclosure's words are read too
const words = (page, sel) => page.locator(sel).evaluateAll((nodes) => nodes.map((n) => n.textContent));
const first = async (page, sel) => (await words(page, sel))[0] || '';
const toView = (page, view) => page.evaluate((h) => SCStock.navigate(h), '#/' + view);

// ------------------------------------------------------------------ the veto

// ------------------------------------------------------------------ the Method view

// ------------------------------------------------------------------ the Market view
function rulesWant(record) {
  // the five rules of src/breadth.py regime(), read independently off the record
  const reg = record.breadth.regime, th = reg.thresholds, x = reg.inputs;
  return {
    down4_alarm: ['red', x.down4 >= th.down4_alarm], ratio_10d_red: ['red', x.ratio_10d !== null && x.ratio_10d < th.ratio_10d_red],
    ratio_5d_red: ['red', x.ratio_5d !== null && x.ratio_5d < th.ratio_5d_red && x.down4 > x.up4],
    ratio_10d_yellow: ['yellow', x.ratio_10d !== null && x.ratio_10d < th.ratio_10d_yellow], up50_month_hot: ['yellow', x.up50_month > th.up50_month_hot]
  };
}
// five rows whatever the page drew, so a page that prints no list fails each check by name
const rulesRead = async (page) => {
  const rows = await page.locator('#regime [data-regime-rules] li').evaluateAll((nodes) => nodes.map((n) => [n.dataset.regimeRule, n.dataset.tier, n.dataset.fired === 'true', n.textContent]));
  while (rows.length < 5) rows.push([null, null, null, '']);
  return rows;
};
export async function checkMarket({ browser, base, open, check, eq, shotsDir }) {
  console.log('-- market: the five rules and whose number each note quotes');
  for (const variant of ['full', 'yellow', 'red']) {
    const record = JSON.parse(await readFile(path.join(FIXTURES, `${variant}.json`), 'utf8'));
    const reg = record.breadth.regime, th = reg.thresholds, x = reg.inputs, rules = record.breadth.rules;
    for (const width of variant === 'red' ? [1280, 390] : [1280]) {
      const { page, context, errors } = await open(browser, base, `/tests/fixtures/page/${variant}.json`, NOW, width, { reducedMotion: 'reduce', theme: width === 390 ? 'light' : 'dark' });
      try {
        const where = `market ${variant} ${width}`;
        await toView(page, 'market');
        const read = await rulesRead(page), want = rulesWant(record);
        eq(`${where}: all five rules are printed, in the order the run evaluates them`, read.map((r) => r[0]), ['down4_alarm', 'ratio_10d_red', 'ratio_5d_red', 'ratio_10d_yellow', 'up50_month_hot']);
        eq(`${where}: each with its tier and whether it fired`, read.map((r) => [r[0], r[1], r[2]]), Object.entries(want).map(([k, v]) => [k, v[0], v[1]]));
        // the record's own reasons are an independent count: every rule on a green night, the fired rules of the verdict's tier otherwise
        const firedInTier = read.filter((r) => r[1] === reg.verdict && r[2]).length;
        eq(`${where}: the fired rules of the verdict's tier are as many as the record's own reasons`, reg.verdict === 'green' ? [read.filter((r) => r[2]).length, reg.reasons.length] : [firedInTier, reg.reasons.length], reg.verdict === 'green' ? [0, 5] : [reg.reasons.length, reg.reasons.length]);
        const alarm = read[0][3], hot = read[4][3];
        eq(`${where}: the scaled alarm is printed with its measured value, fired or not`, alarm,
          `red · ${want.down4_alarm[1] ? 'fired' : 'not fired'} names down 4% today: ${num(x.down4)} against the scaled alarm of ${plain(th.down4_alarm)} (${num(rules.down4_alarm)} per ${num(th.reference_universe)}, over ${num(th.universe)} measured); it fires at or over the alarm.`);
        eq(`${where}: the scaled hot mark is printed with its measured value`, hot,
          `yellow · ${want.up50_month_hot[1] ? 'fired' : 'not fired'} names up 50% in a month: ${num(x.up50_month)} against the scaled hot mark of ${plain(th.up50_month_hot)} (${num(rules.up50_month_hot)} per ${num(th.reference_universe)}, over ${num(th.universe)} measured); it fires over the mark.`);
        check(`${where}: the ten-session ratio is read against both of its lines`, read[1][3].includes(`10-session ratio: ${plain(x.ratio_10d)} (${x.up4_10d} up, ${x.down4_10d} down) against ${plain(th.ratio_10d_red)}; it fires under it`) &&
          read[3][3].includes(`against ${plain(th.ratio_10d_yellow)}; it fires under it`), JSON.stringify([read[1][3], read[3][3]]));
        check(`${where}: the five-session rule names today's counts`, read[2][3].includes(`5-session ratio: ${plain(x.ratio_5d)} (${x.up4_5d} up, ${x.down4_5d} down) against ${plain(th.ratio_5d_red)}, with ${x.down4} down and ${x.up4} up today; it fires under it only with more down than up today`), read[2][3]);
        for (const r of reg.reasons) check(`${where}: the record's own reason still stands above`, (await first(page, '#regime > ul')).includes(r), r);
        check(`${where}: and the scaling is said to be SpicyStock's`, (await first(page, '#regime [data-regime-rules] .sc-hint')).includes('The two count thresholds are scaled by SpicyStock to the stocks measured that night; the ratios are not scaled.'));
        // the fact cards: a scaled number is never printed as Bonde's own
        const notes = Object.fromEntries(record.breadth.notes.map((n) => [n.key, n.text]));
        eq(`${where}: the froth note says what was scaled, then the note verbatim`, await first(page, '#breadth-facts [data-note="up50_month"]'),
          `The method notes quote Bonde’s reading as ${num(rules.up50_month_hot)} over ${num(th.reference_universe)} stocks; SpicyStock scales it to the ${num(th.universe)} measured: ${notes.up50_month}`);
        eq(`${where}: the oversold note says whose wording it is and what was scaled`, await first(page, '#breadth-facts [data-note="down25_quarter"]'),
          `A field guide’s wording, not checked against Bonde’s own, gives ${num(rules.down25_quarter_oversold)} over ${num(th.reference_universe)} stocks; SpicyStock scales it to the ${num(th.universe)} measured: ${notes.down25_quarter}`);
        eq(`${where}: an unscaled reading keeps its attribution`, await first(page, '#breadth-facts [data-note="pct_above_40ma"]'), 'Bonde: ' + notes.pct_above_40ma);
        const cards = (await words(page, '#breadth-facts .sc-note')).join('\n');
        check(`${where}: no scaled count is printed after "Bonde: "`, !/Bonde: (more|fewer) than/.test(cards), cards);
        eq(`${where}: the caption says the sessions are this run's re-reading and a verdict is never recomputed`, await first(page, '#ratio-chart [data-history-reread]'),
          `The ${record.breadth.history.length} sessions in this chart and its table are this run’s own re-reading over the stocks it measured on Thu 10 Sep, so an earlier session’s counts can differ from what that night published. A published verdict is never recomputed.`);
        check(`${where}: nothing scrolls sideways`, await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1));
        if (shotsDir && variant === 'red') {
          await mkdir(shotsDir, { recursive: true });
          await page.screenshot({ path: path.join(shotsDir, `pagetext-market-${width}.png`), fullPage: true });
        }
        eq(`${where}: no page errors`, errors, []);
      } finally { await context.close(); }
    }
  }
  const red = JSON.parse(await readFile(path.join(FIXTURES, 'red.json'), 'utf8'));
  check('the red fixture is red on the scaled alarm alone, with a yellow rule also true under it', red.breadth.regime.reasons.length === 1 && rulesWant(red).ratio_10d_yellow[1] && !rulesWant(red).ratio_10d_red[1], JSON.stringify(red.breadth.regime.inputs));
  const shapes = [
    // inputs that do not give the record's verdict: the list is withheld, the record's reasons stand
    ['contradicted', (d) => { d.breadth.regime.inputs.down4 = 0; }, async (page, d) => {
      eq('market contradicted: rules that do not give the record’s verdict are not printed', await page.locator('#regime [data-regime-rules]').count(), 0);
      check('market contradicted: the record’s reasons still are', (await first(page, '#regime > ul')).includes(d.breadth.regime.reasons[0]));
    }],
    ['no-inputs', (d) => { delete d.breadth.regime.inputs; }, async (page) => eq('market no-inputs: a record without rule inputs prints no list', await page.locator('#regime [data-regime-rules]').count(), 0)],
    ['half-inputs', (d) => { d.breadth.regime.inputs.up50_month = 'none'; }, async (page) => eq('market half-inputs: a half-written input prints no list', await page.locator('#regime [data-regime-rules]').count(), 0)],
    // no name broke down in ten sessions: the ratio has no value and neither ratio rule fires
    ['no-ratio', (d) => { const g = d.breadth.regime; g.inputs.down4 = 0; g.inputs.ratio_10d = null; g.inputs.ratio_5d = null; g.verdict = 'green'; }, async (page) => {
      const read = await rulesRead(page);
      eq('market no-ratio: a ratio with no value fires no rule', read.map((r) => r[2]), [false, false, false, false, false]);
      check('market no-ratio: and is said to have none', read[1][3].includes('10-session ratio: none (') && read[2][3].includes('5-session ratio: none ('), JSON.stringify([read[1][3], read[2][3]]));
    }],
    // the five-session rule needs more down than up today
    ['fast-selling', (d) => { const g = d.breadth.regime; g.inputs.down4 = 1; g.inputs.up4 = 0; g.inputs.ratio_5d = 0.4; }, async (page) => {
      const read = await rulesRead(page);
      eq('market fast-selling: the five-session rule fires under its line with more down than up', [read[2][2], read[0][2]], [true, false]);
    }],
    ['slow-selling', (d) => { const g = d.breadth.regime; g.inputs.down4 = 1; g.inputs.up4 = 1; g.inputs.ratio_5d = 0.4; g.inputs.ratio_10d = 0.9; }, async (page) => {
      const read = await rulesRead(page);
      eq('market slow-selling: under its line with no more down than up it does not fire', [read[2][2], read[1][2]], [false, true]);
    }],
    // the boundaries: at the alarm fires, at the hot mark does not, at a ratio line does not
    ['boundaries', (d) => { const g = d.breadth.regime; g.inputs.down4 = 3.4; g.inputs.up50_month = 0.1; g.inputs.ratio_10d = 1.0; }, async (page) => {
      const read = await rulesRead(page);
      eq('market boundaries: at the alarm fires; at the hot mark and at a ratio line does not', [read[0][2], read[4][2], read[1][2]], [true, false, false]);
    }]
  ];
  for (const [name, mutate, then] of shapes) {
    const d = clone(red); mutate(d);
    const r = routed('market-' + name, d);
    const { page, context, errors } = await open(browser, base, r.url, NOW, 1280, { beforeLoad: r.beforeLoad, reducedMotion: 'reduce' });
    try {
      await toView(page, 'market');
      await then(page, d);
      eq(`market ${name}: no page errors`, errors.filter((e) => !/provenance|evidence/i.test(e)), []);
    } finally { await context.close(); }
  }
}

// ------------------------------------------------------------------ the stock detail

// ------------------------------------------------------------------ the known-deal flag

// ------------------------------------------------------------------ the Record view and the footer

