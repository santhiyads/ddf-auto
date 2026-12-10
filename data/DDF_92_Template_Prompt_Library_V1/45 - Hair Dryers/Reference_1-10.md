# Hair Dryers — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Hair Dryers.xlsx`; Template version: 14.

Columns: **66**; AI-enabled: **18**; automatic: 7; rules: 8; excluded: 33; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 3030050191707 | Braun Hair Dryer HTDC Motor 2200 Watts +3 Attachments BRHD435SDE Grey |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.philips.co.uk/p-p/HX3826_33/cordless-power-flosser-3000-oral-irrigator) | Manufacturer product page | Oral irrigator is not a toothbrush; keep model, claims and test conditions separate. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Motor wattage, heat settings and airflow/speed settings differ. Ceramic technology does not establish ionic feature.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Cool Shot Function | Cool shot; cold air | Explicit cool-shot/cold-air capability. |
| X | Ionic Function | Ionic technology | Explicit ionic functionality; ceramic coating alone is not ionic. |
| Y | Number of Speeds | Speed settings | Explicit number of speed settings; not heat levels. |
| Z | Number of Heating Levels | Heat settings | Explicit number of heat settings, not number of speed settings. |
| AA | Product Colour | Colour; appearance | Actual stated product colour, not packaging colour unless explicitly specified. |
| AB | Hangable | Hangable; technical specification | Extract explicit presence or absence of Hangable; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AC | Hanging Type | Hanging Type; relevant technical specification | Extract explicitly labelled Hanging Type for the exact product in the Design context; preserve original value, qualifiers and units; null if ambiguous. |
| AD | Overheat Protection | Overheat protection; thermal cut-off | Explicit safety protection, not inferred from appliance category. |
| AE | Replacement | Replacement head; blade compatibility | Stated replacement part compatibility and inclusion; not whole appliance replacement. |
| AF | Power | Power rating; wattage | Stated wattage with role (input/output) and conditions. |
| AH | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AJ | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AL | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AN | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Power, Number of Speeds, Number of Heating Levels, Ionic Function, Cool Shot Function] Motor wattage, heat settings and airflow/speed settings differ. Ceramic technology does not establish ionic feature.
[Power] Input voltage/frequency, motor rating and standby power differ; do not infer from charger compatibility.
[Replacement] Replacement head compatibility differs from included parts or entire handle.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Cool Shot Function: Explicit cool-shot/cold-air capability.
Ionic Function: Explicit ionic functionality; ceramic coating alone is not ionic.
Number of Speeds: Explicit number of speed settings; not heat levels.
Number of Heating Levels: Explicit number of heat settings, not number of speed settings.
Product Colour: Actual stated product colour, not packaging colour unless explicitly specified.
Hangable: Extract explicit presence or absence of Hangable; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Hanging Type: Extract explicitly labelled Hanging Type for the exact product in the Design context; preserve original value, qualifiers and units; null if ambiguous.
Overheat Protection: Explicit safety protection, not inferred from appliance category.
Replacement: Stated replacement part compatibility and inclusion; not whole appliance replacement.
Power: Stated wattage with role (input/output) and conditions.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Germany (1/1) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | BRHD435SDE (1/1) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (1/1) |
| W | Cool Shot Function | Raw label(s) | DDF ID (check allowed code sheet) | Yes (1/1) |
| X | Ionic Function | Raw label(s) | DDF ID (check allowed code sheet) | No (1/1) |
| Y | Number of Speeds | Text or raw list | Text; preserve workbook guidance | 3 (1/1) |
| Z | Number of Heating Levels | Text or raw list | Text; preserve workbook guidance | 3 (1/1) |
| AA | Product Colour | Text or raw list | Text; preserve workbook guidance | Grey (1/1) |
| AB | Hangable | Raw label(s) | DDF ID (check allowed code sheet) | No (1/1) |
| AC | Hanging Type | Text or raw list | Text; preserve workbook guidance | Wall (1/1) |
| AD | Overheat Protection | Raw label(s) | DDF ID (check allowed code sheet) | No (1/1) |
| AE | Replacement | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AF | Power | Text or raw list | Text; preserve workbook guidance | 2200W (1/1) |
| AH | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AJ | Length Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AL | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AN | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Hair Dryer + Wattage + Technology/Attachments + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Motor wattage, heat settings and airflow/speed settings differ. Ceramic technology does not establish ionic feature.

Fields requiring further interpretation or policy review:
| Field | Status |
| --- | --- |
| Hanging Type | generic fallback; review |

## 9. Research references
- https://www.philips.co.uk/p-p/HX3826_33/cordless-power-flosser-3000-oral-irrigator — Manufacturer product page; Oral irrigator is not a toothbrush; keep model, claims and test conditions separate. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Related-category web guidance only |
| Domain tips | Draft |
| Context-aware instructions | 18 fields drafted |
| Product title | Proposed |
| Generic / policy review fields | 1 |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
