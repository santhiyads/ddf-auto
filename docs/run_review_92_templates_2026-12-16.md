# 92-template test run: review (2026-12-16)

Run: `input/test_92_templates_2026-12-15.xlsx`, `--templates-only --online off`.
- 494 products in total: 228 client samples (the answer key) and 266 client input products.
- Logs: `output/logs/run_20261215.log` and `run_20261216.log`.
- **Search plans:** the run started at 14:16 on 12-15, before the new short search plans. The first 217 products used the **old** plans. The restarts at 23:23 on 12-15 and 12:16 on 12-16 used v0.81, so the other 274 products used the **new** plans.
- Comparison file: `output/compare_with_samples_2026-12-16.xlsx`, with these sheets:
  - Totals;
  - Per template;
  - Per field;
  - Cells: every sample cell next to ours;
  - Products.
- Script: `compare92.py` in the session scratchpad. It compares each of the 228 sample rows with our row, cell by cell, matched by GTIN. Images and Product ID are skipped.

## 1. Run facts

| | |
|---|---|
| Time | 67 s a product, 9.2 h for 494 |
| Information pages | 2.1 a product on average. 95 products (19%) have **0 pages**, so no row is written (NOT FOUND) |
| Groq | **the 8 free keys ran out on both days**: 17:12 on day 1 and 13:28 on day 2. **245 of 494 products (50%) had no Groq**: no page finder, no model reading, no marketing |
| Groq tokens | **page finder (gpt-oss-20b): 4.15 M tokens in, 230 calls, about 18k a call = 88%**; template reading (gpt-oss-120b): 0.61 M tokens in, 449 calls, about 1.4k a call |
| Compulsory cells filled | 60% on average; only 2 products have every compulsory cell |

## 2. Result against the 228 samples

| Result | Cells | % |
|---|---|---|
| Same as the client | 1,489 | 35% |
| Partly the same (one contains the other) | 43 | 1% |
| **Different** | 321 | 8% |
| of these: template fields 139, description wording 62, written marketing 63 (never the same words), brand / barcode type 57 | | |
| **We left it empty** | 2,008 | 48% |
| We filled it, the client left it empty | 361 | 9% |

- Basic columns (category, GTIN, status, target markets) are 100% right on every row we wrote.
- They are 81.6% overall only because 42 samples have no row.
- The template's own fields (colour, size, material and so on) match only **15–20%**. Most of them are empty, not wrong.

Best templates (≥ 70% same): Electric Razor Accessories, Air Fresheners, Shaving Brushes, Tripods, Hair Styling Sets, Swim Goggles, Epilators, Power Flossers.

Worst templates (0–20%): Duffel Bags, Cheese, Cosmetic Bags, Screen Protectors, Scarves (no page found), Eyeliner, Watch Bands, Laptops, Tablets, Handbags, Business Card Cases.

## 3. Problems, biggest first

### P1. Country of origin is empty: 224 of 228 cells
- **Cause:** the rule fills the brand's headquarters country only from `BRAND_COUNTRY` (24 brands) and `data/brand_headquarters.json` (11 brands). The run used `--online off`, so no new headquarters were found.
- **Client:** mostly the headquarters: Furla IT, Swarovski AT, Samsung KR, Apple US, Dolce&Gabbana IT, Rituals NL.
- **Electronics brands look different:** GoPro CN, Polaroid CN, Hyperice CN, Lenovo CN and DJI CN/CH may be the made-in country.
- **Manual-team questions:**
  - Does the client use the made-in country for electronics?
  - Anker CH and DJI CH: CH is Switzerland; is China (CN) meant?
  - UBTech US: its headquarters is in China.
  - La Mer DE: why DE?
- **Fix idea:** one headquarters lookup per brand with evidence (about 60 brands), saved once in `brand_headquarters.json`, or a brand → country list from the manual team. Never filled by guessing.

### P2. Groq ran out: the page finder uses 88% of the tokens
- Half of the products got no model reading and no page finder.
- These products match 14.9% of the fields; products with Groq match 19.7%.
- **Cause:** the page finder uses about 18k tokens a call (browser_search results); template reading uses about 1.4k.
- **Fix idea:**
  - call the page finder only when the searches found fewer pages;
  - or a smaller page finder answer;
  - or keep the Groq quota for the page finder and spread the run over days. The run resumes the next day.

### P3. No information page: 95 products (19%), 42 of them samples
- **Luxury and fashion brands:** Furla (bags, card cases, scarves), Ferragamo, Swarovski, Dolce&Gabbana and Aigner. Their sites block plain downloads, and short searches like `FURLA Camelia L Card Case official site` found 3 links.
- **Apple bands and keyboards:** pages refused with 429.
- **Wines:** Le Pin 1993 and La Tache 2008.
- **Others:** PanzerGlass bundles, Kiri cheese, Amigo chips, Meta Quest, Geske.
- Many of these ran **after Groq ran out**, so the page finder could not help.

### P4. Wrong template field values: 139 cells. The kinds of error:
| Kind | Examples | Fix idea |
|---|---|---|
| **Another variant or size** (serious) | Hard drive "500GB" (sample 8TB); USB "32GB" (1TB); chips 180 g (100 g); chocolate 150 g (500 g); cookies 19 (270); Furla model number of another colour | size / capacity check against the description |
| **Foreign words** | Argento, Srebrny, Materia plastica, PELLE, Poliester Policarbonat | foreign value check (ENGLISH_PAGES_ONLY leak) |
| **Same fact, other format** | `1080x2340` vs `1080 x 2340`, `2 TB`, `2200 W`, `10 Millimeters`, `up to 1050MB/s`, `microSDXC™`, `Osman, Richard` | small clean-up rules |
| **Wrong unit** | water resistance 50 (sample 5 ATM); weight 210 g vs 1.2 kg; "5000 Amp Hours" | unit check |
| **Colour name** | client writes the brand's shade / colour name: `500 Apricot`, `640 Amore`, `Luna Grey`, `Nero`, `Charcoal Gray`; ours: Pink, Grey, Black | colour = the shade / colour name of the description |
| **Client conventions** | Wine Region = country (France), Sub region = Burgundy; Briefcase model = both numbers `241364 763369`; Furla model with no separators | manual-team question |
| **Option code** | gender, skin type, lens type, strap type, dial function | check one by one |
| **Page data error** | Projector aspect ratio `0.6729…`: jumbo.ae itself shows this (Excel turned 16:9 into a time) | aspect ratio must look like `16:9` |

### P5. Barcode type: 50 different
- The client writes **b (EAN-13) for 12-digit UPC codes** in 44 of 49 cases; we write a (UPC-A).
- Five 13-digit codes are "a" in the samples; these look like client errors.
- The sample GTIN cells hold the 12 digits (no leading 0), so this is the client's convention, not a GTIN mismatch.
- **Question for you / the manual team:** write b (EAN-13) for 12-digit codes too, like the samples? That would match 176 of 186 rows (95%).

### P6. Brand name
- `GoPro, GoPro` (twice), plus a hidden character before `‎GoPro`.
- Books: the brand is the first title word ("The", "Again"); the client writes "Books".
- `L'Oreal` vs `L'Oreal Paris`, `Madina` vs `Madina Munawara`, `Petit` vs `Petit Gourmet`.
- The same `GoPro, GoPro` also appears at the start of the description.

## 4. Proposed order of fixes (each after the user's OK)
1. **Barcode type b, brand clean-up** (P5, P6): small rules, about 60 cells.
2. **Country of origin** (P1): a headquarters list for every brand. The biggest single gain: 224 cells.
3. **Wrong variant / size check, foreign words, formats, units** (P4).
4. **Groq budget** (P2), then re-run only the products without Groq or without pages (P3).
5. Manual-team questions: wine region, briefcase model number, colour names, country for electronics, barcode type for 12-digit codes.
6. **MAC brand site** → `maccosmetics.com`. This is the left-over step 3 change; it can be done now that the run has ended.
7. **The real test of the new search plans** (watches, perfume, foundation test files). Only 274 products of this run used them.

## 5. All 494 products, per template

- 33 templates had 10 products. The other 59 had fewer (1–9): only the samples and client inputs that exist for them.
- Columns: products, samples among them, products with at least 1 information page (a row is written), pages per product, compulsory cells filled %, same as the client's samples %.

| Template | Products | Samples | With pages | Pages avg | Compulsory % | Same as samples % |
|---|---|---|---|---|---|---|
| Duffel Bags | 1 | 1 | 0 | 0.0 | 0 | 0.0 |
| Cheese | 1 | 1 | 0 | 0.0 | 0 | 0.0 |
| Cosmetic & Toiletry Bags | 3 | 3 | 0 | 0.0 | 0 | 0.0 |
| Scarves & Shawls | 3 | 3 | 0 | 0.0 | 0 | 0.0 |
| Laptops | 10 | 1 | 8 | 2.4 | 16 | 15.6 |
| Watch Bands | 4 | 4 | 1 | 0.2 | 20 | 15.0 |
| Digital Cameras | 9 | 3 | 7 | 2.2 | 32 | 37.7 |
| Handbags | 4 | 4 | 2 | 0.5 | 33 | 18.8 |
| Video Game Software | 10 | 1 | 4 | 0.5 | 35 | 66.7 |
| Wine | 10 | 4 | 5 | 1.1 | 37 | 26.3 |
| Bluetooth Transmitters | 2 | 2 | 1 | 0.5 | 39 | 38.9 |
| Business Card Cases | 4 | 4 | 2 | 1.5 | 39 | 19.4 |
| Dried Fruits | 10 | 2 | 5 | 1.0 | 40 | 48.1 |
| Necklaces | 10 | 4 | 5 | 1.0 | 42 | 27.3 |
| Smartwatch | 10 | 4 | 9 | 2.1 | 43 | 31.0 |
| Wallets & Money Clips | 3 | 3 | 3 | 3.0 | 43 | 33.3 |
| Tablet Computers | 10 | 3 | 10 | 3.4 | 43 | 18.5 |
| Screen Protectors | 10 | 2 | 6 | 1.6 | 44 | 0.0 |
| Portable Game Console Accessories | 2 | 2 | 1 | 0.5 | 44 | 35.0 |
| Surveillance Cameras | 1 | 1 | 1 | 5.0 | 44 | 25.9 |
| Lipstick | 10 | 4 | 7 | 1.1 | 46 | 37.5 |
| Earrings | 10 | 4 | 7 | 1.2 | 47 | 26.7 |
| Chips | 3 | 3 | 2 | 1.3 | 47 | 37.8 |
| Eyeliner | 10 | 3 | 8 | 1.9 | 48 | 10.4 |
| Mobile Phones | 10 | 6 | 10 | 3.9 | 49 | 23.0 |
| Charms & Pendants | 10 | 5 | 5 | 1.4 | 50 | 30.0 |
| Briefcases | 5 | 5 | 3 | 0.8 | 50 | 24.7 |
| Bracelets | 10 | 6 | 7 | 1.2 | 52 | 35.8 |
| Shampoo & Conditioner | 10 | 2 | 9 | 1.7 | 52 | 47.1 |
| Headphones & Headsets | 10 | 2 | 6 | 1.2 | 52 | 63.3 |
| Nail Polishes | 8 | 2 | 6 | 1.8 | 53 | 56.2 |
| Razors & Razor Blades | 6 | 2 | 4 | 1.5 | 54 | 38.9 |
| Mascara | 10 | 4 | 9 | 2.5 | 55 | 39.3 |
| Power Adapters & Chargers | 10 | 3 | 6 | 1.7 | 57 | 55.6 |
| Robotic Toys | 3 | 3 | 2 | 0.7 | 58 | 40.0 |
| Anti-Aging Skin Care Kits | 10 | 5 | 9 | 3.1 | 59 | 55.0 |
| Keyboards | 4 | 4 | 3 | 3.0 | 60 | 45.0 |
| Body Oil | 5 | 2 | 4 | 2.6 | 62 | 32.1 |
| Speakers | 8 | 3 | 8 | 2.2 | 62 | 43.3 |
| Books | 10 | 5 | 10 | 3.2 | 63 | 49.4 |
| Blushes & Bronzers | 10 | 6 | 9 | 2.2 | 64 | 48.8 |
| Cookies | 3 | 2 | 3 | 2.3 | 64 | 56.7 |
| Bar Soap | 10 | 1 | 10 | 3.6 | 67 | 40.0 |
| Toy Drawing Tablets | 3 | 3 | 3 | 2.0 | 67 | 43.6 |
| Sunglasses | 2 | 2 | 2 | 1.5 | 69 | 41.2 |
| Hair Dryers | 2 | 1 | 2 | 1.5 | 69 | 52.6 |
| Deodorant & Anti-Perspirant | 10 | 1 | 8 | 1.5 | 70 | 66.7 |
| Video Game Consoles | 10 | 1 | 9 | 1.4 | 70 | 55.6 |
| Body Wash | 10 | 3 | 10 | 4.4 | 71 | 50.0 |
| Camera Battery Chargers | 2 | 2 | 2 | 3.0 | 73 | 50.0 |
| Tripods & Monopods | 1 | 1 | 1 | 2.0 | 73 | 75.0 |
| Honey | 2 | 2 | 2 | 4.5 | 75 | 58.3 |
| Pens | 10 | 4 | 9 | 2.8 | 77 | 42.2 |
| Foundations & Concealers | 10 | 5 | 10 | 2.9 | 78 | 57.5 |
| Hair Clippers & Trimmers | 10 | 3 | 9 | 1.7 | 79 | 44.4 |
| Watches | 10 | 3 | 9 | 2.0 | 79 | 46.5 |
| Toothbrushes | 10 | 2 | 9 | 2.0 | 79 | 66.7 |
| Multimedia Projectors | 3 | 3 | 3 | 2.3 | 80 | 53.2 |
| Suitcases | 2 | 2 | 1 | 0.5 | 80 | 36.4 |
| Perfume & Cologne | 10 | 4 | 10 | 2.4 | 81 | 56.5 |
| Air Fresheners | 4 | 2 | 4 | 2.0 | 81 | 77.8 |
| Mobile Phone Cases | 10 | 1 | 10 | 3.7 | 83 | 63.6 |
| Candy & Chocolate | 10 | 4 | 10 | 3.1 | 85 | 68.8 |
| Hair Styling Tool Sets | 2 | 2 | 2 | 2.0 | 85 | 75.0 |
| Activity Monitors | 3 | 3 | 3 | 3.7 | 87 | 63.2 |
| Laser & IPL Hair Removal Devices | 2 | 1 | 2 | 2.0 | 88 | 70.0 |
| Massagers | 4 | 1 | 4 | 2.8 | 88 | 35.3 |
| Mechanical Puzzles | 1 | 1 | 1 | 5.0 | 88 | 66.7 |
| Mobile Phone Stands | 1 | 1 | 1 | 2.0 | 88 | 36.8 |
| Flash Memory Cards | 1 | 1 | 1 | 4.0 | 88 | 46.2 |
| Hard Drives | 1 | 1 | 1 | 4.0 | 88 | 25.0 |
| Highlighters & Luminizers | 5 | 1 | 5 | 2.6 | 88 | 50.0 |
| Facial Cleansing Kits | 2 | 2 | 2 | 2.5 | 88 | 56.7 |
| GPS Navigation Systems | 1 | 1 | 1 | 2.0 | 88 | 66.7 |
| Epilators | 4 | 2 | 4 | 1.2 | 88 | 72.7 |
| Bakery Assortments | 1 | 1 | 1 | 2.0 | 88 | 53.8 |
| Camera Film | 6 | 6 | 6 | 2.8 | 88 | 66.7 |
| Camera Accessory Sets | 1 | 1 | 1 | 3.0 | 88 | 50.0 |
| Camera Bags & Cases | 1 | 1 | 1 | 1.0 | 88 | 45.0 |
| Camera Batteries | 2 | 2 | 2 | 4.0 | 88 | 46.2 |
| Board Games | 1 | 1 | 1 | 1.0 | 88 | 50.0 |
| Aftershave | 7 | 1 | 7 | 4.0 | 88 | 53.3 |
| Backpacks | 7 | 7 | 5 | 1.3 | 88 | 37.6 |
| Anklets | 1 | 1 | 1 | 3.0 | 88 | 55.6 |
| Electric Razor Accessories | 1 | 1 | 1 | 3.0 | 88 | 80.0 |
| Stylus Pens | 1 | 1 | 1 | 5.0 | 88 | 58.3 |
| Power Flossers | 1 | 1 | 1 | 3.0 | 88 | 70.0 |
| Shaving Brushes | 1 | 1 | 1 | 4.0 | 88 | 77.8 |
| Swim Goggles & Masks | 1 | 1 | 1 | 1.0 | 88 | 75.0 |
| USB Flash Drives | 1 | 1 | 1 | 4.0 | 88 | 50.0 |
| Vehicle Magnets | 1 | 1 | 1 | 4.0 | 88 | 53.8 |
| **All** | **494** | **228** | **399** | **2.1** | **55** | **35** |
