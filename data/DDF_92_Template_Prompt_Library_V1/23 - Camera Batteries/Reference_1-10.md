# Camera Batteries — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Camera Batteries.xlsx`; Template version: 17.

Columns: **55**; AI-enabled: **11**; automatic: 7; rules: 4; excluded: 33; sample rows: 2. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 810116380756 | GoPro Enduro Rechargeable Battery For Hero 13 AEBAT-001 Black |
| 5 | 810116381326 | GoPro Enduro 2-Pack Rechargeable Batteries For Hero 13 AEBAT-201 Black |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://gopro.com/en/us/shop/mounts-accessories/hero13-black-dual-battery-charger-enduro-batteries/AEDBD-201-master.html) | Related manufacturer bundle | Two included batteries are separate from charging unit; do not treat combined capacity as capacity per cell. Exact standalone SKU still needs verification. |
| [2](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [3](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Cell capacity mAh and energy Wh are distinct; per-battery rating is not total pack capacity; charger compatibility is model-specific.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer | Manufacturer; Manufactured by | Actual explicitly named manufacturer, not retailer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Battery Type | Battery chemistry; cell type | Stated battery chemistry/technology, not charger type or battery capacity. |
| X | Compatible | Compatible with; supported devices | Explicit compatible model identifiers; do not infer from brand or connector appearance. |
| Y | Capacity | Capacity; volume; rated capacity | Stated product capacity with unit and basis; distinguish internal capacity, battery capacity and net contents according to category. |
| Z | Weight | Weight; net weight | Actual product weight and original unit; preserve component context. |
| AA | Height | Dimensions; height | Stated product height and original unit; identify component or package. |
| AB | Length | Dimensions; length | Stated product length and original unit; identify component or package. |
| AC | Width | Dimensions; width | Stated product width and original unit; identify component or package. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Capacity, Battery Type, Compatible] Cell capacity mAh and energy Wh are distinct; per-battery rating is not total pack capacity; charger compatibility is model-specific.
[Model Number] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
[Compatible] Compatibility does not establish inclusion; preserve exact host generation, connector, size and restrictions.
[Width, Length, Height, Weight] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer: Actual explicitly named manufacturer, not retailer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Battery Type: Stated battery chemistry/technology, not charger type or battery capacity.
Compatible: Explicit compatible model identifiers; do not infer from brand or connector appearance.
Capacity: Stated product capacity with unit and basis; distinguish internal capacity, battery capacity and net contents according to category.
Weight: Actual product weight and original unit; preserve component context.
Height: Stated product height and original unit; identify component or package.
Length: Stated product length and original unit; identify component or package.
Width: Stated product width and original unit; identify component or package.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | China (2/2) |
| P | Manufacturer | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | AEBAT-001; AEBAT-201 (2/2) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (2/2) |
| W | Battery Type | Text or raw list | Text; preserve workbook guidance | Rechargeable Battery (2/2) |
| X | Compatible | Text or raw list | Text; preserve workbook guidance | HERO13 Black (2/2) |
| Y | Capacity | Text or raw list | Text; preserve workbook guidance | 1900 mAh (2/2) |
| Z | Weight | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AA | Height | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AB | Length | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AC | Width | Text or raw list | Text; preserve workbook guidance |  (0/2) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Battery Series + Compatible Camera + Pack Count + Model.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Cell capacity mAh and energy Wh are distinct; per-battery rating is not total pack capacity; charger compatibility is model-specific.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://gopro.com/en/us/shop/mounts-accessories/hero13-black-dual-battery-charger-enduro-batteries/AEDBD-201-master.html — Related manufacturer bundle; Two included batteries are separate from charging unit; do not treat combined capacity as capacity per cell. Exact standalone SKU still needs verification.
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
