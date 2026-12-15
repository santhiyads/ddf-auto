"""Rule-based search for every DDF category: one block per prompt in
data/CATEGORY_SEARCH_QUERY_PROMPTS.py (same names). No LLM: everything is regex.
Read with ast.literal_eval - plain data, never run - so use only literals (strings, lists,
dicts, numbers, True/False).

Prompt section                 -> rule key
  1-3 Primary / Exact / Variant -> "attrs": regexes for the attributes the prompt names, found in
                                   the cleaned description; the first two go in the exact query,
                                   up to four in the variant query
  4   Official website          -> the trusted brand domain (config.TRUSTED_DOMAINS), else "official"
  5   Product image             -> "image": visual words ("bottle", "dial", "swatch", "box art")
  6   Fallback                  -> "type": product-type words, added when the description lacks them
  7   Exclusion and mismatch    -> "exclude": a search result whose title / link matches is pushed
                                   to the bottom, unless the description itself matches it
                                   "conflicts": [if the description matches A, a result matching B
                                   is pushed down] - e.g. an EDP product vs an EDT page
                                   "strict": "year" (wine vintage) / "capacity" (GB, TB): a result
                                   naming a different one is pushed down
Also:
  "abbrev"     shop shorthand of this category -> words, used in every query of the product
               ({"DEO": "deodorant", "RO": "roll-on"}; "" drops the word). Whole words only,
               never inside a code ('TB-200' stays).
  "name_words" words of the product line kept after the brand (default 4). The cut never ends on
               a connector ('eau de'), a bare number ('160W 3' -> '160W 3 PORTS') or an open phrase
               ('GRAND' -> 'GRAND CRU'), and reaches the type word if it follows within 3 words.
  "no_brand"   the first word is not a brand (books, game titles, wine): the name as written.
"_ALL" applies to every category (reviews, blogs, news, videos: section 7 of every prompt).
"""

CATEGORY_SEARCH_RULES = {
    "_ALL": {"exclude": [r"\breviews?\b", r"\bblogs?\b", r"\bnews\b", r"\bvideos?\b", r"youtube\.com", r"\bunboxing\b", r"\btutorials?\b", r"\bforums?\b", r"reddit\.com"]},

    # ---- 1. Fragrance products
    "Fragrance products": {
        "type": "perfume", "image": "bottle",
        "abbrev": {"EDP": "eau de parfum", "EDT": "eau de toilette", "EDC": "eau de cologne",
                   "EDPI": "eau de parfum intense", "COL": "cologne", "EXT": "extrait de parfum",
                   "PARF": "parfum", "INT": "intense", "SPR": "spray",
                   "TRVL": "travel", "SP": "spray"},     # 2026-12-15 perfume search review ('SP25' stays a season)
        "attrs": [r"\beau de (?:parfum|toilette|cologne)\b",
                  r"\bextrait(?: de parfum)?\b",
                  r"\bparfum\b",
                  r"\bcologne\b",
                  r"\belixir\b",
                  r"\bintense\b",
                  r"\babsolu\b",
                  r"\bbody mist\b",
                  r"\bhair mist\b",
                  r"\btravel spray\b",
                  r"\bgift set\b",
                  r"\btester\b",
                  r"\bcollector'?s? edition\b"],
        "exclude": [r"\bsamples?\b", r"\bvials?\b", r"\bdecants?\b", r"\bminiatures?\b", r"\btesters?\b", r"\bbody lotion\b", r"\bshower gel\b", r"\bdeodorant\b", r"\bgift set\b"],
        "conflicts": [[r"\beau de parfum\b|\bedp\b", r"\beau de toilette\b|\bedt\b"],
                      [r"\beau de toilette\b|\bedt\b", r"\beau de parfum\b|\bedp\b"],
                      [r"\bparfum\b", r"\beau de toilette\b|\bedt\b"]],
    },

    # ---- 2. Colour cosmetics
    "Colour cosmetics": {
        "type": "makeup", "image": "swatch",
        "abbrev": {"FNDT": "foundation", "LPSTCK": "lipstick"},
        "attrs": [r"\bshade\s+[\w.-]+",
                  r"\bno\.?\s*\d+\b",
                  r"(?<![\w.])\d{2,3}[a-z]?(?![\w.%])",
                  r"\b(?:matte|satin|gloss(?:y)?|shimmer|metallic|sheer|velvet|cream|waterproof|long[- ]?wear)\b",
                  r"\brefill\b",
                  r"\bmini\b"],
        "exclude": [r"\brefills?\b", r"\bbrush(?:es)?\b", r"\bsponges?\b", r"\btutorials?\b", r"\bdupes?\b"],
    },

    # ---- 3. Skincare, body and hair products
    "Skincare, body and hair products": {
        "type": "", "image": "packaging",
        "abbrev": {"LTN": "lotion", "CRM": "cream", "CRME": "creme", "DEO": "deodorant", "RO": "roll-on",
                   "SPY": "spray", "DFND": "defend", "CNTRL": "control", "NATRL": "natural",
                   "NOUR": "nourishing", "MOIST": "moisture", "VIT": "vitamin"},
        "attrs": [r"\b(?:serum|cream|lotion|cleanser|toner|mask|oil|balm|gel|wash|scrub|shampoo|conditioner|mist|spray|essence|ampoule|soap|deodorant|kit|set)\b",
                  r"\bspf\s*\d+\+?",
                  r"\bmini\b",
                  r"\b(?:oily|dry|sensitive|combination|normal) (?:skin|hair)\b"],
        "exclude": [r"\btravel size\b", r"\bminis?\b", r"\bsamples?\b", r"\bkit\b", r"\bset\b"],
    },

    # ---- 4. Personal-care electrical devices
    "Personal-care electrical devices": {
        "type": "", "image": "product image",
        "attrs": [r"\b\d{3,4}\s*series\b",
                  r"\bseries\s*\d+\b",
                  r"\b\d+\s*in\s*1\b",
                  r"\bcordless\b",
                  r"\bwet\s*(?:&|and)?\s*dry\b",
                  r"\bipl\b",
                  r"\b(?:travel|pro|prestige|origin)\b"],
        "exclude": [r"\breplacement heads?\b", r"\bcombs?\b", r"\bguards?\b", r"\bcharging cable\b", r"\bpower adapter\b", r"\btravel pouch\b", r"\bvs\.?\s", r"\bcompar(?:e|ison)\b"],
    },

    # ---- 5. Shaving products and accessories
    "Shaving products and accessories": {
        "type": "shaving", "image": "packaging",
        "attrs": [r"\b\d+\s*(?:blades?|cartridges?|refills?)\b",
                  r"\b(?:gel|foam|cream|balm)\b",
                  r"\b(?:sensitive|turbo|power|pro)\b"],
        "exclude": [r"\bcassettes?\b", r"\bshaver heads?\b", r"\bgel\b", r"\bfoam\b", r"\bbalm\b"],
    },

    # ---- 6. Oral-care devices
    "Oral-care devices": {
        "type": "toothbrush", "image": "product image",
        "abbrev": {"T BRUSH": "toothbrush", "T/BRUSH": "toothbrush", "TB": "toothbrush", "SFT": "soft",
                   "MED": "medium", "HRD": "hard", "WHTE": "white", "PK": "pack"},
        "attrs": [r"\b(?:soft|medium|hard|extra soft)\b",
                  r"\bsonic\b",
                  r"\bseries\s*\d+\b",
                  r"\b\d{4}\b",
                  r"\btwin pa?c?k\b",
                  r"\brefills?\b"],
        "exclude": [r"\bbrush heads?\b", r"\breplacement heads?\b", r"\bnozzles?\b", r"\btravel case\b"],
    },

    # ---- 7. Jewellery
    "Jewellery": {
        "type": "jewellery", "image": "product image",
        "abbrev": {"SLV": "silver", "PLTD": "plated", "GLD": "gold", "RG": "rose gold", "ENM": "enamel",
                   "ENML": "enamel", "ZIR": "zirconia", "CZ": "cubic zirconia"},
        "attrs": [r"\bsterling (?:silver|slv)\b",
                  r"\b(?:9|10|14|18|22)\s*k\b",
                  r"\b(?:rose|yellow|white)?\s*gold[- ]?pl(?:a)?t(?:e)?d\b",
                  r"\b(?:charm|bracelet|bangle|necklace|pendant|earrings?|ring|anklet|chain|set)\b",
                  r"\b\d{2}\s*cm\b"],
        "exclude": [r"\bjewel(?:le)?ry box\b", r"\bpolishing cloth\b"],
        "conflicts": [[r"\bearrings?\b", r"\bnecklace\b|\bbracelet\b"],
                      [r"\bnecklace\b", r"\bearrings?\b|\bbracelet\b"],
                      [r"\bbracelet\b", r"\bearrings?\b|\bnecklace\b"],
                      [r"\bcharm\b", r"\bearrings?\b|\bnecklace\b"]],
    },

    # ---- 8. Traditional watches
    "Traditional watches": {
        "type": "watch", "image": "dial",
        "attrs": [r"\b\d{2}(?:\.\d)?\s*mm\b",
                  r"\b[a-z]+ dial\b",
                  r"\b(?:stainless steel|leather strap|leather|bracelet|mesh|rubber|ceramic|titanium|gold)\b",
                  r"\b(?:chronograph|automatic|quartz|gmt|eco-?drive|solar|skeleton|diver)\b",
                  r"\b(?:men|ladies|women|unisex)\b"],
        "exclude": [r"\bsmart\s*watch\b", r"\bfitness tracker\b", r"\bwatch straps?\b", r"\bwatch bands?\b", r"\bwatch box\b", r"\bwinders?\b", r"\breplica\b"],
    },

    # ---- 9. Smart wearables and activity trackers
    "Smart wearables and activity trackers": {
        "type": "smartwatch", "image": "product image",
        "attrs": [r"\b\d{2}\s*mm\b",
                  r"\bseries\s*\d+\b",
                  r"\bgps\b",
                  r"\bcellular\b",
                  r"\bultra\s*\d*\b",
                  r"\b(?:aluminium|aluminum|titanium|stainless steel)\b",
                  r"\b[a-z]+ (?:sport )?(?:band|loop)\b",
                  r"\b[sml]/[ml]\b"],
        "exclude": [r"\breplacement bands?\b", r"\bscreen protector\b", r"\bchargers?\b", r"\bcharging cable\b", r"\bvs\.?\s", r"\bcompar(?:e|ison)\b"],
    },

    # ---- 10. Watch straps and bands
    "Watch straps and bands": {
        "type": "watch strap", "image": "product image",
        "attrs": [r"\b\d{2}\s*mm\b",
                  r"\b(?:leather|silicone|rubber|metal|nylon|mesh|milanese|sport band|sport loop)\b",
                  r"\b[sml]/[ml]\b"],
        "exclude": [r"\bwatch\b(?!\s*(?:strap|band))"],
    },

    # ---- 11. Laptops
    "Laptops": {
        "type": "laptop", "image": "product image",
        "attrs": [r'\d{2}(?:\.\d)?\"',
                  r"\bm\d(?: pro| max)?\b",
                  r"\b\d+\s*gb\b",
                  r"\b\d+\s*tb\b",
                  r"\b(?:core )?i[3579]\b",
                  r"\bryzen \d\b",
                  r"\bultra \d\b",
                  r"\barabic\b"],
        "exclude": [r"\bsleeves?\b", r"\blaptop bag\b", r"\bdocks?\b", r"\bchargers?\b", r"\bmouse\b", r"\bskins?\b", r"\bbenchmarks?\b", r"\brefurbished\b"],
        "strict": ['capacity'],
    },

    # ---- 12. Mobile phones and tablets
    "Mobile phones and tablets": {
        "type": "", "image": "product image",
        "attrs": [r"\b\d+/\d+\s*gb\b",
                  r"\b\d+\s*(?:gb|tb)\b",
                  r"\b5g\b",
                  r"\bwi-?fi\b",
                  r"\bcellular\b",
                  r"\b(?:pro max|pro|plus|ultra|fe|mini|lite)\b"],
        "exclude": [r"\bcases?\b", r"\bcovers?\b", r"\bscreen protector\b", r"\bchargers?\b", r"\bcables?\b", r"\bstylus\b", r"\brumou?rs?\b", r"\brefurbished\b", r"\brenewed\b"],
        "strict": ['capacity'],
    },

    # ---- 13. Audio and wireless devices
    "Audio and wireless devices": {
        "type": "", "image": "product image", "name_words": 5,
        "abbrev": {"WC": "wireless charging case", "BT": "bluetooth", "TWS": "true wireless",
                   "ANC": "noise cancelling"},
        "attrs": [r"\b(?:wireless|bluetooth|noise cancell?ing|anc|true wireless|earbuds|headphones|over-ear|in-ear|speaker|soundbar)\b",
                  r"\b(?:pro|max|mini|gen\s*\d)\b"],
        "exclude": [r"\bear ?tips?\b", r"\bear cushions?\b", r"\bcharging case\b", r"\baudio cable\b"],
    },

    # ---- 14. Digital and surveillance cameras
    "Digital and surveillance cameras": {
        "type": "camera", "image": "product image",
        "attrs": [r"\b\d+\s*mp\b",
                  r"\b(?:kit|combo|body only|creator combo|bundle)\b",
                  r"\bmini\s*\d+\b",
                  r"\b\d+k\b",
                  r"\bwi-?fi\b"],
        "exclude": [r"\bcamera bag\b", r"\btripods?\b", r"\bmemory card\b", r"\bbattery\b", r"\bchargers?\b", r"\bmounting bracket\b"],
    },

    # ---- 15. Camera accessories and support
    "Camera accessories and support": {
        "type": "camera accessory", "image": "product image",
        "attrs": [r"\b(?:tripod|monopod|gimbal|bag|case|strap|mount|kit|selfie stick)\b",
                  r"\b\d+\s*cm\b"],
        "exclude": [r"\bcamera body\b"],
    },

    # ---- 16. Camera batteries and chargers
    "Camera batteries and chargers": {
        "type": "camera battery", "image": "product image",
        "attrs": [r"\b\d+\s*mah\b",
                  r"\b(?:np|en|lp|li|dmw|bp)-?[a-z0-9]+\b",
                  r"\b(?:charger|battery|dual)\b"],
        "exclude": [r"\bmemory card\b", r"\bcamera body\b"],
    },

    # ---- 17. Camera film
    "Camera film": {
        "type": "camera film", "image": "box",
        "attrs": [r"\biso\s*\d+\b",
                  r"\b\d+\s*(?:exp|exposures|sheets|shots|pack|pk)\b",
                  r"\binstax\s*(?:mini|wide|square)\b",
                  r"\b(?:colou?r|monochrome|b&w)\b",
                  r"\b35\s*mm\b"],
        "exclude": [r"\bdeveloping\b", r"\bscanning\b"],
        "conflicts": [[r"\b35\s*mm\b", r"\b120 film\b|\binstant film\b"]],
    },

    # ---- 18. Digital storage
    "Digital storage": {
        "type": "", "image": "packaging",
        "attrs": [r"\b\d+\s*(?:gb|tb)\b",
                  r"\bmicro ?sd(?:xc|hc)?\b",
                  r"\bsd(?:xc|hc)\b",
                  r"\b(?:portable )?ssd\b",
                  r"\busb[- ]?(?:c|3\.\d)?\b",
                  r"\b\d+\s*mb/s\b"],
        "exclude": [r"\benclosures?\b", r"\bbenchmarks?\b"],
        "conflicts": [[r"\bmicro ?sd", r"(?<!micro)(?<!micro )\bsd(?:xc|hc)? card\b"]],
        "strict": ['capacity'],
    },

    # ---- 19. Computer input peripherals
    "Computer input peripherals": {
        "type": "keyboard", "image": "product image",
        "attrs": [r"\b(?:wireless|bluetooth|mechanical|magic|touch id|numeric)\b",
                  r"\b(?:arabic|english|us|uk)\b"],
        "exclude": [r"\bkeycaps?\b", r"\bwrist rests?\b", r"\bmouse\b", r"\btyping test\b"],
    },

    # ---- 20. Mobile phone protection, stands and stylus
    "Mobile phone protection, stands and stylus": {
        "type": "case", "image": "product image", "name_words": 5,
        "attrs": [r"\biphone\s*\d+(?:\s*(?:pro max|pro|plus|air))?\b",
                  r"\bgalaxy\s*[a-z]?\d+\w*\b",
                  r"\b(?:fold|flip)\s*\d\b",
                  r"\bmagsafe\b",
                  r"\b(?:clear|transparent)\b",
                  r"\b(?:screen protector|case|cover|stand|stylus|lens protector)\b"],
        "exclude": [r"\bchargers?\b"],
    },

    # ---- 21. Power adapters and chargers
    "Power adapters and chargers": {
        "type": "charger adapter", "image": "product image", "name_words": 6,
        "attrs": [r"\b\d+\s*w\b",
                  r"\busb[- ]?c\b",
                  r"\b\d+-port\b",
                  r"\btravel adapter\b",
                  r"\b(?:uk|eu|us|uae|world)\b",
                  r"\b\d+\s*mah\b"],
        "exclude": [r"\bpower banks?\b", r"\brecall\b"],
    },

    # ---- 22. GPS navigation devices
    "GPS navigation devices": {
        "type": "gps navigator", "image": "product image",
        "attrs": [r'\d(?:\.\d)?\"',
                  r"\b(?:drive\w*|camper|truck|moto)\b"],
        "exclude": [r"\bmounts?\b", r"\bbrackets?\b", r"\bsuction cups?\b", r"\bcar chargers?\b", r"\bmap updates?\b"],
    },

    # ---- 23. Multimedia projectors
    "Multimedia projectors": {
        "type": "projector", "image": "product image",
        "attrs": [r"\b\d{3,4}p\b",
                  r"\b4k\b",
                  r"\b\d+\s*(?:ansi )?lumens\b",
                  r"\b(?:portable|mini|laser)\b"],
        "exclude": [r"\blamps?\b", r"\bbulbs?\b", r"\bprojection screens?\b", r"\bceiling mounts?\b"],
    },

    # ---- 24. Video game consoles
    "Video game consoles": {
        "type": "console", "image": "product image",
        "attrs": [r"\b(?:pro|slim|oled|lite|digital edition|disc edition)\b",
                  r"\b\d+\s*(?:gb|tb)\b",
                  r"\b(?:bundle|edition)\b"],
        "exclude": [r"\bcontrollers?\b", r"\bskins?\b"],
    },

    # ---- 25. Video game software
    "Video game software": {
        "type": "game", "image": "box art",
        "no_brand": True, "name_words": 8,
        "attrs": [r"\b(?:deluxe|gold|ultimate|standard|collector'?s?|launch|definitive|complete|premium)(?: edition)?\b",
                  r"\b(?:ps5|ps4|nintendo switch(?: 2)?|xbox(?: series x| one)?)\b"],
        "exclude": [r"\bseason pass\b", r"\bdlc\b", r"\bmerch(?:andise)?\b", r"\bwalkthrough\b", r"\bguide\b", r"\bcheats?\b", r"\btrophies\b"],
    },

    # ---- 26. Portable game console accessories
    "Portable game console accessories": {
        "type": "console accessory", "image": "product image",
        "attrs": [r"\b(?:nintendo )?switch(?: 2| oled| lite)?\b",
                  r"\bsteam deck\b",
                  r"\bplaystation portal\b",
                  r"\b(?:case|controller|dock|charger|screen protector|grip)\b"],
        "exclude": [r"\bconsole bundle\b"],
    },

    # ---- 27. Toys, board games and puzzles
    "Toys, board games and puzzles": {
        "type": "toy", "image": "box",
        "attrs": [r"\b\d+\s*(?:pcs|pieces)\b",
                  r"\bages?\s*\d+\+?\b",
                  r"\b\d+\+\b"],
        "exclude": [r"\bexpansion\b", r"\bparenting\b"],
    },

    # ---- 28. Bags and luggage
    "Bags and luggage": {
        "type": "bag", "image": "product image",
        "attrs": [r"\b\d{2}\s*cm\b",
                  r"\b(?:cabin|carry-on|spinner|large|medium|small|mini|tote|backpack)\b",
                  r"\b(?:leather|nylon|canvas)\b"],
        "exclude": [r"\bluggage tags?\b"],
        "conflicts": [[r"\bbackpack\b", r"\bduffel\b|\bhandbag\b|\bsuitcase\b"],
                      [r"\bsuitcase\b|\btrolley\b", r"\bbackpack\b|\bhandbag\b"]],
    },

    # ---- 29. Fashion and personal accessories
    "Fashion and personal accessories": {
        "type": "", "image": "product image",
        "attrs": [r"\b(?:leather|silk|cashmere|wool)\b",
                  r"\b(?:card holder|card case|wallet|key ?ring|key ?chain|scarf|shawl|money clip)\b"],
        "exclude": [],
        "conflicts": [[r"\bwallet\b", r"\bcard (?:case|holder)\b|\bkey ?(?:chain|ring)\b"],
                      [r"\bcard (?:case|holder)\b", r"\bwallet\b|\bkey ?(?:chain|ring)\b"]],
    },

    # ---- 30. Sunglasses
    "Sunglasses": {
        "type": "sunglasses", "image": "product image",
        "attrs": [r"\b\d{2}\s*mm\b",
                  r"\bpolari[sz]ed\b",
                  r"\b(?:aviator|wayfarer|round|square|cat eye|pilot)\b",
                  r"\b[a-z]+ lens\b"],
        "exclude": [r"\bprescription\b", r"\boptical frames?\b", r"\beyeglasses\b", r"\bsunglasses case\b", r"\bcleaning cloth\b", r"\bcords?\b"],
    },

    # ---- 31. Swimming goggles and masks
    "Swimming goggles and masks": {
        "type": "swim goggles", "image": "product image",
        "attrs": [r"\banti-?fog\b",
                  r"\b(?:junior|kids|adult)\b",
                  r"\bmirror(?:ed)?\b",
                  r"\b(?:goggles?|mask)\b"],
        "exclude": [r"\bswim caps?\b", r"\bear ?plugs?\b", r"\bnose clips?\b", r"\bkickboards?\b"],
    },

    # ---- 32. Books and publications
    "Books and publications": {
        "type": "book", "image": "cover",
        "no_brand": True, "name_words": 10,
        "attrs": [r"\b(?:hardcover|hardback|paperback|edition)\b"],
        "exclude": [r"\bsummary\b", r"\bstudy guide\b", r"\baudiobook\b", r"\binterview\b", r"\bliterary criticism\b"],
        "conflicts": [[r"\bhardcover\b|\bhardback\b", r"\bpaperback\b"],
                      [r"\bpaperback\b", r"\bhardcover\b|\bhardback\b"]],
    },

    # ---- 33. Writing instruments
    "Writing instruments": {
        "type": "pen", "image": "product image",
        "abbrev": {"BLK": "black"},
        "attrs": [r"\b(?:fountain pen|rollerball|ballpoint|fineliner|mechanical pencil)\b",
                  r"\b(?:ef|f|m|b)\s*nib\b",
                  r"\bspecial edition\b",
                  r"\blimited edition\b",
                  r"\brefills?\b"],
        "exclude": [r"\brefills?\b", r"\bcartridges?\b", r"\bpen pouch\b", r"\bink bottle\b"],
    },

    # ---- 34. Packaged food and confectionery
    "Packaged food and confectionery": {
        "type": "", "image": "packaging",
        "abbrev": {"ASSTD": "assorted", "FLVRS": "flavours", "CHOC": "chocolate", "CHOCO": "chocolate",
                   "PIST": "pistachio"},
        "attrs": [r"\b(?:dark|milk|white|hazelnut|pistachio|caramel|almond|mint|orange|strawberry|sea salt|original|assorted|kunafa|dates?)\b",
                  r"\b\d+\s*(?:pcs|pieces)\b",
                  r"\b(?:bar|box|tin|bag|pouch)\b"],
        "exclude": [r"\brecipes?\b", r"\bnutrition\b", r"\bcalories\b"],
    },

    # ---- 35. Wine
    "Wine": {
        "type": "wine", "image": "bottle", "no_brand": True, "name_words": 6,
        "abbrev": {"ST": "Saint", "GCC": "grand cru classe", "GC": "grand cru", "VDN": "vin doux naturel",
                   "EP": ""},
        "attrs": [r"\b(?:19|20)\d{2}\b",
                  r"\b(?:cabernet(?: sauvignon)?|merlot|pinot (?:noir|grigio)|chardonnay|sauvignon blanc|syrah|shiraz|riesling|malbec|tempranillo|brut|ros[eé]|champagne|prosecco)\b",
                  r"\bmagnum\b"],
        "exclude": [r"\btasting notes?\b", r"\bratings?\b", r"vivino\.com", r"wine-searcher\.com"],
        "strict": ['year'],
    },

    # ---- 36. Air fresheners
    "Air fresheners": {
        "type": "air freshener", "image": "packaging",
        "attrs": [r"\b(?:refill|diffuser|candle|capsule|spray|insert|car)\b"],
        "exclude": [r"\brefills?\b"],
    },

    # ---- 37. Vehicle magnets
    "Vehicle magnets": {
        "type": "car magnet", "image": "product image",
        "attrs": [r"\bmagnet\b",
                  r"\b(?:dubai|uae|abu dhabi)\b"],
        "exclude": [r"\bstickers?\b", r"\bdecals?\b", r"\bfridge magnets?\b", r"\brefrigerator magnets?\b"],
    },

    # ---- 38. Other Product Categories
    "Other Product Categories": {
        "type": "", "image": "product image",
        "attrs": [],
        "exclude": [],
    },
}
