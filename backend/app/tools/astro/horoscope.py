"""Strands tool: get_horoscope — Generate horoscope data for a zodiac sign.

Computes current transits relevant to a specific zodiac sign to produce
a data-driven horoscope for today, this week, or this month.
"""

import json
import logging
from datetime import datetime, timezone

from strands import tool

from app.tools.astro.helpers import (
    ZODIAC_SIGNS,
    ZODIAC_SYMBOLS,
    compute_planet_positions,
    compute_aspects,
)

logger = logging.getLogger(__name__)

# Approximate midpoint degree for each sign (15° into the sign)
SIGN_MIDPOINTS = {sign: i * 30 + 15 for i, sign in enumerate(ZODIAC_SIGNS)}


@tool
def get_horoscope(
    sign: str,
    period: str = "today",
) -> str:
    """Génère les données d'horoscope pour un signe du zodiaque.

    Calcule les transits planétaires actuels par rapport au signe solaire demandé
    et identifie les influences majeures pour la période choisie.

    Args:
        sign: Signe du zodiaque en français (ex: "Bélier", "Taureau", "Gémeaux", "Cancer", "Lion", "Vierge", "Balance", "Scorpion", "Sagittaire", "Capricorne", "Verseau", "Poissons").
        period: Période demandée — "today" (aujourd'hui), "week" (cette semaine), ou "month" (ce mois).

    Returns:
        JSON avec les transits significatifs et influences pour le signe.
    """
    logger.info("get_horoscope called: sign=%s, period=%s", sign, period)

    try:
        # Normalize period (accept French values from SOP)
        period_aliases = {
            "jour": "today", "aujourd'hui": "today", "today": "today",
            "semaine": "week", "cette semaine": "week", "week": "week",
            "mois": "month", "ce mois": "month", "month": "month",
        }
        period = period_aliases.get(period.lower().strip(), period)

        # Normalize sign name
        sign_normalized = _normalize_sign(sign)
        if not sign_normalized:
            return json.dumps({
                "error": f"Signe inconnu : '{sign}'. Utilisez un des 12 signes en français."
            }, ensure_ascii=False)

        sign_index = ZODIAC_SIGNS.index(sign_normalized)
        sign_degree = SIGN_MIDPOINTS[sign_normalized]

        now_utc = datetime.now(timezone.utc)

        # Current planetary positions
        transit_positions = compute_planet_positions(now_utc, 48.8566, 2.3522)

        # Create a virtual "natal" position for the sign's midpoint
        sign_positions = {
            "Point Solaire": {
                "absolute_degree": sign_degree,
                "sign_fr": sign_normalized,
            }
        }

        # Compute aspects with the sign
        sign_aspects = compute_aspects(
            transit_positions, sign_positions, orb_factor=1.2
        )

        # Determine key influences
        influences = []
        for a in sign_aspects[:8]:
            planet = a["planet_a"]
            aspect = a["aspect"]
            intensity = a["intensity"]

            domain = _planet_domain(planet)
            tone = _aspect_tone(aspect)

            influences.append({
                "planet": planet,
                "aspect": aspect,
                "symbol": a["symbol"],
                "intensity": intensity,
                "domain": domain,
                "tone": tone,
            })

        # Period label
        period_labels = {
            "today": "aujourd'hui",
            "week": "cette semaine",
            "month": "ce mois-ci",
        }

        result = {
            "type": "horoscope",
            "sign": sign_normalized,
            "sign_symbol": ZODIAC_SYMBOLS[sign_index],
            "period": period_labels.get(period, period),
            "date": now_utc.strftime("%d/%m/%Y"),
            "influences": influences,
            "dominant_planets": [i["planet"] for i in influences[:3]],
            "general_tone": _compute_general_tone(influences),
        }

        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        logger.exception("Error computing horoscope")
        return json.dumps({"error": f"Erreur : {str(e)}"}, ensure_ascii=False)


def _normalize_sign(sign: str) -> str | None:
    """Normalize a sign name to canonical French form."""
    sign_lower = sign.lower().strip()
    for s in ZODIAC_SIGNS:
        if s.lower() == sign_lower:
            return s

    # Common aliases
    aliases = {
        "belier": "Bélier",
        "gemeaux": "Gémeaux",
        "vierge": "Vierge",
        "poisson": "Poissons",
    }
    return aliases.get(sign_lower)


def _planet_domain(planet: str) -> str:
    """Map a planet to its primary life domain."""
    domains = {
        "Soleil": "énergie vitale et confiance",
        "Lune": "émotions et intuition",
        "Mercure": "communication et mental",
        "Vénus": "amour et relations",
        "Mars": "action et motivation",
        "Jupiter": "expansion et opportunités",
        "Saturne": "responsabilités et structure",
        "Uranus": "changements et surprises",
        "Neptune": "spiritualité et créativité",
        "Pluton": "transformation profonde",
        "Nœud Nord": "destinée et évolution karmique",
        "Nœud Sud": "acquis passés et zone de confort",
        "Chiron": "blessure intérieure et guérison",
    }
    return domains.get(planet, "influence générale")


def _aspect_tone(aspect: str) -> str:
    """Map an aspect to its general tone."""
    tones = {
        "Conjonction": "fusion intense",
        "Trigone": "harmonie et fluidité",
        "Sextile": "opportunité favorable",
        "Carré": "tension et défi",
        "Opposition": "confrontation et conscience",
        "Quinconce": "ajustement nécessaire",
        "Semi-sextile": "légère stimulation",
    }
    return tones.get(aspect, "influence neutre")


def _compute_general_tone(influences: list) -> str:
    """Compute overall tone based on aspect types."""
    if not influences:
        return "neutre"

    positive = sum(1 for i in influences if i["aspect"] in ("Trigone", "Sextile", "Conjonction"))
    challenging = sum(1 for i in influences if i["aspect"] in ("Carré", "Opposition"))

    if positive > challenging * 2:
        return "très favorable"
    elif positive > challenging:
        return "favorable"
    elif challenging > positive:
        return "tendu mais stimulant"
    else:
        return "mixte — équilibre entre défis et opportunités"
