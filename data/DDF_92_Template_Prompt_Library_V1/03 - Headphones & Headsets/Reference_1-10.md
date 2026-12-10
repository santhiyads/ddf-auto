# Headphones & Headsets — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Headphones & Headsets.xlsx`; Template version: 26.

Columns: **74**; AI-enabled: **19**; automatic: 7; rules: 14; excluded: 34; sample rows: 2. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 3663424016070 | Devialet Gemini II ANC True Wireless Earbuds LR161 Black |
| 5 | 3663424016087 | Devialet Gemini II ANC True Wireless Earbuds EL213 White |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.sony.com/electronics/support/wireless-headphones-bluetooth-headphones/wh-1000xm5/specifications) | Manufacturer specification | Separate impedance, Bluetooth frequency response and operating-mode battery life; preserve mode and measurement basis. |
| [2](https://www.audeze.com/products/mm-100) | Manufacturer product page | THD is reported with a test frequency and SPL; sensitivity has an input reference. Preserve these conditions, not just the number. |

Category-specific interpretation: Wearing style, acoustic construction and listener ANC can coexist; call noise cancellation differs from listener ANC.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| S | Feature | Features; highlights; specs | Distinct source-supported features of this exact product, retaining component and conditions. |
| T | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| Y | Driver Type | Transducer type; driver technology | Explicit audio driver technology; retain hybrid technologies, not diaphragm or magnet material alone. |
| Z | Driver Size | Driver diameter; transducer size | Audio driver size(s) with original unit and associated component; not earcup or microphone dimensions. |
| AA | Type | Product type; technical specifications | Explicit relevant product classification; preserve independent supported characteristics for mapping rather than forcing a dropdown. |
| AB | Impedance | Nominal impedance; rated impedance | Audio driver/speaker impedance with unit and operating mode; exclude microphone impedance. |
| AC | Sensitivity | Sensitivity; SPL at input | Audio output sensitivity with unit and measurement reference; distinguish microphone sensitivity and maximum SPL. |
| AD | Frequency Response | Frequency response; playback range | Audio playback frequency range and units, with operating mode; not RF or microphone frequency range. |
| AE | THD | Total harmonic distortion; THD | Distortion percentage, inequality and test conditions; not noise reduction in dB. |
| AF | Noise Cancellation | ANC; active noise cancellation | Stated listener noise cancellation; microphone ENC or transparency alone is insufficient. |
| AG | Noise Isolation | Passive noise isolation; acoustic isolation | Explicit passive acoustic isolation; do not infer Yes or No from ANC alone. |
| AR | Product Awards Name | Awards; Award winner | Name of an award granted to the exact product, not a brand award or nomination. |
| AW | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AY | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| BA | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| BC | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Driver Type, Type, Noise Cancellation] Wearing style, acoustic construction and listener ANC can coexist; call noise cancellation differs from listener ANC.
[Driver Type, Driver Size] Dynamic, planar magnetic, balanced armature and electrostatic are technologies. Neodymium is magnet material; titanium/graphene may be diaphragm coating. Hybrid systems may contain different drivers. Driver size is not microphone/earcup size.
[Type] Circumaural = over-ear; supra-aural = on-ear. Wearing style, open/closed-back, wireless connectivity and microphone configuration are different classifications.
[Impedance, Sensitivity] Powered, passive and wired modes may differ. Preserve measurement basis: dB/mW, dB/V and maximum SPL are not interchangeable. Exclude mic specifications.
[Frequency Response] Audio playback range is distinct from Bluetooth RF, microphone response, codec sample rate and range.
[THD] Preserve inequality, percentage and test frequency/SPL/input; do not strip conditions.
[Noise Cancellation, Noise Isolation] Listener ANC differs from call/microphone ENC, passive isolation and transparency mode. ANC does not establish Yes/No for passive isolation.
[Feature] Earbud runtime differs from total with charging case; ANC on/off affects runtime. IP ratings may apply only to one component.
[Weight Value, Width Value, Lenght Value, Height Value] Distinguish one earbud, pair, charging case, headset, cable and package. Cable length is not device length.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Feature: Distinct source-supported features of this exact product, retaining component and conditions.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Driver Type: Explicit audio driver technology; retain hybrid technologies, not diaphragm or magnet material alone.
Driver Size: Audio driver size(s) with original unit and associated component; not earcup or microphone dimensions.
Type: Explicit relevant product classification; preserve independent supported characteristics for mapping rather than forcing a dropdown.
Impedance: Audio driver/speaker impedance with unit and operating mode; exclude microphone impedance.
Sensitivity: Audio output sensitivity with unit and measurement reference; distinguish microphone sensitivity and maximum SPL.
Frequency Response: Audio playback frequency range and units, with operating mode; not RF or microphone frequency range.
THD: Distortion percentage, inequality and test conditions; not noise reduction in dB.
Noise Cancellation: Stated listener noise cancellation; microphone ENC or transparency alone is insufficient.
Noise Isolation: Explicit passive acoustic isolation; do not infer Yes or No from ANC alone.
Product Awards Name: Name of an award granted to the exact product, not a brand award or nomination.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Lenght Value: Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | France (2/2) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | LR161; EL213 (2/2) |
| S | Feature | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| T | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (2/2) |
| Y | Driver Type | Raw label(s) | DDF ID (check allowed code sheet) |  (0/2) |
| Z | Driver Size | Text or raw list | Text; preserve workbook guidance | 10 mm (2/2) |
| AA | Type | Raw label(s) | DDF ID (check allowed code sheet) | Earbuds (2/2) |
| AB | Impedance | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AC | Sensitivity | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AD | Frequency Response | Text or raw list | Text; preserve workbook guidance | 5Hz - 20kHz (2/2) |
| AE | THD | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AF | Noise Cancellation | Raw label(s) | DDF ID (check allowed code sheet) | Yes (2/2) |
| AG | Noise Isolation | Raw label(s) | DDF ID (check allowed code sheet) | No (2/2) |
| AR | Product Awards Name | Text or raw list | Text; preserve workbook guidance |  (0/2) |
| AW | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |
| AY | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |
| BA | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |
| BC | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/2) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Key Technology + Connectivity + Product Type + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Wearing style, acoustic construction and listener ANC can coexist; call noise cancellation differs from listener ANC.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.sony.com/electronics/support/wireless-headphones-bluetooth-headphones/wh-1000xm5/specifications — Manufacturer specification; Separate impedance, Bluetooth frequency response and operating-mode battery life; preserve mode and measurement basis.
- https://www.audeze.com/products/mm-100 — Manufacturer product page; THD is reported with a test frequency and SPL; sensitivity has an input reference. Preserve these conditions, not just the number.

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 19 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
