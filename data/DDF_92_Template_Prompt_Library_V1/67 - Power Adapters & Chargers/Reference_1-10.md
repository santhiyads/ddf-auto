# Power Adapters & Chargers — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Power Adapters & Chargers.xlsx`; Template version: 15.

Columns: **70**; AI-enabled: **18**; automatic: 7; rules: 12; excluded: 33; sample rows: 3. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 194644155001 | Anker Powerbank Powercore Nano Built In USB-C Cable 10000 mAh 30W A1259 Blue |
| 5 | 194644130886 | Anker Powerbank Powercore 737 27650 mAh 250W A1340 Black |
| 6 | 194644108557 | Anker Cables Powerline 542 USB-C To Lightning Cable Bio-Based 30W 6Ft A80B1H11 Black |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [2](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
| [3](https://support.apple.com/en-in/105099) | Manufacturer technical guide | USB-C connector roles and supported capabilities differ; compatibility needs exact model. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Battery mAh/Wh, USB PD profiles and per-port versus total output are distinct. Max combined output is not every port's max simultaneously.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| X | Capacity Value | Capacity; battery capacity | Stated capacity with original unit and measurement basis; do not convert mAh to Wh without voltage. |
| Y | Power Input | Input; rated input | Stated electrical input voltage/current/power and supported profiles; not output. |
| Z | Power Output | Output; rated output | Stated output voltage/current/power profiles with port and combined/per-port context. |
| AA | Charging Time | Charge time; recharge time | Stated charging duration with conditions and unit; not playback time. |
| AB | Operating Temperature | Operating temperature range | Stated operating temperature range with original unit; not storage or charging temperature. |
| AC | Storage Temperature | Storage temperature range | Stated storage temperature range with original unit; not operating range. |
| AD | Additional Output | Secondary output; other ports | Stated secondary output profile and port, not total advertised power. |
| AE | Compatibility | Compatible with; supported devices | Explicit supported devices/platforms/models and restrictions; physical fit does not prove every function works. |
| AF | Ports and Connectors | Ports; connectors | Stated physical connectors and quantity, preserving input/output direction and protocol. |
| AG | Type | Product type; technical specifications | Explicit relevant product classification; preserve independent supported characteristics for mapping rather than forcing a dropdown. |
| AI | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AK | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| AM | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| AO | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Capacity Value, Power Input, Power Output, Additional Output, Charging Time] Battery mAh/Wh, USB PD profiles and per-port versus total output are distinct. Max combined output is not every port's max simultaneously.
[Model Number] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
[Compatibility] Compatibility does not establish inclusion; preserve exact host generation, connector, size and restrictions.
[Width Value, Lenght Value, Height Value, Weight Value] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
[Ports and Connectors] USB-C is a connector, not proof of data speed, charging or video output. Distinguish port count and supported protocol.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Capacity Value: Stated capacity with original unit and measurement basis; do not convert mAh to Wh without voltage.
Power Input: Stated electrical input voltage/current/power and supported profiles; not output.
Power Output: Stated output voltage/current/power profiles with port and combined/per-port context.
Charging Time: Stated charging duration with conditions and unit; not playback time.
Operating Temperature: Stated operating temperature range with original unit; not storage or charging temperature.
Storage Temperature: Stated storage temperature range with original unit; not operating range.
Additional Output: Stated secondary output profile and port, not total advertised power.
Compatibility: Explicit supported devices/platforms/models and restrictions; physical fit does not prove every function works.
Ports and Connectors: Stated physical connectors and quantity, preserving input/output direction and protocol.
Type: Explicit relevant product classification; preserve independent supported characteristics for mapping rather than forcing a dropdown.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Lenght Value: Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Switzerland (3/3) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | A1259; A1340; A80B1H11 (3/3) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (3/3) |
| X | Capacity Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| Y | Power Input | Text or raw list | Text; preserve workbook guidance | USB-C Cable: 30W Max (5V⎓3A / 9V⎓3A / 15V⎓2A / 20V⎓1.5A） USB-C: 30W Max (5V⎓3A / (1/3) |
| Z | Power Output | Text or raw list | Text; preserve workbook guidance | USB-C Cable: 30W Max (5V⎓3A / 9V⎓3A / 10V⎓2.25A / 12V⎓2.5A / 15V⎓2A / 20V⎓1.5A）  (1/3) |
| AA | Charging Time | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AB | Operating Temperature | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AC | Storage Temperature | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AD | Additional Output | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AE | Compatibility | Text or raw list | Text; preserve workbook guidance | All Lightning devices, including iPhone, iPad, and more. (1/3) |
| AF | Ports and Connectors | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AG | Type | Text or raw list | Text; preserve workbook guidance | USB-C & USB-A; 2 USB-C & 1 USB-A; USB-C To Lightning (3/3) |
| AI | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AK | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AM | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AO | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Charger/Power Bank Type + Capacity + Output Power + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Battery mAh/Wh, USB PD profiles and per-port versus total output are distinct. Max combined output is not every port's max simultaneously.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://support.apple.com/en-in/120548 — Manufacturer support; Package charger inclusion varies by region; compatible adapters are not necessarily included.
- https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter — Manufacturer product page; Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw.
- https://support.apple.com/en-in/105099 — Manufacturer technical guide; USB-C connector roles and supported capabilities differ; compatibility needs exact model. (related-category reference)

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
