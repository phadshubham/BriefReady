# Deployment & Operations Guide

## 1. Local Development & Quick Start
1. Install **Python 3.12+** (tested on `3.13.9`), **Node.js 24+**, and **Ollama**.
2. Start Ollama and pull the default model:
   ```bash
   ollama serve
   ollama pull qwen2.5:3b
   ```
3. Launch BriefReady:
   ```bash
   python start.py
   ```
   `start.py` creates `.venv`, installs `requirements.txt`, builds the React frontend (`npm run build`), runs `python -m unittest -v`, and starts Uvicorn on `http://127.0.0.1:8765`.

## 2. Server-Side Configuration
Copy `.env.example` if customizing settings:
- `OLLAMA_BASE_URL` (default `http://127.0.0.1:11434`) — never accepted from client request bodies.
- `OLLAMA_MODEL` (default `qwen2.5:3b`)
- `OLLAMA_TIMEOUT` (default `25` seconds; increase to `45` on slower CPU-only hosts)
- `OLLAMA_MAX_RETRIES` (default `1`)

## 3. Health & Failure Recovery
- `GET /health` checks Ollama reachability (`/api/tags`) and model availability without running inference.
- If Ollama is offline, missing the model, or returns invalid output after bounded retries, BriefReady falls back deterministically and labels the response `Rule-based fallback · <reason>`.

## 4. Judge-Accessible Demo Architecture
Because `qwen2.5:3b` requires ~2.5–3.5 GB RAM, standard 512 MB free cloud tiers cannot host Ollama alongside FastAPI.
- **Recommended Demo Setup:** Run FastAPI + Ollama on a machine/VM with ≥4–8 GB RAM and expose **only port 8765** (never raw Ollama port 11434) via a reverse proxy or tunnel during the judging window.
- **Privacy:** No database, accounts, or analytics; client requests are processed in memory and not logged by the application.
