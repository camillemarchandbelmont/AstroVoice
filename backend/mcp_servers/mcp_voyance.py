"""MCP Server — AstroVoice Voyance (Tarot).

Expose tarot tools and card/spread reference resources via the Model Context Protocol.
Run standalone:
    python -m mcp_servers.mcp_voyance
    fastmcp run mcp_servers/mcp_voyance.py
"""

from __future__ import annotations

import json
import secrets
import sys
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

# Ensure app.* imports resolve when running standalone
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastmcp import FastMCP

from app.tools.voyance.tarot_data import FULL_DECK, CARD_BY_ID, TarotCard
from app.tools.voyance.spreads import ALL_SPREADS, VALID_SPREAD_TYPES, TarotSpread

mcp = FastMCP("AstroVoice - Voyance")

# CSPRNG instance
_csprng = secrets.SystemRandom()


# ═══════════════════════════════════════════════════════════════════════════════
# TOOLS
# ═══════════════════════════════════════════════════════════════════════════════


@mcp.tool()
def draw_cards(
    spread_type: str = "three_card",
    deck: str = "marseille",
    question: str = "",
) -> str:
    """Effectue un tirage de tarot avec des cartes choisies aléatoirement (CSPRNG).

    Tire les cartes selon le type de tirage demandé. Chaque carte peut être
    droite ou renversée (50/50). Générateur cryptographiquement sécurisé.

    Args:
        spread_type: Type de tirage — "single", "three_card", "celtic_cross",
                     "relationship", "career". Défaut: "three_card".
        deck: Tradition du deck — "marseille" ou "rider_waite". Défaut: "marseille".
        question: Question optionnelle du consultant pour contextualiser le tirage.

    Returns:
        JSON contenant le tirage complet avec cartes, positions et guide d'interprétation.
    """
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
            {"error": f"Deck inconnu: '{deck}'. Options: 'marseille', 'rider_waite'."},
            ensure_ascii=False,
        )

    spread: TarotSpread = ALL_SPREADS[spread_type_clean]
    count = spread.card_count

    # CSPRNG draw: sample without replacement
    drawn_cards: list[TarotCard] = _csprng.sample(list(FULL_DECK), k=count)

    # Orientation: 50/50 upright/reversed per card
    orientations: list[str] = [
        "reversed" if _csprng.random() < 0.5 else "upright" for _ in range(count)
    ]

    # Build result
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

    # Interpretation guide
    major_count = sum(1 for c in cards_result if c["arcana"] == "major")
    minor_count = len(cards_result) - major_count
    reversed_count = sum(1 for c in cards_result if c["orientation"] == "reversed")

    suit_counts: dict[str, int] = {}
    for c in cards_result:
        if c["suit"]:
            suit_counts[c["suit"]] = suit_counts.get(c["suit"], 0) + 1

    suit_labels = {
        "wands": "Bâtons (Feu)",
        "cups": "Coupes (Eau)",
        "swords": "Épées (Air)",
        "pentacles": "Deniers (Terre)",
    }

    dominant_suits = sorted(suit_counts.items(), key=lambda x: x[1], reverse=True)
    dominant_elements = [
        f"{suit_labels.get(s, s)} ({n} carte{'s' if n > 1 else ''})"
        for s, n in dominant_suits
        if n > 0
    ]

    all_keywords: list[str] = []
    for c in cards_result:
        all_keywords.extend(c["keywords"][:3])

    interpretation_guide = {
        "major_arcana_count": major_count,
        "minor_arcana_count": minor_count,
        "reversed_count": reversed_count,
        "reversed_ratio": f"{reversed_count}/{len(cards_result)}",
        "dominant_elements": dominant_elements,
        "key_themes": list(dict.fromkeys(all_keywords))[:10],
    }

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
        "interpretation_guide": interpretation_guide,
    }

    return json.dumps(result, ensure_ascii=False, indent=2)


# ═══════════════════════════════════════════════════════════════════════════════
# RESOURCES
# ═══════════════════════════════════════════════════════════════════════════════


def _card_to_dict(card: TarotCard) -> dict:
    """Convert a TarotCard dataclass to a JSON-serializable dict."""
    return {
        "card_id": card.card_id,
        "name_fr": card.name_fr,
        "name_en": card.name_en,
        "arcana": card.arcana,
        "number": card.number,
        "suit": card.suit,
        "keywords_upright": list(card.keywords_upright),
        "keywords_reversed": list(card.keywords_reversed),
        "description_fr": card.description_fr,
    }


def _spread_to_dict(spread: TarotSpread) -> dict:
    """Convert a TarotSpread dataclass to a JSON-serializable dict."""
    return {
        "spread_id": spread.spread_id,
        "name_fr": spread.name_fr,
        "name_en": spread.name_en,
        "card_count": spread.card_count,
        "description_fr": spread.description_fr,
        "positions": [
            {
                "index": pos.index,
                "name_fr": pos.name_fr,
                "name_en": pos.name_en,
                "description_fr": pos.description_fr,
            }
            for pos in spread.positions
        ],
    }


@mcp.resource("tarot://cards/{card_id}")
def get_card_resource(card_id: str) -> str:
    """Retourne les données complètes d'une carte de tarot.

    Args:
        card_id: Identifiant de la carte (ex: "major_00", "cups_07", "swords_14").
    """
    card = CARD_BY_ID.get(card_id)
    if not card:
        # Try case-insensitive / strip
        card_id_clean = card_id.strip().lower()
        card = CARD_BY_ID.get(card_id_clean)

    if not card:
        valid_examples = ["major_00", "major_21", "wands_01", "cups_14", "swords_07", "pentacles_10"]
        return json.dumps(
            {
                "error": f"Carte inconnue : '{card_id}'.",
                "hint": f"Exemples d'identifiants valides : {', '.join(valid_examples)}",
                "total_cards": len(CARD_BY_ID),
            },
            ensure_ascii=False,
        )
    return json.dumps(_card_to_dict(card), ensure_ascii=False, indent=2)


@mcp.resource("tarot://spreads/{spread_type}")
def get_spread_resource(spread_type: str) -> str:
    """Retourne les informations d'un type de tirage de tarot.

    Args:
        spread_type: Identifiant du tirage (ex: "single", "three_card",
                     "celtic_cross", "relationship", "career").
    """
    spread_key = spread_type.strip().lower().replace("-", "_").replace(" ", "_")
    spread = ALL_SPREADS.get(spread_key)

    if not spread:
        return json.dumps(
            {
                "error": f"Type de tirage inconnu : '{spread_type}'.",
                "valid_types": list(ALL_SPREADS.keys()),
            },
            ensure_ascii=False,
        )
    return json.dumps(_spread_to_dict(spread), ensure_ascii=False, indent=2)


# ═══════════════════════════════════════════════════════════════════════════════
# ENTRYPOINT
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    mcp.run()
