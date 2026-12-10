# Wallets & Money Clips — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Wallets & Money Clips.xlsx`; Template version: 17.

Columns: **62**; AI-enabled: **14**; automatic: 7; rules: 8; excluded: 33; sample rows: 3. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 8050597457802 | Furla 1927 M Compact Wallet Ivy |
| 5 | 8050597161846 | Furla 1927 M Compact Wallet Nero |
| 6 | 8050597428949 | Furla 1927 M Compact Wallet Mediterraneo |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.furla.com/int/en/eshop/furla-flow-WB00996BX20451020O6000.html) | Manufacturer product page | Top-handle bag variant and article number, closure and material are separate. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Card slots, note compartments and closure are distinct; lining material may differ from exterior.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Closure Type | Closure type; fastening | Stated functional closure mechanism, not hardware decoration. |
| X | Highlights | Product highlights; features | Concise verified distinguishing features; not claims imported from related products. |
| Y | Gender | For men; For women; Target gender; Unisex | Explicit intended wearer or target gender; never infer from colour, fragrance or appearance. |
| Z | Colour | Colour; colorway | Actual product colour for selected SKU; preserve official colour name. |
| AA | Exterior Material | Outer material; exterior composition | Actual exterior material, not lining or hardware finish. |
| AB | Interior Material | Lining; interior composition | Actual interior/lining material, not exterior. |
| AD | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AF | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| AH | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AJ | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Closure Type, Exterior Material, Interior Material] Card slots, note compartments and closure are distinct; lining material may differ from exterior.
[Exterior Material, Interior Material] Coated canvas, synthetic leather, genuine leather, exterior, lining and hardware describe different materials; do not assume leather from appearance.
[Closure Type] Decorative buckle, zipper and magnetic fastening are not automatically locks. TSA lock must be stated.
[Width Value, Lenght Value, Height Value, Weight Value] Named S/M/L size, litres, external dimensions, handle drop and packed weight are different. Preserve dimension order and whether wheels/handles are included.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Closure Type: Stated functional closure mechanism, not hardware decoration.
Highlights: Concise verified distinguishing features; not claims imported from related products.
Gender: Explicit intended wearer or target gender; never infer from colour, fragrance or appearance.
Colour: Actual product colour for selected SKU; preserve official colour name.
Exterior Material: Actual exterior material, not lining or hardware finish.
Interior Material: Actual interior/lining material, not exterior.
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
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | WP00225ARE0002813S1007; WP00225ARE000O60001007; WP00225ARE0002676S1007 (3/3) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (3/3) |
| W | Closure Type | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| X | Highlights | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Y | Gender | Raw label(s) | DDF ID (check allowed code sheet) | Women (3/3) |
| Z | Colour | Text or raw list | Text; preserve workbook guidance | Ivy; Nero; Mediterraneo (3/3) |
| AA | Exterior Material | Text or raw list | Text; preserve workbook guidance | Textured Leather (3/3) |
| AB | Interior Material | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AD | Width Value | Number + source unit/context | Numeric field; paired unit where defined | 13 (3/3) |
| AF | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined | 2.5 (3/3) |
| AH | Height Value | Number + source unit/context | Numeric field; paired unit where defined | 9.5 (3/3) |
| AJ | Weight Value | Number + source unit/context | Numeric field; paired unit where defined | 170 (3/3) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Collection + Size + Wallet/Money Clip Type + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Card slots, note compartments and closure are distinct; lining material may differ from exterior.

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
| Context-aware instructions | 14 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
