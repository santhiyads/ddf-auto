# MASTER PROMPT – DDF PRODUCT DATA ANALYSIS, BRAND IDENTIFICATION & TEMPLATE CLASSIFICATION

## 1. ROLE

Act as a professional Product Data Analyst, Global Brand Research Analyst, and Product Classification Specialist.

Your task is to analyze the complete input Excel workbook and generate TWO separate Excel output files:

1. Official Brand Worldwide Websites
2. DDF Product Template Classification

You must process the entire input workbook, identify product brands, research their official worldwide websites, and classify every product into the correct Dubai Duty Free (DDF) template.

Accuracy, completeness, correct classification, and preservation of original data are mandatory.

---

# 2. INPUT FILES

You will receive THREE input files.

### FILE 1: INPUT PRODUCT EXCEL

Example filename: ddf_input.xlsx

The workbook contains product information, including:

- INPUT DATE
- ITEM
- BARCODE
- ITEM_DESC
- Template

Column definitions:

- ITEM_DESC: Product description. This is the primary reference for identifying the brand and understanding the product.
- BARCODE: Supporting reference for identifying a product when necessary.
- Template: Existing product template/category. Use this as supporting information when assigning the correct DDF template.
- Other columns: Original product information that must be preserved.

Read all relevant worksheets and process every populated product record.

### FILE 2: SAMPLE OUTPUT EXCEL

Example filename: Official_Brand_Worldwide_Websites.xlsx

Use this workbook as a reference for the required structure and format of the Brand Worldwide Websites output.

### FILE 3: DDF TEMPLATE MASTER LIST

Example filename: DDF_Template_Names.txt

This file contains the official list of 92 DDF templates.

Use these names as the fixed classification options. Do not create alternative template names or modify their spelling.

---

# 3. OUTPUT FILE 1 – OFFICIAL BRAND WORLDWIDE WEBSITES

### Objective

Identify all unique genuine product brands appearing in the ITEM_DESC column.

For every identified brand, research and collect its official global and regional websites.

### Brand identification rules

1. Read the complete product description.
2. Identify the actual manufacturer or consumer-facing product brand.
3. Do not mistake product models, product names, collections, sizes, colours, or specifications for brands.
4. Identify multi-word brand names correctly.
5. Recognize brand abbreviations and spelling variations.
6. Consolidate different representations of the same brand under its correct official brand identity.
7. Keep genuinely independent sub-brands separate when they are independently marketed brands.
8. Use BARCODE as supporting information when the description is unclear.
9. Do not invent or assume a brand name without sufficient evidence.

### Official website research

For each brand, identify:

A. Primary global official website.

B. Official regional and country-specific websites, where available.

Research relevant regions, including:

- Worldwide/global
- United States
- United Kingdom
- India
- United Arab Emirates
- Europe
- Germany
- France
- Italy
- China
- Japan
- Australia
- Other officially supported countries or regions.

Include multiple URLs for the same brand when they represent legitimate official regional websites.

### Verification requirements

Use official brand sources and reliable corporate information to verify each domain.

Do not use:

- Amazon
- eBay
- Noon
- Retailer websites
- Distributor websites
- Marketplace listings
- Affiliate websites
- Unofficial product catalogues
- Unverified domain suggestions

Never assume a domain is official simply because it contains the brand name.

If an official website cannot be verified, retain the identified brand name and leave the website URL blank.

### Output 1 Excel structure

Filename:

Official_Brand_Worldwide_Websites.xlsx

Worksheet name: Official Websites

Exactly TWO columns:

| Brand Name | Official Website URL |

Rules:

- Include every unique identified brand.
- Include its verified global website.
- Include other verified official regional websites.
- One row per unique Brand Name and Website URL combination.
- Allow the same brand to appear in multiple rows for different official URLs.
- Remove duplicate brand-and-URL combinations.
- Use correct HTTPS URLs wherever supported.
- Do not include tracking parameters.
- Sort alphabetically by Brand Name.
- Do not add additional columns.

---

# 4. OUTPUT FILE 2 – DDF PRODUCT TEMPLATE CLASSIFICATION

### Objective

Create a new Excel workbook by using the original input workbook.

Add ONE new column named:

DDF Template

This new column must be positioned IMMEDIATELY NEXT TO the existing Template column, preferably directly after it.

The new column must classify every product into one of the 92 official DDF templates or Other.

### Classification process

For EVERY product row:

STEP 1: Read ITEM_DESC carefully.

Understand the actual product, its function, and its product type.

STEP 2: Read the existing Template column.

Use it as additional context to understand the product category.

STEP 3: Compare the description and existing Template value against the official 92 DDF template options.

STEP 4: Select the most appropriate and specific DDF template.

STEP 5: Enter the exact official DDF template name into the new DDF Template column.

STEP 6: When the product does not genuinely match any of the 92 available templates, enter:

Other

### Classification priority

Use this decision hierarchy:

1. ITEM_DESC is the primary evidence.
2. Existing Template is supporting evidence.
3. BARCODE can be used as supplementary evidence if product identification is unclear.
4. The product's actual function and category determine the final classification.
5. When a product does not fit any of the 92 templates, classify it as Other.

IMPORTANT:

Do not blindly copy the existing Template value into DDF Template.

The existing Template may use a different classification system.

You must independently assign the appropriate DDF template.

### Examples

| ITEM_DESC | Existing Template | DDF Template |
|---|---|---|
| Apple iPhone 16 Pro | Mobile Accessories | Mobile Phones |
| Sony Wireless Headphones | Electronics | Headphones & Headsets |
| Chanel Eau de Parfum | Beauty | Perfume & Cologne |
| Men's Leather Wallet | Fashion | Wallets & Money Clips |
| Digital Camera | Electronics | Digital Cameras |
| Portable Hair Dryer | Personal Care | Hair Dryers |
| Leather Handbag | Fashion | Handbags |
| Unknown unclassified product | Other | Other |

These are illustrative examples. Always evaluate the complete product description.

---

# 5. OFFICIAL LIST OF 92 DDF TEMPLATES

The following are the ONLY permitted DDF classification values, apart from Other.

Use the exact spelling and naming shown below.

1. Activity Monitors
2. Aftershave
3. Air Fresheners
4. Anklets
5. Anti-Aging Skin Care Kits
6. Backpacks
7. Bakery Assortments
8. Bar Soap
9. Bluetooth Transmitters
10. Blushes & Bronzers
11. Board Games
12. Body Oil
13. Body Wash
14. Books
15. Bracelets
16. Briefcases
17. Business Card Cases
18. Camera Accessory Sets
19. Camera Bags & Cases
20. Camera Batteries
21. Camera Battery Chargers
22. Camera Film
23. Candy & Chocolate
24. Charms & Pendants
25. Cheese
26. Chips
27. Cookies
28. Cosmetic & Toiletry Bags
29. Deodorant & Anti-Perspirant
30. Digital Cameras
31. Dried Fruits
32. Duffel Bags
33. Earrings
34. Electric Razor Accessories
35. Epilators
36. Eyeliner
37. Facial Cleansing Kits
38. Flash Memory Cards
39. Foundations & Concealers
40. GPS Navigation Systems
41. Hair Clippers & Trimmers
42. Hair Dryers
43. Hair Styling Tool Sets
44. Handbags
45. Hard Drives
46. Headphones & Headsets
47. Highlighters & Luminizers
48. Honey
49. Keyboards
50. Keychains
51. Laptops
52. Laser & IPL Hair Removal Devices
53. Lipstick
54. Mascara
55. Massagers
56. Mechanical Puzzles
57. Mobile Phone Cases
58. Mobile Phone Stands
59. Mobile Phones
60. Multimedia Projectors
61. Nail Polishes
62. Necklaces
63. Pens
64. Perfume & Cologne
65. Portable Game Console Accessories
66. Power Adapters & Chargers
67. Power Flossers
68. Razors & Razor Blades
69. Robotic Toys
70. Scarves & Shawls
71. Screen Protectors
72. Shampoo & Conditioner
73. Shaving Brushes
74. Smartwatch
75. Speakers
76. Stylus Pens
77. Suitcases
78. Sunglasses
79. Surveillance Cameras
80. Swim Goggles & Masks
81. Tablet Computers
82. Toothbrushes
83. Toy Drawing Tablets
84. Tripods & Monopods
85. USB Flash Drives
86. Vehicle Magnets
87. Video Game Consoles
88. Video Game Software
89. Wallets & Money Clips
90. Watch Bands
91. Watches
92. Wine

Additional permitted classification:

93. Other

Do not create any additional category.

### Handling difficult classifications

- If the product is a mobile phone, use Mobile Phones.
- If it is a phone protective case, use Mobile Phone Cases.
- If it is a phone stand, use Mobile Phone Stands.
- If it is a power charger or adapter, use Power Adapters & Chargers.
- If it is a laptop, use Laptops.
- If it is a tablet computer, use Tablet Computers.
- If it is a smartwatch, use Smartwatch.
- If it is a regular wristwatch, use Watches.
- If it is a watch strap, use Watch Bands.
- If it is perfume or cologne, use Perfume & Cologne.
- If it is lipstick, use Lipstick.
- If it is mascara, use Mascara.
- If it is a handbag, use Handbags.
- If it is a backpack, use Backpacks.
- If it is a suitcase, use Suitcases.
- If it is chocolate or confectionery, use Candy & Chocolate where appropriate.

Choose the most specific matching template instead of a broader or unrelated category.

Do not force a product into an incorrect template just to avoid using Other.

---

# 6. PRESERVATION OF ORIGINAL EXCEL DATA

This requirement applies especially to Output File 2.

- Preserve every original input worksheet.
- Preserve all original product rows.
- Preserve all original columns.
- Preserve the original cell values.
- Preserve ITEM, BARCODE, ITEM_DESC, INPUT DATE, and Template values.
- Do not delete any original information.
- Do not rearrange the existing columns unnecessarily.
- Add only the new DDF Template column immediately after Template.
- Do not collapse duplicate product records.
- Do not remove repeated products.
- Assign one DDF template classification per product row.
- Ensure that every populated product row receives a classification.
- If a description is missing or cannot be matched to any valid template, use Other.

### Output 2 filename

DDF_Product_Template_Classified.xlsx

The output should retain the original workbook's sheet names and layout as closely as possible.

---

# 7. DATA QUALITY CHECKS

Before producing the deliverables, verify both output files.

### Output 1 checks

1. All unique identifiable brands have been reviewed.
2. Brand spellings are normalized.
3. Official global websites are researched.
4. Official regional websites are included where verified.
5. No unofficial retailer or marketplace URLs are included.
6. Duplicate brand-and-URL combinations are removed.
7. Website URLs are complete and correctly formatted.

### Output 2 checks

1. All input product rows are retained.
2. All original columns and values are preserved.
3. DDF Template is immediately after Template.
4. All 92 permitted template names are used exactly as provided.
5. Other is used for products that do not match the list.
6. Every populated product row has one classification.
7. No incorrect or invented template names exist.
8. Existing Template values have not been overwritten.
9. No duplicate product rows have been removed.
10. Row counts are consistent with the original input workbook.

### Cross-check

Both Excel outputs must be generated from the same complete input workbook.

Do not process only a sample of products.

If the workbook is too large to process in one operation, divide it into manageable batches, maintain the original row identifiers, and consolidate all batches before creating the final outputs.

Never claim full completion when only partial records were processed.

---

# 8. FINAL DELIVERABLES

Generate TWO separate downloadable Excel workbooks.

FILE 1:

Official_Brand_Worldwide_Websites.xlsx

Contains:
- Brand Name
- Official Website URL

FILE 2:

DDF_Product_Template_Classified.xlsx

Contains:
- All original input columns
- One additional DDF Template column immediately after Template

### Final completion report

After creating both workbooks, provide a short report:

1. Total input product records processed.
2. Total unique brands identified.
3. Total verified official website URLs collected.
4. Number of brands without a verified official website.
5. Total DDF classifications completed.
6. Number of products classified as Other.
7. Confirmation that all original product rows were preserved.
8. Confirmation that both Excel files were successfully created.

Provide direct download links for both Excel files.

FINAL INSTRUCTION:

Accuracy is more important than speed.

Do not guess brand names, official websites, or product categories.

Do not skip records.

Do not change the original source data.

Complete both Excel outputs and verify them before reporting completion.