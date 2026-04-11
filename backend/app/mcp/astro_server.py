"""MCP server exposing AstroVoice astrology tools via FastMCP.

Tools exposed:
    - get_natal_chart: Calcul du theme natal complet
    - get_transits: Transits planetaires actuels vs positions natales
    - get_weekly_transits: Transits sur 7 jours
    - get_horoscope: Horoscope pour un signe du zodiaque
    - get_compatibility: Synastrie / compatibilite astrologique

Usage:
    # stdio transport (default)
    python -m app.mcp.astro_server

    # SSE transport
    python -m app.mcp.astro_server --transport sse
"""

from __future__ import annotations

import sys

from fastmcp import FastMCP

mcp = FastMCP("AstroVoice - Astrologie")


# ── Natal Chart ──────────────────────────────────────────────────────────────


@mcp.tool()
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
    from app.tools.astro.natal_chart import get_natal_chart as _impl

    return _impl(birth_date=birth_date, birth_place=birth_place, birth_time=birth_time)


# ── Transits ─────────────────────────────────────────────────────────────────


@mcp.tool()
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
    from app.tools.astro.transits import get_transits as _impl

    return _impl(
        natal_sun_sign=natal_sun_sign,
        natal_sun_degree=natal_sun_degree,
        natal_moon_sign=natal_moon_sign,
        natal_moon_degree=natal_moon_degree,
        natal_asc_sign=natal_asc_sign,
        natal_asc_degree=natal_asc_degree,
    )


# ── Weekly Transits ──────────────────────────────────────────────────────────


@mcp.tool()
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
    from app.tools.astro.transits import get_weekly_transits as _impl

    return _impl(
        birth_date=birth_date,
        birth_time=birth_time,
        birth_place=birth_place,
        start_date=start_date,
    )


# ── Horoscope ────────────────────────────────────────────────────────────────


@mcp.tool()
def get_horoscope(
    sign: str,
    period: str = "today",
) -> str:
    """Génère les données d'horoscope pour un signe du zodiaque.

    Calcule les transits planétaires actuels par rapport au signe solaire demandé
    et identifie les influences majeures pour la période choisie.

    Args:
        sign: Signe du zodiaque en français (ex: "Bélier", "Taureau", "Gémeaux", "Cancer",
              "Lion", "Vierge", "Balance", "Scorpion", "Sagittaire", "Capricorne",
              "Verseau", "Poissons").
        period: Période demandée — "today" (aujourd'hui), "week" (cette semaine),
                ou "month" (ce mois).

    Returns:
        JSON avec les transits significatifs et influences pour le signe.
    """
    from app.tools.astro.horoscope import get_horoscope as _impl

    return _impl(sign=sign, period=period)


# ── Compatibility ────────────────────────────────────────────────────────────


@mcp.tool()
def get_compatibility(
    birth_date_a: str,
    birth_time_a: str = "12:00",
    birth_place_a: str = "",
    birth_date_b: str = "",
    birth_time_b: str = "12:00",
    birth_place_b: str = "",
    focus: str = "general",
) -> str:
    """Calcule la compatibilité astrologique (synastrie) entre deux personnes.

    Compare les thèmes nataux de deux personnes et analyse les aspects croisés
    pour évaluer la compatibilité amoureuse, professionnelle ou générale.

    Args:
        birth_date_a: Date de naissance de la personne A au format DD/MM/YYYY (ex: "15/03/1990").
        birth_time_a: Heure de naissance de la personne A au format HH:MM (ex: "14:30"). Par défaut "12:00".
        birth_place_a: Lieu de naissance de la personne A — ville et pays (ex: "Paris, France").
        birth_date_b: Date de naissance de la personne B au format DD/MM/YYYY (ex: "22/07/1988").
        birth_time_b: Heure de naissance de la personne B au format HH:MM (ex: "09:15"). Par défaut "12:00".
        birth_place_b: Lieu de naissance de la personne B — ville et pays (ex: "Lyon, France").
        focus: Domaine d'analyse — "amour", "travail" ou "general" (par défaut "general").

    Returns:
        JSON structuré avec les aspects croisés, les scores par domaine et une synthèse.
    """
    from app.tools.astro.compatibility import get_compatibility as _impl

    return _impl(
        birth_date_a=birth_date_a,
        birth_time_a=birth_time_a,
        birth_place_a=birth_place_a,
        birth_date_b=birth_date_b,
        birth_time_b=birth_time_b,
        birth_place_b=birth_place_b,
        focus=focus,
    )


# ── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    transport = "sse" if "--transport" in sys.argv and "sse" in sys.argv else "stdio"
    mcp.run(transport=transport)
