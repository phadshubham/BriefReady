# BriefReady — Comprehensive Project Audit

**Team:** InnovateX (`Shubham Phad`, `Jeevesh Pandey`, `Aayush Dalvi`)  
**Track:** We Code Coders — CodeOfDuty (Agentic AI Engineering, Round 2 — The Build)  
**Audit Date:** December 30, 2026  
**Audited Commit:** `5f4007d` (+ preserved local prompt fix in `review.py`)  

---

## 1. Executive Summary

BriefReady is a **clean, working, local-first MVP** that turns a pasted client message into an evidence-backed scope review (`Confirmed`, `Unclear`, `Missing`), an editable project brief, prioritized clarification questions, and an interactive football-turf scope comparison widget.

However, a rigorous architectural and functional audit reveals a significant gap between the **Round 1 promise** (an Agentic AI system performing atomic requirement extraction, cross-domain dependency/risk analysis, and interactive scope simulation) and the **current Round 2 build**:

- **AI & Extraction:** Ollama (`qwen2.5:3b`) is genuinely called first on every request (`review.py:36-62`), and strict literal validation (`validate()`) blocks fabricated or missing sentences. However, the system only classifies **whole sentences** (`re.finditer(r'[^.!?;\n]+[.!?]?', text)`) rather than extracting **atomic requirements**, and a conservative regex layer (`review.py:76-89`) frequently overrides valid constraints (budgets, negative requirements like *"Do not include online payments"*, and compound sentences containing *"modern"*) into `Unclear`.
- **Agentic Depth:** The application is **LLM-assisted**, not genuinely agentic. There is no multi-step agent loop, no tool calling, no state persistence, and `Item.decision` (`review.py:15`) is permanently `null`.
- **Interactive Scope Preview:** `Scope.tsx` is genuinely interactive and safely isolated from `#draft`, but it is **100% hardcoded for the football turf domain** and does not generalize to other industries.
- **Deployment Readiness:** Because the backend calls `http://127.0.0.1:11434/api/chat` (`review.py:48`), external hackathon judges cannot get live AI inference from a standard cloud deployment without a hosted/tunneled LLM endpoint or local Ollama setup.

---

## 2. External Document Verification & Limitations

- **Official Problem Statement** (`docs.google.com/document/d/1eaj1BcBkqxv03VBtTcBCkiPiOsy82leh`): **Accessible and verified** (7,811 chars). Core mandate: paste a request, separate `Confirmed`, `Unclear`, and `Missing` with supporting quotes, avoid presenting assumptions as facts, generate an editable brief + deliverables checklist + prioritized questions, and support copy. No external integrations are required by the problem statement.
- **Round 1 Final Proposal PDF** (`drive.google.com/file/d/1gOykLtmh8UgFITi21pR62qXoid17TDxA`): **Not directly downloadable as raw PDF** without interactive Google Drive confirmation; Round 1 requirements and targets from the prompt and `README.md` were used instead.
- **Official Event Page** (`wecodecoders.in/events/codeofduty`): Reachable (`HTTP 200`).

---

## 3. Actual vs. Intended Technology Stack

| Layer | Intended Stack | Actual Implementation | Deviations / Notes |
| :--- | :--- | :--- | :--- |
| **Frontend** | React, TypeScript, responsive components | React `19.3.1`, TypeScript `7.1.2`, `esbuild` bundle (`dist/main.js`, 223.6 KB), `main.tsx`, `Scope.tsx`, `style.css` | Very lean (3 files, ~123 lines total). No routing, no state library, no interactive checklist checkboxes (plain text in `<textarea>`). |
| **Backend** | Python, FastAPI, Pydantic, REST APIs | Python `3.13.9` (tested; `README` targets `3.12`), FastAPI `0.141.1`, Pydantic `2.13.4`, Uvicorn `0.52.1` | Single endpoint `POST /api/review` (`app.py:10-12`) + static file mount (`app.py:14`). No `/health` endpoint. |
| **AI Engine** | Ollama (`qwen2.5:3b`), structured JSON, evidence extraction, rule fallback | `httpx` sync POST to `127.0.0.1:11434/api/chat` with `format=Extraction.model_json_schema()`, `temperature=0`, 1 retry, 20s timeout | Classifies whole sentences into `confirmed`/`unclear` rather than extracting atomic requirements. |
| **Additional** | Dependency analysis, conflict detection, scope simulation, human decisions, SQLite, unit + E2E tests | Hardcoded topic conflicts (`review.py:92-99`), 2 hardcoded `dependencies` links (`team`, `slots`), turf-only `Scope.tsx`, `test_review.py` (16 unit tests), `smoke.py` | No SQLite persistence; `Item.decision` unused (`null`); `smoke.py` uses `@sparticuz/chromium` (Linux-only binary, fails on Windows without adjustment). |

---

## 4. Architecture & Code Quality Assessment (Applying Installed Skills)

- **FastAPI & Pydantic (`fastapi` skill):** `app.py` cleanly validates `Request.text` (`min_length=1, max_length=4000, pattern=r'\S'`) and returns typed `Review`. Missing: `/health` endpoint (to check Ollama availability without running inference), structured logging, and `async` endpoint/client (currently sync `httpx.Client` blocks a worker thread for 2–10s per request).
- **TypeScript (`typescript-advanced-types` skill):** `tsc --strict --noEmit` passes with 0 errors. `Item` and `Review` types in `main.tsx:5-6` match `review.py:6-20`, though they are manually duplicated rather than generated from OpenAPI.
- **UI/UX & Web Design (`web-design-guidelines`, `frontend-design`, `accessibility` skills):**
  - **Strengths:** Cohesive editorial aesthetic, zero horizontal overflow across `375×812`, `768×1024`, `1366×768`, and `1920×1080`, clean `H1→H4` heading hierarchy, semantic landmarks (`header`, `main`, `nav`, `aside`, `footer`), explicit `<label for>` bindings, `aria-pressed` & `aria-live="polite"` in `Scope.tsx`, and XSS-safe React text rendering.
  - **Weaknesses:** `/favicon.ico` returns `404` in browser console; `.link` buttons (`Try turf example`, `Copy questions only`) have small vertical padding (`6px 0`, below 44px touch target guidance); evidence cards omit `start`/`end` character offsets, `dependencies`, and per-item `question` details; checklist items in `#draft` are non-interactive text; global `strong` selector in `style.css:23` couples badge styling to an HTML tag.
- **Code Quality (`code-review-and-quality` skill):** Concise and readable, but `review.py:67-130` mixes sentence splitting, regex heuristics, conflict detection, missing-decision rules, and question rewriting into a single 65-line function (`review()`).

---

## 5. Overall Verdict

BriefReady **passes the core Round 2 functional baseline** with a genuine local Ollama integration and strong literal anti-hallucination guardrails. However, to maximize Round 3 qualification, the team must fix **false-unclear regex bugs on budgets/exclusions**, add **atomic clause extraction for compound sentences**, surface **dependencies/questions/human decisions in the UI**, and solve **judge-accessible Ollama hosting**.
