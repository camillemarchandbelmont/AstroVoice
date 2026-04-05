"""Strands tool: get_natal_chart — Compute a natal (birth) chart.

Calculates planetary positions, houses, ascendant, midheaven, and aspects
for a given birth date, time, and place.
"""

import json
import logging
from datetime import datetime, timezone as tz
from zoneinfo import ZoneInfo

from strands import tool

from app.tools.astro.helpers import (
    geocode_place,
    compute_planet_positions,
    compute_houses,
    assign_planets_to_houses,
    compute_aspects,
)

logger = logging.getLogger(__name__)


@tool
def get_natal_chart(
    birth_date: str,
    birth_place: str,
    birth_time: str = "12:00",
) -> str:
    """Calcule un thème natal complet à partir de la date, heure et lieu de naissance.

    Retourne les positions planétaires (Soleil à Pluton), l'Ascendant, le Milieu du Ciel,
    les 12 maisons, et les aspects majeurs entre planètes.

    Args:
        birth_date: Date de naissance au format DD/MM/YYYY (ex: "15/03/1990").
        birth_place: Lieu de naissance — ville et pays (ex: "Paris, France").
        birth_time: Heure de naissance au format HH:MM (ex: "14:30"). Par défaut "12:00" si inconnue.

    Returns:
        JSON structuré avec toutes les données du thème natal.
    """
    logger.info("get_natal_chart called: date=%s, place=%s, time=%s", birth_date, birth_place, birth_time)

    try:
        # Parse birth date
        try:
            dt_naive = datetime.strptime(f"{birth_date} {birth_time}", "%d/%m/%Y %H:%M")
        except ValueError:
            return json.dumps({
                "error": f"Format de date invalide : '{birth_date} {birth_time}'. Utilisez DD/MM/YYYY HH:MM."
            }, ensure_ascii=False)

        # Geocode birth place
        try:
            geo = geocode_place(birth_place)
        except ValueError as e:
            return json.dumps({"error": str(e)}, ensure_ascii=False)

        # Convert local time to UTC
        local_tz = ZoneInfo(geo["timezone"])
        dt_local = dt_naive.replace(tzinfo=local_tz)
        dt_utc = dt_local.astimezone(tz.utc)

        time_known = birth_time != "12:00"

        # Compute planetary positions
        positions = compute_planet_positions(dt_utc, geo["lat"], geo["lon"])

        # Compute houses (only meaningful if birth time is known)
        houses = compute_houses(dt_utc, geo["lat"], geo["lon"])

        # Assign planets to houses
        positions = assign_planets_to_houses(positions, houses)

        # Compute natal aspects
        aspects = compute_aspects(positions)

        # Build result
        result = {
            "type": "natal_chart",
            "birth_data": {
                "date": birth_date,
                "time": birth_time,
                "time_known": time_known,
                "place": geo["display_name"],
                "latitude": geo["lat"],
                "longitude": geo["lon"],
                "timezone": geo["timezone"],
            },
            "planets": {
                name: {
                    "sign_fr": p["sign_fr"],
                    "sign_symbol": p["sign_symbol"],
                    "degree": p["dms"],
                    "absolute_degree": p["absolute_degree"],
                    "house": p.get("house"),
                    "house_meaning": p.get("house_meaning", ""),
                }
                for name, p in positions.items()
            },
            "ascendant": {
                "sign_fr": houses["ascendant"]["sign_fr"],
                "sign_symbol": houses["ascendant"]["sign_symbol"],
                "degree": houses["ascendant"]["dms"],
                "note": "" if time_known else "⚠️ Heure inconnue — Ascendant approximatif",
            },
            "midheaven": {
                "sign_fr": houses["midheaven"]["sign_fr"],
                "sign_symbol": houses["midheaven"]["sign_symbol"],
                "degree": houses["midheaven"]["dms"],
            },
            "houses": {
                str(num): {
                    "sign_fr": h["sign_fr"],
                    "sign_symbol": h["sign_symbol"],
                    "degree": h["dms"],
                    "meaning": h["meaning"],
                }
                for num, h in houses["houses"].items()
            },
            "aspects": [
                {
                    "planet_a": a["planet_a"],
                    "planet_b": a["planet_b"],
                    "aspect": a["aspect"],
                    "symbol": a["symbol"],
                    "orb": f"{a['orb']}°",
                    "intensity": a["intensity"],
                }
                for a in aspects[:15]  # Top 15 aspects
            ],
            "summary": _build_summary(positions, houses, time_known),
        }

        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        logger.exception("Error computing natal chart")
        return json.dumps({"error": f"Erreur de calcul : {str(e)}"}, ensure_ascii=False)


def _build_summary(positions: dict, houses: dict, time_known: bool) -> str:
    """Build a brief textual summary of the natal chart."""
    sun = positions.get("Soleil", {})
    moon = positions.get("Lune", {})
    asc = houses.get("ascendant", {})

    parts = [
        f"☀️ Soleil en {sun.get('sign_fr', '?')} (Maison {sun.get('house', '?')})",
        f"🌙 Lune en {moon.get('sign_fr', '?')} (Maison {moon.get('house', '?')})",
    ]

    if time_known:
        parts.append(f"⬆️ Ascendant en {asc.get('sign_fr', '?')}")
    else:
        parts.append("⬆️ Ascendant approximatif (heure inconnue)")

    return " | ".join(parts)
