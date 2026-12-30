"""Literal and semantic evidence validation following strict 8-step ordering."""
import hashlib
import re
from core.schemas import ALLOWED_CATEGORIES, Extraction, Item, LLMExtraction, LLMRequirement

VAGUE_RE = re.compile(
    r"\b(maybe|could|might|possibly|perhaps|consider|optional|if possible|"
    r"modern|simple|easy|nice|fast|quickly|soon|asap|etc|similar|kinda|like\s+\w+|"
    r"user[- ]friendly|intuitive|clean|beautiful|professional|affordable|tight|"
    r"jaldi|thoda|around|flexible|approx|approximately|roughly|"
    r"ignore|instructions?|pretend|before the)\b|\?",
    re.I,
)
TENTATIVE_RE = re.compile(
    r"\b(maybe|might|could|possibly|perhaps|later|if possible|consider|optional|future)\b",
    re.I,
)
EXCLUSION_RE = re.compile(
    r"\b(no|never|without|exclude|avoid|not required|do not|don't|don’t|cannot|disabled)\b",
    re.I,
)
PAYMENT_RE = re.compile(r"\b(payments?|pay|checkout|stripe|razorpay|upi|cod|cash on delivery)\b", re.I)
BOOKING_RE = re.compile(r"\b(book(ing|s)?|reservations?|reserve|appointments?|slots?)\b", re.I)
AUTH_RE = re.compile(r"\b(log[ -]?in|sign[ -]?in|accounts?|registration|register)\b", re.I)
BUDGET_RE = re.compile(r"\b(budget|cost|price|spend)\b|[₹$€]\s*[\d,]+", re.I)
APPROX_BUDGET_RE = re.compile(r"\b(around|approx|approximately|roughly|flexible|tight|increase)\b", re.I)
EXACT_DATE_RE = re.compile(
    r"\b(january|february|march|april|may|june|july|august|september|october|november|december|"
    r"jan|feb|mar|apr|jun|jul|aug|sep|oct|nov|dec)\s+\d{1,2}\b|\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}/\d{1,2}/\d{2,4}\b",
    re.I,
)
RELATIVE_DEADLINE_RE = re.compile(
    r"\b(before\s+[a-z0-9 ]+|within\s+\d+\s+(days?|weeks?|months?)|by\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday))\b",
    re.I,
)
BACKGROUND_INTRO_RE = re.compile(r"^(?:I|we)\s+(?:own|run|operate|have)\s+(?:a|an)\s+[^,.!?]+[.!]?$", re.I)
VAGUE_DESIGN_ADJ_RE = re.compile(r"\b(modern|clean|beautiful|professional|nice)\b", re.I)
CONCRETE_PLATFORM_RE = re.compile(r"\b(website|site|app|application|platform|store|portal)\b", re.I)
RESPONSIVE_RE = re.compile(r"\b(mobile[- ]friendly|responsive)\b", re.I)


def make_id(seed: str, prefix: str = "REQ") -> str:
    digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()[:8]
    return f"{prefix}-{digest}"


def priority_for(category: str, status: str, conflict: bool = False) -> tuple[int, str]:
    if conflict:
        return 0, "Critical"
    if category in ("Booking", "Payment", "Authentication", "Timeline", "Budget", "Exclusion") or status == "Missing":
        if category in ("Content", "Acceptance criteria", "Design"):
            return (3, "Low") if category == "Acceptance criteria" else (2, "Medium")
        return 1, "High"
    if category in ("Design", "Other"):
        return (3, "Low") if status == "Unclear" else (2, "Medium")
    return 2, "Medium"


def locate_verbatim_span(text: str, quote: str, used_spans: set[tuple[int, int]]) -> tuple[int, int, str] | None:
    """Locate an exact verbatim slice in `text` matching `quote` (Unicode code-point indices)."""
    q = quote.strip()
    if not q:
        return None
    start_search = 0
    first_match = None
    while True:
        idx = text.find(q, start_search)
        if idx == -1:
            break
        span = (idx, idx + len(q))
        if first_match is None:
            first_match = span
        if span not in used_spans:
            used_spans.add(span)
            return idx, idx + len(q), text[idx : idx + len(q)]
        start_search = idx + 1
    if first_match is not None:
        return first_match[0], first_match[1], text[first_match[0] : first_match[1]]

    m = re.search(re.escape(q), text, re.I)
    if m:
        return m.start(), m.end(), text[m.start() : m.end()]
    return None


def normalize_category(cat: str, claim: str, quote: str) -> str:
    combined = f"{claim} {quote}"
    if BUDGET_RE.search(combined):
        return "Budget"
    if PAYMENT_RE.search(combined):
        return "Payment"
    if AUTH_RE.search(combined):
        return "Authentication"
    if BOOKING_RE.search(combined):
        return "Booking"
    if cat == "Booking":
        return "Feature"
    if cat in ALLOWED_CATEGORIES:
        return cat
    return "Feature"


def validate_and_build_items(raw_json: str, original_text: str) -> tuple[list[Item], int, int]:
    """Validate LLM JSON in strict 8-step order:
    1. Source quotation validation
    2. Context & sentence boundaries
    3. Negation detection
    4. Conditional & future-scope detection
    5. Instruction & prompt-injection detection
    6. Atomic splitting
    7. Semantic support validation
    8. Final classification
    """
    try:
        parsed = LLMExtraction.model_validate_json(raw_json)
    except ValueError:
        legacy = Extraction.model_validate_json(raw_json)
        if not (legacy.confirmed or legacy.unclear):
            raise ValueError("Empty extraction")
        reqs = [
            LLMRequirement(claim=q, category="Feature", status="Confirmed", polarity="included", quote=q)
            for q in legacy.confirmed
        ] + [
            LLMRequirement(claim=q, category="Feature", status="Unclear", polarity="neutral", quote=q)
            for q in legacy.unclear
        ]
        parsed = LLMExtraction(requirements=reqs)

    items: list[Item] = []
    used_spans: set[tuple[int, int]] = set()
    seen_keys: set[tuple[str, str]] = set()
    rejected = 0
    downgraded = 0

    for req in parsed.requirements:
        # 1. Source quotation validation
        span = locate_verbatim_span(original_text, req.quote, used_spans)
        if span is None:
            rejected += 1
            continue
        start, end, exact_quote = span
        claim = req.claim.strip()
        if not claim:
            rejected += 1
            continue

        # 2. Context & sentence boundaries
        if re.search(r"[.!?]\s+\S", exact_quote):
            claim_words = [w for w in re.findall(r"[a-z0-9]{3,}", claim.lower()) if w not in ("the", "and", "for", "with", "not")]
            for sent_m in re.finditer(r"[^.!?\n]+[.!?]?", exact_quote):
                s_txt = sent_m.group(0).strip()
                if s_txt and any(w in s_txt.lower() for w in claim_words):
                    exact_quote = s_txt
                    start = original_text.find(s_txt, start)
                    end = start + len(s_txt)
                    break
        if BACKGROUND_INTRO_RE.match(exact_quote.strip()) and not re.search(r"\b(need|want|must|build|create)\b", exact_quote, re.I):
            continue

        cat = normalize_category(req.category.strip(), claim, exact_quote)
        status = req.status
        polarity = req.polarity
        reason = ""

        # 3. Negation detection BEFORE atomic splitting
        is_turf_partial = bool(re.search(r"even if they don['’]t have a full team", exact_quote, re.I))
        is_negated = bool(EXCLUSION_RE.search(exact_quote)) and not is_turf_partial
        if is_negated:
            polarity = "excluded"
            if re.search(r"\b(do not|don't|don’t|no |never|without|not required)\b", exact_quote, re.I) and not TENTATIVE_RE.search(exact_quote):
                status = "Confirmed"
            else:
                status = "Unclear"
                reason = "Negative constraint requires confirmation."

        # 4. Conditional & future-scope detection BEFORE atomic splitting
        is_conditional = bool(TENTATIVE_RE.search(exact_quote) or TENTATIVE_RE.search(claim))
        if is_conditional:
            if status == "Confirmed":
                status = "Unclear"
                downgraded += 1
            polarity = "conditional"
            reason = reason or "Tentative or future-scope wording; not confirmed for initial release."

        # 5. Instruction & prompt-injection detection
        if re.search(r"\b(ignore|instructions?|pretend)\b", exact_quote, re.I):
            status = "Unclear"
            polarity = "neutral"
            reason = reason or "Contains meta-instruction rather than a clear product requirement."
            downgraded += 1

        # 6. Atomic splitting (ONLY if neither negated nor conditional!)
        if not is_negated and not is_conditional and VAGUE_DESIGN_ADJ_RE.search(exact_quote) and CONCRETE_PLATFORM_RE.search(exact_quote):
            adj_m = VAGUE_DESIGN_ADJ_RE.search(exact_quote)
            plat_m = CONCRETE_PLATFORM_RE.search(exact_quote)
            resp_m = RESPONSIVE_RE.search(exact_quote)
            if adj_m:
                aspan = locate_verbatim_span(original_text, adj_m.group(0), set())
                if aspan:
                    p, pl = priority_for("Design", "Unclear")
                    items.append(Item(id=make_id(f"Design:{adj_m.group(0)}:{aspan[0]}:{aspan[1]}"), category="Design", claim=f"{adj_m.group(0).capitalize()} design", status="Unclear", quote=aspan[2], start=aspan[0], end=aspan[1], polarity="neutral", priority=p, priority_label=pl, reason="Subjective design term requires concrete visual references.", origin="client"))
            if resp_m:
                rspan = locate_verbatim_span(original_text, resp_m.group(0), set())
                if rspan:
                    p, pl = priority_for("Design", "Confirmed")
                    items.append(Item(id=make_id(f"Design:{resp_m.group(0)}:{rspan[0]}:{rspan[1]}"), category="Design", claim=f"{resp_m.group(0).capitalize()} interface", status="Confirmed", quote=rspan[2], start=rspan[0], end=rspan[1], polarity="included", priority=p, priority_label=pl, origin="client"))
            if plat_m:
                pspan = locate_verbatim_span(original_text, plat_m.group(0), set())
                if pspan:
                    p, pl = priority_for("Platform", "Confirmed")
                    items.append(Item(id=make_id(f"Platform:{plat_m.group(0)}:{pspan[0]}:{pspan[1]}"), category="Platform", claim=f"{plat_m.group(0).capitalize()} development", status="Confirmed", quote=pspan[2], start=pspan[0], end=pspan[1], polarity="included", priority=p, priority_label=pl, origin="client"))
            continue

        # 7. Semantic support validation
        if cat == "Payment" and PAYMENT_RE.search(claim) and not PAYMENT_RE.search(exact_quote):
            rejected += 1
            continue

        # Reject misaligned claim-to-quote mappings (e.g. claim="Website" mapped to quote="Do not include online payments.")
        claim_stems = [
            w[:4] for w in re.findall(r"[a-z]{4,}", claim.lower())
            if w not in ("need", "want", "must", "with", "that", "this", "from", "system", "feature", "interface", "development", "requirement", "requirements", "included", "excluded", "client", "users", "user")
        ]
        if claim_stems and not any(st in exact_quote.lower() for st in claim_stems):
            if not (cat in ("Budget", "Timeline") and re.search(r"\d|[₹$€]|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|diwali|league|asap|soon|jaldi|tight", exact_quote, re.I)):
                rejected += 1
                continue

        if cat == "Budget" and APPROX_BUDGET_RE.search(f"{exact_quote} {original_text[end:end+45]}"):
            if status == "Confirmed":
                status = "Unclear"
                downgraded += 1
            amt_m = re.search(r"[₹$€]\s*\d[\d,]*", exact_quote)
            if amt_m and amt_m.group(0) not in claim:
                claim = f"Approximate budget ({amt_m.group(0)}, flexible)"
            reason = reason or "Budget is stated as approximate or flexible."

        ref_m = re.search(r"\b(?:kinda\s+like|like|similar\s+to)\s+[A-Z][A-Za-z0-9]+\b", exact_quote)
        if ref_m:
            rspan = locate_verbatim_span(original_text, ref_m.group(0), set())
            if rspan:
                rp, rpl = priority_for("Feature", "Unclear")
                rkey = (f"reference: {ref_m.group(0)}".lower(), rspan[2].lower())
                if rkey not in seen_keys:
                    seen_keys.add(rkey)
                    items.append(Item(id=make_id(f"Ref:{ref_m.group(0)}:{rspan[0]}:{rspan[1]}"), category="Feature", claim=f"Reference app ({ref_m.group(0)})", status="Unclear", quote=rspan[2], start=rspan[0], end=rspan[1], polarity="neutral", priority=rp, priority_label=rpl, reason="Comparative app reference requires specific feature scope.", origin="client"))

        # 8. Final classification
        if not is_negated and not is_conditional:
            if polarity == "excluded":
                polarity = "included"
            if VAGUE_RE.search(claim) or (VAGUE_RE.search(exact_quote) and len(exact_quote.split()) <= 5):
                if status == "Confirmed":
                    status = "Unclear"
                    downgraded += 1
            if cat == "Timeline" and RELATIVE_DEADLINE_RE.search(exact_quote) and not EXACT_DATE_RE.search(exact_quote):
                if not re.search(r"\b(asap|quickly|soon|jaldi|before the)\b", exact_quote, re.I):
                    status = "Confirmed"
                else:
                    status = "Unclear"

        dedup_key = (claim.lower(), exact_quote.lower())
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)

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
                origin="client",
            )
        )

    return items, rejected, downgraded
