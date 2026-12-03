"""What the program keeps between runs and what it reads and writes.

    cache         cache/cache.sqlite: search cache, per-product records (resume), image hashes, URL and
                  model checks, host health, information records; page HTML in cache/product_pages (gzip)
    read_input    the input Excel (read as text): _KEY, _VALID, _DUP per row
    report        output/product_image_results.xlsx (Results + Links sheets) from the cache
    http_health   401 / 403 / 429 per site -> the site rests (never forced)"""
