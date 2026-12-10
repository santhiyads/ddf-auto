# Hair Clippers & Trimmers — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Hair Clippers & Trimmers.xlsx`; Template version: 13.

Columns: **72**; AI-enabled: **22**; automatic: 7; rules: 10; excluded: 33; sample rows: 3. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 8006540913864 | Braun Series 9 Pro+ Wet & Dry Shaver With 6-In-1 Smartcare Center And Power Case 9577CC Silver |
| 5 | 4099702005815 | Geske 4 In 1 Precision Trimmer GK000083GY01 Charcoal Gray |
| 6 | 4099702005839 | Geske 4 In 1 Precision Trimmer GK000083PK01 Pink |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.philips.co.uk/p-p/HX3826_33/cordless-power-flosser-3000-oral-irrigator) | Manufacturer product page | Oral irrigator is not a toothbrush; keep model, claims and test conditions separate. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Clipper/trimmer length settings differ from blade size; a shaver bundled with trimmer is not automatically a hair clipper.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| T | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Shaving System | Shaving system; cutting system | Stated shaving/cutting head technology, not accessory count or battery type. |
| X | Contour-following | Contour following; flexible head | Explicit head movement or contour-adapting capability; do not infer from appearance. |
| Y | Finishing | Finish; cutting finish | Stated finishing/cutting feature as applicable; do not confuse surface color with cutting technology. |
| Z | Color | Colour; colorway; shade | Actual product colour or official shade for the selected variant; distinguish material and finish. |
| AA | Handle | Handle; grip; telescopic handle | Stated handle type and construction; do not infer detachable or telescopic functionality. |
| AB | Automatic Voltage | Auto voltage; universal voltage | Explicit automatic voltage support or stated input range; do not infer adapter compatibility. |
| AC | Battery Type | Battery chemistry; cell type | Stated battery chemistry/technology, not charger type or battery capacity. |
| AD | Max Power Consumption | Max power; rated consumption | Stated maximum input consumption and unit; not motor output or adapter capability. |
| AE | Stand-by Power | Standby power | Stated standby consumption with unit and mode; not operating power. |
| AF | Display | Display specifications; indicators | Stated display technology or presence, as applicable; distinguish device display from indicator lights. |
| AG | Charging | Charging method; charge system | Stated charging technology and included charging hardware, distinguishing capability from bundle contents. |
| AH | Cleaning | Cleaning; cleaning system | Stated cleaning method and restrictions; washable head does not prove whole-device immersion. |
| AJ | Shaving Time Value | Runtime; shaving time | Stated operating/shaving duration with unit and mode; not recharge time. |
| AL | Charging Time Value | Charging time | Stated charging duration and unit with conditions; distinguish full vs quick charge. |
| AN | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AP | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| AR | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AT | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Shaving System, Charging, Cleaning] Clipper/trimmer length settings differ from blade size; a shaver bundled with trimmer is not automatically a hair clipper.
[Shaving System, Contour-following, Finishing] Foil, rotary, trimming and epilation are different mechanisms; head movement and accessory type must be explicit.
[Charging Time Value, Shaving Time Value, Battery Type, Charging] Charging duration, quick-charge time and cordless runtime are separate. Preserve mode and conditions.
[Cleaning] Washable head, wet/dry use and fully waterproof device are not equivalent; retain stated component limits.
[Automatic Voltage, Max Power Consumption, Stand-by Power] Input voltage/frequency, motor rating and standby power differ; do not infer from charger compatibility.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Shaving System: Stated shaving/cutting head technology, not accessory count or battery type.
Contour-following: Explicit head movement or contour-adapting capability; do not infer from appearance.
Finishing: Stated finishing/cutting feature as applicable; do not confuse surface color with cutting technology.
Color: Actual product colour or official shade for the selected variant; distinguish material and finish.
Handle: Stated handle type and construction; do not infer detachable or telescopic functionality.
Automatic Voltage: Explicit automatic voltage support or stated input range; do not infer adapter compatibility.
Battery Type: Stated battery chemistry/technology, not charger type or battery capacity.
Max Power Consumption: Stated maximum input consumption and unit; not motor output or adapter capability.
Stand-by Power: Stated standby consumption with unit and mode; not operating power.
Display: Stated display technology or presence, as applicable; distinguish device display from indicator lights.
Charging: Stated charging technology and included charging hardware, distinguishing capability from bundle contents.
Cleaning: Stated cleaning method and restrictions; washable head does not prove whole-device immersion.
Shaving Time Value: Stated operating/shaving duration with unit and mode; not recharge time.
Charging Time Value: Stated charging duration and unit with conditions; distinguish full vs quick charge.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Lenght Value: Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Germany (3/3) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | 9577CC; GK000083GY01; GK000083PK01 (3/3) |
| T | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (3/3) |
| W | Shaving System | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| X | Contour-following | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Y | Finishing | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Z | Color | Text or raw list | Text; preserve workbook guidance | Silver; Charcoal Gray; Pink (3/3) |
| AA | Handle | Text or raw list | Text; preserve workbook guidance | Ergonomic Easy Grip; Non-Slip Handle (3/3) |
| AB | Automatic Voltage | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AC | Battery Type | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AD | Max Power Consumption | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AE | Stand-by Power | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AF | Display | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AG | Charging | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AH | Cleaning | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AJ | Shaving Time Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AL | Charging Time Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AN | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AP | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AR | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AT | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Shaver/Clipper/Trimmer + Kit + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Clipper/trimmer length settings differ from blade size; a shaver bundled with trimmer is not automatically a hair clipper.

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
| Context-aware instructions | 22 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
