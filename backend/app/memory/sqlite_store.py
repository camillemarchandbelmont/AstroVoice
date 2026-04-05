"""SQLite memory store — 3-level memory persistence.

Implements the same interface as AgentCore Memory but backed by SQLite.
Thread-safe, synchronous (Strands tools are sync), with lazy DB init.

Tables:
- semantic_facts: key-value user facts (birth_date, first_name, etc.)
- user_preferences: user preferences (persona, disciplines, deck)
- session_summaries: per-session summaries
- episodic_events: per-session tool call events
"""

from __future__ import annotations

import json
import logging
import os
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.memory.models import (
    EpisodicEvent,
    MemoryReadResult,
    SemanticFact,
    SessionSummary,
    UserPreferences,
)

logger = logging.getLogger(__name__)

# Default DB path — can be overridden via MEMORY_DB_PATH env var
DEFAULT_DB_PATH = Path(__file__).parent / "data" / "memory.db"
DB_PATH = Path(os.getenv("MEMORY_DB_PATH", str(DEFAULT_DB_PATH)))

# Thread-local connections
_local = threading.local()
_init_lock = threading.Lock()
_db_initialized = False


# ─── Connection management ────────────────────────────────────────────────────

def _get_connection() -> sqlite3.Connection:
    """Get a thread-local SQLite connection, creating if needed."""
    global _db_initialized
    conn = getattr(_local, "conn", None)
    if conn is None:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        _local.conn = conn

    if not _db_initialized:
        with _init_lock:
            if not _db_initialized:
                _create_tables(conn)
                _db_initialized = True

    return conn


def _create_tables(conn: sqlite3.Connection) -> None:
    """Create all memory tables if they don't exist."""
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS semantic_facts (
            actor_id    TEXT NOT NULL,
            key         TEXT NOT NULL,
            value       TEXT NOT NULL,
            confidence  REAL NOT NULL DEFAULT 1.0,
            source      TEXT NOT NULL DEFAULT 'user',
            updated_at  TEXT NOT NULL,
            PRIMARY KEY (actor_id, key)
        );

        CREATE TABLE IF NOT EXISTS user_preferences (
            actor_id              TEXT PRIMARY KEY,
            preferred_persona     TEXT,
            preferred_disciplines TEXT NOT NULL DEFAULT '[]',
            preferred_deck        TEXT,
            subjects_to_avoid     TEXT NOT NULL DEFAULT '[]',
            updated_at            TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS session_summaries (
            actor_id      TEXT NOT NULL,
            session_id    TEXT NOT NULL,
            date          TEXT NOT NULL,
            discipline    TEXT,
            theme         TEXT,
            key_insights  TEXT NOT NULL DEFAULT '[]',
            user_sentiment TEXT,
            summary_text  TEXT,
            PRIMARY KEY (actor_id, session_id)
        );

        CREATE TABLE IF NOT EXISTS episodic_events (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            actor_id            TEXT NOT NULL,
            session_id          TEXT NOT NULL,
            timestamp           TEXT NOT NULL,
            tool_name           TEXT NOT NULL,
            tool_params         TEXT NOT NULL DEFAULT '{}',
            tool_result_summary TEXT NOT NULL DEFAULT '',
            discipline          TEXT
        );

        CREATE INDEX IF NOT EXISTS idx_episodic_actor_session
            ON episodic_events(actor_id, session_id);
    """)
    conn.commit()
    logger.info("Memory tables initialized in %s", DB_PATH)


def reset_db() -> None:
    """Drop all tables and reinitialize. Used for testing."""
    global _db_initialized
    conn = _get_connection()
    conn.executescript("""
        DROP TABLE IF EXISTS semantic_facts;
        DROP TABLE IF EXISTS user_preferences;
        DROP TABLE IF EXISTS session_summaries;
        DROP TABLE IF EXISTS episodic_events;
    """)
    conn.commit()
    _db_initialized = False
    _create_tables(conn)


def close_connection() -> None:
    """Close the thread-local connection."""
    global _db_initialized
    conn = getattr(_local, "conn", None)
    if conn is not None:
        conn.close()
        _local.conn = None
    _db_initialized = False


# ─── Level 1: Semantic Facts ─────────────────────────────────────────────────

def write_semantic(actor_id: str, facts: list[SemanticFact]) -> int:
    """Write or update semantic facts for a user.

    Uses UPSERT (INSERT OR REPLACE) to handle both new and existing facts.

    Args:
        actor_id: User identifier.
        facts: List of SemanticFact to persist.

    Returns:
        Number of facts written.
    """
    conn = _get_connection()
    now = datetime.now(timezone.utc).isoformat()
    for fact in facts:
        conn.execute(
            """INSERT OR REPLACE INTO semantic_facts
               (actor_id, key, value, confidence, source, updated_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (actor_id, fact.key, fact.value, fact.confidence, fact.source, now),
        )
    conn.commit()
    logger.debug("Wrote %d semantic facts for actor=%s", len(facts), actor_id)
    return len(facts)


def read_semantic(actor_id: str) -> list[dict[str, Any]]:
    """Read all semantic facts for a user.

    Args:
        actor_id: User identifier.

    Returns:
        List of fact dicts with keys: key, value, confidence, source, updated_at.
    """
    conn = _get_connection()
    rows = conn.execute(
        "SELECT key, value, confidence, source, updated_at FROM semantic_facts WHERE actor_id = ?",
        (actor_id,),
    ).fetchall()
    return [dict(row) for row in rows]


def read_semantic_fact(actor_id: str, key: str) -> dict[str, Any] | None:
    """Read a specific semantic fact.

    Args:
        actor_id: User identifier.
        key: Fact key to look up.

    Returns:
        Fact dict or None if not found.
    """
    conn = _get_connection()
    row = conn.execute(
        "SELECT key, value, confidence, source, updated_at FROM semantic_facts WHERE actor_id = ? AND key = ?",
        (actor_id, key),
    ).fetchone()
    return dict(row) if row else None


def delete_semantic(actor_id: str, key: str) -> bool:
    """Delete a specific semantic fact.

    Returns:
        True if a fact was deleted.
    """
    conn = _get_connection()
    cursor = conn.execute(
        "DELETE FROM semantic_facts WHERE actor_id = ? AND key = ?",
        (actor_id, key),
    )
    conn.commit()
    return cursor.rowcount > 0


# ─── Level 1b: User Preferences ──────────────────────────────────────────────

def write_preferences(actor_id: str, prefs: UserPreferences) -> None:
    """Write or update user preferences.

    Args:
        actor_id: User identifier.
        prefs: UserPreferences to persist.
    """
    conn = _get_connection()
    now = datetime.now(timezone.utc).isoformat()
    conn.execute(
        """INSERT OR REPLACE INTO user_preferences
           (actor_id, preferred_persona, preferred_disciplines, preferred_deck,
            subjects_to_avoid, updated_at)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            actor_id,
            prefs.preferred_persona,
            json.dumps(prefs.preferred_disciplines),
            prefs.preferred_deck,
            json.dumps(prefs.subjects_to_avoid),
            now,
        ),
    )
    conn.commit()
    logger.debug("Wrote preferences for actor=%s", actor_id)


def read_preferences(actor_id: str) -> dict[str, Any] | None:
    """Read user preferences.

    Args:
        actor_id: User identifier.

    Returns:
        Preferences dict or None if not found.
    """
    conn = _get_connection()
    row = conn.execute(
        """SELECT preferred_persona, preferred_disciplines, preferred_deck,
                  subjects_to_avoid, updated_at
           FROM user_preferences WHERE actor_id = ?""",
        (actor_id,),
    ).fetchone()
    if row is None:
        return None
    d = dict(row)
    d["preferred_disciplines"] = json.loads(d["preferred_disciplines"])
    d["subjects_to_avoid"] = json.loads(d["subjects_to_avoid"])
    return d


# ─── Level 2: Session Summaries ──────────────────────────────────────────────

def write_summary(actor_id: str, summary: SessionSummary) -> None:
    """Write or update a session summary.

    Args:
        actor_id: User identifier.
        summary: SessionSummary to persist.
    """
    conn = _get_connection()
    conn.execute(
        """INSERT OR REPLACE INTO session_summaries
           (actor_id, session_id, date, discipline, theme, key_insights,
            user_sentiment, summary_text)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            actor_id,
            summary.session_id,
            summary.date,
            summary.discipline,
            summary.theme,
            json.dumps(summary.key_insights),
            summary.user_sentiment,
            summary.summary_text,
        ),
    )
    conn.commit()
    logger.debug("Wrote summary for actor=%s session=%s", actor_id, summary.session_id)


def read_summary(actor_id: str, session_id: str) -> dict[str, Any] | None:
    """Read a session summary.

    Args:
        actor_id: User identifier.
        session_id: Session to look up.

    Returns:
        Summary dict or None if not found.
    """
    conn = _get_connection()
    row = conn.execute(
        """SELECT session_id, date, discipline, theme, key_insights,
                  user_sentiment, summary_text
           FROM session_summaries WHERE actor_id = ? AND session_id = ?""",
        (actor_id, session_id),
    ).fetchone()
    if row is None:
        return None
    d = dict(row)
    d["key_insights"] = json.loads(d["key_insights"])
    return d


def read_all_summaries(actor_id: str, limit: int = 10) -> list[dict[str, Any]]:
    """Read the most recent session summaries for a user.

    Args:
        actor_id: User identifier.
        limit: Max number of summaries to return.

    Returns:
        List of summary dicts, most recent first.
    """
    conn = _get_connection()
    rows = conn.execute(
        """SELECT session_id, date, discipline, theme, key_insights,
                  user_sentiment, summary_text
           FROM session_summaries WHERE actor_id = ?
           ORDER BY date DESC LIMIT ?""",
        (actor_id, limit),
    ).fetchall()
    results = []
    for row in rows:
        d = dict(row)
        d["key_insights"] = json.loads(d["key_insights"])
        results.append(d)
    return results


# ─── Level 3: Episodic Events ────────────────────────────────────────────────

def write_episodic(actor_id: str, event: EpisodicEvent) -> int:
    """Append an episodic event to a session.

    Args:
        actor_id: User identifier.
        event: EpisodicEvent to persist.

    Returns:
        The auto-incremented event ID.
    """
    conn = _get_connection()
    cursor = conn.execute(
        """INSERT INTO episodic_events
           (actor_id, session_id, timestamp, tool_name, tool_params,
            tool_result_summary, discipline)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            actor_id,
            event.session_id,
            event.timestamp,
            event.tool_name,
            json.dumps(event.tool_params),
            event.tool_result_summary,
            event.discipline,
        ),
    )
    conn.commit()
    logger.debug(
        "Wrote episodic event for actor=%s session=%s tool=%s",
        actor_id, event.session_id, event.tool_name,
    )
    return cursor.lastrowid  # type: ignore[return-value]


def read_episodic(actor_id: str, session_id: str) -> list[dict[str, Any]]:
    """Read all episodic events for a session.

    Args:
        actor_id: User identifier.
        session_id: Session to look up.

    Returns:
        List of event dicts, ordered by timestamp.
    """
    conn = _get_connection()
    rows = conn.execute(
        """SELECT id, session_id, timestamp, tool_name, tool_params,
                  tool_result_summary, discipline
           FROM episodic_events WHERE actor_id = ? AND session_id = ?
           ORDER BY timestamp ASC""",
        (actor_id, session_id),
    ).fetchall()
    results = []
    for row in rows:
        d = dict(row)
        d["tool_params"] = json.loads(d["tool_params"])
        results.append(d)
    return results


def read_recent_episodic(
    actor_id: str, limit: int = 20
) -> list[dict[str, Any]]:
    """Read the most recent episodic events across all sessions.

    Args:
        actor_id: User identifier.
        limit: Max events to return.

    Returns:
        List of event dicts, most recent first.
    """
    conn = _get_connection()
    rows = conn.execute(
        """SELECT id, session_id, timestamp, tool_name, tool_params,
                  tool_result_summary, discipline
           FROM episodic_events WHERE actor_id = ?
           ORDER BY timestamp DESC LIMIT ?""",
        (actor_id, limit),
    ).fetchall()
    results = []
    for row in rows:
        d = dict(row)
        d["tool_params"] = json.loads(d["tool_params"])
        results.append(d)
    return results


# ─── Class wrapper ──────────────────────────────────────────────────────────

from app.memory.memory_store import MemoryStore  # noqa: E402

from app.memory.models import (  # noqa: E402, F811
    EpisodicEvent as _EpisodicEvent,
    SemanticFact as _SemanticFact,
    SessionSummary as _SessionSummary,
    UserPreferences as _UserPreferences,
)


class SQLiteMemoryStore(MemoryStore):
    """MemoryStore implementation backed by SQLite.

    Delegates every method to the module-level functions above so that
    existing call-sites keep working unchanged.
    """

    def write_semantic(self, actor_id: str, facts: list[_SemanticFact]) -> int:
        return write_semantic(actor_id, facts)

    def read_semantic(self, actor_id: str) -> list[dict[str, Any]]:
        return read_semantic(actor_id)

    def read_semantic_fact(self, actor_id: str, key: str) -> dict[str, Any] | None:
        return read_semantic_fact(actor_id, key)

    def delete_semantic(self, actor_id: str, key: str) -> bool:
        return delete_semantic(actor_id, key)

    def write_preferences(self, actor_id: str, prefs: _UserPreferences) -> None:
        return write_preferences(actor_id, prefs)

    def read_preferences(self, actor_id: str) -> dict[str, Any] | None:
        return read_preferences(actor_id)

    def write_summary(self, actor_id: str, summary: _SessionSummary) -> None:
        return write_summary(actor_id, summary)

    def read_summary(self, actor_id: str, session_id: str) -> dict[str, Any] | None:
        return read_summary(actor_id, session_id)

    def read_all_summaries(self, actor_id: str, limit: int = 10) -> list[dict[str, Any]]:
        return read_all_summaries(actor_id, limit)

    def write_episodic(self, actor_id: str, event: _EpisodicEvent) -> int:
        return write_episodic(actor_id, event)

    def read_episodic(self, actor_id: str, session_id: str) -> list[dict[str, Any]]:
        return read_episodic(actor_id, session_id)

    def read_recent_episodic(self, actor_id: str, limit: int = 20) -> list[dict[str, Any]]:
        return read_recent_episodic(actor_id, limit)

    def reset_db(self) -> None:
        return reset_db()

    def close_connection(self) -> None:
        return close_connection()
