# Aftershave — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Aftershave.xlsx`; Template version: 35.

Columns: **75**; AI-enabled: **20**; automatic: 7; rules: 13; excluded: 35; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 3600523432653 | L'Oreal Paris Men Expert Hydra Sensitive After Shave Balm 125ml |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.loreal-paris.co.uk/men-skin-care/men-expert-hydra-sensitive) | Manufacturer range page | Post-shave and moisturizer are separate products in a shared range; range page alone is not exact SKU evidence. |
| [2](https://www.loccitane.com/en-us/fleurs-de-cerisier-%28formerly-cherry-blossom%29-perfumed-shower-gel-24GD075CB26.html) | Manufacturer product page | Product name, size choices, ingredients and complementary fragrance ritual are distinct sections; a shower gel is not the associated eau de toilette. |
| [3](https://www.chanel.com/in/fragrance/p/125430/n5-eau-de-parfum-spray/) | Manufacturer product page | Composition and full ingredients are separate; a 50 ml page has its own reference and must not be used as proof for a different size. |
| [4](https://www.jomalone.com/product/25946/110444/colognes/cypress-grapevine-cologne-intense) | Manufacturer product page | Top and heart note headings provide specific stage labels; general key notes should not be assigned to stages. |
| [5](https://ph.loccitane.com/products/gentle-balance-conditioner-3) | Manufacturer product page | Selected 250 ml conditioner has featured ingredients separate from full formula; do not transfer shampoo formula to conditioner. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Aftershave balm, splash and lotion differ from perfume concentration. Soothing claim is not a treatment guarantee.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| V | Fragrance Range | Collection; range; fragrance line | Official fragrance collection or product line; not brand, concentration or ingredient name. |
| W | Best With | Layering; routine; combine with | Explicit complementary products intended for joint use; exclude unrelated recommendations. |
| X | Features | Features; highlights; specs | Distinct source-supported features of this exact product, retaining component and conditions. |
| Y | Ingredients | Ingredients; INCI; full formula | Exact declared ingredient list for selected product/market, preserving order and chemical terminology; not just featured ingredients. |
| AA | Alcohol By Volume Value | ABV; % vol | Explicit finished product alcohol by volume percentage, not an ingredient or concentration assumption. |
| AC | Fragrance Family | Olfactive family; fragrance family; scent family | All explicitly stated families; do not infer family from individual notes or ingredients. |
| AD | Gender | For men; For women; Target gender; Unisex | Explicit intended wearer or target gender; never infer from colour, fragrance or appearance. |
| AE | Fragrance Type | Concentration; product type; title | Exact manufacturer-designated formulation/product type; preserve edition, refill and form distinctions. |
| AF | Scent Intensity | Intensity; strength; projection | Explicit intensity or strength classification, retaining conditions; not inferred from EDP/EDT. |
| AG | Scent Longevity | Longevity; lasting power; duration | Explicit wear duration/classification and conditions; not shelf life or fragrance concentration. |
| AH | Fragrance Top Note | Top notes; head notes; opening notes | Only notes/accords explicitly identified as top/head/opening; not generic key notes. |
| AI | Fragrance Middle Note | Middle notes; heart notes | Only notes/accords explicitly identified as middle/heart; not full ingredients. |
| AJ | Fragrance Base Note | Base notes; dry-down notes | Only notes/accords explicitly assigned to base/dry-down; do not invent stage. |
| AV | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |
| AX | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AZ | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| BB | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| BD | Size Value | Net content; size; capacity | Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Fragrance Type, Features, Ingredients] Aftershave balm, splash and lotion differ from perfume concentration. Soothing claim is not a treatment guarantee.
[Fragrance Type] EDT, EDP, EDC, parfum and extrait identify formulations/designations; Elixir, Intense and Absolu are not universally standardized concentration labels.
[Fragrance Type, Size Value] Refillable bottle and replacement refill are distinct. A shower gel, balm, lotion, deodorant, hair mist, fragrance oil or diffuser sharing a scent name is not the perfume spray.
[Fragrance Family] A note alone does not establish family; preserve multiple explicitly stated olfactive families.
[Fragrance Top Note, Fragrance Middle Note, Fragrance Base Note] Head/opening, heart/middle and base/dry-down are distinct stages. Generic key notes or accords do not establish a stage.
[Ingredients] INCI declaration differs from fragrance notes and featured ingredients; do not merge concentration variants or regional reformulations.
[Alcohol By Volume Value] ABV is not fragrance oil percentage; alcohol denat. in INCI does not establish its concentration.
[Scent Intensity, Scent Longevity] Projection, sillage, intensity and duration are different. EDP/EDT or Intense does not independently establish performance. Longevity is not shelf life.
[Gender] Floral, woody, fresh and sweet do not establish intended gender.
[Best With] Actual layering/routine recommendations differ from generic related items.
[Size Value, Weight Value] Selected SKU net content, set components and sample sizes must remain separate; fl oz is volume, oz may be mass.
[country of origin] Origin of an ingredient, inspiration or brand is not finished-product origin.
[Ingredients] Featured/hero ingredients are not the complete INCI declaration. Shade and regional reformulation may change ingredients; preserve exact list and order.
[Best With] Instructions and explicit routine products are not generic upsells.
[Size Value, Weight Value] Net contents per item differ from package weight and total set contents. Preserve mixed g/ml and quantities.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Fragrance Range: Official fragrance collection or product line; not brand, concentration or ingredient name.
Best With: Explicit complementary products intended for joint use; exclude unrelated recommendations.
Features: Distinct source-supported features of this exact product, retaining component and conditions.
Ingredients: Exact declared ingredient list for selected product/market, preserving order and chemical terminology; not just featured ingredients.
Alcohol By Volume Value: Explicit finished product alcohol by volume percentage, not an ingredient or concentration assumption.
Fragrance Family: All explicitly stated families; do not infer family from individual notes or ingredients.
Gender: Explicit intended wearer or target gender; never infer from colour, fragrance or appearance.
Fragrance Type: Exact manufacturer-designated formulation/product type; preserve edition, refill and form distinctions.
Scent Intensity: Explicit intensity or strength classification, retaining conditions; not inferred from EDP/EDT.
Scent Longevity: Explicit wear duration/classification and conditions; not shelf life or fragrance concentration.
Fragrance Top Note: Only notes/accords explicitly identified as top/head/opening; not generic key notes.
Fragrance Middle Note: Only notes/accords explicitly identified as middle/heart; not full ingredients.
Fragrance Base Note: Only notes/accords explicitly assigned to base/dry-down; do not invent stage.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Size Value: Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | France (1/1) |
| P | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (1/1) |
| V | Fragrance Range | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| W | Best With | Text or raw list | Text; preserve workbook guidance | Helps soothe sensations of razor burn, leaving skin feeling reinforced. (1/1) |
| X | Features | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Y | Ingredients | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AA | Alcohol By Volume Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AC | Fragrance Family | Raw label(s) | Multiple DDF IDs | Floral (1/1) |
| AD | Gender | Raw label(s) | DDF ID (check allowed code sheet) | Men's (1/1) |
| AE | Fragrance Type | Raw label(s) | DDF ID (check allowed code sheet) | After-Shave Lotion (1/1) |
| AF | Scent Intensity | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AG | Scent Longevity | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AH | Fragrance Top Note | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AI | Fragrance Middle Note | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AJ | Fragrance Base Note | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AV | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AX | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AZ | Length Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BB | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BD | Size Value | Number + source unit/context | Numeric field; paired unit where defined | 125 (1/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Range + Aftershave Form + Variant + Size.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Aftershave balm, splash and lotion differ from perfume concentration. Soothing claim is not a treatment guarantee.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.loreal-paris.co.uk/men-skin-care/men-expert-hydra-sensitive — Manufacturer range page; Post-shave and moisturizer are separate products in a shared range; range page alone is not exact SKU evidence.
- https://www.loccitane.com/en-us/fleurs-de-cerisier-%28formerly-cherry-blossom%29-perfumed-shower-gel-24GD075CB26.html — Manufacturer product page; Product name, size choices, ingredients and complementary fragrance ritual are distinct sections; a shower gel is not the associated eau de toilette. (related-category reference)
- https://www.chanel.com/in/fragrance/p/125430/n5-eau-de-parfum-spray/ — Manufacturer product page; Composition and full ingredients are separate; a 50 ml page has its own reference and must not be used as proof for a different size. (related-category reference)
- https://www.jomalone.com/product/25946/110444/colognes/cypress-grapevine-cologne-intense — Manufacturer product page; Top and heart note headings provide specific stage labels; general key notes should not be assigned to stages. (related-category reference)
- https://ph.loccitane.com/products/gentle-balance-conditioner-3 — Manufacturer product page; Selected 250 ml conditioner has featured ingredients separate from full formula; do not transfer shampoo formula to conditioner. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 20 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
