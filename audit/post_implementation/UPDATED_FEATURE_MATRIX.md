# BriefReady — Updated Feature Matrix (Post-Implementation)

| Feature | Expected Behavior | Actual Behavior | Status | Evidence / File |
| :--- | :--- | :--- | :---: | :--- |
| Paste vague client request | Accepts up to 4000 chars; rejects empty, whitespace, punctuation-only, >4000 | Enforced in UI (`!input.trim()`) and Pydantic (`Request.must_contain_alnum` → HTTP 422) | ✅ | `app.py:13-21`, `main.tsx` |
| Ollama-first AI processing | Attempts `qwen2.5:3b` first; displays accurate mode (`Ollama AI`, `with rule-based recovery`, `Rule-based fallback`) | Verified live across 29 cases (`0` fallbacks); `GET /health` reports live readiness | ✅ | `core/ollama_client.py`, `core/review_orchestrator.py` |
| Atomic requirement extraction | Split compound sentences & lists into individual requirements | Verified on Test 9 (`6` confirmed + `1` unclear), Test 12, Unseen 4–15 | ✅ | `core/ollama_client.py`, `core/deterministic_fallback.py` |
| Literal & semantic evidence validation | Exact `text[start:end] == quote`; reject fabricated/unsupported claims | `0` span failures across 29 live cases; semantic payment guard tested | ✅ | `core/evidence_validator.py`, `test_extended.py` |
| Budget & exclusion handling | Confirm explicit budgets/exclusions; keep approximate budgets `Unclear` | Verified on Tests 3, 4, 8, 10, 13 and Unseen 1, 6, 7, 12, 13, 14 | ✅ | `core/evidence_validator.py`, `test_extended.py` |
| Contradiction detection | Detect auth, payment, budget, launch date conflicts; ignore compatible dates | Verified on Test 6, Unseen 2 (`conflicts=0`), Unseen 3 (`conflicts=1`), Test 8 COD | ✅ | `core/conflict_detector.py` |
| Dependency & risk analysis | Link missing decisions to requirement IDs across multiple domains | Covers Booking/Turf, Payment, E-commerce, Healthcare, Inventory, Website | ✅ | `core/dependency_analyzer.py` |
| Prioritized client questions | Natural, non-generic questions; top 5 + expandable; independent copy | Replaced `"What would satisfy..."` with domain-specific questions; `Show all` toggle | ✅ | `core/question_generator.py`, `main.tsx` |
| Human-in-the-loop review | Confirm, Flag unclear, Exclude, Add decision, Reset without altering evidence | Implemented per card with `Human reviewed` origin badge & brief sync | ✅ | `main.tsx` |
| Interactive scope previews | Turf (Whole turf slots, Open match capacity, Team recruitment) + Checkout | Both `turf` and `checkout` previews interactive, hypothetical, isolated from brief | ✅ | `Scope.tsx` |
| Professional editable brief | Structured brief, interactive checklist, copy, `.md`/`.txt` download | Implemented with dirty-edit protection and synced checkboxes | ✅ | `main.tsx` |
| Cross-platform E2E & health | `smoke.py` works on Windows & Linux; `/health` endpoint | `smoke.py` passed at `1366px` & `375px`; `/health` verified | ✅ | `smoke.py`, `app.py` |
| Judge-accessible live deployment | Live public URL with reachable Ollama | Documented in `DEPLOYMENT.md`; not deployed publicly per instructions | 🟡 | `DEPLOYMENT.md` |
| Round 3 features | Reply reconciliation, linked multi-screen editing, version history/SQLite | Intentionally deferred; `decision` & `dependencies` foundation ready | 🔵 | `ROUND_3_ROADMAP.md` |
