# Handbags — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Handbags.xlsx`; Template version: 12.

Columns: **54**; AI-enabled: **10**; automatic: 7; rules: 4; excluded: 33; sample rows: 4. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 8050597086521 | Furla 1927 L Tote Handbag Nero |
| 5 | 8050597086484 | Furla 1927 L Tote Handbag Ballerina I |
| 6 | 8050597425511 | Furla 1927 L Tote 36 Soft Handbag Nero |
| 7 | 8050597451749 | Furla 1927 L Tote 36 Soft Handbag Mediterraneo |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.furla.com/int/en/eshop/furla-flow-WB00996BX20451020O6000.html) | Manufacturer product page | Top-handle bag variant and article number, closure and material are separate. |

Category-specific interpretation: Handle drop and shoulder strap length differ from bag dimensions; preserve official colour and size label.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Color | Colour; colorway; shade | Actual product colour or official shade for the selected variant; distinguish material and finish. |
| R | Material | Material; composition | Stated construction material; retain component and percentages; distinguish coating and finish. |
| S | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| T | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| Y | Width | Dimensions; width | Stated product width and original unit; identify component or package. |
| Z | Length | Dimensions; length | Stated product length and original unit; identify component or package. |
| AA | Height | Dimensions; height | Stated product height and original unit; identify component or package. |
| AB | Weight | Weight; net weight | Actual product weight and original unit; preserve component context. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Material] Handle drop and shoulder strap length differ from bag dimensions; preserve official colour and size label.
[Material] Coated canvas, synthetic leather, genuine leather, exterior, lining and hardware describe different materials; do not assume leather from appearance.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Color: Actual product colour or official shade for the selected variant; distinguish material and finish.
Material: Stated construction material; retain component and percentages; distinguish coating and finish.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Width: Stated product width and original unit; identify component or package.
Length: Stated product length and original unit; identify component or package.
Height: Stated product height and original unit; identify component or package.
Weight: Actual product weight and original unit; preserve component context.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Italy (4/4) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| Q | Color | Text or raw list | Text; preserve workbook guidance | Nero; Ballerina I; Mediterraneo (4/4) |
| R | Material | Text or raw list | Text; preserve workbook guidance | Textured Leather; Grained Calf Leather (4/4) |
| S | Model Number | Text or raw list | Text; preserve workbook guidance | WB00145ARE000O60001007; WB00145ARE000B4L001007; WB01099HSF000O60001007 (4/4) |
| T | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (4/4) |
| Y | Width | Text or raw list | Text; preserve workbook guidance | 36 cm (4/4) |
| Z | Length | Text or raw list | Text; preserve workbook guidance | 14 cm; 14.5 cm (4/4) |
| AA | Height | Text or raw list | Text; preserve workbook guidance | 26 cm; 28.5 cm (4/4) |
| AB | Weight | Text or raw list | Text; preserve workbook guidance | 890 g; 815 g (4/4) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Collection + Size + Handbag/Silhouette + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Handle drop and shoulder strap length differ from bag dimensions; preserve official colour and size label.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.furla.com/int/en/eshop/furla-flow-WB00996BX20451020O6000.html — Manufacturer product page; Top-handle bag variant and article number, closure and material are separate.

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 10 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
