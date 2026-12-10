# Backpacks — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Backpacks.xlsx`; Template version: 48.

Columns: **73**; AI-enabled: **21**; automatic: 7; rules: 12; excluded: 33; sample rows: 7. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 8050597428628 | Furla Flow L Backpack Nero |
| 5 | 8050597451978 | Furla Flow Mini Backpack Sage |
| 6 | 8050597451985 | Furla Flow Mini Backpack Marshmallow |
| 7 | 8050597451992 | Furla Flow Mini Backpack Nero |
| 8 | 8050597457161 | Furla Flow S Backpack Greige |
| 9 | 8050597425474 | Furla Flow S Backpack Nero |
| 10 | 8050597425467 | Furla Flow S Backpack Marshmallow |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.furla.com/hr/en/eshop/furla-flow-WB01291BX204510071704S.html) | Manufacturer product page | The mini backpack has separate material, external pocket, adjustable straps and trolley attachment features; distinguish size variant. |
| [2](https://www.galaxus.de/en/s3/product/furla-flow-backpack-backpacks-64361301) | Retailer product page | Main compartment, slip pockets and zip pocket are separately described; do not count pockets as main compartments automatically. |
| [3](https://www.furla.com/int/en/eshop/furla-flow-WB00996BX20451020O6000.html) | Manufacturer product page | Top-handle bag variant and article number, closure and material are separate. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Laptop compartment inch rating is fit size, not litres or whole bag width.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Lock | Lock; TSA lock; locking system | Stated lock type and inclusion; zipper closure is not itself a lock. |
| X | Closure | Closure; fastening | Stated fastening mechanism; distinguish hardware decoration from functional closure. |
| Y | Water Resistance | Water resistance; water-repellent; IP rating | Stated water resistance capability or rating, preserving terminology and conditions; not a waterproof guarantee. |
| Z | Number of Compartment | Compartments; main compartments | Stated number of main compartments; distinguish pockets, slots and dividers. |
| AB | Size Value | Net content; size; capacity | Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack. |
| AD | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |
| AE | Color Code | Colour code; colorway code | Explicit manufacturer colour code, not a generic name or RGB guessed from image. |
| AF | Line or Style name | Collection; line; style name | Exact official product line/style name, not manufacturer reference or colour. |
| AG | Capacity | Capacity; volume; rated capacity | Stated product capacity with unit and basis; distinguish internal capacity, battery capacity and net contents according to category. |
| AH | Material Composition | Composition; material breakdown | Exact stated constituent materials and percentages, separating exterior, lining and trim. |
| AI | Gender | For men; For women; Target gender; Unisex | Explicit intended wearer or target gender; never infer from colour, fragrance or appearance. |
| AK | Width Value [AK] | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AM | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AO | Height Value [AO] | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AQ | Width Value [AQ] | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AS | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| AU | Height Value [AU] | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Capacity, Number of Compartment] Laptop compartment inch rating is fit size, not litres or whole bag width.
[Material Composition] Coated canvas, synthetic leather, genuine leather, exterior, lining and hardware describe different materials; do not assume leather from appearance.
[Closure, Lock] Decorative buckle, zipper and magnetic fastening are not automatically locks. TSA lock must be stated.
[Number of Compartment] Main sections, pockets, card slots and dividers are different; do not sum indiscriminately.
[Capacity, Size Value, Width Value, Length Value, Lenght Value, Height Value, Weight Value] Named S/M/L size, litres, external dimensions, handle drop and packed weight are different. Preserve dimension order and whether wheels/handles are included.
[Water Resistance] Water-repellent fabric is not full waterproof construction.
[Line or Style name, Color Code] Official style, form factor, variant and colour code are distinct; preserve named colourways.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Lock: Stated lock type and inclusion; zipper closure is not itself a lock.
Closure: Stated fastening mechanism; distinguish hardware decoration from functional closure.
Water Resistance: Stated water resistance capability or rating, preserving terminology and conditions; not a waterproof guarantee.
Number of Compartment: Stated number of main compartments; distinguish pockets, slots and dividers.
Size Value: Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
Color Code: Explicit manufacturer colour code, not a generic name or RGB guessed from image.
Line or Style name: Exact official product line/style name, not manufacturer reference or colour.
Capacity: Stated product capacity with unit and basis; distinguish internal capacity, battery capacity and net contents according to category.
Material Composition: Exact stated constituent materials and percentages, separating exterior, lining and trim.
Gender: Explicit intended wearer or target gender; never infer from colour, fragrance or appearance.
Width Value [AK]: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value [AO]: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Width Value [AQ]: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Lenght Value: Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width.
Height Value [AU]: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Italy (7/7) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/7) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | WB01085BX2045O60001020; WB01291BX20452810S1007; WB01291BX20451704S1007 (7/7) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (7/7) |
| W | Lock | Text or raw list | Text; preserve workbook guidance |  (0/7) |
| X | Closure | Text or raw list | Text; preserve workbook guidance |  (0/7) |
| Y | Water Resistance | Raw label(s) | DDF ID (check allowed code sheet) |  (0/7) |
| Z | Number of Compartment | Text or raw list | Text; preserve workbook guidance |  (0/7) |
| AB | Size Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/7) |
| AD | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/7) |
| AE | Color Code | Text or raw list | Text; preserve workbook guidance | Nero; Sage; Marshmallow (7/7) |
| AF | Line or Style name | Text or raw list | Text; preserve workbook guidance |  (0/7) |
| AG | Capacity | Text or raw list | Text; preserve workbook guidance |  (0/7) |
| AH | Material Composition | Text or raw list | Text; preserve workbook guidance | Claris Lux Calf Leather (7/7) |
| AI | Gender | Text or raw list | Text; preserve workbook guidance | Women (7/7) |
| AK | Width Value [AK] | Number + source unit/context | Numeric field; paired unit where defined | 30; 16.5; 20 (7/7) |
| AM | Length Value | Number + source unit/context | Numeric field; paired unit where defined | 16; 8; 15 (7/7) |
| AO | Height Value [AO] | Number + source unit/context | Numeric field; paired unit where defined | 31; 20; 25 (7/7) |
| AQ | Width Value [AQ] | Number + source unit/context | Numeric field; paired unit where defined |  (0/7) |
| AS | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/7) |
| AU | Height Value [AU] | Number + source unit/context | Numeric field; paired unit where defined |  (0/7) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Collection + Size Label + Backpack + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Laptop compartment inch rating is fit size, not litres or whole bag width.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.furla.com/hr/en/eshop/furla-flow-WB01291BX204510071704S.html — Manufacturer product page; The mini backpack has separate material, external pocket, adjustable straps and trolley attachment features; distinguish size variant.
- https://www.galaxus.de/en/s3/product/furla-flow-backpack-backpacks-64361301 — Retailer product page; Main compartment, slip pockets and zip pocket are separately described; do not count pockets as main compartments automatically.
- https://www.furla.com/int/en/eshop/furla-flow-WB00996BX20451020O6000.html — Manufacturer product page; Top-handle bag variant and article number, closure and material are separate. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 21 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
