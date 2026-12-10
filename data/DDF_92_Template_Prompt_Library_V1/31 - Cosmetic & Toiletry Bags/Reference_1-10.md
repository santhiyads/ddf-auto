# Cosmetic & Toiletry Bags — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Cosmetic & Toiletry Bags.xlsx`; Template version: 39.

Columns: **59**; AI-enabled: **11**; automatic: 7; rules: 8; excluded: 33; sample rows: 3. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 8050597411255 | Furla Camelia M Cosmetic Case Set Toni Mediterraneo/Soil |
| 5 | 8050597411262 | Furla Camelia M Cosmetic Case Set Toni Azzurrite/Soil |
| 6 | 8050597411279 | Furla Camelia M Cosmetic Case Set Toni Color Silver/Soil |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.furla.com/gb/en/eshop/furla-camelia-WE00453ARE0001007BBR00.html) | Manufacturer product page | The Camelia cosmetic case has a combined named colour variant; do not apply a sibling case colour or model. |
| [2](https://www.furla.com/int/en/eshop/furla-flow-WB00996BX20451020O6000.html) | Manufacturer product page | Top-handle bag variant and article number, closure and material are separate. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Multi-case set may have separate dimensions and closures; retain each piece, not a merged size.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Closure | Closure; fastening | Stated fastening mechanism; distinguish hardware decoration from functional closure. |
| S | Water Resistance | Water resistance; water-repellent; IP rating | Stated water resistance capability or rating, preserving terminology and conditions; not a waterproof guarantee. |
| T | Number of Compartment | Compartments; main compartments | Stated number of main compartments; distinguish pockets, slots and dividers. |
| U | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| AA | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AC | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| AE | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AG | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Closure, Number of Compartment, Width Value, Lenght Value, Height Value] Multi-case set may have separate dimensions and closures; retain each piece, not a merged size.
[Closure] Decorative buckle, zipper and magnetic fastening are not automatically locks. TSA lock must be stated.
[Number of Compartment] Main sections, pockets, card slots and dividers are different; do not sum indiscriminately.
[Width Value, Lenght Value, Height Value, Weight Value] Named S/M/L size, litres, external dimensions, handle drop and packed weight are different. Preserve dimension order and whether wheels/handles are included.
[Water Resistance] Water-repellent fabric is not full waterproof construction.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Closure: Stated fastening mechanism; distinguish hardware decoration from functional closure.
Water Resistance: Stated water resistance capability or rating, preserving terminology and conditions; not a waterproof guarantee.
Number of Compartment: Stated number of main compartments; distinguish pockets, slots and dividers.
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
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Italy (3/3) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | WE00453BX25882739S1007; WE00453BX25892741S1007; WE00453BX25902740S1007 (3/3) |
| R | Closure | Text or raw list | Text; preserve workbook guidance | Zip (3/3) |
| S | Water Resistance | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| T | Number of Compartment | Text or raw list | Text; preserve workbook guidance | 1 (3/3) |
| U | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (3/3) |
| AA | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AC | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AE | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AG | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Collection + Size + Cosmetic/Toiletry Case + Set + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Multi-case set may have separate dimensions and closures; retain each piece, not a merged size.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.furla.com/gb/en/eshop/furla-camelia-WE00453ARE0001007BBR00.html — Manufacturer product page; The Camelia cosmetic case has a combined named colour variant; do not apply a sibling case colour or model.
- https://www.furla.com/int/en/eshop/furla-flow-WB00996BX20451020O6000.html — Manufacturer product page; Top-handle bag variant and article number, closure and material are separate. (related-category reference)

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
