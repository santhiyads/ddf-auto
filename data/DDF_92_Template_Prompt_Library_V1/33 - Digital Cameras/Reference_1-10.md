# Digital Cameras — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Digital Cameras.xlsx`; Template version: 38.

Columns: **128**; AI-enabled: **73**; automatic: 7; rules: 15; excluded: 33; sample rows: 3. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 6941565989949 | DJI Air 3S With RC-N3 CP.MA.00000814.01 Grey |
| 5 | 6941565989925 | DJI Air 3S Fly More Combo With RC-N3 CP.MA.00000815.01 Grey |
| 6 | 6941565989932 | DJI Air 3S Fly More Combo With RC-2 CP.MA.00000816.01 Grey |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://www.dji.com/air-3s/specs) | Manufacturer technical specifications | Wide and tele cameras have separate sensors and effective megapixels; video frame rate, encoding bitrate and flight-time test conditions are separate. |

Category-specific interpretation: Camera drone kits may include different controllers; drone flight time is not camera recording duration.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| Q | Manufacturer SKU | MPN; Manufacturer SKU; Part no. | Exact maker-issued SKU for the selected configuration; exclude retailer identifiers. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Product Highlights | Highlights; specifications | Verified distinguishing features of the selected product, not optional accessories. |
| X | Included in the Box | What's in the box; package contents | Exact contents and quantities of the selected package; exclude shown but separately sold items. |
| Y | About the Brand | About the brand | Relevant factual brand information; do not copy a lengthy brand story. |
| Z | Includes Free | Free gift; included bonus | Explicit included free item in the selected bundle, not a temporary unrelated offer. |
| AA | Lens Mount | Lens mount | Actual camera lens mount/interface; not accessory mounting thread. |
| AB | Camera Format | Sensor format; camera format | Stated camera/sensor format or device category; not file format. |
| AC | Pixels | Effective pixels; total pixels | Stated effective or total pixel count retaining label; do not merge separate cameras. |
| AD | Max Resolution | Maximum resolution; image resolution | Stated maximum image/output resolution and applicable mode; distinguish sensor, video and display. |
| AE | Aspect Ratio | Aspect Ratio; relevant technical specification | Extract explicitly labelled Aspect Ratio for the exact product in the Imaging context; preserve original value, qualifiers and units; null if ambiguous. |
| AF | Sensor Type/Size | Sensor; image sensor | Stated sensor type and format/dimensions, with camera/lens scope. |
| AG | File Formats | Image formats; supported file formats | Explicit supported image/file formats, not compression codec assumed from extension. |
| AH | Bit Depth | Bit depth; color depth | Stated bit depth and imaging/video mode; not resolution. |
| AI | Color Spaces | Color space; gamut | Stated color space or gamut and conditions, not picture profile name alone. |
| AJ | Dust Reduction System | Dust reduction; sensor cleaning | Explicit sensor cleaning/dust reduction system; weather sealing alone is insufficient. |
| AK | Memory Card Type | Memory card; media support | Stated supported card types/standards and restrictions; not included card. |
| AL | Image Stabilization | Stabilization; OIS; IBIS; EIS | Stated stabilization technology and applicable lens/body/mode; do not infer optical from digital. |
| AM | Lens | Lens specification; focal length | Stated lens configuration, focal length and/or aperture as labeled; preserve separate cameras. |
| AN | Filter Thread | Filter diameter; thread | Explicit lens filter thread size and unit; not lens barrel diameter. |
| AO | Zoom | Optical zoom; digital zoom | Stated zoom capability and factor with optical/digital distinction. |
| AP | Focus Range | Focusing distance; minimum focus | Stated focus range or minimum focus distance with unit and lens/mode. |
| AQ | Viewfinder Type | Viewfinder technology | Explicit viewfinder type; rear display not a viewfinder. |
| AR | Viewfinder Size | Viewfinder size | Stated viewfinder display size and unit; not rear monitor size. |
| AS | Viewfinder Pixel Count | Viewfinder dots; resolution | Stated viewfinder dots/pixels with original label, not sensor pixels. |
| AT | Viewfinder Eye Point | Eyepoint; eye relief | Stated viewfinder eyepoint/eye relief with unit and conditions. |
| AU | Viewfinder Coverage | Viewfinder coverage | Stated frame coverage percentage, not display brightness. |
| AV | Viewfinder Magnification | Viewfinder magnification | Stated magnification and reference lens/conditions if supplied. |
| AW | Diopter Adjustment | Diopter adjustment | Stated diopter range and unit; not lens power of product. |
| AX | Display Screen | Monitor; LCD; rear screen | Stated rear display technology, size, resolution and articulation as available. |
| AY | Screen Coverage | Screen coverage | Stated display/frame coverage percentage; not viewfinder unless expressly labeled. |
| AZ | Diagonal Angle of View | Angle of view; field of view | Stated diagonal field of view and lens/mode; not horizontal/vertical angle. |
| BA | ISO Sensitivity | ISO range; sensitivity | Stated ISO range with normal/extended and still/video mode distinction. |
| BB | Shutter | Shutter type; shutter speed | Stated shutter technology and speed range with mode context. |
| BC | Remote Control | Remote; app control | Explicit remote-control capability and supported mechanism; included controller separately. |
| BD | Mirror Lock-Up | Mirror lock-up | Explicit mirror lock-up feature; do not assume from camera type. |
| BE | Metering Method | Metering modes | Stated exposure metering methods. |
| BF | Exposure Modes | Exposure modes; shooting modes | Stated exposure control modes, not scene modes unless labeled exposure modes. |
| BG | Buffer/Continuous Shooting | Burst rate; continuous shooting; buffer | Stated burst rate/capacity and file/shutter mode conditions. |
| BH | White Balance Modes | White balance | Stated white-balance modes, not color space. |
| BI | Flash Modes | Flash modes | Stated flash modes and supported conditions. |
| BJ | Built-in-Flash | Built-in flash | Explicit integrated flash presence; external flash compatibility is separate. |
| BK | Max Sync Speed | Flash sync speed | Stated maximum flash synchronization speed and unit; not maximum shutter speed. |
| BL | Flash Compensation | Flash exposure compensation | Stated compensation range with EV and steps; not ambient exposure compensation. |
| BM | Dedicated Flash System | Flash system; TTL | Stated dedicated flash compatibility/system and modes. |
| BN | External Flash Connection | Hot shoe; sync terminal | Stated external flash connector or system; do not assume based on body shape. |
| BO | Video Recording | Video recording; movie modes | Stated video capability; retain resolution, mode and limits where relevant. |
| BP | File Size | Recording file size; file limit | Stated file-size limit or typical size with basis; not memory capacity. |
| BQ | Video Format | Video container; codec | Stated video formats/codecs with distinctions between container and compression. |
| BR | Exposure Control | Exposure control | Stated exposure control mechanism/settings; preserve mode context. |
| BS | Exposure Compensation | Exposure compensation | Stated EV range and increment, not flash compensation. |
| BT | Focus | Autofocus; focus modes | Stated focusing mechanism/modes and relevant camera/lens. |
| BU | Max Video Clip Length | Recording limit; clip duration | Stated maximum clip duration and conditions; not battery runtime. |
| BV | Audio Recording | Audio recording; microphone | Stated audio capture capability, format or microphone configuration. |
| BW | Start-up Time | Start-up time | Explicit start-up latency and measurement conditions; not shutter lag. |
| BX | Shutter Lag | Shutter lag; release delay | Stated shutter lag with original unit and conditions. |
| BY | Self Timer | Self-timer | Stated self-timer delays/modes; not recording duration. |
| BZ | Interval Recording | Interval shooting; time lapse | Stated interval capture support and settings; not burst rate. |
| CA | Connectivity | Connectivity; interfaces | Stated connectivity interfaces/protocols with exact generation and role. |
| CB | Wi-Fi Capable | Wi-Fi; wireless LAN | Explicit Wi-Fi capability; phone app compatibility alone does not establish Wi-Fi. |
| CC | Battery | Battery; battery specifications | Stated battery type/capacity and scope; distinguish device battery from accessory. |
| CD | AC Power Adapter | AC adapter; external power | Stated power adapter support/model/input; distinguish included from optional. |
| CE | Operating/Storage Temperature | Operating and storage temperature | Separate labeled operating and storage temperature ranges and units. |
| CG | Width Value [CG] | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| CI | Height Value [CI] | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| CK | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| CM | Weight Value [CM] | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |
| CO | Width Value [CO] | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| CQ | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| CS | Height Value [CS] | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| CU | Weight Value [CU] | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Camera Format, Sensor Type/Size, Included in the Box] Camera drone kits may include different controllers; drone flight time is not camera recording duration.
[Pixels, Sensor Type/Size, Camera Format, Max Resolution] Effective vs total pixels, sensor type/format and output pixel resolution differ. Multiple lenses/cameras need separate labeled values.
[Lens, Lens Mount, Filter Thread, Zoom, Focus Range, Diagonal Angle of View] Lens mount is not tripod thread. Optical/digital zoom, equivalent focal length, aperture, filter diameter and focus distance are distinct.
[ISO Sensitivity, Shutter, Max Sync Speed, Exposure Compensation, Flash Compensation] Preserve mode-dependent ranges; base/native and extended ISO differ, as do flash sync and shutter speed.
[Viewfinder Pixel Count, Viewfinder Size, Display Screen, Screen Coverage, Viewfinder Coverage] Viewfinder dots/pixels and rear display are not sensor megapixels; preserve stated terminology.
[Image Stabilization, Focus] Lens optical stabilization, body stabilization, gimbal and electronic stabilization differ; distinguish modes.
[Video Recording, Video Format, Bit Depth, Max Video Clip Length, Audio Recording, File Size] Frame rate, bitrate, container, codec and bit depth differ. Preserve resolution/mode and recording conditions.
[Buffer/Continuous Shooting, Shutter Lag, Start-up Time] Burst frame rate, buffer capacity and response latency are distinct measurements.
[Included in the Box, Includes Free, Battery, AC Power Adapter] Body-only and kit bundles differ; compatible accessories are not necessarily included.
[Weight Value, Width Value, Height Value, Length Value, Lenght Value] Body-only, lens attached, battery/card included, folded, unfolded and packaging dimensions are separate.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Manufacturer SKU: Exact maker-issued SKU for the selected configuration; exclude retailer identifiers.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Product Highlights: Verified distinguishing features of the selected product, not optional accessories.
Included in the Box: Exact contents and quantities of the selected package; exclude shown but separately sold items.
About the Brand: Relevant factual brand information; do not copy a lengthy brand story.
Includes Free: Explicit included free item in the selected bundle, not a temporary unrelated offer.
Lens Mount: Actual camera lens mount/interface; not accessory mounting thread.
Camera Format: Stated camera/sensor format or device category; not file format.
Pixels: Stated effective or total pixel count retaining label; do not merge separate cameras.
Max Resolution: Stated maximum image/output resolution and applicable mode; distinguish sensor, video and display.
Aspect Ratio: Extract explicitly labelled Aspect Ratio for the exact product in the Imaging context; preserve original value, qualifiers and units; null if ambiguous.
Sensor Type/Size: Stated sensor type and format/dimensions, with camera/lens scope.
File Formats: Explicit supported image/file formats, not compression codec assumed from extension.
Bit Depth: Stated bit depth and imaging/video mode; not resolution.
Color Spaces: Stated color space or gamut and conditions, not picture profile name alone.
Dust Reduction System: Explicit sensor cleaning/dust reduction system; weather sealing alone is insufficient.
Memory Card Type: Stated supported card types/standards and restrictions; not included card.
Image Stabilization: Stated stabilization technology and applicable lens/body/mode; do not infer optical from digital.
Lens: Stated lens configuration, focal length and/or aperture as labeled; preserve separate cameras.
Filter Thread: Explicit lens filter thread size and unit; not lens barrel diameter.
Zoom: Stated zoom capability and factor with optical/digital distinction.
Focus Range: Stated focus range or minimum focus distance with unit and lens/mode.
Viewfinder Type: Explicit viewfinder type; rear display not a viewfinder.
Viewfinder Size: Stated viewfinder display size and unit; not rear monitor size.
Viewfinder Pixel Count: Stated viewfinder dots/pixels with original label, not sensor pixels.
Viewfinder Eye Point: Stated viewfinder eyepoint/eye relief with unit and conditions.
Viewfinder Coverage: Stated frame coverage percentage, not display brightness.
Viewfinder Magnification: Stated magnification and reference lens/conditions if supplied.
Diopter Adjustment: Stated diopter range and unit; not lens power of product.
Display Screen: Stated rear display technology, size, resolution and articulation as available.
Screen Coverage: Stated display/frame coverage percentage; not viewfinder unless expressly labeled.
Diagonal Angle of View: Stated diagonal field of view and lens/mode; not horizontal/vertical angle.
ISO Sensitivity: Stated ISO range with normal/extended and still/video mode distinction.
Shutter: Stated shutter technology and speed range with mode context.
Remote Control: Explicit remote-control capability and supported mechanism; included controller separately.
Mirror Lock-Up: Explicit mirror lock-up feature; do not assume from camera type.
Metering Method: Stated exposure metering methods.
Exposure Modes: Stated exposure control modes, not scene modes unless labeled exposure modes.
Buffer/Continuous Shooting: Stated burst rate/capacity and file/shutter mode conditions.
White Balance Modes: Stated white-balance modes, not color space.
Flash Modes: Stated flash modes and supported conditions.
Built-in-Flash: Explicit integrated flash presence; external flash compatibility is separate.
Max Sync Speed: Stated maximum flash synchronization speed and unit; not maximum shutter speed.
Flash Compensation: Stated compensation range with EV and steps; not ambient exposure compensation.
Dedicated Flash System: Stated dedicated flash compatibility/system and modes.
External Flash Connection: Stated external flash connector or system; do not assume based on body shape.
Video Recording: Stated video capability; retain resolution, mode and limits where relevant.
File Size: Stated file-size limit or typical size with basis; not memory capacity.
Video Format: Stated video formats/codecs with distinctions between container and compression.
Exposure Control: Stated exposure control mechanism/settings; preserve mode context.
Exposure Compensation: Stated EV range and increment, not flash compensation.
Focus: Stated focusing mechanism/modes and relevant camera/lens.
Max Video Clip Length: Stated maximum clip duration and conditions; not battery runtime.
Audio Recording: Stated audio capture capability, format or microphone configuration.
Start-up Time: Explicit start-up latency and measurement conditions; not shutter lag.
Shutter Lag: Stated shutter lag with original unit and conditions.
Self Timer: Stated self-timer delays/modes; not recording duration.
Interval Recording: Stated interval capture support and settings; not burst rate.
Connectivity: Stated connectivity interfaces/protocols with exact generation and role.
Wi-Fi Capable: Explicit Wi-Fi capability; phone app compatibility alone does not establish Wi-Fi.
Battery: Stated battery type/capacity and scope; distinguish device battery from accessory.
AC Power Adapter: Stated power adapter support/model/input; distinguish included from optional.
Operating/Storage Temperature: Separate labeled operating and storage temperature ranges and units.
Width Value [CG]: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Height Value [CI]: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Weight Value [CM]: Product net weight with original unit and component scope; exclude shipping or gross weight.
Width Value [CO]: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Lenght Value: Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width.
Height Value [CS]: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value [CU]: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | China (3/3) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Q | Manufacturer SKU | Text or raw list | Text; preserve workbook guidance | CP.MA.00000814.01; CP.MA.00000815.01; CP.MA.00000816.01 (3/3) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (3/3) |
| W | Product Highlights | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| X | Included in the Box | Text or raw list | Text; preserve workbook guidance | DJI Air 3S x 1, DJI RC-N3 Remote Controller x 1, Intelligent Flight Battery x 1, (3/3) |
| Y | About the Brand | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Z | Includes Free | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AA | Lens Mount | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AB | Camera Format | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AC | Pixels | Text or raw list | Text; preserve workbook guidance | 100-6400 (12 MP) 100-3200 (48 MP and 50 MP) (3/3) |
| AD | Max Resolution | Text or raw list | Text; preserve workbook guidance | 4K (3/3) |
| AE | Aspect Ratio | Raw label(s) | Multiple DDF IDs | 16:9 (3/3) |
| AF | Sensor Type/Size | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AG | File Formats | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AH | Bit Depth | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AI | Color Spaces | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AJ | Dust Reduction System | Raw label(s) | DDF ID (check allowed code sheet) | No (3/3) |
| AK | Memory Card Type | Raw label(s) | Multiple DDF IDs | SD (3/3) |
| AL | Image Stabilization | Raw label(s) | Multiple DDF IDs | None (3/3) |
| AM | Lens | Text or raw list | Text; preserve workbook guidance | Wide-Angle Camera FOV: 84° Format Equivalent: 24 mm Aperture: f/1.8 Focus: 0.5 m (3/3) |
| AN | Filter Thread | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AO | Zoom | Text or raw list | Text; preserve workbook guidance | Wide-Angle Camera: 1-2.9x Medium Tele Camera: 3-9x (2/3) |
| AP | Focus Range | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AQ | Viewfinder Type | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AR | Viewfinder Size | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AS | Viewfinder Pixel Count | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AT | Viewfinder Eye Point | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AU | Viewfinder Coverage | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AV | Viewfinder Magnification | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AW | Diopter Adjustment | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AX | Display Screen | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AY | Screen Coverage | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AZ | Diagonal Angle of View | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BA | ISO Sensitivity | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BB | Shutter | Text or raw list | Text; preserve workbook guidance | Wide-Angle Camera 12MP Photo: 1/8000-2 s (2.5-8 s for simulated long exposure) 5 (3/3) |
| BC | Remote Control | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BD | Mirror Lock-Up | Raw label(s) | DDF ID (check allowed code sheet) | No (3/3) |
| BE | Metering Method | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BF | Exposure Modes | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BG | Buffer/Continuous Shooting | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BH | White Balance Modes | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BI | Flash Modes | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BJ | Built-in-Flash | Raw label(s) | DDF ID (check allowed code sheet) | No (3/3) |
| BK | Max Sync Speed | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BL | Flash Compensation | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BM | Dedicated Flash System | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BN | External Flash Connection | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BO | Video Recording | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BP | File Size | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BQ | Video Format | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BR | Exposure Control | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BS | Exposure Compensation | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BT | Focus | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BU | Max Video Clip Length | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BV | Audio Recording | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BW | Start-up Time | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BX | Shutter Lag | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BY | Self Timer | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BZ | Interval Recording | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| CA | Connectivity | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| CB | Wi-Fi Capable | Raw label(s) | DDF ID (check allowed code sheet) | Yes (3/3) |
| CC | Battery | Text or raw list | Text; preserve workbook guidance | 4276 mAh (3/3) |
| CD | AC Power Adapter | Text or raw list | Text; preserve workbook guidance | USB-C Power Adapter (3/3) |
| CE | Operating/Storage Temperature | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| CG | Width Value [CG] | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| CI | Height Value [CI] | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| CK | Length Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| CM | Weight Value [CM] | Number + source unit/context | Numeric field; paired unit where defined | 724 (3/3) |
| CO | Width Value [CO] | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| CQ | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| CS | Height Value [CS] | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| CU | Weight Value [CU] | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Camera/Drone Series + Kit/Controller + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Camera drone kits may include different controllers; drone flight time is not camera recording duration.

Fields requiring further interpretation or policy review:
| Field | Status |
| --- | --- |
| Aspect Ratio | generic fallback; review |

## 9. Research references
- https://www.dji.com/air-3s/specs — Manufacturer technical specifications; Wide and tele cameras have separate sensors and effective megapixels; video frame rate, encoding bitrate and flight-time test conditions are separate.

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 73 fields drafted |
| Product title | Proposed |
| Generic / policy review fields | 1 |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
