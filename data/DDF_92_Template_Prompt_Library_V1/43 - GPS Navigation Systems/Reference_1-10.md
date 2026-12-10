# GPS Navigation Systems — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/GPS Navigation Systems.xlsx`; Template version: 18.

Columns: **89**; AI-enabled: **38**; automatic: 7; rules: 16; excluded: 28; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 4894222075054 | Momax Pinpop Lite Find My Tracker BR10B Blue |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://support.apple.com/en-in/105099) | Manufacturer technical guide | USB-C connector roles and supported capabilities differ; compatibility needs exact model. |
| [2](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [3](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Bluetooth item tracker is not a standalone GPS navigation receiver; phone network location does not establish onboard GPS, maps or turn-by-turn navigation.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| U | Display Size | Screen size; diagonal | Stated display diagonal with units; not device dimensions. |
| V | Display Resolution | Resolution; pixels | Native display pixel dimensions as stated, not supported video input resolution. |
| W | Display Type | Display technology; panel type | Stated display technology and construction, not size or resolution. |
| X | Battery | Battery; battery specifications | Stated battery type/capacity and scope; distinguish device battery from accessory. |
| Z | Battery Life Value | Battery life; runtime | Stated battery duration with unit and operating mode/test conditions. |
| AA | Water Rating | Water rating; IP; ATM | Stated rating and test standard/context; don't infer safe use depth. |
| AC | Memory Value | Memory Value; specification or label | Extract the stated Memory measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| AD | High-Sensitivity Receiver | High-Sensitivity Receiver; technical specification | Extract explicit presence or absence of High-Sensitivity Receiver; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AE | Interface | Interface; connection | Stated connector/bus/interface and generation, distinguishing physical connector from protocol. |
| AF | Ability to Add Maps | Ability to Add Maps; technical specification | Extract explicit presence or absence of Ability to Add Maps; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AG | Base Map | Base Map; technical specification | Extract explicit presence or absence of Base Map; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AH | Storage Memory Slot | Storage Memory Slot; relevant technical specification | Extract explicitly labelled Storage Memory Slot for the exact product in the Features context; preserve original value, qualifiers and units; null if ambiguous. |
| AI | Waypoints/Favorites/Locations | Waypoints/Favorites/Locations; relevant technical specification | Extract explicitly labelled Waypoints/Favorites/Locations for the exact product in the Features context; preserve original value, qualifiers and units; null if ambiguous. |
| AJ | Routes | Routes; relevant technical specification | Extract explicitly labelled Routes for the exact product in the Features context; preserve original value, qualifiers and units; null if ambiguous. |
| AK | Track Log | Track Log; relevant technical specification | Extract explicitly labelled Track Log for the exact product in the Features context; preserve original value, qualifiers and units; null if ambiguous. |
| AL | Barometric Altimeter | Barometric Altimeter; technical specification | Extract explicit presence or absence of Barometric Altimeter; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AM | Compass | Compass; technical specification | Extract explicit presence or absence of Compass; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AN | Compass Detail | Compass Detail; relevant technical specification | Extract explicitly labelled Compass Detail for the exact product in the Features context; preserve original value, qualifiers and units; null if ambiguous. |
| AO | Area Calculation | Area Calculation; technical specification | Extract explicit presence or absence of Area Calculation; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AP | Automatic Routing (Turn by Turn Routing on Roads) | Automatic Routing (Turn by Turn Routing on Roads); technical specification | Extract explicit presence or absence of Automatic Routing (Turn by Turn Routing on Roads); Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AQ | Automatic Routing (Turn by Turn Routing on Roads) Detail | Automatic Routing (Turn by Turn Routing on Roads) Detail; relevant technical specification | Extract explicitly labelled Automatic Routing (Turn by Turn Routing on Roads) Detail for the exact product in the Features context; preserve original value, qualifiers and units; null if ambiguous. |
| AR | Geocaching-Friendly | Geocaching-Friendly; technical specification | Extract explicit presence or absence of Geocaching-Friendly; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AS | Custom Maps Compatible | Custom Maps Compatible; technical specification | Extract explicit presence or absence of Custom Maps Compatible; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AT | Hunt/Fish Calendar | Hunt/Fish Calendar; technical specification | Extract explicit presence or absence of Hunt/Fish Calendar; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AU | Sun & Moon Information | Sun & Moon Information; technical specification | Extract explicit presence or absence of Sun & Moon Information; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AV | Picture Viewer | Picture Viewer; technical specification | Extract explicit presence or absence of Picture Viewer; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AW | Smart Notifications | Smart Notifications; technical specification | Extract explicit presence or absence of Smart Notifications; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AX | Live Tracking | Live Tracking; technical specification | Extract explicit presence or absence of Live Tracking; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AY | Additional Feature | Features; other specifications | Additional supported features not already captured elsewhere. |
| BK | Net/Drained Weight Value | Net weight; drained weight | Stated net or drained weight with original unit and label; retain both when stated for review. |
| BM | Gross Weight Value | Gross weight; packaged weight | Stated gross packaged weight with unit; do not substitute net or drained weight. |
| BO | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| BQ | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| BS | Depth Value | Dimensions; depth | Explicit product depth with unit and measurement scope; not height or width. |
| BU | Size Value | Net content; size; capacity | Exact selected net content/size with original unit and scope; separate individual contents of a kit or multipack. |
| BW | Net Content Value | Net content; net quantity | Declared net content and unit for the selected pack; do not confuse serving size with total pack quantity. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[High-Sensitivity Receiver, Ability to Add Maps, Live Tracking, Battery Life Value] Bluetooth item tracker is not a standalone GPS navigation receiver; phone network location does not establish onboard GPS, maps or turn-by-turn navigation.
[Display Resolution, Display Type] Native pixel matrix, diagonal, panel technology, refresh rate, brightness and pixel density are different.
[Battery Life Value] mAh, Wh and runtime differ; preserve typical/rated and mode/test conditions. Do not convert without voltage.
[Width Value, Height Value] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Display Size: Stated display diagonal with units; not device dimensions.
Display Resolution: Native display pixel dimensions as stated, not supported video input resolution.
Display Type: Stated display technology and construction, not size or resolution.
Battery: Stated battery type/capacity and scope; distinguish device battery from accessory.
Battery Life Value: Stated battery duration with unit and operating mode/test conditions.
Water Rating: Stated rating and test standard/context; don't infer safe use depth.
Memory Value: Extract the stated Memory measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
High-Sensitivity Receiver: Extract explicit presence or absence of High-Sensitivity Receiver; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Interface: Stated connector/bus/interface and generation, distinguishing physical connector from protocol.
Ability to Add Maps: Extract explicit presence or absence of Ability to Add Maps; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Base Map: Extract explicit presence or absence of Base Map; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Storage Memory Slot: Extract explicitly labelled Storage Memory Slot for the exact product in the Features context; preserve original value, qualifiers and units; null if ambiguous.
Waypoints/Favorites/Locations: Extract explicitly labelled Waypoints/Favorites/Locations for the exact product in the Features context; preserve original value, qualifiers and units; null if ambiguous.
Routes: Extract explicitly labelled Routes for the exact product in the Features context; preserve original value, qualifiers and units; null if ambiguous.
Track Log: Extract explicitly labelled Track Log for the exact product in the Features context; preserve original value, qualifiers and units; null if ambiguous.
Barometric Altimeter: Extract explicit presence or absence of Barometric Altimeter; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Compass: Extract explicit presence or absence of Compass; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Compass Detail: Extract explicitly labelled Compass Detail for the exact product in the Features context; preserve original value, qualifiers and units; null if ambiguous.
Area Calculation: Extract explicit presence or absence of Area Calculation; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Automatic Routing (Turn by Turn Routing on Roads): Extract explicit presence or absence of Automatic Routing (Turn by Turn Routing on Roads); Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Automatic Routing (Turn by Turn Routing on Roads) Detail: Extract explicitly labelled Automatic Routing (Turn by Turn Routing on Roads) Detail for the exact product in the Features context; preserve original value, qualifiers and units; null if ambiguous.
Geocaching-Friendly: Extract explicit presence or absence of Geocaching-Friendly; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Custom Maps Compatible: Extract explicit presence or absence of Custom Maps Compatible; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Hunt/Fish Calendar: Extract explicit presence or absence of Hunt/Fish Calendar; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Sun & Moon Information: Extract explicit presence or absence of Sun & Moon Information; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Picture Viewer: Extract explicit presence or absence of Picture Viewer; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Smart Notifications: Extract explicit presence or absence of Smart Notifications; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Live Tracking: Extract explicit presence or absence of Live Tracking; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Additional Feature: Additional supported features not already captured elsewhere.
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
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Hong Kong (1/1) |
| P | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (1/1) |
| U | Display Size | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| V | Display Resolution | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| W | Display Type | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| X | Battery | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Z | Battery Life Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AA | Water Rating | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AC | Memory Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AD | High-Sensitivity Receiver | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AE | Interface | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AF | Ability to Add Maps | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AG | Base Map | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AH | Storage Memory Slot | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AI | Waypoints/Favorites/Locations | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AJ | Routes | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AK | Track Log | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AL | Barometric Altimeter | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AM | Compass | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AN | Compass Detail | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AO | Area Calculation | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AP | Automatic Routing (Turn by Turn Routing on Roads) | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AQ | Automatic Routing (Turn by Turn Routing on Roads) Detail | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AR | Geocaching-Friendly | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AS | Custom Maps Compatible | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AT | Hunt/Fish Calendar | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AU | Sun & Moon Information | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AV | Picture Viewer | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AW | Smart Notifications | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AX | Live Tracking | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AY | Additional Feature | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BK | Net/Drained Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BM | Gross Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BO | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BQ | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BS | Depth Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BU | Size Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BW | Net Content Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Navigation/Tracker Type + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Bluetooth item tracker is not a standalone GPS navigation receiver; phone network location does not establish onboard GPS, maps or turn-by-turn navigation.

Fields requiring further interpretation or policy review:
| Field | Status |
| --- | --- |
| Storage Memory Slot | generic fallback; review |
| Waypoints/Favorites/Locations | generic fallback; review |
| Routes | generic fallback; review |
| Track Log | generic fallback; review |
| Compass Detail | generic fallback; review |
| Automatic Routing (Turn by Turn Routing on Roads) Detail | generic fallback; review |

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
| Context-aware instructions | 38 fields drafted |
| Product title | Proposed |
| Generic / policy review fields | 6 |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
