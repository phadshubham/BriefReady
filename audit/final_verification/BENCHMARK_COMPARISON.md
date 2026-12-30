# Independent Benchmark Comparison (`5f4007d` vs. Current)

**Dataset:** `audit/final_verification/frozen_benchmark.json` (`14` cases, `42` expected atomic confirmed requirements, `5` explicit exclusions, `1` conflict).  
**Raw Machine-Readable Results:** `audit/final_verification/benchmark_raw_results.json`.

| Metric | Original `5f4007d` (Worktree) | Current (Before A–E Fix) | Notes |
| :--- | :---: | :---: | :--- |
| **Span integrity (`text[start:end]==quote`)** | `14 / 14` (`100%`) | `14 / 14` (`100%`) | Zero fabricated quotes in both |
| **Atomic confirmed recall (exact item match)** | `12 / 42` (`28.6%`) | **`40 / 42` (`95.2%`)** | `5f4007d` emitted whole sentences and failed Tests 1, 7, 8, 9, 12 |
| **Atomic confirmed recall (sentence-credit)** | `22 / 42` (`52.4%`) | **`40 / 42` (`95.2%`)** | Even crediting whole sentences, `5f4007d` missed 20/42 items |
| **Confirmed false confirmation rate** | `0 / 12` (`0%`) | `0 / 44` (`0%`) | Zero hallucinated or unsupported confirmations |
| **Exclusion handling (`5` expected)** | `3 / 5` (`60%`) | **`5 / 5` (`100%`)** | Fixed `Do not include online payments` & `no account required` |
| **Budget preservation (`2` expected)** | `0 / 2` (`0%`) | **`2 / 2` (`100%`)** | Fixed `₹50,000` (Test 3) & `₹25,000` (Test 10) |
| **Deadline preservation** | `2 / 3` (`66.7%`) | **`3 / 3` (`100%`)** | Added `before Diwali` (Test 9) |
| **Conflict detection (`Test 6`)** | `1 / 1` (`100%`) | `1 / 1` (`100%`) | Preserved both sides as `Unclear` (`p0`) |
| **Average latency** | `3.742s` | `12.931s` | `5f4007d` only returned short sentence lists; current extracts atomic items |

*Post-A–E Stabilization:* Re-running Cases A–E confirmed `8/8` items in Case A (`Website`, `Mobile-friendly`, `Login`, `Product search`, `Order tracking`, `Admin dashboard`, `Customer support`, `Before Diwali`), `shopkeepers accept it` + `Reference app (kinda like Swiggy)` in Case B, `0` conflicts in Case C, `0` ownership questions in Case D, and `Approximate budget (₹50,000, flexible)` in Case E.
