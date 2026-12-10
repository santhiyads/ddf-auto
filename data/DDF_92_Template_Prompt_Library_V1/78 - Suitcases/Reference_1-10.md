# Suitcases — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Suitcases.xlsx`; Template version: 41.

Columns: **65**; AI-enabled: **16**; automatic: 7; rules: 8; excluded: 34; sample rows: 2. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 8032803667137 | Mandarina Duck Logoduck Medium Expandable Trolley P10SZV3205J Yellow |
| 5 | 8032803687555 | Mandarina Duck Logoduck Medium Expandable Trolley P10SZV32466 Silver |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.furla.com/int/en/eshop/furla-flow-WB00996BX20451020O6000.html) | Manufacturer product page | Top-handle bag variant and article number, closure and material are separate. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Dual wheels may be counted by assemblies or individual wheels; use stated count. Expanded/external dimensions include wheels/handles only when stated.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Material | Material; composition | Stated construction material; retain component and percentages; distinguish coating and finish. |
| S | Number of Wheels | Wheels; spinner system | Number of wheel assemblies or wheels as specified, retaining dual-wheel distinction. |
| T | Number of Compartments | Compartments; main compartments | Stated count of main compartments, not individual pockets or card slots. |
| U | Lock | Lock; TSA lock; locking system | Stated lock type and inclusion; zipper closure is not itself a lock. |
| V | Line or Style Name | Collection; line; style name | Exact official product line/style name, not manufacturer reference or colour. |
| W | Material Composition | Composition; material breakdown | Exact stated constituent materials and percentages, separating exterior, lining and trim. |
| X | Handle | Handle; grip; telescopic handle | Stated handle type and construction; do not infer detachable or telescopic functionality. |
| Y | Water Resistance | Water resistance; water-repellent; IP rating | Stated water resistance capability or rating, preserving terminology and conditions; not a waterproof guarantee. |
| AA | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| AG | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AI | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AK | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AM | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Number of Wheels, Lock, Width Value, Length Value, Height Value] Dual wheels may be counted by assemblies or individual wheels; use stated count. Expanded/external dimensions include wheels/handles only when stated.
[Material, Material Composition] Coated canvas, synthetic leather, genuine leather, exterior, lining and hardware describe different materials; do not assume leather from appearance.
[Lock] Decorative buckle, zipper and magnetic fastening are not automatically locks. TSA lock must be stated.
[Number of Compartments] Main sections, pockets, card slots and dividers are different; do not sum indiscriminately.
[Width Value, Length Value, Height Value, Weight Value] Named S/M/L size, litres, external dimensions, handle drop and packed weight are different. Preserve dimension order and whether wheels/handles are included.
[Water Resistance] Water-repellent fabric is not full waterproof construction.
[Line or Style Name] Official style, form factor, variant and colour code are distinct; preserve named colourways.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Material: Stated construction material; retain component and percentages; distinguish coating and finish.
Number of Wheels: Number of wheel assemblies or wheels as specified, retaining dual-wheel distinction.
Number of Compartments: Stated count of main compartments, not individual pockets or card slots.
Lock: Stated lock type and inclusion; zipper closure is not itself a lock.
Line or Style Name: Exact official product line/style name, not manufacturer reference or colour.
Material Composition: Exact stated constituent materials and percentages, separating exterior, lining and trim.
Handle: Stated handle type and construction; do not infer detachable or telescopic functionality.
Water Resistance: Stated water resistance capability or rating, preserving terminology and conditions; not a waterproof guarantee.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Italy (2/2) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | P10SZV3205J; P10SZV32466 (2/2) |
| R | Material | Text or raw list | Text; preserve workbook guidance | Polycarbonate (2/2) |
| S | Number of Wheels | Text or raw list | Text; preserve workbook guidance | 4 (2/2) |
| T | Number of Compartments | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| U | Lock | Text or raw list | Text; preserve workbook guidance | TSA Lock (2/2) |
| V | Line or Style Name | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| W | Material Composition | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| X | Handle | Raw label(s) | DDF ID (check allowed code sheet) | Yes (2/2) |
| Y | Water Resistance | Raw label(s) | DDF ID (check allowed code sheet) |  (0/2) |
| AA | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (2/2) |
| AG | Width Value | Number + source unit/context | Numeric field; paired unit where defined | 32 (2/2) |
| AI | Length Value | Number + source unit/context | Numeric field; paired unit where defined | 45 (2/2) |
| AK | Height Value | Number + source unit/context | Numeric field; paired unit where defined | 69 (2/2) |
| AM | Weight Value | Number + source unit/context | Numeric field; paired unit where defined | 3.8 (2/2) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Collection + Size + Trolley/Suitcase + Expandable Feature + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Dual wheels may be counted by assemblies or individual wheels; use stated count. Expanded/external dimensions include wheels/handles only when stated.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.furla.com/int/en/eshop/furla-flow-WB00996BX20451020O6000.html — Manufacturer product page; Top-handle bag variant and article number, closure and material are separate. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Related-category web guidance only |
| Domain tips | Draft |
| Context-aware instructions | 16 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
