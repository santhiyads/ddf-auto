"""Central configuration. Edit values here; nothing else needs touching."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "input" / "ddf_input.xlsx"   # columns INPUT DATE, ITEM, BARCODE, ITEM_DESC, Template (optional)
# Everything a run produces goes into ONE folder: output\images, output\templates, output\logs
# and the reports. The cache (saved searches / pages, resume state) stays in cache\.
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_FILE = OUTPUT_DIR / "product_image_results.xlsx"
IMAGES_DIR = OUTPUT_DIR / "images"
REVIEW_IMAGES_DIR = IMAGES_DIR / "review"      # REVIEW_REQUIRED images go here
CACHE_DIR = BASE_DIR / "cache"
PAGE_CACHE_DIR = CACHE_DIR / "product_pages"
IMAGE_CACHE_DIR = CACHE_DIR / "images"
LOG_DIR = OUTPUT_DIR / "logs"
DB_PATH = CACHE_DIR / "cache.sqlite"
TIMING_CSV = LOG_DIR / "timing.csv"

# ---- Chrome / Selenium (visible Chrome, persistent profile = reusable session)
CHROME_PROFILE_DIR = CACHE_DIR / "chrome_profile"   # close other Chrome windows using it
CHROMEDRIVER_PATH =  r"D:\chromedriver-win64\chromedriver.exe"    # None = Selenium Manager picks a driver matching installed Chrome
CHROME_BINARY_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
# Another PC: paths that don't exist there fall back to automatic detection
if not Path(CHROMEDRIVER_PATH or "").is_file():
    CHROMEDRIVER_PATH = None
if not Path(CHROME_BINARY_PATH or "").is_file():
    CHROME_BINARY_PATH = next((p for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                                            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                                            str(Path.home() / r"AppData\Local\Google\Chrome\Application\chrome.exe"))
                               if Path(p).is_file()), None)
USE_UNDETECTED_CHROME = True    # start Chrome via undetected-chromedriver; False = plain Selenium
CHROME_VERSION_MAIN = None      # e.g. 158; None = detected from CHROME_BINARY_PATH
UC_DRIVER_PATH = CACHE_DIR / "uc_chromedriver.exe"  # patched copy; CHROMEDRIVER_PATH stays untouched
PAGE_LOAD_TIMEOUT = 30
RESULTS_WAIT_SECONDS = 20
SEARCH_RETRIES = 2              # extra attempts after the first
SEARCH_RETRIES_BY_ENGINE = {"google": 1}   # Google failures were ~8 min each with 3 attempts
ENGINE_FAIL_LIMIT = 3           # this many failed searches in a row -> the engine rests (cooldown)
SEARCH_DELAY = (1.0, 2.0)       # random pause (s) before each live search
LONG_BREAK_EVERY = 15           # after every N live searches ...
LONG_BREAK_SECONDS = (10, 30) # ... take a longer random break

# ---- Robot checks: we never solve/click them. The engine rests and the run continues.
UNATTENDED = True               # True: wait for a resting engine instead of stopping the run
COOLDOWN_MINUTES = (15, 120)    # after a robot check: rest 15 min, doubling per repeated check, max 2 h
RETRY_PASSES = 2
RUN_LOCK_FILE = CACHE_DIR / "run.lock"   # PID of the active run: only one run at a time
REDO_PASS_FILE = CACHE_DIR / "redo_unverified_pass.json"   # start time of the one-time
                                # --redo-unverified pass, so an interrupted pass resumes
TYPE_CHUNK_DELAY = (0.03, 0.09) # pause between typed chunks
CONSENT_BUTTON_TEXTS = ["reject all", "accept all", "i agree", "accept"]

# ---- Ecosia (direct search-URL technique; raw SERP HTML is cached for offline re-parsing)
ECOSIA_SEARCH_URL = "https://www.ecosia.org/search?q="
ECOSIA_WAIT_SECONDS = 40        # wait for the results page to render
ECOSIA_CHALLENGE_GRACE_SECONDS = 20  # a "Just a moment..." page may clear by itself; wait, never click
ECOSIA_READY_SELECTORS = ["#search-filters", "main article", "[data-test-id='result-title']"]
ECOSIA_HTML_DIR = CACHE_DIR / "ecosia_html"
ECOSIA_HUMAN_TYPING = True      # type into Ecosia's search box like Google (chunked + Enter);
                                # False = open ECOSIA_SEARCH_URL+query directly (old way, also the fallback)
ECOSIA_CLEAR_COOKIES = True     # delete ecosia.org cookies before every search (as the DNB script does)
RUN_LOG_DIR = LOG_DIR / "runs"  # one complete log per run: logs/runs/run_YYYYMMDD_HHMMSS.log

# ---- Search sufficiency
MIN_RELEVANT_RESULTS = 3
RELEVANCE_THRESHOLD = 0.35
MIN_RESULT_EVIDENCE = 0.15      # a link counts toward "good enough, stop searching" only with this much
                                # product evidence (barcode/code/words), not just a trusted domain
STRONG_RESULT_SCORE = 0.8       # result matching barcode/model strongly ...
STRONG_HITS_ENOUGH = 2          # ... this many of them = stop searching for this product
MAX_QUERIES_PER_PRODUCT = 4     # barcode, brand+model, then site:<trusted domain> queries
BARCODE_QUERY = "first"         # barcode search first; description searches only if it finds too little
NO_AI_ON_LISTING_PAGES = True   # search/category pages: only the free name/text checks, no LLM/vision
REGEX_IMAGES_ENABLED = True     # also find image URLs written inside scripts/JSON (JS galleries)
PAGE_READER_ENABLED = True      # Ollama text model reads a page summary + numbered image list once
PAGE_READER_MAX_PER_PRODUCT = 2 # (only pages without barcode/model code; never listing pages)
PAGE_READER_MIN_CONF = 70       # reader answers below this confidence are ignored
PAGE_READER_TIMEOUT = 120       # seconds (60 was tried: the pilot's useful reads took 72 s); its 'yes' gives at most LIKELY_MATCH (VERIFIED needs the code)
FOOD_NAME_ONLY_QUERY = True     # food listed as a carton (100X145GMS): last query without the size;
                                # other-size results stay REVIEW_REQUIRED (size_guard)
                                # ("first" | "last" | "never"); barcode always used to confirm pages
GOOD_ENOUGH_STATUSES = ("VERIFIED",)  # Ecosia answer with one of these -> Google is not used
ECOSIA_MAX_QUERIES = 6          # Ecosia step by step: barcode -> open pages -> check images; only when
                                # that is not good enough the next query (at most this many), then Google
ECOSIA_PAGES_PER_QUERY = 3      # pages opened per Ecosia query (so the barcode query can't use them all)
ECOSIA_MAX_PAGES = 12           # pages opened by all Ecosia queries together (cached plain HTTP: cheap)
GOOGLE_MAX_QUERIES = 2          # queries Google gets when Ecosia's answer is not good enough
GOOGLE_DIRECT_URL = True        # open google.com/search?q=... directly (typing into Google's new
GOOGLE_SEARCH_URL = "https://www.google.com/search?hl=en&q="   # home page often did not submit)
REVIEW_RESCUE = True            # product only REVIEW / LIKELY / not found after Ecosia + Google:
RESCUE_SITE_QUERIES = 1         # second chance may add this many '<name> site:<trusted shop>' searches
RESCUE_MAX_SEARCHES = 3         # run up to this many of the searches that were skipped, open only
                                # new pages, keep a new image only if it ranks better

# ---- Variant words: siblings of one product family differ only by these words. A word of a group
# that is in the description is REQUIRED on the page; another word of the same group = wrong variant.
VARIANT_GROUPS = [
    ["DARK", "MILK", "WHITE", "RUBY"],                                   # chocolate
    ["BLACK", "WHITE", "BLUE", "RED", "GREEN", "GREY", "GRAY", "PINK", "BROWN", "GOLD",
     "SILVER", "ROSE", "YELLOW", "NAVY", "BEIGE", "PURPLE", "ORANGE"],   # colours (dial, strap...)
    ["MEN", "WOMEN"],                                                    # gender
]
# Ingredient phrases that contain a variant word but are not the variant ('camel milk' chocolate
# can be the DARK edition). Removed before variant words are looked for.
NON_VARIANT_PHRASES = ["CAMEL MILK", "COCONUT MILK", "ALMOND MILK", "OAT MILK", "WHITE BOX"]
# Extra colour names (electronics/apparel) treated like the colour group above
EXTRA_COLOURS = ["STARLIGHT", "MIDNIGHT", "GRAPHITE", "OLIVE", "JADE", "MATCHA", "RASPBERRY",
                 "CHARCOAL", "TAUPE", "CREAM", "VANILLA", "PLUM", "COPPER", "TEAL", "LAVENDER",
                 "BURGUNDY", "OBSIDIAN", "GLACIER", "CORAL", "MINT", "SAND", "IVORY"]

# ---- Product categories (src/categories.py). Each category has its own abbreviations, model-code
# rules, variant attributes (what must match: colour, shade, platform, edition, pack) and queries.
# Brand -> category; brands not listed are found by keywords (CATEGORY_KEYWORDS), else "other".
BRAND_CATEGORY = {
    "LACOSTE": "apparel",
    "MAC": "cosmetics", "E LAUDER": "cosmetics", "ESTEE LAUDER": "cosmetics", "CLINIQUE": "cosmetics",
    "CHOPARD": "jewellery",
    **{b: "watch" for b in ["CASIO", "GUESS", "ALBA", "ORIENT", "MOVADO", "WESTAR", "VERSACE", "TISSOT",
                            "CONTINENTAL", "SWATCH", "MIDO", "KENNETH COLE", "OMEGA", "AIGNER",
                            "FLIK FLAK", "BAUME & MERCIER", "SEIKO", "RADO", "CERRUTI", "ICE WATCH",
                            "LONGINES", "TAG HEUER", "CITIZEN", "HUGO BOSS"]},
    **{b: "electronics" for b in ["APPLE", "SAMSUNG", "BOSE", "SKULLCANDY", "XIAOMI", "PANASONIC",
                                  "BEATS", "KINDLE", "LOGITECH", "DYSON", "NINTENDO", "LENOVO", "NOKIA",
                                  "THERABODY", "HTC", "MICROSOFT", "GOOGLE"]},
    **{b: "accessory" for b in ["PANZERGLASS", "PROMATE", "INVISIBLE", "MR LIGHT"]},
    "DURACELL": "battery",
    "ACCU-CHEK": "health", "ACCUCHECK": "health",
    "PATCHI": "food", "SAMHA": "food",
    "MONT BLANC": "pen", "MONTBLANC": "pen",
}
# (category, regex on the upper-case description), first match wins; checked BEFORE the brand
# when the regex is decisive (a game title starts with any word, e.g. "CALL OF DUTY ... PS5 GAME")
CATEGORY_KEYWORDS = [
    ("game", r"\bGAME\b|\b(PS4|PS5|NSW2|XBSX|XB1)\b.*\bGAME"),
    ("battery", r"\bBATTER(Y|IES)\b"),
    ("food", r"\b(CHOC|CHOCO|CHOCOLATE|KUNAFA|BON BON|BISCUIT|DATES)\b"),
    ("cosmetics", r"\b(LIPSTICK|FOUNDATION|CONCEALER|MASCARA|EDP|EDT|EAU DE PARFUM|SERUM|BLUSH|LIP OIL)\b"),
]
# Category of POLICE depends on the range code: 'BP' = bags/belts/pens (leather goods)
BRAND_RANGE_CATEGORY = {("POLICE", "BP"): "accessory", ("POLICE", "MQ"): "watch",
                        ("POLICE", "MA"): "watch", ("POLICE", "LQ"): "watch"}
# How to write the brand in a search query (the description's shorthand finds little)
BRAND_SEARCH_NAMES = {"E LAUDER": "Estee Lauder", "MONT BLANC": "Montblanc", "MONTBLANC": "Montblanc",
                      "ACCUCHECK": "Accu-Chek", "FC": "EA Sports FC", "MR LIGHT": "Mr Light",
                      "INVISIBLE": "InvisibleShield",
                      # shop abbreviations of brands (input file, 2026-11-30)
                      "B BROWN": "Bobbi Brown", "E ARDEN": "Elizabeth Arden", "T MUGLER": "Mugler",
                      "P RABANNE": "Rabanne", "N RODRIGUEZ": "Narciso Rodriguez", "H BOSS": "Hugo Boss",
                      "NIV": "Nivea", "LAMER": "La Mer", "L OREAL": "L'Oreal", "VS": "Victoria's Secret",
                      "MUFE": "Make Up For Ever", "MAKEUP FOREVER": "Make Up For Ever",
                      "D&G": "Dolce & Gabbana", "JPG": "Jean Paul Gaultier", "CK": "Calvin Klein",
                      "GLOW & LOVELY": "Glow & Lovely", "COOL & COOL": "Cool & Cool",
                      "DAVID BECHAM": "David Beckham"}     # typo in the input
# Shop notations rewritten before a description is read (codes, sizes, search text):
# (regex, replacement). 'EP2016' = en primeur 2016 -> the vintage 2016, not a model code.
DESC_REWRITES = [(r"\bEP((?:19|20)\d{2})\b", r"\1")]
# Brands of more than one word: the first word alone would be ambiguous ('PRETTY', 'MY', 'LA').
# tools\brand_candidates.py lists candidates from a new input file.
MULTIWORD_BRANDS = ["E LAUDER", "ESTEE LAUDER", "MONT BLANC", "KENNETH COLE", "FLIK FLAK",
                    "MR LIGHT", "BAUME & MERCIER", "ICE WATCH", "TOMMY HILFIGER",
                    "MICHAEL KORS", "CALVIN KLEIN", "HUGO BOSS", "ARMANI EXCHANGE",
                    "B BROWN", "E ARDEN", "T MUGLER", "P RABANNE", "N RODRIGUEZ", "H BOSS", "L OREAL",
                    "LA MER", "MERLIN CRAFT", "ELIE SAAB", "PRETTY MISS", "EMIRATES PRIDE", "SOL DE JANEIRO",
                    "FREDERIQUE CONSTANT", "AMAZING CREATION", "JUST CAVALLI", "COLOUR ME", "BOBBI BROWN",
                    "DAVID BECKHAM", "DAVID BECHAM", "DR PAWPAW", "KARL LAGERFELD", "MAKEUP FOREVER", "TOXIC WASTE",
                    "GRAND SEIKO", "BANANA BOAT", "JIMMY CHOO", "MARC JACOBS", "PACO RABANNE",
                    "ROBERTO CAVALLI", "JELLY BELLY", "MOUTON CADET", "CLOS FOURTET", "MAISON MARGIELA",
                    "MY ARCADE", "LE LABO", "GLOW & LOVELY", "GLOW&LOVELY", "COOL & COOL", "COOL&COOL", "CREME 21",
                    "KINGDOM DATES"]
BRAND_SEARCH_NAMES_BY_CATEGORY = {("MAC", "cosmetics"): "MAC Cosmetics"}
# Category shorthand -> words a page uses ("" = drop). The global ABBREV in query_builder (watch
# shorthand: M=men, GD=gold, ...) is used only for watch / jewellery / apparel.
CATEGORY_ABBREV = {
    "cosmetics": {"DW": "double wear", "FU": "futurist", "FUT": "futurist", "ESSNTL": "essential",
                  "RN": "re-nutriv", "UD": "ultimate diamond", "LTN": "lotion", "SER": "serum",
                  "PWR": "power", "CLLCTN": "collection", "MOIST": "moisture", "EXF": "exfoliating",
                  "BRT": "bright", "SOL": "solar", "MU": "makeup", "BRIL": "brilliance", "AQUA": "aqua",
                  "VIT": "vitamin", "CH": "chubby", "BAL": "balm", "S25": "", "PREFILL": "",
                  "EDP": "eau de parfum", "EDT": "eau de toilette", "NEUT": "neutral", "ES": "eyeshadow",
                  "TINT": "tint", "MAC": "", "USLIGHT": "light", "USMED": "medium", "USDEEP": "deep",
                  "MED": "medium", "DP": "deep"},
    "game": {"XBSX": "Xbox Series X", "XB1": "Xbox One", "PS5": "PS5", "PS4": "PS4",
             "NSW2": "Nintendo Switch 2", "NSW": "Nintendo Switch", "NS": "Nintendo Switch",
             "GAME": "", "GD": "", "ZM": "", "PEGI": "", "PEGI-EN": "", "NMA": "", "CIB": "",
             "CATRIDGE": "", "CARTRIDGE": "", "SWITCH": "Nintendo Switch"},
    "pen": {"FP": "fountain pen", "RB": "rollerball", "BP": "ballpoint pen", "LE": "limited edition",
            "SE": "special edition", "MST": "meisterstuck", "MOA": "masters of art", "GCH": "great characters",
            "WE": "writers edition", "MOP": "mother of pearl"},
    "jewellery": {"NL": "necklace", "NE": "necklace", "NLC": "necklace", "PE": "pendant", "PD": "pendant",
                  "PNDT": "pendant", "PEDT": "pendant", "BR": "bracelet", "BRC": "bracelet", "BG": "bangle",
                  "BNG": "bangle", "BNGL": "bangle", "RI": "ring", "RNG": "ring", "ER": "earrings",
                  "H": "happy", "HDIA": "happy diamonds", "HHEART": "happy hearts", "DMD": "diamond",
                  "DIA": "diamond", "SAPH": "sapphire", "MAL": "malachite", "RND": "round",
                  "BRILL": "brilliant", "SZM": "", "MOP": "mother of pearl"},
    "electronics": {"TWS": "true wireless", "WLS": "wireless", "ANC": "noise cancelling", "W11": "",
                    "WI11": "", "DS": "dual sim", "AE/A": "", "ZM/A": ""},
    "accessory": {"BP": "", "W/SS": "with stainless steel", "TRIMS": "trims", "TXTRD": "textured",
                  "MONOGRM": "monogram", "UB": "", "LB": "", "MR": ""},
    "battery": {"PACK": "pack"},
    "health": {},
    "food": {"CHOCO": "chocolate", "CHOC": "chocolate", "PIST": "pistachio"},
}
# Glued cosmetics shorthand split into words ('SIPMATTEPOWDERFOUN' -> stay-in-place matte powder foundation)
COSMETIC_FRAGMENTS = {"SIP": "stay-in-place", "MATTE": "matte", "POWDER": "powder", "FOUN": "foundation",
                      "FUT": "futurist", "SOFT": "soft", "TOUCH": "touch", "SKIN": "skin",
                      "CEAL": "concealer", "SKINCEAL": "skincealer", "LIP": "lip", "LINER": "liner",
                      "BALM": "balm", "GLOW": "glow", "BRIGHT": "bright", "PRIMER": "primer"}
# Region / market suffixes after a model code ('GBD-200SM-1A5DR' is sold as 'GBD-200SM-1A5'):
# file names often carry the code without them
CODE_REGION_SUFFIXES = ["VDF", "VDR", "DR", "DF", "ER", "JF", "PR", "CR", "CF", "EF"]
# Brands whose colour code may follow the style code as a separate token ('PH4012 001')
STYLE_COLOUR_BRANDS = ["LACOSTE"]

# ---- Trusted domains (official brand sites / authorised retailers).
# Key = brand as the first word(s) of ITEM_DESC (UPPER CASE); multi-word keys here are also
# recognised as brands (e.g. "TAG HEUER"). Value = list of trusted domains, ORDER MATTERS:
# put the official site first - the first MAX_SITE_QUERIES domains get a "site:" search.
# Every trusted domain gives a ranking boost; sub-domains are included automatically.
# (rows) = products of that brand in products.xlsx

_WATCH_SHOPS = ["ethoswatches.com", "helioswatchstore.com"]          # authorised watch retailers (India)
_BEAUTY_SHOPS = ["sephora.in", "nykaa.com", "shoppersstop.com", "purplle.com"]
_TECH_SHOPS = ["croma.com", "reliancedigital.in", "sharafdg.com"]   # India / UAE electronics

TRUSTED_DOMAINS = {
    # ---- food / chocolate (checked 2026-11-24: these answer plain requests; spinneys.com
    # refuses (403), dubaidutyfree.com never answers, Al Nassma / Samha has no shop site)
    "PATCHI": ["patchi.com", "hylomart.com"],          # official + UAE shop with the 145 g bar  # 3
    "SAMHA": ["barandcocoa.com"],                      # Samha Dubai Dark/Milk Edition pages    # 2

    # ---- fashion
    "LACOSTE": ["lacoste.com", "lacoste.in", "myntra.com", "ajio.com", "tatacliq.com",
                "namshi.com"],                                                        # 1343
    "GUESS": ["guess.com", "guesswatches.com", "myntra.com"] + _WATCH_SHOPS,          # 48
    "HUGO BOSS": ["hugoboss.com"] + _WATCH_SHOPS,

    # ---- beauty
    "MAC": ["maccosmetics.com", "maccosmetics.in", "maccosmetics.ae"] + _BEAUTY_SHOPS,  # 149
    "E LAUDER": ["esteelauder.com", "esteelauder.in", "esteelauder.ae",
                 "cosmetics.esteelauder.in"] + _BEAUTY_SHOPS,                         # 114
    "ESTEE LAUDER": ["esteelauder.com", "esteelauder.in", "esteelauder.ae"] + _BEAUTY_SHOPS,
    "CLINIQUE": ["clinique.com", "clinique.in", "cosmetics.clinique.in"] + _BEAUTY_SHOPS,  # 33

    # ---- watches
    "CHOPARD": ["chopard.com"] + _WATCH_SHOPS,                                        # 106
    "CASIO": ["casio.com", "gshock.casio.com"] + _WATCH_SHOPS,                        # 82
    "POLICE": _WATCH_SHOPS + ["amazon.in"],                                           # 77
    "ORIENT": ["orient-watch.com"] + _WATCH_SHOPS,                                    # 31
    "MOVADO": ["movado.com"] + _WATCH_SHOPS + ["tatacliq.com"],                       # 19
    "MONT BLANC": ["montblanc.com"] + _WATCH_SHOPS,                                   # 18
    "MONTBLANC": ["montblanc.com"] + _WATCH_SHOPS,
    "VERSACE": ["versace.com"] + _WATCH_SHOPS,                                        # 17
    "TISSOT": ["tissotwatches.com"] + _WATCH_SHOPS,                                   # 14
    "SWATCH": ["swatch.com"] + _WATCH_SHOPS,                                          # 11
    "MIDO": ["midowatches.com"] + _WATCH_SHOPS,                                       # 10
    "KENNETH COLE": ["kennethcole.com"] + _WATCH_SHOPS,                               # 10
    "OMEGA": ["omegawatches.com"] + _WATCH_SHOPS,                                     # 9
    "FLIK FLAK": ["flikflak.com"],                                                    # 9
    "SEIKO": ["seikowatches.com"] + _WATCH_SHOPS,                                     # 6
    "BAUME & MERCIER": ["baume-et-mercier.com"] + _WATCH_SHOPS,                       # 6
    "RADO": ["rado.com"] + _WATCH_SHOPS,                                              # 5
    "ICE WATCH": ["ice-watch.com"] + _WATCH_SHOPS,                                    # 3
    "LONGINES": ["longines.com"] + _WATCH_SHOPS,                                      # 2
    "TAG HEUER": ["tagheuer.com"] + _WATCH_SHOPS,                                     # 2
    "CITIZEN": ["citizenwatch.com"] + _WATCH_SHOPS,                                   # 1

    # ---- electronics
    "APPLE": ["apple.com"] + _TECH_SHOPS,                                             # 162
    "SAMSUNG": ["samsung.com"] + _TECH_SHOPS,                                         # 58
    "BOSE": ["bose.com", "boseindia.com"] + _TECH_SHOPS,                              # 18
    "SKULLCANDY": ["skullcandy.com"] + _TECH_SHOPS,                                   # 9
    "XIAOMI": ["mi.com"] + _TECH_SHOPS,                                               # 8
    "PANASONIC": ["panasonic.com", "store.in.panasonic.com"] + _TECH_SHOPS,           # 7
    "BEATS": ["beatsbydre.com", "apple.com"] + _TECH_SHOPS,                           # 6
    "KINDLE": ["amazon.com", "amazon.in"],                                            # 6
    "LOGITECH": ["logitech.com", "logitechg.com"] + _TECH_SHOPS,                      # 6
    "PANZERGLASS": ["panzerglass.com", "amazon.in", "flipkart.com"],                  # 5
    "DYSON": ["dyson.com", "dyson.in", "dyson.ae"],                                   # 4
    "NINTENDO": ["nintendo.com"] + _TECH_SHOPS,                                       # 3
    "LENOVO": ["lenovo.com"] + _TECH_SHOPS,                                           # 3
    "NOKIA": ["nokia.com", "hmd.com", "gsmarena.com", "amazon.in", "flipkart.com"],   # 3
    "THERABODY": ["therabody.com"],                                                   # 3

    # ---- other
    "DURACELL": ["duracell.com", "amazon.in"],                                        # 12
    "ACCU-CHEK": ["accu-chek.com", "accu-chek.in"],                                   # 3
    "ACCUCHECK": ["accu-chek.com", "accu-chek.in"],                                   # 2 (spelling in the input)
    "LEGO": ["lego.com"],                                                             # 2
}

# Official brand websites, one row per site: column A brand name, column B URL (several rows per
# brand for regional sites). Read at start, never copied: add rows to the file and they count on
# the next run. A brand's official sites come first in its trusted list (rank first, the category
# 'official site' query, the official-domain check); TRUSTED_DOMAINS above adds shops for a brand.
OFFICIAL_SITES_FILE = BASE_DIR / "data" / "Official_Brand_Worldwide_Websites.xlsx"   # None = off
GLOBAL_TRUSTED = []             # trusted for EVERY brand - keep empty: a shop trusted for all brands
                                # would also boost its pages of other, similar products
MAX_SITE_QUERIES = 0            # site:<official domain> searches per product; 0 = off (user: Ecosia + Google only)

# ---- Brand websites looked up directly by model code (no search engine) - src/brand_sites.py
# Tried BEFORE Ecosia/Google. Only sites that answered plain requests in the probe are listed.
BRAND_SITES_ENABLED = False     # turned off by the user (2026-11-23); True = Lacoste/Apple via their sitemaps first
BRAND_SITEMAPS = {
    "LACOSTE": {"sitemaps": ["https://www.lacoste.com/gb/sitemap_0-product.xml"], "key": "lacoste",
                "domains": ["lacoste.com"]},
    "APPLE": {"sitemaps": ["https://www.apple.com/ae/shop/sitemaps/product.xml"], "key": "apple",
              "domains": ["apple.com", "cdn-apple.com"]},
}
BRAND_REFUSAL_LIMIT = 5         # this many 401/403/429 in a row from a brand's site ...
BRAND_REST_MINUTES = 45         # ... and that brand is rested (never pushed through)
SITEMAP_DIR = CACHE_DIR / "sitemaps"
SITEMAP_MAX_AGE_DAYS = 7

# ---- Skip the (slow, CPU) vision check when the evidence is already conclusive:
# page shows the barcode or model code AND the image file name/URL contains the barcode,
# model code or style+colour code. Otherwise the vision model is asked as before.
SKIP_VISION_ON_STRONG_EVIDENCE = True

# ---- Local LLM URL check (text-only call to the same Ollama model)
URL_CHECK_ENABLED = False       # off (2026-11-23): took up to 8 min per product with low RAM; rules + vision still verify
URL_CHECK_TOP_N = 8             # how many top-ranked results the model reviews
URL_CHECK_MIN_CONF = 50         # results the model rejects with >= this confidence are skipped

# ---- Product pages / images (plain HTTP is fine for product pages, not for SERPs)
HTTP_TIMEOUT = 20
HTTP_RETRIES = 2
PAGE_FETCH_DELAY = (0.5, 1.5)
PAGE_MAX_SECONDS = 30           # a product page must fully arrive within this time, else skipped (no retry)
HOST_SKIP_STRIKES = 3           # a site that refused / showed a CAPTCHA / timed out this many times in
HOST_SKIP_DAYS = 3              # a row (no success between) is not asked again for this many days
MAX_PAGES_PER_PRODUCT = 6
OPEN_MIN_RELEVANCE = 0.2        # pages scoring below this are never opened (no downloads, no vision)
MAX_IMAGES_PER_PAGE = 4
MAX_CANDIDATES_TO_VERIFY = 3
MIN_IMAGE_SIDE = 300
HQ_MIN_SIDE = 800               # smaller images are kept only if nothing better; flagged LOW_RES
MAX_IMAGE_BYTES = 25 * 1024 * 1024
USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
PAGE_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Upgrade-Insecure-Requests": "1",
}
IMAGE_HEADERS = {
    "Accept": "image/webp,image/jpeg,image/png,image/*;q=0.8,*/*;q=0.5",   # no AVIF: hard to use downstream
    "Accept-Language": "en-US,en;q=0.9",
}
IMAGE_FETCH_DELAY = (0.3, 1.2)  # random pause (s) before each image download
# How photos are written to output\images: "png" = every photo as a lossless PNG (EXIF rotation
# applied, colour profile kept; about 5-20x larger than the shop's JPG/WebP); "original" = the
# downloaded bytes untouched (.jpg / .webp / .png as the shop serves them).
IMAGE_SAVE_FORMAT = "png"

# ---- Gallery: all product photos (front/back/side...) -> images/<BARCODE>/<BARCODE>_NN.ext
GALLERY_ENABLED = True
GALLERY_MAX_IMAGES = 12
# The winning page is a listing / collection page (one product card of many): open the product's
# own page (same site, link carries our barcode / model code) and take its full gallery, when that
# page proves the same product (no other variant / size / vintage / barcode).
GALLERY_FOLLOW_LISTING = True
# Related / recommended products on a product page are NOT gallery images. An image inside a block
# whose tag / class / id matches GALLERY_SKIP_BLOCKS is skipped, unless a closer block matches
# GALLERY_PRODUCT_BLOCKS (the product's own photo area).
GALLERY_SKIP_BLOCKS = (r"related|recommend|upsell|up-sell|cross-?sell|also-(?:like|bought|viewed)|you-may|"
                       r"similar|recently|recent-view|discovery|product-grid|grid-product|grid-item|"
                       r"complementary|featured-collection|collection-grid|product-recommendations|"
                       r"\bnav\b|site-nav|navigation|mega-?menu|\bmenu\b|\bheader\b|\bfooter\b|site-header|site-footer")
GALLERY_PRODUCT_BLOCKS = (r"(?<![\w-])product[-_]*(?:__)?(?:media|photos?|gallery|slideshow|slider|images?|main-image)|"
                          r"product-single__media|pdp-(?:gallery|image|media)|woocommerce-product-gallery")
# 'Same folder as the main image' proves nothing when the page shows images of this many products in
# that folder (Shopify cdn/shop/files, wp-content/uploads ...): then an image needs another reason.
GALLERY_SHARED_FOLDER_MIN = 6
# Fuzzy name matching of an image's alt text / a title (src/fuzzy.py): accents ignored, small typos pass.
FUZZY_TOKEN_RATIO = 0.85        # two words count as the same at this difflib similarity ('BECHAM'~'BECKHAM')
FUZZY_MATCH_MIN = 0.6           # alt text names THIS product: >= 60 % of its key words (+ every year)
FUZZY_OTHER_MAX = 0.25          # alt text names ANOTHER product: a real name with < 25 % of our words

# ---- Local vision model (Ollama)
OLLAMA_URL = "http://localhost:11434"
OLLAMA_MODEL = "qwen2.5vl:3b"   # alternatives: llama3.2-vision, llava:13b
OLLAMA_TIMEOUT = 180            # vision call; useful answers took 111-147 s in the pilot
OLLAMA_TIMEOUT_LIMIT = 2        # this many Ollama timeouts in a row -> no model calls for ...
OLLAMA_REST_MINUTES = 10        # ... this long (undecided images stay REVIEW_REQUIRED meanwhile)
OLLAMA_KEEP_ALIVE = "30m"      # keep the model loaded between products (reloading is slow)
OLLAMA_NUM_CTX = 2048          # context size: enough for one 512px image + prompt, uses less RAM
VISION_MAX_SIDE = 512        # downscaled COPY sent to the model; original is untouched

OLLAMA_NUM_PREDICT = 200      # max answer tokens: the JSON answers are short, a cap avoids run-away replies

# ---- DDF search categories (37 + "Other Product Categories") and their search-query prompts
# Order: Template label -> TEMPLATE_ALIASES -> description rules -> Ollama -> Other.
# Every answer (rule or LLM) is cached per barcode, so Ollama is asked once per product.
DDF_CATEGORIES_FILE = BASE_DIR / "data" / "search_quries.py"            # DDF_SEARCH_CATEGORIES
DDF_PROMPTS_FILE = BASE_DIR / "data" / "CATEGORY_SEARCH_QUERY_PROMPTS.py"  # read as data, never run
DDF_LLM_CLASSIFY = True         # Ollama picks a category for products the rules can't place
DDF_LLM_MIN_CONF = 60           # below this the LLM's category is not trusted -> Other
DDF_LLM_TIMEOUT = 90

# ---- DDF template of each product (data/DDF_Templates/<name>.xlsx). The input's Template label
# names it; labels compare after normalisation (case, plurals, '&', suffixes like 'Watches-31').
# Only products WITH a template are processed (ONLY_WITH_TEMPLATE); the rest get NO_TEMPLATE.
DDF_TEMPLATES_DIR = BASE_DIR / "data" / "DDF_Templates"
ONLY_WITH_TEMPLATE = True        # False (or --all) = process every product, template or not
# ---- Filling the templates (src/template_fill.py, src/fill_templates.py)
TEMPLATE_HEADER_ROW = 2          # row 2 = headers, row 3 = guidance, products from row 4
TEMPLATE_HIGHLIGHT_EMPTY = "FFC7CE"   # compulsory cells left empty get this fill + a comment ("" = no highlight)
TEMPLATE_PRODUCT_ID_FROM_ITEM = False   # user 2026-12-03: Product ID stays EMPTY like the DDF samples
TEMPLATE_FRONT_IMAGE_NAME = False       # user 2026-12-03: front face image stays EMPTY like the DDF samples
TEMPLATE_DESCRIPTION_STYLE = "title"    # 'title' = clean product title in the template's order (src/template_title.py);
                                        # 'raw' = our ITEM_DESC as it is
TEMPLATE_PROMPTS_ENABLED = True         # per-template prompt files data/template_prompts/<Template>.py
TEMPLATE_PROMPTS_DIR = None             # None = data/template_prompts   # template 'Product ID' = the input's ITEM (empty when ITEM is blank / = barcode)
TEMPLATE_STATUS = "Draft"        # red 'status' column: Draft (d) or Live (l)
TEMPLATE_TARGET_MARKETS = "World"   # red 'target markets' column: a name from the 'Country Codes' sheet (World = WOR)
TEMPLATE_OUTPUT_DIR = BASE_DIR / "output" / "templates"
TEMPLATE_WRITE_EACH_PRODUCT = True   # write the product's template file right after each product
TEMPLATE_FILL_AFTER_RUN = True  # main.py fills the templates of all searched products at the end of a
                                # run (output\templates + output\template_review.xlsx); --search-only skips it
# Watch descriptions glue colour + material + part into one word ('BLKLTHRSTRP' = black leather
# strap, 'WHMOPDL' = white mother of pearl dial). Split for template filling only (search queries
# keep their own shorthand). 'SIL' = silver before DL, silicone before STRP / BRC.
WATCH_PARTS = {"DL": "dial", "STRP": "strap", "STP": "strap", "BRC": "bracelet", "BRCT": "bracelet",
               "BNGL": "bangle"}
WATCH_COLOURS = {"BLK": "black", "BLU": "blue", "BLUE": "blue", "WH": "white", "WHT": "white", "WHITE": "white",
                 "SLV": "silver", "SIL": "silver", "GLD": "gold", "GLDN": "golden", "GL": "gold", "YG": "yellow gold",
                 "RG": "rose gold", "ROS": "rose", "GRN": "green", "GRY": "grey", "BRN": "brown", "BRWN": "brown",
                 "NVY": "navy", "NAVY": "navy", "CHAMP": "champagne", "CHMP": "champagne", "GUN": "gunmetal",
                 "BEIG": "beige", "YLW": "yellow", "TURQ": "turquoise", "PNK": "pink", "RED": "red", "PRPL": "purple",
                 "PRP": "purple", "MOP": "mother of pearl", "WHMOP": "white mother of pearl", "BLSH": "blush",
                 "ORG": "orange", "CRM": "cream", "IVR": "ivory", "SILWH": "silver white", "GRNDL": "green"}
WATCH_MATERIALS = {"LTHR": "leather", "SILC": "silicone", "SLCN": "silicone", "RUB": "rubber", "RBR": "rubber",
                   "SS": "stainless steel", "MSH": "mesh", "MESH": "mesh", "CER": "ceramic", "NYL": "nylon",
                   "TI": "titanium", "RES": "resin", "SIL": "silicone"}
# Watch code after the brand: M men / L ladies / U unisex / K kids / G gents + Q quartz / A automatic
WATCH_GENDER_CODES = {"M": "men", "L": "women", "U": "unisex", "K": "kids", "G": "men"}
WATCH_MOVEMENT_CODES = {"Q": "Quartz", "A": "Automatic"}
# Marketing text from a page is rejected when it reads like a promotion
MARKETING_REJECT = (r"diskon|discount|% off|\bsale\b|buy now|free (?:shipping|delivery)|cashback|coupon|"
                    r"shop now|best price|add to (?:cart|bag)|in stock|out of stock|\bEMI\b|installment|"
                    r"^shop for |\bat jomashop\b|: amazon\.")
# Words on a page (title / facts) that state the gender -> the word the template's Gender sheet uses
GENDER_WORDS = {"ladies": "women", "lady": "women", "womens": "women", "woman": "women", "female": "women",
                "for her": "women", "pour femme": "women", "femme": "women", "her": "women",
                "gents": "men", "gentlemen": "men", "mens": "men", "man": "men", "male": "men", "for him": "men",
                "pour homme": "men", "homme": "men", "him": "men", "uomo": "men", "donna": "women"}
PAGE_CACHE_GZIP = True           # save product pages compressed (*.html.gz, ~5-8x smaller)
# ---- Information pages per product (src/info_collector.py): the best pages of THIS product, from
# the links the image search already found (no new search), saved as one clean record per product
INFO_COLLECT = True              # main.py collects right after each product's image search
INFO_PAGES = 3                   # pages kept per product
INFO_MAX_FETCH = 6               # pages tried per product (saved ones first, then plain HTTP)
INFO_MIN_SCORE = 2               # a page counts as 'good' with this many template facts (+ bonuses)
# ---- Models for the columns rules can't fill (src/template_llm.py): local first, then Groq (paid)
TEMPLATE_LLM = "local,groq"      # order of models to ask; "local" / "groq" / "" (rules only)
TEMPLATE_LLM_LOCAL_MODEL = None  # None = OLLAMA_MODEL; a text model is faster, e.g. "qwen2.5:3b"
TEMPLATE_LLM_LOCAL_CTX = 4096    # context for this call only (page facts + fields)
TEMPLATE_LLM_LOCAL_CHARS = 3000  # source text given to the local model (small model, small window)
TEMPLATE_LLM_LOCAL_TIMEOUT = 240
TEMPLATE_LLM_GROQ_CHARS = 9000
TEMPLATE_LLM_MAX_CHOICES = 40    # code lists up to this size are given to the model as allowed values
TEMPLATE_LLM_GROQ_ONLY = ["Product Marketing", "Tasting Notes", "Ingredients"]   # long text: not for the small local model
GROQ_MODEL = "openai/gpt-oss-120b"   # key in .env as GROQ_API_KEY (never in this file); cheaper: openai/gpt-oss-20b
GROQ_REASONING = "low"          # gpt-oss models think first: low = fewer tokens, lower cost
GROQ_TIMEOUT = 60
GROQ_MAX_CALLS_PER_RUN = 300     # guard: Groq calls per run PER KEY (one call per product that still has gaps)
# More keys: add GROQ_API_KEY_2=gsk_..., GROQ_API_KEY_3=... to .env ('key2=' works too). A key at its daily
# limit is set aside and the next one used. Groq limits are per ACCOUNT: keys of one account share them.
TEMPLATE_FIELD_GUIDANCE = {      # notes given to the model next to a field (from the senior's tool)
    "watch case": "the case outline (Round, Rectangle, Square, Tonneau ...), only if a source names it",
    "dial finish": "dial texture/treatment (Sunray, Brushed, Mother-Of-Pearl, Textured) only if a source names it; "
                   "hour markers and hands are not a finish",
    "case size value": "case diameter in millimetres; not thickness, not lug width",
    "product marketing": "copy 2-4 sentences of the source's own product description; never write new text",
    "country of origin": "only if a source states where it is made ('Made in ...', 'Swiss Made')",
    "strap material": "the strap/bracelet material, e.g. Stainless Steel, Leather, Rubber, Silicone",
    "style": "the wine's sweetness: Dry, Medium (off-dry / medium-sweet) or Sweet; 'medium-bodied' is the body, "
             "not the style",
    "wine type": "the colour/kind the source states (red, white, rose, sparkling, fortified, dessert)",
    "tasting notes": "copy the source's sentences about aromas, palate and finish; never write new text",
    "grape variety": "every grape the source names, comma-separated",
}
# 'Swiss Made' / 'Made in Japan' on a product page -> country of origin (only when the page says it)
ORIGIN_WORDS = {"swiss": "Switzerland", "japanese": "Japan", "german": "Germany", "french": "France",
                "italian": "Italy", "american": "United States", "danish": "Denmark", "chinese": "China",
                "uk": "United Kingdom", "usa": "United States", "korean": "Korea, Republic of",
                "spanish": "Spain", "portuguese": "Portugal", "australian": "Australia", "chilean": "Chile",
                "argentinian": "Argentina", "argentine": "Argentina", "austrian": "Austria",
                "frankreich": "France", "italien": "Italy", "spanien": "Spain", "deutschland": "Germany",
                "osterreich": "Austria", "schweiz": "Switzerland", "portugal": "Portugal", "australien": "Australia",
                "suisse": "Switzerland", "espagne": "Spain", "italie": "Italy", "allemagne": "Germany",
                "francia": "France", "espana": "Spain", "alemania": "Germany"}
# Country names as a page writes them -> the label of the templates' Country Codes sheet
COUNTRY_ALIASES = {"united states": "United States of America", "usa": "United States of America",
                   "us": "United States of America", "america": "United States of America",
                   "united kingdom": "United Kingdom of Great Britain and Northern Ireland",
                   "uk": "United Kingdom of Great Britain and Northern Ireland",
                   "great britain": "United Kingdom of Great Britain and Northern Ireland",
                   "england": "United Kingdom of Great Britain and Northern Ireland",
                   "scotland": "United Kingdom of Great Britain and Northern Ireland",
                   "korea": "Korea (the Republic of)", "south korea": "Korea (the Republic of)",
                   "korea republic of": "Korea (the Republic of)", "uae": "United Arab Emirates",
                   "russia": "Russian Federation", "vietnam": "Viet Nam", "turkey": "Türkiye"}
# Page fact labels that state the country of origin ('Country: France' on a wine page, 'Land: Frankreich')
ORIGIN_LABELS = ["country of origin", "made in", "origin", "countryoforigin", "manufactured in", "country",
                 "land", "herkunftsland", "herkunft", "pays", "pays d origine", "pais", "paese"]
# Wine appellations / regions -> their country. Used for country of origin of templates that have a
# Region column (wine), from our description ('PAUILLAC', 'ST EMILION') or a page's Region fact.
# Only names that belong to one country (an appellation is a legal place name, not a guess).
WINE_REGION_COUNTRY = {
    "France": ["bordeaux", "pauillac", "margaux", "saint julien", "st julien", "saint estephe", "st estephe",
               "saint emilion", "st emilion", "pomerol", "lalande de pomerol", "haut medoc", "medoc",
               "pessac leognan", "graves", "sauternes", "barsac", "fronsac", "bourgogne", "burgundy",
               "montrachet", "chablis", "meursault", "puligny montrachet", "chassagne montrachet",
               "gevrey chambertin", "chambertin", "vosne romanee", "nuits saint georges", "corton",
               "champagne", "rhone", "cotes du rhone", "chateauneuf du pape", "hermitage", "cote rotie",
               "rivesaltes", "roussillon", "languedoc", "alsace", "loire", "sancerre", "pouilly fume",
               "beaujolais", "provence", "cahors", "madiran", "jurancon", "banyuls", "vouvray"],
    "Italy": ["toscana", "tuscany", "bolgheri", "barolo", "barbaresco", "piemonte", "piedmont", "chianti",
              "brunello", "montalcino", "veneto", "amarone", "valpolicella", "sicilia", "sicily",
              "montepulciano", "friuli", "alto adige", "franciacorta", "prosecco"],
    "Spain": ["rioja", "ribera del duero", "priorat", "rias baixas", "toro", "jerez", "penedes", "cava"],
    "Portugal": ["douro", "porto", "dao", "alentejo", "vinho verde", "madeira"],
    "Germany": ["mosel", "rheingau", "pfalz", "rheinhessen", "nahe", "franken"],
    "Austria": ["wachau", "kamptal", "burgenland"],
    "Hungary": ["tokaj", "tokaji"],
    "United States of America": ["napa", "napa valley", "sonoma", "california", "oregon", "willamette",
                                 "paso robles", "washington state", "oakville", "rutherford"],
    "Australia": ["barossa", "barossa valley", "margaret river", "mclaren vale", "coonawarra", "eden valley",
                  "hunter valley", "yarra valley", "clare valley"],
    "New Zealand": ["marlborough", "central otago", "hawkes bay"],
    "Chile": ["maipo", "colchagua", "aconcagua", "casablanca valley", "rapel", "puente alto"],
    "Argentina": ["mendoza", "uco valley", "lujan de cuyo", "salta"],
    "South Africa": ["stellenbosch", "franschhoek", "paarl", "swartland", "constantia"],
    "Lebanon": ["bekaa"],
}
# Appellation in our description (folded) -> (Region, Sub region) for the Wine template, so
# 'ST EMILION' gives Bordeaux / Saint-Émilion without any page. Longest name wins.
WINE_APPELLATION_REGION = {
    "pauillac": ("Bordeaux", "Pauillac"), "margaux": ("Bordeaux", "Margaux"),
    "saint julien": ("Bordeaux", "Saint-Julien"), "saint estephe": ("Bordeaux", "Saint-Estèphe"),
    "saint emilion": ("Bordeaux", "Saint-Émilion"), "pomerol": ("Bordeaux", "Pomerol"),
    "lalande de pomerol": ("Bordeaux", "Lalande-de-Pomerol"), "haut medoc": ("Bordeaux", "Haut-Médoc"),
    "medoc": ("Bordeaux", "Médoc"), "pessac leognan": ("Bordeaux", "Pessac-Léognan"),
    "graves": ("Bordeaux", "Graves"), "sauternes": ("Bordeaux", "Sauternes"), "barsac": ("Bordeaux", "Barsac"),
    "fronsac": ("Bordeaux", "Fronsac"), "montrachet": ("Burgundy", "Montrachet"),
    "le montrachet": ("Burgundy", "Montrachet"), "chablis": ("Burgundy", "Chablis"),
    "meursault": ("Burgundy", "Meursault"), "puligny montrachet": ("Burgundy", "Puligny-Montrachet"),
    "chassagne montrachet": ("Burgundy", "Chassagne-Montrachet"),
    "gevrey chambertin": ("Burgundy", "Gevrey-Chambertin"), "vosne romanee": ("Burgundy", "Vosne-Romanée"),
    "nuits saint georges": ("Burgundy", "Nuits-Saint-Georges"), "corton": ("Burgundy", "Corton"),
    "chateauneuf du pape": ("Rhône", "Châteauneuf-du-Pape"), "hermitage": ("Rhône", "Hermitage"),
    "cote rotie": ("Rhône", "Côte-Rôtie"), "rivesaltes": ("Roussillon", "Rivesaltes"),
    "banyuls": ("Roussillon", "Banyuls"), "bolgheri": ("Tuscany", "Bolgheri"),
    "brunello di montalcino": ("Tuscany", "Montalcino"), "montalcino": ("Tuscany", "Montalcino"),
    "chianti classico": ("Tuscany", "Chianti Classico"), "barolo": ("Piedmont", "Barolo"),
    "barbaresco": ("Piedmont", "Barbaresco"), "napa valley": ("California", "Napa Valley"),
    "napa": ("California", "Napa Valley"), "oakville": ("California", "Oakville"),
    "rutherford": ("California", "Rutherford"), "sonoma": ("California", "Sonoma"),
    "margaret river": ("Western Australia", "Margaret River"), "barossa valley": ("South Australia", "Barossa Valley"),
    "barossa": ("South Australia", "Barossa Valley"), "mclaren vale": ("South Australia", "McLaren Vale"),
    "coonawarra": ("South Australia", "Coonawarra"), "ribera del duero": ("Castilla y León", "Ribera del Duero"),
    "rioja": ("Rioja", ""), "priorat": ("Catalonia", "Priorat"), "toscana": ("Tuscany", ""),
    "maipo": ("Central Valley", "Maipo Valley"), "puente alto": ("Central Valley", "Puente Alto"),
    "aconcagua": ("Aconcagua", ""), "mendoza": ("Mendoza", ""), "marlborough": ("Marlborough", ""),
}
# Wine names: words that end the estate name in our description (the brand is the words before them:
# 'CHATEAU LAFITE ROTHSCHILD PAUILLAC 2022' -> Chateau Lafite Rothschild). Appellations above, grape
# names of the template and any word with a digit also end it.
WINE_NAME_STOP = ["grand", "cru", "classe", "gcc", "gc", "1er", "1gcc", "2gcc", "3gcc", "4gcc", "5gcc",
                  "1ergcca", "1ergccb", "1ergcc", "pgcca", "pgccb", "gcca", "gccb", "vdn", "aoc", "doc", "docg",
                  "red", "white", "rouge", "rose", "brut", "magnum", "bin", "lny", "ep", "ltd", "ed", "limited",
                  "edition", "decanter", "release", "cabernet", "merlot", "shiraz", "syrah", "chardonnay", "pinot",
                  "sauvignon", "moscato", "prosecco", "malbec", "riesling", "tempranillo", "cuvee", "igp", "vdp"]
# Second wines: a page whose title / URL names one of these while our description doesn't - or the
# other way round - is ANOTHER wine (Chapelle d'Ausone is not Chateau Ausone). Matched on folded text.
WINE_IDENTITY_WORDS = [r"\bchapelle\b", r"\bcarruades\b", r"\bpavillon (?:rouge|blanc)\b", r"\ble petit\b",
                       r"\bpetit (?:mouton|cheval|lion)\b", r"\bles forts\b", r"\bclarence\b", r"\balter ego\b",
                       r"\bsecond (?:wine|vin)\b", r"\bconnetable\b", r"\bsirene\b", r"\bclos du marquis\b",
                       r"\bblason\b", r"\bfleur de\b", r"\bdame de\b", r"\bblanc\b"]
# Other bottle sizes: a page naming one that our description doesn't is another bottle
WINE_OTHER_BOTTLE_WORDS = [r"\b(?:double|d) ?magnum\b", r"\bmagnum\b", r"\bjeroboam\b", r"\bimperial\b",
                           r"\bhalf bottle\b", r"\bmathusalem\b", r"\bmethuselah\b", r"\bsalmanazar\b"]
# Words of a page fact value in another language -> English, before it is matched to a column's
# allowed values ('Farbe: rot' -> Red, 'Geschmacksrichtung: trocken' -> Dry)
FACT_VALUE_WORDS = {"rot": "red", "rotwein": "red wine", "weiss": "white", "weisswein": "white wine",
                    "rose": "rose", "rosewein": "rose wine", "schaumwein": "sparkling wine", "sekt": "sparkling wine",
                    "trocken": "dry", "halbtrocken": "medium", "feinherb": "medium", "lieblich": "sweet",
                    "suss": "sweet", "edelsuss": "sweet", "rouge": "red", "blanc": "white", "sec": "dry",
                    "demi sec": "medium", "doux": "sweet", "moelleux": "sweet", "tinto": "red", "blanco": "white",
                    "seco": "dry", "dulce": "sweet", "rosso": "red", "bianco": "white", "secco": "dry",
                    "dolce": "sweet", "enthalt": "contains", "sulfite": "sulfites", "schwefel": "sulfites",
                    "herren": "men", "damen": "women", "homme": "men", "femme": "women"}
# Template text that is about the shop, not the product: never marketing / tasting text
SHOP_TEXT = (r"^(?:we are|we're|we offer|we sell|our (?:shop|store|company|team))\b|\bwine merchant\b|"
             r"^(?:explore|discover|shop|browse) (?:our|the|all)\b|\b(?:our|the) [a-z ]{0,20}collection featuring\b|"
             r"\bwholesaler\b|\bbroking\b|\bcompare (?:the )?(?:best )?prices?\b|\bprice comparison\b|"
             r"\bmerchants? in the world\b|\binvestment potential\b|\bsavvy investors?\b|\bfree delivery\b|"
             r"\bsign up\b|\bnewsletter\b|\bcookies?\b|\bour customers\b")
# ---- Optional (not coloured) template columns: filled too, from the same checked sources.
TEMPLATE_FILL_OPTIONAL = True
# Optional columns never filled from the web: our own business data, packaging, contacts
TEMPLATE_OPTIONAL_SKIP = (r"^(?:product id|product variants?|primary packaging|secondary packaging|tertiary packaging|"
                          r"price|cost price|retail price|customer price|vendor item|item division|item category|"
                          r"product group|brand code|brand owner|subbrand|sub brand|quantity per case|"
                          r"descriptive category|sub product type|custom category|item tracking|hs code|tariff|"
                          r"package code|package type|supplementary unit|manufacturer sku|email|manufacturers address|"
                          r"return to|telephone|web address|distributor|importer|link|mobile link|bottler|"
                          r"item group id|certificate number|warranty)")
# Optional columns the models may also be asked for (after the compulsory ones), at most this many per call
TEMPLATE_LLM_OPTIONAL = ["wine type", "vintage year", "product color", "allergens", "awards", "gender",
                         "fragrance family", "fragrance type", "skin type", "fragrance top note",
                         "fragrance middle note", "fragrance base note", "case material", "clasp type",
                         "strap type", "ingredients", "how to use", "how to apply", "material"]
TEMPLATE_LLM_OPTIONAL_MAX = 6
# Groq is asked for EVERY empty column the template may take (compulsory + optional), in ONE call
# per product - the fewest requests. Free-tier limits count tokens, so the long extra marketing
# texts are not asked (Product Marketing still is). The local model keeps the short list above.
TEMPLATE_LLM_ASK_ALL = True
# Prompt log: every prompt sent to local / Groq / Gemini and its answer, one .txt per call plus
# prompts_index.csv, in output/logs/prompts/<run date_time>/ (key values are never written)
TEMPLATE_PROMPT_LOG = True
# Token savers for Groq / Gemini: an OPTIONAL column is asked only when the page text mentions it, and one
# prompt never exceeds this many tokens (optional columns are dropped first; compulsory ones never)
TEMPLATE_ASK_ONLY_MENTIONED = True
TEMPLATE_PROMPT_MAX_TOKENS = 2500
TEMPLATE_PROMPT_LOG_DIR = None      # None = LOG_DIR \ prompts (output\logs\prompts)
TEMPLATE_LLM_NEVER_ASK = (r"^(?:brand marketing|manufacturer marketing|enhanced marketing|enhanced product marketing|"
                          r"pack type|languages on pack|packed in|prop ?65|parentage|relationship type|estate period|"
                          r"other item attribute|manufacturer sku|product awards (?:jury|description|year))$")   # pages rarely state these: tokens saved
TEMPLATE_LLM_GROQ_MAX_FACTS = 40   # page facts per page given to Groq (the local model: TEMPLATE_LLM_MAX_FACTS)
GROQ_MAX_COMPLETION_TOKENS = 4000
# Gemini = Groq's BACKUP: when every Groq key is used up for the day (or Groq fails), the same single
# request goes to Gemini - never both for one product (no double tokens). Key in .env as
# GEMINI_API_KEY=... (more: GEMINI_API_KEY_2 ...). Template filling only, same quote checks.
TEMPLATE_LLM_FALLBACK = {"groq": "gemini"}
GEMINI_MODEL = "gemini-3.8-flash"    # Google retired 2.5-flash for new users (2026-12)
GEMINI_MODELS_BACKUP = ["gemini-3.5-flash", "gemini-3.5-flash-lite"]   # tried in order when a model is busy (503) or silent
GEMINI_MAX_CALLS_PER_RUN = 300       # per key
GEMINI_MAX_OUTPUT_TOKENS = 4000
GEMINI_TIMEOUT = 90
# Page labels that mean a template column (lower case, accents ignored), beyond the column's own name
TEMPLATE_FIELD_SYNONYMS = {
    "case size": ["case diameter", "diameter", "case width", "case size mm", "dial size"],
    "dial color": ["dial colour", "dial", "face colour", "face color"],
    "strap color": ["strap colour", "band colour", "band color", "bracelet colour", "bracelet color"],
    "strap material": ["band material", "bracelet material", "strap", "band"],
    "movement": ["movement type", "mechanism", "calibre", "caliber", "movement mechanism"],
    "watch case": ["case shape", "shape"],
    "model number": ["reference", "reference number", "ref", "model", "mpn", "model no"],
    "gender": ["for", "target group", "suitable for", "ideal for"],
    "country of origin": ["made in", "origin", "manufactured in", "countryoforigin", "country", "land",
                          "herkunftsland", "pays"],
    "size": ["volume", "capacity", "content", "net content", "size ml"],
    "color": ["colour", "shade", "color family"],
    "fragrance type": ["concentration", "type", "fragrance concentration"],
    "fragrance family": ["olfactory family", "scent family", "scent type", "fragrance notes family"],
    "skin type": ["suitable for skin type", "for skin type"],
    "region": ["appellation", "wine region", "origin", "country region", "anbaugebiet", "weinregion"],
    "sub region": ["appellation", "sub-region", "village", "cru", "unterregion", "lage"],
    "grape variety": ["grape", "grapes", "grape varieties", "varietal", "blend", "cepage", "cepages",
                      "grape blend", "rebsorte", "rebsorten", "uvaggio", "uva", "grape variety"],
    "tasting notes": ["aromas", "aroma", "nose", "palate", "tasting note", "tasting notes", "wine notes"],
    "alcohol by volume": ["alcohol", "abv", "alc", "alcohol content", "alkoholgehalt", "alkohol", "alcool",
                          "alcohol vol", "alc vol"],
    # Style = sweetness (Dry / Medium / Sweet); 'body' (medium-bodied) is NOT this column
    "style": ["wine style", "sweetness", "geschmacksrichtung", "geschmack", "dryness", "sweetness level"],
    "wine type": ["type", "wine type", "type of wine", "category", "weinart", "weintyp", "typ"],
    "product color": ["color", "colour", "wine color", "wine colour", "farbe", "couleur", "weinfarbe"],
    "vintage year": ["vintage", "jahrgang", "millesime", "year", "annata"],
    "allergens": ["allergen", "allergens", "allergenkennzeichnung", "allergy information",
                  "allergen information", "contains", "allergene"],
    "flavour": ["flavor", "taste", "variant"],
    "ingredients": ["ingredient list", "contains", "composition"],
}
TEMPLATE_FILE_ALIASES = {        # input label -> template file name (without .xlsx)
    "Perfume": "Perfume & Cologne", "Fragrance": "Perfume & Cologne", "After Shave": "Aftershave",
    "Watch": "Watches", "Case": "Mobile Phone Cases", "Charm": "Charms & Pendants",
    "Tab": "Tablet Computers", "Headphone": "Headphones & Headsets", "Mobile": "Mobile Phones",
    "Screen Pro": "Screen Protectors", "Foundation": "Foundations & Concealers",
    "Concealer": "Foundations & Concealers", "Blusher & Bronzer": "Blushes & Bronzers",
    "Candy": "Candy & Chocolate", "Chocolate": "Candy & Chocolate", "Necklace": "Necklaces",
    "Pen": "Pens", "Hairdry": "Hair Dryers",
}
# ---- Template from the DESCRIPTION, for input rows with no (or an empty) Template label, e.g.
# input\products.xlsx. A filled Template label always wins. Rules are tried in order (specific
# before general); the first that matches gives the template. (template file, regex on the upper-
# case description, rule categories it may apply to (categories.category_of) or None = any).
# No rule = no template (NO_TEMPLATE): a wrong template is worse than none (wrong columns and
# category id). Clothing (Lacoste polos ...) has no DDF template at all.
TEMPLATE_FROM_DESCRIPTION = True
TEMPLATE_DESC_RULES = [
    # watches family: bands and smart watches before plain watches
    ("Smartwatch", r"\bSMART ?WATCH|\bAPPLE WATCH\b|\bGALAXY WATCH\b|\bWATCH ?(?:ULTRA|SE|SERIES)\b|"
                   r"\bTAG HEUER\b.*\bCONNECTED\b|\bGARMIN\b.*\b(?:FENIX|FORERUNNER|VENU|EPIX)\b", None),
    ("Watch Bands", r"\bWATCH ?(?:BAND|STRAP)S?\b|\b\d{2}MM\b.*\b(?:SPORT|SOLO|MILANESE|BRAIDED|TRAIL|ALPINE|OCEAN) ?LOOP|"
                    r"\b\d{2}MM\b.*\b(?:SPORT|LINK|LEATHER|NIKE SPORT|OCEAN) ?BAND\b", ("electronics", "watch", "accessory")),
    ("Watches", r".", ("watch",)),
    # a watch written the shop's way (gender code / dial + case size) under a jeweller's brand
    ("Watches", r"\b(?:MQ|LQ|MA|LA|GQ|UQ)\b.*\b\d{2}(?:\.\d+)?MM\b|[A-Z]{2,}DL\b.*\b\d{2}(?:\.\d+)?MM\b", ("jewellery", "accessory")),
    # fragrance
    ("Aftershave", r"\bAFTER ?SHAVE\b|\bA/S\b", None),
    ("Perfume & Cologne", r"\bEDP\b|\bEDT\b|\bEDC\b|\bPARFUM\b|\bPERFUME\b|\bEAU DE\b|\bCOLOGNE\b", None),
    # colour cosmetics (lip liner / brow pencil fit no template: left out)
    ("Lipstick", r"\bLIP ?STICK\b|\bLIPSTICK\b|\bLUSTREGLASS\b|\bMATTE LIP\b(?!.*LINER)", ("cosmetics",)),
    ("Mascara", r"\bMASCARA\b", ("cosmetics",)),
    ("Eyeliner", r"\bEYE ?LINER\b|\bKOHL\b|\bKAJAL\b|\bEYE PENCIL\b", ("cosmetics",)),
    ("Foundations & Concealers", r"\bFOUND(?:ATION)?\b|POWDERFOUN|\bCONCEALER\b|\bCONCLR\b|SKINCEAL|\bSTUDIO FIX FLUID\b|"
                                 r"\bSKIN TINT\b|\bDOUBLE WEAR STAY-IN-PLACE (?:SPF|MAKEUP)", ("cosmetics",)),
    ("Blushes & Bronzers", r"\bBLUSH(?:ER)?\b|\bBRONZER\b", ("cosmetics",)),
    ("Highlighters & Luminizers", r"\bHIGHLIGHTER\b|\bLUMINI[SZ]ER\b|\bSTROBE\b", ("cosmetics",)),
    ("Nail Polishes", r"\bNAIL (?:POLISH|LACQUER|COLOU?R)\b|\bNAIL ENAMEL\b", None),
    # skincare / body / hair
    ("Deodorant & Anti-Perspirant", r"\bDEO(?:DORANT)?\b|\bANTI-?PERSPIRANT\b", None),
    ("Shampoo & Conditioner", r"\bSHAMPOO\b|\bCONDITIONER\b", None),
    ("Body Wash", r"\bBODY WASH\b|\bSHOWER GEL\b", None),
    ("Body Oil", r"\bBODY OIL\b", None),
    ("Bar Soap", r"\bBAR SOAP\b|\bSOAP BAR\b", None),
    # jewellery (retail shorthand: NL/NE necklace, ER earrings, PNDT pendant, BRC/BRCLT bracelet)
    ("Earrings", r"\bEARRINGS?\b|\bER\b|\bEAR ?STUDS?\b", ("jewellery",)),
    ("Necklaces", r"\bNECKLACE\b|\bNLC?\b|\bNKLC\b|\bNE\b|\bCHOKER\b", ("jewellery",)),
    ("Charms & Pendants", r"\bPENDANT\b|\bPNDT\b|\bPEND\b|\bPEDT\b|\bPE\b|\bCHARM\b", ("jewellery",)),
    ("Bracelets", r"\bBRACELET\b|\bBRCLT\b|\bBANGLE\b|\bBNGL\b|\bBG\b|\bBRC\b|\bBR\b", ("jewellery",)),
    ("Anklets", r"\bANKLET\b", ("jewellery",)),
    # phones, tablets, audio, power (accessories before the device itself)
    ("Screen Protectors", r"\bSCREEN ?PROTECTOR\b|\bTEMPERED GLASS\b", None),
    ("Mobile Phone Cases", r"\b(?:PHONE|IPHONE|GALAXY|SMARTPHONE)\b.*\bCASE\b|\bCASE\b.*\b(?:IPHONE|GALAXY)\b", ("electronics", "accessory")),
    ("Mobile Phone Stands", r"\bPHONE (?:STAND|HOLDER)\b", None),
    ("Stylus Pens", r"\bSTYLUS\b|\bAPPLE PENCIL\b|\bS ?PEN\b|\bDIGITAL PENCIL\b|\bCRAYON\b", ("electronics",)),
    ("Power Adapters & Chargers", r"\bCHARGER\b|\bPOWER ?(?:ADAPTER|BANK)\b|\bTRAVEL ADAPTER\b", ("electronics",)),
    ("Headphones & Headsets", r"\bHEADPHONES?\b|\bHEADSETS?\b|\bEARBUDS?\b|\bEARPHONES?\b|\bAIRPODS\b|\bBUDS\d?\b", None),
    ("Speakers", r"\bSPEAKERS?\b|\bSOUNDBAR\b", ("electronics",)),
    # a keyboard / folio / case FOR an iPad is not a tablet (keyboards fall through to Keyboards below)
    ("Tablet Computers", r"^(?!.*\b(?:KEYBOARD|FOLIO|CASE|COVER|PENCIL|STAND|SLEEVE)\b).*(?:\bIPAD\b|\bGALAXY TAB\b|\bTABLET\b)",
     ("electronics",)),
    ("Mobile Phones", r"\bIPHONE \d+\b(?!.*\bCASE\b)|\bGALAXY (?:S|A|Z ?(?:FOLD|FLIP))\d+\b.*\d+GB|\bSMARTPHONE\b|\bMOBILE PHONE\b", ("electronics",)),
    ("Laptops", r"\bMACBOOK\b|\bLAPTOP\b(?!.*\bSTAND\b)|\bNOTEBOOK PC\b", ("electronics",)),
    ("Keyboards", r"\bKEYBOARD\b", ("electronics",)),
    ("USB Flash Drives", r"\bUSB FLASH\b|\bFLASH DRIVE\b|\bPEN ?DRIVE\b", None),
    ("Flash Memory Cards", r"\bMICRO ?SD\b|\bSD ?CARD\b|\bMEMORY CARD\b", None),
    ("Hard Drives", r"\bHARD DRIVE\b|\bPORTABLE SSD\b|\bEXTERNAL SSD\b|\bHDD\b", ("electronics",)),
    ("Massagers", r"\bMASSAGER\b|\bTHERAGUN\b|\bMASSAGE GUN\b", None),
    ("Hair Dryers", r"\bHAIR ?DRYER\b|\bSUPERSONIC\b", None),
    ("Hair Clippers & Trimmers", r"\bCLIPPER\b|\bTRIMMER\b", None),
    ("Toothbrushes", r"\bTOOTHBRUSH\b", None),
    # games
    ("Video Game Consoles", r"\bCONSOLE\b(?!.*\b(?:CASE|DOCK|CONTROLLER)\b)", ("game", "electronics")),
    ("Portable Game Console Accessories", r"\bCONTROLLER\b|\bDUALSENSE\b|\bJOY-?CON\b", ("game", "electronics")),
    ("Video Game Software", r"\bGAME\b", ("game",)),
    # pens: FP fountain pen, BP ballpoint, RB rollerball (ink bottles / refills are not pens)
    ("Pens", r"\b(?:FP|BP|RB|FINELINER)\b(?!.*\bINK\b)|\bPEN\b(?!.*\b(?:DRIVE|STAND)\b)|\bFOUNTAIN PEN\b|\bBALL ?POINT\b|\bROLLER ?BALL\b", ("pen",)),
    # food
    ("Candy & Chocolate", r"\bCHOC(?:O|OLATE)?S?\b|\bKUNAFA\b|\bBON ?BON\b|\bPRALINES?\b|\bCANDY\b|\bTRUFFLES?\b", ("food",)),
    ("Cookies", r"\bCOOKIES?\b|\bBISCUITS?\b", ("food",)),
    ("Dried Fruits", r"\bDATES\b|\bDRIED FRUITS?\b", ("food",)),
    ("Honey", r"\bHONEY\b", ("food",)),
    # bags and small leather goods
    ("Backpacks", r"\bBACKPACK\b|\bBACK PACK\b", None),
    ("Suitcases", r"\bSUITCASE\b|\bTROLLEY\b|\bCABIN LUGGAGE\b|\bCHECK-?IN LUGGAGE\b", None),
    ("Wallets & Money Clips", r"\bWALLET\b|\bMONEY CLIP\b|\bBILLFOLD\b", None),
    ("Business Card Cases", r"\b(?:BUSINESS )?CARD (?:CASE|HOLDER)\b|\bCC HOLDER\b", None),
    ("Keychains", r"\bKEY ?(?:CHAIN|RING|FOB)\b", None),
    ("Sunglasses", r"\bSUNGLASS(?:ES)?\b", None),
    ("Scarves & Shawls", r"\bSCARF\b|\bSCARVES\b|\bSHAWL\b|\bSTOLE\b", None),
    ("Wine", r"\bWINE\b|\bCHATEAU\b|\bGRAND CRU\b|\bAOC\b|\bDOCG?\b", None),
]
# Category search: rule-based (no LLM), one rule block per category in DDF_RULES_FILE, written
# from the prompts in data/CATEGORY_SEARCH_QUERY_PROMPTS.py. Order for every product:
#   1. barcode  2. category queries (ddf_categories.category_queries):
#      exact product -> variant -> official site -> product image -> fallback
#   3. the older brand + model-code queries not already run. Searching stops as soon as the
#   results are good enough (is_sufficient).
# "primary": the order above (default);  "fallback": category queries only after the
# barcode / model-code queries' Ecosia result is not good enough;  "always": after them;  "off"
CATEGORY_QUERIES_MODE = "primary"
CATEGORY_QUERIES_MAX = 5
DDF_RULES_FILE = BASE_DIR / "data" / "CATEGORY_SEARCH_RULES.py"   # read as data, never run
DDF_EXCLUSIONS = True           # section 7 of the prompts: results breaking it are pushed down
DDF_EXCLUDE_FACTOR = 0.2        # ... by multiplying their relevance with this
# Template labels as written in the input -> DDF category. Keys are compared after
# normalisation (case, '&' -> 'and', plurals, suffixes like 'Watches-31' / 'Watches_4' removed).
TEMPLATE_ALIASES = {
    # fragrance
    "Perfume": "Fragrance products", "After Shave": "Fragrance products",
    "Fragrance": "Fragrance products", "Cologne": "Fragrance products",
    # colour cosmetics
    "Lip Gloss": "Colour cosmetics", "Lip Liner": "Colour cosmetics", "Lip Primer": "Colour cosmetics",
    "Lip & Cheek Stains": "Colour cosmetics", "Eyebrow Enhancers": "Colour cosmetics",
    "Eye Shadow": "Colour cosmetics", "Blusher & Bronzer": "Colour cosmetics",
    "Face Powder": "Colour cosmetics", "Face Primer": "Colour cosmetics",
    "Foundation": "Colour cosmetics", "Concealer": "Colour cosmetics",
    "Makeup Finishing Sprays": "Colour cosmetics", "Makeup Brushes": "Colour cosmetics",
    "False Eyelash Applicators": "Colour cosmetics",
    # skincare, body and hair
    "Lotion": "Skincare, body and hair products", "Lotion & Moisturizer": "Skincare, body and hair products",
    "Lip Balms & Treatments": "Skincare, body and hair products", "Sunscreen": "Skincare, body and hair products",
    "Facial Cleansers": "Skincare, body and hair products", "Skin Care Masks & Peels": "Skincare, body and hair products",
    "Makeup Removers": "Skincare, body and hair products", "Makeup Pads": "Skincare, body and hair products",
    "Liquid Hand Soap": "Skincare, body and hair products", "Soap": "Skincare, body and hair products",
    "Petroleum Jelly": "Skincare, body and hair products", "Bath Additives": "Skincare, body and hair products",
    "Bath Sponges & Loofahs": "Skincare, body and hair products",
    "Acne Treatments & Kits": "Skincare, body and hair products",
    "Toners & Astringents": "Skincare, body and hair products",
    "Facial Pore Strips": "Skincare, body and hair products", "Skin Care Rollers": "Skincare, body and hair products",
    "Hair Loss Treatments": "Skincare, body and hair products", "Hair Care Kits": "Skincare, body and hair products",
    "Hair Styling Products": "Skincare, body and hair products", "Hair Color": "Skincare, body and hair products",
    "Hand Sanitizers & Wipes": "Skincare, body and hair products", "Baby Wipes": "Skincare, body and hair products",
    "Foot Odor Removers": "Skincare, body and hair products",
    # devices
    "Hair Styling Tools": "Personal-care electrical devices", "Hairdry": "Personal-care electrical devices",
    "Hair Curlers": "Personal-care electrical devices",
    "Shaving Cream": "Shaving products and accessories", "Electric Razors": "Shaving products and accessories",
    # jewellery, watches
    "Charm": "Jewellery", "Jewelry Sets": "Jewellery", "Jewellery": "Jewellery",
    "Watch": "Traditional watches",
    # electronics
    "Headphone": "Audio and wireless devices",
    "Mobile": "Mobile phones and tablets", "Tab": "Mobile phones and tablets",
    "Case": "Mobile phone protection, stands and stylus", "Screen Pro": "Mobile phone protection, stands and stylus",
    # other
    "Notebook": "Writing instruments", "Pen": "Writing instruments", "Pen Ink & Refills": "Writing instruments",
    "Candy": "Packaged food and confectionery", "Sweet Box": "Packaged food and confectionery",
    "Marshmallows": "Packaged food and confectionery", "Chocolate": "Packaged food and confectionery",
    "Hair Combs": "Fashion and personal accessories", "Hair Pins, Claws & Clips": "Fashion and personal accessories",
    "Headbands": "Fashion and personal accessories",
    # labels whose words would fool the description rules ('STONE/BLUSH' fan, 'reading pen')
    "Powered Hand Fans & Misters": "Other Product Categories", "Reading Pen": "Other Product Categories",
}

# ---- Validation order (cheapest first): rules -> image context (file name / alt text from the
# cached HTML) -> text LLM judge with few-shot examples of our own correct results -> vision.
VISION_MODE = "fallback"        # "fallback": vision only when the cheaper checks can't decide
                                # "off": never (undecided images become REVIEW_REQUIRED)
                                # "always": old behaviour (vision right after the rules)
LLM_JUDGE_ENABLED = True        # text-only Ollama call (no image): seconds instead of minutes
LLM_JUDGE_MODEL = None          # None = OLLAMA_MODEL; a small text model is faster, e.g. "qwen2.5:1.5b"
LLM_JUDGE_TIMEOUT = 90
LLM_JUDGE_MIN_CONF = 70         # below this the judge counts as "unsure" -> vision fallback
LLM_JUDGE_MAX_PER_PRODUCT = 2   # measured on this PC: ~26 s per call (73 s when the model loads)
LLM_EXAMPLES = 4                # few-shot examples per call (same category, most similar first)
GALLERY_MAX_ASPECT = 2.2        # gallery images wider/taller than this ratio are banners
GALLERY_MIN_SIDE = 500          # smaller gallery images are thumbnails, not worth saving
GALLERY_MAX_SECONDS = 90        # gallery photos of one product: stop after this long (slow site), keep what we have
IMAGE_MAX_SECONDS = 30          # one photo: stop trying larger versions of it after this long
DUPLICATE_MAX_BITS = 2          # same photo = fingerprints within 2 bits ...
DUPLICATE_MAX_DIFF = 3.0        # ... AND tiny thumbnails differ by <= 3/255 on average ...
DUPLICATE_MAX_CHANGED = 0.5     # ... AND <= 0.5 % strongly changed (blue vs green dial = 3 %) -> larger copy kept
HQ_EXTRA_PAGES = 2              # VERIFIED but below HQ_MIN_SIDE: open up to N more pages for a larger photo

# ---- Verification thresholds
VERIFIED_MIN_SCORE = 80

LIKELY_MIN_SCORE = 60
REVIEW_MIN_SCORE = 35            # below this nothing is saved (status NO_MATCH)
OTHER_SIZE_REVIEW_SCORE = 40     # right product, other size (image text says 120 g, list 220 g):
                                 # kept as REVIEW_REQUIRED (user rule); an exact-size photo ranks higher
VERIFIED_MIN_VISION_CONF = 75

REPORT_EVERY = 25               # rewrite Excel every N products
