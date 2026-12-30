# BriefReady — Feature Matrix

**Status Legend:**
- ✅ Fully implemented and verified
- 🟡 Partially implemented
- ❌ Missing
- 🔴 Broken
- ⚪ Unverified
- 🔵 Planned for Round 3

| Feature | Expected Behavior | Actual Behavior | Status | Evidence / File | Priority | Recommended Fix |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Paste vague client request | Textarea accepts up to 4000 chars, disables submit when empty/whitespace | Works; enforces `maxLength=4000`, disables button on `!input.trim()`, Pydantic rejects empty/whitespace/4001+ with HTTP 422 | ✅ | `main.tsx:41-42`, `app.py:7` | — | Keep as-is; optionally show character-limit error message on 422 |
| Ollama-first AI processing | Every review attempts `qwen2.5:3b` on `127.0.0.1:11434` first | Verified live on 14 test cases (`1.9s–10.1s`); displays `02 / Ollama · qwen2.5:3b · evidence checked` | ✅ | `review.py:36-62`, `main.tsx:43` | — | Add `/health` endpoint and warm-up/caching |
| Rule-based fallback | Transparent fallback when Ollama is offline, 404, times out, or returns invalid output | Verified via controlled mocks (B, C, D, E); clearly displays `Rule-based fallback · <reason>` | ✅ | `review.py:52-62` | — | Surface fallback reason more prominently as a subtle banner |
| Literal evidence validation | Reject fabricated, missing, or duplicate quotes from LLM | `validate()` enforces exact verbatim sentence set match; retries once, then falls back | ✅ | `review.py:27-34`, `test_review.py:22-27` | — | Maintain strict set equality when moving to atomic clauses |
| Semantic evidence validation | Verify quote actually supports paraphrased claim | Not performed beyond sentence-verbatim matching and 1 narrow regex (`artifact`) | 🟡 | `review.py:82-85` | P1 | Add entailment/substring verification if atomic claims are paraphrased |
| Atomic requirement extraction | Split compound sentences into individual atomic features/constraints | Splits only on `[.!?;\n]+[.!?]?`; compound sentences (Test 9) fail as 1 `Unclear` block | 🟡 | `review.py:67`, Test 9 | P0 | Add LLM-assisted atomic clause extraction with verbatim substring spans |
| Confirmed / Unclear / Missing classification | Separate explicit commitments, vague wording, and missing decisions | Works on simple sentences, but `explicit`/vague regexes misclassify budgets (`₹50,000`) and exclusions (`Do not include...`) as `Unclear` | 🔴 | `review.py:76-89`, Tests 3, 4, 8, 10 | P0 | Fix `explicit` and `vague` regexes for budgets, `do not`, and `not required` |
| Original wording & quote offsets | Display original text and store exact 0-based `start`/`end` offsets | `blockquote` shows original; `start`/`end` verified 100% accurate across all 14 live tests, though offsets aren't shown in UI | ✅ | `review.py:74,90`, `main.tsx:44-49` | P2 | Highlight quoted spans inline or display offsets on hover |
| Contradiction detection | Detect conflicting requirements, preserve both, mark `Unclear`, prioritize `p0` | Detects polarity conflicts in `Payment`, `Access`, `Booking` and multi-date `Timing`; misses `Budget` conflicts & flags compatible dates | 🟡 | `review.py:92-99`, Test 6 | P1 | Add `Budget` conflict detection; avoid flagging compatible milestones |
| Dependency & risk analysis | Link requirements via `dependencies`, explain impact, update on changes | Only 2 hardcoded links (`team`, `slots` -> booking IDs); no UI display, no general dependency graph | 🟡 | `review.py:103-109` | P1 | Display dependencies in UI and generalize prerequisite rules (e.g. Payment -> refunds) |
| Interactive scope simulation | Interactive flow comparison for partial teams without editing draft | Works for football turf (`Open match`, `Join last place`, `10 of 10 · Full`, `Leave`), leaves `#draft` untouched; hardcoded to turf only | 🟡 | `Scope.tsx:1-30`, `main.tsx:45` | P2 | Keep turf preview; consider generic workflow preview for booking/e-commerce |
| Prioritized clarification questions | Dynamic, non-redundant questions prioritized by risk/rework | Prioritizes `p0`–`p3` and deduplicates top 5 in brief, but generates generic `"What would satisfy..."` for budgets/exclusions | 🟡 | `review.py:90-128`, `main.tsx:12` | P1 | Improve question templates for budgets, exclusions, and compound scopes |
| Editable project brief & copy | Editable brief, deliverables checklist, copy brief, copy questions only | `#draft` editable, confirm dialog before overwrite, `Copy brief` & `Copy questions only` verified; checklist is plain text, not interactive | 🟡 | `main.tsx:10-37` | P2 | Add interactive checklist toggle or clearer brief section formatting |
| Human decision handling | Record user decisions separately from original evidence (`decision` field) | `Item.decision` exists in schema (`review.py:15`) as `None`, completely unused in backend and UI | ❌ | `review.py:15`, `README.md:30` | P2 | Add optional decision input or clearly mark reserved for Round 3 |
| SQLite persistence | Optional persistence across refreshes | Not implemented; refresh clears all edits (`main.tsx:54`) | ❌ | `README.md:24` | P3 | Optional `localStorage` draft autosave or SQLite in Round 3 |
| Windows E2E test portability | `check.sh` / `smoke.py` runs cleanly | `smoke.py` relies on Linux `@sparticuz/chromium` binary; fails on Windows without system Chrome path | 🔴 | `smoke.py:2` | P1 | Fall back to Playwright/system Chrome when `@sparticuz/chromium` is non-Windows |
| Reply reconciliation | Paste client replies to reconcile conflicts & update brief | Not implemented | 🔵 | `README.md:40` | P3 | Planned Round 3 Feature 1 |
| Linked interactive editing | Editing a requirement updates dependent brief/questions/previews | Not implemented | 🔵 | `README.md:41` | P3 | Planned Round 3 Feature 2 |
| Versioned scope comparison | Save/compare/rollback scope versions | Not implemented | 🔵 | `README.md:42` | P3 | Planned Round 3 Feature 3 |
