# Toy Drawing Tablets — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Toy Drawing Tablets.xlsx`; Template version: 37.

Columns: **69**; AI-enabled: **18**; automatic: 7; rules: 11; excluded: 33; sample rows: 3. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 819459016612 | Boogie Board Jot Kids Writing Tablet J3K370001 Lil’ Builder |
| 5 | 819459016605 | Boogie Board Jot Kids Writing Tablet J3K270001 Lil’ Gardener |
| 6 | 819459016599 | Boogie Board Jot Kids Writing Tablet J3K170001 Lil’ Baker |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.lego.com/en-at/aboutus/news/2026/january/lego-smart-play-star-wars-nuremberg-toy-fair) | Manufacturer range announcement | Age, piece count and model identity are separate; related category only. |
| [2](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [3](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: LCD writing tablet is not necessarily a computer/tablet; writing area, product dimensions and replaceable battery are different.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Features | Features; highlights; specs | Distinct source-supported features of this exact product, retaining component and conditions. |
| X | Target Audience | Target audience; intended users | Explicit target user group, not inferred from packaging appearance. |
| Y | Age Range | Recommended age; ages | Stated user age range, not a safety warning substituted for recommendation. |
| AA | Cpsia Warning | Choking hazard; safety warning | Explicit applicable warning text for exact product; never invent regulatory compliance or warning status. |
| AC | Minimum Manufacturer Age Recommended Value | Minimum recommended age; ages X+ | Manufacturer's explicit minimum recommended age with unit; not a generic warning cutoff. |
| AE | Maximum Manufacturer Age Recommended Value | Maximum recommended age | Manufacturer's explicit upper recommended age with unit; do not infer an upper limit from X+. |
| AF | Materials | Materials; construction | Stated materials for the product, with components; exclude packaging unless field explicitly refers to it. |
| AG | Size Map | Size label; product size | Stated size classification; not box dimensions. |
| AH | Genre | Genre; game category; book category | Explicit classification of the content/game; avoid guessing from title alone. |
| AI | Colour | Colour; colorway | Actual product colour for selected SKU; preserve official colour name. |
| AK | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AM | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AO | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AQ | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Features, Age Range, Materials] LCD writing tablet is not necessarily a computer/tablet; writing area, product dimensions and replaceable battery are different.
[Age Range, Minimum Manufacturer Age Recommended Value, Maximum Manufacturer Age Recommended Value, Cpsia Warning] Recommended age and regulatory choking-hazard warning are independent. Ages X+ gives a minimum, not maximum. Do not fabricate warnings or compliance.
[Features, Materials, Target Audience, Genre] Included physical components differ from optional app, subscription and accessories. Describe supported gameplay/learning claims only.
[Width Value, Length Value, Height Value, Weight Value, Size Map] Assembled item, playing surface, individual piece and box dimensions differ.
[Model Number] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
[Width Value, Length Value, Height Value, Weight Value] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Features: Distinct source-supported features of this exact product, retaining component and conditions.
Target Audience: Explicit target user group, not inferred from packaging appearance.
Age Range: Stated user age range, not a safety warning substituted for recommendation.
Cpsia Warning: Explicit applicable warning text for exact product; never invent regulatory compliance or warning status.
Minimum Manufacturer Age Recommended Value: Manufacturer's explicit minimum recommended age with unit; not a generic warning cutoff.
Maximum Manufacturer Age Recommended Value: Manufacturer's explicit upper recommended age with unit; do not infer an upper limit from X+.
Materials: Stated materials for the product, with components; exclude packaging unless field explicitly refers to it.
Size Map: Stated size classification; not box dimensions.
Genre: Explicit classification of the content/game; avoid guessing from title alone.
Colour: Actual product colour for selected SKU; preserve official colour name.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | United States of America (3/3) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | J3K370001; J3K270001; J3K170001 (3/3) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (3/3) |
| W | Features | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| X | Target Audience | Raw label(s) | Multiple DDF IDs | Children (3/3) |
| Y | Age Range | Raw label(s) | DDF ID (check allowed code sheet) | 4+ years (3/3) |
| AA | Cpsia Warning | Raw label(s) | Multiple DDF IDs |  (0/3) |
| AC | Minimum Manufacturer Age Recommended Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AE | Maximum Manufacturer Age Recommended Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AF | Materials | Text or raw list | Text; preserve workbook guidance | Plastic (3/3) |
| AG | Size Map | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| AH | Genre | Raw label(s) | Multiple DDF IDs |  (0/3) |
| AI | Colour | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AK | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AM | Length Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AO | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AQ | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Drawing Tablet Type + Edition + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- LCD writing tablet is not necessarily a computer/tablet; writing area, product dimensions and replaceable battery are different.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.lego.com/en-at/aboutus/news/2026/january/lego-smart-play-star-wars-nuremberg-toy-fair — Manufacturer range announcement; Age, piece count and model identity are separate; related category only. (related-category reference)
- https://support.apple.com/en-in/120548 — Manufacturer support; Package charger inclusion varies by region; compatible adapters are not necessarily included. (related-category reference)
- https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter — Manufacturer product page; Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Related-category web guidance only |
| Domain tips | Draft |
| Context-aware instructions | 18 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
