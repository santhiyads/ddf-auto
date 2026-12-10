# Flash Memory Cards — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Flash Memory Cards.xlsx`; Template version: 23.

Columns: **82**; AI-enabled: **28**; automatic: 7; rules: 12; excluded: 35; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 619659209049 | SanDisk Extreme Micro SD Card 2TB 240MB/S SDSQXAV-2T00-GN6MN Red/Yellow |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.sdcard.org/consumers/about-sd-memory-card-choices/speed-class-standards-for-video-recording/) | Industry standard guide | Speed classes describe minimum sequential access performance under specified conditions, not advertised peak read speed. |

Category-specific interpretation: A microSDXC card with SD adapter remains microSDXC. V30 and U3 are minimum write classes, not peak read speed.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| S | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| X | Card Type | Card format; form factor | Exact memory card format and generation, not adapter type or speed class. |
| Y | Storage Capacity | Capacity; storage size | Selected SKU's nominal storage capacity and unit; not usable capacity or max supported capacity. |
| Z | Bus Type | Bus interface; UHS | Stated bus architecture/generation; not performance class. |
| AA | Speed Class | Speed Class; V class; speed rating | Explicit speed class label, retaining each named rating; not peak read speed. |
| AB | UHS Speed Class | UHS Speed Class | Explicit UHS speed class, not UHS bus generation. |
| AC | Speed (X-rating) | Speed multiplier; X rating | Explicit X-rating as stated; do not derive from read/write speed unless source states it. |
| AD | Ultra Direct Memory Access | UDMA mode | Explicit UDMA support/mode, not USB or UHS generation. |
| AE | Bus Interface Speed | Bus speed; interface rate | Stated theoretical/interface transfer rate and unit; not measured sequential read speed. |
| AF | Data Transfer | Transfer speed; sequential speed | Stated read/write transfer rates with direction and test conditions; do not combine into one speed. |
| AG | Durability | Durability; test rating | Stated durability tests/ratings and conditions, not unsupported lifespan assumptions. |
| AH | Operating Temperature | Operating temperature range | Stated operating temperature range with original unit; not storage or charging temperature. |
| AI | Storage Temperature | Storage temperature range | Stated storage temperature range with original unit; not operating range. |
| AJ | Error Correction | ECC; error correction | Stated error-correction feature; not implied by flash storage technology. |
| AK | Built-in Write-Protect Switch | Write protect switch | Explicit write-protect control on product itself; not an included adapter's switch. |
| AL | Wireless Capability | Wireless support | Explicit wireless capability and standard; compatibility alone does not establish built-in radio. |
| AM | File System | File system; formatting | Stated factory file system or supported file systems, retaining distinction. |
| AN | RoHS Compliant | RoHS; compliance | Explicit RoHS claim for selected model; do not assume from market location. |
| AP | Width Value [AP] | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AR | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| AT | Height Value [AT] | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AV | Weight Value [AV] | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |
| AX | Width Value [AX] | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AZ | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| BB | Height Value [BB] | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| BD | Weight Value [BD] | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Card Type, Speed Class, UHS Speed Class] A microSDXC card with SD adapter remains microSDXC. V30 and U3 are minimum write classes, not peak read speed.
[Storage Capacity, Card Type] Exact SKU capacity and physical format matter; SD/microSD and SDHC/SDXC differ. Adapter does not change card format.
[Speed Class, UHS Speed Class, Bus Type, Bus Interface Speed, Data Transfer] UHS bus generation, minimum sustained class, maximum sequential read/write and theoretical interface speed differ. Preserve MB/s vs Mb/s and direction.
[File System, Built-in Write-Protect Switch] Factory format and supported formats differ. A write-protect switch on an SD adapter is not built into microSD.
[Durability, Operating Temperature, Storage Temperature] Keep exact protection/test standard and operating/non-operating limits.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Card Type: Exact memory card format and generation, not adapter type or speed class.
Storage Capacity: Selected SKU's nominal storage capacity and unit; not usable capacity or max supported capacity.
Bus Type: Stated bus architecture/generation; not performance class.
Speed Class: Explicit speed class label, retaining each named rating; not peak read speed.
UHS Speed Class: Explicit UHS speed class, not UHS bus generation.
Speed (X-rating): Explicit X-rating as stated; do not derive from read/write speed unless source states it.
Ultra Direct Memory Access: Explicit UDMA support/mode, not USB or UHS generation.
Bus Interface Speed: Stated theoretical/interface transfer rate and unit; not measured sequential read speed.
Data Transfer: Stated read/write transfer rates with direction and test conditions; do not combine into one speed.
Durability: Stated durability tests/ratings and conditions, not unsupported lifespan assumptions.
Operating Temperature: Stated operating temperature range with original unit; not storage or charging temperature.
Storage Temperature: Stated storage temperature range with original unit; not operating range.
Error Correction: Stated error-correction feature; not implied by flash storage technology.
Built-in Write-Protect Switch: Explicit write-protect control on product itself; not an included adapter's switch.
Wireless Capability: Explicit wireless capability and standard; compatibility alone does not establish built-in radio.
File System: Stated factory file system or supported file systems, retaining distinction.
RoHS Compliant: Explicit RoHS claim for selected model; do not assume from market location.
Width Value [AP]: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Lenght Value: Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width.
Height Value [AT]: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value [AV]: Product net weight with original unit and component scope; exclude shipping or gross weight.
Width Value [AX]: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value [BB]: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value [BD]: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | United States of America (1/1) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| S | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (1/1) |
| X | Card Type | Text or raw list | Text; preserve workbook guidance | microSDXC (1/1) |
| Y | Storage Capacity | Text or raw list | Text; preserve workbook guidance | 2TB (1/1) |
| Z | Bus Type | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AA | Speed Class | Text or raw list | Text; preserve workbook guidance | 240 megabytes per second (1/1) |
| AB | UHS Speed Class | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AC | Speed (X-rating) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AD | Ultra Direct Memory Access | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AE | Bus Interface Speed | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AF | Data Transfer | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AG | Durability | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AH | Operating Temperature | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AI | Storage Temperature | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AJ | Error Correction | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AK | Built-in Write-Protect Switch | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AL | Wireless Capability | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AM | File System | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AN | RoHS Compliant | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AP | Width Value [AP] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AR | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AT | Height Value [AT] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AV | Weight Value [AV] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AX | Width Value [AX] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AZ | Length Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BB | Height Value [BB] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BD | Weight Value [BD] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Card Format + Capacity + Speed/Class + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- A microSDXC card with SD adapter remains microSDXC. V30 and U3 are minimum write classes, not peak read speed.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.sdcard.org/consumers/about-sd-memory-card-choices/speed-class-standards-for-video-recording/ — Industry standard guide; Speed classes describe minimum sequential access performance under specified conditions, not advertised peak read speed.

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 28 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
