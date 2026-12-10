# Blushes & Bronzers — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Blushes & Bronzers.xlsx`; Template version: 37.

Columns: **72**; AI-enabled: **20**; automatic: 7; rules: 11; excluded: 34; sample rows: 6. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 3423478572355 | Dolce&Gabbana Blush Of Roses Powder 500 Apricot |
| 5 | 8054754401134 | Dolce&Gabbana Devotion Everlift Luminizer Repack 00 Universal Light |
| 6 | 8057971184576 | Dolce&Gabbana Devotion Illuminating Face Powder 00 Universal Light |
| 7 | 3423478518353 | Dolce&Gabbana Blush Of Roses Powder 120 Caramel |
| 8 | 8057971189281 | Dolce&Gabbana Cheeks & Eyes Match Powder 01 Blissful Mauve |
| 9 | 8057971189380 | Dolce&Gabbana Face & Eyes Match 05 Deep |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://ph.loccitane.com/products/gentle-balance-conditioner-3) | Manufacturer product page | Selected 250 ml conditioner has featured ingredients separate from full formula; do not transfer shampoo formula to conditioner. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Blush, bronzer and luminizer may share range; undertone and shimmer/matte finish differ from shade name.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| V | Solution for Concern | Concern; targeted concerns; benefits | Explicit concern the product is designed to address, not a medical diagnosis or assumed result. |
| W | Skin Type | Skin type; suitable for | Explicit skin suitability; for hair products distinguish stated scalp suitability from hair type. |
| X | Gender | For men; For women; Target gender; Unisex | Explicit intended wearer or target gender; never infer from colour, fragrance or appearance. |
| Y | Waterproof | Waterproof claim; water resistance | Explicit waterproof claim; water-resistant or long-wear alone is insufficient. |
| Z | Free From | Free from; without; formulated without | Only explicit absence claims; ingredient-list omission does not prove free-from or allergen-free. |
| AA | Best with | Layering; routine; combine with | Explicit complementary products intended for joint use; exclude unrelated recommendations. |
| AB | SPF | SPF; sun protection factor | Explicit SPF rating for exact variant/market; PA/UVA rating is separate. |
| AC | Product Series | Collection; series; range | Official product series, not shade, brand or product type. |
| AD | Color | Colour; colorway; shade | Actual product colour or official shade for the selected variant; distinguish material and finish. |
| AE | How to Apply | How to use; application | Concise source-supported application directions, retaining frequency, area and warnings where material. |
| AF | Ingredients | Ingredients; INCI; full formula | Exact declared ingredient list for selected product/market, preserving order and chemical terminology; not just featured ingredients. |
| AG | Results | Results; clinical/instrumental test | Explicit reported outcomes with test duration, conditions and qualifier; avoid guaranteed results. |
| AH | Effect | Effect; finish; benefits | Stated immediate/cosmetic effect or functional benefit, not a guessed long-term outcome. |
| AI | Features | Features; highlights; specs | Distinct source-supported features of this exact product, retaining component and conditions. |
| AU | Size Value | Net content; size; capacity | Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack. |
| AW | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AY | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| BA | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Color, Effect] Blush, bronzer and luminizer may share range; undertone and shimmer/matte finish differ from shade name.
[Color, Product Series] Select the exact shade code/name and formulation; a shade family, undertone, finish and coverage are distinct. Packaging colour is not product shade.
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
Waterproof: Explicit waterproof claim; water-resistant or long-wear alone is insufficient.
Free From: Only explicit absence claims; ingredient-list omission does not prove free-from or allergen-free.
Best with: Explicit complementary products intended for joint use; exclude unrelated recommendations.
SPF: Explicit SPF rating for exact variant/market; PA/UVA rating is separate.
Product Series: Official product series, not shade, brand or product type.
Color: Actual product colour or official shade for the selected variant; distinguish material and finish.
How to Apply: Concise source-supported application directions, retaining frequency, area and warnings where material.
Ingredients: Exact declared ingredient list for selected product/market, preserving order and chemical terminology; not just featured ingredients.
Results: Explicit reported outcomes with test duration, conditions and qualifier; avoid guaranteed results.
Effect: Stated immediate/cosmetic effect or functional benefit, not a guessed long-term outcome.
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
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Italy (6/6) |
| P | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (6/6) |
| V | Solution for Concern | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| W | Skin Type | Raw label(s) | Multiple DDF IDs | Normal (6/6) |
| X | Gender | Raw label(s) | DDF ID (check allowed code sheet) | Women (6/6) |
| Y | Waterproof | Raw label(s) | DDF ID (check allowed code sheet) |  (0/6) |
| Z | Free From | Raw label(s) | Multiple DDF IDs |  (0/6) |
| AA | Best with | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AB | SPF | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AC | Product Series | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AD | Color | Text or raw list | Text; preserve workbook guidance | 500 Apricot; 00 Universal Light; 120 Caramel (6/6) |
| AE | How to Apply | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AF | Ingredients | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AG | Results | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AH | Effect | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AI | Features | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AU | Size Value | Number + source unit/context | Numeric field; paired unit where defined | 5; 9; 8 (6/6) |
| AW | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/6) |
| AY | Length Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/6) |
| BA | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/6) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Range + Blush/Bronzer Form + Shade Code + Shade Name + Size.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Blush, bronzer and luminizer may share range; undertone and shimmer/matte finish differ from shade name.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://ph.loccitane.com/products/gentle-balance-conditioner-3 — Manufacturer product page; Selected 250 ml conditioner has featured ingredients separate from full formula; do not transfer shampoo formula to conditioner. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Related-category web guidance only |
| Domain tips | Draft |
| Context-aware instructions | 20 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
