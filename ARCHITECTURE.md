# BriefReady — Architecture

## Overview

BriefReady is a local-first React + FastAPI application that converts unstructured client project requests into evidence-backed, editable project briefs without inventing unstated requirements.

```
┌──────────────────────────────┐
│  React + TypeScript (dist/)  │
│  main.tsx · Scope.tsx        │
└──────────────┬───────────────┘
               │ GET /health, POST /api/review
               ▼
┌──────────────────────────────┐
│  FastAPI Server (app.py)     │
│  Pydantic input validation   │
│  asyncio.Semaphore(2)        │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────────────────────────────────┐
│  Review Orchestrator (core/review_orchestrator.py)       │
│  1. Punctuation/alnum guard                              │
│  2. Ollama-first atomic extraction (ollama_client.py)    │
│  3. Verbatim span & semantic validator                   │
│     (evidence_validator.py) + partial span recovery      │
│  4. Deterministic atomic fallback                        │
│     (deterministic_fallback.py)                          │
│  5. Conflict detector (conflict_detector.py)             │
│  6. Multi-domain dependency analyzer                     │
│     (dependency_analyzer.py)                             │
│  7. Client-friendly question generator                   │
│     (question_generator.py)                              │
└──────────────────────────────────────────────────────────┘
```

## Module Responsibilities

- `app.py`: FastAPI application, `/health` Ollama status endpoint, `/api/review` endpoint with concurrency guard, and static frontend serving.
- `core/schemas.py`: Strongly-typed Pydantic models (`Item`, `Review`, `ReviewSummary`, `LLMExtraction`, `LLMRequirement`).
- `core/ollama_client.py`: Server-side Ollama configuration (`OLLAMA_BASE_URL`, `OLLAMA_MODEL`, `OLLAMA_TIMEOUT`, `OLLAMA_MAX_RETRIES`), `/api/tags` health check, and `/api/chat` structured JSON calls.
- `core/evidence_validator.py`: Deterministic character-offset resolution (`original_text[start:end] == quote`), semantic & polarity guardrails (e.g., booking ≠ payment, tentative ≠ confirmed, approximate budget ≠ strict cap, prompt-injection defense), and partial item preservation.
- `core/deterministic_fallback.py`: Clause/comma-list splitter and atomic rule extractor used for fallback and uncovered-span recovery.
- `core/conflict_detector.py`: Detects inclusion/exclusion contradictions, incompatible budgets, and conflicting launch deadlines while preserving compatible milestones.
- `core/dependency_analyzer.py`: Generates domain-specific missing decisions linked to requirement IDs across booking, e-commerce, healthcare, inventory, and web projects.
- `core/question_generator.py`: Replaces generic templates with natural, non-technical client questions prioritized `P0`–`P3`.
- `review.py`: Backward-compatible facade exporting `review`, `validate`, `consult`, `Item`, `Review`, and `Extraction`.
- `main.tsx` & `Scope.tsx`: Evidence workspace, status filters, quote highlighting, human-in-the-loop decision controls, interactive deliverables checklist, Markdown/TXT export, and hypothetical scope previews (`turf` and `checkout`).
