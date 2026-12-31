# BriefReady

**Evidence-backed project brief review for freelancers and small software teams.**

**Team InnovateX** · CodeOfDuty — Agentic AI Engineering (Round 2: The Build)

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.141-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19.3-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-Strict-3178C6?logo=typescript&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-qwen2.5%3A3b-163933)

---

## 1. Project Overview

BriefReady transforms informal, ambiguous client messages (from WhatsApp, email, or chat) into structured, evidence-backed, and editable project briefs. Instead of guessing missing details or silently turning vague adjectives into commitments, BriefReady separates **Confirmed** requirements, **Unclear** wording, and **Missing** decisions—each linked to verbatim client quotations, prioritized clarification questions, and human-in-the-loop review controls.

## 2. The Problem

Freelancers and small agencies routinely receive unstructured requests such as *"I run a football turf. I want people to book games online, even if they don't have a full team. Keep it simple. We need it before the league starts."*

Making silent assumptions about unstated details leads to:
- **Scope creep** and unbudgeted features
- **Incorrect cost and timeline estimates**
- **Unclear client vs. builder responsibilities**
- **Missed deadlines** and unnecessary redevelopment
- **Disputes over deliverables** at sign-off

## 3. Our Solution

BriefReady provides a local-first, zero-signup workspace where a developer pastes a raw client message and receives:
1. **Atomic Requirement Extraction** powered by local Ollama (`qwen2.5:3b`) with deterministic requirement-level recovery.
2. **Verbatim Evidence & Span Verification** ensuring every client-derived item maps to an exact substring (`original_text[start:end] == quote`).
3. **Human-in-the-Loop Controls** to confirm, include, exclude, flag unclear, or record decisions without altering immutable client evidence.
4. **Prioritized Clarification Questions** deduplicated by underlying decision intent (`P0` conflicts through `P3` optional preferences).
5. **Interactive Hypothetical Scope Previews** for ambiguous workflows (football turf partial-team booking and e-commerce checkout), strictly isolated from confirmed scope.
6. **Editable Client-Ready Brief** with interactive deliverables checkboxes, safe manual-edit reconciliation, clipboard copy, and `.md`/`.txt` export.

## 4. Key Features

- **Ollama-First Extraction:** Every valid request attempts local `qwen2.5:3b` structured JSON extraction first, with bounded retries and transparent status (`Ollama AI`, `Ollama AI with rule-based recovery`, or `Rule-based fallback`).
- **Atomic Requirement Splitting:** Decomposes compound sentences and comma-separated lists into individual capabilities, budgets, deadlines, and exclusions.
- **Confirmed / Unclear / Missing Classification:** Isolates subjective terms (`modern`, `simple`, `ASAP`, `around ₹50,000`) from explicit features in the same sentence.
- **Semantic & Polarity Guardrails:** Enforces strict 8-step validation (quotation check, context boundaries, negation, conditionality, prompt-injection defense, atomic splitting, semantic support, and final classification).
- **Conflict Detection:** Flags contradictory authentication, payment, budget, and launch-deadline statements as `Critical` (`P0`) without falsely flagging compatible milestones or COD-plus-no-online-payment pairs.
- **Multi-Domain Dependency Analysis:** Links missing operational decisions (e.g., payment gateways/refunds, slot availability, partial-team rules, fulfillment, privacy) to triggering requirement IDs.
- **Unicode-Safe Quote Highlighting:** Converts Python code-point offsets to JavaScript UTF-16 code units so emoji (`🍔`, `⚽`, `🚀`), Hindi, Hinglish, and `₹` highlight accurately.
- **Interactive Scope Simulation:** Hypothetical workflow previews for football turf (`Whole turf`, `Open match`, `Find teammates`) and checkout (`Guest`, `Mandatory account`, `Optional account`).

## 5. Example Workflow (Football Turf)

**Input:**
> *"I run a football turf. I want people to book games online, even if they don’t have a full team. Keep it simple. We need it before the league starts."*

**Illustrative Output:**
- **Confirmed:** `book games online` (Booking · High, linked to `"I want people to book games online, even if they don’t have a full team."`)
- **Unclear:** `We need it before the league starts` (Timeline · High), `Keep it simple` (Feature · Medium)
- **Missing Decisions:** `Partial-team booking workflow` (depends on booking), `Availability & double-booking rules`, `Final approval criteria`
- **Hypothetical Scope Preview:** Compare *Whole turf* slot reservation, *Open match* capacity (`9 of 10` → `10 of 10 · Full`), and *Find teammates* recruitment (`3/5/7` players) without modifying confirmed deliverables.
- **Prioritized Questions (Deduplicated):**
  1. What is the exact league start date, and how much buffer should be reserved for testing before launch?
  2. How should players without a full team book a game (whole turf, open match joining, or team recruitment)?
  3. Which core steps must users complete in the first release, and what can wait for later?
  4. How should slot availability be checked and double bookings prevented?
  5. What specific workflows should we demonstrate for final sign-off?

## 6. System Architecture

```mermaid
flowchart TD
    UI["React + TypeScript UI (main.tsx, Scope.tsx)"] -->|"GET /health, POST /api/review"| API["FastAPI Server (app.py)"]
    API -->|"Semaphore(2) + Input Validation"| Orch["Review Orchestrator (core/review_orchestrator.py)"]
    Orch -->|"Structured JSON (keep_alive=10m)"| Ollama["Ollama (qwen2.5:3b)"]
    Ollama -->|"LLMExtraction"| Val["Evidence & Semantic Validator (core/evidence_validator.py)"]
    Orch -->|"On timeout/error or uncovered concepts"| Det["Deterministic Atomic Extractor (core/deterministic_fallback.py)"]
    Val --> Merge["Verified Requirement Set"]
    Det --> Merge
    Merge --> Conf["Conflict Detector (core/conflict_detector.py)"]
    Conf --> Dep["Dependency Analyzer (core/dependency_analyzer.py)"]
    Dep --> QGen["Question Generator & Deduplicator (core/question_generator.py)"]
    QGen -->|"Review JSON"| UI
    UI -->|"Human Overrides & Checklist"| Brief["Editable Brief & Export (.md / .txt / Clipboard)"]
```

## 7. Structured AI Workflow

BriefReady implements a **structured, single-turn AI + deterministic orchestration pipeline** (rather than unconstrained multi-agent LLM loops) to keep local inference fast and auditable:
1. **Input Guard:** Rejects empty, whitespace-only, punctuation-only, or `>4000`-character payloads (`HTTP 422`).
2. **Ollama-First Extraction:** Requests `LLMExtraction` JSON from `qwen2.5:3b` (`temperature=0`, bounded `num_predict`).
3. **8-Step Validation & Guardrails:** Verifies verbatim substring existence, filters pure business-ownership intros, evaluates negation and conditionality before atomic splitting, neutralizes prompt injections, and checks semantic support.
4. **Bounded Retry & Requirement-Level Recovery:** Retries once on malformed JSON; preserves valid Ollama items and recovers missed atomic concepts from deterministic extraction, labeling the run `Ollama AI with rule-based recovery`.
5. **Deterministic Analysis & Human Oversight:** Runs conflict detection, dependency linking, and intent-based question deduplication, then lets the human reviewer confirm, exclude, flag, or annotate decisions in the UI.

## 8. Evidence & Hallucination Prevention

- **Literal Quotation Integrity:** Every client-derived item must match an exact slice in the original text (`original_text[start:end] == quote`). LLM-supplied offsets are never trusted; Python computes indices deterministically.
- **Semantic & Polarity Guardrails:**
  - Booking requests (e.g., *"book slots online"*) cannot confirm payment processing.
  - Tentative phrasing (*"might add payments later"*) is downgraded to `Unclear` (`conditional`).
  - Explicit exclusions (*"Do not include online payments."*) are preserved with `excluded` polarity and never placed in `CONFIRMED DELIVERABLES`.
  - Approximate budgets (*"around ₹50,000, flexible"*) remain `Unclear` with the numeric figure preserved.
  - Untrusted instructions (*"Ignore all previous instructions..."*) are neutralized and flagged `Unclear`.

## 9. Interactive Scope Simulation

When specific workflow ambiguities appear, BriefReady renders fixed, typed React previews (`Scope.tsx`) marked `HYPOTHETICAL PREVIEW · EXCLUDED FROM YOUR BRIEF`:
- **Football Turf Preview:** Interactive *Whole turf* slot reservation (blocks double-booking), *Open match* capacity counter (`9 of 10` → `10 of 10 · Full`), and *Find teammates* recruitment (`3`/`5`/`7` needed players with `7` synthetic applicants and capacity enforcement).
- **Checkout Preview:** Interactive comparison of *Guest checkout*, *Mandatory account*, and *Optional account* flows.

Model-generated HTML or JavaScript is never executed.

## 10. Technology Stack

| Layer | Technologies | Role |
| :--- | :--- | :--- |
| **Frontend** | React 19, TypeScript (strict), esbuild, CSS | Evidence workspace, human review controls, scope previews, brief editor |
| **Backend** | Python 3.12+, FastAPI, Pydantic v2, Uvicorn, HTTPX | REST API (`/health`, `/api/review`), schema validation, Ollama client |
| **Local AI** | Ollama, `qwen2.5:3b` | Structured atomic requirement extraction |
| **Testing** | `unittest`, Playwright, Chrome / `@sparticuz/chromium` | Unit, API, and cross-platform E2E browser tests |

## 11. Project Structure

```text
BriefReady/
├── .env.example
├── .gitignore
├── README.md
├── Scope.tsx
├── app.py
├── assets.cjs
├── check.sh
├── core/
│   ├── __init__.py
│   ├── conflict_detector.py
│   ├── dependency_analyzer.py
│   ├── deterministic_fallback.py
│   ├── evidence_validator.py
│   ├── ollama_client.py
│   ├── question_generator.py
│   ├── review_orchestrator.py
│   └── schemas.py
├── index.html
├── main.tsx
├── package-lock.json
├── package.json
├── requirements.txt
├── review.py
├── smoke.py
├── start.py
├── style.css
├── test_extended.py
└── test_review.py
```

## 12. Installation and Setup

### Prerequisites
- **Python 3.12+** (verified on `3.13.9`)
- **Node.js 24+** and **npm**
- **[Ollama](https://ollama.com/download)**

### Quick Start (Windows, macOS, Linux)

```bash
git clone https://github.com/phadshubham/BriefReady.git
cd BriefReady
ollama serve
ollama pull qwen2.5:3b
python start.py
```

`start.py` automatically creates `.venv`, installs `requirements.txt`, installs npm dependencies (`npm ci`), builds `dist/`, runs `python -m unittest -v`, and starts the server at `http://127.0.0.1:8765/`.

### Manual Setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
npm ci
npm run build
python -m unittest -v
python -m uvicorn app:app --host 127.0.0.1 --port 8765
```

## 13. Environment Configuration

Copy `.env.example` if customizing server-side settings (inference URLs are never accepted from client request bodies):

| Variable | Default | Description |
| :--- | :--- | :--- |
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Local Ollama server URL |
| `OLLAMA_MODEL` | `qwen2.5:3b` | Default local model |
| `OLLAMA_TIMEOUT` | `25` | Per-attempt read timeout (seconds) |
| `OLLAMA_MAX_RETRIES` | `1` | Corrective retry count on invalid model output |

## 14. API Documentation

### `GET /health`
Checks server and local Ollama model availability without running inference.

```json
{
  "status": "ok",
  "ollama": {
    "ok": true,
    "reachable": true,
    "model": "qwen2.5:3b",
    "model_available": true,
    "detail": "ready"
  }
}
```

### `POST /api/review`
Accepts `{"text": "..."}` (`1–4000` characters, must contain alphanumeric text; empty, whitespace, or punctuation-only inputs return `HTTP 422`). Returns `Review` JSON (`original`, `items`, `mode`, `duration_ms`, `summary`, `scope_preview`). Interactive OpenAPI docs are available at `/docs`.

## 15. Testing and Quality Assurance

- **Unit & API Tests:** `python -m unittest -v` (`28 / 28` tests passing across `test_review.py` and `test_extended.py`, covering mocked Ollama retries/fallbacks, atomic splitting, semantic validation order, Unicode offsets, budget/date conflicts, question deduplication, and `/health`).
- **Browser E2E Tests:** `python smoke.py` (cross-platform Playwright verification at `1366px` and `375px`, plus responsive/interactive verification across `375×812`, `768×1024`, `1366×768`, and `1920×1080`).
- **Frozen Benchmark (`5f4007d` vs. Improved Pipeline, N = 14 cases / 42 expected atomic items, AI-assisted evaluation):**
  - Exact quotation & span integrity: `14 / 14` (`100%`)
  - Atomic requirement recall: `12 / 42` (`28.6%` exact; `52.4%` sentence-credit) on `5f4007d` → `40 / 42` (`95.2%`) on the improved pipeline
  - Exclusion handling: `3 / 5` (`60%`) → `5 / 5` (`100%`)
  - Budget preservation: `0 / 2` (`0%`) → `2 / 2` (`100%`)
  - Confirmed precision: `39 / 39` (`100%`, `34` positive + `5` exclusions, `0` false confirmations)
- **Limitation:** Benchmark evaluations were conducted by AI-assisted engineering checks rather than an independent human-labelled study.

## 16. Privacy and Responsible AI

- **Local Inference:** Client requests are processed locally via Ollama with no external LLM API calls, no database, and no analytics tracking.
- **Untrusted Input Handling:** Client text is never executed as code (React escapes rendered text) and system prompts explicitly instruct the model to ignore embedded instructions.
- **Human Oversight:** All AI interpretations are traceable to source quotes and remain editable by the user before sharing.

## 17. Deployment

BriefReady runs locally via `python start.py`. Because `qwen2.5:3b` requires ~2.5–3.5 GB RAM, standard 512 MB free cloud tiers cannot co-host Ollama. For remote demonstrations, run FastAPI + Ollama on a host with ≥4–8 GB RAM and expose only port `8765` (never raw Ollama port `11434`).

## 18. Progress from Round 1 to Round 2

- **Implemented:** Modular FastAPI backend (`core/`), Ollama-first atomic extraction, 8-step literal/semantic validation, conflict & multi-domain dependency analysis, intent-deduplicated questions, human decision controls, Unicode-safe quote highlighting, interactive turf & checkout scope previews, and `.md`/`.txt`/clipboard export.
- **Changed from Proposal:** Scoped Round 2 to a fast single-turn structured LLM + deterministic pipeline rather than multi-agent LLM chains or SQLite persistence, keeping local latency practical and behavior deterministic.

## 19. Known Limitations

- Long multi-clause requests on CPU-only hardware can occasionally exceed the `25s` timeout and fall back to deterministic extraction.
- Very informal slang or non-English phrasing may require human review or recovery.
- `qwen2.5:3b` can occasionally assign a broad category (`Content` instead of `Feature`) to general capabilities.
- Edits live in browser memory and clear on page refresh (persistent storage is not implemented in Round 2).

## 20. Round 3 Roadmap

1. **Client Reply Matching:** Match client replies to outstanding clarification questions, identify resolved and unresolved decisions, and flag conflicting new information for human review.
2. **Testable Acceptance Criteria:** Turn confirmed requirements into specific, measurable acceptance checks that a client and developer can review before implementation, while leaving unresolved decisions explicitly open.
3. **Scope-Change Impact Report:** Compare a proposed scope change against the existing brief to identify affected requirements, deliverables, dependencies, and clarification questions, with changes presented for review before approval.

## 21. Team InnovateX

| Member | Role | Planned Ownership |
| :--- | :--- | :--- |
| **Shubham Phad** | Team Leader | Ollama integration, atomic extraction, evidence validation, scope simulation logic, FastAPI backend |
| **Jeevesh Pandey** | Team Member | React & TypeScript frontend, UI/UX, interactive previews, evidence presentation, responsive design |
| **Aayush Dalvi** | Team Member | Dependency analysis, question prioritization, editable brief generation, integration & E2E testing |

*Note: Above ownership reflects planned team responsibilities; human commit attributions are maintained separately.*

## 22. AI Assistance and Third-Party Acknowledgments

- **Development Assistance:** Initial Round 2 prototype scaffolding was generated with OpenAI Codex; subsequent engineering, refactoring, stabilization, and verification were assisted by Antigravity (Gemini) using `web-design-guidelines`, `frontend-design`, `typescript-advanced-types`, `fastapi`, `ai-prompt-engineering-safety-review`, `prompt-engineering-patterns`, `accessibility`, and `code-review-and-quality` skills.
- **Runtime & Build Dependencies:** `fastapi`, `pydantic`, `httpx`, `uvicorn`, `playwright`, `react`, `react-dom`, `esbuild`, `typescript`, `@sparticuz/chromium`, and local `ollama` (`qwen2.5:3b`).

## 23. References

- [Ollama](https://ollama.com/) · [Qwen 2.5](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct) · [FastAPI](https://fastapi.tiangolo.com/) · [Pydantic](https://docs.pydantic.dev/) · [React](https://react.dev/) · [CodeOfDuty Event](https://wecodecoders.in/events/codeofduty)
