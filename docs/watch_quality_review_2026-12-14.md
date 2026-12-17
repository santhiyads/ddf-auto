# Watch quality: why it is low and how to raise it (2026-12-14)

Review only. No watch code was changed (user: "don't touch watch, find the solution and tell").

Data used:
- the 219-watch run of 10 Dec (`_archive/output_20261210_142150`), the biggest recent run;
- the 46-watch run of 13 Dec (`_archive/output_20261213_225843`, all Westar);
- the client's delivered file (`Watches_Delivered_to_client.xlsx`, 58 watches), compared with our 8 Dec run of 30 of those watches;
- the prompt replay of the 10 Dec delivered-watch logs (`tools/prompt_quality.py --replay`).

## 1. What the numbers say

| Run | Watches | Compulsory filled | Values from pages | Note |
|---|---|---|---|---|
| 10 Dec | 219 | 83% | 616 page + 548 model + 28 online | Half the watches had **no page at all** |
| 13 Dec (Westar) | 46 | 69% | **0** | 33 of 46 searches hit a robot check; under today's rule all are NOT FOUND |

Weak columns in the 10 Dec run, against the client's fill rate:

| Column | Ours | Client (58) | Note |
|---|---|---|---|
| Dial Finish | 13% | 100% (45× "Sunray Dial") | Only brand / detail pages state it |
| Watch Case (shape) | 46% | 100% (mostly Round) | Same |
| Dial Function | 41% (90/219) | 100% (54× Analog) | |
| Country of origin | 66% | 100% | Empty for every Continental (44), Sekonda (18) and Tsar (12) |
| Product Marketing | 83% | 100% | Client copies the brand's collection text |

The replay of the model answers (77 product logs): 111 of 445 answers used (25%), 42 refused, 292 empty. **Most fields are empty because the model had no line about them, not because the checks refused them.**

## 2. Why: four root causes (biggest first)

### A. The template gets too few pages: 109 of 219 watches had 0 information pages

| Brand | Watches | 0 pages | Blocked by robot check | Avg compulsory filled |
|---|---|---|---|---|
| Tsar | 47 | 46 | 35 | 3.8 of 20 |
| Casio | 26 | 20 | 10 | 9.3 |
| Sekonda | 20 | 17 | 6 | 14.0 |
| Longines | 43 | 8 | 5 | 15.4 |
| Rado / Chopard / Omega / Continental | 123 | 10 | 6 | 15–17 |

- **67 watches:** the search was blocked (Ecosia / Google robot check). We never solve CAPTCHAs, so nothing was read.
- **42 watches** were not blocked and still got 0 pages. Example: Casio MTD-145D-1AVDF.
  - The photo search found a **verified** page (store.shopping.yahoo.co.jp, product card with our barcode) and **stopped** ("VERIFIED after query 1 - skipping 5 remaining searches").
  - The template only gets the pages the photo search opened. That one page is Japanese, and `ENGLISH_PAGES_ONLY` skips it (the exception `FOREIGN_PAGES_WITH_BARCODE` is only for perfume / make-up). Result: "info pages: 0 kept of 2 tried".
  - The same happens with other foreign shops and with brand sites that refuse the plain download (403).

### B. The search engines block us
- Ecosia and Google in a visible Chrome trip robot checks after a few dozen searches (18× "ecosia search blocked" in one day). The Westar run lost 33 of 46.
- When the PC sleeps or Chrome restarts, undetected Chrome can fall back to plain Selenium (14 Dec), which gets blocked sooner.

### C. Brand facts that are fixed per brand are missing
- **Country:** Continental, Sekonda and Tsar are not in `BRAND_COUNTRY` / `data/brand_headquarters.json`. That is 74 empty country cells in one run, though the rule (brand headquarters) is already approved.
- Research (needs your check before use):
  - **Sekonda:** owner Time Products, Wigston, Leicester, **United Kingdom**. Several sources and sekonda.com aftercare agree.
  - **Continental:** founded 1924 in La Chaux-de-Fonds, **Switzerland** (Swiss Made). No current headquarters address found.
  - **Tsar Bomba:** **Hong Kong**, but from one promotional article only. Not proven.

### D. Value style differs from the client's
From the 30 delivered watches of the 8 Dec run. Some of these are fixed since, e.g. water resistance in metres (v0.7).

| Column | Client | Ours |
|---|---|---|
| Movement | "Quartz Three-Hand", "Quartz Two-Hand", "Ana-Digi Animation" | "Quartz" |
| Case / Strap colour | "Yellow Gold", "Yellow Gold/Silver" | "Gold" (now mostly fixed: 219-run has Yellow Gold / Silver/Rose Gold) |
| Dial Finish | "Sunray Dial" | "Sunray" (fixed since, now "Sunray Dial") |

- Movement is the largest remaining style gap: the client adds the hand layout.

## 3. Solutions, ranked by gain for the effort

1. **Keep searching for information after the photo is verified** (biggest gain, no new service).
   - Today the photo search stops at the first verified page, and the template lives on what it opened.
   - Proposal: after the photo, the information step makes its own short search. The brand-site query first (`<model code> site:<brand site>`), then one shop query, until `INFO_PAGES_MIN` (3) pages are kept. This is the same engines and rules as now, so it costs a few more searches per watch.
   - For brand sites that refuse plain download, the existing "open in Chrome" fallback (`BRAND_PAGE_IN_BROWSER`).
2. **Keep foreign pages that show our barcode for watches too** (as perfume, v0.61). Translate their spec lines with Groq (`translate_sources` already exists).
   - Casio's yahoo.co.jp page has the full spec table.
   - Expected: most of the 42 "not blocked, 0 pages" watches get one strong page.
3. **A search API without robot checks, for template pages only** (photos stay on the browser).
   - Google's Custom Search JSON API is closed to new customers. Existing users have until 1 Jan 2027.
   - Brave Search API now gives about $5 of monthly credit, around 1,000 searches. A card is required.
   - Serper (2,500 free searches, one-time) and Tavily (~1,000 free a month) are free routes.
   - For a 200-watch run with ~3 information searches per watch, ~600 searches: within Brave's monthly credit.
   - This removes most of cause B for the template side. A key in `.env` and a new engine in `search_engines/`. It needs your decision, because it is a new external service, possibly paid.
4. **Brand headquarters for Continental, Sekonda, Tsar:** add with evidence to `data/brand_headquarters.json`. +74 country cells per 219 watches. Sekonda (UK) and Continental (Switzerland) are well supported. Tsar Bomba (Hong Kong) needs a better source, or leave it empty.
5. **Brand-site product pages straight from the model code** (no search engine).
   - Casio, Longines, Tissot, Rado and Omega have product URLs or site search built from the reference, and the pipeline already reads brand sitemaps.
   - One direct fetch per watch gives the brand page that holds Dial Finish, case shape, function and marketing text: the columns where we are weakest.
6. **Movement in the client's style:**
   - "Three-Hand" / "Two-Hand" / "Chronograph" when a page states the hands or the function.
   - A written rule (e.g. Quartz + "3 hands" on the page → "Quartz Three-Hand") would need your approval in `watch_rules.py`.
7. **Runs that don't get blocked or interrupted:** keep the PC awake during a run, and retry undetected Chrome once before plain Selenium (proposed earlier, not done).

## 4. What we should NOT do
- **No defaults by guessing:**
  - Dial Finish "Sunray Dial" for every watch (the client's most common value);
  - Watch Case "Round";
  - Dial Function "Analog".

  These would raise the fill rate but break the "nothing by guessing" rule. Each would need your explicit approval as a written rule.
- Do not solve or click robot checks.

## 5. Suggested order
1 + 2 (more and foreign information pages) → 4 (headquarters) → 7 (no blocked/sleeping runs) → 5 (brand pages direct) → 3 (search API, your decision) → 6 (movement style, your rule).

**How to measure:** re-run the 58 delivered watches (`RUN_DELIVERED_TEST.bat`) and compare per column with `Watches_Delivered_to_client.xlsx`. Today's baseline is 485 agree / 154 differ / 51 empty of 690 client cells (8 Dec code).
