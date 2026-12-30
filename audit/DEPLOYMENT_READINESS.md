# BriefReady — Deployment Readiness Audit

## 1. Current State

Currently, BriefReady runs **locally only**:
- **Frontend:** Built static bundle (`dist/main.js`, `dist/index.html`, `dist/style.css`) served by FastAPI on `127.0.0.1:8765` (`app.py:14`).
- **Backend:** FastAPI + Uvicorn on `127.0.0.1:8765`.
- **Ollama:** Hardcoded URL `http://127.0.0.1:11434/api/chat` (`review.py:48`) using `qwen2.5:3b` (`1.9 GB` model weight).

---

## 2. Why Standard Free Cloud Deployment Fails for Live AI

| Question | Finding |
| :--- | :--- |
| Can a deployed cloud backend access the developer's `localhost:11434`? | **No.** A cloud server's `127.0.0.1` is its own container, not the developer's laptop. |
| Would an external judge need Ollama installed locally? | **Only if they clone and run locally** (`python start.py`). For a hosted web URL, the backend must reach an accessible Ollama instance. |
| Free hosting limitations (Render/Railway/Fly/Vercel free tiers) | Free web tiers typically provide **512 MB – 1 GB RAM** and **no GPU**. `qwen2.5:3b` requires **~2.5–3.5 GB RAM** just to load and run CPU inference (plus ~6.5s cold-load delay + 2–10s per request). Free serverless tiers (e.g., Vercel Functions) also cannot run an Ollama daemon and will time out or fall back. |
| What happens if deployed to a free tier without reachable Ollama? | Every judge request triggers `ConnectError` → **`Rule-based fallback · Ollama unavailable`**. Judges would never see live AI processing. |

---

## 3. Practical Zero-Cost Judge-Accessible Deployment Options

1. **Option A — Local Machine + Persistent Tunnel (Recommended for Hackathon Demo if no 4GB+ free VM):**
   - Run `ollama serve` + `uvicorn app:app --host 127.0.0.1 --port 8765` on a dedicated machine with ≥8 GB RAM during the judging window.
   - Expose `http://127.0.0.1:8765` via **Cloudflare Quick Tunnel** (`cloudflared tunnel --url http://127.0.0.1:8765`) or **ngrok**.
   - **Pros:** Zero cost, fast local GPU/CPU inference (`2–10s`), `qwen2.5:3b` stays warm in memory, single URL for judges.
   - **Cons:** Machine must stay powered on and awake during the judging window.

2. **Option B — Free-Tier VM with ≥4 GB RAM (e.g., Oracle Cloud Always Free ARM / Hugging Face Spaces 16 GB CPU):**
   - Run FastAPI + Ollama (`qwen2.5:3b`) in the same container/VM (`OLLAMA_BASE_URL=http://127.0.0.1:11434`).
   - **Pros:** 24/7 availability without keeping a laptop on; **Cons:** CPU inference on shared vCPUs can take 10–25s (close to the current 20s read timeout in `review.py:46` — increase timeout to `45s` if using CPU-only cloud).

3. **Option C — Local Reproduction Package (Backup):**
   - Keep `python start.py` as the 1-command local setup for judges who inspect the repo, and include a short **2-minute screen-recorded demo video** showing live `Ollama · qwen2.5:3b` inference.

---

## 4. Required Code Changes Before Deploying (Audit Recommendations Only)

- Parameterize `OLLAMA_BASE_URL` (default `http://127.0.0.1:11434`) and `OLLAMA_TIMEOUT` (default `30s`) via environment variables.
- Add `GET /health` returning backend status + Ollama connectivity + active model status.
- Add basic rate-limiting or concurrency guard (`asyncio.Semaphore(2)`) so multiple simultaneous judge requests do not OOM Ollama.
