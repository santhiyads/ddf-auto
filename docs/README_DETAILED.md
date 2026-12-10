# Product Image Finder

A resumable batch pipeline for Windows (Python 3.11). It reads a product list from Excel and finds **one verified, high-quality product image per barcode**, plus the other photos of the same product (front, back, side and so on). It writes an Excel report that explains every decision.

- **Input:** `input\ddf_input.xlsx` (about 6,200 rows), with columns `INPUT DATE`, `ITEM`, `BARCODE`, `ITEM_DESC` and the optional `Template` (the DDF template label). The older `input\products.xlsx` (no `Template`) still works with `--input`.
- **Output:** `output\product_image_results.xlsx` (sheets **Results** and **Links**) and the images in `output\images\<PRODUCT ID>\…_1.png`, `_2`, and so on (no product id: the barcode / GTIN).
- **How it works, briefly:** brand website first (sitemap lookup), then Ecosia and Google in a *visible* Chrome. Product pages are downloaded over plain HTTP, and images are checked by rules plus a *local* vision model (Ollama). No paid API is used and nothing leaves the machine except normal web requests.

---

## Contents

1. [Quick start](#1-quick-start)
2. [Commands](#2-commands)
3. [Project structure](#3-project-structure)
4. [Workflow diagrams](#4-workflow-diagrams)
5. [Every source file explained](#5-every-source-file-explained)
6. [Methods and techniques used](#6-methods-and-techniques-used)
7. [Configuration reference (`config.py`)](#7-configuration-reference-configpy)
8. [Output: Excel report, images, statuses](#8-output-excel-report-images-statuses)
9. [Cache, resume and state](#9-cache-resume-and-state)
10. [Testing](#10-testing)
11. [Design rules and limits](#11-design-rules-and-limits)
12. [Troubleshooting](#12-troubleshooting)
13. [Extending the project](#13-extending-the-project)

---

## 1. Quick start

```bat
cd D:\Product_Image_Project
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

:: local vision model (install Ollama first: https://ollama.com)
ollama pull qwen2.5vl:3b

:: try 3 products end to end
python src\main.py --limit 3
```

Requirements:

| Need | Where it is set |
|---|---|
| Python 3.11 + packages (`pandas`, `openpyxl`, `selenium`, `requests`, `beautifulsoup4`, `Pillow`) | `requirements.txt` |
| Google Chrome (visible, not headless) | `config.CHROME_BINARY_PATH` |
| ChromeDriver matching the installed Chrome version | `config.CHROMEDRIVER_PATH` (`None` = Selenium Manager picks one) |
| Ollama running on `localhost:11434` with the model pulled | `config.OLLAMA_URL`, `config.OLLAMA_MODEL` |

> Close every other Chrome window that uses `cache\chrome_profile` before you run. The pipeline uses that dedicated, persistent profile.

---

## 2. Commands

Run all commands from the project root with the venv active.

| Command | What it does |
|---|---|
| `python src\main.py` | Full run in file order. Resumable and safe to stop with Ctrl+C: products already tried are skipped, failed (`SEARCH_FAILED`/`ERROR`) and new ones are processed. |
| `python src\main.py --redo-unverified` | One-time pass: every product that is not VERIFIED runs again in full. Restarting the same command resumes the pass (start time kept in `cache\redo_unverified_pass.json`; delete it to begin a new pass). |
| `python src\main.py --limit 3` | Full pipeline on the next 3 unfinished products. |
| `python src\main.py --item 7612586366222` | One product, by BARCODE or ITEM. |
| `python src\main.py --item 7612586366222 --redo` | Same, but ignores the saved state and processes it again. |
| `python src\main.py --search-only --limit 1` | Searches only (no images, no LLM). Inspect the log and the cache. |
| `python src\main.py --brand-sites-only` | Only brands in `BRAND_SITEMAPS`, only via their own websites. No Chrome and no search engine. Products not found there stay open for a normal run. |
| `python tools\archive_run_data.py [--yes]` | Fresh report: moves `output\` to `_archive\output_<date_time>\`, copies `cache.sqlite` there, then clears only the per-product results (`products`, `product_info`, `image_hashes`, `image_hash_users`). Searches, pages, model answers, examples and site memory stay. Needed because the report is built from `cache.sqlite`, not from `output\`. |
| `python tools\clear_product_cache.py <BARCODE> [--pages] --yes` | Clear the cache of only these products (saved searches for both engines, result record, URL/vision answers; `--pages` also the pages it opened), so the next run searches them fresh. Without `--yes` it only shows what would be deleted. |
| `python src\main.py --report-only` | Rebuilds the Excel report from the cache. Searches and downloads nothing. |
| `python src\main.py --input other.xlsx` | Uses a different input workbook. |
| `python tools\diag_ecosia.py` | Ecosia page diagnosis (screenshots, HTML, JSON in `output\logs\diag\`). Changes nothing in the pipeline. |
| `python tests\tests_smoke_offline.py` | Offline end-to-end smoke test. |
| `python src\ddf_product_category_mapper.py [--use-llm]` | Categories of every input product → `output\ddf_input_categorized.xlsx` (a sheet per category). |

---

## 3. Project structure

```
Product_Image_Project/
├── config.py                  # ALL settings (paths, delays, thresholds, model, trusted domains)
├── requirements.txt
├── CLAUDE.md                  # notes for the AI coding assistant
├── README.md                  # this file
│
├── src/
│   ├── main.py                # entry point: python src\main.py ... (starts image_search/run.py)
│   ├── fill_templates.py      # entry point: template filling only
│   ├── collect_info.py        # entry point: information pages per product (plain HTTP)
│   ├── run_sample.py          # entry point: search + fill a sample; frontend_app.py = Streamlit app
│   ├── ddf_product_category_mapper.py  # stand-alone: input -> output/ddf_input_categorized.xlsx
│   ├── temporary_rules.py     # hard-coded product rules and word lists (temporary, kept together)
│   ├── fuzzy.py               # fuzzy name matching (standard library only)
│   ├── search_queries/        # ITEM_DESC -> searches (its __init__.py shows the flow)
│   │   ├── item_description.py   # brand, model codes, size, variant, clean description
│   │   ├── item_shorthand.py     # rule category (watch, wine ...) + shop shorthand
│   │   ├── barcode_numbers.py    # barcode forms (EAN-13 / UPC-A), the search barcode
│   │   ├── brand_websites.py     # official brand sites, trusted shops
│   │   ├── ddf_classify.py       # DDF category + template: label -> description rules -> Ollama
│   │   ├── category_search.py    # category queries + section-7 exclusions
│   │   └── query_list.py         # the final query list
│   ├── search_engines/        # one shared visible Chrome; never headless, robot checks never solved
│   │   ├── browser_session.py    # Chrome session (persistent profile, consent click, en-IN)
│   │   ├── search_base.py        # BaseSearch: human-like search flow, CAPTCHA detection, cooldown
│   │   ├── ecosia_search.py      # Ecosia: clear cookies + human typing (URL fallback) + saved HTML + parser
│   │   └── google_search.py      # Google: settings only (uses the BaseSearch flow)
│   ├── image_search/          # the image run (its __init__.py lists the modules in run order)
│   │   ├── run.py                # command line, run lock, row selection, passes, report + templates
│   │   ├── product_search.py     # App: engines, pacing, process_product, rescue
│   │   ├── page_scan.py          # PageScan.scan_pages: open pages, prove the product, pick + save photos
│   │   ├── results.py            # statuses, settle_result, skip_product, timing log
│   │   ├── rank_links.py         # score, rank, dedupe search results; "is it enough?"
│   │   ├── url_validator.py      # Ollama text check of the top result URLs before opening them
│   │   ├── page_images.py        # fetch product page, page evidence, image candidates, gallery
│   │   ├── page_reader.py        # text-LLM page reader (picks the product's photos)
│   │   ├── verify_image.py       # rules + vision model -> VERIFIED / LIKELY / REVIEW
│   │   ├── ollama.py             # thin Ollama client (vision + text), image downscale for model
│   │   ├── download_image.py     # download + validate images, CDN upsizing, save final files
│   │   └── brand_sites.py        # brand-website lookup through product sitemaps (no search engine)
│   ├── template_filling/      # DDF template filling (its __init__.py shows the flow)
│   └── storage/
│       ├── cache.py              # SQLite cache + resume state + page HTML cache
│       ├── read_input.py         # read input Excel as text, build _KEY / _VALID / _DUP
│       ├── report.py             # build output Excel (Results + Links sheets) from the cache
│       └── http_health.py        # counts 401/403/429 per host -> "rest this site"
│
├── tools/                     # diag_ecosia, clear_product_cache, pilot_report, audit_galleries, learn_examples
├── tests/
│   └── tests_smoke_offline.py # offline end-to-end test (fakes web + Ollama)
│
├── data/
│   ├── search_quries.py       # DDF_SEARCH_CATEGORIES: the 37 categories and their DDF templates
│   ├── CATEGORY_SEARCH_QUERY_PROMPTS.py  # the search prompt of every category
│   ├── CATEGORY_SEARCH_RULES.py          # the rule-based search of every category (from the prompts)
│   └── DDF_Templates/, DDF_Template_Names.txt
├── input/ddf_input.xlsx       # your product list
├── output/                    # product_image_results.xlsx
├── images/                    # images/<BARCODE>/<BARCODE>_NN.ext ; images/review/<BARCODE>/
├── cache/                     # cache.sqlite, chrome_profile, product_pages, ecosia_html, sitemaps
├── logs/                      # run_YYYYMMDD.log, runs/run_YYYYMMDD_HHMMSS.log, timing.csv, blocked_*.html, empty_*.html, diag/
└── _archive/<date>/           # old data moved out (cache, images, logs, output of earlier runs); not used by the program
```

---

## 4. Workflow diagrams

> The diagrams use Mermaid. They render on GitHub, GitLab and in VS Code (with a Mermaid preview extension).

### 4.1 Whole run

```mermaid
flowchart TD
    A[Start: python src\main.py] --> B[read_input.read_products<br/>all cells as text, _KEY = BARCODE]
    B --> C{--report-only?}
    C -- yes --> R[report.write_report] --> Z[End]
    C -- no --> D[App: start Chrome + check Ollama + open SQLite cache]
    D --> E[Mark invalid rows SKIPPED_MISSING_DATA]
    E --> F[Pass 0: list products NOT in COMPLETE state]
    F --> G[For each product: process_product]
    G --> H[Save record to SQLite products table]
    H --> I{every REPORT_EVERY products}
    I -- yes --> R2[write Excel report] --> G
    I -- no --> G
    G -->|all done| J{RETRY_PASSES left and<br/>SEARCH_FAILED / ERROR products?}
    J -- yes --> F
    J -- no --> R
    G -.->|Ctrl+C / StopRun| R
```

### 4.2 One product (`App.process_product`)

```mermaid
flowchart TD
    P[Product: BARCODE + ITEM_DESC] --> BS{Brand in<br/>BRAND_SITEMAPS?}
    BS -- yes --> L[brand_sites.lookup<br/>sitemap index by model code]
    L --> LH{hit?}
    LH -- yes --> SP1[scan_pages on brand page<br/>no URL check, trusted]
    SP1 --> OK1{DONE?}
    OK1 -- yes --> OUT[Return record]
    OK1 -- no --> SE
    LH -- no --> SE
    BS -- no --> SE
    SE[1 barcode<br/>2 category_search.category_queries<br/>3 build_queries not yet planned<br/>CATEGORY_QUERIES_MODE = primary] --> EC[Ecosia: get_ranked<br/>queries in order until is_sufficient]
    EC --> SP2[url_validator.check + scan_pages<br/>full Ecosia answer, image saved]
    SP2 --> GOOD{status in<br/>GOOD_ENOUGH_STATUSES?<br/>default: VERIFIED}
    GOOD -- yes --> OUT
    GOOD -- no --> LQ[only with CATEGORY_QUERIES_MODE = fallback:<br/>category_search.category_queries]
    LQ --> SPL[Ecosia: new pages only<br/>scan_pages must_beat]
    SPL --> GOOD2{good enough now?}
    GOOD2 -- yes --> OUT
    GOOD2 -- no --> GO[Google: get_ranked<br/>first GOOGLE_MAX_QUERIES queries]
    GO --> NEW[only pages Ecosia did not give]
    NEW --> SP3[scan_pages must_beat = Ecosia's image]
    SP3 --> BET{better image?}
    BET -- yes --> OUT2[Google image replaces Ecosia's]
    BET -- no --> OUT3[keep Ecosia's image<br/>or NO_MATCH / SEARCH_FAILED / NO_SEARCH_RESULTS]
```

Google is never used while Ecosia's final answer is good. It is used only when that answer is not VERIFIED (or Ecosia found nothing or was resting), and its image is kept only if it is better than Ecosia's.

### 4.3 Page scan, image choice and saving (`App.scan_pages`)

```mermaid
flowchart TD
    S[Ranked pages, top MAX_PAGES_PER_PRODUCT] --> FP[fetch_page<br/>HTTP, disk-cached]
    FP --> EV[page_evidence<br/>barcode? model code? brand? name overlap]
    EV --> CA[extract_candidates<br/>JSON-LD, og:image, zoom, srcset, img]
    CA --> DL[download_best<br/>validate + CDN upsize if &lt; 800px]
    DL --> RV{rule_verify:<br/>code on page AND<br/>code in image file name?}
    RV -- yes --> VER[VERIFIED, no vision call]
    RV -- no --> VV[verify: text score 50% + vision 50%]
    VER --> BEST[keep best by<br/>status, high-res, score, area]
    VV --> BEST
    BEST --> STOP{VERIFIED + HQ<br/>or MAX_CANDIDATES reached?}
    STOP -- no --> FP
    STOP -- yes --> W{score below REVIEW_MIN_SCORE<br/>and not VERIFIED?}
    W -- yes --> NM[NO_MATCH / SEARCH_FAILED]
    W -- no --> GA[collect_gallery<br/>other photos of same product]
    GA --> SV[save_final<br/>output\images\BARCODE\BARCODE_NN.ext]
    SV --> REC[record: DONE + status + LINKS]
```

### 4.4 Verification decision (`verify_image`)

```mermaid
flowchart TD
    I[Image + page evidence] --> R1{SKIP_VISION_ON_STRONG_EVIDENCE<br/>and page has barcode/model code<br/>and image URL has identity string?}
    R1 -- yes --> V1[VERIFIED<br/>MATCH_REASON starts 'no vision:']
    R1 -- no --> T[text score:<br/>barcode 40 + model 25 + brand 15 + name 20]
    T --> VM[Ollama vision: is_product_photo,<br/>is_logo_or_promo, matches, variant, confidence]
    VM --> X{logo or not a photo?}
    X -- yes --> RR[REVIEW_REQUIRED, max 40]
    X -- no --> SC[score = 0.5 x text + 0.5 x vision]
    SC --> C1{score >= 80 AND barcode/model on page<br/>AND matches AND conf >= 75 AND variant != no}
    C1 -- yes --> V2[VERIFIED]
    C1 -- no --> C2{score >= 60 AND matches<br/>AND variant != no}
    C2 -- yes --> LM[LIKELY_MATCH]
    C2 -- no --> RR2[REVIEW_REQUIRED]
```

### 4.5 Search engine safety (robot checks)

```mermaid
stateDiagram-v2
    [*] --> Ready
    Ready --> Searching: SEARCH_DELAY pause<br/>(long break every 20 searches)
    Searching --> Ready: results (cached in SQLite)
    Searching --> Resting: CAPTCHA / unusual traffic<br/>(page saved to output\logs\blocked_*.html)
    Resting --> Ready: cooldown over<br/>30 min, doubles per repeat, max 4 h
    Ready --> BothResting: Ecosia AND Google resting
    BothResting --> Ready: UNATTENDED = True<br/>sleep, then retry same product
    BothResting --> [*]: UNATTENDED = False<br/>StopRun (rerun later)
```

---

## 5. Every source file explained

### `config.py` (project root)
The single place for every setting: paths, Chrome and driver paths, delays, retry counts, search sufficiency thresholds, trusted domains per brand, brand sitemaps, image size limits, Ollama model and verification thresholds. **Change behaviour here, not in code.** See [section 7](#7-configuration-reference-configpy).

### `src/main.py` + `src/image_search/` (run, product_search, page_scan, results): entry point and orchestrator
- Adds the project root and `src\` to `sys.path`, so modules import each other flat (`import config`, `from storage.cache import Cache`). The run itself is `image_search/run.py` (`main()`, logging, run lock, row selection), `image_search/product_search.py` (`class App`), `image_search/page_scan.py` (`PageScan.scan_pages` and its steps) and `image_search/results.py` (statuses).
- `setup_logging()` logs to the console, to the daily `output\logs\run_YYYYMMDD.log`, and to one complete file per run, `output\logs\runs\run_YYYYMMDD_HHMMSS.log` (everything the terminal shows, plus crashes via `sys.excepthook`). `log_timing()` appends a row per step to `output\logs\timing.csv`.
- **`class App`**
  - `__init__`: creates the `Cache`, the shared `BrowserSession` with `EcosiaSearch` and `GoogleSearch` (skipped in `--brand-sites-only`), the `OllamaVerifier`, the `UrlValidator` and `BrandSites`.
  - `search(engine, query, item)`: cache first. If the engine is resting it returns `blocked`. Otherwise it paces, searches and caches only non-empty results. It returns `(results, state)` with state `cache` / `ok` / `empty` / `blocked` / `error`.
  - `pace()`: random `SEARCH_DELAY` before each live search, plus a long break every `LONG_BREAK_EVERY` searches.
  - `engines_all_resting()`, `wait_for_engine()`: sleep until the first engine's cooldown ends (unattended mode).
  - `get_ranked(p, engine, queries, max_queries)`: runs one engine's queries in order until `is_sufficient`.
  - Engine order in `process_product`: a full Ecosia pass (pages, images, verification) first. Google (`GOOGLE_MAX_QUERIES` queries) runs only when Ecosia's answer is not in `GOOD_ENOUGH_STATUSES`. Google's new pages are scanned with `scan_pages(must_beat=...)`, so its image replaces Ecosia's only if it is better (`rec_rank`). `--search-only` uses Ecosia only.
  - `process_product(p, brand_only)`: brand website first, then search engines (diagram 4.2).
  - `scan_pages(...)`: opens pages, extracts and downloads candidates, verifies them, keeps the best, collects the gallery and saves (diagram 4.3). It also builds the **Links** list (every URL with its outcome).
  - `collect_gallery(...)`: other product photos from the winning page, deduped by hash and by `image_base`. Optionally it keeps only one colour (`same_prefix`).
  - `product_page_of_listing(...)`: when the winner is a listing page (`is_listing`, `GALLERY_FOLLOW_LISTING`), opens the product's own page on that site (`page_images.product_link_on_listing`: same host, our barcode / model code in the link path, no other family code, exactly one such page) and takes the gallery from it, only if that page shows our barcode / model code and no other variant, size, vintage or barcode. `SOURCE_PAGE` becomes that page when the main photo is on it. The Links sheet shows it as `opened: product page of the listing winner`.
  - `regex_image_urls` also finds scheme-less script URLs (`//host/files/x_2.jpg`, `\/\/host\/...`), which JS galleries / sliders use for their later photos. They pass the same gallery filters.
- `select_rows()` filters valid, non-duplicate rows (plus `--brand-sites-only` and `--item`).
- `main()`: argument parsing, the pass loop (`1 + RETRY_PASSES`), per-product `try/except`, periodic report writing, and the final report in `finally`.
- `COMPLETE` = statuses that are not retried: `DONE`, `NO_SEARCH_RESULTS`, `NO_IMAGE_CANDIDATES`, `NO_MATCH`, `SKIPPED_MISSING_DATA`.

### `src/search_queries/ddf_classify.py` + `category_search.py`: DDF search category + category-prompt queries
A second category layer, kept apart from `search_queries/item_shorthand.py` (whose watch/cosmetics/game rules drive model codes, variants and sizes for verification). It decides which search prompt a product gets and the category shown in the report.
- Data files, read with `ast.literal_eval` (never executed): `data/search_quries.py` (`DDF_SEARCH_CATEGORIES`, 37 categories) and `data/CATEGORY_SEARCH_QUERY_PROMPTS.py` (a prompt per category + `Other Product Categories`).
- `classify(template, desc, llm, cache)` returns `(category, source)`; the first answer wins:
  1. the Template label is a DDF template or category name (`template`); suffixes like `Watches-31`, `Watches_4`, `Watch-nandhini` are removed;
  2. `temporary_rules.TEMPLATE_ALIASES` (`alias`);
  3. `DESCRIPTION_RULES` keyword rules (`rule`);
  4. Ollama picks an exact category name with confidence ≥ `DDF_LLM_MIN_CONF` (`llm`, cached in `llm_checks`);
  5. `Other Product Categories` (`other`).

  With `llm=None` only cached LLM answers are used.
- `annotate(df, llm, cache)` adds `DDF_TEMPLATE`, `DDF_CATEGORY` and `CATEGORY_SOURCE` to the input frame, so they appear in the report. `main` runs it without the LLM at start; `App.ddf_category` asks Ollama per product while processing.
- `template_of(label)`: the template file in `data/DDF_Templates` that the Template label names (the same label clean-up as above, plus `temporary_rules.TEMPLATE_FILE_ALIASES`), or `""`. With `ONLY_WITH_TEMPLATE` (default), `main.select_rows` runs only products that have one; the others are `NO_TEMPLATE` in the report. `--all` and `--item` run them anyway, and an input without a `Template` column is not filtered.
- Shorthand and query tidying:
  - `expand_shorthand(cat, text)` applies the category's `"abbrev"` table (whole words only, never inside a code) to the category queries and to the older `build_queries` queries;
  - `_cut` sets how much of the product line is kept (see `name_words` in the rules file);
  - `drop_redundant(queries)` removes a query with the same words as an earlier one, or a 4+-word query that adds no new word. Short brand + code queries such as `ALBA AJ6207X1` are kept, because they search differently.
- `category_queries(p, existing)`: search queries written by the program (no LLM). They follow the order every prompt in `data/CATEGORY_SEARCH_QUERY_PROMPTS.py` sets out, built from `item_description` / `item_shorthand` facts (brand, product line, model code, size, variant, trusted domain):
  1. exact product: `brand + line + "CODE" + size`;
  2. variant: `+ variant words + size + code`;
  3. official site: `CODE site:<trusted domain>`, else `... official`;
  4. product image: `+ type word + image word` (e.g. `watch dial`, `perfume bottle`);
  5. fallback: the cleaned description + type word.

  Each category's rules are a block in `data/CATEGORY_SEARCH_RULES.py` (`config.DDF_RULES_FILE`). It has the same names as the prompts and is read with `ast.literal_eval`; `rules()` refuses to start if a category has no block. Each block is written from its prompt:
  - `type`, `image`: the type and image words;
  - `attrs`: regexes for the attributes the prompt's "Primary strategy" and "Variant query" lines name (fragrance concentration, cosmetic shade or finish, watch case size, dial and strap, phone storage, laptop chip and RAM, game platform and edition, wine vintage and grape…). `attributes()` finds them in the cleaned description; the first two go into the exact query, up to four into the variant query;
  - `no_brand`, `name_words`: for book and game titles, the title is used as written and there is no brand.
  - section 7 (exclusion and mismatch) becomes `exclude`, `conflicts` and `strict`, applied to the search results by `apply_exclusions(ranked, p)` (called from `App.rank`, around `rank_results`):
    - `exclude`: regexes such as `tester`, `sample`, `refill`, `strap`, `case`; `_ALL` adds review/blog/news/video/forum for every category;
    - `conflicts`: `[if description, then result]` pairs, such as EDP product vs EDT page, or earrings vs necklace;
    - `strict`: `"year"` (wine vintage) and `"capacity"` (GB/TB).

    A result matching a rule (title + link) has its relevance multiplied by `DDF_EXCLUDE_FACTOR` (0.2), so it ranks last and doesn't count towards `is_sufficient`. A word that the product's own description contains never counts against it (a tester product may have tester pages).

  A word is never repeated in one query, sizes are not doubled, queries already planned are dropped, and at most `CATEGORY_QUERIES_MAX` are returned. With `CATEGORY_QUERIES_MODE="primary"` (the default), `App.process_product` searches the barcode, then these queries, then the `build_queries` queries not yet planned.
- `src/ddf_product_category_mapper.py` is the stand-alone Excel tool on the same logic: `python src\ddf_product_category_mapper.py [--use-llm]` → `output/ddf_input_categorized.xlsx`, a sheet per category.

### `src/storage/read_input.py`
`read_products(path)` reads every column as **text** (`dtype=str`), so leading zeros survive. It repairs barcodes Excel saved as numbers (`1234.0`, `1.23E+12`) and strips ` 00:00:00` from dates. It adds:
- `_KEY`: the BARCODE, or `ITEM_<n>` when there is no barcode.
- `_DUP`: a second or later row with the same key (reported as `DUPLICATE_BARCODE`, not processed twice).
- `_VALID`: has a key and at least a barcode or a description.

### `src/storage/report.py`
- `RESULT_COLS`: the result columns appended to each input row.
- `empty_record(status, ...)`: a blank result with a processing status.
- `write_report(df, cache)`: rebuilds the **whole** report from SQLite. It writes the **Results** sheet (one row per input row, plus `ALSO_USED_BY` for shared images) and the **Links** sheet (every collected link per product). It writes to a `.tmp.xlsx` first and then replaces the old file, so a crash never leaves a half-written report. Column widths are set automatically, BARCODE/ITEM are formatted as text, and the header row is frozen.

### `src/search_queries/` (item_description, barcode_numbers, brand_websites, query_list): product understanding
| Function | Purpose / example |
|---|---|
| `barcode_variants(b)` | All GTIN forms. An 11-digit code becomes `0` + code when the **check digit** is valid (restores the lost UPC zero). A 12-digit code also gets the 13-digit EAN form. |
| `_check_digit_ok` | GS1 mod-10 check-digit test. |
| `brand_of(desc)` | Longest known brand at the start of the description (`TRUSTED_DOMAINS` keys + `MULTIWORD_BRANDS`), else the first word. |
| `model_codes(desc)` | Real model/reference codes, filtering out sizes, units and seasons with the `_UNIT` regex. `LACOSTE M POLO L1212-00-F9F 5 FW25` → `['L1212-00-F9F']`. |
| `compact(s)` | Uppercase, separators removed: `GDG-B100-1DR` → `GDGB1001DR` (separator-insensitive matching). |
| `image_ids(barcode, desc)` | Identity strings expected in an image file name: barcode forms, compact model code, Lacoste style+colour (`L1212F9F`), Apple part stem (`MK804ZM/A` → `MK804`). |
| `url_has_id(url, ids)` | Does the compacted URL contain one of them? |
| `clean_description(desc)` | Human search text: expands retail shorthand (`ABBREV`, `COLOURS`, e.g. `BLKDL` → `black dial`, `M` → `men`) and drops sizes, seasons, pack counts and the code. |
| `trusted_domains(desc)` | Brand domains + `GLOBAL_TRUSTED`. |
| `build_queries(barcode, desc)` | Ordered, deduplicated queries (max `MAX_QUERIES_PER_PRODUCT`): **barcode** (if `BARCODE_QUERY="first"`) → `brand + code` → `clean description + code` → `code site:<trusted domain>`. |

### `src/image_search/brand_sites.py`: brand website without a search engine
- Downloads each brand's public **product sitemap** (`config.BRAND_SITEMAPS`), caches it in `cache\sitemaps\` for `SITEMAP_MAX_AGE_DAYS`, and builds an index `model key → product URL`.
- Key extractors: Lacoste `/L1212-00-F9F.html` → `L121200F9F`; Apple `/shop/product/mk804zm/a/...` → `MK804`.
- Lookup order (Lacoste): **exact** style-colour, then **colour-guess** (builds the colour URL from the style URL), then **style** page. Apple: exact 5-character part stem.
- Results are marked `engine="brandsite"`, trusted, and skip the Ollama URL check.
- Safety: `check_health()` reads `http_health`. After `BRAND_REFUSAL_LIMIT` refusals in a row it raises `BrandSiteResting` and rests that brand for `BRAND_REST_MINUTES`.
- Special match levels: `style` (only images carrying the requested colour code are used) and `exact-no-colour` (code without a colour segment, so the result is capped at `LIKELY_MATCH` and the gallery is limited to one colour).

### `src/storage/http_health.py`
A small in-memory counter of consecutive 401/403/429 responses per host (`note`, `refusals`, `reset`). `fetch_page` and `download_candidate` report into it, and `BrandSites` reads it.

### `src/search_engines/browser_session.py`
`BrowserSession` is the single shared, **visible** Chrome:
- Started through **undetected-chromedriver** when `USE_UNDETECTED_CHROME = True` (`_start_uc`). It hides Selenium's automation markers (`navigator.webdriver`, `cdc_` strings in the driver), so fewer robot checks appear. It patches a *copy* of the driver (`cache\uc_chromedriver.exe`); the original in `CHROMEDRIVER_PATH` is untouched. If it fails to start, plain Selenium is used (`_start_selenium`).
- Persistent profile (`cache\chrome_profile`), so cookies and consent survive between runs.
- `ensure()` restarts Chrome if it died. `pause()` sleeps for a random time.
- `accept_consent()` clicks an ordinary cookie button by its text (`CONSENT_BUTTON_TEXTS`). It is **never** used on challenge pages.

### `src/search_engines/search_base.py`
- `SearchBlocked` / `SearchFailed` exceptions.
- `EXTRACT_JS`: in-page JavaScript that returns every link containing a heading as `{title, url, snippet}`. It is a generic result extractor that survives markup changes.
- `BaseSearch`:
  - `blocked` property and `start_cooldown()`: rest time `COOLDOWN_MINUTES` base × 2^strikes, capped. `note_success()` lowers the strikes.
  - `check_blocked()`: looks for CAPTCHA markers in the URL and page text, saves the page to `output\logs\blocked_<engine>_*.html` and raises `SearchBlocked`.
  - Human-like flow `_attempt()`: open home, find the search box, type in random 2–4 character chunks with small pauses, press Enter, wait for the URL change, then extract.
  - `search()`: retries (`SEARCH_RETRIES`). It saves 0-result pages to `output\logs\empty_*.html` for diagnosis.

### `src/search_engines/ecosia_search.py`
- `EcosiaSearch._attempt()`:
  1. **Clears Ecosia's cookies** before every search (`ECOSIA_CLEAR_COOKIES`, as in the DNB script). Google's cookies are kept.
  2. **Types the query like a human** (`ECOSIA_HUMAN_TYPING = True`): it opens ecosia.org if needed, types into the search box (`textarea[name="q"]`) in small chunks with pauses, and presses Enter, the same as Google. If the box can't be found, it opens `ECOSIA_SEARCH_URL + query` directly.
  3. **Waits** until the page address contains this query and `ECOSIA_READY_SELECTORS` (`#search-filters`…) appear, so the previous search's page is never read by mistake.
  4. **Saves** the raw HTML to `cache\ecosia_html\`, then parses it offline.
- `parse_ecosia_html()` uses 3 levels of fallback:
  1. regex patterns (`result-info__link`, `result-link`, `result-title`, `result-description`),
  2. a BeautifulSoup `<article>` DOM walk,
  3. `EXTRACT_JS` in the live page.
- A "Just a moment…" page is **waited through passively** for `ECOSIA_CHALLENGE_GRACE_SECONDS`. If it is still there, the result is `SearchBlocked`. Nothing is clicked.

### `src/search_engines/google_search.py`
Uses the `BaseSearch` flow: human-like typing, CAPTCHA detection and cooldown.
- **Link resolving:** since November 2026, Google's result links look like `google.com/goto?url=<code>` and don't contain the shop's address. `resolve_google_link()` asks Google for each one with a small web request (no Chrome) and reads the real shop address from Google's redirect. At most 10 per results page; Google's own links (images, AI Mode) are skipped.
- **Variants:** the exact product is required, not just the product family.
  - Words such as DARK/MILK/WHITE chocolate, colours and MEN/WOMEN (`config.VARIANT_GROUPS`) must appear on the page.
  - For products without a model code, the search forces the word in quotes (`... "DARK" EDITION 220g`), and there is no plain-name search.
  - A page for another variant ("Milk Edition" when DARK is wanted) is ranked down and not opened. If it is used anyway, it can only be REVIEW_REQUIRED.
  - Pages scoring below `OPEN_MIN_RELEVANCE` (0.2) are never opened, so no time is spent downloading or checking their images.
- **Sizes:** the unit size (220 g, 50 ml) is part of the product; the pack count is only a preference.
  - Preference order: the exact multipack (15 × 220 g), then one single 220 g unit. A different size (120 g) is never accepted.
  - `item_description.size_info()` reads the size from the description; searches add it (`... DARK EDITION 220g`), and the plain name is the fallback.
  - The page title, heading and address are checked for the size:
    - right size → bonus points;
    - another size → REVIEW_REQUIRED, unless the barcode is on the page (the barcode proves the exact size).
  - The vision model and the URL check are told the required size.
- **Brand websites** (section 4.2, step 0) are currently turned off: `BRAND_SITES_ENABLED = False`.

### `src/image_search/rank_links.py`
- `normalize_url()`: lowercase host, no `www.`, no trailing `/`, tracking parameters removed (`utm_*`, `gclid`...). `merge_dedupe()` uses it.
- `_score()` gives each result a relevance from 0 to 1:

  | Signal | Points |
  |---|---|
  | Junk domain (social, wiki, search engines) | result = 0 |
  | Barcode in title/snippet/URL | +0.5 |
  | Model code (compact match) | +0.3 |
  | Description token overlap | +0.3 × share |
  | Trusted domain / official brand host / retailer hint | +0.3 / +0.2 / +0.08 |
  | Product-like path (`/product/`, `/p/`, `/dp/`...) | +0.07 |
  | PDF/DOC/XLS | −0.3 |
- `rank_results()` sorts by (relevance, trusted, official).
- `is_sufficient()` stops searching when there are `MIN_RELEVANT_RESULTS` results ≥ `RELEVANCE_THRESHOLD`, **or** `STRONG_HITS_ENOUGH` results ≥ `STRONG_RESULT_SCORE`. Fewer searches mean fewer robot checks.

### `src/image_search/url_validator.py`
Before any page is opened, the top `URL_CHECK_TOP_N` results (URL, title, snippet) go to Ollama in **one text-only call**. The model answers JSON per result: `is_product_page`, `same_product`, `confidence`, `reason`. Confident rejections (≥ `URL_CHECK_MIN_CONF`) are dropped and approved results get +0.1. Verdicts are cached in SQLite (`url_checks`). If Ollama is down, the check is skipped.

### `src/image_search/page_images.py`
- `fetch_page(url, cache)`: plain `requests` with browser-like headers and a random `PAGE_FETCH_DELAY`. It uses a disk cache. 401/403/429 and CAPTCHA pages are logged and **skipped**; 404 returns `None`.
- `page_evidence(html, barcode, desc)`: rule-based facts. Is the barcode on the page (digit-boundary regex over the HTML digits)? Is the model code there (compact match)? Is the brand there? What is the name-token overlap in the title/h1/meta?
- `extract_candidates(html, url)`: image URLs in priority order: **JSON-LD Product.image** → `og:image` / `twitter:image` / `image_src` → zoom attributes (`data-zoom-image`, `data-large`...) → `<img>` (largest `srcset` entry, lazy `data-src`). It skips SVG/GIF/ICO, logos, icons and banners (`BAD_HINTS`) and tiny images. The limit is `MAX_IMAGES_PER_PAGE`.
- `extract_gallery(...)`: all product photos on the page, keeping only images that are JSON-LD/zoom of this product, **or** have an identity string in the file name, **or** sit in the same CDN folder as the main image, **or** have alt text that names this product (`fuzzy.judge`). `strict=True` requires the identity string. Never kept:
  - images inside a related / recommended / menu block (`other_product_blocks`, `config.GALLERY_SKIP_BLOCKS`). The closest marked block decides, and an image shown in the product's own photo area (`GALLERY_PRODUCT_BLOCKS`) anywhere on the page is never "other";
  - images whose alt text, or file-name words, name another product, vintage or hard variant;
  - JSON-LD images of the other product cards on a page with several.

  "Same folder" no longer counts when the page shows ≥ `GALLERY_SHARED_FOLDER_MIN` products' photos in that folder (Shopify `cdn/shop/files`). `require_match=True` (main image not VERIFIED) keeps only JSON-LD/zoom images, file names with our code, or alt text naming this product. Pilot case 2026-11-30: a Shopify wine page saved 10 related products plus another vintage; now it saves only the product's photo.
- `extract_candidates` applies the same block rule, and the "names another product" rule from the alt text or file name, before anything is downloaded or sent to a model. A different vintage removes any image type, including JSON-LD and og:image. Variants and sizes stay with `verify_image.context_verify`, which keeps another size for review and saves wrong variants as learning examples.
- `image_context` also gives a photo named by a product card's SKU (`99609.jpg` ↔ card `sku 99609 "… – 2015"`) that card's name.
- `page_evidence["year_conflict"]`: the page (title, h1, meta, product cards) names only other vintages, so `scan_pages` limits it to REVIEW (no AI).
- `page_evidence["name_overlap"]` also counts fuzzy word matches (`fuzzy.word_share`).
- `image_base` treats size folders (`/65x75x2/`, `/650x750x2/`) like size suffixes, so size copies of one photo don't fill the gallery cap.
- Checked on the archived products.xlsx results (A/B replay, filters on vs off): 0 of 119 old VERIFIED main images are dropped. 6 gallery images are dropped, all other products or shades, and 14 products gain correct gallery photos.

### `src/fuzzy.py`: fuzzy name matching (standard library only)
- `fold` ignores accents (`Tâche` = `TACHE`).
- `key_tokens(desc)`: brand, product line, codes and years, without generic words.
- `coverage(text, desc)`: a word counts when it is equal, has a `difflib` ratio ≥ `FUZZY_TOKEN_RATIO` (`BECHAM` ~ `BECKHAM`), or is glued into the text (`…LaTache…`).
- `conflict(text, desc, checks)`: another year, or another hard variant (only the categories in `verify_image.PROVEN_VARIANT_CATS`). Sizes and colours are never judged here.
- A code of our code's family that isn't ours (`M0A10480` next to `M0A10878`, `AJ6209X1` next to `AJ6207X1`) makes a text `other` (`foreign_codes` + `_siblings`); codes, years and sizes only ever match exactly.
- `judge(text, desc)` → `match` / `other` / `unknown`, and `judge_image(alt, url, desc)` uses the file-name words (`file_words`) when there is no alt text.
- `image_base(url)`: removes size parameters and suffixes so the same picture in different sizes is deduplicated.
- `_natural_order()`: orders shop-numbered files (`_1`, `_2`, `_10`) so the front view comes first.

### `src/image_search/download_image.py`
- `download_candidate()`: streamed download with a Referer header, a size cap (`MAX_IMAGE_BYTES`) and retries, then `validate_image()`.
- `validate_image()`: Pillow `verify()`, allowed formats JPEG/PNG/WEBP/AVIF, minimum side `MIN_IMAGE_SIDE`, aspect ratio ≤ 4, SHA-256 hash.
- `upsize_variants(url)` / `download_best()`: if the image is below `HQ_MIN_SIDE`, it tries **CDN full-size tricks**: removing size query parameters (`w`, `h`, `wid`...), removing Shopify/WordPress suffixes (`_800x800`, `-300x300`, `_large`), and asking Scene7 servers for `wid=2000&hei=2000`. The largest image wins.
- `save_final(key, img, review, gallery)`: writes every photo through `saved_form()` to `output\images\<NAME>\<NAME>_1.png`... (NAME = product id, else barcode) (or `output\images\review\<NAME>\` for REVIEW_REQUIRED), then replaces the old folder. It returns the main image path.
- `saved_form(img)`: `IMAGE_SAVE_FORMAT = png` (default) = lossless PNG of the decoded picture (EXIF rotation applied, ICC profile and transparency kept, CMYK to RGB; a PNG download is kept byte for byte; on a conversion error the original is kept). `original` = downloaded bytes untouched. `sha256` / `dhash` are always of the downloaded bytes, so dedupe and `ALSO_USED_BY` do not depend on the format. `main.gallery_files` uses it too, so the report names the files as written.

### `src/image_search/verify_image.py`
- `VerificationResult(status, score, reason, details)`, `STATUS_RANK`.
- `BaseVerifier` is the swap point for another verifier.
- `OllamaVerifier`:
  - `_text_score()`: barcode 40 + model 25 + brand 15 + name overlap × 20 (max 100).
  - `rule_verify()`: VERIFIED **without** the vision model when page evidence and the image file name both contain the product identity (diagram 4.4).
  - `verify()`: asks the vision model a strict JSON prompt and combines 50% text score with 50% vision score. Logos and promos are capped. `variant: "no"` is capped at 40.

### `src/image_search/ollama.py`
- `OllamaVision`: a thin client for `POST /api/chat` with `format: "json"` and `temperature: 0`.
  - `available()`: checks `/api/tags` for the model.
  - `inspect(image_bytes, prompt)`: vision call. `ask(prompt)`: text-only call.
  - `text(prompt, num_predict, timeout)`: text-only call on the judge model (DDF category of products the rules can't place).
  - `_parse_json()`: tolerant JSON parsing (takes the `{...}` part when the model adds extra text).
- `downscale_for_model()`: the model receives a 512 px JPEG **copy**. The saved original is never changed.

### `src/storage/cache.py`
SQLite at `cache\cache.sqlite` (thread lock, `check_same_thread=False`) plus files on disk. See [section 9](#9-cache-resume-and-state).

### Information pages: `src/template_filling/info_pages.py`, `src/collect_info.py`, `tools/prune_page_cache.py`
- `candidate_urls(rec)`: the product's search links without junk / "not this product" / refusing sites, in this order: image winner page, pages that showed the product, then links not opened yet by search score.
- `collect_information_pages(p, rec, cache)`:
  - tries up to `INFO_MAX_FETCH` pages, saved ones first, else `fetch_page` (plain HTTP, refusing sites rested);
  - keeps only pages where `page_facts.why_page_is_not_this_product` finds nothing: our barcode, model code or name; no other barcode, vintage, size, variant or sibling title; not a listing page;
  - scores each page (`information_score`: compulsory columns of the template its facts can fill, + JSON-LD, + clean description, + barcode on page, + official brand site);
  - keeps the best `INFO_PAGES` (5, at least `INFO_PAGES_MIN` 3 else the gap search), different sites first;
  - saves one record per product with `cache.put_info(_KEY, …)`, in the `product_info` table plus `cache/product_info/<KEY>.json`. `_KEY` is the barcode, or `ITEM_<id>` without one.

  `main.py` calls it after each product when `INFO_COLLECT`; `collect_info.py` does it for products searched before.
- `fill_templates.py` reads the record's pages first, then any other saved page of the product (checked again). `page_facts.product_page_records` accepts both records and `(url, html)` pairs.
- `prune_page_cache.py` lists, and deletes with `--apply`, saved pages that no finished product needs: not its image page, not in its record.
- Pilot (15 products): 40 information pages kept in about 4 min. Compulsory cells filled went from about 83 % to 85–87 %, rules + Groq.

### Template filling: `src/fill_templates.py` + `src/template_filling/` + `src/temporary_rules.py`

Module map (Stage 1 rewrite, same behaviour; old names in brackets):
`template_file` (template_reader) · `fill_by_rules` + `value_matching` + `page_facts` + `text_checks` (template_fill) ·
`fill_by_model` + `answer_checks` + `model_providers` + `prompt_log` (template_llm) · `prompt_files` (template_prompts) ·
`product_title` (template_title) · `write_files` (template_writer) · `info_pages` (info_collector) ·
`fill_product` (fill_templates.fill_one / run). Watch, wine, gender, origin and column-word rules: `temporary_rules.py`.

**Template from the description (input without a Template column).** `ddf_classify.template_from_description` takes the first `temporary_rules.TEMPLATE_DESC_RULES` rule that matches (retail shorthand included: `FP`/`RB` pens, `NL`/`NLC` necklaces, `ER` earrings, `PNDT`/`PE` pendants, `BRC`/`BNGL` bracelets, `EDP`/`EDT` perfume, watch codes `MQ ... 41MM`), only for the product's rule category, else the template of a DDF category that has exactly one. A Template label in the input always wins. On `input\products.xlsx` (2,586 rows) 1,006 products get a template; the rest have none that fits (1,282 clothing items, rings, skincare, batteries, Mac mini, `POLICE BP ...` which may be a pen or a backpack) and show `NO_TEMPLATE`.

**Empty compulsory cells are highlighted.** `write_files.write_template` gives every compulsory cell that nothing could fill a solid `TEMPLATE_HIGHLIGHT_EMPTY` fill (default light red `FFC7CE`) and a comment, so the person who finishes the file sees at once what is left. Filled cells keep the template's own look.

**More rule sources (no model).** `watch_facts_from_title`: watch facts in a proven page's title ('Dial Black Stainless Steel Band' -> Dial Color Black, Strap Material Stainless Steel; 'Blue Dial Brown Leather Strap' -> Strap Color Brown; a colour written right after 'Dial' is never the strap's). Jewellery Color from the metal ('Metal: 18K Rose Gold', or RG / WG / YG / PG in the description). Manufacturer SKU = the model code in the description (the maker's reference), never a shop's own SKU. Template 'Product ID' = the input's ITEM.

**Other-model pages.** `sibling_model_code`: a page whose title or URL names a code of our family that is not ours (837008-5002 for 837008-5001, ECB-2200RC-1A9DF for ECB-2200RC-1A3DF) is not used, even when our code appears somewhere else on it (a size selector).

**Gemini backup.** `ask_gemini` (REST `generateContent`, JSON answer, `GEMINI_MODEL`) with keys `GEMINI_API_KEY`, `GEMINI_API_KEY_2` ... When Groq fails or every Groq key is used up, the same one request goes to Gemini (`TEMPLATE_LLM_FALLBACK = {"groq": "gemini"}`); its answers pass the same `accept()` checks and are cached. Without a Gemini key nothing changes.

**Several Groq keys.** `model_providers.groq_keys()` reads `GROQ_API_KEY`, then `GROQ_API_KEY_2`, `_3` ... (also `key2`) from `.env`; only `gsk_...` values count. A key at its daily limit (429 'per day') or refused (401) is set aside for the run and the next one is used; Groq stops only when all are used up. `GROQ_MAX_CALLS_PER_RUN` is per key. Limits are per Groq account (measured: 1,000 requests/day and 8,000 tokens/minute for `openai/gpt-oss-120b`), so keys of one account share them.

**One Groq call per product, all fields.** The local model is asked for the compulsory columns (small model, small window). Groq then gets every column still empty that the template may take (`TEMPLATE_LLM_ASK_ALL`, except `TEMPLATE_LLM_NEVER_ASK`: the extra long marketing texts), with up to `TEMPLATE_LLM_GROQ_MAX_FACTS` page facts per page. Each call logs its tokens (`groq tokens: N in + M out`), and the run ends with a total. Measured on 7 watches: 24-29 fields per call, about 1,500-1,700 tokens per product. The cache key ignores the learned examples, so a rerun of the same product costs no call.

**Answer checks added (`answer_checks.accept_answer`)**: a bare `color:` / `material:` line does not prove a part's field (Case Color, Strap Color); a line about another property is rejected (`Dial Color: Black` is not Dial Finish); a finish that is a colour or the numerals is rejected; Yes/No columns need the feature stated (`Water resistance of 5 ATM` gives Water Resistant = Yes; silence is never No; water resistant is not Water Proof); country of origin needs origin wording (`Made in`, `Origin`, `Swiss Made`), not a shop name. Units `ATM`, `bar`, `ft` are read. Bad learned examples (`is_good_example_pair`) are neither saved nor used.
- `template_file.read_template(name)` reads `data/DDF_Templates/<name>.xlsx`:
  - headers from row 2 and guidance from row 3;
  - compulsory = header colour red (core), yellow (category) or green;
  - what each column wants: `code` (a label → code from the sheet named in the guidance, or inline `d for Draft`), `unit` (`598 - Millimeters`), `number` (the value half of a value + unit pair), `fixed` (`Must be 5759`), `image` (`Name of the attached file`), or `text`.

  The result is cached as JSON in `cache/templates/` until the template file changes. `encode_value(col, value)` returns the code, or `''` when the value isn't allowed (nothing invalid is written).
- `fill_by_rules.fill_by_rules(p, tpl, rec, pages)`, cheapest first, every value with source and method:
  - `fill_known_columns`: GTIN, category id, status (`TEMPLATE_STATUS`), brand (`search_brand`), description, target markets (`TEMPLATE_TARGET_MARKETS`), barcode type from the GTIN length, front image file name;
  - `fill_from_description`: our description, with watch words split (`temporary_rules.split_watch_token` with `WATCH_PARTS/COLOURS/MATERIALS`) and the watch code (`watch_gender_and_movement`: M/L/U/K/G + Q/A = gender + quartz/automatic). Gender, sizes (number + allowed unit), dial and strap colour, strap material, movement, model number, and code labels named in the text;
  - `fill_from_pages`: only pages that pass `why_page_is_not_this_product` (no other barcode, vintage, size, variant or sibling title; barcode, model code or ≥ 60 % name on the page). Uses `page_facts` (JSON-LD fields and `additionalProperty`, `th/td`, `dt/dd`, `Key: Value` lines, fact lists inside descriptions), `TEMPLATE_FIELD_SYNONYMS` to match labels to columns, gender from the title (`GENDER_WORDS`), `origin_from_page` ("Swiss Made", "Made in …", origin facts) and `marketing_text` (HTML removed; promo / non-English text rejected by `MARKETING_REJECT`).
- `fill_by_model.fill_empty_columns_with_models`: only for compulsory columns still empty, providers in `TEMPLATE_LLM` order (local Ollama with a JSON-schema answer, then Groq `GROQ_MODEL` with `reasoning_effort` low). Inputs and checks:
  - `source_text` gives the model only the facts about the empty columns, a short description and the site name, from cached fact records (`facts|<url>`). That's about 300 tokens per call;
  - `accept_answer` keeps an answer only if its quote is in the sources and states that exact value (label words, or the same gender), coded answers encode, and numbers have an allowed unit;
  - answers are cached;
  - `GROQ_MAX_CALLS_PER_RUN` caps calls, and Groq stops for the run at its daily limit.
- Helping the small local model:
  - **line pointing:** the source text is numbered (`[7] Alcohol: 13.5%`, the description one sentence per line), and models answer `{"value", "line"}`. Python takes that line as the quote and checks the value is in it. Small models choose a line far better than they copy words, and the check stays as strict;
  - **routing** (`model_providers.may_answer`): the local model gets choice lists (≤ `TEMPLATE_LLM_MAX_CHOICES` labels), numbers and short facts; long free text (`TEMPLATE_LLM_GROQ_ONLY`: marketing, tasting notes) goes to Groq only;
  - **examples:** correct answers (page facts found by the rules, and checked model answers) are kept per template (`tplex|<template>` in `llm_checks`, `learn_examples`), and up to 4 are shown in the prompt for the same fields;
  - `--local-model qwen2.5:3b` picks the Ollama model for one run (`TEMPLATE_LLM_LOCAL_MODEL` in config). A text model fits this job better than the vision model.
- **One approach per model** (`config.LLM_PROFILES`, `template_filling/llm_profiles.py`, added 2026-12-06):

  | Setting | local (Ollama) | groq | gemini |
  |---|---|---|---|
  | `fields_per_call` | 4 (batches) | 0 = all in one call | 0 |
  | `source_chars` | 2,500 | 9,000 (a ceiling) | 9,000 |
  | `facts_per_page` | 10 | 40 | 40 |
  | `only_field_lines` | yes: description sentences only when they name an asked field | no | no |
  | `examples` | 2 | 4 | 4 |
  | `max_answer_tokens` / `num_ctx` | 400 / 4,096 | 4,000 / - | 4,000 / - |
  | `system_prompt` | `data/prompt/common/system_ollama.txt` | `common_system_prompt.txt` | `common_system_prompt.txt` |

  `source_text` also drops shop sentences (`temporary_rules.SHOP_SENTENCE`: 'Processing time ...', 'Buy ... EMI option'), a sentence already sent, and a cut-off last piece ('Easy Ret...'); text is cut at a sentence end or word (`text_checks.cut_text`), never mid-word. Only the lines actually sent are translated. `examples_for` never shows an example from the product's own sources or with its code/barcode.
  Answer checks: '12.5 Percent' = 12.5 %, a unit in the label's brackets counts ('Water Resistance (M): 100' = 100 m), British = US spelling ('sulphites' states Sulfites, `temporary_rules.SPELLING_VARIANTS`), a year range ('2010-Now') is not a model year, and an answer without the `{"fields": ...}` wrapper is still read (`answer_fields`).
  A colour cell (`COLOUR_CHECKED_COLUMNS`: dial, strap, case colour) takes a colour and no material, for page facts AND model answers (`value_matching.colour_problem`). When the local model fails (Ollama down, timeout), its other batches of that product are skipped. `toolsrchive_run_data.py` also moves `cacheproduct_info` to the archive.
  Measured on 8 archived watches with Groq (2026-12-06): 1,345 -> 1,291 tokens in per call (-4 %), 176 -> 190 values (compulsory 137 = 137), none lost; most of the gain is the wrapper, label-unit and percent fixes. qwen2.5:3b, 3 watches: before 3 calls, after 4 batches of ~440 tokens (~20 s each); 0 values both times - its answers are guesses the quote check rejects (model choice: milestone M5).
- `answer_models` (Pydantic): the shape of every model answer - `FieldAnswer` {value, line or [lines], extra keys like quote kept}, `BatchAnswer` (Gemini batch; `ANSWER_SCHEMA = gemini_schema(BatchAnswer)`), `OnlineItem` / `OnlineHQ`, `MarketingPart`, and `UsageRow` (one token-log row). Lenient: '12' / 'L12' / '[12]' -> 12, numbers as text; a broken item is dropped, the rest of the answer kept. Shape only - `accept_answer` and `encode_value` still decide the values.
- `usage_ledger`: the token / cost log of every fresh model call (`record`, called by `model_providers` and `online_answer`): `output/logs/token_usage.csv` (one row per call) and `token_cost_per_product.csv` (a group call split by each product's share of the prompt, `for_products`). `check_budget` runs before every request on the paid Google key (`GEMINI_PAID_KEY_NAMES`): spent (`cache/api_spend.json`) + the call's worst case must stay under `PAID_SPEND_LIMIT_INR`, else `BudgetReached` and the key is set aside for the run. `tools/api_spend.py` shows and resets the spend.
- `write_files`: `write_template` copies the template (the original is never changed) with one row per product from row 4. `write_review` writes `output/template_review.xlsx` (Coverage + Values).
- Pages are cached gzip-compressed (`storage.cache put_page/get_page`, `PAGE_CACHE_GZIP`); `tools/compress_page_cache.py` converts older `.html` files.
- Measured: on 57 archived watches, rules alone fill 75 % of the Watches template's compulsory cells. On the 15-product pilot (wine, perfume, chocolate, dates), rules plus Groq fill 82–92 %.

### `tools/query_report.py`
Query quality without searching. For every product (default: only those with a template, grouped per template; `--all`: every product per DDF category) it builds the queries exactly as a run would and counts known problems:
- a size used as the model code;
- Excel junk;
- a vague one-word brand;
- shorthand left in a query;
- no model code;
- queries per product.

`--only <name> --examples N` prints real queries. Run it before and after every query change.

### `tools/brand_candidates.py`
Lists first words that are almost always followed by the same second word (`PRETTY MISS` 16/16): likely two-word brands for `temporary_rules.MULTIWORD_BRANDS`. Some are a brand + product range (`OMEGA MA`), so check each one.

### Reading a description (search_queries: item_description / item_shorthand)
- `dejunk(desc)` removes Excel `TRUE`/`FALSE` junk glued to a code (`FALSEFALSE1502865` → `1502865`) and applies `temporary_rules.DESC_REWRITES` (`EP2016` → `2016`).
- `categories.is_size_token` says a token is a size or pack (`750ML`, `3X750ML`, `14X145GMS`, `75ML/2.5LG`). Such a token is never a model code; otherwise a size printed on a page and in an image name could pass the VERIFIED rule.
- Two item codes joined by `/` (`4317727/4304280`) count as two codes; `6/128GB` (RAM/storage) never does.
- Official brand websites: `official_sites()` reads `config.OFFICIAL_SITES_FILE` (brand in column A, URL in column B, one row per site) once per run.
  - `official_domains(desc)` matches the longest start of the description (up to 6 words) against the brand names, with accents folded (`Château Ausone` = `CHATEAU AUSONE`), then the search name and the brand.
  - Regional sub-domains under a domain already listed are dropped.
  - `trusted_domains(desc)` = these official sites first, then `TRUSTED_DOMAINS[brand]`, then `GLOBAL_TRUSTED`. So ranking (`is_trusted`), the official-domain check and the category "official site" query (`CODE site:<first domain>`) all use them.
- `brand_of` uses `temporary_rules.MULTIWORD_BRANDS` and the `TRUSTED_DOMAINS` keys. `brand_forms(desc)` returns every spelling (`E ARDEN`, `ELIZABETH ARDEN` from `BRAND_SEARCH_NAMES`); the brand-on-page check (`page_evidence`), the official-domain check (`rank_links`) and the image-name checks accept any of them.

### `tools/diag_ecosia.py`
A standalone diagnosis tool. It opens Ecosia, lists every input field (including inside shadow DOM) and saves screenshots, HTML and a JSON report to `output\logs\diag\`. Use it when Ecosia changes its page.

### `tests/tests_smoke_offline.py`
An offline end-to-end test. See [section 10](#10-testing).

---

## 6. Methods and techniques used

| # | Technique | Where | Why |
|---|---|---|---|
| 1 | **Barcode as primary key**, text-only Excel reading | `storage/read_input` | Excel turns barcodes into numbers and loses leading zeros. |
| 2 | **GTIN check-digit restoration** (UPC-A ↔ EAN-13) | `barcode_numbers.barcode_variants` | Finds the barcode on pages that print it in another form. |
| 3 | **Model-code extraction with regex filters** (sizes, units, seasons, glued words) | `item_description.model_codes` | The model code is the most precise search and match key. |
| 4 | **Retail shorthand expansion** (`ABBREV`, `COLOURS`) | `clean_description` | `BLKDL SSBRC` → `black dial stainless steel bracelet`: searchable text. |
| 5 | **Separator-insensitive matching** (`compact`) | everywhere | `GDG-B100-1DR` = `GDGB1001DR` = `gdg_b100_1dr`. |
| 6 | **Sitemap indexing** of brand sites (direct lookup, no search) | `brand_sites` | About 1,040 rows are solved without any search engine, so there are no robot checks. |
| 7 | **URL guessing** (style URL → colour URL) | `brand_sites.lookup` | The colour page usually exists even when only the style is in the sitemap. |
| 8 | **Query cascade with early stop** | `build_queries` + `is_sufficient` | Most specific query first; stop as soon as the results are good enough. |
| 9 | **Answer-based engine fallback** (Ecosia → Google) | `App.process_product` | Google is used only when Ecosia's final image is not VERIFIED, and its image must beat Ecosia's. |
| 10 | **Direct search-URL + raw-HTML caching + offline parsing** | `ecosia_search` | Fast and debuggable; saved pages can be re-parsed without searching again. |
| 11 | **Multi-level parser fallback** (regex → DOM → JS) | `parse_ecosia_html`, `EXTRACT_JS` | Survives markup changes. |
| 12 | **Human-like interaction** (chunked typing, random delays, long breaks) | `search_base`, `App.pace` | Polite pacing, fewer robot checks. |
| 12b | **undetected-chromedriver** (automation markers hidden, Selenium fallback) | `browser_session._start_uc` | Fewer robot checks; challenges are still never solved. |
| 13 | **Exponential back-off cooldown** on robot checks | `BaseSearch.start_cooldown` | Waits 30 min, then 60, 120, up to 4 h. Never bypasses. |
| 14 | **Per-host refusal counter** ("circuit breaker") | `http_health`, `BrandSiteResting` | Stops hammering a site that refuses requests. |
| 15 | **Heuristic relevance scoring** + trusted/official domain boosts | `rank_links._score` | Cheap ranking before any page is opened. |
| 16 | **URL normalisation + dedupe** (tracking parameters removed) | `normalize_url` | The same page from two engines is opened only once. |
| 17 | **LLM pre-filter of URLs** (one batched text call) | `url_validator` | Skips category pages, blogs and wrong models before downloading. |
| 18 | **Structured-data first image extraction** (JSON-LD, Open Graph, zoom, srcset) | `extract_candidates` | The shop's own "main product image" is usually the best. |
| 19 | **Page evidence** (barcode/model/brand/name on the page) | `page_evidence` | Confirms the page is about this exact product. |
| 20 | **CDN upsizing tricks** (strip size parameters/suffixes, Scene7 `wid/hei`) | `upsize_variants` | Gets the full-resolution original instead of a thumbnail. |
| 21 | **Image validation** (Pillow verify, format, minimum side, aspect ratio, SHA-256) | `validate_image` | Rejects broken, tiny, banner-shaped or unsupported files. |
| 22 | **Rule-based verification** (identity in file name + code on page) | `rule_verify` | Conclusive cases skip the slow CPU vision call. |
| 23 | **Hybrid scoring** (50% text evidence + 50% local vision model) | `OllamaVerifier.verify` | Neither signal alone is trusted for VERIFIED. |
| 24 | **Local vision LLM** (Ollama, `qwen2.5vl:3b`, JSON mode, temperature 0, downscaled copy) | `ollama` | Free, private, deterministic, CPU-friendly. |
| 25 | **Gallery filtering** (JSON-LD/zoom, identity in name, same CDN folder) + size-variant dedupe + natural ordering | `extract_gallery`, `image_base`, `_natural_order` | All photos of *this* product, front first, without "related products". |
| 26 | **Content hashing** (SHA-256) for shared images | `image_hashes`, `ALSO_USED_BY` | Size variants may share an image; the report shows it. |
| 27 | **Resumable state machine** (SQLite per-product records, COMPLETE set, retry passes) | `storage/cache`, `image_search/run` | Ctrl+C at any time; rerun continues where it stopped. |
| 28 | **Negative-result discipline** (failed/empty searches are not cached) | `App.search` | A temporary failure never becomes a permanent "not found". |
| 29 | **Atomic report writing** (`.tmp.xlsx` → replace) | `write_report` | The report is never half-written. |
| 30 | **Full audit trail** (Links sheet, timing CSV, saved blocked/empty pages) | `scan_pages`, `log_timing` | Every decision can be checked afterwards. |
| 31 | **Swap points** (`BaseSearch`, `BaseVerifier`, `OllamaVision`) | — | A new engine, verifier or model runtime does not change the pipeline. |

---

## 7. Configuration reference (`config.py`)

| Group | Key settings |
|---|---|
| Paths | `INPUT_FILE`, `OUTPUT_FILE`, `IMAGES_DIR`, `REVIEW_IMAGES_DIR`, `CACHE_DIR`, `LOG_DIR`, `DB_PATH` |
| Chrome | `CHROME_PROFILE_DIR`, `CHROMEDRIVER_PATH`, `CHROME_BINARY_PATH`, `USE_UNDETECTED_CHROME`, `CHROME_VERSION_MAIN`, `UC_DRIVER_PATH`, `PAGE_LOAD_TIMEOUT`, `RESULTS_WAIT_SECONDS`, `SEARCH_RETRIES` |
| Pacing | `SEARCH_DELAY (8–20 s)`, `LONG_BREAK_EVERY = 20`, `LONG_BREAK_SECONDS (120–300)`, `TYPE_CHUNK_DELAY` |
| Robot checks | `UNATTENDED = True`, `COOLDOWN_MINUTES (30, 240)`, `RETRY_PASSES = 2` |
| Failing engines / sites | `SEARCH_RETRIES_BY_ENGINE = {"google": 1}`, `ENGINE_FAIL_LIMIT = 3` (failed searches in a row → engine rests), `HOST_SKIP_STRIKES = 3` / `HOST_SKIP_DAYS = 3` (a site that refused / showed a CAPTCHA / timed out 3× in a row is not asked again for 3 days; a success forgives), `RUN_LOCK_FILE` (one run at a time) |
| Ecosia | `ECOSIA_SEARCH_URL`, `ECOSIA_WAIT_SECONDS`, `ECOSIA_CHALLENGE_GRACE_SECONDS`, `ECOSIA_READY_SELECTORS`, `ECOSIA_HTML_DIR`, `ECOSIA_HUMAN_TYPING`, `ECOSIA_CLEAR_COOKIES` |
| Logs | `LOG_DIR`, `RUN_LOG_DIR` (one complete log per run) |
| Sufficiency | `MIN_RELEVANT_RESULTS = 3`, `RELEVANCE_THRESHOLD = 0.35`, `STRONG_RESULT_SCORE = 0.8`, `STRONG_HITS_ENOUGH = 2`, `MAX_QUERIES_PER_PRODUCT = 5`, `BARCODE_QUERY = "first"`, `MAX_SITE_QUERIES = 2`, `GOOD_ENOUGH_STATUSES = ("VERIFIED",)`, `GOOGLE_MAX_QUERIES = 2` |
| Domains | `TRUSTED_DOMAINS {brand: [domains]}`, `GLOBAL_TRUSTED` |
| Brand sites | `BRAND_SITES_ENABLED`, `BRAND_SITEMAPS`, `BRAND_REFUSAL_LIMIT = 5`, `BRAND_REST_MINUTES = 45`, `SITEMAP_MAX_AGE_DAYS = 7` |
| URL check | `URL_CHECK_ENABLED`, `URL_CHECK_TOP_N = 8`, `URL_CHECK_MIN_CONF = 50` |
| HTTP / images | `HTTP_TIMEOUT`, `HTTP_RETRIES`, `PAGE_FETCH_DELAY`, `IMAGE_FETCH_DELAY`, `MAX_PAGES_PER_PRODUCT = 6`, `MAX_IMAGES_PER_PAGE = 4`, `MAX_CANDIDATES_TO_VERIFY = 3`, `MIN_IMAGE_SIDE = 300`, `HQ_MIN_SIDE = 800`, `MAX_IMAGE_BYTES`, `USER_AGENT`, `PAGE_HEADERS`, `IMAGE_HEADERS` |
| Gallery | `GALLERY_ENABLED`, `GALLERY_MAX_IMAGES = 12` |
| Ollama | `OLLAMA_URL`, `OLLAMA_MODEL = "qwen2.5vl:3b"`, `OLLAMA_TIMEOUT`, `VISION_MAX_SIDE = 512`, `SKIP_VISION_ON_STRONG_EVIDENCE`, `OLLAMA_TIMEOUT_LIMIT = 2` / `OLLAMA_REST_MINUTES = 10` (after 2 timeouts in a row no model calls for 10 min; undecided images stay REVIEW_REQUIRED) |
| Second chance | `REVIEW_RESCUE = True`, `RESCUE_MAX_SEARCHES = 3`, `RESCUE_SITE_QUERIES = 1` (one `<name> site:<trusted shop>` search, tried first, even though `MAX_SITE_QUERIES = 0` keeps them out of the normal flow): a product that is only REVIEW / LIKELY / not found after Ecosia + Google runs the searches that were skipped, opens only new pages, and keeps a new image only if it ranks better. |
| Fewer wasted checks | `NO_AI_ON_LISTING_PAGES = True` (search/category page images get only the free name/text checks). A search the engine answers with "no results" is a real answer (product can end `NO_SEARCH_RESULTS`/`NO_MATCH` instead of being retried forever). |
| Image choice (cheapest first) | Page ceiling: another variant / other size / foreign barcode / listing page → no AI calls on that page. `image_rank` (code +3, product word +2, badge/promo word −3) orders images; rank < 1 never reaches the text judge or vision. Right product in another size is kept as REVIEW (`OTHER_SIZE_REVIEW_SCORE = 40`); a right-variant photo always ranks above another variant. |
| Page reader & regex images | `PAGE_READER_ENABLED`, `PAGE_READER_MAX_PER_PRODUCT = 2`, `PAGE_READER_MIN_CONF = 70`, `PAGE_READER_TIMEOUT = 120`: for a page without barcode/model code the Ollama text model reads a page summary (title, headings, JSON-LD product data, size/variant lines) plus a numbered image list once, and picks the product's images (→ at most LIKELY_MATCH; a confident "other product" skips the page). `REGEX_IMAGES_ENABLED`: image URLs written inside scripts/JSON are candidates too. A page whose own product barcode (JSON-LD gtin) is not ours caps every AI verdict at REVIEW_REQUIRED. |
| Food packs | `FOOD_NAME_ONLY_QUERY = True`: food listed as a carton (`100X145GMS`) gets one last query without the size. The unit size (145 g) is what is searched and matched, never the carton count; a page with another unit size stays REVIEW_REQUIRED (`size_guard`). |
| Thresholds | `VERIFIED_MIN_SCORE = 80`, `LIKELY_MIN_SCORE = 60`, `REVIEW_MIN_SCORE = 35`, `VERIFIED_MIN_VISION_CONF = 75` |
| Report | `REPORT_EVERY = 25` |

**Adding a brand's trusted domain:** add `"BRAND": ["brand.com"]` to `TRUSTED_DOMAINS`. The key is how the brand appears at the start of `ITEM_DESC`, in upper case.

---

## 8. Output: Excel report, images, statuses

### Sheet `Results` (one row per input row; input columns + these)

| Column | Meaning |
|---|---|
| `DDF_CATEGORY`, `CATEGORY_SOURCE` | DDF search category and how it was found (`template`, `alias`, `rule`, `llm`, `other`) |
| `IMAGE_PATH` | Path of the main (verified/best) image |
| `IMAGE_URL`, `SOURCE_NAME`, `SOURCE_LINK` | Where it came from (`SOURCE_LINK` = the product page) |
| `TOP_LINK_1` – `TOP_LINK_3` | Best 3 source pages for later reference: the winning page, then pages that were opened and showed the product, then other good links by score (junk / rejected links left out) |
| `MATCH_SCORE` | 0–100 combined score |
| `VERIFICATION_STATUS` | `VERIFIED` / `LIKELY_MATCH` / `REVIEW_REQUIRED` / `NOT_FOUND` |
| `MATCH_REASON` | Evidence summary (`no vision: ...` = rule-verified) |
| `SEARCH_ENGINE` | `brandsite` / `ecosia` / `google` |
| `PROCESSING_STATUS` | See below |
| `WIDTH`, `HEIGHT`, `LOW_RES` | Size; `LOW_RES = YES` when below `HQ_MIN_SIDE` |
| `TRUSTED_SOURCE` | `YES` when from a trusted domain |
| `QUERY_USED` | All queries used, joined by `|` |
| `URL_LLM_VERDICT` | Ollama's URL verdict for the winning page |
| `VISION_CONF` | Vision model confidence (empty when rule-verified) |
| `IMAGE_FOLDER`, `IMAGE_COUNT` | Gallery folder and number of photos |
| `ALSO_USED_BY` | Other barcodes using the same image (for example other sizes) |

### Sheet `Links`
Every link collected per product: `RANK, URL, TITLE, ENGINE, SCORE, TRUSTED, LLM_VERDICT, OUTCOME, DETAIL`. `OUTCOME` is `WINNER`, `opened: best image ...`, `not opened (lower rank)`, `dropped: rejected by Ollama URL check`, `dropped: junk site`, `page could not be fetched`, and so on.

### Processing status

| Status | Meaning | Retried on next run? |
|---|---|---|
| `DONE` | Image saved | no |
| `NO_SEARCH_RESULTS` | Engines answered with nothing | no |
| `NO_IMAGE_CANDIDATES` | Pages had no valid image | no |
| `NO_MATCH` | Best image scored below `REVIEW_MIN_SCORE` | no |
| `SKIPPED_MISSING_DATA` | No barcode and no description | no |
| `SEARCH_FAILED` | Search was cut short (blocked/error/empty) and no good image | **yes** |
| `ERROR` | Unexpected exception | **yes** |
| `LINK_ONLY` | Proven photo, but none HD (`HD_ONLY`, `HQ_MIN_SIDE`): no file, links in `LOW_RES_LINKS`; template still filled | **yes** |
| `DUPLICATE_BARCODE` | Same barcode as an earlier row (report only) | — |

Use `--redo` to force a finished product again.

### Images on disk
```
output\images\7612586366222\7612586366222_1.png   <- front view / main
output\images\7612586366222\7612586366222_02.jpg   <- other angles
output\images\review\<BARCODE>\...                  <- REVIEW_REQUIRED (check by hand)
```

---

## 9. Cache, resume and state

| Store | Content |
|---|---|
| `cache\cache.sqlite` → `search_cache` | Successful, non-empty search results per (engine, normalised query) |
| `products` | One JSON result record per product key (resume state, includes `LINKS`) |
| `image_hashes`, `image_hash_users` | SHA-256 → products using that image |
| `url_checks` | Ollama URL verdict per (product, URL) |
| `cache\product_pages\` | Raw product-page HTML (SHA-1 of URL); `index.csv` = file name -> URL |
| `cache\product_info\<KEY>.json` | The product's checked information pages (facts, description, title) - the readable main store; sqlite `product_info` is the index. `<KEY>.sources.txt` = the numbered lines last sent to each model, with the page of every line. `tools\show_sources.py <BARCODE>` prints both |
| `cache\ecosia_html\` | Raw Ecosia result pages |
| `cache\ecosia\`, `cache\google\` | Search results as readable JSON |
| `cache\sitemaps\` | Brand sitemaps |
| `cache\chrome_profile\` | Persistent Chrome profile |
| `output\logs\run_YYYYMMDD.log`, `output\logs\runs\run_YYYYMMDD_HHMMSS.log`, `output\logs\timing.csv` | Daily log, complete log per run, per-step timing |
| `output\logs\blocked_*.html`, `output\logs\empty_*.html` | Pages saved for diagnosis |

**Reset tips:** delete one product's record with `--item <BARCODE> --redo`. Deleting `cache.sqlite` restarts everything. Deleting `cache\product_pages\` forces pages to be fetched again.

---

## 10. Testing

```bat
python tests\tests_smoke_offline.py
```
It runs offline in a temporary sandbox and fakes the search engines, HTTP and Ollama. It checks:
barcode keys, duplicate-barcode flagging, the Ecosia HTML parser, URL-check rejection, VERIFIED only with barcode/model evidence, shared images across barcodes, gallery folders, the Links sheet, engine cooldowns and `StopRun`, and the brand-site path (exact / colour-guess / style lookup, zero search-engine and vision calls on conclusive evidence, colour filtering on style pages, rule-VERIFIED never discarded, the no-colour Lacoste cap, and the brand rest after repeated refusals).

---

## 11. Design rules and limits

- **CAPTCHAs are never bypassed.** No solving services (NopeCHA or similar) and no automated clicking of challenges. On a robot check, the page is saved, the engine rests (exponential cooldown) and the run waits or continues with the other engine.
- **Chrome stays visible** (not headless). Only search result pages go through the browser; product pages and images use plain `requests`.
- **Sites that refuse requests (401/403/429) are skipped or rested**, never pushed through.
- **Photos are saved as lossless PNG** (`IMAGE_SAVE_FORMAT`; `original` keeps the shop's bytes untouched). Hashes are of the downloaded bytes. Only a downscaled copy is shown to the model.
- **VERIFIED needs hard identity evidence:** a barcode or model code on the page, plus either the code in the image file name or a confident vision match.
- **Brand sites not configured:** MAC was rejected because its pages embed hundreds of shade codes, which would give false matches.

---

## 12. Troubleshooting

| Problem | Fix |
|---|---|
| `SessionNotCreatedException` / Chrome won't start | Close other Chrome windows using `cache\chrome_profile`; check that ChromeDriver matches your Chrome version (`CHROMEDRIVER_PATH`). |
| "Local vision model unavailable" | Start Ollama and run `ollama pull qwen2.5vl:3b`. Without it nothing gets better than REVIEW_REQUIRED. |
| Many `SEARCH_FAILED` | The engines are resting after robot checks. Leave `UNATTENDED = True` or rerun later; consider larger `SEARCH_DELAY`. |
| 0 results from Ecosia | Open `output\logs\empty_ecosia_*.html`; run `python tools\diag_ecosia.py`. |
| Wrong colour/variant images | Check `MATCH_REASON` and the Links sheet; files in `output\images\review\` need a manual check. |
| Report locked | Close `product_image_results.xlsx` in Excel, then run `--report-only`. |
| Old photos still in a folder after a re-run | A re-run that ends with a definite "nothing found" removes the product's old folders; one that only failed temporarily (robot check, error) keeps the earlier result and photos and is retried later. |
| Suspect gallery photos from older runs | `python tools\audit_galleries.py` lists them; `--apply` moves them out. |
| "Another run is already active" | Only one run at a time (two runs kill each other's Chrome and overload Ollama). Wait for it or stop it; a lock left by a crashed run is taken over automatically. |
| Google "page did not navigate" / "results page did not load" | Google is opened directly at `google.com/search?q=…` (`GOOGLE_DIRECT_URL = True`), because typing into its new home page often did not submit. |
| Google "page did not navigate" | Page saved as `output\logs\nonav_google_*.html`. After `ENGINE_FAIL_LIMIT` such failures Google rests. Google pages without `<h3>` result titles are read by `parse_google_html`. |
| A site is always "skipped: keeps refusing" | It refused / timed out 3× in a row; it is tried again after `HOST_SKIP_DAYS`. To retry now: `DELETE FROM host_health WHERE host='…'` in `cache\cache.sqlite`. |
| Food item not found in the listed size | Normal for cartons (`100X145GMS`): shops sell the unit (145 g) or other sizes. Other-size photos are saved as REVIEW_REQUIRED in `output\images\review\`. |

---

## 13. Extending the project

- **New search engine:** subclass `BaseSearch` (set `name`, `home_url`, `own_hosts`, `input_selectors`, block markers) and call it through `App.get_ranked(p, "<name>", ...)` in `App.process_product`.
- **New brand website:** add it to `BRAND_SITEMAPS` with a key extractor in `KEY_FUNCS` and a lookup function in `LOOKUP_FUNCS` (`image_search/brand_sites.py`). First test that the site answers plain requests.
- **Different verifier or model runtime:** implement `BaseVerifier.verify`, or replace `OllamaVision` (`inspect`, `ask`, `available`).
- **Tuning:** change thresholds and delays in `config.py` only.
