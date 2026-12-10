# Watch Bands — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Watch Bands.xlsx`; Template version: 11.

Columns: **56**; AI-enabled: **8**; automatic: 7; rules: 8; excluded: 33; sample rows: 4. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 195949657214 | Apple 42mm Sport Band M/L MXLK3ZM/A Black |
| 5 | 195949657177 | Apple 42mm Sport Band S/M MXLJ3ZM/A Black |
| 6 | 195949767883 | Apple 42mm Nike Sport Loop MYJA3ZM/A Black/Blue |
| 7 | 195949656453 | Apple 42mm Sport Loop MXKX3ZM/A Blue Cloud |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.longines.com/en-nl/universe/blog/how-to-choose-a-watch-according-to-your-wrist-size) | Manufacturer guide | Case diameter is discussed separately from wrist fit; do not use wrist dimensions as case size. |
| [2](https://www.longines.com/en-in/p/watch-longines-spirit-flyback-l3-821-4-93-6) | Manufacturer exact model page | The sample's dotted reference, 42 mm diameter, sunray blue dial, stainless steel/ceramic bezel, self-winding movement and chronograph are distinguished. |
| [3](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [4](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Case compatibility size and wrist band fit size differ. S/M and M/L are distinct variants; watch is not included.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| X | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| Z | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AB | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AD | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Product Marketing, Model Number, Width Value, Length Value] Case compatibility size and wrist band fit size differ. S/M and M/L are distinct variants; watch is not included.
[Model Number] Dotted and undotted maker references may represent the same model; retain the source spelling. Calibre, retailer SKU and barcode are not model number.
[Model Number] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
[Width Value, Length Value, Height Value, Weight Value] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | United States of America (4/4) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | MXLK3ZM/A; MXLJ3ZM/A; MYJA3ZM/A (4/4) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (4/4) |
| X | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/4) |
| Z | Length Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/4) |
| AB | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/4) |
| AD | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/4) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Compatible Case Size + Band Series/Type + Fit Size + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Case compatibility size and wrist band fit size differ. S/M and M/L are distinct variants; watch is not included.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.longines.com/en-nl/universe/blog/how-to-choose-a-watch-according-to-your-wrist-size — Manufacturer guide; Case diameter is discussed separately from wrist fit; do not use wrist dimensions as case size. (related-category reference)
- https://www.longines.com/en-in/p/watch-longines-spirit-flyback-l3-821-4-93-6 — Manufacturer exact model page; The sample's dotted reference, 42 mm diameter, sunray blue dial, stainless steel/ceramic bezel, self-winding movement and chronograph are distinguished. (related-category reference)
- https://support.apple.com/en-in/120548 — Manufacturer support; Package charger inclusion varies by region; compatible adapters are not necessarily included. (related-category reference)
- https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter — Manufacturer product page; Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Related-category web guidance only |
| Domain tips | Draft |
| Context-aware instructions | 8 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
