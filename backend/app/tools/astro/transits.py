"""Strands tool: get_transits — Compute current planetary transits vs natal chart.

Calculates current planetary positions and their aspects to a natal chart.
"""

import json
import logging
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from strands import tool

from app.tools.astro.helpers import (
    compute_planet_positions,
    compute_aspects,
    geocode_place,
    ZODIAC_SIGNS,
)

logger = logging.getLogger(__name__)


@tool
def get_transits(
    natal_sun_sign: str,
    natal_sun_degree: float = 0.0,
    natal_moon_sign: str = "",
    natal_moon_degree: float = 0.0,
    natal_asc_sign: str = "",
    natal_asc_degree: float = 0.0,
) -> str:
    """Calcule les transits planétaires actuels et leurs aspects avec les positions natales.

    Analyse les positions planétaires actuelles et identifie les aspects significatifs
    avec le Soleil natal, la Lune natale et l'Ascendant du consultant.

    Args:
        natal_sun_sign: Signe solaire natal (ex: "Bélier", "Taureau", etc.).
        natal_sun_degree: Degré absolu du Soleil natal (0-360). Par défaut 0.
        natal_moon_sign: Signe lunaire natal. Optionnel.
        natal_moon_degree: Degré absolu de la Lune natale (0-360). Par défaut 0.
        natal_asc_sign: Signe de l'Ascendant natal. Optionnel.
        natal_asc_degree: Degré absolu de l'Ascendant natal (0-360). Par défaut 0.

    Returns:
        JSON avec les transits actuels et aspects significatifs.
    """
    logger.info(
        "get_transits called: sun=%s@%.1f, moon=%s@%.1f, asc=%s@%.1f",
        natal_sun_sign, natal_sun_degree,
        natal_moon_sign, natal_moon_degree,
        natal_asc_sign, natal_asc_degree,
    )

    try:
        now_utc = datetime.now(timezone.utc)

        # Current planetary positions (from Paris, location doesn't matter much for transits)
        transit_positions = compute_planet_positions(now_utc, 48.8566, 2.3522)

        # Build natal positions for aspect computation
        natal_positions = {}
        if natal_sun_sign and natal_sun_degree > 0:
            natal_positions["Soleil natal"] = {
                "absolute_degree": natal_sun_degree,
                "sign_fr": natal_sun_sign,
            }
        if natal_moon_sign and natal_moon_degree > 0:
            natal_positions["Lune natale"] = {
                "absolute_degree": natal_moon_degree,
                "sign_fr": natal_moon_sign,
            }
        if natal_asc_sign and natal_asc_degree > 0:
            natal_positions["Ascendant natal"] = {
                "absolute_degree": natal_asc_degree,
                "sign_fr": natal_asc_sign,
            }

        # Compute transit-to-natal aspects
        transit_aspects = []
        if natal_positions:
            transit_aspects = compute_aspects(
                transit_positions, natal_positions, orb_factor=0.8
            )

        # Also compute transit-to-transit aspects (current sky)
        sky_aspects = compute_aspects(transit_positions, orb_factor=0.6)

        result = {
            "type": "transits",
            "date": now_utc.strftime("%d/%m/%Y %H:%M UTC"),
            "current_positions": {
                name: {
                    "sign_fr": p["sign_fr"],
                    "sign_symbol": p["sign_symbol"],
                    "degree": p["dms"],
                    "absolute_degree": p["absolute_degree"],
                }
                for name, p in transit_positions.items()
            },
            "transit_natal_aspects": [
                {
                    "transit_planet": a["planet_a"],
                    "natal_point": a["planet_b"],
                    "aspect": a["aspect"],
                    "symbol": a["symbol"],
                    "orb": f"{a['orb']}°",
                    "intensity": a["intensity"],
                }
                for a in transit_aspects[:10]
            ],
            "sky_aspects": [
                {
                    "planet_a": a["planet_a"],
                    "planet_b": a["planet_b"],
                    "aspect": a["aspect"],
                    "symbol": a["symbol"],
                    "intensity": a["intensity"],
                }
                for a in sky_aspects[:8]
            ],
        }

        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        logger.exception("Error computing transits")
        return json.dumps({"error": f"Erreur de calcul des transits : {str(e)}"}, ensure_ascii=False)


@tool
def get_weekly_transits(
    birth_date: str,
    birth_time: str = "12:00",
    birth_place: str = "",
    start_date: str = "",
) -> str:
    """Calcule les transits planétaires sur 7 jours par rapport au thème natal.

    Fournit un résumé jour par jour des transits, détecte les ingresses
    (changements de signe) et les aspects exacts (orbe < 1°).

    Args:
        birth_date: Date de naissance au format DD/MM/YYYY (ex: "15/03/1990").
        birth_time: Heure de naissance au format HH:MM (ex: "14:30"). Par défaut "12:00".
        birth_place: Lieu de naissance — ville et pays (ex: "Paris, France"). Optionnel.
        start_date: Date de début au format DD/MM/YYYY. Par défaut aujourd'hui.

    Returns:
        JSON avec le résumé jour par jour et la liste des événements majeurs.
    """
    logger.info(
        "get_weekly_transits called: birth=%s %s @ %s, start=%s",
        birth_date, birth_time, birth_place, start_date,
    )

    try:
        # ── Parse birth date ─────────────────────────────────────────────
        try:
            dt_naive = datetime.strptime(f"{birth_date} {birth_time}", "%d/%m/%Y %H:%M")
        except ValueError:
            return json.dumps({
                "error": f"Format de date invalide : '{birth_date} {birth_time}'. Utilisez DD/MM/YYYY HH:MM."
            }, ensure_ascii=False)

        # ── Geocode birth place ──────────────────────────────────────────
        if birth_place:
            try:
                geo = geocode_place(birth_place)
            except ValueError as e:
                return json.dumps({"error": str(e)}, ensure_ascii=False)
            local_tz = ZoneInfo(geo["timezone"])
            dt_local = dt_naive.replace(tzinfo=local_tz)
            dt_utc = dt_local.astimezone(timezone.utc)
            lat, lon = geo["lat"], geo["lon"]
        else:
            # Default to Paris if no birth place given
            dt_utc = dt_naive.replace(tzinfo=timezone.utc)
            lat, lon = 48.8566, 2.3522

        # ── Compute natal positions ──────────────────────────────────────
        natal_positions = compute_planet_positions(dt_utc, lat, lon)

        # ── Determine start date ─────────────────────────────────────────
        if start_date:
            try:
                start_dt = datetime.strptime(start_date, "%d/%m/%Y")
            except ValueError:
                return json.dumps({
                    "error": f"Format de date de début invalide : '{start_date}'. Utilisez DD/MM/YYYY."
                }, ensure_ascii=False)
        else:
            start_dt = datetime.now(timezone.utc).replace(
                hour=0, minute=0, second=0, microsecond=0
            )

        # ── Iterate over 7 days ──────────────────────────────────────────
        daily_summaries = []
        major_events = []
        prev_transit_positions = None

        for day_offset in range(7):
            current_date = start_dt + timedelta(days=day_offset)
            # Compute transit positions at noon UTC
            noon_utc = current_date.replace(
                hour=12, minute=0, second=0, microsecond=0, tzinfo=timezone.utc
            )
            transit_positions = compute_planet_positions(noon_utc, 48.8566, 2.3522)

            # Transit-to-natal aspects
            transit_aspects = compute_aspects(
                transit_positions, natal_positions, orb_factor=0.8
            )

            # ── Detect sign ingresses ────────────────────────────────────
            ingresses = []
            if prev_transit_positions is not None:
                for planet_name, pos in transit_positions.items():
                    prev_pos = prev_transit_positions.get(planet_name)
                    if prev_pos and pos["sign_fr"] != prev_pos["sign_fr"]:
                        ingress_event = {
                            "type": "ingresse",
                            "date": current_date.strftime("%d/%m/%Y"),
                            "planet": planet_name,
                            "from_sign": prev_pos["sign_fr"],
                            "to_sign": pos["sign_fr"],
                            "description": f"{planet_name} entre en {pos['sign_fr']}",
                        }
                        ingresses.append(ingress_event)
                        major_events.append(ingress_event)

            # ── Detect exact aspects (orb < 1°) ─────────────────────────
            exact_aspects = []
            for a in transit_aspects:
                if a["orb"] < 1.0:
                    exact_event = {
                        "type": "aspect_exact",
                        "date": current_date.strftime("%d/%m/%Y"),
                        "transit_planet": a["planet_a"],
                        "natal_planet": a["planet_b"],
                        "aspect": a["aspect"],
                        "symbol": a["symbol"],
                        "orb": f"{a['orb']}°",
                        "description": (
                            f"{a['planet_a']} {a['symbol']} {a['planet_b']} "
                            f"({a['aspect']}, orbe {a['orb']}°)"
                        ),
                    }
                    exact_aspects.append(exact_event)
                    major_events.append(exact_event)

            # ── Day summary ──────────────────────────────────────────────
            daily_summaries.append({
                "date": current_date.strftime("%d/%m/%Y"),
                "day_name": _french_day_name(current_date),
                "transit_positions": {
                    name: {
                        "sign_fr": p["sign_fr"],
                        "sign_symbol": p["sign_symbol"],
                        "degree": p["dms"],
                        "retrograde": p.get("retrograde", False),
                    }
                    for name, p in transit_positions.items()
                },
                "transit_natal_aspects": [
                    {
                        "transit_planet": a["planet_a"],
                        "natal_point": a["planet_b"],
                        "aspect": a["aspect"],
                        "symbol": a["symbol"],
                        "orb": f"{a['orb']}°",
                        "intensity": a["intensity"],
                    }
                    for a in transit_aspects[:10]
                ],
                "ingresses": ingresses,
                "exact_aspects": exact_aspects,
            })

            prev_transit_positions = transit_positions

        result = {
            "type": "weekly_transits",
            "start_date": (start_dt).strftime("%d/%m/%Y"),
            "end_date": (start_dt + timedelta(days=6)).strftime("%d/%m/%Y"),
            "birth_data": {
                "date": birth_date,
                "time": birth_time,
                "place": birth_place or "Non spécifié (Paris par défaut)",
            },
            "daily_summaries": daily_summaries,
            "major_events": major_events,
        }

        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        logger.exception("Error computing weekly transits")
        return json.dumps(
            {"error": f"Erreur de calcul des transits hebdomadaires : {str(e)}"},
            ensure_ascii=False,
        )


_FRENCH_DAYS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]


def _french_day_name(dt: datetime) -> str:
    """Return the French name for the day of the week."""
    return _FRENCH_DAYS[dt.weekday()]
