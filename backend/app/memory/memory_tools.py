"""Strands tools for memory read/write.

These tools allow the agent to persist and retrieve user information
across sessions using the 3-level memory store.

Namespace convention (matches AgentCore Memory):
- /users/{actor_id}/facts          → semantic facts (birth_date, name, etc.)
- /users/{actor_id}/preferences    → user preferences (persona, deck, etc.)
- /users/{actor_id}/sessions/{session_id}/summary  → session summary
- /users/{actor_id}/sessions/{session_id}/events   → episodic events
"""

from __future__ import annotations

import json
import logging
from typing import Any

from strands import tool

from app.memory.models import (
    EpisodicEvent,
    SemanticFact,
    SessionSummary,
    UserPreferences,
)
from app.memory.memory_store import get_store

logger = logging.getLogger(__name__)

# Default actor_id for Phase 0 (no auth)
DEFAULT_ACTOR_ID = "user-1"


@tool
def memory_read(
    namespace: str,
    actor_id: str = DEFAULT_ACTOR_ID,
    session_id: str = "",
) -> str:
    """Lit la mémoire utilisateur depuis un namespace donné.

    Namespaces disponibles :
    - "facts"       : faits sémantiques persistants (date de naissance, prénom, lieu, etc.)
    - "preferences" : préférences utilisateur (persona, disciplines, deck favori)
    - "summary"     : résumé d'une session spécifique (nécessite session_id)
    - "summaries"   : liste des 10 derniers résumés de sessions
    - "events"      : événements épisodiques d'une session (nécessite session_id)
    - "recent_events" : 20 derniers événements toutes sessions confondues

    Args:
        namespace: Le type de mémoire à lire (facts, preferences, summary, summaries, events, recent_events).
        actor_id: Identifiant de l'utilisateur. Défaut: "user-1".
        session_id: Identifiant de session (requis pour summary et events).

    Returns:
        JSON string avec les données trouvées ou un message d'erreur.
    """
    try:
        if namespace == "facts":
            data = get_store().read_semantic(actor_id)
            return json.dumps({
                "status": "ok",
                "namespace": "facts",
                "actor_id": actor_id,
                "count": len(data),
                "facts": data,
            }, ensure_ascii=False)

        elif namespace == "preferences":
            data = get_store().read_preferences(actor_id)
            return json.dumps({
                "status": "ok",
                "namespace": "preferences",
                "actor_id": actor_id,
                "preferences": data,
            }, ensure_ascii=False)

        elif namespace == "summary":
            if not session_id:
                return json.dumps({
                    "status": "error",
                    "message": "session_id requis pour lire un résumé de session",
                }, ensure_ascii=False)
            data = get_store().read_summary(actor_id, session_id)
            return json.dumps({
                "status": "ok",
                "namespace": "summary",
                "actor_id": actor_id,
                "session_id": session_id,
                "summary": data,
            }, ensure_ascii=False)

        elif namespace == "summaries":
            data = get_store().read_all_summaries(actor_id)
            return json.dumps({
                "status": "ok",
                "namespace": "summaries",
                "actor_id": actor_id,
                "count": len(data),
                "summaries": data,
            }, ensure_ascii=False)

        elif namespace == "events":
            if not session_id:
                return json.dumps({
                    "status": "error",
                    "message": "session_id requis pour lire les événements d'une session",
                }, ensure_ascii=False)
            data = get_store().read_episodic(actor_id, session_id)
            return json.dumps({
                "status": "ok",
                "namespace": "events",
                "actor_id": actor_id,
                "session_id": session_id,
                "count": len(data),
                "events": data,
            }, ensure_ascii=False)

        elif namespace == "recent_events":
            data = get_store().read_recent_episodic(actor_id)
            return json.dumps({
                "status": "ok",
                "namespace": "recent_events",
                "actor_id": actor_id,
                "count": len(data),
                "events": data,
            }, ensure_ascii=False)

        else:
            return json.dumps({
                "status": "error",
                "message": f"Namespace inconnu: {namespace}. "
                           f"Namespaces valides: facts, preferences, summary, summaries, events, recent_events",
            }, ensure_ascii=False)

    except Exception as e:
        logger.error("memory_read error: %s", e, exc_info=True)
        return json.dumps({
            "status": "error",
            "message": f"Erreur lors de la lecture mémoire: {str(e)}",
        }, ensure_ascii=False)


@tool
def memory_write(
    namespace: str,
    data: str,
    actor_id: str = DEFAULT_ACTOR_ID,
    session_id: str = "",
) -> str:
    """Écrit des données dans la mémoire utilisateur.

    Namespaces disponibles :
    - "facts"       : écrire/mettre à jour des faits sémantiques.
                      data = JSON array de {"key": "...", "value": "..."} objects.
                      Exemples de clés: birth_date, birth_time, birth_place, first_name, sun_sign, moon_sign, ascendant.
    - "preferences" : écrire les préférences utilisateur.
                      data = JSON object {"preferred_persona": "...", "preferred_disciplines": [...], ...}
    - "summary"     : écrire le résumé de fin de session (nécessite session_id).
                      data = JSON object {"discipline": "...", "theme": "...", "key_insights": [...], ...}
    - "event"       : enregistrer un événement épisodique (nécessite session_id).
                      data = JSON object {"tool_name": "...", "tool_params": {...}, "tool_result_summary": "...", ...}

    Args:
        namespace: Le type de mémoire à écrire (facts, preferences, summary, event).
        data: JSON string contenant les données à écrire.
        actor_id: Identifiant de l'utilisateur. Défaut: "user-1".
        session_id: Identifiant de session (requis pour summary et event).

    Returns:
        JSON string confirmant l'écriture ou un message d'erreur.
    """
    try:
        parsed = json.loads(data)
    except json.JSONDecodeError as e:
        return json.dumps({
            "status": "error",
            "message": f"JSON invalide dans data: {str(e)}",
        }, ensure_ascii=False)

    try:
        if namespace == "facts":
            if not isinstance(parsed, list):
                return json.dumps({
                    "status": "error",
                    "message": "Pour 'facts', data doit être un JSON array de {\"key\": \"...\", \"value\": \"...\"}",
                }, ensure_ascii=False)
            facts = [
                SemanticFact(
                    key=item["key"],
                    value=item["value"],
                    confidence=item.get("confidence", 1.0),
                    source=item.get("source", "user"),
                )
                for item in parsed
            ]
            count = get_store().write_semantic(actor_id, facts)
            return json.dumps({
                "status": "ok",
                "namespace": "facts",
                "actor_id": actor_id,
                "facts_written": count,
            }, ensure_ascii=False)

        elif namespace == "preferences":
            if not isinstance(parsed, dict):
                return json.dumps({
                    "status": "error",
                    "message": "Pour 'preferences', data doit être un JSON object",
                }, ensure_ascii=False)
            prefs = UserPreferences(**parsed)
            get_store().write_preferences(actor_id, prefs)
            return json.dumps({
                "status": "ok",
                "namespace": "preferences",
                "actor_id": actor_id,
                "message": "Préférences mises à jour",
            }, ensure_ascii=False)

        elif namespace == "summary":
            if not session_id:
                return json.dumps({
                    "status": "error",
                    "message": "session_id requis pour écrire un résumé de session",
                }, ensure_ascii=False)
            if not isinstance(parsed, dict):
                return json.dumps({
                    "status": "error",
                    "message": "Pour 'summary', data doit être un JSON object",
                }, ensure_ascii=False)
            parsed["session_id"] = session_id
            summary = SessionSummary(**parsed)
            get_store().write_summary(actor_id, summary)
            return json.dumps({
                "status": "ok",
                "namespace": "summary",
                "actor_id": actor_id,
                "session_id": session_id,
                "message": "Résumé de session enregistré",
            }, ensure_ascii=False)

        elif namespace == "event":
            if not session_id:
                return json.dumps({
                    "status": "error",
                    "message": "session_id requis pour écrire un événement épisodique",
                }, ensure_ascii=False)
            if not isinstance(parsed, dict):
                return json.dumps({
                    "status": "error",
                    "message": "Pour 'event', data doit être un JSON object",
                }, ensure_ascii=False)
            parsed["session_id"] = session_id
            event = EpisodicEvent(**parsed)
            event_id = get_store().write_episodic(actor_id, event)
            return json.dumps({
                "status": "ok",
                "namespace": "event",
                "actor_id": actor_id,
                "session_id": session_id,
                "event_id": event_id,
                "message": "Événement épisodique enregistré",
            }, ensure_ascii=False)

        else:
            return json.dumps({
                "status": "error",
                "message": f"Namespace inconnu: {namespace}. "
                           f"Namespaces valides: facts, preferences, summary, event",
            }, ensure_ascii=False)

    except Exception as e:
        logger.error("memory_write error: %s", e, exc_info=True)
        return json.dumps({
            "status": "error",
            "message": f"Erreur lors de l'écriture mémoire: {str(e)}",
        }, ensure_ascii=False)
