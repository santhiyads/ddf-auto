# Foundation & concealer search queries: good or bad? (review 2026-12-15)

No code was changed.

**Evidence:** today's search plan for the 182 "Foundations & Concealers" products of the client input (`input\ddf_input.xlsx`, which includes the 15 of `foundation_test_15.xlsx`), computed offline with no search.

The foundation test of 2026-12-14 ran in the second folder, which kept no logs. Older runs had only 3 foundations. The 92-template run going now has 10 foundations: rows 105–109 (client samples, answer key) and 323–327 (client input). Their pages answer the open question in problem 1 below.

## How the searches work today
Example (MAC Studio Radiance concealer NC25):
1. `773602657179` (barcode)
2. `SYP912 site:fr.maccosmetics.ca`
3. `MAC Cosmetics STUDIO RADIANCE SERUM-POWERED CONCEALER "SYP912"`
4. `MAC Cosmetics STUDIO RADIANCE SERUM-POWERED CONCEALER NC25 SYP912`
5. `… CONCEALER SYP912 NC25 makeup swatch`
6. `MAC Cosmetics SYP912`
7. `MAC Cosmetics Studio Radiance Serum Powered Concealer NC25` (the clean shade name)

Plans have 3–7 searches: 91 of 182 have 7, and 54 have 6.

## What is GOOD
| Rule | Evidence |
|---|---|
| Barcode first | The strongest search for watches and perfume, and it stays first here. |
| **Shade name search** (`shade_search_name`, 2026-12-14): brand + range + type + shade, written as shops write it (`Make Up For Ever Hd Skin Concealer 1N14`) | It is the right search for a shade product. |
| DDF article number never searched | `KYLIE … 99350186853` → left out. |

## What is BAD
| # | Problem | Evidence | Effect |
|---|---|---|---|
| 1 | **Plans built on a code that may be a stock number** (`FM269`, `EW7105`, `P3DV1055`, `SYP912`, `I000048011`) | 161 of 182 have a code, and 3–4 of the searches use it. Whether shops print these codes is **not proven yet**: for perfume only 2 of 22 were on a page. To check on the 10 foundations of the running test. | Possibly wasted searches, as for perfume. |
| 2 | **The best search, the clean shade name, comes LAST** | It is search 6 or 7; Ecosia stops after 6, so in 7-search plans (91 of 182) it never runs. | The right search is skipped. |
| 3 | **The shade is left out or cut** | `MAC … SERUM-POWERED FOUNDATION "SYP850"` has no shade; `STUDIO FIX 36HR SMOOTH "S31S05"` cuts the line before `ANGLES CONCEALER`. | Pages of other shades or other products rank high, and the identity gate then rejects them. |
| 4 | **Brand site in French**: MAC = `fr.maccosmetics.ca` | From the brand-sites file. | Not an English page (`ENGLISH_PAGES_ONLY`), so the brand page is not used. |
| 5 | **Quoted code + many words** | 161 of 182 plans; 124 have a search longer than 9 words. | Often 0 results (watches 33–41%, perfume up to 100%). |
| 6 | **"makeup swatch" added** to searches | Searches 4–5. | Brings pictures and blogs, not product pages with facts. |
| 7 | **Size leftovers and a brand cut short** | `KYLIE COSMETICS NATURAL BLUR POWDER 10` (from `10 G`); brand `KYLIE` (the brand is Kylie Cosmetics). | Weaker searches. |
| 8 | **Google tries the barcode** | Same as watches and perfume (Google found almost nothing with it). | Google's few searches are wasted. |

## Recommendation (each step after the user's OK)
A short plan, at most 4 searches, built on the **shade name**:
1. barcode (Ecosia only; Google starts at search 2);
2. the shade name on the brand's **English** site: `Studio Radiance Serum Powered Concealer NC25 site:maccosmetics.com`;
3. the shade name search: brand + range + type + shade (`MAC Studio Radiance Serum Powered Concealer NC25`);
4. brand + code (`MAC SYP912`), kept last until the code check shows whether shops print it.

Also: no quotes, no "makeup swatch", no size leftovers, and the MAC brand site set to the English `maccosmetics.com`.

**Check:**
- first, on the 10 foundations of the running test: are the codes on their pages?
- after the change, rerun `foundation_test_15.xlsx` and compare pages per product, the right shade, and robot checks.

## Questions for the manual team
1. Are codes like **FM269** (Benefit), **EW7105** (Bobbi Brown), **SYP912** (MAC) and **I000048011** (Make Up For Ever) printed on shop pages, or are they stock numbers?
2. ~~In `MUFE HD SKIN CONCEALER-23 5ML 1.1(N)`, which is the shade: 23 or 1.1(N)?~~ **Answered (user 2026-12-15): the shade is 1.1(N).** The shade check now reads `1.1(N)` (a page's "1.1 (N)" / "1.1N" = ours, "1.2 (N)" = another shade) and `1N14` (v0.78).
3. What do **FC** (`MUFE HD SKIN FC CONCEALER`) and **PREFILL** (`MAC STUDIO FIX POWDER PLUS FOUNDATION - PREFILL`) mean?
