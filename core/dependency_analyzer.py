"""Multi-domain dependency and risk analysis for missing project decisions."""
import re
from core.evidence_validator import EXACT_DATE_RE
from core.schemas import Item


def _add_missing(
    items: list[Item],
    key: str,
    category: str,
    claim: str,
    question: str,
    priority: int,
    priority_label: str,
    reason: str,
    deps: list[str] | None = None,
) -> None:
    if any(i.id == key for i in items):
        return
    items.append(
        Item(
            id=key,
            category=category,
            claim=claim,
            status="Missing",
            quote=None,
            start=None,
            end=None,
            polarity="neutral",
            dependencies=deps or [],
            decision=None,
            priority=priority,
            priority_label=priority_label,
            reason=reason,
            question=question,
            origin="system_rule",
        )
    )


def analyze_dependencies(items: list[Item], full_text: str) -> None:
    """Append domain-relevant missing decisions linked to extracted requirements."""
    lower = full_text.lower()

    confirmed_non_timing = [i for i in items if i.status == "Confirmed" and i.category != "Timeline"]
    if not confirmed_non_timing:
        _add_missing(
            items,
            "goal",
            "Project objective",
            "First-release scope & target users",
            "Who are the primary users, and what core actions must work in the first release?",
            1,
            "High",
            "No concrete functional requirement is confirmed yet; starting build risks wasted effort.",
        )

    # Booking & Turf partial-team dependencies
    bookings = [
        i for i in items
        if i.category == "Booking" and i.polarity != "excluded"
    ]
    confirmed_bookings = [i for i in bookings if i.status == "Confirmed"]
    if confirmed_bookings and re.search(r"without a full team|don['’]t have a full team", full_text, re.I) and not re.search(r"join open matches|recruit", full_text, re.I):
        _add_missing(
            items,
            "team",
            "Partial teams",
            "Partial-team booking workflow",
            "How should players without a full team book a game (whole turf, open match joining, or team recruitment)?",
            1,
            "High",
            "Directly determines data model, match capacity, and booking UX; high rework risk if assumed.",
            [i.id for i in confirmed_bookings],
        )

    if bookings and not re.search(r"\b(slots?|availability|calendar|schedule)\b", lower):
        _add_missing(
            items,
            "slots",
            "Booking",
            "Availability & double-booking rules",
            "How should slot availability be checked and double bookings prevented?",
            2,
            "Medium",
            "Prevents overlapping reservations and defines calendar/concurrency logic.",
            [i.id for i in bookings],
        )

    # Payment dependencies (only if online payment is explicitly included, NOT when COD-only or excluded)
    included_payments = [
        i for i in items
        if i.category == "Payment" and i.polarity == "included" and i.status == "Confirmed"
        and not re.search(r"\bcash on delivery\b|\bcod\b", i.quote or "", re.I)
    ]
    if included_payments:
        _add_missing(
            items,
            "gateway",
            "Payment",
            "Payment gateway & refund policy",
            "Which payment gateway should be integrated, and what are the cancellation/refund rules?",
            1,
            "High",
            "Requires merchant onboarding, webhook failure handling, and refund state machine.",
            [i.id for i in included_payments],
        )

    # E-commerce dependencies
    ecom_items = [i for i in items if re.search(r"\b(store|cart|product|order tracking|e-commerce)\b", f"{i.claim} {i.quote or ''}", re.I)]
    if ecom_items and not re.search(r"\b(shipping|delivery|pickup)\b", lower):
        _add_missing(
            items,
            "fulfillment",
            "Feature",
            "Shipping & order fulfillment rules",
            "How will orders be fulfilled or delivered, and who updates order tracking statuses?",
            2,
            "Medium",
            "Order tracking requires defined fulfillment states and admin workflow.",
            [i.id for i in ecom_items[:2]],
        )

    # Healthcare / clinic dependencies
    health_items = [i for i in items if re.search(r"\b(clinic|patient|doctor|medical|consultation)\b", f"{i.claim} {i.quote or ''}", re.I)]
    if health_items and not re.search(r"\b(cancel|reschedule|reminder|privacy|hipaa)\b", lower):
        _add_missing(
            items,
            "clinic_rules",
            "Security",
            "Rescheduling & patient data privacy",
            "What are the appointment cancellation/rescheduling rules, and what patient data must be stored securely?",
            2,
            "Medium",
            "Healthcare scheduling needs clear privacy boundaries and slot release rules.",
            [i.id for i in health_items[:2]],
        )

    # Inventory dependencies
    inv_items = [i for i in items if re.search(r"\b(warehouse|inventory|barcode|stock|supplier)\b", f"{i.claim} {i.quote or ''}", re.I)]
    if inv_items and not re.search(r"\b(threshold|reorder|role|permission)\b", lower):
        _add_missing(
            items,
            "inv_rules",
            "Feature",
            "Low-stock thresholds & user roles",
            "Who configures low-stock alert thresholds, and what roles can adjust inventory or supplier records?",
            2,
            "Medium",
            "Stock alerts and supplier edits require role permissions and threshold rules.",
            [i.id for i in inv_items[:2]],
        )

    # Website page list (only if website mentioned and pages not listed)
    if re.search(r"\b(website|site|web page)\b", lower) and not re.search(r"\b(pages?|sections?|home|about|contact)\b", lower):
        _add_missing(
            items,
            "pages",
            "Platform",
            "Essential pages & user actions",
            "Which specific pages and user actions are required for launch?",
            1,
            "High",
            "Defines navigation structure and prevents unbudgeted page additions.",
        )

    # Deadline check: if no Timeline item or only relative/vague timeline without exact calendar date
    has_exact_date = any(i.category == "Timeline" and i.quote and EXACT_DATE_RE.search(i.quote) for i in items)
    has_any_timeline = any(i.category == "Timeline" for i in items)
    if not has_any_timeline:
        _add_missing(
            items,
            "date",
            "Timeline",
            "Target launch date",
            "What is the target launch date or hard deadline?",
            2,
            "Medium",
            "Schedule drives scope prioritization and testing buffer.",
        )
    elif not has_exact_date:
        timeline_ids = [i.id for i in items if i.category == "Timeline"]
        _add_missing(
            items,
            "exact_date",
            "Timeline",
            "Exact calendar launch date",
            "What is the exact calendar date for launch, and how much time should be reserved for testing?",
            1,
            "High",
            "Relative or urgent deadlines need a concrete date for milestone planning.",
            timeline_ids,
        )

    # Content ownership (only if website/content not already owned by client)
    has_content = any(i.category == "Content" for i in items)
    if re.search(r"\b(website|site|page|store|portfolio)\b", lower) and not has_content:
        _add_missing(
            items,
            "assets",
            "Responsibility",
            "Content & media ownership",
            "Who will provide the text, images, and branding assets, and by when?",
            3,
            "Low",
            "Missing content is a common cause of launch delays.",
        )

    # Acceptance criteria
    if not re.search(r"\b(acceptance criteria|done when|approved when)\b", lower):
        _add_missing(
            items,
            "done",
            "Acceptance criteria",
            "Final approval criteria",
            "What specific workflows should we demonstrate for final sign-off?",
            3,
            "Low",
            "Establishes an objective definition of done before delivery.",
        )
