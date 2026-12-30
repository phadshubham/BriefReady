# Ollama Contribution Analysis

**Source Data:** `audit/final_verification/stress_and_contribution_results.json` (`14` frozen cases).

## 1. Why Recovery Was Triggered (~48.3% Previously → Reduced to 4 Spans Across 14 Cases)
- `qwen2.5:3b` occasionally omits short trailing clauses (e.g., `"Keep it simple."`, `"budget thoda tight hai"`, `"jaldi chahiye"`) when extracting from multi-sentence messages.
- Our coverage supplement (`core/review_orchestrator.py`) checks whether any non-background sentence has zero overlap with Ollama's extracted spans and recovers ONLY those uncovered spans deterministically, transparently labeling the run `Ollama AI with rule-based recovery · qwen2.5:3b`.
- Across all `14` frozen cases:
  - **Raw Ollama extracted items:** `48`
  - **Accepted & validated Ollama items:** `51` (including compound split of `modern mobile-friendly website`)
  - **Rejected Ollama items:** `0`
  - **Recovered uncovered spans:** `4` total across the 14 cases
  - **Deterministic-only total items (for comparison):** `64`

## 2. Three-Way Comparison
1. **A. Ollama + Validation Alone:** Accurately handles natural language, informal phrasing, and semantic grouping (`51` valid items, `0` hallucinations), but misses `4` short trailing clauses.
2. **B. Deterministic Alone:** Fast (`<50ms`) and complete on known patterns, but relies on surface syntax and struggles on novel phrasing or unseen domain synonyms.
3. **C. Full Ollama-First Pipeline + Recovery (Production):** Combines Ollama's semantic extraction with `100%` literal span verification and targeted recovery of skipped clauses, achieving **zero fallbacks** on the 14 frozen cases and **90% (`18/20`)** live AI completion on the 20 unseen stress tests.
