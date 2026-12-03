CATEGORY_SEARCH_QUERY_PROMPTS = {
    "Fragrance products": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact fragrance/product name, concentration (e.g., Eau de Parfum, Eau de Toilette, Parfum, Cologne, Elixir), and bottle volume (e.g., ml / fl oz). Treat barcode as a distinct identifier from any SKU or set code, and never invent missing attributes.

2. Exact-product query:
Combine the exact brand, distinctive fragrance name in quotation marks when helpful, concentration, and volume (for example: brand + "fragrance name" + concentration + volume).

3. Variant query:
Include the exact bottle size/volume, concentration strength, edition (e.g., Intense, Collector's Edition, Travel Spray), or gift set/tester designation only when present in the product information.

4. Official website query:
Search for the exact fragrance name and brand using official brand terms or a known official brand domain via `site:` when known.

5. Product image query:
Include product type and visual/packaging terms such as bottle or product image alongside the brand and fragrance name to surface clean bottle or packshots.

6. Fallback query:
When the exact model/SKU or distinctive line is unclear, use the original product description, identifiable brand, and fragrance category terms (e.g., perfume, cologne, aftershave) with key volume or scent details.

7. Exclusion and mismatch rules:
Avoid matching different volumes/sizes, wrong concentrations (e.g., EDT vs. EDP), sample vials/carded samples unless specified, body lotions/shower gels/deodorants when a standalone fragrance bottle is described, reviews, blogs, news, videos, and generic category pages.
""",
    "Colour cosmetics": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact cosmetic product name, shade name or shade number/code (preserving exact alphanumeric codes), and product type. Do not confuse barcodes with shade codes or SKUs, and do not invent missing shade details.

2. Exact-product query:
Combine the exact brand, product name, and exact shade name or shade code (quoting distinctive names or codes when helpful).

3. Variant query:
Include the exact shade/color number or name, finish, formula/edition, or size/weight only when supported by the input.

4. Official website query:
Target the official brand website using official brand terms or a known official brand domain via `site:` with the product name and shade.

5. Product image query:
Include terms like product image, swatch, or packaging alongside brand, product name, and shade to locate clear product or shade packshots.

6. Fallback query:
When exact shade or product line details are incomplete, use the original product description, identifiable brand, and cosmetic item type (e.g., lipstick, mascara, foundation, eyeliner, blush, bronzer, highlighter, nail polish).

7. Exclusion and mismatch rules:
Exclude different shades or color numbers, refills vs. full-size items unless specified, lip/eye/face brushes or tools unless part of the item, makeup tutorials/reviews, blogs, news, videos, and generic category pages.
""",
    "Skincare, body and hair products": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact product/line name, format/product type (e.g., serum, cream, cleanser, shampoo, conditioner, body wash, body oil, soap, deodorant, kit), and net volume or weight (ml, g, oz). Keep barcode separate from product/SKU codes and avoid guessing unstated skin/hair types or sizes.

2. Exact-product query:
Combine brand name, exact product name in quotation marks if distinctive, key format, and exact size/volume.

3. Variant query:
Include exact size/capacity (e.g., ml, g), formula/edition, or multi-piece/kit details only when present in the product description.

4. Official website query:
Query the official brand site using official brand terms or a known official brand domain via `site:` together with the exact product name and size.

5. Product image query:
Add terms such as product image or packaging with the brand and product name to find clean bottle, jar, tube, or set images.

6. Fallback query:
When exact line names or codes are missing, fall back to the original product description, identifiable brand, and core category/format words.

7. Exclusion and mismatch rules:
Reject wrong sizes/volumes, travel/mini/sample sizes when full size is indicated (or vice versa), single items vs. kits/sets, dermatological/beauty reviews, blogs, news, videos, and generic category pages.
""",
    "Personal-care electrical devices": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact model number (preserving case, hyphens, and characters verbatim), and appliance type (e.g., hair dryer, hair clipper, trimmer, epilator, IPL hair removal device, massager, styling tool set). Treat barcode as distinct from model number and never invent model codes.

2. Exact-product query:
Use the exact brand and exact model number (quoting the model number when helpful) paired with the device type.

3. Variant query:
Include supported color, voltage/region edition, attachment/set configuration, or model revision only when present in the product information.

4. Official website query:
Search the official manufacturer/brand website using official terms or a known official brand domain via `site:` with the exact model number.

5. Product image query:
Include product image or appliance terms with brand and exact model number to surface clean studio product images.

6. Fallback query:
When the exact model number is absent, use the original product description, identifiable brand, device type, and any stated features or attachments.

7. Exclusion and mismatch rules:
Exclude replacement heads, combs, guards, charging cables, power adapters, travel pouches, or other accessories unless the accessory itself is the product; avoid different model numbers, reviews, comparisons, blogs, news, videos, and generic category pages.
""",
    "Shaving products and accessories": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact product line or model/reference number (preserving exact formatting), item type (e.g., razor, razor blades, shaving brush, electric razor accessory/foil/cutter), and pack count or size. Keep barcode separate from model/reference numbers.

2. Exact-product query:
Combine exact brand, exact model/reference number or product name (quoted when helpful), and item type.

3. Variant query:
Include pack quantity (e.g., count/pack of blades), handle/brush material or size, or compatibility model only when stated in the input.

4. Official website query:
Search the official brand website using official brand terms or a known official brand domain via `site:` along with the product name or model number.

5. Product image query:
Include product image or packaging terms with brand, product/model identifier, and pack/item type to find accurate product photos.

6. Fallback query:
When exact model/SKU details are unavailable, use the original product description, identifiable brand, and shaving product type.

7. Exclusion and mismatch rules:
Avoid wrong blade counts/pack sizes, incompatible shaver heads/cassettes, shaving gels/foams/balms unless specified, reviews, blogs, news, videos, and generic category pages.
""",
    "Oral-care devices": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact model number (preserving exact characters), and oral-care device type (electric toothbrush, power flosser/water flosser, sonic toothbrush). Treat barcode as distinct from model number and never guess model numbers.

2. Exact-product query:
Combine exact brand, exact model number (quoted when helpful), and device type.

3. Variant query:
Include color, edition, handle count (e.g., twin pack), or included tips/charging base details only when present in the product description.

4. Official website query:
Search the official brand/manufacturer site using official terms or a known official brand domain via `site:` with the exact model number.

5. Product image query:
Include product image terms with brand and exact model number to retrieve clean product photos.

6. Fallback query:
When exact model numbers are missing, use the original product description, identifiable brand, and device type (e.g., toothbrush or power flosser).

7. Exclusion and mismatch rules:
Exclude standalone replacement brush heads, replacement flosser nozzles, or travel cases unless they are the described item; avoid different model numbers, dental reviews, blogs, news, videos, and generic category pages.
""",
    "Jewellery": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand/designer name, exact style/SKU/reference number or collection name (preserving exact codes), and jewellery type (necklace, bracelet, earrings, anklet, charm, pendant). Keep barcode separate from SKU/reference numbers and never invent materials, stones, or lengths.

2. Exact-product query:
Combine exact brand, exact SKU/reference code or distinctive piece name (quoted when helpful), and jewellery type.

3. Variant query:
Include metal color/finish (e.g., gold tone, silver, rose gold), stone/motif, chain/size specification, or edition only when supported by the input.

4. Official website query:
Search the official brand website using official terms or a known official brand domain via `site:` with the SKU/reference code or collection name.

5. Product image query:
Include product image or jewellery terms with brand, SKU/collection name, and piece type to find clean product shots.

6. Fallback query:
When exact SKU/reference numbers are unavailable, use the original product description, identifiable brand, piece type, and stated design or finish words.

7. Exclusion and mismatch rules:
Exclude different jewellery pieces within the same collection (e.g., earrings vs. necklace vs. bracelet), unverified metal purity/karat claims, jewellery boxes/polishing cloths unless specified, fashion/style blogs, news, videos, and generic category pages.
""",
    "Traditional watches": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact watch brand and exact reference/model number (preserving exact case, letters, and numbers without alteration), followed by watch/ timepiece context. Treat barcode as distinct from watch reference/model numbers and never invent case sizes or strap materials.

2. Exact-product query:
Use the exact brand and exact reference/model number (quoting the model/reference number when helpful) along with watch.

3. Variant query:
Include case diameter/size, dial color, strap/bracelet material (e.g., leather strap, metal bracelet), or movement/edition details only when present in the product description.

4. Official website query:
Search the official watchmaker/brand website using official terms or a known official brand domain via `site:` with the exact reference/model number.

5. Product image query:
Include product image or watch terms with brand and exact reference/model number to locate clean watch dial/case images.

6. Fallback query:
When an exact reference/model number is missing, use the original product description, identifiable brand, watch type, and any stated case or strap attributes.

7. Exclusion and mismatch rules:
Exclude different reference/model numbers, smartwatches/fitness trackers unless specified, loose watch straps/boxes/winders when a watch is described, collector forums/reviews, blogs, news, videos, and generic category pages.
""",
    "Smart wearables and activity trackers": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact model name or model number (preserving exact formatting), and wearable type (smartwatch, activity monitor, fitness tracker). Treat barcode as separate from model number and never invent case sizes, connectivity specs, or colors.

2. Exact-product query:
Combine exact brand, exact model name/number (quoted when helpful), and smartwatch or activity monitor/tracker.

3. Variant query:
Include case size (e.g., mm), band/strap color or material, or cellular/GPS edition only when supported by the input.

4. Official website query:
Search the official manufacturer/brand website using official terms or a known official brand domain via `site:` with the exact model name or number.

5. Product image query:
Include product image terms with brand and exact model name/number to find clean device images.

6. Fallback query:
When exact model numbers are unavailable, use the original product description, identifiable brand, and wearable category terms.

7. Exclusion and mismatch rules:
Exclude standalone replacement bands/straps, screen protectors, or chargers unless specified; avoid different model numbers or generations, tech reviews, comparisons, blogs, news, videos, and generic category pages.
""",
    "Watch straps and bands": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact strap/band SKU, model code, or line name (preserving exact characters), and strap/band terminology (watch strap, watch band, bracelet). Keep barcode separate from SKU/model codes and never invent lug widths or materials.

2. Exact-product query:
Combine exact brand, exact strap/band SKU or model/line name (quoted when helpful), and watch strap or watch band.

3. Variant query:
Include lug width/size (e.g., mm or S/M/L), material (e.g., leather, silicone, stainless steel, nylon), color, or compatible watch series/model only when present in the product description.

4. Official website query:
Search the official brand website using official terms or a known official brand domain via `site:` with the strap/band SKU or name.

5. Product image query:
Include product image or watch strap/band terms with brand and SKU/model/variant details to find clear strap images.

6. Fallback query:
When exact SKU or model details are absent, use the original product description, identifiable brand, and watch strap/band terms with stated size or color.

7. Exclusion and mismatch rules:
Exclude full watches unless explicitly stated, wrong lug widths/sizes, incompatible connector types, reviews, blogs, news, videos, and generic category pages.
""",
    "Laptops": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact laptop model number or part/SKU number (preserving exact alphanumeric strings), and product series/type (laptop, notebook). Treat barcode as distinct from manufacturer model/part numbers and never invent CPU, RAM, storage, or screen size specs.

2. Exact-product query:
Combine exact brand, exact model/part number (quoted when helpful), and laptop.

3. Variant query:
Include screen size (e.g., 14-inch, 15.6-inch), processor/memory/storage configuration, or color/edition only when explicitly present in the product description.

4. Official website query:
Search the official manufacturer website using official terms or a known official brand domain via `site:` with the exact model or part number.

5. Product image query:
Include product image or laptop terms with brand and exact model/part number to locate clean product shots.

6. Fallback query:
When exact model/part numbers are missing, use the original product description, identifiable brand, series name, and laptop/notebook terms.

7. Exclusion and mismatch rules:
Exclude different model/SKU configurations, laptop bags/sleeves, docks, chargers, or mice unless described; avoid performance reviews, benchmark articles, blogs, news, videos, and generic category pages.
""",
    "Mobile phones and tablets": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact device model name or model/SKU code (preserving exact formatting), and device type (smartphone/mobile phone or tablet). Keep barcode separate from model/SKU numbers and never invent storage capacity, RAM, or color.

2. Exact-product query:
Combine exact brand, exact model name/number (quoted when helpful), and phone or tablet.

3. Variant query:
Include storage capacity (e.g., GB/TB), color, connectivity/edition (e.g., 5G, Wi-Fi), or model variant only when present in the product information.

4. Official website query:
Search the official brand/manufacturer website using official terms or a known official brand domain via `site:` with the exact model name or number.

5. Product image query:
Include product image terms with brand and exact model name/number to find clean device images.

6. Fallback query:
When exact model numbers or storage variants are unclear, use the original product description, identifiable brand, and mobile phone or tablet terms.

7. Exclusion and mismatch rules:
Exclude phone/tablet cases, screen protectors, chargers, cables, or styluses unless specified; avoid different storage tiers or model generations, reviews, rumor/news articles, blogs, videos, and generic category pages.
""",
    "Audio and wireless devices": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact model number or model name (preserving exact case, hyphens, and characters), and audio/wireless device type (headphones, headset, earbuds, speaker, bluetooth transmitter). Treat barcode as separate from model number and never guess specs or colors.

2. Exact-product query:
Combine exact brand, exact model number/name (quoted when helpful), and the device type.

3. Variant query:
Include color, edition, or form factor (e.g., over-ear, in-ear, wireless) only when supported by the product description.

4. Official website query:
Search the official brand website using official terms or a known official brand domain via `site:` with the exact model number or name.

5. Product image query:
Include product image terms with brand and exact model number/name to locate clean product photos.

6. Fallback query:
When exact model numbers are missing, use the original product description, identifiable brand, and audio/wireless device type.

7. Exclusion and mismatch rules:
Exclude replacement ear tips, ear cushions, audio cables, charging cases, or stands unless specified; avoid different model numbers, audio reviews, blogs, news, videos, and generic category pages.
""",
    "Digital and surveillance cameras": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact camera model number (preserving exact characters and formatting), and camera type (digital camera, compact camera, action/mirrorless/DSLR camera, surveillance/security camera). Keep barcode separate from model number and never invent resolution or lens details.

2. Exact-product query:
Combine exact brand, exact model number (quoted when helpful), and camera.

3. Variant query:
Include color, kit/lens designation, or edition/channel variant only when present in the product description.

4. Official website query:
Search the official manufacturer/brand website using official terms or a known official brand domain via `site:` with the exact model number.

5. Product image query:
Include product image or camera terms with brand and exact model number to find clean camera images.

6. Fallback query:
When exact model numbers are unavailable, use the original product description, identifiable brand, and camera category terms.

7. Exclusion and mismatch rules:
Exclude camera bags, tripods, memory cards, batteries, chargers, mounting brackets, or lenses (when body/camera is described) unless specified; avoid different model numbers, camera reviews, blogs, news, videos, and generic category pages.
""",
    "Camera accessories and support": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact accessory model/SKU number (preserving exact characters), and accessory/support type (camera bag, camera case, tripod, monopod, camera accessory set). Treat barcode as separate from model/SKU number and never invent dimensions or compatibility.

2. Exact-product query:
Combine exact brand, exact model/SKU number (quoted when helpful), and the specific accessory or support type.

3. Variant query:
Include size/capacity, color, material, or bundle/set details only when supported by the product description.

4. Official website query:
Search the official brand/manufacturer website using official terms or a known official brand domain via `site:` with the exact model/SKU number.

5. Product image query:
Include product image terms with brand, exact model/SKU, and accessory type to surface clear product images.

6. Fallback query:
When exact model/SKU numbers are missing, use the original product description, identifiable brand, and accessory/support type.

7. Exclusion and mismatch rules:
Exclude cameras themselves, unrelated bags/tripods, or different model/SKU variants; avoid reviews, blogs, news, videos, and generic category pages.
""",
    "Camera batteries and chargers": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact battery or charger model/part number (preserving exact characters), and item type (camera battery or camera battery charger). Keep barcode separate from model/part numbers and never invent mAh, Wh, or voltage specs.

2. Exact-product query:
Combine exact brand, exact battery/charger model or part number (quoted when helpful), and battery or charger.

3. Variant query:
Include pack count (e.g., single or dual pack), capacity/voltage if stated, or compatible camera series only when present in the product description.

4. Official website query:
Search the official brand/manufacturer website using official terms or a known official brand domain via `site:` with the exact model/part number.

5. Product image query:
Include product image terms with brand and exact model/part number to locate clean battery or charger images.

6. Fallback query:
When exact part/model numbers are missing, use the original product description, identifiable brand, and camera battery or charger terms.

7. Exclusion and mismatch rules:
Exclude incompatible battery models, cameras, memory cards, or unrelated power adapters; avoid reviews, blogs, news, videos, and generic category pages.
""",
    "Camera film": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact film stock/name and ISO rating (e.g., ISO 200, ISO 400, ISO 800), film format (e.g., 35mm, 120), and exposure/pack count. Keep barcode separate from film codes and never invent ISO or exposure counts.

2. Exact-product query:
Combine exact brand, exact film name/code (quoted when helpful), format, ISO, and exposure/pack count.

3. Variant query:
Include exposure count (e.g., 24/36 exposures), pack quantity (e.g., single roll or multi-pack), or color/black-and-white type only when present in the input.

4. Official website query:
Search the official film manufacturer website using official terms or a known official brand domain via `site:` with the film name and ISO.

5. Product image query:
Include product image or film box/roll terms with brand, film name, ISO, and pack count to find accurate packaging images.

6. Fallback query:
When exact film codes or counts are incomplete, use the original product description, identifiable brand, and camera film/roll terms.

7. Exclusion and mismatch rules:
Exclude different ISO ratings, wrong film formats (e.g., 35mm vs. 120 vs. instant), cameras, photo scanning/developing guides, reviews, blogs, news, videos, and generic category pages.
""",
    "Digital storage": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact model/part number or product line, storage capacity (e.g., GB or TB), and storage type (USB flash drive, SD/microSD flash memory card, external/internal hard drive or SSD). Treat barcode as distinct from model/part number and never guess capacity.

2. Exact-product query:
Combine exact brand, exact model/part number or product line (quoted when helpful), capacity, and storage type.

3. Variant query:
Include storage capacity, interface/speed class (e.g., USB 3.2, UHS-I/II, NVMe), or multi-pack count only when present in the product description.

4. Official website query:
Search the official manufacturer website using official terms or a known official brand domain via `site:` with the exact model/part number or line.

5. Product image query:
Include product image terms with brand, model/capacity, and storage type to find clean product or packaging images.

6. Fallback query:
When exact model numbers are missing, use the original product description, identifiable brand, capacity, and storage type.

7. Exclusion and mismatch rules:
Exclude different storage capacities, wrong card formats (e.g., SD vs. microSD), enclosures/cables unless specified, benchmark reviews, blogs, news, videos, and generic category pages.
""",
    "Computer input peripherals": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact model number or model name (preserving exact characters), and peripheral type (keyboard, mechanical keyboard, wireless keyboard). Keep barcode separate from model number and never invent layout, switch type, or wireless features.

2. Exact-product query:
Combine exact brand, exact model number/name (quoted when helpful), and keyboard.

3. Variant query:
Include color, layout/form factor (e.g., compact, TKL, full-size), or wireless/wired edition only when present in the product description.

4. Official website query:
Search the official manufacturer/brand website using official terms or a known official brand domain via `site:` with the exact model number or name.

5. Product image query:
Include product image or keyboard terms with brand and exact model number/name to find clean product shots.

6. Fallback query:
When exact model numbers are unavailable, use the original product description, identifiable brand, and keyboard terms.

7. Exclusion and mismatch rules:
Exclude keycap sets, wrist rests, mice, or cables unless specified; avoid different model numbers, typing reviews, blogs, news, videos, and generic category pages.
""",
    "Mobile phone protection, stands and stylus": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact model/SKU number or product name (preserving exact characters), accessory type (phone case, screen protector, phone stand, stylus pen), and compatible device model when stated. Treat barcode as separate from model/SKU numbers and never guess target phone models.

2. Exact-product query:
Combine exact brand, exact model/SKU or product name (quoted when helpful), accessory type, and compatible device if stated.

3. Variant query:
Include color, finish/material (e.g., clear, silicone, MagSafe/magnetic), or pack count only when supported by the input.

4. Official website query:
Search the official brand/manufacturer website using official terms or a known official brand domain via `site:` with the exact model/SKU or product name.

5. Product image query:
Include product image terms with brand, accessory type, and compatible model/color to find clear product images.

6. Fallback query:
When exact model/SKU codes are missing, use the original product description, identifiable brand, accessory type, and compatible device name.

7. Exclusion and mismatch rules:
Exclude cases/protectors/stands for different phone models, the phone itself, chargers unless specified, reviews, blogs, news, videos, and generic category pages.
""",
    "Power adapters and chargers": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact model/part number (preserving exact characters), wattage/output if stated (e.g., W), and item type (power adapter, charger, wireless charger, travel adapter). Keep barcode separate from model/part numbers and never invent wattage or port count.

2. Exact-product query:
Combine exact brand, exact model/part number (quoted when helpful), and charger or power adapter.

3. Variant query:
Include wattage (e.g., 20W, 30W, 65W), plug/connector type, color, or included cable details only when present in the product description.

4. Official website query:
Search the official manufacturer/brand website using official terms or a known official brand domain via `site:` with the exact model/part number.

5. Product image query:
Include product image terms with brand and exact model/part number to locate clean charger/adapter images.

6. Fallback query:
When exact model/part numbers are missing, use the original product description, identifiable brand, and charger or adapter terms.

7. Exclusion and mismatch rules:
Exclude different wattage models, standalone cables unless specified, power banks unless described as such, safety/recall news, reviews, blogs, videos, and generic category pages.
""",
    "GPS navigation devices": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact model number or model name (preserving exact characters), and GPS/navigation device type. Treat barcode as distinct from model number and never guess screen size or map coverage.

2. Exact-product query:
Combine exact brand, exact model number/name (quoted when helpful), and GPS or navigation.

3. Variant query:
Include display size, regional map/edition designation, or model series details only when present in the product description.

4. Official website query:
Search the official manufacturer/brand website using official terms or a known official brand domain via `site:` with the exact model number or name.

5. Product image query:
Include product image or GPS terms with brand and exact model number/name to find clean device images.

6. Fallback query:
When exact model numbers are unavailable, use the original product description, identifiable brand, and GPS/navigation terms.

7. Exclusion and mismatch rules:
Exclude mounting brackets, suction cups, car chargers, or map update cards unless specified; avoid different model numbers, reviews, blogs, news, videos, and generic category pages.
""",
    "Multimedia projectors": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact projector model number (preserving exact case, hyphens, and characters), and projector type (multimedia projector, mini/portable projector). Keep barcode separate from model number and never invent lumens, resolution, or throw ratio.

2. Exact-product query:
Combine exact brand, exact model number (quoted when helpful), and projector.

3. Variant query:
Include color, wireless/smart edition, or model revision only when present in the product description.

4. Official website query:
Search the official manufacturer/brand website using official terms or a known official brand domain via `site:` with the exact model number.

5. Product image query:
Include product image or projector terms with brand and exact model number to find clean product images.

6. Fallback query:
When exact model numbers are missing, use the original product description, identifiable brand, and projector terms.

7. Exclusion and mismatch rules:
Exclude replacement projector lamps/bulbs, projection screens, ceiling mounts, or cables unless specified; avoid different model numbers, reviews, blogs, news, videos, and generic category pages.
""",
    "Video game consoles": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand/platform name, exact console model name or model/SKU number (preserving exact formatting), and console/edition details. Treat barcode as separate from model/SKU numbers and never invent storage capacity, disc vs. digital edition, or bundle inclusions.

2. Exact-product query:
Combine exact brand/platform, exact console model name/number (quoted when helpful), and console.

3. Variant query:
Include storage capacity, disc/digital edition, color, or special/bundle edition only when supported by the product description.

4. Official website query:
Search the official platform/manufacturer website using official terms or a known official brand domain via `site:` with the exact console model name or number.

5. Product image query:
Include product image or console terms with brand and exact model name/number to find clean console images.

6. Fallback query:
When exact model numbers or editions are unclear, use the original product description, identifiable brand/platform, and video game console terms.

7. Exclusion and mismatch rules:
Exclude standalone controllers, games, cables, or skins unless part of the described console product; avoid different editions/capacities, reviews, news, blogs, videos, and generic category pages.
""",
    "Video game software": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact game title, target platform/console (e.g., PlayStation, Xbox, Nintendo Switch, PC), and edition/format (e.g., Standard, Deluxe, Collector's Edition, physical disc/cartridge). Keep barcode separate from SKU/catalog numbers and never invent editions or platforms.

2. Exact-product query:
Combine exact game title (quoted when helpful), platform name, and game or edition.

3. Variant query:
Include edition (e.g., Gold, Ultimate, Collector's) or regional/bundle designation only when present in the product description.

4. Official website query:
Search the official publisher or platform website using official terms or a known official brand domain via `site:` with the game title and platform.

5. Product image query:
Include cover art, box art, or product image terms with game title and platform to find clean game packaging images.

6. Fallback query:
When full edition or platform details are incomplete, use the original product description, identifiable game title, and video game terms.

7. Exclusion and mismatch rules:
Exclude wrong platforms/consoles, season passes/DLC codes/merchandise unless described as the product, game reviews, walkthroughs, news, blogs, videos, and generic category pages.
""",
    "Portable game console accessories": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact accessory model/SKU number or name (preserving exact characters), accessory type (controller, grip, carrying case, dock, charger, screen protector), and compatible portable console. Treat barcode as separate from model/SKU numbers and never guess compatibility.

2. Exact-product query:
Combine exact brand, exact model/SKU or accessory name (quoted when helpful), accessory type, and compatible portable console.

3. Variant query:
Include color, edition, or pack count only when present in the product description.

4. Official website query:
Search the official brand/manufacturer website using official terms or a known official brand domain via `site:` with the exact model/SKU or accessory name.

5. Product image query:
Include product image terms with brand, accessory type, and compatible console to find clean accessory images.

6. Fallback query:
When exact model/SKU numbers are missing, use the original product description, identifiable brand, accessory type, and portable console name.

7. Exclusion and mismatch rules:
Exclude the portable game console itself, accessories for different consoles, reviews, blogs, news, videos, and generic category pages.
""",
    "Toys, board games and puzzles": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact toy/game/puzzle title or model/item number (preserving exact codes), and item type (board game, mechanical puzzle, robotic toy, toy drawing tablet). Keep barcode separate from item/model numbers and never invent piece counts or age ranges.

2. Exact-product query:
Combine exact brand, exact title or model/item number (quoted when helpful), and toy/game/puzzle type.

3. Variant query:
Include piece count, color, edition, or character/theme only when explicitly present in the product description.

4. Official website query:
Search the official brand/manufacturer website using official terms or a known official brand domain via `site:` with the title or model/item number.

5. Product image query:
Include product image or box/toy terms with brand and title/model to locate clean product or packaging images.

6. Fallback query:
When exact item numbers or titles are partial, use the original product description, identifiable brand, and category terms (board game, puzzle, robotic toy, drawing tablet).

7. Exclusion and mismatch rules:
Exclude expansion packs when a base game is described (or vice versa), different piece counts/editions, toy reviews, parenting blogs, news, videos, and generic category pages.
""",
    "Bags and luggage": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact style/model/SKU number or collection name (preserving exact codes), and bag/luggage type (backpack, briefcase, duffel bag, handbag, suitcase). Treat barcode as separate from SKU/style numbers and never guess dimensions, liters, or colors.

2. Exact-product query:
Combine exact brand, exact style/SKU or collection name (quoted when helpful), and bag/luggage type.

3. Variant query:
Include size/dimensions/capacity (e.g., carry-on, large, liters, inches), color, material, or collection detail only when present in the product description.

4. Official website query:
Search the official brand website using official terms or a known official brand domain via `site:` with the style/SKU code or collection name.

5. Product image query:
Include product image or bag/luggage terms with brand, style/collection, and color to surface clean product shots.

6. Fallback query:
When exact style/SKU numbers are unavailable, use the original product description, identifiable brand, and bag/luggage type with stated size or color.

7. Exclusion and mismatch rules:
Exclude different bag types within the same line (e.g., backpack vs. duffel vs. handbag), wrong luggage sizes, small pouches/tags unless described, fashion blogs, reviews, news, videos, and generic category pages.
""",
    "Fashion and personal accessories": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact style/SKU/model code or collection name (preserving exact characters), and accessory type (wallet, money clip, business card case, cosmetic/toiletry bag, keychain, scarf, shawl). Keep barcode separate from SKU/style codes and never invent materials or colors.

2. Exact-product query:
Combine exact brand, exact style/SKU or product/collection name (quoted when helpful), and accessory type.

3. Variant query:
Include color, pattern/print, material (e.g., leather, silk), or size/dimensions only when supported by the product description.

4. Official website query:
Search the official brand website using official terms or a known official brand domain via `site:` with the style/SKU code or accessory name.

5. Product image query:
Include product image terms with brand, SKU/style or accessory type, and color/pattern to locate clean product images.

6. Fallback query:
When exact style/SKU codes are missing, use the original product description, identifiable brand, and accessory type.

7. Exclusion and mismatch rules:
Exclude different accessory types (e.g., wallet vs. card case vs. keychain), wrong colors/patterns, styling/fashion blogs, reviews, news, videos, and generic category pages.
""",
    "Sunglasses": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact model/style number or frame code (preserving exact case, slashes, and characters), and sunglasses context. Treat barcode as distinct from eyewear model/color codes and never invent lens color or frame material.

2. Exact-product query:
Combine exact brand, exact model/style number (quoted when helpful), and sunglasses.

3. Variant query:
Include lens color/tint, frame color/shape, polarized/edition designation, or lens width/size only when present in the product description.

4. Official website query:
Search the official eyewear/brand website using official terms or a known official brand domain via `site:` with the exact model/style number.

5. Product image query:
Include product image or sunglasses terms with brand and exact model/style number to find clean eyewear images.

6. Fallback query:
When exact model/style numbers are missing, use the original product description, identifiable brand, and sunglasses terms with stated frame/lens details.

7. Exclusion and mismatch rules:
Exclude prescription optical frames unless specified, sunglasses cases/cleaning cloths/cords when sunglasses are described, different color/lens codes, fashion blogs, reviews, news, videos, and generic category pages.
""",
    "Swimming goggles and masks": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact model number or product name (preserving exact characters), and item type (swim goggles or swim mask). Keep barcode separate from model numbers and never invent lens tint, anti-fog/polarized specs, or sizing.

2. Exact-product query:
Combine exact brand, exact model number/name (quoted when helpful), and swim goggles or swim mask.

3. Variant query:
Include lens color/tint, frame/strap color, or junior/adult sizing only when present in the product description.

4. Official website query:
Search the official brand website using official terms or a known official brand domain via `site:` with the exact model number or name.

5. Product image query:
Include product image or goggles/mask terms with brand and exact model number/name to find clean product images.

6. Fallback query:
When exact model numbers are unavailable, use the original product description, identifiable brand, and swim goggles or swim mask terms.

7. Exclusion and mismatch rules:
Exclude swim caps, earplugs, nose clips, or kickboards unless described; avoid different lens tints/sizes, sporting reviews, blogs, news, videos, and generic category pages.
""",
    "Books and publications": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact book/publication title, author/editor/publisher name, ISBN/catalog code if present, and format (hardcover, paperback, edition). Keep barcode separate from ISBN unless clearly an ISBN, and never guess edition or binding.

2. Exact-product query:
Use the exact title (quoted) paired with the author or publisher name and format/edition if stated.

3. Variant query:
Include edition (e.g., illustrated, revised, anniversary), binding/format (hardcover, paperback), or language/volume only when present in the product description.

4. Official website query:
Search the official publisher or author/brand website using official terms or a known publisher domain via `site:` with the exact title.

5. Product image query:
Include book cover or product image terms with exact title and author/publisher to find clean cover images.

6. Fallback query:
When title or author details are partial, use the original product description, identifiable title/author/publisher words, and book/publication terms.

7. Exclusion and mismatch rules:
Exclude different bindings/editions when a specific format is indicated, book reviews, literary criticism/blogs, news, interviews, videos, and generic category pages.
""",
    "Writing instruments": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact model/SKU/reference number or collection name (preserving exact characters), and writing instrument type (pen, ballpoint pen, rollerball, fountain pen). Treat barcode as separate from model/SKU numbers and never guess ink color or nib size.

2. Exact-product query:
Combine exact brand, exact model/SKU or collection name (quoted when helpful), and pen/writing instrument type.

3. Variant query:
Include finish/color (e.g., silver, black, gold trim), pen mechanism/tip type (ballpoint, rollerball, fountain), or special edition only when supported by the input.

4. Official website query:
Search the official brand website using official terms or a known official brand domain via `site:` with the exact model/SKU or collection name.

5. Product image query:
Include product image or pen terms with brand and exact model/SKU or collection name to locate clean product shots.

6. Fallback query:
When exact model/SKU codes are missing, use the original product description, identifiable brand, and pen/writing instrument type.

7. Exclusion and mismatch rules:
Exclude standalone ink refills, cartridges, or pen pouches unless specified; avoid different finishes/models, collector reviews, blogs, news, videos, and generic category pages.
""",
    "Packaged food and confectionery": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact product/flavor name, food/confectionery type (chocolate, candy, cookies, chips, bakery assortment, dried fruits, honey, cheese), and net weight or pack quantity (e.g., g, kg, pieces, box/bag count). Keep barcode separate from product/batch codes and never invent flavors or weights.

2. Exact-product query:
Combine exact brand, exact product/flavor name (quoted when helpful), and exact net weight or pack size.

3. Variant query:
Include flavor/variety (e.g., dark chocolate, milk chocolate, salted caramel), pack quantity/box size, or weight/volume only when present in the product description.

4. Official website query:
Search the official brand/producer website using official terms or a known official brand domain via `site:` with the exact product/flavor name and weight/pack size.

5. Product image query:
Include product image or packaging terms with brand, product/flavor name, and weight/pack size to find clean retail packaging images.

6. Fallback query:
When exact product or flavor names are incomplete, use the original product description, identifiable brand, and food/confectionery category terms.

7. Exclusion and mismatch rules:
Exclude different flavors/assortments, wrong pack weights or bundle sizes, recipes, nutrition/health blogs, news, videos, and generic category pages.
""",
    "Wine": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact winery/producer/brand name, exact wine name/cuvee/varietal (e.g., Cabernet Sauvignon, Chardonnay, Pinot Noir, Champagne/sparkling if stated), vintage year if present, and bottle volume (e.g., 750ml). Keep barcode separate from SKU/lot codes and never invent vintage years or bottle sizes.

2. Exact-product query:
Combine exact producer/brand, exact wine name or varietal (quoted when helpful), vintage (if stated), and bottle volume (e.g., 750ml).

3. Variant query:
Include vintage year, bottle size (e.g., 750ml, 1.5L), or gift box/edition only when present in the product description.

4. Official website query:
Search the official winery/producer website using official terms or a known official brand domain via `site:` with the wine name and vintage/volume.

5. Product image query:
Include wine bottle or product image terms with producer/brand, wine name, and vintage/size to find clean bottle/label images.

6. Fallback query:
When vintage or exact cuvee names are missing, use the original product description, identifiable producer/brand, varietal/wine type, and bottle size.

7. Exclusion and mismatch rules:
Exclude different vintage years, wrong bottle sizes, tasting notes/reviews/ratings articles, blogs, news, videos, and generic category pages.
""",
    "Air fresheners": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand name, exact scent/product name, air freshener format (car vent clip, hanging card, spray, reed diffuser, gel, refill), and volume/pack count. Treat barcode as distinct from SKU/model codes and never invent scents or pack counts.

2. Exact-product query:
Combine exact brand, exact scent/product name (quoted when helpful), format, and pack count or size.

3. Variant query:
Include scent/fragrance variant, pack quantity (e.g., single or multi-pack), or refill vs. starter unit details only when present in the product description.

4. Official website query:
Search the official brand/manufacturer website using official terms or a known official brand domain via `site:` with the scent/product name and format.

5. Product image query:
Include product image or packaging terms with brand, scent/product name, and format to find clean packaging images.

6. Fallback query:
When exact scent or model names are missing, use the original product description, identifiable brand, and air freshener/scent terms.

7. Exclusion and mismatch rules:
Exclude different scents/fragrances, refills when a starter/diffuser unit is described (or vice versa), wrong pack counts, reviews, blogs, news, videos, and generic category pages.
""",
    "Vehicle magnets": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize exact brand/publisher/souvenir line name, exact design/title/SKU code (preserving exact characters), and vehicle magnet/car magnet type. Keep barcode separate from SKU/item numbers and never invent designs, dimensions, or themes.

2. Exact-product query:
Combine exact brand/line name, exact design/SKU/title (quoted when helpful), and vehicle magnet or car magnet.

3. Variant query:
Include design/theme, size/dimensions, or pack count only when present in the product description.

4. Official website query:
Search the official brand/manufacturer website using official terms or a known official brand domain via `site:` with the design/SKU code or name.

5. Product image query:
Include product image or magnet terms with brand, design/SKU, and vehicle magnet to locate clear product images.

6. Fallback query:
When exact SKU or design codes are unavailable, use the original product description, identifiable brand/source, and vehicle magnet or car magnet terms.

7. Exclusion and mismatch rules:
Exclude different designs/souvenirs, stickers/decals unless described as magnets, refrigerator magnets unless vehicle/car magnet is intended, reviews, blogs, news, videos, and generic category pages.
""",
    "Other Product Categories": """
Generate 3 to 5 search queries suitable for both Google Search and Ecosia using normal search-engine syntax (no API syntax), ordered from most specific to broader.

1. Primary search strategy:
Prioritize whatever clear identifiers exist in the product description and barcode context: exact brand name, exact product name or model/SKU number (preserving exact characters), and identifiable product type. Treat barcode as distinct from model/SKU numbers and never invent missing attributes.

2. Exact-product query:
Combine the most specific available identifiers—exact brand, exact model/SKU number or distinctive product name (quoted when helpful), and product type.

3. Variant query:
Include only verified variant details present in the input (such as size, capacity, color, flavor, edition, or pack quantity) without guessing unsupported attributes.

4. Official website query:
Search for the product on the official brand or manufacturer website using official brand terms or a known official brand domain via `site:` along with the product name or model number.

5. Product image query:
Include product image or packaging terms with the brand, product name/model, and product type to find clean product images.

6. Fallback query:
When exact model numbers or product names cannot be identified, construct broader queries directly from the original product description, identifiable brand, product type, and barcode if helpful.

7. Exclusion and mismatch rules:
Avoid different model numbers, wrong variants/sizes/editions, unrelated accessories, reviews, news, blog articles, videos, and generic category pages.
""",
}