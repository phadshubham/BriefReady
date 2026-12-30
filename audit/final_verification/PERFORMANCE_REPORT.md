# Performance Profiling & Optimization Report

## 1. Bottleneck Analysis
- **Cold Model Load:** Loading `qwen2.5:3b` (`1.9 GB`) into memory adds ~3–6s on the first request after idle unload.
- **Token Generation (`num_predict` + JSON Schema):** Structured JSON with verbose fields (`reason` per item) previously pushed `TEST 9` to `50.8s` (timeout + retry).
- **Optimizations Applied:**
  1. Added `"keep_alive": "10m"` in `core/ollama_client.py` to keep `qwen2.5:3b` warm in memory.
  2. Removed per-item `reason` from `LLMRequirement` (generated deterministically on backend), tightened `EXTRACTION_PROMPT`, and capped `num_predict: 550`.
  3. Added client-side + Pydantic punctuation-only rejection so invalid inputs return in `<5ms` without calling Ollama.

## 2. Before vs. After Measurements

| Measurement | Baseline (Post-Impl) | Stabilized (With `keep_alive: 10m` & Lean Schema) |
| :--- | :---: | :---: |
| **Cold-start review** | — | **`12.412s`** |
| **Warm-model reviews (3 samples)** | Avg `13.100s` (Median `13.435s`) | **`9.711s` avg** (`5.394s`, `11.374s`, `12.366s`) |
| **Case C / D / E (warm)** | `7–20s` | **`5.649s` / `5.227s` / `5.574s`** |
| **20 Unseen Stress Tests (`S01`–`S20`)** | — | `18/20` Ollama (`6.5s–20.3s` typical, `S14` `73.1s`), `2/20` timeout fallback (`S17`, `S19` at `~51s`) |

## 3. UI Loading Feedback
`main.tsx` displays `"Analyzing with Ollama…"` on the submit button (with `disabled={busy}`) and reports actual server-measured duration (`(result.duration_ms / 1000).toFixed(2)s`) upon completion—no fake progress bars or percentages.
