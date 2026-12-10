# Speakers — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Speakers.xlsx`; Template version: 37.

Columns: **90**; AI-enabled: **32**; automatic: 7; rules: 17; excluded: 34; sample rows: 3. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 194644154141 | Anker Soundcore Motion N300 Bluetooth Speaker A3135011 Black |
| 5 | 194644158668 | Anker Soundcore Glow Mini Bluetooth Speaker A3136011 Black |
| 6 | 194644171223 | Anker Soundcore Glow Bluetooth Speaker A3166011 Black |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.sony.com/electronics/support/wireless-headphones-bluetooth-headphones/wh-1000xm5/specifications) | Manufacturer specification | Separate impedance, Bluetooth frequency response and operating-mode battery life; preserve mode and measurement basis. |
| [2](https://www.audeze.com/products/mm-100) | Manufacturer product page | THD is reported with a test frequency and SPL; sensitivity has an input reference. Preserve these conditions, not just the number. |
| [3](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [4](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: RMS/continuous, program and peak power differ; mono/stereo channel values and per-driver ratings are distinct. Bluetooth and Wi-Fi are independent.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| S | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| X | Driver Type | Transducer type; driver technology | Explicit audio driver technology; retain hybrid technologies, not diaphragm or magnet material alone. |
| Y | Impedance | Nominal impedance; rated impedance | Audio driver/speaker impedance with unit and operating mode; exclude microphone impedance. |
| Z | Sensitivity | Sensitivity; SPL at input | Audio output sensitivity with unit and measurement reference; distinguish microphone sensitivity and maximum SPL. |
| AA | Frequency Response | Frequency response; playback range | Audio playback frequency range and units, with operating mode; not RF or microphone frequency range. |
| AB | Color | Colour; colorway; shade | Actual product colour or official shade for the selected variant; distinguish material and finish. |
| AC | Resonance | Resonant frequency | Stated resonance frequency and relevant component/unit, not audio frequency response range. |
| AD | Nominal Power | Nominal/RMS power | Stated rated/continuous power with units and channel conditions, not peak/program power. |
| AE | Program Power | Program power | Stated program power with unit; not nominal/RMS or peak power. |
| AG | Magnet Weight Value | Magnet weight | Stated magnet weight and unit; not whole speaker weight. |
| AI | Gap Height Value | Magnetic gap height | Stated magnetic gap height with unit; not voice coil height. |
| AJ | Enclosure | Enclosure type; cabinet | Stated cabinet/enclosure design, not driver type. |
| AL | Voice Coil Diameter Value | Voice coil diameter | Explicit voice coil diameter with unit; not cone/driver diameter. |
| AM | Required Apps | Companion app; app requirements | Explicit required/compatible apps; distinguish required from optional. |
| AN | Wireless Connectivity | Wireless interfaces | Stated wireless protocols and features, distinguishing network and audio transport. |
| AO | Wired Connectivity | Wired interfaces | Stated physical wired interfaces, preserving connector and protocol. |
| AP | Top Panel Controls | Top controls; controls | Stated top-panel control functions; not remote controls alone. |
| AQ | WiFi | Wi-Fi; WLAN | Explicit Wi-Fi capability and supported band/mode if stated. |
| AR | WiFi Standard | Wi-Fi standard; 802.11 | Exact Wi-Fi standard/generation, not bandwidth or radio frequency alone. |
| AS | Voice Command | Voice control; assistant | Explicit voice assistant/control support and requirements; microphone alone is insufficient. |
| AT | Microphone System | Microphone; mic array | Stated microphone configuration and role, not speaker driver. |
| AU | Main Input Voltage | Input voltage; mains input | Stated mains input voltage/range, not internal battery voltage. |
| AV | Mains Frequency | AC frequency; mains Hz | Stated mains frequency/range in Hz, not playback frequency range. |
| AW | Network Standby Power Consumption | Network standby power | Stated consumption in network standby mode, with units; not ordinary operating power. |
| BH | Product Awards Name | Awards; Award winner | Name of an award granted to the exact product, not a brand award or nomination. |
| BM | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| BO | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| BQ | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| BS | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Nominal Power, Program Power, Driver Type, Sensitivity, Microphone System] RMS/continuous, program and peak power differ; mono/stereo channel values and per-driver ratings are distinct. Bluetooth and Wi-Fi are independent.
[Driver Type] Dynamic, planar magnetic, balanced armature and electrostatic are technologies. Neodymium is magnet material; titanium/graphene may be diaphragm coating. Hybrid systems may contain different drivers. Driver size is not microphone/earcup size.
[Impedance, Sensitivity] Powered, passive and wired modes may differ. Preserve measurement basis: dB/mW, dB/V and maximum SPL are not interchangeable. Exclude mic specifications.
[Frequency Response] Audio playback range is distinct from Bluetooth RF, microphone response, codec sample rate and range.
[Weight Value, Width Value, Lenght Value, Height Value] Distinguish one earbud, pair, charging case, headset, cable and package. Cable length is not device length.
[Model Number] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
[Width Value, Lenght Value, Height Value, Weight Value] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Driver Type: Explicit audio driver technology; retain hybrid technologies, not diaphragm or magnet material alone.
Impedance: Audio driver/speaker impedance with unit and operating mode; exclude microphone impedance.
Sensitivity: Audio output sensitivity with unit and measurement reference; distinguish microphone sensitivity and maximum SPL.
Frequency Response: Audio playback frequency range and units, with operating mode; not RF or microphone frequency range.
Color: Actual product colour or official shade for the selected variant; distinguish material and finish.
Resonance: Stated resonance frequency and relevant component/unit, not audio frequency response range.
Nominal Power: Stated rated/continuous power with units and channel conditions, not peak/program power.
Program Power: Stated program power with unit; not nominal/RMS or peak power.
Magnet Weight Value: Stated magnet weight and unit; not whole speaker weight.
Gap Height Value: Stated magnetic gap height with unit; not voice coil height.
Enclosure: Stated cabinet/enclosure design, not driver type.
Voice Coil Diameter Value: Explicit voice coil diameter with unit; not cone/driver diameter.
Required Apps: Explicit required/compatible apps; distinguish required from optional.
Wireless Connectivity: Stated wireless protocols and features, distinguishing network and audio transport.
Wired Connectivity: Stated physical wired interfaces, preserving connector and protocol.
Top Panel Controls: Stated top-panel control functions; not remote controls alone.
WiFi: Explicit Wi-Fi capability and supported band/mode if stated.
WiFi Standard: Exact Wi-Fi standard/generation, not bandwidth or radio frequency alone.
Voice Command: Explicit voice assistant/control support and requirements; microphone alone is insufficient.
Microphone System: Stated microphone configuration and role, not speaker driver.
Main Input Voltage: Stated mains input voltage/range, not internal battery voltage.
Mains Frequency: Stated mains frequency/range in Hz, not playback frequency range.
Network Standby Power Consumption: Stated consumption in network standby mode, with units; not ordinary operating power.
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
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Switzerland (3/3) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | A3135011; A3136011; A3166011 (3/3) |
| S | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (3/3) |
| X | Driver Type | Raw label(s) | Multiple DDF IDs | Full Range (3/3) |
| Y | Impedance | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Z | Sensitivity | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AA | Frequency Response | Text or raw list | Text; preserve workbook guidance | 20 Hz-20,000 Hz; 90Hz - 20kHz (3/3) |
| AB | Color | Text or raw list | Text; preserve workbook guidance | Black (3/3) |
| AC | Resonance | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AD | Nominal Power | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AE | Program Power | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AG | Magnet Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AI | Gap Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AJ | Enclosure | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| AL | Voice Coil Diameter Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AM | Required Apps | Raw label(s) | Multiple DDF IDs |  (0/3) |
| AN | Wireless Connectivity | Raw label(s) | DDF ID (check allowed code sheet) | Bluetooth (3/3) |
| AO | Wired Connectivity | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AP | Top Panel Controls | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AQ | WiFi | Raw label(s) | DDF ID (check allowed code sheet) | No (3/3) |
| AR | WiFi Standard | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AS | Voice Command | Raw label(s) | DDF ID (check allowed code sheet) | No (3/3) |
| AT | Microphone System | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AU | Main Input Voltage | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AV | Mains Frequency | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AW | Network Standby Power Consumption | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BH | Product Awards Name | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BM | Width Value | Number + source unit/context | Numeric field; paired unit where defined | 5; 9.3 (2/3) |
| BO | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined | 20; 7.6 (2/3) |
| BQ | Height Value | Number + source unit/context | Numeric field; paired unit where defined | 9.2; 7.6 (2/3) |
| BS | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Speaker Type + Connectivity/Key Technology + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- RMS/continuous, program and peak power differ; mono/stereo channel values and per-driver ratings are distinct. Bluetooth and Wi-Fi are independent.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://www.sony.com/electronics/support/wireless-headphones-bluetooth-headphones/wh-1000xm5/specifications — Manufacturer specification; Separate impedance, Bluetooth frequency response and operating-mode battery life; preserve mode and measurement basis. (related-category reference)
- https://www.audeze.com/products/mm-100 — Manufacturer product page; THD is reported with a test frequency and SPL; sensitivity has an input reference. Preserve these conditions, not just the number. (related-category reference)
- https://support.apple.com/en-in/120548 — Manufacturer support; Package charger inclusion varies by region; compatible adapters are not necessarily included. (related-category reference)
- https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter — Manufacturer product page; Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Related-category web guidance only |
| Domain tips | Draft |
| Context-aware instructions | 32 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
