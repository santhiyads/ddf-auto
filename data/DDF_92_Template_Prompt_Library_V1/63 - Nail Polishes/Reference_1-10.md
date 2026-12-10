# Nail Polishes — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Nail Polishes.xlsx`; Template version: 28.

Columns: **70**; AI-enabled: **18**; automatic: 7; rules: 11; excluded: 34; sample rows: 2. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 8057971189151 | Dolce&Gabbana Nailed It! Quick Dry Lasting Nail Lacquer 02 Holographic Idol |
| 5 | 8057971189120 | Dolce&Gabbana Nailed It! Quick Dry Lasting Nail Lacquer 03 Gold Legend |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://ph.loccitane.com/products/gentle-balance-conditioner-3) | Manufacturer product page | Selected 250 ml conditioner has featured ingredients separate from full formula; do not transfer shampoo formula to conditioner. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Holographic, metallic, shimmer and top-coat describe effect/form, not shade alone. Quick-dry claim does not prove a specific drying time.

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
| Z | Best with | Layering; routine; combine with | Explicit complementary products intended for joint use; exclude unrelated recommendations. |
| AA | SPF | SPF; sun protection factor | Explicit SPF rating for exact variant/market; PA/UVA rating is separate. |
| AB | Product Series | Collection; series; range | Official product series, not shade, brand or product type. |
| AC | Color | Colour; colorway; shade | Actual product colour or official shade for the selected variant; distinguish material and finish. |
| AD | How to Apply | How to use; application | Concise source-supported application directions, retaining frequency, area and warnings where material. |
| AE | Results | Results; clinical/instrumental test | Explicit reported outcomes with test duration, conditions and qualifier; avoid guaranteed results. |
| AF | Effect | Effect; finish; benefits | Stated immediate/cosmetic effect or functional benefit, not a guessed long-term outcome. |
| AG | Features | Features; highlights; specs | Distinct source-supported features of this exact product, retaining component and conditions. |
| AS | Size Value | Net content; size; capacity | Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack. |
| AU | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AW | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AY | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Color, Effect, Features] Holographic, metallic, shimmer and top-coat describe effect/form, not shade alone. Quick-dry claim does not prove a specific drying time.
[Color, Product Series] Select the exact shade code/name and formulation; a shade family, undertone, finish and coverage are distinct. Packaging colour is not product shade.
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
Best with: Explicit complementary products intended for joint use; exclude unrelated recommendations.
SPF: Explicit SPF rating for exact variant/market; PA/UVA rating is separate.
Product Series: Official product series, not shade, brand or product type.
Color: Actual product colour or official shade for the selected variant; distinguish material and finish.
How to Apply: Concise source-supported application directions, retaining frequency, area and warnings where material.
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
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Italy (2/2) |
| P | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (2/2) |
| V | Solution for Concern | Text or raw list | Text; preserve workbook guidance | Dry Nails (2/2) |
| W | Skin Type | Raw label(s) | Multiple DDF IDs | Normal, Dry, Oily, Sensitive, Combination, Not Applicable (2/2) |
| X | Gender | Raw label(s) | DDF ID (check allowed code sheet) | Women (2/2) |
| Y | Waterproof | Raw label(s) | DDF ID (check allowed code sheet) |  (0/2) |
| Z | Best with | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AA | SPF | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AB | Product Series | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AC | Color | Text or raw list | Text; preserve workbook guidance | 02 Holographic Idol; 03 Gold Legend (2/2) |
| AD | How to Apply | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AE | Results | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AF | Effect | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AG | Features | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AS | Size Value | Number + source unit/context | Numeric field; paired unit where defined | 7 (2/2) |
| AU | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |
| AW | Length Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |
| AY | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Range + Nail Lacquer Type + Shade Code + Shade Name + Size.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Holographic, metallic, shimmer and top-coat describe effect/form, not shade alone. Quick-dry claim does not prove a specific drying time.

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
| Context-aware instructions | 18 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
