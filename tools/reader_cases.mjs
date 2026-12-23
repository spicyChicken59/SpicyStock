/* The compact reader over the committed publication: the page downloads
   reader.json and nothing else of the record, binds itself to the data.json
   that file names, and refuses a projection it cannot trust. */
import { readFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '..');
const sha = raw => createHash('sha256').update(raw).digest('hex');

export async function checkReaderTransport({ browser, base, open, check, eq }) {
  console.log('-- compact reader: one download, bound to the record it was made from');
  const canonical = await readFile(path.join(ROOT, 'docs/data.json')), raw = await readFile(path.join(ROOT, 'docs/reader.json'), 'utf8');
  const envelope = JSON.parse(raw), asked = [];
  const load = (body, watch) => open(browser, base, null, envelope.data.generated, 1280, { lens: 'all', reducedMotion: 'reduce', beforeLoad: async page => {
    if (watch) page.on('request', r => watch.push(new URL(r.url()).pathname));
    await page.route('**/reader.json*', r => r.fulfill({ contentType: 'application/json', body }));
  } });
  const good = await load(raw, asked);
  try {
    eq('the page asks for reader.json once', asked.filter(p => p === '/docs/reader.json').length, 1);
    eq('and never for data.json or the deferred observations', asked.filter(p => /\/data\.json$|reader-observations/.test(p)), []);
    eq('it is bound to the committed data.json', await good.page.evaluate(() => SCStock.canonicalHash), sha(canonical));
    eq('and shows that record', await good.page.evaluate(() => SCStock.data.run.run_id), JSON.parse(canonical).run.run_id);
    eq('reader page errors', [...good.errors], []);
  } finally { await good.context.close(); }
  const bad = {
    'an unknown projection version': e => { e.projection_version = 2; },
    'a canonical digest that is not one': e => { e.canonical.sha256 = 'abc'; },
    'a canonical size over the bound': e => { e.canonical.bytes = 48 * 1024 * 1024 + 1; },
    'a sidecar path that is not its digest': e => { e.retained_observations.path = 'reader-observations/other.json'; },
    'observations that were not deferred': e => { e.data.observations.symbols = { AAPL: {} }; },
    'a record without a run': e => { delete e.data.run; }
  };
  for (const [name, change] of Object.entries(bad)) {
    const copy = structuredClone(envelope); change(copy);
    const tab = await load(JSON.stringify(copy));
    try {
      eq(name + ' is refused', await tab.page.getAttribute('html', 'data-ss-rendered'), 'error');
      eq(name + ' lists no stock', await tab.page.locator('#pick-list .ss-pick').count(), 0);
    } finally { await tab.context.close(); }
  }
}
