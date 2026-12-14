# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A Windows-only Python 3.11 pipeline (Dubai Duty Free catalogue data) with two stages:
1. **Image search** (`src/main.py`). For each barcode in an Excel list it searches Ecosia and then Google in a visible Chrome, opens the shop pages with plain `requests`, proves each photo shows this exact product, and saves the photos to `output/images/<ITEM>/<ITEM>_1.png, _2 …` (no ITEM: the barcode).
2. **DDF template filling** (`src/fill_templates.py`, also run by `main.py` per product). It fills the template of each product's category (`data/DDF_Templates/<Template>.xlsx`) from checked sources only, and writes `output/templates/<Template>.xlsx`, `output/template_review.xlsx` (every value with its source and quote) and `output/status_summary.xlsx`.

Docs to read before changing a module:
- `README.md`: the user guide.
- `docs/README_DETAILED.md`: every source file, the workflow diagrams and the config reference.
- `docs/SYSTEM_DESIGN_WATCHES.md`: the current template flow, with the LLM inputs, prompts and outputs.

Watches is the reference category; Perfume is next.

## Commands

Run everything from the project root with the venv Python (`.venv\Scripts\python.exe`). Python has no build step and no linter config. The web page: `cd web && npm run typecheck` after editing `.ts`/`.tsx`, `npm run build` (tsc + vite -> `web/dist`).

```bat
python tests\tests_smoke_offline.py          :: the only test suite; must end with "SMOKE PASSED"
python src\main.py --limit 3                 :: image search + template on a few products
python src\main.py --input <file.xlsx>       :: a given input (resumes; --redo starts over)
python src\main.py --item <BARCODE> --redo   :: one product, ignoring saved state
python src\main.py --report-only             :: rebuild output\product_image_results.xlsx
python src\fill_templates.py --input <file.xlsx> --template Watches --searched-only   :: templates from cache, no browser
python src\collect_info.py --search --template Watches --items-file <list.txt>        :: re-collect pages + template search
python src\ddf_product_category_mapper.py [--use-llm]  :: stand-alone: categories of every input row -> output\ddf_input_categorized.xlsx
python tools\make_template_prompts.py        :: regenerate data/template_prompts/*.py
python tools\show_sources.py <BARCODE>       :: the numbered source lines a model last saw for a product
python tools\prompt_quality.py <prompt run> --replay [--delivered <client.xlsx>]   :: used / rejected / empty per field: saved answers re-checked with today's rules, no model call
python tools\make_delivery.py --input <file.xlsx> --template Watches   :: DELIVERY.bat: delivery\ folder, products in 6 groups by image / template (+ zip)
```

- **Logs:** `output/logs/run_<date>.log` (the run), `output/logs/timing.csv` (seconds per step), `output/logs/prompts/<run>/` + `prompts_index.csv` (every model question and answer; the `CHECKED` part says why a value was not used), `output/logs/token_usage.csv` + `token_cost_per_product.csv` (tokens and Rs per call / product, `template_filling/usage_ledger.py`).
- **Cost if paid** (user 2026-12-14): every free-key / Groq call is also priced as the paid Google key (`usage_ledger.cost_if_paid_inr`, `ESTIMATE_PAID_MODEL` for Groq): column `COST IF PAID INR` in token_usage.csv and token_cost_per_product.csv, and an 'IF PAID' line at the end of the run (Rs per product and per 1,000 products). An old CSV without the column is kept as `<name>_until_<date>.csv`.
- **Paid Google key:** `.env` `paid_gkey` (or `GEMINI_PAID_API_KEY`, `GEMINI_PAID_KEY_NAMES`); hard limit `PAID_SPEND_LIMIT_INR` (150), checked before every paid request (`usage_ledger.check_budget`, spend in `cache/api_spend.json`); `python tools\api_spend.py --show` / `--reset`. A model without a price in `MODEL_PRICES_USD_PER_M` is never called with the paid key.

- **The smoke test** is one script, not pytest. It sandboxes `config` paths in a temp dir and fakes the search engines, HTTP, Ollama, Groq and Gemini, so it runs offline. To test something narrower, add an assertion block to that script, or write a throwaway script with the same `sys.path[:0] = [ROOT, ROOT/"src"]` setup.
- **Offline re-fill:** to check a change against real data without a browser, copy `cache/` (minus `chrome_profile`) to a temp dir and point the `config` paths there (cache, output, logs). Then run `fill_templates.main` with `GAP_SEARCH = False`. Compare the result with the client-delivered records, e.g. `Watches_Delivered_to_client.xlsx` (58 Fossil/Longines/Skagen watches), whose input is `input\delivered-watch-input.xlsx`.
- **Imports are flat** (`import config`, `from template_filling import fill_by_model`). Every entry script puts the project root and `src/` on `sys.path` itself, so run scripts by path, not with `python -m`.
- **The user launches the app and long runs in their own terminal:**
  - `START_WEB.bat` starts the web app (port `WEB_PORT` 8600): FastAPI backend `src/web_api.py` + React/TypeScript page in `web/` (built to `web/dist` by the bat; `cd web && npm run dev` for development, port 5173, proxies `/api`). The run logic both front ends share is `src/run_service.py` (`RunJob`: one run in a server thread, the page polls `/api/run`). The server starts `main.py --run-id <run>` as a child: the child fills each product once and saves the result in the cache (`fill_product.save_result`); the server only reads it. `fill_product.start_run()` resets per-run state (model counters, prompt-file caches) because the server lives for days;
  - `START.bat` starts the Streamlit UI (`src/frontend_app.py`, port 8501);
  - `RUN_ALL.bat` is the bulk-run menu;
  - `RUN_WATCH_TEST.bat` and `RUN_DELIVERED_TEST.bat` are the watch tests.

  Give the user the command to run. Do not leave a background Streamlit or `main.py` running. Only one run can be active at a time (lock: `image_search/run.acquire_run_lock`, `cache/run.lock`); two runs would also break each other's Chrome profile.
- **Patching files from a shell heredoc** turns `\b` into a backspace byte and `\n` into a real newline inside Python source. Use the Edit tool for regex or escape code. Many files use CRLF line endings.

## Architecture

**Config.** All settings live in `config.py`, each declared once with its comment; modules read `config.X`, with no hidden defaults. Tune behaviour there, not in the modules.
- Hard-coded product rules and word lists are in `src/temporary_rules.py`, on purpose: temporary, kept together, edited by the user. The watch rules are in `src/watch_rules.py`, the perfume rules (Fragrance Type, Gender, glued sizes from the description) in `src/perfume_rules.py` (both re-exported by `temporary_rules`; they must not import it).
- Category-specific search behaviour is data: `data/CATEGORY_SEARCH_QUERY_PROMPTS.py` and `data/CATEGORY_SEARCH_RULES.py` share block names.
- Brand official sites come from `data/Official_Brand_Worldwide_Websites.xlsx`, read on every run. `search_queries/brand_site_learning` adds the sites it finds to it.

**Image search flow.** `src/image_search/__init__.py` lists the modules in run order: `run.main` → `product_search.App.process_product` → `page_scan.PageScan.scan_pages`.
- **`src/search_queries/`** parses `ITEM_DESC` into brand, model code, size and variant, and assigns a DDF category: Template label, then `TEMPLATE_ALIASES`, then description rules, then an Ollama fallback.
- **`src/search_engines/`:** `ecosia_search` and `google_search` (subclasses of `search_base.BaseSearch`, on `browser_session`) run one query at a time, barcode first, brand site query (`<code> site:<brand site>`) second. The search stops at the first VERIFIED page.
- **`image_search/`:** `rank_links` scores the links; `page_reader` and `page_images` read the pages; `verify_image` decides, cheapest check first (code rules → alt/name text → page ceiling → text LLM → vision LLM, `VISION_MODE`).
- **More photos:** after the winner, `page_scan._photos_from_more_pages` collects HD photos up to `PHOTO_TARGET` (`HD_ONLY`, `HQ_MIN_SIDE`); fewer than `MIN_HD_PHOTOS` (2) runs up to `MORE_PHOTO_SEARCHES` (2) more searches: after a VERIFIED photo, name + barcode first, no `site:` queries, no DDF article number (`temporary_rules.DDF_ARTICLE_NUMBER`) (`page_scan.photo_search_queries`); after a REVIEW photo, the next planned queries. A photo below HD never gets an AI check (`NO_AI_ON_SMALL_IMAGES`). `WATERMARK_CHECK` (off) asks the vision model about the main photo and swaps in a clean HD one; copies go to `images/watermarked/`. No HD photo gives status `LINK_ONLY`. A 429 site is skipped for `RETRY_429_REST_MINUTES` (10), no wait (`RETRY_429_WAIT` 0, `page_images.HOSTS_429`); shops that stamp their photos (`temporary_rules.WATERMARK_PHOTO_HOSTS`) give no photos; a brand page in Chrome gets `BRAND_PAGE_LOAD_TIMEOUT` (60 s).

**Template filling** (`src/template_filling/`; its `__init__.py` shows the flow). Cheapest source first, and every value carries its source, method and evidence. Per product, in `run.py` or `fill_product.fill_all_templates`:
1. **`info_pages`** keeps the best information pages of THIS product: at most 5 (`INFO_PAGES`), every template; fewer than `INFO_PAGES_MIN` (3) starts the gap search. They are saved readable in `cache/product_info/<KEY>.json`. Page text is cleaned first (`page_facts.clean_record`: CSS, phone and e-mail lines out); links scoring below `OPEN_MIN_RELEVANCE` are not opened.
   - **Page finder** (user 2026-12-14, `template_filling/page_finder.py`, `INFO_PAGE_FINDER`): fewer than `INFO_PAGES_MIN` pages after the cache and the photo search -> Groq browser_search lists this product's page addresses (one request, saved); we download and check them ourselves and keep only pages with our barcode or model code. Every template. Queries are tidied (`item_description.tidy_query`: no DDF number, no word twice).
   - Identity gate: `page_facts.why_page_is_not_this_product` rejects another barcode, size, variant or sibling code.
   - **Perfume identity** (`perfume_rules`, user 2026-12-13; Perfume only, never photos): without our barcode a page is this perfume when its title/heading/URL names the brand + every name word (`perfume_named`) and its title/URL names no other type, gender or edition (`perfume_conflict`); the online tool-text check uses the tool's URL + title (`online_answer.tool_title`). A page proven by name only gives no Size (online: `online_answer.is_size_column`; pages: `fill_product.drop_unproven_perfume_size` when our description names no size and no kept page shows our barcode). DDF's article number `9935\d{7}` is never a model code (`item_description.model_codes`).
   - `INFO_STRICT_TEMPLATES` (Perfume): a refused download uses up no try (`INFO_MAX_ATTEMPTS`), a page without facts or product text, or with score 0, is not kept. Pages with our barcode are chosen before pages matched by name (`_best_pages_one_per_site`). A brand page that refuses the download is opened once in the visible Chrome (`INFO_BRAND_PAGE_IN_BROWSER_TEMPLATES`, `info_pages.brand_page_in_browser`). Perfume is in `GAP_SEARCH_TEMPLATES`; without a model code its brand-site round searches the name (`GAP_SEARCH_BY_NAME_TEMPLATES`, `gap_search.name_site_query`). `status_summary.xlsx` column `PAGE_SOURCES`: '3 (2 barcode, 1 name; brand site)'.
   - **Other input product** (user 2026-12-14): a page whose TITLE names another perfume of the run's input file (`perfume_rules.other_input_product`, names stored by `read_input.read_products`) is not this product, even with our barcode (two shops listed All SZN's barcode as 'Dream Glaze'). A page matched by name must name us in its title or address, not only its heading. Titles never show DDF's article number and split a glued brand (`product_title.title_description`).
   - **Clean sources** (user 2026-12-14, `docs/prompt_log_review_2026-12-14.md`): foreign labels are read as English (`temporary_rules.FOREIGN_LABELS`, `page_facts.english_label`: 'Contenido neto' -> net content); shop lines (prices, delivery, stock: `SHOP_FACT_LABEL`) are dropped for every template; for `OTHER_PRODUCT_LINES_TEMPLATES` (perfume, make-up) also codes that are not ours, other barcodes and other brands (`page_facts.is_other_product_fact`; not watches: their mpn is often the watch's own reference). A model call is skipped when the sources name none of the asked fields (`fill_by_model.nothing_the_pages_can_fill`). Online logs end with a CHECKED part. 'SZN' also matches 'Season' (`perfume_rules.NAME_WORD_FORMS`).
   - **Fragrance Family** only from a line that states the family (`perfume_rules.FAMILY_STATEMENT`: 'Fragrance Family: …', '… is a Floral Woody fragrance'), never notes; family words -> options in `data/prompt/Perfume & Cologne/client_values.txt` (user 2026-12-14, Michael Edwards' Fragrance Wheel: Citrus/Aquatic/Green/Aromatic -> Fresh, Amber/Oriental -> Warm, spicy amber -> Warm & Spicy, Chypre -> Woody; `answer_checks.family_labels`; the models are told to copy an unlisted family word, `perfume_rules.FIELD_HINTS`).
   - **Family by rule** (`fill_product.family_from_pages`, user 2026-12-14): the stated family is read from the kept pages without the model ('Fragrance Family: Citrus', 'Scent: Aquatic' when the value is family words only, 'is a Floral fragrance'; `perfume_rules.family_statements`, `answer_checks.is_family_words`); brand site, then barcode pages, then name pages.
   - **Perfume Gender** (`fill_product.settle_perfume_gender`, user 2026-12-14): the brand's own site wins; pages that disagree without a brand page leave Gender EMPTY.
   - `FOREIGN_PAGES_WITH_BARCODE` (Perfume): a page not in English that shows our barcode is kept (exception to `ENGLISH_PAGES_ONLY`, user 2026-12-14). A known brand glued to the next word is split (`item_description.glued_brand`: 'ADIDASVIBES' -> Adidas).
   - **Foundations & Concealers** (`src/cosmetics_rules.py`, user 2026-12-14): the shade of the description (`shade_of`: NC35, 1N14, 7W, '110 Vanille Rose', 'Honey') is identity - without our barcode a page naming another shade or product type is rejected (`shade_conflict`), one naming brand + line + shade is ours (`shade_named`). Color = shade code + the brand's shade name from a page (`fill_product.shade_colour`, client sample '10N Light Medium'), else the description's; no shade in the description -> only a barcode page gives one. Size as Perfume (barcode page). Searches use the clean name ('Make Up For Ever Hd Skin Concealer 1N14', `query_list.shade_search_name`). Title (description column) in the user's library order Brand + Range + type + Shade Code + Shade Name + Size (`cosmetics_rules.shade_title`, `SHADE_TITLE_WITH_SIZE` = True: the user chose the library order with size, 2026-12-14, though the client's samples leave it out); a barcode page's 'Shade' fact gives Color when the description names none. **Eyeliner** (user 2026-12-14) uses the same shade rules (`cosmetics_rules.SHADE_TEMPLATES`): the shade number or name is the identity ('610 Versatile Chestnut'), a page naming another shade number or another make-up product (lip / brow pencil, kit, mascara: `TEMPLATE_CONFLICT_WORDS`) is not ours; the client's shorthand is expanded (`CATEGORY_ABBREV['cosmetics']`: INF, ART, CLR EXCSS GL PNL); small weights '1,4G' / '.35GM' are a size (`item_description._SMALL_WEIGHT`).
   - `ENGLISH_PAGES_ONLY`: a foreign page is read through its hreflang English version, or skipped.
2. **`fill_by_rules`:**
   - known columns: GTIN, brand, barcode type, fixed values;
   - description rules: metal words in a name are colours, not materials;
   - brand rules (`fill_brand_rules`): country of origin = the brand's **headquarters** country for every template but wine (`BRAND_COUNTRY`, then the evidence-backed `data/brand_headquarters.json`; a page's "Made in" is not used and models are not asked); gender from the model-code prefix, watches only (`WATCH_GENDER_BY_CODE`). These follow the client's delivered records.
   - page facts and page titles.
3. **`fill_by_model`** asks the per-product models of `TEMPLATE_LLM`. **`GROQ_ONLY = True`** (tests, user 2026-12-13): `TEMPLATE_LLM = "groq,online"`, no Gemini request at all (`model_providers.refuse_if_groq_only`, online 'gemini' -> Groq, no Groq -> Gemini fallback). Otherwise (default `"gemini,gemini-batch,online"` since 2026-12-10; the pages the gap search adds are read by the group call, not per product; the free Gemini keys read the pages, Groq's tokens go to online; `TEMPLATE_LLM_FALLBACK` is both ways, Gemini used up -> Groq (log: `Gemini key N at its quota`). Ollama is off since 2026-12-08, switch on with `--llm local,groq,online`, `--local-model`, `--ollama-url` or `TEMPLATE_LLM_LOCAL_URL`, or in the UI):
   - Ollama `qwen2.5:3b` reads ALL cached lines in chunks (`chunk_chars` 3,000, `source_chunks`), each chunk asked only the empty fields it names, at most `max_calls` per product. It runs on the CPU: about 1–3 minutes per product.
   - Gemini `gemini-3.5-flash-lite` (profile `gemini`, no thinking; busy -> `gemini-3.5-flash`, never the thinking `GEMINI_MODEL`) or Groq `gpt-oss-120b` reads all facts of all pages in one call (`all_lines`, 16,000 characters). A list answer `[{...}]` is read too.
4. **`gap_search`** (templates in `GAP_SEARCH_TEMPLATES`, `GAP_SEARCH_ENGINE = "browser"`): when compulsory cells are still empty, it searches Ecosia/Google again.
   - Round 1: the brand-site query.
   - Round 2: ONE question for all missing fields (`temporary_rules.SEARCH_QUESTION_ALL`); a field's own question (`SEARCH_QUESTIONS`) only when it is the last one missing; at most `GAP_SEARCH_BROWSER_QUESTIONS` (1). Every search risks a robot check.
   - A brand page refusing plain HTTP (fossil.com 403) is opened in the visible Chrome (`BRAND_PAGE_IN_BROWSER`, 1 English page per product).
   - New pages pass the identity gate; rules re-run on all pages, then Ollama + Groq read the NEW pages only. A filled cell is never emptied.
5. **Group steps** (`fill_product.finish_group`, products wait in `batch_fill.BatchQueue`):
   - `gemini-batch` (optional in `TEMPLATE_LLM`): ONE Gemini call per `TEMPLATE_BATCH_SIZE` products on the cached pages (`gemini-3.5-flash-lite`, short keys, halves retry, Groq fallback).
   - **`online_answer`** (`online`): the web, with evidence. The provider is asked at the start of every run (`--online groq|gemini|off`, `choose_provider`; never asked without a terminal, the UI passes it). Groq `browser_search`: one request per product, asked to open at most `ONLINE_MAX_PAGES` (2) pages, brand site first (a prompt instruction, not enforced; ~36k tokens a product before it). Gemini + Google Search: groups, needs a paid key (the 5 keys in `.env` are free: refused), falls back to Groq.
   - An online value is used only with a page URL + exact sentence that we find on that page (or in the page text the search tool fetched when the site blocks us), on this product's page; then `accept_answer`. Proven brand headquarters are saved to `data/brand_headquarters.json`.
   - Answers are saved per product, so a re-run costs nothing.
6. **Answer shapes** (`answer_models.py`, Pydantic): every model answer (field answers, the Gemini batch `p/n/a/f/v/l`, online items, marketing parts) and every token-log row is read through a Pydantic model; a broken item is dropped, the rest kept. The batch `ANSWER_SCHEMA` is generated from `BatchAnswer`. Shape only: the values are judged by the next step.
7. **`answer_checks.accept_answer`** drops any model answer whose quoted line isn't this product's or doesn't state the value. `template_file.encode_value()` is the only authority for codes: an invalid value becomes `''`.
8. **`write_files`** copies the template (the original is never modified) and highlights compulsory cells left empty. **Nothing found** (`fill_product.nothing_found`, user 2026-12-13, stricter 2026-12-14): no identity-checked information page and no value from a page (`page` / `llm-*` / `online`); a photo alone does not count (it is still delivered) -> the description-only values are dropped, no template row, no marketing, review METHOD `NOT FOUND` (delivery group 6); checked after the group steps and again before writing. `storage/status_summary` writes the per-product image/template status.

- **One approach per model:** `config.LLM_PROFILES` (via `llm_profiles.py`) sets, per provider:
  - model, fields per call, source characters, facts per page, examples, answer tokens, timeout;
  - the system prompt file in `data/prompt/common/` (all system prompts live there since 2026-12-11).
- **Per-template prompt files** in `data/template_prompts/<Template>.py` are read with `ast.literal_eval`, never executed. They hold per-column `ask` texts, the fill mode and the TITLE order.
- **The user's prompt folder** `data/prompt/` (`template_filling/prompt_folder.py`, used by the models in `PROMPT_FOLDER_PROFILES`, default Groq): `common/common_system_prompt.txt` is the system prompt; `<Template>/field_aware.txt` gives the field definitions and `<Template>/domain_knowledge.txt` the `[Field] fact` lines (only the asked fields' lines are sent). `rule_filled_fields.txt` is never sent, but its columns are never asked (`rule_filled_columns`). Each model has its own system prompt file (`common/system_ollama.txt`, `system_gemini_batch.txt`; Groq uses `common_system_prompt.txt`). The user writes these files; Claude reviews them one template at a time.
- **The user's prompt library** `data/DDF_92_Template_Prompt_Library_V1/` (`config.PROMPT_LIBRARY`): the user's web research for all 92 templates (`NN - <Template>/`: `Reference_1-10.md` = the research, incl. the "Where fields appear on websites" label table). For a template without its own `data/prompt/<Template>/field_aware.txt` / `domain_knowledge.txt`, the library's `Context_Aware_Fields.txt` / `Domain_Knowledge.txt` are used, per file (Watches keeps its own). `PROMPT_LIBRARY_SKIP` leaves out the country (HQ rule) and marketing lines; repeated columns are matched by Excel letter (`Width Value [AK]`). More than `PROMPT_MAX_FIELDS_PER_CALL` (40) asked fields -> several calls. The research's "Likely source labels" become page labels of that column for the free rules (`prompt_folder.website_labels`, `value_matching.library_labels`): only labels naming ONE column, not a section word (`PROMPT_LIBRARY_LABEL_STOP`) and not one of the column's options. The prompt log names the source of both files. It is the source of truth for per-template prompt text: use it, don't regenerate it. Committed with the user's OK (2026-12-11).
- **Product Marketing is written** last per product (`write_marketing.py`, `MARKETING_WRITER = "gemini,groq"`: the first of the run's models writes, its fallback when it fails; Gemini writes `MARKETING_GROUP_SIZE` (10) products in one call, each text checked alone): 2-4 sentences from the verified values + page descriptions under the rules in `data/prompt/common/marketing_sentences`. Every colour, material and number in the text must be in that information, else the cell stays EMPTY with a note. It is never extracted, searched or copied from a page (`WRITTEN_COLUMNS`), and without Gemini or Groq in the run it stays empty.
- **Translation** of stray foreign lines is Groq only (`translate_sources`), never Ollama.
- **Every prompt and answer is logged** under `output/logs/prompts/<run>/`, including `batch_<n>__gemini.txt` and `online_<n>__<provider>.txt`.

**State and cache.**
- `cache/cache.sqlite`: the search cache, per-product resume records, image hashes, URL/LLM checks (saved model answers) and host health.
- `cache/product_pages/`: page HTML (gzip), with `index.csv`.
- `cache/chrome_profile/`: the Chrome profile.
- **Resume:** runs skip finished products. `tools/clear_product_cache.py <BARCODE> --yes` or `--redo` resets one product.
- **Archiving:** `tools/archive_run_data.py` moves old output to `_archive/` and deletes nothing.

## Rules that must hold

- **No CAPTCHAs.** Never solve, bypass or click them. `nopecha_client.py` must not be used for that. On a robot check, the engine rests with an exponential cooldown; a brand page showing a robot check is skipped. Chrome is never headless.
- **VERIFIED needs hard evidence:** a barcode or model code on the page, plus the code in the image name or a confident vision match. Uncertain matches go to `output/images/review/`.
- **Fill nothing by guessing.**
  - A template value needs a checked source: a page line, the description, or a written rule in `temporary_rules.py` the user approved.
  - A model answer needs a quote that states the value.
  - The one exception: the written Product Marketing (above), checked against the verified values.
- **Leave Product ID and front face image EMPTY,** as in the samples in `data/DDF_Templates_Sample/`. ITEM is used only in report columns and photo names.
- **Groq and Gemini are for template filling only.** Prompts stay small because of the free-tier limits. Never print `.env` key values.
- **Don't stage or commit run data or client files:** `cache/`, `output/`, `_archive/`, `.env`, `input/*.xlsx` or client zips/templates. (`_archive/` and `output/` are currently tracked by mistake.) Commit on a feature branch; merge or push only when asked. After each commit add an annotated tag `v0.N-short-name` (local). No `Co-Authored-By: Claude` line in commit messages.
- `SERVER_SETUP.md` covers deployment on another Windows machine.
