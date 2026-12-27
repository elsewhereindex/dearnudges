#!/usr/bin/env node
/**
 * Landing-page funnel by source and campaign, from the scan-counter KV.
 *
 *   node workers/scan-counter/funnel.mjs                 # all days
 *   node workers/scan-counter/funnel.mjs 2026-12-22      # from that UTC day on
 *
 * Prints, per page / source / campaign: visits, return visits (from 2026-12-27),
 * iPhone taps, Android taps. First visits = visits - return.
 * Installs are not here: read App Store Connect (campaign = ct) and
 * Play Console (UTM source and campaign) for those.
 * Uses wrangler's own login; no token here. Counts only, nothing personal.
 */
import { execFileSync } from 'node:child_process';
import { dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const WDIR = dirname(fileURLToPath(import.meta.url));
const SINCE = process.argv[2] || '';
const wr = (...a) => execFileSync('npx', ['wrangler', ...a, '--binding', 'SCANS', '--remote'],
  { cwd: WDIR, encoding: 'utf8' });

const rows = {};
for (const { name } of JSON.parse(wr('kv', 'key', 'list'))) {
  const day = name.slice(0, 10);
  const rest = name.slice(11).split(':');
  if (SINCE && day < SINCE) continue;
  let kind, page, src, camp;
  if (rest[0] === 'v') [kind, page, src, camp] = ['visits', ...rest.slice(1)];
  else if (rest[0] === 'r') [kind, page, src, camp] = ['ret', ...rest.slice(1)];
  else if (rest[0] === 'o') [kind, page, src, camp] = [rest[1], ...rest.slice(2)];
  else continue; // /go/ QR scans: see ~/dev/gtm/tools/scan-report.mjs
  const n = parseInt(wr('kv', 'key', 'get', name).trim(), 10) || 0;
  const k = `${page}  ${src}  ${camp}`;
  rows[k] ??= { visits: 0, ret: 0, ios: 0, android: 0 };
  rows[k][kind] += n;
}

console.log('page  source  campaign'.padEnd(44) + 'visits   return   iPhone  Android');
for (const k of Object.keys(rows).sort()) {
  const r = rows[k];
  console.log(k.padEnd(44) + String(r.visits).padStart(6) + String(r.ret).padStart(9) + String(r.ios).padStart(9) + String(r.android).padStart(9));
}
console.log('\n"-" means no tag. Bots and phones opened once with ?count=off are not counted.');
