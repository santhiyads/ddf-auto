# Activity Monitors — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Activity Monitors.xlsx`; Template version: 24.

Columns: **63**; AI-enabled: **9**; automatic: 7; rules: 14; excluded: 33; sample rows: 3. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 8806095380353 | Samsung Galaxy Fit 3 Fitness Traker SM-R390NIDAMEA Pink Gold |
| 5 | 8806095380384 | Samsung Galaxy Fit 3 Fitness Traker SM-R390NZAAMEA Gray |
| 6 | 8806095380346 | Samsung Galaxy Fit 3 Fitness Traker SM-R390NZSAMEA Silver |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.samsung.com/ca/watches/galaxy-fit/galaxy-fit3-gray-bluetooth-sm-r390nzaaxac/) | Manufacturer product page | Body weight excludes the band; display size, physical size and sensors appear separately. |
| [2](https://support.apple.com/en-in/105099) | Manufacturer technical guide | USB-C connector roles and supported capabilities differ; compatibility needs exact model. |
| [3](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [4](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Tracker body, band and combined device measurements differ. Display diagonal is not device width; sensors do not establish medical-grade measurement.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Manufacturer SKU | MPN; Manufacturer SKU; Part no. | Exact maker-issued SKU for the selected configuration; exclude retailer identifiers. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| AG | Product Awards Name | Awards; Award winner | Name of an award granted to the exact product, not a brand award or nomination. |
| AL | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AN | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AP | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AR | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Weight Value, Width Value, Length Value, Height Value] Tracker body, band and combined device measurements differ. Display diagonal is not device width; sensors do not establish medical-grade measurement.
[Manufacturer SKU] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
[Width Value, Length Value, Height Value, Weight Value] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Manufacturer SKU: Exact maker-issued SKU for the selected configuration; exclude retailer identifiers.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Product Awards Name: Name of an award granted to the exact product, not a brand award or nomination.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Korea (the Republic of) (3/3) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Q | Manufacturer SKU | Text or raw list | Text; preserve workbook guidance | SM-R390NIDAMEA; SM-R390NZAAMEA; SM-R390NZSAMEA (3/3) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (3/3) |
| AG | Product Awards Name | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AL | Width Value | Number + source unit/context | Numeric field; paired unit where defined | 2.88 (1/3) |
| AN | Length Value | Number + source unit/context | Numeric field; paired unit where defined | 0.99 (1/3) |
| AP | Height Value | Number + source unit/context | Numeric field; paired unit where defined | 4.29 (1/3) |
| AR | Weight Value | Number + source unit/context | Numeric field; paired unit where defined | 36.8 (1/3) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Activity Tracker Type + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Tracker body, band and combined device measurements differ. Display diagonal is not device width; sensors do not establish medical-grade measurement.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.samsung.com/ca/watches/galaxy-fit/galaxy-fit3-gray-bluetooth-sm-r390nzaaxac/ — Manufacturer product page; Body weight excludes the band; display size, physical size and sensors appear separately.
- https://support.apple.com/en-in/105099 — Manufacturer technical guide; USB-C connector roles and supported capabilities differ; compatibility needs exact model. (related-category reference)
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
