# BriefReady • InnovateX

Local-first project brief reviewer for freelancers and small teams (CodeOfDuty Round 2 — Agentic AI Engineering).

## Quick Start
1. Install **Python 3.12+** (tested on `3.13.9`), **Node.js 24+**, and **[Ollama](https://ollama.com/download)**.
2. Start Ollama and pull the default model:
   ```bash
   ollama serve
   ollama pull qwen2.5:3b
   ```
3. Launch BriefReady:
   ```bash
   python start.py
   ```
   `start.py` creates `.venv`, installs Python packages, builds the React/TypeScript frontend (`npm run build`), runs the unit test suite, and starts `http://127.0.0.1:8765/`.

## Key Capabilities
- **Ollama-First Atomic Extraction:** Sends client requests to local `qwen2.5:3b` using structured JSON (`LLMExtraction`), splitting compound sentences into individual requirements, budgets, deadlines, and exclusions.
- **Evidence & Semantic Validation:** Deterministically computes exact 0-based character spans (`original_text[start:end] == quote`), rejects fabricated quotes, prevents booking-to-payment hallucinations, and preserves valid partial extractions with `Ollama AI with rule-based recovery` or `Rule-based fallback`.
- **Conflict & Dependency Analysis:** Detects inclusion/exclusion contradictions, incompatible budgets, and conflicting launch deadlines (without flagging compatible milestones), and links missing decisions to requirement IDs across domains.
- **Human-in-the-Loop Review & Brief Export:** Filterable requirement cards, inline quote highlighting, human decision controls (`Confirm`, `Flag unclear`, `Exclude`, `Add decision`, `Reset`), interactive deliverables checklist, prioritized client questions (`P0`–`P3`), and `.md`/`.txt`/clipboard export.
- **Interactive Scope Previews:** Hypothetical workflow comparisons for partial-team football turf bookings (`Whole turf`, `Open match`, `Find teammates`) and checkout flows (`Guest`, `Mandatory account`, `Optional account`), strictly isolated from confirmed brief scope.

## Configuration & Documentation
- Server-side config: `.env.example` (`OLLAMA_BASE_URL`, `OLLAMA_MODEL`, `OLLAMA_TIMEOUT`, `OLLAMA_MAX_RETRIES`).
- Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)
- Testing & Benchmarks: [TESTING.md](TESTING.md)
- Deployment Guide: [DEPLOYMENT.md](DEPLOYMENT.md)
- AI Disclosure: [AI_DISCLOSURE.md](AI_DISCLOSURE.md)
- Round 3 Roadmap: [ROUND_3_ROADMAP.md](ROUND_3_ROADMAP.md)
- Contributions: [CONTRIBUTIONS.md](CONTRIBUTIONS.md)
