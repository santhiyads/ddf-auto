# Laptops — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Laptops.xlsx`; Template version: 41.

Columns: **221**; AI-enabled: **136**; automatic: 7; rules: 43; excluded: 35; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 197531821126 | Lenovo IdeaPad Slim 5 14" Intel Core U7-155H 16GB 512GB SSD W11 83DA002AAX Cloud Grey |

## 2. Web research — how information appears
**Research status: Category-specific web results reviewed.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://psref.lenovo.com/Product/IdeaPad/IdeaPad_Slim_5_14IMH9) | Manufacturer configuration database | Family page contains multiple CPU configurations; select exact regional MPN before using memory or storage. |
| [2](https://psref.lenovo.com/Detail/IdeaPad/IdeaPad_Slim_5_14IMH9?M=83DA003MRM) | Manufacturer specific configuration | Processor, installed soldered RAM, display and storage each have own rows; different MPN from sample, not evidence for sample itself. |
| [3](https://support.apple.com/en-in/105099) | Manufacturer technical guide | USB-C connector roles and supported capabilities differ; compatibility needs exact model. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Regional MPN may change CPU, memory, storage, display or OS; family maximum specs are not installed configuration.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| U | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| X | Color | Colour; colorway; shade | Actual product colour or official shade for the selected variant; distinguish material and finish. |
| Y | Laptop Type | Laptop Type; relevant technical specification | Extract explicitly labelled Laptop Type for the exact product in the Design context; preserve original value, qualifiers and units; null if ambiguous. |
| Z | Gaming Series | Gaming Series; relevant technical specification | Extract explicitly labelled Gaming Series for the exact product in the Design context; preserve original value, qualifiers and units; null if ambiguous. |
| AA | Design & Shape | Design & Shape; relevant technical specification | Extract explicitly labelled Design & Shape for the exact product in the Design context; preserve original value, qualifiers and units; null if ambiguous. |
| AB | Retina Display | Retina Display; technical specification | Extract explicit presence or absence of Retina Display; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AC | Display Size | Screen size; diagonal | Stated display diagonal with units; not device dimensions. |
| AD | Display Resolution (In Pixels) | Resolution; native pixels | Exact display pixel matrix, not camera resolution or marketing-only HD label. |
| AF | Pixel Size Value | Pixel Size Value; specification or label | Extract the stated Pixel Size measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| AG | Aspect Ratio | Aspect Ratio; relevant technical specification | Extract explicitly labelled Aspect Ratio for the exact product in the Display context; preserve original value, qualifiers and units; null if ambiguous. |
| AI | Display Brightness Value | Brightness; nits | Stated display luminance and unit; distinguish typical vs peak. |
| AJ | High Definition Type | High Definition Type; relevant technical specification | Extract explicitly labelled High Definition Type for the exact product in the Display context; preserve original value, qualifiers and units; null if ambiguous. |
| AK | Touchscreen | Touchscreen; technical specification | Extract explicit presence or absence of Touchscreen; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AL | LED Backlight | LED Backlight; technical specification | Extract explicit presence or absence of LED Backlight; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| AM | Panel Type | Panel technology | Stated display panel technology; do not infer from marketing name. |
| AO | Internal Memory Value | Internal Memory Value; specification or label | Extract the stated Internal Memory measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| AQ | Maximum Internal Memory Value | Maximum Internal Memory Value; specification or label | Extract the stated Maximum Internal Memory measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| AS | eDRAM Value | eDRAM Value; specification or label | Extract the stated eDRAM measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| AT | Internal Memory Type | Internal Memory Type; relevant technical specification | Extract explicitly labelled Internal Memory Type for the exact product in the Memory context; preserve original value, qualifiers and units; null if ambiguous. |
| AV | Memory Clock Speed Value | Memory Clock Speed Value; specification or label | Extract the stated Memory Clock Speed measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| AX | Memory Layout (Slot(s) x Size) Value | Memory Layout (Slot(s) x Size) Value; specification or label | Extract the stated Memory Layout (Slot(s) x Size) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| AY | Memory Slots | Memory Slots; relevant technical specification | Extract explicitly labelled Memory Slots for the exact product in the Memory context; preserve original value, qualifiers and units; null if ambiguous. |
| AZ | Memory Form Factor | Memory Form Factor; relevant technical specification | Extract explicitly labelled Memory Form Factor for the exact product in the Memory context; preserve original value, qualifiers and units; null if ambiguous. |
| BB | Processor Frequency Value | Processor Frequency Value; specification or label | Extract the stated Processor Frequency measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| BC | Processor Family | Processor Family; relevant technical specification | Extract explicitly labelled Processor Family for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| BD | Processor Model | Processor Model; relevant technical specification | Extract explicitly labelled Processor Model for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| BF | Processor Boost Frequency Value | Processor Boost Frequency Value; specification or label | Extract the stated Processor Boost Frequency measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| BG | Core Processor | Core Processor; relevant technical specification | Extract explicitly labelled Core Processor for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| BH | Processor Threads | Processor Threads; relevant technical specification | Extract explicitly labelled Processor Threads for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| BJ | Processor Cache Value | Processor Cache Value; specification or label | Extract the stated Processor Cache measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| BK | Processor Cache Type | Processor Cache Type; relevant technical specification | Extract explicitly labelled Processor Cache Type for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| BM | Processor Lithography Value | Processor Lithography Value; specification or label | Extract the stated Processor Lithography measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| BN | Processor Operating Modes | Processor Operating Modes; relevant technical specification | Extract explicitly labelled Processor Operating Modes for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| BO | Processor Code Name | Processor Code Name; relevant technical specification | Extract explicitly labelled Processor Code Name for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| BP | Processor Series | Processor Series; relevant technical specification | Extract explicitly labelled Processor Series for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| BQ | Conflict Free Processor | Conflict Free Processor; technical specification | Extract explicit presence or absence of Conflict Free Processor; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| BR | ECC Supported by Processor | ECC Supported by Processor; technical specification | Extract explicit presence or absence of ECC Supported by Processor; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| BS | Motherboard Chipset | Motherboard Chipset; relevant technical specification | Extract explicitly labelled Motherboard Chipset for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| BT | Bus Type | Bus interface; UHS | Stated bus architecture/generation; not performance class. |
| BV | System Bus Rate Value | System Bus Rate Value; specification or label | Extract the stated System Bus Rate measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| BX | Tjunction Value | Tjunction Value; specification or label | Extract the stated Tjunction measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| BZ | Thermal Design Power (TDP) Value | Thermal Design Power (TDP) Value; specification or label | Extract the stated Thermal Design Power (TDP) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CA | PCI Express Configurations | PCI Express Configurations; relevant technical specification | Extract explicitly labelled PCI Express Configurations for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| CB | PCI Express Slots Version | PCI Express Slots Version; relevant technical specification | Extract explicitly labelled PCI Express Slots Version for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| CC | Maximum PCI Express Lanes | Maximum PCI Express Lanes; relevant technical specification | Extract explicitly labelled Maximum PCI Express Lanes for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| CD | Processor Special Features | Processor Special Features; relevant technical specification | Extract explicitly labelled Processor Special Features for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous. |
| CE | Power Adapter | Power Adapter; relevant technical specification | Extract explicitly labelled Power Adapter for the exact product in the Power & Battery context; preserve original value, qualifiers and units; null if ambiguous. |
| CG | AC Adapter Power Value | AC Adapter Power Value; specification or label | Extract the stated AC Adapter Power measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CI | AC Adapter Input Voltage Value | AC Adapter Input Voltage Value; specification or label | Extract the stated AC Adapter Input Voltage measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CK | AC Adapter Frequency Value | AC Adapter Frequency Value; specification or label | Extract the stated AC Adapter Frequency measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CL | Battery Cells | Battery Cells; relevant technical specification | Extract explicitly labelled Battery Cells for the exact product in the Power & Battery context; preserve original value, qualifiers and units; null if ambiguous. |
| CN | Wireless Web (Up To) Value | Wireless Web (Up To) Value; specification or label | Extract the stated Wireless Web (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CP | Movie Playback (Up To) Value | Movie Playback (Up To) Value; specification or label | Extract the stated Movie Playback (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CR | Stand By (Up To) Value | Stand By (Up To) Value; specification or label | Extract the stated Stand By (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CT | Maximum Battery Life Value | Maximum Battery Life Value; specification or label | Extract the stated Maximum Battery Life measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CV | Battery Capacity (Watt Hours) Value | Battery Capacity (Watt Hours) Value; specification or label | Extract the stated Battery Capacity (Watt Hours) measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| CW | Bluetooth | Bluetooth support | Explicit Bluetooth capability; preserve version when separately stated. |
| CX | Bluetooth Version | Bluetooth version | Stated Bluetooth version, not codec or profile. |
| CY | 3G | 3G; technical specification | Extract explicit presence or absence of 3G; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| CZ | 4G | 4G; technical specification | Extract explicit presence or absence of 4G; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| DA | WiFi | Wi-Fi; WLAN | Explicit Wi-Fi capability and supported band/mode if stated. |
| DB | WiFi Standards | WiFi Standards; relevant technical specification | Extract explicitly labelled WiFi Standards for the exact product in the Network & Connectivity context; preserve original value, qualifiers and units; null if ambiguous. |
| DC | Local Area Network (LAN) | Local Area Network (LAN); technical specification | Extract explicit presence or absence of Local Area Network (LAN); Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| DD | Ethernet LAN Data Rates | Ethernet LAN Data Rates; relevant technical specification | Extract explicitly labelled Ethernet LAN Data Rates for the exact product in the Network & Connectivity context; preserve original value, qualifiers and units; null if ambiguous. |
| DE | Installed Operating System (OS) | Installed Operating System (OS); relevant technical specification | Extract explicitly labelled Installed Operating System (OS) for the exact product in the Software context; preserve original value, qualifiers and units; null if ambiguous. |
| DF | Included Software(s) | Included Software(s); relevant technical specification | Extract explicitly labelled Included Software(s) for the exact product in the Software context; preserve original value, qualifiers and units; null if ambiguous. |
| DG | Built-in Apps | Built-in Apps; relevant technical specification | Extract explicitly labelled Built-in Apps for the exact product in the Software context; preserve original value, qualifiers and units; null if ambiguous. |
| DH | Fingerprint Reader | Fingerprint Reader; technical specification | Extract explicit presence or absence of Fingerprint Reader; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| DI | Eye Scan | Eye Scan; technical specification | Extract explicit presence or absence of Eye Scan; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| DJ | Face Recognition | Face Recognition; technical specification | Extract explicit presence or absence of Face Recognition; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| DK | Built-In Microphone | Built-In Microphone; technical specification | Extract explicit presence or absence of Built-In Microphone; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| DL | Built-In Speakers | Built-In Speakers; relevant technical specification | Extract explicitly labelled Built-In Speakers for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| DN | Speaker Power Value | Speaker Power Value; specification or label | Extract the stated Speaker Power measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| DO | Audio (Other Details) | Audio (Other Details); relevant technical specification | Extract explicitly labelled Audio (Other Details) for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous. |
| DP | On-Board Graphics Adapter | On-Board Graphics Adapter; technical specification | Extract explicit presence or absence of On-Board Graphics Adapter; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| DQ | On-Board Graphics Adapter Model | On-Board Graphics Adapter Model; relevant technical specification | Extract explicitly labelled On-Board Graphics Adapter Model for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous. |
| DS | Maximum On-Board Graphics Adapter Memory Value | Maximum On-Board Graphics Adapter Memory Value; specification or label | Extract the stated Maximum On-Board Graphics Adapter Memory measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| DU | On-Board Graphics Adapter Base Frequency Value | On-Board Graphics Adapter Base Frequency Value; specification or label | Extract the stated On-Board Graphics Adapter Base Frequency measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| DW | Maximum On-Board Graphics Adapter Dynamic Frequency Value | Maximum On-Board Graphics Adapter Dynamic Frequency Value; specification or label | Extract the stated Maximum On-Board Graphics Adapter Dynamic Frequency measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| DX | Number of Displays Supported (On-Board Graphics) | Number of Displays Supported (On-Board Graphics); relevant technical specification | Extract explicitly labelled Number of Displays Supported (On-Board Graphics) for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous. |
| DY | On-Board Graphics Adapter DirectX Version | On-Board Graphics Adapter DirectX Version; relevant technical specification | Extract explicitly labelled On-Board Graphics Adapter DirectX Version for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous. |
| DZ | On-Board Graphics Adapter OpenGL Version | On-Board Graphics Adapter OpenGL Version; relevant technical specification | Extract explicitly labelled On-Board Graphics Adapter OpenGL Version for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous. |
| EA | On-Board Graphics Adapter ID | On-Board Graphics Adapter ID; relevant technical specification | Extract explicitly labelled On-Board Graphics Adapter ID for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous. |
| EB | On-Board Graphics Adapter Family | On-Board Graphics Adapter Family; relevant technical specification | Extract explicitly labelled On-Board Graphics Adapter Family for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous. |
| EC | Discrete Graphics Adapter (Video Card) | Discrete Graphics Adapter (Video Card); technical specification | Extract explicit presence or absence of Discrete Graphics Adapter (Video Card); Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| ED | Discrete Graphics Adapter Model (Video Card Model) | Discrete Graphics Adapter Model (Video Card Model); relevant technical specification | Extract explicitly labelled Discrete Graphics Adapter Model (Video Card Model) for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous. |
| EE | Discrete Graphics Memory Type | Discrete Graphics Memory Type; relevant technical specification | Extract explicitly labelled Discrete Graphics Memory Type for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous. |
| EG | Discrete Graphics Adapter Memory Value | Discrete Graphics Adapter Memory Value; specification or label | Extract the stated Discrete Graphics Adapter Memory measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| EH | Discrete Graphics Adapters Installed | Discrete Graphics Adapters Installed; relevant technical specification | Extract explicitly labelled Discrete Graphics Adapters Installed for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous. |
| EI | Compute Unified Device Architecture (CUDA) | Compute Unified Device Architecture (CUDA); technical specification | Extract explicit presence or absence of Compute Unified Device Architecture (CUDA); Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| EJ | Front Camera | Front Camera; technical specification | Extract explicit presence or absence of Front Camera; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| EL | Video Capturing Speed Value | Video Capturing Speed Value; specification or label | Extract the stated Video Capturing Speed measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| EM | Video Support | Video Support; relevant technical specification | Extract explicitly labelled Video Support for the exact product in the Camera context; preserve original value, qualifiers and units; null if ambiguous. |
| EN | Camera (Other Detail) | Camera (Other Detail); relevant technical specification | Extract explicitly labelled Camera (Other Detail) for the exact product in the Camera context; preserve original value, qualifiers and units; null if ambiguous. |
| EO | Numeric Keypad | Numeric Keypad; technical specification | Extract explicit presence or absence of Numeric Keypad; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| EP | Pointing Device | Pointing Device; relevant technical specification | Extract explicitly labelled Pointing Device for the exact product in the Keyboard context; preserve original value, qualifiers and units; null if ambiguous. |
| EQ | Number of Keys | Number of Keys; relevant technical specification | Extract explicitly labelled Number of Keys for the exact product in the Keyboard context; preserve original value, qualifiers and units; null if ambiguous. |
| ER | Island-Style Keyboard | Island-Style Keyboard; technical specification | Extract explicit presence or absence of Island-Style Keyboard; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| ES | Full-Size Keyboard | Full-Size Keyboard; technical specification | Extract explicit presence or absence of Full-Size Keyboard; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| ET | Windows Keys | Windows Keys; technical specification | Extract explicit presence or absence of Windows Keys; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| EU | Keyboard Back-lit | Keyboard Back-lit; technical specification | Extract explicit presence or absence of Keyboard Back-lit; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| EV | USB 2.0 Port Slot | USB 2.0 Port Slot; relevant technical specification | Extract explicitly labelled USB 2.0 Port Slot for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous. |
| EW | USB 3.0 (3.0 Gen 1) Type-A Port Slot | USB 3.0 (3.0 Gen 1) Type-A Port Slot; relevant technical specification | Extract explicitly labelled USB 3.0 (3.0 Gen 1) Type-A Port Slot for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous. |
| EX | USB 3.1 (3.1 Gen 2) Type-A Port Slot | USB 3.1 (3.1 Gen 2) Type-A Port Slot; relevant technical specification | Extract explicitly labelled USB 3.1 (3.1 Gen 2) Type-A Port Slot for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous. |
| EY | HDMI Port Slot | HDMI Port Slot; relevant technical specification | Extract explicitly labelled HDMI Port Slot for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous. |
| EZ | DVI Port | DVI Port; technical specification | Extract explicit presence or absence of DVI Port; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| FA | Thunderbolt 3 Port Slot | Thunderbolt 3 Port Slot; relevant technical specification | Extract explicitly labelled Thunderbolt 3 Port Slot for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous. |
| FB | Ethernet LAN (RJ-45) Port | Ethernet LAN (RJ-45) Port; technical specification | Extract explicit presence or absence of Ethernet LAN (RJ-45) Port; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| FC | S/PDIF Out Port | S/PDIF Out Port; technical specification | Extract explicit presence or absence of S/PDIF Out Port; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| FD | Mini Display Port Slot | Mini Display Port Slot; relevant technical specification | Extract explicitly labelled Mini Display Port Slot for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous. |
| FE | Combo Headphone/Mic Port | Combo Headphone/Mic Port; technical specification | Extract explicit presence or absence of Combo Headphone/Mic Port; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| FF | Headphone Outputs | Headphone Outputs; relevant technical specification | Extract explicitly labelled Headphone Outputs for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous. |
| FG | Microphone In | Microphone In; technical specification | Extract explicit presence or absence of Microphone In; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| FH | Express Card Slot | Express Card Slot; technical specification | Extract explicit presence or absence of Express Card Slot; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| FI | Smart Card Slot | Smart Card Slot; technical specification | Extract explicit presence or absence of Smart Card Slot; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| FJ | Docking Connector | Docking Connector; technical specification | Extract explicit presence or absence of Docking Connector; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| FK | DC-In Jack | DC-In Jack; technical specification | Extract explicit presence or absence of DC-In Jack; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| FL | Optical Drive | Optical Drive; technical specification | Extract explicit presence or absence of Optical Drive; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| FM | Optical Drive Type | Optical Drive Type; relevant technical specification | Extract explicitly labelled Optical Drive Type for the exact product in the Optical Drive context; preserve original value, qualifiers and units; null if ambiguous. |
| FN | Light Scribe | Light Scribe; technical specification | Extract explicit presence or absence of Light Scribe; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| FP | Total Capacity Value | Total Capacity Value; specification or label | Extract the stated Total Capacity measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| FR | Hard Drive Capacity Value | Hard Drive Capacity Value; specification or label | Extract the stated Hard Drive Capacity measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| FT | Solid State Drive(s) (SSD) Capacity Value | Solid State Drive(s) (SSD) Capacity Value; specification or label | Extract the stated Solid State Drive(s) (SSD) Capacity measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| FV | Flash Memory Value | Flash Memory Value; specification or label | Extract the stated Flash Memory measurement for the exact product, preserving unit, component and conditions; never use a related measurement. |
| FW | Storage Media | Storage Media; relevant technical specification | Extract explicitly labelled Storage Media for the exact product in the Storage & Capacity context; preserve original value, qualifiers and units; null if ambiguous. |
| FX | Card Reader Integrated | Card Reader Integrated; technical specification | Extract explicit presence or absence of Card Reader Integrated; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability. |
| FY | Number of Hard Drive(s) Installed | Number of Hard Drive(s) Installed; relevant technical specification | Extract explicitly labelled Number of Hard Drive(s) Installed for the exact product in the Storage & Capacity context; preserve original value, qualifiers and units; null if ambiguous. |
| FZ | Number of Solid State Drive(s) (SSD) Installed | Number of Solid State Drive(s) (SSD) Installed; relevant technical specification | Extract explicitly labelled Number of Solid State Drive(s) (SSD) Installed for the exact product in the Storage & Capacity context; preserve original value, qualifiers and units; null if ambiguous. |
| GA | Flash Drive Interface | USB interface; connector | Stated USB connector/protocol generation; USB-C does not establish USB speed. |
| GB | Compatible Memory Cards | Compatible Memory Cards; relevant technical specification | Extract explicitly labelled Compatible Memory Cards for the exact product in the Storage & Capacity context; preserve original value, qualifiers and units; null if ambiguous. |
| GD | Width Value | Dimensions; width | Explicit product width with unit and measurement scope; not package width unless group specifies it. |
| GF | Lenght Value | Dimensions; length | Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width. |
| GH | Height Value | Dimensions; height | Explicit product height with unit and measurement scope; not packaging height unless group specifies it. |
| GJ | Weight Value | Weight; net weight | Product net weight with original unit and component scope; exclude shipping or gross weight. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Processor Model, Internal Memory Value, Total Capacity Value] Regional MPN may change CPU, memory, storage, display or OS; family maximum specs are not installed configuration.
[Processor Model, Processor Family, Processor Frequency Value, Processor Boost Frequency Value, Processor Threads] Exact regional configuration matters. CPU family/model, physical cores, threads, base clock and turbo clock are separate. Hybrid cores may have different clocks.
[Discrete Graphics Adapter (Video Card), On-Board Graphics Adapter, Discrete Graphics Adapter Memory Value] Integrated and discrete GPU are distinct; shared system memory is not dedicated VRAM.
[Internal Memory Value, Maximum Internal Memory Value, Memory Slots, Internal Memory Type] Installed RAM, maximum supported RAM, storage and virtual/extended memory differ. Soldered RAM does not imply empty slots.
[Total Capacity Value, Hard Drive Capacity Value, Solid State Drive(s) (SSD) Capacity Value, Storage Media] Nominal storage, usable storage, installed SSD/HDD and maximum supported storage are distinct.
[Display Resolution (In Pixels)] Native pixel matrix, diagonal, panel technology, refresh rate, brightness and pixel density are different.
[USB 2.0 Port Slot, USB 3.0 (3.0 Gen 1) Type-A Port Slot] USB-C is a connector, not proof of data speed, charging or video output. Distinguish port count and supported protocol.
[Video Capturing Speed Value] Front/rear and multiple camera modules have separate sensors; still MP and video dimensions/fps differ.
[Battery Capacity (Watt Hours) Value, Maximum Battery Life Value] mAh, Wh and runtime differ; preserve typical/rated and mode/test conditions. Do not convert without voltage.
[Installed Operating System (OS)] Installed OS version/edition differs from upgrade eligibility and compatible software.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Color: Actual product colour or official shade for the selected variant; distinguish material and finish.
Laptop Type: Extract explicitly labelled Laptop Type for the exact product in the Design context; preserve original value, qualifiers and units; null if ambiguous.
Gaming Series: Extract explicitly labelled Gaming Series for the exact product in the Design context; preserve original value, qualifiers and units; null if ambiguous.
Design & Shape: Extract explicitly labelled Design & Shape for the exact product in the Design context; preserve original value, qualifiers and units; null if ambiguous.
Retina Display: Extract explicit presence or absence of Retina Display; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Display Size: Stated display diagonal with units; not device dimensions.
Display Resolution (In Pixels): Exact display pixel matrix, not camera resolution or marketing-only HD label.
Pixel Size Value: Extract the stated Pixel Size measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Aspect Ratio: Extract explicitly labelled Aspect Ratio for the exact product in the Display context; preserve original value, qualifiers and units; null if ambiguous.
Display Brightness Value: Stated display luminance and unit; distinguish typical vs peak.
High Definition Type: Extract explicitly labelled High Definition Type for the exact product in the Display context; preserve original value, qualifiers and units; null if ambiguous.
Touchscreen: Extract explicit presence or absence of Touchscreen; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
LED Backlight: Extract explicit presence or absence of LED Backlight; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Panel Type: Stated display panel technology; do not infer from marketing name.
Internal Memory Value: Extract the stated Internal Memory measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Maximum Internal Memory Value: Extract the stated Maximum Internal Memory measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
eDRAM Value: Extract the stated eDRAM measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Internal Memory Type: Extract explicitly labelled Internal Memory Type for the exact product in the Memory context; preserve original value, qualifiers and units; null if ambiguous.
Memory Clock Speed Value: Extract the stated Memory Clock Speed measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Memory Layout (Slot(s) x Size) Value: Extract the stated Memory Layout (Slot(s) x Size) measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Memory Slots: Extract explicitly labelled Memory Slots for the exact product in the Memory context; preserve original value, qualifiers and units; null if ambiguous.
Memory Form Factor: Extract explicitly labelled Memory Form Factor for the exact product in the Memory context; preserve original value, qualifiers and units; null if ambiguous.
Processor Frequency Value: Extract the stated Processor Frequency measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Processor Family: Extract explicitly labelled Processor Family for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Processor Model: Extract explicitly labelled Processor Model for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Processor Boost Frequency Value: Extract the stated Processor Boost Frequency measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Core Processor: Extract explicitly labelled Core Processor for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Processor Threads: Extract explicitly labelled Processor Threads for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Processor Cache Value: Extract the stated Processor Cache measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Processor Cache Type: Extract explicitly labelled Processor Cache Type for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Processor Lithography Value: Extract the stated Processor Lithography measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Processor Operating Modes: Extract explicitly labelled Processor Operating Modes for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Processor Code Name: Extract explicitly labelled Processor Code Name for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Processor Series: Extract explicitly labelled Processor Series for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Conflict Free Processor: Extract explicit presence or absence of Conflict Free Processor; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
ECC Supported by Processor: Extract explicit presence or absence of ECC Supported by Processor; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Motherboard Chipset: Extract explicitly labelled Motherboard Chipset for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Bus Type: Stated bus architecture/generation; not performance class.
System Bus Rate Value: Extract the stated System Bus Rate measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Tjunction Value: Extract the stated Tjunction measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Thermal Design Power (TDP) Value: Extract the stated Thermal Design Power (TDP) measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
PCI Express Configurations: Extract explicitly labelled PCI Express Configurations for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
PCI Express Slots Version: Extract explicitly labelled PCI Express Slots Version for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Maximum PCI Express Lanes: Extract explicitly labelled Maximum PCI Express Lanes for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Processor Special Features: Extract explicitly labelled Processor Special Features for the exact product in the Processor context; preserve original value, qualifiers and units; null if ambiguous.
Power Adapter: Extract explicitly labelled Power Adapter for the exact product in the Power & Battery context; preserve original value, qualifiers and units; null if ambiguous.
AC Adapter Power Value: Extract the stated AC Adapter Power measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
AC Adapter Input Voltage Value: Extract the stated AC Adapter Input Voltage measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
AC Adapter Frequency Value: Extract the stated AC Adapter Frequency measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Battery Cells: Extract explicitly labelled Battery Cells for the exact product in the Power & Battery context; preserve original value, qualifiers and units; null if ambiguous.
Wireless Web (Up To) Value: Extract the stated Wireless Web (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Movie Playback (Up To) Value: Extract the stated Movie Playback (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Stand By (Up To) Value: Extract the stated Stand By (Up To) measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Maximum Battery Life Value: Extract the stated Maximum Battery Life measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Battery Capacity (Watt Hours) Value: Extract the stated Battery Capacity (Watt Hours) measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Bluetooth: Explicit Bluetooth capability; preserve version when separately stated.
Bluetooth Version: Stated Bluetooth version, not codec or profile.
3G: Extract explicit presence or absence of 3G; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
4G: Extract explicit presence or absence of 4G; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
WiFi: Explicit Wi-Fi capability and supported band/mode if stated.
WiFi Standards: Extract explicitly labelled WiFi Standards for the exact product in the Network & Connectivity context; preserve original value, qualifiers and units; null if ambiguous.
Local Area Network (LAN): Extract explicit presence or absence of Local Area Network (LAN); Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Ethernet LAN Data Rates: Extract explicitly labelled Ethernet LAN Data Rates for the exact product in the Network & Connectivity context; preserve original value, qualifiers and units; null if ambiguous.
Installed Operating System (OS): Extract explicitly labelled Installed Operating System (OS) for the exact product in the Software context; preserve original value, qualifiers and units; null if ambiguous.
Included Software(s): Extract explicitly labelled Included Software(s) for the exact product in the Software context; preserve original value, qualifiers and units; null if ambiguous.
Built-in Apps: Extract explicitly labelled Built-in Apps for the exact product in the Software context; preserve original value, qualifiers and units; null if ambiguous.
Fingerprint Reader: Extract explicit presence or absence of Fingerprint Reader; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Eye Scan: Extract explicit presence or absence of Eye Scan; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Face Recognition: Extract explicit presence or absence of Face Recognition; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Built-In Microphone: Extract explicit presence or absence of Built-In Microphone; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Built-In Speakers: Extract explicitly labelled Built-In Speakers for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous.
Speaker Power Value: Extract the stated Speaker Power measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Audio (Other Details): Extract explicitly labelled Audio (Other Details) for the exact product in the Audio context; preserve original value, qualifiers and units; null if ambiguous.
On-Board Graphics Adapter: Extract explicit presence or absence of On-Board Graphics Adapter; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
On-Board Graphics Adapter Model: Extract explicitly labelled On-Board Graphics Adapter Model for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous.
Maximum On-Board Graphics Adapter Memory Value: Extract the stated Maximum On-Board Graphics Adapter Memory measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
On-Board Graphics Adapter Base Frequency Value: Extract the stated On-Board Graphics Adapter Base Frequency measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Maximum On-Board Graphics Adapter Dynamic Frequency Value: Extract the stated Maximum On-Board Graphics Adapter Dynamic Frequency measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Number of Displays Supported (On-Board Graphics): Extract explicitly labelled Number of Displays Supported (On-Board Graphics) for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous.
On-Board Graphics Adapter DirectX Version: Extract explicitly labelled On-Board Graphics Adapter DirectX Version for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous.
On-Board Graphics Adapter OpenGL Version: Extract explicitly labelled On-Board Graphics Adapter OpenGL Version for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous.
On-Board Graphics Adapter ID: Extract explicitly labelled On-Board Graphics Adapter ID for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous.
On-Board Graphics Adapter Family: Extract explicitly labelled On-Board Graphics Adapter Family for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous.
Discrete Graphics Adapter (Video Card): Extract explicit presence or absence of Discrete Graphics Adapter (Video Card); Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Discrete Graphics Adapter Model (Video Card Model): Extract explicitly labelled Discrete Graphics Adapter Model (Video Card Model) for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous.
Discrete Graphics Memory Type: Extract explicitly labelled Discrete Graphics Memory Type for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous.
Discrete Graphics Adapter Memory Value: Extract the stated Discrete Graphics Adapter Memory measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Discrete Graphics Adapters Installed: Extract explicitly labelled Discrete Graphics Adapters Installed for the exact product in the Graphics context; preserve original value, qualifiers and units; null if ambiguous.
Compute Unified Device Architecture (CUDA): Extract explicit presence or absence of Compute Unified Device Architecture (CUDA); Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Front Camera: Extract explicit presence or absence of Front Camera; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Video Capturing Speed Value: Extract the stated Video Capturing Speed measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Video Support: Extract explicitly labelled Video Support for the exact product in the Camera context; preserve original value, qualifiers and units; null if ambiguous.
Camera (Other Detail): Extract explicitly labelled Camera (Other Detail) for the exact product in the Camera context; preserve original value, qualifiers and units; null if ambiguous.
Numeric Keypad: Extract explicit presence or absence of Numeric Keypad; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Pointing Device: Extract explicitly labelled Pointing Device for the exact product in the Keyboard context; preserve original value, qualifiers and units; null if ambiguous.
Number of Keys: Extract explicitly labelled Number of Keys for the exact product in the Keyboard context; preserve original value, qualifiers and units; null if ambiguous.
Island-Style Keyboard: Extract explicit presence or absence of Island-Style Keyboard; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Full-Size Keyboard: Extract explicit presence or absence of Full-Size Keyboard; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Windows Keys: Extract explicit presence or absence of Windows Keys; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Keyboard Back-lit: Extract explicit presence or absence of Keyboard Back-lit; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
USB 2.0 Port Slot: Extract explicitly labelled USB 2.0 Port Slot for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous.
USB 3.0 (3.0 Gen 1) Type-A Port Slot: Extract explicitly labelled USB 3.0 (3.0 Gen 1) Type-A Port Slot for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous.
USB 3.1 (3.1 Gen 2) Type-A Port Slot: Extract explicitly labelled USB 3.1 (3.1 Gen 2) Type-A Port Slot for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous.
HDMI Port Slot: Extract explicitly labelled HDMI Port Slot for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous.
DVI Port: Extract explicit presence or absence of DVI Port; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Thunderbolt 3 Port Slot: Extract explicitly labelled Thunderbolt 3 Port Slot for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous.
Ethernet LAN (RJ-45) Port: Extract explicit presence or absence of Ethernet LAN (RJ-45) Port; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
S/PDIF Out Port: Extract explicit presence or absence of S/PDIF Out Port; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Mini Display Port Slot: Extract explicitly labelled Mini Display Port Slot for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous.
Combo Headphone/Mic Port: Extract explicit presence or absence of Combo Headphone/Mic Port; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Headphone Outputs: Extract explicitly labelled Headphone Outputs for the exact product in the Ports & Interface context; preserve original value, qualifiers and units; null if ambiguous.
Microphone In: Extract explicit presence or absence of Microphone In; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Express Card Slot: Extract explicit presence or absence of Express Card Slot; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Smart Card Slot: Extract explicit presence or absence of Smart Card Slot; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Docking Connector: Extract explicit presence or absence of Docking Connector; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
DC-In Jack: Extract explicit presence or absence of DC-In Jack; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Optical Drive: Extract explicit presence or absence of Optical Drive; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Optical Drive Type: Extract explicitly labelled Optical Drive Type for the exact product in the Optical Drive context; preserve original value, qualifiers and units; null if ambiguous.
Light Scribe: Extract explicit presence or absence of Light Scribe; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Total Capacity Value: Extract the stated Total Capacity measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Hard Drive Capacity Value: Extract the stated Hard Drive Capacity measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Solid State Drive(s) (SSD) Capacity Value: Extract the stated Solid State Drive(s) (SSD) Capacity measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Flash Memory Value: Extract the stated Flash Memory measurement for the exact product, preserving unit, component and conditions; never use a related measurement.
Storage Media: Extract explicitly labelled Storage Media for the exact product in the Storage & Capacity context; preserve original value, qualifiers and units; null if ambiguous.
Card Reader Integrated: Extract explicit presence or absence of Card Reader Integrated; Yes or No only with evidence; absence of mention is null. Do not substitute a related capability.
Number of Hard Drive(s) Installed: Extract explicitly labelled Number of Hard Drive(s) Installed for the exact product in the Storage & Capacity context; preserve original value, qualifiers and units; null if ambiguous.
Number of Solid State Drive(s) (SSD) Installed: Extract explicitly labelled Number of Solid State Drive(s) (SSD) Installed for the exact product in the Storage & Capacity context; preserve original value, qualifiers and units; null if ambiguous.
Flash Drive Interface: Stated USB connector/protocol generation; USB-C does not establish USB speed.
Compatible Memory Cards: Extract explicitly labelled Compatible Memory Cards for the exact product in the Storage & Capacity context; preserve original value, qualifiers and units; null if ambiguous.
Width Value: Explicit product width with unit and measurement scope; not package width unless group specifies it.
Lenght Value: Explicit product length with unit and measurement scope; retain label; do not swap depth, length and width.
Height Value: Explicit product height with unit and measurement scope; not packaging height unless group specifies it.
Weight Value: Product net weight with original unit and component scope; exclude shipping or gross weight.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | China (1/1) |
| P | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (1/1) |
| U | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| X | Color | Text or raw list | Text; preserve workbook guidance | Cloud Grey (1/1) |
| Y | Laptop Type | Text or raw list | Text; preserve workbook guidance | Ideapad Slim 5 (1/1) |
| Z | Gaming Series | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AA | Design & Shape | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AB | Retina Display | Raw label(s) | DDF ID (check allowed code sheet) | No (1/1) |
| AC | Display Size | Raw label(s) | DDF ID (check allowed code sheet) | 14.0" (1/1) |
| AD | Display Resolution (In Pixels) | Text or raw list | Text; preserve workbook guidance | 1920 x 1200 (1/1) |
| AF | Pixel Size Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AG | Aspect Ratio | Raw label(s) | DDF ID (check allowed code sheet) | 16:10 (1/1) |
| AI | Display Brightness Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AJ | High Definition Type | Raw label(s) | DDF ID (check allowed code sheet) | WUXGA (1/1) |
| AK | Touchscreen | Raw label(s) | DDF ID (check allowed code sheet) | No (1/1) |
| AL | LED Backlight | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| AM | Panel Type | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AO | Internal Memory Value | Number + source unit/context | Numeric field; paired unit where defined | 16 (1/1) |
| AQ | Maximum Internal Memory Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AS | eDRAM Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AT | Internal Memory Type | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AV | Memory Clock Speed Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AX | Memory Layout (Slot(s) x Size) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| AY | Memory Slots | Text or raw list | Text; preserve workbook guidance | 16GB Unified Memory (1/1) |
| AZ | Memory Form Factor | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BB | Processor Frequency Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BC | Processor Family | Text or raw list | Text; preserve workbook guidance | Intel Core (1/1) |
| BD | Processor Model | Text or raw list | Text; preserve workbook guidance | Intel Core Ultra 7 155H (1/1) |
| BF | Processor Boost Frequency Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BG | Core Processor | Text or raw list | Text; preserve workbook guidance | Intel Core Ultra 7 155H, 16C (6P + 8E + 2LPE) / 22T, Max Turbo up to 4.8GHz, 24M (1/1) |
| BH | Processor Threads | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BJ | Processor Cache Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BK | Processor Cache Type | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BM | Processor Lithography Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BN | Processor Operating Modes | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| BO | Processor Code Name | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BP | Processor Series | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BQ | Conflict Free Processor | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| BR | ECC Supported by Processor | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| BS | Motherboard Chipset | Text or raw list | Text; preserve workbook guidance | Intel Core Ultra 7 155H (1/1) |
| BT | Bus Type | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| BV | System Bus Rate Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BX | Tjunction Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| BZ | Thermal Design Power (TDP) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| CA | PCI Express Configurations | Raw label(s) | Multiple DDF IDs |  (0/1) |
| CB | PCI Express Slots Version | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CC | Maximum PCI Express Lanes | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CD | Processor Special Features | Raw label(s) | Multiple DDF IDs |  (0/1) |
| CE | Power Adapter | Text or raw list | Text; preserve workbook guidance | 65W USB-C (3-pin) (1/1) |
| CG | AC Adapter Power Value | Number + source unit/context | Numeric field; paired unit where defined | 65 (1/1) |
| CI | AC Adapter Input Voltage Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| CK | AC Adapter Frequency Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| CL | Battery Cells | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CN | Wireless Web (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| CP | Movie Playback (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| CR | Stand By (Up To) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| CT | Maximum Battery Life Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| CV | Battery Capacity (Watt Hours) Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| CW | Bluetooth | Raw label(s) | DDF ID (check allowed code sheet) | Yes (1/1) |
| CX | Bluetooth Version | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| CY | 3G | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| CZ | 4G | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| DA | WiFi | Raw label(s) | DDF ID (check allowed code sheet) | Yes (1/1) |
| DB | WiFi Standards | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DC | Local Area Network (LAN) | Raw label(s) | DDF ID (check allowed code sheet) | No (1/1) |
| DD | Ethernet LAN Data Rates | Raw label(s) | Multiple DDF IDs |  (0/1) |
| DE | Installed Operating System (OS) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DF | Included Software(s) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DG | Built-in Apps | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DH | Fingerprint Reader | Raw label(s) | DDF ID (check allowed code sheet) | No (1/1) |
| DI | Eye Scan | Raw label(s) | DDF ID (check allowed code sheet) | No (1/1) |
| DJ | Face Recognition | Raw label(s) | DDF ID (check allowed code sheet) | No (1/1) |
| DK | Built-In Microphone | Raw label(s) | DDF ID (check allowed code sheet) | Yes (1/1) |
| DL | Built-In Speakers | Text or raw list | Text; preserve workbook guidance | Yes (1/1) |
| DN | Speaker Power Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| DO | Audio (Other Details) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DP | On-Board Graphics Adapter | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| DQ | On-Board Graphics Adapter Model | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DS | Maximum On-Board Graphics Adapter Memory Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| DU | On-Board Graphics Adapter Base Frequency Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| DW | Maximum On-Board Graphics Adapter Dynamic Frequency Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| DX | Number of Displays Supported (On-Board Graphics) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DY | On-Board Graphics Adapter DirectX Version | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| DZ | On-Board Graphics Adapter OpenGL Version | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EA | On-Board Graphics Adapter ID | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EB | On-Board Graphics Adapter Family | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EC | Discrete Graphics Adapter (Video Card) | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| ED | Discrete Graphics Adapter Model (Video Card Model) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EE | Discrete Graphics Memory Type | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EG | Discrete Graphics Adapter Memory Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| EH | Discrete Graphics Adapters Installed | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EI | Compute Unified Device Architecture (CUDA) | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| EJ | Front Camera | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| EL | Video Capturing Speed Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| EM | Video Support | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EN | Camera (Other Detail) | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EO | Numeric Keypad | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| EP | Pointing Device | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EQ | Number of Keys | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| ER | Island-Style Keyboard | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| ES | Full-Size Keyboard | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| ET | Windows Keys | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| EU | Keyboard Back-lit | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| EV | USB 2.0 Port Slot | Text or raw list | Text; preserve workbook guidance | 1 x USB-A (USB 5Gbps / USB 3.2 Gen 1), 1 x USB-A (USB 5Gbps / USB 3.2 Gen 1), Al (1/1) |
| EW | USB 3.0 (3.0 Gen 1) Type-A Port Slot | Text or raw list | Text; preserve workbook guidance | USB PD 3.0 and DisplayPort 1.4 (1/1) |
| EX | USB 3.1 (3.1 Gen 2) Type-A Port Slot | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EY | HDMI Port Slot | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| EZ | DVI Port | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| FA | Thunderbolt 3 Port Slot | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| FB | Ethernet LAN (RJ-45) Port | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| FC | S/PDIF Out Port | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| FD | Mini Display Port Slot | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| FE | Combo Headphone/Mic Port | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| FF | Headphone Outputs | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| FG | Microphone In | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| FH | Express Card Slot | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| FI | Smart Card Slot | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| FJ | Docking Connector | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| FK | DC-In Jack | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| FL | Optical Drive | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| FM | Optical Drive Type | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| FN | Light Scribe | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| FP | Total Capacity Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| FR | Hard Drive Capacity Value | Number + source unit/context | Numeric field; paired unit where defined | 16 (1/1) |
| FT | Solid State Drive(s) (SSD) Capacity Value | Number + source unit/context | Numeric field; paired unit where defined | 512 (1/1) |
| FV | Flash Memory Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| FW | Storage Media | Raw label(s) | Multiple DDF IDs |  (0/1) |
| FX | Card Reader Integrated | Raw label(s) | DDF ID (check allowed code sheet) |  (0/1) |
| FY | Number of Hard Drive(s) Installed | Text or raw list | Text; preserve workbook guidance | 1 (1/1) |
| FZ | Number of Solid State Drive(s) (SSD) Installed | Text or raw list | Text; preserve workbook guidance | 1 (1/1) |
| GA | Flash Drive Interface | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| GB | Compatible Memory Cards | Raw label(s) | Multiple DDF IDs |  (0/1) |
| GD | Width Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| GF | Lenght Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| GH | Height Value | Number + source unit/context | Numeric field; paired unit where defined |  (0/1) |
| GJ | Weight Value | Number + source unit/context | Numeric field; paired unit where defined | 1.89 (1/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Brand + Series + Screen Size + Processor + RAM + Storage + OS + Model + Colour.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Regional MPN may change CPU, memory, storage, display or OS; family maximum specs are not installed configuration.

Fields requiring further interpretation or policy review:
| Field | Status |
| --- | --- |
| Laptop Type | generic fallback; review |
| Gaming Series | generic fallback; review |
| Design & Shape | generic fallback; review |
| Aspect Ratio | generic fallback; review |
| High Definition Type | generic fallback; review |
| Internal Memory Type | generic fallback; review |
| Memory Slots | generic fallback; review |
| Memory Form Factor | generic fallback; review |
| Processor Family | generic fallback; review |
| Processor Model | generic fallback; review |
| Core Processor | generic fallback; review |
| Processor Threads | generic fallback; review |
| Processor Cache Type | generic fallback; review |
| Processor Operating Modes | generic fallback; review |
| Processor Code Name | generic fallback; review |
| Processor Series | generic fallback; review |
| Motherboard Chipset | generic fallback; review |
| PCI Express Configurations | generic fallback; review |
| PCI Express Slots Version | generic fallback; review |
| Maximum PCI Express Lanes | generic fallback; review |
| Processor Special Features | generic fallback; review |
| Power Adapter | generic fallback; review |
| Battery Cells | generic fallback; review |
| WiFi Standards | generic fallback; review |
| Ethernet LAN Data Rates | generic fallback; review |
| Installed Operating System (OS) | generic fallback; review |
| Included Software(s) | generic fallback; review |
| Built-in Apps | generic fallback; review |
| Built-In Speakers | generic fallback; review |
| Audio (Other Details) | generic fallback; review |
| On-Board Graphics Adapter Model | generic fallback; review |
| Number of Displays Supported (On-Board Graphics) | generic fallback; review |
| On-Board Graphics Adapter DirectX Version | generic fallback; review |
| On-Board Graphics Adapter OpenGL Version | generic fallback; review |
| On-Board Graphics Adapter ID | generic fallback; review |
| On-Board Graphics Adapter Family | generic fallback; review |
| Discrete Graphics Adapter Model (Video Card Model) | generic fallback; review |
| Discrete Graphics Memory Type | generic fallback; review |
| Discrete Graphics Adapters Installed | generic fallback; review |
| Video Support | generic fallback; review |
| Camera (Other Detail) | generic fallback; review |
| Pointing Device | generic fallback; review |
| Number of Keys | generic fallback; review |
| USB 2.0 Port Slot | generic fallback; review |
| USB 3.0 (3.0 Gen 1) Type-A Port Slot | generic fallback; review |
| USB 3.1 (3.1 Gen 2) Type-A Port Slot | generic fallback; review |
| HDMI Port Slot | generic fallback; review |
| Thunderbolt 3 Port Slot | generic fallback; review |
| Mini Display Port Slot | generic fallback; review |
| Headphone Outputs | generic fallback; review |
| Optical Drive Type | generic fallback; review |
| Storage Media | generic fallback; review |
| Number of Hard Drive(s) Installed | generic fallback; review |
| Number of Solid State Drive(s) (SSD) Installed | generic fallback; review |
| Compatible Memory Cards | generic fallback; review |

## 9. Research references
- https://psref.lenovo.com/Product/IdeaPad/IdeaPad_Slim_5_14IMH9 — Manufacturer configuration database; Family page contains multiple CPU configurations; select exact regional MPN before using memory or storage.
- https://psref.lenovo.com/Detail/IdeaPad/IdeaPad_Slim_5_14IMH9?M=83DA003MRM — Manufacturer specific configuration; Processor, installed soldered RAM, display and storage each have own rows; different MPN from sample, not evidence for sample itself.
- https://support.apple.com/en-in/105099 — Manufacturer technical guide; USB-C connector roles and supported capabilities differ; compatibility needs exact model. (related-category reference)

Workbook and original project prompt definitions are primary references for field names and existing policies.

## 10. Prompt development status
| Component | Status |
| --- | --- |
| Workbook / model fields | Inspected |
| Web research | Category-specific web results reviewed |
| Domain tips | Draft |
| Context-aware instructions | 136 fields drafted |
| Product title | Proposed |
| Generic / policy review fields | 55 |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
