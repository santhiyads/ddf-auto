# Briefcases — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Briefcases.xlsx`; Template version: 45.

Columns: **70**; AI-enabled: **18**; automatic: 7; rules: 12; excluded: 33; sample rows: 5. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 8056283182805 | Ferragamo Briefcase With Gancini Buckles 241258 763935 Black |
| 5 | 8056283176415 | Ferragamo Embossed Gancini Briefcase 241364 763369 Black |
| 6 | 8056283755818 | Ferragamo Monogram Business Bag 241660 775979 Black |
| 7 | 8056283734516 | Ferragamo East-West Briefcase 241607 775164 Black |
| 8 | 8056283734523 | Ferragamo East-West Briefcase 241607 775165 Brown |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.furla.com/int/en/eshop/furla-flow-WB00996BX20451020O6000.html) | Manufacturer product page | Top-handle bag variant and article number, closure and material are separate. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Laptop fit and actual compartment capacity differ; strap drop is not briefcase height.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Closure | Closure; fastening | Stated fastening mechanism; distinguish hardware decoration from functional closure. |
| X | Water Resistance | Water resistance; water-repellent; IP rating | Stated water resistance capability or rating, preserving terminology and conditions; not a waterproof guarantee. |
| Y | Number of Compartment | Compartments; main compartments | Stated number of main compartments; distinguish pockets, slots and dividers. |
| Z | Line or Style Name | Collection; line; style name | Exact official product line/style name, not manufacturer reference or colour. |
| AA | Material Composition | Composition; material breakdown | Exact stated constituent materials and percentages, separating exterior, lining and trim. |
| AB | Capacity | Capacity; volume; rated capacity | Stated product capacity with unit and basis; distinguish internal capacity, battery capacity and net contents according to category. |
| AD | Size Value | Net content; size; capacity | Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack. |
| AF | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |
| AH | Width Value [AH] | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AJ | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AL | Height Value [AL] | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AN | Width Value [AN] | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AP | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| AR | Height Value [AR] | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Capacity, Number of Compartment] Laptop fit and actual compartment capacity differ; strap drop is not briefcase height.
[Material Composition] Coated canvas, synthetic leather, genuine leather, exterior, lining and hardware describe different materials; do not assume leather from appearance.
[Closure] Decorative buckle, zipper and magnetic fastening are not automatically locks. TSA lock must be stated.
[Number of Compartment] Main sections, pockets, card slots and dividers are different; do not sum indiscriminately.
[Capacity, Size Value, Width Value, Length Value, Lenght Value, Height Value, Weight Value] Named S/M/L size, litres, external dimensions, handle drop and packed weight are different. Preserve dimension order and whether wheels/handles are included.
[Water Resistance] Water-repellent fabric is not full waterproof construction.
[Line or Style Name] Official style, form factor, variant and colour code are distinct; preserve named colourways.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Closure: Stated fastening mechanism; distinguish hardware decoration from functional closure.
Water Resistance: Stated water resistance capability or rating, preserving terminology and conditions; not a waterproof guarantee.
Number of Compartment: Stated number of main compartments; distinguish pockets, slots and dividers.
Line or Style Name: Exact official product line/style name, not manufacturer reference or colour.
Material Composition: Exact stated constituent materials and percentages, separating exterior, lining and trim.
Capacity: Stated product capacity with unit and basis; distinguish internal capacity, battery capacity and net contents according to category.
Size Value: Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
Width Value [AH]: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value [AL]: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Width Value [AN]: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Lenght Value: Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width.
Height Value [AR]: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Italy (5/5) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/5) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | 241258 763935; 241364 763369; 241660 775979 (5/5) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (5/5) |
| W | Closure | Text or raw list | Text; preserve workbook guidance |  (0/5) |
| X | Water Resistance | Raw label(s) | DDF ID (check allowed code sheet) |  (0/5) |
| Y | Number of Compartment | Text or raw list | Text; preserve workbook guidance |  (0/5) |
| Z | Line or Style Name | Text or raw list | Text; preserve workbook guidance |  (0/5) |
| AA | Material Composition | Text or raw list | Text; preserve workbook guidance | Hammered Calfskin; Hammered and Embossed Calfskin; Calfskin and Fabric (5/5) |
| AB | Capacity | Text or raw list | Text; preserve workbook guidance |  (0/5) |
| AD | Size Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/5) |
| AF | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/5) |
| AH | Width Value [AH] | Number + source unit/context | Numeric field; paired unit where defined | 1.3; 2.3; 2.7 (5/5) |
| AJ | Length Value | Number + source unit/context | Numeric field; paired unit where defined | 14.1; 13.3; 15.7 (5/5) |
| AL | Height Value [AL] | Number + source unit/context | Numeric field; paired unit where defined | 11; 12.2; 11.4 (5/5) |
| AN | Width Value [AN] | Number + source unit/context | Numeric field; paired unit where defined |  (0/5) |
| AP | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/5) |
| AR | Height Value [AR] | Number + source unit/context | Numeric field; paired unit where defined |  (0/5) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Collection/Style + Briefcase + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Laptop fit and actual compartment capacity differ; strap drop is not briefcase height.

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
| Context-aware instructions | 18 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
