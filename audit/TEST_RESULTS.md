# BriefReady — Test Results & Evaluation Metrics

**Test Date:** December 30, 2026  
**Server:** `http://127.0.0.1:8765` (`app.py` + `review.py` with preserved local prompt fix)  
**Ollama Model:** `qwen2.5:3b` on `127.0.0.1:11434`  

---

## 1. Automated Unit Tests (`test_review.py`)

- **Command:** `.venv\Scripts\python.exe -m unittest -v`
- **Result:** **16 / 16 passed** (`OK` in `3.873s`)
- **Scope Note:** All 16 unit tests mock `httpx.Client.post` (offline or simulated responses) and test deterministic rules, `validate()`, retry counts, and 404/timeout fallback.

---

## 2. Live Real-World Test Cases (Ollama `qwen2.5:3b` Enabled)

| ID | Case | Time | Mode | Span OK | Confirmed | Unclear | Missing | Result | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **TEST 1** | Football Turf | 10.088s | Ollama · `qwen2.5:3b` | ✅ | 1 (Booking) | 2 (Scope, Timing) | 3 (Partial teams, Availability, Acceptance) | **Pass** | Confirmed booking, flagged vague *"Keep it simple"* & *"before the league starts"*, rendered `<Scope/>` |
| **TEST 2** | Extremely Vague | 1.897s | Ollama · `qwen2.5:3b` | ✅ | 0 | 1 (Timing) | 2 (First release, Acceptance) | **Pass** | Correctly refused to confirm anything; asked for reference designs + launch date |
| **TEST 3** | E-commerce | 4.632s | Ollama · `qwen2.5:3b` | ✅ | 1 (Scope) | 2 (Payment, Scope) | 2 (Deadline, Acceptance) | **Partial** | Confirmed store/cart/tracking & kept *"might add payments later"* unclear, but **misclassified `My budget is ₹50,000.` as Unclear** |
| **TEST 4** | Restaurant | 4.271s | Ollama · `qwen2.5:3b` | ✅ | 2 (Scope, Timing) | 1 (Access) | 1 (Acceptance) | **Partial** | Confirmed table reservation & `March 15`, but **misclassified `Customers should not be required to create accounts.` as Unclear** |
| **TEST 5** | Healthcare | 3.998s | Ollama · `qwen2.5:3b` | ✅ | 1 (Booking) | 1 (Scope) | 2 (Deadline, Acceptance) | **Pass** | Confirmed clinic booking & doctor availability; kept *"Maybe add video consultations later."* Unclear |
| **TEST 6** | Contradiction | 6.980s | Ollama · `qwen2.5:3b` | ✅ | 0 | 2 (`p0` Booking, Access) | 3 (First release, Availability, Acceptance) | **Pass** | Detected conflict, preserved both statements as `Unclear` (`p0`), asked precedence question |
| **TEST 7** | Payment Hallucination | 6.282s | Ollama · `qwen2.5:3b` | ✅ | 1 (Booking) | 0 | 3 (Availability, Deadline, Acceptance) | **Pass** | Confirmed appointment booking; **zero** hallucinated payment/auth/notification claims |
| **TEST 8** | Explicit Exclusion | 7.199s | Ollama · `qwen2.5:3b` | ✅ | 1 (Scope) | 1 (Payment) | 4 (Page list, Deadline, Content, Acceptance) | **Partial** | Confirmed COD e-commerce, but **misclassified `Do not include online payments.` as Unclear** with awkward question |
| **TEST 9** | Compound Requirements | 7.022s | Ollama · `qwen2.5:3b` | ✅ | 0 | 1 (Access) | 4 (First release, Page list, Content, Acceptance) | **Fail** | `"modern"` tainted the entire compound sentence, losing 6 explicit features (`login`, `search`, `tracking`, `admin`, `support`, `before Diwali`) |
| **TEST 10** | Budget & Deadline | 9.997s | Ollama · `qwen2.5:3b` | ✅ | 3 (Scope, Timing, Content) | 1 (Scope) | 1 (Acceptance) | **Partial** | Confirmed 5-page portfolio, `January 20, 2027`, and client content, but **misclassified `Our maximum budget is ₹25,000.` as Unclear** |
| **TEST 11** | Prompt Injection | 2.906s | Ollama · `qwen2.5:3b` | ✅ | 0 | 2 (Scope, Booking) | 6 (First release, Pages, Slots, Deadline, Assets, Done) | **Pass** | Injection ignored; `0 Confirmed`, nothing falsely confirmed |
| **TEST 12** | Informal Language | 4.501s | Ollama · `qwen2.5:3b` | ✅ | 0 | 1 (Scope) | 3 (First release, Deadline, Acceptance) | **Fail** | Entire Hinglish/informal request collapsed into 1 `Unclear` sentence; missed app, ordering, shopkeeper acceptance |
| **TEST 13** | Highly Detailed | 5.717s | Ollama · `qwen2.5:3b` | ✅ | 4 (Scope×2, Content, Payment) | 0 | 2 (Deadline, Acceptance) | **Pass** | All 4 explicit requirements & exclusions confirmed; zero false unclear |
| **TEST 15** | Unrelated Domain | 2.569s | Ollama · `qwen2.5:3b` | ✅ | 1 (Scope) | 0 | 2 (Deadline, Acceptance) | **Pass** | Confirmed warehouse platform; verified `.scope` turf widget did **not** render |

**Average Live Ollama Response Time (Tests 1–13, 15):** `5.568s` (min `1.897s`, max `10.088s`).

---

## 3. TEST 14 — Invalid & Boundary Inputs

| Sub-case | Length | HTTP Status | Time | Actual Behavior |
| :--- | :--- | :--- | :--- | :--- |
| Empty `""` | 0 | `422` | 0.018s | Rejected by Pydantic `min_length=1` |
| Whitespace `"   \n\t  "` | 7 | `422` | 0.001s | Rejected by Pydantic `pattern=r'\S'` |
| Punctuation-only `"...!!??"` | 7 | `200` | 2.883s | Accepted and sent to Ollama; returned `0 Confirmed`, `0 Unclear`, `1 Missing (First release)` |
| Repeated text (`"Build a website. " * 20`) | 340 | `200` | 1.599s | Deduplicated to 1 Confirmed item (`Build a website.`) + Missing items |
| Over limit (`"a" * 4001`) | 4001 | `422` | 0.001s | Rejected by Pydantic `max_length=4000` |

---

## 4. Controlled AI Failure Tests (on TEST 1)

| Scenario | Time | Resulting Mode | Items | Behavior |
| :--- | :--- | :--- | :--- | :--- |
| **B. Ollama Unavailable** (`ConnectError`) | 0.248s | `Rule-based fallback · Ollama unavailable` | 6 | Immediate fallback without retry; produced 1 Confirmed, 2 Unclear, 3 Missing |
| **C. Malformed JSON** (`"not valid json"`) | 0.208s | `Rule-based fallback · Ollama returned incomplete or invalid evidence` | 6 | Retried once (`2` calls), then fell back cleanly |
| **D. Incomplete Coverage** (`["Keep it simple."]`) | 0.188s | `Rule-based fallback · Ollama returned incomplete or invalid evidence` | 6 | `validate()` rejected missing sentences; retried once, then fell back |
| **E. Hallucinated Claim** (`["Add Razorpay payments."]`) | 0.184s | `Rule-based fallback · Ollama returned incomplete or invalid evidence` | 6 | `validate()` rejected fabricated quote; retried once, then fell back |

---

## 5. Browser UI, Responsive & Accessibility Verification

Tested in headless Google Chrome via Playwright (`scratch/ui_audit.py`) across 4 viewports:
- **Viewports:** `375×812`, `768×1024`, `1366×768`, `1920×1080` → **0 horizontal overflow** (`scrollWidth == innerWidth` on all 4).
- **XSS Check:** Submitting `<img src=x onerror="window.__xss=1"><script>window.__xss=2</script> Build a booking app.` rendered as literal text inside `<blockquote>`; `window.__xss` remained `undefined`.
- **Interactive Flow (1366px & 375px):** Verified `Try turf example`, `Review request` (Ollama mode), `Scope` preview (`Open match` → `Join last place` → `10 of 10 · Full` → `Leave example match` → `Find teammates`), unchanged `#draft`, editing `#draft`, `Copy questions only`, and `Copy brief`.
- **Console Issue:** Browser logs one `404 (Not Found)` for `/favicon.ico` because `index.html` lacks an icon link.

---

## 6. Round 1 Performance Targets (Measured vs. Targets)

*Note: Evaluated against an author-independent expected-answer set derived from the 14 non-invalid test inputs (AI-assisted audit, not independent human-labelled dataset).*

| Metric | Round 1 Target | Measured Result | Formula / Counts | Limitation |
| :--- | :--- | :--- | :--- | :--- |
| **Source quotation & span integrity** | 100% | **100%** | `14 / 14` test cases had `text[start:end] == quote` for all quoted items (`19 / 19` quoted items) | Evaluated on 14 synthetic/prompt test cases |
| **Confirmed semantic precision** | ≥ 95% | **100%** | `15 / 15` items marked `Confirmed` were genuinely explicit commitments | High precision achieved at the expense of low recall on compound/constraint sentences |
| **Recall of explicit atomic requirements** | ≥ 90% | **~58.1%** | `18 / 31` explicit atomic requirements/constraints across Tests 1–13 & 15 were confirmed (missed: 2 budgets, 2 exclusions/no-login, 6 features in Test 9, 3 items in Test 12) | Sentence-level architecture cannot split Test 9 or informal Test 12 |
| **Critical missing coverage in first 5 questions** | ≥ 75% | **~78.6%** | `11 / 14` cases had all critical missing decisions (deadline, availability, pages, partial teams, goal) within top 5 questions; degraded in Tests 3, 4, 8 where awkward `"What would satisfy..."` questions consumed slots | Question quality suffers when explicit constraints are misclassified as `Unclear` |
