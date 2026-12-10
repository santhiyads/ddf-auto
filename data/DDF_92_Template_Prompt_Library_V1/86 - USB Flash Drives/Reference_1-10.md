# USB Flash Drives — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/USB Flash Drives.xlsx`; Template version: 24.

Columns: **82**; AI-enabled: **24**; automatic: 7; rules: 15; excluded: 36; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 619659211103 | SanDisk Ultra Luxe USB 3.2 1TB Flash Drive 400MB/S SDCZ74-1T00-G46 |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.sdcard.org/consumers/about-sd-memory-card-choices/speed-class-standards-for-video-recording/) | Industry standard guide | Speed classes describe minimum sequential access performance under specified conditions, not advertised peak read speed. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Peak read speed does not prove write speed; USB Type-A/C is connector and USB 3.x is protocol.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Product Type | Product type; category | Actual product type/technology for selected SKU; don't force DDF labels. |
| Q | Design | Design; construction | Stated product design/form factor, not guessed colour or marketing adjective alone. |
| R | Interface | Interface; connection | Stated connector/bus/interface and generation, distinguishing physical connector from protocol. |
| S | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Z | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| AA | Storage Capacity | Capacity; storage size | Selected SKU's nominal storage capacity and unit; not usable capacity or max supported capacity. |
| AB | Features | Features; highlights; specs | Distinct source-supported features of this exact product, retaining component and conditions. |
| AC | Maximum Read Speed | Read speed; sequential read | Stated maximum or up-to read performance, with original units and conditions. |
| AD | Maximum Write Speed | Write speed; sequential write | Stated maximum or up-to write performance, with original units and conditions; do not infer from read speed. |
| AE | Resistance | IP rating; resistance | Stated protection capability and rating with test conditions; not broad rugged marketing alone. |
| AF | Compatibility | Compatible with; supported devices | Explicit supported devices/platforms/models and restrictions; physical fit does not prove every function works. |
| AG | Supported Video Formats | Supported Video Formats; relevant technical specification | Extract explicitly labelled Supported Video Formats for the exact product in the Feature context; preserve original value, qualifiers and units; null if ambiguous. |
| AH | Operating Temperature | Operating temperature range | Stated operating temperature range with original unit; not storage or charging temperature. |
| AI | Non-operating Temperature | Non-operating temperature | Stated temperature range when not operating, retaining context and unit. |
| AJ | Storage Temperature | Storage temperature range | Stated storage temperature range with original unit; not operating range. |
| AL | Width Value [AL] | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AN | Length Value [AN] | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AP | Height Value [AP] | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AR | Weight Value [AR] | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |
| AT | Width Value [AT] | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AV | Length Value [AV] | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AX | Height Value [AX] | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AZ | Weight Value [AZ] | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Maximum Read Speed, Maximum Write Speed, Interface] Peak read speed does not prove write speed; USB Type-A/C is connector and USB 3.x is protocol.
[Storage Capacity] Exact SKU capacity and physical format matter; SD/microSD and SDHC/SDXC differ. Adapter does not change card format.
[Maximum Read Speed, Maximum Write Speed] UHS bus generation, minimum sustained class, maximum sequential read/write and theoretical interface speed differ. Preserve MB/s vs Mb/s and direction.
[Interface] USB-C/A describes physical connector; USB generation describes protocol. SATA, NVMe and USB are distinct layers.
[Compatibility] Factory format and supported formats differ. A write-protect switch on an SD adapter is not built into microSD.
[Resistance, Operating Temperature, Storage Temperature] Keep exact protection/test standard and operating/non-operating limits.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Product Type: Actual product type/technology for selected SKU; don't force DDF labels.
Design: Stated product design/form factor, not guessed colour or marketing adjective alone.
Interface: Stated connector/bus/interface and generation, distinguishing physical connector from protocol.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Storage Capacity: Selected SKU's nominal storage capacity and unit; not usable capacity or max supported capacity.
Features: Distinct source-supported features of this exact product, retaining component and conditions.
Maximum Read Speed: Stated maximum or up-to read performance, with original units and conditions.
Maximum Write Speed: Stated maximum or up-to write performance, with original units and conditions; do not infer from read speed.
Resistance: Stated protection capability and rating with test conditions; not broad rugged marketing alone.
Compatibility: Explicit supported devices/platforms/models and restrictions; physical fit does not prove every function works.
Supported Video Formats: Extract explicitly labelled Supported Video Formats for the exact product in the Feature context; preserve original value, qualifiers and units; null if ambiguous.
Operating Temperature: Stated operating temperature range with original unit; not storage or charging temperature.
Non-operating Temperature: Stated temperature range when not operating, retaining context and unit.
Storage Temperature: Stated storage temperature range with original unit; not operating range.
Width Value [AL]: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value [AN]: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value [AP]: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value [AR]: Product net weight with original unit and component scope; exclude shipping or gross weight.
Width Value [AT]: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value [AV]: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value [AX]: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value [AZ]: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | United States of America (1/1) |
| P | Product Type | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Q | Design | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| R | Interface | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| S | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Z | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (1/1) |
| AA | Storage Capacity | Text or raw list | Text; preserve workbook guidance | 1TB (1/1) |
| AB | Features | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AC | Maximum Read Speed | Text or raw list | Text; preserve workbook guidance | 400MB/S (1/1) |
| AD | Maximum Write Speed | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AE | Resistance | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AF | Compatibility | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AG | Supported Video Formats | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AH | Operating Temperature | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AI | Non-operating Temperature | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AJ | Storage Temperature | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AL | Width Value [AL] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AN | Length Value [AN] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AP | Height Value [AP] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AR | Weight Value [AR] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AT | Width Value [AT] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AV | Length Value [AV] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AX | Height Value [AX] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AZ | Weight Value [AZ] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + USB Interface + Capacity + Flash Drive Type + Speed + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Peak read speed does not prove write speed; USB Type-A/C is connector and USB 3.x is protocol.

Fields requiring further interpretation or policy review:
| Field | Status |
| --- | --- |
| Supported Video Formats | generic fallback; review |

## 9. Research references
- https://www.sdcard.org/consumers/about-sd-memory-card-choices/speed-class-standards-for-video-recording/ — Industry standard guide; Speed classes describe minimum sequential access performance under specified conditions, not advertised peak read speed. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Related-category web guidance only |
| Domain tips | Draft |
| Context-aware instructions | 24 fields drafted |
| Product title | Proposed |
| Generic / policy review fields | 1 |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
