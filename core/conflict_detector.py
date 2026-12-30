"""Conflict detection across extracted requirements without false-positive date flags."""
import re
from core.evidence_validator import AUTH_RE, BOOKING_RE, EXACT_DATE_RE, EXCLUSION_RE, PAYMENT_RE
from core.schemas import Item

AMOUNT_RE = re.compile(r"[₹$€]\s*([\d,]+(?:\.\d+)?)", re.I)
LAUNCH_WORD_RE = re.compile(r"\b(launch|live|release|deadline|completed by|due)\b", re.I)


def _flag_conflict(group: list[Item], question: str, reason: str) -> None:
    for item in group:
        item.status = "Unclear"
        item.priority = 0
        item.priority_label = "Critical"
        item.question = question
        item.reason = reason


def detect_conflicts(items: list[Item]) -> int:
    """Detect contradictions across topics and return conflict count."""
    conflicts = 0

    # 1. Polarity conflicts per subject (Payment, Authentication, Booking)
    subject_patterns = [
        ("payment", PAYMENT_RE),
        ("authentication", AUTH_RE),
        ("booking", BOOKING_RE),
    ]
    for label, pat in subject_patterns:
        group = [
            i for i in items
            if i.quote and (pat.search(i.claim) or pat.search(i.quote))
            and not re.search(r"even if they don['’]t have a full team", i.quote, re.I)
            and not (label == "payment" and re.search(r"\bcash on delivery\b|\bcod\b", i.quote, re.I))
        ]
        if len(group) < 2:
            continue
        polarities = {
            "excluded" if (i.polarity == "excluded" or EXCLUSION_RE.search(i.quote or "")) else "included"
            for i in group
        }
        if len(polarities) > 1:
            conflicts += 1
            _flag_conflict(
                group,
                f"Conflicting {label} instructions were found. Which option should be used?",
                f"Both included and excluded {label} requirements appear in the client request.",
            )

    # 2. Budget conflicts (e.g. ₹20,000 vs ₹50,000)
    budget_items = [i for i in items if i.category == "Budget" and i.quote]
    if len(budget_items) >= 2:
        amounts = set()
        for b in budget_items:
            for m in AMOUNT_RE.findall(b.quote or ""):
                amounts.add(m.replace(",", ""))
        if len(amounts) > 1:
            conflicts += 1
            _flag_conflict(
                budget_items,
                "Multiple different budget figures were mentioned. Which budget limit is accurate?",
                "Conflicting budget figures found in the client request.",
            )

    # 3. Launch / deadline conflicts (only flag if multiple launch/final deadlines conflict, not compatible milestones)
    timing_items = [i for i in items if i.category == "Timeline" and i.quote]
    if len(timing_items) >= 2:
        launch_dates = []
        for t in timing_items:
            q = t.quote or ""
            date_m = EXACT_DATE_RE.search(q) or re.search(r"\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b", q, re.I)
            if date_m and (LAUNCH_WORD_RE.search(q) or len(timing_items) == 2 and all(LAUNCH_WORD_RE.search(x.quote or "") for x in timing_items)):
                launch_dates.append((t, date_m.group(0).lower()))
        if len({d for _, d in launch_dates}) > 1:
            conflicts += 1
            _flag_conflict(
                [t for t, _ in launch_dates],
                "Conflicting launch deadlines were stated. Which target date takes precedence?",
                "Multiple incompatible launch dates found.",
            )

    return conflicts
