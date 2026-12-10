# Vehicle Magnets — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Vehicle Magnets.xlsx`; Template version: 3.

Columns: **49**; AI-enabled: **21**; automatic: 7; rules: 1; excluded: 20; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 194644177119 | Anker Car Magnetic Bracket A9101H41 Silver |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [2](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Sample is magnetic car bracket; retail offer fields need dated seller context. Magnetic mount does not establish wireless charging.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| R | availability | Availability; stock status | Explicit seller/market-specific availability at source observation time; do not infer from active page. |
| S | availability date | Availability date; preorder date | Explicit availability date for selected offer and market. |
| T | expiration date | Offer expiry; expiry date | Explicit applicable date and scope; do not confuse product expiry and offer end. |
| V | sale price | Sale price; offer price | Explicit selected SKU sale price with currency and offer date/context; not list price. |
| W | sale ​​price ​​effective ​​date | Sale dates; offer period | Explicit offer validity period, preserving both dates when given. |
| Y | unit ​​pricing measure Value | Unit pricing measure | Declared quantity and unit used for unit-price calculation, not inferred pack measure. |
| Z | Manufacturer Part Number | MPN; Manufacturer Part Number | Exact part number assigned by the maker; preserve punctuation and leading zeros. |
| AA | Identifier Exists | GTIN; MPN; identifiers | Use only explicit catalog identifier status; absence on one page is not proof no identifier exists. |
| AB | Condition | Condition | Explicit item condition; do not assume new from catalogue placement. |
| AC | Adult | Age restriction; adult content | Explicit applicable age restriction or adult-content classification, not guessed from product type. |
| AD | Multipack | Multipack; pack count | Stated count of identical products sold as one pack; not distinct items in a bundle. |
| AE | Is Bundle | Bundle; set | Explicit grouping of distinct items; distinguish multiple identical products. |
| AF | Energy Efficiency Class | Energy label; efficiency class | Explicit applicable energy class and labeling scheme; not inferred from low power use. |
| AG | Age Group | Age group; intended age | Explicit target age group; not inferred from design. |
| AH | Color | Colour; colorway; shade | Actual product colour or official shade for the selected variant; distinguish material and finish. |
| AI | Gender | For men; For women; Target gender; Unisex | Explicit intended wearer or target gender; never infer from colour, fragrance or appearance. |
| AJ | Material | Material; composition | Stated construction material; retain component and percentages; distinguish coating and finish. |
| AK | Pattern | Pattern; motif | Stated actual pattern or motif; not colour or product category. |
| AL | Size Type | Size type; sizing | Explicit size classification system, not physical dimensions. |
| AM | Size System | Size system; regional size | Explicit size-system designation; no inference from seller locale. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Is Bundle, Multipack, sale price, availability] Sample is magnetic car bracket; retail offer fields need dated seller context. Magnetic mount does not establish wireless charging.
[Manufacturer Part Number] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
availability: Explicit seller/market-specific availability at source observation time; do not infer from active page.
availability date: Explicit availability date for selected offer and market.
expiration date: Explicit applicable date and scope; do not confuse product expiry and offer end.
sale price: Explicit selected SKU sale price with currency and offer date/context; not list price.
sale ​​price ​​effective ​​date: Explicit offer validity period, preserving both dates when given.
unit ​​pricing measure Value: Declared quantity and unit used for unit-price calculation, not inferred pack measure.
Manufacturer Part Number: Exact part number assigned by the maker; preserve punctuation and leading zeros.
Identifier Exists: Use only explicit catalog identifier status; absence on one page is not proof no identifier exists.
Condition: Explicit item condition; do not assume new from catalogue placement.
Adult: Explicit applicable age restriction or adult-content classification, not guessed from product type.
Multipack: Stated count of identical products sold as one pack; not distinct items in a bundle.
Is Bundle: Explicit grouping of distinct items; distinguish multiple identical products.
Energy Efficiency Class: Explicit applicable energy class and labeling scheme; not inferred from low power use.
Age Group: Explicit target age group; not inferred from design.
Color: Actual product colour or official shade for the selected variant; distinguish material and finish.
Gender: Explicit intended wearer or target gender; never infer from colour, fragrance or appearance.
Material: Stated construction material; retain component and percentages; distinguish coating and finish.
Pattern: Stated actual pattern or motif; not colour or product category.
Size Type: Explicit size classification system, not physical dimensions.
Size System: Explicit size-system designation; no inference from seller locale.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Switzerland (1/1) |
| R | availability | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| S | availability date | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| T | expiration date | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| V | sale price | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| W | sale ​​price ​​effective ​​date | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Y | unit ​​pricing measure Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| Z | Manufacturer Part Number | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AA | Identifier Exists | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AB | Condition | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AC | Adult | Raw label(s) | DDF ID (check allowed code sheet) | Yes (1/1) |
| AD | Multipack | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AE | Is Bundle | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AF | Energy Efficiency Class | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AG | Age Group | Raw label(s) | DDF ID (check allowed code sheet) | Adult (1/1) |
| AH | Color | Text or raw list | Text; preserve workbook guidance | Silver (1/1) |
| AI | Gender | Raw label(s) | DDF ID (check allowed code sheet) | Unisex (1/1) |
| AJ | Material | Text or raw list | Text; preserve workbook guidance | Fiber (1/1) |
| AK | Pattern | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AL | Size Type | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AM | Size System | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Car Mount/Vehicle Magnet Type + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Sample is magnetic car bracket; retail offer fields need dated seller context. Magnetic mount does not establish wireless charging.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://support.apple.com/en-in/120548 — Manufacturer support; Package charger inclusion varies by region; compatible adapters are not necessarily included. (related-category reference)
- https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter — Manufacturer product page; Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Related-category web guidance only |
| Domain tips | Draft |
| Context-aware instructions | 21 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
