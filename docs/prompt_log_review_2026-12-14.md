# Prompt log review: requests, inputs, outputs, source quality (2026-12-14)

Logs: `output/logs/prompts/20261214_020827` (run 1) and `20261214_110008` (run 2): Perfume & Cologne, Groq `gpt-oss-120b`.

## Numbers: what each request type costs and gives

| Request | Calls | Tokens | Fields asked | Values used | Tokens per used value |
|---|---|---|---|---|---|
| Page reading, run 1 | 9 | 17,783 | 67 | 7 (10%) | ~2,500 |
| Page reading, run 2 | 6 | 13,857 | 50 | 17 (34%) | ~800 |
| Marketing, both runs | 10 | 7,985 | 10 | 8 | ~1,000 |
| **Online (Groq browser search), run 1** | 8 | **148,761** | 2–3 per product | **4** | **~37,000** |
| Online, run 2 | 1 | 9,981 | | 3 (7 reused from run 1) | |

- Saved answers are reused: run 2 asked nothing again for 6 products, at 0 tokens. That works.
- **Online is about 15–40× more expensive per value than reading our own pages.**

## Findings (most important first)

### 1. Correct values from foreign pages are rejected by the label check
The model answered correctly, with the right line, but `answer_checks` only knows English labels:

| Product | Model answer | Source line | Verdict |
|---|---|---|---|
| Spark Up (twice) | Size 236 ml | `Contenido neto: 236 ml` (barcode page, ulta.com.mx) | NOT USED: "line is about 'Contenido neto'" |
| Get Comfy | Size 236 ml | `Contenido neto: 236 ml` | NOT USED, so **Size stayed EMPTY** |
| Spark Up / Get Comfy | Range "Vibes Spark Up" | `ULTA Sub Marca: Vibes Spark Up` | NOT USED |

The free rules (`fill_from_pages`) miss the same lines, because they use the same English label list. We keep foreign pages that show our barcode (v0.61), but we can't read their labels.
- **Fix:** a small table of foreign labels mapped to our labels, e.g.:
  - Contenido neto / Contenu / Inhalt / Contenuto / Volumen → net content;
  - Sub Marca / Línea / Linea → range;
  - Género / Genere / Geschlecht → gender;
  - Familia olfativa / Famille olfactive / Duftfamilie → fragrance family.

  It would sit in `temporary_rules` and be used by both the rules and the check.

### 2. Sources are mostly OTHER products' lines
These are lines from shop pages that show "related products" as JSON-LD product cards, plus shop code lines:

| Product | Source lines | Other-product / code lines |
|---|---|---|
| UEFA 12 EDT (tostoprofumeria) | 91 / 144 | **75 / 76**: `brand: Valentino`, `Cod: … Ean: … Versace eros flame edp 50 ml` … |
| All SZN | 74 | 58 |
| Happy Feels | 26 | 12 |

- Waste: about half of all page-reading tokens.
- Risk: a model can quote another perfume's line (e.g. "Valentino … 30 ml").
- UEFA 12 EDT: 9 fields asked, 0 possible: the 11 lines about our product had no notes, family or range.
- **Fix:** in `page_facts`, take a JSON-LD product card only when it is ours (our GTIN / name). Drop code-only lines (`sku`, `gtin`, `mpn`, `Cod`, `Ean`, `Referencia`, `Riferimento`), prices, delivery and promo lines ("bank promos", "Consegna gratuita").

### 3. Online search: costly, and not auditable
- One request (All SZN) used **78,215 tokens**. It opened 4 pages instead of 2 (`ONLINE_MAX_PAGES` is only a request in the prompt): a Dream Glaze shop page, a Coty press release, and a fragrantica news page with ~150 reader comments. It answered nothing.
- **The online log has no CHECKED section:** we can't see which online answers were refused and why. Only the summary line "used 4".
- **Fix:** write a CHECKED section for online answers like the page-reading logs. Ask for families/gender online only when no kept page is from the brand site or shows our barcode. Consider a per-request token cap: stop after the first answer and don't retry larger.

### 4. A naming discovery: "All SZN" is sold as "All Season"
- The online tool found `dischem.co.za/adidas-vibes-all-season-body-mist-236ml`. Our searches and name check use "SZN", so that page can never match.
- **Fix:** expand `SZN` → `SEASON` (perfume shorthand). This and the barcode question from review 2 (shops listing it as Dream Glaze) are why All SZN finds nothing reliable.

### 5. Requests that could not give anything
- Each call asks 7–12 fields. Best With, Ingredients and Alcohol by Volume were never found on any perfume page in either run.
- A call is made even when the sources hold no line that could fill any asked field (UEFA 12 EDT run 2: 2,773 tokens, 0 possible).
- **Fix (cheap):** skip the call when the sources have no line with a label or keyword of any asked field ('notes', 'family', 'ml', 'gender' …). Optionally stop asking Ingredients / ABV / Best With for Perfume (`fill mode never` in the prompt file).

## What works well
- **The checks catch real model mistakes:**
  - "Fruity" from `ULTA Claim: aroma frutal` (a claim, not a family);
  - "Women's" from "Ideal para: mujeres activas" (marketing);
  - Weight "1" with no unit;
  - "Floral" from a scent description;
  - "Light" from "medium-bodied";
  - marketing text naming "mint", which was not in the facts.
- **Notes, range, longevity and family from Shoppers Stop barcode pages:** 4–5 used of 7–9 asked. These are clean pages.
- **The prompt is small:** 1.5–3.6k tokens per product, one call per product.
- **Marketing:** 8 of 10 used, each checked against the facts.

## Suggested order of fixes (not done: waiting for the user)
1. Clean the sources: other products' cards and code / price / promo lines out (finding 2). This saves the most tokens and removes the most risk.
2. Foreign label table (finding 1). This fills Size / Range from barcode pages we already have.
3. Online: CHECKED section in its log; online only when no strong page; SZN → SEASON (findings 3, 4).
4. Skip a page-reading call that cannot fill anything (finding 5).
