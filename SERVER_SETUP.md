# Running Product Image Finder on another server (Windows)

## The easy way: double-click `RUN_ALL.bat`
After installing **Python 3.11** (tick "Add python.exe to PATH"), **Google Chrome** and **Ollama**, and copying your
**`.env`** (API keys) into the folder, double-click **`RUN_ALL.bat`**. It checks and installs everything
(Python environment, packages, Ollama model, keys, input file, self-test) and then shows a menu:
`1` small test (10 products) · `2` **bulk run / continue** · `3` fill templates only · `4` retry not-VERIFIED ·
`5` fresh start (archive) · `6` exit. The input file is set at the top of `RUN_ALL.bat`.
The sections below are the same steps by hand.

## 1. What you need on the server
| Software | Why | Where |
|---|---|---|
| **Windows 10/11 or Windows Server** with a desktop session | Chrome must run visibly (no CAPTCHA solving, no headless) | - |
| **Python 3.11** (tick "Add python.exe to PATH") | runs the program | python.org |
| **Google Chrome** (normal install) | search result pages | google.com/chrome |
| **Ollama** + model `qwen2.5vl:3b` | free local AI (page reading, vision fallback, template filling) | ollama.com |
| Internet, ~5 GB free disk | photos are saved as PNG (~3 MB per product) | - |

ChromeDriver is found automatically (Selenium Manager / undetected-chromedriver). Only if that fails, put a
matching `chromedriver.exe` somewhere and set `CHROMEDRIVER_PATH` in `config.py`.

## 2. Install (once)
Unzip to e.g. `D:\Product_Image_Project`, then in a terminal (cmd or PowerShell):
```
cd D:\Product_Image_Project
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
ollama pull qwen2.5vl:3b
```

## 3. API keys (`.env`) - NOT in the zip (secret)
Copy your own `.env` from the old PC to the project folder, or copy `.env.example` to `.env` and fill it in.
Keys are recognised by their value, in the order written, whatever their name:
- `gsk_...` = Groq keys (used one after another; the next one when a key reaches its daily limit)
- `AIza...` / `AQ....` = Google Gemini keys (used only after every Groq key is used up)

Check them:
```
python -c "import sys; sys.path[:0]=['src','.']; from template_filling import model_providers as M; print('groq', len(M.groq_keys()), 'gemini', len(M.gemini_keys()))"
```

## 4. Check the install (offline, 1 minute)
```
python tests\tests_smoke_offline.py
```
It must end with `SMOKE PASSED`.

## 5. Before the bulk run
- Make sure **Ollama is running** (`ollama list` answers).
- **Turn off sleep / automatic restart** on the server for the run (about 16-25 hours).
- Close Excel files in `output\` during the run.
- Do not use the Chrome window the program opens (it uses its own profile in `cache\chrome_profile`).

## 6. Bulk run
```
cd D:\Product_Image_Project
.venv\Scripts\activate
python src\main.py --input input\DDF_1000_Product_Input_Text_Barcodes.xlsx
```
- The log shows every product: `########## [12/656] RUNNING ... | 2% done | ... | about 15.8 h left`
  and `[12/656] BARCODE ... -> DONE / VERIFIED ... (finished 12 of 656, 2%)`.
  Full log: `output\logs\runs\run_<date_time>.log`.
- **Stop any time with Ctrl+C. Run the same command again: it continues where it stopped** (finished products are skipped).
- Products with no DDF template (label without a template file, clothing, ...) are skipped: `NO_TEMPLATE` in the report.

Small test first (recommended, 10 products, ~15 min):
```
python src\main.py --input input\DDF_1000_Product_Input_Text_Barcodes.xlsx --limit 10
```

## 7. Results (all in `output\`)
| File / folder | What |
|---|---|
| `images\<ITEM>_<BARCODE>\..._01.png, _02 ...` | product photos (VERIFIED / LIKELY); `images\review\` = check by hand |
| `templates\<Template>.xlsx` | the filled DDF templates (written after every product). **Light-red cells** = compulsory values no page of this exact product states - fill by hand |
| `template_review.xlsx` | every template cell: value, source page, evidence, `FILLED BY` (rules / local / groq key N / gemini key N) |
| `product_image_results.xlsx` | image search report: status, links, photos per product |

## 8. After the run
- Templates of products that got no model answer (all Groq/Gemini keys used up for the day) can be completed
  the next day without searching again:
  `python src\fill_templates.py --input input\DDF_1000_Product_Input_Text_Barcodes.xlsx --searched-only`
- Retry products that were not VERIFIED (once): `python src\main.py --input input\DDF_1000_Product_Input_Text_Barcodes.xlsx --redo-unverified`
- Start a fresh report (old output/cache moved to `_archive\`, never deleted): `python tools\archive_run_data.py --full --yes`

## 9. Problems
| Problem | Fix |
|---|---|
| `SMOKE PASSED` missing | `pip install -r requirements.txt` again; Python must be 3.11 |
| Chrome does not start | update Chrome; close other Chrome windows using `cache\chrome_profile` |
| "Ollama not reachable" | start Ollama; `ollama pull qwen2.5vl:3b` |
| Robot check / CAPTCHA in the log | normal: the engine rests and the run continues by itself (never solved) |
| "A run is already active" | another copy is running; or delete `cache\run.lock` if none is |
| Gemini "model not found" | set `GEMINI_MODEL` in `config.py` to a current model (`gemini-3.8-flash` ...) |

More: `README.md` (short) and `docs\README_DETAILED.md` (every file, every setting).
