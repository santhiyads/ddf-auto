# Bar Soap — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Bar Soap.xlsx`; Template version: 40.

Columns: **74**; AI-enabled: **21**; automatic: 7; rules: 12; excluded: 34; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 6281006485006 | Lux Magical Beauty Soap 170g |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.waitrose.ae/en/products/lux-soap-bar-magical-beauty-170g_4629/) | Retailer product page | The exact sample-style product title includes 170 g; weight is not liquid volume. |
| [2](https://www.fairprice.com.sg/product/lux-bar-soap-assorted-mix-6-x-70g-13051153) | Retailer product page | Assortment provides separate ingredient lists for variants and pack count; do not copy formula to a different SKU. |
| [3](https://ph.loccitane.com/products/gentle-balance-conditioner-3) | Manufacturer product page | Selected 250 ml conditioner has featured ingredients separate from full formula; do not transfer shampoo formula to conditioner. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Bar count and mass differ from liquid volume; distinguish soap base from fragrance variant.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| V | Solution for Concern | Concern; targeted concerns; benefits | Explicit concern the product is designed to address, not a medical diagnosis or assumed result. |
| W | Skin Type | Skin type; suitable for | Explicit skin suitability; for hair products distinguish stated scalp suitability from hair type. |
| X | Gender | For men; For women; Target gender; Unisex | Explicit intended wearer or target gender; never infer from colour, fragrance or appearance. |
| Y | How to Apply | How to use; application | Concise source-supported application directions, retaining frequency, area and warnings where material. |
| Z | Ingredients | Ingredients; INCI; full formula | Exact declared ingredient list for selected product/market, preserving order and chemical terminology; not just featured ingredients. |
| AA | Effect | Effect; finish; benefits | Stated immediate/cosmetic effect or functional benefit, not a guessed long-term outcome. |
| AB | Results | Results; clinical/instrumental test | Explicit reported outcomes with test duration, conditions and qualifier; avoid guaranteed results. |
| AC | Free From | Free from; without; formulated without | Only explicit absence claims; ingredient-list omission does not prove free-from or allergen-free. |
| AD | Color | Colour; colorway; shade | Actual product colour or official shade for the selected variant; distinguish material and finish. |
| AE | SPF | SPF; sun protection factor | Explicit SPF rating for exact variant/market; PA/UVA rating is separate. |
| AF | Waterproof | Waterproof claim; water resistance | Explicit waterproof claim; water-resistant or long-wear alone is insufficient. |
| AG | Product Series | Collection; series; range | Official product series, not shade, brand or product type. |
| AH | Best With | Layering; routine; combine with | Explicit complementary products intended for joint use; exclude unrelated recommendations. |
| AI | Features | Features; highlights; specs | Distinct source-supported features of this exact product, retaining component and conditions. |
| AU | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AW | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AY | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| BA | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |
| BC | Size Value | Net content; size; capacity | Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Size Value, Ingredients] Bar count and mass differ from liquid volume; distinguish soap base from fragrance variant.
[Color, Product Series] Select the exact shade code/name and formulation; a shade family, undertone, finish and coverage are distinct. Packaging colour is not product shade.
[Ingredients] Featured/hero ingredients are not the complete INCI declaration. Shade and regional reformulation may change ingredients; preserve exact list and order.
[Free From] Do not infer free-from, vegan, cruelty-free, fragrance-free or allergen-free from absence of one ingredient.
[SPF, Waterproof] SPF and PA/UVA claims are distinct; waterproof, water-resistant, smudge-proof, transfer-proof and long-wear are different.
[Effect, Results, Solution for Concern] Distinguish cosmetic finish/instant effect, intended concern and measured outcomes. Preserve test qualifiers and time; do not create treatment or medical claims.
[Skin Type] Explicit skin/scalp suitability is separate from colour, coverage and targeted concern.
[How to Apply, Best With] Instructions and explicit routine products are not generic upsells.
[Size Value, Weight Value] Net contents per item differ from package weight and total set contents. Preserve mixed g/ml and quantities.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Solution for Concern: Explicit concern the product is designed to address, not a medical diagnosis or assumed result.
Skin Type: Explicit skin suitability; for hair products distinguish stated scalp suitability from hair type.
Gender: Explicit intended wearer or target gender; never infer from colour, fragrance or appearance.
How to Apply: Concise source-supported application directions, retaining frequency, area and warnings where material.
Ingredients: Exact declared ingredient list for selected product/market, preserving order and chemical terminology; not just featured ingredients.
Effect: Stated immediate/cosmetic effect or functional benefit, not a guessed long-term outcome.
Results: Explicit reported outcomes with test duration, conditions and qualifier; avoid guaranteed results.
Free From: Only explicit absence claims; ingredient-list omission does not prove free-from or allergen-free.
Color: Actual product colour or official shade for the selected variant; distinguish material and finish.
SPF: Explicit SPF rating for exact variant/market; PA/UVA rating is separate.
Waterproof: Explicit waterproof claim; water-resistant or long-wear alone is insufficient.
Product Series: Official product series, not shade, brand or product type.
Best With: Explicit complementary products intended for joint use; exclude unrelated recommendations.
Features: Distinct source-supported features of this exact product, retaining component and conditions.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
Size Value: Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | United Kingdom of Great Britain and Northern Ireland (1/1) |
| P | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (1/1) |
| V | Solution for Concern | Text or raw list | Text; preserve workbook guidance | Skin soft and hydrated for long (1/1) |
| W | Skin Type | Raw label(s) | Multiple DDF IDs | Sensitive, Normal, Dry, Oily, Combination (1/1) |
| X | Gender | Raw label(s) | DDF ID (check allowed code sheet) | Unisex (1/1) |
| Y | How to Apply | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Z | Ingredients | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AA | Effect | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AB | Results | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AC | Free From | Raw label(s) | Multiple DDF IDs |  (0/1) |
| AD | Color | Text or raw list | Text; preserve workbook guidance | Purple (1/1) |
| AE | SPF | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AF | Waterproof | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AG | Product Series | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AH | Best With | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AI | Features | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AU | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AW | Length Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AY | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BA | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BC | Size Value | Number + source unit/context | Numeric field; paired unit where defined | 170 (1/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Range + Variant + Soap Type + Net Weight/Count.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Bar count and mass differ from liquid volume; distinguish soap base from fragrance variant.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.waitrose.ae/en/products/lux-soap-bar-magical-beauty-170g_4629/ — Retailer product page; The exact sample-style product title includes 170 g; weight is not liquid volume.
- https://www.fairprice.com.sg/product/lux-bar-soap-assorted-mix-6-x-70g-13051153 — Retailer product page; Assortment provides separate ingredient lists for variants and pack count; do not copy formula to a different SKU.
- https://ph.loccitane.com/products/gentle-balance-conditioner-3 — Manufacturer product page; Selected 250 ml conditioner has featured ingredients separate from full formula; do not transfer shampoo formula to conditioner. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 21 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
