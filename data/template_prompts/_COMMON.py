"""Shared glossary for the per-template prompt files in this folder (data/template_prompts/).

Plain data, read with ast.literal_eval - never run. NO CODES HERE: every code list lives only in its own
template's file (gender, units, skin type ... differ between templates).

GLOSSARY: default instruction per column name (folded: lower case, no punctuation). The generator
(tools/make_template_prompts.py) copies it into each template's file, where it can be changed for that
template only. Keys of an entry:
  meaning  what the column is (for people)
  where    where a true value comes from
  format   how to write it
  ask      the short instruction sent to the model (empty = the column name says it all; keep <= 160 chars)
  fill     auto (Python fills it) | rules (filled by rules when stated, never asked) | model (rules, then the
           one model call) | never (left empty)

TITLE: how the clean 'description' (product title) is written, unless a template's file says otherwise."""

GLOSSARY = {
    "product id": {"meaning": "DDF's own product id - only when updating an existing DDF product",
                   "where": "-", "format": "-", "ask": "", "fill": "never"},
    "category": {"meaning": "DDF category id of this template (fixed number)", "where": "the template",
                 "format": "the fixed number", "ask": "", "fill": "auto"},
    "gtin": {"meaning": "the product's barcode", "where": "input BARCODE", "format": "digits only",
             "ask": "", "fill": "auto"},
    "status": {"meaning": "Draft or Live", "where": "config TEMPLATE_STATUS", "format": "code (d / l)",
               "ask": "", "fill": "auto"},
    "brand name": {"meaning": "the brand as the brand writes it (Dolce&Gabbana, L'Oreal, SanDisk)",
                   "where": "our description + the brand's own spelling on a proven page",
                   "format": "brand casing", "ask": "", "fill": "auto"},
    "description": {"meaning": "clean English product title in this template's order (see TITLE)",
                    "where": "our description (shorthand expanded) + verified values",
                    "format": "Title Case; units lower case (42mm, 100ml); codes as written", "ask": "",
                    "fill": "auto"},
    "target markets": {"meaning": "where the product is sold", "where": "config TEMPLATE_TARGET_MARKETS (World)",
                       "format": "code (WOR)", "ask": "", "fill": "auto"},
    "barcode type": {"meaning": "type of the GTIN", "where": "GTIN length: 13 EAN-13, 12 UPC-A, 8 EAN-8, 14 ITF-14",
                     "format": "code", "ask": "", "fill": "auto"},
    "country of origin": {"meaning": "the country the product is made in",
                          "where": "a proven page that says 'Made in ...', 'Country of origin', 'Swiss Made'",
                          "format": "a country of the Country Codes sheet",
                          "ask": "only if a source states where it is made ('Made in ...', 'Swiss Made')",
                          "fill": "model"},
    "front face image": {"meaning": "file name of the front photo - left empty, like the DDF samples",
                         "where": "-", "format": "-", "ask": "", "fill": "never"},
    "product marketing": {"meaning": "the product's own marketing text",
                          "where": "the shop's / brand's product description on a proven page",
                          "format": "2-4 sentences copied from the page, English",
                          "ask": "copy 2-4 sentences of the source's own product description; never write new text",
                          "fill": "model"},
    "model number": {"meaning": "the maker's model / reference number",
                     "where": "the model code in our description; 'Model', 'Ref', 'MPN' on a proven page",
                     "format": "as the maker writes it", "ask": "the maker's model / reference number as written",
                     "fill": "model"},
    "manufacturer sku": {"meaning": "the maker's article number (not a shop's own SKU)",
                         "where": "the model code in our description; 'MPN' / 'Manufacturer part number'",
                         "format": "as written", "ask": "the maker's part number (MPN), never a shop's SKU",
                         "fill": "model"},
    "manufacturer name": {"meaning": "company that makes the product", "where": "page 'Manufacturer' fact",
                          "format": "as written", "ask": "the maker named on the page", "fill": "model"},
    "gender": {"meaning": "who the product is made for",
               "where": "description code (M/MQ men, L/LQ ladies), page title or 'Gender' fact",
               "format": "one label of this template's Gender list",
               "ask": "who it is for, as stated (men / women / unisex / children)", "fill": "model"},
    "color": {"meaning": "the product's main colour", "where": "description colour word, page 'Colour' fact",
              "format": "colour name as written (shade names allowed)", "ask": "the product's colour as stated",
              "fill": "model"},
    "colour": {"meaning": "the product's main colour", "where": "description colour word, page 'Colour' fact",
               "format": "colour name as written", "ask": "the product's colour as stated", "fill": "model"},
    "material": {"meaning": "main material", "where": "page 'Material' fact", "format": "as written",
                 "ask": "the main material as stated", "fill": "model"},
    "features": {"meaning": "notable features", "where": "page feature list", "format": "short list, comma-separated",
                 "ask": "features the page lists, comma-separated", "fill": "model"},
    "ingredients": {"meaning": "full ingredient list", "where": "page 'Ingredients' text",
                    "format": "copied exactly", "ask": "copy the ingredient list exactly", "fill": "model"},
    "size value": {"meaning": "net size / content", "where": "our description (100ML, 220G) or page",
                   "format": "number only; unit goes in 'Size unit'", "ask": "net size number (unit separately)",
                   "fill": "model"},
    "width value": {"meaning": "product width", "where": "page dimensions", "format": "number; unit in 'Width unit'",
                    "ask": "", "fill": "model"},
    "height value": {"meaning": "product height", "where": "page dimensions", "format": "number; unit in 'Height unit'",
                     "ask": "", "fill": "model"},
    "length value": {"meaning": "product length", "where": "page dimensions", "format": "number; unit in 'Length unit'",
                     "ask": "", "fill": "model"},
    "lenght value": {"meaning": "product length (template spells it 'Lenght')", "where": "page dimensions",
                     "format": "number; unit in 'Lenght unit'", "ask": "", "fill": "model"},
    "depth value": {"meaning": "product depth", "where": "page dimensions", "format": "number; unit in 'Depth unit'",
                    "ask": "", "fill": "model"},
    "weight value": {"meaning": "product weight", "where": "page 'Weight' fact", "format": "number; unit in 'Weight unit'",
                     "ask": "product weight number as stated (not shipping weight)", "fill": "model"},
    "skin type": {"meaning": "skin types it is made for", "where": "page 'Skin type' text",
                  "format": "labels of this template's list", "ask": "skin types the page names", "fill": "model"},
    "spf": {"meaning": "sun protection factor", "where": "description (SPF 15) or page", "format": "label of the list",
            "ask": "SPF only if stated", "fill": "model"},
    "waterproof": {"meaning": "waterproof or not", "where": "page wording 'waterproof'",
                   "format": "Yes/No label", "ask": "Yes only if the page says waterproof; No only if it says not",
                   "fill": "model"},
    "how to apply": {"meaning": "directions for use", "where": "page 'How to use / apply'", "format": "copied",
                     "ask": "copy the page's directions", "fill": "model"},
    "flavour": {"meaning": "taste / flavour", "where": "description or page", "format": "as written",
                "ask": "the flavour as stated", "fill": "model"},
    "target audience": {"meaning": "who it is aimed at", "where": "page", "format": "label of the list",
                        "ask": "the audience the page names", "fill": "model"},
}

# Units: every '... unit' column is written together with its '... value' column (fill = rules).
UNIT_TEXT = {"meaning": "unit of the value next to it", "where": "the unit stated with the value",
             "format": "one label of this column's list", "ask": "", "fill": "rules"}

# Patterns by column-name ending, used when GLOSSARY has no entry (folded names)
PATTERNS = [
    (" color", {"meaning": "colour of the {part}", "where": "page '{Name}' fact or title words", "format": "colour as written",
                "ask": "colour of the {part} as stated (not of another part)", "fill": "model"}),
    (" colour", {"meaning": "colour of the {part}", "where": "page '{Name}' fact or title words", "format": "colour as written",
                 "ask": "colour of the {part} as stated (not of another part)", "fill": "model"}),
    (" material", {"meaning": "material of the {part}", "where": "page '{Name}' fact", "format": "as written",
                   "ask": "material of the {part} as stated", "fill": "model"}),
    (" value", {"meaning": "{part} (number)", "where": "page fact with a unit", "format": "number only; unit in the unit column",
                "ask": "", "fill": "model"}),
    (" type", {"meaning": "type of {part}", "where": "page fact", "format": "label of the list or as written",
               "ask": "", "fill": "model"}),
]
YES_NO_TEXT = {"meaning": "yes/no feature", "where": "page wording", "format": "Yes or No label",
               "ask": "Yes only if stated; No only if the page says not; otherwise empty", "fill": "model"}
DEFAULT_TEXT = {"meaning": "{Name}", "where": "a proven page of this exact product", "format": "as written",
                "ask": "", "fill": "model", "todo": True}

TITLE = {
    "generic_order": ["brand", "line", "type", "specs", "ref", "colour"],
    "upper": ["GB", "TB", "MB", "USB", "HD", "UHD", "4K", "5G", "4G", "LTE", "ANC", "LED", "OLED", "AMOLED",
              "TWS", "SPF", "EDP", "EDT", "EDC", "UV", "II", "III", "IV", "XL", "XXL", "GPS", "NFC"],
    "lower_units": ["mm", "cm", "ml", "cl", "l", "g", "kg", "oz", "mah", "w", "v", "in"],
    "small_words": ["and", "of", "with", "for", "the", "de", "du", "di", "in", "on", "by"],
}
