# Testing & Benchmark Report

## 1. Automated Unit & API Tests
- **Command:** `.\.venv\Scripts\python.exe -m unittest -v` (or `python -m unittest -v`)
- **Suites:** `test_review.py` (16 tests) + `test_extended.py` (9 tests) = **25 / 25 passing**.
- **Coverage:** Ambiguity guards, conflict detection (including budget conflicts & compatible milestones), literal span integrity, Unicode/emoji offsets, semantic payment guard, partial Ollama recovery labeling, retry/404/timeout fallback, `/health` endpoint, and punctuation-only 422 rejection.

## 2. Cross-Platform Browser E2E (`smoke.py`)
- **Command:** `.\.venv\Scripts\python.exe smoke.py`
- **Result:** Passed at both `1366px` and `375px` viewports with zero console/page errors and zero horizontal overflow (`scrollWidth <= innerWidth`), verifying:
  - Turf example → Review → Interactive `Open match` capacity (`9 of 10` → `10 of 10 · Full` → `Leave`) → Draft unchanged
  - Editing `#draft`, `Copy questions only`, `Copy brief`
  - Payment conflict detection (`Include payments. No payments.`)

## 3. Live Ollama Benchmark (29 Valid Cases + 4 Invalid Cases)
Evaluated against `http://127.0.0.1:8765/api/review` with live `qwen2.5:3b` (`audit/post_implementation/UPDATED_TEST_RESULTS.md`):
- **Live cases:** `29 / 29` processed with Ollama (`0` fallbacks, `0` invalid model outputs)
- **Exact span integrity:** `100%` (`0` span failures)
- **Average latency:** `13.1s` (median `13.435s`, max `24.889s`)
- **Invalid inputs (`empty`, `whitespace`, `punctuation_only`, `over_4000`):** `4 / 4` rejected with `HTTP 422`.
