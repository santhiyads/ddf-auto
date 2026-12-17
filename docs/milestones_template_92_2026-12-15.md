# Template filling for all 92 templates: milestones (2026-12-15)

## The goal
For any product of any of the 92 DDF templates, **every cell we fill is correct and proven**: a line on this product's page, the input description, or a rule the user approved. **A wrong value is worse than an empty cell.**

Targets:
- **at least 90% of compulsory cells correct**, on test sets checked by the manual team;
- **under Rs 1 per product** (if paid; tests use free keys only).

**Images are frozen** until the templates are done (milestone 13).

## How we work
1. One milestone at a time.
2. Each milestone ends with a report, `docs/M<n>_<topic>_<date>.md`: numbers before and after, faults found, what was fixed.
3. **Gate:** checklist A (automatic, run by Claude) is all ticked → the user does checklist B (manual check of the results) → the user says OK → the next milestone starts. A failed item is fixed and checked again inside the same milestone.
4. Tests run offline on the saved cache, with the free Groq keys only. Live runs are started by the user.
5. **Doubts about a field go to the manual team**, the people who fill these templates by hand today. We ask them in writing instead of guessing (see "Questions for the manual team").

## The milestones

| M | Name | Goal (what we want) | Purpose (why) | Done when |
|---|---|---|---|---|
| 1 | One prompt folder | `data/prompt/<Template>/` for all 92, the same files in each, no fallback; the old folders archived | one place to read and edit; every prompt log names one source | prompts the same as before (except the listed changes); smoke test passes |
| 2 | Excel template reading | every column, required colour, kind, code list and guidance row of the 92 `.xlsx` read correctly | a misread column or code breaks every product of that template | 92 templates tested, 0 unexplained faults |
| 3 | Input: category + description | the right template per product; brand, model code, size and variant read from ITEM_DESC (no DDF `9935…` number, glued brands split) | every later step depends on it | all input rows checked; the wrong-template list reviewed by the manual team |
| 4 | Common rules (all templates) | brand, GTIN, barcode type, country, fixed values filled by rules | free, exact, the same everywhere | rule cells agree with the manual team's examples |
| 5 | Per-template rules | written rules where the manual team's answers give them (e.g. Perfume type from EDP/EDT) | cheap and stable where a model varies | one template at a time, the manual team's OK |
| 6 | Identity gate (cached pages) | only pages of THIS exact product are used | a wrong page gives wrong values (Chill Zone got a Get Comfy page) | 0 wrong pages kept on the test sets |
| 7 | Free page rules | page labels → columns (research labels, client wording) without a model | the cheapest correct values | cells filled and correct, per template |
| 8 | Model extraction + prompt optimisation | the model fills the rest from the cached pages, each value quoted; the prompt chosen by a fair A/B test | the main source for the remaining fields | used / rejected / empty per field; correct vs the manual team |
| 9 | Fetching | fewer lost pages: the Google `/goto` loss, 403, 429 | more pages = more filled cells | live test runs: more pages kept per product |
| 10 | Online step | web answers only for cells still empty, with a proven quote | the last resort and the costliest | cost per product and correctness measured |
| 11 | Title + marketing | the title in the client's format; marketing only from verified values | the client sees these first | the manual team approves samples per template |
| 12 | Outputs + cost | all output files hold the same products; delivery groups right; Rs per product known | a clean delivery | consistency test passes; under Rs 1 per product |
| 13 | Images (unfrozen) | the image analysis (one photo per perfume, Google links, trusted shops) | after the templates | its own plan |

## Checklists of each milestone

| M | A. Automatic checks (Claude runs) | B. Manual verification (the user checks) |
|---|---|---|
| 1 | ☐ 92 folders, the same 6 files each ☐ prompts the same as before (except the listed changes) ☐ asked columns = 3,139 ☐ smoke test PASSED ☐ prompt_quality replay counts unchanged ☐ old folders in `_archive/`, nothing deleted | ☐ open 3 folders (Watches, Perfume, 1 other): the files read clearly ☐ the merge report's list of columns without a meaning looks right ☐ one prompt log shows ONE source |
| 2 | ☐ all 92 `.xlsx` read without error ☐ column counts right ☐ every code column has its code list ☐ required colours read | ☐ for 5 templates: compare `M2_columns.xlsx` with the Excel (required, codes) |
| 3 | ☐ every input row has a template or a reason ☐ no DDF `9935…` number as a model code ☐ glued brands split | ☐ check the flagged rows in `M3_categories.xlsx` (wrong template? brand?) |
| 4 | ☐ rule cells filled on all test products ☐ every value has its source ☐ no rule value contradicts the manual team's examples | ☐ 20 products: brand, GTIN, country and fixed values correct |
| 5 | ☐ each new rule has a test ☐ before/after numbers per template | ☐ the manual team's OK per template rule |
| 6 | ☐ 0 known wrong pages kept (Chill Zone, All SZN) ☐ pages kept per product before/after | ☐ open 20 kept pages from `M6_pages.xlsx`: is each THIS product? |
| 7 | ☐ cells filled by free rules per template ☐ 0 values without a page line | ☐ 20 values: the page line really states it |
| 8 | ☐ used / rejected / empty per field (A/B) ☐ agree / differ vs the delivered watches ☐ tokens per product | ☐ 30 values from the review file: correct? |
| 9 | ☐ Google results resolved > 90% ☐ 403/429 pages per run before/after | ☐ start the test run; check the log summary |
| 10 | ☐ online values with a proven quote only ☐ Rs per product | ☐ 15 online values: the quote is on the page |
| 11 | ☐ no DDF number or glued brand in titles ☐ marketing words all in the verified values | ☐ read 20 titles + 10 marketing texts |
| 12 | ☐ all output files hold the same products ☐ delivery groups right ☐ Rs per product < 1 | ☐ open the delivery folder: one full product check |

## Questions for the manual team
Their answers become our rules, prompt text and test data.

### A. Short question lists, one per template
We ask only **real doubts**: places in our real runs where we did not know which value to fill. We never ask about things already decided: country = the brand's home country, gender from the brand site, the family-word mapping, the DDF number never written, and Product ID empty.
- **Perfume & Cologne:** `docs/manual_team/Perfume_questions_2026-12-15.xlsx` (12 questions, each with a real product example and the choices).
- **Watches:** no list needed. The client's delivered file is our answer key.
- **Other templates:** a short list is made when we reach that template, from its first test run.

### B. Questions per milestone
- **M2:**
  - Which columns does the client really need, beyond the coloured (compulsory) ones?
  - When no code fits the product, do we leave the cell empty or write the word?
- **M3:**
  - A product that could fit two templates (gift set, body mist, refill, tester): which template?
  - Please give 5 example descriptions with their right template.
- **M4:**
  - Brand: as printed on the pack, or in Title Case?
  - Country of origin: the brand's home country, or the "Made in" of the product?
  - Which columns always have the same value for a template?
- **M5:** For each template you fill: rules you always apply (e.g. "EDP → Eau de Parfum", "size always in ml").
- **M6:**
  - When a page shows our barcode but another product name, which do you trust?
  - Are testers, sets and regional versions the same product or not?
- **M7 / M8:**
  - Which sites do you trust first?
  - Which sites do you never use (e.g. Fragrantica, Amazon)?
  - When two sites disagree, what do you do?
- **M10:** Is a value from a review or encyclopedia site acceptable?
- **M11:**
  - The title formula for each template, with 3 good examples.
  - The tone and length of the marketing text.
- **M12:** What should we deliver for a product where nothing was found?
