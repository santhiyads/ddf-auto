# System design: product images + DDF template filling (Watches, stable process)

Status: 2026-12-07, branch `feature/watch-search`. Watches is the reference category; Perfume comes next and
reuses this design. This document describes the process as it runs NOW, with real examples from the
test on the watches already delivered to the client.

---

## 1. What the system does

**Input:** one Excel row per product: `ITEM`, `BARCODE`, `ITEM_DESC` (and optionally a template label).

**Output:**

| File | What it holds |
|---|---|
| `output/images/<ITEM>_<BARCODE>/…_01.png …` | Verified HD photos of exactly this product. |
| `output/templates/Watches.xlsx` | A copy of the DDF template, filled with **codes** (e.g. `US`, `1415`, `b`). |
| `output/template_review.xlsx` | Every value with its column, source, method and the quote that proves it. |
| `output/status_summary.xlsx` | Per product: image found? compulsory cells filled X/Y? which are empty? |

**Core rule:** nothing is guessed.
- **A photo** is saved only with hard evidence (the barcode or model code on the page and tied to the image).
- **A template value** needs a checked source: a page line, the description, or a written rule.

---

## 2. End-to-end workflow

```
input xlsx
   |
   v
[1] read + classify          storage/read_input.py, search_queries/ddf_classify.py
   |   ITEM_DESC -> brand, model code, size, colours; DDF template (Watches)
   v
[2] image search             image_search/run.py -> product_search.App.process_product
   |   Ecosia -> Google (visible Chrome), barcode query first, brand site first
   |   rank_links -> page_reader/page_images -> verify_image (rules -> alt text -> LLM -> vision)
   |   VERIFIED photos -> output/images ; pages saved in cache/product_pages
   v
[3] information pages        template_filling/info_pages.py
   |   best 6 pages of THIS product (identity gate: our barcode/code, no other model/size/colour)
   |   English only: a foreign page -> its hreflang English version, else skipped
   |   saved: cache/product_info/<KEY>.json
   v
[4] rules (no model)         template_filling/fill_by_rules.py
   |   known columns (GTIN, brand, barcode type, category, status, target market)
   |   description (dial colour, size 42MM, movement, strap material - colour words are not materials)
   |   Watches brand rules: country = brand's home country; gender = model-code prefix
   |   page facts ('Case material: Stainless steel'), page titles
   v
[5] Ollama per product       template_filling/fill_by_model.py (profile "local", qwen2.5:3b)
   |   ONCE per product: empty fields in groups of 4, only lines about them, from the CACHED pages
   v
[6] template search          template_filling/gap_search.py  (compulsory cells still empty)
   |   round 1: '<code> site:<brand site>' (skipped when the brand page is already read)
   |   round 2: one direct question per missing field, Ecosia/Google, max 4, stops early
   |   a brand page that refuses plain download (403) -> at most 1 English page per product
   |   opened in the visible Chrome; new pages -> identity gate -> RULES again (no model call)
   v
[7] Gemini batch             template_filling/batch_fill.py (profile "gemini_batch")
   |   every 10 products ONE call for all their still-empty fields
   |   failure -> halves -> Groq per product (fallback)
   v
[8] answer check (Python)    template_filling/answer_checks.accept_answer
   |   the quoted line must belong to THIS product and must state the value; else dropped
   v
[9] write                    write_files.py, storage/status_summary.py
       Watches.xlsx (codes via template_file.encode_value), template_review.xlsx, status_summary.xlsx
```

**Run commands** (from the project root, in your own terminal):

| Command | What it runs |
|---|---|
| `RUN_DELIVERED_TEST.bat` | Photos + template, delivered watches. |
| `.venv\Scripts\python.exe src\main.py --input <file.xlsx>` | Photos + template, any input. |
| `.venv\Scripts\python.exe src\fill_templates.py --input <file.xlsx> --template Watches --searched-only` | Template only, from the cache (no browser). |

---

## 3. Sources: where every value comes from

| Order | Source | How it is obtained | Example (Fossil ES5490) |
|---|---|---|---|
| 1 | Input row | the Excel file | GTIN `4064092408409`, brand `Fossil` |
| 2 | Template rules | fixed values | category `5759`, status `d`, target markets `WOR` |
| 3 | Barcode | length + check digit | 13 digits -> EAN-13 -> `b` |
| 4 | Description | `item_description` + `temporary_rules` | `27mm` -> Case Size 27 / Millimeters |
| 5 | Watch brand rules | `temporary_rules.BRAND_COUNTRY`, `WATCH_GENDER_BY_CODE` | Fossil -> `US`; `ES` -> Women's `1415` |
| 6 | Page facts | spec tables / JSON-LD of identity-checked pages | `Case Shape: Round`, `Band material: Stainless steel` |
| 8 | Template search | Ecosia/Google questions; brand page in Chrome | `what is the dial finish of the Fossil ES5490 watch` |
| 7 | Ollama | reads numbered lines of the cached pages | `[12] Case Shape: Round` -> Watch Case Round |
| 9 | Gemini batch | the same numbered lines, 10 products per call | `[5] Display Type: Analog` -> Dial Function Analog |

**Page records.**
- Each kept page is saved as facts + title + description in `cache/product_info/<KEY>.json`.
- `tools/show_sources.py <BARCODE>` prints the exact numbered lines last sent to a model.

---

## 4. LLM inputs and outputs

### 4.1 Settings per model (`config.LLM_PROFILES`)

| Parameter | `local` (Ollama) | `gemini_batch` | `groq` (fallback) |
|---|---|---|---|
| model | `qwen2.5:3b` (`TEMPLATE_LLM_LOCAL_MODEL`) | `gemini-3.5-flash-lite`, then `GEMINI_MODEL`, then backups | `GROQ_MODEL` |
| fields per call | 4 | all | all |
| products per call | 1 | 10 (`TEMPLATE_BATCH_SIZE`) | 1 |
| source characters | 2,500 | 9,000 per product | 9,000 |
| facts per page | 10 | 40 | 40 |
| only lines about the asked fields | yes | no | no |
| examples (earlier correct answers) | 2 | 0 | 4 |
| max answer tokens | 400 | 16,000 | `GROQ_MAX_COMPLETION_TOKENS` |
| temperature | 0 | 0 | 0 |
| timeout | 240 s | 180 s | `GROQ_TIMEOUT` |
| answer shape | JSON (format=json) | `responseSchema` enforced | JSON |
| system prompt | `data/prompt/common/system_ollama.txt` | `system_gemini_batch.txt` | `common_system_prompt.txt` |

**Translation.** Translating foreign lines is Groq only, never Ollama (user decision). It is rarely needed now, because foreign pages are read through their English version or skipped.

### 4.2 System prompts (`data/prompt/common/`)

**Ollama** (`ollama_system.txt`):
```
You fill product catalogue fields from the numbered SOURCES only.
Answer JSON only. For each field give the value and the number of the line that states it.
If no line states a field, give value "" and line 0. Never guess and never use outside knowledge.
```

**Gemini batch** (`gemini_batch_system.txt`):
```
You extract catalogue data for SEVERAL products at once and answer in JSON only.
Each PRODUCT block has its own numbered SOURCES ([1], [2] ...): answer a product ONLY from its own block.
A value must be stated in one of that product's lines; "l" is the number of that line in that block.
A field no line states is left out.
Never use outside knowledge, never copy a value from another product.
```

### 4.3 Developer (user) prompt

The field lines come from `data/template_prompts/Watches.py`. Each column has an `ask` text and the template's own allowed values (`one of: ...`). They are built by `fill_by_model.field_lines`.

**Per product (Ollama / Groq)**, from `fill_by_model.build_prompt`:
```
Fill these fields for THIS product from SOURCES only; no outside knowledge. Not stated -> value "".
line = the number [n] of the source line that states the value. 'one of' -> that exact value.
Numbers with their unit as written (42 mm, 100 ml).
PRODUCT: Fossil Machine Black Dial 41mm FS6185 Gunmetal
FIELDS:
- Watch Case one of: Cushion|Octagon|Oval|Rectangle|Round|Square|Tonneau (shape of the case as stated)
- Dial Finish (dial texture/treatment (Sunray, Brushed, Mother-Of-Pearl, Textured) only if a source names it)
...
SOURCES:
[12] Case Shape: Round
...
JSON: {"fields":{"<field>":{"value":"","line":0}}}
```

**Gemini batch (10 products)**, from `batch_fill.build_batch_prompt`. This is a real excerpt from the delivered-watch test:
```
Fill the MISSING fields of every PRODUCT from that product's own SOURCES only; no outside knowledge.
A field no line states is left out.
l = the number [n] of the line in THAT product's SOURCES. 'one of' -> that exact value. ...

FIELDS (Watches):                                  <- once per template
- Gender one of: Children|Men's|Unisex|Women's (who it is for, as stated)
- Dial Function one of: Analog|Chronograph|Digital
- Water Resistant (Yes/No) (Yes only if stated; No only if the page says not; otherwise empty)
...

=== PRODUCT 1 (Watches): Fossil Machine Black Dial 41mm FS6185 Gunmetal
MISSING: Dial Finish | Strap Type | Water Resistant | Water Resistance Value | Date Display | Dial Function ...
SOURCES:
[1] hollandwatchgroup.com | Fossil FS6185 Machine Watch • EAN: 4064092409444
[2] Water Resistance: 5 Bar (Shower)
[5] Display Type: Analog
[12] Case Shape: Round
[24] Date: Window
...
=== PRODUCT 2 (Watches): ...

Answer ONLY the fields a line of THAT product states: f = field, v = value, l = its line number in THAT
product's SOURCES (a value without its line is thrown away), n = product number.
JSON: {"p":[{"n":1,"a":[{"f":"Dial Color","v":"Blue","l":4}, ...]}, {"n":2,"a":[...]}]}
```

### 4.4 Source lines (what the model reads)

`fill_by_model.source_text` builds the lines:
- per page, a header line (`site | title`), then its facts (`Label: value`), then description sentences;
- no shop sentences (shipping, price), no repeated lines, never cut mid-word;
- market facts such as `Country: US` (the country the shop sells to) may appear, but are never accepted as origin.

### 4.5 Output and the check

The model's output, e.g. Gemini (`responseSchema` enforced):
```json
{"p":[{"n":1,"a":[{"f":"Dial Function","v":"Analog","l":5},{"f":"Water Resistance Value","v":"5 Bar","l":2}]}]}
```

The Python check (`answer_checks.accept_answer`), for every answer:
1. The line number exists in THIS product's lines (a line from another product never counts).
2. The line states the value: the text, a number with its unit, a colour or material word, a country.
3. Column-specific checks:
   - finish words only for finish columns;
   - no "splash" for Water Proof;
   - a size is never taken from a dimension list ("42.5 × 28.5 × 6.7 mm");
   - market countries are not origin.
4. The value is encoded with the template's own code sheet (`template_file.encode_value`). If it can't be coded, it is written as `''`.

Accepted values go into `template_review.xlsx`, e.g.:
`Dial Function | Analog | llm-gemini | hollandwatchgroup.com | "Display Type: Analog"`.

Every prompt and answer is logged:
- `output/logs/prompts/<run>/batch_<n>__gemini.txt`;
- one file per product.

---

## 5. Efficiency (free-tier limits)

| Step | Cost |
|---|---|
| Image search | Ecosia/Google in the visible Chrome: no tokens. Stops at the first VERIFIED page. |
| Rules, brand rules, template search | No tokens. |
| Ollama | Local, free; about 5-20 s per product with `qwen2.5:3b`. |
| Gemini | 1 call per 10 products. 14 delivered watches: 2 calls, 11k tokens in + 6.8k out, 14 s. |
| Saved answers | Each product's answer is saved (`cache.sqlite`, `llm_checks`). A re-run with the same lines costs 0 calls. |
| Fallbacks | Cut-off answer -> the two halves are asked again. Gemini down -> Groq one product at a time. |

---

## 6. Watches-specific rules (`src/temporary_rules.py`)

All of these are temporary and hard-coded, kept together for the user to edit:

| Rule | Where |
|---|---|
| Country of origin = the brand's home country | `BRAND_COUNTRY`; Watches only, wins over a page's "Made in" (the client's rule) |
| Gender from the model-code prefix, when no page states it | `WATCH_GENDER_BY_CODE` (Fossil ES/FS, Skagen SKW) |
| Metal words in a name are colours, not materials | `description_for_material` (18K / karat / solid = real metal) |
| Search questions per missing field | `SEARCH_QUESTIONS` |
| Watch shorthand | `WATCH_COLOURS`, `split_watch_token`, `watch_gender_and_movement` |
| Finish, splash and market-country rules | `FINISH_WORDS`, `SPLASH_WORDS`, `is_shop_market_fact` |

---

## 7. Configuration you will touch (`config.py`)

| Setting | Now | Meaning |
|---|---|---|
| `TEMPLATE_LLM` | `"local,gemini-batch"` | Ollama per product, then the Gemini batch |
| `TEMPLATE_LLM_LOCAL_MODEL` | `"qwen2.5:3b"` | The Ollama text model |
| `TEMPLATE_BATCH_SIZE` | 10 | Products per Gemini call |
| `TEMPLATE_BATCH_FALLBACK` | `"groq"` | When Gemini fails |
| `GAP_SEARCH_TEMPLATES` | `("Watches",)` | Templates that get the template search |
| `GAP_SEARCH_ENGINE` | `"browser"` | Ecosia/Google only, no API search |
| `GAP_SEARCH_BROWSER_QUESTIONS` | 4 | Questions per product (one per missing field) |
| `BRAND_PAGE_IN_BROWSER` | True | Blocked brand page -> opened once in Chrome (a robot check is never solved) |
| `ENGLISH_PAGES_ONLY` | True | Foreign page -> its English version, or skipped |

---

## 8. Results on the client-delivered watches (14 searched so far)

| Version | Same as delivery (both filled) | Gemini time | Notes |
|---|---|---|---|
| Live run 2026-12-06 | 63% | 9 min (cut off, halves) | Gold read as material |
| + metal-colour fix, flash-lite, 10 per call | 69% | 14 s | 2 calls, no fallback |
| + brand country + gender rules + Ollama first | see the latest test | - | Compulsory empty: only Dial Finish / Watch Case left without a source |

---

## 9. How to add the next category (Perfume)

1. **Check the template.** Confirm that `data/template_prompts/Perfume & Cologne.py` exists (`tools/make_template_prompts.py`) and tune the `ask` texts of its compulsory columns.
2. **Add the rules** to `temporary_rules.py`:
   - description shorthand (EDP/EDT/EDC, ml sizes, gender words);
   - brand -> country if the client uses that rule;
   - search questions for its compulsory fields.
3. **Turn on the search:** add `"Perfume & Cologne"` to `GAP_SEARCH_TEMPLATES` (and to `WATCH_BRAND_RULE_TEMPLATES`-style lists only if the same client rules apply).
4. **Test.**
   - Run 10 products and compare with any delivered perfume records (the `compare_delivered` approach).
   - Fix rules first, and the model prompts only after that.
   - Keep `tests/tests_smoke_offline.py` green.

---

## 10. Future milestones

| # | Milestone | State |
|---|---|---|
| M0 | Watch fixes, 40-watch test, tag `watch-stable-1` | Done |
| M3 | One profile per model (`LLM_PROFILES`) | Done |
| E | Gemini batch, browser-only template search, English pages, brand rules | Done (this version) |
| M1 | Separate info-collection job (pages without the photo search) | Pending |
| M2 | LLM log + `llm_efficiency.xlsx` (calls, tokens, accepted values per model) | Pending |
| M4 | "100% sure" review sheet: page conflicts (Seiko Japan vs China), values to check | Pending |
| M5 | Ollama bench: measure accepted values per model; replace Groq if good enough | Pending |
| M6 | Watermark check on saved photos | Pending |
| P1 | Perfume & Cologne: rules, questions, delivered-record comparison | Next |
| D1 | Dial Finish / Watch Case: measure what the brand page in Chrome adds | Next live run |
