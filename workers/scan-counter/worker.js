// Scan counter for printed QR codes (2026-10-10), plus landing-page and
// store-tap counts for ads and partner links (2026-12-21).
// Runs in front of dearnudges.com/go/*, the landing pages below, and
// onewhim.app/go/*. Adds 1 to a per-day count in KV, then passes the request
// through to the site unchanged. Stores no cookie, IP, user agent or anything
// else about the person: just "c03 was opened once on 2026-10-14", or
// "/far/ was opened from google, campaign t1-far, once on 2026-12-22".
// FAIL OPEN: if counting breaks, the page must still load. A printed code
// that stops working because of analytics would be the worst trade here.

// Key shapes (all start with the UTC day, so tools can filter by date):
//   2026-10-14:/go/c03                         QR or bio link opened
//   2026-12-22:v:/far:google:t1-far            landing page visit
//   2026-12-22:o:ios:/far:google:t1-far        store button tapped
//   2026-12-27:r:/far:google:t1-far            return visit (phone has been on an ad page before)
// Bots and anyone who opened a page with ?count=off are not counted.
const LANDING = new Set(['/color', '/far', '/family']);
const G = 'https://www.googletagmanager.com https://www.googleadservices.com https://www.google.com https://google.com https://googleads.g.doubleclick.net https://pagead2.googlesyndication.com https://ad.doubleclick.net';
// The site's policy (set in Cloudflare) with Google's ad hosts added, for the ad pages only (2026-12-27).
const AD_CSP = "default-src 'self'; script-src 'self' 'unsafe-inline' " + G + "; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; " +
  "img-src 'self' data: " + G + "; font-src 'self' https://fonts.gstatic.com; connect-src 'self' " + G + "; " +
  "frame-src https://td.doubleclick.net https://www.googletagmanager.com; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'; upgrade-insecure-requests";
const APP_STORE_PT = '128559939'; // App Store provider token (App Store Connect campaign link tool, 2026-12-21).

// Only lowercase letters, digits and hyphens, at most 32. Anything else a
// visitor puts in the address is dropped, so keys and store links stay clean.
const clean = v => (v || '').toLowerCase().replace(/[^a-z0-9-]/g, '').slice(0, 32);
const BOT = /bot|crawl|spider|slurp|preview|facebookexternalhit|headless|lighthouse|monitor/i;

function storeUrl(store, src, medium, campaign) {
  if (store === 'ios') {
    const ct = ([src, campaign].filter(Boolean).join('-') || 'site').slice(0, 30); // App Store Connect's campaign field takes 30
    return 'https://apps.apple.com/app/id6760280035?' +
      (APP_STORE_PT ? 'pt=' + APP_STORE_PT + '&' : '') + 'ct=' + ct + '&mt=8';
  }
  const ref = 'utm_source=' + (src || 'site') + '&utm_medium=' + (medium || 'web') +
              (campaign ? '&utm_campaign=' + campaign : '');
  return 'https://play.google.com/store/apps/details?id=com.elsewhere.dear&referrer=' +
         encodeURIComponent(ref);
}

function bump(env, ctx, key) {
  ctx.waitUntil((async () => {
    const n = parseInt((await env.SCANS.get(key)) || '0', 10);
    await env.SCANS.put(key, String(n + 1));
  })().catch(() => {}));
}

export default {
  async fetch(request, env, ctx) {
    try {
      const url = new URL(request.url);
      const raw = url.pathname;
      const path = raw.replace(/\/+$/, '');
      const day = new Date().toISOString().slice(0, 10);
      const q = url.searchParams;
      // ?count=off on any counted page sets a cookie that only says "don't
      // count this phone", so our own testing stays out of the numbers.
      // It is the one cookie here, and it holds nothing about the person.
      const optOut = q.get('count') === 'off' || /(?:^|;\s*)nocount=1/.test(request.headers.get('Cookie') || '');
      const human = request.method === 'GET' && !optOut && !request.headers.get('X-Link-Check') &&
                    !BOT.test(request.headers.get('User-Agent') || '');
      const src = clean(q.get('utm_source') || q.get('src'));
      const campaign = clean(q.get('utm_campaign') || q.get('c'));

      // Store button: /go/out/?s=ios|android&p=/far&src=google&c=t1-far
      // Counts the tap, then sends the person to the store. The store address
      // is built here from fixed parts, so this can never redirect elsewhere.
      // Dear only: onewhim.app/go/* runs through this same worker.
      const dear = url.hostname.endsWith('dearnudges.com');
      if (dear && path === '/go/out') {
        const store = q.get('s') === 'android' ? 'android' : 'ios';
        const from = LANDING.has(q.get('p')) ? q.get('p') : '/other';
        const medium = clean(q.get('m'));
        if (human) bump(env, ctx, `${day}:o:${store}:${from}:${src || '-'}:${campaign || '-'}`);
        return Response.redirect(storeUrl(store, src, medium, campaign), 302);
      }

      // Is this visitor in the United States? Asked by /assets/ad-tag.js, which
      // loads Google's ad tag only when the answer is yes (2026-12-27).
      if (dear && path === '/go/where') {
        return new Response(JSON.stringify({ us: !!(request.cf && request.cf.country === 'US') }),
          { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff' } });
      }

      // Return visit: one beacon from /assets/ad-tag.js when this phone has
      // been on an ad page before. Counted like a visit, under r: instead of v:.
      if (dear && path === '/go/back') {
        const from = LANDING.has(q.get('p')) ? q.get('p') : '/other';
        if (request.method === 'POST' && !optOut && !BOT.test(request.headers.get('User-Agent') || '')) {
          bump(env, ctx, `${day}:r:${from}:${src || '-'}:${campaign || '-'}`);
        }
        return new Response(null, { status: 204, headers: { 'Cache-Control': 'no-store' } });
      }

      // Landing page visit. Count only the slash form; /far 301s to /far/ first.
      if (dear && raw.endsWith('/') && LANDING.has(path) && human) {
        bump(env, ctx, `${day}:v:${path}:${src || '-'}:${campaign || '-'}`);
      }

      // Ad pages get their own Content-Security-Policy: the site's, plus the
      // Google hosts its ad tag needs. Every other page keeps the strict one.
      if (dear && raw.endsWith('/') && LANDING.has(path) && request.method === 'GET') {
        const res = await fetch(request);
        const out = new Response(res.body, res);
        out.headers.set('Content-Security-Policy', AD_CSP);
        if (q.get('count') === 'off') out.headers.append('Set-Cookie', 'nocount=1; Path=/; Max-Age=31536000; Secure; SameSite=Lax');
        return out;
      }

      // Count only the final page, /go/c03/. A code that encodes /go/c03 gets a
      // 301 to the slash form first, so counting both would double every scan.
      // The daily link check (tools/link-check.mjs) marks itself and is skipped.
      if (raw.endsWith('/') && /^\/go\/[a-z0-9-]+$/.test(path) && request.method === 'GET'
          && !request.headers.get('X-Link-Check')) {
        // onewhim.app/go/* shares this counter (2026-11-01); its slugs are
        // stored as whim-<slug> so they never mix with Dear's /go/ig and /go/tt.
        const kpath = url.hostname.endsWith('onewhim.app') ? path.replace('/go/', '/go/whim-') : path;
        bump(env, ctx, day + ':' + kpath);
      }
      if (q.get('count') === 'off') {
        const res = await fetch(request);
        const out = new Response(res.body, res);
        out.headers.append('Set-Cookie', 'nocount=1; Path=/; Max-Age=31536000; Secure; SameSite=Lax');
        return out;
      }
    } catch (_) {}
    return fetch(request);
  }
};
