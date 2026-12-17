# Perfume run review 2: output quality (2026-12-14)

The run: `main.py --input input\Perfume.xlsx --template "Perfume & Cologne" --limit 15 --online groq --redo`, Groq only.
- **Run 1** (02:07–10:56): 9 products in 526 minutes. The PC slept twice (02:51–06:26 and 06:26–10:40, Windows Kernel-Power log). Chrome died, and undetected Chrome fell back to plain Selenium.
- **Run 2** (10:59–11:26, `--redo` again): 12 of 15 done. It stopped at product 13 (Shadow Her) when the Chrome window was closed ("target window already closed").

The output files mix both runs:
- `output/template_review.xlsx` and `output/templates/Perfume & Cologne.xlsx` were written at 11:19 and hold 10 products.
- `status_summary.xlsx` is from 10:56, with 9 products.
- Dream Glaze and Smooth Pace were filled after 11:19 and are in the cache only.
- Shadow, Aristocrat and Amber Santal were not run.

## Numbers (10 products in the file)

Compulsory cells: 110 of 150 filled (73.3%). One product is NOT FOUND (UEFA 12 EDP), so 110 of 135 = 81% for the 9 that were filled.

| Column | Filled (of 9) | Notes |
|---|---|---|
| Brand, GTIN, country, type, description | 9 | Country = brand headquarters (Germany) |
| Product Marketing | 7 | Empty for UEFA 11 and Happy Feels |
| Size unit / value | 7 | **2 of the 7 are doubtful** (see below) |
| Gender | 5 | |
| Fragrance Family | 3 | Wonder Force Fresh (from "Citrus"), Power Zone Warm (from "Ambery"), UEFA 12 EDT Woody: all correct, read by the rule or the online step |

## What is wrong (most serious first)

1. **The DDF article number is in the title (all perfumes).**
   - Example: "Adidas Uefa 12 Eau de Toilette **99350225023** 100ml", "Adidas Vibes Spark Up Mist **99350244008**".
   - `9935…` is DDF's own number and must never be written. `item_description.model_codes` already leaves it out, but the title builder (`product_title.build_title`) keeps it as a plain word.
   - Fix: leave `DDF_ARTICLE_NUMBER` words out of the title.
2. **Correction (checked later): the 250 g went into the optional Weight column, not Size. Size is correctly EMPTY, so this is not a bug.** The original text follows. **Chill Zone Size = 250 Gram from "Item Weight: 250 g"** (desertcart, a page matched by name).
   - That is the shipping weight, not the contents. The mist is 8 fl oz / 236 ml or 150 ml, depending on the shop.
   - Two faults:
     - "Item Weight" is read as Size. For a liquid (ml) product a weight must never be the size: this is the "weight check" from the first review.
     - `drop_unproven_perfume_size` removed the size at the per-product step (log: rules 12 → 9). But the template search re-ran the rules afterwards and put it back, and the drop is not run again in `finish_group`.
   - Fix: run the drop in `finish_group` too (next to `settle_perfume_gender`), and never take "Weight" as Size.
3. **Chill Zone kept a Get Comfy page as its own.**
   - Amazon.es "adidas Vibes Fragrance Hair & Body Mist **Get Comfy** 8 fl oz" was kept as a name match. Amazon's page heading or variation list probably names Chill Zone too.
   - A fifth kept page has the title "open price modal" (amazon.com/clp, a listing page).
   - Fix: when the title names the product, check the TITLE only, not the heading. Also drop pages whose title is not a product title.
4. **All SZN: both pages with our barcode say "Dream Glaze".**
   - exty.ai and farmaciasilva put barcode 3616307080750 on a "Body Mist Adidas Vibes Dream Glaze x 236 ml" page. All SZN's Size 236 ml is quoted from that Dream Glaze line.
   - Either both shops mis-listed it, or the barcode in our input belongs to Dream Glaze. **Check this barcode by hand.**
   - Fix: a barcode page whose title names a different product name of the same brand ("Dream Glaze" ≠ "All SZN") should be marked "barcode conflict" and not used.
5. **Happy Feels title "Adidas Adidasvibes Happy Feels Body Mist …"**
   - The glued brand is split for searches (v0.61), but not in the title.
   - Fix: the title should use the same split: "Adidas Vibes Happy Feels Body Mist".
6. **Spark Up Size 236 ml** comes from an online quote of worten.pt "Spray Para Cabelo E Corpo … 236 Ml". The unit's source is "line not traced". It is probably right, but the proof is weak.

## What worked

- **Family by rule:** "Fragrance Family: Citrus" → Fresh and "Ambery" → Warm, taken from the brand-listed Shoppers Stop page with our barcode.
- **Gender** read from "Gender: Unisex" facts; Notes from "Top/Heart/Base Notes" lines.
- **UEFA 12 EDP is correctly NOT FOUND:** 2 pages were tried and 0 kept. The log line "2 page(s)" counts pages tried, not pages kept, which reads as a contradiction but isn't.
- **Marketing** for 7 of 9, each checked against the verified values.

## Running problems

- **Sleep:** 58 minutes per product in run 1 because of the two sleeps. Keep the PC plugged in and set sleep to Never. Suggested fix: keep Windows awake while `main.py` runs.
- **`--redo` was used twice:** the second run repeated all page work. To continue an interrupted run, start it again without `--redo`.
- **Search blocked:** robot checks on Ecosia. Wonder Force and UEFA 12 EDP got no photo ("search blocked - retried next run").

## Suggested fixes (not done: waiting for the user)

1. Leave the DDF article number out of the title.
2. Never take a weight as Size, and run the size drop again in `finish_group`.
3. Name check on the title only; drop non-product titles ("open price modal").
4. Barcode page naming another product of the brand → not used.
5. Glued brand split in the title.
6. Keep the PC awake during a run; retry undetected Chrome once.
