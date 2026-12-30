"""FastAPI server for BriefReady UI, /api/review, and /health."""
import asyncio
import re
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator
from core.ollama_client import check_ollama_health
from core.review_orchestrator import orchestrate_review
from core.schemas import Review


class Request(BaseModel):
    text: str = Field(min_length=1, max_length=4000, pattern=r"\S")

    @field_validator("text")
    @classmethod
    def must_contain_alnum(cls, v: str) -> str:
        if not re.search(r"[A-Za-z0-9\u0900-\u097F]", v):
            raise ValueError("Request must contain words or numbers, not only punctuation.")
        return v


app = FastAPI(title="BriefReady API", version="2.0.0")
_review_semaphore = asyncio.Semaphore(2)


@app.get("/health")
def health() -> dict:
    """Return service and local Ollama availability without running inference."""
    ollama = check_ollama_health()
    return {"status": "ok", "ollama": ollama}


@app.post("/api/review")
async def analyze(body: Request) -> Review:
    """Analyze a client request using Ollama-first atomic extraction and validation."""
    async with _review_semaphore:
        try:
            return await asyncio.to_thread(orchestrate_review, body.text)
        except Exception:
            raise HTTPException(status_code=500, detail="Review processing failed.")


app.mount("/", StaticFiles(directory="dist", html=True))
