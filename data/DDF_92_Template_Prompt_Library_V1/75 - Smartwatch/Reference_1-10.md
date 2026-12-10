# Smartwatch — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Smartwatch.xlsx`; Template version: 4.

Columns: **93**; AI-enabled: **42**; automatic: 7; rules: 10; excluded: 34; sample rows: 4. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 753759324667 | Garmin Lily 2 Classic Dark Bronze Case With Leather Band 010-02839-03 Mulberry |
| 5 | 753759324650 | Garmin Lily 2 Classic Cream Gold Case With Leather Band 010-02839-02 Tan |
| 6 | 753759324728 | Garmin Lily 2 Lilac Case With Silicone Band 010-02839-01 Lilac |
| 7 | 753759324711 | Garmin Lily 2 Cream Gold Case With Coconut Silicone Band 010-02839-00 White |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.longines.com/en-nl/universe/blog/how-to-choose-a-watch-according-to-your-wrist-size) | Manufacturer guide | Case diameter is discussed separately from wrist fit; do not use wrist dimensions as case size. |
| [2](https://www.longines.com/en-in/p/watch-longines-spirit-flyback-l3-821-4-93-6) | Manufacturer exact model page | The sample's dotted reference, 42 mm diameter, sunray blue dial, stainless steel/ceramic bezel, self-winding movement and chronograph are distinguished. |
| [3](https://support.apple.com/en-in/105099) | Manufacturer technical guide | USB-C connector roles and supported capabilities differ; compatibility needs exact model. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: A digital smartwatch does not automatically have quartz movement or mechanical dial; case size differs from screen diagonal. Sensors are not guaranteed medical measurements.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number [Q] | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Shock Resistance | Shock resistant; shockproof | Explicit resistance to mechanical shocks; robust/durable alone is insufficient. |
| X | Water Resistant | Water resistant; water-resistance rating | Yes when explicit water resistance or rating is given; No only when explicitly absent; otherwise null. |
| Z | Water Resistance Value | Water resistance; pressure rating | Original resistance rating and unit; not a guaranteed safe diving depth. |
| AA | Water Proof | Waterproof | Explicitly supported waterproof claim; resistance rating alone does not establish waterproofing. |
| AB | Alarm | Alarm function | Explicit alarm capability; timer or stopwatch alone is insufficient. |
| AC | Date Display | Date window; day-date; calendar | Stated calendar and date display functionality; do not infer No from silence. |
| AD | Other Complications | Complications; watch functions | Additional stated functions beyond basic time; do not duplicate named functions where separate fields exist. |
| AE | Dial Function | Display; analog/digital; chronograph | Stated display method and dial functions; preserve coexisting functions for later mapping. |
| AF | Time Zone | GMT; dual time; world time | Stated additional time-zone capability; ordinary 24-hour subdial does not establish it. |
| AG | Other Feature | Other functions; features | Additional supported product characteristics not covered by the requested fields. |
| AH | Gender | For men; For women; Target gender; Unisex | Explicit intended wearer or target gender; never infer from colour, fragrance or appearance. |
| AI | Model Number [AI] | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| AJ | Movement | Movement type; mechanism | Stated timekeeping mechanism and power technology; exclude calibre identifiers and complications. |
| AK | Watch Case | Case shape; shape | Stated shape of external watch case, not dial layout. |
| AL | Case Color | Case colour; case tone | Stated watch case colour only; exclude dial, strap and bezel unless explicitly described as part of case colour. |
| AM | Case Material | Case material; housing material | Underlying case construction material; distinguish plating, finish and bezel composition. |
| AO | Case Thickness Value | Thickness; case height | Front-to-back case thickness with unit; not case diameter or lug width. |
| AQ | Case Size Value | Case diameter; case dimensions | Manufacturer-stated case size or labeled dimensions; preserve multiple dimensions and units. |
| AR | Case Finish | Case finish; treatment | Stated surface treatment of case; not colour or material alone. |
| AS | Top Ring Material | Bezel material; top ring | Stated bezel/top-ring construction material; do not copy case material by default. |
| AT | Top Ring Color | Bezel colour; top ring colour | Stated bezel/top-ring colour; independent of dial and case. |
| AU | Dial Color | Dial colour; face colour | Actual dial colour, excluding markers, hands and subdials unless explicitly described as dial colour. |
| AV | Dial Finish | Dial finish; texture; pattern | Stated dial surface treatment, texture or decorative pattern; not colour alone. |
| AW | Lifestyle | Lifestyle; intended use | Explicit intended usage or style classification, not inferred from visual appearance. |
| AX | Family / Platform | Collection; series; family | Manufacturer-defined series or product collection, not model number or brand. |
| AZ | Lug Width Value | Lug width; distance between lugs | Strap attachment width with unit; not lug-to-lug case length. |
| BA | Buckle Type | Buckle; fastening | Stated buckle design and mechanism; distinguish buckle from strap type. |
| BB | Strap Color | Strap colour; band colour | Colour of strap or bracelet, independent of case and dial. |
| BD | Strap Size Value | Band size; strap width; strap length | Stated strap measurements with labeled dimensions and original units; do not substitute case size. |
| BE | Strap Material | Strap material; bracelet material | Actual strap or bracelet construction material, not case material or coating alone. |
| BF | Strap Finish | Band finish; bracelet surface | Stated strap/bracelet surface treatment or texture, not colour or material alone. |
| BG | Strap Type | Band type; bracelet style | Stated band construction or styling, excluding material and closure mechanism alone. |
| BH | Clasp Type | Clasp; closing mechanism | Stated closure mechanism and fastening characteristics. |
| BI | Model Year | Release year; model year | Explicit model release year; not page publication, copyright or review year. |
| BL | Height | Dimensions; height | Stated product height and original unit; identify component or package. |
| BM | Weight | Weight; net weight | Actual product weight and original unit; preserve component context. |
| BN | Length | Dimensions; length | Stated product length and original unit; identify component or package. |
| BO | Width | Dimensions; width | Stated product width and original unit; identify component or package. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Movement, Dial Function, Case Size Value, Other Feature] A digital smartwatch does not automatically have quartz movement or mechanical dial; case size differs from screen diagonal. Sensors are not guaranteed medical measurements.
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
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number [Q]: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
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
Gender: Explicit intended wearer or target gender; never infer from colour, fragrance or appearance.
Model Number [AI]: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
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
Height: Stated product height and original unit; identify component or package.
Weight: Actual product weight and original unit; preserve component context.
Length: Stated product length and original unit; identify component or package.
Width: Stated product width and original unit; identify component or package.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | United States of America (4/4) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| Q | Model Number [Q] | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (4/4) |
| W | Shock Resistance | Raw label(s) | DDF ID (check allowed code sheet) |  (0/4) |
| X | Water Resistant | Raw label(s) | DDF ID (check allowed code sheet) | Yes (4/4) |
| Z | Water Resistance Value | Number + source unit/context | Numeric field; paired unit where defined | 5 (4/4) |
| AA | Water Proof | Raw label(s) | DDF ID (check allowed code sheet) |  (0/4) |
| AB | Alarm | Raw label(s) | DDF ID (check allowed code sheet) |  (0/4) |
| AC | Date Display | Raw label(s) | DDF ID (check allowed code sheet) |  (0/4) |
| AD | Other Complications | Raw label(s) | DDF ID (check allowed code sheet) |  (0/4) |
| AE | Dial Function | Raw label(s) | DDF ID (check allowed code sheet) | Digital (4/4) |
| AF | Time Zone | Raw label(s) | DDF ID (check allowed code sheet) |  (0/4) |
| AG | Other Feature | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| AH | Gender | Raw label(s) | DDF ID (check allowed code sheet) | Women's (4/4) |
| AI | Model Number [AI] | Text or raw list | Text; preserve workbook guidance | 010-02839-03; 010-02839-02; 010-02839-01 (4/4) |
| AJ | Movement | Text or raw list | Text; preserve workbook guidance | Digital (4/4) |
| AK | Watch Case | Raw label(s) | DDF ID (check allowed code sheet) | Round (4/4) |
| AL | Case Color | Text or raw list | Text; preserve workbook guidance | Dark Bronze; Cream Gold; Metallic Lilac (4/4) |
| AM | Case Material | Raw label(s) | DDF ID (check allowed code sheet) | Steel (4/4) |
| AO | Case Thickness Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/4) |
| AQ | Case Size Value | Number + source unit/context | Numeric field; paired unit where defined | 34 (4/4) |
| AR | Case Finish | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| AS | Top Ring Material | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| AT | Top Ring Color | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| AU | Dial Color | Text or raw list | Text; preserve workbook guidance | Brown; Beige; Lilac (4/4) |
| AV | Dial Finish | Text or raw list | Text; preserve workbook guidance | Lily Dark Bronze Dial; Lily Cream Gold Dial; Metallic Lilac Dial (4/4) |
| AW | Lifestyle | Raw label(s) | DDF ID (check allowed code sheet) |  (0/4) |
| AX | Family / Platform | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| AZ | Lug Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/4) |
| BA | Buckle Type | Raw label(s) | DDF ID (check allowed code sheet) |  (0/4) |
| BB | Strap Color | Text or raw list | Text; preserve workbook guidance | Mulberry; Tan; Lilac (4/4) |
| BD | Strap Size Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/4) |
| BE | Strap Material | Text or raw list | Text; preserve workbook guidance | Leather; Silicone (4/4) |
| BF | Strap Finish | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| BG | Strap Type | Raw label(s) | DDF ID (check allowed code sheet) |  (0/4) |
| BH | Clasp Type | Raw label(s) | DDF ID (check allowed code sheet) |  (0/4) |
| BI | Model Year | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| BL | Height | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| BM | Weight | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| BN | Length | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| BO | Width | Text or raw list | Text; preserve workbook guidance |  (0/4) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Case Size/Material + Band/Connectivity + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- A digital smartwatch does not automatically have quartz movement or mechanical dial; case size differs from screen diagonal. Sensors are not guaranteed medical measurements.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.longines.com/en-nl/universe/blog/how-to-choose-a-watch-according-to-your-wrist-size — Manufacturer guide; Case diameter is discussed separately from wrist fit; do not use wrist dimensions as case size. (related-category reference)
- https://www.longines.com/en-in/p/watch-longines-spirit-flyback-l3-821-4-93-6 — Manufacturer exact model page; The sample's dotted reference, 42 mm diameter, sunray blue dial, stainless steel/ceramic bezel, self-winding movement and chronograph are distinguished. (related-category reference)
- https://support.apple.com/en-in/105099 — Manufacturer technical guide; USB-C connector roles and supported capabilities differ; compatibility needs exact model. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Related-category web guidance only |
| Domain tips | Draft |
| Context-aware instructions | 42 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
