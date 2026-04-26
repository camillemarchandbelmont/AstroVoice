"""Tests for Phase 0.7 — Memory module (3-level SQLite).

Tests cover:
- Pydantic models (SemanticFact, UserPreferences, SessionSummary, EpisodicEvent)
- SQLite store (CRUD for all 3 levels)
- Strands tools (memory_read, memory_write)
- SOP integration (Step 1 memory, Step 6, tools table)
- Agent integration (7 tools total)
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

import pytest

# Override DB path BEFORE importing anything that triggers store init
_tmp_dir = tempfile.mkdtemp()
_test_db = os.path.join(_tmp_dir, "test_memory.db")
os.environ["MEMORY_DB_PATH"] = _test_db

from app.memory.models import (
    EpisodicEvent,
    MemoryReadResult,
    SemanticFact,
    SessionSummary,
    UserPreferences,
)
from app.memory import sqlite_store as store
from app.memory.memory_tools import memory_read, memory_write


# ─── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def _reset_db():
    """Reset the database before each test."""
    store.reset_db()
    yield


ACTOR = "test-user-1"
SESSION = "session-abc"


# ═══════════════════════════════════════════════════════════════════════════════
# Models
# ═══════════════════════════════════════════════════════════════════════════════

class TestModels:
    """Test Pydantic model validation."""

    def test_semantic_fact_defaults(self):
        fact = SemanticFact(key="birth_date", value="15/03/1990")
        assert fact.key == "birth_date"
        assert fact.value == "15/03/1990"
        assert fact.confidence == 1.0
        assert fact.source == "user"
        assert fact.updated_at  # non-empty

    def test_semantic_fact_custom(self):
        fact = SemanticFact(
            key="sun_sign", value="Poissons",
            confidence=0.9, source="inferred",
        )
        assert fact.confidence == 0.9
        assert fact.source == "inferred"

    def test_user_preferences_defaults(self):
        prefs = UserPreferences()
        assert prefs.preferred_persona is None
        assert prefs.preferred_disciplines == []
        assert prefs.preferred_deck is None
        assert prefs.subjects_to_avoid == []

    def test_user_preferences_full(self):
        prefs = UserPreferences(
            preferred_persona="MENTOR_SPIRITUEL",
            preferred_disciplines=["astrology", "tarot"],
            preferred_deck="marseille",
            subjects_to_avoid=["health"],
        )
        assert prefs.preferred_persona == "MENTOR_SPIRITUEL"
        assert len(prefs.preferred_disciplines) == 2

    def test_session_summary_required_fields(self):
        summary = SessionSummary(session_id="s1")
        assert summary.session_id == "s1"
        assert summary.discipline is None
        assert summary.key_insights == []

    def test_session_summary_full(self):
        summary = SessionSummary(
            session_id="s1",
            discipline="tarot",
            theme="love",
            key_insights=["La Lune indique une période d'introspection"],
            user_sentiment="positive",
            summary_text="Session de tarot sur l'amour",
        )
        assert len(summary.key_insights) == 1
        assert summary.user_sentiment == "positive"

    def test_episodic_event_required_fields(self):
        event = EpisodicEvent(
            session_id="s1",
            tool_name="draw_cards",
        )
        assert event.session_id == "s1"
        assert event.tool_name == "draw_cards"
        assert event.tool_params == {}
        assert event.discipline is None

    def test_episodic_event_full(self):
        event = EpisodicEvent(
            session_id="s1",
            tool_name="get_natal_chart",
            tool_params={"birth_date": "15/03/1990", "birth_place": "Paris"},
            tool_result_summary="Soleil Poissons, Lune Scorpion",
            discipline="astrology",
        )
        assert event.tool_params["birth_date"] == "15/03/1990"

    def test_memory_read_result(self):
        result = MemoryReadResult(
            namespace="facts", actor_id="u1", data=[{"key": "k"}], count=1,
        )
        assert result.count == 1


# ═══════════════════════════════════════════════════════════════════════════════
# SQLite Store — Semantic Facts
# ═══════════════════════════════════════════════════════════════════════════════

class TestStoreSemanticFacts:
    """Test SQLite store semantic facts CRUD."""

    def test_write_and_read_facts(self):
        facts = [
            SemanticFact(key="birth_date", value="15/03/1990"),
            SemanticFact(key="first_name", value="Marie"),
        ]
        count = store.write_semantic(ACTOR, facts)
        assert count == 2

        result = store.read_semantic(ACTOR)
        assert len(result) == 2
        keys = {r["key"] for r in result}
        assert "birth_date" in keys
        assert "first_name" in keys

    def test_read_empty(self):
        result = store.read_semantic("nonexistent-user")
        assert result == []

    def test_upsert_overwrites(self):
        store.write_semantic(ACTOR, [SemanticFact(key="city", value="Paris")])
        store.write_semantic(ACTOR, [SemanticFact(key="city", value="Lyon")])
        result = store.read_semantic(ACTOR)
        assert len(result) == 1
        assert result[0]["value"] == "Lyon"

    def test_read_specific_fact(self):
        store.write_semantic(ACTOR, [SemanticFact(key="birth_date", value="15/03/1990")])
        fact = store.read_semantic_fact(ACTOR, "birth_date")
        assert fact is not None
        assert fact["value"] == "15/03/1990"

    def test_read_missing_fact(self):
        fact = store.read_semantic_fact(ACTOR, "nonexistent")
        assert fact is None

    def test_delete_fact(self):
        store.write_semantic(ACTOR, [SemanticFact(key="temp", value="x")])
        assert store.delete_semantic(ACTOR, "temp") is True
        assert store.read_semantic_fact(ACTOR, "temp") is None

    def test_delete_nonexistent(self):
        assert store.delete_semantic(ACTOR, "nope") is False

    def test_isolation_between_actors(self):
        store.write_semantic("actor-a", [SemanticFact(key="name", value="Alice")])
        store.write_semantic("actor-b", [SemanticFact(key="name", value="Bob")])
        a = store.read_semantic("actor-a")
        b = store.read_semantic("actor-b")
        assert a[0]["value"] == "Alice"
        assert b[0]["value"] == "Bob"


# ═══════════════════════════════════════════════════════════════════════════════
# SQLite Store — Preferences
# ═══════════════════════════════════════════════════════════════════════════════

class TestStorePreferences:
    """Test SQLite store user preferences."""

    def test_write_and_read_preferences(self):
        prefs = UserPreferences(
            preferred_persona="CLASSIQUE",
            preferred_disciplines=["tarot"],
            preferred_deck="marseille",
        )
        store.write_preferences(ACTOR, prefs)
        result = store.read_preferences(ACTOR)
        assert result is not None
        assert result["preferred_persona"] == "CLASSIQUE"
        assert result["preferred_disciplines"] == ["tarot"]
        assert result["preferred_deck"] == "marseille"

    def test_read_missing_preferences(self):
        result = store.read_preferences("no-one")
        assert result is None

    def test_update_preferences(self):
        store.write_preferences(ACTOR, UserPreferences(preferred_deck="marseille"))
        store.write_preferences(ACTOR, UserPreferences(preferred_deck="rider_waite"))
        result = store.read_preferences(ACTOR)
        assert result["preferred_deck"] == "rider_waite"

    def test_json_list_fields(self):
        prefs = UserPreferences(
            preferred_disciplines=["astrology", "tarot"],
            subjects_to_avoid=["health", "death"],
        )
        store.write_preferences(ACTOR, prefs)
        result = store.read_preferences(ACTOR)
        assert isinstance(result["preferred_disciplines"], list)
        assert isinstance(result["subjects_to_avoid"], list)
        assert len(result["subjects_to_avoid"]) == 2


# ═══════════════════════════════════════════════════════════════════════════════
# SQLite Store — Session Summaries
# ═══════════════════════════════════════════════════════════════════════════════

class TestStoreSummaries:
    """Test SQLite store session summaries."""

    def test_write_and_read_summary(self):
        summary = SessionSummary(
            session_id=SESSION,
            discipline="tarot",
            theme="love",
            key_insights=["Insight 1", "Insight 2"],
            user_sentiment="positive",
            summary_text="Great session",
        )
        store.write_summary(ACTOR, summary)
        result = store.read_summary(ACTOR, SESSION)
        assert result is not None
        assert result["discipline"] == "tarot"
        assert result["key_insights"] == ["Insight 1", "Insight 2"]

    def test_read_missing_summary(self):
        result = store.read_summary(ACTOR, "no-session")
        assert result is None

    def test_read_all_summaries(self):
        for i in range(5):
            store.write_summary(
                ACTOR,
                SessionSummary(session_id=f"s{i}", discipline="astrology"),
            )
        results = store.read_all_summaries(ACTOR, limit=3)
        assert len(results) == 3

    def test_summaries_ordered_by_date(self):
        store.write_summary(
            ACTOR,
            SessionSummary(session_id="old", date="2024-01-01T00:00:00"),
        )
        store.write_summary(
            ACTOR,
            SessionSummary(session_id="new", date="2025-12-31T23:59:59"),
        )
        results = store.read_all_summaries(ACTOR)
        assert results[0]["session_id"] == "new"

    def test_upsert_summary(self):
        store.write_summary(ACTOR, SessionSummary(session_id="s1", theme="career"))
        store.write_summary(ACTOR, SessionSummary(session_id="s1", theme="love"))
        result = store.read_summary(ACTOR, "s1")
        assert result["theme"] == "love"


# ═══════════════════════════════════════════════════════════════════════════════
# SQLite Store — Episodic Events
# ═══════════════════════════════════════════════════════════════════════════════

class TestStoreEpisodic:
    """Test SQLite store episodic events."""

    def test_write_and_read_events(self):
        event = EpisodicEvent(
            session_id=SESSION,
            tool_name="draw_cards",
            tool_params={"spread_type": "three_card"},
            tool_result_summary="3 cartes tirées",
            discipline="tarot",
        )
        event_id = store.write_episodic(ACTOR, event)
        assert isinstance(event_id, int)
        assert event_id > 0

        events = store.read_episodic(ACTOR, SESSION)
        assert len(events) == 1
        assert events[0]["tool_name"] == "draw_cards"
        assert events[0]["tool_params"]["spread_type"] == "three_card"

    def test_multiple_events_ordered(self):
        for i in range(3):
            store.write_episodic(
                ACTOR,
                EpisodicEvent(
                    session_id=SESSION,
                    tool_name=f"tool_{i}",
                    timestamp=f"2025-01-01T{i:02d}:00:00",
                ),
            )
        events = store.read_episodic(ACTOR, SESSION)
        assert len(events) == 3
        assert events[0]["tool_name"] == "tool_0"
        assert events[2]["tool_name"] == "tool_2"

    def test_read_empty_session(self):
        events = store.read_episodic(ACTOR, "empty-session")
        assert events == []

    def test_read_recent_episodic(self):
        for i in range(5):
            store.write_episodic(
                ACTOR,
                EpisodicEvent(
                    session_id=f"s{i}",
                    tool_name=f"tool_{i}",
                    timestamp=f"2025-01-0{i+1}T00:00:00",
                ),
            )
        recent = store.read_recent_episodic(ACTOR, limit=3)
        assert len(recent) == 3
        # Most recent first
        assert recent[0]["tool_name"] == "tool_4"

    def test_events_isolated_by_session(self):
        store.write_episodic(
            ACTOR,
            EpisodicEvent(session_id="s1", tool_name="t1"),
        )
        store.write_episodic(
            ACTOR,
            EpisodicEvent(session_id="s2", tool_name="t2"),
        )
        s1 = store.read_episodic(ACTOR, "s1")
        s2 = store.read_episodic(ACTOR, "s2")
        assert len(s1) == 1
        assert len(s2) == 1
        assert s1[0]["tool_name"] == "t1"


# ═══════════════════════════════════════════════════════════════════════════════
# Strands Tool: memory_read
# ═══════════════════════════════════════════════════════════════════════════════

class TestMemoryReadTool:
    """Test the memory_read Strands tool."""

    def test_read_facts_empty(self):
        result = json.loads(memory_read(namespace="facts", actor_id=ACTOR))
        assert result["status"] == "ok"
        assert result["count"] == 0
        assert result["facts"] == []

    def test_read_facts_with_data(self):
        store.write_semantic(ACTOR, [SemanticFact(key="name", value="Marie")])
        result = json.loads(memory_read(namespace="facts", actor_id=ACTOR))
        assert result["status"] == "ok"
        assert result["count"] == 1
        assert result["facts"][0]["key"] == "name"

    def test_read_preferences(self):
        store.write_preferences(ACTOR, UserPreferences(preferred_deck="marseille"))
        result = json.loads(memory_read(namespace="preferences", actor_id=ACTOR))
        assert result["status"] == "ok"
        assert result["preferences"]["preferred_deck"] == "marseille"

    def test_read_preferences_empty(self):
        result = json.loads(memory_read(namespace="preferences", actor_id=ACTOR))
        assert result["status"] == "ok"
        assert result["preferences"] is None

    def test_read_summary_requires_session_id(self):
        result = json.loads(memory_read(namespace="summary", actor_id=ACTOR))
        assert result["status"] == "error"
        assert "session_id" in result["message"]

    def test_read_summary_with_session_id(self):
        store.write_summary(ACTOR, SessionSummary(session_id="s1", discipline="tarot"))
        result = json.loads(memory_read(
            namespace="summary", actor_id=ACTOR, session_id="s1",
        ))
        assert result["status"] == "ok"
        assert result["summary"]["discipline"] == "tarot"

    def test_read_summaries(self):
        store.write_summary(ACTOR, SessionSummary(session_id="s1"))
        store.write_summary(ACTOR, SessionSummary(session_id="s2"))
        result = json.loads(memory_read(namespace="summaries", actor_id=ACTOR))
        assert result["status"] == "ok"
        assert result["count"] == 2

    def test_read_events_requires_session_id(self):
        result = json.loads(memory_read(namespace="events", actor_id=ACTOR))
        assert result["status"] == "error"

    def test_read_events_with_session_id(self):
        store.write_episodic(ACTOR, EpisodicEvent(session_id="s1", tool_name="t1"))
        result = json.loads(memory_read(
            namespace="events", actor_id=ACTOR, session_id="s1",
        ))
        assert result["status"] == "ok"
        assert result["count"] == 1

    def test_read_recent_events(self):
        store.write_episodic(ACTOR, EpisodicEvent(session_id="s1", tool_name="t1"))
        result = json.loads(memory_read(namespace="recent_events", actor_id=ACTOR))
        assert result["status"] == "ok"
        assert result["count"] == 1

    def test_read_unknown_namespace(self):
        result = json.loads(memory_read(namespace="bogus", actor_id=ACTOR))
        assert result["status"] == "error"
        assert "Namespace inconnu" in result["message"]

    def test_default_actor_id(self):
        """Tool uses default actor_id='user-1' when not specified."""
        store.write_semantic("user-1", [SemanticFact(key="x", value="y")])
        result = json.loads(memory_read(namespace="facts"))
        assert result["status"] == "ok"
        assert result["count"] == 1


# ═══════════════════════════════════════════════════════════════════════════════
# Strands Tool: memory_write
# ═══════════════════════════════════════════════════════════════════════════════

class TestMemoryWriteTool:
    """Test the memory_write Strands tool."""

    def test_write_facts(self):
        data = json.dumps([
            {"key": "birth_date", "value": "15/03/1990"},
            {"key": "birth_place", "value": "Paris"},
        ])
        result = json.loads(memory_write(
            namespace="facts", data=data, actor_id=ACTOR,
        ))
        assert result["status"] == "ok"
        assert result["facts_written"] == 2

        # Verify persisted
        facts = store.read_semantic(ACTOR)
        assert len(facts) == 2

    def test_write_facts_invalid_format(self):
        result = json.loads(memory_write(
            namespace="facts", data='{"key": "x"}', actor_id=ACTOR,
        ))
        assert result["status"] == "error"
        assert "array" in result["message"]

    def test_write_preferences(self):
        data = json.dumps({
            "preferred_persona": "MENTOR_SPIRITUEL",
            "preferred_disciplines": ["tarot"],
        })
        result = json.loads(memory_write(
            namespace="preferences", data=data, actor_id=ACTOR,
        ))
        assert result["status"] == "ok"

        # Verify persisted
        prefs = store.read_preferences(ACTOR)
        assert prefs["preferred_persona"] == "MENTOR_SPIRITUEL"

    def test_write_preferences_invalid_format(self):
        result = json.loads(memory_write(
            namespace="preferences", data="[]", actor_id=ACTOR,
        ))
        assert result["status"] == "error"

    def test_write_summary(self):
        data = json.dumps({
            "discipline": "astrology",
            "theme": "natal",
            "key_insights": ["Soleil en Poissons"],
        })
        result = json.loads(memory_write(
            namespace="summary", data=data, actor_id=ACTOR, session_id="s1",
        ))
        assert result["status"] == "ok"

        # Verify persisted
        summary = store.read_summary(ACTOR, "s1")
        assert summary["discipline"] == "astrology"

    def test_write_summary_requires_session_id(self):
        result = json.loads(memory_write(
            namespace="summary", data="{}", actor_id=ACTOR,
        ))
        assert result["status"] == "error"
        assert "session_id" in result["message"]

    def test_write_event(self):
        data = json.dumps({
            "tool_name": "draw_cards",
            "tool_params": {"spread_type": "single"},
            "tool_result_summary": "Le Mat tiré",
            "discipline": "tarot",
        })
        result = json.loads(memory_write(
            namespace="event", data=data, actor_id=ACTOR, session_id="s1",
        ))
        assert result["status"] == "ok"
        assert "event_id" in result

        # Verify persisted
        events = store.read_episodic(ACTOR, "s1")
        assert len(events) == 1
        assert events[0]["tool_name"] == "draw_cards"

    def test_write_event_requires_session_id(self):
        result = json.loads(memory_write(
            namespace="event", data="{}", actor_id=ACTOR,
        ))
        assert result["status"] == "error"

    def test_write_unknown_namespace(self):
        result = json.loads(memory_write(
            namespace="bogus", data="{}", actor_id=ACTOR,
        ))
        assert result["status"] == "error"
        assert "Namespace inconnu" in result["message"]

    def test_write_invalid_json(self):
        result = json.loads(memory_write(
            namespace="facts", data="not json", actor_id=ACTOR,
        ))
        assert result["status"] == "error"
        assert "JSON invalide" in result["message"]

    def test_write_facts_with_confidence(self):
        data = json.dumps([
            {"key": "sun_sign", "value": "Poissons", "confidence": 0.9, "source": "inferred"},
        ])
        result = json.loads(memory_write(
            namespace="facts", data=data, actor_id=ACTOR,
        ))
        assert result["status"] == "ok"
        fact = store.read_semantic_fact(ACTOR, "sun_sign")
        assert fact["confidence"] == 0.9
        assert fact["source"] == "inferred"


# ═══════════════════════════════════════════════════════════════════════════════
# Full workflow test
# ═══════════════════════════════════════════════════════════════════════════════

class TestMemoryWorkflow:
    """Test a complete memory workflow simulating agent usage."""

    def test_session_lifecycle(self):
        """Simulate: Session 1 user gives birth data, Session 2 agent remembers."""
        # --- Session 1: User provides birth data ---
        # Agent writes facts
        write_result = json.loads(memory_write(
            namespace="facts",
            data=json.dumps([
                {"key": "first_name", "value": "Sophie"},
                {"key": "birth_date", "value": "22/07/1995"},
                {"key": "birth_place", "value": "Lyon"},
                {"key": "birth_time", "value": "14:30"},
                {"key": "sun_sign", "value": "Cancer", "confidence": 1.0},
            ]),
            actor_id=ACTOR,
        ))
        assert write_result["facts_written"] == 5

        # Agent writes episodic event
        json.loads(memory_write(
            namespace="event",
            data=json.dumps({
                "tool_name": "get_natal_chart",
                "tool_params": {
                    "birth_date": "22/07/1995",
                    "birth_place": "Lyon",
                    "birth_time": "14:30",
                },
                "tool_result_summary": "Soleil Cancer, Lune Taureau, Asc Scorpion",
                "discipline": "astrology",
            }),
            actor_id=ACTOR,
            session_id="session-1",
        ))

        # Agent writes session summary
        json.loads(memory_write(
            namespace="summary",
            data=json.dumps({
                "discipline": "astrology",
                "theme": "natal",
                "key_insights": [
                    "Soleil en Cancer: sensibilité, protection",
                    "Lune en Taureau: besoin de stabilité",
                    "Ascendant Scorpion: intensité",
                ],
                "user_sentiment": "positive",
                "summary_text": "Première consultation, thème natal complet pour Sophie",
            }),
            actor_id=ACTOR,
            session_id="session-1",
        ))

        # --- Session 2: Agent reads memory ---
        facts_result = json.loads(memory_read(namespace="facts", actor_id=ACTOR))
        assert facts_result["count"] == 5
        fact_map = {f["key"]: f["value"] for f in facts_result["facts"]}
        assert fact_map["first_name"] == "Sophie"
        assert fact_map["birth_date"] == "22/07/1995"
        assert fact_map["sun_sign"] == "Cancer"

        summaries_result = json.loads(memory_read(namespace="summaries", actor_id=ACTOR))
        assert summaries_result["count"] == 1
        assert summaries_result["summaries"][0]["discipline"] == "astrology"

        recent_events = json.loads(memory_read(namespace="recent_events", actor_id=ACTOR))
        assert recent_events["count"] == 1
        assert recent_events["events"][0]["tool_name"] == "get_natal_chart"


# ═══════════════════════════════════════════════════════════════════════════════
# SOP Integration
# ═══════════════════════════════════════════════════════════════════════════════

class TestSopMemoryIntegration:
    """Test that the SOP properly includes memory directives."""

    def test_sop_has_step1_memory(self):
        from app.agent.sop import SOP_DEFAULT
        # FR or EN heading
        assert any(kw in SOP_DEFAULT for kw in [
            "Charger la Mémoire", "Load Memory", "Load User Memory",
        ])
        assert "memory_read" in SOP_DEFAULT

    def test_sop_has_step6_summary(self):
        from app.agent.sop import SOP_DEFAULT
        assert "Step 6" in SOP_DEFAULT
        assert any(kw in SOP_DEFAULT for kw in [
            "Résumé de Session", "Session Summary", "Persist Session",
        ])

    def test_sop_has_memory_tools_in_table(self):
        from app.agent.sop import SOP_DEFAULT
        assert "| `memory_read`" in SOP_DEFAULT
        assert "| `memory_write`" in SOP_DEFAULT

    def test_sop_step1_reads_facts(self):
        from app.agent.sop import SOP_DEFAULT
        assert 'memory_read(namespace="facts")' in SOP_DEFAULT

    def test_sop_step1_reads_preferences(self):
        from app.agent.sop import SOP_DEFAULT
        assert 'memory_read(namespace="preferences")' in SOP_DEFAULT

    def test_sop_step3_persists(self):
        from app.agent.sop import SOP_DEFAULT
        assert 'memory_write(namespace="facts"' in SOP_DEFAULT

    def test_sop_step6_writes_summary(self):
        from app.agent.sop import SOP_DEFAULT
        assert 'memory_write(namespace="summary"' in SOP_DEFAULT

    def test_sop_mentions_13_tools(self):
        from app.agent.sop import SOP_DEFAULT
        # Count tool rows in the table
        lines = SOP_DEFAULT.split("\n")
        tool_rows = [l for l in lines if l.startswith("| `") and "|" in l[2:]]
        assert len(tool_rows) == 13


# ═══════════════════════════════════════════════════════════════════════════════
# Agent Integration
# ═══════════════════════════════════════════════════════════════════════════════

class TestAgentMemoryIntegration:
    """Test that the agent properly includes memory tools."""

    def test_agent_has_13_tools(self):
        from app.agent.astrovoice_agent import ALL_TOOLS
        assert len(ALL_TOOLS) == 13

    def test_agent_has_memory_tools(self):
        from app.agent.astrovoice_agent import MEMORY_TOOLS
        tool_names = [t.__name__ for t in MEMORY_TOOLS]
        assert "memory_read" in tool_names
        assert "memory_write" in tool_names

    def test_all_tools_list(self):
        from app.agent.astrovoice_agent import ALL_TOOLS
        tool_names = [t.__name__ for t in ALL_TOOLS]
        expected = [
            "get_natal_chart", "get_transits", "get_weekly_transits",
            "get_horoscope", "get_compatibility",
            "draw_cards", "calculate_numerology", "draw_runes", "draw_oracle", "channel_intuitive",
            "kb_search",
            "memory_read", "memory_write",
        ]
        for name in expected:
            assert name in tool_names, f"Missing tool: {name}"

    def test_module_exports(self):
        from app.memory import memory_read as mr, memory_write as mw
        assert callable(mr)
        assert callable(mw)
