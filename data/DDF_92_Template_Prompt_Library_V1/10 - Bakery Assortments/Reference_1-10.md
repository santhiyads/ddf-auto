# Bakery Assortments — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Bakery Assortments.xlsx`; Template version: 34.

Columns: **234**; AI-enabled: **173**; automatic: 7; rules: 20; excluded: 34; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 2010062200803 | Petit Gourmet Arabian Sweets Baklava Assorted Gift Pack 600g |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.waitrose.com/ecom/products/no1-baklava-selection/910560-847884-847885) | Retailer product page | Ingredients include constituent ingredients, percentages and allergens; best-before date is on pack, not a fixed shelf life. |
| [2](https://shop.natuf.com/products/baklava-classic-assortment-new) | Manufacturer product page | Assortment title and ingredients section; do not assume uniform nutrition across individual pieces. |
| [3](https://www.fda.gov/food/nutrition-facts-label/serving-size-nutrition-facts-label) | Regulatory guide | Serving size and per-container declarations differ; use exact label basis. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Assorted pastries may have different fillings and ingredient statements; do not infer equal proportions or identical nutrition.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Product Description | Product description; pack label | Factual description of exact product and variant; do not copy lengthy promotional text. |
| Q | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| S | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| U | Search and Typos | Internal search metadata | Return null unless supplied approved search metadata; do not invent misspellings or search keywords. |
| Y | Features | Features; highlights; specs | Distinct source-supported features of this exact product, retaining component and conditions. |
| Z | Flavour | Flavour; taste; variety | Stated flavour/variant or assortment contents; not inferred from package color. |
| AA | Servings | Servings per container | Declared serving count with basis; not number of pieces unless defined as servings. |
| AB | Quantity Per Pack | Pack count; pieces per pack | Declared item count in selected retail pack, not servings or net mass. |
| AC | 1 portion = | Serving size; portion size | Declared amount per serving with original unit. |
| AD | Portion per Pack | Servings per pack | Declared portions per selected pack; distinguish count from serving mass. |
| AO | Ingredients | Ingredients; INCI; full formula | Exact declared ingredient list for selected product/market, preserving order and chemical terminology; not just featured ingredients. |
| AP | Decaffeinated | Decaffeinated claim | Explicit decaffeinated status; do not infer from product type. |
| AQ | From Concentrate | From concentrate; not from concentrate | Explicit concentrate status; do not infer from flavor. |
| AR | Colours | Colours; colorants; additives | Declared food colorants with names/identifiers, not package or food colour. |
| AS | Preservatives | Preservatives; ingredient declaration | Declared preservatives and identifiers; no inference from shelf life. |
| AT | Antioxidants | Antioxidant additives | Declared antioxidants from label; not generic health claims. |
| AU | Sweeteners | Sweetener additives; ingredients | Declared sweetener compounds; sugar is not automatically an additive sweetener classification. |
| AV | Emulsifiers, Stabilisers, Thickeners and Gelling Agents | Ingredient additive classes | Explicit declared substances in these additive classes with identifiers. |
| AW | Others | Other declared additives | Only remaining explicitly declared additive classes; avoid duplicating named additives. |
| AX | Nutrient Portion size | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Portion size for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| AY | Nutrient Type | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Type for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| AZ | Nutrient Energy (kcal) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Energy (kcal) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BA | Nutrient Fat (g) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Fat (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BB | Nutrient of which cholesterol (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract of which cholesterol (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BC | Nutrient Energy (kJ) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Energy (kJ) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BD | Nutrient of which polyols (g) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract of which polyols (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BE | Nutrient of which sugars (g) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract of which sugars (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BF | Nutrient of which starch (g) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract of which starch (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BG | Nutrient of which saturates (g) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract of which saturates (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BH | Nutrient of which polyunsaturates (g) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract of which polyunsaturates (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BI | Nutrient of which mono-unsaturates (g) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract of which mono-unsaturates (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BJ | Nutrient of which trans (g) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract of which trans (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BK | Nutrient Iron (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Iron (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BL | Nutrient Magnesium (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Magnesium (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BM | Nutrient Zinc (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Zinc (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BN | Nutrient Copper (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Copper (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BO | Nutrient Manganese (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Manganese (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BP | Nutrient Fluoride (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Fluoride (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BQ | Nutrient Selenium (µg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Selenium (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BR | Nutrient Chromium (µg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Chromium (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BS | Nutrient Molybdenum (µg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Molybdenum (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BT | Nutrient Iodine (µg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Iodine (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BU | Nutrient Salt Equivalent (g) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Salt Equivalent (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BV | Nutrient Protein | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Protein for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BW | Nutrient Carbohydrates | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Carbohydrates for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BX | Nutrient Fibre | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Fibre for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BY | Nutrient Vitamin A (µg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Vitamin A (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| BZ | Nutrient Vitamin D (µg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Vitamin D (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CA | Nutrient Vitamin K (µg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Vitamin K (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CB | Nutrient Riboflavin (B2) (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Riboflavin (B2) (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CC | Nutrient Vitamin C (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Vitamin C (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CD | Nutrient Thiamin (B1) (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Thiamin (B1) (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CE | Nutrient Niacin (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Niacin (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CF | Nutrient Vitamin B6 (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Vitamin B6 (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CG | Nutrient Potassium (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Potassium (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CH | Nutrient Calcium (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Calcium (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CI | Nutrient Phosphorus (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Phosphorus (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CJ | Nutrient Pantothenic acid (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Pantothenic acid (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CK | Nutrient Biotin (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Biotin (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CL | Nutrient Sodium | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Sodium for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CM | Nutrient Vitamin E (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Vitamin E (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CN | Nutrient Biotin (µg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Biotin (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CO | Nutrient Chloride (mg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Chloride (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CP | Nutrient Folic Acid (µg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Folic Acid (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CQ | Nutrient Vitamin B12 (µg) | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Vitamin B12 (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CR | Nutrient Salt | Nutrition facts; per 100 g/ml; per serving; daily value | Extract Salt for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data. |
| CS | Nutritional Claims | Nutrition claims; label | Exact supported label claims, not inferred from nutrient values or health marketing. |
| CT | Allergy Advise (Almonds) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Almonds. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| CU | Allergy Advise (Barley) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Barley. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| CV | Allergy Advise (Brazil Nuts) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Brazil Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| CW | Allergy Advise (Carrot) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Carrot. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| CX | Allergy Advise (Cashew Nuts) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Cashew Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| CY | Allergy Advise (Celeriac) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Celeriac. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| CZ | Allergy Advise (Celery) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Celery. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DA | Allergy Advise (Cereals Containing Gluten) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Cereals Containing Gluten. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DB | Allergy Advise (Cocoa) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Cocoa. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DC | Allergy Advise (Coconut) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Coconut. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DD | Allergy Advise (Coriander) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Coriander. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DE | Allergy Advise (Corn (Maize)) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Corn (Maize. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DF | Allergy Advise (Crustaceans) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Crustaceans. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DG | Allergy Advise (Dairy) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Dairy. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DH | Allergy Advise (Eggs) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Eggs. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DI | Allergy Advise (Fish) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Fish. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DJ | Allergy Advise (Gluten) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Gluten. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DK | Allergy Advise (Hazelnuts) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Hazelnuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DL | Allergy Advise (Kamut) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Kamut. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DM | Allergy Advise (Lactose) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Lactose. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DN | Allergy Advise (Lupin) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Lupin. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DO | Allergy Advise (Macadamia Nut) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Macadamia Nut. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DP | Allergy Advise (Milk) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Milk. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DQ | Allergy Advise (Molluscs) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Molluscs. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DR | Allergy Advise (Mustard) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Mustard. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DS | Allergy Advise (Nuts) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DT | Allergy Advise (Oats) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Oats. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DU | Allergy Advise (Peanuts) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Peanuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DV | Allergy Advise (Pecan Nuts) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Pecan Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DW | Allergy Advise (Pine Nuts & Pine Kernels) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Pine Nuts & Pine Kernels. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DX | Allergy Advise (Pistachio Nuts) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Pistachio Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DY | Allergy Advise (Pod Fruits) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Pod Fruits. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| DZ | Allergy Advise (Queensland Nut) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Queensland Nut. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| EA | Allergy Advise (Rye) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Rye. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| EB | Allergy Advise (Seafood) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Seafood. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| EC | Allergy Advise (Sesame) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Sesame. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| ED | Allergy Advise (Shellfish) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Shellfish. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| EE | Allergy Advise (Soya) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Soya. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| EF | Allergy Advise (Spelt) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Spelt. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| EG | Allergy Advise (Sulphur Dioxide/Sulphites) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Sulphur Dioxide/Sulphites. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| EH | Allergy Advise (Tree Nuts) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Tree Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| EI | Allergy Advise (Walnuts) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Walnuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| EJ | Allergy Advise (Wheat) | Allergen statement; contains; may contain; free from | Extract explicit allergen status for Wheat. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence. |
| EK | Dietary & Lifestyle Claims | Dietary suitability; label claims | Explicit dietary/lifestyle suitability with qualifier; do not infer absence or certification from ingredients alone. |
| EL | Product Awards Name | Awards; Award winner | Name of an award granted to the exact product, not a brand award or nomination. |
| EP | Preparation | Preparation directions | Source-stated preparation steps; not invented recipes. |
| EQ | Storage | Storage instructions | Explicit storage instructions and before/after-opening conditions. |
| ER | Storage Type | Storage conditions | Stated ambient/chilled/frozen storage classification; not inferred from product category alone. |
| ET | Shelf Life Value | Shelf life; duration | Declared shelf-life duration and units, with starting condition; not a best-before calendar date. |
| EV | Max Temp °C Value | Storage temperature max | Stated upper storage temperature with context and unit. |
| EX | Min Temp °C Value | Storage temperature min | Stated lower storage temperature with context and unit. |
| EY | Storage and Usage Statements | Storage and use directions | Stated storage/use conditions, preserving after-opening instructions. |
| EZ | For Best Before | Best before; date location | Explicit label wording or location for best-before date, not a guessed shelf life. |
| FA | Safety Warnings | Warnings; safety information | Source-stated safety warnings; preserve substantive restrictions without introducing new claims. |
| FB | Cooking Guidelines | Cooking instructions | Explicit preparation/cooking guidance and relevant conditions; no invented method. |
| FC | Recipe 1 | Manufacturer recipe or serving suggestion | Extract only explicitly supplied recipe associated with this product; distinguish recipe ingredients from product ingredients; do not generate a recipe. |
| FD | Recipe 2 | Manufacturer recipe or serving suggestion | Extract only explicitly supplied recipe associated with this product; distinguish recipe ingredients from product ingredients; do not generate a recipe. |
| FE | Recipe 3 | Manufacturer recipe or serving suggestion | Extract only explicitly supplied recipe associated with this product; distinguish recipe ingredients from product ingredients; do not generate a recipe. |
| FG | Net/Drained Weight Value | Net weight; drained weight | Stated net or drained weight with original unit and label; retain both when stated for review. |
| FI | Gross Weight Value | Gross weight; packaged weight | Stated gross packaged weight with unit; do not substitute net or drained weight. |
| FK | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| FM | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| FO | Depth Value | Dimensions; depth | Explicit product depth with unit and measurement scope; not height or width. |
| FQ | Size Value | Net content; size; capacity | Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack. |
| FS | Net Content Value | Net content; net quantity | Declared net content and unit for the selected pack; do not confuse serving size with total pack quantity. |
| FW | Aerosol | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Aerosol component of this pack; do not infer material or recyclability from appearance. |
| FX | Bag | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Bag component of this pack; do not infer material or recyclability from appearance. |
| FY | Band | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Band component of this pack; do not infer material or recyclability from appearance. |
| FZ | Base | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Base component of this pack; do not infer material or recyclability from appearance. |
| GA | Blister | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Blister component of this pack; do not infer material or recyclability from appearance. |
| GB | Booklet | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Booklet component of this pack; do not infer material or recyclability from appearance. |
| GC | Bottle | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Bottle component of this pack; do not infer material or recyclability from appearance. |
| GD | Box | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Box component of this pack; do not infer material or recyclability from appearance. |
| GE | Can | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Can component of this pack; do not infer material or recyclability from appearance. |
| GF | Cap | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Cap component of this pack; do not infer material or recyclability from appearance. |
| GG | Card | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Card component of this pack; do not infer material or recyclability from appearance. |
| GH | Carton | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Carton component of this pack; do not infer material or recyclability from appearance. |
| GI | Clip | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Clip component of this pack; do not infer material or recyclability from appearance. |
| GJ | Closure | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Closure component of this pack; do not infer material or recyclability from appearance. |
| GK | Collar | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Collar component of this pack; do not infer material or recyclability from appearance. |
| GL | Cover | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Cover component of this pack; do not infer material or recyclability from appearance. |
| GM | Cup | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Cup component of this pack; do not infer material or recyclability from appearance. |
| GN | Film | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Film component of this pack; do not infer material or recyclability from appearance. |
| GO | Foil | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Foil component of this pack; do not infer material or recyclability from appearance. |
| GP | Handle/Hook | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Handle/Hook component of this pack; do not infer material or recyclability from appearance. |
| GQ | Insert | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Insert component of this pack; do not infer material or recyclability from appearance. |
| GR | Jar | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Jar component of this pack; do not infer material or recyclability from appearance. |
| GS | Label - loose | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Label - loose component of this pack; do not infer material or recyclability from appearance. |
| GT | Label - glued | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Label - glued component of this pack; do not infer material or recyclability from appearance. |
| GU | Leaflet | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Leaflet component of this pack; do not infer material or recyclability from appearance. |
| GV | Lid | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Lid component of this pack; do not infer material or recyclability from appearance. |
| GW | Net | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Net component of this pack; do not infer material or recyclability from appearance. |
| GX | Packing | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Packing component of this pack; do not infer material or recyclability from appearance. |
| GY | Pad | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Pad component of this pack; do not infer material or recyclability from appearance. |
| GZ | Paint cans | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Paint cans component of this pack; do not infer material or recyclability from appearance. |
| HA | Pot | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Pot component of this pack; do not infer material or recyclability from appearance. |
| HB | Pouch | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Pouch component of this pack; do not infer material or recyclability from appearance. |
| HC | Pump | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Pump component of this pack; do not infer material or recyclability from appearance. |
| HD | Sachet | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Sachet component of this pack; do not infer material or recyclability from appearance. |
| HE | Sleeve | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Sleeve component of this pack; do not infer material or recyclability from appearance. |
| HF | Tag | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Tag component of this pack; do not infer material or recyclability from appearance. |
| HG | Tape | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Tape component of this pack; do not infer material or recyclability from appearance. |
| HH | Tin | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Tin component of this pack; do not infer material or recyclability from appearance. |
| HI | Tissue | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Tissue component of this pack; do not infer material or recyclability from appearance. |
| HJ | Tray | Packaging label; disposal instructions; component recycling | Extract explicitly stated recycling or disposal designation for the Tray component of this pack; do not infer material or recyclability from appearance. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Flavour, Quantity Per Pack, Ingredients] Assorted pastries may have different fillings and ingredient statements; do not infer equal proportions or identical nutrition.
[Servings, 1 portion =, Portion per Pack] Nutrition can be per 100 g/ml, per serving, as sold or as prepared; preserve basis. Serving size and pack weight differ. Do not mix rows/bases.
[Ingredients, Colours, Preservatives, Antioxidants, Sweeteners, Others] Ingredient declarations may include compound ingredients and additive numbers. Preserve order and nested lists. Do not classify an additive without label evidence.
[Nutritional Claims, Dietary & Lifestyle Claims] Do not infer sugar-free, gluten-free, vegan, halal, kosher or certification from appearance or partial ingredients.
[Net/Drained Weight Value, Gross Weight Value, Net Content Value, Size Value, Quantity Per Pack] Net, drained, gross and serving weights differ. Multipack counts and individual size are distinct; preserve both.
[Shelf Life Value, For Best Before, Storage, Storage Type, Max Temp °C Value, Min Temp °C Value] Best-before date/location differs from shelf-life duration. Storage before and after opening/preparation may differ.
[Nutrient Portion size] Extract Portion size for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Type] Extract Type for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Energy (kcal)] Extract Energy (kcal) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Fat (g)] Extract Fat (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient of which cholesterol (mg)] Extract of which cholesterol (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Energy (kJ)] Extract Energy (kJ) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient of which polyols (g)] Extract of which polyols (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient of which sugars (g)] Extract of which sugars (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient of which starch (g)] Extract of which starch (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient of which saturates (g)] Extract of which saturates (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient of which polyunsaturates (g)] Extract of which polyunsaturates (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient of which mono-unsaturates (g)] Extract of which mono-unsaturates (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient of which trans (g)] Extract of which trans (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Iron (mg)] Extract Iron (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Magnesium (mg)] Extract Magnesium (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Zinc (mg)] Extract Zinc (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Copper (mg)] Extract Copper (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Manganese (mg)] Extract Manganese (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Fluoride (mg)] Extract Fluoride (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Selenium (µg)] Extract Selenium (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Chromium (µg)] Extract Chromium (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Molybdenum (µg)] Extract Molybdenum (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Iodine (µg)] Extract Iodine (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Salt Equivalent (g)] Extract Salt Equivalent (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Protein] Extract Protein for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Carbohydrates] Extract Carbohydrates for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Fibre] Extract Fibre for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Vitamin A (µg)] Extract Vitamin A (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Vitamin D (µg)] Extract Vitamin D (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Vitamin K (µg)] Extract Vitamin K (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Riboflavin (B2) (mg)] Extract Riboflavin (B2) (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Vitamin C (mg)] Extract Vitamin C (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Thiamin (B1) (mg)] Extract Thiamin (B1) (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Niacin (mg)] Extract Niacin (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Vitamin B6 (mg)] Extract Vitamin B6 (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Potassium (mg)] Extract Potassium (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Calcium (mg)] Extract Calcium (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Phosphorus (mg)] Extract Phosphorus (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Pantothenic acid (mg)] Extract Pantothenic acid (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Biotin (mg)] Extract Biotin (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Sodium] Extract Sodium for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Vitamin E (mg)] Extract Vitamin E (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Biotin (µg)] Extract Biotin (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Chloride (mg)] Extract Chloride (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Folic Acid (µg)] Extract Folic Acid (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Vitamin B12 (µg)] Extract Vitamin B12 (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Nutrient Salt] Extract Salt for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
[Allergy Advise (Almonds)] Extract explicit allergen status for Almonds. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Barley)] Extract explicit allergen status for Barley. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Brazil Nuts)] Extract explicit allergen status for Brazil Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Carrot)] Extract explicit allergen status for Carrot. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Cashew Nuts)] Extract explicit allergen status for Cashew Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Celeriac)] Extract explicit allergen status for Celeriac. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Celery)] Extract explicit allergen status for Celery. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Cereals Containing Gluten)] Extract explicit allergen status for Cereals Containing Gluten. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Cocoa)] Extract explicit allergen status for Cocoa. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Coconut)] Extract explicit allergen status for Coconut. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Coriander)] Extract explicit allergen status for Coriander. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Corn (Maize))] Extract explicit allergen status for Corn (Maize. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Crustaceans)] Extract explicit allergen status for Crustaceans. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Dairy)] Extract explicit allergen status for Dairy. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Eggs)] Extract explicit allergen status for Eggs. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Fish)] Extract explicit allergen status for Fish. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Gluten)] Extract explicit allergen status for Gluten. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Hazelnuts)] Extract explicit allergen status for Hazelnuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Kamut)] Extract explicit allergen status for Kamut. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Lactose)] Extract explicit allergen status for Lactose. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Lupin)] Extract explicit allergen status for Lupin. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Macadamia Nut)] Extract explicit allergen status for Macadamia Nut. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Milk)] Extract explicit allergen status for Milk. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Molluscs)] Extract explicit allergen status for Molluscs. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Mustard)] Extract explicit allergen status for Mustard. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Nuts)] Extract explicit allergen status for Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Oats)] Extract explicit allergen status for Oats. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Peanuts)] Extract explicit allergen status for Peanuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Pecan Nuts)] Extract explicit allergen status for Pecan Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Pine Nuts & Pine Kernels)] Extract explicit allergen status for Pine Nuts & Pine Kernels. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Pistachio Nuts)] Extract explicit allergen status for Pistachio Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Pod Fruits)] Extract explicit allergen status for Pod Fruits. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Queensland Nut)] Extract explicit allergen status for Queensland Nut. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Rye)] Extract explicit allergen status for Rye. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Seafood)] Extract explicit allergen status for Seafood. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Sesame)] Extract explicit allergen status for Sesame. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Shellfish)] Extract explicit allergen status for Shellfish. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Soya)] Extract explicit allergen status for Soya. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Spelt)] Extract explicit allergen status for Spelt. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Sulphur Dioxide/Sulphites)] Extract explicit allergen status for Sulphur Dioxide/Sulphites. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Tree Nuts)] Extract explicit allergen status for Tree Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Walnuts)] Extract explicit allergen status for Walnuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Allergy Advise (Wheat)] Extract explicit allergen status for Wheat. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
[Aerosol] Extract explicitly stated recycling or disposal designation for the Aerosol component of this pack; do not infer material or recyclability from appearance.
[Bag] Extract explicitly stated recycling or disposal designation for the Bag component of this pack; do not infer material or recyclability from appearance.
[Band] Extract explicitly stated recycling or disposal designation for the Band component of this pack; do not infer material or recyclability from appearance.
[Base] Extract explicitly stated recycling or disposal designation for the Base component of this pack; do not infer material or recyclability from appearance.
[Blister] Extract explicitly stated recycling or disposal designation for the Blister component of this pack; do not infer material or recyclability from appearance.
[Booklet] Extract explicitly stated recycling or disposal designation for the Booklet component of this pack; do not infer material or recyclability from appearance.
[Bottle] Extract explicitly stated recycling or disposal designation for the Bottle component of this pack; do not infer material or recyclability from appearance.
[Box] Extract explicitly stated recycling or disposal designation for the Box component of this pack; do not infer material or recyclability from appearance.
[Can] Extract explicitly stated recycling or disposal designation for the Can component of this pack; do not infer material or recyclability from appearance.
[Cap] Extract explicitly stated recycling or disposal designation for the Cap component of this pack; do not infer material or recyclability from appearance.
[Card] Extract explicitly stated recycling or disposal designation for the Card component of this pack; do not infer material or recyclability from appearance.
[Carton] Extract explicitly stated recycling or disposal designation for the Carton component of this pack; do not infer material or recyclability from appearance.
[Clip] Extract explicitly stated recycling or disposal designation for the Clip component of this pack; do not infer material or recyclability from appearance.
[Closure] Extract explicitly stated recycling or disposal designation for the Closure component of this pack; do not infer material or recyclability from appearance.
[Collar] Extract explicitly stated recycling or disposal designation for the Collar component of this pack; do not infer material or recyclability from appearance.
[Cover] Extract explicitly stated recycling or disposal designation for the Cover component of this pack; do not infer material or recyclability from appearance.
[Cup] Extract explicitly stated recycling or disposal designation for the Cup component of this pack; do not infer material or recyclability from appearance.
[Film] Extract explicitly stated recycling or disposal designation for the Film component of this pack; do not infer material or recyclability from appearance.
[Foil] Extract explicitly stated recycling or disposal designation for the Foil component of this pack; do not infer material or recyclability from appearance.
[Handle/Hook] Extract explicitly stated recycling or disposal designation for the Handle/Hook component of this pack; do not infer material or recyclability from appearance.
[Insert] Extract explicitly stated recycling or disposal designation for the Insert component of this pack; do not infer material or recyclability from appearance.
[Jar] Extract explicitly stated recycling or disposal designation for the Jar component of this pack; do not infer material or recyclability from appearance.
[Label - loose] Extract explicitly stated recycling or disposal designation for the Label - loose component of this pack; do not infer material or recyclability from appearance.
[Label - glued] Extract explicitly stated recycling or disposal designation for the Label - glued component of this pack; do not infer material or recyclability from appearance.
[Leaflet] Extract explicitly stated recycling or disposal designation for the Leaflet component of this pack; do not infer material or recyclability from appearance.
[Lid] Extract explicitly stated recycling or disposal designation for the Lid component of this pack; do not infer material or recyclability from appearance.
[Net] Extract explicitly stated recycling or disposal designation for the Net component of this pack; do not infer material or recyclability from appearance.
[Packing] Extract explicitly stated recycling or disposal designation for the Packing component of this pack; do not infer material or recyclability from appearance.
[Pad] Extract explicitly stated recycling or disposal designation for the Pad component of this pack; do not infer material or recyclability from appearance.
[Paint cans] Extract explicitly stated recycling or disposal designation for the Paint cans component of this pack; do not infer material or recyclability from appearance.
[Pot] Extract explicitly stated recycling or disposal designation for the Pot component of this pack; do not infer material or recyclability from appearance.
[Pouch] Extract explicitly stated recycling or disposal designation for the Pouch component of this pack; do not infer material or recyclability from appearance.
[Pump] Extract explicitly stated recycling or disposal designation for the Pump component of this pack; do not infer material or recyclability from appearance.
[Sachet] Extract explicitly stated recycling or disposal designation for the Sachet component of this pack; do not infer material or recyclability from appearance.
[Sleeve] Extract explicitly stated recycling or disposal designation for the Sleeve component of this pack; do not infer material or recyclability from appearance.
[Tag] Extract explicitly stated recycling or disposal designation for the Tag component of this pack; do not infer material or recyclability from appearance.
[Tape] Extract explicitly stated recycling or disposal designation for the Tape component of this pack; do not infer material or recyclability from appearance.
[Tin] Extract explicitly stated recycling or disposal designation for the Tin component of this pack; do not infer material or recyclability from appearance.
[Tissue] Extract explicitly stated recycling or disposal designation for the Tissue component of this pack; do not infer material or recyclability from appearance.
[Tray] Extract explicitly stated recycling or disposal designation for the Tray component of this pack; do not infer material or recyclability from appearance.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Product Description: Factual description of exact product and variant; do not copy lengthy promotional text.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Search and Typos: Return null unless supplied approved search metadata; do not invent misspellings or search keywords.
Features: Distinct source-supported features of this exact product, retaining component and conditions.
Flavour: Stated flavour/variant or assortment contents; not inferred from package color.
Servings: Declared serving count with basis; not number of pieces unless defined as servings.
Quantity Per Pack: Declared item count in selected retail pack, not servings or net mass.
1 portion =: Declared amount per serving with original unit.
Portion per Pack: Declared portions per selected pack; distinguish count from serving mass.
Ingredients: Exact declared ingredient list for selected product/market, preserving order and chemical terminology; not just featured ingredients.
Decaffeinated: Explicit decaffeinated status; do not infer from product type.
From Concentrate: Explicit concentrate status; do not infer from flavor.
Colours: Declared food colorants with names/identifiers, not package or food colour.
Preservatives: Declared preservatives and identifiers; no inference from shelf life.
Antioxidants: Declared antioxidants from label; not generic health claims.
Sweeteners: Declared sweetener compounds; sugar is not automatically an additive sweetener classification.
Emulsifiers, Stabilisers, Thickeners and Gelling Agents: Explicit declared substances in these additive classes with identifiers.
Others: Only remaining explicitly declared additive classes; avoid duplicating named additives.
Nutrient Portion size: Extract Portion size for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Type: Extract Type for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Energy (kcal): Extract Energy (kcal) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Fat (g): Extract Fat (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient of which cholesterol (mg): Extract of which cholesterol (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Energy (kJ): Extract Energy (kJ) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient of which polyols (g): Extract of which polyols (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient of which sugars (g): Extract of which sugars (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient of which starch (g): Extract of which starch (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient of which saturates (g): Extract of which saturates (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient of which polyunsaturates (g): Extract of which polyunsaturates (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient of which mono-unsaturates (g): Extract of which mono-unsaturates (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient of which trans (g): Extract of which trans (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Iron (mg): Extract Iron (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Magnesium (mg): Extract Magnesium (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Zinc (mg): Extract Zinc (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Copper (mg): Extract Copper (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Manganese (mg): Extract Manganese (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Fluoride (mg): Extract Fluoride (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Selenium (µg): Extract Selenium (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Chromium (µg): Extract Chromium (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Molybdenum (µg): Extract Molybdenum (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Iodine (µg): Extract Iodine (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Salt Equivalent (g): Extract Salt Equivalent (g) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Protein: Extract Protein for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Carbohydrates: Extract Carbohydrates for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Fibre: Extract Fibre for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Vitamin A (µg): Extract Vitamin A (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Vitamin D (µg): Extract Vitamin D (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Vitamin K (µg): Extract Vitamin K (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Riboflavin (B2) (mg): Extract Riboflavin (B2) (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Vitamin C (mg): Extract Vitamin C (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Thiamin (B1) (mg): Extract Thiamin (B1) (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Niacin (mg): Extract Niacin (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Vitamin B6 (mg): Extract Vitamin B6 (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Potassium (mg): Extract Potassium (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Calcium (mg): Extract Calcium (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Phosphorus (mg): Extract Phosphorus (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Pantothenic acid (mg): Extract Pantothenic acid (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Biotin (mg): Extract Biotin (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Sodium: Extract Sodium for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Vitamin E (mg): Extract Vitamin E (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Biotin (µg): Extract Biotin (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Chloride (mg): Extract Chloride (mg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Folic Acid (µg): Extract Folic Acid (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Vitamin B12 (µg): Extract Vitamin B12 (µg) for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutrient Salt: Extract Salt for the declared nutrition basis; preserve units, inequality and basis. Do not confuse percentage daily value with nutrient amount or per-serving with per-100 data.
Nutritional Claims: Exact supported label claims, not inferred from nutrient values or health marketing.
Allergy Advise (Almonds): Extract explicit allergen status for Almonds. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Barley): Extract explicit allergen status for Barley. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Brazil Nuts): Extract explicit allergen status for Brazil Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Carrot): Extract explicit allergen status for Carrot. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Cashew Nuts): Extract explicit allergen status for Cashew Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Celeriac): Extract explicit allergen status for Celeriac. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Celery): Extract explicit allergen status for Celery. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Cereals Containing Gluten): Extract explicit allergen status for Cereals Containing Gluten. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Cocoa): Extract explicit allergen status for Cocoa. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Coconut): Extract explicit allergen status for Coconut. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Coriander): Extract explicit allergen status for Coriander. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Corn (Maize)): Extract explicit allergen status for Corn (Maize. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Crustaceans): Extract explicit allergen status for Crustaceans. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Dairy): Extract explicit allergen status for Dairy. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Eggs): Extract explicit allergen status for Eggs. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Fish): Extract explicit allergen status for Fish. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Gluten): Extract explicit allergen status for Gluten. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Hazelnuts): Extract explicit allergen status for Hazelnuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Kamut): Extract explicit allergen status for Kamut. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Lactose): Extract explicit allergen status for Lactose. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Lupin): Extract explicit allergen status for Lupin. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Macadamia Nut): Extract explicit allergen status for Macadamia Nut. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Milk): Extract explicit allergen status for Milk. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Molluscs): Extract explicit allergen status for Molluscs. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Mustard): Extract explicit allergen status for Mustard. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Nuts): Extract explicit allergen status for Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Oats): Extract explicit allergen status for Oats. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Peanuts): Extract explicit allergen status for Peanuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Pecan Nuts): Extract explicit allergen status for Pecan Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Pine Nuts & Pine Kernels): Extract explicit allergen status for Pine Nuts & Pine Kernels. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Pistachio Nuts): Extract explicit allergen status for Pistachio Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Pod Fruits): Extract explicit allergen status for Pod Fruits. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Queensland Nut): Extract explicit allergen status for Queensland Nut. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Rye): Extract explicit allergen status for Rye. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Seafood): Extract explicit allergen status for Seafood. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Sesame): Extract explicit allergen status for Sesame. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Shellfish): Extract explicit allergen status for Shellfish. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Soya): Extract explicit allergen status for Soya. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Spelt): Extract explicit allergen status for Spelt. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Sulphur Dioxide/Sulphites): Extract explicit allergen status for Sulphur Dioxide/Sulphites. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Tree Nuts): Extract explicit allergen status for Tree Nuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Walnuts): Extract explicit allergen status for Walnuts. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Allergy Advise (Wheat): Extract explicit allergen status for Wheat. Distinguish contains, may contain and explicit absence; missing warning is not proof of absence.
Dietary & Lifestyle Claims: Explicit dietary/lifestyle suitability with qualifier; do not infer absence or certification from ingredients alone.
Product Awards Name: Name of an award granted to the exact product, not a brand award or nomination.
Preparation: Source-stated preparation steps; not invented recipes.
Storage: Explicit storage instructions and before/after-opening conditions.
Storage Type: Stated ambient/chilled/frozen storage classification; not inferred from product category alone.
Shelf Life Value: Declared shelf-life duration and units, with starting condition; not a best-before calendar date.
Max Temp °C Value: Stated upper storage temperature with context and unit.
Min Temp °C Value: Stated lower storage temperature with context and unit.
Storage and Usage Statements: Stated storage/use conditions, preserving after-opening instructions.
For Best Before: Explicit label wording or location for best-before date, not a guessed shelf life.
Safety Warnings: Source-stated safety warnings; preserve substantive restrictions without introducing new claims.
Cooking Guidelines: Explicit preparation/cooking guidance and relevant conditions; no invented method.
Recipe 1: Extract only explicitly supplied recipe associated with this product; distinguish recipe ingredients from product ingredients; do not generate a recipe.
Recipe 2: Extract only explicitly supplied recipe associated with this product; distinguish recipe ingredients from product ingredients; do not generate a recipe.
Recipe 3: Extract only explicitly supplied recipe associated with this product; distinguish recipe ingredients from product ingredients; do not generate a recipe.
Net/Drained Weight Value: Stated net or drained weight with original unit and label; retain both when stated for review.
Gross Weight Value: Stated gross packaged weight with unit; do not substitute net or drained weight.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Depth Value: Explicit product depth with unit and measurement scope; not height or width.
Size Value: Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack.
Net Content Value: Declared net content and unit for the selected pack; do not confuse serving size with total pack quantity.
Aerosol: Extract explicitly stated recycling or disposal designation for the Aerosol component of this pack; do not infer material or recyclability from appearance.
Bag: Extract explicitly stated recycling or disposal designation for the Bag component of this pack; do not infer material or recyclability from appearance.
Band: Extract explicitly stated recycling or disposal designation for the Band component of this pack; do not infer material or recyclability from appearance.
Base: Extract explicitly stated recycling or disposal designation for the Base component of this pack; do not infer material or recyclability from appearance.
Blister: Extract explicitly stated recycling or disposal designation for the Blister component of this pack; do not infer material or recyclability from appearance.
Booklet: Extract explicitly stated recycling or disposal designation for the Booklet component of this pack; do not infer material or recyclability from appearance.
Bottle: Extract explicitly stated recycling or disposal designation for the Bottle component of this pack; do not infer material or recyclability from appearance.
Box: Extract explicitly stated recycling or disposal designation for the Box component of this pack; do not infer material or recyclability from appearance.
Can: Extract explicitly stated recycling or disposal designation for the Can component of this pack; do not infer material or recyclability from appearance.
Cap: Extract explicitly stated recycling or disposal designation for the Cap component of this pack; do not infer material or recyclability from appearance.
Card: Extract explicitly stated recycling or disposal designation for the Card component of this pack; do not infer material or recyclability from appearance.
Carton: Extract explicitly stated recycling or disposal designation for the Carton component of this pack; do not infer material or recyclability from appearance.
Clip: Extract explicitly stated recycling or disposal designation for the Clip component of this pack; do not infer material or recyclability from appearance.
Closure: Extract explicitly stated recycling or disposal designation for the Closure component of this pack; do not infer material or recyclability from appearance.
Collar: Extract explicitly stated recycling or disposal designation for the Collar component of this pack; do not infer material or recyclability from appearance.
Cover: Extract explicitly stated recycling or disposal designation for the Cover component of this pack; do not infer material or recyclability from appearance.
Cup: Extract explicitly stated recycling or disposal designation for the Cup component of this pack; do not infer material or recyclability from appearance.
Film: Extract explicitly stated recycling or disposal designation for the Film component of this pack; do not infer material or recyclability from appearance.
Foil: Extract explicitly stated recycling or disposal designation for the Foil component of this pack; do not infer material or recyclability from appearance.
Handle/Hook: Extract explicitly stated recycling or disposal designation for the Handle/Hook component of this pack; do not infer material or recyclability from appearance.
Insert: Extract explicitly stated recycling or disposal designation for the Insert component of this pack; do not infer material or recyclability from appearance.
Jar: Extract explicitly stated recycling or disposal designation for the Jar component of this pack; do not infer material or recyclability from appearance.
Label - loose: Extract explicitly stated recycling or disposal designation for the Label - loose component of this pack; do not infer material or recyclability from appearance.
Label - glued: Extract explicitly stated recycling or disposal designation for the Label - glued component of this pack; do not infer material or recyclability from appearance.
Leaflet: Extract explicitly stated recycling or disposal designation for the Leaflet component of this pack; do not infer material or recyclability from appearance.
Lid: Extract explicitly stated recycling or disposal designation for the Lid component of this pack; do not infer material or recyclability from appearance.
Net: Extract explicitly stated recycling or disposal designation for the Net component of this pack; do not infer material or recyclability from appearance.
Packing: Extract explicitly stated recycling or disposal designation for the Packing component of this pack; do not infer material or recyclability from appearance.
Pad: Extract explicitly stated recycling or disposal designation for the Pad component of this pack; do not infer material or recyclability from appearance.
Paint cans: Extract explicitly stated recycling or disposal designation for the Paint cans component of this pack; do not infer material or recyclability from appearance.
Pot: Extract explicitly stated recycling or disposal designation for the Pot component of this pack; do not infer material or recyclability from appearance.
Pouch: Extract explicitly stated recycling or disposal designation for the Pouch component of this pack; do not infer material or recyclability from appearance.
Pump: Extract explicitly stated recycling or disposal designation for the Pump component of this pack; do not infer material or recyclability from appearance.
Sachet: Extract explicitly stated recycling or disposal designation for the Sachet component of this pack; do not infer material or recyclability from appearance.
Sleeve: Extract explicitly stated recycling or disposal designation for the Sleeve component of this pack; do not infer material or recyclability from appearance.
Tag: Extract explicitly stated recycling or disposal designation for the Tag component of this pack; do not infer material or recyclability from appearance.
Tape: Extract explicitly stated recycling or disposal designation for the Tape component of this pack; do not infer material or recyclability from appearance.
Tin: Extract explicitly stated recycling or disposal designation for the Tin component of this pack; do not infer material or recyclability from appearance.
Tissue: Extract explicitly stated recycling or disposal designation for the Tissue component of this pack; do not infer material or recyclability from appearance.
Tray: Extract explicitly stated recycling or disposal designation for the Tray component of this pack; do not infer material or recyclability from appearance.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Saudi Arabia (1/1) |
| P | Product Description | Text or raw list | Text; preserve workbook guidance | The baklava sweet is considered to bear excellent experience to turn a simple pa (1/1) |
| Q | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| S | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (0/1) |
| U | Search and Typos | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Y | Features | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Z | Flavour | Text or raw list | Text; preserve workbook guidance | Baklava Mix (1/1) |
| AA | Servings | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AB | Quantity Per Pack | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AC | 1 portion = | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AD | Portion per Pack | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AO | Ingredients | Text or raw list | Text; preserve workbook guidance | Sugar, Flour, Honey, Corn Flour, Rosewater, Ghee, Nuts, and Glucose. (1/1) |
| AP | Decaffeinated | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AQ | From Concentrate | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AR | Colours | Raw label(s) | Multiple DDF IDs |  (0/1) |
| AS | Preservatives | Raw label(s) | Multiple DDF IDs |  (0/1) |
| AT | Antioxidants | Raw label(s) | Multiple DDF IDs |  (0/1) |
| AU | Sweeteners | Raw label(s) | Multiple DDF IDs |  (0/1) |
| AV | Emulsifiers, Stabilisers, Thickeners and Gelling Agents | Raw label(s) | Multiple DDF IDs |  (0/1) |
| AW | Others | Raw label(s) | Multiple DDF IDs |  (0/1) |
| AX | Nutrient Portion size | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AY | Nutrient Type | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AZ | Nutrient Energy (kcal) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BA | Nutrient Fat (g) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BB | Nutrient of which cholesterol (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BC | Nutrient Energy (kJ) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BD | Nutrient of which polyols (g) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BE | Nutrient of which sugars (g) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BF | Nutrient of which starch (g) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BG | Nutrient of which saturates (g) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BH | Nutrient of which polyunsaturates (g) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BI | Nutrient of which mono-unsaturates (g) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BJ | Nutrient of which trans (g) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BK | Nutrient Iron (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BL | Nutrient Magnesium (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BM | Nutrient Zinc (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BN | Nutrient Copper (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BO | Nutrient Manganese (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BP | Nutrient Fluoride (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BQ | Nutrient Selenium (µg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BR | Nutrient Chromium (µg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BS | Nutrient Molybdenum (µg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BT | Nutrient Iodine (µg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BU | Nutrient Salt Equivalent (g) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BV | Nutrient Protein | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BW | Nutrient Carbohydrates | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BX | Nutrient Fibre | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BY | Nutrient Vitamin A (µg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BZ | Nutrient Vitamin D (µg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CA | Nutrient Vitamin K (µg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CB | Nutrient Riboflavin (B2) (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CC | Nutrient Vitamin C (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CD | Nutrient Thiamin (B1) (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CE | Nutrient Niacin (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CF | Nutrient Vitamin B6 (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CG | Nutrient Potassium (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CH | Nutrient Calcium (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CI | Nutrient Phosphorus (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CJ | Nutrient Pantothenic acid (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CK | Nutrient Biotin (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CL | Nutrient Sodium | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CM | Nutrient Vitamin E (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CN | Nutrient Biotin (µg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CO | Nutrient Chloride (mg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CP | Nutrient Folic Acid (µg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CQ | Nutrient Vitamin B12 (µg) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CR | Nutrient Salt | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CS | Nutritional Claims | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CT | Allergy Advise (Almonds) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CU | Allergy Advise (Barley) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CV | Allergy Advise (Brazil Nuts) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CW | Allergy Advise (Carrot) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CX | Allergy Advise (Cashew Nuts) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CY | Allergy Advise (Celeriac) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CZ | Allergy Advise (Celery) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DA | Allergy Advise (Cereals Containing Gluten) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DB | Allergy Advise (Cocoa) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DC | Allergy Advise (Coconut) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DD | Allergy Advise (Coriander) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DE | Allergy Advise (Corn (Maize)) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DF | Allergy Advise (Crustaceans) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DG | Allergy Advise (Dairy) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DH | Allergy Advise (Eggs) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DI | Allergy Advise (Fish) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DJ | Allergy Advise (Gluten) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DK | Allergy Advise (Hazelnuts) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DL | Allergy Advise (Kamut) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DM | Allergy Advise (Lactose) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DN | Allergy Advise (Lupin) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DO | Allergy Advise (Macadamia Nut) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DP | Allergy Advise (Milk) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DQ | Allergy Advise (Molluscs) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DR | Allergy Advise (Mustard) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DS | Allergy Advise (Nuts) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DT | Allergy Advise (Oats) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DU | Allergy Advise (Peanuts) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DV | Allergy Advise (Pecan Nuts) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DW | Allergy Advise (Pine Nuts & Pine Kernels) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DX | Allergy Advise (Pistachio Nuts) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DY | Allergy Advise (Pod Fruits) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DZ | Allergy Advise (Queensland Nut) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EA | Allergy Advise (Rye) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EB | Allergy Advise (Seafood) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EC | Allergy Advise (Sesame) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| ED | Allergy Advise (Shellfish) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EE | Allergy Advise (Soya) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EF | Allergy Advise (Spelt) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EG | Allergy Advise (Sulphur Dioxide/Sulphites) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EH | Allergy Advise (Tree Nuts) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EI | Allergy Advise (Walnuts) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EJ | Allergy Advise (Wheat) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EK | Dietary & Lifestyle Claims | Raw label(s) | Multiple DDF IDs |  (0/1) |
| EL | Product Awards Name | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EP | Preparation | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EQ | Storage | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| ER | Storage Type | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| ET | Shelf Life Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| EV | Max Temp °C Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| EX | Min Temp °C Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| EY | Storage and Usage Statements | Raw label(s) | Multiple DDF IDs |  (0/1) |
| EZ | For Best Before | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| FA | Safety Warnings | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| FB | Cooking Guidelines | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| FC | Recipe 1 | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| FD | Recipe 2 | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| FE | Recipe 3 | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| FG | Net/Drained Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| FI | Gross Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| FK | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| FM | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| FO | Depth Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| FQ | Size Value | Number + source unit/context | Numeric field; paired unit where defined | 600 (1/1) |
| FS | Net Content Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| FW | Aerosol | Raw label(s) | Multiple DDF IDs |  (0/1) |
| FX | Bag | Raw label(s) | Multiple DDF IDs |  (0/1) |
| FY | Band | Raw label(s) | Multiple DDF IDs |  (0/1) |
| FZ | Base | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GA | Blister | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GB | Booklet | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GC | Bottle | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GD | Box | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GE | Can | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GF | Cap | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GG | Card | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GH | Carton | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GI | Clip | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GJ | Closure | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GK | Collar | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GL | Cover | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GM | Cup | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GN | Film | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GO | Foil | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GP | Handle/Hook | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GQ | Insert | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GR | Jar | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GS | Label - loose | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GT | Label - glued | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GU | Leaflet | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GV | Lid | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GW | Net | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GX | Packing | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GY | Pad | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GZ | Paint cans | Raw label(s) | Multiple DDF IDs |  (0/1) |
| HA | Pot | Raw label(s) | Multiple DDF IDs |  (0/1) |
| HB | Pouch | Raw label(s) | Multiple DDF IDs |  (0/1) |
| HC | Pump | Raw label(s) | Multiple DDF IDs |  (0/1) |
| HD | Sachet | Raw label(s) | Multiple DDF IDs |  (0/1) |
| HE | Sleeve | Raw label(s) | Multiple DDF IDs |  (0/1) |
| HF | Tag | Raw label(s) | Multiple DDF IDs |  (0/1) |
| HG | Tape | Raw label(s) | Multiple DDF IDs |  (0/1) |
| HH | Tin | Raw label(s) | Multiple DDF IDs |  (0/1) |
| HI | Tissue | Raw label(s) | Multiple DDF IDs |  (0/1) |
| HJ | Tray | Raw label(s) | Multiple DDF IDs |  (0/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Assortment Name + Bakery Type + Pack Format + Net Quantity.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Assorted pastries may have different fillings and ingredient statements; do not infer equal proportions or identical nutrition.

Fields requiring further interpretation or policy review:
| Field | Status |
| --- | --- |
| Search and Typos | policy review |

## 9. Research references
- https://www.waitrose.com/ecom/products/no1-baklava-selection/910560-847884-847885 — Retailer product page; Ingredients include constituent ingredients, percentages and allergens; best-before date is on pack, not a fixed shelf life.
- https://shop.natuf.com/products/baklava-classic-assortment-new — Manufacturer product page; Assortment title and ingredients section; do not assume uniform nutrition across individual pieces.
- https://www.fda.gov/food/nutrition-facts-label/serving-size-nutrition-facts-label — Regulatory guide; Serving size and per-container declarations differ; use exact label basis. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 173 fields drafted |
| Product title | Proposed |
| Generic / policy review fields | 1 |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
