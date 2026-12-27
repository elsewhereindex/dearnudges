// Dear ad pages (/color/, /far/, /family/) only: return visits and Google's ad tag.
// Mirrors colorfieldspress.com (kdp-mini, 2026-12-27). Loaded by those three pages and nowhere else.
//
// Off entirely for: browsers that send Do Not Track or Global Privacy Control,
// automated browsers, and any phone that opened a counted page with ?count=off
// (the worker's nocount cookie; ?count=on in this file undoes the local flag).
//
// 1. Return visit: the first visit stores one flag on this phone ("dear-seen").
//    A later visit sends one beacon to /go/back/, counted per day, page and
//    source like the worker's other counts. Nothing about the person is sent.
// 2. Google's tag (Google Ads): loads only when /go/where/ says the visitor is
//    in the United States. A store-button tap is reported to Google Ads as the
//    "App Store tap" conversion.
(function () {
  var AW = 'AW-18649209517';
  // Conversion label from Google Ads > Goals > "App Store tap". Empty until that
  // conversion action exists; while empty, no conversion is sent.
  // AW-18649209517 confirmed on the account's Google tag page, 2026-12-27.
  var TAP_LABEL = 'u0n6CIG-qtYdEK210bxF'; // "App Store tap", account 317-263-0737, made 2026-12-27

  var q = new URLSearchParams(location.search);
  var off = /(?:^|;\s*)nocount=1/.test(document.cookie);
  try {
    if (q.get('count') === 'off') localStorage.setItem('dear-nocount', '1');
    if (q.get('count') === 'on') localStorage.removeItem('dear-nocount');
    off = off || localStorage.getItem('dear-nocount') === '1';
  } catch (e) {}
  if (off || navigator.webdriver || navigator.globalPrivacyControl ||
      navigator.doNotTrack === '1' || window.doNotTrack === '1') return;

  var clean = function (v) { return (v || '').toLowerCase().replace(/[^a-z0-9-]/g, '').slice(0, 32); };
  var page = location.pathname.replace(/\/+$/, '') || '/';

  // 1. Return visit
  try {
    if (localStorage.getItem('dear-seen')) {
      var b = new URLSearchParams({ p: page });
      if (clean(q.get('utm_source'))) b.set('src', clean(q.get('utm_source')));
      if (clean(q.get('utm_campaign'))) b.set('c', clean(q.get('utm_campaign')));
      if (navigator.sendBeacon) navigator.sendBeacon('/go/back/?' + b.toString());
    } else {
      localStorage.setItem('dear-seen', '1');
    }
  } catch (e) {}

  // 2. Google's tag, United States only
  function tag() {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    // Measurement only: no ad personalization, no remarketing lists. Set
    // before config so every hit carries npa=1 (matches Whim PR #7, 2026-12-27).
    window.gtag('consent', 'default', { ad_personalization: 'denied' });
    window.gtag('set', 'allow_ad_personalization_signals', false);
    window.gtag('set', 'allow_google_signals', false);
    window.gtag('config', AW, { allow_ad_personalization_signals: false, allow_google_signals: false });
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + AW;
    document.head.appendChild(s);
  }
  if (typeof fetch === 'function') {
    fetch('/go/where/', { cache: 'no-store' })
      .then(function (r) { return r.json(); })
      .then(function (w) { if (w && w.us) tag(); })
      .catch(function () {});
  }

  document.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('a.js-ios, a.js-android');
    if (!a || !window.gtag || !TAP_LABEL) return;
    window.gtag('event', 'conversion', {
      send_to: AW + '/' + TAP_LABEL,
      transport_type: 'beacon',
      store: a.classList.contains('js-ios') ? 'ios' : 'android'
    });
  }, true);
})();
