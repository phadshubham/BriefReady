# AI & Tooling Disclosure

## Runtime AI Model
- **Model:** `qwen2.5:3b` via local **Ollama** (`http://127.0.0.1:11434/api/chat`).
- **Role:** Extracts atomic requirements and classifies `Confirmed` vs `Unclear` status and polarity using constrained JSON schema (`LLMExtraction`).
- **Safeguards:** All client input is treated as untrusted data; `core/evidence_validator.py` deterministically verifies verbatim substring existence (`text[start:end] == quote`) and enforces semantic guardrails (preventing booking-to-payment hallucinations, tentative confirmations, and prompt-injection overrides). Missing decisions and conflicts are handled deterministically.

## Development & Audit Assistance
- Initial Round 2 prototype scaffolding was generated with OpenAI Codex (disclosed in `README.md`).
- Round 2 comprehensive audit, modular backend refactoring, UI/UX upgrades, test expansion, and documentation were performed with **Antigravity** (Gemini) applying installed agent skills: `web-design-guidelines`, `frontend-design`, `typescript-advanced-types`, `fastapi`, `ai-prompt-engineering-safety-review`, `prompt-engineering-patterns`, `accessibility`, and `code-review-and-quality`.

## Reused Open-Source Libraries
- **Backend:** `fastapi`, `pydantic`, `httpx`, `uvicorn`, `playwright` (recorded in `requirements.txt`).
- **Frontend:** `react`, `react-dom`, `esbuild`, `typescript`, `@types/react`, `@types/react-dom`, `@sparticuz/chromium` (recorded in `package.json` and `package-lock.json`).
