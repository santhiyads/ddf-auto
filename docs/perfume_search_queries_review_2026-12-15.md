# Perfume search queries: good or bad? (review 2026-12-15)

No code was changed.

**Evidence:**
- 5 perfume runs:
  - 2026-12-07: 28 products;
  - 2026-12-11: 21 products;
  - 2026-12-14 00:31: 15 products;
  - 2026-12-14 10:59: 13 products;
  - 2026-12-14 14:54: 15 products.
- The kept information pages of 62 perfumes (archived `product_info`).
- Today's search plan for the 888 perfumes of `input\Perfume.xlsx`, computed offline, no search.

## How the searches work today
Example (Valentino Private Talk):
1. `3614274198638` (barcode)
2. `VALENTINO LE990100 official site`
3. `VALENTINO AOD PRIVATE TALK eau de parfum "LE990100" 100ml`
4. `VALENTINO AOD PRIVATE TALK eau de parfum LE990100 perfume bottle`
5. `VALENTINO LE990100`

Plans have 3–7 searches: 484 have 5, and 247 have 6.

## What is GOOD
| Rule | Evidence |
|---|---|
| **Barcode first** | On Ecosia the barcode search gives 8–10 links and is almost never empty (0–4%). It is the biggest single source of proven pages. |
| **Name search** (brand + line + type) | 6.6–9.5 links per search; 0–20% empty. |
| **Shorthand written out** | `EDP` → eau de parfum, `EDT` → eau de toilette (the "Fragrance products" block in `CATEGORY_SEARCH_RULES.py`). |

## What is BAD
| # | Problem | Evidence | Effect |
|---|---|---|---|
| 1 | **The "model code" of a perfume is usually DDF's or the supplier's stock number, not a code shops print** (`LE990100`, `26965612`, `EXT0060`, `KY00082`, `PATU003`) | 655 of 888 perfumes have such a code. Only **2 of 22** perfumes with kept pages show their code on any page (Coach `CC019A01`, VS `25160402`). | 3 of the 5 searches are built on the code. |
| 2 | **Brand-site search with the code or full name finds nothing** | Ecosia `site:` searches were empty 56%, 96%, 46%, 17% and 50% of the time in the 5 runs (e.g. `26965612 site:victoriassecret.in`). | A wasted search, and the brand page (the best source for Gender and Family) is missed. |
| 3 | **The exact search with the code in quotes** | 0–1.8 links on average; in one run 100% empty. | A wasted search. |
| 4 | **Too many searches** | 5–6 per product on average in the newer runs; 10–64 robot-check lines per run. | Slow, and robot checks block the engine. |
| 5 | **Google tries the barcode** | Google barcode searches gave 0.0–1.3 links. | Google's few searches are wasted. |
| 6 | **Shop shorthand no shop writes** | `AOD`, `SP25`, `TRVL`, `NAT SP`, `W/POUCH`, `PERF COL M`, `X 100 ML`; 346 of 888 plans have a search longer than 9 words. | Fewer pages found. |
| 7 | **Brand cut short** | `ROYAL MIRAGE …` → brand `ROYAL`. | The brand-site search looks for the wrong brand. |

## Recommendation (each step after the user's OK)
A short perfume plan, **at most 4 searches**, built on the **name**, not the code:
1. barcode (Ecosia only; Google starts at search 2, as for watches);
2. brand site by name: `<line name> site:<brand site>` with no size and no code (e.g. `LOVE SPELL site:victoriassecret.com`), else `<BRAND> <line> official site`;
3. the main name search: `<BRAND> <line> <type> <size>` (`VALENTINO PRIVATE TALK eau de parfum 100ml`);
4. `<BRAND> <code>` only when a code exists (it found the Coach page); else `<BRAND> <line> perfume` without size.

Then:
- Season codes (`SP25`, `FW24`) are left out of searches.
- Shorthand only where it is certain: `TRVL` → travel, `SP` (alone) → spray. Unknown words like `AOD` go to the manual team.
- The identity code (`model_codes`) stays as it is: a page showing the code still proves the product.
- **Check:** after the 92-template run, run `input\perfume_test_15_new.xlsx` again and compare proven pages, pages per product, robot checks and searches per product with run 2026-12-14 14:54.

## Questions for the manual team
1. What do **AOD** (`VALENTINO AOD PRIVATE TALK EDP`), **SP25** (`VS SP25 8.4OZ LOVE SPELL MIST`) and **NAT SP** (`LE LABO … NAT SP 100ML`) mean?
2. Is the brand of `ROYAL MIRAGE EDT ORIGINAL NO1` **Royal Mirage**?
3. The numbers at the end (`LE990100`, `26965612`, `KY00082`): are these supplier stock numbers (never on shop pages)?

## Status (2026-12-15, v0.77)
Done:
- **Short perfume plan** (`query_list.perfume_queries`): barcode → `<name> site:<brand site>` (else `<BRAND> <name> official site`) → `<BRAND> <name> <type> <size>` → `<BRAND> <code>` (else `<BRAND> <name> perfume`).
- **Settings for both plans:** `config.SHORT_SEARCH_PLANS` (watch + perfume), `SHORT_SEARCH_MAX` = 4. Google skips the barcode search for both.
- **Left out:** season codes (`SP25`) and size leftovers (`/2.5LG`). Kept: `intense`, `elixir`, `absolu` and `parfum`, which name another perfume.
- **Written out:** `TRVL` → travel and `SP` → spray (`data/CATEGORY_SEARCH_RULES.py`, Fragrance products).

Result on the 888 perfumes: 886 plans have 4 searches and 2 have 3; no quotes.

Open:
- the 3 manual-team questions above;
- the test with `perfume_test_15_new.xlsx` after the 92-template run.
