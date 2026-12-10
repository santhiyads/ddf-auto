"""The image search of a product (python src\main.py), in the order it runs:

    run               command line, run lock, which products, retry passes, report + templates at the end
    product_search    App.process_product: queries (search_queries) -> engines (search_engines) ->
                      ranked links; brand sitemaps (brand_sites); stops at the first VERIFIED page
    rank_links        score and order the result links (junk sites, trusted shops, relevance)
    url_validator     the text model's check that a link is this product's page
    page_scan         App.scan_pages: open the pages, prove the product, pick and save the photo
    page_images       fetch a page (plain HTTP) and read its evidence and image candidates
    page_reader       the text model reads a page that proves nothing by itself
    verify_image      the decision on one image, cheapest first: rules -> image text -> text judge -> vision
    ollama            the local Ollama model (vision + text)
    download_image    download, compare and save the photos (output/images/<ITEM or BARCODE>/<NAME>_1 ...)
    results           finished statuses, which products a run skips, the timing log"""
