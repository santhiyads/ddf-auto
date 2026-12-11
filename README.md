# Product Image Finder

Finds the **product photos for every barcode** in an Excel list, checks that each photo really shows
that exact product, and saves them in a folder per barcode, with an Excel report.

- **Input:** `input\ddf_input.xlsx` (columns `INPUT DATE`, `ITEM`, `BARCODE`, `ITEM_DESC`, `Template`;
  `Template` is optional, so the older `products.xlsx` layout still works with `--input`)
- **Output (all in `output\`):** `images\<PRODUCT ID>\<PRODUCT ID>_1.png, _2 …` (PNG, lossless) (no product id: the barcode / GTIN), `templates\<Template>.xlsx` + `template_review.xlsx` (filled at the end of every run), `logs\`, and `product_image_results.xlsx` with the sheets **Results** (whole input), **Product details** (each searched product: ids, status, why, source, top 5 links, links found, pages opened, images found on the page, images saved, main image size), **Images** (one row per saved photo: file, main, width x height, KB, image URL, source page) and **Links**
- **Templates:** `output\templates\<Template>.xlsx` (the DDF template of each product, compulsory columns filled) and `output\template_review.xlsx` (every value with its source, or EMPTY)
- **Cost:** the image search is free (Ollama is a local AI). Template filling may use Groq (key in `.env` as `GROQ_API_KEY`), kept small for its free limits.

The full technical description is in [`docs\README_DETAILED.md`](docs/README_DETAILED.md).

---

## 1. One-time setup

1. **Python 3.11** and the project's virtual environment:
   ```bat
   cd D:\Product_Image_Project
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. **Google Chrome** + a matching **ChromeDriver**. Set both paths in `config.py`
   (`CHROME_BINARY_PATH`, `CHROMEDRIVER_PATH`).
3. **Ollama** (local AI): install from ollama.com, then:
   ```bat
   ollama pull qwen2.5vl:3b
   ```
4. Put your product list in `input\ddf_input.xlsx`.
5. Optional: check every product's category before a run:
   `python src\ddf_product_category_mapper.py` (add `--use-llm` to let Ollama place the leftovers).
   It writes `output\ddf_input_categorized.xlsx`.

---

## 2. How to run

Always open a terminal in the project folder first:
```bat
cd D:\Product_Image_Project
.venv\Scripts\activate
```
Make sure **Ollama is running**, and close other Chrome windows that use `cache\chrome_profile`.

| What you want | Command |
|---|---|
| Quick check that everything works (no internet) | `python tests\tests_smoke_offline.py` → must end with `SMOKE PASSED` |
| Try a few products | `python src\main.py --limit 3` |
| Test 1 product of every category | `python src\main.py --per-category 1` |
| One product (again) | `python src\main.py --item <BARCODE> --redo` |
| **The whole Excel file** | `python src\main.py` |
| Redo everything that is not VERIFIED (once) | `python src\main.py --redo-unverified` |
| Rebuild the Excel report only | `python src\main.py --report-only` |
| Clear one product's saved searches, to search it fresh | `python tools\clear_product_cache.py <BARCODE> --yes` |
| **Start a fresh report** (old output + results to `_archive\output_<date_time>\`; close Excel first) | `python tools\archive_run_data.py --yes` |
| Visual HTML report of the results | `python tools\pilot_report.py` → `output\pilot_report.html` |

- **Stopping and resuming:** stop any time with **Ctrl+C**. Run the same command again and it continues where it
  stopped (finished products are skipped).
- **Leave it running:** if a search engine shows a robot check, the program rests that engine and waits by
  itself. It never solves or clicks a CAPTCHA.
- **One run at a time:** a second run stops itself with a message, because two runs break each other's Chrome.
- **Progress:** the terminal shows every product; the full log of each run is in `output\logs\runs\`.

---

## 3. What the program does (workflow)

```
Excel list
   │
   ▼
1. Understand each product     DDF category (37 + Other): Template label -> alias -> description
   │                           rules -> Ollama (cached) -> "Other Product Categories";
   │                           brand, model code, size (220 g), variant (DARK, colour, shade)
   ▼
2. Search                      Ecosia ONE QUERY AT A TIME: barcode first, then the BRAND SITE
   │                           ('<code> site:<brand site>', or '<brand> <code> official site'; brand sites
   │                           found in the results are added to data\Official_Brand_Worldwide_Websites.xlsx,
   │                           column C 'Added') -> its pages are opened and the
   │                           images checked at once; VERIFIED -> stop (no more searches). Not good enough ->
   │                           next query (at most ECOSIA_MAX_QUERIES): the category's
   │                           rule-based queries (from data\CATEGORY_SEARCH_QUERY_PROMPTS.py):
   │                           exact product, variant, official site, product image, fallback;
   │                           then brand + model code queries not yet run
   │                           Google only if Ecosia's answer is still not VERIFIED
   │                           second chance: skipped searches + trusted brand shops
   ▼
3. Score the links             junk sites dropped; the brand's own page of this product ranked first,
   │                           then barcode / model code / trusted shop;
   │                           listing, category and info pages ranked last
   ▼
4. Open the pages              plain web requests (no browser), saved in the cache
   │                           sites that keep refusing are skipped for 3 days
   ▼
5. Check each image            cheapest first:
   │   a. Rules (free)         barcode / model code on the page AND in the image name → VERIFIED
   │   b. Image text (free)    the image's name / alt text names our product, or another variant → reject
   │   c. Page ceiling (free)  a page of another variant / size / a listing page → no AI on it
   │   d. Text AI (cached)     Ollama reads the page summary once and picks the product's photos
   │   e. Vision AI (last)     Ollama looks at the picture, only if nothing else could decide
   ▼
6. Save                        up to 3 more pages that prove the product add photos (PHOTO_TARGET = 4);
   │                           HD only (shorter side >= 800 px) → output\images\<BARCODE>\ (uncertain →
   │                           output\images\review\); smaller photos → links in LOW_RES_LINKS;
   │                           no HD photo at all → LINK_ONLY (retried next run)
   ▼
7. Report                      output\product_image_results.xlsx
```

---

## 4. The results

**Folders**
- `output\images\<PRODUCT ID>\…_1.png, _2 …` (no product id: the barcode): the photos (front, back, side …) as lossless PNG
  (`IMAGE_SAVE_FORMAT = "original"` in `config.py` keeps the shop's own JPG/WebP bytes). When the winning page is a
  listing page, the product's own page on that site is opened for its full gallery (only if it shows our code and no
  other variant / size).
- `output\images\review\<BARCODE>\`: matches a person should check before use.

**Excel report** (`output\product_image_results.xlsx`)
- **Results** sheet: one row per product, with `VERIFICATION_STATUS`, the image folder and number of photos,
  `SOURCE_LINK`, `TOP_LINK_1`–`TOP_LINK_3` (best source pages, also ones you can open by hand), and
  `MATCH_REASON` (why it was decided).
- **Links** sheet: every link found per product and what happened to it.

| Status | Meaning | What to do |
|---|---|---|
| **VERIFIED** | Proven: barcode or model code on the shop page and in the image | Use it |
| **LIKELY_MATCH** | Very probably right, but not proven by a code | Quick look |
| **REVIEW_REQUIRED** | Possible match (for example another pack size, or no proof), in `output\images\review\` | Check by hand |
| NO_MATCH / NO_IMAGE_CANDIDATES / NO_SEARCH_RESULTS | Nothing good enough was found online | Find manually; try `TOP_LINK_*` |
| SEARCH_FAILED | A search was blocked or failed | Retried automatically next run |
| LINK_ONLY (processing status) | Proven photo, but none is HD: no file, links in `LOW_RES_LINKS` | Retried automatically next run |

A test with one product of every category gave **9 of 11 VERIFIED** (all proven by barcode / code,
no vision AI needed), 1.2 minutes per product. Products that are not sold on any readable shop
(for example some chocolates) end as REVIEW or "not found": by design, no wrong photo is accepted.

---

## 5. Settings you may want to change (`config.py`)

| Setting | What it does |
|---|---|
| `USE_UNDETECTED_CHROME` | `True`: undetected-chromedriver (default); `False`: plain Selenium Chrome |
| `SEARCH_DELAY` | random pause before each search (larger = fewer robot checks, slower) |
| `VISION_MODE` | `"fallback"` (default): vision AI only as last check; `"off"`: never (faster) |
| `PAGE_READER_ENABLED` | the text AI that reads pages and picks photos |
| `OFFICIAL_SITES_FILE` | `data\Official_Brand_Worldwide_Websites.xlsx`: brand name + official website per row (several rows for regional sites). Read on every run, so add rows to the file, not to config. These sites rank first, and the category 'official site' query uses the first one |
| `TRUSTED_DOMAINS` | extra trusted shops per brand (ranked first, after the official sites) |
| `GALLERY_MAX_IMAGES` | most photos saved per product (12) |
| `GALLERY_SKIP_BLOCKS` / `GALLERY_PRODUCT_BLOCKS` | page blocks whose images are never this product's photos (related / recommended / menu …) and the product's own photo area |
| `FUZZY_MATCH_MIN` / `FUZZY_OTHER_MAX` | fuzzy name matching of an image's alt text or file name: ≥ 60 % of the product's key words = this product; a real product name with < 25 % = another product (accents ignored, small typos pass) |
| `BARCODE_QUERY` | `"first"`: search the barcode first, then the description |
| `DDF_LLM_CLASSIFY` | Ollama places the products the rules can't (`DDF_LLM_MIN_CONF`, default 60) |
| `CATEGORY_QUERIES_MODE` | `"primary"` (default): barcode first, then the category queries, then the older queries; `"fallback"`: category queries only when the others aren't enough; `"always"`; `"off"` |
| `DDF_RULES_FILE` | `data\CATEGORY_SEARCH_RULES.py`: one rule block per prompt in `data\CATEGORY_SEARCH_QUERY_PROMPTS.py`, with the same names. Each block has the type word, image word (`"watch"`, `"dial"`), the attributes to put in the query (perfume concentration, lipstick shade, watch size + dial, phone storage, game platform, wine vintage …) and the prompt's section 7 as `exclude` / `conflicts` / `strict` regexes. Edit this file to tune a category. |
| `DDF_EXCLUSIONS` | section 7: search results that break the rules (a tester, a review, EDT for an EDP, another vintage or GB size) are pushed to the bottom (`DDF_EXCLUDE_FACTOR`) |
| `ONLY_WITH_TEMPLATE` | `True` (default): only products whose Template label has a file in `data\DDF_Templates` are run; the others show `NO_TEMPLATE` in the report. `--all` runs everything |

**Hard-coded word lists** (kept together in `src\temporary_rules.py`, sections 10 and 11, to be improved later):

| List | What it does |
|---|---|
| `TEMPLATE_ALIASES` | input Template labels (`Perfume`, `Lotion`, `Case` …) → DDF category |
| `TEMPLATE_FILE_ALIASES` | input labels → template file (`Perfume` → Perfume & Cologne, `Case` → Mobile Phone Cases …) |
| `MULTIWORD_BRANDS` | brands of more than one word (`PRETTY MISS`, `LE LABO`, `E ARDEN` …); `python tools\brand_candidates.py` suggests new ones |
| `BRAND_SEARCH_NAMES` | how a brand is written in a search (`E ARDEN` → Elizabeth Arden, `VS` → Victoria's Secret, `D&G` → Dolce & Gabbana) |
| `DESC_REWRITES` | shop notations rewritten before reading (`EP2016` → `2016`) |

**Shop shorthand** of each category (`DEO RO` → deodorant roll-on, `ST EMILION GC` → Saint Emilion grand cru,
`SLV` → silver) is in the `"abbrev"` part of that category's block in `data\CATEGORY_SEARCH_RULES.py`.
After changing queries or rules, check them offline: `python tools\query_report.py` (per template: size codes,
Excel junk, vague brands, shorthand left, queries per product; `--only Wine --examples 5` shows real queries).

---

## 5a. The easy way: double-click `START.bat`

`START.bat` (in the project folder) works on any Windows PC:
- **First time:** it creates the Python environment and installs the packages, starts Ollama and downloads the local AI model (if Ollama is installed), and checks Chrome and the Groq key.
- **Every time:** it opens the app in your browser at **http://localhost:8501**. Keep its window open while you work; close it to stop.

In the app:
1. Upload a product file (or use `input\ddf_input.xlsx`).
2. Choose how to pick products: **Test sample** (a total, default 100, spread evenly over all chosen templates; products not searched yet come first) or **Per template** (the same number from each). Then choose templates, the models for empty cells (local, Groq), and whether to run the image search first.
3. Press **Run**. Products go one by one, and each one shows its image, the filled compulsory cells, and where every value came from.
4. Download the filled templates and the review sheet.

You need Python 3.11 (python.org, tick "Add python.exe to PATH"), Google Chrome, and for the local AI Ollama (ollama.com). The Groq key goes in `.env` as `GROQ_API_KEY=...`.

## 5b. Filling the DDF templates

**Which template:** the input's `Template` column. A file without it (like `input\products.xlsx`) gets the template
from the description (`TEMPLATE_DESC_RULES` in `src\temporary_rules.py`); products no template fits (clothing, rings, batteries ...)
show `NO_TEMPLATE` and are not searched.

**Empty compulsory cells** are highlighted light red (with a comment) in `output\templates\*.xlsx`: nothing on a page
of this exact product states them, so a person fills them.

**Gemini (optional backup):** `GEMINI_API_KEY=...` in `.env`. It is used only when Groq is used up or fails.

**Paid Google key and its hard limit (Rs 150):** put it in `.env` as `paid_gkey=...` (or `GEMINI_PAID_API_KEY=...`). The other Google keys
count as free. Free keys are used first, the paid key when they are used up (`GEMINI_KEY_ORDER`). Before every paid
call the program checks the call's worst case against `PAID_SPEND_LIMIT_INR` (150): past it, NO paid request is sent
(Groq answers instead, free) until you reset. Google bills tokens (input, cheaper cached input, output + thinking)
plus each Google Search request; prices are `MODEL_PRICES_USD_PER_M` and `USD_TO_INR` in `config.py`.
```bat
python tools\api_spend.py --show                 spent / limit / left, the last calls, cost per product
python tools\api_spend.py --reset --limit 150    after raising or renewing the limit in Google: count from 0 again
```
Logs: `output\logs\token_usage.csv` (one row per model call: tokens in / cached / out / thinking, searches, Rs, spent,
left) and `output\logs\token_cost_per_product.csv` (per product per run). The console shows one `[google]` line per
call (`GEMINI_VERBOSE`); the web page's Live run shows the spend. Google has no "balance left" for an API key, so this
count is the balance: compare it now and then with the usage page in the Google console, and set a budget alert there.

**Groq keys:** `GROQ_API_KEY=gsk_...` in `.env`, more as `GROQ_API_KEY_2=`, `GROQ_API_KEY_3=` ... When one key reaches its
daily limit the next one is used. Groq's limits are per ACCOUNT, so extra keys help only when they come from other
Groq accounts. One Groq request per product asks every empty column (about 1,000-1,700 tokens per product).

**Information pages first.** For each product the run keeps its **3 best information pages**: pages of *this* product (same checks as the images), chosen from the links the search already found, with no new search. It saves them as one small clean record per product, keyed by barcode, or by ITEM id when the barcode is missing. New runs do this by themselves (`INFO_COLLECT`). For products searched before, run:
```bat
python src\collect_info.py                 plain web requests only, no browser
python tools\prune_page_cache.py           shows saved pages no product needs any more (--apply deletes them)
```

After the image search has run, fill each product's template:
```bat
python src\fill_templates.py                       every product with a template
python src\fill_templates.py --template Watches --limit 20
python src\fill_templates.py --llm groq            models for the cells rules leave empty: "local,groq" (default), local, groq, "" = rules only
```
Each compulsory (coloured) cell is filled from the cheapest source first:
1. **Known already:** GTIN, category id, status (Draft), brand, description, barcode type, target market (World), front image file name.
2. **Our description:** `MQ` = men's quartz, `BLKDL` = black dial, `41MM`, `BLKLTHRSTRP` = black leather strap, `EDP 100ML` = Eau de Parfum 100 ml.
3. **The saved product pages**, only when the page is this exact product: product data, spec tables, gender in the title, "Swiss Made" / "Made in …".
4. **A model** (local Ollama, then Groq) for what is still empty. It must quote the page text that states the value, or the value is not used.
5. **Template search** (watches first, `GAP_SEARCH_TEMPLATES`): compulsory cells still empty -> at most 2 more searches written from the
   template (the brand site first, then `"<code>" <brand> <empty column names>`); new pages that prove the product (brand page first, up to
   6 information pages for watches) are added and the template is filled again with the same checks. For products searched before:
   `python src\collect_info.py --search --template Watches` (visible Chrome).

**Optional (not coloured) columns** are filled too from the same checked sources (`TEMPLATE_FILL_OPTIONAL`), except our own business data, packaging and contact columns (`TEMPLATE_OPTIONAL_SKIP`); the models may be asked for a few of them (`TEMPLATE_LLM_OPTIONAL`).
**Wine:** the brand is the estate's name from the page or the description (`Chateau Lafite Rothschild`, never just `Chateau`); an appellation in the description gives Region / Sub region / country (`WINE_APPELLATION_REGION`, `WINE_REGION_COUNTRY`); pages of a second wine (Chapelle d'Ausone for Ausone) or another bottle (double magnum) are not used (`WINE_IDENTITY_WORDS`, `WINE_OTHER_BOTTLE_WORDS`); German / French page labels and values are understood (`Alkoholgehalt: 13,5% vol`, `Geschmacksrichtung: trocken` = Dry, `FACT_VALUE_WORDS`).
**Evidence:** every filled cell names the file or page it came from (`SOURCE (file / page)`: the page URL, or `input file: ITEM_DESC`) and the line that proves it (`EVIDENCE`), in `template_review.xlsx` and in the **Evidence** sheet of a sample's `OVERVIEW.xlsx`. A model answer is kept only when its quoted line states the value (numbers included).
Fast run from saved pages only (no browser): `python src\run_sample.py --total 100 --no-search --llm groq` (takes only products searched before).
Nothing is guessed: country of origin, for example, is filled only when a page states it (or, for wine, the appellation fixes it). Check `output\template_review.xlsx`: the **Coverage** sheet gives the filled share per template, and the **Values** sheet gives every cell with its source, or EMPTY.
The local model is slow on this PC (about 2 minutes per product); Groq takes a few seconds. Settings: `TEMPLATE_STATUS`, `TEMPLATE_TARGET_MARKETS`, `TEMPLATE_LLM`, `GROQ_MODEL`, `GROQ_MAX_CALLS_PER_RUN`, `TEMPLATE_FIELD_SYNONYMS` (page labels for a column), all in `config.py`.

## 6. Tools and troubleshooting

| Problem | Fix |
|---|---|
| "Another run is already active" | Wait for it or stop it (Ctrl+C in its window) |
| Chrome does not start | Close other Chrome windows using `cache\chrome_profile`; ChromeDriver must match Chrome's version |
| `WinError 4551 … Application Control policy` | Windows Smart App Control blocks the patched `cache\uc_chromedriver.exe`. The run falls back to plain Selenium with the signed `chromedriver.exe` on its own; set `USE_UNDETECTED_CHROME = False` to skip the failed attempt |
| "Local vision model unavailable" | Start Ollama; `ollama pull qwen2.5vl:3b` |
| Excel report locked | Close the Excel file, then `python src\main.py --report-only` |
| Many SEARCH_FAILED | Engines are resting after robot checks; leave it running or rerun later |
| Wrong photos from old runs | `python tools\audit_galleries.py` (list) / `--apply` (move them out) |

**Project files**
```
config.py                       all settings
input\ddf_input.xlsx            your product list
data\                           categories (search_quries.py), prompts, search rules, DDF templates
src\main.py                     runs everything (start here)
src\ddf_product_category_mapper.py   category check -> output\ddf_input_categorized.xlsx
src\search_queries\             description -> brand, codes, size, variant; DDF category; search queries
src\search_engines\             Ecosia + Google in one visible Chrome
src\image_search\               the run: pages, photo checks, downloads (main.py starts it)
src\template_filling\           DDF template filling (rules -> Groq -> checked answers)
src\storage\                    cache database, input reader, Excel report
src\temporary_rules.py          hard-coded product rules and word lists (temporary, kept together)
tools\                          helper tools (query quality, brand candidates, reports, cache clearing, gallery audit)
tests\tests_smoke_offline.py    offline test
output\                         everything a run makes: images\, templates\, logs\, the Excel reports
cache\                          saved searches and pages, resume state (kept between runs)
docs\README_DETAILED.md         full technical description
_archive\<date>\                old data moved out of the way (old cache, images, logs, output)
```
