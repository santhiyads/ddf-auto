# Wine — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Wine.xlsx`; Template version: 55.

Columns: **85**; AI-enabled: **18**; automatic: 7; rules: 10; excluded: 50; sample rows: 4. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 400006851123 | Domaine De La Romanee Conti La Tache 2008 750ml |
| 5 | 400006851130 | Domaine De La Romanee Conti Richebourg 2006 750ml |
| 6 | 3490890038844 | Chateau Petrus Pomerol 1993 750ml |
| 7 | 3490890038950 | Chateau Le Pin Pomerol 1993 750ml |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.farrvintners.com/wine.php?wine=29928) | Specialist merchant | Exact vintage 2008, other vintages linked separately, tasting note not proof of ABV. |

Category-specific interpretation: Same wine across vintages differs in ABV, blend and tasting descriptors; exact vintage/format is required.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| X | Alcohol by Volume Value | ABV; % vol | Explicit finished product alcohol by volume percentage, not an ingredient or concentration assumption. |
| Z | Ingredients | Ingredients; INCI; full formula | Exact declared ingredient list for selected product/market, preserving order and chemical terminology; not just featured ingredients. |
| AA | Allergens | Allergen statement; contains; may contain | Explicit allergen declaration with distinction between contains and cross-contact; preserve separate statuses. |
| AW | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AY | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| BA | Depth Value | Dimensions; depth | Explicit product depth with unit and measurement scope; not height or width. |
| BC | Size Value | Net content; size; capacity | Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack. |
| BD | Product Color | Product colour; appearance | Actual stated product colour, not packaging colour unless explicitly specified. |
| BE | Wine Type | Wine type; colour; sparkling/still | Stated wine classification; distinguish wine colour and sweetness/style. |
| BF | Style | Wine style; tasting classification | Explicit style classification; do not infer sweetness from fruity tasting notes. |
| BG | Grape Variety | Grapes; varietal; blend | Stated grape variety or blend with percentages only when given. |
| BH | Vintage Year | Vintage | Explicit harvest vintage of selected bottle, not release, bottling or review year. |
| BI | Region | Wine region; appellation | Explicit wine-producing region/appellation; distinguish producer address. |
| BJ | Sub region | Subregion; appellation | Explicit subregion/appellation of exact wine; do not invent geographical hierarchy. |
| BK | Awards | Awards; medals | Explicit award for this exact product/edition/vintage, with year and awarding body when stated. |
| BL | Tasting Notes | Tasting notes; aroma; palate; finish | Concise source-supported tasting descriptors, preserving aroma/palate/finish distinction and avoiding copying long prose. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Vintage Year, Grape Variety, Sub region, Tasting Notes] Same wine across vintages differs in ABV, blend and tasting descriptors; exact vintage/format is required.
[Vintage Year, Region, Sub region, Grape Variety] Vintage is harvest year, not bottling/release date; producer location may differ from vineyard/appellation. A region alone does not establish grape variety.
[Alcohol by Volume Value, Wine Type, Style, Product Color] ABV, wine colour, sweetness/style and sparkling/still classification are separate. Fruity tasting notes do not establish sweetness.
[Allergens, Ingredients] Declared sulfites/allergens and ingredients differ from tasting notes; do not infer absence or composition.
[Size Value, Awards, Tasting Notes] Selected bottle size and exact vintage matter. Critic ratings, awards and tasting descriptions can change by vintage; no cross-vintage transfer.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Alcohol by Volume Value: Explicit finished product alcohol by volume percentage, not an ingredient or concentration assumption.
Ingredients: Exact declared ingredient list for selected product/market, preserving order and chemical terminology; not just featured ingredients.
Allergens: Explicit allergen declaration with distinction between contains and cross-contact; preserve separate statuses.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Depth Value: Explicit product depth with unit and measurement scope; not height or width.
Size Value: Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack.
Product Color: Actual stated product colour, not packaging colour unless explicitly specified.
Wine Type: Stated wine classification; distinguish wine colour and sweetness/style.
Style: Explicit style classification; do not infer sweetness from fruity tasting notes.
Grape Variety: Stated grape variety or blend with percentages only when given.
Vintage Year: Explicit harvest vintage of selected bottle, not release, bottling or review year.
Region: Explicit wine-producing region/appellation; distinguish producer address.
Sub region: Explicit subregion/appellation of exact wine; do not invent geographical hierarchy.
Awards: Explicit award for this exact product/edition/vintage, with year and awarding body when stated.
Tasting Notes: Concise source-supported tasting descriptors, preserving aroma/palate/finish distinction and avoiding copying long prose.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | France (4/4) |
| P | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (4/4) |
| X | Alcohol by Volume Value | Number + source unit/context | Numeric field; paired unit where defined | 13; 13.8 (4/4) |
| Z | Ingredients | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| AA | Allergens | Raw label(s) | Multiple DDF IDs |  (0/4) |
| AW | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/4) |
| AY | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/4) |
| BA | Depth Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/4) |
| BC | Size Value | Number + source unit/context | Numeric field; paired unit where defined | 750 (4/4) |
| BD | Product Color | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| BE | Wine Type | Raw label(s) | DDF ID (check allowed code sheet) | Red Wine (4/4) |
| BF | Style | Raw label(s) | DDF ID (check allowed code sheet) | Dry (4/4) |
| BG | Grape Variety | Raw label(s) | Multiple DDF IDs | Pinot Noir; Merlot; Cabernet Franc - Merlot (4/4) |
| BH | Vintage Year | Raw label(s) | DDF ID (check allowed code sheet) |  (0/4) |
| BI | Region | Text or raw list | Text; preserve workbook guidance | France (4/4) |
| BJ | Sub region | Text or raw list | Text; preserve workbook guidance | Burgundy; Pomerol (4/4) |
| BK | Awards | Text or raw list | Text; preserve workbook guidance |  (0/4) |
| BL | Tasting Notes | Text or raw list | Text; preserve workbook guidance | Dark blackberry, black cherry and licorice aromas and flavors.; A discreet application of wood frames the even more complex and spicier nose of ; Blackcurrant, cherry, liquorice, violet, truffle, coffee, cedar, oriental spices (4/4) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Producer/Brand + Wine Name/Appellation + Vintage + Bottle Size.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Same wine across vintages differs in ABV, blend and tasting descriptors; exact vintage/format is required.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.farrvintners.com/wine.php?wine=29928 — Specialist merchant; Exact vintage 2008, other vintages linked separately, tasting note not proof of ABV.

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
