"""Template filling: one product -> its row in a DDF template (data/DDF_Templates/<Template>.xlsx).

THE FLOW (fill_product.fill_product_template), cheapest source first, every value keeps its source:

    product + its saved pages
        |
        |  info_pages.py        best 3 information pages of THIS product (saved after the image search)
        |  page_facts.py        is a page really this product? -> its facts ('Label: value', JSON-LD, tables)
        v
    fill_by_rules.py            1. known values (GTIN, status, brand, barcode type ...)
        |                       2. our own description ('MQ' = men's quartz, '41MM', 'EDP 100ML')
        |                       3. facts of the pages that are this product
        v
    fill_by_model.py            4. a model (local Ollama -> Groq -> Gemini) for the columns still empty;
        |                          answer_checks.py keeps an answer only when its quoted line states it
        v
    product_title.py            the clean product title for the 'description' column
        v
    write_files.py              output/templates/<Template>.xlsx + output/template_review.xlsx

Where things live:
    template_file.py      reads a template: columns, compulsory ones, code sheets, encode_value()
    prompt_files.py       data/template_prompts/<Template>.py: per-column instruction + fill mode
    value_matching.py     turns a piece of text into a column value (code label, number + unit, text)
    text_checks.py        is a text product prose? (not a promotion, shop text, critic note ...)
    model_providers.py    the calls to Ollama / Groq / Gemini and their API keys
    prompt_log.py         every prompt + answer saved to output/logs/prompts/<run>/
    ../temporary_rules.py ALL hard-coded product rules (watch, wine, gender, origin, word lists) -
                          temporary, kept together so they can be improved in one place
"""
