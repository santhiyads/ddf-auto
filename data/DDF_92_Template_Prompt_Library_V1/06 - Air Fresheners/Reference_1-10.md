# Air Fresheners — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Air Fresheners.xlsx`; Template version: 2.

Columns: **52**; AI-enabled: **8**; automatic: 7; rules: 4; excluded: 33; sample rows: 2. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 8719134161854 | Rituals The Ritual Of Jing Mini Fragrance Sticks 70ml |
| 5 | 8719134161939 | Rituals The Ritual Of Sakura Mini Fragrance Sticks 70ml |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.rituals.com/en-gb/the-ritual-of-jing-mini-fragrance-sticks-70ml-1120426.html?showbacklink=false&source=cop) | Manufacturer product page | Product title identifies mini fragrance sticks and 70 ml; room fragrance content is not perfume concentration. |
| [2](https://www.loccitane.com/en-us/fleurs-de-cerisier-%28formerly-cherry-blossom%29-perfumed-shower-gel-24GD075CB26.html) | Manufacturer product page | Product name, size choices, ingredients and complementary fragrance ritual are distinct sections; a shower gel is not the associated eau de toilette. |
| [3](https://www.chanel.com/in/fragrance/p/125430/n5-eau-de-parfum-spray/) | Manufacturer product page | Composition and full ingredients are separate; a 50 ml page has its own reference and must not be used as proof for a different size. |
| [4](https://www.jomalone.com/product/25946/110444/colognes/cypress-grapevine-cologne-intense) | Manufacturer product page | Top and heart note headings provide specific stage labels; general key notes should not be assigned to stages. |
| [5](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [6](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Reed diffuser liquid, refill and room spray are distinct; room scent duration depends on conditions and is not wearable perfume longevity.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| Q | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Length | Dimensions; length | Stated product length and original unit; identify component or package. |
| X | Width | Dimensions; width | Stated product width and original unit; identify component or package. |
| Y | Height | Dimensions; height | Stated product height and original unit; identify component or package. |
| Z | Weight | Weight; net weight | Actual product weight and original unit; preserve component context. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Product Marketing, Weight, Length, Width, Height] Reed diffuser liquid, refill and room spray are distinct; room scent duration depends on conditions and is not wearable perfume longevity.
[country of origin] Origin of an ingredient, inspiration or brand is not finished-product origin.
[Model Number] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
[Width, Length, Height, Weight] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Length: Stated product length and original unit; identify component or package.
Width: Stated product width and original unit; identify component or package.
Height: Stated product height and original unit; identify component or package.
Weight: Actual product weight and original unit; preserve component context.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Netherlands (2/2) |
| P | Model Number | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| Q | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (2/2) |
| W | Length | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| X | Width | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| Y | Height | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| Z | Weight | Text or raw list | Text; preserve workbook guidance |  (0/2) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Collection + Room Fragrance Format + Scent + Size.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Reed diffuser liquid, refill and room spray are distinct; room scent duration depends on conditions and is not wearable perfume longevity.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.rituals.com/en-gb/the-ritual-of-jing-mini-fragrance-sticks-70ml-1120426.html?showbacklink=false&source=cop — Manufacturer product page; Product title identifies mini fragrance sticks and 70 ml; room fragrance content is not perfume concentration.
- https://www.loccitane.com/en-us/fleurs-de-cerisier-%28formerly-cherry-blossom%29-perfumed-shower-gel-24GD075CB26.html — Manufacturer product page; Product name, size choices, ingredients and complementary fragrance ritual are distinct sections; a shower gel is not the associated eau de toilette. (related-category reference)
- https://www.chanel.com/in/fragrance/p/125430/n5-eau-de-parfum-spray/ — Manufacturer product page; Composition and full ingredients are separate; a 50 ml page has its own reference and must not be used as proof for a different size. (related-category reference)
- https://www.jomalone.com/product/25946/110444/colognes/cypress-grapevine-cologne-intense — Manufacturer product page; Top and heart note headings provide specific stage labels; general key notes should not be assigned to stages. (related-category reference)
- https://support.apple.com/en-in/120548 — Manufacturer support; Package charger inclusion varies by region; compatible adapters are not necessarily included. (related-category reference)
- https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter — Manufacturer product page; Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 8 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
