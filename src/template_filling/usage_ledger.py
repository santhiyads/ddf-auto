"""Tokens and cost of every fresh model call, and the hard limit of the PAID Google key (user 2026-12-11).

    record()          after each fresh call: one row in output/logs/token_usage.csv, the cost split over
                      the products of the call, the paid spend added to cache/api_spend.json
    check_budget()    BEFORE each paid call: refuses (BudgetReached) when spent + this call's worst case
                      would pass PAID_SPEND_LIMIT_INR - no request is sent
    for_products()    which products the calls inside it belong to (a group call: several, by weight)
    write_run_totals()  end of run: token_cost_per_product.csv rows + the run's totals in the log

Gemini bills TOKENS (input, cached input at a lower price, output + thinking at the output price) plus
each Google Search request; a request itself costs nothing. Google has no 'balance left' API for a key,
so the spend file IS the balance: tools/api_spend.py shows it and resets it. Free keys and Groq are
logged with their tokens at 0. Key values are never written."""
import contextlib
import csv
import json
import logging
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import config
from template_filling.answer_models import UsageRow

log = logging.getLogger(__name__)


class BudgetReached(RuntimeError):
    """The paid key's hard limit (PAID_SPEND_LIMIT_INR) would be passed: no paid call is made."""


COLUMNS = ["TIME", "RUN", "PRODUCTS", "PROVIDER", "MODEL", "KEY", "PAID", "TOKENS IN", "TOKENS CACHED",
           "TOKENS OUT", "TOKENS THINKING", "SEARCHES", "SECONDS", "FINISH", "COST USD", "COST INR",
           "PAID SPENT INR", "PAID LEFT INR", "COST IF PAID INR"]
PRODUCT_COLUMNS = ["RUN", "PRODUCT", "CALLS", "TOKENS IN", "TOKENS CACHED", "TOKENS OUT", "TOKENS THINKING",
                   "SEARCHES", "COST INR", "COST IF PAID INR"]

_products = {"list": []}                        # [(product key, weight)] of the calls being made now
_run = {"id": "", "calls": 0, "inr": 0.0, "if_paid": 0.0, "by_product": defaultdict(lambda: defaultdict(float)),
        "warned": False}
last_cost = {}                                  # the last record(): {'inr', 'cached', 'thinking'} (prompt log)


# ---------------------------------------------------------------- files
def spend_file() -> Path:
    return Path(config.API_SPEND_FILE or Path(config.CACHE_DIR) / "api_spend.json")


def usage_file() -> Path:
    return Path(config.LOG_DIR) / "token_usage.csv"


def product_file() -> Path:
    return Path(config.LOG_DIR) / "token_cost_per_product.csv"


def spend() -> dict:
    """{'spent_inr', 'limit_inr', 'since', 'calls', 'history'}: the paid spend since the last reset."""
    try:
        data = json.loads(spend_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    data.setdefault("spent_inr", 0.0)
    # the limit: one set with tools/api_spend.py (--set-limit, --reset --limit), else PAID_SPEND_LIMIT_INR
    data["limit_inr"] = float(data.get("limit_set_inr") or config.PAID_SPEND_LIMIT_INR)
    data.setdefault("since", datetime.now().strftime("%Y-%m-%d %H:%M"))
    data.setdefault("calls", 0)
    data.setdefault("history", [])
    return data


def save_spend(data):
    path = spend_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1), encoding="utf-8")
    tmp.replace(path)                            # never half written


def reset_spend(limit_inr=None, note="") -> dict:
    """Start counting again (the user raised or renewed the limit). The old total goes to 'history'."""
    old = spend()
    data = {"spent_inr": 0.0, "limit_set_inr": float(limit_inr) if limit_inr is not None else old.get("limit_set_inr"),
            "since": datetime.now().strftime("%Y-%m-%d %H:%M"), "calls": 0,
            "history": old["history"] + [{"until": datetime.now().strftime("%Y-%m-%d %H:%M"),
                                          "since": old["since"], "spent_inr": round(old["spent_inr"], 4),
                                          "calls": old["calls"], "limit_inr": old["limit_inr"], "note": note}]}
    save_spend(data)
    return data


@contextlib.contextmanager
def file_lock(path, tries=200):
    """Only one process at a time inside (Windows: msvcrt byte lock on <path>.lock): the web server and the
    main.py it starts both add to the spend file, and a read-add-write of one would erase the other's cost."""
    try:
        import msvcrt
    except ImportError:                          # not Windows: no lock (the project runs on Windows)
        yield
        return
    import time
    lock = Path(str(path) + ".lock")
    lock.parent.mkdir(parents=True, exist_ok=True)
    with open(lock, "a+") as f:
        locked = False
        for _ in range(tries):
            try:
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                locked = True
                break
            except OSError:
                time.sleep(0.05)
        try:
            yield
        finally:
            if locked:
                try:
                    f.seek(0)
                    msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
                except OSError:
                    pass


# ---------------------------------------------------------------- prices
def price(model) -> dict:
    """{'in', 'cached', 'out'} USD per 1M tokens of a model (config.MODEL_PRICES_USD_PER_M); {} = unknown."""
    name = str(model or "").split("/")[-1]
    return dict(config.MODEL_PRICES_USD_PER_M.get(name) or {})


def cost_usd(model, tokens_in=0, cached=0, out=0, thinking=0, searches=0) -> float:
    """Input minus cached at the input price, cached at the cached price, output + thinking at the output
    price, plus each Google Search request."""
    p = price(model)
    fresh = max(0, int(tokens_in or 0) - int(cached or 0))
    usd = (fresh * p.get("in", 0) + int(cached or 0) * p.get("cached", p.get("in", 0))
           + (int(out or 0) + int(thinking or 0)) * p.get("out", 0)) / 1_000_000
    return usd + int(searches or 0) * config.SEARCH_PRICE_USD_PER_1000 / 1000


def cost_if_paid_inr(model, tokens_in=0, cached=0, out=0, thinking=0, searches=0) -> float:
    """What a call would have cost on the paid Google key (user 2026-12-14: tests run on free keys, the
    real tokens give the paid price). A model without a price (Groq) is priced as config.ESTIMATE_PAID_MODEL."""
    priced = model if price(model) else config.ESTIMATE_PAID_MODEL
    return inr(cost_usd(priced, tokens_in, cached, out, thinking, searches))


def inr(usd) -> float:
    return float(usd) * float(config.USD_TO_INR)


def check_budget(model, prompt_chars, max_answer_tokens, searches=0):
    """Before a PAID call: its worst case (prompt characters / 4 tokens in, the full answer limit out,
    the searches) must fit in what is left. Raises BudgetReached otherwise, or when the model has no price
    (a call that cannot be counted is not made)."""
    if not price(model):
        raise BudgetReached(f"no price for '{model}' in config.MODEL_PRICES_USD_PER_M - the paid key is not "
                            "used for it (add its price from Google's pricing page)")
    worst = inr(cost_usd(model, prompt_chars // 4 + 1, 0, max_answer_tokens, 0, searches))
    data = spend()
    if data["spent_inr"] + worst > data["limit_inr"]:
        raise BudgetReached(f"Paid Gemini stopped: Rs {data['spent_inr']:.2f} of Rs {data['limit_inr']:.0f} spent "
                            f"(next call up to Rs {worst:.2f}) - run tools\\api_spend.py --reset after raising "
                            "the limit")
    return worst


# ---------------------------------------------------------------- which products a call is for
@contextlib.contextmanager
def for_products(products, weights=None):
    """The calls inside belong to these products (dicts with _KEY, or keys). A group call splits its tokens
    and cost by `weights` (e.g. each product's share of the prompt), else evenly. Nested: the inner wins."""
    keys = [str(p.get("_KEY") if isinstance(p, dict) else p) for p in products]
    weights = list(weights or [1] * len(keys))
    saved = _products["list"]
    _products["list"] = list(zip(keys, weights))
    try:
        yield
    finally:
        _products["list"] = saved


# ---------------------------------------------------------------- the record of one call
def record(provider, model, key_label, paid, tokens_in=0, cached=0, out=0, thinking=0, searches=0,
           seconds=0.0, finish=""):
    """Log one fresh call: a CSV row, the paid spend, the products' shares, the verbose console line."""
    usd = cost_usd(model, tokens_in, cached, out, thinking, searches) if paid else 0.0
    cost = inr(usd)
    if_paid = cost if paid else cost_if_paid_inr(model, tokens_in, cached, out, thinking, searches)
    if paid:
        with file_lock(spend_file()):           # read + add + write as one step (two processes, review 2026-12-13)
            data = spend()
            data["spent_inr"] += cost
            data["calls"] += 1
            save_spend(data)
    else:
        data = spend()
    _run["calls"] += 1
    _run["inr"] += cost
    _run["if_paid"] += if_paid
    products = _products["list"] or [("(no product)", 1)]
    total_weight = sum(w for _, w in products) or 1
    for key, weight in products:
        share = weight / total_weight
        row = _run["by_product"][key]
        row["CALLS"] += share
        for name, value in (("TOKENS IN", tokens_in), ("TOKENS CACHED", cached), ("TOKENS OUT", out),
                            ("TOKENS THINKING", thinking), ("SEARCHES", searches), ("COST INR", cost),
                            ("COST IF PAID INR", if_paid)):
            row[name] += float(value or 0) * share
    last_cost.clear()
    last_cost.update({"inr": round(cost, 4), "cached": cached, "thinking": thinking})
    left = data["limit_inr"] - data["spent_inr"]
    _write_row(UsageRow(time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"), run=run_id(),
                        products=";".join(k for k, _ in products), provider=provider, model=str(model),
                        key=key_label, paid=paid, tokens_in=tokens_in, tokens_cached=cached, tokens_out=out,
                        tokens_thinking=thinking, searches=searches, seconds=seconds or 0, finish=finish or "",
                        cost_usd=usd, cost_inr=cost, paid_spent_inr=data["spent_inr"],
                        paid_left_inr=left, cost_if_paid_inr=if_paid).csv_row())
    if config.GEMINI_VERBOSE and provider.startswith("gemini"):
        log.info("    [google] %s | %s | in %s (cached %s) out %s thinking %s%s | Rs %.4f this call | run Rs %.2f | "
                 "paid Rs %.2f of %.0f (left %.2f) | %s | %.1f s", model, key_label, tokens_in, cached, out, thinking,
                 f" search {searches}" if searches else "", cost, _run["inr"], data["spent_inr"], data["limit_inr"],
                 left, finish or "-", seconds)
    return cost


def _write_row(row):
    try:
        path = usage_file()
        path.parent.mkdir(parents=True, exist_ok=True)
        _new_header(path, COLUMNS)
        new = not path.exists()
        with open(path, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            if new:
                writer.writerow(COLUMNS)
            writer.writerow(row)
    except OSError as e:                         # the log must never stop a run (e.g. the file open in Excel)
        log.warning("    token log not written: %s", e)


def _new_header(path, columns):
    """A file written before a column was added: kept as <name>_until_<date>.csv, a new file starts."""
    if not path.exists():
        return
    with open(path, encoding="utf-8-sig") as f:
        header = f.readline().strip().split(",")
    if header != list(columns):
        path.rename(path.with_name(f"{path.stem}_until_{datetime.now():%Y%m%d_%H%M%S}{path.suffix}"))


def run_id() -> str:
    if not _run["id"]:
        _run["id"] = datetime.now().strftime("%Y%m%d_%H%M%S")
    return _run["id"]


def reset_run():
    """A new run in the same process (the web app)."""
    _run.update(id="", calls=0, inr=0.0, if_paid=0.0, warned=False)
    _run["by_product"].clear()
    _products["list"] = []
    last_cost.clear()


def warn_once(message):
    """The 'paid Gemini stopped' warning, once per run (every later call would say it again)."""
    if not _run["warned"]:
        _run["warned"] = True
        log.warning("    %s", message)


def write_run_totals():
    """End of run: one row per product in token_cost_per_product.csv, and the totals in the log."""
    if not _run["calls"]:
        return
    rows = {k: v for k, v in _run["by_product"].items()}
    try:
        path = product_file()
        path.parent.mkdir(parents=True, exist_ok=True)
        _new_header(path, PRODUCT_COLUMNS)
        new = not path.exists()
        with open(path, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            if new:
                writer.writerow(PRODUCT_COLUMNS)
            for key, v in rows.items():
                writer.writerow([run_id(), key, round(v["CALLS"], 2)] +
                                [round(v[c]) for c in PRODUCT_COLUMNS[3:8]] + [round(v["COST INR"], 4),
                                                                               round(v["COST IF PAID INR"], 4)])
    except OSError as e:
        log.warning("token cost per product not written: %s", e)
    real = [k for k in rows if k != "(no product)"] or list(rows)
    data = spend()
    log.info("Tokens + cost this run: %d call(s), Rs %.2f (Rs %.3f per product, %d product(s)) | paid key: "
             "Rs %.2f of Rs %.0f spent since %s, Rs %.2f left | %s", _run["calls"], _run["inr"],
             _run["inr"] / max(len(real), 1), len(real), data["spent_inr"], data["limit_inr"], data["since"],
             data["limit_inr"] - data["spent_inr"], product_file())
    log.info("IF PAID (the same tokens on the paid Google key, %s for Groq calls): Rs %.2f this run, Rs %.3f per "
             "product -> Rs %.0f per 1,000 products", config.ESTIMATE_PAID_MODEL, _run["if_paid"],
             _run["if_paid"] / max(len(real), 1), 1000 * _run["if_paid"] / max(len(real), 1))
