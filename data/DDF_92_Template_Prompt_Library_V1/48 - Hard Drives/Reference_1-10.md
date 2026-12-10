# Hard Drives — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Hard Drives.xlsx`; Template version: 24.

Columns: **87**; AI-enabled: **29**; automatic: 7; rules: 15; excluded: 36; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 619659208998 | SanDisk Extreme Portable SSD 8TB External USB-C SDSSDE61-8T00-G25 Black |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.sandisk.com/en-in/products/ssd/external-ssd/portable-ssd-sandisk-extreme-usb-3-2?sku=SDSSDE61-8T00-IN25) | Manufacturer product page | Capacity-specific selected SKU, up-to read and write speeds are separate; SSD technology differs from HDD. |
| [2](https://www.sdcard.org/consumers/about-sd-memory-card-choices/speed-class-standards-for-video-recording/) | Industry standard guide | Speed classes describe minimum sequential access performance under specified conditions, not advertised peak read speed. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: An SSD sold in a hard-drive category is not an HDD; do not fabricate RPM or rotational technology.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| S | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| X | Storage Capacity | Capacity; storage size | Selected SKU's nominal storage capacity and unit; not usable capacity or max supported capacity. |
| Y | Features | Features; highlights; specs | Distinct source-supported features of this exact product, retaining component and conditions. |
| Z | Maximum Read Speed | Read speed; sequential read | Stated maximum or up-to read performance, with original units and conditions. |
| AA | Maximum Write Speed | Write speed; sequential write | Stated maximum or up-to write performance, with original units and conditions; do not infer from read speed. |
| AB | Pre-Format | Preformatted; factory format | Stated factory formatting, not every supported file system. |
| AC | Encryption | Encryption; security | Explicit encryption method or support; password protection alone does not establish hardware encryption. |
| AD | Internal Interface | Internal interface; storage interface | Stated internal storage interface and generation, not external enclosure port. |
| AE | Type | Product type; technical specifications | Explicit relevant product classification; preserve independent supported characteristics for mapping rather than forcing a dropdown. |
| AF | Rotational Speed | Spindle speed; RPM | Explicit HDD spindle speed with units; SSD does not have a spindle. |
| AG | Form Factor | Form factor; physical format | Exact physical format, not storage technology or capacity. |
| AH | Cache Memory | Cache; buffer | Stated cache/buffer capacity with unit; not total storage or system RAM. |
| AI | Security Features | Security Features; relevant technical specification | Extract explicitly labelled Security Features for the exact product in the External Enclosure context; preserve original value, qualifiers and units; null if ambiguous. |
| AJ | Bus Power | Bus Power; relevant technical specification | Extract explicitly labelled Bus Power for the exact product in the External Enclosure context; preserve original value, qualifiers and units; null if ambiguous. |
| AK | Material | Material; composition | Stated construction material; retain component and percentages; distinguish coating and finish. |
| AL | Environmental Resistance | Environmental Resistance; relevant technical specification | Extract explicitly labelled Environmental Resistance for the exact product in the External Enclosure context; preserve original value, qualifiers and units; null if ambiguous. |
| AM | Green Certifications | Green Certifications; relevant technical specification | Extract explicitly labelled Green Certifications for the exact product in the External Enclosure context; preserve original value, qualifiers and units; null if ambiguous. |
| AN | Operating Temperature | Operating temperature range | Stated operating temperature range with original unit; not storage or charging temperature. |
| AO | Storage Temperature | Storage temperature range | Stated storage temperature range with original unit; not operating range. |
| AR | Width Value [AR] | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AT | Length Value [AT] | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| AV | Height Value [AV] | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AX | Weight Value [AX] | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |
| AZ | Width Value [AZ] | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| BB | Length Value [BB] | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| BD | Height Value [BD] | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| BF | Weight Value [BF] | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Storage Capacity, Rotational Speed] An SSD sold in a hard-drive category is not an HDD; do not fabricate RPM or rotational technology.
[Storage Capacity, Form Factor] Exact SKU capacity and physical format matter; SD/microSD and SDHC/SDXC differ. Adapter does not change card format.
[Maximum Read Speed, Maximum Write Speed] UHS bus generation, minimum sustained class, maximum sequential read/write and theoretical interface speed differ. Preserve MB/s vs Mb/s and direction.
[Internal Interface] USB-C/A describes physical connector; USB generation describes protocol. SATA, NVMe and USB are distinct layers.
[Rotational Speed, Cache Memory] SSD has no spindle RPM; cache and capacity are separate.
[Pre-Format] Factory format and supported formats differ. A write-protect switch on an SD adapter is not built into microSD.
[Operating Temperature, Storage Temperature] Keep exact protection/test standard and operating/non-operating limits.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Storage Capacity: Selected SKU's nominal storage capacity and unit; not usable capacity or max supported capacity.
Features: Distinct source-supported features of this exact product, retaining component and conditions.
Maximum Read Speed: Stated maximum or up-to read performance, with original units and conditions.
Maximum Write Speed: Stated maximum or up-to write performance, with original units and conditions; do not infer from read speed.
Pre-Format: Stated factory formatting, not every supported file system.
Encryption: Explicit encryption method or support; password protection alone does not establish hardware encryption.
Internal Interface: Stated internal storage interface and generation, not external enclosure port.
Type: Explicit relevant product classification; preserve independent supported characteristics for mapping rather than forcing a dropdown.
Rotational Speed: Explicit HDD spindle speed with units; SSD does not have a spindle.
Form Factor: Exact physical format, not storage technology or capacity.
Cache Memory: Stated cache/buffer capacity with unit; not total storage or system RAM.
Security Features: Extract explicitly labelled Security Features for the exact product in the External Enclosure context; preserve original value, qualifiers and units; null if ambiguous.
Bus Power: Extract explicitly labelled Bus Power for the exact product in the External Enclosure context; preserve original value, qualifiers and units; null if ambiguous.
Material: Stated construction material; retain component and percentages; distinguish coating and finish.
Environmental Resistance: Extract explicitly labelled Environmental Resistance for the exact product in the External Enclosure context; preserve original value, qualifiers and units; null if ambiguous.
Green Certifications: Extract explicitly labelled Green Certifications for the exact product in the External Enclosure context; preserve original value, qualifiers and units; null if ambiguous.
Operating Temperature: Stated operating temperature range with original unit; not storage or charging temperature.
Storage Temperature: Stated storage temperature range with original unit; not operating range.
Width Value [AR]: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value [AT]: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value [AV]: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value [AX]: Product net weight with original unit and component scope; exclude shipping or gross weight.
Width Value [AZ]: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value [BB]: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value [BD]: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value [BF]: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | United States of America (1/1) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| S | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (1/1) |
| X | Storage Capacity | Text or raw list | Text; preserve workbook guidance | 8TB (1/1) |
| Y | Features | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Z | Maximum Read Speed | Text or raw list | Text; preserve workbook guidance | 1050MB/S (1/1) |
| AA | Maximum Write Speed | Text or raw list | Text; preserve workbook guidance | 1000MB/S (1/1) |
| AB | Pre-Format | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AC | Encryption | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AD | Internal Interface | Text or raw list | Text; preserve workbook guidance | USB 3.2 Gen 2 (1/1) |
| AE | Type | Text or raw list | Text; preserve workbook guidance | SSD (1/1) |
| AF | Rotational Speed | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AG | Form Factor | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AH | Cache Memory | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AI | Security Features | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AJ | Bus Power | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AK | Material | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AL | Environmental Resistance | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AM | Green Certifications | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AN | Operating Temperature | Text or raw list | Text; preserve workbook guidance | 0°C to 45°C (1/1) |
| AO | Storage Temperature | Text or raw list | Text; preserve workbook guidance | Storage Temperature : -25°C to 85°C (1/1) |
| AR | Width Value [AR] | Number + source unit/context | Numeric field; paired unit where defined | 0.35 (1/1) |
| AT | Length Value [AT] | Number + source unit/context | Numeric field; paired unit where defined | 2.07 (1/1) |
| AV | Height Value [AV] | Number + source unit/context | Numeric field; paired unit where defined | 3.97 (1/1) |
| AX | Weight Value [AX] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AZ | Width Value [AZ] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BB | Length Value [BB] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BD | Height Value [BD] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BF | Weight Value [BF] | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Storage Technology + Capacity + Interface + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- An SSD sold in a hard-drive category is not an HDD; do not fabricate RPM or rotational technology.

Fields requiring further interpretation or policy review:
| Field | Status |
| --- | --- |
| Security Features | generic fallback; review |
| Bus Power | generic fallback; review |
| Environmental Resistance | generic fallback; review |
| Green Certifications | generic fallback; review |

## 9. Research references
- https://www.sandisk.com/en-in/products/ssd/external-ssd/portable-ssd-sandisk-extreme-usb-3-2?sku=SDSSDE61-8T00-IN25 — Manufacturer product page; Capacity-specific selected SKU, up-to read and write speeds are separate; SSD technology differs from HDD.
- https://www.sdcard.org/consumers/about-sd-memory-card-choices/speed-class-standards-for-video-recording/ — Industry standard guide; Speed classes describe minimum sequential access performance under specified conditions, not advertised peak read speed. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 29 fields drafted |
| Product title | Proposed |
| Generic / policy review fields | 4 |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
