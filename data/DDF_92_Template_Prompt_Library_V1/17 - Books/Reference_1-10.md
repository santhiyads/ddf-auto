# Books — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Books.xlsx`; Template version: 22.

Columns: **70**; AI-enabled: **20**; automatic: 7; rules: 15; excluded: 28; sample rows: 5. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 9780008435769 | The Maid By Nita Prose |
| 5 | 9781785043673 | Surrounded By Narcissists By Thomas Erikson |
| 6 | 9780008379292 | The Guilty Couple By C.L. Taylor |
| 7 | 9780241992388 | The Bullet That Missed By Richard Osman |
| 8 | 9781405945394 | Again, Rachel By Marian Keyes |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.penguinrandomhouse.com/books/670251/the-maid-a-gma-book-club-pick-by-nita-prose/hardcover/) | Publisher product page | ISBN and selected edition/format differ across hardcover and paperback; distinguish author, publisher and endorsements. |
| [2](https://www.penguinrandomhouseretail.com/book/?isbn=9780593510841) | Publisher edition page | The large-print edition has its own ISBN, publication date, page count and publisher imprint; do not combine editions. |
| [3](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [4](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: ISBN identifies a particular edition; do not copy page count, binding, publisher or language from another ISBN. Do not invent brand.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| U | Author | Author; written by | Named author(s) for this edition; distinguish editor, translator and illustrator roles. |
| V | Type of Book | Category; subject; genre | Stated book classification for this edition. |
| W | Book Format | Binding; format; edition | Selected publication format (binding/digital/audio), not available alternatives. |
| X | Book Language | Language; edition language | Language of the selected edition, not author nationality. |
| Y | Book Series | Series; volume | Official series and volume if stated; not publisher name. |
| Z | Condition | Condition | Explicit item condition; do not assume new from catalogue placement. |
| AB | Paperback Value | Pages; paperback details | Only fill the stated paperback-related measure when row guidance confirms meaning; do not infer from another edition. |
| AC | Publisher | Publisher; imprint | Named publisher/imprint of the selected ISBN, not bookseller. |
| AD | Award Winning | Award; winner | Named award of this book and status supported by source; distinguish nominated from won. |
| AE | Children's Books Age Range | Reading age; interest age | Stated intended reader age range; not school grade inferred from title. |
| AF | Children's Book Type | Children's category; format | Explicit children's book type/category, not assumed from cover. |
| AR | Net/Drained Weight Value | Net weight; drained weight | Stated net or drained weight with original unit and label; retain both when stated for review. |
| AT | Gross Weight Value | Gross weight; packaged weight | Stated gross packaged weight with unit; do not substitute net or drained weight. |
| AV | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AX | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AZ | Depth Value | Dimensions; depth | Explicit product depth with unit and measurement scope; not height or width. |
| BB | Size Value | Net content; size; capacity | Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack. |
| BD | Net Content Value | Net content; net quantity | Declared net content and unit for the selected pack; do not confuse serving size with total pack quantity. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Author, Publisher, Book Format, Paperback Value, Book Language] ISBN identifies a particular edition; do not copy page count, binding, publisher or language from another ISBN. Do not invent brand.
[Width Value, Height Value] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Author: Named author(s) for this edition; distinguish editor, translator and illustrator roles.
Type of Book: Stated book classification for this edition.
Book Format: Selected publication format (binding/digital/audio), not available alternatives.
Book Language: Language of the selected edition, not author nationality.
Book Series: Official series and volume if stated; not publisher name.
Condition: Explicit item condition; do not assume new from catalogue placement.
Paperback Value: Only fill the stated paperback-related measure when row guidance confirms meaning; do not infer from another edition.
Publisher: Named publisher/imprint of the selected ISBN, not bookseller.
Award Winning: Named award of this book and status supported by source; distinguish nominated from won.
Children's Books Age Range: Stated intended reader age range; not school grade inferred from title.
Children's Book Type: Explicit children's book type/category, not assumed from cover.
Net/Drained Weight Value: Stated net or drained weight with original unit and label; retain both when stated for review.
Gross Weight Value: Stated gross packaged weight with unit; do not substitute net or drained weight.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Depth Value: Explicit product depth with unit and measurement scope; not height or width.
Size Value: Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack.
Net Content Value: Declared net content and unit for the selected pack; do not confuse serving size with total pack quantity.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | United Kingdom of Great Britain and Northern Ireland (5/5) |
| P | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (5/5) |
| U | Author | Text or raw list | Text; preserve workbook guidance | Nita Prose; Thomas Erikson; C.L. Taylor (5/5) |
| V | Type of Book | Raw label(s) | DDF ID (check allowed code sheet) | Mystery, Thriller & Suspense; Self-Help; Contemporary Literature & Fiction (5/5) |
| W | Book Format | Raw label(s) | DDF ID (check allowed code sheet) | Paperback (5/5) |
| X | Book Language | Raw label(s) | Multiple DDF IDs | English (5/5) |
| Y | Book Series | Text or raw list | Text; preserve workbook guidance |  (0/5) |
| Z | Condition | Raw label(s) | DDF ID (check allowed code sheet) | New (5/5) |
| AB | Paperback Value | Number + source unit/context | Numeric field; paired unit where defined | 352; 320; 432 (5/5) |
| AC | Publisher | Text or raw list | Text; preserve workbook guidance | HarperCollins Publishers; Vermilion; HarperCollins (5/5) |
| AD | Award Winning | Text or raw list | Text; preserve workbook guidance |  (0/5) |
| AE | Children's Books Age Range | Raw label(s) | DDF ID (check allowed code sheet) |  (0/5) |
| AF | Children's Book Type | Raw label(s) | Multiple DDF IDs |  (0/5) |
| AR | Net/Drained Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/5) |
| AT | Gross Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/5) |
| AV | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/5) |
| AX | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/5) |
| AZ | Depth Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/5) |
| BB | Size Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/5) |
| BD | Net Content Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/5) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Book Title + By + Author + Edition/Format (when distinguishing).
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- ISBN identifies a particular edition; do not copy page count, binding, publisher or language from another ISBN. Do not invent brand.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.penguinrandomhouse.com/books/670251/the-maid-a-gma-book-club-pick-by-nita-prose/hardcover/ — Publisher product page; ISBN and selected edition/format differ across hardcover and paperback; distinguish author, publisher and endorsements.
- https://www.penguinrandomhouseretail.com/book/?isbn=9780593510841 — Publisher edition page; The large-print edition has its own ISBN, publication date, page count and publisher imprint; do not combine editions.
- https://support.apple.com/en-in/120548 — Manufacturer support; Package charger inclusion varies by region; compatible adapters are not necessarily included. (related-category reference)
- https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter — Manufacturer product page; Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 20 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
