# Anti-Aging Skin Care Kits — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Anti-Aging Skin Care Kits.xlsx`; Template version: 42.

Columns: **71**; AI-enabled: **19**; automatic: 7; rules: 11; excluded: 34; sample rows: 5. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 3346470616837 | Guerlain Abeille Royale Double R Renew & Repair Advanced Serum 50ml |
| 5 | 747930143178 | La Mer The Concentrate 50ml |
| 6 | 192333101698 | Clinique Smart Clinical Repair Wrinkle Correcting Serum 100ml |
| 7 | 192333101674 | Clinique Smart Clinical Repair Wrinkle Correcting Serum 30ml |
| 8 | 192333101681 | Clinique Smart Clinical Repair Wrinkle Correcting Serum 50ml |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.guerlain.com/int/en-int/p/abeille-royale-double-r-renew-repair-advanced-serum-G061684.html) | Manufacturer product page | Ingredients must be checked against packaging; routine recommendations and serum claims are separate from kit contents. |
| [2](https://ph.loccitane.com/products/gentle-balance-conditioner-3) | Manufacturer product page | Selected 250 ml conditioner has featured ingredients separate from full formula; do not transfer shampoo formula to conditioner. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: A serum may be catalogued under a kit template; verify whether the selected SKU is a set or standalone item and preserve evidence qualifiers.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| V | Solution for Concern | Concern; targeted concerns; benefits | Explicit concern the product is designed to address, not a medical diagnosis or assumed result. |
| W | Skin Type | Skin type; suitable for | Explicit skin suitability; for hair products distinguish stated scalp suitability from hair type. |
| X | Gender | For men; For women; Target gender; Unisex | Explicit intended wearer or target gender; never infer from colour, fragrance or appearance. |
| Y | Color | Colour; colorway; shade | Actual product colour or official shade for the selected variant; distinguish material and finish. |
| Z | SPF | SPF; sun protection factor | Explicit SPF rating for exact variant/market; PA/UVA rating is separate. |
| AA | Best with | Layering; routine; combine with | Explicit complementary products intended for joint use; exclude unrelated recommendations. |
| AB | Waterproof | Waterproof claim; water resistance | Explicit waterproof claim; water-resistant or long-wear alone is insufficient. |
| AC | How to Apply | How to use; application | Concise source-supported application directions, retaining frequency, area and warnings where material. |
| AD | Free From | Free from; without; formulated without | Only explicit absence claims; ingredient-list omission does not prove free-from or allergen-free. |
| AE | Ingredients | Ingredients; INCI; full formula | Exact declared ingredient list for selected product/market, preserving order and chemical terminology; not just featured ingredients. |
| AF | Effect | Effect; finish; benefits | Stated immediate/cosmetic effect or functional benefit, not a guessed long-term outcome. |
| AG | Results | Results; clinical/instrumental test | Explicit reported outcomes with test duration, conditions and qualifier; avoid guaranteed results. |
| AH | Features | Features; highlights; specs | Distinct source-supported features of this exact product, retaining component and conditions. |
| AT | Size Value | Net content; size; capacity | Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack. |
| AV | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AX | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AZ | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Size Value, Features, Results] A serum may be catalogued under a kit template; verify whether the selected SKU is a set or standalone item and preserve evidence qualifiers.
[Color] Select the exact shade code/name and formulation; a shade family, undertone, finish and coverage are distinct. Packaging colour is not product shade.
[Ingredients] Featured/hero ingredients are not the complete INCI declaration. Shade and regional reformulation may change ingredients; preserve exact list and order.
[Free From] Do not infer free-from, vegan, cruelty-free, fragrance-free or allergen-free from absence of one ingredient.
[SPF, Waterproof] SPF and PA/UVA claims are distinct; waterproof, water-resistant, smudge-proof, transfer-proof and long-wear are different.
[Effect, Results, Solution for Concern] Distinguish cosmetic finish/instant effect, intended concern and measured outcomes. Preserve test qualifiers and time; do not create treatment or medical claims.
[Skin Type] Explicit skin/scalp suitability is separate from colour, coverage and targeted concern.
[How to Apply, Best with] Instructions and explicit routine products are not generic upsells.
[Size Value] Net contents per item differ from package weight and total set contents. Preserve mixed g/ml and quantities.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Solution for Concern: Explicit concern the product is designed to address, not a medical diagnosis or assumed result.
Skin Type: Explicit skin suitability; for hair products distinguish stated scalp suitability from hair type.
Gender: Explicit intended wearer or target gender; never infer from colour, fragrance or appearance.
Color: Actual product colour or official shade for the selected variant; distinguish material and finish.
SPF: Explicit SPF rating for exact variant/market; PA/UVA rating is separate.
Best with: Explicit complementary products intended for joint use; exclude unrelated recommendations.
Waterproof: Explicit waterproof claim; water-resistant or long-wear alone is insufficient.
How to Apply: Concise source-supported application directions, retaining frequency, area and warnings where material.
Free From: Only explicit absence claims; ingredient-list omission does not prove free-from or allergen-free.
Ingredients: Exact declared ingredient list for selected product/market, preserving order and chemical terminology; not just featured ingredients.
Effect: Stated immediate/cosmetic effect or functional benefit, not a guessed long-term outcome.
Results: Explicit reported outcomes with test duration, conditions and qualifier; avoid guaranteed results.
Features: Distinct source-supported features of this exact product, retaining component and conditions.
Size Value: Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | France; Germany; United States of America (5/5) |
| P | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (5/5) |
| V | Solution for Concern | Text or raw list | Text; preserve workbook guidance | Fine Lines and Wrinkles, Skin lightening , Hydration of the skin , Anti-aging ef; Cell-renewing,Repairing, Help calm the appearance of redness and irritation; Helps shed dull surface skin to visibly reduce the appearance of wrinkles. Minim (5/5) |
| W | Skin Type | Raw label(s) | Multiple DDF IDs | Normal, Dry, Oily, Combination; Sensitive, Normal; Normal, Dry, Oily, Sensitive, Combination (5/5) |
| X | Gender | Raw label(s) | DDF ID (check allowed code sheet) | Women; Unisex (5/5) |
| Y | Color | Text or raw list | Text; preserve workbook guidance |  (0/5) |
| Z | SPF | Text or raw list | Text; preserve workbook guidance |  (0/5) |
| AA | Best with | Text or raw list | Text; preserve workbook guidance |  (0/5) |
| AB | Waterproof | Raw label(s) | DDF ID (check allowed code sheet) |  (0/5) |
| AC | How to Apply | Text or raw list | Text; preserve workbook guidance | Apply one to two pumps to a cleansed face and neck morning and night before usin; Thoroughly massage onto skin at least twice daily or as needed. Follow with your; Use twice a day, morning and night. Dispense 1 to 2 pumps onto fingertips. Sprea (5/5) |
| AD | Free From | Raw label(s) | Multiple DDF IDs | Parabens, Sulfates, Phthalates (1/5) |
| AE | Ingredients | Text or raw list | Text; preserve workbook guidance | Aqua (water), glycerin, propanediol, alcohol, gluconolactone, butylene glycol, p; Water\aqua\eau, dimethicone, isododecane, butylene glycol, glycerin, polysilicon (4/5) |
| AF | Effect | Text or raw list | Text; preserve workbook guidance |  (0/5) |
| AG | Results | Text or raw list | Text; preserve workbook guidance |  (0/5) |
| AH | Features | Text or raw list | Text; preserve workbook guidance |  (0/5) |
| AT | Size Value | Number + source unit/context | Numeric field; paired unit where defined | 50; 100; 30 (5/5) |
| AV | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/5) |
| AX | Length Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/5) |
| AZ | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/5) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Range + Product/Kit Name + Form + Size/Count.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- A serum may be catalogued under a kit template; verify whether the selected SKU is a set or standalone item and preserve evidence qualifiers.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.guerlain.com/int/en-int/p/abeille-royale-double-r-renew-repair-advanced-serum-G061684.html — Manufacturer product page; Ingredients must be checked against packaging; routine recommendations and serum claims are separate from kit contents.
- https://ph.loccitane.com/products/gentle-balance-conditioner-3 — Manufacturer product page; Selected 250 ml conditioner has featured ingredients separate from full formula; do not transfer shampoo formula to conditioner. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 19 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
