# Toothbrushes — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Toothbrushes.xlsx`; Template version: 15.

Columns: **72**; AI-enabled: **24**; automatic: 7; rules: 8; excluded: 33; sample rows: 2. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 4210201446231 | Oral B Revolution Battery Toothbrush Precision Clean DB400.010 White |
| 5 | 4210201193654 | Oral B Kids Battery Toothbrush Star Wars Soft Effective Gentle Cleaning DB3010 Red |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.philips.co.uk/p-p/HX3826_33/cordless-power-flosser-3000-oral-irrigator) | Manufacturer product page | Oral irrigator is not a toothbrush; keep model, claims and test conditions separate. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Oscillations, pulsations and brush strokes use different units. Sensor presence differs from feedback and head recognition.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Speed | Speed; strokes per minute | Stated speed and unit, distinguishing rotations, strokes, vibrations and modes. |
| X | Performance | Performance claims | Explicit supported performance results with conditions, not unsubstantiated superiority. |
| Y | Health Benefits | Health benefits | Supported manufacturer-reported benefit with conditions; not a diagnosis or treatment promise. |
| Z | Whitening Benefits | Whitening claims | Explicit supported cosmetic whitening claim with test context; no medical or guaranteed claim. |
| AA | Pressure Feedback | Pressure feedback; alert | Stated feedback mechanism for applied pressure; sensor presence alone does not establish feedback type. |
| AB | Touch Up | Touch-up mode | Explicit touch-up function/mode, not inferred from compact design. |
| AC | Timer | Timer | Explicit timer support and duration/behavior; don't infer from app or auto shut-off. |
| AD | Handle Compatibility | Compatible handles | Named compatible handle models or series; not included handles. |
| AE | Brush Lead Recognition | Brush head recognition | Explicit recognition of brush heads; do not infer from brush head fit. Original template label appears to be misspelled; review. |
| AF | Replacement Reminder | Replacement reminder | Explicit replacement reminder/indicator and conditions. |
| AG | Handle | Handle; grip; telescopic handle | Stated handle type and construction; do not infer detachable or telescopic functionality. |
| AH | Display | Display specifications; indicators | Stated display technology or presence, as applicable; distinguish device display from indicator lights. |
| AI | Pressure Sensor | Pressure sensor | Explicit pressure detection feature; do not infer from pressure mode. |
| AJ | Location Sensor | Location detection | Explicit location/position-sensing capability. |
| AK | Scrubbing Sensor | Scrubbing detection | Explicit scrubbing-motion detection or feedback. |
| AL | 3D Mouth Map | Mouth mapping; 3D tracking | Explicit 3D oral coverage tracking capability, not generic app support. |
| AN | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AP | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AR | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AT | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Speed, Pressure Feedback, Pressure Sensor, Brush Lead Recognition] Oscillations, pulsations and brush strokes use different units. Sensor presence differs from feedback and head recognition.
[Handle Compatibility] Replacement head compatibility differs from included parts or entire handle.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Speed: Stated speed and unit, distinguishing rotations, strokes, vibrations and modes.
Performance: Explicit supported performance results with conditions, not unsubstantiated superiority.
Health Benefits: Supported manufacturer-reported benefit with conditions; not a diagnosis or treatment promise.
Whitening Benefits: Explicit supported cosmetic whitening claim with test context; no medical or guaranteed claim.
Pressure Feedback: Stated feedback mechanism for applied pressure; sensor presence alone does not establish feedback type.
Touch Up: Explicit touch-up function/mode, not inferred from compact design.
Timer: Explicit timer support and duration/behavior; don't infer from app or auto shut-off.
Handle Compatibility: Named compatible handle models or series; not included handles.
Brush Lead Recognition: Explicit recognition of brush heads; do not infer from brush head fit. Original template label appears to be misspelled; review.
Replacement Reminder: Explicit replacement reminder/indicator and conditions.
Handle: Stated handle type and construction; do not infer detachable or telescopic functionality.
Display: Stated display technology or presence, as applicable; distinguish device display from indicator lights.
Pressure Sensor: Explicit pressure detection feature; do not infer from pressure mode.
Location Sensor: Explicit location/position-sensing capability.
Scrubbing Sensor: Explicit scrubbing-motion detection or feedback.
3D Mouth Map: Explicit 3D oral coverage tracking capability, not generic app support.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | United States of America (2/2) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | DB400.010; DB3010 (2/2) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (2/2) |
| W | Speed | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| X | Performance | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| Y | Health Benefits | Text or raw list | Text; preserve workbook guidance | Deep Clean: Gives you an invigorating deep clean (2/2) |
| Z | Whitening Benefits | Text or raw list | Text; preserve workbook guidance | Whitens teeth in 1 day (2/2) |
| AA | Pressure Feedback | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AB | Touch Up | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AC | Timer | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AD | Handle Compatibility | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AE | Brush Lead Recognition | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AF | Replacement Reminder | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AG | Handle | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AH | Display | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AI | Pressure Sensor | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AJ | Location Sensor | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AK | Scrubbing Sensor | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AL | 3D Mouth Map | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AN | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |
| AP | Length Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |
| AR | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |
| AT | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Toothbrush Type + Key Feature/Head + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Oscillations, pulsations and brush strokes use different units. Sensor presence differs from feedback and head recognition.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.philips.co.uk/p-p/HX3826_33/cordless-power-flosser-3000-oral-irrigator — Manufacturer product page; Oral irrigator is not a toothbrush; keep model, claims and test conditions separate. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Related-category web guidance only |
| Domain tips | Draft |
| Context-aware instructions | 24 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
