# Pens — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Pens.xlsx`; Template version: 13.

Columns: **64**; AI-enabled: **16**; automatic: 7; rules: 8; excluded: 33; sample rows: 4. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 9009656781838 | Swarovski Crystal Shimmer Ballpoint Pen 5678183 White |
| 5 | 9009656781821 | Swarovski Crystal Shimmer Ballpoint Pen 5678182 Rose Gold |
| 6 | 9009656781845 | Swarovski Crystal Shimmer Ballpoint Pen 5678184 Black |
| 7 | 9009656937259 | Swarovski Crystalline Lustre Ballpoint Pen 5693725 Pink |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.montblanc.com/en-us/customer-service-rna/care-services/writing-instruments.html) | Manufacturer care guide | Refill compatibility and ink colour are separate from pen body material or finish. |
| [2](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [3](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Fountain, rollerball and ballpoint use distinct refill/ink systems; nib grade differs from body material and ink colour.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Manufacturer SKU | MPN; Manufacturer SKU; Part no. | Exact maker-issued SKU for the selected configuration; exclude retailer identifiers. |
| R | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| S | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| X | Type | Product type; technical specifications | Explicit relevant product classification; preserve independent supported characteristics for mapping rather than forcing a dropdown. |
| Y | Available for Degrees of Writing | Nib grade; point size | Stated writing widths/grades, distinguishing selected point from available alternatives. |
| Z | Material | Material; composition | Stated construction material; retain component and percentages; distinguish coating and finish. |
| AA | Nib | Nib size; nib material | Stated nib type, size and material, retaining distinction; not pen barrel material. |
| AB | Packaging | Packaging; pack type | Actual selected product packaging format, excluding delivery box. |
| AC | Filling system | Filling mechanism; refill type | Stated ink delivery/refill mechanism and compatibility; not ink colour. |
| AD | Trim | Trim; fittings; finish | Stated trim material/finish, distinct from barrel or nib composition. |
| AF | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AH | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AJ | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AL | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Type, Nib, Filling system, Trim] Fountain, rollerball and ballpoint use distinct refill/ink systems; nib grade differs from body material and ink colour.
[Model Number, Manufacturer SKU] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
[Width Value, Length Value, Height Value, Weight Value] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Manufacturer SKU: Exact maker-issued SKU for the selected configuration; exclude retailer identifiers.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Type: Explicit relevant product classification; preserve independent supported characteristics for mapping rather than forcing a dropdown.
Available for Degrees of Writing: Stated writing widths/grades, distinguishing selected point from available alternatives.
Material: Stated construction material; retain component and percentages; distinguish coating and finish.
Nib: Stated nib type, size and material, retaining distinction; not pen barrel material.
Packaging: Actual selected product packaging format, excluding delivery box.
Filling system: Stated ink delivery/refill mechanism and compatibility; not ink colour.
Trim: Stated trim material/finish, distinct from barrel or nib composition.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Austria (4/4) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| Q | Manufacturer SKU | Text or raw list | Text; preserve workbook guidance | 5678183; 5678182; 5678184 (4/4) |
| R | Model Number | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| S | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (4/4) |
| X | Type | Raw label(s) | DDF ID (check allowed code sheet) | Ballpoint (4/4) |
| Y | Available for Degrees of Writing | Raw label(s) | Multiple DDF IDs |  (0/4) |
| Z | Material | Text or raw list | Text; preserve workbook guidance | Crystals, White lacquered; Crystals, Rose gold-tone plated; Crystals, Black lacquered (4/4) |
| AA | Nib | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| AB | Packaging | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| AC | Filling system | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| AD | Trim | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| AF | Width Value | Number + source unit/context | Numeric field; paired unit where defined | 0.9; 1; 1.1 (4/4) |
| AH | Length Value | Number + source unit/context | Numeric field; paired unit where defined | 14.5; 14.4 (4/4) |
| AJ | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/4) |
| AL | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/4) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Collection + Writing Instrument Type + Nib/Point + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Fountain, rollerball and ballpoint use distinct refill/ink systems; nib grade differs from body material and ink colour.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.montblanc.com/en-us/customer-service-rna/care-services/writing-instruments.html — Manufacturer care guide; Refill compatibility and ink colour are separate from pen body material or finish.
- https://support.apple.com/en-in/120548 — Manufacturer support; Package charger inclusion varies by region; compatible adapters are not necessarily included. (related-category reference)
- https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter — Manufacturer product page; Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 16 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
