# Anklets — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Anklets.xlsx`; Template version: 21.

Columns: **102**; AI-enabled: **43**; automatic: 7; rules: 16; excluded: 36; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 9009656654996 | Swarovski Dextera Bracelet And Anklet 5665499 Gold |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.swarovski.com/en-IN/p-M5636499/Dextera-bracelet-Interlocking-loop-White-18K-rose-gold-finish?variantID=5636498) | Related jewelry product page | Maximum length and finish are separate; a gold finish is not solid gold. Related bracelet, not the exact anklet sample. |
| [2](https://www.swarovski.com/en-IN/p-M5747642/Dextera-bracelet-Round-cut-White-Rhodium-plated?variantID=5747642) | Manufacturer product page | Length range and plating/material are separate. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Bracelet-and-anklet convertible designs require explicit dual use; do not treat bracelet length as anklet length.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| Q | Gender | For men; For women; Target gender; Unisex | Explicit intended wearer or target gender; never infer from colour, fragrance or appearance. |
| R | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| U | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| Z | Item Type | Item type; jewelry type | Actual jewelry construction/product type, not metal or stone. |
| AA | Anklet Size | Length; anklet size | Stated anklet wearable length or size, preserving adjustable range and unit. |
| AC | Used For | Use; intended wear | Explicit intended use of jewelry; not inferred from appearance. |
| AD | Occasions | Occasion; suitable for | Explicit occasion or intended wear, not generic marketing assumptions. |
| AE | Regional Style | Regional style; design tradition | Explicit design style/region; not country of manufacturing. |
| AF | Shapes | Shape; motif | Stated jewelry shape or motif; distinguish stone shape from overall design. |
| AG | Color | Colour; colorway; shade | Actual product colour or official shade for the selected variant; distinguish material and finish. |
| AH | Target Audience | Target audience; intended users | Explicit target user group, not inferred from packaging appearance. |
| AL | Material | Material; composition | Stated construction material; retain component and percentages; distinguish coating and finish. |
| AM | Metal Type | Metal; base metal | Stated actual metal or alloy; plated finish alone does not identify base metal. |
| AN | Carat | Karat; fineness; carat | Stated metal purity or gem carat only as row guidance establishes; keep units and distinguish purity from gem mass. |
| AO | Metal Stamp | Hallmark; fineness stamp | Explicit hallmark/stamp, not a purity value guessed from colour. |
| AP | Setting Type | Setting; mounting | Stated stone setting mechanism, not stone cut or shape. |
| AQ | Certificate Type | Certificate; grading report | Actual certificate/report type for exact item; brand authenticity claim is not a gem grading report. |
| AU | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AW | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| AY | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| BA | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |
| BB | Gem Type | Gemstone; stone type | Actual stated gemstone/crystal material; avoid interpreting crystal marketing as diamond. |
| BC | Stone Cut | Cut; faceting | Explicit stone cut or faceting style, not stone shape unless explicitly used as cut. |
| BD | Stone Color | Stone colour; gemstone color | Stated gemstone colour or grading designation, not metal colour. |
| BE | Stone Clarity | Clarity grade | Explicit clarity grade or description for this stone; do not infer from appearance. |
| BF | Stone Shape | Shape; stone shape | Explicit gemstone outline/shape, not whole jewelry motif. |
| BH | Stone Weight Value | Carat weight; stone weight | Stated gemstone mass and unit; preserve total vs individual stone distinction. |
| BI | Stone Creation Method | Natural; lab-grown; synthetic | Explicit origin/creation method of stone; do not infer from brand. |
| BJ | Stone Treatment Method | Treatment; enhanced; treated | Explicit gemstone treatment; unknown if unstated. |
| BK | Lab Created | Lab-grown; laboratory-created | Explicit lab-created status of relevant stone; no inference from crystal name. |
| BL | Inscription | Engraving; inscription | Stated inscription or engraving on product, not available personalization options. |
| BM | Pearl Type | Pearl type; cultured; imitation | Explicit pearl type or origin; do not assume natural/cultured from appearance. |
| BN | Pearl Minimum Color | Pearl colour; minimum grade | Explicit minimum pearl colour or colour-grade statement; do not infer from product image. |
| BO | Pearl Lustre | Luster; lustre grade | Stated pearl lustre grade/description, not metal shine. |
| BP | Pearl Shape | Pearl shape | Explicit pearl shape, not overall jewelry shape. |
| BQ | Pearl Uniformity | Matching; uniformity | Explicit pearl matching/uniformity grade; not inferred from images. |
| BR | Pearl Surface Markings And Blemishes | Surface quality; blemish grade | Stated pearl surface condition/grade; absence of comment is unknown. |
| BS | Pearl Stringing Method | Stringing; knotting | Explicit pearl stringing construction; not chain material. |
| BT | Number Of Pearls | Pearl count | Stated number of pearls; distinguish count per piece and per set. |
| BV | Pearl Weight Value | Pearl weight | Stated pearl weight with unit and total/per-pearl scope. |
| BX | Pearl Size Value | Pearl diameter; size | Explicit pearl size or size range with unit, not chain length. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Anklet Size, Item Type] Bracelet-and-anklet convertible designs require explicit dual use; do not treat bracelet length as anklet length.
[Material, Metal Type, Carat, Metal Stamp] Gold-tone, gold finish, gold-plated, vermeil and rhodium plating do not establish solid precious metal. Karat/fineness measures metal purity; gemstone carat is mass. Require explicit hallmark for Metal Stamp.
[Gem Type, Stone Creation Method, Lab Created, Stone Treatment Method] Crystal, cubic zirconia and diamond are not interchangeable. Lab-grown, natural, imitation and treatment require explicit product evidence.
[Stone Cut, Stone Shape, Stone Clarity, Stone Color] Cut/faceting differs from shape; clarity and colour grades must be stated, never inferred from photos.
[Stone Weight Value, Pearl Weight Value, Number Of Pearls] Preserve total vs per-stone or per-piece basis and original units.
[Pearl Type, Pearl Lustre, Pearl Shape, Pearl Uniformity, Pearl Surface Markings And Blemishes, Pearl Stringing Method, Pearl Minimum Color, Pearl Size Value] Cultured/natural/imitation, shape, lustre, matching, surface and stringing are independent. Do not assign quality grades from appearance.
[Certificate Type] Brand certificate of authenticity differs from laboratory grading report.
[Setting Type] Closure, earring back, stone setting and chain-link style are independent; do not infer from motif.
[Anklet Size, Lenght Value, Width Value, Height Value] Wearable length, adjustable range, charm dimensions and package size are different.
[Color, Shapes, Regional Style, Occasions, Gender, Target Audience] Distinguish stone and metal colour and actual motif; intended wearer, occasion or region must be stated.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Gender: Explicit intended wearer or target gender; never infer from colour, fragrance or appearance.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Item Type: Actual jewelry construction/product type, not metal or stone.
Anklet Size: Stated anklet wearable length or size, preserving adjustable range and unit.
Used For: Explicit intended use of jewelry; not inferred from appearance.
Occasions: Explicit occasion or intended wear, not generic marketing assumptions.
Regional Style: Explicit design style/region; not country of manufacturing.
Shapes: Stated jewelry shape or motif; distinguish stone shape from overall design.
Color: Actual product colour or official shade for the selected variant; distinguish material and finish.
Target Audience: Explicit target user group, not inferred from packaging appearance.
Material: Stated construction material; retain component and percentages; distinguish coating and finish.
Metal Type: Stated actual metal or alloy; plated finish alone does not identify base metal.
Carat: Stated metal purity or gem carat only as row guidance establishes; keep units and distinguish purity from gem mass.
Metal Stamp: Explicit hallmark/stamp, not a purity value guessed from colour.
Setting Type: Stated stone setting mechanism, not stone cut or shape.
Certificate Type: Actual certificate/report type for exact item; brand authenticity claim is not a gem grading report.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Lenght Value: Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
Gem Type: Actual stated gemstone/crystal material; avoid interpreting crystal marketing as diamond.
Stone Cut: Explicit stone cut or faceting style, not stone shape unless explicitly used as cut.
Stone Color: Stated gemstone colour or grading designation, not metal colour.
Stone Clarity: Explicit clarity grade or description for this stone; do not infer from appearance.
Stone Shape: Explicit gemstone outline/shape, not whole jewelry motif.
Stone Weight Value: Stated gemstone mass and unit; preserve total vs individual stone distinction.
Stone Creation Method: Explicit origin/creation method of stone; do not infer from brand.
Stone Treatment Method: Explicit gemstone treatment; unknown if unstated.
Lab Created: Explicit lab-created status of relevant stone; no inference from crystal name.
Inscription: Stated inscription or engraving on product, not available personalization options.
Pearl Type: Explicit pearl type or origin; do not assume natural/cultured from appearance.
Pearl Minimum Color: Explicit minimum pearl colour or colour-grade statement; do not infer from product image.
Pearl Lustre: Stated pearl lustre grade/description, not metal shine.
Pearl Shape: Explicit pearl shape, not overall jewelry shape.
Pearl Uniformity: Explicit pearl matching/uniformity grade; not inferred from images.
Pearl Surface Markings And Blemishes: Stated pearl surface condition/grade; absence of comment is unknown.
Pearl Stringing Method: Explicit pearl stringing construction; not chain material.
Number Of Pearls: Stated number of pearls; distinguish count per piece and per set.
Pearl Weight Value: Stated pearl weight with unit and total/per-pearl scope.
Pearl Size Value: Explicit pearl size or size range with unit, not chain length.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Austria (1/1) |
| P | Model Number | Text or raw list | Text; preserve workbook guidance | 5665499 (1/1) |
| Q | Gender | Raw label(s) | DDF ID (check allowed code sheet) | Women (1/1) |
| R | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| U | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (1/1) |
| Z | Item Type | Raw label(s) | DDF ID (check allowed code sheet) | Anklets with Charms (1/1) |
| AA | Anklet Size | Text or raw list | Text; preserve workbook guidance | 19 - 26 cm (1/1) |
| AC | Used For | Raw label(s) | Multiple DDF IDs | Anniversary, Valentines Day (1/1) |
| AD | Occasions | Raw label(s) | Multiple DDF IDs | Anniversary, Valentines Day (1/1) |
| AE | Regional Style | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AF | Shapes | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AG | Color | Text or raw list | Text; preserve workbook guidance | Gold (1/1) |
| AH | Target Audience | Raw label(s) | Multiple DDF IDs | Girls (1/1) |
| AL | Material | Text or raw list | Text; preserve workbook guidance | Gold-tone plated, Zirconia (1/1) |
| AM | Metal Type | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AN | Carat | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AO | Metal Stamp | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AP | Setting Type | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AQ | Certificate Type | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AU | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AW | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AY | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BA | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BB | Gem Type | Raw label(s) | Multiple DDF IDs |  (0/1) |
| BC | Stone Cut | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| BD | Stone Color | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BE | Stone Clarity | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| BF | Stone Shape | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BH | Stone Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BI | Stone Creation Method | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BJ | Stone Treatment Method | Raw label(s) | Multiple DDF IDs |  (0/1) |
| BK | Lab Created | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| BL | Inscription | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| BM | Pearl Type | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| BN | Pearl Minimum Color | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BO | Pearl Lustre | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| BP | Pearl Shape | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BQ | Pearl Uniformity | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| BR | Pearl Surface Markings And Blemishes | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| BS | Pearl Stringing Method | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BT | Number Of Pearls | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BV | Pearl Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BX | Pearl Size Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Collection + Anklet Type + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Bracelet-and-anklet convertible designs require explicit dual use; do not treat bracelet length as anklet length.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.swarovski.com/en-IN/p-M5636499/Dextera-bracelet-Interlocking-loop-White-18K-rose-gold-finish?variantID=5636498 — Related jewelry product page; Maximum length and finish are separate; a gold finish is not solid gold. Related bracelet, not the exact anklet sample.
- https://www.swarovski.com/en-IN/p-M5747642/Dextera-bracelet-Round-cut-White-Rhodium-plated?variantID=5747642 — Manufacturer product page; Length range and plating/material are separate. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 43 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
