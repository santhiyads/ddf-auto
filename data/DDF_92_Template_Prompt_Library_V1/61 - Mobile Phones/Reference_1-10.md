# Mobile Phones — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Mobile Phones.xlsx`; Template version: 54.

Columns: **143**; AI-enabled: **73**; automatic: 7; rules: 28; excluded: 35; sample rows: 6. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 8806095511245 | Samsung Galaxy A35 8GB 128GB 5G SM-A356ELBPMEA Ice Blue |
| 5 | 8806095511153 | Samsung Galaxy A35 8GB 128GB 5G SM-A356ELVPMEA Lilac |
| 6 | 8806095511061 | Samsung Galaxy A35 8GB 128GB 5G SM-A356EZKPMEA Navy |
| 7 | 8806095510965 | Samsung Galaxy A35 8GB 128GB 5G SM-A356EZYPMEA Lemon |
| 8 | 8806095511214 | Samsung Galaxy A35 8GB 256GB 5G SM-A356ELBVMEA Ice Blue |
| 9 | 8806095511146 | Samsung Galaxy A35 8GB 256GB 5G SM-A356ELVVMEA Lilac |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://support.apple.com/en-in/105099) | Manufacturer technical guide | USB-C connector roles and supported capabilities differ; compatibility needs exact model. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Exact regional RAM/storage/network configuration matters. Virtual RAM differs from physical RAM; multiple cameras have distinct MP.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Brand Description | About the brand | Factual description of the named brand, not the retailer or unsupported promotional claims. |
| Y | Water Resistance Value | Water resistance; pressure rating | Original resistance rating and unit; not a guaranteed safe diving depth. |
| Z | Touch ID | Touch ID; relevant technical specification | Extract explicitly labelled Touch ID for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous. |
| AA | External Buttons & Connections | External Buttons & Connections; relevant technical specification | Extract explicitly labelled External Buttons & Connections for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous. |
| AB | System Requirements | System requirements; compatibility | Explicit required operating system, hardware and versions; distinguish minimum and recommended. |
| AC | Sensors | Sensors; relevant technical specification | Extract explicitly labelled Sensors for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous. |
| AD | Operating System | Operating System; relevant technical specification | Extract explicitly labelled Operating System for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous. |
| AE | Features | Features; highlights; specs | Distinct source-supported features of this exact product, retaining component and conditions. |
| AF | Intelligent Personal Assistant | Intelligent Personal Assistant; relevant technical specification | Extract explicitly labelled Intelligent Personal Assistant for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous. |
| AG | Built-In Apps | Built-In Apps; relevant technical specification | Extract explicitly labelled Built-In Apps for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous. |
| AH | Free Apps | Free Apps; relevant technical specification | Extract explicitly labelled Free Apps for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous. |
| AI | Processor family | Processor family; relevant technical specification | Extract explicitly labelled Processor family for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| AJ | Processor model | Processor model; relevant technical specification | Extract explicitly labelled Processor model for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| AK | Processor cores | Processor cores; relevant technical specification | Extract explicitly labelled Processor cores for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| AL | Other Processor Details | Other Processor Details; relevant technical specification | Extract explicitly labelled Other Processor Details for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| AN | Internal Capacity Value | Internal Capacity Value; specification or label | Extract the stated Internal Capacity measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| AP | External Capacity (Up to): Value | External Capacity (Up to): Value; specification or label | Extract the stated External Capacity (Up to): measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| AR | Memory (RAM) Value | Memory (RAM) Value; specification or label | Extract the stated Memory (RAM) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| AS | Display Type | Display technology; panel type | Stated display technology and construction, not size or resolution. |
| AU | Screen Size Value | Display diagonal; screen size | Selected display diagonal and original unit, not device width or screen protector diagonal. |
| AV | Resolution | Resolution; pixels | Stated resolution with original units and output context; distinguish native and supported input. |
| AW | Multi-Touch | Multi-Touch; technical specification | Extract explicit presence or absence of Multi-Touch; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AY | Rear Camera Value | Rear Camera Value; specification or label | Extract the stated Rear Camera measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| AZ | Rear Camera (Other Feature) | Rear Camera (Other Feature); relevant technical specification | Extract explicitly labelled Rear Camera (Other Feature) for the exact product in the Camera context; preserve original value, qualifiers and units; null if ambiguous. |
| BB | Front Camera Value | Front Camera Value; specification or label | Extract the stated Front Camera measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| BC | Flash | Flash; relevant technical specification | Extract explicitly labelled Flash for the exact product in the Camera context; preserve original value, qualifiers and units; null if ambiguous. |
| BD | Front Camera (Other Feature) | Front Camera (Other Feature); relevant technical specification | Extract explicitly labelled Front Camera (Other Feature) for the exact product in the Camera context; preserve original value, qualifiers and units; null if ambiguous. |
| BE | Retina Flash | Retina Flash; technical specification | Extract explicit presence or absence of Retina Flash; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| BF | Panorama | Panorama; technical specification | Extract explicit presence or absence of Panorama; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| BG | Speaker | Speaker; relevant technical specification | Extract explicitly labelled Speaker for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| BH | Audio Playback Format | Audio Playback Format; relevant technical specification | Extract explicitly labelled Audio Playback Format for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| BI | Headphones/Earphones | Headphones/Earphones; relevant technical specification | Extract explicitly labelled Headphones/Earphones for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| BJ | Bluetooth [BJ] | Bluetooth support | Explicit Bluetooth capability; preserve version when separately stated. |
| BK | Audio Recording | Audio recording; microphone | Stated audio capture capability, format or microphone configuration. |
| BL | Audio Playback | Audio Playback; relevant technical specification | Extract explicitly labelled Audio Playback for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| BM | Audio Calling | Audio Calling; relevant technical specification | Extract explicitly labelled Audio Calling for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| BN | Audio (Other Detail/Feature) | Audio (Other Detail/Feature); relevant technical specification | Extract explicitly labelled Audio (Other Detail/Feature) for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| BO | WiFi (Other Details) | WiFi (Other Details); relevant technical specification | Extract explicitly labelled WiFi (Other Details) for the exact product in the Network & Connectivity context; preserve original value, qualifiers and units; null if ambiguous. |
| BP | 4G LTE (Other Details) | 4G LTE (Other Details); relevant technical specification | Extract explicitly labelled 4G LTE (Other Details) for the exact product in the Network & Connectivity context; preserve original value, qualifiers and units; null if ambiguous. |
| BQ | Bluetooth (Other Details) | Bluetooth (Other Details); relevant technical specification | Extract explicitly labelled Bluetooth (Other Details) for the exact product in the Network & Connectivity context; preserve original value, qualifiers and units; null if ambiguous. |
| BR | Network  & Connectivity (Other Details) | Network  & Connectivity (Other Details); relevant technical specification | Extract explicitly labelled Network  & Connectivity (Other Details) for the exact product in the Network & Connectivity context; preserve original value, qualifiers and units; null if ambiguous. |
| BS | GPRS | GPRS; technical specification | Extract explicit presence or absence of GPRS; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| BT | Bluetooth [BT] | Bluetooth support | Explicit Bluetooth capability; preserve version when separately stated. |
| BU | 4G LTE | 4G LTE; technical specification | Extract explicit presence or absence of 4G LTE; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| BV | WiFi | Wi-Fi; WLAN | Explicit Wi-Fi capability and supported band/mode if stated. |
| BW | Video Playback Format | Video Playback Format; relevant technical specification | Extract explicitly labelled Video Playback Format for the exact product in the Video & TV context; preserve original value, qualifiers and units; null if ambiguous. |
| BX | Video Recording | Video recording; movie modes | Stated video capability; retain resolution, mode and limits where relevant. |
| BY | TV Connection | TV Connection; relevant technical specification | Extract explicitly labelled TV Connection for the exact product in the Video & TV context; preserve original value, qualifiers and units; null if ambiguous. |
| BZ | TV Connection (Other Details) | TV Connection (Other Details); relevant technical specification | Extract explicitly labelled TV Connection (Other Details) for the exact product in the Video & TV context; preserve original value, qualifiers and units; null if ambiguous. |
| CA | Charging | Charging method; charge system | Stated charging technology and included charging hardware, distinguishing capability from bundle contents. |
| CC | Battery Capacity Value | Battery Capacity Value; specification or label | Extract the stated Battery Capacity measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CE | Standby (Up To) Value | Standby (Up To) Value; specification or label | Extract the stated Standby (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CG | Wireless Talk Time (Up To) Value | Wireless Talk Time (Up To) Value; specification or label | Extract the stated Wireless Talk Time (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CI | Wire Audio Playback (Up To) Value | Wire Audio Playback (Up To) Value; specification or label | Extract the stated Wire Audio Playback (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CK | Wireless Video Playback (Up To) Value | Wireless Video Playback (Up To) Value; specification or label | Extract the stated Wireless Video Playback (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CM | Internet Use on 3G (Up To) Value | Internet Use on 3G (Up To) Value; specification or label | Extract the stated Internet Use on 3G (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CO | Internet Use on 4G LTE (Up To) Value | Internet Use on 4G LTE (Up To) Value; specification or label | Extract the stated Internet Use on 4G LTE (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CQ | Internet Use on WiFi (Up To) Value | Internet Use on WiFi (Up To) Value; specification or label | Extract the stated Internet Use on WiFi (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CR | Battery (Other Details) | Battery (Other Details); relevant technical specification | Extract explicitly labelled Battery (Other Details) for the exact product in the Power & Battery context; preserve original value, qualifiers and units; null if ambiguous. |
| DC | Operating temperature | Operating temperature range | Stated operating temperature range with original unit; not storage or charging temperature. |
| DD | Non Operating Temperature | Non Operating Temperature; relevant technical specification | Extract explicitly labelled Non Operating Temperature for the exact product in the Environment Requirements context; preserve original value, qualifiers and units; null if ambiguous. |
| DE | Relative humidity | Relative humidity; relevant technical specification | Extract explicitly labelled Relative humidity for the exact product in the Environment Requirements context; preserve original value, qualifiers and units; null if ambiguous. |
| DF | Operating altitude | Operating altitude; relevant technical specification | Extract explicitly labelled Operating altitude for the exact product in the Environment Requirements context; preserve original value, qualifiers and units; null if ambiguous. |
| DH | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |
| DJ | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| DL | Length Value | Dimensions; length | Explicit product length with unit and measurement scope; not strap/cable length unless specified. |
| DN | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| DO | Storage Type | Storage conditions | Stated ambient/chilled/frozen storage classification; not inferred from product category alone. |
| DQ | Minimum Temperature Value | Minimum Temperature Value; specification or label | Extract the stated Minimum Temperature measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| DS | Maximum Temperature Value | Maximum Temperature Value; specification or label | Extract the stated Maximum Temperature measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| DT | Safety Warnings | Warnings; safety information | Source-stated safety warnings; preserve substantive restrictions without introducing new claims. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Rear Camera Value, Battery Capacity Value] Exact regional RAM/storage/network configuration matters. Virtual RAM differs from physical RAM; multiple cameras have distinct MP.
[Processor model, Processor family] Exact regional configuration matters. CPU family/model, physical cores, threads, base clock and turbo clock are separate. Hybrid cores may have different clocks.
[Memory (RAM) Value] Installed RAM, maximum supported RAM, storage and virtual/extended memory differ. Soldered RAM does not imply empty slots.
[Internal Capacity Value] Nominal storage, usable storage, installed SSD/HDD and maximum supported storage are distinct.
[Screen Size Value, Display Type] Native pixel matrix, diagonal, panel technology, refresh rate, brightness and pixel density are different.
[Front Camera Value, Rear Camera Value] Front/rear and multiple camera modules have separate sensors; still MP and video dimensions/fps differ.
[Battery Capacity Value, Standby (Up To) Value] mAh, Wh and runtime differ; preserve typical/rated and mode/test conditions. Do not convert without voltage.
[Operating System] Installed OS version/edition differs from upgrade eligibility and compatible software.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Brand Description: Factual description of the named brand, not the retailer or unsupported promotional claims.
Water Resistance Value: Original resistance rating and unit; not a guaranteed safe diving depth.
Touch ID: Extract explicitly labelled Touch ID for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous.
External Buttons & Connections: Extract explicitly labelled External Buttons & Connections for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous.
System Requirements: Explicit required operating system, hardware and versions; distinguish minimum and recommended.
Sensors: Extract explicitly labelled Sensors for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous.
Operating System: Extract explicitly labelled Operating System for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous.
Features: Distinct source-supported features of this exact product, retaining component and conditions.
Intelligent Personal Assistant: Extract explicitly labelled Intelligent Personal Assistant for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous.
Built-In Apps: Extract explicitly labelled Built-In Apps for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous.
Free Apps: Extract explicitly labelled Free Apps for the exact product in the Product Detail context; preserve original value, qualifiers and units; null if ambiguous.
Processor family: Extract explicitly labelled Processor family for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Processor model: Extract explicitly labelled Processor model for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Processor cores: Extract explicitly labelled Processor cores for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Other Processor Details: Extract explicitly labelled Other Processor Details for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Internal Capacity Value: Extract the stated Internal Capacity measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
External Capacity (Up to): Value: Extract the stated External Capacity (Up to): measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Memory (RAM) Value: Extract the stated Memory (RAM) measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Display Type: Stated display technology and construction, not size or resolution.
Screen Size Value: Selected display diagonal and original unit, not device width or screen protector diagonal.
Resolution: Stated resolution with original units and output context; distinguish native and supported input.
Multi-Touch: Extract explicit presence or absence of Multi-Touch; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Rear Camera Value: Extract the stated Rear Camera measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Rear Camera (Other Feature): Extract explicitly labelled Rear Camera (Other Feature) for the exact product in the Camera context; preserve original value, qualifiers and units; null if ambiguous.
Front Camera Value: Extract the stated Front Camera measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Flash: Extract explicitly labelled Flash for the exact product in the Camera context; preserve original value, qualifiers and units; null if ambiguous.
Front Camera (Other Feature): Extract explicitly labelled Front Camera (Other Feature) for the exact product in the Camera context; preserve original value, qualifiers and units; null if ambiguous.
Retina Flash: Extract explicit presence or absence of Retina Flash; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Panorama: Extract explicit presence or absence of Panorama; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Speaker: Extract explicitly labelled Speaker for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous.
Audio Playback Format: Extract explicitly labelled Audio Playback Format for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous.
Headphones/Earphones: Extract explicitly labelled Headphones/Earphones for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous.
Bluetooth [BJ]: Explicit Bluetooth capability; preserve version when separately stated.
Audio Recording: Stated audio capture capability, format or microphone configuration.
Audio Playback: Extract explicitly labelled Audio Playback for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous.
Audio Calling: Extract explicitly labelled Audio Calling for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous.
Audio (Other Detail/Feature): Extract explicitly labelled Audio (Other Detail/Feature) for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous.
WiFi (Other Details): Extract explicitly labelled WiFi (Other Details) for the exact product in the Network & Connectivity context; preserve original value, qualifiers and units; null if ambiguous.
4G LTE (Other Details): Extract explicitly labelled 4G LTE (Other Details) for the exact product in the Network & Connectivity context; preserve original value, qualifiers and units; null if ambiguous.
Bluetooth (Other Details): Extract explicitly labelled Bluetooth (Other Details) for the exact product in the Network & Connectivity context; preserve original value, qualifiers and units; null if ambiguous.
Network  & Connectivity (Other Details): Extract explicitly labelled Network  & Connectivity (Other Details) for the exact product in the Network & Connectivity context; preserve original value, qualifiers and units; null if ambiguous.
GPRS: Extract explicit presence or absence of GPRS; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Bluetooth [BT]: Explicit Bluetooth capability; preserve version when separately stated.
4G LTE: Extract explicit presence or absence of 4G LTE; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
WiFi: Explicit Wi-Fi capability and supported band/mode if stated.
Video Playback Format: Extract explicitly labelled Video Playback Format for the exact product in the Video & TV context; preserve original value, qualifiers and units; null if ambiguous.
Video Recording: Stated video capability; retain resolution, mode and limits where relevant.
TV Connection: Extract explicitly labelled TV Connection for the exact product in the Video & TV context; preserve original value, qualifiers and units; null if ambiguous.
TV Connection (Other Details): Extract explicitly labelled TV Connection (Other Details) for the exact product in the Video & TV context; preserve original value, qualifiers and units; null if ambiguous.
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
Operating temperature: Stated operating temperature range with original unit; not storage or charging temperature.
Non Operating Temperature: Extract explicitly labelled Non Operating Temperature for the exact product in the Environment Requirements context; preserve original value, qualifiers and units; null if ambiguous.
Relative humidity: Extract explicitly labelled Relative humidity for the exact product in the Environment Requirements context; preserve original value, qualifiers and units; null if ambiguous.
Operating altitude: Extract explicitly labelled Operating altitude for the exact product in the Environment Requirements context; preserve original value, qualifiers and units; null if ambiguous.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Length Value: Explicit product length with unit and measurement scope; not strap/cable length unless specified.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Storage Type: Stated ambient/chilled/frozen storage classification; not inferred from product category alone.
Minimum Temperature Value: Extract the stated Minimum Temperature measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Maximum Temperature Value: Extract the stated Maximum Temperature measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Safety Warnings: Source-stated safety warnings; preserve substantive restrictions without introducing new claims.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Korea (the Republic of) (6/6) |
| P | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (6/6) |
| W | Brand Description | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| Y | Water Resistance Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/6) |
| Z | Touch ID | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AA | External Buttons & Connections | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AB | System Requirements | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AC | Sensors | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AD | Operating System | Text or raw list | Text; preserve workbook guidance | Android 14 (6/6) |
| AE | Features | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AF | Intelligent Personal Assistant | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AG | Built-In Apps | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AH | Free Apps | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| AI | Processor family | Text or raw list | Text; preserve workbook guidance | Exynos 1380 (6/6) |
| AJ | Processor model | Text or raw list | Text; preserve workbook guidance | Exynos 1380 (6/6) |
| AK | Processor cores | Text or raw list | Text; preserve workbook guidance | Octa-Core (6/6) |
| AL | Other Processor Details | Text or raw list | Text; preserve workbook guidance | CPU Speed : 2.4GHz, 2GHz (6/6) |
| AN | Internal Capacity Value | Number + source unit/context | Numeric field; paired unit where defined | 128; 256 (6/6) |
| AP | External Capacity (Up to): Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/6) |
| AR | Memory (RAM) Value | Number + source unit/context | Numeric field; paired unit where defined | 8 (6/6) |
| AS | Display Type | Raw label(s) | DDF ID (check allowed code sheet) | Super AMOLED (6/6) |
| AU | Screen Size Value | Number + source unit/context | Numeric field; paired unit where defined | 6.6 (6/6) |
| AV | Resolution | Text or raw list | Text; preserve workbook guidance | 1080 x 2340 (6/6) |
| AW | Multi-Touch | Raw label(s) | DDF ID (check allowed code sheet) | No (6/6) |
| AY | Rear Camera Value | Number + source unit/context | Numeric field; paired unit where defined | 50 (6/6) |
| AZ | Rear Camera (Other Feature) | Text or raw list | Text; preserve workbook guidance | Rear Camera - Resolution (Multiple) : 50.0 MP + 8.0 MP + 5.0 MP Rear Camera - F  (6/6) |
| BB | Front Camera Value | Number + source unit/context | Numeric field; paired unit where defined | 13 (6/6) |
| BC | Flash | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| BD | Front Camera (Other Feature) | Text or raw list | Text; preserve workbook guidance | Front Camera - Resolution : 13.0 MP Front Camera - F Number : F2.2 Front Camera  (6/6) |
| BE | Retina Flash | Raw label(s) | DDF ID (check allowed code sheet) |  (0/6) |
| BF | Panorama | Raw label(s) | DDF ID (check allowed code sheet) |  (0/6) |
| BG | Speaker | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| BH | Audio Playback Format | Raw label(s) | Multiple DDF IDs | M4A, 3GA, AAC, OGG, OGA, WAV, AMR, AWB, FLAC, MID, MIDI, XMF, MXMF, IMY, RTTTL,  (6/6) |
| BI | Headphones/Earphones | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| BJ | Bluetooth [BJ] | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| BK | Audio Recording | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| BL | Audio Playback | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| BM | Audio Calling | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| BN | Audio (Other Detail/Feature) | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| BO | WiFi (Other Details) | Text or raw list | Text; preserve workbook guidance | 802.11a/b/g/n/ac/ax 2.4GHz+5GHz, HE80, MIMO, 1024-QAM (6/6) |
| BP | 4G LTE (Other Details) | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| BQ | Bluetooth (Other Details) | Text or raw list | Text; preserve workbook guidance | Bluetooth v5.3 (6/6) |
| BR | Network  & Connectivity (Other Details) | Text or raw list | Text; preserve workbook guidance | USB Interface : USB Type-C USB Version : USB 2.0 Location Technology : GPS, Glon (6/6) |
| BS | GPRS | Raw label(s) | DDF ID (check allowed code sheet) |  (0/6) |
| BT | Bluetooth [BT] | Raw label(s) | DDF ID (check allowed code sheet) | Yes (6/6) |
| BU | 4G LTE | Raw label(s) | DDF ID (check allowed code sheet) |  (0/6) |
| BV | WiFi | Raw label(s) | DDF ID (check allowed code sheet) | Yes (6/6) |
| BW | Video Playback Format | Raw label(s) | Multiple DDF IDs | MP4, M4V, 3GP, 3G2, AVI, FLV, MKV, WEBM (6/6) |
| BX | Video Recording | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| BY | TV Connection | Raw label(s) | Multiple DDF IDs |  (0/6) |
| BZ | TV Connection (Other Details) | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| CA | Charging | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| CC | Battery Capacity Value | Number + source unit/context | Numeric field; paired unit where defined | 5000 (6/6) |
| CE | Standby (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/6) |
| CG | Wireless Talk Time (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined | 83 (6/6) |
| CI | Wire Audio Playback (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/6) |
| CK | Wireless Video Playback (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined | 26 (6/6) |
| CM | Internet Use on 3G (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/6) |
| CO | Internet Use on 4G LTE (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined | 23 (6/6) |
| CQ | Internet Use on WiFi (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined | 22 (6/6) |
| CR | Battery (Other Details) | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| DC | Operating temperature | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| DD | Non Operating Temperature | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| DE | Relative humidity | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| DF | Operating altitude | Text or raw list | Text; preserve workbook guidance |  (0/6) |
| DH | Weight Value | Number + source unit/context | Numeric field; paired unit where defined | 209 (6/6) |
| DJ | Height Value | Number + source unit/context | Numeric field; paired unit where defined | 161.7 (6/6) |
| DL | Length Value | Number + source unit/context | Numeric field; paired unit where defined | 78 (6/6) |
| DN | Width Value | Number + source unit/context | Numeric field; paired unit where defined | 8.2 (6/6) |
| DO | Storage Type | Raw label(s) | DDF ID (check allowed code sheet) |  (0/6) |
| DQ | Minimum Temperature Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/6) |
| DS | Maximum Temperature Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/6) |
| DT | Safety Warnings | Text or raw list | Text; preserve workbook guidance |  (0/6) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + RAM + Storage + Network + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Exact regional RAM/storage/network configuration matters. Virtual RAM differs from physical RAM; multiple cameras have distinct MP.

Fields requiring further interpretation or policy review:
| Field | Status |
| --- | --- |
| Touch ID | generic fallback; review |
| External Buttons & Connections | generic fallback; review |
| Sensors | generic fallback; review |
| Operating System | generic fallback; review |
| Intelligent Personal Assistant | generic fallback; review |
| Built-In Apps | generic fallback; review |
| Free Apps | generic fallback; review |
| Processor family | generic fallback; review |
| Processor model | generic fallback; review |
| Processor cores | generic fallback; review |
| Other Processor Details | generic fallback; review |
| Rear Camera (Other Feature) | generic fallback; review |
| Flash | generic fallback; review |
| Front Camera (Other Feature) | generic fallback; review |
| Speaker | generic fallback; review |
| Audio Playback Format | generic fallback; review |
| Headphones/Earphones | generic fallback; review |
| Audio Playback | generic fallback; review |
| Audio Calling | generic fallback; review |
| Audio (Other Detail/Feature) | generic fallback; review |
| WiFi (Other Details) | generic fallback; review |
| 4G LTE (Other Details) | generic fallback; review |
| Bluetooth (Other Details) | generic fallback; review |
| Network  & Connectivity (Other Details) | generic fallback; review |
| Video Playback Format | generic fallback; review |
| TV Connection | generic fallback; review |
| TV Connection (Other Details) | generic fallback; review |
| Battery (Other Details) | generic fallback; review |
| Non Operating Temperature | generic fallback; review |
| Relative humidity | generic fallback; review |
| Operating altitude | generic fallback; review |

## 9. Research references
- https://support.apple.com/en-in/105099 — Manufacturer technical guide; USB-C connector roles and supported capabilities differ; compatibility needs exact model. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Related-category web guidance only |
| Domain tips | Draft |
| Context-aware instructions | 73 fields drafted |
| Product title | Proposed |
| Generic / policy review fields | 31 |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
