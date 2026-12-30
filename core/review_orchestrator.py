"""Main review orchestrator with requirement-level coverage recovery."""
import re
import time
from core.conflict_detector import detect_conflicts
from core.dependency_analyzer import analyze_dependencies
from core.deterministic_fallback import extract_deterministic
from core.evidence_validator import validate_and_build_items
from core.ollama_client import call_ollama_extract, get_ollama_config
from core.question_generator import deduplicate_questions, generate_questions
from core.schemas import Item, Review, ReviewSummary

STOPWORDS = {
    "i", "we", "you", "they", "the", "a", "an", "and", "or", "with", "for", "to",
    "of", "in", "on", "is", "are", "be", "it", "my", "our", "want", "need", "build",
    "create", "make", "include", "add", "have", "can", "people", "customers", "users",
    "development", "interface", "system", "platform", "application", "app", "website",
}


def _concept_tokens(item: Item) -> set[str]:
    words = re.findall(r"[a-z0-9₹$€]+", f"{item.claim} {item.quote or ''}".lower())
    # Prefer claim tokens when claim is concise; fall back to quote tokens
    claim_words = [w for w in re.findall(r"[a-z0-9₹$€]+", item.claim.lower()) if w not in STOPWORDS]
    return set(claim_words) if claim_words else {w for w in words if w not in STOPWORDS}


def _is_requirement_covered(candidate: Item, existing: list[Item]) -> bool:
    """Check whether `candidate` is already represented by `existing` items at the concept level."""
    cand_tokens = _concept_tokens(candidate)
    if not cand_tokens:
        return True
    for ex in existing:
        ex_tokens = _concept_tokens(ex)
        if not ex_tokens:
            continue
        # Same polarity/category or strong token overlap -> already covered
        overlap = cand_tokens & ex_tokens
        if overlap and (len(overlap) >= min(len(cand_tokens), len(ex_tokens)) or len(overlap) / max(1, len(cand_tokens)) >= 0.6):
            if ex.polarity == candidate.polarity or ex.category == candidate.category:
                return True
        # Same exact short claim
        if candidate.claim.lower().strip(".") == ex.claim.lower().strip("."):
            return True
    return False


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

    if not re.search(r"[A-Za-z0-9\u0900-\u097F]", text):
        mode = "Rule-based fallback · No alphanumeric requirements found"
        items = extract_deterministic(text)
    else:
        feedback = ""
        last_reason = "Ollama unavailable"
        ollama_success = False
        recovered = False

        for _ in range(cfg.max_retries + 1):
            raw, err_reason, _ = call_ollama_extract(text, feedback=feedback)
            if err_reason is not None or raw is None:
                last_reason = err_reason or "Ollama unavailable"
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
                feedback = "Ensure every quote is an exact verbatim substring of the user message."
            except ValueError:
                last_reason = "Ollama returned incomplete or invalid evidence"
                feedback = "Return valid JSON matching the schema with exact verbatim quote substrings."

        if ollama_success:
            # Requirement-level coverage recovery: recover individual atomic requirements
            # missed by Ollama even when they share a sentence/quotation with another item.
            det_items = extract_deterministic(text)
            for d in det_items:
                if not _is_requirement_covered(d, items):
                    items.append(d)
                    recovered = True
            mode = f"Ollama AI with rule-based recovery · {cfg.model}" if recovered else f"Ollama AI · {cfg.model}"
        else:
            mode = f"Rule-based fallback · {last_reason}"
            items = extract_deterministic(text)

    conflicts = detect_conflicts(items)
    analyze_dependencies(items, text)
    generate_questions(items)
    deduplicate_questions(items)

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
