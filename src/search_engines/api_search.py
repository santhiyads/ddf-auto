"""Web search through an API - no browser, so no robot checks: Groq's built-in `browser_search` tool
(model API_SEARCH_MODEL, the Groq keys of .env). Used by the template step (template_filling/
gap_search.py) to find this product's pages when the browser search found too few, or compulsory
cells are still empty.

Only the search tool's OWN result list is used (url + title) - never the model's text: the model
is told to run one search and open nothing (about 1,500 tokens per search). The pages are then
fetched and checked by our code like every other page (identity gate, quoted lines); nothing a
model writes becomes a template value here.

    web_search(query, cache=None) -> [{"title", "url", "snippet", "engine": "api", "rank"}]"""
import logging
import re
import time

import requests

import config

log = logging.getLogger(__name__)

ENGINE = "api"
calls = 0                      # searches sent this run (cached ones not counted)


def web_search(query, cache=None) -> list:
    """Results of one web search ([] when every key is used up or the API fails)."""
    return web_search_many([query], cache)


def web_search_many(queries, cache=None) -> list:
    """All searches of a product in ONE API request (the model runs one browser_search per query and
    opens nothing); results merged in query order, duplicates dropped. [] when the API fails."""
    global calls
    queries = [q for q in queries if q]
    query = " || ".join(queries)                 # cache key of the group
    if cache is not None:
        hit = cache.get_search(ENGINE, query)
        if hit is not None:
            log.info("  [api] search '%s': %d result(s) from cache", query, len(hit))
            return hit
    from template_filling import model_providers as mp
    if calls >= config.API_SEARCH_MAX_PER_RUN:
        log.info("  [api] search budget of this run used (%d) - skipped: %s", calls, query)
        return []
    if len(queries) == 1:
        prompt = f"Run exactly ONE browser_search for: {queries[0]}\nDo not open any page. Then reply only: done"
    else:
        prompt = (f"Run exactly {len(queries)} browser_search calls, one for each line below, in this order:\n"
                  + "\n".join(queries) + "\nDo not open any page. Then reply only: done")
    body = {"model": config.API_SEARCH_MODEL, "messages": [{"role": "user", "content": prompt}],
            "tools": [{"type": "browser_search"}], "temperature": 0,
            "max_completion_tokens": 400 + 300 * len(queries), "reasoning_effort": "low"}
    calls += 1                                   # one per product request (key retries not counted)
    for _ in range(len(mp.groq_keys()) + 2):
        key = next((k for k in mp.groq_keys() if k not in mp.dead_groq_keys), "")
        if not key:
            log.warning("  [api] no Groq key left today - web search skipped")
            return []
        try:
            r = requests.post(mp.GROQ_URL, json=body, headers={"Authorization": f"Bearer {key}"},
                              timeout=config.API_SEARCH_TIMEOUT)
        except requests.RequestException as e:
            log.info("  [api] search failed (%s)", type(e).__name__)
            return []
        if r.status_code == 429:
            if re.search(r"per day|TPD|RPD|daily", r.text, re.I):
                mp.dead_groq_keys[key] = "daily limit"
                log.info("  [api] Groq key at its daily limit - next key")
                continue
            time.sleep(min(float(r.headers.get("retry-after", 10) or 10), 30))
            continue
        if r.status_code in (401, 403):
            mp.dead_groq_keys[key] = "invalid"
            continue
        if r.status_code != 200:
            log.info("  [api] search answered HTTP %s: %s", r.status_code, r.text[:120])
            return []
        try:
            msg = r.json()["choices"][0]["message"]
        except (ValueError, KeyError, IndexError, TypeError):
            log.info("  [api] search: unexpected answer (%s) - no results", r.text[:120])
            return []
        out, seen = [], set()
        for tool in msg.get("executed_tools") or []:
            for x in (((tool or {}).get("search_results") or {}).get("results") or []):
                url = (x.get("url") or "").strip()
                if not url.startswith("http") or url in seen:
                    continue
                seen.add(url)
                out.append({"title": (x.get("title") or "")[:200], "url": url,
                            "snippet": (x.get("content") or "")[:400], "engine": ENGINE, "rank": len(out) + 1})
        log.info("  [api] search '%s': %d result(s)", query, len(out))
        if cache is not None and out:
            cache.put_search(ENGINE, query, out)
        return out
    return []
