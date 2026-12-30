"""Natural, client-friendly clarification question generation and prioritization."""
import re
from core.schemas import Item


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
            item.question = "What is your target budget range, and which features are highest priority if scope needs to fit it?"
        elif re.search(r"\b(maybe|might|later|if possible|optional)\b", q_text):
            item.question = f"Should “{item.claim}” be included in the initial launch or deferred to a later phase?"
        elif re.search(r"\b(similar|like\s+\w+|kinda)\b", q_text):
            item.question = "Which specific workflows from that reference app are essential for your first version?"
        elif re.search(r"\b(ignore|instructions?|pretend)\b", q_text):
            item.question = "Please confirm whether this instruction was pasted accidentally or represents a real requirement."
        else:
            item.question = f"Could you clarify the exact scope and expected behavior for “{item.claim}”?"
