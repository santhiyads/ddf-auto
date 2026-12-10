# Video Game Software — Prompt research V1.0

## 1. Actual template analysis
Source: `DDF_Templates_Sample/Video Game Software.xlsx`; Template version: 23.

Columns: **56**; AI-enabled: **13**; automatic: 7; rules: 7; excluded: 29; sample rows: 1. Existing fill policies are retained, not independently approved.

| Sample row | GTIN | Actual delivery title |
| --- | --- | --- |
| 4 | 3307216255772 | Skull & Bones Special Edition - Sony PlayStation 5 |

## 2. Web research — how information appears
**Research status: Related-category web guidance only.** Representative web results/excerpts, not independent verification of all sample SKUs or all source pages.

| Source | Type | Observed presentation / relevance |
| --- | --- | --- |
| [1](https://support.apple.com/en-in/105099) | Manufacturer technical guide | USB-C connector roles and supported capabilities differ; compatibility needs exact model. |
| [2](https://support.apple.com/en-in/120548) | Manufacturer support | Package charger inclusion varies by region; compatible adapters are not necessarily included. |
| [3](https://www.apple.com/in/shop/product/mw2m3hn/a/140w-usb-c-power-adapter) | Manufacturer product page | Adapter power and compatible device models are distinct; maximum output is not the connected device's actual draw. |
Related sources are analogues, not evidence for this exact category or SKU.

Category-specific interpretation: Minimum and recommended PC requirements are separate groups; console edition does not have PC requirements unless specifically stated. Don't copy requirements from another platform.

## 3. Where fields appear on websites
Source labels are proposed retrieval guidance; not a claim that every site exposes each field.

| Excel column | Field | Likely source labels | Extraction trap / instruction |
| --- | --- | --- | --- |
| I | country of origin | Made in; Country of origin; Manufactured in | Explicit origin of the finished product, not brand headquarters, ingredient origin or design location. |
| P | Manufacturer Name | Manufacturer; Manufactured by | Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer. |
| R | Product Marketing | Description; product benefits; specifications | Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar. |
| W | Processor [W] | CPU; processor | Exact installed or required processor as applicable; preserve configuration or minimum/recommended basis. |
| X | Graphics [X] | GPU; graphics requirement | Stated GPU specification or requirement with context; not inferred from CPU. |
| Y | Memory [Y] | RAM; memory requirement | Stated memory requirement or installed RAM with unit and minimum/recommended distinction. |
| Z | Disk space [Z] | Storage requirement; disk space | Stated required disk space with unit; not installed capacity. |
| AA | System [AA] | Operating system; platform | Stated supported/required system or platform for selected edition, with version and minimum/recommended context. |
| AB | Processor [AB] | CPU; processor | Exact installed or required processor as applicable; preserve configuration or minimum/recommended basis. |
| AC | Graphics [AC] | GPU; graphics requirement | Stated GPU specification or requirement with context; not inferred from CPU. |
| AD | Memory [AD] | RAM; memory requirement | Stated memory requirement or installed RAM with unit and minimum/recommended distinction. |
| AE | Disk space [AE] | Storage requirement; disk space | Stated required disk space with unit; not installed capacity. |
| AF | System [AF] | Operating system; platform | Stated supported/required system or platform for selected edition, with version and minimum/recommended context. |

## 4. Domain Knowledge Prompt
```text
# Domain-specific extraction tips: send only tips relevant to requested fields.
[Processor, Graphics, Memory, Disk space, System] Minimum and recommended PC requirements are separate groups; console edition does not have PC requirements unless specifically stated. Don't copy requirements from another platform.
[Processor] Exact regional configuration matters. CPU family/model, physical cores, threads, base clock and turbo clock are separate. Hybrid cores may have different clocks.
```

## 5. Context-Aware Field Prompt
```text
country of origin: Explicit origin of the finished product, not brand headquarters, ingredient origin or design location.
Manufacturer Name: Actual explicitly named manufacturer; exclude seller, importer and brand owner unless stated to be manufacturer.
Product Marketing: Create 2–3 professional product marketing sentences for commercial and promotional use, using verified product information. Highlight key features and customer benefits in clear, engaging language. Write in your own words without copying source content or inventing claims. Use sentence case and correct grammar.
Processor [W]: Exact installed or required processor as applicable; preserve configuration or minimum/recommended basis.
Graphics [X]: Stated GPU specification or requirement with context; not inferred from CPU.
Memory [Y]: Stated memory requirement or installed RAM with unit and minimum/recommended distinction.
Disk space [Z]: Stated required disk space with unit; not installed capacity.
System [AA]: Stated supported/required system or platform for selected edition, with version and minimum/recommended context.
Processor [AB]: Exact installed or required processor as applicable; preserve configuration or minimum/recommended basis.
Graphics [AC]: Stated GPU specification or requirement with context; not inferred from CPU.
Memory [AD]: Stated memory requirement or installed RAM with unit and minimum/recommended distinction.
Disk space [AE]: Stated required disk space with unit; not installed capacity.
System [AF]: Stated supported/required system or platform for selected edition, with version and minimum/recommended context.
```

## 6. Output format analysis
Raw evidence-backed values first; local Python handles codes, units and formatting. Workbook guidance is authoritative.

| Column | Field | Raw output | Excel output | Sample values / coverage |
| --- | --- | --- | --- | --- |
| I | country of origin | Raw label(s) | DDF ID (check allowed code sheet) | Japan (1/1) |
| P | Manufacturer Name | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| R | Product Marketing | Text or raw list | Text; preserve workbook guidance | Existing marketing text present where populated (1/1) |
| W | Processor [W] | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| X | Graphics [X] | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Y | Memory [Y] | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| Z | Disk space [Z] | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AA | System [AA] | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AB | Processor [AB] | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AC | Graphics [AC] | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AD | Memory [AD] | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AE | Disk space [AE] | Text or raw list | Text; preserve workbook guidance |  (0/1) |
| AF | System [AF] | Text or raw list | Text; preserve workbook guidance |  (0/1) |

## 7. Product Title Prompt
```text
Generate a standardized product title from original ITEM_DESC and verified attributes.
Title structure: Game Title + Edition + Platform.
Preserve exact official names, model references, variants and meaningful pack quantities. Use Title Case while preserving official capitalization and technical abbreviations. Omit unavailable attributes, duplicates and unsupported claims; do not silently merge conflicting variants. Return the title as Description when requested.
```
Title convention is a proposed standard derived from samples/category, not a validated exact reproduction.

## 8. Issues and review requirements
- Existing fill:model flags are retained; blank samples do not prove a field must be excluded.
- Replace legacy marketing copy instructions with original promotional writing; adapt evidence validation for generated text.
- No full dropdown lists in runtime prompts; mapping remains a separate Python task.
- Preserve original field spelling and use column identifiers to disambiguate duplicate field names.
- Minimum and recommended PC requirements are separate groups; console edition does not have PC requirements unless specifically stated. Don't copy requirements from another platform.

No generic fallback flagged; field guidance still needs empirical testing.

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
| Context-aware instructions | 13 fields drafted |
| Product title | Proposed |
| Generic / policy review fields |  |
| Common system / marketing / online | Reuse |
| Runtime integration and testing | Not performed |
