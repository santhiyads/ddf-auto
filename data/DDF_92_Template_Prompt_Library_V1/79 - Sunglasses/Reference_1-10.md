# Sunglasses — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Sunglasses.xlsx`; Template version: 45.

Columns: **59**; AI-enabled: **19**; automatic: 7; rules: 7; excluded: 26; sample rows: 2. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 850064682007 | Chamelo Sport Music Shield Smart Sunglasses Yellow |
| 5 | 850064682083 | Chamelo Sport Music Shield Smart Sunglasses Black |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://chamelo.com/pages/music-shield-manual) | Manufacturer manual | Lens material, UV protection and transmission are distinct; preserve the specific lens technology. |
| [2](https://chamelo.com/products/music-shield-fire-lenses-sports-smart-glasses-electrochromic-tint-adjustable-changing-audio-sunglasses) | Manufacturer product page | Adjustable tint range is distinct from UV protection and audio features. |
| [3](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [4](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Polarization, UV protection, photochromic, tint and lens material differ. Standard size triplet is labeled lens/bridge/temple; don't infer lens power.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| U | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| V | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| W | Lens Properties | Polarized; photochromic; lens properties | Explicit optical property or filter classification, not lens material or tint alone. |
| X | Lens Power | Prescription; diopter; lens power | Stated optical correction power with unit; do not infer zero from absence. |
| Y | Lens Technology | Lens technology; coatings | Stated optical technology/coating and capabilities; separate from lens material. |
| Z | Frame Type | Full rim; semi-rimless; rimless | Stated structural frame type; not frame shape. |
| AA | Frame Style | Frame shape; style | Stated frame silhouette/style, not material or rim construction. |
| AB | Gender | For men; For women; Target gender; Unisex | Explicit intended wearer or target gender; never infer from colour, fragrance or appearance. |
| AC | Size | Size selector; size guide | Explicit size designation of selected SKU; do not substitute physical dimensions for a size label without evidence. |
| AE | Lens Size Value | Lens width; eye size | Explicit lens width/dimension with unit; not total frame width. |
| AG | Temple Size Value | Temple length | Stated temple arm length and unit; not bridge or lens width. |
| AI | Bridge Size Value | Bridge width | Stated bridge width with unit; not nose-pad size or frame width. |
| AJ | Frame Material | Frame material | Stated actual frame material; not lens material or coating alone. |
| AK | Frame Color | Frame colour | Stated frame colour, not lens tint. |
| AL | Lens Color | Lens colour; tint | Stated lens colour/tint, not frame colour; preserve gradient/mirror qualifier. |
| AM | Lens Type | Lens material; lens type | Stated lens material/optical type as labeled; distinguish from polarization and tint. |
| AN | Type | Product type; technical specifications | Explicit relevant product classification; preserve independent supported characteristics for mapping rather than forcing a dropdown. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Lens Properties, Lens Type, Lens Technology, Lens Size Value, Temple Size Value, Bridge Size Value] Polarization, UV protection, photochromic, tint and lens material differ. Standard size triplet is labeled lens/bridge/temple; don't infer lens power.
[Model Number] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Lens Properties: Explicit optical property or filter classification, not lens material or tint alone.
Lens Power: Stated optical correction power with unit; do not infer zero from absence.
Lens Technology: Stated optical technology/coating and capabilities; separate from lens material.
Frame Type: Stated structural frame type; not frame shape.
Frame Style: Stated frame silhouette/style, not material or rim construction.
Gender: Explicit intended wearer or target gender; never infer from colour, fragrance or appearance.
Size: Explicit size designation of selected SKU; do not substitute physical dimensions for a size label without evidence.
Lens Size Value: Explicit lens width/dimension with unit; not total frame width.
Temple Size Value: Stated temple arm length and unit; not bridge or lens width.
Bridge Size Value: Stated bridge width with unit; not nose-pad size or frame width.
Frame Material: Stated actual frame material; not lens material or coating alone.
Frame Color: Stated frame colour, not lens tint.
Lens Color: Stated lens colour/tint, not frame colour; preserve gradient/mirror qualifier.
Lens Type: Stated lens material/optical type as labeled; distinguish from polarization and tint.
Type: Explicit relevant product classification; preserve independent supported characteristics for mapping rather than forcing a dropdown.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Japan (2/2) |
| P | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (2/2) |
| U | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| V | Model Number | Text or raw list | Text; preserve workbook guidance | 850064682007; 850064682083 (2/2) |
| W | Lens Properties | Raw label(s) | DDF ID (check allowed code sheet) | Standard (2/2) |
| X | Lens Power | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| Y | Lens Technology | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| Z | Frame Type | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AA | Frame Style | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AB | Gender | Raw label(s) | DDF ID (check allowed code sheet) | Unisex (2/2) |
| AC | Size | Raw label(s) | Multiple DDF IDs |  (0/2) |
| AE | Lens Size Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |
| AG | Temple Size Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |
| AI | Bridge Size Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |
| AJ | Frame Material | Text or raw list | Text; preserve workbook guidance | Plastic (2/2) |
| AK | Frame Color | Text or raw list | Text; preserve workbook guidance | Black (2/2) |
| AL | Lens Color | Text or raw list | Text; preserve workbook guidance | Yellow; Black (2/2) |
| AM | Lens Type | Raw label(s) | DDF ID (check allowed code sheet) | Nylon (2/2) |
| AN | Type | Raw label(s) | DDF ID (check allowed code sheet) | Butterfly (2/2) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Collection + Frame/Smart Sunglasses Type + Model + Lens/Frame Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Polarization, UV protection, photochromic, tint and lens material differ. Standard size triplet is labeled lens/bridge/temple; don't infer lens power.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://chamelo.com/pages/music-shield-manual — Manufacturer manual; Lens material, UV protection and transmission are distinct; preserve the specific lens technology.
- https://chamelo.com/products/music-shield-fire-lenses-sports-smart-glasses-electrochromic-tint-adjustable-changing-audio-sunglasses — Manufacturer product page; Adjustable tint range is distinct from UV protection and audio features.
- https://support.apple.com/en-in/120548 — Manufacturer support; Package charger inclusion varies by region; compatible adapters are not necessarily included. (related-category reference)
- https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter — Manufacturer product page; Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. (related-category reference)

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
