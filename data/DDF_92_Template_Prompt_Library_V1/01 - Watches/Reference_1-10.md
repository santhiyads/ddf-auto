# Watches — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Watches.xlsx`; Template version: 41.

Columns: **87**; AI-enabled: **36**; automatic: 7; rules: 10; excluded: 34; sample rows: 3. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 7612356225858 | Longines Mens Automatic Spirit Flyback Blue Dial 42mm Steel L38214936 Grey |
| 5 | 7612356226671 | Longines Ladies Quartz Mini Dolcevita White Dial 29mm Leather Strap L52004752 Black |
| 6 | 7612356229054 | Longines Mens Automatic Conquest Marco Odermatt 42mm L38354912 Blue |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.longines.com/en-nl/universe/blog/how-to-choose-a-watch-according-to-your-wrist-size) | Manufacturer guide | Case diameter is discussed separately from wrist fit; do not use wrist dimensions as case size. |
| [2](https://www.longines.com/en-in/p/watch-longines-spirit-flyback-l3-821-4-93-6) | Manufacturer exact model page | The sample's dotted reference, 42 mm diameter, sunray blue dial, stainless steel/ceramic bezel, self-winding movement and chronograph are distinguished. |

Category-specific interpretation: Watch case dimensions and strap fit remain separate; Top Ring interpreted as bezel provisionally. Preserve all labeled dimensions for later mapping.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| U | Gender | For men; For women; Target gender; Unisex | Explicit intended wearer or target gender; never infer from colour, fragrance or appearance. |
| V | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| W | Movement | Movement type; mechanism | Stated timekeeping mechanism and power technology; exclude calibre identifiers and complications. |
| X | Watch Case | Case shape; shape | Stated shape of external watch case, not dial layout. |
| Y | Case Color | Case colour; case tone | Stated watch case colour only; exclude dial, strap and bezel unless explicitly described as part of case colour. |
| Z | Case Material | Case material; housing material | Underlying case construction material; distinguish plating, finish and bezel composition. |
| AB | Case Thickness Value | Thickness; case height | Front-to-back case thickness with unit; not case diameter or lug width. |
| AD | Case Size Value | Case diameter; case dimensions | Manufacturer-stated case size or labeled dimensions; preserve multiple dimensions and units. |
| AE | Case Finish | Case finish; treatment | Stated surface treatment of case; not colour or material alone. |
| AF | Top Ring Material | Bezel material; top ring | Stated bezel/top-ring construction material; do not copy case material by default. |
| AG | Top Ring Color | Bezel colour; top ring colour | Stated bezel/top-ring colour; independent of dial and case. |
| AH | Dial Color | Dial colour; face colour | Actual dial colour, excluding markers, hands and subdials unless explicitly described as dial colour. |
| AI | Dial Finish | Dial finish; texture; pattern | Stated dial surface treatment, texture or decorative pattern; not colour alone. |
| AJ | Lifestyle | Lifestyle; intended use | Explicit intended usage or style classification, not inferred from visual appearance. |
| AK | Family / Platform | Collection; series; family | Manufacturer-defined series or product collection, not model number or brand. |
| AM | Lug Width Value | Lug width; distance between lugs | Strap attachment width with unit; not lug-to-lug case length. |
| AN | Buckle Type | Buckle; fastening | Stated buckle design and mechanism; distinguish buckle from strap type. |
| AO | Strap Color | Strap colour; band colour | Colour of strap or bracelet, independent of case and dial. |
| AQ | Strap Size Value | Band size; strap width; strap length | Stated strap measurements with labeled dimensions and original units; do not substitute case size. |
| AR | Strap Material | Strap material; bracelet material | Actual strap or bracelet construction material, not case material or coating alone. |
| AS | Strap Finish | Band finish; bracelet surface | Stated strap/bracelet surface treatment or texture, not colour or material alone. |
| AT | Strap Type | Band type; bracelet style | Stated band construction or styling, excluding material and closure mechanism alone. |
| AU | Clasp Type | Clasp; closing mechanism | Stated closure mechanism and fastening characteristics. |
| AV | Model Year | Release year; model year | Explicit model release year; not page publication, copyright or review year. |
| AY | Shock Resistance | Shock resistant; shockproof | Explicit resistance to mechanical shocks; robust/durable alone is insufficient. |
| AZ | Water Resistant | Water resistant; water-resistance rating | Yes when explicit water resistance or rating is given; No only when explicitly absent; otherwise null. |
| BB | Water Resistance Value | Water resistance; pressure rating | Original resistance rating and unit; not a guaranteed safe diving depth. |
| BC | Water Proof | Waterproof | Explicitly supported waterproof claim; resistance rating alone does not establish waterproofing. |
| BD | Alarm | Alarm function | Explicit alarm capability; timer or stopwatch alone is insufficient. |
| BE | Date Display | Date window; day-date; calendar | Stated calendar and date display functionality; do not infer No from silence. |
| BF | Other Complications | Complications; watch functions | Additional stated functions beyond basic time; do not duplicate named functions where separate fields exist. |
| BG | Dial Function | Display; analog/digital; chronograph | Stated display method and dial functions; preserve coexisting functions for later mapping. |
| BH | Time Zone | GMT; dual time; world time | Stated additional time-zone capability; ordinary 24-hour subdial does not establish it. |
| BI | Other Feature | Other functions; features | Additional supported product characteristics not covered by the requested fields. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Case Size Value, Strap Size Value, Top Ring Material] Watch case dimensions and strap fit remain separate; Top Ring interpreted as bezel provisionally. Preserve all labeled dimensions for later mapping.
[Case Material, Strap Material, Top Ring Material] Gold-tone, rose-gold-tone, silver-tone, IP, PVD and DLC describe colour/coating, not base material. A karat may describe plating; solid gold requires explicit construction evidence.
[Case Color, Strap Color, Top Ring Color] Two-tone means two colours; preserve both raw colours for local mapping.
[Dial Finish, Case Finish, Strap Finish, Dial Color] Sunray, brushed, matte, polished and guilloché describe finishes; mother-of-pearl can be a dial material or appearance. Keep colour separate.
[Model Number] Dotted and undotted maker references may represent the same model; retain the source spelling. Calibre, retailer SKU and barcode are not model number.
[Movement] Self-winding means automatic; hand-wound mechanical means manual winding. Solar and kinetic are power technologies; retain combined mechanism when stated. Chronograph is not a movement type.
[Case Size Value, Case Thickness Value, Lug Width Value, Strap Size Value] Diameter, thickness, lug-to-lug distance, strap width and strap length are independent. Rectangular cases may have two dimensions. Do not identify dimensions using typical ranges or numeric magnitude.
[Water Resistance Value, Water Resistant, Water Proof] Preserve original rating. Watch-label 5 bar/5 ATM/50 m are conventionally related but not exact universal physical conversions or safe-use depth. Resistance alone is not waterproof.
[Shock Resistance] Durable, robust and scratch-resistant are not explicit shock-resistance evidence.
[Dial Function, Other Complications] A chronograph measures elapsed time. Multifunction day/date/24-hour subdials and pushers alone do not prove chronograph. Analog/digital may coexist with complications.
[Time Zone] GMT, dual time and world time concern extra zones; a 24-hour subdial alone does not establish it.
[Strap Type, Strap Material, Clasp Type, Buckle Type] Mesh/Milanese is construction, not a material. Deployant/deployment is folding closure; butterfly folds both ways; ardillon means pin/tang buckle.
[Gender, Lifestyle, Model Year] Use explicit intended wearer/use/release year; do not infer from colour, design or copyright year.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Gender: Explicit intended wearer or target gender; never infer from colour, fragrance or appearance.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Movement: Stated timekeeping mechanism and power technology; exclude calibre identifiers and complications.
Watch Case: Stated shape of external watch case, not dial layout.
Case Color: Stated watch case colour only; exclude dial, strap and bezel unless explicitly described as part of case colour.
Case Material: Underlying case construction material; distinguish plating, finish and bezel composition.
Case Thickness Value: Front-to-back case thickness with unit; not case diameter or lug width.
Case Size Value: Manufacturer-stated case size or labeled dimensions; preserve multiple dimensions and units.
Case Finish: Stated surface treatment of case; not colour or material alone.
Top Ring Material: Stated bezel/top-ring construction material; do not copy case material by default.
Top Ring Color: Stated bezel/top-ring colour; independent of dial and case.
Dial Color: Actual dial colour, excluding markers, hands and subdials unless explicitly described as dial colour.
Dial Finish: Stated dial surface treatment, texture or decorative pattern; not colour alone.
Lifestyle: Explicit intended usage or style classification, not inferred from visual appearance.
Family / Platform: Manufacturer-defined series or product collection, not model number or brand.
Lug Width Value: Strap attachment width with unit; not lug-to-lug case length.
Buckle Type: Stated buckle design and mechanism; distinguish buckle from strap type.
Strap Color: Colour of strap or bracelet, independent of case and dial.
Strap Size Value: Stated strap measurements with labeled dimensions and original units; do not substitute case size.
Strap Material: Actual strap or bracelet construction material, not case material or coating alone.
Strap Finish: Stated strap/bracelet surface treatment or texture, not colour or material alone.
Strap Type: Stated band construction or styling, excluding material and closure mechanism alone.
Clasp Type: Stated closure mechanism and fastening characteristics.
Model Year: Explicit model release year; not page publication, copyright or review year.
Shock Resistance: Explicit resistance to mechanical shocks; robust/durable alone is insufficient.
Water Resistant: Yes when explicit water resistance or rating is given; No only when explicitly absent; otherwise null.
Water Resistance Value: Original resistance rating and unit; not a guaranteed safe diving depth.
Water Proof: Explicitly supported waterproof claim; resistance rating alone does not establish waterproofing.
Alarm: Explicit alarm capability; timer or stopwatch alone is insufficient.
Date Display: Stated calendar and date display functionality; do not infer No from silence.
Other Complications: Additional stated functions beyond basic time; do not duplicate named functions where separate fields exist.
Dial Function: Stated display method and dial functions; preserve coexisting functions for later mapping.
Time Zone: Stated additional time-zone capability; ordinary 24-hour subdial does not establish it.
Other Feature: Additional supported product characteristics not covered by the requested fields.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Switzerland (3/3) |
| P | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (3/3) |
| U | Gender | Raw label(s) | DDF ID (check allowed code sheet) | Men's; Women's (3/3) |
| V | Model Number | Text or raw list | Text; preserve workbook guidance | L38214936; L52004752; L38354912 (3/3) |
| W | Movement | Text or raw list | Text; preserve workbook guidance | Automatic; Quartz (3/3) |
| X | Watch Case | Raw label(s) | DDF ID (check allowed code sheet) | Round; Rectangle (3/3) |
| Y | Case Color | Text or raw list | Text; preserve workbook guidance | Grey/Blue; Grey (3/3) |
| Z | Case Material | Raw label(s) | DDF ID (check allowed code sheet) | Stainless Steel (3/3) |
| AB | Case Thickness Value | Number + source unit/context | Numeric field; paired unit where defined | 17; 6.75; 14.3 (3/3) |
| AD | Case Size Value | Number + source unit/context | Numeric field; paired unit where defined | 42; 29 (3/3) |
| AE | Case Finish | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AF | Top Ring Material | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AG | Top Ring Color | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AH | Dial Color | Text or raw list | Text; preserve workbook guidance | Blue; White (3/3) |
| AI | Dial Finish | Text or raw list | Text; preserve workbook guidance | Sunray Dial (3/3) |
| AJ | Lifestyle | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| AK | Family / Platform | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AM | Lug Width Value | Number + source unit/context | Numeric field; paired unit where defined | 22; 16 (3/3) |
| AN | Buckle Type | Raw label(s) | DDF ID (check allowed code sheet) | Deployment Buckle; Ardillon Buckle (3/3) |
| AO | Strap Color | Text or raw list | Text; preserve workbook guidance | Grey; Black; Blue (3/3) |
| AQ | Strap Size Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AR | Strap Material | Text or raw list | Text; preserve workbook guidance | Stainless Steel; Leather; Synthetic Strap (3/3) |
| AS | Strap Finish | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AT | Strap Type | Raw label(s) | DDF ID (check allowed code sheet) | Link; Aviator; Contrast Stitching (3/3) |
| AU | Clasp Type | Raw label(s) | DDF ID (check allowed code sheet) | Deployment Clasp with Safety; Deployment Clasp; Push Button Deployment Clasp (3/3) |
| AV | Model Year | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AY | Shock Resistance | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| AZ | Water Resistant | Raw label(s) | DDF ID (check allowed code sheet) | Yes (3/3) |
| BB | Water Resistance Value | Number + source unit/context | Numeric field; paired unit where defined | 100; 30 (3/3) |
| BC | Water Proof | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| BD | Alarm | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| BE | Date Display | Raw label(s) | DDF ID (check allowed code sheet) | None (3/3) |
| BF | Other Complications | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| BG | Dial Function | Raw label(s) | DDF ID (check allowed code sheet) | Chronograph; Analog (3/3) |
| BH | Time Zone | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| BI | Other Feature | Text or raw list | Text; preserve workbook guidance |  (0/3) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Gender + Movement + Collection + Dial Colour + Case Size + Material/Strap + Model + Final Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Watch case dimensions and strap fit remain separate; Top Ring interpreted as bezel provisionally. Preserve all labeled dimensions for later mapping.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.longines.com/en-nl/universe/blog/how-to-choose-a-watch-according-to-your-wrist-size — Manufacturer guide; Case diameter is discussed separately from wrist fit; do not use wrist dimensions as case size.
- https://www.longines.com/en-in/p/watch-longines-spirit-flyback-l3-821-4-93-6 — Manufacturer exact model page; The sample's dotted reference, 42 mm diameter, sunray blue dial, stainless steel/ceramic bezel, self-winding movement and chronograph are distinguished.

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 36 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
