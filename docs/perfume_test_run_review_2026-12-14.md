# Perfume test run review: 2026-12-14 (Groq only)

**Run:** `main.py --input input\Perfume.xlsx --template "Perfume & Cologne" --limit 15 --online groq`. It ran from 00:31 to 01:34: 63 minutes, about 4 minutes per product.

## Result
**Compulsory cells:** 191 of 225 filled (**84.9 %**). 4 products have every cell filled.

**Photos:** 15 of 15 found:
- 11 VERIFIED;
- 3 LIKELY_MATCH;
- 1 REVIEW (UEFA 11).

| Column | This run | Last run (11 Dec, Gemini) |
|---|---|---|
| Fragrance Type | 15/15 | 15/15 |
| Country of origin | 14/15 | 14/15 |
| Gender | **14/15** | 9/15 |
| Product Marketing | **13/15** | 8/15 |
| Size (unit + value) | 12/15 | 13/15 |
| Fragrance Family | **6/15** | 8/15 |

**Groq:**
- Page reading used 35k tokens in.
- Online search used 163k tokens in; the largest single request was 35k.
- No daily limit was hit. There were only short per-minute waits (5–12 s at 01:20–01:22).

**Ecosia robot check:** twice (00:32 and 01:33). The engine rested and Google took over, as designed.

## Problems found

1. **Glued brand "ADIDASVIBES" (bug):**
   - "ADIDASVIBES HAPPY FEELS BODY MIST" gets brand name **"Adidasvibes"**.
   - Because that brand is unknown, **country of origin is empty**. It is the only empty country in the run.
   - The description parser should split a known brand glued to the next word.

2. **Gender: pages disagree.**
   - Happy Feels: the shop page clicks.co.za says "for Women", but Fragrantica (the line Groq quoted for Family) says "a Floral fragrance **for women and men**". Women's was written.
   - Amber Santal: Women's comes from a small shop (beautyqueensupply, "for women").
   - Shops often list unisex perfumes under Women. A rule is needed for when sources disagree: leave the cell empty, write Unisex, or prefer Fragrantica or the brand site.

3. **Weight values that can't be right (optional column, but used in Marketing):**
   - Shadow Her "Item Weight: **0.7 g**" (desertcart) for a 75 ml bottle.
   - UEFA 11 "**85.9 g**" (amazon.co.jp) for a 100 ml bottle.
   - The UEFA 11 marketing text repeats "weighing 85.9 g".
   - Suggestion: a plausibility check (weight ≥ size in ml × 0.5 g), and no weights in marketing text.

4. **Fragrance Family is the weakest column (6/15).** The pages state a family that has no matching option:

   | Product | Page says | Result |
   |---|---|---|
   | Wonder Force | Citrus | empty |
   | Power Zone | Ambery | empty |
   | Aristocrat | Oriental, Floral | Floral only |
   | Amber Santal | Amber Woody | Woody only |

   The 4 suggested mappings (commented out in `data/prompt/Perfume & Cologne/client_values.txt`) would fill about 2–3 more. They need the user's OK.

5. **Size from a foreign page:** Happy Feels 236 ml comes from the Polish rozetka.pl text that the search tool fetched ("Objętość - 236 ml"). The barcode was proven, and 236 ml (8 fl oz) is the right size for these mists. But `ENGLISH_PAGES_ONLY` covers our own page fetches only, not the search tool's text. Decide whether to allow this.

6. **Body mists without a size (3):** Get Comfy, Chill Zone and All SZN. Our description names no size, and no page shows our barcode with a size, so the cell correctly stays empty under the size-proof rule (v0.59).
   - Chill Zone's own marketing text says "236 ml", so a page did state it, but not with our barcode.
   - All SZN found 0 information pages, so Gender, Family and Marketing are empty too.

7. **Marketing wording (small):**
   - Get Comfy says "a light, **gender-specific** perfume mist", an empty phrase.
   - Chill Zone says "without the heaviness of an EDT", a claim not in the sources.

   Power Zone and All SZN have no marketing (not enough information).

8. **Shadow Her is probably "Shadow II Her".** Pages with our barcode 6293708003600 are named "shadow-ii-her-edp-75ml". The identity check is right (barcode), but the client description leaves out the "II".

## What is fine
- Fragrance Type from the description: 15/15, all correct.
- Every Gender, Family and Size value has a page line or the description behind it. No value was guessed.
- Not one Gemini request (GROQ_ONLY), so no paid cost.
- No product was wrongly marked NOT FOUND: all 15 had photos.

## Decisions for the user
1. Switch on the family mappings: Citrus → Fresh, Amber/Ambery/Oriental → Warm, Chypre → Woody?
2. When pages disagree on gender: empty, Unisex, or prefer Fragrantica or the brand?
3. Allow a size or fact quoted from a foreign page when our barcode is proven?
4. Add the weight plausibility check and keep weight out of marketing?
5. Fix the glued-brand parsing (ADIDASVIBES → Adidas)? Recommended.

## User decisions (2026-12-14) and what was done
1. **Family mapping:** done after online research. Michael Edwards' Fragrance Wheel has four groups: Floral, Amber (formerly Oriental), Woody and Fresh. The Fresh group covers Citrus, Water, Green and Aromatic. The lines now in use:

   | Page word | Option |
   |---|---|
   | Citrus, Aquatic, Marine, Green, Fougère, Aromatic | Fresh |
   | Amber, Ambery, Oriental, Balsamic | Warm |
   | Amber/Oriental + Spicy | Warm & Spicy |
   | Chypre, Mossy | Woody |

   A line naming two families gives both (Oriental, Floral → Warm + Floral). The models are told to copy an unlisted family word, and the program translates it.
2. **Gender:** the brand's own site wins. When pages disagree and there is no brand page, Gender stays EMPTY.
3. **Foreign pages:** a non-English page that shows our barcode is now kept for Perfume.
4. **Weight check:** explained again to the user, not done.
5. **Glued brand:** fixed. ADIDASVIBES → Adidas (the only case in the 3 input files).
