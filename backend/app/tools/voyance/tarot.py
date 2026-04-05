"""Strands tool: draw_cards — Draw tarot cards using CSPRNG.

Uses secrets.SystemRandom (cryptographically secure) for the card draw,
ensuring true randomness per the specification requirements.
"""

from __future__ import annotations

import json
import secrets
import logging
from datetime import datetime, timezone

from strands import tool

from app.tools.voyance.tarot_data import FULL_DECK, CARD_BY_ID, TarotCard
from app.tools.voyance.spreads import ALL_SPREADS, VALID_SPREAD_TYPES, TarotSpread

logger = logging.getLogger(__name__)

# CSPRNG instance — cryptographically secure random number generator
_csprng = secrets.SystemRandom()


@tool
def draw_cards(
    spread_type: str = "three_card",
    deck: str = "marseille",
    question: str = "",
) -> str:
    """Effectue un tirage de tarot avec des cartes choisies aléatoirement (CSPRNG).

    Tire les cartes du tarot selon le type de tirage demandé.
    Utilise un générateur aléatoire cryptographiquement sécurisé (secrets.SystemRandom).
    Chaque carte peut être droite ou renversée (50/50).

    Args:
        spread_type: Type de tirage — "single", "three_card", "celtic_cross",
                     "relationship", "career". Défaut: "three_card".
        deck: Tradition du deck — "marseille" ou "rider_waite". Défaut: "marseille".
        question: Question optionnelle du consultant pour contextualiser le tirage.

    Returns:
        JSON string contenant le tirage complet avec cartes, positions et interprétations.
    """
    try:
        # Validate spread_type
        spread_type_clean = spread_type.strip().lower().replace("-", "_").replace(" ", "_")
        if spread_type_clean not in ALL_SPREADS:
            return json.dumps(
                {
                    "error": f"Type de tirage inconnu: '{spread_type}'. "
                    f"Types valides: {', '.join(VALID_SPREAD_TYPES)}",
                },
                ensure_ascii=False,
            )

        # Validate deck
        deck_clean = deck.strip().lower().replace("-", "_").replace(" ", "_")
        if deck_clean not in ("marseille", "rider_waite"):
            return json.dumps(
                {
                    "error": f"Deck inconnu: '{deck}'. Options: 'marseille', 'rider_waite'.",
                },
                ensure_ascii=False,
            )

        spread: TarotSpread = ALL_SPREADS[spread_type_clean]
        count = spread.card_count

        # --- CSPRNG draw: sample without replacement ---
        drawn_cards: list[TarotCard] = _csprng.sample(list(FULL_DECK), k=count)

        # --- Orientation: 50/50 upright/reversed per card ---
        orientations: list[str] = [
            "reversed" if _csprng.random() < 0.5 else "upright"
            for _ in range(count)
        ]

        # --- Build result ---
        cards_result: list[dict] = []
        for i, (card, orientation) in enumerate(zip(drawn_cards, orientations)):
            position = spread.positions[i]
            is_upright = orientation == "upright"

            cards_result.append(
                {
                    "position_index": i,
                    "position_name_fr": position.name_fr,
                    "position_name_en": position.name_en,
                    "position_description": position.description_fr,
                    "card_id": card.card_id,
                    "card_name_fr": card.name_fr,
                    "card_name_en": card.name_en,
                    "arcana": card.arcana,
                    "suit": card.suit,
                    "number": card.number,
                    "orientation": orientation,
                    "orientation_fr": "droite" if is_upright else "renversée",
                    "keywords": list(
                        card.keywords_upright if is_upright else card.keywords_reversed
                    ),
                    "description_fr": card.description_fr,
                }
            )

        result = {
            "tirage": {
                "spread_type": spread_type_clean,
                "spread_name_fr": spread.name_fr,
                "spread_name_en": spread.name_en,
                "spread_description": spread.description_fr,
                "deck": deck_clean,
                "card_count": count,
                "question": question or None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
            "cards": cards_result,
            "interpretation_guide": _build_interpretation_guide(spread, cards_result),
        }

        logger.info(
            "Tirage %s effectué: %d cartes tirées (deck=%s)",
            spread_type_clean,
            count,
            deck_clean,
        )

        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        logger.exception("Erreur lors du tirage de tarot")
        return json.dumps(
            {"error": f"Erreur lors du tirage: {str(e)}"},
            ensure_ascii=False,
        )


def _build_interpretation_guide(
    spread: TarotSpread, cards: list[dict]
) -> dict:
    """Build a high-level interpretation guide for the agent.

    This helps the LLM structure its interpretation by providing:
    - Major vs minor arcana balance
    - Dominant suits
    - Reversed card ratio
    - Key themes
    """
    major_count = sum(1 for c in cards if c["arcana"] == "major")
    minor_count = len(cards) - major_count
    reversed_count = sum(1 for c in cards if c["orientation"] == "reversed")

    # Suit distribution (minor arcana only)
    suit_counts: dict[str, int] = {}
    for c in cards:
        if c["suit"]:
            suit_counts[c["suit"]] = suit_counts.get(c["suit"], 0) + 1

    suit_labels = {
        "wands": "Bâtons (Feu — créativité, passion, action)",
        "cups": "Coupes (Eau — émotions, intuition, amour)",
        "swords": "Épées (Air — mental, vérité, conflit)",
        "pentacles": "Deniers (Terre — matériel, travail, santé)",
    }

    dominant_suits = sorted(suit_counts.items(), key=lambda x: x[1], reverse=True)
    dominant_elements = [
        f"{suit_labels.get(s, s)} ({n} carte{'s' if n > 1 else ''})"
        for s, n in dominant_suits
        if n > 0
    ]

    # Collect all keywords for theme summary
    all_keywords: list[str] = []
    for c in cards:
        all_keywords.extend(c["keywords"][:3])  # Top 3 keywords per card

    return {
        "major_arcana_count": major_count,
        "minor_arcana_count": minor_count,
        "major_arcana_note": (
            "Présence forte des Arcanes Majeurs — thèmes karmiques et leçons de vie importantes."
            if major_count > len(cards) / 2
            else "Prédominance des Arcanes Mineurs — situations quotidiennes et choix pratiques."
            if minor_count > len(cards) / 2
            else "Équilibre entre Arcanes Majeurs et Mineurs — mélange de leçons profondes et d'aspects pratiques."
        ),
        "reversed_count": reversed_count,
        "reversed_ratio": f"{reversed_count}/{len(cards)}",
        "reversed_note": (
            "Beaucoup de cartes renversées — des blocages ou des résistances internes sont présents."
            if reversed_count > len(cards) / 2
            else "Peu de cartes renversées — l'énergie est fluide et les chemins relativement ouverts."
            if reversed_count < len(cards) / 3
            else "Mélange de cartes droites et renversées — certaines énergies circulent bien, d'autres demandent du travail."
        ),
        "dominant_elements": dominant_elements,
        "key_themes": list(dict.fromkeys(all_keywords))[:10],  # Deduplicated, top 10
    }
