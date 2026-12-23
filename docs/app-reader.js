/* Reads the published record: reader.json, a compact projection that names the
   SHA-256 of the data.json it was derived from, or data.json itself. Bounded,
   and the bytes are kept as served so a digest of them means something. */
(function (w) {
  'use strict';
  const api = w.SCStock = w.SCStock || {};
  // MAX_BYTES bounds every file this module downloads (reader.json, or a direct record); MAX_CANONICAL_BYTES bounds only the size reader.json names for data.json,
  // which the page never downloads (reader.MAX_PUBLICATION_BYTES).
  const MAX_BYTES = 32 * 1024 * 1024, MAX_CANONICAL_BYTES = 48 * 1024 * 1024, HEX = /^[a-f0-9]{64}$/;
  const object = value => !!value && typeof value === 'object' && !Array.isArray(value);
  const require = (test, reason) => { if (!test) throw Error(reason); };
  function parse(raw, sourceUrl) {
    require(typeof raw === 'string' && new TextEncoder().encode(raw).byteLength <= MAX_BYTES, 'The published reader exceeds its size limit.');
    const value = JSON.parse(raw);
    if (value && value.schema_version === 2) return { data: value, projection: null };
    require(object(value) && value.schema_version === 1 && value.projection_version === 1 && object(value.data) && value.data.schema_version === 2 && value.data.run, 'Unsupported reader projection.');
    const canonical = value.canonical, sidecar = value.retained_observations, observations = value.data.observations;
    require(object(canonical) && HEX.test(canonical.sha256) && Number.isSafeInteger(canonical.bytes) && canonical.bytes > 0 && canonical.bytes <= MAX_CANONICAL_BYTES, 'Canonical publication identity is invalid.');
    require(object(sidecar) && HEX.test(sidecar.sha256) && Number.isSafeInteger(sidecar.bytes) && sidecar.bytes > 0 && sidecar.bytes <= MAX_BYTES && sidecar.path === 'reader-observations/' + sidecar.sha256 + '.json', 'Research sidecar identity is invalid.');
    require(object(observations) && object(observations.symbols) && !Object.keys(observations.symbols).length && (!('signals' in observations) || object(observations.signals) && !Object.keys(observations.signals).length), 'Projected observations must be deferred.');
    const base = new URL(sourceUrl || 'reader.json', w.location.href), url = new URL(sidecar.path, base);
    require(['http:', 'https:'].includes(base.protocol) && base.origin === w.location.origin && !base.username && !base.password && url.origin === base.origin && !url.search && !url.hash, 'Research must use the same public origin.');
    return { data: value.data, projection: Object.freeze({ version: 1, canonicalSha: canonical.sha256, canonicalBytes: canonical.bytes }) };
  }
  async function refuse(response, reason) {
    if (response.body && !response.body.locked && typeof response.body.cancel === 'function')
      await response.body.cancel().catch(() => {});
    throw Error(reason);
  }
  // Preserve the response bytes through digest verification. Decoding first
  // can strip a UTF-8 BOM and turn a different file into the expected string.
  async function read(response) {
    if (!response.ok || response.redirected) return refuse(response, 'The public JSON file could not be read.');
    const contentLength = Number(response.headers.get('content-length'));
    if (Number.isFinite(contentLength) && contentLength > MAX_BYTES) return refuse(response, 'Public JSON exceeds its size limit.');
    if (!response.body || !response.body.getReader) return refuse(response, 'Bounded public JSON reading is unavailable.');
    // Count a clone before native consumption. Directly draining the network
    // response can emit Chromium ERR_ABORTED after a complete successful read.
    // The original tee queue is bounded by this counter; retain no extra chunks.
    const reader = response.clone().body.getReader();
    let length = 0;
    try {
      while (true) {
        const next = await reader.read(); if (next.done) break;
        length += next.value.byteLength;
        if (length > MAX_BYTES) throw Error('Public JSON exceeds its byte limit.');
      }
      // Native buffering starts only after actual EOF and the byte checks.
      const bytes = new Uint8Array(await response.arrayBuffer());
      require(bytes.byteLength === length, 'Public JSON length changed during reading.');
      return bytes;
    } catch (error) {
      // A tee cancellation waits for both branches: start both before awaiting.
      await Promise.allSettled([reader.cancel(), response.body.cancel()]);
      throw error;
    } finally { reader.releaseLock(); }
  }
  // JSON does not permit a leading BOM. Preserve it so JSON.parse rejects it,
  // and refuse malformed UTF-8 instead of silently replacing source bytes.
  const decode = bytes => new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes);
  api.reader = { parse, read, decode, MAX_BYTES, MAX_CANONICAL_BYTES };
})(window);
