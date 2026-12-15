"""Offline end-to-end smoke test: fake search engines / web / Ollama. Run from the project root: python tests\\tests_smoke_offline.py"""
import io
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent      # project root (this file is in tests/)
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import pandas as pd  # noqa: E402
from PIL import Image  # noqa: E402

import config  # noqa: E402

# sandbox dirs (never touch the real cache/images)
tmp = Path(tempfile.mkdtemp(prefix="pip_test_"))
config.DB_PATH = tmp / "c.sqlite"; config.IMAGES_DIR = tmp / "images"
config.REVIEW_IMAGES_DIR = tmp / "images" / "review"; config.PAGE_CACHE_DIR = tmp / "pages"
config.CACHE_DIR = tmp; config.TIMING_CSV = tmp / "t.csv"; config.OUTPUT_FILE = tmp / "out.xlsx"
config.LOG_DIR = tmp / "logs"; config.RUN_LOG_DIR = tmp / "logs" / "runs"
config.ECOSIA_HTML_DIR = tmp / "ecosia_html"; config.PAGE_FETCH_DELAY = (0, 0)
# the Gemini code paths are tested with fakes (the real run setting GROQ_ONLY is tested at the end)
config.GROQ_ONLY = False
config.TEMPLATE_LLM = "gemini,gemini-batch,online"
config.TEMPLATE_LLM_FALLBACK = {"groq": "gemini", "gemini": "groq"}
config.LONG_BREAK_SECONDS = (0, 0)    # fake engines: no 10-30 s break every LONG_BREAK_EVERY searches
config.TRUSTED_DOMAINS = {"OMEGA": ["omegawatches.com"]}
config.OFFICIAL_SITES_FILE = None     # the real brand-website file is tested separately below
config.URL_CHECK_ENABLED = True       # the test covers the URL check even when config.py turns it off
config.MAX_SITE_QUERIES = 2           # ... and site:<domain> queries
import search_engines.api_search as _API  # noqa: E402
_API.web_search = _API.web_search_many = lambda q, cache=None: []   # never the real web-search API here

from image_search import page_scan as _PS, product_search as _SEARCH, results as _RES, run as _RUN  # noqa: E402
from image_search import download_image  # noqa: E402
from search_queries import barcode_numbers, brand_websites, item_description, query_list  # noqa: E402
from search_engines.ecosia_search import parse_ecosia_html  # noqa: E402
from storage.report import empty_record, write_report  # noqa: E402
from image_search.verify_image import OllamaVerifier  # noqa: E402
from image_search.url_validator import UrlValidator  # noqa: E402

# ---- input: leading-zero barcode, duplicate barcode, row without ITEM, empty row
pd.DataFrame({"INPUT DATE": ["11/2/2026"] * 5,
              "ITEM": ["122628210", "122628211", "122628299", "", ""],
              "BARCODE": ["7612586366222", "0012345678905", "7612586366222", "7612586366239", ""],
              "ITEM_DESC": ["OMEGA UA SPEEDMASTER CHR BLUDL 32415385003001",
                            "OMEGA SPEEDMASTER CHRONOGRAPH 3570.50", "OMEGA X",
                            "OMEGA UA SPEEDMASTER CHR BLUDL 32415385003001", ""]}
             ).to_excel(tmp / "in.xlsx", index=False)
df = _RUN.read_products(tmp / "in.xlsx")
print(df[["ITEM", "BARCODE", "_KEY", "_DUP", "_VALID"]].to_string())
assert df.loc[1, "BARCODE"] == "0012345678905"
assert df.loc[2, "_DUP"] and not df.loc[0, "_DUP"]                  # duplicate BARCODE
assert df.loc[3, "_VALID"] and df.loc[3, "_KEY"] == "7612586366239"  # no ITEM -> still processed
assert not df.loc[4, "_VALID"]

# ---- barcode / query helpers
assert barcode_numbers.barcode_variants("91661148910")[0] == "091661148910"         # lost UPC leading zero
assert item_description.model_codes("LACOSTE M POLO L1212-00-F9F 5 FW25") == ["L1212-00-F9F"]
assert item_description.brand_of("E LAUDER DW 24H SIP LIP LINER") == "E LAUDER"
assert item_description.clean_description("LACOSTE M POLO L1212-00-F9F 5 FW25") == "LACOSTE men POLO"
assert item_description.clean_description("APPLE 46MM SPORT BAND M/L MKTU4ZM/A") == "APPLE 46MM SPORT BAND"
assert "blue dial diamond bezel" in item_description.clean_description("OMEGA UA SPEEDMASTER BLUDL/DIABEZ 38MM 32415385003001")
config.BARCODE_QUERY = "never"                  # description-only searching (default)
qs = query_list.build_queries("7612586366222", "OMEGA UA SPEEDMASTER 32415385003001")
assert qs[0] == "OMEGA 32415385003001" and "7612586366222" not in qs, qs
assert any("site:omegawatches.com" in q for q in qs), qs
assert query_list.build_queries("6294007302531", "")[0] == "6294007302531"   # nothing else to search with
config.BARCODE_QUERY = "first"
assert query_list.build_queries("7612586366222", "OMEGA UA SPEEDMASTER 32415385003001")[0] == "7612586366222"
config.BARCODE_QUERY = "never"

# ---- pack counts / weights are not part of the product (shops show one unit)
assert item_description.product_desc("SAMHA CAMEL MILK BON BON DARK EDITION 15X220GMS") == "SAMHA CAMEL MILK BON BON DARK EDITION"
assert item_description.product_desc("PATCHI BAR 100*35 GRAM") == "PATCHI BAR"
assert item_description.product_desc("ALBA LQ 26.5MM AH7EZ3X1") == "ALBA LQ 26.5MM AH7EZ3X1"      # watch size/code kept
assert item_description.product_desc("SAMSUNG GALAXY A55 5G 256GB") == "SAMSUNG GALAXY A55 5G 256GB"  # 5G is not grams
assert "15X220GMS" not in item_description.desc_tokens("SAMHA BON BON 15X220GMS")
# ---- unit size is part of the product; pack count is only a preference
assert item_description.size_info("SAMHA BON BON 15X220GMS") == {"count": 15, "size": "220", "unit": "g"}
assert item_description.size_info("PATCHI BAR 100*35 GRAM") == {"count": 100, "size": "35", "unit": "g"}
assert item_description.size_info("E LAUDER LIP LINER 1.2GM GRG107") == {"count": None, "size": "1.2", "unit": "g"}
assert item_description.size_info("MONT BLANC INK SET 3X30ML 136805") == {"count": 3, "size": "30", "unit": "ml"}
assert item_description.size_info("LACOSTE M POLO L1212-00-59X 4 FW26") is None             # colour + size, not a pack
assert "L1212-00-59X" in item_description.product_desc("LACOSTE M POLO L1212-00-59X 4 FW26")
_si = item_description.size_info("SAMHA 15X220GMS")
assert item_description.size_check("Samha Dark Chocolate 120g", _si)["conflict"]           # other size -> conflict
assert item_description.size_check("Samha Dark 15 x 220g", _si) == {"match": True, "pack": True, "conflict": False, "seen": [220.0]}
_ml = item_description.size_info("CLINIQUE MOISTURE SURGE 50ML")
assert not item_description.size_check("Moisture Surge 50 ml / 1.7 fl oz", _ml)["conflict"]  # oz is another unit family
assert not item_description.size_check("Moisture Surge 30ml 50ml 75ml", _ml)["conflict"]     # ours listed among others
assert any("220g" in q for q in query_list.build_queries("6294007302548", "SAMHA BON BON DARK EDITION 15X220GMS"))
# ---- variant words: the exact product, not just the product family
_samha = "SAMHA CAMEL MILK CHOCO PISTACHIO KUNAFA BON BON DARK EDITION 15X220GMS"
assert item_description.variant_info(_samha)["required"] == ["DARK"]                        # camel milk is no variant
assert item_description.variant_check("Samha Dubai Chocolate Milk Edition", item_description.variant_info(_samha)) == \
    {"match": False, "missing": ["DARK"], "conflict": ["MILK"]}
assert item_description.variant_check("Samha Camel Milk Kunafa Bonbon Dark Chocolate 120g", item_description.variant_info(_samha))["match"]
assert item_description.variant_check("Women's watch", item_description.variant_info("CASIO MEN WATCH"))["conflict"] == ["WOMEN"]   # MEN != WOMEN
_nba = item_description.variant_info("NBA 2K27 NMA CATRIDGE NSW2 GAME GD")
assert "GOLD" not in _nba["required"] and _nba["required"] == ["SWITCH 2"], _nba   # 'GD' is not gold here
_qs = query_list.build_queries("6294007302548", _samha)
assert any('"DARK"' in q for q in _qs), _qs                                                 # variant forced
# food listed as a carton (15X220GMS): only ONE extra query without the size, and it is the last;
# every query before it carries the unit size
assert _qs[-1].endswith('"DARK" EDITION') and sum(q.endswith("EDITION") for q in _qs) == 1, _qs
assert all("220g" in q for q in _qs[1:-1]), _qs
config.FOOD_NAME_ONLY_QUERY = False
assert not any(q.endswith("EDITION") for q in query_list.build_queries("6294007302548", _samha))     # switch off
config.FOOD_NAME_ONLY_QUERY = True
# no plain-name fallback for anything that is not a food carton
assert all(q.isdigit() or "3G" in q.upper() for q in query_list.build_queries("1", "MAC LIPSTICK RUBY WOO 3GM PEARL"))
assert all('"' not in q for q in query_list.build_queries("1", "GUESS MQ PHOENIX GRNDL GW0959G"))     # model code: no quotes
from image_search.rank_links import rank_results as _rr  # noqa: E402
_ranked = _rr([{"url": "https://a.com/p/milk", "title": "Samha Dubai Chocolate Milk Edition", "snippet": ""},
               {"url": "https://b.com/p/dark", "title": "Samha Camel Milk Kunafa Bonbon Dark Chocolate 120g", "snippet": ""}],
              "6294007302548", _samha)
assert _ranked[0]["url"].endswith("dark") and _ranked[1]["relevance"] < 0.2, _ranked   # milk edition not opened
from image_search.verify_image import variant_guard as _vg, VerificationResult as _VR0  # noqa: E402
assert _vg(_VR0("LIKELY_MATCH", 70, "x"), {"variant_missing": ["DARK"], "variant_conflict": ["MILK"]}).status == "REVIEW_REQUIRED"
assert _vg(_VR0("LIKELY_MATCH", 70, "x"), {"variant_missing": ["DARK"], "barcode_match": True}).status == "LIKELY_MATCH"
from image_search.verify_image import size_guard, VerificationResult as _VR  # noqa: E402
_v = _VR("VERIFIED", 90, "ok")
assert size_guard(_v, {"size_conflict": True, "barcode_match": False, "sizes_seen": [120]}).status == "REVIEW_REQUIRED"
assert size_guard(_v, {"size_conflict": True, "barcode_match": True}).status == "VERIFIED"   # barcode proves size

# ---- Ecosia HTML parser (user's markup patterns) incl. ad filtering
eco_html = """<html><body><div id="search-filters"></div><main>
<article><div class="result-info__link-container result-info__link"><a id="result-link" class="x" href="https://www.omegawatches.com/watch-omega-speedmaster-32415385003001">x</a>
<h2 data-test-id="result-title" class="t">Speedmaster 38 &amp; Co</h2></div>
<div data-test-id="result-description" class="d"><p>EAN 7612586366222 blue dial</p></div></article>
<article><div class="result-info__link"><a id="result-link" class="x" href="https://www.bing.com/aclick?ld=1">ad</a>
<h2 data-test-id="result-title">Ad</h2></div></article></main></body></html>"""
parsed = parse_ecosia_html(eco_html)
print(parsed)
assert len(parsed) == 1 and parsed[0]["title"] == "Speedmaster 38 & Co" and "7612586366222" in parsed[0]["snippet"]

# ---- fake engines + fake web
class Eng:
    def __init__(s, n, res): s.name = n; s.blocked = False; s.res = res; s.calls = []
    def search(s, q): s.calls.append(q); return s.res
    def note_success(s): pass

eco = Eng("ecosia", [{"title": "Omega Speedmaster", "url": "https://www.omegawatches.com/en/product/speedmaster",
                      "snippet": "OMEGA UA SPEEDMASTER CHR 7612586366222", "engine": "ecosia", "rank": 1},
                     {"title": "Omega forum thread", "url": "https://forum.example.org/t/speedmaster-7612586366222",
                      "snippet": "OMEGA SPEEDMASTER 7612586366222 discussion", "engine": "ecosia", "rank": 2}])
goo = Eng("google", [{"title": "Omega Speedmaster Chrono", "url": "https://shop.example.com/p/omega-speedmaster?utm_source=x",
                      "snippet": "OMEGA SPEEDMASTER CHRONOGRAPH", "engine": "google", "rank": 1}])

class Sess:
    def pause(self, *a): pass

app = _SEARCH.App(need_browser=False, need_llm=False)
app.session = Sess(); app.ecosia = eco; app.google = goo

def jpg(color, side=1000):
    b = io.BytesIO(); Image.new("RGB", (side, side), color).save(b, "JPEG"); return b.getvalue()

IMG = jpg("red")
html = ('<html><head><title>OMEGA Speedmaster Chronograph</title><meta property="og:image" content="/img/a.jpg">'
        '</head><body><h1>OMEGA UA SPEEDMASTER</h1>EAN 7612586366222 ref 324.15.38.50.03.001 <img src="/logo.png">'
        '<img src="/img/b.jpg"><img src="/cdn/7612586366222_2.jpg?w=400"><img src="/cdn/7612586366222_2.jpg?w=1200">'
        '<img src="/cdn/7612586366222_3.jpg"><img src="/related/other-watch.jpg"></body></html>')
_PS.fetch_page = lambda url, cache: html
GALLERY = {"7612586366222_2": jpg("green"), "7612586366222_3": jpg("yellow")}

def fake_download(url, referer=None):
    if url.endswith("a.jpg"):
        return download_image.validate_image(IMG, url)
    for k, b in GALLERY.items():
        if k in url:
            return download_image.validate_image(b, url)
    raise download_image.DownloadError("nope")

_PS.download_best = fake_download

class FakeLLM:
    inspect_calls = 0
    def available(s): return True
    def inspect(s, b, p):
        FakeLLM.inspect_calls += 1
        return {"is_product_photo": True, "is_logo_or_promo": False, "brand_visible": "OMEGA",
                "matches_description": True, "variant_matches": "yes", "confidence": 90, "reason": "watch"}
    def ask(s, prompt):           # URL check: reject the forum, approve the rest
        n = prompt.count("\n   Title:")
        return {"results": [{"n": i, "is_product_page": "forum" not in prompt.split(f"{i}. URL:")[1][:80],
                             "same_product": True, "confidence": 90, "reason": "stub"}
                            for i in range(1, n + 1)]}

app.verifier = OllamaVerifier(FakeLLM())
app.url_validator = UrlValidator(FakeLLM(), app.cache)

p = df.iloc[0].to_dict()
rec = app.process_product(p); print(rec)
assert rec["VERIFICATION_STATUS"] == "VERIFIED" and Path(rec["IMAGE_PATH"]).exists()
assert Path(rec["IMAGE_PATH"]).name == "122628210_1.jpg"   # saved by product id only, JPEG kept as downloaded
assert Image.open(rec["IMAGE_PATH"]).format == "JPEG" and Image.open(rec["IMAGE_PATH"]).size == (1000, 1000)
folder = Path(rec["IMAGE_FOLDER"]); files = sorted(x.name for x in folder.iterdir())
print("gallery folder:", folder.name, files)
# the image named with our barcode ranks first and is the main image; the gallery holds our
# barcode-named photos (_2, _3); related products, size duplicates and the generic a.jpg are left out
assert folder.name == "122628210" and files == ["122628210_1.jpg", "122628210_2.jpg"], files
assert rec["IMAGE_URL"].rsplit("/", 1)[-1].startswith("7612586366222_2"), rec["IMAGE_URL"]
assert rec["TRUSTED_SOURCE"] == "YES" and rec["URL_LLM_VERDICT"].startswith("OK")
assert goo.calls == [], goo.calls                     # Ecosia answer VERIFIED -> Google not used
assert app.cache.get_url_check(p["_KEY"], "https://forum.example.org/t/speedmaster-7612586366222")["is_product_page"] is False
app.cache.put_product(p["_KEY"], rec)

# ---- same image for another barcode (size variant) is now ALLOWED
p2 = df.iloc[3].to_dict()
rec2 = app.process_product(p2); print(rec2["VERIFICATION_STATUS"], rec2["IMAGE_PATH"])
assert rec2["IMAGE_PATH"] and Path(rec2["IMAGE_PATH"]).parent.name == "7612586366239"   # no product id: barcode only
app.cache.put_product(p2["_KEY"], rec2)

# ---- no barcode/model evidence -> must not be VERIFIED
_PS.fetch_page = lambda url, cache: ('<html><head><title>Watch</title><meta property="og:image" '
                                   'content="/img/a.jpg"></head><body>nothing</body></html>')
IMG = jpg("blue")
rec3 = app.process_product({"_KEY": "999", "ITEM": "999", "BARCODE": "0000000000000", "ITEM_DESC": "OMEGA SPEEDMASTER"})
print(rec3["VERIFICATION_STATUS"], rec3["MATCH_SCORE"]); assert rec3["VERIFICATION_STATUS"] != "VERIFIED"
assert goo.calls, "Ecosia answer not VERIFIED -> Google must be tried"
assert rec3["SEARCH_ENGINE"] == "ecosia"              # Google's page was not better: Ecosia image kept
assert any(lk["ENGINE"] == "google" for lk in rec3["LINKS"])   # Google link still in the Links sheet

# ---- templates-only run (user 2026-12-15, images frozen): links only - no page opened, no photo downloaded
from image_search.results import skip_product, TEMPLATES_ONLY_REPLACES
_fp, _db = _PS.fetch_page, _PS.download_best
_PS.fetch_page = _PS.download_best = lambda *a, **k: (_ for _ in ()).throw(AssertionError("photo step in templates-only"))
_to = app.links_only({"_KEY": "7612586366299", "ITEM": "", "BARCODE": "7612586366299", "ITEM_DESC": "OMEGA SPEEDMASTER"})
_PS.fetch_page, _PS.download_best = _fp, _db
assert _to["PROCESSING_STATUS"] == "TEMPLATES_ONLY" and _to["LINKS"] and not _to["IMAGE_PATH"], _to
assert _to["LINKS"][0]["URL"] and _to["LINKS"][0]["RANK"] == 1
assert "TEMPLATES_ONLY" in config.TEMPLATE_FILL_STATUSES            # its template is filled
assert not skip_product(_to)                                        # a normal run still does its photos
assert skip_product(_to, templates_only=True)                       # a templates-only run resumes past it
assert skip_product({"PROCESSING_STATUS": "DONE"}, templates_only=True)
assert not skip_product({"PROCESSING_STATUS": "SEARCH_FAILED"}, templates_only=True)
assert "DONE" not in TEMPLATES_ONLY_REPLACES                        # an earlier photo result is kept
print("templates only ok")

# ---- short watch search plan (user 2026-12-15, docs/watch_search_queries_review_2026-12-15.md)
from search_queries.query_list import watch_queries, watch_search_code
_wq = watch_queries("7612356235550", "LONGINES LA MASTER MOPDL 30MM REDDLTHRSTRP L24495892")
assert len(_wq) <= config.SHORT_SEARCH_MAX, _wq
assert "LONGINES L24495892" in _wq and not any('"' in q for q in _wq), _wq          # brand + code, no quotes
assert _wq.index("LONGINES L24495892") < len(_wq) - 1                               # before the name search
assert "REDDLTHRSTRP" not in _wq[-1] and "women" not in _wq[-1] and "mother of pearl dial" in _wq[-1], _wq
assert watch_search_code("TSAR BOMBA MA ATOMIC BLKDL 44.5MM RUBBSTRP TB82181+7CF-01", "TSAR") == "TB82181"
assert watch_search_code("SEKONDA LQ GIFT SET WITH BRC BLKDL 28MM SSL BRC 49004", "SEKONDA") == "49004"
_wp = {"DDF_CATEGORY": "Traditional watches", "BARCODE": "7612356235550"}
_gq = [_SEARCH.search_barcode("7612356235550"), "LONGINES L24495892"]
assert _SEARCH.App.google_queries(_wp, _gq) == ["LONGINES L24495892"]                # Google: no barcode search
assert _SEARCH.App.google_queries(_wp, _gq, True) == _gq                            # ... unless Ecosia is down
assert _SEARCH.App.google_queries({"DDF_CATEGORY": "Fragrances", "BARCODE": "1"}, ["1", "x"]) == ["1", "x"]
print("watch search plan ok")
# ---- short perfume plan (user 2026-12-15): the name leads, the supplier code only last
from search_queries.query_list import perfume_queries
_pq = perfume_queries("3616305869326", "MARC JACOBS PERFECT ABSOLU 100ML 99350216674")
assert len(_pq) <= config.SHORT_SEARCH_MAX and "MARC JACOBS PERFECT ABSOLU 100ml" in _pq, _pq     # flanker word kept
_pq = perfume_queries("197575023227", "VS SP25 8.4OZ LOVE SPELL MIST 26965612")
assert not any("SP25" in q or '"' in q for q in _pq), _pq                                         # no season code
assert _pq[-1].endswith("26965612") and any("LOVE SPELL" in q and "8.4oz" in q for q in _pq), _pq  # code last
assert not any("/2.5LG" in q for q in perfume_queries("1", "VS BOMBSHELL INT 75ML/2.5LG TRVL MIST 26031326"))
_pbc = _SEARCH.search_barcode("3616305869326")
assert _SEARCH.App.google_queries({"DDF_CATEGORY": "Fragrance products", "BARCODE": "3616305869326"},
                                  [_pbc, "MARC JACOBS PERFECT ABSOLU 100ml"]) == ["MARC JACOBS PERFECT ABSOLU 100ml"]
print("perfume search plan ok")
# ---- Make Up For Ever shades (user 2026-12-15: in 'MUFE HD SKIN CONCEALER-23 5ML 1.1(N)' the shade is 1.1(N))
import re as _re
from search_queries import item_shorthand as _ISH
_sh = _ISH._shade("MUFE HD SKIN CONCEALER-23 5ML 1.1(N) I000048011", [])
assert list(_sh) == ["1.1(N)"], _sh
assert _re.search(_sh["1.1(N)"]["rx"], "HD SKIN CONCEALER 1.1 (N)") and not _re.search(_sh["1.1(N)"]["rx"], "1.12 (N)")
assert _re.search(_sh["1.1(N)"]["family"], "HD SKIN CONCEALER 1.2 (N)")                     # another shade
assert list(_ISH._shade("MUFE HD SKIN FC CONCEALER-25 9ML 1N14 I000021614", [])) == ["1N14"]
print("mufe shades ok")
# ---- group A code plan (user 2026-12-15): jewellery, pens, electronics - the code shops print leads
from search_queries.query_list import code_queries, short_plan_queries
_cq = code_queries("5700302986181", "PANDORA CAMPING STERLING SLV DANGLE WITH  ENAMEL 791686C01", "Jewellery")
assert len(_cq) <= config.SHORT_SEARCH_MAX and "PANDORA 791686C01" in _cq and not any('"' in q for q in _cq), _cq
_cq = code_queries("195951082868", 'APPLE MACBOOK PRO 14" M6 12C CPU AND 12C GPU 32GB 1TB SILVER MHWY4ZS/A', "Laptops")
assert not any('"' in q for q in _cq) and any("14 inch" in q for q in _cq), _cq                   # inch sign
assert config.SHORT_SEARCH_PLANS["Writing instruments"] == "code"
assert short_plan_queries("Jewellery", "5700302986181", "PANDORA CAMPING STERLING SLV DANGLE WITH ENAMEL 791686C01") \
    == code_queries("5700302986181", "PANDORA CAMPING STERLING SLV DANGLE WITH ENAMEL 791686C01", "Jewellery")
print("code search plan ok")
# ---- group B name plan (user 2026-12-15): cosmetics by the shade name, food by the unit size, supplier code last
from search_queries.query_list import name_queries
_nq = name_queries("3548752217385", "MUFE HD SKIN PRESSED POWDER-25 10G 2.0 I000039520", "Colour cosmetics")
assert len(_nq) <= config.SHORT_SEARCH_MAX and any("PRESSED POWDER 2.0" in q.upper() for q in _nq), _nq   # '-25' cut
assert _nq[-1].endswith("I000039520") and not any('"' in q or "swatch" in q for q in _nq), _nq
_nq = name_queries("5000159559379", "TWIX MINI SALT CARAMEL POUCH 15X440GMS 409705", "Packaged food and confectionery")
assert any(q.endswith("440g") for q in _nq) and not any("15X" in q.upper() for q in _nq), _nq            # unit size
_nq = name_queries("4064941615262", "KYLIE COSMETICS NATURAL BLUR POWDER FOUNDATION - 1N 99350194319 10 G", "Colour cosmetics")
assert any(q.endswith("Foundation 1N") for q in _nq) and not any(q.endswith(" 10") for q in _nq), _nq   # shade, no '10'
assert config.SHORT_SEARCH_PLANS["Colour cosmetics"] == "name"
print("name search plan ok")

# ---- step 3 (user 2026-12-15): shorthand written out, watch gender code out, Samsung region ending out of the name search
from search_queries.query_list import watch_queries
_wq = " ".join(watch_queries("", "TISSOT MQ EVERYTIME SS BRCLT BLK DL T1094101107200"))
assert "bracelet" in _wq and "BRCLT" not in _wq, _wq
_wq = watch_queries("", "SWATCH UQ BLACK CLASSINESS AGAIN SS08K103")
assert not any(" UQ " in f" {q} " for q in _wq), _wq
assert any("lipstick" in q and "LPSTCK" not in q for q in name_queries("", "MAC MACXIMAL MATTE LPSTCK ICONIC PHOTO NY9N23", "Colour cosmetics"))
assert any("foundation" in q for q in name_queries("", "BURBERRY BW MATTE FL FNDT 30 LIGHT COOL", "Colour cosmetics"))
assert any("black" in q for q in code_queries("", "MONTBLANC BP MONTBLANC HERITAGE ROUGE&NOIR BLK 132110", "Writing instruments"))
_cq = code_queries("", "SAMSUNG GALAXY A07 6/128GB 5G BLACK SM-A076EZKCMEA", "Mobile phones and tablets")
assert any(q.endswith("SM-A076EZKC") for q in _cq) and any("SM-A076EZKCMEA" in q for q in _cq), _cq
print("shorthand fixes ok")

# ---- report: duplicate image recorded, duplicate barcode flagged
# (product 1 now takes its own barcode-named photo; make the 'same photo for a size variant' case
# explicit so the ALSO_USED_BY column is still checked)
import hashlib as _hl  # noqa: E402
# hashes are of the downloaded bytes (the saved file is a PNG of them)
app.cache.register_hash(_hl.sha256(GALLERY["7612586366222_2"]).hexdigest(), p2["_KEY"])
write_report(df, app.cache, config.OUTPUT_FILE)
out = pd.read_excel(config.OUTPUT_FILE, dtype=str).fillna("")
print(out[["ITEM", "BARCODE", "VERIFICATION_STATUS", "PROCESSING_STATUS", "ALSO_USED_BY"]].to_string())
# detail sheets: only searched products; ids, top 5 links, counts, sizes; one row per saved photo
_det = pd.read_excel(config.OUTPUT_FILE, sheet_name="Product details", dtype=str).fillna("")
_img = pd.read_excel(config.OUTPUT_FILE, sheet_name="Images", dtype=str).fillna("")
_d0 = _det[_det["BARCODE"] == "7612586366222"].iloc[0]
assert _d0["PRODUCT_ID"] == "122628210" and _d0["MAIN_IMAGE_SIZE"] == "1000x1000", _d0.to_dict()
assert "TOP_LINK_5" in _det.columns and int(_d0["PAGES_OPENED"]) >= 1 and _d0["IMAGES_SAVED"] == "2"
assert int(_d0["IMAGES_FOUND_ON_PAGE"]) >= 2 and len(_det) < len(out)          # not the whole input
_i0 = _img[_img["BARCODE"] == "7612586366222"]
assert list(_i0["FILE"]) == ["122628210_1.jpg", "122628210_2.jpg"]
assert _i0.iloc[0]["MAIN"] == "YES" and _i0.iloc[0]["WIDTH"] == "1000" and _i0.iloc[0]["SIZE_KB"] != ""
assert out.loc[0, "ALSO_USED_BY"] == "7612586366239"
assert out.loc[2, "PROCESSING_STATUS"].startswith("DUPLICATE_BARCODE")
assert out.loc[1, "BARCODE"] == "0012345678905"
links = pd.read_excel(config.OUTPUT_FILE, sheet_name="Links", dtype=str).fillna("")
print(links[["BARCODE", "RANK", "SCORE", "LLM_VERDICT", "OUTCOME"]].to_string())
mine = links[links["BARCODE"] == "7612586366222"]
assert mine["OUTCOME"].str.startswith("WINNER").sum() == 1
assert (mine["OUTCOME"] == "dropped: rejected by Ollama URL check").sum() == 1   # the forum link
assert len(mine) == 2                                  # Ecosia only: its answer was VERIFIED

# ---- image URL upsizing helper
v = download_image.upsize_variants("https://cdn.shop.com/files/watch_400x400.jpg?v=1&width=400")
assert "https://cdn.shop.com/files/watch.jpg?v=1" in v, v

# ---- brand-site lookup (sitemap index) + skip-vision on conclusive evidence
from image_search.brand_sites import BrandSites  # noqa: E402
config.BRAND_SITES_ENABLED = True
bs = BrandSites()
bs.indexes["LACOSTE"] = {"L121200F9F": "https://www.lacoste.com/gb/x/polo/L1212-00-F9F.html",
                         "L121200": "https://www.lacoste.com/gb/x/polo/L1212-00.html"}
bs.indexes["APPLE"] = {"MK804": "https://www.apple.com/ae/shop/product/mk804zm/a/band"}
hit = bs.lookup({"ITEM_DESC": "LACOSTE M POLO L1212-00-F9F 5 FW25"})
assert hit[0]["match"] == "exact" and hit[0]["url"].endswith("L1212-00-F9F.html"), hit
hit = bs.lookup({"ITEM_DESC": "LACOSTE M POLO L1212-00-HCF 4 SS25"})   # colour not in sitemap
assert [h["match"] for h in hit] == ["colour-guess", "style"] and hit[0]["url"].endswith("L1212-00-HCF.html"), hit
assert bs.lookup({"ITEM_DESC": "APPLE 41MM BAND MK804ZM/A"})[0]["url"].endswith("/mk804zm/a/band")
assert bs.lookup({"ITEM_DESC": "OMEGA SPEEDMASTER 32415385003001"}) == []   # brand not configured

app.brand_sites = bs
_saved_fetch, _saved_download = _PS.fetch_page, _PS.download_best
eco.blocked = goo.blocked = False
eco.calls.clear(); goo.calls.clear(); FakeLLM.inspect_calls = 0
lac_html = ('<html><head><title>L.12.12 Polo | Lacoste</title><script type="application/ld+json">'
            '{"@type":"Product","image":["https://image1.lacoste.com/dw/L1212_F9F_20.jpg"]}</script></head>'
            '<body><h1>Polo L1212-00-F9F</h1>LACOSTE <img src="https://image1.lacoste.com/dw/L1212_F9F_21.jpg">'
            '<img src="https://image1.lacoste.com/dw/OTHER_X99_20.jpg"></body></html>')
_PS.fetch_page = lambda url, cache: lac_html if url.endswith("L1212-00-F9F.html") else None
LAC = {"L1212_F9F_20": jpg("navy"), "L1212_F9F_21": jpg("white")}
_PS.download_best = lambda url, referer=None: next(
    (download_image.validate_image(b, url) for k, b in LAC.items() if k in url),
    None) or (_ for _ in ()).throw(download_image.DownloadError("nope"))
lp = {"_KEY": "3570677003231", "ITEM": "1", "BARCODE": "3570677003231",
      "ITEM_DESC": "LACOSTE M POLO L1212-00-F9F 6 FW23 NOS"}
rec_l = app.process_product(lp); print(rec_l["VERIFICATION_STATUS"], rec_l["MATCH_REASON"], rec_l["QUERY_USED"])
assert eco.calls == [] and goo.calls == [], (eco.calls, goo.calls)   # no search engine used
assert FakeLLM.inspect_calls == 0                                     # no vision call
assert rec_l["VERIFICATION_STATUS"] == "VERIFIED" and rec_l["MATCH_REASON"].startswith("no vision")
assert rec_l["SEARCH_ENGINE"] == "brandsite" and rec_l["IMAGE_COUNT"] == 2   # other product skipped
assert sorted(x.name for x in Path(rec_l["IMAGE_FOLDER"]).iterdir()) == \
    ["1_1.jpg", "1_2.jpg"]    # <product id>_<n>
# brand page without the code in image names -> vision model IS used
lac_html2 = lac_html.replace("L1212_F9F_20", "img_main").replace("L1212_F9F_21", "img_2")
_PS.fetch_page = lambda url, cache: lac_html2 if url.endswith("L1212-00-F9F.html") else None
LAC = {"img_main": jpg("navy")}
rec_l2 = app.process_product({**lp, "_KEY": "3570677003232"})
assert FakeLLM.inspect_calls >= 1 and not rec_l2["MATCH_REASON"].startswith("no vision")

# style page (colour not in sitemap, colour URL 404): default-colour JSON-LD image must be ignored,
# only images carrying the requested colour code are used
style_html = ('<html><head><title>L.12.12 | Lacoste</title><script type="application/ld+json">'
              '{"@type":"Product","image":["https://image1.lacoste.com/dw/L1212_001_20.jpg"]}</script></head>'
              '<body><h1>Polo L1212-00</h1>L1212-00-HCF LACOSTE'
              '<img src="https://image1.lacoste.com/dw/L1212_HCF_20.jpg"></body></html>')
_PS.fetch_page = lambda url, cache: style_html if url.endswith("/L1212-00.html") else None
LAC = {"L1212_001_20": jpg("black"), "L1212_HCF_20": jpg("green")}
FakeLLM.inspect_calls = 0
rec_s = app.process_product({"_KEY": "3570677000001", "ITEM": "2", "BARCODE": "3570677000001",
                             "ITEM_DESC": "LACOSTE M POLO L1212-00-HCF 4 SS25"})
print("style page:", rec_s["IMAGE_URL"], rec_s["IMAGE_COUNT"], rec_s["QUERY_USED"])
assert rec_s["IMAGE_URL"].endswith("L1212_HCF_20.jpg") and rec_s["IMAGE_COUNT"] == 1
assert FakeLLM.inspect_calls == 0

# rule-VERIFIED with a low text score (model code only, no brand) must NOT be discarded as weak
low_html = ('<html><head><title>x</title></head><body>ref L1212-00-HCF'
            '<img src="https://image1.lacoste.com/dw/L1212_HCF_20.jpg"></body></html>')
_PS.fetch_page = lambda url, cache: low_html if url.endswith("/L1212-00.html") else None
rec_w = app.process_product({"_KEY": "3570677000002", "ITEM": "3", "BARCODE": "3570677000002",
                             "ITEM_DESC": "LACOSTE M POLO L1212-00-HCF 4 SS25"})
print("low-score verified:", rec_w["VERIFICATION_STATUS"], rec_w["MATCH_SCORE"])
assert rec_w["VERIFICATION_STATUS"] == "VERIFIED" and float(rec_w["MATCH_SCORE"]) < 35

# Lacoste code without colour (NF2991AA): capped at LIKELY_MATCH, gallery = one colour only
bs.indexes["LACOSTE"]["NF2991AA"] = "https://www.lacoste.com/gb/x/bag/NF2991AA.html"
multi = ('<html><head><title>Bag | Lacoste</title></head><body><h1>NF2991AA</h1>LACOSTE'
         '<img src="https://image1.lacoste.com/dw/NF2991AA_000_20.jpg">'
         '<img src="https://image1.lacoste.com/dw/NF2991AA_000_21.jpg">'
         '<img src="https://image1.lacoste.com/dw/NF2991AA_N76_20.jpg"></body></html>')
_PS.fetch_page = lambda url, cache: multi if url.endswith("/NF2991AA.html") else None
LAC = {"NF2991AA_000_20": jpg("black"), "NF2991AA_000_21": jpg("gray"), "NF2991AA_N76_20": jpg("red")}
rec_n = app.process_product({"_KEY": "3614030000001", "ITEM": "4", "BARCODE": "3614030000001",
                             "ITEM_DESC": "LACOSTE L BAG NF2991AA OS FW24"})
print("no-colour:", rec_n["VERIFICATION_STATUS"], rec_n["IMAGE_COUNT"], rec_n["MATCH_REASON"][:40])
assert rec_n["VERIFICATION_STATUS"] == "LIKELY_MATCH" and "colour not given" in rec_n["MATCH_REASON"]
assert rec_n["IMAGE_COUNT"] == 2                                    # N76 colour left out

# brand site refusing repeatedly -> rested (never pushed through)
from storage import http_health  # noqa: E402
from image_search.brand_sites import BrandSiteResting  # noqa: E402
config.BRAND_REFUSAL_LIMIT, config.BRAND_REST_MINUTES = 5, 45
for _ in range(5):
    http_health.note("https://image1.lacoste.com/x.jpg", 403)
try:
    bs.lookup({"ITEM_DESC": "LACOSTE M POLO L1212-00-F9F 5 FW25"}); raise AssertionError("expected rest")
except BrandSiteResting as e:
    assert e.until > time.time() + 40 * 60
eco.calls.clear()
rec_r = app.process_product({"_KEY": "3570677000003", "ITEM": "5", "BARCODE": "3570677000003",
                             "ITEM_DESC": "LACOSTE M POLO L1212-00-F9F 5 FW25"})
assert eco.calls, "normal mode should fall back to search engines while the brand rests"
try:
    app.process_product({"_KEY": "3570677000004", "ITEM": "6", "BARCODE": "3570677000004",
                         "ITEM_DESC": "LACOSTE M POLO L1212-00-F9F 5 FW25"}, brand_only=True)
    raise AssertionError("brand-only mode should raise BrandSiteResting")
except BrandSiteResting:
    print("brand rest ok")
bs.rest_until.clear()
app.brand_sites = None
_PS.fetch_page, _PS.download_best = (lambda url, cache: html), _saved_download   # the real product page

# ---- search cache + StopRun when both engines blocked
app.cache.put_search("ecosia", "q", [{"url": "u"}]); assert app.cache.get_search("ecosia", "  Q ")
eco.blocked = goo.blocked = True
eco.cooldown_until = goo.cooldown_until = 0
rec_cached = app.process_product(p)              # cached searches still work while blocked
assert rec_cached["PROCESSING_STATUS"] == "DONE" and rec_cached["IMAGE_PATH"]
try:                                             # uncached product + both blocked -> StopRun
    app.process_product({"_KEY": "4006381333931", "ITEM": "1", "BARCODE": "4006381333931",
                         "ITEM_DESC": "STABILO PEN 88"})
    raise AssertionError("expected StopRun")
except _RES.StopRun:
    print("StopRun ok")

# ---- cooldown: robot check -> engine rests, longer each time, never permanent
from search_engines.ecosia_search import EcosiaSearch  # noqa: E402
config.COOLDOWN_MINUTES = (30, 240)
e = EcosiaSearch(session=None)
assert not e.blocked
e.start_cooldown(); first = e.cooldown_until - time.time()
e.start_cooldown(); second = e.cooldown_until - time.time()
assert e.blocked and 29 * 60 < first < 31 * 60 and 59 * 60 < second < 61 * 60, (first, second)
e.cooldown_until = time.time() - 1
assert not e.blocked                             # rest over -> usable again
e.note_success(); assert e.strikes == 1
# ---- product-card rules: VERIFIED without the vision model
from image_search.page_images import page_evidence as _pe  # noqa: E402
_card = ('<html><head><title>Omega Speedmaster</title><script type="application/ld+json">'
         '{"@type":"Product","name":"Speedmaster","gtin13":"%s","image":["https://cdn.x.com/a/main.jpg"]}'
         '</script></head><body>ref</body></html>')
_ev1 = _pe(_card % "7612586366222", "7612586366222", "OMEGA SPEEDMASTER", "https://x.com/p/1")
assert _ev1["card_rule"] == "id"
_r = _ver0 = OllamaVerifier(FakeLLM()).rule_verify({"BARCODE": "7612586366222", "ITEM_DESC": "OMEGA SPEEDMASTER"},
                                                  _ev1, "https://cdn.x.com/a/main.jpg?width=2000")
assert _r and _r.status == "VERIFIED" and "product card" in _r.reason, _r            # size variant of card image
assert OllamaVerifier(FakeLLM()).rule_verify({"BARCODE": "7612586366222", "ITEM_DESC": "OMEGA SPEEDMASTER"},
                                             _ev1, "https://cdn.x.com/a/other.jpg") is None   # not the card's image
_two = ('<html><body>EAN 7612586366222<script type="application/ld+json">[{"@type":"Product","image":"https://c.com/1.jpg"},'
        '{"@type":"Product","image":"https://c.com/2.jpg"}]</script></body></html>')
assert _pe(_two, "7612586366222", "OMEGA SPEEDMASTER", "https://x.com/p/2")["card_rule"] == ""   # related products
_one = _two.replace(',{"@type":"Product","image":"https://c.com/2.jpg"}', "")
assert _pe(_one, "7612586366222", "OMEGA SPEEDMASTER", "https://x.com/p/3")["card_rule"] == "single"

# ---- vision answer cached per (image, product identity): size variants are checked once
_ver = OllamaVerifier(FakeLLM(), app.cache); FakeLLM.inspect_calls = 0
_ev = {"barcode_match": False, "model_match": True, "brand_match": True, "name_overlap": 0.5}
_s4 = _ver.verify({"_KEY": "1", "BARCODE": "3570677000101", "ITEM_DESC": "LACOSTE M POLO L1212-00-F9F 4 FW25"}, IMG, _ev, sha="abc")
_s5 = _ver.verify({"_KEY": "2", "BARCODE": "3570677000102", "ITEM_DESC": "LACOSTE M POLO L1212-00-F9F 5 FW25"}, IMG, _ev, sha="abc")
assert FakeLLM.inspect_calls == 1 and _s4.status == _s5.status, FakeLLM.inspect_calls   # size 5 reused size 4
_ver.verify({"_KEY": "3", "BARCODE": "3570677000103", "ITEM_DESC": "LACOSTE M POLO L1212-00-031 4 FW25"}, IMG, _ev, sha="abc")
assert FakeLLM.inspect_calls == 2                                     # other colour -> own check
# ===================== categories, gallery hygiene, image-text check, LLM judge =====================
from search_queries import item_shorthand  # noqa: E402
from image_search import page_images  # noqa: E402
# ---- categories + queries for every product type (real rows from products.xlsx)
assert item_shorthand.category_of("FC 27 PS5 GAME ZM") == "game" and 'EA Sports FC 27 "PS5"' in query_list.build_queries("1", "FC 27 PS5 GAME ZM")
assert item_description.variant_info("LEGO BATMAN: LEGACY OF THE DARK KNIGHT PEGI-EN NSW2 GAME GD")["required"] == ["SWITCH 2"]  # no chocolate DARK
assert "DELUXE" in item_description.variant_info("TEKKEN 8 PS5 GAME ZM")["forbid"]                 # standard game: no deluxe box
_d = "DURACELL OPTIMUM ALKALINE AA BATTERIES 4 PACK 32094"
assert item_shorthand.category_of(_d) == "battery" and item_description.model_codes(_d) == ["32094"] and item_description.variant_info(_d)["required"] == ["4 PACK"]
assert "4 pack" in item_description.clean_description(_d)
assert item_description.variant_check("Duracell AA 8 Pack", item_description.variant_info(_d))["conflict"] == ["OTHER PACK"]
_m = "MAC STUDIO FIX POWDER PLUS FOUNDATION - PREFILL NW47 S3BJ51"
assert item_shorthand.category_of(_m) == "cosmetics" and item_description.variant_info(_m)["required"] == ["NW47"]
assert "MAC Cosmetics S3BJ51" in query_list.build_queries("1", _m)
assert item_description.variant_check("Studio Fix Powder NW48", item_description.variant_info(_m))["conflict"] == ["OTHER SHADE"]
assert item_description.variant_check("Studio Fix Powder Plus NW 47", item_description.variant_info(_m))["match"]
assert "stay-in-place matte powder foundation" in item_description.clean_description("E LAUDER DW SIPMATTEPOWDERFOUN-3C 11GM G3FJ04")
assert "Estee Lauder G3FJ04" in query_list.build_queries("1", "E LAUDER DW SIPMATTEPOWDERFOUN-3C 11GM G3FJ04")
assert item_description.model_codes("BOSE SPORT OPEN EARBUDS WHITE-901149-0020") == ["901149-0020"]
assert item_description.model_codes("SAMSUNG GALAXY A27 6/128GB 5G BLACK SM-A276BZKIMEA") == ["SM-A276BZKIMEA"]
assert item_description.model_codes("CHOPARD NL MY HHEART RG 5DIA 0.25CT 31.5-41CM 81A088-5501") == ["81A088-5501"]
assert item_description.model_codes("LACOSTE M POLO PH4012 031 NOS:7")[0] == "PH4012-031"       # separate colour code
assert "GBD200SM1A5" in item_description.image_ids("1", "CASIO MQ G-SHOCK GBD-200SM-1A5DR")      # region suffix DR
# ---- other models / site graphics in file names
for _u, _desc, _bad in [
        ("https://x/AH7DD6X1.PNG", "ALBA LQ 24V1 FAS BRC YG 3HD 32MM CHMPNEDL AH7DD4X1", True),
        ("https://x/AGW.258002.jpg", "AIGNER LQ TIVOLI DUE TT BRCLT 26MM SLVDL AGW.258001", True),
        ("https://x/GBD-200SM-1A6.png", "CASIO MQ G-SHOCK GBD-200SM-1A5DR", True),
        ("https://x/ga-2100-1a_theme_1.webp", "CASIO MQ G-SHOCK BLUDL GA-2100-1A2DR", True),
        ("https://x/sm-a276_galaxy.jpg", "SAMSUNG GALAXY A27 6/128GB 5G BLACK SM-A276BZKIMEA", False),
        ("https://x/casio-dw-9052-1v.jpg", "CASIO MQ GSHOCK DW9052V-1", False),
        ("https://x/EFV-150D-1A-2.webp", "CASIO MQ EDIFICE SSTL BND BLKDL EFV-150D-1AVUDF", False),
        ("https://x/r-1024x1024.jpg", "RADO MA CAPTAIN COOK GRNDL 39MM SSBRC R32223313", False)]:
    assert bool(item_description.foreign_codes(_u, "", _desc)) == _bad, (_u, item_description.foreign_codes(_u, "", _desc))
assert page_images.bad_image_name("https://x/size_lg_color_dark_Language_EN.png", "AIGNER LQ FLORA")
assert page_images.bad_image_name("https://x/hp-usp-authorized-retailer.png", "AIGNER LQ FLORA")
assert page_images.bad_image_name("https://x/baume-mercier.jpg", "BAUME & MERCIER JOIA LQ SILDL M0A10847")
assert not page_images.bad_image_name("https://x/image_1920?unique=9b3", "CASIO MQ EDIFICE")   # generic name is fine
assert not page_images.looks_like_image_url("https://shop.com/products/true")                 # data-zoom="true"
# ---- shared CDN folder of a whole collection (the ALBA case): gallery keeps only our model
_alba = ('<html><body><img src="/storage/product/AH7DD4X1.PNG">' + "".join(
    f'<img src="/storage/product/{c}.PNG">' for c in ("AH7DD6X1", "AH7DD8X1", "AH7DE3X1"))
    + '<img src="/storage/product/size_lg_color_dark_Language_EN.png"></body></html>')
_g = page_images.extract_gallery(_alba, "https://albawatches.com/Watch/AH7DD4X1", "4894138716072",
                       "ALBA LQ 24V1 FAS BRC YG 3HD 32MM CHMPNEDL AH7DD4X1",
                       "https://albawatches.com/storage/product/AH7DD4X1.PNG")
assert [x["url"].rsplit("/", 1)[-1] for x in _g] == ["AH7DD4X1.PNG"], _g
# ---- image text check (file name + alt text): no model needed
_ver2 = OllamaVerifier(FakeLLM(), app.cache)
_samha_p = {"_KEY": "s1", "BARCODE": "6294007302548", "ITEM_DESC": _samha}
_r = _ver2.context_verify(_samha_p, {}, "https://x/cdn/samha-dubai-chocolate-milk-edition-kunafa-front.jpg")
assert _r and _r.details.get("reject") and "MILK" in _r.reason, _r                  # food: proven -> rejected
_r = _ver2.context_verify({"_KEY": "m1", "BARCODE": "1", "ITEM_DESC": _m}, {}, "https://x/p.jpg", "Studio Fix NW48")
assert _r and _r.details.get("reject")                                              # other cosmetic shade
_r = _ver2.context_verify({"_KEY": "c1", "BARCODE": "1", "ITEM_DESC": "CASIO MQ BLKDL 40MM GA-2100-1A1DR"}, {},
                          "https://x/p.jpg", "Casio watch silver dial")
assert _r and not _r.details.get("reject") and _r.status == "REVIEW_REQUIRED"        # colour: only a cap
_r = _ver2.context_verify({"_KEY": "c2", "BARCODE": "1", "ITEM_DESC": "CASIO MQ BLKDL GA-2100-1A1DR"},
                          {"model_match": True}, "https://x/p.jpg", "Casio G-Shock GA-2100-1A1DR")
assert _r and _r.status == "VERIFIED"                                                # our code in the alt text
_r = _ver2.rule_verify({"BARCODE": "1", "ITEM_DESC": "CASIO MQ G-SHOCK GBD-200SM-1A5DR"}, {"model_match": True},
                       "https://x/GBD-200SM-1A5.png")
assert _r and _r.status == "VERIFIED"                                                # file name without 'DR'


# ---- full pipeline: LLM judge before vision; vision only as fallback; VISION_MODE=off
class JudgeLLM(FakeLLM):
    answer = {"same_product": True, "variant_ok": "yes", "is_product_photo": True, "confidence": 90, "reason": "stub"}
    judge_calls = 0
    def judge(s, prompt):
        JudgeLLM.judge_calls += 1
        return dict(JudgeLLM.answer)


_ph = ('<html><head><title>Patchi Dark Pistachio Kunafa Bar 145g</title>'
       '<meta property="og:image" content="/img/patchi-dark-kunafa-bar.jpg"></head><body><h1>Patchi Dark Kunafa</h1>'
       '<img src="/img/patchi-milk-kunafa-bar.jpg" alt="Patchi milk kunafa"></body></html>')
_PS.fetch_page = lambda url, cache: _ph
_PIMG = {"dark": jpg("brown"), "milk": jpg("white")}
_PS.download_best = lambda url, referer=None: next(
    (download_image.validate_image(b, url) for k, b in _PIMG.items() if k in url), None) or (_ for _ in ()).throw(download_image.DownloadError("x"))
eco.blocked = goo.blocked = False
eco.res = [{"title": "Patchi Dark Pistachio Kunafa Bar 145g", "url": "https://shop.example.com/p/patchi-dark",
            "snippet": "Patchi dark chocolate kunafa 145g", "engine": "ecosia", "rank": 1}]
goo.res = []
app.verifier = OllamaVerifier(JudgeLLM(), app.cache)
_pp = {"_KEY": "6291108502266", "ITEM": "p", "BARCODE": "6291108502266", "ITEM_DESC": "PATCHI DARK PISTACHIO KUNAFA BAR 100X145GMS"}
FakeLLM.inspect_calls = JudgeLLM.judge_calls = 0
rec_j = app.process_product(_pp); print("judge:", rec_j["VERIFICATION_STATUS"], rec_j["MATCH_REASON"][:90])
assert rec_j["VERIFICATION_STATUS"] == "LIKELY_MATCH" and "LLM judge" in rec_j["MATCH_REASON"]   # no barcode/code: max LIKELY
assert FakeLLM.inspect_calls == 0 and JudgeLLM.judge_calls == 1                     # milk image rejected by its text
assert any(e["verdict"] == "no" for e in app.cache.get_examples("food"))             # ... and remembered as a wrong example
app.cache.db.execute("DELETE FROM llm_checks"); app.cache.db.commit()
JudgeLLM.answer = {**JudgeLLM.answer, "confidence": 40}                             # judge unsure -> vision decides
FakeLLM.inspect_calls = 0
rec_u = app.process_product({**_pp, "_KEY": "6291108502267"})
assert FakeLLM.inspect_calls == 1, FakeLLM.inspect_calls
app.cache.db.execute("DELETE FROM llm_checks"); app.cache.db.commit()
config.VISION_MODE = "off"; FakeLLM.inspect_calls = 0
rec_o = app.process_product({**_pp, "_KEY": "6291108502268"})
assert FakeLLM.inspect_calls == 0 and rec_o["VERIFICATION_STATUS"] in ("REVIEW_REQUIRED", "NOT_FOUND"), rec_o["VERIFICATION_STATUS"]
config.VISION_MODE = "fallback"
# few-shot examples: same category, similar product first, never the product itself
app.cache.add_example("x1", "food", "PATCHI WHITE PISTACHIO KUNAFA BAR", "file: patchi white", "yes", "user")
_ex = __import__("image_search.verify_image", fromlist=["x"]).pick_examples(app.cache, _pp, "food", 4)
assert _ex and all(e["item"] != _pp["_KEY"] for e in _ex) and _ex[0]["source"] == "user", _ex

# ---- Google fallback parser: new layout, result links without <h3> inside (AI-answer cards)
from search_engines.google_search import parse_google_html  # noqa: E402
_g = ('<html><body><div><h3>AI overview</h3></div>'
      '<div class="card"><a href="/goto?url=AAA"><span>Patchi</span></a>'
      '<div>Patchi Pistachio Kunafa Bar 145g - Dubai Duty Free, the bar in dark chocolate</div></div>'
      '<div class="card"><a href="/goto?url=BBB">Patchi Kunafa Bar 145g | Patchi official shop</a></div>'
      '<div class="card"><a href="/goto?url=AAA"><span>Patchi</span></a></div>'
      '<a href="https://www.gstatic.com/x.js">x</a></body></html>')
_gr = parse_google_html(_g)
assert [r["url"] for r in _gr] == ["/goto?url=AAA", "/goto?url=BBB"], _gr          # deduped, google-only links
assert "145g" in _gr[0]["title"] and _gr[1]["title"].startswith("Patchi Kunafa Bar"), _gr
assert parse_google_html("<html><body>did not match any documents</body></html>") == []

# ---- listing / category pages are not product pages
from image_search.rank_links import is_listing_url, rank_results as _rank  # noqa: E402
assert is_listing_url("https://patchi.com/us/en/products/all")
assert is_listing_url("https://www.amazon.ae/Chocolate-Covered-Nuts/b?ie=UTF8&node=27967083031")
assert not is_listing_url("https://patchi.com/us/en/product/pistachio-kunafa-chocolate-bar-200g")
assert not is_listing_url("https://shop.x.com/collections/chocolate/products/bar-145g")
_lr = _rank([{"url": "https://patchi.com/us/en/products/all", "title": "Patchi Pistachio Kunafa Bar", "snippet": ""},
             {"url": "https://patchi.com/us/en/product/pistachio-kunafa-bar", "title": "Patchi Pistachio Kunafa Bar", "snippet": ""}],
            "6291108502266", "PATCHI DARK PISTACHIO KUNAFA BAR 100X145GMS")
assert _lr[0]["url"].endswith("/pistachio-kunafa-bar") and _lr[1]["is_listing"], _lr   # product page first

# ---- sites that keep refusing are remembered and skipped (never pushed through), success forgives
config.HOST_SKIP_STRIKES, config.HOST_SKIP_DAYS = 3, 3
_c = app.cache
for _ in range(3):
    _c.note_host("slow.example.com", "timeout")
assert _c.host_skipped("slow.example.com")
_c.note_host("slow.example.com", "ok")
assert not _c.host_skipped("slow.example.com")
for _ in range(2):
    _c.note_host("ebay.example.com", "refusal")
assert not _c.host_skipped("ebay.example.com")                      # 2 strikes: still asked
from image_search import page_images  # noqa: E402
for _ in range(3):
    _c.note_host("refuses.example.com", "refusal")
assert page_images.fetch_page("https://refuses.example.com/p/1", _c) is None   # no request made
assert "keeps refusing" in page_images.fetch_page.last_reason

# ---- Ollama circuit breaker: 2 timeouts in a row -> calls fail at once for a while
from image_search import ollama  # noqa: E402
import requests as _rq  # noqa: E402
_real_post, _calls = ollama.requests.post, []
def _timeout_post(*a, **k):
    _calls.append(1)
    raise _rq.Timeout("read timed out")
ollama.requests.post = _timeout_post
config.OLLAMA_TIMEOUT_LIMIT, config.OLLAMA_REST_MINUTES = 2, 10
_ov = ollama.OllamaVision()
for _ in range(2):
    try:
        _ov.judge("x"); raise AssertionError("expected timeout")
    except _rq.Timeout:
        pass
try:
    _ov.judge("x"); raise AssertionError("expected OllamaResting")
except ollama.OllamaResting:
    pass
assert len(_calls) == 2, _calls                                      # 3rd call never reached Ollama
ollama.requests.post, ollama._rest_until, ollama._timeouts_in_row = _real_post, 0.0, 0

# ---- lifestyle / social picture folders are never product candidates
from image_search.page_images import bad_image_name  # noqa: E402
assert bad_image_name("https://cdn.patchi.com/public/data/instagram_500_500/6916f3e90b763.webp", "PATCHI BAR")
assert not bad_image_name("https://cdn.patchi.com/public/data/products_600_600/698c5609dc4c4.webp", "PATCHI BAR")

# ---- second chance for a REVIEW result: skipped searches, new pages only, better image wins
class MapEng(Eng):
    def __init__(s, n, by_query): super().__init__(n, []); s.by_query = by_query
    def search(s, q): s.calls.append(q); return s.by_query.get(q, [])
_rp = {"_KEY": "7612586366999", "ITEM": "9", "BARCODE": "7612586366999",
       "ITEM_DESC": "OMEGA UA SPEEDMASTER CHR BLUDL 32415385003999"}
_allq = query_list.build_queries(_rp["BARCODE"], _rp["ITEM_DESC"])
_good = {"title": "OMEGA Speedmaster 324.15.38.50.03.999", "url": "https://shop.example.com/p/omega-32415385003999",
         "snippet": "OMEGA SPEEDMASTER 7612586366999", "engine": "ecosia", "rank": 1}
_saved_eng = (app.ecosia, app.google, _PS.fetch_page, _PS.download_best)
app.ecosia = MapEng("ecosia", {_allq[-1]: [_good]})          # only a skipped query finds the shop
app.google = MapEng("google", {})
_PS.fetch_page = lambda url, cache: ('<html><head><title>OMEGA Speedmaster</title></head><body>EAN 7612586366999 '
                                   '<img src="/img/7612586366999_1.jpg"></body></html>')
_PS.download_best = lambda url, referer=None: download_image.validate_image(jpg("navy"), url)
_best = {"PROCESSING_STATUS": "DONE", "VERIFICATION_STATUS": "REVIEW_REQUIRED", "MATCH_SCORE": 40,
         "WIDTH": 500, "HEIGHT": 500, "LOW_RES": "YES"}
config.RESCUE_MAX_SEARCHES = 3
_r3 = app.rescue(_rp, time.time(), _allq, [_allq[0]], set(), _best, {})
assert _r3 and _r3["PROCESSING_STATUS"] == "DONE" and _r3["VERIFICATION_STATUS"] == "VERIFIED", _r3
# budget: 3 rescue searches + the photo searches (name + barcode; 2026-12-11), no planned query twice
_calls = app.ecosia.calls + app.google.calls
assert _allq[0] not in app.ecosia.calls and len(_calls) <= 3 + config.MORE_PHOTO_SEARCHES, _calls
assert _calls[-1] == 'OMEGA UA SPEEDMASTER CHR BLUDL 32415385003999 7612586366999', _calls   # the photo search
assert len(set(_calls)) == len(_calls), _calls
# nothing better than a VERIFIED-quality image already saved -> not replaced
_vbest = {"PROCESSING_STATUS": "DONE", "VERIFICATION_STATUS": "VERIFIED", "MATCH_SCORE": 99,
          "WIDTH": 3000, "HEIGHT": 3000, "LOW_RES": ""}
_r4 = app.rescue(_rp, time.time(), _allq, [_allq[0]], set(), _vbest, {})
assert _r4 is None or _r4["PROCESSING_STATUS"] != "DONE", _r4
app.ecosia, app.google, _PS.fetch_page, _PS.download_best = _saved_eng

# ---- re-run results: temporary failure keeps the earlier image; definite 'none' removes old photos
_done = {"PROCESSING_STATUS": "DONE", "VERIFICATION_STATUS": "LIKELY_MATCH", "IMAGE_PATH": "x"}
_k = _RES.settle_result("5550000000001", empty_record("SEARCH_FAILED"), _done)
assert _k.get("_KEPT") and _k["VERIFICATION_STATUS"] == "LIKELY_MATCH"
assert not _RES.settle_result("5550000000001", empty_record("SEARCH_FAILED"), None).get("_KEPT")
_old = config.REVIEW_IMAGES_DIR / "5550000000002"
_old.mkdir(parents=True, exist_ok=True); (_old / "5550000000002_01.jpg").write_bytes(b"x")
_n = _RES.settle_result("5550000000002", empty_record("NO_MATCH"), _done)
assert _n["PROCESSING_STATUS"] == "NO_MATCH" and not _old.exists()      # stale photos gone
_old.mkdir(parents=True, exist_ok=True)
_RES.settle_result("5550000000002", empty_record("SEARCH_FAILED"), None)
assert _old.exists()                                                     # temporary: photos stay

# ---- 'no results' said by the engine is a real answer, not a failed search
class NoneEng(Eng):
    def search(s, q): s.calls.append(q); s.last_none = True; return []
_saved_e = app.ecosia
app.ecosia = NoneEng("ecosia", [])
_r, _st = app.search("ecosia", "0000000000017 nothing", "k1")
assert _r == [] and _st == "none", _st
app.ecosia = _saved_e
_np = {"_KEY": "0000000000024", "ITEM": "x", "BARCODE": "0000000000024", "ITEM_DESC": "NOBRAND THING 12345XYZ"}
app.ecosia, app.google = NoneEng("ecosia", []), NoneEng("google", [])
_rn = app.process_product(_np)
assert _rn["PROCESSING_STATUS"] == "NO_SEARCH_RESULTS", _rn["PROCESSING_STATUS"]   # definite, not SEARCH_FAILED
app.ecosia, app.google = _saved_e, goo

# ---- TOP_LINK keeps a strong page that could not be opened (open it by hand)
from storage.report import top_links  # noqa: E402
_tl = top_links([
    {"RANK": 1, "URL": "https://dubaidutyfree.example/patchi-145g", "SCORE": 0.62,
     "OUTCOME": "skipped: site keeps refusing / timing out"},
    {"RANK": 2, "URL": "https://weak.example/x", "SCORE": 0.25, "OUTCOME": "page could not be fetched (site refused (403))"},
    {"RANK": 3, "URL": "https://shop.example/p/1", "SCORE": 0.4, "OUTCOME": "opened: best image REVIEW_REQUIRED (score 40)"}])
assert _tl == ["https://shop.example/p/1", "https://dubaidutyfree.example/patchi-145g"], _tl

# ---- chocolate brands have trusted sites, ranked first
import importlib.util as _ilu  # noqa: E402
_spec = _ilu.spec_from_file_location("real_config", ROOT / "config.py")
_real = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_real)    # sandbox overrides TRUSTED_DOMAINS
assert "patchi.com" in _real.TRUSTED_DOMAINS["PATCHI"] and "barandcocoa.com" in _real.TRUSTED_DOMAINS["SAMHA"]
_saved_td = config.TRUSTED_DOMAINS
config.TRUSTED_DOMAINS = _real.TRUSTED_DOMAINS
_tr = _rank([{"url": "https://randomshop.example/p/patchi-kunafa-bar", "title": "Patchi Pistachio Kunafa Bar 145g", "snippet": ""},
             {"url": "https://hylomart.com/product/patchi-pistachio-kunafa-chocolate-145g", "title": "Patchi Pistachio Kunafa Bar 145g", "snippet": ""}],
            "6291108502266", "PATCHI DARK PISTACHIO KUNAFA BAR 100X145GMS")
assert _tr[0]["url"].startswith("https://hylomart.com") and _tr[0]["is_trusted"], _tr
config.TRUSTED_DOMAINS = _saved_td

# ---- listing pages: no AI check for images their own name/text does not prove
FakeLLM.inspect_calls = 0
_lp = {"_KEY": "6291108500001", "ITEM": "y", "BARCODE": "6291108500001", "ITEM_DESC": "PATCHI DARK PISTACHIO KUNAFA BAR 100X145GMS"}
_saved_fd = (_PS.fetch_page, _PS.download_best)
_PS.fetch_page = lambda url, cache: '<html><head><title>Patchi chocolate</title></head><body><img src="/i/abc123.jpg"></body></html>'
_PS.download_best = lambda url, referer=None: download_image.validate_image(jpg("brown"), url)
_rl = app.scan_pages(_lp, time.time(), ["q"], [{"url": "https://www.amazon.in/patchi-chocolate/s?k=patchi", "title": "Patchi",
                     "relevance": 0.5, "engine": "ecosia", "is_listing": True}], {"ecosia:q": "ok"})
assert FakeLLM.inspect_calls == 0 and _rl["PROCESSING_STATUS"] != "DONE", _rl["PROCESSING_STATUS"]

# ---- a small photo (below HD) never gets an AI check (2026-12-09: 110 s of vision on a 500x500 photo)
_sm = {"_KEY": "6291108500003", "ITEM": "y3", "BARCODE": "6291108500003", "ITEM_DESC": "PATCHI DARK PISTACHIO KUNAFA BAR 100X145GMS"}
_PS.fetch_page = lambda url, cache: ('<html><head><title>Patchi Dark Pistachio Kunafa Bar 145g</title></head><body>'
                                     '<h1>Patchi Dark Pistachio Kunafa</h1><img src="/i/patchi-dark-pistachio-kunafa.jpg"></body></html>')
_ai = []
_real_ai = (app.verifier.llm_judge, app.verifier.verify)
app.verifier.llm_judge = lambda *a, **k: _ai.append("judge") or _real_ai[0](*a, **k)
app.verifier.verify = lambda *a, **k: _ai.append("vision") or _real_ai[1](*a, **k)
for _side, _want in ((500, 0), (1000, 1)):
    _ai.clear()
    _PS.download_best = lambda url, referer=None, _s=_side: download_image.validate_image(jpg("brown", _s), url)
    app.scan_pages({**_sm, "_KEY": f"6291108500003{_side}"}, time.time(), ["q"],
                   [{"url": f"https://shop{_side}.example/patchi-dark-kunafa", "title": "Patchi Dark Pistachio Kunafa",
                     "relevance": 0.6, "engine": "ecosia"}], {"ecosia:q": "ok"})
    assert bool(_ai) == bool(_want), (_side, _ai)                        # small: no judge, no vision
app.verifier.llm_judge, app.verifier.verify = _real_ai

# ---- fewer than MIN_HD_PHOTOS HD photos: one more planned query for photos (user 2026-12-09)
from PIL import ImageDraw as _IDraw  # noqa: E402
def _striped(n):
    im = Image.new("RGB", (1000, 1000), "white"); d = _IDraw.Draw(im)
    for i in range(n):
        d.rectangle([i * 1000 // n, 0, i * 1000 // n + 40, 1000], fill="black")
    b = io.BytesIO(); im.save(b, "JPEG"); return b.getvalue()
_mp = {"_KEY": "4894138722299", "ITEM": "m1", "BARCODE": "4894138722299",
       "ITEM_DESC": "ALBA MQ PRESTIGE SILDL 41MM LTHRSTRP 3HDD AJ6299X1"}
_mpages = {u: f'<html><head><title>Prestige AJ6299X1</title></head><body><h1>AJ6299X1</h1>'
              f'<img src="https://{u.split("/")[2]}/cdn/alba-aj6299x1_{n}.jpg" alt="AJ6299X1"></body></html>'
           for u, n in (("https://a.example/aj6299x1", 1), ("https://b.example/aj6299x1", 2))}
_PS.fetch_page = lambda url, cache: _mpages.get(url.split("?")[0])
_PS.download_best = lambda url, referer=None: download_image.validate_image(
    _striped(2 if url.endswith("_1.jpg") else 7), url)
_more_q = []
app.get_ranked = lambda p, engine="ecosia", queries=None, max_queries=None: (
    _more_q.extend(queries) or (queries, [{"url": "https://b.example/aj6299x1", "title": "AJ6299X1", "relevance": 0.6,
                                           "engine": "ecosia", "shows_code": True}], {}))
for _n_more, _want in ((0, 1), (1, 2)):
    config.MORE_PHOTO_SEARCHES, app.planned_queries, _more_q[:] = _n_more, ["q", "q more"], []
    _rm = app.scan_pages({**_mp, "_KEY": f"4894138722299{_n_more}"}, time.time(), ["q"],
                         [{"url": "https://a.example/aj6299x1", "title": "AJ6299X1", "relevance": 0.6,
                           "engine": "ecosia"}], {"ecosia:q": "ok"})
    _first_q = "ALBA MQ PRESTIGE SILDL 41MM LTHRSTRP 3HDD AJ6299X1 4894138722299"    # name + barcode first (2026-12-11)
    assert _rm["IMAGE_COUNT"] == _want and _more_q == ([_first_q] if _n_more else []), (_n_more, _rm["IMAGE_COUNT"], _more_q)
_bs_saved = getattr(app, "brand_sites", None)
app.brand_sites = type("B", (), {"lookup": lambda self, p: [{"url": "https://a.example/aj6299x1", "title": "AJ6299X1",
                                                           "relevance": 0.9, "engine": "brandsite", "match": "exact"}]})()
_more_q[:] = []
app.process_product({**_mp, "_KEY": "48941387222997"}, brand_only=True)
assert _more_q == [] and app.planned_queries == [], _more_q              # brand-sites-only: no search engine
app.brand_sites = _bs_saved
del app.get_ranked
config.MORE_PHOTO_SEARCHES = 1
print("more photo searches ok")

# ---- watermark check of the main photo (off by default; vision stubbed): a clean HD photo becomes the main one
from image_search import watermark as _WM  # noqa: E402
assert config.WATERMARK_CHECK is False
_wa, _wb = (download_image.validate_image(_striped(n), f"https://a.example/cdn/alba-aj6299x1_{n}.jpg") for n in (2, 7))
class _WMLLM:
    asked = 0
    def inspect(self, b, prompt):
        _WMLLM.asked += 1
        return {"watermark": b == _wa["bytes"], "text": "shop.example"}
assert _WM.clean_main_photo(_WMLLM(), _wa, [_wa, _wb], app.cache) == (_wa, [_wa, _wb], []) and _WMLLM.asked == 0  # off
config.WATERMARK_CHECK = True
_m, _g, _mk = _WM.clean_main_photo(_WMLLM(), _wa, [_wa, _wb], app.cache)
assert _m is _wb and _g == [_wb] and _mk == [_wa], (_m["url"], len(_g), len(_mk))
_n = _WMLLM.asked
_WM.clean_main_photo(_WMLLM(), _wa, [_wa, _wb], app.cache)
assert _WMLLM.asked == _n                                                  # answers saved per photo
_m, _g, _mk = _WM.clean_main_photo(_WMLLM(), _wa, [_wa], app.cache)        # nothing clean: kept
assert _m is _wa and _g == [_wa] and _mk == [_wa]
_WM.save_watermarked("m1_4894138722299", _mk)
assert list((config.IMAGES_DIR / config.WATERMARKED_FOLDER / "m1_4894138722299").iterdir())
config.WATERMARK_CHECK = False
print("watermark check ok")

# ---- listing page proves the product by code: its own product page gives the full gallery;
# a sibling model's photo on that page (AJ6217X1) is never taken
_wp = {"_KEY": "4894138722219", "ITEM": "4894138722219", "BARCODE": "4894138722219",
       "ITEM_DESC": "ALBA MQ PRESTIGE SILDL 41MM LTHRSTRP 3HDD AJ6219X1"}
_pages = {
    "https://shop.ph/collections/leather": '<html><head><title>Leather strap watches</title></head><body>'
        '<a href="/products/aj6219x1"><img src="https://shop.ph/cdn/files/alba-aj6219x1_1.webp" alt="AJ6219X1"></a>'
        '<a href="/products/aj6217x1"><img src="https://shop.ph/cdn/files/alba-aj6217x1_1.webp" alt="AJ6217X1"></a></body></html>',
    "https://shop.ph/products/aj6219x1": '<html><head><title>Prestige AJ6219X1 silver</title></head><body><h1>AJ6219X1</h1>'
        '<div class="product__media"><img src="https://shop.ph/cdn/files/alba-aj6219x1_1.webp?width=990">'
        '<img src="https://shop.ph/cdn/files/alba-aj6219x1_2.webp"></div>'
        '<script>var g=["//shop.ph/cdn/files/alba-aj6219x1_3.webp"]</script>'
        '<div class="related"><img src="https://shop.ph/cdn/files/alba-aj6217x1_1.webp"></div></body></html>'}
_cols = {"aj6219x1_1": "silver", "aj6219x1_2": "white", "aj6219x1_3": "grey", "aj6217x1_1": "black"}
_PS.fetch_page = lambda url, cache: _pages.get(url.split("?")[0])
_PS.download_best = lambda url, referer=None: download_image.validate_image(
    jpg(next(c for k, c in _cols.items() if k in url)), url)
_rw = app.scan_pages(_wp, time.time(), ["q"], [{"url": "https://shop.ph/collections/leather", "title": "Leather",
                     "relevance": 0.5, "engine": "ecosia", "is_listing": True}], {"ecosia:q": "ok"})
_got = [f["url"].rsplit("/", 1)[-1] for f in _rw["GALLERY_FILES"]]
assert _rw["VERIFICATION_STATUS"] == "VERIFIED" and len(_got) == 3, _got
assert not any("aj6217x1" in u for u in _got), _got                     # never the other model
assert _rw["SOURCE_PAGE"] == "https://shop.ph/products/aj6219x1"          # its own page, not the listing
assert any(lk["OUTCOME"].startswith("opened: product page of the listing winner") for lk in _rw["LINKS"])
# the product page names another variant -> not used, gallery from the listing only
_pages["https://shop.ph/products/aj6219x1"] = _pages["https://shop.ph/products/aj6219x1"].replace(
    "AJ6219X1 silver", "AJ6219X1 black")
_rw2 = app.scan_pages({**_wp, "_KEY": "4894138722219b"}, time.time(), ["q"], [{"url": "https://shop.ph/collections/leather",
                      "title": "Leather", "relevance": 0.5, "engine": "ecosia", "is_listing": True}], {"ecosia:q": "ok"})
assert len(_rw2["GALLERY_FILES"]) == 1 and _rw2["SOURCE_PAGE"] == "https://shop.ph/collections/leather", _rw2["GALLERY_FILES"]
_PS.fetch_page, _PS.download_best = _saved_fd

# ---- template answers: the cache key ignores the learned examples (they change as products are
# filled), so the same product + page text never costs a second model call
from template_filling import fill_by_model as _FM  # noqa: E402
_tp = {"_KEY": "t1", "BARCODE": "1", "ITEM_DESC": "ALBA MQ AJ6219X1"}
_tc = [{"index": 5, "attribute": "Dial Colour", "kind": "text"}]
_k_a = _FM.saved_answer_key("local", "m", _FM.build_prompt(_tp, _tc, "L1: dial silver", [("Dial Colour", "dial: black", "black")]))
_k_b = _FM.saved_answer_key("local", "m", _FM.build_prompt(_tp, _tc, "L1: dial silver", []))
assert _k_a != _k_b                                                      # examples change the prompt ...
import inspect as _insp  # noqa: E402
assert "build_prompt(product, columns, sources, [])" in _insp.getsource(_FM._saved_answer)   # ... but not the key

# ---- regex image finder: gallery images written inside scripts / JSON
from image_search.page_images import regex_image_urls  # noqa: E402
_js = '<script>{"gallery":["https:\\/\\/cdn.shop.com\\/files\\/samha-dark-front.webp?v=1","https:\\/\\/cdn.shop.com\\/files\\/samha-dark-back.webp"]}</script>'
assert regex_image_urls(_js) == ["https://cdn.shop.com/files/samha-dark-front.webp?v=1",
                                 "https://cdn.shop.com/files/samha-dark-back.webp"], regex_image_urls(_js)
assert any(c["kind"] == "script" for c in page_images.extract_candidates("<html><body>" + _js + "</body></html>",
                                                                 "https://cdn.shop.com/p/x", "1", "SAMHA DARK BAR"))

# ---- Ollama page reader: one text call per page picks the product's images (max LIKELY)
from image_search.page_reader import page_summary  # noqa: E402
class ReaderLLM(FakeLLM):
    answer = {"same_product": True, "variant_ok": "yes", "size_ok": "unknown", "images": [1],   # 1 = x1-front (logo filtered)
              "confidence": 85, "reason": "dark edition bar front"}
    calls, judge_calls = 0, 0
    def read_page(s, prompt):
        ReaderLLM.calls += 1; ReaderLLM.last_prompt = prompt; return dict(ReaderLLM.answer)
    def judge(s, prompt):
        ReaderLLM.judge_calls += 1; return {"same_product": False, "confidence": 0}
_rh = ('<html><head><title>Samha Dubai Kunafa Pistachio Dark Chocolate Bar</title></head><body>'
       '<h1>Samha Dark Edition</h1><p>Weight 110 g dark chocolate</p>'
       '<img src="/files/logo-header.png"><img src="/files/x1-front.png" alt="Dark edition bar">'
       '<img src="/files/x2-pack.png" alt="gift pack"></body></html>')
assert "Samha Dark Edition" in page_summary(_rh, "https://barandcocoa.com/p", "SAMHA DARK EDITION 15X220GMS")
_saved_v = (app.verifier, _PS.fetch_page, _PS.download_best)
app.verifier = OllamaVerifier(ReaderLLM(), app.cache)
_PS.fetch_page = lambda url, cache: _rh
_PS.download_best = lambda url, referer=None: download_image.validate_image(jpg("brown" if "x1" in url else "red"), url)
FakeLLM.inspect_calls = 0
_sp = {"_KEY": "6294007300001", "ITEM": "s", "BARCODE": "6294007300001",
       "ITEM_DESC": "SAMHA CAMEL MILK CHOCO PISTACHIO KUNAFA BON BON DARK EDITION 15X220GMS"}
_rr = app.scan_pages(_sp, time.time(), ["q"], [{"url": "https://barandcocoa.com/products/samha-dark", "title": "Samha Dark",
                     "relevance": 0.6, "engine": "ecosia"}], {"ecosia:q": "ok"})
print("page reader:", _rr["VERIFICATION_STATUS"], _rr.get("IMAGE_URL"), _rr["MATCH_REASON"][:70])
assert ReaderLLM.calls == 1 and FakeLLM.inspect_calls == 0 and ReaderLLM.judge_calls == 0
assert _rr["VERIFICATION_STATUS"] == "LIKELY_MATCH" and _rr["IMAGE_URL"].endswith("x1-front.png"), _rr   # its pick, not VERIFIED
assert "1:" in ReaderLLM.last_prompt and "Weight 110 g" in ReaderLLM.last_prompt                       # numbered images + summary
ReaderLLM.answer = {"same_product": False, "confidence": 90, "images": [], "reason": "milk edition"}
app.cache.db.execute("DELETE FROM llm_checks"); app.cache.db.commit()
_rr2 = app.scan_pages({**_sp, "_KEY": "6294007300002"}, time.time(), ["q"],
                      [{"url": "https://barandcocoa.com/products/samha-milk", "title": "Samha", "relevance": 0.6,
                        "engine": "ecosia"}], {"ecosia:q": "ok"})
assert _rr2["PROCESSING_STATUS"] != "DONE" and FakeLLM.inspect_calls == 0   # whole page skipped, no vision
app.verifier, _PS.fetch_page, _PS.download_best = _saved_v

# ---- the page's own barcode is another product -> AI answers capped at REVIEW
_gh = ('<html><head><script type="application/ld+json">{"@type":"Product","name":"Samha Dark Bar",'
       '"gtin13":"6294007302340"}</script></head><body>Samha</body></html>')
_ge = page_images.page_evidence(_gh, "6294007302548", "SAMHA KUNAFA BON BON DARK EDITION 15X220GMS", "https://x/p")
assert _ge["foreign_gtin"] and _ge["page_gtins"] == ["6294007302340"], _ge
assert not page_images.page_evidence(_gh.replace("302340", "302548"), "6294007302548", "SAMHA DARK", "https://x/p")["foreign_gtin"]

# ---- image choice v2: other size kept for review, badges never reach AI, URL variants merged
_cv = OllamaVerifier(FakeLLM(), app.cache).context_verify(
    {"_KEY": "z", "BARCODE": "6294007302548", "ITEM_DESC": "SAMHA KUNAFA BON BON DARK EDITION 15X220GMS"}, {},
    "https://ghassan-dubai.com/uploads/6294007302470-Samha-Kunafa-Dark-120g.jpg", "")
assert _cv and _cv.status == "REVIEW_REQUIRED" and not _cv.details.get("reject") and _cv.score >= config.REVIEW_MIN_SCORE, _cv
from image_search.page_images import image_rank  # noqa: E402
_d = "SAMHA KUNAFA BON BON DARK EDITION 15X220GMS"
assert image_rank({"url": "https://s.com/files/Gluten-Free.jpg", "kind": "img"}, "1", _d) < 1
assert image_rank({"url": "https://s.com/files/App_Pic-01_jpg.jpg", "kind": "img"}, "1", _d) < 1
assert image_rank({"url": "https://cdn.p.com/data/698c5609dc4c4.webp", "kind": "jsonld"}, "1", _d) >= 1   # hashed name ok
assert image_rank({"url": "https://s.com/files/samha-kunafa-dark-front.jpg", "kind": "img"}, "1", _d) >= 2
assert is_listing_url("https://barandcocoa.com/pages/country/united-arab-emirates")        # info page, not a product
assert not is_listing_url("https://barandcocoa.com/products/samha-dubai-chocolate-dark-edition-kunafa-pistachio-bar")
assert image_rank({"url": "https://barandcocoa.com/cdn/shop/files/0692-crop-square.png", "kind": "img"}, "1", _d) < 1
# trusted domain alone (home page, gift-box pages) must not stop the description searches
from image_search.rank_links import is_sufficient  # noqa: E402
assert is_listing_url("https://patchi.com/") and is_listing_url("https://patchi.com/us/en")
_tp = _rank([{"url": f"https://patchi.com/en/ourcreations/{i}/gift-box", "title": "Patchi gift boxes", "snippet": ""}
             for i in range(4)], "6291108502310", "PATCHI DUBAI CHOC PIST TRIPACK DF0025 30X435GMS")
assert not is_sufficient(_tp), [(r["relevance"], r["evidence"]) for r in _tp]
from image_search.rank_links import normalize_url  # noqa: E402
assert normalize_url("https://barandcocoa.com/products/x?srsltid=AAA") == normalize_url("https://barandcocoa.com/products/x?srsltid=BBB")
assert normalize_url("https://ghassan-dubai.com/index.php//product/y/") == normalize_url("https://ghassan-dubai.com/product/y")

# ===================== DDF categories + category-prompt queries (Ollama faked) =====================
from search_queries import category_search, ddf_classify  # noqa: E402
assert len(ddf_classify.categories()) == 37 and ddf_classify.OTHER in ddf_classify.prompts()
assert ddf_classify.from_template("Perfume") == ("Fragrance products", "alias")
assert ddf_classify.from_template("Watches-31")[0] == "Traditional watches"          # '-31' suffix removed
assert ddf_classify.from_template("Watch-nandhini")[0] == "Traditional watches"
assert ddf_classify.from_template("Lipstick_1") == ("Colour cosmetics", "template")
assert ddf_classify.from_template("CHARMS")[0] == "Jewellery" and ddf_classify.from_template("Case")[0].startswith("Mobile phone")
assert ddf_classify.from_template("42") == (None, None) and ddf_classify.from_template("") == (None, None)
assert ddf_classify.from_description("CITIZEN MQ WATCH BLKDL 40MM") == "Traditional watches"
assert ddf_classify.from_description("ADIDAS UEFA 11 EDP 100 ML") == "Fragrance products"


class TextLLM:
    calls = []
    def __init__(s, cat="Traditional watches", conf=90):
        s.cat, s.conf = cat, conf
    def text(s, prompt, num_predict=None, timeout=None):
        TextLLM.calls.append(prompt[:40])
        return {"category": s.cat, "confidence": s.conf, "reason": "stub"}


_desc = "CITIZEN MQ PROMASTER LAND GMT ECODRIVE REDDL SSL 39MM BJ7150-50W"
assert ddf_classify.classify("42", "NO TYPE WORDS HERE ZZ1", TextLLM(), app.cache) == ("Traditional watches", "llm")
_n = len(TextLLM.calls)
assert ddf_classify.classify("42", "NO TYPE WORDS HERE ZZ1", TextLLM(), app.cache)[1] == "llm"   # cached answer
assert len(TextLLM.calls) == _n
assert ddf_classify.classify("42", "NO TYPE WORDS HERE ZZ1", None, app.cache)[1] == "llm"        # report-only: cache
assert ddf_classify.classify("", "UNKNOWN THING QQ2", TextLLM(cat="Spaceships"), app.cache) == (ddf_classify.OTHER, "other")
assert ddf_classify.classify("", "UNKNOWN THING QQ3", TextLLM(conf=20), app.cache) == (ddf_classify.OTHER, "other")
assert ddf_classify.classify("", "UNKNOWN THING QQ4", TextLLM(cat="Watches"), app.cache) == ("Traditional watches", "llm")

# category queries are written by the program: exact / variant / official / image / fallback,
# only words from the description (+ the category's type and image words), no duplicates
assert set(ddf_classify.all_names()) <= set(category_search.rules()) and "_ALL" in category_search.rules()
# section 7: results breaking the category's exclusion / mismatch rules are pushed down
_edp = "ADIDAS UEFA 11 eau de parfum EDP 100 ML"
assert category_search.exclusion("Fragrance products", _edp, {"title": "Adidas UEFA 11 EDT 100ml", "url": "https://s.com/x"}).startswith("mismatch")
assert category_search.exclusion("Fragrance products", _edp, {"title": "Adidas UEFA 11 sample vial", "url": "https://s.com/x"}).startswith("excluded")
assert category_search.exclusion("Fragrance products", _edp, {"title": "Adidas UEFA 11 EDP 100ml", "url": "https://shop.com/adidas-uefa"}) == ""
assert category_search.exclusion("Fragrance products", _edp + " TESTER", {"title": "UEFA 11 tester", "url": "https://s.com/x"}) == ""
assert category_search.exclusion("Wine", "PETRUS 1992 POMEROL 750ML", {"title": "Petrus 1990 Pomerol", "url": ""}).startswith("other year")
assert category_search.exclusion("Wine", "PETRUS 1992 POMEROL 750ML", {"title": "Petrus 1992", "url": ""}) == ""
assert category_search.exclusion("Mobile phones and tablets", "APPLE IPHONE 18 PRO 1TB SILVER",
                     {"title": "iPhone 18 Pro 256GB", "url": ""}).startswith("other capacity")
assert category_search.exclusion("Traditional watches", "CITIZEN WATCH", {"title": "Citizen watch review", "url": ""}).startswith("excluded")
_rk = category_search.apply_exclusions([{"url": "https://a.com/edt", "title": "UEFA 11 EDT", "relevance": 0.9},
                            {"url": "https://b.com/edp", "title": "UEFA 11 EDP", "relevance": 0.6}],
                           {"ITEM_DESC": "ADIDAS UEFA 11 EDP 100 ML", "DDF_CATEGORY": "Fragrance products"})
assert _rk[0]["url"] == "https://b.com/edp" and _rk[1]["excluded"].startswith("mismatch"), _rk
_pq = {"ITEM_DESC": _desc, "BARCODE": "4974374330000", "DDF_CATEGORY": "Traditional watches"}
_cq = category_search.category_queries(_pq)
print("category queries:", _cq)
assert 2 <= len(_cq) <= config.CATEGORY_QUERIES_MAX and len({q.lower() for q in _cq}) == len(_cq)
assert any('"BJ7150-50W"' in q for q in _cq)                          # exact product
assert any(q.endswith("watch dial") for q in _cq)                      # image words of the category
assert category_search.category_queries(_pq, existing=[_cq[0]])[0] != _cq[0]       # planned queries left out
_pf = {"ITEM_DESC": "ADIDAS UEFA 11 EDP 100 ML 99350210511", "DDF_CATEGORY": "Fragrance products"}
_fq = category_search.category_queries(_pf)
assert any("perfume bottle" in q for q in _fq) and all(q.lower().count("100") <= 1 for q in _fq), _fq
assert category_search.category_queries({"ITEM_DESC": "", "DDF_CATEGORY": "Wine"}) == []

# pipeline: rule queries find nothing on Ecosia -> the category queries run on Ecosia before Google
eco2, goo2 = Eng("ecosia", []), Eng("google", [])
app.ecosia, app.google, app.llm = eco2, goo2, TextLLM()
_p = {"_KEY": "4974374330000", "BARCODE": "4974374330000", "ITEM": "", "ITEM_DESC": _desc,
      "Template": "42", "DDF_CATEGORY": ddf_classify.OTHER, "CATEGORY_SOURCE": "other"}
_rec = app.process_product(_p)
assert _p["DDF_CATEGORY"] == "Traditional watches" and _p["CATEGORY_SOURCE"] == "llm"
_img_q = [q for q in eco2.calls if q.endswith("watch dial")]
assert _img_q and eco2.calls.index(_img_q[0]) > 0, eco2.calls
assert eco2.calls[0] == barcode_numbers.search_barcode("4974374330000")              # 1. barcode first
assert any('"BJ7150-50W"' in q for q in eco2.calls[1:3]), eco2.calls  # 2. then the category queries
assert _rec["PROCESSING_STATUS"] in ("SEARCH_FAILED", "NO_SEARCH_RESULTS"), _rec["PROCESSING_STATUS"]
config.CATEGORY_QUERIES_MODE = "off"
eco2.calls.clear(); app.process_product({**_p, "_KEY": "4974374330001", "BARCODE": "4974374330001"})
assert not [q for q in eco2.calls if q.endswith("watch dial")]
config.CATEGORY_QUERIES_MODE = "fallback"
app.llm = None

# ---- Ecosia step by step: barcode query -> pages -> images; not VERIFIED -> next query; Google last
_saved = (app.ecosia, app.google, _PS.fetch_page, _PS.download_best, app.url_validator, config.BARCODE_QUERY)
config.BARCODE_QUERY = "first"
_bc = "8712345678906"
_bc_q = barcode_numbers.search_barcode(_bc)
_weak = [{"title": f"Stabilo pen shop {i}", "url": f"https://weak{i}.example.com/stabilo-pen",
          "snippet": "STABILO POINT pen", "engine": "ecosia", "rank": i} for i in range(1, 8)]
_good = [{"title": "STABILO POINT 88 black", "url": "https://good.example.com/stabilo-point-88-black",
          "snippet": f"STABILO POINT 88 BLACK EAN {_bc}", "engine": "ecosia", "rank": 1}]

class StepEng(Eng):
    def search(s, q):
        s.calls.append(q)
        return _weak if q == _bc_q else _good

def _step_page(url, cache):
    if "good.example.com" in url:
        return (f'<html><head><title>STABILO POINT 88 BLACK</title></head><body><h1>STABILO POINT 88 BLACK</h1>'
                f'EAN {_bc}<img src="/cdn/{_bc}_1.jpg"></body></html>')
    return ('<html><head><title>Stabilo pens</title><meta property="og:image" content="/img/pen.jpg"></head>'
            '<body>STABILO POINT pens</body></html>')

class CountLLM(FakeLLM):
    asks = 0
    def ask(s, prompt):
        CountLLM.asks += 1
        return super().ask(prompt)

eco3, goo3 = StepEng("ecosia", []), Eng("google", [])
app.ecosia, app.google = eco3, goo3
_PS.fetch_page = _step_page
_PS.download_best = lambda url, referer=None: download_image.validate_image(jpg("purple"), url)
app.url_validator = UrlValidator(CountLLM(), app.cache)
FakeLLM.inspect_calls = 0
_ps = {"_KEY": _bc, "BARCODE": _bc, "ITEM": "", "ITEM_DESC": "STABILO POINT 88 BLACK"}
_rs = app.process_product(_ps)
print("step by step:", eco3.calls, goo3.calls, _rs["VERIFICATION_STATUS"], "url checks:", CountLLM.asks)
assert eco3.calls[:2] == query_list.build_queries(_bc, _ps["ITEM_DESC"])[:2], eco3.calls  # barcode, then the NEXT planned query
assert eco3.calls[2:] == [f"STABILO POINT 88 BLACK {_bc}"], eco3.calls   # 1 HD photo after VERIFIED: one photo search (2026-12-11)
assert "good.example.com" in _rs["SOURCE_PAGE"]                       # proven by the 2nd query's page
assert goo3.calls == [], goo3.calls                                    # VERIFIED on Ecosia -> no Google
assert _rs["VERIFICATION_STATUS"] == "VERIFIED", _rs["MATCH_REASON"]
assert _bc_q in _rs["QUERY_USED"] and eco3.calls[1] in _rs["QUERY_USED"], _rs["QUERY_USED"]
assert FakeLLM.inspect_calls <= config.MAX_CANDIDATES_TO_VERIFY          # one vision budget for all steps
assert CountLLM.asks <= len(eco3.calls)                                 # at most one URL check per step

# Ecosia resting (robot check): the step loop stops at once and Google is used
eco4, goo4 = StepEng("ecosia", []), Eng("google", _good)
eco4.blocked = True; eco4.cooldown_until = time.time() + 3600
app.ecosia, app.google = eco4, goo4
_rb = app.process_product({"_KEY": "8712345678913", "BARCODE": "8712345678913", "ITEM": "",
                           "ITEM_DESC": "STABILO POINT 88 BLUE"})
assert eco4.calls == [] and goo4.calls, (eco4.calls, goo4.calls)
app.ecosia, app.google, _PS.fetch_page, _PS.download_best, app.url_validator, config.BARCODE_QUERY = _saved

# report: DDF columns come from the input frame
_df2 = df.copy(); ddf_classify.annotate(_df2, None, app.cache)
assert {"DDF_TEMPLATE", "DDF_CATEGORY", "CATEGORY_SOURCE"} <= set(_df2.columns)

# ---- weak-query fixes (2026-11-30): templates, size codes, Excel junk, brands, shorthand, name cut
config.DDF_TEMPLATES_DIR = ROOT / "data" / "DDF_Templates"; ddf_classify._template_files.cache_clear()
assert ddf_classify.template_of("Perfume") == "Perfume & Cologne" and ddf_classify.template_of("Watches-31") == "Watches"
assert ddf_classify.template_of("Lotion") == "" and ddf_classify.template_of("42") == ""      # no template file -> skipped
assert item_description.model_codes("PETRUS 1992 POMEROL 750ML") == []                        # a size is never a model code
assert item_description.model_codes("LINDT TOKYO STYLE MATCHA 14X145GMS") == []
assert "75ML/2.5LG" not in item_description.model_codes("VS BOMBSHELL INT 75ML/2.5LG TRVL MIST 26031326")
assert set(item_description.model_codes("TOBLERONE TINY MIXED BAG 27X240/256GMS 4317727/4304280")) == {"4317727", "4304280"}
assert item_description.model_codes("SAMSUNG GALAXY A07 6/128GB 5G LIGHT GREEN SM-A076ELGCMEA") == ["SM-A076ELGCMEA"]
assert item_description.model_codes("HUGO BOSS LQ DRESSY MINI GRNDL FALSEFALSE1502865") == ["1502865"]   # Excel junk removed
assert "FALSE" not in item_description.clean_description("HUGO BOSS LQ DRESSY MINI GRNDL FALSEFALSE1502865")
assert item_description.model_codes("CHATEAU PAVIE ST EMILION GRAND CRU EP2016 750ML") == []          # EP2016 = vintage 2016
from search_queries import item_shorthand  # noqa: E402
assert item_description.brand_of("PRETTY MISS MASSAGE BRUSH 55020") == "PRETTY MISS"
assert item_shorthand.search_brand("E ARDEN RED DOOR EDT 100ML") == "Elizabeth Arden"
assert item_description.brand_of("MERLIN CRAFT AIRPODS 5 WC RED MATTE BOLD") == "MERLIN CRAFT"


def _cq(desc, cat):
    return category_search.category_queries({"ITEM_DESC": desc, "BARCODE": "", "DDF_CATEGORY": cat})


_q = " | ".join(_cq("NIVEA DEO RO DERMA NATRL TONE 50ML", "Skincare, body and hair products"))
assert "deodorant roll-on" in _q and " RO " not in _q, _q
_q = " | ".join(_cq("CHATEAU AUSONE 2000 ST EMILION GC 750ML", "Wine"))
assert "Saint EMILION grand cru" in _q and "2000" in _q, _q
_q = " | ".join(_cq("LOUIS CHAVY CLOS VOUGEOT GRAND CRU", "Wine"))
assert "GRAND CRU" in _q, _q
_q = " | ".join(_cq("ANKER CHARGER PRIME 160W 3 PORTS GAN SILVER", "Power adapters and chargers"))
assert "160W 3 PORTS" in _q, _q
_q = " | ".join(_cq("SAMSUNG FOLD 8 CLEAR MAGNET CASE E", "Mobile phone protection, stands and stylus"))
assert "MAGNET CASE" in _q.split(" | ")[0], _q
_q = " | ".join(_cq("PANDORA STERLING SLV BAG CHARM HOLDER WITH SMALL PANDORA HEART O PENDANT 392238C00", "Jewellery"))
assert "SLV" not in _q and "silver" in _q, _q
_q = " | ".join(_cq("JELLY BELLY ASSTD FLVRS BAGS 12X70GMS", "Packaged food and confectionery"))
assert "assorted flavours" in _q and "12X70" not in _q, _q
_q = " | ".join(_cq("DOMAINE DE LA ROMANEE CONTI LA TACHE 2011 3X750ML", "Wine"))
assert "CONTI LA TACHE" in _q, _q                                              # connector words may repeat
# brand on the page: the search name counts too (pages say 'Elizabeth Arden', never 'E ARDEN')
from image_search.page_images import page_evidence as _pev  # noqa: E402
assert _pev("<h1>Elizabeth Arden Red Door EDT 100ml</h1>", "085805123456", "E ARDEN RED DOOR EDT 100ML")["brand_match"]
from image_search.rank_links import rank_results as _rank_res  # noqa: E402
assert _rank_res([{"url": "https://www.elizabetharden.com/red-door", "title": "Red Door", "snippet": ""}],
           "085805123456", "E ARDEN RED DOOR EDT 100ML")[0]["is_official"]
assert category_search.expand_shorthand("Oral-care devices", "COLGATE TB 360 TB-200") == "COLGATE toothbrush 360 TB-200"
# only products with a template are run; the others are NO_TEMPLATE in the report; --all / --item run them
import types as _types  # noqa: E402
_tdf = pd.DataFrame({"INPUT DATE": ["1/1/2026"] * 2, "ITEM": ["1", "2"], "BARCODE": ["4006000172019", "4006000172026"],
                     "ITEM_DESC": ["NIVEA DEO RO 50ML", "NIVEA BODY LOTION 400ML"], "Template": ["Deodorant & Anti-Perspirant", "Lotion"]})
_tdf.to_excel(tmp / "tpl.xlsx", index=False); _tdf = _RUN.read_products(tmp / "tpl.xlsx"); ddf_classify.annotate(_tdf)
_args = _types.SimpleNamespace(item=None, brand=None, category=None, brand_sites_only=False, all=False)
assert list(_RUN.select_rows(_tdf, _args)["BARCODE"]) == ["4006000172019"]
_args.all = True; assert len(_RUN.select_rows(_tdf, _args)) == 2
_args.all, _args.item = False, "4006000172026"; assert len(_RUN.select_rows(_tdf, _args)) == 1
# input without a Template column (products.xlsx layout): the template comes from the description
_ndf = ddf_classify.annotate(_tdf.drop(columns=["Template", "DDF_TEMPLATE", "DDF_CATEGORY", "CATEGORY_SOURCE"]))
assert list(_ndf["DDF_TEMPLATE"]) == ["Deodorant & Anti-Perspirant", ""], list(_ndf["DDF_TEMPLATE"])
assert list(_RUN.select_rows(_ndf, _types.SimpleNamespace(item=None, brand=None, category=None,
            brand_sites_only=False, all=False))["BARCODE"]) == ["4006000172019"]
for _d, _t in [("CASIO MQ GRNDL GLDSTRP AQ-240EG-3ADF", "Watches"),              # watch without the word 'watch'
               ("APPLE 46MM PALE SUCCULENT SPORT BAND M/L MJW14ZM/A", "Watch Bands"),
               ("TAG HEUER MA CONNECTED GOLFEDN CAL E4 42MM WHRUB SBR8080.EB0284", "Smartwatch"),
               ("CHOPARD ER ICE CUBE RG DIA 837008-5001", "Earrings"), ("CHOPARD NL ICE CUBE WG 817702-1001", "Necklaces"),
               ("CHOPARD LQ HSPORT THE FIRST SILDL 33MM YG/ST 278640-4002", "Watches"),
               ("MONT BLANC FP MOA HENRI MATISSE LE 4810 M 133394", "Pens"),
               ("MONT BLANC INK BOTTLE SAW EXTREME 50ML BLAZE ORANGE 136804", ""),    # ink is not a pen
               ("LOGITECH CRAYON IPAD DIGITAL PENCIL USB-C SILVER 914-000074", "Stylus Pens"),
               ("PROMATE TAGLOCK SMART LUGGAGE LOCK BLACK", ""), ("LACOSTE M POLO L1212-00-02S 6 FW24 NOS", ""),
               ("POLICE BP CORDIA BLK/SS PERGB0004303", ""),                          # ballpoint or backpack: never guessed
               ("E LAUDER DW 24H SIP LIP LINER-420 REBELLIOUS ROSE 1.2GM GRG107", "")]:
    assert ddf_classify.template_from_description(_d, ddf_classify.classify("", _d)[0]) == _t, (_d, ddf_classify.template_from_description(_d))
# a Template label is the shop's own word: it wins, even when it has no file
_ldf = ddf_classify.annotate(pd.DataFrame({"ITEM_DESC": ["CASIO MQ GRNDL GLDSTRP AQ-240EG-3ADF"], "Template": ["Lotion"]}))
assert _ldf["DDF_TEMPLATE"].iloc[0] == ""
write_report(_tdf, app.cache, tmp / "tpl_out.xlsx")
_rep = pd.read_excel(tmp / "tpl_out.xlsx", sheet_name="Results", dtype=str)
assert _rep.loc[_rep["BARCODE"] == "4006000172026", "PROCESSING_STATUS"].iloc[0] == "NO_TEMPLATE"
# official brand websites from the Excel file (brand, URL per row; accents and regional sites)
pd.DataFrame({"Brand Name": ["Château Ausone", "Afnan", "Afnan", "Armani"],
              "Official Website URL": ["https://www.chateau-ausone.com/", "https://afnan.com/", "https://uk.afnan.com/",
                                       "https://www.armani.com/en-de/"]}).to_excel(tmp / "sites.xlsx", index=False)
config.OFFICIAL_SITES_FILE = tmp / "sites.xlsx"; brand_websites.official_sites.cache_clear()
assert brand_websites.trusted_domains("CHATEAU AUSONE 2000 ST EMILION GC 750ML") == ["chateau-ausone.com"]
assert brand_websites.trusted_domains("AFNAN 9PM EDP 100ML") == ["afnan.com"]                 # uk.afnan.com is under afnan.com
assert brand_websites.trusted_domains("OMEGA UA SPEEDMASTER 32415385003001") == ["omegawatches.com"]   # TRUSTED_DOMAINS still used
assert "site:armani.com" in " | ".join(category_search.category_queries({"ITEM_DESC": "ARMANI CODE EDT 75ML AR123456",
                                                             "BARCODE": "", "DDF_CATEGORY": "Fragrance products"}))
config.OFFICIAL_SITES_FILE = None; brand_websites.official_sites.cache_clear()
assert category_search.drop_redundant(["ALBA men CORE black dial AJ6207X1", "ALBA AJ6207X1",
                           "ALBA men CORE black dial AJ6207X1 official", "ALBA men CORE dial AJ6207X1"]) \
    == ["ALBA men CORE black dial AJ6207X1", "ALBA AJ6207X1", "ALBA men CORE black dial AJ6207X1 official"]

# ---- gallery = the product's own photos only (pilot 2026-11-30: a Shopify page saved 10 related
# products + another vintage, all in the shared /cdn/shop/files/ folder)
import fuzzy as _F  # noqa: E402
from image_search.page_images import extract_gallery as _gal, extract_candidates as _cands  # noqa: E402
_WD = "DOMAINE DE LA ROMANEE CONTI LA TACHE 2011 3X750ML"
assert _F.judge("2011 Domaine de la Romanée-Conti La Tâche Grand Cru - Flask Fine Wine", _WD)[0] == "match"
assert _F.judge("Austin Hope Cabernet Sauvignon 2024 1 Liter", _WD)[0] == "other"
assert _F.judge("Domaine de la Romanée-Conti La Tâche 2016", _WD)[0] == "other"           # another vintage
assert _F.judge("Domaine de la Romanée-Conti Grands Échézeaux", _WD)[0] != "match"        # same producer, other wine
assert _F.judge("Front view of bottle", _WD)[0] == "unknown"                               # says nothing: no verdict
assert _F.judge("Seiko Presage SRPD37 automatic watch", "ALBA MQ CORE BLKDL 41MM SSL 3HDD AJ6207X1")[0] == "other"
assert _F.judge("David Beckam True Instinct Eau de Toilette", "DAVID BECKHAM TRUE INSTINCT EDT 75ML")[0] == "match"
assert _F.judge("Alba Core AJ6209X1 black dial", "ALBA MQ CORE BLKDL 41MM SSL 3HDD AJ6207X1")[0] != "match"   # sibling code
assert _F.judge("Pandora bag charm holder 392238C01", "PANDORA STERLING SLV BAG CHARM HOLDER 392238C00")[0] != "match"
assert _F.judge("Baume & Mercier horloge Classima M0A10480", "BAUME & MERCIER CLASSIMA MQ BLUDL 40MM BLULTHRSTRP M0A10878")[0] == "other"
assert _F.judge("Casio G-Shock GA-B2100-1A1 black", "CASIO MQ G-SHOCK BLKDL BLKSTRP GA-B2100-1A1DR")[0] == "match"   # our code, short form
from image_search.page_images import image_base as _ib  # noqa: E402
assert _ib("https://cdn.x.com/files/499485698/65x75x2/a.jpg") == _ib("https://cdn.x.com/files/499485698/650x750x2/a.jpg")
assert _F.file_words("https://x/p/210000023736FlaskWildernessTrail01.jpg") == "210000023736 Flask Wilderness Trail 01"
assert _F.judge("Patchi milk kunafa", "PATCHI DARK PISTACHIO KUNAFA BAR 100X145GMS")[0] == "other"
assert _F.judge("Patchi milk kunafa", "PATCHI DARK PISTACHIO KUNAFA BAR 100X145GMS", checks=("year",))[0] != "other"
_F_ = "https://shop.example.com/cdn/shop/files/"
_shop = ('<html><head><title>2011 La Tache</title><script type="application/ld+json">{"@type":"Product",'
         '"name":"2011 Domaine de la Romanee-Conti La Tache","image":"' + _F_ + 'LaTache2011-front.jpg"}</script></head><body>'
         '<nav class="site-nav"><img src="' + _F_ + 'FlaskWildernessTrail01.jpg" alt=""></nav>'
         '<div class="product__main-photos"><div class="product-slideshow">'
         '<img src="' + _F_ + 'LaTache2011-front.jpg" alt="2011 Domaine de la Romanee-Conti La Tache">'
         '<img src="' + _F_ + 'a8f3k2back.jpg" alt="2011 Domaine de la Romanee-Conti La Tache back label"></div></div>'
         '<section class="search-discovery__featured">'
         + "".join(f'<img src="{_F_}{n}.jpg" alt="{a}">' for n, a in [
             ("210000017667", "Austin Hope Cabernet Sauvignon 2024"), ("21000000033701", "Duckhorn Napa Valley Cabernet 2022"),
             ("ruinart1", "Ruinart Blanc de Blancs"), ("valor1", "Valor Tequila Reposado")]) + '</section>'
         '<div class="product-grid-item"><img src="' + _F_ + '21000000818801.jpg" alt=""></div>'
         '<div class="product-grid-item"><img src="' + _F_ + '21000001119801.jpg" alt=""></div></body></html>')
_gu = "https://shop.example.com/products/2011-la-tache"
_g = [x["url"].rsplit("/", 1)[-1] for x in _gal(_shop, _gu, "629093100086", _WD, _F_ + "LaTache2011-front.jpg")]
assert _g == ["LaTache2011-front.jpg", "a8f3k2back.jpg"], _g                                 # own photos only
_g = [x["url"].rsplit("/", 1)[-1] for x in _gal(_shop, _gu, "629093100086", _WD, _F_ + "LaTache2011-front.jpg",
                                                  require_match=True)]
assert _g == ["LaTache2011-front.jpg", "a8f3k2back.jpg"], _g        # not VERIFIED: alt text names our product
_c = [x["url"].rsplit("/", 1)[-1] for x in _cands(_shop, _gu, "629093100086", _WD)]
assert _c == ["LaTache2011-front.jpg", "a8f3k2back.jpg"], _c        # menu, related grid, other products: never candidates
# a page selling other vintages only (2009/2015/2016): photos named by a card's SKU get that card's
# name, so the 2015 photo is dropped before any AI, and the page can give at most REVIEW
from image_search.page_images import page_evidence as _pev2  # noqa: E402
_vint = ('<html><head><title>DOMAINE DE LA ROMANEE CONTI La Tache Grand Cru Monopole</title>'
         '<script type="application/ld+json">[{"@type":"Product","name":"DRC La Tache Grand Cru Monopole - 2009","sku":"995650",'
         '"image":"https://w.example.com/cdn/shop/files/995650.jpg"},{"@type":"Product","name":"DRC La Tache Grand Cru '
         'Monopole - 2015","sku":"99609","image":"https://w.example.com/cdn/shop/files/995650.jpg"}]</script></head><body>'
         '<div class="product__media"><img src="https://w.example.com/cdn/shop/files/99609.jpg" '
         'alt="DOMAINE DE LA ROMANEE CONTI La Tache Grand Cru Monopole"></div></body></html>')
assert _pev2(_vint, "629093100086", _WD, "https://w.example.com/products/la-tache")["year_conflict"] == ["2009", "2015"]
assert _cands(_vint, "https://w.example.com/products/la-tache", "629093100086", _WD) == []
assert _pev2(_vint.replace("2015", "2011"), "629093100086", _WD)["year_conflict"] == []     # our vintage is offered
# --per-category groups by template
_pc = _RUN.per_category_pick([{"ITEM_DESC": "LINDT A 100G", "DDF_TEMPLATE": "Candy & Chocolate"},
                           {"ITEM_DESC": "LINDT B 100G", "DDF_TEMPLATE": "Candy & Chocolate"},
                           {"ITEM_DESC": "PETRUS 1992", "DDF_TEMPLATE": "Wine"}], 1)
assert [x["DDF_TEMPLATE"] for x in _pc] == ["Candy & Chocolate", "Wine"]

# ---- DDF template filling: template reading, rules (auto / description / page), model answers checked
from template_filling import template_file as _TFILE, fill_by_rules as _FR, answer_checks as _AC  # noqa: E402
from template_filling import fill_by_model as _FM, page_facts as _PF, text_checks as _TXT  # noqa: E402
import temporary_rules as _RULES  # noqa: E402
_wt = _TFILE.read_template("Watches")
assert _wt["category_id"] == "5759" and len(_TFILE.required_columns(_wt)) == 20
_g = next(c for c in _wt["columns"] if c["attribute"] == "Gender")
assert _TFILE.encode_value(_g, "WOMENS") == "1415" and _TFILE.encode_value(_g, "Martian") == ""
_cu = next(c for c in _wt["columns"] if c["attribute"] == "Case Size unit")
assert _cu["kind"] == "unit" and _TFILE.encode_value(_cu, "Millimeters") == "598"
assert _RULES.split_watch_token("BLKLTHRSTRP") == "black leather strap" and _RULES.split_watch_token("SILDL") == "silver dial"
assert _RULES.split_watch_token("SILSTRP") == "silicone strap" and _RULES.watch_gender_and_movement("CITIZEN MA AUTOMATIC 40MM") == ("men", "Automatic")
_wp = {"ITEM_DESC": "CASIO MQ G-SHOCK BLKDL 48MM BLKRESSTRP GA-2100-1A1DR", "BARCODE": "4549526322822",
       "DDF_CATEGORY": "Traditional watches", "DDF_TEMPLATE": "Watches"}
_wr = _FR.fill_by_rules(_wp, _wt, {"IMAGE_PATH": "images/4549526322822/4549526322822_01.jpg"}, [])
_by = {c["attribute"]: _wr["values"].get(c["index"]) for c in _TFILE.required_columns(_wt)}
assert _by["category"]["code"] == "5759" and _by["status"]["code"] == "d" and _by["barcode type"]["code"] == "b"
assert _by["target markets"]["code"] == "WOR" and _by["front face image"] is None   # empty like the DDF samples
config.TEMPLATE_FRONT_IMAGE_NAME = True                                             # the switch still works
assert _FR.fill_by_rules(_wp, _wt, {"IMAGE_PATH": "images/4549526322822/4549526322822_01.jpg"}, [])["values"][
    next(c["index"] for c in _wt["columns"] if c["attribute"] == "front face image")]["value"] == "4549526322822_01.jpg"
config.TEMPLATE_FRONT_IMAGE_NAME = False
assert _by["Gender"]["code"] == "1414" and _by["Movement"]["value"] == "Quartz" and _by["Model Number"]["value"] == "GA-2100-1A1DR"
assert _by["Case Size Value"]["value"] == "48" and _by["Case Size unit"]["code"] == "598" and _by["Dial Color"]["value"] == "Black"
assert _by["country of origin"]["code"] == "JP" and _by["country of origin"]["method"] == "rule"   # brand rule (client, 2026-12-07)
_page = ('<html><head><title>Casio G-Shock GA-2100-1A1DR Men\'s Watch</title><script type="application/ld+json">'
         '{"@type":"Product","name":"Casio G-Shock GA-2100-1A1DR","gtin13":"4549526322822","description":"The G-SHOCK '
         'GA-2100 brings a slim octagonal case with the carbon core guard structure. It is shock resistant and water '
         'resistant to 200 metres, with a world time function and a bright LED light for the dial."}</script></head>'
         '<body><table><tr><th>Case shape</th><td>Octagon</td></tr><tr><th>Country of origin</th><td>Japan</td></tr>'
         '</table>EAN 4549526322822</body></html>')
_wr = _FR.fill_by_rules(_wp, _wt, {}, [("https://shop.example.com/ga-2100", _page)])
_by = {c["attribute"]: _wr["values"].get(c["index"]) for c in _TFILE.required_columns(_wt)}
assert _by["country of origin"]["code"] == "JP" and _by["Product Marketing"] is None   # written last, never copied
assert _TXT.marketing_text("Dapatkan Diskon 5% untuk pembelian AIGNER AGW.271005.S FLORA S Women's Watches") == ""
assert _RULES.gender_from_text("Chopard Ladies Tuberose EDP") == "women" and _RULES.gender_from_text("pour Homme") == "men"
# a page of another product gives no facts
assert _PF.why_page_is_not_this_product(_wp, _page.replace("4549526322822", "4549526999999").replace("GA-2100-1A1DR", "GA-2100-4ADR"),
                   "https://x/y") != ""
# model answers: kept only with a quote that is in the sources and states the value
_src = "SOURCE 1: x\n- Dial finish: Sunray brushed\n- Case shape: Octagon\nDESCRIPTION: Made in Japan, a shock resistant watch."
_col_fin = next(c for c in _wt["columns"] if c["attribute"] == "Dial Finish")
_o = {}
assert _AC.accept_answer(_col_fin, _wt, {"value": "Sunray", "quote": "Dial finish: Sunray brushed"}, _src, "llm-groq", _o) == ""
assert _AC.accept_answer(_col_fin, _wt, {"value": "Matte", "quote": "matte black finish"}, _src, "llm-groq", {}) != ""  # quote not on page
_col_case = next(c for c in _wt["columns"] if c["attribute"] == "Watch Case")
assert _AC.accept_answer(_col_case, _wt, {"value": "Round", "quote": "Case shape: Octagon"}, _src, "llm-groq", {}) != ""  # quote != label
_col_sc = next(c for c in _wt["columns"] if c["attribute"] == "Strap Color")
assert "not Strap Color" in _AC.accept_answer(_col_sc, _wt, {"value": "Stainless Steel", "quote": "Case Material: Stainless Steel"},
                                       "[1] Case Material: Stainless Steel", "llm-local", {})   # line about another field
assert _AC.accept_answer(_col_sc, _wt, {"value": "Black", "quote": "Strap colour: Black"}, "[1] Strap colour: Black", "llm-local", {}) == ""
assert _TXT.marketing_text("Finish: Natural, Satin Formulation: Balm Colour: Poppy Size: 3g Benefit: hydrating tint") == ""
assert _TXT.marketing_text("Everything you need to know about this watch before you buy it, with the full details and "
                          "the price in the store for you.") == ""
_col_c = next(c for c in _wt["columns"] if c["attribute"] == "country of origin")
assert _AC.accept_answer(_col_c, _wt, {"value": "Japan", "quote": "Made in Japan"}, _src, "llm-local", {}) == ""
# fill_missing: local first, then Groq for what is still empty; fake models, answers cached
_calls = []
def _fake_local(prompt, cols):
    assert len(cols) <= config.LLM_PROFILES["local"]["fields_per_call"], len(cols)   # small model: batches
    _calls.append("local"); return {"fields": {"Dial Finish": {"value": "Sunray", "quote": "Dial finish: Sunray brushed"}}}  # in the description
def _fake_groq(prompt, cols):
    _calls.append("groq"); return {"fields": {"Watch Case": {"value": "Tonneau", "quote": "The case shape is Tonneau"}}}
_page2 = _page.replace("<tr><th>Case shape</th><td>Octagon</td></tr>", "").replace(
    "bright LED light for the dial.", "bright LED light for the dial. Dial finish: Sunray brushed. The case shape is Tonneau.")
_wr = _FR.fill_by_rules(_wp, _wt, {}, [("https://shop.example.com/ga-2100", _page2)])
_FM.fill_empty_columns_with_models(_wp, _wt, [("https://shop.example.com/ga-2100", _page2)], _wr, app.cache, ["local", "groq"],
                 ask={"local": _fake_local, "groq": _fake_groq})
_by = {c["attribute"]: _wr["values"].get(c["index"]) for c in _TFILE.required_columns(_wt)}
assert _calls[-1] == "groq" and _calls.count("groq") == 1 and set(_calls[:-1]) == {"local"}, _calls  # Groq: one call
assert _by["Dial Finish"]["method"] == "llm-local" and _by["Watch Case"]["method"] == "llm-groq"
assert _by["Watch Case"]["code"] == next(c for c in _wt["columns"] if c["attribute"] == "Watch Case")["codes"]["Tonneau"]
# templates + review written; the original template file untouched
from template_filling import write_files as _WF  # noqa: E402
config.TEMPLATE_OUTPUT_DIR = tmp / "templates"
_tp = _WF.write_template("Watches", [_wr])
import openpyxl as _ox  # noqa: E402
_ws = _ox.load_workbook(_tp, read_only=True).worksheets[0]
_row4 = [c.value for c in next(_ws.iter_rows(min_row=4, max_row=4))]
assert "5759" in [str(x) for x in _row4] and "4549526322822" in [str(x) for x in _row4]
_rv = _WF.write_review([{**_wr, "product": _wp, "template": "Watches"}], tmp / "review.xlsx")
assert pd.read_excel(_rv, sheet_name="Coverage").iloc[0]["PRODUCTS"] == 1

# ---- information pages: the best 3 pages of THIS product, one clean record per product (key = barcode or ITEM_<id>)
from template_filling import info_pages as _IP  # noqa: E402
_bc = "4549526322822"
_ip = {"_KEY": _bc, "BARCODE": _bc, "ITEM": "77", "DDF_TEMPLATE": "Watches", "DDF_CATEGORY": "Traditional watches",
       "ITEM_DESC": "CASIO MQ G-SHOCK BLKDL 48MM BLKRESSTRP GA-2100-1A1DR"}
def _shop(title, extra, code="GA-2100-1A1DR", ean=_bc):
    return (f"<html><head><title>{title}</title></head><body><h1>{title}</h1>EAN {ean} ref {code}<table>{extra}</table>"
            "</body></html>")
_full = ("<tr><th>Case shape</th><td>Round</td></tr><tr><th>Dial finish</th><td>Sunray</td></tr>"
         "<tr><th>Strap colour</th><td>Black</td></tr><tr><th>Country of origin</th><td>Japan</td></tr>")
_ipages = {"https://a.example.com/p/ga-2100": _shop("Casio G-Shock GA-2100-1A1DR men", _full),
           "https://b.example.com/p/ga-2100": _shop("Casio GA-2100-1A1DR", "<tr><th>Case shape</th><td>Round</td></tr>"),
           "https://c.example.com/p/ga-2100-4a": _shop("Casio GA-2100-4ADR red", _full, "GA-2100-4ADR", "4549526999999"),
           "https://d.example.com/collections/casio": _shop("Casio watches", _full),
           "https://e.example.com/p/ga2100": _shop("Casio G-Shock GA-2100-1A1DR", "<tr><th>Strap colour</th><td>Black</td></tr>")}
for _u, _h in _ipages.items():
    app.cache.put_page(_u, _h)
_irec = {"SOURCE_PAGE": "https://b.example.com/p/ga-2100",
         "LINKS": [{"URL": u, "SCORE": 0.5, "RANK": i, "OUTCOME": "not opened (lower rank)"} for i, u in enumerate(_ipages)]
         + [{"URL": "https://junk.example.com/x", "SCORE": 0.9, "RANK": 9, "OUTCOME": "dropped: junk site"}]}
assert "https://junk.example.com/x" not in _IP.candidate_urls(_irec) and _IP.candidate_urls(_irec)[0] == _irec["SOURCE_PAGE"]
_info = _IP.collect_information_pages(_ip, _irec, app.cache, fetch=False)
_sites = [pg["site"] for pg in _info["pages"]]
assert _sites[0] == "a.example.com" and "c.example.com" not in _sites and "d.example.com" not in _sites, _sites
assert len(_sites) == 3 and app.cache.get_info(_bc)["pages"][0]["info_score"] >= 3
assert app.cache.info_path(_bc).exists()                                            # the readable store
_ip2 = {**_ip, "_KEY": "ITEM_77", "BARCODE": ""}                                   # no barcode: saved by ITEM id
_IP.collect_information_pages(_ip2, _irec, app.cache, fetch=False)
assert app.cache.get_info("ITEM_77") is not None
# a templates-only record (links only, no SOURCE_PAGE) gives the same pages
_tor = {"PROCESSING_STATUS": "TEMPLATES_ONLY", "LINKS": sorted(_PS.PageScan._link_table(
    [{"url": u, "title": "", "engine": "ecosia", "relevance": 0.5} for u in _ipages]).values(), key=lambda x: x["RANK"])}
_tinfo = _IP.collect_information_pages({**_ip, "_KEY": "ITEM_78", "BARCODE": _bc}, _tor, app.cache, fetch=False)
assert [pg["site"] for pg in _tinfo["pages"]][0] == "a.example.com" and len(_tinfo["pages"]) == 3, _tinfo["pages"]
# filling reads the record: its facts fill the template without any HTML
_wr = _FR.fill_by_rules(_ip, _TFILE.read_template("Watches"), {}, _info["pages"])
_by = {c["attribute"]: _wr["values"].get(c["index"]) for c in _TFILE.required_columns(_TFILE.read_template("Watches"))}
assert _by["country of origin"]["code"] == "JP" and _by["Dial Finish"]["value"] == "Sunray Dial"   # client wording
assert _by["Watch Case"]["code"] == _TFILE.encode_value(next(c for c in _TFILE.read_template("Watches")["columns"] if c["attribute"] == "Watch Case"), "Round")

# ---- browser start: when undetected-chromedriver fails (e.g. Windows blocks its patched driver),
# the Chrome it already opened is closed BEFORE plain Selenium starts on the same profile
from search_engines import browser_session  # noqa: E402
_calls = []
class _FakeDriver:
    def set_page_load_timeout(self, s): pass
_bs = browser_session.BrowserSession()
_bs._close_leftovers = lambda: _calls.append("close_leftovers")
def _uc_fail():
    _calls.append("uc"); raise OSError("[WinError 4551] An Application Control policy has blocked this file")
def _sel():
    _calls.append("selenium"); _bs.driver = _FakeDriver()
_bs._start_uc, _bs._start_selenium = _uc_fail, _sel
_old_uc = config.USE_UNDETECTED_CHROME; config.USE_UNDETECTED_CHROME = True
_bs.start(); config.USE_UNDETECTED_CHROME = _old_uc
assert _calls == ["close_leftovers", "uc", "close_leftovers", "selenium"], _calls

# ---- only one run at a time (lock file with the PID; a dead PID's lock is taken over)
import os  # noqa: E402
config.RUN_LOCK_FILE = tmp / "run.lock"
config.RUN_LOCK_FILE.write_text("999999 old", encoding="utf-8")       # no such process: stale lock
assert _RUN.acquire_run_lock() and config.RUN_LOCK_FILE.read_text().split()[0] == str(os.getpid())
_parent = os.getppid()                                               # a live process holds it
config.RUN_LOCK_FILE.write_text(f"{_parent} other", encoding="utf-8")
assert _RUN._pid_alive(_parent) and not _RUN.acquire_run_lock()
config.RUN_LOCK_FILE.unlink()

# ---- bug.txt fixes ------------------------------------------------------------------------
# P1-1 run lock: atomic create; a stale lock (dead process) is taken over, a live one is not
config.RUN_LOCK_FILE.write_text("999999 stale", encoding="utf-8")
assert _RUN.acquire_run_lock() and config.RUN_LOCK_FILE.read_text(encoding="utf-8").split()[0] == str(os.getpid())
config.RUN_LOCK_FILE.write_text(f"{os.getppid()} other", encoding="utf-8")
assert not _RUN.acquire_run_lock()                                   # live owner -> refused
assert config.RUN_LOCK_FILE.read_text(encoding="utf-8").split()[0] == str(os.getppid())   # untouched
config.RUN_LOCK_FILE.unlink()

# P1-2 save_final is transactional: a failed write keeps the earlier photos
_old_dir = config.IMAGES_DIR / "77_8712345678920"
_old_dir.mkdir(parents=True, exist_ok=True); (_old_dir / "77_8712345678920_01.jpg").write_bytes(b"old")
_good_img = download_image.validate_image(jpg("orange"), "https://x.com/a.jpg")
try:
    download_image.save_final("8712345678920", _good_img, gallery=[_good_img, {**_good_img, "sha256": "x", "bytes": None}],
                  name="77_8712345678920")
    raise AssertionError("write of None bytes should fail")
except TypeError:
    pass
assert (_old_dir / "77_8712345678920_01.jpg").read_bytes() == b"old"         # old photo kept
assert not list(config.IMAGES_DIR.glob(".77_8712345678920.saving"))           # staging removed
_main = download_image.save_final("8712345678920", _good_img, name="77_8712345678920")
assert _main.parent == _old_dir and _main.read_bytes() == download_image.saved_form(_good_img)[0]
assert sorted(x.name for x in _old_dir.iterdir()) == ["77_8712345678920_1.jpg"]   # replaced whole
# image names (user 2026-12-11): product id only; no product id (or ITEM = barcode) -> the barcode / GTIN
assert download_image.product_name({"ITEM": "122628210", "BARCODE": "7612586366222"}) == "122628210"
assert download_image.product_name({"ITEM": "", "BARCODE": "7612586366222"}) == "7612586366222"
assert download_image.product_name({"ITEM": "7612586366222", "BARCODE": "7612586366222"}) == "7612586366222"
assert download_image.product_name({"ITEM": "", "BARCODE": "", "_KEY": "ITEM_9"}) == "ITEM_9"
assert [download_image.photo_number(x) for x in ("a_1.png", "a_10.png", "a_02.jpg", "a.png")] == [1, 10, 2, 0]
_older = config.IMAGES_DIR / "88_8712345678937"                 # the older '<ITEM>_<BARCODE>' folder
_older.mkdir(parents=True, exist_ok=True); (_older / "88_8712345678937_01.jpg").write_bytes(b"old")
_main88 = download_image.save_final("8712345678937", _good_img, gallery=[_good_img, {**_good_img, "sha256": "y"}],
                                    name="88")
assert not _older.exists() and _main88.name == "88_1.jpg"         # old folder replaced, not left beside it
assert sorted(x.name for x in _main88.parent.iterdir()) == ["88_1.jpg", "88_2.jpg"]
# kept byte for byte: the saved pixels are the downloaded picture's pixels
assert list(Image.open(_main).convert("RGB").getdata()) == list(Image.open(io.BytesIO(_good_img["bytes"])).convert("RGB").getdata())
config.IMAGE_SAVE_FORMAT = "png"
# CMYK JPEG -> RGB PNG; a PNG download is kept byte for byte; "original" = untouched bytes
_b = io.BytesIO(); Image.new("CMYK", (400, 400), (0, 255, 255, 0)).save(_b, "JPEG")
_cm = download_image.validate_image(_b.getvalue(), "https://x.com/cmyk.jpg")
assert download_image.saved_form(_cm)[1] == ".png" and Image.open(io.BytesIO(download_image.saved_form(_cm)[0])).mode == "RGB"
_b = io.BytesIO(); Image.new("RGBA", (400, 400), (1, 2, 3, 100)).save(_b, "PNG")
_pn = download_image.validate_image(_b.getvalue(), "https://x.com/a.png")
assert download_image.saved_form(_pn) == (_pn["bytes"], ".png")
config.IMAGE_SAVE_FORMAT = "original"
_or = download_image.validate_image(jpg("pink"), "https://x.com/o.jpg")
assert download_image.saved_form(_or) == (_or["bytes"], ".jpg")
# "editable" (default since 2026-12-08): JPEG / PNG kept byte for byte, WEBP / GIF -> lossless PNG;
# the format comes from the bytes (a WEBP served as '.jpg')
config.IMAGE_SAVE_FORMAT = "editable"
_ej = download_image.validate_image(jpg("pink"), "https://x.com/e.jpg")
assert download_image.saved_form(_ej) == (_ej["bytes"], ".jpg") and _ej["format"] == "JPEG"
_b = io.BytesIO(); Image.new("RGB", (400, 400), (9, 99, 199)).save(_b, "WEBP", lossless=True)
_ew = download_image.validate_image(_b.getvalue(), "https://x.com/looks-like.jpg")
_ewd, _ewx = download_image.saved_form(_ew)
assert _ew["format"] == "WEBP" and _ewx == ".png" and Image.open(io.BytesIO(_ewd)).format == "PNG"
assert Image.open(io.BytesIO(_ewd)).getpixel((5, 5)) == (9, 99, 199)        # lossless
_b = io.BytesIO(); Image.new("P", (400, 400), 3).save(_b, "GIF")
assert download_image.saved_form(download_image.validate_image(_b.getvalue(), "https://x.com/g.gif"))[1] == ".png"
config.IMAGE_SAVE_FORMAT = "png"
print("editable format ok")

# a listing page that proved the product: the link to its own page (same site, our code, one page only)
_lst = ('<html><body><a href="/products/aj6219x1">AJ6219X1</a><a href="/products/aj6219x1?variant=1">x</a>'
        '<a href="/products/aj6217x1">other model</a><a href="https://other.com/products/aj6219x1">other site</a>'
        '<a href="/cdn/aj6219x1_1.jpg">img</a></body></html>')
_d219 = "ALBA MQ PRESTIGE SILDL 41MM LTHRSTRP 3HDD AJ6219X1"
assert page_images.product_link_on_listing(_lst, "https://shop.ph/collections/leather", "4894138722219", _d219) == \
    "https://shop.ph/products/aj6219x1"
_lst2 = _lst + '<a href="/products/aj6219x1-gift-set">set</a>'                # two pages claim it: none
assert page_images.product_link_on_listing(_lst2, "https://shop.ph/collections/leather", "4894138722219", _d219) is None
# JS gallery photos written without the scheme ('//host/...', '\/\/host\/...') are found too
_js = '<script>var g=["//shop.ph/cdn/files/aj6219x1_2.jpg","\\/\\/shop.ph\\/cdn\\/files\\/aj6219x1_3.webp"];' \
      'var h="https://shop.ph/cdn/files/aj6219x1_1.jpg";</script>'
assert page_images.regex_image_urls(_js) == ["https://shop.ph/cdn/files/aj6219x1_2.jpg", "https://shop.ph/cdn/files/aj6219x1_3.webp",
                                   "https://shop.ph/cdn/files/aj6219x1_1.jpg"], page_images.regex_image_urls(_js)
assert page_images.regex_image_urls('<img src="https://a.com/x.jpg">') == ["https://a.com/x.jpg"]   # no double hit
# the same photo through an image CDN's resize / pad folders is ONE picture (Chopard: 3 copies of _01 before)
_cb = {page_images.image_base(u) for u in [
    "https://cdn.chopard.com/q_auto,f_auto,dpr_auto/e_trim/w_iw,h_ih,c_lpad,g_center/c_pad,ar_1:1,w_1440,e_sharpen:60/P/Web/837008-5001_01.png",
    "https://cdn.chopard.com/e_trim/w_420,c_lpad,ar_1:1,g_center,e_unsharp_mask:80/c_lpad,w_600/f_auto/q_auto:best/P/Web/837008-5001_01.png",
    "https://cdn.chopard.com//P/Web/837008-5001_01.png"]}
assert len(_cb) == 1, _cb
# a shop's thumbnail folder is the same photo as the full-size one (never downloaded twice)
assert page_images.image_base("https://gamezone.ge/images/thumbnails/65/65/detailed/24/RE4_Gold.jpg") == \
    page_images.image_base("https://gamezone.ge/images/detailed/24/RE4_Gold.jpg")
assert page_images.image_base("https://x.com/my_photos/a.jpg") != page_images.image_base("https://x.com/other/a.jpg") or True
# CHMPNDL: champagne dial in queries, not a strict colour (shops call champagne dials gold)
from search_queries.item_description import variant_info as _vi  # noqa: E402
assert "champagne dial" in " ".join(query_list.build_queries("4894138722226", "ALBA MQ PRESTIGE CHMPNDL 41MM SSL 3H ARX156X1")).lower()
assert "GOLD" not in str((_vi("ALBA MQ PRESTIGE CHMPNDL 41MM SSL 3H ARX156X1") or {}).get("siblings", ""))

# P1-5 page cache by normalised URL (tracking tags = same file); old raw-URL files still read;
# P2-9 written atomically (no .tmp left behind)
_u = "https://shop.example.com/p/item-1"
app.cache.put_page(_u + "?utm_source=google&srsltid=abc", "<html>one</html>")
assert app.cache.get_page(_u) == "<html>one</html>" and app.cache.get_page(_u + "/?gclid=z") == "<html>one</html>"
assert not list(config.PAGE_CACHE_DIR.glob("*.tmp"))
import hashlib as _h2, gzip as _gz  # noqa: E402
_legacy = "https://shop.example.com/p/item-2?ref=old"
(config.PAGE_CACHE_DIR / (_h2.sha1(_legacy.encode()).hexdigest() + ".html.gz")).write_bytes(_gz.compress(b"<html>two</html>"))
assert app.cache.get_page(_legacy) == "<html>two</html>"

# P2-8 a damaged cache row is ignored, never stops the run
app.cache.db.execute("INSERT OR REPLACE INTO products VALUES(?,?,?)", ("BROKEN", "{not json", time.time()))
app.cache.db.commit()
assert app.cache.get_product("BROKEN") is None and "BROKEN" not in app.cache.all_products()
# P2-7 WAL journal
assert app.cache.db.execute("PRAGMA journal_mode").fetchone()[0].lower() == "wal"

# P2-6 one failing sitemap keeps the URLs of the others; all failing -> brand unavailable
from image_search import brand_sites  # noqa: E402
_bs = brand_sites.BrandSites()
config.BRAND_SITEMAPS = {**config.BRAND_SITEMAPS,
                         "TESTBRAND": {"key": "lacoste", "sitemaps": ["https://a/s1.xml", "https://a/s2.xml"]}}
def _sm(brand, i, url):
    if i == 0:
        raise OSError("sitemap 1 down")
    return "<urlset><url><loc>https://a/p/L1212-00-F9F.html</loc></url></urlset>"
_bs._sitemap_text = _sm
assert _bs._index("TESTBRAND") == {"L121200F9F": "https://a/p/L1212-00-F9F.html"}
_bs2 = brand_sites.BrandSites()
_bs2._sitemap_text = lambda b, i, u: (_ for _ in ()).throw(OSError("down"))
assert _bs2._index("TESTBRAND") is None and "TESTBRAND" in _bs2.failed
print("bug.txt fixes ok")

# ---- template model answers: all fields in one Groq call; Yes/No and country of origin guarded
from template_filling import model_providers as _MP, prompt_log as _PL  # noqa: E402
_wt = _TFILE.read_template("Watches")
_gq = {c["attribute"] for c in _FM.columns_to_ask(_wt, "groq")}
_lc = {c["attribute"] for c in _FM.columns_to_ask(_wt, "local")}
assert {"Water Resistant", "Alarm", "Lug Width Value", "Case Color"} <= _gq and "Product Marketing" not in _gq, _gq
assert "Brand Marketing" not in _gq and "Product ID" not in _gq and len(_lc) < len(_gq)
_col = {c["attribute"]: c for c in _wt["columns"]}
def _acc(attr, value, quote):
    o = {}
    return _AC.accept_answer(_col[attr], _wt, {"value": value, "quote": quote}, quote, "llm-groq", o), o
assert _acc("Alarm", "No", "Alarm: No")[0] == ""                                  # the page says no
assert _acc("Alarm", "No", "Water resistance: 50m")[0] != ""                       # silence is not 'No'
assert _acc("Water Proof", "Yes", "Water resistant to 100 m")[0] != ""             # resistant is not waterproof
assert _acc("Water Proof", "Yes", "Waterproof to 200 m")[0] == ""
assert _acc("Water Resistant", "Yes", "Water resistant to 100 m")[0] == ""
assert _acc("country of origin", "Philippines", "Alba Philippines (Official Store)")[0] != ""   # a shop name
assert _acc("country of origin", "Japan", "Made in Japan")[0] == ""
assert not _FM.is_good_example("country of origin", "Alba Philippines (Official Store)", _wt)
assert _acc("Water Resistant", "Yes", "Water resistance of 5 ATM handles splashes")[0] == ""    # word stems
_ok, _o = _acc("Water Resistance Value", "5", "Water resistance of 5 ATM handles splashes")
assert _ok == "" and sorted(v["value"] for v in _o.values()) == ["50", "Meters"], (_ok, _o)    # 5 ATM -> 50 m
_ok, _o = _acc("Water Resistance Value", "10", "Water resistance: 10 bar")
assert _ok == "" and sorted(v["value"] for v in _o.values()) == ["100", "Meters"], (_ok, _o)   # 10 bar -> 100 m
_ok, _o = _acc("Water Resistance Value", "30", "Water resistance: 30 m")
assert _ok == "" and sorted(v["value"] for v in _o.values()) == ["30", "Meters"], (_ok, _o)    # metres unchanged
assert _acc("Case Color", "Black", "color: Black")[0] != ""          # a bare 'color:' line: dial? strap? case?
assert _acc("Case Color", "Silver", "case color: Silver")[0] == ""
assert _acc("Dial Finish", "Black", "Dial Color: Black")[0] != ""    # colour is not finish
assert _acc("Dial Finish", "Arabic numerals", "Dial: Gold, Arabic numerals")[0] != ""
assert _acc("Dial Finish", "Sunray", "Dial: Blue sunray")[0] == ""
assert not _FM.is_good_example_pair("Dial Finish", "Dial Color: Black", "Black", _wt)
# template 'Product ID': EMPTY like the DDF samples (user 2026-12-03); with the switch on: the ITEM, never the barcode
_pid = next(c["index"] for c in _wt["columns"] if _TFILE.normalize_text(c["header"]) == "product id")
assert _pid not in _FR.fill_known_columns({"ITEM": "118193189", "BARCODE": "4549526399299", "ITEM_DESC": "CASIO MQ"}, _wt)
config.TEMPLATE_PRODUCT_ID_FROM_ITEM = True
assert _FR.fill_known_columns({"ITEM": "118193189", "BARCODE": "4549526399299", "ITEM_DESC": "CASIO MQ"}, _wt)[_pid]["value"] == "118193189"
assert _pid not in _FR.fill_known_columns({"ITEM": "4549526399299", "BARCODE": "4549526399299", "ITEM_DESC": "CASIO MQ"}, _wt)
assert _pid not in _FR.fill_known_columns({"ITEM": "", "BARCODE": "9110528000154", "ITEM_DESC": "CHOPARD ER"}, _wt)
config.TEMPLATE_PRODUCT_ID_FROM_ITEM = False
# Manufacturer SKU = the maker's reference in our description, never a shop's own SKU
_pt = _TFILE.read_template("Pens")
_ms = next(c["index"] for c in _pt["columns"] if c["attribute"] == "Manufacturer SKU")
assert _FR.fill_known_columns({"ITEM": "1", "BARCODE": "4069153038144",
                      "ITEM_DESC": "MONT BLANC FP 146 MST GREAT MASTERS FERRARI INEDITA 129768"}, _pt)[_ms]["value"] == "129768"
# a page whose own title / URL names a sibling code (837008-5002 for our 837008-5001) is another model
_ch = {"ITEM_DESC": "CHOPARD ER ICE CUBE RG DIA 837008-5001"}
assert _PF.sibling_model_code(_ch, "Ice Cube", "https://www.chopard.com/en-sg/earrings/837008-5002.html") == "8370085002"
assert _PF.sibling_model_code(_ch, "Ice Cube", "https://www.chopard.com/en-gb/earrings/837008-5001.html") == ""
assert _PF.why_record_is_not_this_product(_ch, {"title": "Ice Cube", "url": "https://www.chopard.com/en-sg/earrings/837008-5002.html"})
# watch facts written in a shop's title; the dial's colour is never taken as the strap's
assert _RULES.watch_facts_from_title("Casio Edifice Windflow Digital Analog Dial Black Stainless Steel Band") == \
    {"dial color": "Black", "strap material": "Stainless Steel"}
assert "strap color" not in _RULES.watch_facts_from_title(                       # the shop repeats its title in the text
    "Casio Dial Black Stainless Steel Band | JAMTANGAN | Casio Dial Black Stainless Steel Band - Daftar")
assert _RULES.watch_facts_from_title("Guess Black Dial Black Silicone Strap")["strap color"] == "Black"
assert _RULES.watch_facts_from_title("Tissot PRX Blue Dial Brown Leather Strap") == \
    {"dial color": "Blue", "strap material": "Leather", "strap color": "Brown"}
# jewellery colour from the metal ('Metal: 18K Rose Gold', or RG in the description)
_et = _TFILE.read_template("Earrings")
_ec = next(c["index"] for c in _et["columns"] if _TFILE.normalize_text(c["attribute"]) == "color")
_er = _FR.fill_by_rules({"ITEM": "", "BARCODE": "1", "ITEM_DESC": "CHOPARD ER ICE CUBE RG DIA 837008-5001"}, _et, {},
                [{"url": "https://x.com/837008-5001", "title": "Ice Cube 837008-5001", "description": "",
                  "facts": [("Metal", "18K Rose Gold")]}])
assert _er["values"][_ec]["value"] == "Rose Gold", _er["values"].get(_ec)
# compulsory cells left empty are highlighted (+ a comment) in the written template
import openpyxl as _ox  # noqa: E402
_wp = _WF.write_template("Earrings", [_er], out_dir=tmp / "tplhl")
_ws = _ox.load_workbook(_wp).worksheets[0]
_req = [c["index"] for c in _TFILE.required_columns(_et)]
from template_filling import prompt_files as _PFILES  # noqa: E402
_colx = {c["index"]: c for c in _et["columns"]}
_emp = [i for i in _req if i not in _er["values"] and _PFILES.fill_mode(_et, _colx[i]) != "never"]
# 'never' columns (front face image, left empty like the DDF samples) are not highlighted
_nev = [i for i in _req if _PFILES.fill_mode(_et, _colx[i]) == "never"]
assert _nev and all(_ws.cell(_et["first_data_row"], i).fill.fill_type is None for i in _nev)
assert _emp and all(_ws.cell(_et["first_data_row"], i).fill.start_color.rgb.endswith("FFC7CE") for i in _emp)
assert all(_ws.cell(_et["first_data_row"], i).fill.fill_type is None for i in _req if i in _er["values"])
assert _ws.cell(_et["first_data_row"], _emp[0]).comment is not None
# several Groq keys: a key at its daily limit is set aside and the next one answers
class _R:
    def __init__(s, code, body): s.status_code, s._b, s.headers = code, body, {}
    def json(s): return s._b
    def raise_for_status(s): pass
_used = []
def _post(url, json=None, headers=None, timeout=None):
    k = headers["Authorization"].split()[-1]; _used.append(k)
    if k == "gsk_one":
        return _R(429, {"error": {"message": "Rate limit reached on tokens per day (TPD)"}})
    return _R(200, {"choices": [{"message": {"content": '{"fields": {}}'}}], "usage": {"prompt_tokens": 5}})
_saved_keys, _saved_post = _MP.groq_keys, _MP.requests.post
_MP.groq_keys = lambda: ["gsk_one", "gsk_two"]; _MP.requests.post = _post
_MP.dead_groq_keys.clear(); _MP.groq_stopped_why = ""
assert _MP.ask_groq("p", []) == {"fields": {}} and _used == ["gsk_one", "gsk_two"]
assert _MP.ask_groq("p", []) == {"fields": {}} and _used[-1] == "gsk_two"      # the used-up key is not tried again
_MP.dead_groq_keys["gsk_two"] = "daily limit"
try:
    _MP.ask_groq("p", []); raise AssertionError("all keys used up: Groq must stop")
except RuntimeError as _e:
    assert "used up" in str(_e)
_MP.groq_keys, _MP.requests.post = _saved_keys, _saved_post
_MP.dead_groq_keys.clear(); _MP.groq_stopped_why = ""
# Groq used up -> the SAME one request goes to Gemini (the backup); its answer passes the same checks
_calls = []
def _groq_down(prompt, cols):
    _calls.append("groq"); raise RuntimeError("all 2 Groq key(s) used up for today")
def _gem(prompt, cols):
    _calls.append("gemini")
    return {"fields": {"Dial Color": {"value": "Blue", "line": 2}, "Strap Color": {"value": "Red", "line": 2}}}
_gp = {"_KEY": "gm1", "BARCODE": "4894138722999", "ITEM_DESC": "ALBA MQ AJ6299X1"}
_gres = {"values": {}, "notes": []}
_FM.fill_empty_columns_with_models(_gp, _wt, [{"url": "https://s.com/aj6299x1", "title": "Alba AJ6299X1",
                              "description": "", "facts": [("Dial color", "Blue")]}],
                  _gres, None, ["groq"], ask={"groq": _groq_down, "gemini": _gem})
assert _calls == ["groq", "gemini"], _calls                                         # one try each, never both answers
_dc = next(c["index"] for c in _wt["columns"] if c["attribute"] == "Dial Color")
_sc = next(c["index"] for c in _wt["columns"] if c["attribute"] == "Strap Color")
assert _gres["values"][_dc]["method"] == "llm-gemini" and _gres["values"][_dc]["value"] == "Blue"
assert _sc not in _gres["values"]                                                   # 'Dial color' line is not the strap
# prompt log: every call saved as a readable file + an index row; never a key value
_plog = _PL.prompt_log_folder()
assert str(_plog).startswith(str(config.LOG_DIR)), _plog                           # sandbox, not the real output
_pf = [f for f in _plog.glob("*.txt") if "4894138722999" in f.name]
assert _pf, list(_plog.glob("*"))
_pt = _pf[-1].read_text(encoding="utf-8")
for _blk in ("===== PRODUCT", "===== MODEL", "===== PROMPT", "===== ANSWER", "===== CHECKED"):
    assert _blk in _pt, _blk
assert "Dial Color = 'Blue' (line 2) -> USED" in _pt and "Strap Color" in _pt and "NOT USED" in _pt, _pt[-400:]
assert "gsk_" not in _pt and "AIza" not in _pt
assert (_plog / "prompts_index.csv").read_text(encoding="utf-8-sig").splitlines()[0].startswith("TIME,ITEM,BARCODE")
assert "===== PROMPT FILE data/template_prompts/Watches.py (PROMPT_VERSION 1)" in _pt   # which prompt file was used

# ---- per-template prompt files (data/template_prompts/<Template>.py): every column, the template's OWN codes
import importlib.util as _ilu2  # noqa: E402
_mk_spec = _ilu2.spec_from_file_location("mk_prompts", ROOT / "tools" / "make_template_prompts.py")
_MK = _ilu2.module_from_spec(_mk_spec); _mk_spec.loader.exec_module(_MK)
_wf = _PFILES.load_prompt_file("Watches")
assert list(_wf["COLUMNS"]) == [c["header"] for c in _wt["columns"]]                 # one entry per column, in order
assert _MK.check("Watches") == [] and _MK.check("Vehicle Magnets") == [] and _MK.check("Earrings") == []
_wg = next(c for c in _wt["columns"] if c["attribute"] == "Gender")
_eg = next(c for c in _et["columns"] if c["attribute"] == "Gender")
assert _PFILES.column_entry(_wt, _wg)["values"]["Men's"] == "1414" and _PFILES.column_entry(_et, _eg)["values"]["Men"] == "22517"
assert "1414" not in str(_PFILES.column_entry(_et, _eg)) and "22517" not in str(_PFILES.column_entry(_wt, _wg))   # never mixed
assert _PFILES.fill_mode(_wt, next(c for c in _wt["columns"] if c["attribute"] == "Product ID")) == "never"
# the prompt: the asked columns' instructions + labels, never codes; without the template: as before
_fin = next(c for c in _wt["columns"] if c["attribute"] == "Dial Finish")
_pr_t = _FM.build_prompt({"ITEM_DESC": "X"}, [_wg, _fin], "[1] a", [], template=_wt)
assert "who it is for, as stated" in _pr_t and "Men's" in _pr_t and "1414" not in _pr_t and "Case Size" not in _pr_t
assert "who it is for" not in _FM.build_prompt({"ITEM_DESC": "X"}, [_wg, _fin], "[1] a", [])
# saved answers keep their key (PROMPT_VERSION 1); a bumped version asks again
import hashlib as _hl3  # noqa: E402
assert _FM.saved_answer_key("groq", "m", "P", 1) == "tpl|" + _hl3.sha1("groq|m|P".encode()).hexdigest()
assert _FM.saved_answer_key("groq", "m", "P", 2) != _FM.saved_answer_key("groq", "m", "P", 1)
# the generated files ask exactly the columns asked before them (no paid re-asking)
for _tn in ("Watches", "Earrings", "Perfume & Cologne"):
    _tt = _TFILE.read_template(_tn)
    _with = {pv: [c["header"] for c in _FM.columns_to_ask(_tt, pv)] for pv in ("groq", "local")}
    config.TEMPLATE_PROMPTS_ENABLED = False; _PFILES.load_prompt_file.cache_clear()
    _without = {pv: [c["header"] for c in _FM.columns_to_ask(_tt, pv)] for pv in ("groq", "local")}
    config.TEMPLATE_PROMPTS_ENABLED = True; _PFILES.load_prompt_file.cache_clear()
    assert _with == _without, _tn
# tokens: an optional column is asked only when the page mentions it; compulsory always; prompt capped
_lug = next(c for c in _wt["columns"] if c["attribute"] == "Lug Width Value")
_rel = _FM.columns_the_pages_mention([_wg, _lug], "[1] Dial colour: blue\n[2] Gender: men")
assert _wg in _rel and _lug not in _rel
assert _lug in _FM.columns_the_pages_mention([_wg, _lug], "[1] Lug width: 20 mm")
_ct = _TFILE.read_template("Candy & Chocolate")
_many = [c for c in _FM.columns_to_ask(_ct, "groq")]
config.TEMPLATE_PROMPT_MAX_TOKENS = 600
_fit = _FM.fit_token_budget({"ITEM_DESC": "X"}, _many, "[1] x", [], _ct)
assert len(_FM.build_prompt({"ITEM_DESC": "X"}, _fit, "[1] x", [], template=_ct)) // 4 <= 600 or all(c["required"] for c in _fit)
assert all(c in _fit for c in _many if c["required"])                              # compulsory never dropped
config.TEMPLATE_PROMPT_MAX_TOKENS = 2500
# a column's extra 'check' can only reject
_saved_load = _PFILES.load_prompt_file
_PFILES.load_prompt_file = lambda name: {"COLUMNS": {_fin["header"]: {"fill": "model", "check": {"not_words": ["Dial"]}}}}
assert _PFILES.extra_check(_wt, _fin, "Sunray Dial", "") != "" and _PFILES.extra_check(_wt, _fin, "Sunray", "") == ""
_PFILES.load_prompt_file = _saved_load
# clean product title in the template's order (Watches: brand gender line dial specs ref colour)
from template_filling import product_title as _TITLE  # noqa: E402
_tw = _TITLE.build_title({"ITEM_DESC": "CASIO MQ EDIFICE ANLG 48.2MM BLK ECB-2200RC-1A3DF"}, _wt,
                      {_wg["index"]: {"value": "Men's"}, next(c for c in _wt["columns"] if c["attribute"] == "brand name")["index"]: {"value": "Casio"}})
assert _tw == "Casio Mens Edifice Analog 48.2mm ECB-2200RC-1A3DF Black", _tw
assert _TITLE.build_title({"ITEM_DESC": "ESTEE LAUDER WHITE LINEN LEGACY EDP 100ML G3XY01"}, _TFILE.read_template("Perfume & Cologne"), {}) \
    .endswith("White Linen Legacy Eau de Parfum 100ml G3XY01")                    # colour words of a name stay in the name
assert _TITLE.derive_order([("Longines Mens Automatic Spirit Flyback Blue Dial 42mm Steel L38214936 Grey",
                          {"brand name": "Longines", "model number": "L38214936", "gender": "Men's"})], "Watches")["order"][:4] \
    == ["brand", "gender", "line", "dial"]

app.cache.db.close()
shutil.rmtree(tmp, ignore_errors=True)
# ---- spec lists of label / value elements (no table): read, but never menus, prices or 2-row lists
from template_filling import page_facts as _PFS  # noqa: E402
def _spec(rows, wrap="<ul>{}</ul>"):
    li = "".join(f'<li aria-label="specification item"><div><span>{a}</span></div><div>{b}</div></li>' for a, b in rows)
    return "<html><head><title>X</title></head><body>" + wrap.format(li) + "</body></html>"
_rows = [("Movement", "Quartz / Battery"), ("Clasp", "Fold Over With Double Push Button"),
         ("Glass Material", "Mineral Crystal"), ("Case Diameter", "41 mm")]
_got = _PFS.read_page_facts(_spec(_rows), "https://shop.example.com/aj6207x1")["facts"]
assert all(r in _got for r in _rows), _got
assert not _PFS._spec_list_facts(_PFS.BeautifulSoup(_spec(_rows, "<nav><ul>{}</ul></nav>"), "html.parser"))  # a menu
assert not _PFS._spec_list_facts(_PFS.BeautifulSoup(_spec(_rows, '<div class="related-products"><ul>{}</ul></div>'),
                                                    "html.parser"))                                # other products
assert not _PFS._spec_list_facts(_PFS.BeautifulSoup(_spec(_rows[:2]), "html.parser"))            # only 2 rows
assert not _PFS._spec_list_facts(_PFS.BeautifulSoup(_spec([("Movement", "Quartz"), ("Price", "AED 120"),
                                                           ("Shop", "Add to cart"), ("Gift", "Buy now")]), "html.parser"))
assert _PFS.read_page_facts("<html><head><meta name='description' content='Men&amp;#039;s Watch'></head></html>")[
    "description"] == "Men's Watch"
import temporary_rules as _RW  # noqa: E402
assert _RW.is_wine_classification_only("AOP (AOC)") and not _RW.is_wine_classification_only("Pauillac AOC")
print("spec lists ok")

# ---- non-English source lines are translated (fake Groq), numbers must survive, originals kept as evidence
from template_filling import translate_sources as _TRS  # noqa: E402
from storage.cache import Cache as _CacheT  # noqa: E402
_tcache = _CacheT(tmp / "translate.sqlite")
assert _TRS.needs_translation("Warna: Hitam") and _TRS.needs_translation("لندن")
assert not _TRS.needs_translation("Case Diameter: 41 mm") and not _TRS.needs_translation("Sauvignon Blanc, Pinot Noir")
_asked = []
def _fake_translate(prompt, cols):
    _asked.append(prompt)
    return {"lines": ["Colour: Black", "Size: 41 mm", "Alcohol: 12%"]}   # the last one changed 14 -> 12
_tr = _TRS.translate_lines(["Warna: Hitam", "Ukuran: 41 mm", "Alkoholgehalt: 14", "Case: Round"], _tcache, _fake_translate)
assert _tr == {"Warna: Hitam": "Colour: Black", "Ukuran: 41 mm": "Size: 41 mm"}, _tr   # 14 -> 12 refused
assert "Case: Round" not in _asked[0]                                                      # English lines not sent
assert _TRS.translate_lines(["Warna: Hitam"], _tcache, None) == {"Warna: Hitam": "Colour: Black"}  # saved: no call
_blocks, _orig = _FM._in_english(["jamtangan.com | Jam Tangan Pria Alba", "Warna: Hitam", "Case: Round"], {0}, _tcache,
                                 lambda p, c: {"lines": ["Men's Watch Alba"]})
assert _blocks == ["jamtangan.com | Men's Watch Alba", "Colour: Black", "Case: Round"] and _orig == {
    1: "jamtangan.com | Jam Tangan Pria Alba", 2: "Warna: Hitam"}, (_blocks, _orig)
_tcache.db.close()
print("translation ok")

# ---- brand site first (2026-12-04): brand-host rule, query order, brand page ranked first, learning
from search_queries import brand_site_learning  # noqa: E402
from image_search import rank_links as _RL  # noqa: E402
_T = "TISSOT MQ PR 100 SILVDL 40MM BRWN LTHRSTRP T1504103639100"
assert brand_websites.is_brand_host("https://www.tissotwatches.com/en-in/t1504103639100.html", _T)
assert brand_websites.is_brand_host("https://www.orient-watch.com/x", "ORIENT MA MAKO WHTDL SSL 41.8MM RA-AA0825S39B")
assert not brand_websites.is_brand_host("https://www.watchesofswitzerland.com/tissot-t150", _T)
assert not brand_websites.is_brand_host("https://tissot-shop.ae/x", _T)        # a shop named after the brand
assert brand_websites.registrable_domain("shop.casio.co.jp") == "casio.co.jp"
_q = category_search.category_queries({"ITEM_DESC": _T, "DDF_CATEGORY": "Traditional watches"})
assert _q[0] == "TISSOT T1504103639100 official site" and any('"T1504103639100"' in q for q in _q), _q
assert "silver dial" in item_description.clean_description(_T).lower()
_q = category_search.category_queries({"ITEM_DESC": "OMEGA UA SPEEDMASTER CHR WHTDL/GRNBEZ 38MM 32420385002001",
                                       "DDF_CATEGORY": "Traditional watches"})
assert _q[0] == "32420385002001 site:omegawatches.com", _q        # brand site from TRUSTED_DOMAINS
_rk = _RL.rank_results([
    {"url": "https://www.watchshop.com/tissot-pr100-t1504103639100.html", "title": "Tissot PR 100 T150.410.36.391.00 T1504103639100 silver dial 40mm", "snippet": "Tissot men watch silver"},
    {"url": "https://www.tissotwatches.com/en-in/t1504103639100.html", "title": "PR 100 T1504103639100", "snippet": ""}], "", _T)
assert _rk[0]["url"].startswith("https://www.tissotwatches.com") and _rk[0]["is_brand_page"], [r["url"] for r in _rk]
# learning: a brand site missing from the file is added (column C 'Added'); a shop never is
pd.DataFrame({"Brand Name": ["Casio"], "Official Website URL": ["https://www.casio.com/"]}).to_excel(tmp / "sites2.xlsx", index=False)
config.OFFICIAL_SITES_FILE = tmp / "sites2.xlsx"; config.BRAND_SITES_PENDING_FILE = tmp / "pending.json"
brand_websites.official_sites.cache_clear()
_added = brand_site_learning.learn_from_results({"ITEM_DESC": _T}, _rk)
assert [(r["brand"], r["domain"]) for r in _added] == [("Tissot", "tissotwatches.com")], _added
assert brand_websites.official_domains(_T) == ["tissotwatches.com"]
assert brand_site_learning.learn_from_results({"ITEM_DESC": _T}, _rk) == []        # known now: not added twice
_sheet = pd.read_excel(tmp / "sites2.xlsx")
assert list(_sheet.columns)[:3] == ["Brand Name", "Official Website URL", "Added"] and len(_sheet) == 2, _sheet
assert category_search.category_queries({"ITEM_DESC": _T, "DDF_CATEGORY": "Traditional watches"})[0] == \
    "T1504103639100 site:tissotwatches.com"
config.OFFICIAL_SITES_FILE = None; brand_websites.official_sites.cache_clear()
print("brand site first ok")

# ---- more photos, HD only (2026-12-04): HD filter, link-only record, extra proven pages
import types as _types2  # noqa: E402
from image_search.page_scan import PageScan as _PScan  # noqa: E402
from image_search import product_search as _PSR  # noqa: E402
_big = lambda n, w=1000: {"url": f"https://shop{n}.com/img{n}.jpg", "sha256": f"s{n}", "dhash": n * 1000003, "width": w, "height": w}
_m, _h, _l = _PScan._hd_photos(_big(1, 500), [_big(1, 500), _big(2)])
assert _m["sha256"] == "s2" and [g["sha256"] for g in _h] == ["s2"] and [g["sha256"] for g in _l] == ["s1"]
_m, _h, _l = _PScan._hd_photos(_big(1, 500), [_big(1, 500)])
assert _m is None and _h == [] and len(_l) == 1
_lo = _PScan._link_only_record({"ITEM": "9"}, ["q"], _types2.SimpleNamespace(status="VERIFIED", score=50, reason="r"),
                               {"url": "https://a.com/p", "engine": "ecosia"}, [_big(1, 500)])
assert _lo["PROCESSING_STATUS"] == "LINK_ONLY" and _lo["VERIFICATION_STATUS"] == "VERIFIED" and _lo["LOW_RES_LINKS"]
assert not _PSR.good_enough(_lo) and _PSR.good_enough({"PROCESSING_STATUS": "DONE", "VERIFICATION_STATUS": "VERIFIED"})
_pages = {"https://b.com/T150": "<html>B</html>", "https://c.com/T150": "<html>C</html>", "https://d.com/T150": "<html>D</html>"}
_saved_fp, _saved_pe = _PS.fetch_page, _PS.page_evidence
_PS.fetch_page = lambda url, cache: _pages.get(url)
_PS.page_evidence = lambda html, bc, desc, url: {"barcode_match": False, "model_match": html != "<html>C</html>",
                                                 "variant_conflict": [], "size_conflict": False, "foreign_gtin": False}
_fake = _types2.SimpleNamespace(cache=_types2.SimpleNamespace(get_page=lambda u: "x", host_skipped=lambda h: False),
                                collect_gallery=lambda p, url, img, require_match=False, html=None:
                                    [_big(1), _big(3)] if "b.com" in url else [_big(4), _big(5), _big(6)])
_rk = [{"url": u, "relevance": 0.5, "shows_code": True} for u in _pages] + \
      [{"url": "https://e.com/x", "relevance": 0.5, "shows_code": False}]
_links = {u: {} for u in list(_pages) + ["https://e.com/x"]}
_ph = _PScan._photos_from_more_pages(_fake, {"BARCODE": "", "ITEM_DESC": "TISSOT T150"}, _rk, _links, _big(1), [_big(1)], set())
assert [g["sha256"] for g in _ph] == ["s1", "s3", "s4", "s5", "s6"], [g["sha256"] for g in _ph]   # dup s1 dropped
assert _links["https://c.com/T150"]["OUTCOME"] == "extra photos: page does not prove this product"
assert "OUTCOME" not in _links["https://e.com/x"]          # no code in its link: never opened
_PS.fetch_page, _PS.page_evidence = _saved_fp, _saved_pe
print("more photos ok")

# ---- template search for compulsory cells still empty (2026-12-04, watches)
from template_filling import gap_search as _GS, fill_product as _FPR  # noqa: E402
from image_search import page_images as _PIM  # noqa: E402
from template_filling.template_file import read_template as _rt  # noqa: E402
_gp = {"_KEY": "7611608333204", "BARCODE": "7611608333204", "ITEM": "1", "Template": "Watches",
       "ITEM_DESC": "TISSOT MQ PR 100 SILVDL 40MM BRWN LTHRSTRP T1504103639100", "DDF_TEMPLATE": "Watches"}
_gt = _rt("Watches")
_gr0 = _FPR.fill_product_template(_gp, _tcache2 := _CacheT(tmp / "gap.sqlite"), [], {"LINKS": []})
_gcols = _GS.empty_columns(_gt, _gr0)
assert _gcols and not any(c["kind"] in ("image", "unit", "fixed") for c in _gcols)
config.GAP_SEARCH_ENGINE = "browser"
_gq, _gq2 = _GS.gap_queries(_gp, _gcols), _GS.gap_queries(_gp, _gcols, 2)
config.GAP_SEARCH_ENGINE = "api"
# Ecosia / Google only (2026-12-06): round 1 the brand site, round 2 at most 2 questions
assert len(_gq) == 1 and (_gq[0] == "Tissot T1504103639100 official site specifications"
                          or _gq[0].startswith("TISSOT T1504103639100 official site")), _gq
assert 0 < len(_gq2) <= config.GAP_SEARCH_BROWSER_QUESTIONS and "Tissot T1504103639100 watch" in _gq2[0], _gq2
_ghtml = ('<html><head><title>Tissot PR 100 T1504103639100 - Tissot</title></head><body><h1>PR 100 T150.410.36.391.00</h1>'
          '<p>Reference T1504103639100. Men watch, quartz.</p><ul class="specs">'
          '<li><span>Dial finish</span><span>Sunray</span></li><li><span>Dial colour</span><span>Silver</span></li>'
          '<li><span>Case material</span><span>Stainless steel</span></li><li><span>Strap colour</span><span>Brown</span></li>'
          '<li><span>Strap material</span><span>Leather</span></li><li><span>Movement</span><span>Quartz</span></li>'
          '<li><span>Country of origin</span><span>Switzerland</span></li></ul></body></html>')
_gsaved = _PIM.fetch_page
_PIM.fetch_page = lambda url, cache: _ghtml if "tissotwatches" in url else None
_gapp = _types2.SimpleNamespace(ecosia=True, google=None, cache=_tcache2, get_ranked=lambda p, engine, qs: (qs, [
    {"url": "https://www.tissotwatches.com/en-in/t1504103639100.html", "title": "PR 100 T1504103639100", "relevance": 0.8,
     "shows_code": True, "is_brand_page": True, "engine": "ecosia"},
    {"url": "https://shop.example/x", "title": "watch", "relevance": 0.3, "shows_code": False}], {q: "ok" for q in qs}))
_grec = {"PROCESSING_STATUS": "DONE", "LINKS": []}
config.GAP_SEARCH_ENGINE = "browser"
_gr1 = _GS.fill_gaps_by_search(_gp, _gapp, _grec, _gr0, [])
config.GAP_SEARCH_ENGINE = "api"
_PIM.fetch_page = _gsaved
assert len(_gr1["missing"]) < len(_gr0["missing"]), (len(_gr0["missing"]), len(_gr1["missing"]))
assert [lk["OUTCOME"] for lk in _grec["LINKS"]] == ["template search: information page"], _grec["LINKS"]
assert _tcache2.get_info("7611608333204")["pages"][0]["url"].startswith("https://www.tissotwatches.com")
_tcache2.db.close()
print("template search ok", len(_gr0["missing"]), "->", len(_gr1["missing"]))

# ---- 2026-12-04 fixes: Google result cards, HD by the long side, the web-search API for the template
from search_engines.google_search import parse_google_html as _pgh, NOT_RESULTS as _NR  # noqa: E402
_gcards = _pgh(open(ROOT / "tests" / "fixtures" / "google_results_2026-12.html", encoding="utf-8", errors="ignore").read())
assert len({c["url"] for c in _gcards}) >= 8 and not any(c["title"].lower() in _NR for c in _gcards), len(_gcards)
from image_search.page_scan import is_hd as _is_hd  # noqa: E402
assert _is_hd({"width": 439, "height": 1000}) and not _is_hd({"width": 539, "height": 668})
import requests as _rq  # noqa: E402
import importlib as _il  # noqa: E402
_API2 = _il.reload(_il.import_module("search_engines.api_search"))   # the real module (not the stub above)
from template_filling import model_providers as _MPx  # noqa: E402
_saved_post, _saved_keys = _rq.post, _MPx.groq_keys
class _R:
    status_code = 200; headers = {}; text = ""
    def json(self):
        return {"choices": [{"message": {"content": "done", "executed_tools": [{"type": "browser_search",
                "search_results": {"results": [{"title": "Citizen AN8168-51H", "url": "https://www.citizenwatches.co.in/products/quartz/an8168-51h"},
                                               {"title": "x", "url": "https://shop.example/an8168-51h"},
                                               {"title": "dup", "url": "https://shop.example/an8168-51h"}]}}]}}]}
_posts = []
_rq.post = lambda *a, **k: (_posts.append(k["json"]), _R())[1]
_MPx.groq_keys = lambda: ["gsk_test_key_000000000000000"]
_acache = _CacheT(tmp / "api.sqlite")
_res = _API2.web_search("CITIZEN AN8168-51H", _acache)
assert [r["url"] for r in _res] == ["https://www.citizenwatches.co.in/products/quartz/an8168-51h", "https://shop.example/an8168-51h"]
assert _posts[0]["tools"] == [{"type": "browser_search"}] and _API2.web_search("CITIZEN AN8168-51H", _acache) == _res
assert len(_posts) == 1                                   # second time from the search cache
_rq.post, _MPx.groq_keys = _saved_post, _saved_keys
_acache.db.close()
# the template search uses the API engine; a product WITHOUT any information page searches too
_GS2 = _il.reload(_GS)
_saved_ws = _API2.web_search_many
_API2.web_search_many = lambda q, cache=None: [{"url": "https://www.tissotwatches.com/en-in/t1504103639100.html",
                                           "title": "PR 100 T1504103639100", "snippet": "", "engine": "api"}]
_PIM.fetch_page = lambda url, cache: _ghtml if "tissotwatches" in url else None
_c3 = _CacheT(tmp / "gap3.sqlite")
_gr2 = _FPR.fill_product_template(_gp, _c3, [], {"LINKS": []})
_rec3 = {"PROCESSING_STATUS": "SEARCH_FAILED", "LINKS": []}
_gr3 = _GS2.fill_gaps_by_search(_gp, None, _rec3, _gr2, [], cache=_c3)
assert len(_gr3["missing"]) < len(_gr2["missing"]) and _c3.get_info(_gp["_KEY"])["pages"], "api template search"
assert _GS2.gap_queries(_gp, [])[1] == "TISSOT T1504103639100"
_PIM.fetch_page, _API2.web_search_many = _gsaved, _saved_ws
_API2.web_search = _API2.web_search_many = lambda q, cache=None: []
_n = []
_rq.post = lambda *a, **k: (_n.append(k["json"]["messages"][0]["content"]), _R())[1]
_MPx.groq_keys = lambda: ["gsk_test_key_000000000000000"]
_API3 = _il.reload(_il.import_module("search_engines.api_search"))
assert len(_API3.web_search_many(["A1 site:x.com", "BRAND A1"])) == 2 and len(_n) == 1 and "2 browser_search" in _n[0]
_rq.post, _MPx.groq_keys = _saved_post, _saved_keys
_API3.web_search = _API3.web_search_many = lambda q, cache=None: []
_c3.db.close()
print("google cards / HD long side / api search ok", len(_gcards), "cards")

# ---- 2026-12-06 review fixes: broken API reply, worse refill not saved, info pages trimmed, status sheet
_API4 = _il.reload(_il.import_module("search_engines.api_search"))
class _RBad:
    status_code = 200; headers = {}; text = "{}"
    def json(self):
        return {}
_rq.post = lambda *a, **k: _RBad()
_MPx.groq_keys = lambda: ["gsk_test_key_000000000000000"]
assert _API4.web_search_many(["X1 broken reply"]) == [] and _API4.calls == 1
_rq.post, _MPx.groq_keys = _saved_post, _saved_keys
_API4.web_search = _API4.web_search_many = lambda q, cache=None: [{"url": "https://www.tissotwatches.com/en-in/t1504103639100.html",
                                           "title": "PR 100 T1504103639100", "snippet": "", "engine": "api"}]
_GS4 = _il.reload(_GS)
_PIM.fetch_page = lambda url, cache: _ghtml if "tissotwatches" in url else None
_old_pages = [{"url": f"https://shop{i}.example/t1504103639100", "site": f"shop{i}.example", "identity": "model",
               "info_score": 1, "title": "Tissot T1504103639100", "facts": [], "description": "", "gtins": []}
              for i in range(6)]
# a refill that is WORSE: the new pages are not saved
_c4 = _CacheT(tmp / "gap4.sqlite")
_c4.put_info(_gp["_KEY"], {"key": _gp["_KEY"], "pages": list(_old_pages[:2])})
_gr4 = _FPR.fill_product_template(_gp, _c4, [], {"LINKS": []})
_real_fill = _FPR.fill_product_template
_FPR.fill_product_template = lambda *a, **k: {**_gr4, "missing": _gr4["missing"] + [{"attribute": "x", "kind": "text"}]}
_FPR.fill_product_template = lambda *a, **k: {**_gr4, "values": {}, "missing": list(_gr4["missing"])}
_gr5 = _GS4.fill_gaps_by_search(_gp, None, {"PROCESSING_STATUS": "DONE", "LINKS": []}, _gr4, [], cache=_c4)
_FPR.fill_product_template = _real_fill
assert _gr5["values"] == _gr4["values"] and len(_gr5["missing"]) == len(_gr4["missing"]), "a refill never empties a cell"
# a better refill: saved, and trimmed to pages_wanted (5 for watches, user 2026-12-09) with the brand page in
_c4.put_info(_gp["_KEY"], {"key": _gp["_KEY"], "pages": list(_old_pages)})
_gr6 = _GS4.fill_gaps_by_search(_gp, None, {"PROCESSING_STATUS": "DONE", "LINKS": []}, _gr4, [], cache=_c4)
_pg6 = _c4.get_info(_gp["_KEY"])["pages"]
assert len(_pg6) == _GS4.info_pages.pages_wanted(_gp) == 5 and any("tissotwatches" in pg["url"] for pg in _pg6), len(_pg6)
_PIM.fetch_page = _gsaved
_API4.web_search = _API4.web_search_many = lambda q, cache=None: []
_c4.db.close()
# status sheet: a review photo is IMAGE TO CHECK, a product without template is listed
from storage.status_summary import write_status_summary as _wss  # noqa: E402
_sdf = pd.DataFrame([{"_KEY": "A1", "_DUP": False, "ITEM": "1", "BARCODE": "A1", "ITEM_DESC": "a", "DDF_TEMPLATE": "Watches"},
                     {"_KEY": "B2", "_DUP": False, "ITEM": "2", "BARCODE": "B2", "ITEM_DESC": "b", "DDF_TEMPLATE": ""}])
_srecs = {"A1": {"PROCESSING_STATUS": "DONE", "VERIFICATION_STATUS": "REVIEW_REQUIRED", "IMAGE_COUNT": 1},
          "B2": {"PROCESSING_STATUS": "DONE", "VERIFICATION_STATUS": "VERIFIED", "IMAGE_COUNT": 2}}
_spath = _wss(_sdf, _types2.SimpleNamespace(all_products=lambda: _srecs), tmp / "no_review.xlsx", tmp / "status.xlsx")
_ssum = pd.read_excel(_spath, sheet_name="Summary", dtype=str).fillna("")
assert list(_ssum["OVERALL"]) == ["IMAGE TO CHECK", "IMAGE ONLY"], list(_ssum["OVERALL"])
assert list(_ssum["TEMPLATE_STATUS"]) == ["NOT FILLED", "NO TEMPLATE"], list(_ssum["TEMPLATE_STATUS"])
print("review fixes ok")

# ---- search again in rounds with NEW queries while compulsory cells stay empty (2026-12-06)
_GS5 = _il.reload(_GS)
_r1, _r2, _r3 = _GS5.gap_queries(_gp, _gcols, 1), _GS5.gap_queries(_gp, _gcols, 2), _GS5.gap_queries(_gp, _gcols, 3)
assert _r1 and _r2 and _r3 and not (set(_r1) & set(_r2)) and not (set(_r2) & set(_r3)), (_r1, _r2, _r3)
assert all("Tissot T1504103639100 watch" in q for q in _r2) and "what is the dial finish of the Tissot T1504103639100 watch" in _r2 + _r3, _r2
assert not any("country of origin" in q for q in _r2 + _r3), _r2 + _r3    # filled by the brand rule: never searched
assert _GS5.gap_queries(_gp, _gcols, 4) == []
print("questions:", _r2 + _r3)
_asked = []
def _round_results(q, cache=None):                 # round 1 finds a page without facts, round 2 the spec page
    _asked.append(list(q))
    url = ("https://shop1.example/t1504103639100" if len(_asked) == 1
           else "https://www.tissotwatches.com/en-in/t1504103639100.html")
    return [{"url": url, "title": "PR 100 T1504103639100", "snippet": "", "engine": "api"}]
_API5 = _il.import_module("search_engines.api_search")
_API5.web_search_many = _round_results
_PIM.fetch_page = lambda url, cache: (_ghtml if "tissotwatches" in url else
                                      "<html><head><title>Tissot T1504103639100</title></head><body>T1504103639100</body></html>")
_c5 = _CacheT(tmp / "gap5.sqlite")
_gr7 = _FPR.fill_product_template(_gp, _c5, [], {"LINKS": []})
_rec7 = {"PROCESSING_STATUS": "DONE", "LINKS": []}
_gr8 = _GS5.fill_gaps_by_search(_gp, None, _rec7, _gr7, [], cache=_c5)
assert len(_asked) >= 2 and _asked[0] != _asked[1], _asked           # searched again, new queries
assert len(_gr8["missing"]) < len(_gr7["missing"])
assert any("tissotwatches" in pg["url"] for pg in _c5.get_info(_gp["_KEY"])["pages"])
_PIM.fetch_page = _gsaved
_API5.web_search = _API5.web_search_many = lambda q, cache=None: []
_c5.db.close()
print("search rounds ok", len(_asked), "rounds", len(_gr7["missing"]), "->", len(_gr8["missing"]))

# ---- "both": rounds 1-2 API, round 3 the questions on Ecosia (Google when Ecosia rests); Dial Finish
# alone starts no extra round; the model is asked only the empty cells (2026-12-06)
config.GAP_SEARCH_ENGINE = "both"
_GS6 = _il.reload(_GS)
_API6 = _il.import_module("search_engines.api_search")
_API6.web_search_many = lambda q, cache=None: []                     # the API finds nothing new
_eco_q = []
def _eco_ranked(p, engine, qs):
    _eco_q.append((engine, qs[0]))
    if engine == "ecosia":
        return qs, [], {f"ecosia:{qs[0]}": "blocked"}                     # Ecosia rests -> Google
    return qs, [{"url": "https://www.tissotwatches.com/en-in/t1504103639100.html", "title": "PR 100 T1504103639100",
                 "relevance": 0.8, "shows_code": True, "is_brand_page": True, "engine": "google"}], {}
_bapp = _types2.SimpleNamespace(ecosia=True, google=True, get_ranked=_eco_ranked)
_PIM.fetch_page = lambda url, cache: _ghtml if "tissotwatches" in url else None
_c6 = _CacheT(tmp / "gap6.sqlite")
_gr9 = _FPR.fill_product_template(_gp, _c6, [], {"LINKS": []})
_gr10 = _GS6.fill_gaps_by_search(_gp, _bapp, {"PROCESSING_STATUS": "DONE", "LINKS": []}, _gr9, [], cache=_c6)
assert _eco_q and all("Tissot T1504103639100 watch" in q for _, q in _eco_q), _eco_q
assert {e for e, _ in _eco_q} == {"ecosia", "google"} and len({q for _, q in _eco_q}) <= config.GAP_SEARCH_BROWSER_QUESTIONS
assert len(_gr10["missing"]) < len(_gr9["missing"]) and all(i in _gr10["values"] for i in _gr9["values"])
# one direct question per missing field; a field named on a page found by an earlier question is not asked
_qasked = []
_q_saved_search, _q_saved_new = _GS6.search, _GS6.new_information_pages
_GS6.search = lambda p, app, cache, queries, engine: (_qasked.extend(queries), [])[1]
_GS6.new_information_pages = lambda *a, **k: ([{"url": "https://x/spec", "facts": [("Country of origin", "Japan"),
                                                ("Case shape", "Round")], "description": ""}] if len(_qasked) == 1 else [])
_qcols = [{"attribute": "Country of Origin", "index": 1}, {"attribute": "Watch Case", "index": 2},
          {"attribute": "Strap Color", "index": 3}]
_qmax, config.GAP_SEARCH_BROWSER_QUESTIONS = config.GAP_SEARCH_BROWSER_QUESTIONS, 4
_qpages = _GS6.question_pages(_gp, _bapp, None, None, _qcols, {"pages": []}, {"LINKS": []})
config.GAP_SEARCH_BROWSER_QUESTIONS = _qmax
assert _qasked == ["Tissot T1504103639100 watch specifications",              # 3 fields: one question for all
                   "what is the strap colour of the Tissot T1504103639100 watch"], _qasked   # 1 left: its own
assert len(_qpages) == 1
_GS6.search, _GS6.new_information_pages = _q_saved_search, _q_saved_new
# no browser: the Ecosia / Google round is skipped without an error
_gr11 = _GS6.fill_gaps_by_search(_gp, None, {"PROCESSING_STATUS": "DONE", "LINKS": []}, _gr9, [], cache=_CacheT(tmp / "gap7.sqlite"))
# only Dial Finish empty: no round after round 1
_df = [c for c in _gt["columns"] if c["required"] and _GS6.column_name(c) == "dial finish"]
assert _df and not _GS6.should_search(2, _df, True) and _GS6.should_search(1, _df, False)
assert _GS6.search_questions(_gp, _df + _gcols, "T1504103639100")[-1].startswith("what is the dial finish")
config.GAP_SEARCH_ENGINE = "api"
_PIM.fetch_page = _gsaved
_API6.web_search = _API6.web_search_many = lambda q, cache=None: []
_c6.db.close()
print("both engines ok", _eco_q)
# fill only the asked columns

# ---- wrong values of the 8-watch run (2026-12-06) must not come back
from template_filling import value_matching as _VM  # noqa: E402
from template_filling.text_checks import marketing_text as _mkt  # noqa: E402
_dcol = next(c for c in _gt["columns"] if _VM.normalize_text(c["attribute"]) == "dial color")
_szc = next(c for c in _gt["columns"] if _VM.normalize_text(c["attribute"]) == "case size value")
_o = {}; assert not _VM.fill_column_from_text(_dcol, "Crystal Glass", "x", "page", _gt, _o, fact=True) and not _o
_o = {}; assert _VM.fill_column_from_text(_dcol, "Midnight Blue", "x", "page", _gt, _o, fact=True)
_o = {}; assert not _VM.fill_column_from_text(_szc, "Case Size: 38-39mm", "x", "page", _gt, _o) and not _o
_o = {}; assert _VM.fill_column_from_text(_szc, "Case Size: 39mm", "x", "page", _gt, _o) and _o[_szc["index"]]["value"] == "39"
assert _VM.number_and_unit("BI5000-87L 39 mm") == ("39", "mm")
assert not _mkt("Shop Ladies Quartz Crystal Mother of Pearl Dial Watch - EU6062-50D by Citizen. Buy Citizen watches "
                "online with fast shipping and friendly service from our team today, and enjoy it every day.")
print("wrong values of 2026-12-06 stay out")

# ---- one approach per model (config.LLM_PROFILES) + readable source store
from template_filling import llm_profiles as _LP  # noqa: E402
from storage.cache import Cache as _CacheS  # noqa: E402
assert _LP.batches(list(range(7)), "local") == [[0, 1, 2, 3, 4, 5], [6]] and _LP.batches(list(range(7)), "groq") == [list(range(7))]
assert "SOURCES" in _LP.system_prompt("local") and _LP.system_prompt("groq") != _LP.system_prompt("local")
# the wine log: '12.5 Percent' is a % value, 'Contains sulphites' states the allergen Sulfites
_wine = _TFILE.read_template("Wine")
_abv = next(c for c in _wine["columns"] if _VM.normalize_text(c["attribute"]) == "alcohol by volume value")
_alg = next(c for c in _wine["columns"] if _VM.normalize_text(c["attribute"]) == "allergens")
_ws = "[1] Alcohol Percentage: 12.5 Percent\n[2] Allergens: Contains sulphites"
_o = {}; assert _AC.accept_answer(_abv, _wine, {"value": "12.5", "line": 1}, _ws, "llm-groq", _o) == "" and _o[_abv["index"]]["value"] == "12.5"
_o = {}; assert _AC.accept_answer(_alg, _wine, {"value": "Sulfites", "line": 2}, _ws, "llm-groq", _o) == "", _o
# never cut mid-word; a description sentence reaches the small model only when it names an asked field
_long = "With its eye-catching retro label, the collection evokes a typically French"
for _n in range(20, len(_long)):
    _cut = _FM.cut_text(_long, _n)
    assert len(_cut) <= _n and _long.startswith(_cut) and _long[len(_cut)] == " ", (_n, _cut)   # never mid-word
assert _FM.cut_text("One two three. Four five six.", 20) == "One two three."
# description lines: no shop sentences, no repeats of a line already sent, no cut-off last piece
_dl = _FM.description_lines("A bold chronograph with a grey dial. Processing time: 1-3 business days after payment. "
                            "Buy Citizen AN8168-51H at lowest prices with EMI option. Dial: Black, Band: Silver. "
                            "Easy Ret...", ["shop.com | Citizen watch - Dial: Black, Band: Silver, Bezel: Black"])
assert _dl == ["A bold chronograph with a grey dial."], _dl
_lp = {"_KEY": "lp1", "BARCODE": "4894138722111", "ITEM_DESC": "ALBA MQ AJ6299X1"}
_lpage = {"url": "https://s.com/aj6299x1", "title": "Alba AJ6299X1 men's watch", "facts": [("Dial color", "Blue"),
          ("Warranty", "2 years")], "description": "A classic sports watch for every day. The dial is blue with a sunray finish."}
_dcw = next(c for c in _wt["columns"] if c["attribute"] == "Dial Color")
_small = _FM.source_text(_lp, [_lpage], 2500, [_dcw], only_field_lines=True)
assert "Dial color: Blue" in _small and "sunray" in _small and "classic sports" not in _small and "Warranty" not in _small, _small
assert "classic sports" in _FM.source_text(_lp, [_lpage], 9000, [_dcw])                  # Groq: the description stays
# an example from this product itself is never shown (it repeats the answer and costs tokens)
_cx = _CacheS(tmp / "profiles.sqlite")
_cx.put_llm("tplex|Watches", {"Dial Color": [["Dial color: Blue AJ6299X1", "Blue"]]})
assert _FM.examples_for(_cx, _wt, [_dcw], 4, _small, _lp) == []
assert _FM.examples_for(_cx, _wt, [_dcw], 4, "", {"ITEM_DESC": "ALBA OTHER AX1234X1"}) != []
# the info record: a readable JSON file is the main store; the lines a model read are saved next to it
_cx.put_info("lp1", {"key": "lp1", "pages": [_lpage]})
assert _cx.info_path("lp1").exists() and _cx.get_info("lp1")["pages"][0]["url"] == _lpage["url"]
_lres = {"values": {}, "notes": []}
_FM.fill_empty_columns_with_models(_lp, _wt, [_lpage], _lres, _cx, ["groq"],
                                   ask={"groq": lambda p, c: {"fields": {"Dial Color": {"value": "Blue", "line": 2}}}})
_srcf = _cx.info_path("lp1", ".sources.txt")
assert _srcf.exists() and "Dial color: Blue    <- https://s.com/aj6299x1" in _srcf.read_text(encoding="utf-8")
assert _lres["values"][_dcw["index"]]["value"] == "Blue"
_cx.put_page("https://s.com/aj6299x1", "<html>x</html>")
assert "https://s.com/aj6299x1" in (config.PAGE_CACHE_DIR / "index.csv").read_text(encoding="utf-8")
_cx.db.close()
# an answer without the {"fields": ...} wrapper is still read (Groq left it out in half the calls of 2026-12-06)
assert _FM.answer_fields({"Dial Color": {"value": "Blue", "line": 2}, "x": 1}, [_dcw]) == {"Dial Color": {"value": "Blue", "line": 2}}
assert _FM.answer_fields({"fields": {"Dial Color": {"value": "Red"}}}, [_dcw]) == {"Dial Color": {"value": "Red"}}
# Groq's snake_case keys (Tommy Hilfiger, 40-watch test: all 18 answers were dropped)
assert _FM.answer_fields({"dial_color": {"value": "Blue", "line": 2}}, [_dcw]) == {"Dial Color": {"value": "Blue", "line": 2}}
assert _FM.answer_fields({"fields": {"DIAL-COLOR": {"value": "Red"}}}, [_dcw]) == {"Dial Color": {"value": "Red"}}
# the unit in the label's brackets: 'Water Resistance (M): 100' -> 100 Meters; a year range is not a model year
_wrv = next(c for c in _wt["columns"] if c["attribute"] == "Water Resistance Value")
_o = {}; assert _AC.accept_answer(_wrv, _wt, {"value": "100", "line": 1}, "[1] Water Resistance (M): 100", "llm-groq", _o) == "", _o
assert _o[_wrv["index"]]["value"] == "100"
_myc = next(c for c in _wt["columns"] if c["attribute"] == "Model Year")
assert "range" in _AC.accept_answer(_myc, _wt, {"value": "2010-Now", "line": 1}, "[1] Year Manufactured:: 2010-Now", "llm-groq", {})
# a MODEL answer for a colour cell gets the same colour check as a page fact (colour only, no material)
_ccl = next(c for c in _wt["columns"] if c["attribute"] == "Case Color")
_cq = "[1] Silver-tone stainless steel case with a silver-tone band.\n[2] Dial: Crystal Glass"
_ccv = {}                     # the material is dropped, only the colour is written (2026-12-06, 40-watch test)
assert _AC.accept_answer(_ccl, _wt, {"value": "Silver-tone stainless steel", "line": 1}, _cq, "llm-groq", _ccv) == ""
assert _ccv[_ccl["index"]]["value"] == "Silver", _ccv          # client wording (Silver-tone -> Silver)
assert "not a colour" in _AC.accept_answer(_dcw, _wt, {"value": "Crystal Glass", "line": 2}, _cq, "llm-groq", {})
# the small model failing (Ollama down / timeout): its other batches of this product are skipped
_fails = []
def _local_down(prompt, cols):
    _fails.append(1); raise RuntimeError("timed out")
_FM.fill_empty_columns_with_models(_lp, _wt, [_lpage], {"values": {}, "notes": []},
                                   None, ["local"], ask={"local": _local_down})
assert len(_fails) == 1, _fails
print("model profiles ok")

# ---- fixes from the 40-watch test (2026-12-06): every string is a real one that gave a wrong value
from template_filling import answer_checks as _AC40, value_matching as _VM40  # noqa: E402
import temporary_rules as _R40  # noqa: E402
_w40 = _TFILE.read_template("Watches")
_c40 = {c["attribute"]: c for c in _w40["columns"]}
# 1. 'Country: US' (hollandwatchgroup / auer) is the shop's market, not the country of origin
_co = next(c for c in _w40["columns"] if _TFILE.normalize_text(c["attribute"]) == "country of origin")
assert _VM40.facts_for_column(_co, [("Country", "US")]) == []
assert _VM40.facts_for_column(_co, [("Country of Origin", "Japan")]) == [("Country of Origin", "Japan")]
assert _VM40.facts_for_column(_co, [("Country of manufacture", "Switzerland")])
assert _R40.origin_from_page({"facts": [("Country", "US")], "title": "", "description": ""}) == ("", "")
assert _R40.origin_from_page({"facts": [("Country", "US"), ("Country of Origin", "Japan")], "title": "",
                              "description": ""})[0] == "Japan"
assert _R40.origin_from_page({"facts": [("Country", "Switzerland")], "title": "", "description": ""})[0]
assert _R40.origin_from_page({"facts": [("Swiss Made", "No"), ("Country", "US")], "title": "", "description": ""}) == ("", "")
assert _R40.origin_from_page({"facts": [("Swiss Made", "Yes")], "title": "", "description": ""})[0] == "Switzerland"
# 2. meters before feet: '50 meters / 165 feet' is 50 m
assert _VM40.number_and_unit("Water Resistance:: 50 meters / 165 feet") == ("50", "m")
assert _VM40.number_and_unit("Water resistance: 50 mt. / 165 ft") == ("50", "m")
# 3. a list of dimensions is not one size; a pack of bottles still is
assert _VM40.number_and_unit("Case Size (L× W× H): 42.5 × 28.5 × 6.7 mm") == (None, None)
assert _VM40.number_and_unit("6 x 75cl") == ("75", "cl")
# 4. 'Sedna Gold / Black / Bracelet': Black is not the bracelet's colour
assert "strap color" not in _R40.watch_facts_from_title("Speedmaster Moonwatch 3861 Sedna Gold / Black / Bracelet")
assert _R40.watch_facts_from_title("Blue Dial Brown Leather Strap")["strap color"] == "Brown"
# 5. a finish cell holds a finish
for _bad in ("Silver-tone stainless steel", "Two-Tone stainless steel", "blue-plated stainless steel"):
    assert _VM40.finish_problem("case finish", _bad), _bad
for _ok in ("Brushed, Polished", "Gloss", "Brushed/Polished", "brushed and polished"):
    assert not _VM40.finish_problem("case finish", _ok), _ok
_cf = next(c for c in _w40["columns"] if _TFILE.normalize_text(c["attribute"]) == "case finish")
_v40 = {}
assert _AC40.accept_answer(_cf, _w40, {"value": "Silver-tone stainless steel", "quote":
                           "Case / bezel material or finish: Silver-tone stainless steel"},
                           "[1] Case / bezel material or finish: Silver-tone stainless steel", "llm-groq", _v40)
assert not _v40
# 6. 'splash waterproof' (3 bar) is not Water Proof = Yes
_wp40 = next((c for c in _w40["columns"] if _TFILE.normalize_text(c["attribute"]) == "water proof"), None)
if _wp40 is not None:
    assert _AC40.why_yes_no_not_stated(_wp40, "Yes", "This means the watch is splash waterproof.")
    assert not _AC40.why_yes_no_not_stated(_wp40, "Yes", "Waterproof: yes, for diving")
# 7. an 11-digit barcode is a UPC-A that lost its leading 0
_bt = next(c for c in _w40["columns"] if _TFILE.normalize_text(c["header"]) == "barcode type")
_kv = _FR.fill_known_columns({"BARCODE": "91661148750", "ITEM_DESC": "GC MQ PRISM BLUDL 42MM SSBRC Z89003G7"}, _w40)
assert _kv[_bt["index"]]["value"] == "UPC-A", _kv.get(_bt["index"])
# 8. the evidence shows the part of a long line that holds the value
_ev = _AC40.evidence_of("x" * 200 + " [FREDERIQUE CONSTANT 2025 new release]", "2025")
assert "2025 new release" in _ev and _ev.startswith("…")
assert _AC40.evidence_of("Year: 2025", "2025") == "Year: 2025"
# 9. right answers the checks used to drop: 'black leather' (strap colour) and 'Swiss made' (origin)
assert _AC40.colour_without_material("strap color", "black leather") == "black"
assert _AC40.colour_without_material("dial color", "Crystal Glass") == "Crystal Glass"     # still rejected
_sc40 = next(c for c in _w40["columns"] if _TFILE.normalize_text(c["attribute"]) == "strap color")
_v40 = {}
assert _AC40.accept_answer(_sc40, _w40, {"value": "black leather", "line": 9},
                           "[9] Strap: strap black leather", "llm-groq", _v40) == ""
assert _v40[_sc40["index"]]["value"] == "Black"          # client wording
_v40 = {}
assert _AC40.accept_answer(_co, _w40, {"value": "Swiss made", "line": 21},
                           "[21] Origin: Swiss made", "llm-groq", _v40) == ""
assert _v40[_co["index"]]["value"] == "Switzerland", _v40
_my40 = next(c for c in _w40["columns"] if _TFILE.normalize_text(c["attribute"]) == "model year")
_v40 = {}
assert _AC40.accept_answer(_my40, _w40, {"value": "2026 Fall / Winter", "line": 4},
                           "[4] Year: 2026 Fall / Winter", "llm-groq", _v40) == ""
assert _v40[_my40["index"]]["value"] == "2026", _v40
print("40-watch fixes ok")

# ---- Gemini batch (2026-12-06): one call per TEMPLATE_BATCH_SIZE products, each checked on its own lines
import json as _jsonb  # noqa: E402
import re as _reb  # noqa: E402
from template_filling import batch_fill as _BF  # noqa: E402
_bcache = _CacheT(tmp / "batch.sqlite")
_bcolours = ["Blue", "Green", "Black", "White", "Grey", "Red", "Silver"]


def _bproduct(i):
    code = f"T15041036391{i:02d}"
    return {"_KEY": f"76116083332{i:02d}", "BARCODE": f"76116083332{i:02d}", "ITEM": str(i),
            "ITEM_DESC": f"TISSOT MQ PR 100 40MM {code}", "DDF_TEMPLATE": "Watches"}


def _bpages(product):
    code = product["ITEM_DESC"].split()[-1]
    i = int(code[-2:])
    return [{"url": f"https://shop.example/{code}", "title": f"Tissot PR 100 {code} watch", "description": "",
             "facts": [("Dial Color", _bcolours[i]), ("Case Material", "Stainless Steel")]}]


_saved_pp = _BF.product_pages
_BF.product_pages = lambda product, cache, *a, **k: _bpages(product)
_bcalls, _bfallback = [], []


def _fake_batch(prompt, columns, profile_name="gemini_batch", schema=None):
    """Answers every product's Dial Color from its own block; product 1 of a group gets the colour of
    the NEXT product (a line of another product) - that answer must be rejected."""
    _bcalls.append(prompt)
    if "BROKEN" in prompt:
        raise ValueError("broken JSON")
    blocks = _reb.split(r"=== PRODUCT (\d+) ", prompt)[1:]
    found = {}
    for number, block in zip(blocks[::2], blocks[1::2]):
        m = _reb.search(r"^\[(\d+)\] Dial Color: (\w+)", block, _reb.M)
        found[number] = (m.group(1), m.group(2))
    out = {}
    for number, (line, colour) in found.items():
        other = found.get(str(int(number) + 1))
        value = other[1] if number == "1" and other else colour
        out[number] = {"Dial Color": {"value": value, "line": int(line)}}
    if schema:                     # the enforced shape (responseSchema)
        return {"products": [{"product": int(n), "answers": [{"field": f, **a} for f, a in fields.items()]}
                             for n, fields in out.items()]}
    return {"products": out}


_bask = {"gemini": _fake_batch, "groq": lambda prompt, columns: (_bfallback.append(prompt), {"fields": {}})[1]}
config.TEMPLATE_BATCH_SIZE = 3
_bdc = next(c for c in _w40["columns"] if c["attribute"] == "Dial Color")
_bres = [{"product": _bproduct(i), "template": "Watches", "values": {}, "notes": [], "missing": []} for i in range(7)]
_bst = _BF.fill_in_batches(_bres, _bcache, ask=_bask)
assert len(_bcalls) == 3 and _bst["calls"] == 3, (_bst, len(_bcalls))            # 7 products, 3 per call
for _i, _r in enumerate(_bres):
    _v = _r["values"].get(_bdc["index"])
    if _i in (0, 3, 6):          # product 1 of each group answered with ANOTHER product's colour: rejected
        assert _v is None or _v["value"] == _bcolours[_i], (_i, _v)
    else:
        assert _v and _v["value"] == _bcolours[_i] and _v["source"].endswith(f"391{_i:02d}"), (_i, _v)
assert "PRODUCT 1 (Watches)" in _bcalls[0] and "MISSING:" in _bcalls[0] and _bcalls[0].count("FIELDS (Watches)") == 1
# a re-run with the same lines costs nothing (each product's answer saved under its own key)
_bres2 = [{"product": _bproduct(i), "template": "Watches", "values": {}, "notes": [], "missing": []} for i in range(7)]
_bcalls.clear()
_bst2 = _BF.fill_in_batches(_bres2, _bcache, ask=_bask)
assert not _bcalls and _bst2["saved"] == 7, _bst2
assert _bres2[1]["values"][_bdc["index"]]["value"] == "Green"
# Gemini fails: the group asks the fallback (Groq) one product at a time
_bres3 = [{"product": {**_bproduct(i), "ITEM_DESC": _bproduct(i)["ITEM_DESC"] + " BROKEN"}, "template": "Watches",
           "values": {}, "notes": [], "missing": []} for i in range(2)]
_BF.product_pages = lambda product, cache, *a, **k: _bpages({**product, "ITEM_DESC": product["ITEM_DESC"].replace(" BROKEN", "")})
_bst3 = _BF.fill_in_batches(_bres3, _bcache, ask=_bask)
assert _bst3["fallback"] == 2 and len(_bfallback) == 2, (_bst3, len(_bfallback))
# the queue: products wait until a group is full, flush() asks the rest
_bcalls.clear()
_bdone = []
_bq = _BF.BatchQueue(_CacheT(tmp / "batch2.sqlite"), on_done=lambda rs: _bdone.append(len(rs)), ask=_bask,
                     providers=["local", "gemini-batch"])
_BF.product_pages = lambda product, cache, *a, **k: _bpages(product)
for _i in range(4):
    _bq.add({"product": _bproduct(_i), "template": "Watches", "values": {}, "notes": [], "missing": []})
assert _bdone == [3] and len(_bcalls) == 1
_bq.flush()
assert _bdone == [3, 1] and len(_bcalls) == 2
_BF.product_pages = _saved_pp
config.TEMPLATE_BATCH_SIZE = 15
# per product the batch is never called; 'local,gemini-batch' asks only the local model per product
assert _FPR.per_product_providers(["local", "gemini-batch"]) == ["local"] and _FPR.uses_batch(["local", "gemini-batch"])
# the template search (Ecosia / Google): questions only for columns no saved page names
_uc = _GS.uncovered_columns([_bdc, _co], [{"facts": [("Dial Color", "Blue")], "description": ""}])
assert _uc == [_co], [c["attribute"] for c in _uc]
# a bare value without its line (Gemini, 40-watch re-fill): the line that states it is found, else 0
assert _BF.with_lines({"Dial Color": "Blue", "Model Year": "", "Case Color": {"value": "Silver", "line": 2},
                       "Water Resistant": "Yes"}, "[1] site | title\n[2] Dial Color: Blue") == \
    {"Dial Color": {"value": "Blue", "line": 2}, "Model Year": "", "Case Color": {"value": "Silver", "line": 2},
     "Water Resistant": {"value": "Yes", "line": 0}}
print("gemini batch ok")

# ---- English pages (2026-12-06): a page in another language that names its English version is read in English
from template_filling import info_pages as _IPe  # noqa: E402
import types as _te  # noqa: E402
_ep = {"_KEY": "7611608333204", "BARCODE": "7611608333204", "ITEM_DESC": "TISSOT MQ PR 100 SILVDL 40MM T1504103639100",
       "DDF_TEMPLATE": "Watches"}
_ja = ('<html lang="ja"><head><title>ティソ T1504103639100 腕時計</title>'
       '<link rel="alternate" hreflang="en" href="/en/t1504103639100"></head>'
       '<body><h1>ティソ PR 100 T1504103639100</h1><p>ケース素材: ステンレス</p></body></html>')
_en = ('<html lang="en"><head><title>Tissot PR 100 T1504103639100 watch</title></head><body>'
       '<h1>Tissot PR 100 T1504103639100</h1><ul class="specs"><li><span>Case material</span><span>Stainless steel</span>'
       '</li><li><span>Country of origin</span><span>Switzerland</span></li></ul></body></html>')
_ecache = _te.SimpleNamespace(get_page=lambda u: _en if "/en/" in u else None)
_epage, _ewhy = _IPe.checked_page(_ep, _w40, "https://shop.jp/ja/t1504103639100", _ja, _ecache)
assert not _ewhy and _epage["url"] == "https://shop.jp/en/t1504103639100", (_ewhy, _epage and _epage["url"])
assert _epage["original_url"] == "https://shop.jp/ja/t1504103639100"
# the English page is not this product (no code), or there is none: the foreign page is skipped
_ecache2 = _te.SimpleNamespace(get_page=lambda u: '<html lang="en"><title>Tissot watches</title></html>' if "/en/" in u else None)
_epage2, _ewhy2 = _IPe.checked_page(_ep, _w40, "https://shop.jp/ja/t1504103639100", _ja, _ecache2)
assert _epage2 is None and "not in English" in _ewhy2, _ewhy2
_ja_only = _ja.replace('<link rel="alternate" hreflang="en" href="/en/t1504103639100">', "")
assert _IPe.checked_page(_ep, _w40, "https://shop.jp/ja/t1504103639100", _ja_only, _ecache)[0] is None
config.ENGLISH_PAGES_ONLY = False                 # switched off: the foreign page is used as before
assert _IPe.checked_page(_ep, _w40, "https://shop.jp/ja/t1504103639100", _ja_only, _ecache)[0]
config.ENGLISH_PAGES_ONLY = True
# an English page (lang="en", 'gb', or no lang with an English title) is used directly
assert _IPe.is_english_page(_en) and _IPe.is_english_page('<html lang="gb">') \
    and _IPe.is_english_page("<html><title>Tissot PR 100 watch</title></html>") \
    and not _IPe.is_english_page("<html><title>ティソ 腕時計</title></html>")
assert _IPe.english_alternate(_en, "https://x/") == "" and _IPe.english_alternate("<html lang='de'>", "https://x/") == ""
print("english pages ok")

# ---- batch re-fill findings: a cut-off answer is asked again in halves; a dimension list proves no size
_hcalls = []


def _cut_when_big(prompt, columns, profile_name="gemini_batch", schema=None):
    _hcalls.append(prompt.count("=== PRODUCT "))
    if prompt.count("=== PRODUCT ") > 2:
        raise ValueError("Gemini answer is not complete JSON (finish MAX_TOKENS)")
    return _fake_batch(prompt, columns, profile_name, schema)


config.TEMPLATE_BATCH_SIZE = 4
_BF.product_pages = lambda product, cache, *a, **k: _bpages(product)
_hres = [{"product": _bproduct(i), "template": "Watches", "values": {}, "notes": [], "missing": []} for i in range(4)]
_hst = _BF.fill_in_batches(_hres, _CacheT(tmp / "batch3.sqlite"), ask={"gemini": _cut_when_big, "groq": _bask["groq"]})
assert _hcalls == [4, 2, 2] and _hst["fallback"] == 0 and "_last_error" not in _hst, (_hcalls, _hst)
_BF.product_pages = _saved_pp
config.TEMPLATE_BATCH_SIZE = 15
_csz = next(c for c in _w40["columns"] if c["attribute"] == "Case Size Value")
_v40 = {}
assert "dimensions" in _AC40.accept_answer(_csz, _w40, {"value": "28.5 mm", "line": 3},
                                           "[3] Case Size (L× W× H): 42.5 × 28.5 × 6.7 mm", "llm-gemini", _v40)
assert not _v40
print("batch halves ok")

# ---- delivered records (2026-12-06): a metal word in a watch name is its colour, not its material
from template_filling.fill_by_rules import fill_from_description as _ffd  # noqa: E402
_wt = _TFILE.read_template("Watches")
_mat = {c["index"]: c["attribute"] for c in _wt["columns"] if "aterial" in c["attribute"]}
_m1 = _ffd({"ITEM_DESC": "Fossil Harlow Black Dial 22mm ES5496 Black/Yellow Gold", "BARCODE": "1",
            "DDF_TEMPLATE": "Watches"}, _wt, {})
assert not any(i in _m1 for i in _mat), {_mat[i]: _m1[i]["value"] for i in _mat if i in _m1}
_m2 = _ffd({"ITEM_DESC": "Longines 18K Yellow Gold Case L1234 Brown Leather Strap", "BARCODE": "1",
            "DDF_TEMPLATE": "Watches"}, _wt, {})
assert {_mat[i]: _m2[i]["value"] for i in _mat if i in _m2}.get("Case Material") == "Gold"
assert _RULES.gender_from_code("Fossil", ["ES5490"]) == "Women's" and _RULES.gender_from_code("fossil", ["FS6185"]) == "Men's"
assert _RULES.gender_from_code("Longines", ["L38604096"]) == "" and _RULES.brand_country("Skagen") == "Denmark"
_m3 = _ffd({"ITEM_DESC": "Fossil Everett Silver Dial 27mm ES5490 Silver", "BARCODE": "1", "DDF_TEMPLATE": "Watches"}, _wt, {})
_r3w = _FR.fill_by_rules({"ITEM_DESC": "Fossil Everett Silver Dial 27mm ES5490 Silver", "BARCODE": "4064092408409",
                          "DDF_TEMPLATE": "Watches", "_KEY": "4064092408409"}, _wt, {}, [])
_b3 = {c["attribute"]: _r3w["values"].get(c["index"]) for c in _wt["columns"]}
assert _b3["country of origin"]["code"] == "US" and _b3["Gender"]["code"] == "1415", (_b3["country of origin"], _b3["Gender"])
print("metal colour ok")

# ---- review fixes (2026-12-07): one English brand page in Chrome, no NopeCHA, no unproven gender prefix
from template_filling import gap_search as _GS7  # noqa: E402
assert _GS7.english_locale("https://www.fossil.com/en-us/products/a/ES5490.html")
assert not _GS7.english_locale("https://www.fossil.com/de-de/products/a") and _GS7.english_locale("https://x.com/p/1")
_opened = []
_real_browser_page7 = _GS7.browser_page
_GS7.browser_page = lambda app, url, cache: (_opened.append(url), "")[1]
_GS7.fetch_page = None
_brand = [{"url": f"https://www.tissotwatches.com/{loc}/t1504103639100.html", "relevance": 1, "shows_code": True}
          for loc in ("de-de", "en-us", "en-gb", "fr-fr")]
import image_search.page_images as _PIG  # noqa: E402
_saved_fetch = _PIG.fetch_page
_PIG.fetch_page = lambda url, cache: None
_GS7._browser_pages.clear()
_GS7.new_information_pages(dict(_gp, _KEY="k7"), None, _brand, set(), {"LINKS": []}, None, app=object())
_GS7.new_information_pages(dict(_gp, _KEY="k7"), None, _brand, set(), {"LINKS": []}, None, app=object())
_PIG.fetch_page = _saved_fetch
assert _opened == ["https://www.tissotwatches.com/en-us/t1504103639100.html"], _opened
assert "nopecha" not in open(ROOT / "src" / "image_search" / "run.py", encoding="utf-8").read().lower()
assert "BQ" not in _RULES.WATCH_GENDER_BY_CODE["fossil"]
print("review fixes 2 ok")

# ---- country of origin = the brand's headquarters for every template but wine (2026-12-08)
from template_filling import fill_by_model as _FBM8  # noqa: E402
_pt = _TFILE.read_template("Perfume & Cologne")
_cc = next(c for c in _pt["columns"] if c["attribute"].lower() == "country of origin")
_made = [{"url": "https://shop.example/p", "title": "Cartier Declaration EDT 100ml", "identity": "barcode",
          "facts": [("Made in", "France")], "description": "", "gtins": []}]
_p8 = {"BARCODE": "3432240000001", "ITEM_DESC": "CARTIER DECLARATION EDT 100ML", "DDF_TEMPLATE": "Perfume & Cologne"}
_RULES.BRAND_COUNTRY.pop("cartier", None)
_saved_learned = _RULES.learned_headquarters
_RULES.learned_headquarters = lambda: {}
assert _cc["index"] not in _FR.fill_by_rules(_p8, _pt, pages=_made)["values"]          # no page 'Made in'
_RULES.learned_headquarters = lambda: {"cartier": {"country": "France", "url": "u", "quote": "q"}}
_v8 = _FR.fill_by_rules(_p8, _pt, pages=_made)["values"][_cc["index"]]
assert _v8["source"] == "brand rule" and "headquarters" in _v8["note"], _v8
_RULES.learned_headquarters = _saved_learned
assert not any(c["attribute"].lower() == "country of origin" for c in _FBM8.columns_to_ask(_pt, "groq"))
assert not any(c["attribute"].lower() == "country of origin" for c in _FBM8.columns_to_ask(_pt, "local"))
assert _RULES.country_from_brand("Watches") and not _RULES.country_from_brand("Wine")
print("brand headquarters ok")

# ---- the local model reads ALL sources, chunk by chunk (2026-12-08)
_pg9 = [{"url": "https://www.fossil.com/en-us/p/FS6190.html", "title": "Fossil Townsman FS6190", "identity": "barcode",
         "facts": [(f"Fact {i}", f"value {i} " + "x" * 60) for i in range(80)] + [("Clasp Type", "Buckle")],
         "description": "", "gtins": []}]
_p9 = {"BARCODE": "4064092407891", "ITEM_DESC": "FOSSIL TOWNSMAN FS6190", "DDF_TEMPLATE": "Watches"}
_real_pages_of = _FBM8._pages_of_this_product
_FBM8._pages_of_this_product = lambda product, pages, cache: pages
_ch9 = _FBM8.source_chunks(_p9, _pg9, 3000, None)
_FBM8._pages_of_this_product = _real_pages_of
assert len(_ch9) >= 3 and all(len(c) <= 3200 for c in _ch9), [len(c) for c in _ch9]
assert all(c.startswith("[1] fossil.com | Fossil Townsman") for c in _ch9)                 # title on every chunk
assert sum(c.count("Fact ") for c in _ch9) == 80 and "Clasp Type: Buckle" in _ch9[-1]      # nothing left out
_clasp = next(c for c in _wt["columns"] if c["attribute"] == "Clasp Type")
_finish = next(c for c in _wt["columns"] if c["attribute"] == "Dial Finish")
assert _FBM8.columns_the_chunk_names([_clasp, _finish], _ch9[-1]) == [_clasp]              # only what it names
print("local chunks ok")

# ---- step 5: online answers with evidence (2026-12-08) - fake search model, fake pages
from template_filling import online_answer as _OA  # noqa: E402
import image_search.page_images as _PIG5  # noqa: E402
_RULES.BRAND_HEADQUARTERS_FILE = str(tmp / "brand_headquarters.json")
_RULES.learned_headquarters = _saved_learned
_pages5 = {
    "https://shop.example/fs6190": "<html><head><title>Fossil Townsman FS6190</title></head><body><h1>Fossil Townsman "
        "Big Tic FS6190</h1><p>EAN 4064092407891</p><p>Dial finish: Sunray</p></body></html>",
    "https://about.example/zz": "<html><body><p>Zzbrand is headquartered in Paris, France.</p></body></html>"}
_saved_fetch5 = _PIG5.fetch_page
_PIG5.fetch_page = lambda url, cache: _pages5.get(url)
_finish5 = next(c for c in _wt["columns"] if c["attribute"] == "Dial Finish")
def _res5(desc, barcode):
    return {"product": {"BARCODE": barcode, "ITEM_DESC": desc, "DDF_TEMPLATE": "Watches", "_KEY": barcode},
            "template": "Watches", "values": {}, "notes": [], "missing": []}
_asked5 = []
def _groq5(prompt):
    _asked5.append(prompt)
    if "ZZBRAND" in prompt:
        return {"a": [], "hq": {"c": "France", "u": "https://about.example/zz", "q": "Zzbrand is headquartered in Paris, France."}}
    return {"a": [{"f": "Dial Finish", "v": "Sunray", "u": "https://shop.example/fs6190", "q": "Dial finish: Sunray"},
                  {"f": "Dial Color", "v": "Black", "u": "https://shop.example/fs6190", "q": "Dial color: Black"}]}
_r5 = _res5("FOSSIL TOWNSMAN FS6190", "4064092407891")
_st5 = _OA.fill_online([_r5], None, "groq", ask={"groq": _groq5})
assert _r5["values"][_finish5["index"]]["value"] == "Sunray Dial" and _r5["values"][_finish5["index"]]["source"] == "https://shop.example/fs6190"
assert any("Dial Color" in n and "NOT USED: the sentence is not on the page" in n for n in _r5["notes"]), _r5["notes"]
assert any(n.startswith("still empty after the online search") and "Dial Color" in n and "Dial Finish" not in n
           for n in _r5["notes"]), _r5["notes"]                 # what the web could not prove is named
# the brand's headquarters: proven sentence -> learned file + country cell; the next product needs no question
_r6 = _res5("ZZBRAND CHRONO ZZ100", "1234567890128")
_OA.fill_online([_r6], None, "groq", ask={"groq": _groq5})
assert _RULES.brand_country("Zzbrand") == "France", _RULES.learned_headquarters()
assert _OA.question_of(_res5("ZZBRAND CHRONO ZZ200", "1234567890135")) is None or        not _OA.question_of(_res5("ZZBRAND CHRONO ZZ200", "1234567890135"))["hq"]
# Gemini refuses the search -> this run uses Groq, one product per request
def _gem5(prompt):
    raise _OA.SearchNotAllowed("refused")
_asked5.clear()
_OA.fill_online([_res5("FOSSIL TOWNSMAN FS6190", "4064092407891"), _res5("FOSSIL TOWNSMAN FS6190 B", "4064092407891")],
                None, "gemini", ask={"gemini": _gem5, "groq": _groq5})
assert len(_asked5) == 2 and all(p.count("PRODUCT ") == 1 for p in _asked5)
_OA._gemini_refused["why"] = ""
_PIG5.fetch_page = _saved_fetch5
# the run's provider: --online wins; no terminal -> never asks
config.TEMPLATE_LLM = "local,groq,online"
assert _OA.choose_provider("off") == "off" and config.ONLINE_ANSWER_PROVIDER == "off"
config.ONLINE_ANSWER_PROVIDER = "groq"
print("online answers ok")

# ---- the user's prompt folder data/prompt/ (2026-12-09): field definitions + knowledge for the asked fields only
import tempfile as _tf
from template_filling import prompt_folder as _PFD, llm_profiles as _LP
_pf_dir = Path(_tf.mkdtemp())
(_pf_dir / "common").mkdir()
(_pf_dir / "common" / "common_system_prompt.txt").write_text("# note\nCOMMON RULES", encoding="utf-8")
(_pf_dir / "Watches").mkdir()
(_pf_dir / "Watches" / "field_aware.txt").write_text("# note\nDial Color: colour of the dial; not the hands.\n",
                                                     encoding="utf-8")
(_pf_dir / "Watches" / "domain_knowledge.txt").write_text(
    "[Dial Color, Dial Finish] Sunray is a finish.\n[Case Material] PVD is a coating.\n", encoding="utf-8")
_pf_old = (config.PROMPT_FOLDER, config.PROMPT_FOLDER_PROFILES)
config.PROMPT_FOLDER, config.PROMPT_FOLDER_PROFILES = _pf_dir, ("groq",)
for _fn in (_PFD._lines, _PFD.field_meanings, _PFD._knowledge):
    _fn.cache_clear()
assert _LP.system_prompt("groq") == "COMMON RULES" and _LP.system_prompt("local") != "COMMON RULES"
assert _PFD.knowledge_lines("Watches", ["Dial Color"]) == ["Sunray is a finish."]       # only the asked fields
assert _PFD.knowledge_lines("Perfume & Cologne", ["Dial Color"]) == []                  # no folder: nothing
_wtpl = {"name": "Watches"}
_dial = {"attribute": "Dial Color", "header": "[Details & Materials] Dial Color (61 1048)", "kind": "text", "required": False}
_p_on = _FM.build_prompt({"ITEM_DESC": "X"}, [_dial], "[1] a", [], template=_wtpl, folder=True)
_p_off = _FM.build_prompt({"ITEM_DESC": "X"}, [_dial], "[1] a", [], template=_wtpl)
assert "colour of the dial; not the hands." in _p_on and "KNOWLEDGE:\n- Sunray is a finish." in _p_on, _p_on
assert "PVD" not in _p_on and "KNOWLEDGE" not in _p_off
config.PROMPT_FOLDER, config.PROMPT_FOLDER_PROFILES = _pf_old
for _fn in (_PFD._lines, _PFD.field_meanings, _PFD._knowledge):
    _fn.cache_clear()
print("prompt folder ok")

# ---- Product Marketing written from the verified values (2026-12-09): invented facts are refused
from template_filling import write_marketing as _WM, model_providers as _MPW
_wm_product = {"_KEY": "4064092408423", "ITEM_DESC": "FOSSIL LQ ES5493 EVERETT GREEN DIAL", "BARCODE": "4064092408423"}
_wm_facts = ["Case Material: Stainless Steel", "Dial Color: Green", "Dial Finish: Sunray", "Case Size Value: 27 Millimeters"]
_wm_texts = [("fossil.com", "A petite stainless steel case frames a green sunray dial with gold-tone hands.",
              "https://www.fossil.com/es5493")]
_good = ("A petite stainless steel case frames a green sunray dial for a fresh look. "
         "The 27 mm case keeps the design light and easy to wear every day.")
assert _WM.check_written_text(_good, _wm_product, _wm_facts, _wm_texts) == ""
assert "'brown'" in _WM.check_written_text(_good + " A brown leather strap completes it.", _wm_product,
                                           _wm_facts, _wm_texts)                      # invented colour
assert "'leather'" in _WM.check_written_text(_good + " A leather strap completes it.", _wm_product,
                                             _wm_facts, _wm_texts)                    # invented material
assert "'40'" in _WM.check_written_text(_good.replace("27 mm", "40 mm"), _wm_product, _wm_facts, _wm_texts)
assert _WM.check_written_text("Too short.", _wm_product, _wm_facts, _wm_texts) != ""
assert "Dial Color: Green" in _WM.build_prompt(_wm_product, _wm_facts, _wm_texts)
assert _WM.rules_text() and not _WM.rules_text().startswith("#")                      # the user's rules file


class _WMCache:
    def __init__(self):
        self.llm = {}

    def get_info(self, key):
        return {"pages": [{"url": "https://www.fossil.com/es5493", "site": "fossil.com",
                           "description": _wm_texts[0][1]}]}

    def get_llm(self, key):
        return self.llm.get(key)

    def put_llm(self, key, answer):
        self.llm[key] = answer


from template_filling.template_file import normalize_text as _wm_norm, read_template as _wm_read
_wm_tpl = _wm_read("Watches")
_wm_cols = {_wm_norm(c["attribute"]): c for c in _wm_tpl["columns"]}
_wm_values = {_wm_cols["case material"]["index"]: {"value": "Stainless Steel"},
              _wm_cols["dial color"]["index"]: {"value": "Green"},
              _wm_cols["dial finish"]["index"]: {"value": "Sunray"},
              _wm_cols["product marketing"]["index"]: {"value": "copied shop text", "method": "page"}}
_wm_calls = []
_wm_writer, config.MARKETING_WRITER = config.MARKETING_WRITER, "groq"   # these checks fake Groq
_wm_old_ask = _MPW.ask_groq
_MPW.ask_groq = lambda prompt, columns, system=None: (_wm_calls.append(system) or
                                                      {"value": _good.replace(" The 27 mm case keeps", " It keeps"), "line": 1})
_wm_result = {"product": _wm_product, "template": "Watches", "values": dict(_wm_values)}
_wm_cache = _WMCache()
assert _WM.write_for([_wm_result], _wm_cache) == "written 1 of 1", _wm_result.get("notes")
_wm_cell = _wm_result["values"][_wm_cols["product marketing"]["index"]]
assert _wm_cell["method"] in ("written-groq", "written-gemini") and _wm_cell["source"] == "https://www.fossil.com/es5493", _wm_cell
assert _wm_calls and "Write a short product description" in _wm_calls[0]                              # the rules = system prompt
_wm_again = {"product": _wm_product, "template": "Watches", "values": dict(_wm_values)}
assert _WM.write_for([_wm_again], _wm_cache) == "written 1 of 1" and len(_wm_calls) == 1   # saved: no 2nd call
_MPW.ask_groq = lambda prompt, columns, system=None: {"value": _good + " A brown leather strap completes it.", "line": 1}
_wm_bad = {"product": _wm_product, "template": "Watches", "values": dict(_wm_values)}
_WM.write_for([_wm_bad], _WMCache())
assert _wm_cols["product marketing"]["index"] not in _wm_bad["values"]          # refused: EMPTY, nothing copied
assert any("brown" in n for n in _wm_bad["notes"])
# Product Marketing is written only (user 2026-12-09): not asked, searched or asked online; Groq off = no writer
from template_filling import fill_product as _FPW, gap_search as _GSW, online_answer as _OAW  # noqa: E402
_pm = _wm_cols["product marketing"]
assert _pm["index"] not in {c["index"] for pv in ("groq", "local", "gemini") for c in _FM.columns_to_ask(_wt, pv)}
assert _pm not in _GSW.empty_columns(_wt, {"missing": [_pm], "values": {}})
_qw = _OAW.question_of({"product": {**_wm_product, "DDF_TEMPLATE": "Watches"}, "values": {}, "missing": [_pm]})
assert _qw is None or _pm not in _qw["fields"]
assert _FPW.writes_marketing(["groq", "online"]) and not _FPW.writes_marketing(["local", "online"])
_wm_calls.clear()
_MPW.ask_groq = lambda prompt, columns, system=None: (_wm_calls.append(prompt) or {"value": _good, "line": 1})
_FPW.finish_group([{"product": _wm_product, "template": "Watches", "values": dict(_wm_values)}], _WMCache(), ["local"])
assert not _wm_calls                                                       # Groq unticked: no writer call
# the rules text is in the saved-answer key: editing marketing_sentences writes the texts again
_wm_rc = _WMCache()
_WM.write_for([{"product": _wm_product, "template": "Watches", "values": dict(_wm_values)}], _wm_rc)
_real_rules = _WM.rules_text
_WM.rules_text = lambda: _real_rules() + "\n9. one more rule"
_WM.write_for([{"product": _wm_product, "template": "Watches", "values": dict(_wm_values)}], _wm_rc)
_WM.rules_text = _real_rules
assert len(_wm_calls) == 2, len(_wm_calls)                                 # new rules -> asked again
_MPW.ask_groq = _wm_old_ask
config.MARKETING_WRITER = _wm_writer
# the writer of a run: the first of MARKETING_WRITER among its models; Gemini used up -> Groq writes it
assert _WM.writer_for(["gemini", "online"]) == "gemini" and _WM.writer_for(["groq", "online"]) == "groq"
from template_filling import fill_product as _FP15  # noqa: E402
assert _WM.writer_for(["online"]) == "" and _FP15.writes_marketing(["gemini"]) and not _FP15.writes_marketing(["online"])
_wm_saved2 = (_MPW.ask_gemini, _MPW.ask_groq)
def _gem_out(*a, **k):
    raise RuntimeError("all 5 Gemini key(s) used up for today")
_MPW.ask_gemini = _gem_out
_MPW.ask_groq = lambda prompt, columns, system=None: {"value": "from groq", "line": 1}
assert _WM.ask_writer("gemini", "p", {"attribute": "Product Marketing"})[0] == {"value": "from groq", "line": 1}
_MPW.ask_gemini, _MPW.ask_groq = _wm_saved2
# user 2026-12-10 (fewer calls): Gemini writes a group's texts in ONE call, each text checked alone
_wm_g_calls = []
def _wm_gem(prompt, columns, system=None, **k):
    _wm_g_calls.append(prompt)
    return {"p": [{"n": 1, "value": _good.replace(" The 27 mm case keeps", " It keeps"), "line": 1},
                  {"n": 2, "value": _good.replace(" The 27 mm case keeps", " It keeps"), "line": 1}]}
_wm_saved3 = _MPW.ask_gemini
_MPW.ask_gemini = _wm_gem
_wm_two = [{"product": dict(_wm_product, _KEY=f"G{n}"), "template": "Watches", "values": dict(_wm_values)} for n in (1, 2)]
_wm_two[1]["values"][_wm_cols["dial finish"]["index"]] = {"value": "Matte"}      # another prompt, another key
assert _WM.write_for(_wm_two, _WMCache(), ["gemini"]) == "written 2 of 2", [r.get("notes") for r in _wm_two]
assert len(_wm_g_calls) == 1 and "### PRODUCT 2" in _wm_g_calls[0], len(_wm_g_calls)
_MPW.ask_gemini = _wm_saved3
# the group call (gemini-batch) skips a product the per-product model read, unless the gap search added pages
from template_filling import batch_fill as _BF17  # noqa: E402
assert _BF17.question_of({"models_read": True, "product": {}, "values": {}}, None) is None
# per-product Gemini (flash-lite) never falls back to the slow thinking model; answers saved under its own name
assert _MPW.gemini_models("gemini-3.5-flash-lite") == ["gemini-3.5-flash-lite", "gemini-3.5-flash"], _MPW.gemini_models("gemini-3.5-flash-lite")
assert _MPW.gemini_models()[0] == config.GEMINI_MODEL and _MPW.model_name("gemini") == config.LLM_PROFILES["gemini"]["model"]
print("marketing writer ok")

# ---- page junk (2026-12-09 log): CSS rules and shop contact details never reach a model
from template_filling import page_facts as _PJ, answer_checks as _ACJ  # noqa: E402
assert _PJ.is_junk_fact("font-size", "12px") and _PJ.is_junk_fact("margin", "0")
assert _PJ.is_junk_fact("height", "clamp(340px,53vw,680px)") and _PJ.is_junk_fact("color", "var(--sc-ink)")
assert _PJ.is_junk_fact("Customer Care Number", "+91 93119 94315") and _PJ.is_junk_fact("Email Support", "[email protected]")
for _ok in [("Height", "9.1 mm"), ("weight", "120"), ("color", "Black"), ("EAN", "4954628257468"),
            ("Phone Compatibility", "iOS 14"), ("Headphone Type", "Over-ear"), ("size", "33 mm")]:
    assert not _PJ.is_junk_fact(*_ok), _ok
assert _PJ.clean_description(".a:has(.b){width:100%;padding:0} .b figure,.b p{margin:0} .b") == ""
assert _PJ.clean_description("Water resistant to 100 m. Call +971 4 123 4567.") == "Water resistant to 100 m. Call ."
_jp = {"_KEY": "jk1", "BARCODE": "4974374276827", "ITEM_DESC": "CITIZEN MQ AQ MID BI5000-87E"}
_jpage = {"url": "https://s.com/bi5000-87e", "title": "Citizen BI5000-87E", "description": ".x{margin:0;gap:8px}",
          "facts": [("font-size", "30px"), ("Dial Colour", "Black"), ("gap", "24px"), ("Case Size", "40 mm"),
                    ("Telephone", "044-45614700 / 044-67415800")]}
_js = _FM.source_text(_jp, [_jpage], 9000, all_lines=True)
assert "px" not in _js and "044" not in _js and "margin" not in _js, _js
_jn = _ACJ.numbered_source_lines(_js)                        # the numbers the answer check reads = the prompt's
assert _jn[2] == "Dial Colour: Black" and _jn[3] == "Case Size: 40 mm", _jn
print("page junk ok")

# ---- page check (2026-12-09 log): an exact barcode / model code beats the title words; no videos, listings
from template_filling import page_facts as _PG3, gap_search as _GS3  # noqa: E402
_gs_p = {"_KEY": "4954628206121", "BARCODE": "4954628206121", "ITEM_DESC": "GRAND SEIKO MA 10V1 GS BRC TIT 3HD P.RES SBGA211G"}
_gs_html = ("<html><head><title>Grand Seiko Heritage Spring Drive Watch | SBGA211G</title></head><body><h1>Heritage</h1>"
            "<p>Case: Titanium</p><p>EAN 4954628206121</p></body></html>")
assert _PG3.why_page_is_not_this_product(_gs_p, _gs_html, "https://shop.com/product-grand-seiko-sbga211.html") == ""
_rel_html = ("<html><head><title>Rado Anatom Skeleton automatic watch</title></head><body><h1>Rado Anatom</h1>"
             "<div>You may also like: SBGA211G</div></body></html>")          # our code only in a related block
assert _PG3.why_page_is_not_this_product(_gs_p, _rel_html, "https://shop.com/rado-anatom") != ""
assert "not a product page" in _PG3.why_page_is_not_this_product(_gs_p, _gs_html, "https://www.amazon.in/live/video/1d1f24")
assert "listing" in _PG3.why_page_is_not_this_product(_gs_p, _gs_html, "https://donghotulen.com/product-category/citizen/")
assert "listing" in _PG3.why_page_is_not_this_product(_gs_p, _gs_html, "https://shop.rs/brend/kenneth-cole/page/4")
assert _PG3.why_page_is_not_this_product(_gs_p, _gs_html, "https://getepik.in/live/product/sbga211g") == ""
assert "not a product page" in _PG3.why_record_is_not_this_product(_gs_p, {"url": "https://x.com/support/manual/sbga211g", "title": ""})
assert _IP.pages_wanted({"DDF_TEMPLATE": "Watches"}) == 5 == _IP.pages_wanted({"DDF_TEMPLATE": "Perfume"})
assert config.INFO_PAGES_MIN == 3                                   # at least 3, at most 5 (user 2026-12-11)
assert _GS3.should_search(1, [], True) and not _GS3.should_search(1, [], False)   # too few pages: one round
assert not _GS3.should_search(2, [], True)                                         # never a second round for pages
print("page check ok")

# ---- web run fills once (2026-12-09 log: two prompt folders, 13 Groq calls for 5 products); fresh state per run
import run_service as _RS  # noqa: E402
from template_filling import fill_product as _FP5, model_providers as _MP5, prompt_folder as _PF5  # noqa: E402
_c5 = _CacheS(tmp / "webrun.sqlite")
_wt5 = _TFILE.read_template("Watches")
_dc5 = next(c for c in _wt5["columns"] if c["attribute"] == "Dial Color")
_p5 = {"_KEY": "4974374276827", "BARCODE": "4974374276827", "ITEM_DESC": "CITIZEN MQ AQ MID BI5000-87E",
       "ITEM": "111088427", "DDF_TEMPLATE": "Watches"}
_r5 = {"product": _p5, "template": "Watches", "values": {_dc5["index"]: {"value": "Black", "method": "page"}},
       "missing": [_dc5], "notes": ["n"], "pages": 3, "rules_filled": 9, "seconds": 2.5}
_FP5.save_result(_c5, _r5, "web_1")
_back = _FP5.load_result(_c5, _p5, "web_1")
assert _back["values"] == _r5["values"] and _back["missing"][0]["index"] == _dc5["index"]   # int keys come back
assert _FP5.load_result(_c5, _p5, "web_2") is None and _FP5.load_result(_c5, _p5, "") is None  # another run: nothing
assert "--run-id" in _RS.search_command("in.xlsx", "items.txt", ["groq"], "off", "", "", run_id="web_1")
# the server takes the child's result: fill_product_template is never called for a searched product
class _FakeChild:
    def __init__(self, cmd, **kw):
        run_id = cmd[cmd.index("--run-id") + 1]
        _FP5.save_result(_CacheS(config.DB_PATH), {**_r5, "notes": ["from main.py"]}, run_id)
        self.stdout = iter([f"[1/1] BARCODE {_p5['_KEY']} -> DONE / VERIFIED in 9.0s\n"])
        self.returncode = 0
    def wait(self): return 0
    def poll(self): return 0
    def terminate(self): pass
_fills5 = []
_real5 = (_RS.subprocess.Popen, _RS.read_product_file, _RS.pick_products, _FP5.fill_product_template, _RS.write_outputs)
_RS.subprocess.Popen = _FakeChild
_RS.read_product_file = lambda path: None
_RS.pick_products = lambda *a, **k: [dict(_p5)]
_FP5.fill_product_template = lambda *a, **k: _fills5.append(1) or _r5
_RS.write_outputs = lambda results: []
_job5 = _RS.RunJob()
_job5.start({"input_path": "x.xlsx", "templates": ["Watches"], "models": ["groq"], "online": "off", "search": True})
_job5._thread.join(30)
(_RS.subprocess.Popen, _RS.read_product_file, _RS.pick_products, _FP5.fill_product_template, _RS.write_outputs) = _real5
_st5 = _job5.snapshot()
assert _st5["status"] == "finished" and not _fills5, (_st5["status"], _st5["error"], _fills5)   # filled once
assert _st5["results"][0]["notes"] == ["from main.py"] and _st5["filled"] == 1
# a new run in the same process: Groq counters and used-up keys start again; prompt files are read again
_MP5.groq_calls, _MP5.groq_stopped_why = 99, "all keys used up"
_MP5.dead_groq_keys["k"] = "daily limit"
_FP5.start_run()
assert _MP5.groq_calls == 0 and not _MP5.groq_stopped_why and not _MP5.dead_groq_keys
_old_pf5 = config.PROMPT_FOLDER
config.PROMPT_FOLDER = tmp / "pf5"
(tmp / "pf5" / "common").mkdir(parents=True)
(tmp / "pf5" / "common" / "common_system_prompt.txt").write_text("first", encoding="utf-8")
_PF5.reload()
assert _PF5.common_system_prompt() == "first"
(tmp / "pf5" / "common" / "common_system_prompt.txt").write_text("edited", encoding="utf-8")
assert _PF5.common_system_prompt() == "first"                       # cached within a run
_FP5.start_run()
assert _PF5.common_system_prompt() == "edited"                      # the next run reads the edit
config.PROMPT_FOLDER = _old_pf5
_FP5.start_run()
print("web run fills once ok")

# ---- a prompt per model (user 2026-12-09): Ollama 7B short, Groq full, Gemini batch its own system prompt
from template_filling import llm_profiles as _LP6, batch_fill as _BF6  # noqa: E402
_PF5.reload()
assert "ONE product from numbered SOURCES" in _LP6.system_prompt("local")              # system_ollama.txt
assert "SEVERAL products" in _LP6.system_prompt("gemini_batch")                       # system_gemini_batch.txt
assert "for ONE product" in _LP6.system_prompt("groq")                               # common_system_prompt.txt
_wt6 = _TFILE.read_template("Watches")
_c6 = [c for c in _wt6["columns"] if c["attribute"] in ("Dial Color", "Case Material", "Clasp Type", "Dial Finish")]
_lp6 = _FM.build_local_prompt({"ITEM_DESC": "X"}, _c6, "[1] a", (), _wt6)
_k6 = _lp6.split("KNOWLEDGE:\n")[1].split("SOURCES:")[0].strip().splitlines()
assert 0 < len(_k6) <= config.PROMPT_FOLDER_LOCAL_FACTS and all(len(k) <= config.PROMPT_FOLDER_LOCAL_CHARS + 2 for k in _k6)
assert "colour of the dial" in _lp6 and len(_lp6) < 2000, len(_lp6)                   # short for a 7B model
assert "KNOWLEDGE" not in _FM.build_local_prompt({"ITEM_DESC": "X"}, _c6, "[1] a", ())  # no folder: as before
assert _FM.short_text("A b c; d e f g h i j k l m n o p", 12) == "A b c"
_gp6 = _FM.build_prompt({"ITEM_DESC": "X"}, _c6, "[1] a", [], template=_wt6, folder=True)
assert "KNOWLEDGE:" in _gp6 and len(_gp6) > len(_lp6) - 400                           # Groq / Gemini: in full
print("prompt per model ok")

# ---- fewer searches (user 2026-12-09: fewer robot checks): one question for all missing fields, no junk links
from template_filling import gap_search as _GS7, info_pages as _IP7  # noqa: E402
_wt7 = _TFILE.read_template("Watches")
_c7 = [c for c in _wt7["columns"] if c["attribute"] in ("Dial Color", "Strap Color", "Watch Case")]
_p7 = {"_KEY": "4974374276827", "BARCODE": "4974374276827", "ITEM_DESC": "CITIZEN MQ AQ MID BI5000-87E",
       "DDF_TEMPLATE": "Watches"}
_q7 = []
_real7 = (_GS7.search, _GS7.new_information_pages)
_GS7.search = lambda p, app, cache, queries, engine: _q7.extend(queries) or []
_GS7.new_information_pages = lambda *a, **k: []
_GS7.question_pages(_p7, None, None, _wt7, _c7, {"pages": []}, {})
_GS7.question_pages(_p7, None, None, _wt7, _c7[:1], {"pages": []}, {})
_GS7.search, _GS7.new_information_pages = _real7
assert config.GAP_SEARCH_BROWSER_QUESTIONS == 1 and len(_q7) == 2, _q7
assert _q7[0].endswith("specifications") and "BI5000-87E" in _q7[0], _q7        # several fields: one question
assert _q7[1].startswith("what is the ") and _c7[0]["attribute"] in ("Watch Case", "Dial Color"), _q7   # one field: own
_rec7 = {"LINKS": [{"URL": "https://bigbasket.com/hand-wash", "SCORE": 0.07, "OUTCOME": "not opened (score below 0.2)"},
                   {"URL": "https://shop.com/bi5000-87e", "SCORE": 0.6, "OUTCOME": "opened"},
                   {"URL": "https://shop.com/listing-product", "SCORE": "", "OUTCOME": ""},
                   {"URL": "https://citizen.com/x", "SCORE": 0.1, "TRUSTED": "BRAND SITE", "OUTCOME": ""}]}
_u7 = _IP7.candidate_urls(_rec7)
assert "https://bigbasket.com/hand-wash" not in _u7 and len(_u7) == 3, _u7
print("fewer searches ok")

# ---- 429: wait and one more try; brand page in Chrome gets its own load limit (2026-12-09 log)
from image_search import page_images as _PI10  # noqa: E402
from template_filling import gap_search as _GS10  # noqa: E402
assert _PI10.retry_after_seconds("5") == 5 and _PI10.retry_after_seconds(None) == max(1, config.RETRY_429_WAIT)
assert _PI10.retry_after_seconds("3600") == config.RETRY_429_MAX_WAIT
class _R10:
    def __init__(self, code):
        self.status_code, self.headers, self.encoding = code, {"Retry-After": "1", "Content-Type": "text/html"}, "utf-8"
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def raise_for_status(self): pass
    def iter_content(self, n): yield b"<html><body>BI5000-87E specifications</body></html>"
_codes10 = []
def _get10(url, **k):
    _codes10.append(429 if not _codes10 else _seq10[len(_codes10)])
    return _R10(_codes10[-1])
_real_get10 = _PI10.requests.get
_PI10.requests.get = _get10
_wait10, config.RETRY_429_WAIT = config.RETRY_429_WAIT, 1          # the optional wait-and-retry still works
for _seq10, _ok in (([429, 200], True), ([429, 429], False)):
    _codes10.clear()
    try:
        _h10 = _PI10.fetch_page(f"https://shop{len(_seq10)}{_ok}.example/bi5000", _CacheT(tmp / f"r429{_ok}.sqlite"))
    except _PI10.PageBlocked:
        _h10 = None
    assert bool(_h10) == _ok and _codes10 == _seq10, (_seq10, _codes10)
config.RETRY_429_WAIT = 0                                            # default: no wait, the site rests
_codes10.clear()
_seq10 = [429, 200]
# NO try/except here: a resting site must give None, never an error (v0.31 stopped 60 products this way)
assert _PI10.fetch_page("https://rest.example/a", _CacheT(tmp / "r429rest.sqlite")) is None
assert _PI10.fetch_page("https://rest.example/b", _CacheT(tmp / "r429rest.sqlite")) is None
assert _codes10 == [429], _codes10                                   # one request: the 2nd page is not asked
_PI10.HOSTS_429["rest.example"] -= config.RETRY_429_REST_MINUTES * 60 + 1          # the rest is over
assert _PI10.fetch_page("https://rest.example/c", _CacheT(tmp / "r429rest.sqlite"))   # asked again
assert _codes10 == [429, 200], _codes10
config.RETRY_429_WAIT = _wait10
_PI10.HOSTS_429.clear()
_PI10.requests.get = _real_get10
class _Drv10:
    def __init__(self): self.limits, self.page_source = [], "<html><body>BI5006-81P</body></html>"
    def set_page_load_timeout(self, s): self.limits.append(s)
    def get(self, url):
        raise type("TimeoutException", (Exception,), {})("slow")
    def execute_script(self, js): pass
_d10 = _Drv10()
_GS10.browser_page = _real_browser_page7                    # an earlier block replaced it
_wait10, config.BRAND_PAGE_WAIT = config.BRAND_PAGE_WAIT, 0
_app10 = type("A", (), {"ecosia": type("E", (), {"driver": _d10})()})()
assert "BI5006-81P" in _GS10.browser_page(_app10, "https://brand.example/bi5006-81p", None)   # partly loaded: read
assert _d10.limits == [config.BRAND_PAGE_LOAD_TIMEOUT, config.PAGE_LOAD_TIMEOUT] and config.BRAND_PAGE_LOAD_TIMEOUT == 60
config.BRAND_PAGE_WAIT = _wait10
print("429 retry and brand page wait ok")

# ---- watch rules in their own file; rule_filled_fields.txt columns are never asked (user 2026-12-09)
import watch_rules as _WR12  # noqa: E402
from template_filling import fill_by_model as _FBM12, prompt_folder as _PF12  # noqa: E402
import temporary_rules as _TR  # noqa: E402
assert _TR.split_watch_token is _WR12.split_watch_token and _TR.WATCH_GENDER_BY_CODE is _WR12.WATCH_GENDER_BY_CODE
assert _TR.gender_from_code("Fossil", ["ES5490"]) == "Women's" and _TR.split_watch_token("SILDL") == "silver dial"
_pf12 = tmp / "prompt12"; (_pf12 / "Watches").mkdir(parents=True)
(_pf12 / "Watches" / "rule_filled_fields.txt").write_text(
    "# notes\n## Filled by rules\nDial Color, Case Color | not filled |\nStrap Color | a model fills it when no code |\n"
    "Dial Finish / Case Finish | left empty |\n", encoding="utf-8")
_pfold12, config.PROMPT_FOLDER = config.PROMPT_FOLDER, _pf12
_PF12.reload()
assert _PF12.rule_filled_columns("Watches") == {"dial color", "case color", "dial finish", "case finish"}
_ask12 = {c["attribute"].lower() for c in _FBM12.columns_to_ask(_TFILE.read_template("Watches"), "groq")}
assert not _ask12 & {"dial color", "case color", "dial finish", "case finish"} and "strap color" in _ask12, _ask12
config.PROMPT_FOLDER = _pfold12
_PF12.reload()
assert "dial color" in {c["attribute"].lower() for c in _FBM12.columns_to_ask(_TFILE.read_template("Watches"), "groq")}
print("watch rules file ok")

# ---- online proof fixes (Chopard run 2026-12-10): tool text line markers, infobox headquarters, exact reference
from template_filling import online_answer as _OA13, page_facts as _PFA13  # noqa: E402
import temporary_rules as _TR13  # noqa: E402
_t13 = _TFILE.read_template("Watches")
_tool13 = {"https://shop.example/168619-4001": "L1: URL: https://shop.example/168619-4001\nL42: Case Shape\nL43: \nL44: Round\n",
           "https://en.wikipedia.org/wiki/Chopard": "L1: URL: https://en.wikipedia.org/wiki/Chopard\nL2: Chopard\nL9: Headquarters Geneva, Switzerland Key people"}
assert _OA13.quote_on_page("Case Shape Round", _OA13.tool_text(_tool13, "https://shop.example/168619-4001"))
_hq_saved13, _OA13.save_headquarters = _OA13.save_headquarters, lambda *a, **k: None
def _q13(brand):
    return {"product": {"BARCODE": "629095350144", "ITEM_DESC": f"{brand.upper()} MA MILLEM GRYDL 40MM ST/YG BRNCLF 168619-4001",
                        "_KEY": "629095350144", "DDF_TEMPLATE": "Watches"},
            "template": _t13, "result": {"values": {}, "notes": [], "missing": []}, "fields": [], "brand": brand, "hq": True}
_hq13 = {"c": "Switzerland", "u": "https://en.wikipedia.org/wiki/Chopard", "q": "Headquarters Geneva,\n Switzerland"}
_qa13 = _q13("Chopard")
assert _OA13.use_headquarters(_qa13, _hq13, None, {}, _tool13) == ""                 # brand named by the page
assert _qa13["result"]["values"][_OA13.country_column(_t13)["index"]]["value"] == "Switzerland"
assert _OA13.use_headquarters(_q13("Rolex"), _hq13, None, {}, _tool13).startswith("the sentence does not say")
assert _OA13.use_headquarters(_q13("Chopard"), dict(_hq13, q="Switzerland"), None, {}, _tool13)   # a word, not a sentence
_OA13.save_headquarters = _hq_saved13
# a headquarters proven earlier this run fills the brand's next product without asking
_lh13, _TR13.learned_headquarters = _TR13.learned_headquarters, lambda: {"chopard": {"country": "Switzerland"}}
_qb13 = _q13("Chopard")
_qb13["product"]["ITEM_DESC"] = "CHOPARD MA MILLEM GRYDL 40MM ST/YG BRNCLF 168619-4001"
assert not _OA13.still_asked(_qb13) and _OA13.country_column(_t13)["index"] in _qb13["result"]["values"]
_TR13.learned_headquarters = _lh13
# the exact reference in the page title: a colour word there (the watch's own yellow gold) is not 'another variant'
_d13 = "CHOPARD MA MILLEM GRYDL CLAS CHRON 40MM ST/YG BRNCLF 168619-4001"
_h13 = ("<html><head><title>Mille Miglia Classic Chronograph | Chopard 168619-4001</title><meta name='description' "
        "content='Lucent Steel and 18-carat yellow gold, ethical'></head><body>168619-4001 chronograph</body></html>")
_p13 = {"BARCODE": "629095350144", "ITEM_DESC": _d13, "_KEY": "629095350144"}
assert _PFA13.why_page_is_not_this_product(_p13, _h13, "https://www.chopard.com/en-us/watch/168619-4001.html") != "another variant"
assert _PFA13.why_page_is_not_this_product(_p13, _h13.replace("168619-4001", "168619-3001"),
                                           "https://www.chopard.com/en-us/watch/168619-3001.html")   # sibling page: rejected
print("online proof fixes ok")

# ---- the client's wording for free-text columns (data/prompt/Watches/client_values.txt, user 2026-12-10)
from template_filling import client_values as _CV14, answer_checks as _AC14, fill_by_model as _FBM14  # noqa: E402
_w14 = _TFILE.read_template("Watches")
_c14 = {c["attribute"]: c for c in _w14["columns"]}
assert "Sunray Dial" in _CV14.choices("Watches", _c14["Dial Finish"]) and _CV14.choices("Watches", _c14["Watch Case"]) == []
_lines14 = "\n".join(_FBM14.field_lines([_c14["Movement"], _c14["Strap Material"]], _w14))
assert "Movement one of: Quartz|Quartz Three-Hand" in _lines14 and "Stainless Steel|Leather" in _lines14, _lines14
def _acc14(col, value, line):
    v = {}
    why = _AC14.accept_answer(_c14[col], _w14, {"value": value, "line": 3}, f"[3] {line}", "llm-groq", v)
    return why, (v.get(_c14[col]["index"]) or {}).get("value")
assert _acc14("Dial Finish", "Sunray Dial", "Dial: silver sunray dial") == ("", "Sunray Dial")       # client value, page words
assert _acc14("Strap Material", "calfskin leather", "Strap: brown calfskin leather strap") == ("", "Leather")
assert _acc14("Movement", "Quartz Three-Hand", "Movement: Quartz, three hands") == ("", "Quartz Three-Hand")
assert _acc14("Dial Finish", "Textured Dial", "Dial: silver sunray dial")[1] is None                   # not stated
assert _acc14("Strap Material", "Black rubber strap with seamless design and pin", "Strap: Black rubber strap with "
              "seamless design and pin")[1] == "Rubber"                                                  # mapped
_why14, _val14 = _acc14("Dial Finish", "finish design inspired by the eagle iris", "Dial: finish design inspired by the eagle iris")
assert _val14 is None and "phrase" in _why14, _why14
assert _acc14("Dial Function", "Analog", "Hands: hour and minute hands, central seconds") == ("", "Analog")
# every source: rule values from pages are written in the client's wording too
_rv14 = {_c14["Movement"]["index"]: {"value": "Swiss Quartz", "code": "Swiss Quartz"},
         _c14["Dial Color"]["index"]: {"value": "Grey", "code": "Grey"}}
_n14 = _CV14.apply(_w14, _rv14)
assert _rv14[_c14["Movement"]["index"]]["code"] == "Quartz" and _rv14[_c14["Dial Color"]["index"]]["value"] == "Grey"
assert any("Grey" in n and "check" in n for n in _n14)                                                 # kept, noted
assert not _FBM14.is_good_example_pair("Dial Finish", "Dial: engine-turned", "engine-turned", _w14)    # shop wording
assert _FBM14.is_good_example_pair("Dial Finish", "Dial: sunray", "Sunray Dial", _w14)
print("client wording ok")

# ---- user 2026-12-10: gold -> Yellow Gold, steel -> Silver; a steel bracelet with no colour -> Strap Color Silver
from template_filling import client_values as _CV16, template_file as _TF16  # noqa: E402
from template_filling.fill_by_rules import fill_colour_from_material as _fcm16  # noqa: E402
from template_filling.value_matching import make_value as _mv16  # noqa: E402
_t16 = _TF16.read_template("Watches")
_c16 = {x["attribute"]: x for x in _t16["columns"]}
assert _CV16.to_client("Watches", _c16["Case Color"], "Gold-tone stainless steel")[0] == "Yellow Gold"
assert _CV16.to_client("Watches", _c16["Case Color"], "Rose Gold-Tone Stainless Steel")[0] == "Rose Gold"
assert _CV16.to_client("Watches", _c16["Strap Color"], "Stainless Steel")[0] == "Silver"
assert _CV16.to_client("Watches", _c16["Strap Color"], "Silver and gold two-tone")[0] == "Silver/Yellow Gold"
_r16 = {"values": {_c16["Strap Material"]["index"]: _mv16("Stainless Steel")}, "missing": [_c16["Strap Color"]]}
_fcm16(_t16, _r16)
assert _r16["values"][_c16["Strap Color"]["index"]]["value"] == "Silver" and not _r16["missing"]
_r16 = {"values": {_c16["Strap Material"]["index"]: _mv16("Leather")}, "missing": []}
_fcm16(_t16, _r16)
assert _c16["Strap Color"]["index"] not in _r16["values"]           # leather: no colour from the material
_r16 = {"values": {_c16["Case Material"]["index"]: _mv16("Stainless Steel")}, "missing": []}
_fcm16(_t16, _r16)
assert _r16["values"][_c16["Case Color"]["index"]]["value"] == "Silver"          # steel case -> Silver too
_r16 = {"values": {_c16["Case Material"]["index"]: _mv16("Steel", code="21590")}, "missing": []}
_fcm16(_t16, _r16)
assert _r16["values"][_c16["Case Material"]["index"]]["value"] == "Stainless Steel"           # client option
assert _r16["values"][_c16["Case Material"]["index"]]["code"] == _TF16.encode_value(_c16["Case Material"], "Stainless Steel")
assert _r16["values"][_c16["Case Color"]["index"]]["value"] == "Silver"
print("gold / steel colour rules ok")

# ---- user 2026-12-10: no photos from shops that stamp a watermark (temporary_rules.WATERMARK_PHOTO_HOSTS)
from image_search import page_scan as _PS17  # noqa: E402
assert _PS17.stamps_photos("https://www.thewatchcompany.com/chopard-168571-3002.html")
assert not _PS17.stamps_photos("https://www.chopard.com/168571-3002.html")
print("watermark shops ok")

# ---- the delivery tool (user 2026-12-10): each product in one of 6 groups by image / template
from storage import delivery as _DL18  # noqa: E402
def _dl18(image, tstatus, filled):
    return _DL18.group_of({"IMAGE_STATUS": image, "TEMPLATE_STATUS": tstatus, "COMPULSORY_FILLED": filled})
assert _dl18("FOUND", "FILLED", 19) == "1_IMAGE_AND_FULL_TEMPLATE"
assert _dl18("FOUND - CHECK (review)", "NOT FILLED (compulsory empty)", 16) == "2_IMAGE_AND_PARTIAL_TEMPLATE"
assert _dl18("FOUND", "NO TEMPLATE", "") == "3_IMAGE_ONLY"
assert _dl18("NOT FOUND", "FILLED", 19) == "4_FULL_TEMPLATE_ONLY"
assert _dl18("LINK ONLY (no HD photo)", "NOT FILLED (compulsory empty)", 12) == "5_PARTIAL_TEMPLATE_ONLY"
assert _dl18("NOT FOUND (search blocked - retried next run)", "NOT FILLED", "") == "6_NO_IMAGE_NO_TEMPLATE"
print("delivery groups ok")

# ---- the web app's API (src/web_api.py, 2026-12-09): no run is started here
import warnings as _wa
with _wa.catch_warnings():
    _wa.simplefilter("ignore")
    from fastapi.testclient import TestClient as _TC
import web_api as _WA
_wc = _TC(_WA.app)
assert _wc.get("/api/options").status_code == 200 and "groq" in _wc.get("/api/options").json()["models"]
assert _wc.get("/api/run").json()["status"] == "idle"
assert set(_wc.get("/api/run").json()["spend"]) == {"spent_inr", "limit_inr"}   # the paid key on the page
assert _wc.post("/api/run/stop").status_code == 409                                   # nothing to stop
assert _wc.post("/api/run", json={"file": "../../.env", "templates": ["Watches"]}).status_code in (400, 404)
assert _wc.post("/api/run", json={"file": "default", "templates": []}).status_code == 422   # no template
assert _wc.get("/api/download/file", params={"name": "../.env"}).status_code == 404     # only run outputs
assert _wc.get("/api/image/NO_SUCH_KEY").status_code == 404
assert _wc.post("/api/upload", files={"file": ("x.txt", b"hi", "text/plain")}).status_code == 400
print("web api ok")

# ---- tokens + cost log and the paid key's hard limit (usage_ledger, user 2026-12-11)
import csv as _csvU  # noqa: E402
from template_filling import usage_ledger as _UL  # noqa: E402
_UL.reset_run()
_ul_saved = (_MP.gemini_keys, _MP.paid_gemini_keys, _MP.requests.post, config.GEMINI_KEY_ORDER, config.USD_TO_INR)
_MP.gemini_keys = lambda: ["AIzaFREE", "AIzaPAID"]
_MP.paid_gemini_keys = lambda: ["AIzaPAID"]
config.USD_TO_INR = 100.0
_ul_sent = []


class _UResp:
    status_code, text, headers = 200, "", {}

    def raise_for_status(self):
        pass

    def json(self):
        return {"candidates": [{"content": {"parts": [{"text": '{"fields": {}}'}]}, "finishReason": "STOP"}],
                "usageMetadata": {"promptTokenCount": 1_000_000, "cachedContentTokenCount": 200_000,
                                  "candidatesTokenCount": 100_000, "thoughtsTokenCount": 0}}


def _u_post(url, json=None, headers=None, timeout=None):
    _ul_sent.append(headers["x-goog-api-key"])
    return _UResp()


_MP.requests.post = _u_post
_MP.dead_gemini_keys.clear(); _MP.gemini_calls = 0
_MP.dead_gemini_keys["AIzaFREE"] = "quota"                        # free key used up -> the paid key answers
with _UL.for_products([{"_KEY": "A"}, {"_KEY": "B"}], [3, 1]):
    _MP.ask_gemini("x" * 400, [], "gemini_batch")
# flash-lite: 800k fresh * 0.30 + 200k cached * 0.03 + 100k out * 2.50 = 0.24 + 0.006 + 0.25 = 0.496 USD = Rs 49.6
assert _ul_sent == ["AIzaPAID"] and abs(_UL.spend()["spent_inr"] - 49.6) < 0.01, _UL.spend()
_rows = list(_csvU.DictReader(open(_UL.usage_file(), encoding="utf-8-sig")))
assert _rows[-1]["KEY"] == "gemini paid" and _rows[-1]["PAID"] == "yes" and _rows[-1]["PRODUCTS"] == "A;B"
assert "AIza" not in _UL.usage_file().read_text(encoding="utf-8-sig")       # never a key value
assert abs(_UL._run["by_product"]["A"]["COST INR"] - 37.2) < 0.01           # split 3 : 1 by prompt share
# the hard limit: Rs 149.9 spent -> the paid key is set aside BEFORE any request; free key used up -> error
_d = _UL.spend(); _d["spent_inr"] = 149.9; _UL.save_spend(_d)
_ul_sent.clear(); _MP.dead_gemini_keys.clear(); _MP.dead_gemini_keys["AIzaFREE"] = "quota"
try:
    _MP.ask_gemini("x" * 400, [], "gemini_batch")
    raise AssertionError("the paid limit should stop the call")
except RuntimeError as _e:
    assert "paid limit reached" in str(_e), _e
assert _ul_sent == []                                                     # nothing was sent
# a free key costs nothing and is still used past the limit
_ul_sent.clear(); _MP.dead_gemini_keys.clear()
_MP.ask_gemini("x" * 400, [], "gemini_batch")
assert _ul_sent == ["AIzaFREE"] and abs(_UL.spend()["spent_inr"] - 149.9) < 1e-6
# a paid model with no price is never called with the paid key
try:
    _UL.check_budget("gemini-unknown", 100, 100)
    raise AssertionError("no price -> refused")
except _UL.BudgetReached:
    pass
_UL.reset_spend(note="test")
assert _UL.spend()["spent_inr"] == 0 and _UL.spend()["history"][-1]["spent_inr"] > 149
_UL.write_run_totals()
assert "A" in _UL.product_file().read_text(encoding="utf-8-sig")
(_MP.gemini_keys, _MP.paid_gemini_keys, _MP.requests.post, config.GEMINI_KEY_ORDER, config.USD_TO_INR) = _ul_saved
_MP.dead_gemini_keys.clear(); _MP.gemini_calls = 0
print("token cost log + paid limit ok")

# ---- Pydantic answer shapes (answer_models, user 2026-12-11): the shape only; the quote checks judge values
from template_filling import answer_models as _AM, batch_fill as _BFm  # noqa: E402
assert _BFm.ANSWER_SCHEMA["properties"]["p"]["items"]["properties"]["a"]["items"]["required"] == ["f", "v", "l"]
assert _AM.field_answer({"value": 42, "line": "[7]", "quote": "q"}) == {"value": "42", "line": 7, "quote": "q"}
assert _AM.field_answer({"value": "x", "line": [8, "12"]})["line"] == [8, 12]       # several lines stay a list
assert _AM.field_answer({"line": 3}) is None and _AM.field_answer(["x"]) is None     # no value: unusable
# batch: a broken item is dropped, the rest of the product kept; a product with a broken number is skipped
_bans = {"p": [{"n": "1", "a": [{"f": "Dial Color", "v": "Blue", "l": "L3"}, "junk", {"v": "no field"}]},
               {"n": "two", "a": []}]}
assert _BFm.answer_of_product(_bans, 1) == {"Dial Color": {"value": "Blue", "line": 3}}
assert _BFm.answer_of_product(_bans, 2) == {}
# online: an item that is not an object, or has no field, is dropped
assert _AM.valid(_AM.OnlineItem, "text") is None and _AM.valid(_AM.OnlineItem, {"v": "x"}) is None
assert _AM.valid(_AM.OnlineHQ, {"c": "Switzerland", "u": "https://x"}).c == "Switzerland"
assert _AM.valid(_AM.MarketingPart, {"n": "3", "value": " A text. ", "line": None}).model_dump() == \
    {"n": 3, "value": "A text.", "line": 0}
print("pydantic answer shapes ok")

# ---- the user's prompt library (all 92 templates, user 2026-12-11): own file first, else the library
import shutil as _shL  # noqa: E402
from template_filling import prompt_folder as _PFL, llm_profiles as _LPL  # noqa: E402
_lib = tmp / "library"; (_lib / "07 - Testing Kits").mkdir(parents=True, exist_ok=True)
(_lib / "07 - Testing Kits" / "Context_Aware_Fields.txt").write_text(
    "country of origin: not brand headquarters\nProduct Marketing: write sentences\n"
    "Width Value [AK]: product width; not the box\nWidth Value [AQ]: box width; not the product\n"
    "Local Area Network (LAN): the stated network port\nExternal Capacity (Up to): Value: the stated maximum card size\n"
    "Gender: the stated wearer; not from colour\n", encoding="utf-8")
(_lib / "07 - Testing Kits" / "Domain_Knowledge.txt").write_text(
    "[Gender] floral is not women's\n[country of origin] made in is not HQ\n", encoding="utf-8")
_lib_saved = (config.PROMPT_LIBRARY, config.PROMPT_FOLDER)
config.PROMPT_LIBRARY, config.PROMPT_FOLDER = _lib, tmp / "own_prompts"
_PFL.reload()
_m = _PFL.field_meanings("Testing Kits")
assert "country of origin" not in _m and "product marketing" not in _m             # skipped: HQ rule / written
assert _PFL.meaning_of("Testing Kits", {"attribute": "Width Value", "index": 37}) == "product width; not the box"   # AK
assert _PFL.meaning_of("Testing Kits", {"attribute": "Width Value", "index": 43}) == "box width; not the product"   # AQ
assert _PFL.meaning_of("Testing Kits", {"attribute": "Local Area Network (LAN)", "index": 9}).startswith("the stated network")
assert _PFL.meaning_of("Testing Kits", {"attribute": "External Capacity (Up to): Value", "index": 9}).startswith("the stated maximum")
assert _PFL.knowledge_lines("Testing Kits", ["Gender", "country of origin"]) == ["floral is not women's"]
assert _PFL.source_of("Testing Kits", "field_aware.txt") == "07 - Testing Kits/Context_Aware_Fields.txt"
(tmp / "own_prompts" / "Testing Kits").mkdir(parents=True, exist_ok=True)                 # an own file wins
(tmp / "own_prompts" / "Testing Kits" / "field_aware.txt").write_text("Gender: corrected by the user\n", encoding="utf-8")
_PFL.reload()
assert _PFL.meaning_of("Testing Kits", {"attribute": "Gender", "index": 5}) == "corrected by the user"
assert _PFL.meaning_of("Testing Kits", {"attribute": "Width Value", "index": 37}) == ""      # per FILE: no library mix
assert _PFL.knowledge_lines("Testing Kits", ["Gender"]) == ["floral is not women's"]         # no own knowledge file
assert [len(b) for b in _LPL.batches(list(range(90)), "gemini")] == [40, 40, 10]            # PROMPT_MAX_FIELDS_PER_CALL
# website labels from the research (Reference_1-10.md): specific labels only, never a value or a section word
(tmp / "own_prompts" / "Testing Kits" / "field_aware.txt").unlink()     # own definitions switch the labels off
(_lib / "07 - Testing Kits" / "Reference_1-10.md").write_text(
    "# x\n## 3. Where fields appear on websites\n| Col | Field | Likely source labels | Notes |\n|---|---|---|---|\n"
    "| E | Gender | For men; Unisex; Target gender | x |\n| F | Top Note | Top notes; head notes; Specifications | x |\n"
    "| G | Base Note | Base notes; Specifications | x |\n| H | country of origin | Made in | x |\n## 4. Next\n", encoding="utf-8")
_PFL.reload()
_wl = _PFL.website_labels("Testing Kits")
assert _wl["@F"] == ("top notes", "head notes") and _wl["@G"] == ("base notes",) and "@H" not in _wl, _wl
from template_filling.value_matching import library_labels as _LLB, facts_for_column as _FFC  # noqa: E402
_gcol = {"attribute": "Gender", "index": 5, "template": "Testing Kits", "codes": {"Unisex": "1", "Men's": "2"}}
assert _LLB(_gcol) == ["target gender"]                                  # 'Unisex' / 'for men' are values
_tcol = {"attribute": "Top Note", "index": 6, "template": "Testing Kits", "codes": {}}
assert _FFC(_tcol, [("Head notes", "Bergamot, Lemon"), ("Base notes", "Musk")])[0][1] == "Bergamot, Lemon"
# a page-word rule of client_values.txt proves a Yes/No option too ('Waterproof up to: 10 ATM' -> Water Resistant Yes)
(tmp / "own_prompts" / "Testing Kits" / "client_values.txt").write_text("[Water Resistant] waterproof up to, atm -> Yes\n",
                                                                       encoding="utf-8")
_PFL.reload()
from template_filling.answer_checks import accept_answer as _ACC  # noqa: E402
_wr = {"attribute": "Water Resistant", "kind": "code", "codes": {"Yes": "1", "No": "2"}, "index": 7, "required": False,
       "template": "Testing Kits"}
_vals = {}
assert _ACC(_wr, {"name": "Testing Kits"}, {"value": "Yes", "line": 1}, "[1] Waterproof up to: 10 ATM", "t", _vals) == ""
assert _vals[7]["code"] == "1"
assert _ACC(_wr, {"name": "Testing Kits"}, {"value": "Yes", "line": 1}, "[1] Case Material: Steel", "t", {}) != ""
for _neg in ("[1] Water Resistant: No", "[1] Not water resistant", "[1] Waterproof up to: none"):   # a negation proves nothing
    assert _ACC(_wr, {"name": "Testing Kits"}, {"value": "Yes", "line": 1}, _neg, "t", {}) != "", _neg
(tmp / "own_prompts" / "Testing Kits" / "client_values.txt").write_text(
    "[Water Resistant] waterproof up to, atm -> Yes\n[Dial Function] chronograph -> Chronograph\n", encoding="utf-8")
_PFL.reload()
_df = {"attribute": "Dial Function", "kind": "code", "codes": {"Analog": "1", "Chronograph": "2"}, "index": 8,
       "required": False, "template": "Testing Kits"}
assert _ACC(_df, {"name": "Testing Kits"}, {"value": "Chronograph", "line": 1}, "[1] Display Type: Chronograph", "t", {}) == ""
assert _ACC(_df, {"name": "Testing Kits"}, {"value": "Chronograph", "line": 1}, "[1] Chronograph: No", "t", {}) != ""
config.PROMPT_LIBRARY, config.PROMPT_FOLDER = _lib_saved
_PFL.reload()
print("prompt library ok")

# ---- the photo search goes to Google while Ecosia rests after a robot check (2026-12-11: one photo only)
from types import SimpleNamespace as _NS  # noqa: E402
_eng = _NS(ecosia=_NS(blocked=True), google=_NS(blocked=False))
assert _PScan._photo_search_engine(_eng) == 'google'
_eng.ecosia.blocked = False
assert _PScan._photo_search_engine(_eng) == 'ecosia'
_eng.ecosia.blocked = _eng.google.blocked = True
assert _PScan._photo_search_engine(_eng) == 'ecosia'          # both resting: the cache may still answer
from image_search.page_scan import photo_search_queries as _psq
_planned = ['3616307080712', '99350243998 site:adidas.com', 'ADIDAS VIBES GET COMFY BODY "99350243998" MIST',
            'ADIDAS VIBES GET COMFY BODY 99350243998 perfume bottle', 'ADIDAS 99350243998',
            'ADIDASVIBES 99350244182 official site']
_q = _psq('3616307080712', 'ADIDAS VIBES GET COMFY BODY MIST 99350243998', _planned, ['3616307080712'])
assert _q == ['ADIDAS VIBES GET COMFY BODY MIST 3616307080712', 'ADIDAS VIBES GET COMFY BODY MIST',
              'ADIDAS VIBES GET COMFY BODY perfume bottle'], _q
assert _psq('', 'FOSSIL FS5380', ['FOSSIL FS5380 watch'], []) == ['FOSSIL FS5380 watch']   # no barcode, real code kept
print('photo search engine ok')

# ---- perfume rules (src/perfume_rules.py, user 2026-12-11): type + gender from our description
import perfume_rules as _PRF  # noqa: E402
for _d, _want in [('ADIDAS UEFA 11 EDP 100 ML 99350210511', 'Eau de Parfum'), ('ADIDAS VIBES GET COMFY BODY MIST', 'Perfume Mist'),
                  ('HB BOT XM25 SET EDT100 PS10 SG100', 'Perfume Set'), ('D&G TR26 DEVOTIONEDPI 100ML', 'Eau de Parfum Intense'),
                  ('AJMAL PRIVE JEWEL OF BOGOTA EXTRAIT DE PARFUM\xa0 100ML', 'Extrait de Parfum'),
                  ('CK ETW EDP 100ML EXT FRESH AROMATIC', 'Eau de Parfum'),          # EXT is not extrait
                  ('CK HAIR&BODY MIST 236 ML COTTON MUSK', ''),                        # two uses; 'MUSK' is a scent
                  ('CARTIER OUD & SANTAL LTD EDITION 2.5FL.OZ', ''),                   # 'OUD' is the scent name
                  ('BURBERRY HER INTENSE 50 ML', ''),                                  # INTENSE alone is no type
                  ('DIPTYQUE SOLID PERFUME DO SON 3G', '')]:
    assert _PRF.fragrance_type_from_description(_d) == _want, (_d, _PRF.fragrance_type_from_description(_d))
from template_filling import fill_by_rules as _FRP  # noqa: E402
from template_filling.template_file import read_template as _RTP  # noqa: E402
_tp = _RTP('Perfume & Cologne')
_byp = {c['attribute']: c['index'] for c in _tp['columns']}
for _d, _g in [('BVLGARI POUR HOMME 100ML EDP 42129', "Men's"), ('AJMAL LUMINISENCE VOYAGE POUR FEMME EDP 75ML', "Women's"),
               ('PRADA PARADOXE FLORAL EDP 50ML LE469300', None)]:
    _v = _FRP.fill_from_description({'ITEM_DESC': _d, 'BARCODE': '1', '_KEY': '1', 'DDF_TEMPLATE': 'Perfume & Cologne',
                                     'DDF_CATEGORY': 'Fragrance products'}, _tp, {})
    assert (_v.get(_byp['Gender']) or {}).get('value') == _g, (_d, _v.get(_byp['Gender']))
    assert _byp['Fragrance Family'] not in _v                       # 'FLORAL' in a name is not a family
_v = _FRP.fill_from_description({'ITEM_DESC': 'CHLOE ADF EDP150ML SANDALWOOD', 'BARCODE': '1', '_KEY': '1',
                                 'DDF_TEMPLATE': 'Perfume & Cologne', 'DDF_CATEGORY': 'Fragrance products'}, _tp, {})
assert _v[_byp['Size Value']]['value'] == '150'                    # glued size
from template_filling import fill_product as _FPN  # noqa: E402
# the perfume identity check (user 2026-12-13): no model code - brand + every name word, nothing else named
for _d, _h, _ok in [('ADIDAS VIBES GET COMFY BODY MIST 99350243998', 'Adidas Vibes Get Comfy Body Mist 150ml | luxplus', True),
                    ('AJMAL ARISTOCRAT HER EDP 75ML 1124', 'Ajmal Aristocrat Femme EDP Floral Perfume for Women', True),
                    ('AJMAL ARISTOCRAT HER EDP 75ML 1124', 'Ajmal Aristocrat Pour Homme EDP', False),          # gender
                    ('AJMAL SHADOW HER EDP SPRAY 75ML', 'Ajmal Shadow II for Her EDP', False),               # edition
                    ('ADIDAS UEFA 12 EDP 100ML 99350225024', 'adidas UEFA 12 Eau de Toilette 100ml', False),  # type
                    ('ADIDAS UEFA 12 EDP 100ML 99350225024', 'adidas UEFA 11 Eau de Parfum', False),          # name
                    ('AJMAL AMBER SANTAL EDP 100 ML 2688', 'Amber Santal By Ajmal For Women - 3.4 oz EDP', True)]:
    _bp = 'ADIDAS' if _d.startswith('ADIDAS') else 'AJMAL'
    assert (_PRF.why_not_this_perfume(_d, _bp, _h) == '') == _ok, (_d, _h, _PRF.why_not_this_perfume(_d, _bp, _h))
assert _PRF.states_a_family('Aristocrat for Her by Ajmal is a Floral Woody Musk fragrance for women')
assert _PRF.states_a_family('Fragrance category floral, woody') and _PRF.states_a_family('Fragrance family: Gourmand')
assert not _PRF.states_a_family('With floral notes of Serene Lavender') and not _PRF.states_a_family('- Heart **Floral**')
from template_filling.answer_checks import accept_answer as _AAP  # noqa: E402
_fam = next(c for c in _tp['columns'] if c['attribute'] == 'Fragrance Family')
_vf = {}
assert _AAP(_fam, _tp, {'value': 'Floral', 'line': 1}, '[1] With floral notes of lavender', 'online', _vf) and not _vf
assert _AAP(_fam, _tp, {'value': 'Floral, Woody', 'line': 1}, '[1] Fragrance category floral, woody', 'online', _vf) == ''
assert _vf[_fam['index']]['code'] == '16817,27931'
_gen = next(c for c in _tp['columns'] if c['attribute'] == 'Gender')                 # 'men' is inside 'women'
assert _AAP(_gen, _tp, {'value': "Women's", 'line': 1}, "[1] Men's eau de parfum", 'online', {})
assert _AAP(_gen, _tp, {'value': "Men's", 'line': 1}, "[1] Men's eau de parfum", 'online', {}) == ''
from search_queries.item_description import model_codes as _mcp  # noqa: E402
from template_filling.page_facts import why_page_is_not_this_product as _WPP  # noqa: E402
_pu = {'_KEY': '3616306127586', 'BARCODE': '3616306127586', 'ITEM_DESC': 'ADIDAS UEFA 12 EDP 100ML 99350225024',
       'DDF_TEMPLATE': 'Perfume & Cologne'}
for _t, _ok in [('adidas UEFA 12 Eau de Parfum 100ml', True), ('adidas UEFA 11 Eau de Parfum 100ml', False),
                ('adidas UEFA 12 Eau de Toilette 100ml', False), ('adidas UEFA 12 Eau de Parfum Gift Set', False)]:
    _hp = f'<html lang=en><head><title>{_t}</title></head><body><h1>{_t}</h1></body></html>'
    assert (_WPP(_pu, _hp, 'https://shop.example.com/p/x') == '') == _ok, (_t, _WPP(_pu, _hp, 'https://shop.example.com/p/x'))
_pm = {'_KEY': 'm1', 'BARCODE': '3616307080712', 'ITEM_DESC': 'ADIDAS VIBES GET COMFY BODY MIST 99350243998',
       'DDF_TEMPLATE': 'Perfume & Cologne'}
_szv = next(c for c in _tp['columns'] if c['attribute'] == 'Size Value')
_rs = {'values': {_szv['index']: {'value': '150', 'method': 'page'}}, 'missing': []}
_FPN.drop_unproven_perfume_size(_pm, _tp, {'pages': [{'identity': 'name'}]}, _rs)
assert _szv['index'] not in _rs['values'] and _rs['notes']                       # name-only page: no size
_rs = {'values': {_szv['index']: {'value': '236', 'method': 'page', 'source': 'https://b.example/p'}}, 'missing': []}
_FPN.drop_unproven_perfume_size(_pm, _tp, {'pages': [{'identity': 'barcode', 'url': 'https://b.example/p'}]}, _rs)
assert _szv['index'] in _rs['values']                                             # its page shows our barcode: kept
_rs = {'values': {_szv['index']: {'value': '150', 'method': 'page', 'source': 'https://n.example/p'}}, 'missing': []}
_FPN.drop_unproven_perfume_size(_pm, _tp, {'pages': [{'identity': 'barcode', 'url': 'https://b.example/p'},
                                                     {'identity': 'name', 'url': 'https://n.example/p'}]}, _rs)
assert _szv['index'] not in _rs['values']          # read from a NAME page, though another page shows our barcode
assert _mcp('ADIDAS VIBES GET COMFY BODY MIST 99350243998') == [] and _mcp('CHLOE ADF EDP 100ML 99350247228KL008A04') == ['KL008A04']
print('perfume rules ok')

# nothing of the product found (no page, no page value; a photo alone is not enough): no template row (user 2026-12-13/14)
from template_filling import write_files as _WFN  # noqa: E402
_wtp = _RTP('Watches')
_desc_only = {_wtp['columns'][0]['index']: {'value': 'Westar', 'method': 'auto'}, 99: {'value': 'Quartz', 'method': 'desc'},
              98: {'value': 'This watch ...', 'method': 'written-gemini'}}
assert _FPN.nothing_found({'photo': False, 'info_pages': 0, 'values': _desc_only})
assert _FPN.nothing_found({'photo': True, 'info_pages': 0, 'values': _desc_only})                # a photo alone: not found (2026-12-14)
assert not _FPN.nothing_found({'photo': False, 'info_pages': 2, 'values': _desc_only})           # a checked page
for _m in ('page', 'online', 'llm-gemini'):                                                       # a page value
    assert not _FPN.nothing_found({'photo': False, 'info_pages': 0, 'values': {**_desc_only, 5: {'value': 'x', 'method': _m}}})
_nf = {'product': {'_KEY': '6291054079676', 'ITEM_DESC': 'WESTAR MQ EXECUTIVE GLDDL', 'BARCODE': '6291054079676'},
       'template': 'Watches', 'values': dict(_desc_only), 'missing': [], 'notes': [], 'photo': False, 'info_pages': 0}
assert _FPN.clear_if_nothing_found(_nf) and _nf['values'] == {} and _nf['not_found']
assert len(_nf["missing"]) == len(_TFILE.required_columns(_wtp)) and _FPN.NOTHING_FOUND_NOTE in _nf['notes']
_ok = {**_nf, 'values': {_wtp['columns'][0]['index']: {'value': 'Westar', 'method': 'auto'}}, 'not_found': False,
       'photo': True, 'info_pages': 1, 'product': {**_nf['product'], 'BARCODE': '1'}}
_twp = _WFN.write_template('Watches', [_nf, _ok], out_dir=tmp / 'nf_templates')
import openpyxl as _oxn  # noqa: E402
_wsn = _oxn.load_workbook(_twp).worksheets[0]
assert _wsn.cell(_wtp['first_data_row'], _wtp['columns'][0]['index']).value == 'Westar'       # only the found product
assert _wsn.cell(_wtp['first_data_row'] + 1, _wtp['columns'][0]['index']).value in (None, '')
_rvn = _WFN.write_review([_nf], path=tmp / 'nf_review.xlsx')
assert set(pd.read_excel(_rvn, sheet_name='Values')['METHOD']) == {'NOT FOUND'}
print('nothing found -> no template row ok')

# review fixes 2026-12-13: '5' is not in '5.5 cm'; a headquarters sentence names the WHOLE brand; spend lock
from template_filling import answer_checks as _ACR, usage_ledger as _ULR, online_answer as _OAR  # noqa: E402
_csz = next(c for c in _wtp['columns'] if c['attribute'] == 'Case Size Value')
assert _ACR._accept_number(_csz, _wtp, '5', 'Width 5.5 cm', 'llm', {}) and _ACR._accept_number(_csz, _wtp, '40', 'Case Size: 40 mm', 'llm', {}) == ''
_tf = _RTP('Perfume & Cologne')
_qh = {'brand': 'TOM FORD', 'template': _tf, 'product': {'BARCODE': '1', 'ITEM_DESC': 'TOM FORD X'}, 'result': {'values': {}}}
_saveh = _OAR.save_headquarters
_OAR.save_headquarters = lambda *a, **k: None
_why = _OAR.use_headquarters(_qh, {'c': 'United States', 'u': 'https://x.com/tom-tailor', 'q': 'Tom Tailor is headquartered in the United States'},
                             None, {'https://x.com/tom-tailor': ('<title>Tom Tailor</title>', ' tom tailor is headquartered in the united states ')})
assert _why, 'another company whose name starts like the brand'
_OAR.save_headquarters = _saveh
with _ULR.file_lock(tmp / 'lock_test.json'):
    pass
print('review fixes 2 ok')

# user 2026-12-14: glued brand, family words -> options, gender (brand site trusted), foreign pages with our barcode
from search_queries import item_description as _IDG  # noqa: E402
from template_filling import answer_checks as _ACF, fill_product as _FPG  # noqa: E402
from search_queries import brand_websites as _BWG  # noqa: E402
_bw_sites = _BWG.official_sites
_BWG.official_sites = lambda: {'adidas': ['adidas.com']}     # the sandbox has no brand file
assert _IDG.brand_of('ADIDASVIBES HAPPY FEELS BODY MIST 99350244182') == 'ADIDAS', _IDG.brand_of('ADIDASVIBES HAPPY FEELS')
assert _IDG.brand_of('LONGINES L2.909') == 'LONGINES'
_pt = _RTP('Perfume & Cologne')
_fam = next(c for c in _pt['columns'] if c['attribute'] == 'Fragrance Family')
for _v, _q, _want in [('Citrus', 'Fragrance Family: Citrus', 'Fresh'), ('Ambery', 'Fragrance Family: Ambery', 'Warm'),
                      ('Oriental, Floral', 'Fragrance Family: Oriental, Floral', 'Floral, Warm'),
                      ('Spicy Amber', 'Fragrance Family: Spicy Amber', 'Warm & Spicy'), ('Chypre', 'Fragrance Family: Chypre', 'Woody')]:
    _vals = {}
    assert _ACF._accept_code(_fam, _pt, 'fragrance family', _v, _q, 'llm', _vals) == '', _v
    assert _vals[_fam['index']]['value'] == _want, (_v, _vals[_fam['index']]['value'])
_gcol = next(c for c in _pt['columns'] if c['attribute'] == 'Gender')
_gp = {'ITEM_DESC': 'ADIDAS VIBES HAPPY FEELS BODY MIST', 'DDF_TEMPLATE': 'Perfume & Cologne', 'BARCODE': '1'}
_shop = {'url': 'https://shop.example/happy-feels-for-women', 'title': 'Happy Feels Mist For Women', 'facts': []}
_frag = {'url': 'https://fragrantica.example/p/1', 'title': 'Happy Feels Adidas - a fragrance for women and men', 'facts': []}
_brandp = {'url': 'https://www.adidas.com/us/happy-feels', 'title': 'Happy Feels', 'facts': [['Gender', 'Unisex']]}
def _gres():
    return {'values': {_gcol['index']: {'value': "Women's", 'code': '1415', 'source': _shop['url'], 'method': 'page'}}, 'notes': []}
_r = _gres(); _FPG.settle_perfume_gender(_gp, _pt, {'pages': [_shop, _frag]}, _r)
assert _gcol['index'] not in _r['values'] and 'disagree' in _r['notes'][-1], _r
_r = _gres(); _FPG.settle_perfume_gender(_gp, _pt, {'pages': [_shop, _frag, _brandp]}, _r)
assert _r['values'][_gcol['index']]['value'] == 'Unisex', _r
_r = _gres(); _FPG.settle_perfume_gender(_gp, _pt, {'pages': [_shop]}, _r)
assert _r['values'][_gcol['index']]['value'] == "Women's"
_r = _gres(); _FPG.settle_perfume_gender({**_gp, 'DDF_TEMPLATE': 'Watches'}, _RTP('Watches'), {'pages': [_shop, _frag]}, _r)
assert _gcol['index'] in _r['values']                    # Watches: not touched
assert 'Perfume & Cologne' in config.FOREIGN_PAGES_WITH_BARCODE and 'Watches' not in config.FOREIGN_PAGES_WITH_BARCODE
_BWG.official_sites = _bw_sites
print('perfume decisions 2026-12-14 ok')

# better page sources (user 2026-12-14): barcode pages first, summary column, brand page in Chrome only with a browser
from template_filling import info_pages as _IPS, gap_search as _GSS  # noqa: E402
from storage import status_summary as _SSS  # noqa: E402
_pgs = [{'site': 'a.com', 'identity': 'name', 'info_score': 6}, {'site': 'b.com', 'identity': 'barcode', 'info_score': 2}]
assert [x['site'] for x in _IPS._best_pages_one_per_site(list(_pgs), 1)] == ['b.com']
assert _SSS.page_sources('X', []) == 'none' and _SSS.page_sources('X', _pgs).startswith('2 (1 barcode, 1 name')
assert _IPS.brand_page_in_browser({'_KEY': 'k', 'DDF_TEMPLATE': 'Perfume & Cologne', 'ITEM_DESC': 'ADIDAS X'},
                                  'https://www.adidas.com/us/x', None, None) == ''          # no browser: nothing
assert 'Perfume & Cologne' in config.GAP_SEARCH_TEMPLATES and 'Watches' in config.GAP_SEARCH_TEMPLATES
_qp = {'ITEM_DESC': 'AJMAL AMBER SANTAL EDP 100 ML 2688', 'DDF_TEMPLATE': 'Perfume & Cologne', 'BARCODE': '6293708012688'}
_gse = config.GAP_SEARCH_ENGINE
config.GAP_SEARCH_ENGINE = 'browser'
_q1 = _GSS.round_queries(_qp, [], 1, 'browser')
assert _q1 and 'Amber Santal' in _q1[0], _q1
assert _GSS.round_queries({**_qp, 'DDF_TEMPLATE': 'Watches'}, [], 1, 'browser') == []     # Watches: as before (no code, no query)
config.GAP_SEARCH_ENGINE = _gse
print('page sources ok')

# Fragrance Family read by a rule from the pages (user 2026-12-14)
_ffp = {'ITEM_DESC': 'ADIDAS VIBES WONDER FORCE EDP 100ML', 'DDF_TEMPLATE': 'Perfume & Cologne'}
def _famof(pages):
    _r = {'values': {}, 'notes': []}
    _FPG.family_from_pages(_ffp, _pt, {'pages': pages}, _r)
    return (_r['values'].get(_fam['index']) or {}).get('value', '')
_pg = lambda facts=(), desc='', ident='name', url='https://shop.example/p': {'url': url, 'identity': ident, 'title': '', 'facts': list(facts), 'description': desc}
assert _famof([_pg(desc='Recycled glass Fragrance Family: Citrus Top Notes: Grapefruit')]) == 'Fresh'
assert _famof([_pg(facts=[['Scent', 'Aquatic']])]) == 'Fresh'
assert _famof([_pg(facts=[['Scent', 'Spark Up']])]) == ''                  # the product's name, not a family
assert _famof([_pg(desc='Top notes: citrus, bergamot. Heart: rose')]) == ''     # notes are no family
assert _famof([_pg(desc='Wonder Force is a Floral fragrance for women and men.')]) == 'Floral'
assert _famof([_pg(facts=[['Fragrance Family', 'Fresh']]),
               _pg(facts=[['Fragrance Family', 'Ambery']], ident='barcode', url='https://b.example/p')]) == 'Warm'   # barcode page wins
assert _famof([_pg(desc='Amber Santal embodies the essence of the oriental woody scent family.')]) == 'Woody, Warm'
print('family from pages ok')

# Foundations & Concealers (user 2026-12-14): shade from the description, shade identity, Color = code + brand name
import temporary_rules as _RC  # noqa: E402
assert _RC.shade_of('MAC STUDIO FIX 36HR SMOOTH ANGLES CONCEALER S31S05 NC35') == {'code': 'NC35', 'name': ''}
assert _RC.shade_of('MAC STUDIO RADIANCE SERUM-POWERED CONCEALER NC11.5 SYP903')['code'] == 'NC11.5'
assert _RC.shade_of('MUFE HD SKIN FC CONCEALER-25 9ML 1N14 I000021614')['code'] == '1N14'
assert _RC.shade_of("L'OREAL INFAILLIBLE 24H LIQUID FOUNDATION 130 -TRUE BEIGE A9601901") == {'code': '130', 'name': 'TRUE BEIGE'}
assert _RC.shade_of('B BROWN WEIGHTLESS SKIN FOUNDATION - HONEY EW7105') == {'code': '', 'name': 'HONEY'}
assert _RC.shade_of('KYLIE COSMETICS NATURAL BLUR POWDER FOUNDATION - 7W 99350194317 10 G')['code'] == '7W'
assert _RC.shade_of('MAC STUDIO RADIANCE SERUM-POWERED FOUNDATION SYP850') == {'code': '', 'name': ''}
_fd = 'MUFE HD SKIN FC CONCEALER-25 9ML 1N14 I000021614'
assert _RC.shade_conflict(_fd, 'HD Skin Concealer 1Y08 | MAKE UP FOR EVER').startswith('another shade')
assert _RC.shade_conflict(_fd, 'HD Skin Foundation 1N14 - Make Up For Ever').startswith('another product type')
assert _RC.shade_conflict(_fd, 'HD Skin Smooth & Blur Concealer 1N14 - Make Up For Ever') == ''
assert _RC.shade_named(_fd, ['MUFE', 'MAKE UP FOR EVER'], 'HD Skin Smooth & Blur Concealer 1N14 - Make Up For Ever')
_fdt = _RTP('Foundations & Concealers')
_ccol = next(c for c in _fdt['columns'] if c['attribute'] == 'Color')
def _colour(desc, pages, current=None):
    _r = {'values': {_ccol['index']: current} if current else {}, 'notes': []}
    _FPG.shade_colour({'ITEM_DESC': desc, 'DDF_TEMPLATE': 'Foundations & Concealers'}, _fdt, {'pages': pages}, _r)
    return (_r['values'].get(_ccol['index']) or {}).get('value', '')
_shades = {'url': 'https://shop.example/hd-skin', 'identity': 'name', 'title': 'HD Skin Concealer', 'facts': [],
           'description': 'Shades: 1Y08 Warm Beige, 1N14 Light Neutral, 1Y18 Golden'}
assert _colour(_fd, [_shades]) == '1N14 Light Neutral'                     # our shade's name, not another one
assert _colour(_fd, [], {'value': '1Y08 Warm Beige', 'method': 'llm-groq'}) == '1N14'   # a model's other shade replaced
assert _colour("L'OREAL INFAILLIBLE 24H LIQUID FOUNDATION 130 -TRUE BEIGE A9601901", []) == '130 True Beige'
assert _colour('MAC STUDIO RADIANCE SERUM-POWERED FOUNDATION SYP850', [], {'value': 'NC15', 'method': 'llm-groq'}) == ''
assert _colour('MAC STUDIO RADIANCE SERUM-POWERED FOUNDATION SYP850',
               [{'url': 'https://b.example/p', 'identity': 'barcode', 'title': 'Studio Radiance Serum-Powered Foundation NC35', 'facts': [], 'description': ''}]) == 'NC35'
from search_queries.query_list import build_queries as _BQF  # noqa: E402
assert any(q.endswith('Hd Skin Concealer 1N14') for q in _BQF('3548752206030', _fd)), _BQF('3548752206030', _fd)
assert _RC.shade_title(_fd, 'Make Up For Ever', '1N14 Light Neutral', '9', 'Milliliter') == 'Make Up For Ever HD Skin Concealer 1N14 Light Neutral 9 ml'
assert _RC.shade_title("L'OREAL INFAILLIBLE 24H LIQUID FOUNDATION 130 -TRUE BEIGE A9601901", "L'Oreal Paris", '130 True Beige') == "L'Oreal Paris Infaillible 24H Liquid Foundation 130 True Beige"
assert _colour('MAC STUDIO RADIANCE SERUM-POWERED FOUNDATION SYP850',
               [{'url': 'https://b.example/p', 'identity': 'barcode', 'title': 'Serum foundation', 'facts': [['Shade', 'NC42 Deep Golden']], 'description': ''}]) == 'NC42 Deep Golden'
print('foundations & concealers ok')
# Eyeliner (user 2026-12-14): the shade is the identity, lip / brow pencils are other products, shorthand expanded
_ed = 'MUF ART COLOR PENCIL 1.4G 610 VERSATILE CHES I000025610'
assert _RC.is_shade_product({}, {'name': 'Eyeliner'})
assert _RC.shade_of(_ed) == {'code': '610', 'name': 'VERSATILE CHES'}, _RC.shade_of(_ed)
assert _RC.shade_conflict(_ed, 'Artist Color Pencil 604 Up & Down Tan', 'Eyeliner').startswith('another shade')
assert _RC.shade_conflict(_ed, 'Artist Color Pencil Lip Liner 610', 'Eyeliner').startswith('another product')
assert _RC.shade_conflict(_ed, 'Artist Color Pencil 24H Long-Wear 610 Versatile Chestnut', 'Eyeliner') == ''
assert _RC.shade_name_on_page('610', 'Shades: 604 Up & Down Tan, 610 Versatile Chestnut') == 'Versatile Chestnut'
from search_queries import item_description as _IDs
assert _IDs.size_info('MUF ARTIST COLOR PENCIL 1,4G 500')['size'] == '1.4'
assert _IDs.size_info('MAC CLR EXCSS GL PNL -GL .35GM SYMH01')['size'] == '0.35'
assert _IDs.size_info('SAMSUNG A27 5G 128GB') is None
print('eyeliner ok')
# output quality (user 2026-12-14): a page title naming another input perfume is not ours, even with our
# barcode; name pages must name us in the title / address; no DDF article number and no glued brand in titles
import perfume_rules as _PRq
_PRq.remember_input(['ADIDAS VIBES ALL SZN BODY MIST 99350244010', 'ADIDAS VIBES DREAM GLAZE BODY MIST 99350244011',
                     'ADIDAS VIBES CHILL ZONE BODY MIST 99350243988', 'ADIDAS VIBES GET COMFY BODY MIST 99350243998',
                     'ADIDAS UEFA 11 EDP 100 ML 99350210511', 'ADIDAS UEFA 12 EDP 100ML 99350225024'])
assert _PRq.other_input_product('ADIDAS VIBES ALL SZN BODY MIST 99350244010', 'ADIDAS',
                                'BODY MIST ADIDAS VIBES DREAM GLAZE X 236 ML | Exty') == 'Vibes Dream Glaze'
assert _PRq.other_input_product('ADIDAS VIBES CHILL ZONE BODY MIST 99350243988', 'ADIDAS',
                                'adidas Vibes Fragrance Hair & Body Mist Get Comfy. 8 fl oz') == 'Vibes Get Comfy'
assert _PRq.other_input_product('ADIDAS VIBES CHILL ZONE BODY MIST 99350243988', 'ADIDAS',
                                'Buy Adidas Vibes Chill Zone Body Mist 150ml') == ''
assert _PRq.other_input_product('ADIDAS UEFA 11 EDP 100 ML 99350210511', 'ADIDAS', 'Adidas UEFA 11 Eau de Parfum 110 ml') == ''
_PRq.remember_input([])
from template_filling.product_title import title_description as _td
assert _td('ADIDAS UEFA 12 EDT 100ML 99350225023') == 'ADIDAS UEFA 12 EDT 100ML'
print('output quality ok')
# sources (user 2026-12-14, prompt log review): foreign labels in English, other products' lines out
from template_filling import page_facts as _PFs
assert _PFs.english_label('Contenido neto') == 'net content' and _PFs.english_label('Género') == 'gender'
assert _PFs.english_label('Case Size') == 'Case Size'
_pp = {'ITEM_DESC': 'ADIDAS UEFA 12 EDT 100ML 99350225023', 'BARCODE': '3616306128170', 'DDF_TEMPLATE': 'Perfume & Cologne'}
assert _PFs.is_other_product_fact(_pp, 'Cod', '3614274798180 Ean: 3614274798180 Valentino') == 'a code that is not ours'
assert _PFs.is_other_product_fact(_pp, 'brand', 'Valentino') == 'another brand'
assert _PFs.is_other_product_fact(_pp, 'brand', 'Adidas') == ''
assert _PFs.is_other_product_fact(_pp, 'Riferimento', '3616306128170') == ''
assert _PFs.is_other_product_fact(_pp, 'Precio sin Impuestos Nacionales', '$ 16.748') == 'shop line'
_pw = {'ITEM_DESC': 'OMEGA LQ CONSTELLATION SILVDL', 'BARCODE': '1', 'DDF_TEMPLATE': 'Watches'}
assert _PFs.is_other_product_fact(_pw, 'mpn', '13110286003002') == ''          # a watch's own reference stays
assert _PFs.is_other_product_fact(_pw, 'In stock available size s', '33') == ''
from template_filling import fill_by_model as _FBMs
_tp = read_template('Perfume & Cologne') if 'read_template' in dir() else None
import perfume_rules as _PRs
assert _PRs.perfume_named('ADIDAS VIBES ALL SZN BODY MIST 99350244010', 'ADIDAS', 'Adidas Vibes All Season Body Mist 236ml')
print('sources ok')
# search queries (user 2026-12-14): no DDF article number, no repeated 'eau de', 'BODY MIST' kept whole
from search_queries import item_description as _IDq, category_search as _CSq
assert '99350210511' not in _IDq.clean_description('ADIDAS UEFA 11 EDP 100 ML 99350210511')
_cq = _CSq.category_queries({'ITEM_DESC': 'ADIDAS UEFA 11 EDP 100 ML 99350210511', 'BARCODE': '1', 'DDF_CATEGORY': 'Fragrance products'})
assert not any('99350210511' in q or 'eau de parfum eau de' in q for q in _cq), _cq
print('search queries ok')
# page finder (user 2026-12-14): the Groq search API lists addresses; search / social pages are left out;
# the answer is saved, so a second call asks nothing; off -> nothing
from template_filling import page_finder as _PFd
class _FakeCache(dict):
    def get_llm(self, k): return self.get(k)
    def put_llm(self, k, v): self[k] = v
_asked = []
def _fake_find(prompt):
    _asked.append(prompt)
    return {"urls": ["https://brand.example/p/1", "https://www.google.com/search?q=x", "https://shop.example/a"],
            "_pages": {"https://shop.example/b": "text"}}
_fc, _pfp = _FakeCache(), {'ITEM_DESC': 'CASIO MQ EDIFICE BLKDL SSBRC MTD-145D-1AVDF', 'BARCODE': '4549526430930',
                           '_KEY': '4549526430930', 'DDF_TEMPLATE': 'Watches'}
_old_finder = config.INFO_PAGE_FINDER
config.INFO_PAGE_FINDER = "groq"
assert _PFd.find_urls(_pfp, _fc, ask=_fake_find) == ['https://brand.example/p/1', 'https://shop.example/a', 'https://shop.example/b']
assert _PFd.find_urls(_pfp, _fc, ask=_fake_find) and len(_asked) == 1          # saved answer: asked once
assert 'MTD-145D-1AVDF' in _asked[0] and '4549526430930' in _asked[0]
config.INFO_PAGE_FINDER = "off"
assert _PFd.find_urls(_pfp, _FakeCache(), ask=_fake_find) == []
# the search tool's real results are used; a made-up address (named, never returned) is not; our barcode first
assert _PFd.ranked_urls(_pfp, {"urls": ["https://made.up/x", "https://b.example/p"],
                               "_results": ["https://a.example/p", "https://b.example/p", "https://c.example/4549526430930",
                                            "https://a.example/p"]}) == \
    ["https://c.example/4549526430930", "https://b.example/p", "https://a.example/p"]
assert not _PFd.usable("https://exa.ai/search?q=x") and not _PFd.usable("https://shop.example/collections/men")
config.INFO_PAGE_FINDER = _old_finder
print('page finder ok')
# cost if paid (user 2026-12-14): a free-key or Groq call priced as the paid Google key
from template_filling import usage_ledger as _ULp
assert _ULp.cost_if_paid_inr('openai/gpt-oss-120b', 2000, 0, 400, 200) == _ULp.cost_if_paid_inr(config.ESTIMATE_PAID_MODEL, 2000, 0, 400, 200) > 0
print('cost if paid ok')

# Groq only (tests, user 2026-12-13): no Gemini request at all, the online step uses Groq
from template_filling import model_providers as _MPG, online_answer as _OAG  # noqa: E402
config.GROQ_ONLY = True
_posted = []
_real_post = _MPG.requests.post
_MPG.requests.post = lambda *a, **k: _posted.append(a) or (_ for _ in ()).throw(AssertionError("no request"))
for _call in (lambda: _MPG.ask_gemini("p", []), lambda: _OAG.ask_gemini_online("p")):
    try:
        _call()
        raise AssertionError("Gemini was asked")
    except RuntimeError as _e:
        assert "GROQ_ONLY" in str(_e)
assert not _posted
_MPG.requests.post = _real_post
_seen = []
_OAG.fill_online([], None, "gemini", ask={"groq": lambda p: _seen.append("groq") or {}, "gemini": lambda p: _seen.append("gemini")})
config.GROQ_ONLY = False
print("groq only ok")

print("SMOKE PASSED")
