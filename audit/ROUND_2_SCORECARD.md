# BriefReady — Round 2 Estimated Internal Scorecard

> **Disclaimer:** This is a **strict, conservative internal estimate** against the official Round 2 judging rubric (100 marks), **not** an official hackathon score.

| Criterion | Max Marks | Estimated Score | Key Evidence | Deductions & Gaps |
| :--- | :---: | :---: | :--- | :--- |
| **1. Core workflow runs end to end** | 30 | **22 / 30** | Paste → Review → Confirmed/Unclear/Missing → Editable Brief → Copy Brief & Copy Questions Only all work end-to-end in Chrome (`1366px` & `375px`) with live `qwen2.5:3b`. | `-4` for compound sentences & explicit budgets/exclusions collapsing into `Unclear` (Tests 3, 4, 8, 9, 10, 12); `-2` for non-interactive text checklist; `-2` for unused `decision` & `dependencies` in UI. |
| **2. Technical depth and reliability** | 25 | **15 / 25** | Genuine Ollama structured JSON + strict `validate()` + retry + explicit rule-based fallback; 16/16 unit tests pass; 100% span integrity; XSS-safe. | `-4` because extraction is sentence-level + regex rather than atomic semantic extraction; `-3` because `Scope.tsx` is hardcoded to football turf only; `-3` because live AI fails on a standard cloud deploy without hosted/tunneled Ollama. |
| **3. Progress against the original plan** | 20 | **11 / 20** | Core brief review, conflict detection, turf comparison, and anti-hallucination guardrails are built. | `-5` for missing atomic extraction, budget/numeric conflict detection, and generalized dependency/risk graph; `-4` for missing human decision handling (`Item.decision=None`) and optional persistence. |
| **4. The three improvements named** | 15 | **11 / 15** | Three Round 3 improvements are clearly defined in `README.md:39-42` (Reply Reconciliation, Linked Interactive Editing, Versioned Scope Comparison) and map cleanly to the architecture. | `-4` because `Item.decision` and `dependencies` aren't yet surfaced in the UI to show the foundation is ready for Round 3. |
| **5. Usability so far** | 10 | **8 / 10** | Clean editorial UI, clear Confirmed/Unclear/Missing separation, zero horizontal overflow across 375–1920px, clear Ollama/fallback mode label, good landmarks & labels. | `-1` for `/favicon.ico` 404 & small `.link` touch targets; `-1` for not showing per-item questions/dependencies alongside evidence cards and awkward `"What would satisfy..."` questions. |
| **TOTAL** | **100** | **67 / 100** | **Borderline / Competitive MVP** | Needs P0/P1 fixes + judge-accessible deployment to reliably clear Round 2 cutoffs. |

---

## Round 3 Readiness Assessment

- **Current Verdict:** **Not yet safely Round 3 ready** as-is, though the foundation is solid and clean.
- **Why:** If a judge pastes a compound prompt (like **Test 9**) or an e-commerce prompt with a budget (**Test 3**), seeing `0 Confirmed` or `"My budget is ₹50,000"` marked `Unclear` will immediately hurt **Core Workflow (30)** and **Technical Depth (25)**. Furthermore, without a judge-accessible Ollama endpoint, a hosted demo would silently fall back to rules (`Rule-based fallback · Ollama unavailable`), which weakens **Technical Depth**.
- **Highest-Leverage Mark Recovery (+15 to +20 marks):**
  1. Fix `explicit`/`vague` rules for budgets & exclusions + add atomic clause splitting for compound sentences (**+6–8 marks**).
  2. Surface `question`, `dependencies`, and interactive checklist/decision controls in the UI (**+4–5 marks**).
  3. Provide a judge-accessible live AI demo URL (e.g., tunnel/VM with Ollama + `qwen2.5:3b` or configurable OpenAI-compatible/Ollama endpoint) + `/health` check (**+5–6 marks**).
