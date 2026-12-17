# Manual-team questions for all 92 templates (2026-12-17)

Source: the 92-template test run (`input/test_92_templates_2026-12-15.xlsx`, 10 products per template, 228 client samples), compared with the client's samples in `output/compare_with_samples_2026-12-16.xlsx`. No code was changed. The files were made by a scratch script that only reads the run data.

## Files: `docs/manual_team/questions_2026-12-17/` (final version, user 2026-12-17)

The method: we ran 10 products per template and filled what we could. For **every column** of each template, the team sees what we filled on a real product and answers **Right**, or writes the right value. Their answers become the rules and the prompt text of that column.

Every file looks like `Perfume_questions_2026-12-15_links.xlsx`: one sheet with the columns No | Field | Our question (with a real example) | Choices | Link 1 | Link 2 | Your answer (blue).

- **One file per template, 92 files.** Each file has these rows, in this order:
  1. **Description (title):** the title we wrote and the input description. "Is this title format right (words, order, size)? Right / Wrong: write the title as you would."
  2. **Every compulsory column** (red or yellow, as in the template):
     - when we filled it: "We wrote: 'X'. Example: <product>." -> Right / Wrong: write the right value;
     - when we did not: "We found nothing. What do you write, and where do you find it?", with the allowed options for an option column.
     - A value and its unit are one row ('125 Milliliter').
  3. **The optional columns the client fills in its samples** (same row shape). The other optional columns are not asked.
  4. **1 product to find** (deep search), when the template has one.
- **`_ALL_TEMPLATES_questions_2026-12-17_links.xlsx`** (6 rows): barcode type, country for electronics, brand name, shorthand words, how you search.

## Numbers

| | Rows |
|---|---|
| Compulsory (incl. 1 title row per template) | 327 |
| Optional columns the client fills | 286 |
| Products to find | 43 |
| Common | 6 |
| **Total** | **662** |

Keychains had no product in the run and has no compulsory column, so its file says "nothing to check".

## Earlier draft (superseded)

The first draft asked only the doubts: the columns where we disagreed with the client's samples. That is how the "our own faults" list below was found.

How the questions were made, per template and field:
- **We wrote something else:** "Which is right, and where do you take it from?"
- **We left it empty and the client filled it:**
  - if every sample has the same value: "Is it always X?";
  - otherwise: "Where do you find it?"
- **We filled it and the client left it empty** (2 or more products): "Do you fill it?"
- Height, length, width, weight and size become **one** question with all the client's numbers.

What is not asked:
- decided rules: Product ID, country = headquarters (except in the electronics common question), Perfume Gender and Family (these are in the perfume file);
- the fixed columns;
- 15 differences in format only (`1080x2340` vs `1080 x 2340`), covered by one common question.

## Our own faults: not asked, to fix in the milestones

The run shows these as our mistakes, not as doubts for the team:

| Template | Field | Fault |
|---|---|---|
| Charms & Pendants, Necklaces, Suitcases, Backpacks | Colour / Material | foreign words written: `Argento`, `Srebrny`, `Poliester Policarbonat`, `PELLE` |
| Necklaces | Material | too vague (`Metal` for `Rhodium plated, Zirconia`) |
| Candy & Chocolate, Chips, Cookies | Size | another pack size's page (150 g vs 500 g, 180 g vs 100 g, 19 vs 270) |
| Cookies, Dried Fruits | Ingredients / nutrients | another product's ingredients; a claim read as ingredients |
| Hard Drives, USB Flash Drives | Capacity / interface | another capacity's page (500GB vs 8TB, 32GB vs 1TB); `Color : Black` glued on |
| Digital Cameras, Camera Bags | Weight | the weight of another item (drone 247 g vs combo 724 g) |
| Multimedia Projectors, Surveillance Cameras | Weight / Aspect ratio | unit mix (210 g vs 1.2 kg); `16:9` broken into `0.6729…` by Excel |
| Surveillance Cameras | Battery | `5000 Amp Hours` (mAh read as Ah) |
| Smartwatch | Water resistance | `50 Meters` / `0.3` for 5 ATM |
| Speakers | Frequency response | only one end of the range (`65 hertz`) |
| Nail Polishes | Color | `Black` for a holographic or gold polish |

The pattern: most of these are a **page of another size, capacity or variant** that passed the identity gate. That is the M3-M5 identity work, not a prompt question.

## How the answers are used

- **Common sheet** (search, shorthand, barcode type, country): goes into M7/M8 (search plans) and into `temporary_rules.py` decisions.
- **Every field + Questions:** each template's answers become its prompt text and rules (`data/prompt/<Template>/`) and the test expectations, template by template in M3-M8.
- **Products not found:** the team's links become a search test set. Our search must find the same page.
