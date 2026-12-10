# Camera Bags & Cases — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Camera Bags & Cases.xlsx`; Template version: 26.

Columns: **61**; AI-enabled: **13**; automatic: 7; rules: 8; excluded: 33; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 5052592053662 | HOVERAir X1 Travel Case Black |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.furla.com/int/en/eshop/furla-flow-WB00996BX20451020O6000.html) | Manufacturer product page | Top-handle bag variant and article number, closure and material are separate. |
| [2](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [3](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: A case for a camera does not include that camera. External and internal compartment dimensions differ.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Color | Colour; colorway; shade | Actual product colour or official shade for the selected variant; distinguish material and finish. |
| S | What's Included | In the box; Package contents | Exact included items and quantities for this SKU; exclude optional and separately sold accessories. |
| T | Warning | Warnings; safety information | Actual product warning, preserving scope; do not invent regulatory statements. |
| U | Suitable for | Compatibility; Fits; For | Named supported products or applications; distinguish compatible equipment from included equipment. |
| V | Feature | Features; highlights; specs | Distinct source-supported features of this exact product, retaining component and conditions. |
| W | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| AC | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AE | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| AG | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AI | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Suitable for, What's Included] A case for a camera does not include that camera. External and internal compartment dimensions differ.
[Width Value, Lenght Value, Height Value, Weight Value] Named S/M/L size, litres, external dimensions, handle drop and packed weight are different. Preserve dimension order and whether wheels/handles are included.
[Model Number] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
[Suitable for, What's Included] Compatibility does not establish inclusion; preserve exact host generation, connector, size and restrictions.
[Width Value, Lenght Value, Height Value, Weight Value] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Color: Actual product colour or official shade for the selected variant; distinguish material and finish.
What's Included: Exact included items and quantities for this SKU; exclude optional and separately sold accessories.
Warning: Actual product warning, preserving scope; do not invent regulatory statements.
Suitable for: Named supported products or applications; distinguish compatible equipment from included equipment.
Feature: Distinct source-supported features of this exact product, retaining component and conditions.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Lenght Value: Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | China (1/1) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| R | Color | Text or raw list | Text; preserve workbook guidance | Black (1/1) |
| S | What's Included | Text or raw list | Text; preserve workbook guidance | HOVERAir X1 Travel Case (1/1) |
| T | Warning | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| U | Suitable for | Text or raw list | Text; preserve workbook guidance | HOVERAir X1 (1/1) |
| V | Feature | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| W | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (1/1) |
| AC | Width Value | Number + source unit/context | Numeric field; paired unit where defined | 160 (1/1) |
| AE | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined | 195 (1/1) |
| AG | Height Value | Number + source unit/context | Numeric field; paired unit where defined | 47 (1/1) |
| AI | Weight Value | Number + source unit/context | Numeric field; paired unit where defined | 215 (1/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Collection + Camera Case Type + Compatible Model + Reference + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- A case for a camera does not include that camera. External and internal compartment dimensions differ.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.furla.com/int/en/eshop/furla-flow-WB00996BX20451020O6000.html — Manufacturer product page; Top-handle bag variant and article number, closure and material are separate. (related-category reference)
- https://support.apple.com/en-in/120548 — Manufacturer support; Package charger inclusion varies by region; compatible adapters are not necessarily included. (related-category reference)
- https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter — Manufacturer product page; Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Related-category web guidance only |
| Domain tips | Draft |
| Context-aware instructions | 13 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
