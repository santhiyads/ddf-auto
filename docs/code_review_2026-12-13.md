# Code review: 2026-12-13

## What was reviewed
- **Read fully:** the paid-key limit (`usage_ledger.py`), the model calls (`model_providers.py`), the web server and its run (`web_api.py`, `run_service.py`), online answers (`online_answer.py`), the Gemini group call (`batch_fill.py`), the fill flow (`fill_product.py`), the answer checks (`answer_checks.py`) and the cache (`storage/cache.py`).
- **Only skimmed:** the image search modules (`page_scan.py`, `page_images.py`, `verify_image.py`).
- **Changed:** no code.

## Bugs (most serious first)

### 1. A "Men's" page gets a "Women's" Gender accepted. Confirmed by running it.
- **Where:** `src/template_filling/answer_checks.py:216-219`.
- **Problem:** the check asks whether the gender found in the quote appears *inside* the label text, and "men" is inside "women". So a model answer "Women's" with the quote "Men's chronograph watch" is accepted.
- **Run result:** `"Women's" 'men' 'women' True`.
- **Fix:** compare the whole gender (men / women / unisex) of the label with the quote's, not a part of the text. Add a smoke-test case.

### 2. The ₹150 limit check leaves out Google Search tokens
- **Where:** `src/template_filling/online_answer.py:237` (`ask_gemini_online`).
- **Problem:** the worst-case estimate counts the prompt, the answer and the searches. Google also bills the search results it adds to the prompt (`toolUsePromptTokenCount`), often thousands of tokens.
- **Effect:** one online call can pass the limit by that amount.
- **Fix:** add a config setting for the worst-case search tokens to the estimate of online paid calls.

### 3. Two programs can write the spend file at the same time
- **Where:** `usage_ledger.record` / `check_budget`, `cache/api_spend.json`.
- **Problem:** in a web run, the server (`run_service._run` → `fill`) and the child process `main.py` can both make model calls. Each one reads the file, adds its cost and writes it back, so one write can wipe out the other.
- **Effect:** spend is under-counted and the hard limit gets weaker.
- **Same problem:** `online_answer.save_headquarters` (`data/brand_headquarters.json`).
- **Fix:** a file lock (`msvcrt.locking` on a `.lock` file) around read + add + write.

### 4. In online Gemini, one bad key stops the whole group
- **Where:** `online_answer.ask_gemini_online:242-246`.
- **Problem 1:** only a 429 moves on to the next key. A 400 or 403 from a free key raises at `raise_for_status`, so the paid key is never tried.
- **Problem 2:** a short per-minute 429 on the paid key counts as "refused", and the whole run switches to Groq.
- **Fix:**
  - a 400/401/403 marks that key and goes on;
  - a 429 on the paid key waits once (as `ask_gemini` does);
  - once a free key has refused Google Search, the other free keys are skipped (they all have quota 0).

### 5. The headquarters check is too loose for two-word brands
- **Where:** `online_answer.use_headquarters:372`.
- **Problem:** only the brand's first word is required: "TOM" (Tom Ford), "LA" (La Prairie), "THE". Another company's page that says "headquartered in …" can be saved in `brand_headquarters.json` and then used for every product of that brand.
- **Crash:** `.split()[0]` fails (IndexError) when the brand folds to empty.
- **Fix:** require all brand words longer than 2 letters, and guard the empty case.

### 6. A number from "5.5 cm" can be accepted as "5"
- **Where:** `answer_checks._accept_number:246`.
- **Problem:** the pattern `(?!\d)` lets "5" match before ".5".
- **Fix:** `(?![.,]?\d)`, plus a smoke-test case.

## Smaller points
- **Offline re-fill can write to the real cache.** `storage/cache.py:30`, `def __init__(self, path=config.DB_PATH)`: the path is fixed when the module is imported. Following the offline re-fill recipe after importing `storage.cache` writes to the real `cache.sqlite`. Fix: `path=None` → `Path(config.DB_PATH)` at call time.
- **Some paid requests go unrecorded.** A paid request that times out or gets 500/503 may still be billed by Google but is not counted. The amount is small; at least log it.
- **Stop leaves Chrome running.** `RunJob.stop` → `process.terminate()` ends `main.py` on Windows but not its Chrome / chromedriver, which keep holding the profile. Fix: `taskkill /T /PID`.
- **Uploads can be replaced mid-run.** `run_service.save_upload` overwrites an earlier upload with the same name, even while a run reads it. Fix: add a time stamp to the name.

## What is solid
- **Run lock:** O_EXCL plus stale-process takeover.
- **Safe writes:** saved pages and product info are written atomically, so never half-written.
- **Upload and download safety:** uploads stay inside `input/uploads` (`is_relative_to`), and only this run's output files can be downloaded.
- **Local only:** the server binds 127.0.0.1.
- **Limit check:** the budget is checked before every paid request.
- **Keys:** no key values in the logs.
- **Answer shapes:** every model answer passes a Pydantic shape check.
- **Gemini group call:** retried in halves when the answer is cut off.
- **Saved answers:** keyed on the prompt, so a re-run costs nothing.

## Suggested fix order (one commit + tag each)
1. Gender check (#1), with a test.
2. Paid limit: search tokens (#2) and a file lock (#3).
3. Online key handling (#4).
4. Headquarters brand words (#5) and the number pattern (#6), with tests.
5. The smaller points.

Only #1 and #6 touch Watches, and both make the checks stricter. Re-check the 58 delivered watches before and after with `tools\prompt_quality.py --replay --delivered`.

## Verification
- `python tests\tests_smoke_offline.py` must end with "SMOKE PASSED" after each step.
- New smoke assertions for #1, #5 and #6.

## Status (2026-12-14)
- **Fixed:**
  - Bug 1 (Gender check), v0.58.
  - Bugs 2–6, v0.60:
    - search tokens counted in the paid limit (`ONLINE_TOOL_TOKENS_WORST`);
    - spend and headquarters files locked (`usage_ledger.file_lock`);
    - online Gemini goes on past a refused key;
    - the headquarters sentence must name the whole brand;
    - "5" is no longer taken from "5.5".
- **Checked:** the saved watch answers re-check identically before and after.
- **Still open:** the smaller points (cache path at import, unrecorded failed paid requests, Chrome left running after Stop, same-name uploads).
