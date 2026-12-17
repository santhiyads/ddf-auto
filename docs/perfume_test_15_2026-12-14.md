# Perfume quality check: 15-product test (2026-12-14, code v0.73)

**Setup:**
- the first 15 rows of `input/Perfume.xlsx`;
- a sandbox copy of the cache, no browser;
- free Groq keys only (page finder, page reading, online, marketing).

Compared with the last real run (`output/template_review.xlsx`).

## Result in short
- **Cost if paid: Rs 0.68 per product** (Rs 10.20 for 15). Under the Rs 1 target.
- **Pages:** the 3 Ajmal perfumes had **0 pages** before. Now each has pages with our barcode, one of them the brand's own site (en-ae.ajmal.com).
- **Values:** 3 Ajmal + Dream Glaze + Smooth Pace went from empty / not in the last run to fully proven rows. 2 products are NOT FOUND (below).

## Per product
| Product | Compulsory filled (before → now, of 14) | Pages now | Notes |
|---|---|---|---|
| UEFA 11 EDP | 11 → 11 | 3 (3 barcode, 2 new by the finder) | Family / Gender still empty: no page states them. Marketing not written (Groq limit) |
| Happy Feels | 12 → 12 | 5 barcode | Base Note "musk, cedar wood" not given this time (model variance). Marketing not written |
| Spark Up | 12 → 13 | 3 barcode | + Gender Women's (online, walmart "…Body Mist for Women") |
| Get Comfy | 11 → 12 | 4 barcode | + Size **236 ml from ulta.com.mx (our barcode, "net content: 236 ml")**. Gender Unisex → empty (pages disagree, your rule) |
| Chill Zone | 10 → 10 | 1 barcode (new, oneshop.co.za) + 4 name | Size stays empty: the barcode page gives no size, name pages may not (correct) |
| **All SZN** | 12 → **NOT FOUND** | 0 | See below |
| UEFA 12 EDT | 14 → 14 | 4 barcode | Complete |
| **UEFA 12 EDP** | NOT FOUND → NOT FOUND | 0 | See below |
| Wonder Force | 14 → 14 | 3 barcode + 1 name | Range "Vibes" not given this time (model variance; optional column) |
| Power Zone | 14 | 2 barcode + 1 name | Same Range note |
| Dream Glaze | new → 14 | 1 barcode | Family Warm ("Fragrance Family: Ambery"), Gender Unisex, notes, all from shoppersstop with our barcode |
| Smooth Pace | new → 14 | 2 barcode + 1 name | Family Woody ("Fragrance Family: Woody"), notes, weight 251 g |
| Ajmal Shadow Her | 0 pages → 16 values | moizon.ru (barcode, Russian, translated) | Family Floral ("Семейства ароматов: Цветочная" = floral family). Middle Note reads "Rosewood, Rosewood (rosewood…" (model repeat, to clean) |
| Ajmal Amber Santal | 0 pages → 12 values | **en-ae.ajmal.com (brand site, barcode)** | Only Gender from the brand page. Family not taken |
| Ajmal Aristocrat Her | 0 pages → 13 values | 3 barcode (worldofcosmetics, perfumedistri, notinofr) | Family "Floral, Woody" (online, fragrantica "is a Floral Woody Musk") |

## The two NOT FOUND products
- **All SZN (3616307080750):** every page found for this barcode names **"Dream Glaze"**. That includes shops that put our barcode in the address (incibeauty, dealano, oneshop) and the two pages kept before (exty.ai, farmaciasilva). The barcode may belong to Dream Glaze, or DDF's description may be wrong. **This needs a person to check.** We correctly fill nothing.
- **UEFA 12 EDP (3616306127586):** the finder found only the **EDT**, other sizes, or non-English pages. Nothing shows this barcode, so it stays empty (correct).

## Cost per step (if paid)
| Step | Calls | Tokens in | Rs |
|---|---|---|---|
| Page finder (gpt-oss-20b, no page opened) | 14 | 119,700 (~8.5k each) | 4.39 |
| Page reading + marketing (gpt-oss-120b) | 27 | 31,800 | 3.04 |
| Online answers (gpt-oss-120b + search) | 5 | 89,500 (~18k each) | 2.77 |
| **Total** | | | **10.20 = Rs 0.68 / product** |

## What to fix next (proposals)
1. **Many finder addresses refuse our download** (shoppersdrugmart, dischem, incibeauty, dealano…). Use the page text the search tool already fetched for those addresses, with the same identity check. This gives more barcode pages at no extra cost.
2. **Clean repeated values from the model** ("Rosewood, Rosewood (rosewood)"): drop duplicate parts of a list value.
3. **Amber Santal:** the brand page is kept but gives only Gender. Check whether the page states the family or notes, and whether we read its text fully.
4. **Model variance** (Range "Vibes", Base Note given in one run, not the next): optional columns. A rule "Range = the line name in the description" (e.g. ADIDAS **VIBES**) would make it stable. It needs your approval as a written rule.
5. Test artifact: `status_summary.xlsx` lists only 12 of 15, because the Ajmal products have no image record in the copied cache. In a real run they would be listed.
