# Multimedia Projectors — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Multimedia Projectors.xlsx`; Template version: 8.

Columns: **96**; AI-enabled: **48**; automatic: 7; rules: 8; excluded: 33; sample rows: 3. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 3803014102503 | Merlin Smart Android Portable HD Projector 410250 White |
| 5 | 3803014102497 | Merlin Pocket Sized Ultra Mini Wireless Projector 410249 Gray |
| 6 | 3803014102510 | Merlin Ultracast Short Throw Projector 631940 Black |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://support.apple.com/en-in/105099) | Manufacturer technical guide | USB-C connector roles and supported capabilities differ; compatibility needs exact model. |
| [2](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [3](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Native resolution differs from supported 4K input; ANSI lumens and LED lumens not interchangeable. Light-source lifespan is not battery runtime.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Type | Product type; technical specifications | Explicit relevant product classification; preserve independent supported characteristics for mapping rather than forcing a dropdown. |
| X | Size and Number | Size and Number; relevant technical specification | Extract explicitly labelled Size and Number for the exact product in the Panel context; preserve original value, qualifiers and units; null if ambiguous. |
| Y | Aspect Ratio | Aspect Ratio; relevant technical specification | Extract explicitly labelled Aspect Ratio for the exact product in the Panel context; preserve original value, qualifiers and units; null if ambiguous. |
| Z | Native Resolution | Native resolution | Actual native imaging/display resolution, not maximum accepted signal resolution. |
| AA | Lamp Type | Lamp Type; relevant technical specification | Extract explicitly labelled Lamp Type for the exact product in the Optics context; preserve original value, qualifiers and units; null if ambiguous. |
| AB | Lens F Number and Focal Length | Lens F Number and Focal Length; relevant technical specification | Extract explicitly labelled Lens F Number and Focal Length for the exact product in the Optics context; preserve original value, qualifiers and units; null if ambiguous. |
| AC | Zoom Magnification and Control | Zoom Magnification and Control; relevant technical specification | Extract explicitly labelled Zoom Magnification and Control for the exact product in the Optics context; preserve original value, qualifiers and units; null if ambiguous. |
| AD | Focus Control | Focus Control; relevant technical specification | Extract explicitly labelled Focus Control for the exact product in the Optics context; preserve original value, qualifiers and units; null if ambiguous. |
| AE | Lens Shift | Lens Shift; relevant technical specification | Extract explicitly labelled Lens Shift for the exact product in the Optics context; preserve original value, qualifiers and units; null if ambiguous. |
| AF | Lamp Life | Lamp Life; relevant technical specification | Extract explicitly labelled Lamp Life for the exact product in the Optics context; preserve original value, qualifiers and units; null if ambiguous. |
| AG | Brightness | Brightness; lumens | Stated brightness with original unit and measurement method; ANSI lumens and light-source lumens are not equivalent. |
| AH | Brightness Uniformity | Brightness Uniformity; relevant technical specification | Extract explicitly labelled Brightness Uniformity for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| AI | Contrast Ratio | Contrast ratio | Stated contrast ratio with measurement method; distinguish native/static and dynamic. |
| AJ | Projection Distance Coverage | Projection Distance Coverage; relevant technical specification | Extract explicitly labelled Projection Distance Coverage for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| AK | Screen Size | Screen size; diagonal | Stated screen diagonal, not device width. |
| AL | Projection Ratio | Projection Ratio; relevant technical specification | Extract explicitly labelled Projection Ratio for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| AM | Digital Zoom Magnification | Digital Zoom Magnification; relevant technical specification | Extract explicitly labelled Digital Zoom Magnification for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| AN | Keystone Correction Range | Keystone Correction Range; relevant technical specification | Extract explicitly labelled Keystone Correction Range for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| AO | Digital RGB Compatibility | Digital RGB Compatibility; relevant technical specification | Extract explicitly labelled Digital RGB Compatibility for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| AP | Analogue RGB Compatibility | Analogue RGB Compatibility; relevant technical specification | Extract explicitly labelled Analogue RGB Compatibility for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| AQ | Digital Video Scan Systems | Digital Video Scan Systems; relevant technical specification | Extract explicitly labelled Digital Video Scan Systems for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| AR | MHL Input | MHL Input; relevant technical specification | Extract explicitly labelled MHL Input for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| AS | Component Video Scan Systems | Component Video Scan Systems; relevant technical specification | Extract explicitly labelled Component Video Scan Systems for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| AT | Video / S-Video Colour Systems | Video / S-Video Colour Systems; relevant technical specification | Extract explicitly labelled Video / S-Video Colour Systems for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| AU | Built-in Speaker | Built-in Speaker; relevant technical specification | Extract explicitly labelled Built-in Speaker for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| AV | Digital RGB / Digital Video / MHL | Digital RGB / Digital Video / MHL; relevant technical specification | Extract explicitly labelled Digital RGB / Digital Video / MHL for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous. |
| AW | Analogue RGB Input 1 | Analogue RGB Input 1; relevant technical specification | Extract explicitly labelled Analogue RGB Input 1 for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous. |
| AX | Analogue RGB Input 2 | Analogue RGB Input 2; relevant technical specification | Extract explicitly labelled Analogue RGB Input 2 for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous. |
| AY | S Video input | S Video input; relevant technical specification | Extract explicitly labelled S Video input for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous. |
| AZ | Audio Input 1 | Audio Input 1; relevant technical specification | Extract explicitly labelled Audio Input 1 for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous. |
| BA | Audio Output | Audio Output; relevant technical specification | Extract explicitly labelled Audio Output for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous. |
| BB | USB Port | USB Port; relevant technical specification | Extract explicitly labelled USB Port for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous. |
| BC | Projector Control | Projector Control; relevant technical specification | Extract explicitly labelled Projector Control for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous. |
| BD | LAN Network Port | LAN Network Port; relevant technical specification | Extract explicitly labelled LAN Network Port for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous. |
| BE | Elevation Mechanism | Elevation Mechanism; relevant technical specification | Extract explicitly labelled Elevation Mechanism for the exact product in the Mechanisms context; preserve original value, qualifiers and units; null if ambiguous. |
| BF | Power Source | Power source | Stated mains/battery/USB supply and conditions; distinguish battery included from supported. |
| BG | Power Consumption | Power Consumption; relevant technical specification | Extract explicitly labelled Power Consumption for the exact product in the Ratings context; preserve original value, qualifiers and units; null if ambiguous. |
| BH | Noise Level | Noise level; sound pressure | Stated noise level with dB reference and operating conditions; not audio sensitivity. |
| BI | Operating Environment | Operating Environment; relevant technical specification | Extract explicitly labelled Operating Environment for the exact product in the Ratings context; preserve original value, qualifiers and units; null if ambiguous. |
| BJ | Storage Environment | Storage Environment; relevant technical specification | Extract explicitly labelled Storage Environment for the exact product in the Ratings context; preserve original value, qualifiers and units; null if ambiguous. |
| BL | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| BN | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| BP | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| BR | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Native Resolution, Brightness, Contrast Ratio, Projection Ratio, Lamp Life] Native resolution differs from supported 4K input; ANSI lumens and LED lumens not interchangeable. Light-source lifespan is not battery runtime.
[USB Port] USB-C is a connector, not proof of data speed, charging or video output. Distinguish port count and supported protocol.
[Model Number] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
[Width Value, Length Value, Height Value, Weight Value] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Type: Explicit relevant product classification; preserve independent supported characteristics for mapping rather than forcing a dropdown.
Size and Number: Extract explicitly labelled Size and Number for the exact product in the Panel context; preserve original value, qualifiers and units; null if ambiguous.
Aspect Ratio: Extract explicitly labelled Aspect Ratio for the exact product in the Panel context; preserve original value, qualifiers and units; null if ambiguous.
Native Resolution: Actual native imaging/display resolution, not maximum accepted signal resolution.
Lamp Type: Extract explicitly labelled Lamp Type for the exact product in the Optics context; preserve original value, qualifiers and units; null if ambiguous.
Lens F Number and Focal Length: Extract explicitly labelled Lens F Number and Focal Length for the exact product in the Optics context; preserve original value, qualifiers and units; null if ambiguous.
Zoom Magnification and Control: Extract explicitly labelled Zoom Magnification and Control for the exact product in the Optics context; preserve original value, qualifiers and units; null if ambiguous.
Focus Control: Extract explicitly labelled Focus Control for the exact product in the Optics context; preserve original value, qualifiers and units; null if ambiguous.
Lens Shift: Extract explicitly labelled Lens Shift for the exact product in the Optics context; preserve original value, qualifiers and units; null if ambiguous.
Lamp Life: Extract explicitly labelled Lamp Life for the exact product in the Optics context; preserve original value, qualifiers and units; null if ambiguous.
Brightness: Stated brightness with original unit and measurement method; ANSI lumens and light-source lumens are not equivalent.
Brightness Uniformity: Extract explicitly labelled Brightness Uniformity for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous.
Contrast Ratio: Stated contrast ratio with measurement method; distinguish native/static and dynamic.
Projection Distance Coverage: Extract explicitly labelled Projection Distance Coverage for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous.
Screen Size: Stated screen diagonal, not device width.
Projection Ratio: Extract explicitly labelled Projection Ratio for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous.
Digital Zoom Magnification: Extract explicitly labelled Digital Zoom Magnification for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous.
Keystone Correction Range: Extract explicitly labelled Keystone Correction Range for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous.
Digital RGB Compatibility: Extract explicitly labelled Digital RGB Compatibility for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous.
Analogue RGB Compatibility: Extract explicitly labelled Analogue RGB Compatibility for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous.
Digital Video Scan Systems: Extract explicitly labelled Digital Video Scan Systems for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous.
MHL Input: Extract explicitly labelled MHL Input for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous.
Component Video Scan Systems: Extract explicitly labelled Component Video Scan Systems for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous.
Video / S-Video Colour Systems: Extract explicitly labelled Video / S-Video Colour Systems for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous.
Built-in Speaker: Extract explicitly labelled Built-in Speaker for the exact product in the Image and Audio context; preserve original value, qualifiers and units; null if ambiguous.
Digital RGB / Digital Video / MHL: Extract explicitly labelled Digital RGB / Digital Video / MHL for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous.
Analogue RGB Input 1: Extract explicitly labelled Analogue RGB Input 1 for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous.
Analogue RGB Input 2: Extract explicitly labelled Analogue RGB Input 2 for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous.
S Video input: Extract explicitly labelled S Video input for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous.
Audio Input 1: Extract explicitly labelled Audio Input 1 for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous.
Audio Output: Extract explicitly labelled Audio Output for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous.
USB Port: Extract explicitly labelled USB Port for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous.
Projector Control: Extract explicitly labelled Projector Control for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous.
LAN Network Port: Extract explicitly labelled LAN Network Port for the exact product in the Ports and Connectors context; preserve original value, qualifiers and units; null if ambiguous.
Elevation Mechanism: Extract explicitly labelled Elevation Mechanism for the exact product in the Mechanisms context; preserve original value, qualifiers and units; null if ambiguous.
Power Source: Stated mains/battery/USB supply and conditions; distinguish battery included from supported.
Power Consumption: Extract explicitly labelled Power Consumption for the exact product in the Ratings context; preserve original value, qualifiers and units; null if ambiguous.
Noise Level: Stated noise level with dB reference and operating conditions; not audio sensitivity.
Operating Environment: Extract explicitly labelled Operating Environment for the exact product in the Ratings context; preserve original value, qualifiers and units; null if ambiguous.
Storage Environment: Extract explicitly labelled Storage Environment for the exact product in the Ratings context; preserve original value, qualifiers and units; null if ambiguous.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | United Arab Emirates (3/3) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | 410250; 410249; 631940 (3/3) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (3/3) |
| W | Type | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| X | Size and Number | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Y | Aspect Ratio | Text or raw list | Text; preserve workbook guidance | Aspect Ratio : 16:9 & 4:3; Aspect Ratio : 16:9 (3/3) |
| Z | Native Resolution | Text or raw list | Text; preserve workbook guidance | 1280 x 720; 640 x 360; 1920 x 1080 (3/3) |
| AA | Lamp Type | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AB | Lens F Number and Focal Length | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AC | Zoom Magnification and Control | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AD | Focus Control | Text or raw list | Text; preserve workbook guidance | Manual focus (1/3) |
| AE | Lens Shift | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AF | Lamp Life | Text or raw list | Text; preserve workbook guidance | 50000 Hours; 30000 Hours; 30000+ Hours (3/3) |
| AG | Brightness | Text or raw list | Text; preserve workbook guidance | 200 ANSI lumens; 100 ANSI lumens; 350 ANSI Lumens (3/3) |
| AH | Brightness Uniformity | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AI | Contrast Ratio | Text or raw list | Text; preserve workbook guidance | Contrast Ratio : 1500:1 (1/3) |
| AJ | Projection Distance Coverage | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AK | Screen Size | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AL | Projection Ratio | Text or raw list | Text; preserve workbook guidance | Projection Ratio : 4:3/16:9 (1/3) |
| AM | Digital Zoom Magnification | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AN | Keystone Correction Range | Text or raw list | Text; preserve workbook guidance | Auto; Auto keystone, vertical +- 40°; Autokeystone correction & Screen Mirroring (3/3) |
| AO | Digital RGB Compatibility | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AP | Analogue RGB Compatibility | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AQ | Digital Video Scan Systems | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AR | MHL Input | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AS | Component Video Scan Systems | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AT | Video / S-Video Colour Systems | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AU | Built-in Speaker | Text or raw list | Text; preserve workbook guidance | Yes (3/3) |
| AV | Digital RGB / Digital Video / MHL | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AW | Analogue RGB Input 1 | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AX | Analogue RGB Input 2 | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AY | S Video input | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AZ | Audio Input 1 | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BA | Audio Output | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BB | USB Port | Text or raw list | Text; preserve workbook guidance | Yes (3/3) |
| BC | Projector Control | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BD | LAN Network Port | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BE | Elevation Mechanism | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BF | Power Source | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BG | Power Consumption | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BH | Noise Level | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BI | Operating Environment | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BJ | Storage Environment | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BL | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| BN | Length Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| BP | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| BR | Weight Value | Number + source unit/context | Numeric field; paired unit where defined | 0.8; 1.2 (2/3) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Projector Type + Native Resolution/Key Technology + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Native resolution differs from supported 4K input; ANSI lumens and LED lumens not interchangeable. Light-source lifespan is not battery runtime.

Fields requiring further interpretation or policy review:
| Field | Status |
| --- | --- |
| Size and Number | generic fallback; review |
| Aspect Ratio | generic fallback; review |
| Lamp Type | generic fallback; review |
| Lens F Number and Focal Length | generic fallback; review |
| Zoom Magnification and Control | generic fallback; review |
| Focus Control | generic fallback; review |
| Lens Shift | generic fallback; review |
| Lamp Life | generic fallback; review |
| Brightness Uniformity | generic fallback; review |
| Projection Distance Coverage | generic fallback; review |
| Projection Ratio | generic fallback; review |
| Digital Zoom Magnification | generic fallback; review |
| Keystone Correction Range | generic fallback; review |
| Digital RGB Compatibility | generic fallback; review |
| Analogue RGB Compatibility | generic fallback; review |
| Digital Video Scan Systems | generic fallback; review |
| MHL Input | generic fallback; review |
| Component Video Scan Systems | generic fallback; review |
| Video / S-Video Colour Systems | generic fallback; review |
| Built-in Speaker | generic fallback; review |
| Digital RGB / Digital Video / MHL | generic fallback; review |
| Analogue RGB Input 1 | generic fallback; review |
| Analogue RGB Input 2 | generic fallback; review |
| S Video input | generic fallback; review |
| Audio Input 1 | generic fallback; review |
| Audio Output | generic fallback; review |
| USB Port | generic fallback; review |
| Projector Control | generic fallback; review |
| LAN Network Port | generic fallback; review |
| Elevation Mechanism | generic fallback; review |
| Power Consumption | generic fallback; review |
| Operating Environment | generic fallback; review |
| Storage Environment | generic fallback; review |

## 9. Research references
- https://support.apple.com/en-in/105099 — Manufacturer technical guide; USB-C connector roles and supported capabilities differ; compatibility needs exact model. (related-category reference)
- https://support.apple.com/en-in/120548 — Manufacturer support; Package charger inclusion varies by region; compatible adapters are not necessarily included. (related-category reference)
- https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter — Manufacturer product page; Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Related-category web guidance only |
| Domain tips | Draft |
| Context-aware instructions | 48 fields drafted |
| Product title | Proposed |
| Generic / policy review fields | 33 |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
