# BriefReady — Updated Round 2 Estimated Scorecard

> **Disclaimer:** Conservative internal estimate against the official CodeOfDuty Round 2 rubric (100 marks), **not** an official score.

| Criterion | Max | Baseline | Updated | Evidence & Remaining Deductions |
| :--- | :---: | :---: | :---: | :--- |
| **1. Core workflow runs end to end** | 30 | 22 | **27 / 30** | Atomic extraction, budgets, exclusions, human decision controls, interactive checklist, `.md`/`.txt` export, and copy all verified end-to-end. `-3` for occasional uncovered-span recovery (`8/14` original cases) and `~13s` average latency. |
| **2. Technical depth and reliability** | 25 | 15 | **21 / 25** | Modular `core/` architecture, semantic + literal validation, budget/date conflict rules, `/health`, `25/25` unit tests, `29/29` live Ollama pass (`0` fallbacks). `-4` because external judge hosting still requires a >=4 GB RAM VM or tunnel for live Ollama. |
| **3. Progress against original plan** | 20 | 11 | **16 / 20** | Delivered atomic extraction, multi-domain dependencies, human review foundation, and 2 interactive scope previews. `-4` for no SQLite persistence (intentionally deferred) and occasional `qwen2.5:3b` category drift (`Content` instead of `Feature`). |
| **4. The three improvements named** | 15 | 11 | **13 / 15** | Round 3 roadmap preserved cleanly (`ROUND_3_ROADMAP.md`), with `Item.decision`, `dependencies`, and `origin` foundations live in the UI. `-2` pending Round 3 execution. |
| **5. Usability so far** | 10 | 8 | **9 / 10** | Polished SaaS UI, filter tabs, clickable quote highlighting, clear AI/recovery/fallback status, interactive scope previews, zero overflow at 375–1920px, zero console errors. `-1` for minor mobile scroll length when many cards are shown. |
| **TOTAL** | **100** | **67** | **86 / 100** | **Strong Round 3 Contender** (once live demo URL & submission PDF are finalized). |
