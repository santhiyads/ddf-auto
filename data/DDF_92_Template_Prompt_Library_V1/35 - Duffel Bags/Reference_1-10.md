# Duffel Bags — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Duffel Bags.xlsx`; Template version: 38.

Columns: **75**; AI-enabled: **22**; automatic: 7; rules: 13; excluded: 33; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 8056283755740 | Ferragamo Monogram Duffel Bag 241649 775972 Black |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.furla.com/int/en/eshop/furla-flow-WB00996BX20451020O6000.html) | Manufacturer product page | Top-handle bag variant and article number, closure and material are separate. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Airline linear dimensions are not compartment capacity; distinguish packed/expanded and empty/loaded dimensions.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Style Name | Collection; style name | Official product style or collection name, excluding generic type and shade. |
| X | Color Code | Colour code; colorway code | Explicit manufacturer colour code, not a generic name or RGB guessed from image. |
| Y | Season | Season; collection season | Explicit collection season; do not infer from date of page. |
| Z | Gender | For men; For women; Target gender; Unisex | Explicit intended wearer or target gender; never infer from colour, fragrance or appearance. |
| AA | Material Composition | Composition; material breakdown | Exact stated constituent materials and percentages, separating exterior, lining and trim. |
| AC | Size Value | Net content; size; capacity | Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack. |
| AD | Dimension | Dimensions; size | All labeled physical dimensions with units and product/package scope; retain order as labeled. |
| AF | Linear Inches Value | Linear dimensions; total dimensions | Stated total linear size with unit; preserve the basis, including wheels/handles where specified. |
| AH | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |
| AI | Capacity | Capacity; volume; rated capacity | Stated product capacity with unit and basis; distinguish internal capacity, battery capacity and net contents according to category. |
| AJ | Line or Style Name | Collection; line; style name | Exact official product line/style name, not manufacturer reference or colour. |
| AK | Silhouette or Type | Style; bag type; silhouette | Stated physical bag shape/type; distinguish size and material. |
| AM | Width Value [AM] | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AO | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AQ | Height Value [AQ] | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AS | Width Value [AS] | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AU | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| AW | Height Value [AW] | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Capacity, Dimension, Linear Inches Value] Airline linear dimensions are not compartment capacity; distinguish packed/expanded and empty/loaded dimensions.
[Material Composition] Coated canvas, synthetic leather, genuine leather, exterior, lining and hardware describe different materials; do not assume leather from appearance.
[Capacity, Size Value, Width Value, Length Value, Lenght Value, Height Value, Dimension, Linear Inches Value, Weight Value] Named S/M/L size, litres, external dimensions, handle drop and packed weight are different. Preserve dimension order and whether wheels/handles are included.
[Line or Style Name, Style Name, Silhouette or Type, Color Code] Official style, form factor, variant and colour code are distinct; preserve named colourways.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Style Name: Official product style or collection name, excluding generic type and shade.
Color Code: Explicit manufacturer colour code, not a generic name or RGB guessed from image.
Season: Explicit collection season; do not infer from date of page.
Gender: Explicit intended wearer or target gender; never infer from colour, fragrance or appearance.
Material Composition: Exact stated constituent materials and percentages, separating exterior, lining and trim.
Size Value: Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack.
Dimension: All labeled physical dimensions with units and product/package scope; retain order as labeled.
Linear Inches Value: Stated total linear size with unit; preserve the basis, including wheels/handles where specified.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
Capacity: Stated product capacity with unit and basis; distinguish internal capacity, battery capacity and net contents according to category.
Line or Style Name: Exact official product line/style name, not manufacturer reference or colour.
Silhouette or Type: Stated physical bag shape/type; distinguish size and material.
Width Value [AM]: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value [AQ]: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Width Value [AS]: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Lenght Value: Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width.
Height Value [AW]: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Italy (1/1) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | 241649 775972 (1/1) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (1/1) |
| W | Style Name | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| X | Color Code | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Y | Season | Raw label(s) | Multiple DDF IDs |  (0/1) |
| Z | Gender | Raw label(s) | DDF ID (check allowed code sheet) | Unisex (1/1) |
| AA | Material Composition | Text or raw list | Text; preserve workbook guidance | Calfskin and Fabric (1/1) |
| AC | Size Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AD | Dimension | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AF | Linear Inches Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AH | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AI | Capacity | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AJ | Line or Style Name | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AK | Silhouette or Type | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AM | Width Value [AM] | Number + source unit/context | Numeric field; paired unit where defined | 10.6 (1/1) |
| AO | Length Value | Number + source unit/context | Numeric field; paired unit where defined | 17.7 (1/1) |
| AQ | Height Value [AQ] | Number + source unit/context | Numeric field; paired unit where defined | 9.4 (1/1) |
| AS | Width Value [AS] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AU | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AW | Height Value [AW] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Collection + Duffel/Travel Bag + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Airline linear dimensions are not compartment capacity; distinguish packed/expanded and empty/loaded dimensions.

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
| Context-aware instructions | 22 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
