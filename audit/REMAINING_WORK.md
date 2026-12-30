# BriefReady — Prioritized Remaining Work Backlog

Priorities: **P0** (Critical blockers), **P1** (High-impact improvements), **P2** (Product/UX polish), **P3** (Round 3 scope).

---

### P0-1: Fix False-Unclear Classification on Budgets & Exclusions
- **Problem:** Explicit budgets (`"My budget is ₹50,000."`, `"Our maximum budget is ₹25,000."`) and explicit negative constraints (`"Do not include online payments."`, `"Customers should not be required to create accounts."`) are marked `Unclear` (Tests 3, 4, 8, 10).
- **Recommended Implementation:** Update `explicit` in `review.py:78` to recognize budget patterns (`\b(budget|cost|price)\b|[₹$€]\s*\d+`) and negative requirements (`\b(do not|don't|don’t|no .+ required|not required)\b`), and stop `\bshould\b` from tainting explicit negative requirements (`should not be required`).
- **Relevant Files:** `review.py`, `test_review.py`
- **Assigned Team Member:** Shubham Phad
- **Estimated Effort:** 2 hours
- **Dependencies:** None
- **Acceptance Criteria:** Tests 3, 4, 8, and 10 classify budgets and exclusions as `Confirmed` with clean brief entries; all 16+ unit tests pass.
- **Expected Judging Impact:** High (+4 marks in Core Workflow).

### P0-2: Add Atomic Clause Extraction for Compound Sentences
- **Problem:** A single vague word (`"modern"` in Test 9) taints an entire compound sentence, losing 6 explicit features (`login`, `search`, `tracking`, `admin`, `support`, `before Diwali`).
- **Recommended Implementation:** Allow `consult()` (or a pre-split clause step) to extract atomic requirements as verbatim substrings/clauses with verified `text.find()` offsets, keeping `"modern"` `Unclear` while confirming explicit features (`login`, `product search`, `order tracking`, `admin dashboard`).
- **Relevant Files:** `review.py`, `test_review.py`
- **Assigned Team Member:** Shubham Phad
- **Estimated Effort:** 4–6 hours
- **Dependencies:** P0-1
- **Acceptance Criteria:** Test 9 confirms explicit features & relative deadline while isolating `"modern"` as `Unclear`; 100% span integrity (`text[start:end] == quote`) preserved.
- **Expected Judging Impact:** Very High (+5 marks in Core Workflow & Technical Depth).

### P0-3: Judge-Accessible Live AI Deployment Path
- **Problem:** `review.py:48` hardcodes `http://127.0.0.1:11434/api/chat`. Judges opening a hosted URL cannot reach a developer's localhost Ollama.
- **Recommended Implementation:** Make `OLLAMA_BASE_URL` configurable via env var, add `GET /health` checking Ollama reachability + model availability, and host backend + Ollama together on a free/owned VM or expose via a persistent tunnel during judging (see `DEPLOYMENT_READINESS.md`).
- **Relevant Files:** `review.py`, `app.py`, `README.md`
- **Assigned Team Member:** Aayush Dalvi & Shubham Phad
- **Estimated Effort:** 3–4 hours
- **Dependencies:** None
- **Acceptance Criteria:** External judge URL runs live `qwen2.5:3b` inference (`Ollama · qwen2.5:3b · evidence checked`) without local installation.
- **Expected Judging Impact:** Critical (prevents fallback-only judging).

---

### P1-1: Budget Conflict Detection & Smarter Timing Conflict Rules
- **Problem:** Contradictory budgets (`₹20,000` vs `₹50,000`) are undetected; compatible timing statements with digits/weekdays are falsely flagged as conflicts.
- **Recommended Implementation:** Add `Budget` to `topics` in `review.py` with numeric value comparison; only flag `Timing` conflicts when statements express incompatible deadlines rather than any 2 dates.
- **Relevant Files:** `review.py`, `test_review.py`
- **Assigned Team Member:** Aayush Dalvi
- **Estimated Effort:** 2–3 hours
- **Dependencies:** P0-1
- **Acceptance Criteria:** Budget contradictions flag `p0` conflict; compatible milestone dates stay `Confirmed`.
- **Expected Judging Impact:** Medium-High (+3 marks in Technical Depth).

### P1-2: Surface Questions, Dependencies & Offsets in Evidence Cards
- **Problem:** `main.tsx:48` only renders `category`, `claim`, and `quote` — hiding `question`, `dependencies`, and `start..end` offsets.
- **Recommended Implementation:** Show linked `question` under `Unclear`/`Missing` cards, display dependency badges (e.g., `Depends on: Booking`), and add a subtle span badge/highlight.
- **Relevant Files:** `main.tsx`, `style.css`
- **Assigned Team Member:** Jeevesh Pandey
- **Estimated Effort:** 2–3 hours
- **Dependencies:** None
- **Acceptance Criteria:** Users see why each `Missing`/`Unclear` item matters and which confirmed item it depends on.
- **Expected Judging Impact:** Medium-High (+3 marks in Usability & Technical Depth).

### P1-3: Cross-Platform `smoke.py` E2E Runner
- **Problem:** `smoke.py:2` relies on `@sparticuz/chromium` (Linux-only binary), failing on Windows.
- **Recommended Implementation:** Check `os.name == "nt"` or fall back to Playwright's bundled Chromium / system Chrome when `@sparticuz/chromium` is unavailable.
- **Relevant Files:** `smoke.py`
- **Assigned Team Member:** Aayush Dalvi
- **Estimated Effort:** 1 hour
- **Dependencies:** None
- **Acceptance Criteria:** `python smoke.py` passes on both Windows and Linux.
- **Expected Judging Impact:** Medium (reproducible testing evidence).

---

### P2-1: Interactive Deliverables Checklist, Favicon & Touch Targets
- **Problem:** Checklist markers (`[ ]`) in `#draft` are plain text; `/favicon.ico` returns 404; `.link` buttons have <44px touch height.
- **Recommended Implementation:** Add `<link rel="icon" href="data:,">` in `index.html`, increase `.link` padding/min-height to `44px` on touch devices, and add clickable checklist toggles or sync with `#draft`.
- **Relevant Files:** `index.html`, `main.tsx`, `style.css`
- **Assigned Team Member:** Jeevesh Pandey
- **Estimated Effort:** 2 hours
- **Dependencies:** None
- **Acceptance Criteria:** Zero console 404s; WCAG 2.2 target size met; interactive checklist works.

### P2-2: Generalized Scope Simulation & Punctuation Guard
- **Problem:** `Scope.tsx` only triggers for football turf; punctuation-only input (`"...!!??"`) wastes a 2.9s Ollama call.
- **Recommended Implementation:** Skip `consult()` when `spans` contain no alphanumeric characters; optionally add a second lightweight comparison preset (e.g., Guest vs Account checkout for Booking/E-commerce).
- **Relevant Files:** `review.py`, `Scope.tsx`, `main.tsx`
- **Assigned Team Member:** Jeevesh Pandey & Shubham Phad
- **Estimated Effort:** 3 hours
- **Dependencies:** P0-2

---

### P3 (Round 3 Scope — Defer Until After Round 2)
1. **Intelligent Client Reply Reconciliation** (paste client answers, match to `Missing`/`Unclear`, detect conflicts, approve updates).
2. **Linked Interactive Requirement Editing** (changing a requirement updates dependent questions, previews, and brief).
3. **Versioned Scope Comparison & SQLite Persistence** (save/compare/rollback versions).
