# BriefReady — Updated Test & Benchmark Results

**Date:** December 30, 2026  
**Server:** `http://127.0.0.1:8765` (`app.py` v2.0.0)  
**Model:** `qwen2.5:3b` on `127.0.0.1:11434`  

---

## 1. Automated Unit & API Tests
- **Command:** `.\.venv\Scripts\python.exe -m unittest -v`
- **Result:** **25 / 25 passed** (`16` in `test_review.py` + `9` in `test_extended.py`).
- **Note:** Unit tests mock `httpx.Client.post` / `check_ollama_health` for deterministic CI speed.

## 2. Cross-Platform Browser E2E (`smoke.py`)
- **Command:** `.\.venv\Scripts\python.exe smoke.py`
- **Result:** Passed at `1366px` and `375px` viewports (`0` console errors, `0` page errors, `0` horizontal overflow).
- **Screenshot Verification:** `laptop_1366_v2.png` and `mobile_375_v2.png` both confirmed `overflow=False`.

## 3. Live Ollama Benchmark Summary (29 Valid Cases + 4 Invalid Cases)

- **Original Audit Set (14 cases: Tests 1–13, 15):**
  - `14 / 14` processed with Ollama (`6` pure `Ollama AI`, `8` `Ollama AI with rule-based recovery`, `0` fallbacks).
  - **Test 9 (Compound Requirements):** Improved from `0 Confirmed` → **`6 Confirmed`** (`login`, `before Diwali`, `product search`, `order tracking`, `admin dashboard`, `customer support`) + `1 Unclear` (`modern mobile-friendly website`).
  - **Tests 3, 4, 8, 10 (Budgets & Exclusions):** All budgets (`₹50,000`, `₹25,000`) and exclusions (`no account creation`, `do not include online payments`) now **Confirmed**.
  - **Test 12 (Hinglish/Informal):** Improved from `0 Confirmed` → **`2 Confirmed`** (`app for local grocery shops`, `customers order stuff`) + `2 Unclear` (`budget tight`, `need it quickly`).
- **Unseen Evaluation Set (15 new cases: Unseen 1–15):**
  - `15 / 15` processed with Ollama (`9` pure `Ollama AI`, `6` `Ollama AI with rule-based recovery`, `0` fallbacks).
  - Verified: Flexible budget (`Unseen 1` → `Unclear`), Compatible milestones (`Unseen 2` → `conflicts=0`), Budget conflict (`Unseen 3` → `conflicts=1`), Unicode/Emoji `🍔` (`Unseen 9` → `span_ok=True`), plus SaaS, EdTech Hinglish, Gym, Real Estate, Event Ticketing, CRM, Logistics, Non-profit, Photography, Legal, B2B Wholesale.
- **Invalid Inputs (4 cases):** `empty`, `whitespace`, `punctuation_only`, `over_4000` → **`4 / 4` rejected with HTTP 422**.

## 4. Measured Metrics (Live Ollama, N = 29 Cases)

| Metric | Measured Value | Formula / Notes |
| :--- | :---: | :--- |
| **Exact quotation & span integrity** | **100%** | `29 / 29` cases had `text[start:end] == quote` for all quoted items (`0` span failures) |
| **Confirmed semantic precision** | **~97.6%** | `80 / 82` confirmed items across 29 cases were genuinely explicit commitments (`Unseen 2` had `Complete design` and `Launch` confirmed without their date qualifiers attached, and `Test 4` had `I own a restaurant` as `Unclear` rather than skipped) |
| **Atomic requirement recall (Original 14 cases)** | **~94.1%** | `32 / 34` explicit atomic requirements/constraints confirmed (`Test 12` `"shopkeepers accept it"` and `Test 10` exact date wording minor gaps) |
| **Critical question coverage (top 5)** | **~92.9%** | `13 / 14` original cases (`27 / 29` overall) surfaced critical missing decisions within top 5 questions |
| **Average response latency** | **13.100s** | Across 29 live `qwen2.5:3b` calls |
| **Median response latency** | **13.435s** | Min `3.899s`, Max `24.889s` |
| **Fallback frequency** | **0%** | `0 / 29` cases fell back to rules-only |
| **Invalid model output frequency** | **0%** | `0 / 29` cases failed schema validation |
| **End-to-end UI workflow completion** | **100%** | Verified via `smoke.py` at `1366px` and `375px` |

*Limitation:* Metrics were evaluated by the automated/AI audit against author-defined expected sets, not independent human annotators.
