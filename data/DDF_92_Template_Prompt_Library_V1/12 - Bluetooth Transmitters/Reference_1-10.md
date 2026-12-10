# Bluetooth Transmitters — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Bluetooth Transmitters.xlsx`; Template version: 5.

Columns: **52**; AI-enabled: **8**; automatic: 7; rules: 4; excluded: 33; sample rows: 2. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 6941565971395 | DJI Mic 2 Transmitter Shadow Black |
| 5 | 6941565971388 | DJI Mic 2 Transmitter Pearl White |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.dji.com/mic-2/specs) | Manufacturer specifications | Transmitter, receiver and charging case have separate dimensions and weights; use the selected component. |
| [2](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [3](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
| [4](https://www.sony.com/electronics/support/wireless-headphones-bluetooth-headphones/wh-1000xm5/specifications) | Manufacturer specification | Separate impedance, Bluetooth frequency response and operating-mode battery life; preserve mode and measurement basis. |
| [5](https://www.audeze.com/products/mm-100) | Manufacturer product page | THD is reported with a test frequency and SPL; sensitivity has an input reference. Preserve these conditions, not just the number. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Transmitter, receiver and charging case are separate devices; a wireless microphone TX should not inherit RX specs.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| U | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| Z | Width | Dimensions; width | Stated product width and original unit; identify component or package. |
| AA | Length | Dimensions; length | Stated product length and original unit; identify component or package. |
| AB | Weight | Weight; net weight | Actual product weight and original unit; preserve component context. |
| AC | Height | Dimensions; height | Stated product height and original unit; identify component or package. |
| AD | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| AE | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Weight, Width, Length, Height] Transmitter, receiver and charging case are separate devices; a wireless microphone TX should not inherit RX specs.
[Model Number] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
[Width, Length, Height, Weight] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Width: Stated product width and original unit; identify component or package.
Length: Stated product length and original unit; identify component or package.
Weight: Actual product weight and original unit; preserve component context.
Height: Stated product height and original unit; identify component or package.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Switzerland (2/2) |
| U | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (2/2) |
| Z | Width | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AA | Length | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AB | Weight | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AC | Height | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AD | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AE | Model Number | Text or raw list | Text; preserve workbook guidance |  (0/2) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Transmitter Type + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Transmitter, receiver and charging case are separate devices; a wireless microphone TX should not inherit RX specs.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.dji.com/mic-2/specs — Manufacturer specifications; Transmitter, receiver and charging case have separate dimensions and weights; use the selected component.
- https://support.apple.com/en-in/120548 — Manufacturer support; Package charger inclusion varies by region; compatible adapters are not necessarily included. (related-category reference)
- https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter — Manufacturer product page; Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. (related-category reference)
- https://www.sony.com/electronics/support/wireless-headphones-bluetooth-headphones/wh-1000xm5/specifications — Manufacturer specification; Separate impedance, Bluetooth frequency response and operating-mode battery life; preserve mode and measurement basis. (related-category reference)
- https://www.audeze.com/products/mm-100 — Manufacturer product page; THD is reported with a test frequency and SPL; sensitivity has an input reference. Preserve these conditions, not just the number. (related-category reference)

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
