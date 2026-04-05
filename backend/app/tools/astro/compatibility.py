"""Strands tool: get_compatibility — Calcule la compatibilite astrologique (synastrie).

Compare les themes nataux de deux personnes et evalue leur compatibilite
par domaine (amour, travail, general) via les aspects croises.
"""

import json
import logging
from datetime import datetime, timezone as tz
from zoneinfo import ZoneInfo

from strands import tool

from app.tools.astro.helpers import (
    geocode_place,
    compute_planet_positions,
    compute_aspects,
)

logger = logging.getLogger(__name__)

# ── Poids par paire de planetes selon le domaine ────────────────────────────

_LOVE_PAIRS = {
    ("Venus", "Mars"): 3.0,
    ("Venus", "Venus"): 2.5,
    ("Lune", "Venus"): 2.5,
    ("Lune", "Mars"): 2.0,
    ("Soleil", "Lune"): 2.0,
    ("Soleil", "Venus"): 1.5,
    ("Mars", "Mars"): 1.5,
    ("Lune", "Lune"): 1.5,
}

_WORK_PAIRS = {
    ("Mercure", "Jupiter"): 3.0,
    ("Saturne", "Soleil"): 2.5,
    ("Mercure", "Mercure"): 2.0,
    ("Jupiter", "Soleil"): 2.0,
    ("Saturne", "Mars"): 1.5,
    ("Saturne", "Mercure"): 1.5,
    ("Jupiter", "Jupiter"): 1.5,
    ("Soleil", "Soleil"): 1.0,
}

# Aspects harmonieux et tendus
_HARMONIOUS_ASPECTS = {"Trigone", "Sextile"}
_TENSE_ASPECTS = {"Carre", "Opposition"}
_BENEFIC_CONJUNCTION_PLANETS = {"Venus", "Jupiter", "Soleil", "Lune"}


def _normalize_planet_name(name: str) -> str:
    """Normalise un nom de planete pour la recherche de poids (retire accents courants)."""
    return (
        name.replace("e\u0301", "e")
        .replace("\u00e9", "e")
        .replace("\u0153", "oe")
        .replace("\u00e8", "e")
    )


def _pair_weight(planet_a: str, planet_b: str, pairs: dict) -> float:
    """Retourne le poids d'une paire de planetes dans un domaine donne."""
    a = _normalize_planet_name(planet_a)
    b = _normalize_planet_name(planet_b)
    return pairs.get((a, b), pairs.get((b, a), 1.0))


def _is_benefic_conjunction(aspect: dict) -> bool:
    """Verifie si une conjonction est benefique (implique des planetes douces)."""
    a = _normalize_planet_name(aspect["planet_a"])
    b = _normalize_planet_name(aspect["planet_b"])
    return a in _BENEFIC_CONJUNCTION_PLANETS or b in _BENEFIC_CONJUNCTION_PLANETS


def _score_aspects(aspects: list, pairs: dict) -> dict:
    """Calcule un score de compatibilite a partir d'une liste d'aspects croises.

    Retourne un dict avec score (0-100), harmonieux, tendus, detail.
    """
    harmony_points = 0.0
    tension_points = 0.0
    detail_harmony = []
    detail_tension = []

    for asp in aspects:
        aspect_name = asp["aspect"]
        norm_name = _normalize_planet_name(aspect_name)
        weight = _pair_weight(asp["planet_a"], asp["planet_b"], pairs)
        intensity = asp.get("intensity", 0.5)
        contribution = weight * intensity

        if norm_name in {"Trigone", "Sextile"}:
            harmony_points += contribution
            detail_harmony.append(
                f"{asp['planet_a']} {asp['symbol']} {asp['planet_b']} "
                f"(orbe {asp['orb']}°, intensite {intensity})"
            )
        elif norm_name == "Conjonction":
            if _is_benefic_conjunction(asp):
                harmony_points += contribution
                detail_harmony.append(
                    f"{asp['planet_a']} {asp['symbol']} {asp['planet_b']} "
                    f"(conjonction benefique, orbe {asp['orb']}°)"
                )
            else:
                tension_points += contribution * 0.5
                detail_tension.append(
                    f"{asp['planet_a']} {asp['symbol']} {asp['planet_b']} "
                    f"(conjonction ambigue, orbe {asp['orb']}°)"
                )
        elif norm_name in {"Carre", "Opposition"}:
            tension_points += contribution
            detail_tension.append(
                f"{asp['planet_a']} {asp['symbol']} {asp['planet_b']} "
                f"(orbe {asp['orb']}°, intensite {intensity})"
            )

    total = harmony_points + tension_points
    if total == 0:
        score = 50
    else:
        score = round((harmony_points / total) * 100)

    score = max(0, min(100, score))

    return {
        "score": score,
        "points_harmonieux": round(harmony_points, 2),
        "points_tendus": round(tension_points, 2),
        "aspects_harmonieux": detail_harmony,
        "aspects_tendus": detail_tension,
    }


def _build_synthesis(scores: dict, focus: str) -> str:
    """Construit un texte de synthese pour la compatibilite."""
    parts = []

    if focus in ("general", "amour"):
        s = scores.get("amour", {}).get("score", 50)
        if s >= 75:
            parts.append(f"Excellente affinite amoureuse ({s}/100) : les planetes personnelles s'harmonisent naturellement.")
        elif s >= 50:
            parts.append(f"Bonne compatibilite amoureuse ({s}/100) : des atouts solides malgre quelques tensions a depasser.")
        else:
            parts.append(f"Compatibilite amoureuse mitigee ({s}/100) : des defis relationnels a travailler ensemble.")

    if focus in ("general", "travail"):
        s = scores.get("travail", {}).get("score", 50)
        if s >= 75:
            parts.append(f"Tres bonne synergie professionnelle ({s}/100) : collaboration fluide et complementaire.")
        elif s >= 50:
            parts.append(f"Synergie professionnelle correcte ({s}/100) : des ajustements necessaires mais un potentiel reel.")
        else:
            parts.append(f"Synergie professionnelle delicate ({s}/100) : les modes de fonctionnement different sensiblement.")

    s_gen = scores.get("general", {}).get("score", 50)
    parts.append(f"Score general : {s_gen}/100.")

    return " ".join(parts)


def _compute_chart(birth_date: str, birth_time: str, birth_place: str) -> dict:
    """Calcule les positions planetaires pour une personne.

    Retourne un dict avec positions, geo, dt_utc ou leve une exception.
    """
    dt_naive = datetime.strptime(f"{birth_date} {birth_time}", "%d/%m/%Y %H:%M")

    if birth_place:
        geo = geocode_place(birth_place)
        local_tz = ZoneInfo(geo["timezone"])
        dt_local = dt_naive.replace(tzinfo=local_tz)
        dt_utc = dt_local.astimezone(tz.utc)
    else:
        geo = {"lat": 48.8566, "lon": 2.3522, "timezone": "Europe/Paris", "display_name": "Paris (par defaut)"}
        dt_local = dt_naive.replace(tzinfo=ZoneInfo("Europe/Paris"))
        dt_utc = dt_local.astimezone(tz.utc)

    positions = compute_planet_positions(dt_utc, geo["lat"], geo["lon"])

    return {"positions": positions, "geo": geo, "dt_utc": dt_utc}


@tool
def get_compatibility(
    birth_date_a: str,
    birth_time_a: str = "12:00",
    birth_place_a: str = "",
    birth_date_b: str = "",
    birth_time_b: str = "12:00",
    birth_place_b: str = "",
    focus: str = "general",
) -> str:
    """Calcule la compatibilite astrologique (synastrie) entre deux personnes.

    Compare les themes nataux de deux personnes et analyse les aspects croises
    pour evaluer la compatibilite amoureuse, professionnelle ou generale.

    Args:
        birth_date_a: Date de naissance de la personne A au format DD/MM/YYYY (ex: "15/03/1990").
        birth_time_a: Heure de naissance de la personne A au format HH:MM (ex: "14:30"). Par defaut "12:00".
        birth_place_a: Lieu de naissance de la personne A — ville et pays (ex: "Paris, France").
        birth_date_b: Date de naissance de la personne B au format DD/MM/YYYY (ex: "22/07/1988").
        birth_time_b: Heure de naissance de la personne B au format HH:MM (ex: "09:15"). Par defaut "12:00".
        birth_place_b: Lieu de naissance de la personne B — ville et pays (ex: "Lyon, France").
        focus: Domaine d'analyse — "amour", "travail" ou "general" (par defaut "general").

    Returns:
        JSON structure avec les aspects croises, les scores par domaine et une synthese.
    """
    logger.info(
        "get_compatibility called: A=(%s, %s, %s) B=(%s, %s, %s) focus=%s",
        birth_date_a, birth_time_a, birth_place_a,
        birth_date_b, birth_time_b, birth_place_b,
        focus,
    )

    try:
        # ── Validation des entrees ───────────────────────────────────────────
        if not birth_date_a or not birth_date_b:
            return json.dumps(
                {"error": "Les dates de naissance des deux personnes sont requises (format DD/MM/YYYY)."},
                ensure_ascii=False,
            )

        if focus not in ("general", "amour", "travail"):
            focus = "general"

        # ── Calcul du theme natal de chaque personne ─────────────────────────
        try:
            chart_a = _compute_chart(birth_date_a, birth_time_a, birth_place_a)
        except ValueError as e:
            return json.dumps(
                {"error": f"Personne A — {e}"},
                ensure_ascii=False,
            )

        try:
            chart_b = _compute_chart(birth_date_b, birth_time_b, birth_place_b)
        except ValueError as e:
            return json.dumps(
                {"error": f"Personne B — {e}"},
                ensure_ascii=False,
            )

        # ── Aspects croises (synastrie) ──────────────────────────────────────
        cross_aspects = compute_aspects(chart_a["positions"], chart_b["positions"])

        # ── Scores par domaine ───────────────────────────────────────────────
        scores = {}
        if focus in ("general", "amour"):
            scores["amour"] = _score_aspects(cross_aspects, _LOVE_PAIRS)
        if focus in ("general", "travail"):
            scores["travail"] = _score_aspects(cross_aspects, _WORK_PAIRS)

        # Score general (poids uniforme)
        general_pairs: dict = {}  # poids par defaut = 1.0 pour toutes les paires
        scores["general"] = _score_aspects(cross_aspects, general_pairs)

        # ── Synthese ─────────────────────────────────────────────────────────
        synthesis = _build_synthesis(scores, focus)

        # ── Construction du resultat ─────────────────────────────────────────
        result = {
            "type": "compatibility",
            "focus": focus,
            "person_a": {
                "birth_date": birth_date_a,
                "birth_time": birth_time_a,
                "place": chart_a["geo"]["display_name"],
                "sun_sign": chart_a["positions"].get("Soleil", {}).get("sign_fr", "?"),
                "moon_sign": chart_a["positions"].get("Lune", {}).get("sign_fr", "?"),
            },
            "person_b": {
                "birth_date": birth_date_b,
                "birth_time": birth_time_b,
                "place": chart_b["geo"]["display_name"],
                "sun_sign": chart_b["positions"].get("Soleil", {}).get("sign_fr", "?"),
                "moon_sign": chart_b["positions"].get("Lune", {}).get("sign_fr", "?"),
            },
            "cross_aspects": [
                {
                    "planet_a": a["planet_a"],
                    "planet_b": a["planet_b"],
                    "aspect": a["aspect"],
                    "symbol": a["symbol"],
                    "orb": f"{a['orb']}°",
                    "intensity": a["intensity"],
                }
                for a in cross_aspects[:20]
            ],
            "scores": {
                domain: {
                    "score": s["score"],
                    "points_harmonieux": s["points_harmonieux"],
                    "points_tendus": s["points_tendus"],
                    "nb_aspects_harmonieux": len(s["aspects_harmonieux"]),
                    "nb_aspects_tendus": len(s["aspects_tendus"]),
                    "details_harmonieux": s["aspects_harmonieux"][:5],
                    "details_tendus": s["aspects_tendus"][:5],
                }
                for domain, s in scores.items()
            },
            "synthesis": synthesis,
        }

        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        logger.exception("Error computing compatibility")
        return json.dumps(
            {"error": f"Erreur de calcul : {str(e)}"},
            ensure_ascii=False,
        )
