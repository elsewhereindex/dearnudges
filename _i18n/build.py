#!/usr/bin/env python3
"""
Render one static HTML file per page per locale.

WHY THIS EXISTS
---------------
The site used to serve every language from a single URL, swapping
`<span data-lang="xx">` blocks with JavaScript. Two problems:

1. Google indexes ONE version of a URL. The French and Spanish copy existed but
   earned no search traffic, because Googlebot only ever saw English.
   Google's guidance is explicit: give each language its own URL and link them
   with hreflang.
2. It does not scale. Every string is duplicated inline per language. At 3
   languages that is already 3 copies of every sentence across 8 files; at the
   31 the app supports it would be ~7,000 inline strings and 248 hand-edited
   files.

So: strings live in strings.json, pages are templates, and this renders static
output. Same shape as the apps' gen_android.py. No framework, no runtime
dependency, no build step for the visitor: the output is plain HTML.

LAYOUT
------
    /            English, and the hreflang x-default
    /fr/  /es/   one directory per additional locale

Run:  python3 _i18n/build.py
"""
import glob
import html
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "_i18n", "strings.json")
BASE_URL = "https://dearnudges.com"

PAGES = ["index.html", "about.html", "press.html",
         "privacy.html", "research.html", "support.html"]
EXTRA_SITEMAP = ["terms.html", "letters/", "letters/friendship-across-distance.html", "letters/adams-and-jefferson.html"]

# Assets that live at the site root. A page rendered into /fr/ has to reach
# them with ../ , so every local reference is rewritten per locale.
# srcset is in this list because it was missing, and the omission was invisible
# in the markup: the <img src> fallback WAS being rewritten correctly, so the
# HTML looked right while every <source srcset> in a locale subdirectory pointed
# at /<locale>/img/... and 404'd. A <picture> does not fall back to the <img>
# once a matched <source> fails to load, so the homepage images were broken in
# every non-English locale, live, until 2026-08-18.
#
# srcset can hold a comma-separated candidate list. Dear only ever emits a
# single candidate, so the simple form is enough, but anything richer would
# need splitting on commas first.
ROOT_ASSETS = re.compile(
    r'((?:src|srcset|href)=")(?!https?://|//|#|mailto:|/)([^"]*\.(?:png|jpg|jpeg|svg|css|zip|ico|webp))"')

# Kept only to locate where a group starts. The span contents cannot be matched
# with a regex: several strings wrap a nested <span class="label">...</span>, and
# a non-greedy (.*?)</span> stops at that inner tag instead of the real one. That
# silently truncated the match and left the Spanish tail sitting in the English
# page, which is what shipped on press.html until 2026-08-18. Use span_body().
GROUP_START = re.compile(r'<span data-lang="(en|fr|es)">')


def span_body(src, open_end):
    """Content of a <span> whose opening tag ends at `open_end`, nesting-aware.

    Returns (inner_text, index_just_past_the_closing_tag). Counts <span ...>
    against </span> so a nested label span is consumed rather than mistaken for
    the end of the group.
    """
    depth, i = 1, open_end
    while depth:
        nxt_open = src.find('<span', i)
        nxt_close = src.find('</span>', i)
        if nxt_close == -1:
            raise ValueError('unbalanced <span> in template')
        if nxt_open != -1 and nxt_open < nxt_close:
            depth += 1
            i = nxt_open + 5
        else:
            depth -= 1
            i = nxt_close + 7
    return src[open_end:i - 7], i


def collapse_groups(src, pick):
    """Replace each en/fr/es span trio with the copy `pick` selects."""
    out, pos = [], 0
    while True:
        m = GROUP_START.search(src, pos)
        if not m or m.group(1) != 'en':
            if not m:
                break
            out.append(src[pos:m.end()])
            pos = m.end()
            continue
        bodies, cursor, ok = {}, m.end(), True
        for lang in ('en', 'fr', 'es'):
            if lang != 'en':
                nm = GROUP_START.match(src, cursor)
                while nm is None and cursor < len(src) and src[cursor] in ' \t\r\n':
                    cursor += 1
                    nm = GROUP_START.match(src, cursor)
                if nm is None or nm.group(1) != lang:
                    ok = False
                    break
                cursor = nm.end()
            bodies[lang], cursor = span_body(src, cursor)
        if not ok:
            out.append(src[pos:m.end()])
            pos = m.end()
            continue
        out.append(src[pos:m.start()])
        out.append(pick(bodies['en']))
        pos = cursor
    out.append(src[pos:])
    return ''.join(out)

# The old client-side switcher: a fixed nav of buttons plus its <script>.
LANG_NAV = re.compile(r'<nav class="lang-nav">.*?</nav>', re.S)
LANG_SCRIPT = re.compile(r'<script>\s*function setLang.*?</script>', re.S)


def load():
    with open(DATA, encoding="utf-8") as f:
        return json.load(f)


def lang_url(locale, page):
    """Canonical URL for a page in a locale. English lives at the root."""
    tail = "" if page == "index.html" else page
    return f"{BASE_URL}/{tail}" if locale == "en" else f"{BASE_URL}/{locale}/{tail}"


def rel_url(from_locale, to_locale, page):
    """Relative link between locales.

    The switcher used absolute https://dearnudges.com URLs, which meant that on
    a local server every language button jumped to production. hreflang and
    canonical still need absolute URLs, so only the switcher changes."""
    tail = "" if page == "index.html" else page
    if from_locale == "en":
        # `tail or "./"`: the English index linking to itself produced href="",
        # which resolves to the current URL but reads as an empty attribute to
        # validators and to anything walking the link graph.
        return (tail or "./") if to_locale == "en" else f"{to_locale}/{tail}"
    return f"../{tail}" if to_locale == "en" else f"../{to_locale}/{tail}"


def hreflang_block(ready, page, locale):
    """Reciprocal hreflang set. Every version lists every version, including
    itself. An incomplete set is silently ignored by Google.

    ONLY locales that actually exist. An hreflang pointing at a URL that 404s
    invalidates the cluster, which is worse than having no annotation at all,
    so planned-but-unbuilt locales are deliberately absent here even though the
    switcher shows them.

    `locale` is passed in rather than substituted afterwards. It used to be a
    "__SELF__" placeholder that the caller replaced once the string was built,
    which quietly broke the canonical for exactly one locale: lang_url puts
    English at the site root and every other locale in a subdirectory, and
    "__SELF__" is not "en", so English pages canonicalised to /en/<page>, which
    does not exist. Every English page pointed its canonical at a 404 until
    2026-08-18. French and Spanish were right by accident."""
    out = [f'    <link rel="canonical" href="{lang_url(locale, page)}">']
    for loc in ready:
        out.append(f'    <link rel="alternate" hreflang="{loc}" href="{lang_url(loc, page)}">')
    out.append(f'    <link rel="alternate" hreflang="x-default" href="{lang_url("en", page)}">')
    return "\n".join(out)


def switcher(locales, active, page, names, ready, doc):
    """Server-rendered switcher: real links, so it works without JavaScript and
    crawlers can follow it.

    Languages are labelled with ENDONYMS (Deutsch, 日本語), never flags. A flag
    is a country, not a language: Spanish is spoken in twenty-odd countries and
    Arabic in as many, so any flag chosen excludes most of its speakers. This is
    long-standing W3C guidance.

    One button showing the current locale, opening a panel of the rest. The
    previous design laid every live locale out as a chip in the header. That was
    reasonable at three and unreadable at 31: two wrapped rows of near-identical
    two-letter codes above the fold on every page, which is the first thing a
    visitor met.

    Built on <details>/<summary> rather than a button and a script. The
    disclosure behaviour, the keyboard handling and the expanded-state
    announcement are all native, so the panel opens on tap, click, Enter and
    Space with no JavaScript on the page at all. Hover-to-open is layered on in
    CSS for fine pointers only, because a hover-only menu is unreachable on a
    touchscreen."""
    endo = doc.get("endonyms", {})
    ui = doc.get("ui", {})
    items, soon = [], []
    for loc in locales:
        label = endo.get(loc, names.get(loc, loc.upper()))
        if loc in ready:
            cls = "lang-item is-active" if loc == active else "lang-item"
            extra = ' aria-current="true"' if loc == active else ""
            items.append(f'<a class="{cls}" hreflang="{loc}" lang="{loc}"{extra} '
                         f'href="{rel_url(active, loc, page)}">{label}</a>')
        else:
            soon.append(f'<span class="lang-soon-item" lang="{loc}">{label}</span>')

    # Only rendered when something is actually pending. All 31 locales went live
    # on 2026-08-19, which left the old "+" opening a panel containing a heading
    # and nothing else.
    soon_block = ""
    if soon:
        heading = (ui.get("soon_heading") or {}).get(active, "Coming soon")
        note = (ui.get("app_note") or {}).get(active, "")
        soon_block = (
            f'<p class="lang-soon-heading">{heading}</p>'
            f'<div class="lang-soon-grid">{"".join(soon)}</div>'
            f'<p class="lang-soon-note">{note}</p>'
        )

    current = names.get(active, active.upper())
    return (
        '<nav class="lang-nav" aria-label="Language">\n'
        '        <details class="lang-switch">\n'
        f'            <summary class="lang-current">{current}'
        '<span class="lang-caret" aria-hidden="true"></span></summary>\n'
        '            <div class="lang-menu">\n'
        '                <div class="lang-menu-inner">\n'
        f'                    <div class="lang-grid">{"".join(items)}</div>\n'
        f'                    {soon_block}\n'
        '                </div>\n'
        '            </div>\n'
        '        </details>\n'
        '    </nav>'
    )



def fallback_blocks(html, locale):
    """Give every <div data-lang> cluster a copy for `locale` if it lacks one.

    Finds each run of sibling data-lang divs. If none of them is the target
    locale, the English one is relabelled to the target so the CSS switcher
    displays it. Returns html unchanged where a translation already exists.
    """
    out, pos = [], 0
    while True:
        start = html.find('<div data-lang="', pos)
        if start == -1:
            out.append(html[pos:]); break
        # walk the whole run of adjacent data-lang divs
        run_start, i, langs, spans = start, start, [], []
        while True:
            m = re.match(r'<div data-lang="([a-zA-Z-]+)">', html[i:])
            if not m:
                break
            lang = m.group(1)
            depth, j = 1, i + m.end()
            while depth:
                no, nc = html.find('<div', j), html.find('</div>', j)
                if nc == -1:
                    break
                if no != -1 and no < nc:
                    depth += 1; j = no + 4
                else:
                    depth -= 1; j = nc + 6
            langs.append(lang); spans.append((i, j))
            k = j
            while k < len(html) and html[k] in ' \t\r\n':
                k += 1
            i = k
        out.append(html[pos:run_start])
        block = html[run_start:i]
        if langs and locale not in langs and "en" in langs:
            a, b = spans[langs.index("en")]
            english = html[a:b]
            block = block + "\n" + english.replace('<div data-lang="en">',
                                                   f'<div data-lang="{locale}">', 1)
        out.append(block)
        pos = i
    return "".join(out)

# Digit grouping per locale, for the numbers rendered into the page at build
# time. The browser re-formats with toLocaleString once the script runs; this is
# what a visitor with JavaScript off, or a crawler, actually reads. Only the
# separator varies, never the digits: the site writes Western digits in every
# locale (the language count has always read "31", not "٣١"), so changing that
# here would make one number on the page disagree with the sentence below it.
GROUPING = {
    "fr": "\u00a0", "ru": "\u00a0", "uk": "\u00a0", "pl": "\u00a0",
    "sv": "\u00a0", "nb": "\u00a0", "fi": "\u00a0",
    "de": ".", "it": ".", "es": ".", "pt-BR": ".", "nl": ".", "da": ".",
    "tr": ".", "id": ".", "vi": ".",
}


def load_stats():
    """Read stats.json, the single source for every number on the homepage.

    Hard failure rather than a default: a homepage that silently prints 0
    reconnections, or last month's language count, is worse than a build that
    stops. tools/build_stats.py has the same rule on the writing side.
    """
    path = os.path.join(ROOT, "stats.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    for k in ("hellos", "languages", "countries", "accounts"):
        if not isinstance(data.get(k), int):
            raise SystemExit(f"REFUSING TO BUILD: stats.json has no integer {k!r}. "
                             f"Run tools/build_stats.py.")
    return data


def fill_stats(out, locale, stats):
    """Substitute STAT_* tokens.

    The _RAW form goes first: "STAT_LANGUAGES" is a prefix of
    "STAT_LANGUAGES_RAW", so replacing the short token first would eat the
    long one and leave a stray "_RAW" in the markup.
    """
    sep = GROUPING.get(locale, ",")
    for key in ("hellos", "languages", "countries", "accounts"):
        n = stats[key]
        out = out.replace(f"STAT_{key.upper()}_RAW", str(n))
        out = out.replace(f"STAT_{key.upper()}", f"{n:,}".replace(",", sep))
    return out


def render(page, locale, doc, stats):
    src = open(os.path.join(ROOT, "_i18n", "templates", page), encoding="utf-8").read()
    strings = doc["strings"]
    locales = doc["locales"]
    ready = set(doc.get("ready", locales))
    names = doc.get("names", {})

    # 1. Collapse each language group down to this locale's copy.
    by_en = {v["en"]: v for v in strings.values()}

    def pick(en_raw):
        en = en_raw.strip()
        entry = by_en.get(en)
        if not entry:
            return en_raw
        return entry.get(locale) or entry["en"]

    out = collapse_groups(src, pick)

    # 1a. Block-level groups fall back to English.
    #
    # The FAQ answers on support.html are <div data-lang=...> clusters, one per
    # locale, shown by CSS rather than collapsed by the span renderer above.
    # A locale with no div of its own therefore matched nothing and rendered an
    # empty answer: the accordion opened onto blank space. Caught on the German
    # build before it shipped.
    #
    # The span path has always degraded to English per string
    # (entry.get(locale) or entry["en"]). This gives the block path the same
    # property, so adding a locale can only ever produce English answers, never
    # missing ones. Translating the answers then removes the fallback naturally.
    if locale != "en":
        out = fallback_blocks(out, locale)

    # 1b. Point the CSS language switcher at the locale being served.
    #
    # Every template hardcodes [data-lang="en"] { display: block; }. That was
    # correct when one page carried all three languages and JavaScript chose
    # between them, but the site now renders a page per locale. Span trios are
    # collapsed above and lose their data-lang attribute, so they were fine and
    # hid the problem. Anything the collapser does not touch did not:
    # support.html's 27 FAQ answers are <div data-lang=...>, and the store
    # badges on index.html are <a data-lang=...>. Those kept the attribute, so
    # the stale rule showed English on every locale while the translated
    # markup sat next to it at display:none. French and Spanish support pages
    # served English answers this way until 2026-08-18.
    if locale != "en":
        out = out.replace('[data-lang="en"]', f'[data-lang="{locale}"]')

    # 2. Correct <html lang> for the locale actually being served.
    rtl = locale in doc.get("rtl", [])
    attrs = f'lang="{locale}"' + (' dir="rtl"' if rtl else "")
    out = re.sub(r'<html lang="[^"]*">', f'<html {attrs}>', out, count=1)

    # 3. Rewrite root-relative assets for pages served from a subdirectory.
    if locale != "en":
        out = ROOT_ASSETS.sub(lambda m: f'{m.group(1)}../{m.group(2)}"', out)

    # 4. hreflang + canonical.
    block = hreflang_block([l for l in locales if l in ready], page, locale)
    out = out.replace("</head>", block + "\n</head>", 1)

    # 4b. Title and meta description, plus their Open Graph and Twitter twins.
    #     These are what a search engine and a shared link actually display, so
    #     leaving them English made a French URL present in English.
    meta = (doc.get("meta", {}) or {}).get(page, {})
    t = (meta.get("title") or {}).get(locale)
    dsc = (meta.get("desc") or {}).get(locale)
    if t:
        out = re.sub(r'<title>.*?</title>', lambda _m: f'<title>{t}</title>', out, count=1, flags=re.S)
        for prop in ('og:title', 'twitter:title'):
            out = re.sub(r'(<meta (?:property|name)="' + prop + r'" content=")[^"]*"',
                         lambda m: m.group(1) + t + '"', out)
    if dsc:
        out = re.sub(r'(<meta name="description" content=")[^"]*"',
                     lambda m: m.group(1) + dsc + '"', out, count=1)
        for prop in ('og:description', 'twitter:description'):
            out = re.sub(r'(<meta (?:property|name)="' + prop + r'" content=")[^"]*"',
                         lambda m: m.group(1) + dsc + '"', out)
    # og:url must point at this locale's canonical URL, not the English one.
    out = re.sub(r'(<meta property="og:url" content=")[^"]*"',
                 lambda m: m.group(1) + lang_url(locale, page) + '"', out)

    # 4c. Screenshot alt text and caption. Alt text is content, so it is
    #     translated like everything else; an English alt on a French page is
    #     the same defect as an English heading, just invisible to sighted users.
    shots = doc.get("shots", {})
    for token, key in (("SHOT_ALT1", "alt1"), ("SHOT_ALT2", "alt2"),
                       ("SHOT_ALT3", "alt3"), ("SHOT_CAPTION", "caption")):
        val = (shots.get(key) or {}).get(locale) or (shots.get(key) or {}).get("en", "")
        out = out.replace(token, val)

    # 5. Navigation chrome. These labels sit as bare text in the markup rather
    #    than in language spans, so they stayed English on every locale until
    #    now. Anchored on the surrounding tags to avoid touching body copy that
    #    happens to contain the same word.
    nav = doc.get("nav", {})
    NAVMAP = [("nav_home", "Home"), ("nav_about", "About"), ("nav_research", "Research"),
              ("nav_faq", "FAQ"), ("nav_privacy", "Privacy"), ("nav_press", "Press"),
              ("nav_terms", "Terms")]
    for key, en in NAVMAP:
        word = nav.get(key, {}).get(locale, en)
        if word == en:
            continue
        # Bottom/top nav items: the label is the last text node in the anchor.
        out = re.sub(r'(</svg>\s*)' + en + r'(\s*</a>)', r'\g<1>' + word + r'\g<2>', out)
        # Footer links: <a href="about.html">About</a>. The optional leading
        # slash is for terms.html, which exists only at the site root (it is
        # not a localized page), so locale pages must reach it as /terms.html.
        out = re.sub(r'(<a href="/?[a-z]+\.html">)' + en + r'(</a>)', r'\g<1>' + word + r'\g<2>', out)

    # 6. Replace the JS switcher with rendered links, and drop its script.
    out = LANG_NAV.sub(lambda _m: switcher(locales, locale, page, names, ready, doc), out, count=1)
    out = LANG_SCRIPT.sub("", out)

    # 7. Numbers. Last, so a token sitting inside a translated string (the
    #    language count does) is filled whichever locale supplied the sentence.
    out = fill_stats(out, locale, stats)
    out = jsonld(page, locale, out)
    # Letters (/letters/, 2026-11-23) is English only, so only English pages
    # link to it: a translated page must never point at text its reader can't read.
    if locale == "en":
        out = out.replace("</footer>", '    <p class="letters-link"><a href="letters/">Letters</a></p>\n    </footer>', 1)
        out = re.sub(r'(<div class="footer-links">.*?)(\n\s*</div>)',
                     r'\1\n            <a href="letters/">Letters</a>\2', out, count=1, flags=re.S)
    return out


# Structured data (2026-11-20, SEO/AEO pass). Facts only from the App Store
# listing and the visible page: no ratings, no reviews, no price claims.
APP_NAME = "Dear: Remind Me to Reach Out"
APP_STORE = "https://apps.apple.com/us/app/dear-remind-me-to-reach-out/id6760280035"
PLAY_STORE = "https://play.google.com/store/apps/details?id=com.elsewhere.dear"
SAME_AS = ["https://www.instagram.com/dearnudges", "https://www.tiktok.com/@dearnudges"]
ORG = {"@type": "Organization", "@id": "https://dearnudges.com/#org", "name": "Elsewhere Index LLC",
       "url": "https://dearnudges.com/", "logo": "https://dearnudges.com/app-icon.png", "sameAs": SAME_AS}


def _text(fragment):
    import html as _h
    t = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", _h.unescape(t)).strip()


def jsonld(page, locale, out):
    import json as _j
    url = lang_url(locale, page)
    graph = []
    if page == "index.html":
        desc = re.search(r'<meta name="description" content="([^"]*)"', out)
        graph += [ORG, {
            "@type": "MobileApplication", "@id": "https://dearnudges.com/#app", "name": APP_NAME,
            "alternateName": "Dear", "url": url, "operatingSystem": "iOS, Android",
            "applicationCategory": "LifestyleApplication", "inLanguage": locale,
            "description": _text(desc.group(1)) if desc else "",
            "installUrl": [APP_STORE, PLAY_STORE], "sameAs": [APP_STORE, PLAY_STORE],
            # Free to download, with in-app purchases (Earl, SEARCH, 2026-12-26).
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "publisher": {"@id": "https://dearnudges.com/#org"}},
            {"@type": "WebSite", "name": "Dear", "url": lang_url(locale, "index.html"), "inLanguage": locale,
             "publisher": {"@id": "https://dearnudges.com/#org"}}]
    else:
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", out, re.S)
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Dear", "item": lang_url(locale, "index.html")},
            {"@type": "ListItem", "position": 2, "name": _text(h1.group(1)) if h1 else page, "item": url}]})
    if page == "support.html":
        qa = []
        for item in re.findall(r'<div class="faq-item">(.*?)\n        </div>\n', out, re.S):
            q = re.search(r'<button class="faq-question">(.*?)</button>', item, re.S)
            a = (re.search(r'<div data-lang="' + re.escape(locale) + r'">(.*?)</div>', item, re.S)
                 or re.search(r'<div data-lang="en">(.*?)</div>', item, re.S))
            if q and a and _text(q.group(1)) and _text(a.group(1)):
                qa.append({"@type": "Question", "name": _text(q.group(1)),
                           "acceptedAnswer": {"@type": "Answer", "text": _text(a.group(1))}})
        if qa:
            graph.append({"@type": "FAQPage", "mainEntity": qa})
    block = ('<script type="application/ld+json">'
             + _j.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
             + "</script>")
    return out.replace("</head>", block + "\n</head>", 1)


def sitemap(doc):
    """One <url> per page per locale, each listing every alternate."""
    locales, ready = doc["locales"], set(doc.get("ready", doc["locales"]))
    rows = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for page in PAGES:
        for loc in locales:
            if loc not in ready:
                continue
            rows.append(f"  <url>\n    <loc>{lang_url(loc, page)}</loc>")
            for alt in locales:
                if alt in ready:
                    rows.append(f'    <xhtml:link rel="alternate" hreflang="{alt}" '
                                f'href="{lang_url(alt, page)}"/>')
            rows.append(f'    <xhtml:link rel="alternate" hreflang="x-default" '
                        f'href="{lang_url("en", page)}"/>')
            rows.append("  </url>")
    # English-only pages that are not rendered per locale. terms.html was left
    # out of the sitemap until 2026-11-20 because it never joined PAGES.
    for page in EXTRA_SITEMAP:
        rows.append(f"  <url>\n    <loc>{lang_url('en', page)}</loc>\n  </url>")
    rows.append("</urlset>")
    return "\n".join(rows) + "\n"


def preflight(doc):
    """Refuse to build a locale that would render in a fallback font.

    A locale whose script has no self-hosted glyphs ships translated and
    visibly off-brand, which is worse than not shipping it. So this fails the
    build rather than letting it reach the live site.

    It asks the FONTS, not a list. `needs_font` in strings.json is
    hand-maintained and was the whole guard here; the moment a subset was added
    for a locale the list still named, the build refused to ship a locale that
    was in fact covered. Now the list is only the fallback for the case where
    fontTools is not installed and the fonts cannot be read.
    """
    ready = doc.get("ready", [])
    try:
        from fontTools.ttLib import TTFont
        covered = set()
        for f in glob.glob(os.path.join(ROOT, "fonts", "*.woff2")):
            covered |= set(TTFont(f).getBestCmap().keys())
        if not covered:
            raise RuntimeError("no readable fonts")
    except Exception:
        bad = [l for l in ready if l in doc.get("needs_font", [])]
        if bad:
            raise SystemExit(
                f"REFUSING TO BUILD: {bad} are listed in `needs_font` and font "
                f"coverage could not be measured (install fonttools + brotli to "
                f"check for real). Add a font with those glyphs, or remove them "
                f"from `ready`.")
        return

    ALWAYS_OK = set(range(0x20, 0x7F)) | {0xA0, 0x200B} | set(range(0x2190, 0x2200))
    bad = {}
    for loc in ready:
        used = set()
        for bucket in ("strings", "nav", "ui", "shots"):
            for entry in doc.get(bucket, {}).values():
                v = entry.get(loc)
                if isinstance(v, str):
                    used |= set(html.unescape(v))
        miss = {c for c in used if ord(c) not in covered
                and ord(c) not in ALWAYS_OK and not c.isspace()}
        if miss:
            bad[loc] = "".join(sorted(miss)[:12])
    if bad:
        detail = "; ".join(f"{l} (e.g. {s})" for l, s in bad.items())
        raise SystemExit(
            f"REFUSING TO BUILD: no self-hosted glyph for {detail}. Run "
            f"subset_fonts.py for those locales, or remove them from `ready`.")


def verify_canonicals(doc, produced):
    """Every canonical must name a file this build actually wrote.

    The general form of a bug that shipped: build.py emitted a canonical of
    /en/<page> for English pages, which 404s, because the URL was assembled
    from a placeholder instead of the real locale. A canonical pointing at a
    URL we do not serve tells search engines the authoritative copy of the page
    does not exist, and it is invisible from the browser because the page you
    are looking at still renders. So assert it at build time instead.
    """
    urls = {lang_url(loc, page) for loc, page in produced}
    bad = []
    for loc, page in sorted(produced):
        path = os.path.join(ROOT, page) if loc == "en" else os.path.join(ROOT, loc, page)
        head = open(path, encoding="utf-8").read()
        m = re.search(r'<link rel="canonical" href="([^"]+)">', head)
        if not m:
            bad.append(f"{loc}/{page}: no canonical")
        elif m.group(1) not in urls:
            bad.append(f"{loc}/{page}: canonical {m.group(1)} is not a page this build wrote")
    if bad:
        raise SystemExit("CANONICAL CHECK FAILED:\n  " + "\n  ".join(bad))


def main():
    doc = load()
    preflight(doc)
    stats = load_stats()
    ready = doc.get("ready", doc["locales"])
    written = 0
    produced = []
    for locale in doc["locales"]:
        if locale not in ready:
            continue
        outdir = ROOT if locale == "en" else os.path.join(ROOT, locale)
        if locale != "en":
            os.makedirs(outdir, exist_ok=True)
        for page in PAGES:
            html = render(page, locale, doc, stats)
            dest = os.path.join(outdir, page)
            with open(dest, "w", encoding="utf-8") as f:
                f.write(html)
            written += 1
            produced.append((locale, page))
    verify_canonicals(doc, produced)
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap(doc))
    print(f"rendered {written} files across {len(ready)} locales")
    print(f"wrote sitemap.xml")

    # Verification is part of the build, not an optional extra. Every check in
    # verify.py exists because that bug reached production and was found by
    # someone looking at a page. Running it here means a bad build fails at the
    # point it is made rather than after it is pushed.
    import subprocess
    rc = subprocess.call([sys.executable, os.path.join(ROOT, "_i18n", "verify.py")])
    if rc != 0:
        raise SystemExit("BUILD BLOCKED: verify.py failed, see failures above")


if __name__ == "__main__":
    sys.exit(main())
