# Stylus Pens — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Stylus Pens.xlsx`; Template version: 8.

Columns: **71**; AI-enabled: **23**; automatic: 7; rules: 8; excluded: 33; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 195949573118 | Apple Pencil Pro MX2D3ZE/A White |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [2](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
| [3](https://support.apple.com/en-in/105099) | Manufacturer technical guide | USB-C connector roles and supported capabilities differ; compatibility needs exact model. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Passive capacitive and active stylus differ. Tilt, pressure and hover support require exact device/app compatibility.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Model Number | Model; Model no.; MPN; Reference; Article number | Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Features | Features; highlights; specs | Distinct source-supported features of this exact product, retaining component and conditions. |
| X | Palm Rejection | Palm rejection | Explicit palm rejection support and compatible device/app limitations. |
| Y | Compatibility | Compatible with; supported devices | Explicit supported devices/platforms/models and restrictions; physical fit does not prove every function works. |
| Z | Best For | Best for; recommended use | Stated intended compatible usage, not invented recommendations. |
| AA | Pressure Sensitivity | Pressure levels; pressure sensitivity | Explicit pressure sensitivity support and levels; tilt sensitivity is separate. |
| AB | Shortcut Buttons | Buttons; shortcut controls | Stated shortcut/control buttons and supported actions; do not infer from product photo. |
| AC | PixelPoint Tip | PixelPoint tip | Explicit PixelPoint tip technology; generic fine tip is insufficient. |
| AD | 1mm Fine Point Tip | Tip diameter; fine point | Explicit 1 mm fine tip specification, not line width assumed from design. |
| AE | Disc Tip | Disc tip | Explicit disc tip configuration; not included alternatives unless stated. |
| AF | Mesh Tip | Mesh tip | Explicit mesh tip configuration; not inferred from capacitive compatibility. |
| AG | Clip | Clip; fastening clip | Explicit clip presence/type for product, not packaging clip. |
| AH | Charging Dock | Charging dock; cradle | Stated dock support/inclusion, distinguish compatible and included. |
| AI | Cortana Voice Activated | Cortana; voice activation | Explicit support for Cortana voice activation; generic voice assistant is insufficient. |
| AJ | Laser Pointer | Laser pointer | Explicit laser pointer functionality; do not infer from presenter style. |
| AK | Bluetooth | Bluetooth support | Explicit Bluetooth capability; preserve version when separately stated. |
| AW | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| AY | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| BA | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| BC | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Pressure Sensitivity, Palm Rejection, Bluetooth, Charging Dock] Passive capacitive and active stylus differ. Tilt, pressure and hover support require exact device/app compatibility.
[Model Number] The accessory's own identifier differs from compatible host device model, seller SKU and barcode.
[Compatibility] Compatibility does not establish inclusion; preserve exact host generation, connector, size and restrictions.
[Width Value, Length Value, Height Value, Weight Value] Product body, packaging, attached host device and cable dimensions differ; preserve labeled measurement scope.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Model Number: Exact manufacturer product reference as written, not serial number, retailer SKU, barcode or component model.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Features: Distinct source-supported features of this exact product, retaining component and conditions.
Palm Rejection: Explicit palm rejection support and compatible device/app limitations.
Compatibility: Explicit supported devices/platforms/models and restrictions; physical fit does not prove every function works.
Best For: Stated intended compatible usage, not invented recommendations.
Pressure Sensitivity: Explicit pressure sensitivity support and levels; tilt sensitivity is separate.
Shortcut Buttons: Stated shortcut/control buttons and supported actions; do not infer from product photo.
PixelPoint Tip: Explicit PixelPoint tip technology; generic fine tip is insufficient.
1mm Fine Point Tip: Explicit 1 mm fine tip specification, not line width assumed from design.
Disc Tip: Explicit disc tip configuration; not included alternatives unless stated.
Mesh Tip: Explicit mesh tip configuration; not inferred from capacitive compatibility.
Clip: Explicit clip presence/type for product, not packaging clip.
Charging Dock: Stated dock support/inclusion, distinguish compatible and included.
Cortana Voice Activated: Explicit support for Cortana voice activation; generic voice assistant is insufficient.
Laser Pointer: Explicit laser pointer functionality; do not infer from presenter style.
Bluetooth: Explicit Bluetooth capability; preserve version when separately stated.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | United States of America (1/1) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Q | Model Number | Text or raw list | Text; preserve workbook guidance | MX2D3ZE/A (1/1) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (1/1) |
| W | Features | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| X | Palm Rejection | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| Y | Compatibility | Text or raw list | Text; preserve workbook guidance | iPad Models iPad Pro 13″ (M4) iPad Pro 11″ (M4) iPad Air 13″ (M2) iPad Air 11″ ( (1/1) |
| Z | Best For | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AA | Pressure Sensitivity | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AB | Shortcut Buttons | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AC | PixelPoint Tip | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AD | 1mm Fine Point Tip | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AE | Disc Tip | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AF | Mesh Tip | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AG | Clip | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AH | Charging Dock | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AI | Cortana Voice Activated | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AJ | Laser Pointer | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AK | Bluetooth | Raw label(s) | DDF ID (check allowed code sheet) | Yes (1/1) |
| AW | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AY | Length Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BA | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BC | Weight Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Stylus Type + Compatibility/Generation + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Passive capacitive and active stylus differ. Tilt, pressure and hover support require exact device/app compatibility.

No generic fallback flagged; field guidance still needs empirical testing.

## 9. Research references
- https://support.apple.com/en-in/120548 — Manufacturer support; Package charger inclusion varies by region; compatible adapters are not necessarily included. (related-category reference)
- https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter — Manufacturer product page; Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. (related-category reference)
- https://support.apple.com/en-in/105099 — Manufacturer technical guide; USB-C connector roles and supported capabilities differ; compatibility needs exact model. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Related-category web guidance only |
| Domain tips | Draft |
| Context-aware instructions | 23 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
