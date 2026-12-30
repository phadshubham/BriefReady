"""Natural, client-friendly clarification question generation and intent-based deduplication."""
import re
from core.schemas import Item


def _question_intent(item: Item) -> str:
    """Assign a canonical decision-intent key so semantically duplicate questions merge."""
    q_low = item.question.lower()
    if item.priority == 0:
        return f"conflict:{item.category.lower()}"
    if re.search(r"(reference designs|visual style)", q_low):
        return "intent:design_refs"
    if item.id in ("exact_date", "date") or item.category == "Timeline" or re.search(r"(exact.*date|launch date|league start date)", q_low):
        return "intent:launch_date"
    if re.search(r"(core steps|wait for later)", q_low):
        return "intent:mvp_scope"
    if item.id == "team" or re.search(r"without a full team", q_low):
        return "intent:partial_teams"
    if item.id == "slots" or re.search(r"(double bookings|availability)", q_low):
        return "intent:availability"
    if item.id == "gateway" or re.search(r"payment gateway", q_low):
        return "intent:payment_gateway"
    if item.id == "pages" or re.search(r"specific pages", q_low):
        return "intent:pages"
    if item.id == "assets" or re.search(r"text, images, and branding", q_low):
        return "intent:content_owner"
    if item.id == "done" or re.search(r"final sign-off|final approval", q_low):
        return "intent:acceptance_criteria"
    if item.category == "Budget" or re.search(r"(budget|soft cap|target estimate)", q_low):
        return "intent:budget_cap"
    return f"item:{item.id}"


def generate_questions(items: list[Item]) -> None:
    """Populate clear, non-generic clarification questions for Unclear items."""
    for item in items:
        if item.status != "Unclear" or item.priority == 0 or item.question:
            continue
        q_text = f"{item.claim} {item.quote or ''}".lower()

        if re.search(r"\b(modern|clean|beautiful|professional|nice)\b", q_text):
            item.question = "Could you share 2–3 reference designs or websites that reflect the visual style you prefer?"
            if re.search(r"\b(asap|quickly|soon|jaldi)\b", q_text):
                item.question += " What is the latest acceptable launch date?"
        elif re.search(r"\b(simple|easy|intuitive)\b", q_text):
            item.question = "Which core steps must users complete in the first release, and what can wait for later?"
        elif re.search(r"\b(league)\b", q_text):
            item.question = "What is the exact league start date, and how much buffer should be reserved for testing before launch?"
        elif re.search(r"\b(asap|quickly|soon|jaldi)\b", q_text):
            item.question = "What is the latest acceptable launch date for the first release?"
        elif item.category == "Budget" or re.search(r"\b(budget|tight)\b", q_text):
            amt = re.search(r"[₹$€]\s*\d[\d,]*", item.claim + " " + (item.quote or ""))
            if amt and re.search(r"\b(approx|approximately|around|flexible|increase)\b", q_text):
                item.question = f"Is {amt.group(0)} a target estimate or a soft cap, and what would justify increasing it?"
            else:
                item.question = "What is your target budget range, and which features are highest priority if scope needs to fit it?"
        elif re.search(r"\b(maybe|might|later|if possible|optional)\b", q_text):
            item.question = f"Should “{item.claim}” be included in the initial launch or deferred to a later phase?"
        elif re.search(r"\b(similar|like\s+\w+|kinda)\b", q_text):
            item.question = "Which specific workflows from that reference app are essential for your first version?"
        elif re.search(r"\b(ignore|instructions?|pretend)\b", q_text):
            item.question = "Please confirm whether this instruction was pasted accidentally or represents a real requirement."
        else:
            item.question = f"Could you clarify the exact scope and expected behavior for “{item.claim}”?"


def deduplicate_questions(items: list[Item]) -> None:
    """Remove semantically duplicate questions, keeping the highest-priority / client-anchored one."""
    # Sort candidate question-holders by priority (0 first), then prefer client-quoted items over generic missing items
    candidates = [i for i in items if i.question]
    candidates.sort(key=lambda i: (i.priority, 0 if i.quote else 1))
    seen_intents: set[str] = set()
    for item in candidates:
        intent = _question_intent(item)
        if intent in seen_intents:
            item.question = ""
        else:
            seen_intents.add(intent)
