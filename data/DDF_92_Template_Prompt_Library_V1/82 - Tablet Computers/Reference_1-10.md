# Tablet Computers — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Tablet Computers.xlsx`; Template version: 22.

Columns: **162**; AI-enabled: **88**; automatic: 7; rules: 32; excluded: 35; sample rows: 3. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 198153359707 | Lenovo Tab M11 11" Wi-Fi 8GB 128GB With Folio Case + Tab Pen ZADA0351AE Luna Grey |
| 5 | 197530441752 | Lenovo Tab K11 11" Wi-Fi 8GB 128GB With Folio Keyboard + Tab Pen ZADL0069AE Luna Grey |
| 6 | 198153054237 | Lenovo Tab Plus 11" Wi-Fi 8GB 256GB With Sleeve ZADX0108AE Luna Grey |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://support.apple.com/en-in/105099) | Manufacturer technical guide | USB-C connector roles and supported capabilities differ; compatibility needs exact model. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Wi-Fi and cellular variants differ; cellular data does not necessarily establish voice calls. Accessories in bundle differ by MPN.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Graphics Adapter | Graphics Adapter; relevant technical specification | Extract explicitly labelled Graphics Adapter for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous. |
| X | Graphics Adapter Family | Graphics Adapter Family; relevant technical specification | Extract explicitly labelled Graphics Adapter Family for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous. |
| Y | Tablet Type | Tablet Type; relevant technical specification | Extract explicitly labelled Tablet Type for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous. |
| Z | Operating System (OS) | Operating System (OS); relevant technical specification | Extract explicitly labelled Operating System (OS) for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous. |
| AA | Color | Colour; colorway; shade | Actual product colour or official shade for the selected variant; distinguish material and finish. |
| AB | Default Application(s) | Default Application(s); relevant technical specification | Extract explicitly labelled Default Application(s) for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous. |
| AC | Finger Print Reader | Finger Print Reader; technical specification | Extract explicit presence or absence of Finger Print Reader; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AD | Instant Messaging (IM) | Instant Messaging (IM); technical specification | Extract explicit presence or absence of Instant Messaging (IM); Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AE | E-mailAccess | E-mailAccess; technical specification | Extract explicit presence or absence of E-mailAccess; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AF | Voice Call | Voice Call; technical specification | Extract explicit presence or absence of Voice Call; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AH | Screen Size Value | Display diagonal; screen size | Selected display diagonal and original unit, not device width or screen protector diagonal. |
| AI | Display Resolution (In Pixels) | Resolution; native pixels | Exact display pixel matrix, not camera resolution or marketing-only HD label. |
| AJ | Touchscreen | Touchscreen; technical specification | Extract explicit presence or absence of Touchscreen; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AK | LED Backlight | LED Backlight; technical specification | Extract explicit presence or absence of LED Backlight; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AL | Multi-Touch | Multi-Touch; technical specification | Extract explicit presence or absence of Multi-Touch; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AM | Dual-Touch | Dual-Touch; technical specification | Extract explicit presence or absence of Dual-Touch; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AO | Pixel Density Value | Pixel density; PPI | Stated display pixel density and original unit; not resolution. |
| AQ | Processor Frequency Value | Processor Frequency Value; specification or label | Extract the stated Processor Frequency measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| AS | Processor Boost Frequency Value | Processor Boost Frequency Value; specification or label | Extract the stated Processor Boost Frequency measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| AT | Processor Family | Processor Family; relevant technical specification | Extract explicitly labelled Processor Family for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| AU | Processor Model | Processor Model; relevant technical specification | Extract explicitly labelled Processor Model for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| AV | Processor Core(s) | Processor Core(s); relevant technical specification | Extract explicitly labelled Processor Core(s) for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| AW | Processor Operating Mode | Processor Operating Mode; relevant technical specification | Extract explicitly labelled Processor Operating Mode for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| AX | Coprocessor | Coprocessor; technical specification | Extract explicit presence or absence of Coprocessor; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AY | Processor (Other Detail/s) | Processor (Other Detail/s); relevant technical specification | Extract explicitly labelled Processor (Other Detail/s) for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| BA | Internal Memory Value | Internal Memory Value; specification or label | Extract the stated Internal Memory measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| BC | Maximum Internal Memory Value | Maximum Internal Memory Value; specification or label | Extract the stated Maximum Internal Memory measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| BE | Random Access Memory (RAM) Value | Random Access Memory (RAM) Value; specification or label | Extract the stated Random Access Memory (RAM) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| BF | Internal Memory Type | Internal Memory Type; relevant technical specification | Extract explicitly labelled Internal Memory Type for the exact product in the Internal Memory context; preserve original value, qualifiers and units; null if ambiguous. |
| BH | Internal Capacity Value | Internal Capacity Value; specification or label | Extract the stated Internal Capacity measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| BJ | External Capacity (Up To) Value | External Capacity (Up To) Value; specification or label | Extract the stated External Capacity (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| BK | Storage Media | Storage Media; relevant technical specification | Extract explicitly labelled Storage Media for the exact product in the Storage & Capacity context; preserve original value, qualifiers and units; null if ambiguous. |
| BL | Card Reader Integrated | Card Reader Integrated; technical specification | Extract explicit presence or absence of Card Reader Integrated; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| BM | Compatible Memory Cards | Compatible Memory Cards; relevant technical specification | Extract explicitly labelled Compatible Memory Cards for the exact product in the Storage & Capacity context; preserve original value, qualifiers and units; null if ambiguous. |
| BN | Built-in Speaker(s) | Built-in Speaker(s); technical specification | Extract explicit presence or absence of Built-in Speaker(s); Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| BO | Number(s) of Built-in Speaker | Number(s) of Built-in Speaker; relevant technical specification | Extract explicitly labelled Number(s) of Built-in Speaker for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| BP | Built-in Microphone | Built-in Microphone; technical specification | Extract explicit presence or absence of Built-in Microphone; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| BQ | Audio Playback Format | Audio Playback Format; relevant technical specification | Extract explicitly labelled Audio Playback Format for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| BR | Audio System | Audio System; relevant technical specification | Extract explicitly labelled Audio System for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| BS | Rear Camera | Rear Camera; technical specification | Extract explicit presence or absence of Rear Camera; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| BU | Rear Camera Resolution Value | Rear Camera Resolution Value; specification or label | Extract the stated Rear Camera Resolution measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| BV | Front Camera | Front Camera; technical specification | Extract explicit presence or absence of Front Camera; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| BX | Front Camera Resolution Value | Front Camera Resolution Value; specification or label | Extract the stated Front Camera Resolution measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| BY | Digital Zoom | Digital Zoom; relevant technical specification | Extract explicitly labelled Digital Zoom for the exact product in the Camera context; preserve original value, qualifiers and units; null if ambiguous. |
| BZ | Auto Focus | Auto Focus; technical specification | Extract explicit presence or absence of Auto Focus; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| CA | Face Detection | Face Detection; technical specification | Extract explicit presence or absence of Face Detection; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| CB | Video Recording | Video recording; movie modes | Stated video capability; retain resolution, mode and limits where relevant. |
| CC | Maximum Video Resolution (in Pixels) | Maximum Video Resolution (in Pixels); relevant technical specification | Extract explicitly labelled Maximum Video Resolution (in Pixels) for the exact product in the Camera context; preserve original value, qualifiers and units; null if ambiguous. |
| CD | Video Recording Modes | Video Recording Modes; relevant technical specification | Extract explicitly labelled Video Recording Modes for the exact product in the Camera context; preserve original value, qualifiers and units; null if ambiguous. |
| CF | Video Capturing Speed Value | Video Capturing Speed Value; specification or label | Extract the stated Video Capturing Speed measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CG | Video Stabilizer | Video Stabilizer; technical specification | Extract explicit presence or absence of Video Stabilizer; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| CH | Swivel Camera | Swivel Camera; technical specification | Extract explicit presence or absence of Swivel Camera; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| CI | Geo-tagging | Geo-tagging; technical specification | Extract explicit presence or absence of Geo-tagging; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| CJ | MicrophoneIn | MicrophoneIn; technical specification | Extract explicit presence or absence of MicrophoneIn; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| CK | HeadphoneOut | HeadphoneOut; technical specification | Extract explicit presence or absence of HeadphoneOut; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| CM | Headphone Connectivity Value | Headphone Connectivity Value; specification or label | Extract the stated Headphone Connectivity measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CN | MobileHigh-DefinitionLink(MHL) | MobileHigh-DefinitionLink(MHL); technical specification | Extract explicit presence or absence of MobileHigh-DefinitionLink(MHL); Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| CO | DC-InJack | DC-InJack; technical specification | Extract explicit presence or absence of DC-InJack; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| CP | Lightning Connector | Lightning Connector; technical specification | Extract explicit presence or absence of Lightning Connector; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| CQ | USB 2.0 Port | USB 2.0 Port; technical specification | Extract explicit presence or absence of USB 2.0 Port; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| CR | Maximum USB 2.0 Port(s) Slot | Maximum USB 2.0 Port(s) Slot; relevant technical specification | Extract explicitly labelled Maximum USB 2.0 Port(s) Slot for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous. |
| CS | USB 3.0 Port | USB 3.0 Port; technical specification | Extract explicit presence or absence of USB 3.0 Port; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| CT | Maximum USB 3.0 Port Slot(s) | Maximum USB 3.0 Port Slot(s); relevant technical specification | Extract explicitly labelled Maximum USB 3.0 Port Slot(s) for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous. |
| CU | Maximum Serial Port(s) | Maximum Serial Port(s); relevant technical specification | Extract explicitly labelled Maximum Serial Port(s) for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous. |
| CV | Docking Connector Type | Docking Connector Type; relevant technical specification | Extract explicitly labelled Docking Connector Type for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous. |
| CW | 3G | 3G; technical specification | Extract explicit presence or absence of 3G; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| CX | 4G | 4G; technical specification | Extract explicit presence or absence of 4G; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| CY | Bluetooth | Bluetooth support | Explicit Bluetooth capability; preserve version when separately stated. |
| CZ | Bluetooth Version | Bluetooth version | Stated Bluetooth version, not codec or profile. |
| DA | WiFi Direct | WiFi Direct; technical specification | Extract explicit presence or absence of WiFi Direct; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| DB | WiFi Standards | WiFi Standards; relevant technical specification | Extract explicitly labelled WiFi Standards for the exact product in the Network & Connectivity context; preserve original value, qualifiers and units; null if ambiguous. |
| DC | Airplay | Airplay; technical specification | Extract explicit presence or absence of Airplay; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| DD | Charging | Charging method; charge system | Stated charging technology and included charging hardware, distinguishing capability from bundle contents. |
| DF | Battery Capacity Value | Battery Capacity Value; specification or label | Extract the stated Battery Capacity measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| DH | Standby (Up To) Value | Standby (Up To) Value; specification or label | Extract the stated Standby (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| DJ | Wireless Talk Time (Up To) Value | Wireless Talk Time (Up To) Value; specification or label | Extract the stated Wireless Talk Time (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| DL | Wire Audio Playback (Up To) Value | Wire Audio Playback (Up To) Value; specification or label | Extract the stated Wire Audio Playback (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| DN | Wireless Video Playback (Up To) Value | Wireless Video Playback (Up To) Value; specification or label | Extract the stated Wireless Video Playback (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| DP | Internet Use on 3G (Up To) Value | Internet Use on 3G (Up To) Value; specification or label | Extract the stated Internet Use on 3G (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| DR | Internet Use on 4G LTE (Up To) Value | Internet Use on 4G LTE (Up To) Value; specification or label | Extract the stated Internet Use on 4G LTE (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| DT | Internet Use on WiFi (Up To) Value | Internet Use on WiFi (Up To) Value; specification or label | Extract the stated Internet Use on WiFi (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| DU | Battery (Other Details) | Battery (Other Details); relevant technical specification | Extract explicitly labelled Battery (Other Details) for the exact product in the Power & Battery context; preserve original value, qualifiers and units; null if ambiguous. |
| DW | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| DY | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| EA | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| EC | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Internal Memory Value, Internal Capacity Value, Voice Call, 3G, 4G] Wi-Fi and cellular variants differ; cellular data does not necessarily establish voice calls. Accessories in bundle differ by MPN.
[Processor Model, Processor Family, Processor Frequency Value, Processor Boost Frequency Value, Processor Core(s)] Exact regional configuration matters. CPU family/model, physical cores, threads, base clock and turbo clock are separate. Hybrid cores may have different clocks.
[Graphics Adapter, Graphics Adapter Family] Integrated and discrete GPU are distinct; shared system memory is not dedicated VRAM.
[Internal Memory Value, Random Access Memory (RAM) Value, Maximum Internal Memory Value, Internal Memory Type] Installed RAM, maximum supported RAM, storage and virtual/extended memory differ. Soldered RAM does not imply empty slots.
[Internal Capacity Value, Storage Media] Nominal storage, usable storage, installed SSD/HDD and maximum supported storage are distinct.
[Display Resolution (In Pixels), Screen Size Value, Pixel Density Value] Native pixel matrix, diagonal, panel technology, refresh rate, brightness and pixel density are different.
[USB 2.0 Port, USB 3.0 Port, Docking Connector Type] USB-C is a connector, not proof of data speed, charging or video output. Distinguish port count and supported protocol.
[Rear Camera Resolution Value, Front Camera Resolution Value, Video Capturing Speed Value, Maximum Video Resolution (in Pixels)] Front/rear and multiple camera modules have separate sensors; still MP and video dimensions/fps differ.
[Battery Capacity Value, Standby (Up To) Value] mAh, Wh and runtime differ; preserve typical/rated and mode/test conditions. Do not convert without voltage.
[Operating System (OS)] Installed OS version/edition differs from upgrade eligibility and compatible software.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Graphics Adapter: Extract explicitly labelled Graphics Adapter for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous.
Graphics Adapter Family: Extract explicitly labelled Graphics Adapter Family for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous.
Tablet Type: Extract explicitly labelled Tablet Type for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous.
Operating System (OS): Extract explicitly labelled Operating System (OS) for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous.
Color: Actual product colour or official shade for the selected variant; distinguish material and finish.
Default Application(s): Extract explicitly labelled Default Application(s) for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous.
Finger Print Reader: Extract explicit presence or absence of Finger Print Reader; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Instant Messaging (IM): Extract explicit presence or absence of Instant Messaging (IM); Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
E-mailAccess: Extract explicit presence or absence of E-mailAccess; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Voice Call: Extract explicit presence or absence of Voice Call; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Screen Size Value: Selected display diagonal and original unit, not device width or screen protector diagonal.
Display Resolution (In Pixels): Exact display pixel matrix, not camera resolution or marketing-only HD label.
Touchscreen: Extract explicit presence or absence of Touchscreen; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
LED Backlight: Extract explicit presence or absence of LED Backlight; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Multi-Touch: Extract explicit presence or absence of Multi-Touch; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Dual-Touch: Extract explicit presence or absence of Dual-Touch; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Pixel Density Value: Stated display pixel density and original unit; not resolution.
Processor Frequency Value: Extract the stated Processor Frequency measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Processor Boost Frequency Value: Extract the stated Processor Boost Frequency measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Processor Family: Extract explicitly labelled Processor Family for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Processor Model: Extract explicitly labelled Processor Model for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Processor Core(s): Extract explicitly labelled Processor Core(s) for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Processor Operating Mode: Extract explicitly labelled Processor Operating Mode for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Coprocessor: Extract explicit presence or absence of Coprocessor; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Processor (Other Detail/s): Extract explicitly labelled Processor (Other Detail/s) for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Internal Memory Value: Extract the stated Internal Memory measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Maximum Internal Memory Value: Extract the stated Maximum Internal Memory measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Random Access Memory (RAM) Value: Extract the stated Random Access Memory (RAM) measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Internal Memory Type: Extract explicitly labelled Internal Memory Type for the exact product in the Internal Memory context; preserve original value, qualifiers and units; null if ambiguous.
Internal Capacity Value: Extract the stated Internal Capacity measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
External Capacity (Up To) Value: Extract the stated External Capacity (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Storage Media: Extract explicitly labelled Storage Media for the exact product in the Storage & Capacity context; preserve original value, qualifiers and units; null if ambiguous.
Card Reader Integrated: Extract explicit presence or absence of Card Reader Integrated; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Compatible Memory Cards: Extract explicitly labelled Compatible Memory Cards for the exact product in the Storage & Capacity context; preserve original value, qualifiers and units; null if ambiguous.
Built-in Speaker(s): Extract explicit presence or absence of Built-in Speaker(s); Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Number(s) of Built-in Speaker: Extract explicitly labelled Number(s) of Built-in Speaker for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous.
Built-in Microphone: Extract explicit presence or absence of Built-in Microphone; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Audio Playback Format: Extract explicitly labelled Audio Playback Format for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous.
Audio System: Extract explicitly labelled Audio System for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous.
Rear Camera: Extract explicit presence or absence of Rear Camera; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Rear Camera Resolution Value: Extract the stated Rear Camera Resolution measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Front Camera: Extract explicit presence or absence of Front Camera; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Front Camera Resolution Value: Extract the stated Front Camera Resolution measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Digital Zoom: Extract explicitly labelled Digital Zoom for the exact product in the Camera context; preserve original value, qualifiers and units; null if ambiguous.
Auto Focus: Extract explicit presence or absence of Auto Focus; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Face Detection: Extract explicit presence or absence of Face Detection; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Video Recording: Stated video capability; retain resolution, mode and limits where relevant.
Maximum Video Resolution (in Pixels): Extract explicitly labelled Maximum Video Resolution (in Pixels) for the exact product in the Camera context; preserve original value, qualifiers and units; null if ambiguous.
Video Recording Modes: Extract explicitly labelled Video Recording Modes for the exact product in the Camera context; preserve original value, qualifiers and units; null if ambiguous.
Video Capturing Speed Value: Extract the stated Video Capturing Speed measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Video Stabilizer: Extract explicit presence or absence of Video Stabilizer; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Swivel Camera: Extract explicit presence or absence of Swivel Camera; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Geo-tagging: Extract explicit presence or absence of Geo-tagging; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
MicrophoneIn: Extract explicit presence or absence of MicrophoneIn; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
HeadphoneOut: Extract explicit presence or absence of HeadphoneOut; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Headphone Connectivity Value: Extract the stated Headphone Connectivity measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
MobileHigh-DefinitionLink(MHL): Extract explicit presence or absence of MobileHigh-DefinitionLink(MHL); Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
DC-InJack: Extract explicit presence or absence of DC-InJack; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Lightning Connector: Extract explicit presence or absence of Lightning Connector; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
USB 2.0 Port: Extract explicit presence or absence of USB 2.0 Port; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Maximum USB 2.0 Port(s) Slot: Extract explicitly labelled Maximum USB 2.0 Port(s) Slot for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous.
USB 3.0 Port: Extract explicit presence or absence of USB 3.0 Port; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Maximum USB 3.0 Port Slot(s): Extract explicitly labelled Maximum USB 3.0 Port Slot(s) for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous.
Maximum Serial Port(s): Extract explicitly labelled Maximum Serial Port(s) for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous.
Docking Connector Type: Extract explicitly labelled Docking Connector Type for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous.
3G: Extract explicit presence or absence of 3G; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
4G: Extract explicit presence or absence of 4G; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Bluetooth: Explicit Bluetooth capability; preserve version when separately stated.
Bluetooth Version: Stated Bluetooth version, not codec or profile.
WiFi Direct: Extract explicit presence or absence of WiFi Direct; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
WiFi Standards: Extract explicitly labelled WiFi Standards for the exact product in the Network & Connectivity context; preserve original value, qualifiers and units; null if ambiguous.
Airplay: Extract explicit presence or absence of Airplay; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Charging: Stated charging technology and included charging hardware, distinguishing capability from bundle contents.
Battery Capacity Value: Extract the stated Battery Capacity measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Standby (Up To) Value: Extract the stated Standby (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Wireless Talk Time (Up To) Value: Extract the stated Wireless Talk Time (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Wire Audio Playback (Up To) Value: Extract the stated Wire Audio Playback (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Wireless Video Playback (Up To) Value: Extract the stated Wireless Video Playback (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Internet Use on 3G (Up To) Value: Extract the stated Internet Use on 3G (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Internet Use on 4G LTE (Up To) Value: Extract the stated Internet Use on 4G LTE (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Internet Use on WiFi (Up To) Value: Extract the stated Internet Use on WiFi (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Battery (Other Details): Extract explicitly labelled Battery (Other Details) for the exact product in the Power & Battery context; preserve original value, qualifiers and units; null if ambiguous.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Lenght Value: Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | China (3/3) |
| P | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (3/3) |
| W | Graphics Adapter | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| X | Graphics Adapter Family | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Y | Tablet Type | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| Z | Operating System (OS) | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AA | Color | Text or raw list | Text; preserve workbook guidance | Luna Grey (3/3) |
| AB | Default Application(s) | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| AC | Finger Print Reader | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| AD | Instant Messaging (IM) | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| AE | E-mailAccess | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| AF | Voice Call | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| AH | Screen Size Value | Number + source unit/context | Numeric field; paired unit where defined | 11 (3/3) |
| AI | Display Resolution (In Pixels) | Text or raw list | Text; preserve workbook guidance | 1920 x 1200; 2000 x 1200 (3/3) |
| AJ | Touchscreen | Raw label(s) | DDF ID (check allowed code sheet) | Yes (3/3) |
| AK | LED Backlight | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| AL | Multi-Touch | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| AM | Dual-Touch | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| AO | Pixel Density Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AQ | Processor Frequency Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AS | Processor Boost Frequency Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| AT | Processor Family | Text or raw list | Text; preserve workbook guidance | MediaTek Helio G88; MediaTek SoC Platform; MediaTek G99 (3/3) |
| AU | Processor Model | Text or raw list | Text; preserve workbook guidance | MediaTek Helio G88; MediaTek SoC Platform; MediaTek G99 (3/3) |
| AV | Processor Core(s) | Text or raw list | Text; preserve workbook guidance | 8 (3/3) |
| AW | Processor Operating Mode | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| AX | Coprocessor | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| AY | Processor (Other Detail/s) | Text or raw list | Text; preserve workbook guidance | CPU : Octa-Core GPU : ARM Mali-G52 MC2 GPU; MediaTek G99 Octa-Core (3/3) |
| BA | Internal Memory Value | Number + source unit/context | Numeric field; paired unit where defined | 128; 256 (3/3) |
| BC | Maximum Internal Memory Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| BE | Random Access Memory (RAM) Value | Number + source unit/context | Numeric field; paired unit where defined | 8 (3/3) |
| BF | Internal Memory Type | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BH | Internal Capacity Value | Number + source unit/context | Numeric field; paired unit where defined | 128; 256 (3/3) |
| BJ | External Capacity (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| BK | Storage Media | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| BL | Card Reader Integrated | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| BM | Compatible Memory Cards | Raw label(s) | Multiple DDF IDs |  (0/3) |
| BN | Built-in Speaker(s) | Raw label(s) | DDF ID (check allowed code sheet) | Yes (3/3) |
| BO | Number(s) of Built-in Speaker | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BP | Built-in Microphone | Raw label(s) | DDF ID (check allowed code sheet) | Yes (3/3) |
| BQ | Audio Playback Format | Raw label(s) | Multiple DDF IDs |  (0/3) |
| BR | Audio System | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| BS | Rear Camera | Raw label(s) | DDF ID (check allowed code sheet) | Yes (3/3) |
| BU | Rear Camera Resolution Value | Number + source unit/context | Numeric field; paired unit where defined | 8; 13 (3/3) |
| BV | Front Camera | Raw label(s) | DDF ID (check allowed code sheet) | Yes (3/3) |
| BX | Front Camera Resolution Value | Number + source unit/context | Numeric field; paired unit where defined | 8 (3/3) |
| BY | Digital Zoom | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| BZ | Auto Focus | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| CA | Face Detection | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| CB | Video Recording | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| CC | Maximum Video Resolution (in Pixels) | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| CD | Video Recording Modes | Raw label(s) | Multiple DDF IDs |  (0/3) |
| CF | Video Capturing Speed Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| CG | Video Stabilizer | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| CH | Swivel Camera | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| CI | Geo-tagging | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| CJ | MicrophoneIn | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| CK | HeadphoneOut | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| CM | Headphone Connectivity Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| CN | MobileHigh-DefinitionLink(MHL) | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| CO | DC-InJack | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| CP | Lightning Connector | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| CQ | USB 2.0 Port | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| CR | Maximum USB 2.0 Port(s) Slot | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| CS | USB 3.0 Port | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| CT | Maximum USB 3.0 Port Slot(s) | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| CU | Maximum Serial Port(s) | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| CV | Docking Connector Type | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| CW | 3G | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| CX | 4G | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| CY | Bluetooth | Raw label(s) | DDF ID (check allowed code sheet) | Yes (3/3) |
| CZ | Bluetooth Version | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| DA | WiFi Direct | Raw label(s) | DDF ID (check allowed code sheet) | Yes (3/3) |
| DB | WiFi Standards | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| DC | Airplay | Raw label(s) | DDF ID (check allowed code sheet) |  (0/3) |
| DD | Charging | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| DF | Battery Capacity Value | Number + source unit/context | Numeric field; paired unit where defined | 7040; 8600 (3/3) |
| DH | Standby (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| DJ | Wireless Talk Time (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| DL | Wire Audio Playback (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| DN | Wireless Video Playback (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| DP | Internet Use on 3G (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| DR | Internet Use on 4G LTE (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| DT | Internet Use on WiFi (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/3) |
| DU | Battery (Other Details) | Text or raw list | Text; preserve workbook guidance |  (0/3) |
| DW | Width Value | Number + source unit/context | Numeric field; paired unit where defined | 7.15; 7.77 (3/3) |
| DY | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined | 166.31; 174.25 (3/3) |
| EA | Height Value | Number + source unit/context | Numeric field; paired unit where defined | 255.26; 268.3 (3/3) |
| EC | Weight Value | Number + source unit/context | Numeric field; paired unit where defined | 465; 496; 650 (3/3) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Screen Size + Connectivity + RAM + Storage + Bundle + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Wi-Fi and cellular variants differ; cellular data does not necessarily establish voice calls. Accessories in bundle differ by MPN.

Fields requiring further interpretation or policy review:
| Field | Status |
| --- | --- |
| Graphics Adapter | generic fallback; review |
| Graphics Adapter Family | generic fallback; review |
| Tablet Type | generic fallback; review |
| Operating System (OS) | generic fallback; review |
| Default Application(s) | generic fallback; review |
| Processor Family | generic fallback; review |
| Processor Model | generic fallback; review |
| Processor Core(s) | generic fallback; review |
| Processor Operating Mode | generic fallback; review |
| Processor (Other Detail/s) | generic fallback; review |
| Internal Memory Type | generic fallback; review |
| Storage Media | generic fallback; review |
| Compatible Memory Cards | generic fallback; review |
| Number(s) of Built-in Speaker | generic fallback; review |
| Audio Playback Format | generic fallback; review |
| Audio System | generic fallback; review |
| Digital Zoom | generic fallback; review |
| Maximum Video Resolution (in Pixels) | generic fallback; review |
| Video Recording Modes | generic fallback; review |
| Maximum USB 2.0 Port(s) Slot | generic fallback; review |
| Maximum USB 3.0 Port Slot(s) | generic fallback; review |
| Maximum Serial Port(s) | generic fallback; review |
| Docking Connector Type | generic fallback; review |
| WiFi Standards | generic fallback; review |
| Battery (Other Details) | generic fallback; review |

## 9. Research references
- https://support.apple.com/en-in/105099 — Manufacturer technical guide; USB-C connector roles and supported capabilities differ; compatibility needs exact model. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Related-category web guidance only |
| Domain tips | Draft |
| Context-aware instructions | 88 fields drafted |
| Product title | Proposed |
| Generic / policy review fields | 25 |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
