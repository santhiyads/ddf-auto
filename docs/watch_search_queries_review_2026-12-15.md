# Watch search queries: good or bad? (review 2026-12-15)

No code was changed. The evidence comes from the real watch runs, plus the search plan today's code makes (computed offline, no search).

**Sources:**
- Run 2026-12-10 04:14: 281 client watches (`DDF_Watch_Input_09-12-2026.xlsx`), 301 product starts with retries.
- Run 2026-12-10 15:44: the delivered-watch test (`input2.xlsx`), 84 products.
- Run 2026-12-11 17:22: 126 watches. Almost all were blocked by robot checks, so they count only for the robot-check numbers.
- Today's plan for the 58 delivered watches and the 281 client watches.

## How the searches work today
Per product the searches run one by one, and the search stops at the first proven page. Ecosia runs at most 6 searches; Google runs only when Ecosia's answer is not good enough.

Example (Fossil ES5493):
1. `4064092408423` (barcode)
2. `ES5493 site:fossil.com` (brand site)
3. `FOSSIL Everett Green Dial 27mm "ES5493" Gold` (exact, code in quotes)
4. `FOSSIL Everett Green Dial 27mm Gold YELLOW ES5493`
5. `FOSSIL Everett Green Dial 27mm ES5493 GOLD YELLOW watch`
6. `FOSSIL ES5493` (brand + code)

## What is GOOD
| Rule | Evidence |
|---|---|
| **Barcode first** | 133 of the 187 VERIFIED watches (71%) were found by the barcode search on Ecosia. |
| **Model code on the brand site** (`ES5490 site:fossil.com`) | 6–7 links per search on Ecosia, only 11–13% empty. |
| **Stop at the first proven page** | Most watches needed 1–2 searches (run 12-10: 3.3 searches per product on average). |
| **Model code found** | 276 of 281 client watches and 58 of 58 delivered watches have a model code. |

## What is BAD
| # | Problem | Evidence | Effect |
|---|---|---|---|
| 1 | **The best simple search, brand + code (`FOSSIL ES5493`), comes LAST** | Position 5–7 in every plan; Ecosia stops after 6, so in 7-search plans (17 of 58 delivered, 57 of 281 client) it never runs. | The strongest search after the barcode is used least. |
| 2 | **Near-duplicate searches** | Searches 3, 4 and 5 hold the same words in another order, e.g. `Gold YELLOW` / `GOLD YELLOW watch`. Plans have 5–7 searches. | Each extra search costs time and risks a robot check: 117, 166 and 442 robot lines in the three runs. |
| 3 | **The exact search with the code in quotes and many words often finds nothing** | Ecosia gave 0 links for 41% (run 12-10) and 33% (delivered test). | A wasted search. |
| 4 | **Shop shorthand left in the search** | `REDDLTHRSTRP`, `LTHRSTRP`, `GPBRC`, `RUBBSTRP`, `SILCSTRP`, `SLEKDL/DIA SS/CERBRC`; 145 of 281 client plans have a search longer than 9 words. | No shop writes these words, so the search finds fewer pages. |
| 5 | **Wrong model code for codes joined with '+'** | `TSAR BOMBA … TB82181+7CF-01` → code `7CF-01` (first) and `TB82181`; the search uses `7CF-01` only. | Tsar Bomba searches look for a code fragment. |
| 6 | **A plain-number code is not seen** | `SEKONDA LQ GIFT SET … 49004` → no code → the brand-site search becomes `women GIFT SET WITH BRC site:sekonda.com`. | The brand-site search for these Sekonda products is useless. |
| 7 | **No brand site known** | 106 of 281 client watches have no `site:` search: Tsar Bomba (47), Continental (46), Baume & Mercier (13). The plan writes `TSAR 7CF-01 official site` instead. | The brand page, the best source for templates, is missed. |
| 8 | **Google gets the barcode search too** | Google barcode searches gave 0.3–1.2 links on average. | Google is the engine that blocks most; its few searches are spent on a search that rarely works there. |
| 9 | **Gender words added** (`men`, `women` from MA / LQ) | e.g. `LONGINES women MASTER mother of pearl …`. | Shop titles rarely contain them; more noise, though not harmful on their own. |

Template side: in run 12-10, 35 of 301 watches kept 0 information pages, and in the delivered test 49 of 84 did (mostly blocked runs). The page finder added on 2026-12-14 now fills up when a product has fewer than 3 pages.

## Recommendation (after the current run; each with the user's OK)
One plan for watches, **at most 4 searches**, in this order:
1. barcode (Ecosia only; Google starts at search 2);
2. `<code> site:<brand site>`;
3. `<BRAND> <code>`;
4. one name search with the shorthand **expanded** (`BLKDL` → black dial, `LTHRSTRP` → leather strap) or removed, with no quotes and no repeated words.

Then:
- **Model code:** keep `TB82181+7CF-01` as one code (and search `TB82181`); accept a plain number at the end as the code when the brand is known (Sekonda `49004`).
- **Brand sites:** add the official sites of Tsar Bomba, Continental and Baume & Mercier to `data/Official_Brand_Worldwide_Websites.xlsx`. The manual team confirms the right addresses.
- **Check:** run the 58 delivered watches again; compare VERIFIED count, information pages per product, robot checks and searches per product with run 12-10.

## Questions for the manual team
1. What are the official websites of **Tsar Bomba**, **Continental** (watches) and **Baume & Mercier**?
2. In `TB82181+7CF-01`, what is the real model number: the whole text, `TB82181`, or `7CF-01`?
3. Is **49004** in `SEKONDA LQ GIFT SET WITH BRC BLKDL 28MM SSL BRC 49004` the model number of the set?

## Status (2026-12-15, v0.76)
Done:
- **Short plan for "Traditional watches":** barcode → `<code> site:<brand site>` → `<BRAND> <code>` → one name search. That is 4 searches, with no quotes, no gender words, and the shorthand written out (`LTHRSTRP` → leather strap) or left out (`REDDLTHRSTRP`). Code: `query_list.watch_queries`; settings: `config.WATCH_SEARCH_PLAN_CATEGORIES`, `WATCH_SEARCH_MAX`.
- **Google skips the barcode search** for these products, unless Ecosia is down (`App.google_queries`).
- **Search code:** `TB82181+7CF-01` → `TB82181`; Sekonda `… 49004` → `49004` (`watch_search_code`; the identity code `model_codes` is unchanged).
- **Brand site names with `&`** also match the `et` spelling (`baume-et-mercier.com`).

Result on the 281 client watches: every plan has 4 searches; 175 have a `site:` search; no quotes.

Open:
- the 3 manual-team questions above;
- adding the Tsar Bomba / Continental sites once the team confirms them;
- the test on the 58 delivered watches (after the 92-template run ends).
