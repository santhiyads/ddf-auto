# Swim Goggles & Masks — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Swim Goggles & Masks.xlsx`; Template version: 1.

Columns: **45**; AI-enabled: **14**; automatic: 7; rules: 8; excluded: 16; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 628504194225 | FORM Smart Swim 2 Swimming Goggles FSG300-SG-BK Black |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [2](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Nutrition test fields are irrelevant to swim goggles; return null and flag template review. Lens features and display are only included if supported by sources and requested field.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Nutritional Information] Per100Carbohydrates | Not applicable | Return null: nutrition test field is inappropriate for swim equipment; flag template for review. |
| Q | Nutritional Information] Per100Protein | Not applicable | Return null: nutrition test field is inappropriate for swim equipment; flag template for review. |
| R | Nutritional Information] Per100EnergyinkJ | Not applicable | Return null: nutrition test field is inappropriate for swim equipment; flag template for review. |
| S | Nutritional Information] Per100Fibre | Not applicable | Return null: nutrition test field is inappropriate for swim equipment; flag template for review. |
| T | Nutritional Information] Per100Salt | Not applicable | Return null: nutrition test field is inappropriate for swim equipment; flag template for review. |
| V | Height Value [V] | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| X | Length Value [X] | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| Z | Width Value [Z] | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AB | Weight Value [AB] | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |
| AD | Height Value [AD] | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AF | Length Value [AF] | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AH | Width Value [AH] | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AJ | Weight Value [AJ] | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Product Marketing] Nutrition test fields are irrelevant to swim goggles; return null and flag template review. Lens features and display are only included if supported by sources and requested field.
[Width Value, Length Value, Height Value, Weight Value] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Nutritional Information] Per100Carbohydrates: Return null: nutrition test field is inappropriate for swim equipment; flag template for review.
Nutritional Information] Per100Protein: Return null: nutrition test field is inappropriate for swim equipment; flag template for review.
Nutritional Information] Per100EnergyinkJ: Return null: nutrition test field is inappropriate for swim equipment; flag template for review.
Nutritional Information] Per100Fibre: Return null: nutrition test field is inappropriate for swim equipment; flag template for review.
Nutritional Information] Per100Salt: Return null: nutrition test field is inappropriate for swim equipment; flag template for review.
Height Value [V]: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Length Value [X]: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Width Value [Z]: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Weight Value [AB]: Product net weight with original unit and component scope; exclude shipping or gross weight.
Height Value [AD]: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Length Value [AF]: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Width Value [AH]: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Weight Value [AJ]: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Canada (1/1) |
| P | Nutritional Information] Per100Carbohydrates | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Q | Nutritional Information] Per100Protein | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| R | Nutritional Information] Per100EnergyinkJ | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| S | Nutritional Information] Per100Fibre | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| T | Nutritional Information] Per100Salt | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| V | Height Value [V] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| X | Length Value [X] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| Z | Width Value [Z] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AB | Weight Value [AB] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AD | Height Value [AD] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AF | Length Value [AF] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AH | Width Value [AH] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AJ | Weight Value [AJ] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Swim Goggle/Mask Type + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Nutrition test fields are irrelevant to swim goggles; return null and flag template review. Lens features and display are only included if supported by sources and requested field.

Fields requiring further interpretation or policy review:
| Field | Status |
| --- | --- |
| Nutritional Information] Per100Carbohydrates | schema anomaly |
| Nutritional Information] Per100Protein | schema anomaly |
| Nutritional Information] Per100EnergyinkJ | schema anomaly |
| Nutritional Information] Per100Fibre | schema anomaly |
| Nutritional Information] Per100Salt | schema anomaly |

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
| Context-aware instructions | 14 fields drafted |
| Product title | Proposed |
| Generic / policy review fields | 5 |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
