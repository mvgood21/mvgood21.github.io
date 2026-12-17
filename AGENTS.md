# sugarmount21.com — SugarMount site

GitHub Pages site for every SugarMount (simpest) Android app: home, app pages, privacy policies, `app-ads.txt`.
Korean at `/`, English at `/en/`. Support email: sugarmount21@gmail.com.

## How the site is built

Plain static files, no framework. `tools/build.py` (Python standard library only) rebuilds the shared parts:

| What | Source of truth | Who writes it |
|---|---|---|
| `index.html`, `en/index.html` (home), `apps/index.html`, `en/apps/index.html` (app hub) | `data/apps.json` | generated |
| `privacy/index.html`, `en/privacy/index.html` (policy list, incl. AXFamily delete/terms links) | `data/apps.json` + effective dates read from each policy | generated |
| `apps/<app_path>/` for apps with `"page": "generated"` | `data/apps.json` (`title_topic`, `meta`, `summary`, `features`, `facts`, `privacy`, `limits`, `faq`, `tasks`, `releases`) | generated |
| `sitemap.xml` (a plain `<sitemapindex>` over `sitemap-main.xml`, `sitemap-apps.xml`, `sitemap-ax.xml`; no stylesheet; lastmod = modified; loc, lastmod, priority, changefreq only: hreflang and images live in each page's head and JSON-LD), `sitemap/` + `en/sitemap/` (HTML site map of every page, linked from every footer), `rss.xml` + `en/rss.xml` (full `<main>` per item, for Naver and subscribers; never submit RSS as a sitemap), `robots.txt` (one `User-agent: *` group, one `Sitemap:` line), `site.webmanifest` (icons from `tools/og.py`), `llms.txt`, `404.html`, `/<IndexNow key>.txt` (from `data/indexnow-key.txt`) | all pages + `data/apps.json` | generated |
| `assets/sds-apps.css` (per-app accent tokens for `[data-app]`), `assets/fonts/pretendard.css` (only the Pretendard subsets the site's text needs) | `data/apps.json`, rendered pages | generated in memory by `tools/sds_apps.py` before the CSS version `?v=` is computed |
| `data/content-dates.json` (published/modified per page) | hash of each hand page's `<main>` minus build blocks, or of a generated page's input data | `tools/dates.py` via the build; never edit dates by hand |
| articles under an app: `apps/<app_path>/<slug>/index.html` (ko and en pair) | the file's own `<title>`, description and `<main>` | you; build adds breadcrumbs, `build:meta` (byline, read time, updated), `build:toc` (3+ `h2[id]`), `Article` JSON-LD with the `assets/og/article-*` images, and lists the article on the app page, hub and home |
| AX notes: hub `ax/index.html` + `ax/<slug>/index.html` (ko and en); topics in `data/ax.json` (every note slug needs a topic there, or the build stops; `topic` is a reserved slug) | the file's own `<main>`; topic pages `ax/topic/<id>/` are generated | you; build adds breadcrumbs (AX 노트 › topic › note), `build:meta`, `build:toc`, `Article` JSON-LD with the topic as `articleSection`, the hub's newest 6 (`build:ax-list`, with topic · type · date), topic cards without note titles (`build:ax-topics`), the hub search box (`build:ax-search`, which loads the generated `ax/search.json` / `en/ax/search.json`), two inquiry boxes per note (`build:cta-mid` before the middle body h2, `build:cta` before the FAQ; mailto with the note title as subject), figures (`<figure class="ax-fig">` images under `/assets/ax/`, drawn by `tools/ax_figures.py` from `data/ax-figures/<slug>.json`) in the Article `image` list (all in `tools/ax_extras.py`), related notes (same topic first, least-linked notes first, 6 in all), the AX feeds `ax/rss.xml` and `en/ax/rss.xml` (newest 30 notes), pillar guides on topic and series pages (`tools/ax_pillar.py`, `data/ax-pillars/`; a topic page is indexed only when listed in `data/noindex.json` "except", gate PILLAR-MISSING), the home section (topic links, so the home font budget doesn't move with each new title), RSS (newest 60 items per feed), sitemap and llms.txt entries grouped by topic. Each note opens with a cover (`build:cover`: `assets/ax/cover/<slug>-<lang>.webp` from `tools/ax_cover.py`, the note's own figures on the topic colour; `assets/ax.css`, linked on notes only, turns the hero into a band of that colour). Ads (owner decision 2026-10-22, redesigned 2026-11-15, `tools/ads.py`): `data/ads.json` holds the AdSense client, three slot ids and `mode` = `off` (no ad trace anywhere, gate AD-OFF) | `review` (only the AdSense loader tag in the `<head>` of eligible notes, no units: for the AdSense re-review) | `on` (units). Eligible = AX note, indexed, not in `exclude`, long enough (`min_text`), fits the 40 KB budget (R6 drops rail, side, second unit, first unit in that order); units sit between body sections (first before the 2nd body h2, second only on long notes before the last h2), never next to the TOC, inquiry, series box, FAQ or related list (gate AD-PLACEMENT); fixed-height boxes, label drawn by CSS ("광고" / "Advertisements"), `assets/ads.js` fills boxes near the viewport after the first scroll, tap or key. Never on hubs, lists, app pages or policies, never in feeds. `AX_ADS_PREVIEW=1` draws placeholders in a scratch copy only. Notes are published daily (depth-reviewed, 1-3 a day by a date-seeded cap) from a private desk outside this repo; keep the Korean body within the 470 KB font budget by rewording rare syllables. Author: notes are signed with the pen name Stephen (owner decision 2026-11-15): byline "작성 Stephen" / "By Stephen" linking `/about/#stephen`, Article `author` = a Person reference (`@id` `https://sugarmount21.com/about/#stephen`, name, url), the full Person node only on `/about/` and `/en/about/`; no real name, employer, job title or `sameAs` (gate SD-FORBIDDEN, SD-PERSON-FULL). App help articles stay signed by SugarMount. Content rule: only SugarMount's own apps and repos, numbers with source and date; no employer, job title, or link to the separate AX consulting site (re-identification risk, owner decision 2026-10-18) |
| `/about/`, `/en/about/` | the file's own `<main>` | you; build adds `ProfilePage` + the one full `Organization` node, the full pen-name `Person` node (section `#stephen`), `build:toc` |
| `design/index.html` (SDS demo, ko only, `noindex`, listed in `NOINDEX_PATHS`) | the file's own `<main>` | you; no canonical, hreflang, breadcrumbs, JSON-LD, sitemap/RSS/llms entry |
| noindex pages beyond 404 and `/design/`: `data/noindex.json` (`prefixes`: `privacy/`, `ax/topic/`, `ax/page/`, `ax/series/` (2026-11-28: series pages bundle notes noindexed on 11-24); `ax_notes`: slugs folded into a sibling note), rule in `tools/noindex.py`, shared by build, `--check` and IndexNow. Owner decision 2026-11-13 after the AdSense "replicated / low value content" rejection | generated or the file's own `<main>` | the build; noindex meta, no canonical, hreflang, breadcrumbs, JSON-LD, sitemap/RSS/llms/IndexNow entry; pages stay linked |
| every other `*.html` (hand-written app pages, all privacy policies) | the file's own `<main>` | you; build keeps `<main>` byte for byte except the `<!-- build:NAME -->` blocks (`tasks`, `meta`, `toc`, `extra`, `ax-list`, and `shots` where an app page places it: the store screenshots that exist, see `tools/app_shots.py`) and one rewrite: Play install links on app pages and articles get the site's `referrer` UTM. It replaces `<head>`, header (Popover menu), footer, breadcrumbs and JSON-LD around `<main>`. Policies get a `build:extra` "관련 문서" block (app page, one help article, AXFamily documents) |
| share images `assets/og/app-<id>-<lang>.png`, `assets/og/article-*.png`, hub/about/AX/privacy cards, `assets/og.png` (ko home) + `assets/og/home-en.png` (en home), `assets/logo.png`, `favicon.ico` (16/32/48), `assets/favicon.svg`, `assets/favicon.png` (96), `assets/apple-touch-icon.png`, `assets/icon-192.png`, `assets/icon-maskable-512.png` (favicons: square, a multiple of 48 px, Google Search rule) | real screenshots in `assets/apps`, `data/apps.json` | `tools/og.py` (needs Pillow); `python tools/og.py --articles` after adding an article |

Never edit generated files by hand; the next build overwrites them. Edit `data/apps.json` or `tools/build.py` instead.
`assets/site.css` is hand-written (SDS tokens and components).

```bash
python tools/og.py                 # when an app is added or its screenshots/name change (all share images)
python tools/build.py              # rebuild; prints how many files changed and a one-line gate summary
python tools/build.py --check      # exit 1 if a rebuild would change anything OR a gate fails (run before committing)
python tools/ax_figures.py && python tools/ax_cover.py && python tools/ax_figures.py --sync-html
                                   # after a figure spec or the figure look changes: figures, covers, then the
                                   # <img> width/height in ax/*/ and en/ax/*/ set to the new pixel sizes
python tools/og_check.py           # exit 1 if a committed share image is not what og.py draws now (about 1 minute);
                                   # run after changing a screenshot, an icon or a title: --check never looks at images
python tools/checks.py --file <path>   # read-only checks for content authors (title, description, <main>)
python -m unittest discover -s tools/tests
python tools/indexnow.py           # dry run: URLs whose modified date is today; --send only with owner approval
                                   # (default: the shared api.indexnow.org, which already reaches Naver)
```

`--check` gates: `tools/checks.py` over the in-memory build (structured data, links and anchors, headings, head/hreflang/NOINDEX,
sitemap/RSS/robots/llms, size and font budgets), plus SDS gates (accent contrast ≥ 4.5, `sds-apps.css` tokens equal the computed
ones, header mark colours equal `tools/og.py`). Idempotency test: two builds in a row change nothing, and
`SOURCE_DATE=<tomorrow> python tools/build.py` changes nothing either.

### Who edits what (several agents may work in parallel)

- Content authors own the `<title>`, `<meta name="description">` and `<main>` of hand-written pages. Do not edit inside
  `<!-- build:NAME -->` blocks or outside `<main>`, and do not run `tools/build.py`; check with `tools/checks.py --file`.
- `tools/build.py`, every generated file and everything outside `<main>` belong to the build owner, who runs the one
  integration build. New build logic goes in a new module that `build.py` imports (`dates.py`, `checks.py`, `sds_apps.py`).
- Headings in the chrome are `p.menu-title` / `p.footer-title` (no `<h*>` outside `<main>`); `data-app` goes on `<main>` only
  (menu `.app-tile` excepted); one anchor text never points at two URLs on a page, header and footer included.

### App source of truth (B0-7)

Facts on app pages, articles and policies are checked against these repositories:
`C:\Users\mvgood\sugar-utils` (canonical for sugarcompress, sugarflip, sugarconvert, sugardoc; the copy at
`P:\Projects\Projects_SM\sugar-utils` is not used), `C:\Users\mvgood\sugar-game` (arrows, blocks),
`P:\Projects\Projects_SM\<app>` (sugarspeller, sugarcard, sugaralbum, sugarclip). If a fact cannot be verified there, leave it out.

## Adding or updating an app

1. Assets: `assets/apps/<id>/icon.png` (192×192) and `icon.webp` (144×144); screenshots as `.webp` (about 360 px wide).
   Screenshots that are not taken yet: give the app `shot_captions` (ko/en, store order) and put an empty `<!-- build:shots --><!-- /build:shots -->` after the hero; the build shows `assets/apps/<id>/shots/<lang>/NN.webp` only once each file exists (`tools/app_shots.py`). AXFamily's icon, lockup and screenshots come from its own repository with `tools/axfamily_brand.py`; its share images are brand cards (`BRAND_CARDS` in `tools/og.py`).
2. Add an entry to `data/apps.json` (copy a similar app). Key fields:
   - `id`, `package`, `accent` (hex, white text on it must reach 4.5:1), `icon` (path without extension), `category` (`photo|video|document|text|card|game`), `schema_category` (schema.org applicationCategory)
   - `status`: `live` (on Google Play), `soon`, `review` (in Play review). `play: true` only when the listing is public; it adds the Play button, Play link and `installUrl`.
   - `page`: `hand` (you write `apps/<app_path>/index.html`), `generated` (build writes it from `features/facts/privacy/faq`), or `none` (no app page; links go to the policy).
   - `app_path`, `privacy_path`: URL slugs. **Never rename an existing slug**: apps and the Play Console link to them.
   - `ko` / `en`: `name`, `brand`, optional `store_title`, `tagline` (one line), `desc` (2–3 sentences), `shots`.
3. Write the privacy policy pages `privacy/<privacy_path>/index.html` and `en/privacy/<privacy_path>/index.html` from a source audit (copy an existing policy for structure; the build replaces head/header/footer). Keep the `시행일: YYYY년 M월 D일` / `Effective: Month D, YYYY` line; the policy list reads it.
4. Hand-written app page (if `page: hand`): `apps/<app_path>/index.html` + `en/...`, content inside `<main>`.
5. `python tools/og.py && python tools/build.py && python tools/build.py --check`, check the page in a browser at 390 px and desktop, then commit.

## Fixed URLs (do not move)

- `/privacy/blocks/`, `/en/privacy/blocks/` — hard-coded in Block Turn and the Play Console.
- `/google83e3e62aee87a145.html` (Search Console) and `/naverc6d2c9710a0b598bb0562751a0d005b7.html` (Naver Search Advisor) — ownership files, keep them.
- `/privacy/doc-viewer/`, `/en/privacy/doc-viewer/`, `/apps/doc-viewer/`, `/en/apps/doc-viewer/` — SugarDoc app config and listing; `release_gate.sh` checks for 200.
- Every other `/privacy/<slug>/` linked from a Play listing. `/app-ads.txt` at the root (AdMob).

## Rules

- Policies describe the actual code. Don't add claims the code doesn't back.
- No home address, phone number or secrets anywhere. Privacy officer is listed as "Simpest".
- Several Claude sessions edit this repo. Pull before editing, keep changes small, run `--check` before committing.
- `git push` runs `python tools/build.py --check` on every pushed commit (a `pre-push` hook in the shared
  `.git/hooks/`, used by every worktree; installed 2026-12-17, AXN-1217-2) and stops the push if it fails.
  If a failure is already on `main`, fix it first instead of pushing around it. Give the push command a timeout
  of 5 minutes or more: the check takes 1-2 minutes, longer when the PC is busy. Removing that one hook file undoes this.
- Design tokens and components live in `assets/site.css` (SDS; demo at `/design/`); each app's accent comes from `apps.json`
  through the generated `assets/sds-apps.css` and `data-app="<id>"` on `<main>`. Fonts are self-hosted (no external origin).
  `/en/` pages use the `Pretendard Latin` family (two subsets, about 62 KB); any other glyph there falls back to the system
  font, as do `.sym`, code and the breadcrumb separator.
