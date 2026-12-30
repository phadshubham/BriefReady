# BriefReady — Updated AI & Agentic Audit

## 1. Workflow Architecture
`review_orchestrator.py` executes a deterministic, Ollama-first pipeline:
1. Input validation (`app.py`: 1–4000 chars, `\S`, alphanumeric check).
2. `ollama_client.py` calls `qwen2.5:3b` with structured JSON schema (`LLMExtraction`) and `temperature=0`.
3. `evidence_validator.py` verifies each item's `quote` against `original_text`, computes exact 0-based `start..end` spans, and applies semantic/polarity guardrails (booking ≠ payment, tentative ≠ confirmed, approximate budget ≠ strict cap, prompt-injection defense).
4. **Partial preservation & recovery:** Valid Ollama items are preserved; any uncovered non-background spans are recovered via `deterministic_fallback.py`, and the mode is transparently labeled `Ollama AI with rule-based recovery · qwen2.5:3b`.
5. `conflict_detector.py`, `dependency_analyzer.py`, and `question_generator.py` complete the structured `Review`.

## 2. Agentic Assessment
The application has progressed from **B (LLM-assisted)** to **C (Structured AI Workflow)** with human-in-the-loop review controls (`Confirm`, `Flag unclear`, `Exclude`, `Add decision`, `Reset`), bounded corrective retry, partial recovery, and dependency-linked missing decisions. It intentionally avoids unnecessary multi-agent LLM loops to keep local `qwen2.5:3b` latency practical (`~13.1s` avg).
