# Camera Film — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Camera Film.xlsx`; Template version: 23.

Columns: **59**; AI-enabled: **11**; automatic: 7; rules: 8; excluded: 33; sample rows: 6. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 9120096770630 | Polaroid i-Type Color Film 8pcs - White Frame |
| 5 | 9120096770821 | Polaroid i-Type Color Film 8pcs - Black Frame |
| 6 | 9120096773785 | Polaroid i-Type Color Film 8pcs - Color Frame |
| 7 | 9120096770807 | Polaroid Go Film Double Pack 16pcs - White Frame |
| 8 | 9120096773693 | Polaroid Go Film Double Pack 16pcs - Black Frame |
| 9 | 9120096770739 | Polaroid Go Film 5 Pack 40pcs - White Frame |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.polaroid.com/en_us/products/color-itype-instant-film) | Manufacturer product page | Eight photos per pack, ASA 640, battery-free, format dimensions and image area are separate; i-Type compatibility differs from vintage film. |
| [2](https://shop-us.polaroid.com/products/color-itype-instant-film-black-frame) | Manufacturer product page | Black frame is the border colour, not black-and-white film; pack count, film format and image area are separate. |
| [3](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [4](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Film format, image area and outer dimensions differ; black border does not mean black-and-white chemistry; ISO/ASA is film speed.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Features | Features; highlights; specs | Distinct source-supported features of this exact product, retaining component and conditions. |
| X | ISO | ISO; ASA film speed | Stated film sensitivity rating, not camera ISO range or film format. |
| Y | Film Sizes | Film format; film dimensions; image area | Stated film format and dimensions with units; distinguish exposed image area and outer film size. |
| AK | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AM | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| AO | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AQ | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[ISO, Film Sizes, Features] Film format, image area and outer dimensions differ; black border does not mean black-and-white chemistry; ISO/ASA is film speed.
[Model Number] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
[Width Value, Lenght Value, Height Value, Weight Value] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Features: Distinct source-supported features of this exact product, retaining component and conditions.
ISO: Stated film sensitivity rating, not camera ISO range or film format.
Film Sizes: Stated film format and dimensions with units; distinguish exposed image area and outer film size.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Lenght Value: Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | China (6/6) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (6/6) |
| W | Features | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| X | ISO | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| Y | Film Sizes | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AK | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/6) |
| AM | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/6) |
| AO | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/6) |
| AQ | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/6) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Film Series + Colour/B&W + Format + Exposure Count + Frame Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Film format, image area and outer dimensions differ; black border does not mean black-and-white chemistry; ISO/ASA is film speed.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.polaroid.com/en_us/products/color-itype-instant-film — Manufacturer product page; Eight photos per pack, ASA 640, battery-free, format dimensions and image area are separate; i-Type compatibility differs from vintage film.
- https://shop-us.polaroid.com/products/color-itype-instant-film-black-frame — Manufacturer product page; Black frame is the border colour, not black-and-white film; pack count, film format and image area are separate.
- https://support.apple.com/en-in/120548 — Manufacturer support; Package charger inclusion varies by region; compatible adapters are not necessarily included. (related-category reference)
- https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter — Manufacturer product page; Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 11 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
