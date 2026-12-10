# Board Games — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Board Games.xlsx`; Template version: 37.

Columns: **69**; AI-enabled: **18**; automatic: 7; rules: 11; excluded: 33; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 850007562816 | GoCube Go Chess Mini GCHSN1-MINI Multicolour |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://manuals.plus/m/45339039512cd08a74bf6ce0895f5b6ef250235862a973af6452bcb7bb4461b3) | Third-party manual transcription | Age rating 14+ is minimum age, not an upper limit; verify original manual. |
| [2](https://www.lego.com/en-at/aboutus/news/2026/january/lego-smart-play-star-wars-nuremberg-toy-fair) | Manufacturer range announcement | Age, piece count and model identity are separate; related category only. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Player count, duration, app support and game edition are separate; an electronic chessboard is not necessarily a traditional standalone game.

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
[Features, Genre] Player count, duration, app support and game edition are separate; an electronic chessboard is not necessarily a traditional standalone game.
[Age Range, Minimum Manufacturer Age Recommended Value, Maximum Manufacturer Age Recommended Value, Cpsia Warning] Recommended age and regulatory choking-hazard warning are independent. Ages X+ gives a minimum, not maximum. Do not fabricate warnings or compliance.
[Features, Materials, Target Audience, Genre] Included physical components differ from optional app, subscription and accessories. Describe supported gameplay/learning claims only.
[Width Value, Length Value, Height Value, Weight Value, Size Map] Assembled item, playing surface, individual piece and box dimensions differ.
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
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | China (1/1) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | GCHSN1-MINI (1/1) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (1/1) |
| W | Features | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| X | Target Audience | Raw label(s) | Multiple DDF IDs | Unisex (1/1) |
| Y | Age Range | Raw label(s) | DDF ID (check allowed code sheet) | 14+ years (1/1) |
| AA | Cpsia Warning | Raw label(s) | Multiple DDF IDs |  (0/1) |
| AC | Minimum Manufacturer Age Recommended Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AE | Maximum Manufacturer Age Recommended Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AF | Materials | Text or raw list | Text; preserve workbook guidance | Plastic (1/1) |
| AG | Size Map | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AH | Genre | Raw label(s) | Multiple DDF IDs |  (0/1) |
| AI | Colour | Text or raw list | Text; preserve workbook guidance | Multicolour (1/1) |
| AK | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AM | Length Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AO | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AQ | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Game Name + Edition + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Player count, duration, app support and game edition are separate; an electronic chessboard is not necessarily a traditional standalone game.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://manuals.plus/m/45339039512cd08a74bf6ce0895f5b6ef250235862a973af6452bcb7bb4461b3 — Third-party manual transcription; Age rating 14+ is minimum age, not an upper limit; verify original manual.
- https://www.lego.com/en-at/aboutus/news/2026/january/lego-smart-play-star-wars-nuremberg-toy-fair — Manufacturer range announcement; Age, piece count and model identity are separate; related category only. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 18 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
