# Scarves & Shawls — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Scarves & Shawls.xlsx`; Template version: 9.

Columns: **56**; AI-enabled: **12**; automatic: 7; rules: 4; excluded: 33; sample rows: 3. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 8050597426471 | Furla Giove Stola 70X200 Toni Artemisia |
| 5 | 8050597426464 | Furla Giove Stola 70X200 Toni Mediterraneo |
| 6 | 8050597426495 | Furla Giove Stola 70X200 Toni Marshmallow |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.furla.com/int/en/eshop/furla-flow-WB00996BX20451020O6000.html) | Manufacturer product page | Top-handle bag variant and article number, closure and material are separate. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Textile composition, weave and dimensions are distinct; official size label and pattern/colourway must be preserved.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Material | Material; composition | Stated construction material; retain component and percentages; distinguish coating and finish. |
| S | Color | Colour; colorway; shade | Actual product colour or official shade for the selected variant; distinguish material and finish. |
| T | Gift Type | Gift type; set | Explicit gifting/set classification, not inferred from box design. |
| U | Gender | For men; For women; Target gender; Unisex | Explicit intended wearer or target gender; never infer from colour, fragrance or appearance. |
| V | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| AA | Height | Dimensions; height | Stated product height and original unit; identify component or package. |
| AB | Weight | Weight; net weight | Actual product weight and original unit; preserve component context. |
| AC | Width | Dimensions; width | Stated product width and original unit; identify component or package. |
| AD | Length | Dimensions; length | Stated product length and original unit; identify component or package. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Material, Length, Width, Color] Textile composition, weave and dimensions are distinct; official size label and pattern/colourway must be preserved.
[Material] Coated canvas, synthetic leather, genuine leather, exterior, lining and hardware describe different materials; do not assume leather from appearance.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Material: Stated construction material; retain component and percentages; distinguish coating and finish.
Color: Actual product colour or official shade for the selected variant; distinguish material and finish.
Gift Type: Explicit gifting/set classification, not inferred from box design.
Gender: Explicit intended wearer or target gender; never infer from colour, fragrance or appearance.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Height: Stated product height and original unit; identify component or package.
Weight: Actual product weight and original unit; preserve component context.
Width: Stated product width and original unit; identify component or package.
Length: Stated product length and original unit; identify component or package.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Italy (3/3) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | WT00067S900001317S4401; WT00067S900002677S4401; WT00067S900001833S4401 (3/3) |
| R | Material | Text or raw list | Text; preserve workbook guidance | Lana Lurex (3/3) |
| S | Color | Text or raw list | Text; preserve workbook guidance | Toni Artemisia; Toni Mediterraneo; Toni Marshmallow (3/3) |
| T | Gift Type | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| U | Gender | Text or raw list | Text; preserve workbook guidance | Women (3/3) |
| V | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (3/3) |
| AA | Height | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AB | Weight | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AC | Width | Text or raw list | Text; preserve workbook guidance | 70 cm (3/3) |
| AD | Length | Text or raw list | Text; preserve workbook guidance | 120 cm (3/3) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Collection + Scarf/Shawl Type + Size + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Textile composition, weave and dimensions are distinct; official size label and pattern/colourway must be preserved.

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
| Context-aware instructions | 12 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
