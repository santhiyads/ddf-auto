# Search queries for all 92 templates: final report (2026-12-15)

No code was changed for this report. Watches (v0.76) and Perfume (v0.77) were already fixed earlier today.

## Evidence used
1. **Today's search plan** for 5,480 products (client input `ddf_input.xlsx` + the 92-template test file), computed offline with no search: 91 templates (Keychains has no product).
2. **Saved runs** (cache): every archived run log, about 1,000 products. Which search found the proven page, and how often each search came back empty.
3. **Kept information pages** (cache): for each template, whether our model code appears on the pages we kept.
4. **Web check** (4 searches): whether shops print the cosmetic / perfume codes, and what "AOD" means.

## The main finding: two kinds of products
| | Code printed on shop pages? | Evidence (kept pages) | Right plan |
|---|---|---|---|
| **A. "Code" products** | **Yes** | Watches 341/349 (98%); Bracelets 8/8, Necklaces 4/4, Charms 2/2, Anklets 1/1 (Swarovski, Pandora); Pens 4/4 (Montblanc); Briefcases 3/3 (Ferragamo); Screen protectors 3/3, Mobile phones 2/2, Phone cases, Smartwatch, Watch bands, Hair dryers, Epilators, Clippers (Samsung, Apple, Philips, Panasonic) | Like **watches**: barcode → code on the brand site → brand + code → one clean name search |
| **B. "Name" products** | **No**: the code is a supplier / DDF stock number | Perfume 2/22 (9%); Lipstick 0/2, Mascara 0/2, Blush 0/1, Eyeliner 0/1, Foundations 1/3 (MAC, L'Oréal, Pupa); Candy 0/1 (Twix); Bar soap 0/1. Web check: `SYP912` (MAC), `I000048011` (Make Up For Ever) and `LE990100` (Valentino) are found nowhere. | Like **perfume**: barcode → name on the brand site → brand + name + type + shade/size → brand + code last |

The barcode search stays first everywhere. It is the search that found the most proven pages:
- watches: 352 of 482 found by a search;
- perfume: 44 of 71;
- colour cosmetics: 11 of 12.

It is rarely empty on Ecosia (0–17%, jewellery 38%).

## Today's plans per template group
Values are the share of products with that problem:
- **>6 searches:** the plan is longer than Ecosia's limit of 6, so the last searches never run;
- **quotes:** a search with the code in quotes (it often finds nothing: empty for 47% of watches, 25% of perfume and 50% of jewellery);
- **long:** a search longer than 9 words.

### Group A: code products (plan like watches)
| Template(s) | Products | Avg searches | >6 searches | Quotes | Long |
|---|---|---|---|---|---|
| Watches (**done**, v0.76) | 2,044 | 4.0 | 0% | 0% | 53% |
| Charms & Pendants | 251 | 6.3 | 41% | 100% | 68% |
| Bracelets | 160 | 5.8 | 15% | 100% | 49% |
| Earrings / Necklaces / Anklets | 89 / 77 / 1 | 5.6–6 | 8–15% | 100% | 31–100% |
| Pens | 122 | 5.8 | 3% | 100% | 23% |
| Smartwatch / Activity Monitors | 110 / 3 | 6.6–7 | 80–100% | 91–100% | 88–100% |
| Mobile Phone Cases / Screen Protectors / Stands / Stylus | 103 / 44 / 1 / 1 | 5–6 | 17–32% | 99–100% | 76–95% |
| Mobile Phones / Tablet Computers | 73 / 54 | 6.0–6.5 | 5–50% | 100% | 0–33% |
| Headphones / Speakers / Bluetooth Transmitters | 63 / 8 / 2 | 3–5.4 | 0–2% | 0–88% | 0–52% |
| Power Adapters & Chargers | 43 | 5.8 | 26% | 77% | 91% |
| **Laptops** | 41 | 7.0 | **100%** | 100% | 100% |
| Hair Clippers / Hair Dryers / Epilators / Massagers / IPL / Styling Sets | 17 / 2 / 4 / 4 / 2 / 2 | 5.6–7 | 0–100% | 50–100% | 0–100% |
| Toothbrushes / Power Flossers | 27 / 1 | 5.2–7 | 0–100% | 67–100% | 15–100% |
| Briefcases / Duffel Bags / Suitcases / Wallets | 5 / 1 / 2 / 3 | 4–7 | 0–100% | 0–100% | 0–100% |
| Video Game Consoles / Portable Console Accessories | 14 / 2 | 5.2–7 | 0–100% | 64–100% | 50–100% |
| Digital Cameras / Camera Batteries, Chargers, Accessory Sets, Tripods / Surveillance Cameras | 9 / 2 / 2 / 1 / 1 / 1 | 4.9–7 | 22–100% | 33–100% | 50–100% |
| Keyboards / Flash Memory Cards / Hard Drives / USB Flash Drives / GPS / Projectors | 4 / 1 / 1 / 1 / 1 / 3 | 6–7 | 0–100% | 100% | 0–100% |
| Watch Bands | 4 | 5.8 | 25% | 100% | 100% |
| Robotic Toys / Toy Drawing Tablets / Board Games / Swim Goggles / Vehicle Magnets / Electric Razor Accessories | 1–3 each | 5–6 | 0% | 100% | 0–100% |

### Group B: name products (plan like perfume)
| Template(s) | Products | Avg searches | >6 searches | Quotes | Long | Also |
|---|---|---|---|---|---|---|
| Perfume & Cologne / Aftershave (**done**, v0.77) | 1,035 / 7 | 4.0 | 0% | 0% | 14–19% | |
| **Foundations & Concealers** | 187 | 6.2 | **49%** | 86% | 66% | MAC brand site in French |
| Lipstick | 127 | 5.7 | 6% | 87% | 36% | MAC brand site in French (45%) |
| Blushes & Bronzers / Highlighters | 71 / 5 | 5.4–6 | 0% | 80–92% | 20–21% | MAC French site |
| Eyeliner / Mascara / Nail Polishes | 44 / 39 / 8 | 5.3–5.6 | 3–12% | 72–84% | 18–62% | |
| Deodorant / Bar Soap / Shampoo / Body Wash / Body Oil / Skin Care Kits / Facial Cleansing Kits | 53 / 32 / 25 / 13 / 5 / 11 / 2 | 4.2–5.4 | 0–4% | 0–79% | 0–40% | |
| Candy & Chocolate / Dried Fruits / Cookies / Chips / Honey / Cheese / Bakery | 51 / 13 / 3 / 3 / 2 / 1 / 1 | 3–5 | 0% | 0–43% | 0% | carton sizes (`15X440GMS`) |
| Razors & Razor Blades / Shaving Brushes / Air Fresheners | 6 / 1 / 4 | 5–5.3 | 0% | 0–100% | 0–75% | |

### Group C: own rules, keep as they are
| Template | Products | Avg searches | Why it is fine |
|---|---|---|---|
| Wine | 229 | 3.5 | Short plan; the vintage is checked (`strict: year`); name searches gave 9.7 links. |
| Books | 44 | 4.1 | No brand; the barcode is the ISBN; name searches 0% empty. |
| Video Game Software | 10 | 3.6 | Short plan. |
| Backpacks, Handbags, Scarves, Sunglasses, Business Card Cases, Cosmetic Bags, Camera Bags, Camera Film, Mechanical Puzzles | 1–7 each | 3–4 | Short plans, no codes. |

## Problems found in every group (besides plan length and quotes)
| # | Problem | Evidence | Fix |
|---|---|---|---|
| 1 | **MAC brand site is French** (`fr.maccosmetics.ca`) | 208 products (all MAC) | Set MAC to `maccosmetics.com` in `data/Official_Brand_Worldwide_Websites.xlsx` (English page, `ENGLISH_PAGES_ONLY`) |
| 2 | **Google tries the barcode** | Google barcode searches: 0.0–1.3 links (watches, perfume) | Already fixed for watches + perfume; do it for every group |
| 3 | **Shop shorthand left in searches** | Jewellery `STR`(294) `STLG`(75) `STL`(62) `BR`(76) `ER`(50) `BCLT`/`BRCLT`(44); Pens `BLK` `TRMS` `BLKLB` `PLN` `TXTR`; Cosmetics `LPSTCK` `FNDT` `FC`; Watches `UQ`(55) `KQ`(50) `AQ`(12); Laptops `XDR`(112) | Write out the certain ones (`BRCLT` → bracelet, `LPSTCK` → lipstick, `FNDT` → foundation, `BLK` → black, `UQ`/`KQ`/`AQ` → left out like `MQ`); ask the manual team about the rest |
| 4 | **Region code on electronics codes** (`SM-X930NZAAMEA`: `MEA` = Middle East) | The tablet code was not on its pages; shops write the code without the region | Search the code without its region end (`strip_region` already exists) |
| 5 | **The best search comes last** | Shade-name search for cosmetics is search 6–7; brand + code for code products is search 5–7 | The short plans put it at search 2–3 |
| 6 | **Image words added** ("makeup swatch", "product image", "bottle", "dial") | In most plans of groups A and B | Leave them out: template filling needs product pages, not pictures (images are frozen) |

## Recommendation: order of work (each step after your OK)
1. **Group A plan** (code products: jewellery, pens, electronics, bags with codes): the watch plan made general. 1,372 products (client input + test file).
2. **Group B plan** (name products: cosmetics with the shade name first, skincare, food): the perfume plan made general. 708 products.
3. **Small fixes 1–4:** MAC English site, Google without barcode everywhere, the certain shorthand, the region code.
4. **Check:** after the 92-template run, rerun the test file and compare per template:
   - the share of products with 3+ information pages;
   - searches per product;
   - robot checks;
   - right / wrong / empty cells against the 228 client samples.

## Questions for the manual team (only real doubts)
1. **Jewellery:** what do `STR`, `STLG`, `STL`, `MP` mean (`SWAROVSKI MP MAGIC:PEND …`)?
2. **Pens:** what do `TRMS`, `BLKLB`, `TXTR`, `PLN` mean?
3. **Laptops:** is `XDR` part of the product name (Apple "Liquid Retina XDR") or shorthand?
4. **Cosmetics:** what is `FC` (`MUFE HD SKIN FC CONCEALER`) and `PREFILL` (`MAC STUDIO FIX POWDER PLUS FOUNDATION - PREFILL`)? (Answered 2026-12-15: in `MUFE HD SKIN CONCEALER-23 5ML 1.1(N)` the shade is **1.1(N)**; fixed in v0.78.)
5. **Perfume:** what do `SP25` and `NAT SP` mean? Is `ROYAL MIRAGE` the brand?
6. **Watches:** official websites of Tsar Bomba and Continental? Is `49004` the model number of the Sekonda gift set?

Answered by the web check: `AOD` (Valentino) = **Anatomy of Dreams**, the collection of Private Talk.

## Status
- **Step 1 done (v0.79): Group A code plan** (`query_list.code_queries`; `config.SHORT_SEARCH_PLANS` value "code", 24 categories).
  - Plan: barcode → `<code> site:<brand site>` (else `<BRAND> <code> official site`) → `<BRAND> <code>` → one name search.
  - Without a code: the name on the brand site, then the name.
  - Google skips the barcode search; an inch sign `14"` becomes `14 inch`.
  - Result: every Group A template now has at most 4 searches (it was 5–7) and no quotes. Example (Pandora): `792552C01 site:pandora.net` → `PANDORA 792552C01`.
- **Step 2 done (v0.80): Group B name plan** (`query_list.name_queries`; `config.SHORT_SEARCH_PLANS` value "name": colour cosmetics, skincare, food, shaving, air fresheners).
  - Plan: barcode → `<name> site:<brand site>` → `<BRAND> <name> <shade / size>` → `<BRAND> <code>` (else `<BRAND> <name>`).
  - Cosmetics are searched by the shade name (`MAC Cosmetics Studio Radiance Serum Powered Concealer NC25`); food by the unit size (`440g`, not `15X440GMS`).
  - Left out: quotes, "makeup swatch", MUFE version endings (`POWDER-25` → `POWDER`).
  - Result: every Group B template now has at most 4 searches (it was 4.2–6.2) and no quotes.
- **Step 3 done (v0.81): small fixes.**
  - Shorthand written out: `BRCLT` → bracelet (watches: `SSBRCLT` → stainless steel bracelet), `FNDT` → foundation, `LPSTCK` → lipstick, `BLK` → black (pens).
  - Watch gender + movement codes (`UQ`, `KQ`, `AQ`) left out of the name search, like `MQ`.
  - Samsung region ending: the name search uses `SM-A076EZKC` (not `…MEA`); the brand-site and brand + code searches keep the full code (samsung.com/ae lists it).
  - Not yet: the MAC English site (`fr.maccosmetics.ca` → `maccosmetics.com` in `data/Official_Brand_Worldwide_Websites.xlsx`). The running test writes that file, so it is changed after the run ends.
- Next: the MAC site, then the real test run.
