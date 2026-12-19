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
caveat** (matches with a limit noted) · **not yet verified** · **under
review** (Earl has not decided the wording).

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
- **Status:** **under review.** Earl has not decided the wording. Don't change
  the line until he does.
- **What is known so far** (dear-mini, fetched, 2026-12-19): the Harvard
  Gazette (11 Apr 2017,
  https://news.harvard.edu/gazette/story/2017/04/over-nearly-80-years-harvard-study-has-been-showing-how-to-live-a-healthy-and-happy-life/)
  gives "268 Harvard sophomores in 1938" (Grant) and "456 Boston inner-city
  residents" (Glueck). 268 + 456 = 724, so 724 is both studies together, not
  the Grant Study alone. The original cohorts were all men. "85 years" =
  1938 to 2023 (arithmetic, not a quote). The book itself has not been
  opened. adultdevelopmentstudy.org states no count, and its /about page is a
  404.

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
  paper's full text was **not** opened: sagepub returned 403, and it is
  likely paywalled.
- **Status:** verified, caveat. The figures match the KU release; the paper
  text is not yet verified. Next step: open the paper in Chrome, or add the
  KU release to the credit.

### R7 to R11. Behavioural findings (not yet verified)

Each of these is cited with a DOI or journal on research.html, and some repeat
as cards on about.html and in press.html. None has been opened yet.

- **R7.** "People consistently underestimate how much others appreciate
  hearing from them, especially when reaching out 'just because.'" Liu, Rim,
  Min & Min (2022), *JPSP*, doi:10.1037/pspi0000402. Also on about.html and
  press.html. **Not yet verified.**
- **R8.** "People overestimate how awkward it will feel to reconnect with a
  lapsed friendship..." Boothby & Bohns (2021), *JPSP*; HBR summary
  https://hbr.org/2022/02/you-should-actually-reach-out-to-that-old-friend.
  **Not yet verified.** The research page gives no DOI for this one.
- **R9.** "~5 intimate, ~15 close friends, ~50 active network, ~150 stable
  contacts. Each layer roughly triples in size." Dunbar (2016), *Personal
  Relationships*, doi:10.1111/pere.12149. Also on about.html and press.html.
  **Not yet verified.**
- **R10.** "Phone and video calls can maintain the two closest layers (5 and
  15) with similar effectiveness to in-person contact. Text and social media
  alone cannot." Dunbar et al. (2021), *Royal Society Open Science*,
  doi:10.1098/rsos.210298. **Not yet verified.**
- **R11.** "Specific plans ... dramatically increase follow-through compared
  to general intentions." Gollwitzer (1999), *American Psychologist* 54(7),
  493 to 503. Also on about.html. **Not yet verified.**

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
- **Status:** not yet verified against TelemetryDeck in this ledger. The page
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
- **Status:** not yet verified in this ledger. Value date 2026-12-06.

### H4. Accounts: 0

- **What it counts:** Dear has no accounts. Structural, not measured.
- **Status:** verified by design: the app has no sign-in.

---

## Product facts (about, press, support)

These come from the apps, not from research. Check them against the app
source and the store listing master
(`~/dev/app-docs/dear/07-StoreListings/store-listings-master.md`), not
against this file.

- **P1. Free for up to 15 people.** about, press, support. App:
  `Constants.freeNudgeLimit` (iOS). This figure has been wrong in public four
  times. **Not yet verified in this ledger.**
- **P2. "About $2.99/month in the US"**, plus the support FAQ's monthly and
  yearly prices. US reference prices; stores set per-country prices. **Not
  yet verified in this ledger.**
- **P3. "Set with World Bank income data and Numbeo coffee prices."** about,
  press. **Not yet verified in this ledger.**
- **P4. Platform: iOS 18+, Android 8+.** about, press. **Not yet verified in
  this ledger.**
