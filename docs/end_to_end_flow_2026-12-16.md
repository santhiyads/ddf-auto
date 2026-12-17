# End-to-end flow: analysis (2026-12-16)

The code path from one input row to the delivered files, read from the code (branch `feature/templates-only-test`, v0.81).
The numbers come from the 92-template run (`docs/run_review_92_templates_2026-12-16.md`).
This is a review only: no code was changed.

## 1. The flow in one picture

```
input .xlsx
  │  read_input.read_products + ddf_classify.annotate          category -> DDF template (rules, cached Ollama)
  ▼
run.main  (src/image_search/run.py:243)   lock, select_rows, skip_product (resume), up to 1 + RETRY_PASSES passes
  │
  │  per product ───────────────────────────────────────────────────────────────────────────────
  │  A. SEARCH
  │     normal run:     App.process_product (product_search.py:249)
  │                       brand sitemap -> Ecosia step by step (search -> scan_pages -> stop at VERIFIED)
  │                       -> category queries (fallback mode) -> Google (only when not good enough)
  │                       -> second chance (rescue) -> status DONE / LINK_ONLY / NO_MATCH / SEARCH_FAILED ...
  │     templates-only: App.links_only (product_search.py:176)
  │                       brand sitemap + ONE engine run of query_plan; Google only if Ecosia gave 0 links
  │                       -> status TEMPLATES_ONLY, LINKS only, no page opened
  │     query_plan: SHORT_SEARCH_PLANS (watch / perfume / code / name, max 4) else "primary" category plan
  │
  │  B. INFORMATION PAGES   info_pages.collect_information_pages (info_pages.py:100)
  │     candidate links -> cache or plain HTTP (brand page in Chrome for some templates)
  │     -> identity gate (checked_page) -> scored -> page finder (Groq) when < 3 PROVEN sites
  │     -> best 5, one per site -> cache/product_info/<KEY>.json
  │
  │  C. FILL ONE PRODUCT    fill_product.fill_product_template (fill_product.py:136)
  │     fill_by_rules (known cols, description, brand HQ, page facts)
  │     -> fill_by_model (per-product models: groq / gemini / local) on all page lines
  │     -> post rules: colour from material, perfume size/gender/family, shade colour, clean title
  │
  │  D. GAP SEARCH          gap_search.fill_gaps_by_search (Watches, Perfume, Foundations only)
  │     round 1 brand site, round 2 one question -> new pages -> rules + models on NEW pages
  │
  │  E. GROUP QUEUE         batch_fill.BatchQueue (TEMPLATE_BATCH_SIZE)  -> finish_group (fill_product.py:62)
  │     gemini-batch -> online_answer (Groq browser_search, 1 per product) -> post rules again
  │     -> nothing_found (drop description-only rows) -> write_marketing
  │     -> save_result (web app) + write_templates_so_far
  ▼
end of run (run.py:460): flush queue -> fill_all_templates(searched_only, prefilled)
     every searched product of the input file (also earlier runs) -> finish_group -> write_template,
     write_review, write_status_summary
  ▼
output/templates/<Template>.xlsx, template_review.xlsx, status_summary.xlsx, product_image_results.xlsx
  ▼
tools/make_delivery.py -> delivery\ (6 groups)
```

**Web app path** (`run_service.RunJob._run`, run_service.py:185): the server starts `main.py --run-id` as a child. It reads the child's `[i/n] BARCODE … -> status` lines. For each product it loads the result the child saved (`load_result`). If no result was saved, the server fills the product itself (`fill`, line 220). At the end it fills the products that were picked but not searched, and runs `finish_group` only for the products the server filled itself.

## 2. Stage by stage: what each stage decides and what it costs

| Stage | Decides | Cost | Where it can lose a product |
|---|---|---|---|
| Category | which template, if any; with `ONLY_WITH_TEMPLATE` a product without one gets no row | free (rules); Ollama only for a new 'other' | wrong template = every later step works on the wrong columns (milestone 3) |
| Search | which links | Ecosia/Google in Chrome; robot-check rests | short query plan, robot checks, Google barcode skip |
| Info pages | which pages are THIS product | plain HTTP; **page finder ≈ 18k Groq tokens** | 403/429, foreign pages, identity gate too strict / too loose |
| Rules | known columns, description, page facts | free | label not matched to column |
| Per-product model | empty columns from page lines | Groq 120b ≈ 1.4k tokens | no Groq key left; quote check drops the answer |
| Gap search | more pages for 3 templates | browser searches | only 3 of 92 templates |
| Online | still-empty cells, with a proven quote | Groq ≈ 36k tokens | `--online off` in tests |
| Nothing found | no row without a page value | free | 19% of products in the 92 run |
| Marketing | written text from checked values | Groq / Gemini | no Groq key left |

## 3. Findings: weak points of the flow

### F1. The page finder runs for almost every product, and that is where the Groq tokens go
- Trigger (`info_pages.py:139`): fewer than `INFO_PAGES_MIN` (3) sites with identity **barcode or model**. A product with 5 good name-matched pages still triggers it. The average was 2.1 pages a product, so it ran almost everywhere.
- It explains run-review P2: 230 finder calls used 88% of the tokens, and the 8 free keys ran out at mid-run on both days.
- Products without a model code (most perfume, cosmetics and food) can only reach "proven" through a barcode page. For them the finder is called every time.

### F2. A product that missed Groq is not retried by a later templates-only run
- A failed finder call is not cached (`page_finder.py:61`), which is right. But the product is still saved as `TEMPLATES_ONLY`, and `skip_product(templates_only=True)` skips that status (`results.py:89`). So the next `--templates-only` run never collects its pages again.
- The model reading is repeated: the end-of-run `fill_all_templates` fills every searched product again. The **information pages** (finder, plain fetch) are not.
- Result: the 245 products without Groq (run review P2) and the 95 products without pages (P3) stay that way until `--redo`. And `--redo` searches everything again.

### F3. Templates-only searches less than the photo run
- `links_only` runs the plan on ONE engine. It uses Google only when Ecosia returned **0** links (`product_search.py:190`). It has no `good_enough` step, no second chance (rescue) and no category fallback queries.
- The info pages can only use those links, plus the finder. This is one reason luxury and fashion brands (Furla, Ferragamo, Swarovski) end with 0 pages (P3): 3 links, all blocked.
- The photo run looks harder: Ecosia step by step, then Google, then rescue.

### F4. Gap search covers 3 templates out of 92
- `GAP_SEARCH_TEMPLATES` = Watches, Perfume, Foundations. The other 89 templates have no second search when compulsory cells stay empty. Their only extra source is `online`, and tests run it `off`.
- In the 92 run, 48% of the sample cells were **empty** and 8% were wrong. The flow loses more through missing pages than through bad values.

### F5. Two definitions of "enough pages"
- The finder counts **proven sites** (barcode/model) < 3 (`info_pages.py:139`).
- The gap search counts **all kept pages** < 3 (`gap_search.py:414`).
- `pages_wanted` decides when collection stops. These three thresholds are tuned separately, and CLAUDE.md describes only the first one, as "fewer than 3 pages".

### F6. The end of the run fills earlier runs' products again
- `fill_all_templates(searched_only=True)` (run.py:469) walks **every** product of the input file whose status is in `TEMPLATE_FILL_STATUSES`, not only this run's. Products of earlier runs go through `fill_product_template` and `finish_group` again.
- Model, online and marketing answers are cached, so it costs little. But a question that failed before (no key left) has no saved answer, so it is asked again: new Groq calls at the end of the run. The end step also grows with the input file, not with the run.
- That is useful (yesterday's empty cells get a new try), but nothing logs it, and it uses quota after the last product.

### F7. The web app can fill a product in two processes at once
- When the child's status line arrives but the child saved no result (template failed, status not fillable), the server fills the product itself while the child goes on (`run_service.py:280` → `fill`). Two processes can then call Groq and write `cache.sqlite` at the same time.
- This is rare, but it is the only place where the "one run at a time" rule does not hold.

### F8. Rules run in four places
- The perfume / shade / family / colour post-rules run after the per-product fill (`fill_product.py:154-159`), again in `finish_group` (`fill_product.py:72-81`), and `clear_if_nothing_found` runs in `finish_group`, in `write_files` and in the web app.
- They are idempotent, so this is correct. But a new template rule must be added to both lists, or it is skipped after the online step. One function, "post rules", called in both places, would keep them in step.

### F9. Identity drives everything, and the rules exist per category
- Perfume, shade and watch identity rules are written out (`perfume_rules`, `cosmetics_rules`, `watch_rules`). The other ~85 templates rely on the generic gate (barcode, size, variant, sibling code).
- Run review P4 ("another variant or size": 8TB vs 500GB, 1TB vs 32GB, 500 g vs 150 g) is the generic gate letting a sibling page through. That is milestone 6's work.

## 4. What works well
- Every value carries source, method and quote. `template_review.xlsx` makes every cell auditable.
- Cheapest first is real: rules before models, models only for columns the pages name (`nothing_the_pages_can_fill`), online last.
- Resume and caching are thorough. A re-run of a finished product costs no model call.
- The basic columns (category, GTIN, status, markets) were 100% right on every written row in the 92 run.

## 5. Where the 92-run losses sit in the flow

| Loss (run review) | Stage | Finding |
|---|---|---|
| 48% of sample cells empty | B info pages, D gap search | F1, F2, F3, F4 |
| 95 products with 0 pages | A search (templates-only), B | F2, F3 |
| Groq out at mid-run | B page finder | F1 |
| Country empty (224 cells) | C rules (HQ list) | not a flow problem: data (`brand_headquarters.json`) |
| Wrong variant / size values | B identity gate | F9 |

## 6. Open questions for the user
1. Should the page finder count name-matched pages too (the perfume identity rules already prove them), or run only after the free fetches fail?
2. Should a templates-only run retry products whose information record has 0 pages, or whose finder call failed, without `--redo`?
3. Should templates-only use Google, or the rescue step, when Ecosia gives few links (not only 0)?
4. Should the gap search be opened to more templates, now that the search plans are per group (A code / B name)?
