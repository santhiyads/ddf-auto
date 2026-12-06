"""SQLite cache + resume state. Also stores raw product pages on disk."""
import hashlib
import json
import logging
import sqlite3
import threading
import time

import config


log = logging.getLogger(__name__)


def _load(text, default=None):
    """json.loads that never stops a run: a damaged cache row is logged and treated as missing
    (the product / search / answer is simply done again)."""
    try:
        return json.loads(text)
    except (TypeError, ValueError) as e:
        log.warning("damaged cache entry ignored (%s): %.80r", e, text)
        return default


def _norm(q: str) -> str:
    return " ".join((q or "").lower().split())


class Cache:
    def __init__(self, path=config.DB_PATH):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(path), check_same_thread=False)
        # the readable info records of THIS database: cache/product_info for cache/cache.sqlite
        self.info_dir = path.parent / ("product_info" if path.name == "cache.sqlite" else f"{path.stem}_product_info")
        self.lock = threading.Lock()
        try:                      # WAL: readers (report, app, tools) don't block the running pipeline
            self.db.execute("PRAGMA journal_mode=WAL")
            self.db.execute("PRAGMA synchronous=NORMAL")
        except sqlite3.DatabaseError as e:
            log.warning("SQLite WAL mode not available (%s) - default journal used", e)
        with self.lock:
            self.db.executescript("""
            CREATE TABLE IF NOT EXISTS search_cache(
                engine TEXT, query TEXT, status TEXT, results TEXT, ts REAL,
                PRIMARY KEY(engine, query));
            CREATE TABLE IF NOT EXISTS products(
                item TEXT PRIMARY KEY, record TEXT, ts REAL);
            CREATE TABLE IF NOT EXISTS image_hashes(
                sha256 TEXT PRIMARY KEY, item TEXT);
            CREATE TABLE IF NOT EXISTS image_hash_users(
                sha256 TEXT, item TEXT, PRIMARY KEY(sha256, item));
            CREATE TABLE IF NOT EXISTS url_checks(
                item TEXT, url TEXT, verdict TEXT, ts REAL, PRIMARY KEY(item, url));
            CREATE TABLE IF NOT EXISTS vision_checks(
                sha256 TEXT, ident TEXT, answer TEXT, ts REAL, PRIMARY KEY(sha256, ident));
            CREATE TABLE IF NOT EXISTS examples(
                item TEXT, category TEXT, desc TEXT, context TEXT, verdict TEXT, source TEXT,
                ts REAL, PRIMARY KEY(item, context));
            CREATE TABLE IF NOT EXISTS rejected_images(
                item TEXT, base TEXT, reason TEXT, ts REAL, PRIMARY KEY(item, base));
            CREATE TABLE IF NOT EXISTS llm_checks(
                key TEXT PRIMARY KEY, answer TEXT, ts REAL);
            CREATE TABLE IF NOT EXISTS host_health(
                host TEXT PRIMARY KEY, refusals INTEGER, captchas INTEGER, timeouts INTEGER,
                last_ts REAL);
            CREATE TABLE IF NOT EXISTS product_info(
                item TEXT PRIMARY KEY, record TEXT, ts REAL);
            """)
            self.db.commit()

    # --- the clean information record of a product (info_collector): its best pages' facts,
    # keyed by _KEY (the barcode, or ITEM_<id> when the input has no barcode).
    # The READABLE file cache/product_info/<key>.json is the main store (open it in any editor);
    # the sqlite row is the index and the fallback for records saved before the files existed.
    def info_path(self, item, suffix=".json"):
        """cache/product_info/<key>.json (suffix '.sources.txt': the lines last sent to the models)."""
        import re as _re
        return self.info_dir / (_re.sub(r"[^A-Za-z0-9_.-]", "_", str(item)) + suffix)

    def get_info(self, item):
        path = self.info_path(item)
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                pass                       # damaged file: the sqlite copy below
        with self.lock:
            r = self.db.execute("SELECT record FROM product_info WHERE item=?", (item,)).fetchone()
        return _load(r[0]) if r else None

    def put_info(self, item, record):
        with self.lock:
            self.db.execute("INSERT OR REPLACE INTO product_info VALUES(?,?,?)",
                            (item, json.dumps(record, ensure_ascii=False), time.time()))
            self.db.commit()
        path = self.info_path(item)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(path)

    def all_info(self):
        with self.lock:
            rows = self.db.execute("SELECT item, record FROM product_info").fetchall()
        return {k: v for k, v in ((k, _load(r)) for k, r in rows) if v is not None}

    # --- search results (only successful searches are cached; failures are retried)
    def get_search(self, engine, query):
        with self.lock:
            r = self.db.execute("SELECT results FROM search_cache WHERE engine=? AND query=?",
                                (engine, _norm(query))).fetchone()
        return _load(r[0]) if r else None

    def put_search(self, engine, query, results):
        with self.lock:
            self.db.execute("INSERT OR REPLACE INTO search_cache VALUES(?,?,?,?,?)",
                            (engine, _norm(query), "ok", json.dumps(results), time.time()))
            self.db.commit()
        d = config.CACHE_DIR / engine
        d.mkdir(parents=True, exist_ok=True)
        name = hashlib.sha1(_norm(query).encode()).hexdigest()[:16] + ".json"
        (d / name).write_text(json.dumps({"query": query, "results": results}, indent=2,
                                         ensure_ascii=False), encoding="utf-8")

    # --- per-product state (resume)
    def get_product(self, item):
        with self.lock:
            r = self.db.execute("SELECT record FROM products WHERE item=?", (item,)).fetchone()
        return _load(r[0]) if r else None

    def put_product(self, item, record):
        with self.lock:
            self.db.execute("INSERT OR REPLACE INTO products VALUES(?,?,?)",
                            (item, json.dumps(record, ensure_ascii=False), time.time()))
            self.db.commit()

    def product_time(self, item):
        """When this product's record was last saved (epoch seconds), or None."""
        with self.lock:
            r = self.db.execute("SELECT ts FROM products WHERE item=?", (item,)).fetchone()
        return r[0] if r else None

    def all_products(self):
        with self.lock:
            rows = self.db.execute("SELECT item, record FROM products").fetchall()
        return {i: v for i, v in ((i, _load(r)) for i, r in rows) if v is not None}

    def delete_product(self, item):
        with self.lock:
            self.db.execute("DELETE FROM products WHERE item=?", (item,))
            self.db.commit()

    # --- image hash ownership (duplicate-image detection across items)
    def hash_owner(self, sha):
        with self.lock:
            r = self.db.execute("SELECT item FROM image_hashes WHERE sha256=?", (sha,)).fetchone()
        return r[0] if r else None

    def register_hash(self, sha, item):
        """Duplicates are allowed (e.g. sizes of the same style); every user is recorded."""
        with self.lock:
            self.db.execute("INSERT OR IGNORE INTO image_hashes VALUES(?,?)", (sha, item))
            self.db.execute("DELETE FROM image_hash_users WHERE item=?", (item,))
            self.db.execute("INSERT OR IGNORE INTO image_hash_users VALUES(?,?)", (sha, item))
            self.db.commit()

    def hash_users(self):
        """sha256 -> [product keys using that image]"""
        with self.lock:
            rows = self.db.execute("SELECT sha256, item FROM image_hash_users").fetchall()
        out = {}
        for sha, item in rows:
            out.setdefault(sha, []).append(item)
        return out

    # --- local-LLM verdicts on search-result URLs
    def get_url_check(self, item, url):
        with self.lock:
            r = self.db.execute("SELECT verdict FROM url_checks WHERE item=? AND url=?",
                                (item, url)).fetchone()
        return _load(r[0]) if r else None

    def put_url_check(self, item, url, verdict):
        with self.lock:
            self.db.execute("INSERT OR REPLACE INTO url_checks VALUES(?,?,?,?)",
                            (item, url, json.dumps(verdict), time.time()))
            self.db.commit()

    # --- vision-model answers per (image, product identity): size variants share the photo
    def get_vision(self, sha, ident):
        with self.lock:
            r = self.db.execute("SELECT answer FROM vision_checks WHERE sha256=? AND ident=?",
                                (sha, ident)).fetchone()
        return _load(r[0]) if r else None

    def put_vision(self, sha, ident, answer):
        with self.lock:
            self.db.execute("INSERT OR REPLACE INTO vision_checks VALUES(?,?,?,?)",
                            (sha, ident, json.dumps(answer), time.time()))
            self.db.commit()

    # --- few-shot memory: our own decisions, shown to the text LLM as examples
    def add_example(self, item, category, desc, context, verdict, source):
        """verdict: 'yes' (correct image) / 'no' (wrong image). A user's label replaces a rule's."""
        with self.lock:
            old = self.db.execute("SELECT source FROM examples WHERE item=? AND context=?",
                                  (item, context)).fetchone()
            if old and old[0] == "user" and source != "user":
                return
            self.db.execute("INSERT OR REPLACE INTO examples VALUES(?,?,?,?,?,?,?)",
                            (item, category, desc, context, verdict, source, time.time()))
            self.db.commit()

    def get_examples(self, category, limit=400):
        with self.lock:
            rows = self.db.execute(
                "SELECT item, desc, context, verdict, source FROM examples WHERE category=? "
                "ORDER BY (source='user') DESC, ts DESC LIMIT ?", (category, limit)).fetchall()
        return [dict(zip(("item", "desc", "context", "verdict", "source"), r)) for r in rows]

    def count_examples(self):
        with self.lock:
            rows = self.db.execute("SELECT category, verdict, COUNT(*) FROM examples "
                                   "GROUP BY category, verdict").fetchall()
        return rows

    # --- images a user marked wrong for a product: never chosen again for it
    def reject_image(self, item, base, reason="user"):
        with self.lock:
            self.db.execute("INSERT OR REPLACE INTO rejected_images VALUES(?,?,?,?)",
                            (item, base, reason, time.time()))
            self.db.commit()

    def rejected_bases(self, item):
        with self.lock:
            rows = self.db.execute("SELECT base FROM rejected_images WHERE item=?", (item,)).fetchall()
        return {r[0] for r in rows}

    # --- text-LLM verdicts (keyed by product identity + image context)
    def get_llm(self, key):
        with self.lock:
            r = self.db.execute("SELECT answer FROM llm_checks WHERE key=?", (key,)).fetchone()
        return _load(r[0]) if r else None

    def put_llm(self, key, answer):
        with self.lock:
            self.db.execute("INSERT OR REPLACE INTO llm_checks VALUES(?,?,?)",
                            (key, json.dumps(answer), time.time()))
            self.db.commit()

    # --- sites that keep refusing us (403/429/CAPTCHA/timeouts), remembered across runs
    def note_host(self, host, kind):
        col = {"refusal": "refusals", "captcha": "captchas", "timeout": "timeouts"}.get(kind)
        with self.lock:
            self.db.execute("INSERT OR IGNORE INTO host_health VALUES(?,0,0,0,?)", (host, time.time()))
            if col:
                self.db.execute(f"UPDATE host_health SET {col}={col}+1, last_ts=? WHERE host=?",
                                (time.time(), host))
            else:                       # success: forgive
                self.db.execute("UPDATE host_health SET refusals=0, captchas=0, timeouts=0, last_ts=? "
                                "WHERE host=?", (time.time(), host))
            self.db.commit()

    def host_state(self, host):
        with self.lock:
            r = self.db.execute("SELECT refusals, captchas, timeouts, last_ts FROM host_health "
                                "WHERE host=?", (host,)).fetchone()
        return dict(zip(("refusals", "captchas", "timeouts", "last_ts"), r)) if r else None

    def host_skipped(self, host) -> bool:
        """A site that refused / showed a CAPTCHA / timed out HOST_SKIP_STRIKES times in a row
        (no success in between) within HOST_SKIP_DAYS is not asked again - never pushed through.
        It is tried again after HOST_SKIP_DAYS."""
        st = self.host_state(host)
        if not st:
            return False
        strikes = st["refusals"] + st["captchas"] + st["timeouts"]
        recent = time.time() - (st["last_ts"] or 0) < config.HOST_SKIP_DAYS * 86400
        return strikes >= config.HOST_SKIP_STRIKES and recent

    # --- product page HTML cache: gzip-compressed (<sha1>.html.gz, ~5-8x smaller); plain <sha1>.html
    # files from older runs are still read
    @staticmethod
    def page_names(url):
        """File names (sha1, no extension) a page may be saved under: the NORMALISED URL first
        (tracking tags like ?utm_source= / srsltid= removed, so one page = one file and one fetch),
        then the raw URL used by older runs (still read, never written)."""
        from image_search.rank_links import normalize_url
        names = [hashlib.sha1(normalize_url(url).encode()).hexdigest(), hashlib.sha1(url.encode()).hexdigest()]
        return list(dict.fromkeys(names))

    @classmethod
    def _page_path(cls, url):
        return config.PAGE_CACHE_DIR / (cls.page_names(url)[0] + ".html")

    def get_page(self, url):
        import gzip
        for name in self.page_names(url):
            p = config.PAGE_CACHE_DIR / (name + ".html")
            gz = p.with_name(p.name + ".gz")
            if gz.exists():
                try:
                    return gzip.decompress(gz.read_bytes()).decode("utf-8", errors="ignore")
                except (OSError, EOFError):
                    continue             # damaged file: treated as missing (fetched again)
            if p.exists():
                return p.read_text(encoding="utf-8", errors="ignore")
        return None

    def put_page(self, url, html):
        """Atomic: written to a temporary file, then renamed - a killed run never leaves a
        half-written page that later reads as the product page."""
        import gzip
        config.PAGE_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        p = self._page_path(url)
        if config.PAGE_CACHE_GZIP:
            final, data = p.with_name(p.name + ".gz"), gzip.compress(html.encode("utf-8", errors="ignore"), 6)
        else:
            final, data = p, html.encode("utf-8", errors="ignore")
        tmp = final.with_name(final.name + ".tmp")
        tmp.write_bytes(data)
        tmp.replace(final)
        if final != p:
            p.unlink(missing_ok=True)
        self._add_to_page_index(final.name, url)

    @staticmethod
    def _add_to_page_index(file_name, url):
        """cache/product_pages/index.csv: which saved file is which page (file, url, saved at), so a
        person can find a page without the database."""
        import csv
        index = config.PAGE_CACHE_DIR / "index.csv"
        try:
            new = not index.exists()
            with open(index, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                if new:
                    writer.writerow(["FILE", "URL", "SAVED"])
                writer.writerow([file_name, url, time.strftime("%Y-%m-%d %H:%M:%S")])
        except OSError:
            pass                           # the index is a help for people, never needed by the run
