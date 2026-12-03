# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A Windows-only Python 3.11 pipeline with two stages:
1. **Image search** (`src/main.py`). For each barcode in an Excel list it searches Ecosia and then Google in a visible Chrome, opens the shop pages with plain `requests`, proves each photo shows this exact product, and saves the photos to `output/images/<ITEM>_<BARCODE>/`.
2. **DDF template filling** (`src/fill_templates.py`). It fills the template of each product's category (`data/DDF_Templates/<Template>.xlsx`) from checked sources only, and writes the results to `output/templates/` and `output/template_review.xlsx`.

`README.md` is the user guide. `docs/README_DETAILED.md` describes every source file, the workflow diagrams and the config reference. Read the relevant section there before changing a module.

## Commands

Run everything from the project root with the venv Python (`.venv\Scripts\python.exe`, or activate `.venv` first). There is no build step and no linter config.

```bat
python tests\tests_smoke_offline.py          :: the only test suite; must end with "SMOKE PASSED"
python src\main.py --limit 3                 :: image search on a few products
python src\main.py --item <BARCODE> --redo   :: one product, ignoring saved state
python src\main.py --per-category 1          :: one product of each category
python src\main.py --report-only             :: rebuild output\product_image_results.xlsx
python src\fill_templates.py --template Watches --limit 20 --llm groq
python src\run_sample.py --total 100 --no-search --llm groq   :: fill from cached pages only, no browser
python tools\query_report.py --only Wine --examples 5          :: offline check of generated queries
python tools\make_template_prompts.py        :: regenerate data/template_prompts/*.py
```

- The smoke test is one script, not pytest. It sandboxes `config` paths in a temp dir and fakes the search engines, HTTP and Ollama, so it runs offline. To test something narrower, add an assertion block to that script, or write a short throwaway script that uses the same `sys.path[:0] = [ROOT, ROOT/"src"]` setup.
- Modules import each other flat (`import config`, `from template_filling import fill_by_model`). Every entry script puts the project root and `src/` on `sys.path` itself, so run scripts by path, not with `python -m`.
- The user launches the app and long runs in their own terminal: `START.bat` starts the Streamlit UI (`src/frontend_app.py`, port 8501), and `RUN_ALL.bat` is the bulk-run menu. Give the user the command to run. Do not leave a background Streamlit or `main.py` running. Only one run can be active at a time, because of a lock in `image_search/run.acquire_run_lock`, and two runs would also break each other's Chrome profile.

## Architecture

**Config.** All settings live in `config.py`, each declared once with its comment; modules read `config.X` (no hidden `getattr` defaults). Tune behaviour there, not in the modules. Hard-coded product rules and word lists are in `src/temporary_rules.py`. Category-specific search behaviour is data:
- `data/CATEGORY_SEARCH_QUERY_PROMPTS.py` and `data/CATEGORY_SEARCH_RULES.py` share block names. The rules file holds the type and image words, the query attributes, the `abbrev` shorthand, and the `exclude`/`conflicts`/`strict` regexes.
- Brand official sites come from `data/Official_Brand_Worldwide_Websites.xlsx`, which is read on every run.

**Image search flow** (`src/main.py` is a thin entry point; the run is in `src/image_search/`, whose `__init__.py` lists the modules in run order: `run.main` -> `product_search.App.process_product` -> `page_scan.PageScan.scan_pages`):
- `src/search_queries/` (`item_description`, `item_shorthand`, `ddf_classify`, `category_search`, `query_list`; its `__init__.py` shows the flow) parse `ITEM_DESC` into brand, model code, size and variant, and assign a DDF category: Template label, then aliases, then description rules, then an Ollama fallback.
- `src/search_engines/`: `ecosia_search` and `google_search` (both subclass `search_base.BaseSearch`, driven by `browser_session`) run one query at a time, barcode first. The search stops as soon as a page gives a VERIFIED result.
- In `image_search/`: `rank_links` scores the links, `page_reader` and `page_images` read the pages, and `verify_image` decides on each image, cheapest check first: rules (barcode or model code on the page and in the image name), then image alt/name text (`fuzzy`), then the page ceiling, then the text LLM, then the vision LLM as the last resort (`VISION_MODE`).
- `brand_sites` looks products up on brand sitemaps without any search engine.
- Brand site first (`BRAND_SITE_FIRST`): query 2 is `<code> site:<brand site>`; `rank_links` puts the brand's own page of this product (`brand_websites.is_brand_host` + code in the link) first; `search_queries/brand_site_learning` adds brand sites found in results to the official-sites Excel (column C "Added").
- After the winner, `page_scan._photos_from_more_pages` opens up to `EXTRA_PHOTO_PAGES` more proven pages until `PHOTO_TARGET` HD photos; files are HD only (`HD_ONLY`, `HQ_MIN_SIDE`), smaller photos go to `LOW_RES_LINKS`, no HD photo -> status `LINK_ONLY` (retried next run, template still filled).
- `download_image` saves the photos, and `storage/report` writes the report (`storage/`: also the cache database `cache.py` and the input reader `read_input.py`).

**Template filling.** The order is cheapest source first, and every value carries its source and evidence:
- Everything lives in `src/template_filling/` (its `__init__.py` shows the flow); hard-coded product rules (watch, wine, gender, origin, column synonyms, brand and category word lists, template aliases) are in `src/temporary_rules.py` on purpose - temporary, kept together.
- `template_file` parses a template: headers in row 2, guidance in row 3, compulsory columns marked by header colour, and the code sheets. Its `encode_value()` is the only authority for codes, so invalid values become `''`.
- `fill_by_rules.fill_by_rules` runs the known columns, then description rules, then page rules. Page rules only use pages that pass `page_facts.why_page_is_not_this_product`, which rejects pages with another barcode, size, variant or sibling model code.
- `fill_by_model.fill_empty_columns_with_models` asks local Ollama first, then Groq (with several keys `GROQ_API_KEY`, `_2`, …), then Gemini as a fallback. Models answer `{"value","line"}` against numbered source lines, and `answer_checks.accept_answer()` drops any answer whose quoted line doesn't state the value.
- `prompt_files` reads the per-template data files in `data/template_prompts/` with `ast.literal_eval`; they are never executed. Each file holds per-column instructions, the fill mode and the TITLE order. If a template has no file, the older behaviour is used.
- `write_files` copies the template (the original is never modified) and highlights compulsory cells left empty.
- `info_pages`/`src/collect_info.py` keep the 3 best information pages per product for filling (`INFO_PAGES_BY_TEMPLATE`: 6 for watches, brand page bonus).
- `gap_search` (templates in `GAP_SEARCH_TEMPLATES`): compulsory cells still empty -> at most 2 more searches (brand site, then code + empty column names), checked pages added, template filled again. `collect_info.py --search` does it for products searched earlier.
- Every prompt and answer is logged under `output/logs/prompts/<run>/`.

**State and cache.** `cache/cache.sqlite` holds the search cache, per-product resume records, image hashes, URL and LLM checks, and host health. Page HTML is in `cache/product_pages/` (gzip). The Chrome profile is in `cache/chrome_profile/`. Runs resume by skipping finished products. Use `tools/clear_product_cache.py <BARCODE> --yes` or `--redo` to reset one product. `tools/archive_run_data.py` moves old output to `_archive/` and deletes nothing.

## Rules that must hold

- Never solve, bypass or click CAPTCHAs (`nopecha_client.py` exists but must not be used for that). On a robot check, the engine rests with an exponential cooldown. Chrome is never headless.
- VERIFIED needs hard evidence: a barcode or model code on the page, plus the code in the image file name or a confident vision match. Uncertain matches go to `output/images/review/`. Never accept a wrong photo just to get a result.
- Fill nothing by guessing. A template value needs a checked source; a model answer needs a quote that states the value.
- Leave the template **Product ID** and **front face image** columns EMPTY, as in the samples in `data/DDF_Templates_Sample/`, which are the target output. ITEM is used only in report columns and photo names.
- Groq and Gemini are used for template filling only, and prompts are kept small because of the free-tier limits.
- `cache/` (including `cache.sqlite` and the Chrome profile) is tracked in git, and it changes with every run. Don't stage or commit it unless asked.
- `SERVER_SETUP.md` covers deployment on another Windows machine.
