"""Strands tool: channel_intuitive — Chakra & intuitive guidance (KB-only).

This tool does NOT perform calculations. It structures the user's intention
into a guided framework (chakras, energy axes, domains) that the agent uses
to search the KB and provide an intuitive response.

No CSPRNG, no numerics — pure structure for KB-enhanced interpretation.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

from strands import tool

logger = logging.getLogger(__name__)


# ─── Chakra system ────────────────────────────────────────────────────────────

CHAKRAS: dict[str, dict] = {
    "muladhara": {
        "number": 1,
        "name_fr": "Racine (Muladhara)",
        "name_en": "Root (Muladhara)",
        "name_es": "Raíz (Muladhara)",
        "color": "red",
        "element": "earth",
        "domains": ["security", "survival", "finances", "family", "roots"],
        "themes_fr": ["sécurité", "survie", "finances", "famille", "enracinement"],
        "themes_en": ["security", "survival", "finances", "family", "grounding"],
        "questions_fr": "Où cherchez-vous votre sécurité ? Qu'est-ce qui vous donne vos racines ?",
        "questions_en": "Where do you seek security? What gives you your roots?",
    },
    "svadhisthana": {
        "number": 2,
        "name_fr": "Sacré (Svadhisthana)",
        "name_en": "Sacral (Svadhisthana)",
        "name_es": "Sacro (Svadhisthana)",
        "color": "orange",
        "element": "water",
        "domains": ["creativity", "sexuality", "pleasure", "emotions", "relationships"],
        "themes_fr": ["créativité", "plaisir", "émotions", "relations", "sensualité"],
        "themes_en": ["creativity", "pleasure", "emotions", "relationships", "sensuality"],
        "questions_fr": "Comment vivez-vous vos émotions ? Votre créativité est-elle libre ?",
        "questions_en": "How do you experience your emotions? Is your creativity free?",
    },
    "manipura": {
        "number": 3,
        "name_fr": "Plexus solaire (Manipura)",
        "name_en": "Solar Plexus (Manipura)",
        "name_es": "Plexo Solar (Manipura)",
        "color": "yellow",
        "element": "fire",
        "domains": ["power", "confidence", "willpower", "identity", "career"],
        "themes_fr": ["pouvoir personnel", "confiance", "volonté", "identité", "carrière"],
        "themes_en": ["personal power", "confidence", "willpower", "identity", "career"],
        "questions_fr": "Faites-vous confiance à votre pouvoir ? Votre volonté est-elle alignée ?",
        "questions_en": "Do you trust your power? Is your will aligned?",
    },
    "anahata": {
        "number": 4,
        "name_fr": "Cœur (Anahata)",
        "name_en": "Heart (Anahata)",
        "name_es": "Corazón (Anahata)",
        "color": "green",
        "element": "air",
        "domains": ["love", "compassion", "forgiveness", "relationships", "healing"],
        "themes_fr": ["amour", "compassion", "pardon", "relations", "guérison"],
        "themes_en": ["love", "compassion", "forgiveness", "relationships", "healing"],
        "questions_fr": "Votre cœur est-il ouvert ? Qui mérite votre pardon (vous inclus) ?",
        "questions_en": "Is your heart open? Who deserves your forgiveness (including yourself)?",
    },
    "vishuddha": {
        "number": 5,
        "name_fr": "Gorge (Vishuddha)",
        "name_en": "Throat (Vishuddha)",
        "name_es": "Garganta (Vishuddha)",
        "color": "blue",
        "element": "ether",
        "domains": ["communication", "truth", "expression", "creativity", "authenticity"],
        "themes_fr": ["communication", "vérité", "expression", "authenticité", "créativité"],
        "themes_en": ["communication", "truth", "expression", "authenticity", "creativity"],
        "questions_fr": "Exprimez-vous votre vérité ? Y a-t-il quelque chose de non-dit ?",
        "questions_en": "Do you express your truth? Is there something left unsaid?",
    },
    "ajna": {
        "number": 6,
        "name_fr": "Troisième œil (Ajna)",
        "name_en": "Third Eye (Ajna)",
        "name_es": "Tercer Ojo (Ajna)",
        "color": "indigo",
        "element": "light",
        "domains": ["intuition", "wisdom", "perception", "insight", "spirituality"],
        "themes_fr": ["intuition", "sagesse", "perception", "clairvoyance", "spiritualité"],
        "themes_en": ["intuition", "wisdom", "perception", "clairvoyance", "spirituality"],
        "questions_fr": "Faites-vous confiance à votre intuition ? Quelle sagesse émergez-vous ?",
        "questions_en": "Do you trust your intuition? What wisdom are you emerging with?",
    },
    "sahasrara": {
        "number": 7,
        "name_fr": "Couronne (Sahasrara)",
        "name_en": "Crown (Sahasrara)",
        "name_es": "Corona (Sahasrara)",
        "color": "violet",
        "element": "thought",
        "domains": ["consciousness", "divine connection", "purpose", "enlightenment", "universal truth"],
        "themes_fr": ["conscience", "connexion divine", "mission de vie", "éveil", "vérité universelle"],
        "themes_en": ["consciousness", "divine connection", "life purpose", "enlightenment", "universal truth"],
        "questions_fr": "Quel est votre sens profond ? Êtes-vous en connexion avec votre mission ?",
        "questions_en": "What is your deep meaning? Are you connected to your mission?",
    },
}

# ─── Energy axes mapping ──────────────────────────────────────────────────────

ENERGY_AXES: dict[str, dict] = {
    "manifestation": {
        "chakras": ["muladhara", "svadhisthana", "manipura"],
        "fr": "Axe de la manifestation — ancrage, créativité, volonté",
        "en": "Manifestation axis — grounding, creativity, willpower",
    },
    "heart_bridge": {
        "chakras": ["anahata"],
        "fr": "Pont du cœur — amour, compassion, guérison",
        "en": "Heart bridge — love, compassion, healing",
    },
    "expression": {
        "chakras": ["vishuddha", "ajna"],
        "fr": "Axe de l'expression — vérité, intuition, clairvoyance",
        "en": "Expression axis — truth, intuition, clairvoyance",
    },
    "connection": {
        "chakras": ["sahasrara"],
        "fr": "Connexion divine — conscience élargie, mission de vie",
        "en": "Divine connection — expanded consciousness, life purpose",
    },
}

# ─── Domain to chakra mapping ─────────────────────────────────────────────────

DOMAIN_TO_CHAKRAS: dict[str, list[str]] = {
    "love": ["anahata", "svadhisthana"],
    "career": ["manipura", "muladhara"],
    "health": ["muladhara", "svadhisthana"],
    "spirituality": ["sahasrara", "ajna"],
    "money": ["muladhara", "manipura"],
    "family": ["muladhara", "anahata"],
    "creativity": ["svadhisthana", "vishuddha"],
    "communication": ["vishuddha", "ajna"],
}


def _identify_chakras(intention: str, energy_note: str = "") -> list[str]:
    """Identify most relevant chakras from the user's intention text."""
    text = (intention + " " + energy_note).lower()
    scores: dict[str, int] = {k: 0 for k in CHAKRAS}

    for domain, chakra_list in DOMAIN_TO_CHAKRAS.items():
        if domain in text:
            for c in chakra_list:
                scores[c] = scores.get(c, 0) + 2

    # Keyword scan
    for chakra_id, chakra in CHAKRAS.items():
        for theme in chakra["themes_fr"] + chakra["themes_en"]:
            if theme.lower() in text:
                scores[chakra_id] = scores.get(chakra_id, 0) + 1

    # Return top 3 chakras (at least 1 always)
    sorted_chakras = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    top = [c for c, s in sorted_chakras if s > 0][:3]
    if not top:
        top = ["anahata"]  # Default to heart chakra
    return top


@tool
def channel_intuitive(
    intention: str,
    energy_note: str = "",
    language: str = "fr",
) -> str:
    """Canalise une guidance intuitive sur les chakras et l'énergie (basé uniquement sur la Knowledge Base).

    Cet outil NE fait pas de calcul — il structure l'intention de l'utilisateur
    en un cadre de guidance qui permet à l'agent de rechercher dans la Knowledge Base
    et de formuler une réponse intuitive personnalisée.

    Il identifie les chakras impliqués, les axes énergétiques et les thèmes clés
    pour guider l'interprétation.

    Args:
        intention: L'intention ou la question du consultant (ex: "Je cherche de la guidance sur ma carrière").
        energy_note: Note optionnelle sur l'énergie actuelle du consultant
                     (ex: "Je me sens bloqué(e)", "Je suis en transition").
        language: Langue de la réponse — "fr", "en" ou "es". Défaut: "fr".

    Returns:
        JSON string avec la structure chakrale, les axes énergétiques et les thèmes pour la guidance.
    """
    try:
        lang = language.lower()[:2]
        if lang not in ("fr", "en", "es"):
            lang = "fr"

        # Identify relevant chakras
        relevant_chakra_ids = _identify_chakras(intention, energy_note)
        relevant_chakras = [CHAKRAS[cid] for cid in relevant_chakra_ids]

        # Identify relevant energy axes
        relevant_axes = []
        for axis_id, axis in ENERGY_AXES.items():
            if any(c in axis["chakras"] for c in relevant_chakra_ids):
                relevant_axes.append({
                    "axis_id": axis_id,
                    "description": axis.get(lang, axis["fr"]),
                    "chakras": axis["chakras"],
                })

        # Build chakra details for response
        chakra_details = []
        for cid in relevant_chakra_ids:
            chakra = CHAKRAS[cid]
            name_key = f"name_{lang}" if lang in ("fr", "en", "es") else "name_fr"
            chakra_details.append({
                "chakra_id": cid,
                "number": chakra["number"],
                "name": chakra.get(name_key, chakra["name_fr"]),
                "color": chakra["color"],
                "element": chakra["element"],
                "themes": chakra[f"themes_{lang}" if lang in ("fr", "en") else "themes_fr"],
                "guiding_question": chakra[f"questions_{lang}" if lang in ("fr", "en") else "questions_fr"],
            })

        # Build KB search suggestions
        kb_queries = []
        for cid in relevant_chakra_ids[:2]:
            chakra = CHAKRAS[cid]
            for domain in chakra["domains"][:2]:
                kb_queries.append(f"{domain} chakra {cid} guidance intuitive")

        # Build the guidance framework
        guidance_framework = {
            "input": {
                "intention": intention,
                "energy_note": energy_note or None,
                "language": lang,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
            "chakra_analysis": {
                "relevant_chakras": chakra_details,
                "energy_axes": relevant_axes,
            },
            "domains_involved": list(dict.fromkeys(
                domain
                for cid in relevant_chakra_ids
                for domain in CHAKRAS[cid]["domains"][:2]
            ))[:5],
            "kb_search_suggestions": kb_queries,
            "agent_instructions": {
                "fr": (
                    "Utilisez ces informations chakrales pour rechercher dans la Knowledge Base "
                    "et formuler une guidance intuitive personnalisée. "
                    "Adressez-vous directement au consultant avec bienveillance. "
                    "Ne prédisez pas l'avenir — offrez des pistes de réflexion et de croissance."
                ),
                "en": (
                    "Use these chakra insights to search the Knowledge Base "
                    "and formulate personalized intuitive guidance. "
                    "Address the consultant directly with kindness. "
                    "Do not predict the future — offer avenues for reflection and growth."
                ),
                "es": (
                    "Usa estos conocimientos chakrales para buscar en la Base de Conocimiento "
                    "y formular una guía intuitiva personalizada. "
                    "Dirígete directamente al consultante con amabilidad. "
                    "No prediga el futuro — ofrece vías de reflexión y crecimiento."
                ),
            },
        }

        logger.info(
            "Intuitive channel structured: chakras=%s, intention='%s...' (lang=%s)",
            relevant_chakra_ids, intention[:30], lang,
        )

        return json.dumps(guidance_framework, ensure_ascii=False, indent=2)

    except Exception as e:
        logger.exception("Intuitive channel error")
        return json.dumps({"error": f"Intuitive channel error: {str(e)}"}, ensure_ascii=False)
