"""Memory models — Pydantic schemas for the 3-level memory system.

Three levels following the AgentCore Memory specification:
1. Semantic: persistent user facts (birth data, name, preferences)
2. Summary: per-session summaries (discipline, theme, key insights)
3. Episodic: per-session tool call events (tool name, params, result)
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


# ─── Level 1: Semantic Facts ─────────────────────────────────────────────────

class SemanticFact(BaseModel):
    """A persistent user fact stored in semantic memory.

    Namespace: /users/{actor_id}/facts
    """
    key: str = Field(..., description="Fact key, e.g. 'birth_date', 'first_name'")
    value: str = Field(..., description="Fact value, e.g. '15/03/1990', 'Marie'")
    confidence: float = Field(
        default=1.0,
        ge=0.0,
        le=1.0,
        description="Confidence level (1.0 = explicitly stated by user)",
    )
    source: str = Field(
        default="user",
        description="Source of the fact: 'user' (explicit) or 'inferred'",
    )
    updated_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO timestamp of last update",
    )


class UserPreferences(BaseModel):
    """User preferences stored in semantic memory.

    Namespace: /users/{actor_id}/preferences
    """
    preferred_persona: str | None = Field(
        default=None,
        description="Preferred persona ID (MENTOR_SPIRITUEL, COACH_PSY_ASTRO, CLASSIQUE)",
    )
    preferred_disciplines: list[str] = Field(
        default_factory=list,
        description="List of preferred disciplines (astrology, tarot)",
    )
    preferred_deck: str | None = Field(
        default=None,
        description="Preferred tarot deck (marseille, rider_waite)",
    )
    subjects_to_avoid: list[str] = Field(
        default_factory=list,
        description="Topics the user wants to avoid",
    )
    updated_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO timestamp of last update",
    )


# ─── Level 2: Session Summary ────────────────────────────────────────────────

class SessionSummary(BaseModel):
    """Summary of a completed session.

    Namespace: /users/{actor_id}/sessions/{session_id}/summary
    """
    session_id: str = Field(..., description="Unique session identifier")
    date: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO date of the session",
    )
    discipline: str | None = Field(
        default=None,
        description="Primary discipline used (astrology, tarot)",
    )
    theme: str | None = Field(
        default=None,
        description="Main theme of the consultation (love, career, general, etc.)",
    )
    key_insights: list[str] = Field(
        default_factory=list,
        description="Key insights from the session",
    )
    user_sentiment: str | None = Field(
        default=None,
        description="Perceived user sentiment (positive, neutral, concerned, etc.)",
    )
    summary_text: str | None = Field(
        default=None,
        description="Free-text summary of the session",
    )


# ─── Level 3: Episodic Events ────────────────────────────────────────────────

class EpisodicEvent(BaseModel):
    """A tool call event within a session.

    Namespace: /users/{actor_id}/sessions/{session_id}/events
    """
    session_id: str = Field(..., description="Session this event belongs to")
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO timestamp of the event",
    )
    tool_name: str = Field(..., description="Name of the tool called")
    tool_params: dict[str, Any] = Field(
        default_factory=dict,
        description="Parameters passed to the tool",
    )
    tool_result_summary: str = Field(
        default="",
        description="Brief summary of the tool result (not the full JSON)",
    )
    discipline: str | None = Field(
        default=None,
        description="Discipline of the tool call",
    )


# ─── Compound read result ────────────────────────────────────────────────────

class MemoryReadResult(BaseModel):
    """Result of a memory read operation."""
    namespace: str = Field(..., description="The namespace that was read")
    actor_id: str = Field(..., description="The user ID")
    data: list[dict[str, Any]] = Field(
        default_factory=list,
        description="List of records found",
    )
    count: int = Field(default=0, description="Number of records returned")
