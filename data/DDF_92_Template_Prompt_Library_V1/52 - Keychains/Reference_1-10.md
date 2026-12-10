# Keychains — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Keychains.xlsx`; Template version: 9.

Columns: **52**; AI-enabled: **8**; automatic: 7; rules: 4; excluded: 33; sample rows: 0. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
No populated sample title; title convention is provisional.

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [2](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
| [3](https://www.swarovski.com/en-IN/p-M5747642/Dextera-bracelet-Round-cut-White-Rhodium-plated?variantID=5747642) | Manufacturer product page | Length range and plating/material are separate. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Charm and key ring hardware may differ; no delivery example available, so proposed naming order requires client confirmation.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Height | Dimensions; height | Stated product height and original unit; identify component or package. |
| X | Length | Dimensions; length | Stated product length and original unit; identify component or package. |
| Y | Weight | Weight; net weight | Actual product weight and original unit; preserve component context. |
| Z | Width | Dimensions; width | Stated product width and original unit; identify component or package. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Model Number, Product Marketing] Charm and key ring hardware may differ; no delivery example available, so proposed naming order requires client confirmation.
[Model Number] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
[Width, Length, Height, Weight] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Height: Stated product height and original unit; identify component or package.
Length: Stated product length and original unit; identify component or package.
Weight: Actual product weight and original unit; preserve component context.
Width: Stated product width and original unit; identify component or package.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) |  (0/0) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/0) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance |  (0/0) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (0/0) |
| W | Height | Text or raw list | Text; preserve workbook guidance |  (0/0) |
| X | Length | Text or raw list | Text; preserve workbook guidance |  (0/0) |
| Y | Weight | Text or raw list | Text; preserve workbook guidance |  (0/0) |
| Z | Width | Text or raw list | Text; preserve workbook guidance |  (0/0) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Collection + Keychain/Keyring Type + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Charm and key ring hardware may differ; no delivery example available, so proposed naming order requires client confirmation.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://support.apple.com/en-in/120548 — Manufacturer support; Package charger inclusion varies by region; compatible adapters are not necessarily included. (related-category reference)
- https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter — Manufacturer product page; Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. (related-category reference)
- https://www.swarovski.com/en-IN/p-M5747642/Dextera-bracelet-Round-cut-White-Rhodium-plated?variantID=5747642 — Manufacturer product page; Length range and plating/material are separate. (related-category reference)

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
