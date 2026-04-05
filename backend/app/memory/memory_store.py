"""Abstract memory store interface.

Defines the MemoryStore ABC so that concrete backends (SQLite, AgentCore Memory, etc.)
can be swapped without changing the tools layer.
"""

from __future__ import annotations

import os
from abc import ABC, abstractmethod
from typing import Any

from app.memory.models import (
    EpisodicEvent,
    SemanticFact,
    SessionSummary,
    UserPreferences,
)


class MemoryStore(ABC):
    """Abstract base class for all memory store backends."""

    # ─── Level 1: Semantic Facts ─────────────────────────────────────────

    @abstractmethod
    def write_semantic(self, actor_id: str, facts: list[SemanticFact]) -> int:
        """Write or update semantic facts for a user.

        Args:
            actor_id: User identifier.
            facts: List of SemanticFact to persist.

        Returns:
            Number of facts written.
        """

    @abstractmethod
    def read_semantic(self, actor_id: str) -> list[dict[str, Any]]:
        """Read all semantic facts for a user.

        Args:
            actor_id: User identifier.

        Returns:
            List of fact dicts with keys: key, value, confidence, source, updated_at.
        """

    @abstractmethod
    def read_semantic_fact(self, actor_id: str, key: str) -> dict[str, Any] | None:
        """Read a specific semantic fact.

        Args:
            actor_id: User identifier.
            key: Fact key to look up.

        Returns:
            Fact dict or None if not found.
        """

    @abstractmethod
    def delete_semantic(self, actor_id: str, key: str) -> bool:
        """Delete a specific semantic fact.

        Returns:
            True if a fact was deleted.
        """

    # ─── Level 1b: User Preferences ─────────────────────────────────────

    @abstractmethod
    def write_preferences(self, actor_id: str, prefs: UserPreferences) -> None:
        """Write or update user preferences.

        Args:
            actor_id: User identifier.
            prefs: UserPreferences to persist.
        """

    @abstractmethod
    def read_preferences(self, actor_id: str) -> dict[str, Any] | None:
        """Read user preferences.

        Args:
            actor_id: User identifier.

        Returns:
            Preferences dict or None if not found.
        """

    # ─── Level 2: Session Summaries ─────────────────────────────────────

    @abstractmethod
    def write_summary(self, actor_id: str, summary: SessionSummary) -> None:
        """Write or update a session summary.

        Args:
            actor_id: User identifier.
            summary: SessionSummary to persist.
        """

    @abstractmethod
    def read_summary(self, actor_id: str, session_id: str) -> dict[str, Any] | None:
        """Read a session summary.

        Args:
            actor_id: User identifier.
            session_id: Session to look up.

        Returns:
            Summary dict or None if not found.
        """

    @abstractmethod
    def read_all_summaries(self, actor_id: str, limit: int = 10) -> list[dict[str, Any]]:
        """Read the most recent session summaries for a user.

        Args:
            actor_id: User identifier.
            limit: Max number of summaries to return.

        Returns:
            List of summary dicts, most recent first.
        """

    # ─── Level 3: Episodic Events ───────────────────────────────────────

    @abstractmethod
    def write_episodic(self, actor_id: str, event: EpisodicEvent) -> int:
        """Append an episodic event to a session.

        Args:
            actor_id: User identifier.
            event: EpisodicEvent to persist.

        Returns:
            The auto-incremented event ID.
        """

    @abstractmethod
    def read_episodic(self, actor_id: str, session_id: str) -> list[dict[str, Any]]:
        """Read all episodic events for a session.

        Args:
            actor_id: User identifier.
            session_id: Session to look up.

        Returns:
            List of event dicts, ordered by timestamp.
        """

    @abstractmethod
    def read_recent_episodic(self, actor_id: str, limit: int = 20) -> list[dict[str, Any]]:
        """Read the most recent episodic events across all sessions.

        Args:
            actor_id: User identifier.
            limit: Max events to return.

        Returns:
            List of event dicts, most recent first.
        """

    # ─── Lifecycle ──────────────────────────────────────────────────────

    @abstractmethod
    def reset_db(self) -> None:
        """Drop all data and reinitialize. Used for testing."""

    @abstractmethod
    def close_connection(self) -> None:
        """Release any resources held by this store."""


# ─── Singleton + factory ────────────────────────────────────────────────────

_store_instance: MemoryStore | None = None


def get_store() -> MemoryStore:
    """Return the active MemoryStore singleton.

    The backend is selected by the MEMORY_BACKEND env var:
    - "sqlite" (default): SQLiteMemoryStore
    - Future: "agentcore", etc.
    """
    global _store_instance
    if _store_instance is None:
        backend = os.getenv("MEMORY_BACKEND", "sqlite").lower()
        if backend == "sqlite":
            from app.memory.sqlite_store import SQLiteMemoryStore
            _store_instance = SQLiteMemoryStore()
        else:
            raise ValueError(f"Unknown MEMORY_BACKEND: {backend!r}")
    return _store_instance
