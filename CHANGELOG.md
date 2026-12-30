# Changelog

## Round 2 — Implementation Upgrade (2026-12-30)

### Added
- Modular backend package `core/` (`schemas.py`, `ollama_client.py`, `evidence_validator.py`, `deterministic_fallback.py`, `conflict_detector.py`, `dependency_analyzer.py`, `question_generator.py`, `review_orchestrator.py`).
- Atomic requirement extraction via Ollama (`qwen2.5:3b`) with per-item literal & semantic validation and uncovered-span recovery.
- Processing mode transparency: `Ollama AI`, `Ollama AI with rule-based recovery`, and `Rule-based fallback`.
- `GET /health` endpoint, `asyncio.Semaphore(2)` concurrency guard, punctuation-only input rejection, and `.env.example` server-side configuration.
- Budget conflict detection, compatible-milestone preservation, COD-vs-no-online-payment compatibility, and multi-domain dependency analysis.
- Human-in-the-loop review controls in `main.tsx` (Confirm, Flag unclear, Exclude, Add decision, Reset) + quote highlighting in original text + interactive deliverables checklist + `.md`/`.txt` download.
- Enhanced `Scope.tsx` with interactive Whole-turf slot reservation, Open-match capacity, Team-recruitment applicant approval, and a reusable E-commerce/Booking `checkout` comparison.
- Extended test suite `test_extended.py` and cross-platform Windows/Linux `smoke.py`.

### Fixed
- False-unclear classification of budgets (`₹50,000`, `₹25,000`), negative constraints (`Do not include online payments.`, `Customers should not be required to create accounts.`), and inclusive turf capabilities (`even if they don’t have a full team`).
- Compound sentence tainting where a single vague adjective (`modern`) invalidated unrelated explicit features.
- Missing `<link rel="icon" href="data:,">` causing `/favicon.ico` 404 console errors.
