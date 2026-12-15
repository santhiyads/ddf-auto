"""Central configuration. Edit values here; nothing else needs touching."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "input" / "ddf_input.xlsx"   # columns INPUT DATE, ITEM, BARCODE, ITEM_DESC, Template (optional)
# Everything a run produces goes into ONE folder: output\images, output\templates, output\logs
# and the reports. The cache (saved searches / pages, resume state) stays in cache\.
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_FILE = OUTPUT_DIR / "product_image_results.xlsx"
TEMPLATE_REVIEW_FILE = OUTPUT_DIR / "template_review.xlsx"
STATUS_SUMMARY_FILE = OUTPUT_DIR / "status_summary.xlsx"   # per product: image found? template filled? both?
DELIVERY_DIR = BASE_DIR / "delivery"   # tools/make_delivery.py: products sorted by image / template (storage/delivery)
DELIVERY_ZIP = True                    # also a .zip of the delivery folder, to send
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
RETRY_429_WAIT = 0              # user 2026-12-10: no waiting - zeitauktion.com was waited on twice (60 s each) and
                                # refused both times. A 429 site is skipped for RETRY_429_REST_MINUTES instead.
                                # > 0: wait this long (or the site's
RETRY_429_MAX_WAIT = 60         # Retry-After, at most this) and try once more; refused again -> the site rests
RETRY_429_REST_MINUTES = 10     # a site that answered 429 is skipped this long (no waiting), then tried again
RESULTS_WAIT_SECONDS = 20
SEARCH_RETRIES = 2              # extra attempts after the first
SEARCH_RETRIES_BY_ENGINE = {"google": 1}   # Google failures were ~8 min each with 3 attempts
ENGINE_FAIL_LIMIT = 3           # this many failed searches in a row -> the engine rests (cooldown)
SEARCH_DELAY = (2.0, 4.0)       # random pause (s) before each live search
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

# ---- Language and region of every search and website: Indian English (one place for all)
SEARCH_LANGUAGE = "en-IN"       # Chrome's language + the language every website is asked for
SEARCH_COUNTRY = "IN"           # Google results for India (gl=IN)
ACCEPT_LANGUAGE = "en-IN,en;q=0.9"   # sent with every page / image download (sites then serve English)
ENGLISH_PAGES_ONLY = True       # template information pages: a page in another language is read through its
                                # English version (hreflang); none -> the page is skipped (user, 2026-12-06).
                                # Photos are not affected. False = foreign pages are used (lines translated)
ECOSIA_MARKET = "en-in"         # Ecosia region cookie set before each search; None = Ecosia chooses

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
# Short search plans (user 2026-12-15, docs/watch_search_queries_review_2026-12-15.md and
# docs/perfume_search_queries_review_2026-12-15.md): DDF category -> plan, at most SHORT_SEARCH_MAX searches,
# no quotes, shop shorthand written out or left out (query_list.short_plan_queries). Google skips the barcode
# search for them (it found almost nothing there), unless Ecosia is blocked.
#   watch:   barcode -> '<code> site:<brand site>' -> '<BRAND> <code>' -> one clean name search
#   perfume: barcode -> '<name> site:<brand site>' -> '<BRAND> <name> <type> <size>' -> '<BRAND> <code>'
#            (a perfume's code is mostly a supplier number no shop prints: the name leads)
#   code:    barcode -> '<code> site:<brand site>' -> '<BRAND> <code>' -> one clean name search: products whose code
#            shops print (docs/search_queries_92_templates_2026-12-15.md, group A: jewellery 100%, pens, electronics)
SHORT_SEARCH_PLANS = {"Traditional watches": "watch", "Fragrance products": "perfume",
                      **{c: "code" for c in (
                          "Jewellery", "Writing instruments", "Mobile phone protection, stands and stylus",
                          "Mobile phones and tablets", "Smart wearables and activity trackers", "Audio and wireless devices",
                          "Power adapters and chargers", "Laptops", "Personal-care electrical devices", "Oral-care devices",
                          "Bags and luggage", "Video game consoles", "Digital and surveillance cameras",
                          "Toys, board games and puzzles", "Camera batteries and chargers", "Computer input peripherals",
                          "Watch straps and bands", "Camera accessories and support", "Digital storage",
                          "Multimedia projectors", "Portable game console accessories", "GPS navigation devices",
                          "Swimming goggles and masks", "Vehicle magnets")},
#   name:    barcode -> '<name> site:<brand site>' -> '<BRAND> <name> <shade / size>' -> '<BRAND> <code>': products whose
#            code is a supplier number (group B: cosmetics 0-33% on pages, skincare, food); cosmetics: the shade name
                      **{c: "name" for c in (
                          "Colour cosmetics", "Skincare, body and hair products", "Packaged food and confectionery",
                          "Shaving products and accessories", "Air fresheners")}}
SHORT_SEARCH_MAX = 4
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
GOOGLE_MAX_QUERIES_ECOSIA_DOWN = 5   # ... and when Ecosia is blocked / resting (Google is then the only engine;
                                     # 2026-12-04: 14 of 25 watches failed with Google limited to 2 queries)
GOOGLE_DIRECT_URL = True        # open google.com/search?q=... directly (typing into Google's new
GOOGLE_SEARCH_URL = f"https://www.google.com/search?hl=en&gl={SEARCH_COUNTRY}&q="   # home page often did not submit)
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
# Extra colour names (electronics/apparel) treated like the colour group above
EXTRA_COLOURS = ["STARLIGHT", "MIDNIGHT", "GRAPHITE", "OLIVE", "JADE", "MATCHA", "RASPBERRY",
                 "CHARCOAL", "TAUPE", "CREAM", "VANILLA", "PLUM", "COPPER", "TEAL", "LAVENDER",
                 "BURGUNDY", "OBSIDIAN", "GLACIER", "CORAL", "MINT", "SAND", "IVORY"]

# The brand / category word lists (brand spellings, category keywords, shorthand, region
# suffixes ...) are in src/temporary_rules.py (section 10) - hard-coded, kept together.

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
# ---- Brand site first (2026-12-04). The brand's own site is the first trusted source:
#  - the search right after the barcode is '<model code> site:<brand site>' (site known) or
#    '<brand> <model code> official site' (not known yet) - search_queries/category_search.py
#  - a brand-site page that shows our model code / barcode is ranked (and opened) first
#  - a brand site found that way but missing from OFFICIAL_SITES_FILE is added to it (column C
#    'Added' says when and from which page) - search_queries/brand_site_learning.py
BRAND_SITE_FIRST = True
BRAND_SITE_LEARN = True
# a site counts as the brand's own when its name is the brand alone or the brand + one of these
# words (tissotwatches.com, orient-watch.com) - never a shop name (watches-of-switzerland.com)
BRAND_DOMAIN_WORDS = ("", "watches", "watch", "official", "global", "group", "intl", "international",
                      "world", "usa", "us", "uk", "india", "me", "middleeast", "arabia", "time")
BRAND_DOMAIN_PREFIXES = ("the",)    # thebrand.com
BRAND_SITES_PENDING_FILE = CACHE_DIR / "brand_sites_to_add.json"   # rows waiting while the Excel file is open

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
    "Accept-Language": ACCEPT_LANGUAGE,
    "Upgrade-Insecure-Requests": "1",
}
IMAGE_HEADERS = {
    "Accept": "image/jpeg,image/png,image/webp;q=0.8,image/*;q=0.5,*/*;q=0.3",   # editable formats first; no AVIF
    "Accept-Language": ACCEPT_LANGUAGE,
}
IMAGE_FETCH_DELAY = (0.3, 1.2)  # random pause (s) before each image download
# How photos are written to output\images (user 2026-12-08: the photos are edited later, so keep
# the shop's original file when an editor can open it):
#   "editable" = a format in EDITABLE_FORMATS is saved byte-for-byte (no quality lost); any other
#                (WEBP, AVIF, GIF) is converted once to a lossless PNG;
#   "png"      = every photo a lossless PNG (EXIF rotation applied, colour profile kept);
#   "original" = the downloaded bytes untouched, whatever the format.
IMAGE_SAVE_FORMAT = "editable"
EDITABLE_FORMATS = ("JPEG", "PNG", "TIFF", "BMP")   # formats (as Pillow names them) kept as downloaded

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
# ---- Filling the templates (src/template_filling/, started by src/fill_templates.py)
TEMPLATE_HEADER_ROW = 2          # row 2 = headers, row 3 = guidance, products from row 4
TEMPLATE_HIGHLIGHT_EMPTY = "FFC7CE"   # compulsory cells left empty get this fill + a comment ("" = no highlight)
TEMPLATE_PRODUCT_ID_FROM_ITEM = False   # user 2026-12-03: Product ID stays EMPTY like the DDF samples
TEMPLATE_FRONT_IMAGE_NAME = False       # user 2026-12-03: front face image stays EMPTY like the DDF samples
TEMPLATE_DESCRIPTION_STYLE = "title"    # 'title' = clean product title in the template's order (src/template_filling/product_title.py);
                                        # 'raw' = our ITEM_DESC as it is
TEMPLATE_PROMPTS_ENABLED = True         # per-template prompt files data/template_prompts/<Template>.py
TEMPLATE_PROMPTS_DIR = None             # None = data/template_prompts   # template 'Product ID' = the input's ITEM (empty when ITEM is blank / = barcode)
TEMPLATE_STATUS = "Draft"        # red 'status' column: Draft (d) or Live (l)
TEMPLATE_TARGET_MARKETS = "World"   # red 'target markets' column: a name from the 'Country Codes' sheet (World = WOR)
TEMPLATE_OUTPUT_DIR = BASE_DIR / "output" / "templates"
TEMPLATE_WRITE_EACH_PRODUCT = True   # write the product's template file right after each product
TEMPLATE_FILL_AFTER_RUN = True  # main.py fills the templates of all searched products at the end of a
                                # run (output\templates + output\template_review.xlsx); --search-only skips it
TEMPLATES_ONLY = False          # True (or main.py --templates-only, user 2026-12-15: images frozen): per product only
                                # the search links + information pages + template filling - no photo is opened,
                                # downloaded or checked. Status TEMPLATES_ONLY; a later normal run still does its photos
# The hard-coded word lists of template filling (watch shorthand, gender / origin / country words,
# wine appellations, page-label synonyms, model guidance ...) are in src/temporary_rules.py.
PAGE_CACHE_GZIP = True           # save product pages compressed (*.html.gz, ~5-8x smaller)
# ---- Information pages per product (src/template_filling/info_pages.py): the best pages of THIS product, from
# the links the image search already found (no new search), saved as one clean record per product
INFO_COLLECT = True              # main.py collects right after each product's image search
INFO_PAGES = 5                   # pages kept per product, at most (user 2026-12-11: 3 to 5 for every template)
INFO_MAX_FETCH = 10              # pages tried per product (saved ones first, then plain HTTP)
INFO_MIN_SCORE = 2               # a page counts as 'good' with this many template facts (+ bonuses)
INFO_PAGES_BY_TEMPLATE = {}      # a template that needs another number: {"<Template>": n} (else INFO_PAGES)
INFO_PAGES_MIN = 3               # at least: fewer pages kept -> the template search's first round looks for more (one round)
INFO_MAX_FETCH_BY_TEMPLATE = {}  # {"<Template>": n} (else INFO_MAX_FETCH)
INFO_STRICT_TEMPLATES = ("Perfume & Cologne", "Foundations & Concealers")   # user 2026-12-13 (perfume: most shops refuse a download): a
# More information pages through the Groq search API (template_filling/page_finder.py, user 2026-12-14): when a
# product has fewer than INFO_PAGES_MIN pages after the cache and the photo search, Groq browser_search lists
# this product's page addresses; we download and check them ourselves and keep only pages with our barcode or
# model code. One request per product, saved (a re-run asks nothing). "groq" | "off".
INFO_PAGE_FINDER = "groq"
INFO_PAGE_FINDER_TEMPLATES = ()        # () = every template
INFO_PAGE_FINDER_URLS = 6              # addresses tried per product
# templates whose page lines are cleaned of OTHER products' codes, barcodes and brands before rules and models
# read them (user 2026-12-14: shop 'related products' were 75 of 91 lines). Not watches: a watch page's mpn /
# reference is often this watch's own reference that our description does not carry.
OTHER_PRODUCT_LINES_TEMPLATES = ("Perfume & Cologne", "Foundations & Concealers", "Eyeliner")
FOREIGN_PAGES_WITH_BARCODE = ("Perfume & Cologne", "Foundations & Concealers")   # ENGLISH_PAGES_ONLY exception (user 2026-12-14): a page in another
                                  # language that shows OUR barcode is kept for these templates (Groq reads it)
                                 # page that does not download does not use up one of the INFO_MAX_FETCH tries
                                 # (at most INFO_MAX_ATTEMPTS downloads), and a page without information (no fact,
                                 # no product text) takes no place. Watches keep the old counting.
INFO_MAX_ATTEMPTS = 20           # downloads tried per product at most (INFO_STRICT_TEMPLATES)
INFO_MIN_TEXT = 80               # a page without facts needs this many characters of product text to be kept
INFO_BRAND_SITE_BONUS = 2        # score bonus of the brand's own page (brand site = first trusted source)
# ---- Template search (template_filling/gap_search.py): compulsory cells still empty after rules +
# models -> search again in rounds with NEW queries: round 1 the brand site, then questions a person
# would ask ('what is the dial finish of the Tissot T150... watch'). New pages pass the identity gate;
# the model is asked only the cells still empty; filled cells are never emptied. Nothing is guessed.
GAP_SEARCH = True
GAP_SEARCH_TEMPLATES = ("Watches", "Perfume & Cologne", "Foundations & Concealers")   # Perfume added 2026-12-14 (user: better page sources)     # one template at a time (watches first)
GAP_SEARCH_MAX_QUERIES = 2             # queries of the first (brand site) round
GAP_SEARCH_ROUNDS = 3                   # rounds at most; each round searches with NEW queries
GAP_SEARCH_ENGINE = "browser"          # which engine each round uses (template_filling/gap_search.py):
                                        #   (2026-12-06: Ecosia / Google only - the API costs Groq tokens)
                                        #   "api"     rounds 1-3 web-search API (no browser, no robot checks)
                                        #   "browser" one round in the run's Ecosia / Google
                                        #   "both"    rounds 1-2 API (brand site, questions), round 3 the same
                                        #             questions on Ecosia (Google when Ecosia rests)
GAP_SEARCH_QUESTIONS = 4                # questions per API round (wording: temporary_rules.SEARCH_QUESTIONS)
GAP_SEARCH_BROWSER_QUESTIONS = 1        # questions on Ecosia / Google per product: ONE for all missing fields
                                        # ('<product> specifications'), or the field's own question when only one
                                        # is missing (user 2026-12-09: fewer searches = fewer robot checks)
GAP_SEARCH_RARE_COLUMNS = ("dial finish",)   # pages seldom state these: asked in round 1, but alone they
                                        # do not start more rounds (2026-12-06: Dial Finish kept 5 of 8 busy)
GAP_SEARCH_PAGES = 5                    # new pages opened (plain HTTP) per round
BRAND_PAGE_IN_BROWSER = True            # a brand page that refuses plain downloads (fossil.com 403) is opened
                                        # once in the visible Chrome (template search only); a robot check
                                        # there -> the page is skipped, never solved (2026-12-07)
BRAND_PAGE_WAIT = 4                     # seconds the brand page gets to load in Chrome
BRAND_PAGE_LOAD_TIMEOUT = 60            # page-load limit for that brand page (search pages keep PAGE_LOAD_TIMEOUT);
                                        # still loading after it: what has loaded is read
BRAND_PAGES_IN_BROWSER = 1              # brand pages opened in Chrome per product at most (English only)
INFO_BRAND_PAGE_IN_BROWSER_TEMPLATES = ("Perfume & Cologne", "Foundations & Concealers")   # info collection: a brand page of the image search
                                  # that refuses plain downloads (adidas.com 403) is opened in the visible Chrome
GAP_SEARCH_BY_NAME_TEMPLATES = ("Perfume & Cologne", "Foundations & Concealers")   # no model code: the brand-site round searches the
                                  # product name ('Vibes Happy Feels site:adidas.com') instead of skipping
# ---- Web-search API (search_engines/api_search.py): Groq's browser_search tool, the Groq keys of .env.
# Only the search's own result links are used (~1,500 tokens a search); pages are fetched + checked by us.
# (Gemini + Google Search grounding was tried 2026-12-04: not in the free tier of these keys - quota 0.)
API_SEARCH_MODEL = "openai/gpt-oss-20b"
API_SEARCH_MAX_PER_RUN = 1500
API_SEARCH_TIMEOUT = 60
TEMPLATE_FILL_STATUSES = ("DONE", "LINK_ONLY", "SEARCH_FAILED", "NO_MATCH", "NO_IMAGE_CANDIDATES",
                          "NO_SEARCH_RESULTS", "TEMPLATES_ONLY")   # templates are filled also without a photo (pages from the API)
# ---- Models for the columns rules can't fill (src/template_filling/fill_by_model.py): local first, then Groq
# The per-model numbers below (context, characters, facts, tokens, timeouts) are used through LLM_PROFILES
# further down - that block says what each model gets.
GROQ_ONLY = True                 # user 2026-12-13: TESTS use Groq only - no Gemini call at all (free or paid key):
                                 # pages, online search, marketing and translation all by Groq. False = TEMPLATE_LLM below
TEMPLATE_LLM = "groq,online" if GROQ_ONLY else "gemini,gemini-batch,online"   # user 2026-12-10 (fewer calls): the pages the gap search adds are
                                 # read by ONE gemini-batch call per TEMPLATE_BATCH_SIZE products, not per product.
                                 # Gemini (free keys, flash-lite) reads the saved pages and writes the
                                 # marketing; Groq only for the online search (its tokens go there). Fallback both ways.
                                 # Before: "groq,online". user 2026-12-08: Ollama OFF by default (qwen2.5:3b on this CPU: 19% of fields, ~130 s
                                 # a product). To use Ollama again (bigger model / GPU server): "local,groq,online",
                                 # or per run: main.py --llm local,groq,online --local-model <model> --ollama-url <url>
                                 # Was "local,groq,online": Ollama (all cached pages, chunk by chunk) -> Groq (all
                                 # cached pages) -> template search (both read the new pages) -> "online" =
                                 # the web with evidence (template_filling/online_answer.py, ONLINE_ANSWER_PROVIDER).
                                 # "gemini-batch" (the Gemini call on the cached pages) can still be added.
                                 # Before (2026-12-07): "local,gemini-batch" - Ollama first per product, then Gemini;
                                 # order of models to ask; "local" / "groq" / "local,groq" / "" (rules only).
                                 # "gemini-batch" = what rules + search leave empty goes to ONE Gemini call per
                                 # TEMPLATE_BATCH_SIZE products. No Ollama (2026-12-06): qwen2.5:3b gave 0 checked
                                 # values on 39 watches - "local,gemini-batch" asks it first again
TRANSLATE_SOURCES = True        # non-English source lines (Arabic, German, Indonesian ...) are translated into
                                 # English by Groq before a model reads them (template_filling/translate_sources.py)
TRANSLATE_MAX_CHARS = 3000      # characters of not-yet-translated lines sent per product (one Groq call)
TEMPLATE_LLM_LOCAL_URL = None    # Ollama server for template filling; None = OLLAMA_URL (this PC). Another server,
                                 # e.g. "http://192.168.1.20:11434" (per run: --ollama-url). Pick a model that server
                                 # has (ollama list there). Bigger model / GPU: raise LLM_PROFILES["local"]
                                 # chunk_chars (e.g. 12000), fields_per_call (0 = all) and TEMPLATE_LLM_LOCAL_CTX (16384).
TEMPLATE_LLM_LOCAL_MODEL = "qwen2.5:3b"  # text model for filling (the vision model took ~2 min per product); None = OLLAMA_MODEL; a text model is faster, e.g. "qwen2.5:3b"
TEMPLATE_LLM_LOCAL_CTX = 4096    # context for this call only (page facts + fields)
TEMPLATE_LLM_LOCAL_TIMEOUT = 240
TEMPLATE_LLM_GROQ_CHARS = 9000
TEMPLATE_LLM_MAX_CHOICES = 40    # code lists up to this size are given to the model as allowed values
TEMPLATE_LLM_MAX_FACTS = 15      # page facts per page when no model profile gives facts_per_page
TEMPLATE_LLM_DESC_CHARS = 350    # page description given to a model ...
TEMPLATE_LLM_DESC_CHARS_MARKETING = 900   # ... longer when the Product Marketing column is asked
TEMPLATE_MAX_PAGES = 6           # saved pages of a product read for its template (besides its info record)
GROQ_MODEL = "openai/gpt-oss-120b"   # key in .env as GROQ_API_KEY (never in this file); cheaper: openai/gpt-oss-20b
GROQ_REASONING = "low"          # gpt-oss models think first: low = fewer tokens, lower cost
GROQ_TIMEOUT = 60
GROQ_MAX_CALLS_PER_RUN = 300     # guard: Groq calls per run PER KEY (one call per product that still has gaps)
# More keys: add GROQ_API_KEY_2=gsk_..., GROQ_API_KEY_3=... to .env ('key2=' works too). A key at its daily
# limit is set aside and the next one used. Groq limits are per ACCOUNT: keys of one account share them.
# ---- Optional (not coloured) template columns: filled too, from the same checked sources.
TEMPLATE_FILL_OPTIONAL = True
TEMPLATE_LLM_OPTIONAL_MAX = 6
# Groq is asked for EVERY empty column the template may take (compulsory + optional), in ONE call
# per product - the fewest requests. Free-tier limits count tokens, so the long extra marketing
# texts are not asked (Product Marketing still is). The local model keeps the short list
# TEMPLATE_LLM_OPTIONAL (src/temporary_rules.py), at most TEMPLATE_LLM_OPTIONAL_MAX of them.
TEMPLATE_LLM_ASK_ALL = True
# Prompt log: every prompt sent to local / Groq / Gemini and its answer, one .txt per call plus
# prompts_index.csv, in output/logs/prompts/<run date_time>/ (key values are never written)
TEMPLATE_PROMPT_LOG = True
# Token savers for Groq / Gemini: an OPTIONAL column is asked only when the page text mentions it, and one
# prompt never exceeds this many tokens (optional columns are dropped first; compulsory ones never)
TEMPLATE_ASK_ONLY_MENTIONED = True
TEMPLATE_PROMPT_MAX_TOKENS = 2500
TEMPLATE_PROMPT_LOG_DIR = None      # None = LOG_DIR \ prompts (output\logs\prompts)
TEMPLATE_LLM_GROQ_MAX_FACTS = 40   # page facts per page given to Groq (the local model: TEMPLATE_LLM_MAX_FACTS)
GROQ_MAX_COMPLETION_TOKENS = 4000
# Gemini = Groq's BACKUP: when every Groq key is used up for the day (or Groq fails), the same single
# request goes to Gemini - never both for one product (no double tokens). Key in .env as
# GEMINI_API_KEY=... (more: GEMINI_API_KEY_2 ...). Template filling only, same quote checks.
TEMPLATE_LLM_FALLBACK = ({"gemini": "groq"} if GROQ_ONLY      # a model used up / failing -> the other one
                         else {"groq": "gemini", "gemini": "groq"})
GEMINI_MODEL = "gemini-3.8-flash"    # Google retired 2.5-flash for new users (2026-12)
GEMINI_MODELS_BACKUP = ["gemini-3.5-flash", "gemini-3.5-flash-lite"]   # tried in order when a model is busy (503) or silent
GEMINI_MAX_CALLS_PER_RUN = 300       # per key
GEMINI_MAX_OUTPUT_TOKENS = 4000
GEMINI_TIMEOUT = 90
# ---- Tokens, cost and the PAID key's hard limit (template_filling/usage_ledger.py; user 2026-12-11)
# Every fresh call -> output\logs\token_usage.csv (tokens in / cached / out / thinking, searches, USD, INR);
# per product -> output\logs\token_cost_per_product.csv; tools\api_spend.py --show / --reset.
GEMINI_PAID_KEY_NAMES = ["GEMINI_PAID_API_KEY", "paid_gkey"]   # the .env name(s) of the paid Google key (any case); other Google keys are free
GEMINI_KEY_ORDER = "free_first"      # free_first: free keys, the paid key when they are used up | paid_first | paid_only
PAID_SPEND_LIMIT_INR = 150           # HARD limit of the paid key: no paid call when spent + the call's worst case passes it
USD_TO_INR = 90.0                    # check the rate; the cost log converts with it
# USD per 1M tokens, from ai.google.dev/gemini-api/docs/pricing (checked 2026-12-11, standard paid tier).
# Thinking tokens are billed as output. A model missing here is never called with the paid key.
MODEL_PRICES_USD_PER_M = {
    "gemini-3.5-flash-lite": {"in": 0.30, "cached": 0.03, "out": 2.50},
    "gemini-3.5-flash": {"in": 1.50, "cached": 0.15, "out": 9.00},
}
ESTIMATE_PAID_MODEL = "gemini-3.5-flash-lite"   # tests on free keys / Groq: their tokens priced as this paid model
                                               # (token_usage.csv COST IF PAID INR, user 2026-12-14)
SEARCH_PRICE_USD_PER_1000 = 14.0     # Grounding with Google Search, counted for every request (5,000 a month are free)
API_SPEND_FILE = None                # None = CACHE_DIR \ api_spend.json (the paid spend since the last reset)
GEMINI_VERBOSE = True                # one console line per Google call: tokens, Rs this call, run, left of the limit
# ---- One approach per model (template_filling/llm_profiles.py): each model gets what it can handle.
# A small local model reads a SHORT, focused list (few fields per call, only the lines about them);
# Groq / Gemini read everything in one call. Change a model's behaviour here, nowhere else.
#   fields_per_call   0 = all empty fields in one call; n = batches of n fields
#   source_chars      most characters of numbered source lines per call (a ceiling, not a target)
#   facts_per_page    page facts per page (only facts whose label is about an asked field)
#   only_field_lines  description sentences only when they mention an asked field (small models)
#   chunk_chars       >0 = ALL the sources, in chunks of this size, one after another (small model with a
#                     short context; fill_by_model.source_chunks); each chunk is asked only the fields it names
#   max_calls         most calls per product in chunk mode (0 = no limit)
#   all_lines         every fact of every page (not only those about the asked fields); description_chars
#                     = how much of each page's description (None = TEMPLATE_LLM_DESC_CHARS)
#   prompt_max_tokens most prompt tokens (optional fields dropped above it); None = TEMPLATE_PROMPT_MAX_TOKENS
#   examples          learned examples of correct answers (never from the same product)
#   model             None = TEMPLATE_LLM_LOCAL_MODEL (else OLLAMA_MODEL) / GROQ_MODEL / GEMINI_MODEL
#   system_prompt     file in data/prompt/common/
LLM_PROFILES = {
    "local": {"model": None, "num_ctx": TEMPLATE_LLM_LOCAL_CTX,
              "fields_per_call": 6, "source_chars": 2500, "facts_per_page": 10, "only_field_lines": True,
              "chunk_chars": 3000, "max_calls": 8,   # user 2026-12-08: read ALL cached sources, chunk by chunk
              "examples": 2, "max_answer_tokens": 400, "temperature": 0, "reasoning": None,
              "timeout": TEMPLATE_LLM_LOCAL_TIMEOUT, "system_prompt": "system_ollama.txt"},
    # Groq reads ALL the cached sources in one call (user 2026-12-08): every fact, no field filter. 16,000
    # characters = ~4,000 tokens, inside the free per-minute token limit of gpt-oss-120b with the prompt.
    "groq": {"model": None, "num_ctx": None, "prompt_max_tokens": 7000, "all_lines": True, "description_chars": 2000,
             "fields_per_call": 0, "source_chars": 16000, "facts_per_page": 200,
             "only_field_lines": False, "examples": 4, "max_answer_tokens": GROQ_MAX_COMPLETION_TOKENS,
             "temperature": 0, "reasoning": GROQ_REASONING, "timeout": GROQ_TIMEOUT, "system_prompt": "common_system_prompt.txt"},
    # per product (--llm gemini): flash-lite, no thinking - 10 delivered watches 2026-12-10: 162 cells equal to the
    # client in 150 s; gemini-3.8-flash 160 in 1515 s (its thinking cut one answer off); Groq 149
    "gemini": {"model": "gemini-3.5-flash-lite", "num_ctx": None,
               "fields_per_call": 0, "source_chars": TEMPLATE_LLM_GROQ_CHARS, "facts_per_page": TEMPLATE_LLM_GROQ_MAX_FACTS,
               "only_field_lines": False, "examples": 4, "max_answer_tokens": GEMINI_MAX_OUTPUT_TOKENS,
               "temperature": 0, "reasoning": None, "timeout": GEMINI_TIMEOUT, "system_prompt": "common_system_prompt.txt"},
    # online answers with evidence (template_filling/online_answer.py): a web-search model, JSON in its text
    "online_groq": {"model": "openai/gpt-oss-120b", "max_answer_tokens": 4000, "reasoning": "low",
                    "timeout": 180, "system_prompt": "online_groq_system.txt"},
    # the page finder (template_filling/page_finder.py): page ADDRESSES only, no page opened. The small model
    # (5-perfume test 2026-12-14: ~7.5k tokens a request, vs 38k-92k for gpt-oss-120b, which also refused the
    # short request); its own daily limit at Groq. User target: under Rs 1 a product if it were paid.
    "finder_groq": {"model": "openai/gpt-oss-20b", "max_answer_tokens": 2000, "reasoning": "low",
                    "timeout": 120, "system_prompt": "finder_groq_system.txt"},
    "online_gemini": {"model": "gemini-3.5-flash", "max_answer_tokens": 8000, "reasoning": None,
                      "timeout": 240, "system_prompt": "online_gemini_system.txt"},
    # one Gemini call for a GROUP of products (template_filling/batch_fill.py): same sources per product,
    # a long answer (all products' fields) and more time
    "gemini_batch": {"model": "gemini-3.5-flash-lite",   # fastest, no thinking (2026-12-06 run: 11 s
                     # for 7 watches; 3.8-flash timed out, 3.5-flash thought 11k tokens and was cut off)
                     "num_ctx": None,
                     "fields_per_call": 0, "source_chars": TEMPLATE_LLM_GROQ_CHARS,
                     "facts_per_page": TEMPLATE_LLM_GROQ_MAX_FACTS, "only_field_lines": False, "examples": 0,
                     "max_answer_tokens": 16000, "temperature": 0, "reasoning": None, "timeout": 180,
                     "system_prompt": "system_gemini_batch.txt"},
}
# ---- Online answers with evidence (template_filling/online_answer.py), TEMPLATE_LLM "...,online":
# what the cache and the template search could not fill is asked on the web; every answer must give the
# page URL + the exact sentence, and is used only when we open that page and find both (this product,
# sentence stating the value). The provider is ASKED at the start of every run (main.py / fill_templates.py
# --online groq|gemini|off; the UI has a choice); this is the default when nobody is asked (no terminal).
ONLINE_ANSWER_PROVIDER = "groq"   # "groq" = Groq browser_search (free keys), one request per product;
                                  # "gemini" = Gemini + Google Search (needs a PAID key - the 5 keys of .env
                                  # refused it on 2026-12-08), ONLINE_BATCH_SIZE products a request; "off"
ONLINE_MAX_PAGES = 2              # pages the online search is asked to open per product (each page it reads is
                                  # ~8-10k input tokens: 3-4 pages cost ~36k a product on 2026-12-10); 0 = no limit
ONLINE_BATCH_SIZE = 5             # products per Gemini request
ONLINE_MAX_SEARCHES_COUNTED = 5   # paid-limit check: Google Search requests one online request may make, at most
ONLINE_TOOL_TOKENS_WORST = 20000   # paid-limit check: input tokens the Google Search results may add to one
                                  # online request (billed as input, unknown before the answer; review 2026-12-13)
ONLINE_MAX_OPTIONS = 40           # a code field shows its options only when there are at most this many
# ---- Gemini batch (template_filling/batch_fill.py): TEMPLATE_LLM "...,gemini-batch" = no model call per
# product for what is left; the products are collected and ONE Gemini call answers all their missing fields
# (each answer checked against that product's own source lines, as always).
TEMPLATE_BATCH_SIZE = 10             # products per Gemini call (15 cut the answer off on 2026-12-06)
TEMPLATE_BATCH_MAX_CHARS = 60000     # source characters per call at most (~15k tokens): a bigger group is split
TEMPLATE_BATCH_FALLBACK = "groq"     # Gemini failed (quota / busy / broken answer): these products ask Groq,
                                     # one call each ("" = leave them for the next run)
LLM_PROMPTS_DIR = BASE_DIR / "data" / "prompt" / "common"   # every system prompt (user 2026-12-11: one place)
# The user's prompt folder (user 2026-12-09): common/common_system_prompt.txt + per template
# <Template>/field_aware.txt and domain_knowledge.txt ('[Field] fact', only the asked fields' lines are sent).
# Used by the model profiles listed here; () = the old prompts only. A template with no folder keeps its old texts.
PROMPT_FOLDER = BASE_DIR / "data" / "prompt"
# The user's prompt library (web research per template, all 92): its field definitions + knowledge are used for
# every template without its own file in PROMPT_FOLDER (template_filling/prompt_folder.py). None = off.
PROMPT_LIBRARY = BASE_DIR / "data" / "DDF_92_Template_Prompt_Library_V1"
PROMPT_LIBRARY_SKIP = ("country of origin", "Product Marketing")   # country = the brand HQ rule; marketing is written
# page labels from the library's research that are too general to name one field (section headers): never used
PROMPT_LIBRARY_LABEL_STOP = ("description", "specifications", "specs", "specification", "technical specification",
                             "relevant technical specification", "specification or label", "details", "product details",
                             "title", "product type", "type", "features", "highlights", "packaging label", "pack label",
                             "label", "size", "model", "reference", "contains", "per serving", "nutrition facts",
                             "per 100 g ml", "daily value", "dimensions", "product benefits", "colour", "color",
                             "material", "range", "collection", "duration", "strength", "routine")
PROMPT_MAX_FIELDS_PER_CALL = 40   # a template asking more fields (food: 127) is split into calls of this many
PROMPT_FOLDER_PROFILES = ("groq", "gemini", "local", "gemini_batch")   # each model its own system prompt (user 2026-12-09):
# common/system_<profile>.txt (system_ollama.txt for "local"), else common_system_prompt.txt for Groq and the
# model's own data/llm_prompts file for the others. The local model gets SHORT field definitions and at most
# PROMPT_FOLDER_LOCAL_FACTS knowledge lines (a 7B model, small context); Groq / Gemini get them in full.
PROMPT_FOLDER_LOCAL_FACTS = 4
PROMPT_FOLDER_LOCAL_CHARS = 90       # a definition / knowledge line for the local model is cut to this length
# Product Marketing WRITTEN from the verified values + page texts (user 2026-12-09), last step per product
# (template_filling/write_marketing.py). "groq" = one Groq call per product; "" = off (the copied page text stays).
MARKETING_GROUP_SIZE = 10          # Gemini writes this many products' texts in ONE call (user 2026-12-10: fewer
                                   # calls; each text is still checked alone). 1 = one call per product
MARKETING_WRITER = "gemini,groq"   # the models that may write it, in order: the first one in this run's models
                                   # writes (failing: its TEMPLATE_LLM_FALLBACK); "" = off
# columns only the writer fills (user 2026-12-09): never copied from a page, never asked in the extraction,
# the template search or the online step; empty when the writer cannot write them (with MARKETING_WRITER on)
WRITTEN_COLUMNS = ("product marketing",)
# set by main.py --run-id (the web app's run): each filled product is kept in the cache under this id, so
# the web server shows it instead of filling it a second time ("" = a terminal run, nothing kept)
RESULT_RUN_ID = ""
MARKETING_RULES_FILE = PROMPT_FOLDER / "common" / "marketing_sentences"   # the writer's rules (system prompt)
MARKETING_SOURCE_CHARS = 4000        # page description text given to the writer (brand site first)
MARKETING_MAX_CHARS = 700            # a longer written text is not used
# The web app (src/web_api.py, START_WEB.bat). 127.0.0.1 = this PC only; "0.0.0.0" opens it to the network
# (only on a trusted network: the app has no login yet). Streamlit (START.bat) keeps port 8501.
WEB_HOST = "127.0.0.1"
WEB_WRITE_EVERY = 5                  # the web run writes its output files every N products (and at the end)
WEB_PORT = 8600
# ---- Template from the DESCRIPTION, for input rows with no (or an empty) Template label, e.g.
# input\products.xlsx. A filled Template label always wins. Rules are tried in order (specific
# before general); the first that matches gives the template. (template file, regex on the upper-
# case description, rule categories it may apply to (categories.category_of) or None = any).
# No rule = no template (NO_TEMPLATE): a wrong template is worse than none (wrong columns and
# category id). Clothing (Lacoste polos ...) has no DDF template at all.
TEMPLATE_FROM_DESCRIPTION = True
# TEMPLATE_DESC_RULES (description -> template file): src/temporary_rules.py (section 11)
# Category search: rule-based (no LLM), one rule block per category in DDF_RULES_FILE, written
# from the prompts in data/CATEGORY_SEARCH_QUERY_PROMPTS.py. Order for every product:
#   1. barcode  2. category queries (search_queries/category_search.category_queries):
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
# Template labels of the input -> DDF category (TEMPLATE_ALIASES), template file aliases and the
# description rules (TEMPLATE_DESC_RULES) are in src/temporary_rules.py (section 11).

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
# ---- More photos, HD only (2026-12-04, image_search/page_scan.py)
HD_MIN_LONG_SIDE = 800          # HD = the LONGER side >= this (watch photos are tall: 439x1000 is sharp)
NO_AI_ON_SMALL_IMAGES = True    # a photo below HD is checked only by the free rules (code / barcode in its name or
                                # card), never by the text judge or the vision model - with HD_ONLY it is not saved
HD_ONLY = True                  # photo files only when HD (HD_MIN_LONG_SIDE); smaller proven photos
                                # are kept as links (report column LOW_RES_LINKS); no HD photo at all ->
                                # status LINK_ONLY (the search goes on; tried again next run)
WATERMARK_CHECK = False         # vision check of the final main photo for a watermark (Ollama vision, ~30-120 s a
                                # photo): a watermarked main photo is replaced by a clean HD photo of the product
WATERMARK_MAX_CHECKS = 3        # photos checked at most per product (main first)
WATERMARKED_FOLDER = "watermarked"   # images/<this>/<NAME>/: copies of the watermarked photos, for the user
MIN_HD_PHOTOS = 2               # fewer HD photos than this after the result pages: ...
MORE_PHOTO_SEARCHES = 2         # ... up to N more searches for photos: name + barcode first, no site: / DDF number queries (page_scan.photo_search_queries; 2 since 2026-12-11; each search risks a robot check)
PHOTO_TARGET = 4                # different HD photos wanted per product ...
EXTRA_PHOTO_PAGES = 3           # ... from up to N more result pages that prove the product (code / barcode
                                # on the page, no other variant / size / barcode); no extra AI calls

# ---- Verification thresholds
VERIFIED_MIN_SCORE = 80

LIKELY_MIN_SCORE = 60
REVIEW_MIN_SCORE = 35            # below this nothing is saved (status NO_MATCH)
OTHER_SIZE_REVIEW_SCORE = 40     # right product, other size (image text says 120 g, list 220 g):
                                 # kept as REVIEW_REQUIRED (user rule); an exact-size photo ranks higher
VERIFIED_MIN_VISION_CONF = 75

REPORT_EVERY = 25               # rewrite Excel every N products
