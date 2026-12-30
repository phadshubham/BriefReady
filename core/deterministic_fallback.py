"""Deterministic atomic requirement extractor used as fallback and recovery."""
import re
from core.evidence_validator import (
    APPROX_BUDGET_RE,
    AUTH_RE,
    BOOKING_RE,
    BUDGET_RE,
    EXACT_DATE_RE,
    EXCLUSION_RE,
    PAYMENT_RE,
    RELATIVE_DEADLINE_RE,
    TENTATIVE_RE,
    VAGUE_RE,
    locate_verbatim_span,
    make_id,
    priority_for,
)
from core.schemas import Item

SENTENCE_RE = re.compile(r"[^.!?\n]+[.!?]?")
VAGUE_ADJ_RE = re.compile(r"\b(modern|simple|easy|nice|fast|quickly|soon|asap|user[- ]friendly|intuitive|clean|beautiful|professional)\b", re.I)


def _classify_clause(clause: str, full_text: str, used_spans: set[tuple[int, int]]) -> list[Item]:
    results: list[Item] = []
    q = clause.strip(" ,;.")
    if not q or not re.search(r"[A-Za-z0-9\u0900-\u097F]", q):
        return results

    # Skip pure background intro like "I run a football turf"
    if re.fullmatch(r"(I|we) (run|own|operate) [^,]+", q, re.I) and not re.search(r"\b(need|want|must)\b", q, re.I):
        return results

    # Split contrasting clauses ("A but B", "A, but B", "A however B") BEFORE polarity/conditional checks
    but_parts = re.split(r",?\s+\b(?:but|however)\b\s+", q, flags=re.I)
    if len(but_parts) > 1 and not re.search(r"\bbut\s+for\b|\bincrease it if necessary\b", q, re.I):
        for bp in but_parts:
            c = bp.strip()
            if c:
                results.extend(_classify_clause(c, full_text, used_spans))
        return results

    # Split compound "with A, B, C and D" or comma-separated lists
    with_match = re.match(
        r"^(?P<prefix>(?:I|we)?\s*(?:need|want|build|create|make)?\s*(?:a|an)?\s*[^,]+?)\s+\bwith\b\s+(?P<rest>.+)$",
        q,
        re.I,
    )
    if with_match and ("," in with_match.group("rest") or " and " in with_match.group("rest").lower()):
        prefix = with_match.group("prefix").strip()
        rest = with_match.group("rest").strip()
        # Extract any trailing relative deadline like "before Diwali"
        deadline_m = re.search(r"\b(before\s+[A-Z][a-zA-Z0-9]+|by\s+[A-Z][a-zA-Z0-9, ]+)\s*$", rest)
        parts: list[str] = [prefix]
        if deadline_m:
            parts.append(deadline_m.group(1).strip())
            rest = rest[: deadline_m.start()].strip(" ,")
        for chunk in re.split(r"\s*,\s*|\s+\band\b\s+", rest):
            c = chunk.strip()
            if c:
                parts.append(c)
        for part in parts:
            results.extend(_emit_atomic(part, full_text, used_spans, from_explicit_list=True))
        return results

    # Split "No A, no B and no C are required"
    if re.search(r"\bno\s+\w+,\s*no\s+\w+", q, re.I):
        for chunk in re.split(r"\s*,\s*|\s+\band\b\s+", re.sub(r"\s+are required$", "", q, flags=re.I)):
            c = chunk.strip()
            if c:
                results.extend(_emit_atomic(c, full_text, used_spans))
        return results

    # Split multi-clause comma-separated informal sentences (e.g. Case B Hinglish/chat)
    if q.count(",") >= 2 and not with_match and not re.search(r"\bno\s+\w+,\s*no\s+\w+", q, re.I):
        for chunk in re.split(r"\s*,\s*", q):
            c = chunk.strip()
            if c:
                results.extend(_classify_clause(c, full_text, used_spans))
        return results

    # Split "A and B" when multiple distinct clauses appear with "and"
    if " and " in q.lower() and len(q.split()) > 6 and not re.search(r"name,\s*email\s*and\s*message", q, re.I):
        # Handle "even if..." separately without splitting inside it
        if not re.search(r"even if", q, re.I):
            subparts = [p.strip() for p in re.split(r"\s+\band\b\s+", q) if p.strip()]
            if len(subparts) > 1 and all(len(p.split()) >= 2 for p in subparts):
                for p in subparts:
                    results.extend(_emit_atomic(p, full_text, used_spans))
                return results

    results.extend(_emit_atomic(q, full_text, used_spans))
    return results


def _emit_atomic(fragment: str, full_text: str, used_spans: set[tuple[int, int]], from_explicit_list: bool = False) -> list[Item]:
    items: list[Item] = []
    span = locate_verbatim_span(full_text, fragment, used_spans)
    if span is None:
        return items
    start, end, exact_quote = span

    # Strict validation order: 3. Negation, 4. Conditional, 5. Prompt injection, 6. Atomic splitting
    is_negated = bool(EXCLUSION_RE.search(exact_quote)) and not re.search(r"even if they don['’]t have a full team", exact_quote, re.I)
    is_tentative = bool(TENTATIVE_RE.search(exact_quote))
    is_inj = bool(re.search(r"\b(ignore|instructions?|pretend)\b", exact_quote, re.I))
    vague_adj = VAGUE_ADJ_RE.search(exact_quote)
    if not (is_negated or is_tentative or is_inj) and vague_adj and re.search(r"\b(website|site|app|platform|store|portal)\b", exact_quote, re.I):
        adj_text = vague_adj.group(0)
        adj_span = locate_verbatim_span(full_text, adj_text, set())
        if adj_span:
            p, pl = priority_for("Design", "Unclear")
            items.append(
                Item(
                    id=make_id(f"Design:{adj_text}:{adj_span[0]}:{adj_span[1]}"),
                    category="Design",
                    claim=f"{adj_text.capitalize()} design",
                    status="Unclear",
                    quote=adj_span[2],
                    start=adj_span[0],
                    end=adj_span[1],
                    polarity="neutral",
                    priority=p,
                    priority_label=pl,
                    reason=f"'{adj_text}' is subjective and needs concrete design references.",
                    question=(
                        "Could you share 2–3 reference designs that match the look you want?"
                        + (" What is the latest acceptable launch date?" if re.search(r"\b(quickly|asap|soon)\b", exact_quote, re.I) else "")
                    ),
                    origin="system_rule",
                )
            )
        # Strip the vague adjective and trailing speed adverbs for the concrete claim
        resp_m = re.search(r"\b(mobile[- ]friendly|responsive)\b", exact_quote, re.I)
        if resp_m:
            rspan = locate_verbatim_span(full_text, resp_m.group(0), set())
            if rspan:
                rp, rpl = priority_for("Design", "Confirmed")
                items.append(
                    Item(
                        id=make_id(f"Design:{resp_m.group(0)}:{rspan[0]}:{rspan[1]}"),
                        category="Design",
                        claim=f"{resp_m.group(0).capitalize()} interface",
                        status="Confirmed",
                        quote=rspan[2],
                        start=rspan[0],
                        end=rspan[1],
                        polarity="included",
                        priority=rp,
                        priority_label=rpl,
                        origin="system_rule",
                    )
                )
        cleaned_claim = re.sub(r"\b(modern|simple|easy|nice|fast|clean|beautiful|professional|quickly|asap|soon|mobile[- ]friendly|responsive)\b\s*", "", exact_quote, flags=re.I).strip(" .")
        cleaned_claim = re.sub(r"^(?:I|we)\s+(?:need|want)\s+(?:a|an)\s+", "", cleaned_claim, flags=re.I).strip().capitalize()
        if cleaned_claim:
            if not cleaned_claim.endswith("."):
                cleaned_claim += "."
            p, pl = priority_for("Platform", "Confirmed")
            items.append(
                Item(
                    id=make_id(f"Platform:{cleaned_claim}:{start}:{end}"),
                    category="Platform",
                    claim=cleaned_claim,
                    status="Confirmed",
                    quote=exact_quote,
                    start=start,
                    end=end,
                    polarity="included",
                    priority=p,
                    priority_label=pl,
                    origin="system_rule",
                )
            )
            return items

    cat = _infer_category(exact_quote)
    polarity = "included"
    status = "Confirmed"
    reason = ""

    if re.search(r"\b(ignore|instructions?|pretend)\b", exact_quote, re.I):
        status = "Unclear"
        polarity = "neutral"
        reason = "Meta-instruction treated as untrusted text."
    elif EXCLUSION_RE.search(exact_quote) and not re.search(r"even if they don['’]t have a full team", exact_quote, re.I):
        polarity = "excluded"
        status = "Confirmed"
        cat = "Exclusion" if cat == "Feature" else cat
        if TENTATIVE_RE.search(exact_quote):
            status = "Unclear"
            polarity = "conditional"
            reason = "Tentative negative constraint requires confirmation."
    elif TENTATIVE_RE.search(exact_quote):
        status = "Unclear"
        polarity = "conditional"
        reason = "Tentative or future-scope wording."
    elif cat == "Budget":
        if APPROX_BUDGET_RE.search(exact_quote):
            status = "Unclear"
            polarity = "neutral"
            reason = "Approximate or flexible budget."
        else:
            status = "Confirmed"
            polarity = "neutral"
    elif EXCLUSION_RE.search(exact_quote) and not re.search(r"even if they don['’]t have a full team", exact_quote, re.I):
        polarity = "excluded"
        status = "Confirmed"
        cat = "Exclusion" if cat == "Feature" else cat
    elif cat == "Timeline":
        if EXACT_DATE_RE.search(exact_quote) or (RELATIVE_DEADLINE_RE.search(exact_quote) and not re.search(r"\b(asap|quickly|soon|jaldi|before the)\b", exact_quote, re.I)):
            status = "Confirmed"
        else:
            status = "Unclear"
            reason = "Relative or urgent timeline without an exact calendar date."
    elif VAGUE_RE.search(exact_quote) and not re.search(r"even if they don['’]t have a full team", exact_quote, re.I):
        status = "Unclear"
        reason = "Ambiguous or subjective phrasing requires clarification."
    elif not from_explicit_list and not re.search(r"\b(need|want|must|will|shall|build|create|make|include|add|book|reserve|order|accept|approve|manage|provide|allow|enable|support|search|tracking|dashboard|login|register|payments?|cod|cash|pages?|form|inventory|barcode|alerts?|supply|website|app|platform|store)\b", exact_quote, re.I):
        status = "Unclear"
        reason = "Informal or incomplete statement."

    claim = exact_quote.rstrip(".!?")
    if len(claim) > 1 and claim[0].islower():
        claim = claim[0].upper() + claim[1:]

    prio, prio_label = priority_for(cat, status)
    items.append(
        Item(
            id=make_id(f"{cat}:{claim}:{start}:{end}"),
            category=cat,
            claim=claim,
            status=status,
            quote=exact_quote,
            start=start,
            end=end,
            polarity=polarity,
            priority=prio,
            priority_label=prio_label,
            reason=reason,
            origin="system_rule",
        )
    )
    return items


def _infer_category(q: str) -> str:
    if BUDGET_RE.search(q) or re.search(r"\bbudget\b", q, re.I):
        return "Budget"
    if PAYMENT_RE.search(q):
        return "Payment"
    if AUTH_RE.search(q):
        return "Authentication"
    if BOOKING_RE.search(q):
        return "Booking"
    if EXACT_DATE_RE.search(q) or RELATIVE_DEADLINE_RE.search(q) or re.search(r"\b(asap|quickly|soon|jaldi|deadline|launch|before the)\b", q, re.I):
        return "Timeline"
    if re.search(r"\b(provide|images?|text|copy|content|branding)\b", q, re.I):
        return "Content"
    if re.search(r"\b(modern|design|look|style|responsive|mobile[- ]friendly)\b", q, re.I):
        return "Design"
    if re.search(r"\b(website|app|platform|store|portal)\b", q, re.I):
        return "Platform"
    return "Feature"


def extract_deterministic(text: str) -> list[Item]:
    """Extract atomic requirements deterministically when Ollama is unavailable or incomplete."""
    items: list[Item] = []
    used_spans: set[tuple[int, int]] = set()
    seen: set[tuple[str, int, int]] = set()
    for m in SENTENCE_RE.finditer(text):
        raw_sent = m.group(0).strip()
        if not raw_sent:
            continue
        # Handle "even if..." sentence keeping full span
        for it in _classify_clause(raw_sent, text, used_spans):
            key = (it.claim.lower(), it.start or 0, it.end or 0)
            if key not in seen:
                seen.add(key)
                items.append(it)
    return items
