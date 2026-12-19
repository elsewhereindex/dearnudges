# Fact ledger: every number and citation on dearnudges.com

**Read this before you touch a number, a statistic or a citation on the site.**
It exists so nobody has to re-research a fact that has already been checked
(Earl, 2026-12-19).

## Rules

1. **No new number goes on the site without an entry here first.** Add the
   entry, with its source opened and quoted, in the same PR as the copy.
2. **Verified means someone opened the source.** Never mark a fact verified
   from memory or from another page's summary of it.
3. **A blocked fetch is not a missing source.** Many sites return 403 to
   scripts (hhs.gov, sagepub.com, americansurveycenter.org). Open the page in
   Chrome before saying it can't be reached or that a claim is unsourced.
4. **Change the sentence and this file together.** If the wording drifts from
   what the entry says, one of them is wrong.
5. **Translations:** the site's text lives in `_i18n/templates/*.html`
   (EN/FR/ES) and `_i18n/strings.json` (all other locales), keyed by the
   English text. Edit those, then run `python3 _i18n/build.py`. Never
   hand-edit `/<locale>/*.html`.

Status values: **verified** (source opened, quote matches) · **verified,
caveat** (matches with a limit noted) · **mis-cited** (the claim may be
right, but the credit points at the wrong or a missing item) · **not yet
verified** · **under review** (Earl has not decided the wording).

---

## Research facts

### R1. Social isolation 29%, loneliness 26%, up to 15 cigarettes

- **As shown (research):** "Social isolation increases the risk of premature
  death by 29%, comparable to smoking 15 cigarettes a day."
- **As shown (about card):** "...Holt-Lunstad's meta-analysis found social
  isolation raises the risk of premature death by 29%." Source line:
  "WHO Commission on Social Connection, 2025; Holt-Lunstad et al., 2015".
- **Where:** `_i18n/templates/research.html`, `_i18n/templates/about.html`;
  strings.json keys `social_isolation_increases_the_risk_of_prema_a4f744`,
  `holt_lunstad_j_et_al_2010_plos_medicine_doi_e69342` (now holds the Surgeon
  General citation; the key name is historical). Rendered on every locale's
  research.html and about.html.
- **Sources:**
  - U.S. Surgeon General, *Our Epidemic of Loneliness and Isolation* (2023),
    https://www.hhs.gov/sites/default/files/surgeon-general-social-connection-advisory.pdf
    - p. 8: "increase the risk for premature death by 26% and 29% respectively"
      (loneliness, then isolation).
    - p. 8 and the letter on p. 4: "as much as smoking up to 15 cigarettes a day".
  - Holt-Lunstad, Smith, Baker, Harris & Stephenson (2015), *Perspectives on
    Psychological Science* 10(2), doi:10.1177/1745691614568352. Abstract:
    "an average of 29%, 26%, and 32% increased likelihood of mortality"
    (isolation, loneliness, living alone).
- **Kind of number:** effect sizes from a meta-analysis, given as odds ratios
  (1.29 / 1.26 / 1.32) converted to percentages.
- **Verified:** Surgeon General PDF opened in Chrome by elsewhere-mini,
  2026-12-19. 2015 abstract read via Europe PMC by dear-mini, 2026-12-19. The
  publisher page and PubMed blocked the fetch.
- **Status:** verified.
- **Never drift:** isolation is **29%**, loneliness is **26%**; never swap
  them. The comparison is "**up to** 15 cigarettes". The 2010 PLOS Medicine
  paper contains **neither** figure; don't cite it for this line.
- **History:** read "26%" and cited Holt-Lunstad 2010 until PR #6
  (2026-12-19).

### R2. Strong social ties, 50% more likely to survive

- **As shown:** "People with strong social ties were 50% more likely to still
  be alive at follow-up than those with weak ties."
- **Where:** `_i18n/templates/research.html`; key
  `holt_lunstad_j_et_al_2010_meta_analysis_acro_a83c7e` (citation).
- **Source:** Holt-Lunstad, Smith & Layton (2010), *PLOS Medicine*,
  doi:10.1371/journal.pmed.1000316,
  https://journals.plos.org/plosmedicine/article?id=10.1371/journal.pmed.1000316
  Abstract: "a 50% increased likelihood of survival for participants with
  stronger social relationships".
- **Kind of number:** pooled odds ratio 1.50 (95% CI 1.42 to 1.59), 148
  studies, 308,849 participants.
- **Verified:** dear-mini, fetched (HTTP 200), 2026-12-19.
- **Status:** verified, caveat. It is an odds ratio, not a 50% cut in risk of
  death. Don't reword it as "halves your risk".

### R3. WHO: 1 in 6, more than 871,000 deaths a year

- **As shown (research):** "1 in 6 people worldwide are affected by
  loneliness, which is linked to more than 871,000 deaths a year." Also on
  about.html (card) and press.html (research list).
- **Source:** WHO news release, 30 June 2025,
  https://www.who.int/news/item/30-06-2025-social-connection-linked-to-improved-heath-and-reduced-risk-of-early-death
  Quotes: "1 in 6 people worldwide is affected by loneliness"; "more than
  871 000 deaths annually" (about 100 deaths every hour).
- **Kind of number:** WHO estimate.
- **Verified:** dear-mini, fetched (HTTP 200), 2026-12-19.
- **Status:** verified.
- **Note:** the FR/ES research source lines link the Commission's group page,
  not this release. Both are WHO pages; the EN link is the one with the
  figures.

### R4. Close friends: 3 down from 5; 15% of men, up from 3%

- **As shown:** "The average American has 3 close friends, down from 5 in
  1990. 15% of men report having no close friends at all, up from 3% in 1990."
- **Credit shown:** "Survey Center on American Life (2021). *The State of
  American Friendship*; Gallup (1990), news.gallup.com"
- **Where:** `_i18n/templates/research.html`; keys
  `the_average_american_has_3_close_friends_dow_3bdc3a`,
  `survey_center_on_american_life_2021_the_stat_a5808b`.
- **Sources:**
  1. Gallup, "Americans Satisfied With Number of Friends, Closeness of
     Friendships" (5 Mar 2004), table for the 1990 Jan 18 to 21 poll:
     **median 5**, mean 9.9; none 1%, one 5%, two 10%, three 11%.
     https://news.gallup.com/poll/10891/americans-satisfied-number-friends-closeness-friendships.aspx
  2. Survey Center on American Life, "The State of American Friendship"
     (June 2021): "Close to half (49 percent) of Americans report having three
     or fewer"; 27 percent in 1990; "Only 3 percent" had no close friends in
     1990; 12 percent of all adults have none today.
     https://www.americansurveycenter.org/research/the-state-of-american-friendship-change-challenges-and-loss/
  3. Survey Center on American Life, "Men's Social Circles are Shrinking"
     (2021): "Fifteen percent of men have no close friendships at all, a
     fivefold increase since 1990."
     https://www.americansurveycenter.org/why-mens-social-circles-are-shrinking/
- **Kind of number:**
  - "3 down from 5" is the **median** (typical) American, not the mean. 1990
    median 5 is from Gallup. 2021 sits at the three-to-four line (49% have
    three or fewer). The 1990 **mean** was 9.9; never call 5 the mean.
  - "Up from 3%" for men is **derived**: fivefold to 15% implies 3%. The
    all-adult 1990 figure is also 3%.
  - The 1990 survey was by phone and 2021 online; the report says the mode
    may affect answers.
- **Verified:** Gallup and both Survey Center pages opened in Chrome by
  elsewhere-mini, 2026-12-19. The State of American Friendship page also
  fetched by dear-mini (HTTP 200) the same day.
- **Status:** verified, caveat (median, derived). Earl's decision, 2026-12-19:
  keep the sentence word for word, add Gallup 1990 to the credit.
- **History:** until PR #6 the credit linked
  `...change-challenges-and-the-search-for-connection/`, which is a 404
  (checked in Chrome, 2026-12-19). It now links the live URL above.

### R5. Harvard study, 724 people, 85 years

- **As shown:** "The single strongest predictor of late-life happiness and
  health is the quality of close relationships." / "Harvard's Grant Study
  followed 724 people for 85 years. Not wealth, not fame, not achievement.
  Relationships."
- **Credit shown:** Waldinger, R. & Schulz, M. (2023). *The Good Life*.
  adultdevelopmentstudy.org
- **Sources:**
  - APA, *Speaking of Psychology* ep. 228, Marc Schulz:
    https://www.apa.org/news/podcasts/speaking-of-psychology/happy-life
    "724 participants, almost two thirds were these inner-city boys";
    "the 85-year-old Harvard Study".
  - Harvard Gazette, 20 May 2025:
    https://news.harvard.edu/gazette/story/2025/05/things-money-cant-buy-like-happiness-and-better-health
    "It began in 1938 with 724 participants and has grown to 2,500";
    "its 87-year run".
  - Harvard Gazette, 11 Apr 2017:
    https://news.harvard.edu/gazette/story/2017/04/over-nearly-80-years-harvard-study-has-been-showing-how-to-live-a-healthy-and-happy-life/
    "268 Harvard sophomores in 1938" (Grant) and "456 Boston inner-city
    residents" (Glueck). Wives were added later.
- **Verified:** APA and Gazette 2025 opened in Chrome by elsewhere-mini,
  2026-12-19. Gazette 2017 fetched by dear-mini, 2026-12-19.
- **Status:** verified, caveat. Earl's decision, 2026-12-19: keep the line
  exactly as is.
- **Never drift:** 724 = 268 + 456, all men at the start. Strictly, the
  "Grant Study" is the 268; the combined project is the Harvard Study of
  Adult Development. Earl knowingly kept the name. "85 years" matches the
  2023 book; the study was 87 years old in 2025. Don't update one number
  without the other.

### R6. Hours to make a friend: 50, 90, 200+

- **As shown:** "Friendship requires roughly 50 hours to move from
  acquaintance to casual friend, 90 hours to become a genuine friend, and
  200+ hours for a close friendship."
- **Credit shown:** Hall, J.A. (2018). *Journal of Social and Personal
  Relationships*. doi:10.1177/0265407518761225
- **Sources:**
  - University of Kansas news release (2018),
    https://news.ku.edu/2018/03/06/study-reveals-number-hours-it-takes-make-friend
    Quotes: "roughly 50 hours of time together to move from mere acquaintance
    to casual friend"; "90 hours to go from that stage to simple “friend”
    status"; "more than 200 hours before you can consider someone your close
    friend". It also gives ranges: 40 to 60, 80 to 100, more than 200.
  - The paper itself (Crossref: vol. 36 issue 4, online 15 Mar 2018). The
    abstract gives no hour figures.
- **Kind of number:** the author's estimates, as reported by KU.
- **Verified:** KU release fetched by dear-mini (HTTP 200), 2026-12-19. The
  paper's full text was **not** opened: sagepub returned 403 to the fetch
  and a bot check in Chrome (2026-12-19), which we don't get past.
- **Status:** verified, caveat. **The verified source is the KU release**,
  not the paper. The credit names only the paper. Option for Earl: add the
  KU release to the credit.

### R7. People underestimate how much reaching out is appreciated

- **As shown:** "People consistently underestimate how much others appreciate
  hearing from them, especially when reaching out 'just because.'" Also on
  about.html (card: "Liu et al., ..., 2022") and press.html ("Peggy Liu
  (2022)").
- **Credit shown:** Liu, P.J., Rim, S., Min, L., & Min, K.E. (2023). *Journal
  of Personality and Social Psychology*. doi:10.1037/pspi0000402
- **Source:** APA PsycNet record, https://doi.org/10.1037/pspi0000402,
  "The surprise of reaching out: Appreciated more than we think", JPSP
  124(4), 754 to 771. Abstract: "a robust underestimation of how much other
  people appreciate being reached out to".
- **Verified:** dear-mini, opened in Chrome, 2026-12-19.
- **Status:** verified, caveat. **Year is 2023** (APA: vol. 124, issue 4).
  The site said 2022 in research, about and press until PR #6 changed all
  three (Earl, 2026-12-19). "Just because" is a paraphrase; the abstract
  says "simply to check-in".

### R8. Reconnecting feels less awkward than people expect

- **As shown:** "People overestimate how awkward it will feel to reconnect
  with a lapsed friendship. The anticipatory anxiety is almost always worse
  than the actual conversation."
- **Credit shown:** Kumar, A. & Epley, N. (2021). *Journal of Experimental
  Psychology: General*. doi:10.1037/xge0000962
- **Source:** "It's surprisingly nice to hear you: Misunderstanding the
  impact of communication media can lead to suboptimal choices of how to
  connect with others", JEP: General 150(3), 595 to 607,
  https://doi.org/10.1037/xge0000962 (APA PsycNet abstract). Field
  experiment: participants reconnected with an old friend by phone or
  email. Abstract: voice "created stronger social bonds and no increase in
  awkwardness"; "miscalibrated expectations about awkwardness".
- **Supporting review:** Aknin & Sandstrom (2024), "People are surprisingly
  hesitant to reach out to old friends", *Communications Psychology*,
  https://pmc.ncbi.nlm.nih.gov/articles/PMC11332216/ It says "people
  overestimate the awkwardness of reaching out to an old friend", citing
  refs 26 to 28: Kumar & Epley 2021, Kumar & Epley 2022, and Liu et al.
  2023 (R7).
- **Verified:** dear-mini, both opened in Chrome, 2026-12-19.
- **Status:** verified, caveat. **Unsupported words:** "almost always" (no
  source states a frequency). Earl decides whether to soften it; a rewrite
  means 31 translations.
- **History:** credited Boothby & Bohns (2021), JPSP, with an HBR link,
  until PR #6. No such Boothby & Bohns JPSP paper exists (their joint paper
  is about compliments), and the HBR URL is a 404 with no Wayback copy.

### R9. Layers of ~5, ~15, ~50, ~150

- **As shown:** "Humans organize relationships in concentric layers: ~5
  intimate, ~15 close friends, ~50 active network, ~150 stable contacts.
  Each layer roughly triples in size." Also on about.html (card: "Robin
  Dunbar, Royal Society Open Science, 2016") and press.html (no citation).
- **Credit shown:** Dunbar, R.I.M. (2016). *Royal Society Open Science*.
  doi:10.1098/rsos.150292
- **Source:** Dunbar (2016), "Do online social media cut through the
  constraints that limit the size of offline social networks?", *R. Soc.
  Open Sci.* 3: 150292, https://doi.org/10.1098/rsos.150292 (open access).
  Quotes: "a natural scaling ratio of approximately 3"; "these layers have
  values that approximate 5, 15, 50 and 150".
- **Also supports the ratio:** Zhou, Sornette, Hill & Dunbar (2005), *Proc.
  R. Soc. B*, doi:10.1098/rspb.2004.2970 ("a preferred scaling ratio close
  to three").
- **Verified:** dear-mini, opened in Chrome, 2026-12-19.
- **Status:** verified, caveat. The numbers and ratio match. The layer
  labels ("intimate", "close friends", "active network", "stable contacts")
  are the site's own wording; the paper names the inner layers "support
  clique and sympathy group".
- **History:** credited *Personal Relationships*, doi:10.1111/pere.12149
  (an "Issue Information" page), until PR #6. Right author and year, wrong
  journal and DOI.
- **Caution for R10:** this same paper says people find phone and text
  "less satisfying than face-to-face interactions".

### R10. Phone and video maintain the closest layers; text cannot

- **As shown:** "Phone and video calls can maintain the two closest layers
  of friendship (5 and 15) with similar effectiveness to in-person contact.
  Text and social media alone cannot."
- **Credit shown (unchanged, broken):** Dunbar, R.I.M. et al. (2021).
  *Royal Society Open Science*. doi:10.1098/rsos.210298. doi.org says "DOI
  NOT FOUND"; Crossref has no Dunbar paper in RSOS on this topic from 2019
  to 2023.
- **What the real sources support** (dear-mini, opened in Chrome,
  2026-12-19):
  - Kumar & Epley (2021), doi:10.1037/xge0000962: voice (phone, video,
    voice chat) "created stronger social bonds" than text. **Supports:**
    voice beats text.
  - Sherman, Michikyan & Greenfield (2013), *Cyberpsychology* 7(2),
    doi:10.5817/CP2013-2-3, https://cyberpsychology.eu/article/view/4285:
    bonding was greatest "in-person ... followed by video chat, audio chat,
    and IM". **Supports:** order, text weakest. Note its published
    correction: adjacent modes did not differ significantly.
  - Vlahovic, Roberts & Dunbar (2012), *JCMC*,
    doi:10.1111/j.1083-6101.2012.01584.x (PDF opened): longer interactions
    predicted happiness "only for face-to-face interactions". **Does not
    support** "similar effectiveness".
  - Dunbar (2016) RSOS (R9): phone and text are "less satisfying than
    face-to-face". **Contradicts** "similar effectiveness".
- **Unsupported words:** "maintain the two closest layers of friendship (5
  and 15)", "with similar effectiveness to in-person contact", and "social
  media" in the last sentence. No source opened states these.
- **Status:** **not verified.** Per the rule, the credit was left as is
  because no opened source supports the sentence as written. It may come
  from Dunbar's 2021 book *Friends*, which hasn't been opened. Earl decides:
  credit Kumar & Epley 2021 and reword to what it supports, or find the
  book passage.

### R11. Specific plans increase follow-through

- **As shown:** "Specific plans ('I will do X at time Y in place Z')
  dramatically increase follow-through compared to general intentions ('I
  should do X')." Also on about.html.
- **Credit shown:** Gollwitzer, P.M. (1999). *American Psychologist*,
  54(7), 493-503.
- **Source:** APA PsycNet, https://doi.org/10.1037/0003-066X.54.7.493,
  "Implementation intentions: Strong effects of simple plans". Abstract:
  "implementation intentions further the attainment of goals".
- **Verified:** dear-mini, opened in Chrome, 2026-12-19.
- **Status:** verified, caveat. The credit is exact. "Dramatically" is a
  paraphrase of the title's "strong effects".

---

## Homepage numbers (index.html, from `stats.json`)

Filled at build time from `stats.json`, which `tools/build_stats.py` writes.
Never type these into a page.

### H1. Hellos: 4,358

- **What it counts:** TelemetryDeck `nudge.completed` events, the "I reached
  out" tap, iOS and Android combined, from 2026-01-01. Only users whose
  analytics consent allows it are counted (EEA, UK and unknown regions are
  asked first), so it is a **floor**, not a total.
- **Source:** `tools/build_stats.py` docstring. Refreshed **by hand** from the
  TelemetryDeck query in that docstring, because the API token is a paid
  feature Dear doesn't have.
- **Value date:** `stats.json` "updated": 2026-12-06.
- **Checked:** dear-mini ran the query above in the TelemetryDeck
  Playground (Dear iOS app, org-wide), 2026-12-19: **4,438**. The site shows
  4,358 (Dec 6). It is a running count, so a lower, older figure is
  expected, not wrong.
- **Status:** verified, caveat (stale by 80; refresh by hand). The page
  doesn't define "Hellos"; that wording is an open copy question for Earl.

### H2. Languages: 32

- **What it counts:** English plus the 31 in `SHIP_LANGS`,
  `localization/tools/sync.py` in the friendo repo.
- **Verified:** dear-mini read `SHIP_LANGS` on friendo main, 2026-12-18: 31
  non-English languages, matching the app's string catalog (32 with en).
- **Status:** verified.
- **Never drift:** held languages (`HELD_LANGS`: ms, fa, ne, am, ha) don't
  count.

### H3. Countries: 175

- **What it counts:** App Store Connect territories where the app is
  available (per `tools/build_stats.py`).
- **Verified:** dear-mini read App Store Connect (API,
  appAvailabilityV2 territoryAvailabilities), 2026-12-19: **175 territories,
  175 available**.
- **Status:** verified (App Store). Google Play availability not counted
  here.

### H4. Accounts: 0

- **What it counts:** Dear has no accounts. Structural, not measured.
- **Status:** verified by design: the app has no sign-in.

---

## Product facts (about, press, support)

These come from the apps, not from research. Check them against the app
source and the store listing master
(`~/dev/app-docs/dear/07-StoreListings/store-listings-master.md`), not
against this file.

- **P1. Free for up to 15 people.** about, press, support. iOS
  `Constants.freeNudgeLimit = 15` (Friendo/Utilities/Constants.swift);
  Android `NudgeEngine.FREE_NUDGE_LIMIT = 15`. Both on main, read by
  dear-mini 2026-12-19. **Verified.** This figure has been wrong in public
  four times; re-check on any change.
- **P2. "About $2.99/month in the US"**, plus the support FAQ's $2.99 a
  month and $29.99 a year. App Store Connect US prices, read via API by
  dear-mini 2026-12-19: monthly **2.99** (since 2026-04-09), annual
  **29.99** (since 2026-08-20). **Verified for the App Store US.** Google
  Play prices not checked.
- **P3. "Set with World Bank income data and Numbeo coffee prices."** about,
  press. `~/dev/app-docs/dear/05-Strategy/we-at-2026/SOURCES.csv` row 18:
  "World Bank price level, Numbeo cappuccino cross-check, IMF PPP fallback"
  (method in the pricing workbook, 2026-06).
  `05-Strategy/submissions/supporting-pricing-parity.md` names World Bank
  income data and a coffee-price target. **Verified, caveat:** per the
  record, Numbeo is a cross-check, not the primary input, and the record
  says "price level" where the site says "income data". The pricing
  workbook itself was not opened.
- **P4. Platform: iOS 18+, Android 8+.** about, press. iOS
  `IPHONEOS_DEPLOYMENT_TARGET = 18.0` (all 10 build configurations);
  Android `minSdk = 26` (Android 8.0). Read on main by dear-mini
  2026-12-19. **Verified.**
