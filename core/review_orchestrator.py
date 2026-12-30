"""Main review orchestrator combining Ollama-first extraction, validation, and deterministic analysis."""
import re
import time
from core.conflict_detector import detect_conflicts
from core.dependency_analyzer import analyze_dependencies
from core.deterministic_fallback import extract_deterministic
from core.evidence_validator import validate_and_build_items
from core.ollama_client import call_ollama_extract, get_ollama_config
from core.question_generator import generate_questions
from core.schemas import Item, Review, ReviewSummary


def _detect_scope_preview(items: list[Item], text: str) -> str | None:
    if any(i.id == "team" for i in items) and re.search(r"\b(turf|football|soccer|pitch)\b", text, re.I):
        return "turf"
    has_ecom = any(re.search(r"\b(store|shop|cart|e-commerce|checkout)\b", f"{i.claim} {i.quote or ''}", re.I) for i in items)
    has_auth_ambiguity = any(
        i.category == "Authentication" and i.status == "Unclear"
        for i in items
    ) or (has_ecom and not any(i.category == "Authentication" and i.status == "Confirmed" for i in items))
    if has_ecom and has_auth_ambiguity:
        return "checkout"
    return None


def orchestrate_review(text: str) -> Review:
    """Run the full BriefReady pipeline on a client request."""
    t0 = time.perf_counter()
    cfg = get_ollama_config()
    items: list[Item] = []
    mode = ""

    # Skip wasting an Ollama call on punctuation-only inputs
    if not re.search(r"[A-Za-z0-9\u0900-\u097F]", text):
        mode = "Rule-based fallback · No alphanumeric requirements found"
        items = extract_deterministic(text)
    else:
        feedback = ""
        last_reason = "Ollama unavailable"
        ollama_success = False
        recovered = False

        for attempt in range(cfg.max_retries + 1):
            raw, err_reason, model_name = call_ollama_extract(text, feedback=feedback)
            if err_reason is not None or raw is None:
                last_reason = err_reason or "Ollama unavailable"
                # Do not retry connection error or missing model 404
                if last_reason == "Ollama unavailable" or last_reason.startswith("Model unavailable"):
                    break
                continue

            try:
                valid_items, rejected, downgraded = validate_and_build_items(raw, text)
                if valid_items:
                    items = valid_items
                    ollama_success = True
                    if rejected > 0 or downgraded > 0:
                        recovered = True
                    break
                last_reason = "Ollama returned incomplete or invalid evidence"
                feedback = "Ensure every source_quote is an exact verbatim substring of the user message."
            except ValueError:
                last_reason = "Ollama returned incomplete or invalid evidence"
                feedback = "Return valid JSON matching the schema with exact verbatim source_quote substrings."

        if ollama_success:
            # Coverage supplement: if Ollama skipped an entire non-background sentence/clause,
            # recover only the uncovered spans deterministically and mark hybrid recovery.
            det_items = extract_deterministic(text)
            covered_ranges = [(i.start, i.end) for i in items if i.start is not None and i.end is not None]
            for d in det_items:
                if d.start is None or d.end is None:
                    continue
                overlaps = any(not (d.end <= s or d.start >= e) for s, e in covered_ranges)
                if not overlaps:
                    items.append(d)
                    covered_ranges.append((d.start, d.end))
                    recovered = True
            if recovered:
                mode = f"Ollama AI with rule-based recovery · {cfg.model}"
            else:
                mode = f"Ollama AI · {cfg.model}"
        else:
            mode = f"Rule-based fallback · {last_reason}"
            items = extract_deterministic(text)

    conflicts = detect_conflicts(items)
    analyze_dependencies(items, text)
    generate_questions(items)

    # Sort items cleanly: Confirmed first, then Unclear (by priority), then Missing (by priority)
    status_order = {"Confirmed": 0, "Unclear": 1, "Missing": 2}
    items.sort(key=lambda i: (status_order[i.status], i.priority))

    summary = ReviewSummary(
        confirmed=sum(1 for i in items if i.status == "Confirmed"),
        unclear=sum(1 for i in items if i.status == "Unclear"),
        missing=sum(1 for i in items if i.status == "Missing"),
        conflicts=conflicts,
    )
    duration_ms = int((time.perf_counter() - t0) * 1000)
    scope_preview = _detect_scope_preview(items, text)

    return Review(
        original=text,
        items=items,
        mode=mode,
        duration_ms=duration_ms,
        summary=summary,
        scope_preview=scope_preview,
    )
