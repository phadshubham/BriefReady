# Deployment Validation & Plan

## 1. Fresh Installation Validation (Completed)
Verified in an isolated directory from `BriefReady_Round2_ReleaseCandidate.zip`:
- Frontend build (`npm ci && npm run build`): ✅ `dist/main.js` (`235.0 KB`)
- Backend startup & `/health`: ✅ `{'status': 'ok', 'ollama': {'ok': True, 'model': 'qwen2.5:3b'}}`
- Live AI inference + fallback labeling: ✅ Verified across 29 benchmark + 20 stress cases
- Startup command: `python start.py`

## 2. Evaluation of Deployment Options

| Option | Hardware & Memory | Reliability | Cost | Recommendation |
| :--- | :--- | :--- | :---: | :--- |
| **A. Controlled HTTPS tunnel to local FastAPI (`8765`)** | Developer machine (≥8 GB RAM) running `ollama serve` + `uvicorn` | High while machine is awake; zero cold-load if `keep_alive=10m` | **$0** | **Best immediate option** for Round 2 live judging window (expose only port `8765`, never `11434`) |
| **B. Hosted VM running FastAPI + Ollama** | Cloud VM with ≥4–8 GB RAM (e.g., Oracle Always Free ARM or HF Spaces 16 GB CPU) | 24/7 availability; CPU-only inference takes ~10–25s (set `OLLAMA_TIMEOUT=45`) | **$0** (free tier) | **Best 24/7 option** if a ≥4 GB RAM free VM is provisioned |
| **C. Hosted OpenAI-compatible inference** | Standard 512 MB web container + external API | Fast (`1–2s`), 24/7 | Requires API key / quota | Keep as optional fallback only if team approves external API usage |
