# Camera Battery Chargers — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Camera Battery Chargers.xlsx`; Template version: 16.

Columns: **55**; AI-enabled: **9**; automatic: 7; rules: 11; excluded: 28; sample rows: 2. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 810116380770 | GoPro Dual Battery Charger For Hero 13 Black AEDBD-201-EU Black |
| 5 | 810116381340 | GoPro Contacto Magnetic Door And Power Cable Kit ADCON-001 Black |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://gopro.com/en/us/shop/mounts-accessories/hero13-black-dual-battery-charger-enduro-batteries/AEDBD-201-master.html) | Manufacturer product page | Bundle includes a dual charger, two HERO13 Enduro batteries and USB-C cable. Battery compatibility and included contents differ from charger capabilities. |
| [2](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [3](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Dual-bay charger is not battery capacity; verify whether cells are included and regional plug differs.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| U | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| V | Types | Product type; technical specifications | Explicit product type or technology as named, not assumed compatibility. |
| W | Material Composition | Composition; material breakdown | Exact stated constituent materials and percentages, separating exterior, lining and trim. |
| Y | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AA | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| AC | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AE | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Types, Material Composition] Dual-bay charger is not battery capacity; verify whether cells are included and regional plug differs.
[Model Number] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
[Width Value, Lenght Value, Height Value, Weight Value] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Types: Explicit product type or technology as named, not assumed compatibility.
Material Composition: Exact stated constituent materials and percentages, separating exterior, lining and trim.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Lenght Value: Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | China (2/2) |
| P | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (2/2) |
| U | Model Number | Text or raw list | Text; preserve workbook guidance | AEDBD-201-EU; ADCON-001 (2/2) |
| V | Types | Text or raw list | Text; preserve workbook guidance | USB-C (2/2) |
| W | Material Composition | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| Y | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |
| AA | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |
| AC | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |
| AE | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Charger Type + Compatible Camera/Battery + Bundle + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Dual-bay charger is not battery capacity; verify whether cells are included and regional plug differs.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://gopro.com/en/us/shop/mounts-accessories/hero13-black-dual-battery-charger-enduro-batteries/AEDBD-201-master.html — Manufacturer product page; Bundle includes a dual charger, two HERO13 Enduro batteries and USB-C cable. Battery compatibility and included contents differ from charger capabilities.
- https://support.apple.com/en-in/120548 — Manufacturer support; Package charger inclusion varies by region; compatible adapters are not necessarily included. (related-category reference)
- https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter — Manufacturer product page; Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 9 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
