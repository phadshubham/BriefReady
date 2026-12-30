"""Strongly-typed Pydantic schemas for BriefReady requirement analysis."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

StatusType = Literal["Confirmed", "Unclear", "Missing"]
PolarityType = Literal["included", "excluded", "conditional", "neutral"]
OriginType = Literal["client", "ai_inferred", "system_rule", "human"]
PriorityLabel = Literal["Critical", "High", "Medium", "Low"]

ALLOWED_CATEGORIES = (
    "Project objective",
    "Platform",
    "Feature",
    "User role",
    "Design",
    "Payment",
    "Authentication",
    "Booking",
    "Budget",
    "Timeline",
    "Responsibility",
    "Integration",
    "Content",
    "Security",
    "Acceptance criteria",
    "Exclusion",
    "Scope",
    "Access",
    "Timing",
    "Other",
)


class Item(BaseModel):
    """Single atomic requirement, ambiguity, or missing decision."""

    id: str
    category: str
    claim: str
    status: StatusType
    quote: str | None = None
    start: int | None = None
    end: int | None = None
    polarity: PolarityType = "neutral"
    dependencies: list[str] = Field(default_factory=list)
    decision: str | None = None
    priority: int = 3
    priority_label: PriorityLabel = "Low"
    reason: str = ""
    question: str = ""
    origin: OriginType = "client"


class ReviewSummary(BaseModel):
    """Aggregate counts for the review header."""

    confirmed: int = 0
    unclear: int = 0
    missing: int = 0
    conflicts: int = 0


class Review(BaseModel):
    """Complete structured response for a client request review."""

    original: str
    items: list[Item]
    mode: str
    duration_ms: int = 0
    summary: ReviewSummary = Field(default_factory=ReviewSummary)
    scope_preview: str | None = None


class LLMRequirement(BaseModel):
    """Single atomic requirement extracted by the LLM."""

    model_config = ConfigDict(extra="forbid")
    claim: str
    category: str
    status: Literal["Confirmed", "Unclear"]
    polarity: PolarityType
    quote: str


class LLMExtraction(BaseModel):
    """Structured JSON output expected from Ollama."""

    model_config = ConfigDict(extra="forbid")
    requirements: list[LLMRequirement]


class Extraction(BaseModel):
    """Legacy sentence-level schema preserved for backward compatibility."""

    model_config = ConfigDict(extra="forbid")
    confirmed: list[str]
    unclear: list[str]
