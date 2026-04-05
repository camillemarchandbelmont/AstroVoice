"""MCP Server — AstroVoice Astrology.

Expose astrology tools and reference resources via the Model Context Protocol.
Run standalone:
    python -m mcp_servers.mcp_astro
    fastmcp run mcp_servers/mcp_astro.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# Ensure app.* imports resolve when running standalone
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastmcp import FastMCP

from app.tools.astro.helpers import (
    ASPECTS,
    HOUSE_MEANINGS_FR,
    PLANETS,
    ZODIAC_SIGNS,
    ZODIAC_SIGNS_EN,
    ZODIAC_SYMBOLS,
    geocode_place,
    compute_planet_positions,
    compute_houses,
    assign_planets_to_houses,
    compute_aspects,
)

mcp = FastMCP("AstroVoice - Astrology")

# ── Inline sign reference data ───────────────────────────────────────────────

SIGN_DATA: dict[str, dict] = {
    "Bélier": {
        "sign_fr": "Bélier",
        "sign_en": "Aries",
        "symbol": "♈",
        "element": "Feu",
        "quality": "Cardinal",
        "ruling_planet": "Mars",
        "dates": "21 mars - 19 avril",
        "description_fr": "Premier signe du zodiaque, le Bélier incarne l'impulsion, le courage et l'initiative. Energie brute du printemps, il ouvre la voie.",
    },
    "Taureau": {
        "sign_fr": "Taureau",
        "sign_en": "Taurus",
        "symbol": "♉",
        "element": "Terre",
        "quality": "Fixe",
        "ruling_planet": "Vénus",
        "dates": "20 avril - 20 mai",
        "description_fr": "Le Taureau est le signe de la stabilité, de la sensualité et de la persévérance. Il construit avec patience et apprécie les plaisirs terrestres.",
    },
    "Gémeaux": {
        "sign_fr": "Gémeaux",
        "sign_en": "Gemini",
        "symbol": "♊",
        "element": "Air",
        "quality": "Mutable",
        "ruling_planet": "Mercure",
        "dates": "21 mai - 20 juin",
        "description_fr": "Les Gémeaux incarnent la communication, la curiosité et l'adaptabilité. Esprit vif et versatile, ils relient les idées et les personnes.",
    },
    "Cancer": {
        "sign_fr": "Cancer",
        "sign_en": "Cancer",
        "symbol": "♋",
        "element": "Eau",
        "quality": "Cardinal",
        "ruling_planet": "Lune",
        "dates": "21 juin - 22 juillet",
        "description_fr": "Le Cancer est le gardien du foyer et des émotions. Sensible et protecteur, il nourrit et enveloppe de sa tendresse ceux qu'il aime.",
    },
    "Lion": {
        "sign_fr": "Lion",
        "sign_en": "Leo",
        "symbol": "♌",
        "element": "Feu",
        "quality": "Fixe",
        "ruling_planet": "Soleil",
        "dates": "23 juillet - 22 août",
        "description_fr": "Le Lion rayonne de confiance, de générosité et de créativité. Il est le roi du zodiaque, celui qui inspire et brille par sa présence.",
    },
    "Vierge": {
        "sign_fr": "Vierge",
        "sign_en": "Virgo",
        "symbol": "♍",
        "element": "Terre",
        "quality": "Mutable",
        "ruling_planet": "Mercure",
        "dates": "23 août - 22 septembre",
        "description_fr": "La Vierge analyse, organise et perfectionne. Son intelligence pratique et son sens du détail en font le signe de l'amélioration continue.",
    },
    "Balance": {
        "sign_fr": "Balance",
        "sign_en": "Libra",
        "symbol": "♎",
        "element": "Air",
        "quality": "Cardinal",
        "ruling_planet": "Vénus",
        "dates": "23 septembre - 22 octobre",
        "description_fr": "La Balance recherche l'harmonie, la justice et la beauté. Diplomate et esthète, elle tisse des liens et cherche l'équilibre en toute chose.",
    },
    "Scorpion": {
        "sign_fr": "Scorpion",
        "sign_en": "Scorpio",
        "symbol": "♏",
        "element": "Eau",
        "quality": "Fixe",
        "ruling_planet": "Pluton (traditionnellement Mars)",
        "dates": "23 octobre - 21 novembre",
        "description_fr": "Le Scorpion plonge dans les profondeurs. Intense et transformateur, il ne craint ni la mort symbolique ni la renaissance.",
    },
    "Sagittaire": {
        "sign_fr": "Sagittaire",
        "sign_en": "Sagittarius",
        "symbol": "♐",
        "element": "Feu",
        "quality": "Mutable",
        "ruling_planet": "Jupiter",
        "dates": "22 novembre - 21 décembre",
        "description_fr": "Le Sagittaire est l'explorateur du zodiaque. Optimiste et philosophe, il vise toujours plus haut et plus loin, en quête de sens.",
    },
    "Capricorne": {
        "sign_fr": "Capricorne",
        "sign_en": "Capricorn",
        "symbol": "♑",
        "element": "Terre",
        "quality": "Cardinal",
        "ruling_planet": "Saturne",
        "dates": "22 décembre - 19 janvier",
        "description_fr": "Le Capricorne gravit la montagne avec discipline et ambition. Patient et structuré, il bâtit pour durer et atteint les sommets.",
    },
    "Verseau": {
        "sign_fr": "Verseau",
        "sign_en": "Aquarius",
        "symbol": "♒",
        "element": "Air",
        "quality": "Fixe",
        "ruling_planet": "Uranus (traditionnellement Saturne)",
        "dates": "20 janvier - 18 février",
        "description_fr": "Le Verseau est le visionnaire du zodiaque. Indépendant et humaniste, il innove et rêve d'un avenir meilleur pour tous.",
    },
    "Poissons": {
        "sign_fr": "Poissons",
        "sign_en": "Pisces",
        "symbol": "♓",
        "element": "Eau",
        "quality": "Mutable",
        "ruling_planet": "Neptune (traditionnellement Jupiter)",
        "dates": "19 février - 20 mars",
        "description_fr": "Les Poissons dissolvent les frontières entre rêve et réalité. Empathiques et mystiques, ils ressentent le monde à un niveau subtil.",
    },
}

# ── Planet reference data ────────────────────────────────────────────────────

PLANET_DATA: dict[str, dict] = {
    "Soleil": {
        "name_fr": "Soleil",
        "symbol": "☉",
        "domain": "Identité, vitalité, ego, volonté",
        "element": "Feu",
        "rules": "Lion",
        "description_fr": "Le Soleil représente le noyau de l'être, la conscience de soi, la force vitale et la créativité fondamentale.",
    },
    "Lune": {
        "name_fr": "Lune",
        "symbol": "☽",
        "domain": "Émotions, inconscient, mère, habitudes",
        "element": "Eau",
        "rules": "Cancer",
        "description_fr": "La Lune reflète le monde intérieur, les émotions, les besoins profonds et la manière dont on cherche la sécurité.",
    },
    "Mercure": {
        "name_fr": "Mercure",
        "symbol": "☿",
        "domain": "Communication, intellect, échanges, mental",
        "element": "Air / Terre",
        "rules": "Gémeaux, Vierge",
        "description_fr": "Mercure gouverne la pensée, la parole et les déplacements. Il est le messager qui relie les idées aux mots.",
    },
    "Vénus": {
        "name_fr": "Vénus",
        "symbol": "♀",
        "domain": "Amour, beauté, harmonie, valeurs, plaisir",
        "element": "Terre / Air",
        "rules": "Taureau, Balance",
        "description_fr": "Vénus incarne l'amour, l'attraction et le sens esthétique. Elle indique ce que l'on désire et comment on aime.",
    },
    "Mars": {
        "name_fr": "Mars",
        "symbol": "♂",
        "domain": "Action, énergie, désir, combat, courage",
        "element": "Feu",
        "rules": "Bélier",
        "description_fr": "Mars est la force d'action, l'élan combatif et la capacité à affirmer sa volonté dans le monde.",
    },
    "Jupiter": {
        "name_fr": "Jupiter",
        "symbol": "♃",
        "domain": "Expansion, chance, sagesse, voyages, foi",
        "element": "Feu",
        "rules": "Sagittaire",
        "description_fr": "Jupiter apporte croissance, générosité et optimisme. Il ouvre les horizons et attire l'abondance.",
    },
    "Saturne": {
        "name_fr": "Saturne",
        "symbol": "♄",
        "domain": "Structure, discipline, limites, temps, maturité",
        "element": "Terre",
        "rules": "Capricorne",
        "description_fr": "Saturne enseigne par la contrainte et la patience. Il structure, limite et pousse à la responsabilité.",
    },
    "Uranus": {
        "name_fr": "Uranus",
        "symbol": "♅",
        "domain": "Révolution, originalité, liberté, innovation",
        "element": "Air",
        "rules": "Verseau",
        "description_fr": "Uranus bouleverse l'ordre établi. Il apporte l'inattendu, l'innovation et l'émancipation.",
    },
    "Neptune": {
        "name_fr": "Neptune",
        "symbol": "♆",
        "domain": "Rêve, illusion, spiritualité, compassion, art",
        "element": "Eau",
        "rules": "Poissons",
        "description_fr": "Neptune dissout les frontières entre réel et imaginaire. Il inspire la mystique, l'art et la compassion universelle.",
    },
    "Pluton": {
        "name_fr": "Pluton",
        "symbol": "♇",
        "domain": "Transformation, pouvoir, mort/renaissance, inconscient",
        "element": "Eau",
        "rules": "Scorpion",
        "description_fr": "Pluton représente la transformation radicale, la destruction créatrice et la régénération profonde.",
    },
    "Chiron": {
        "name_fr": "Chiron",
        "symbol": "⚷",
        "domain": "Blessure, guérison, enseignement, pont",
        "element": "Mixte",
        "rules": "(débattu)",
        "description_fr": "Chiron est le guérisseur blessé. Il indique la blessure fondamentale et le chemin de guérison qui en découle.",
    },
    "Noeud Nord": {
        "name_fr": "Noeud Nord",
        "symbol": "☊",
        "domain": "Destinée, évolution, leçon de vie",
        "element": "—",
        "rules": "—",
        "description_fr": "Le Noeud Nord indique la direction d'évolution de l'âme, le chemin de croissance karmique à suivre.",
    },
    "Noeud Sud": {
        "name_fr": "Noeud Sud",
        "symbol": "☋",
        "domain": "Passé, acquis, zone de confort, karma",
        "element": "—",
        "rules": "—",
        "description_fr": "Le Noeud Sud représente les acquis des vies passées, les talents innés mais aussi la zone de confort à dépasser.",
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
# TOOLS
# ═══════════════════════════════════════════════════════════════════════════════


@mcp.tool()
def get_natal_chart(birth_date: str, birth_time: str = "12:00", birth_place: str = "Paris, France") -> str:
    """Calcule un thème natal complet (positions planétaires, maisons, aspects).

    Args:
        birth_date: Date de naissance au format DD/MM/YYYY (ex: "15/03/1990").
        birth_time: Heure de naissance au format HH:MM (ex: "14:30"). Défaut "12:00".
        birth_place: Lieu de naissance — ville et pays (ex: "Paris, France").

    Returns:
        JSON structuré avec toutes les données du thème natal.
    """
    from datetime import datetime, timezone as tz
    from zoneinfo import ZoneInfo

    try:
        dt_naive = datetime.strptime(f"{birth_date} {birth_time}", "%d/%m/%Y %H:%M")
    except ValueError:
        return json.dumps(
            {"error": f"Format de date invalide : '{birth_date} {birth_time}'. Utilisez DD/MM/YYYY HH:MM."},
            ensure_ascii=False,
        )

    try:
        geo = geocode_place(birth_place)
    except ValueError as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)

    local_tz = ZoneInfo(geo["timezone"])
    dt_local = dt_naive.replace(tzinfo=local_tz)
    dt_utc = dt_local.astimezone(tz.utc)
    time_known = birth_time != "12:00"

    positions = compute_planet_positions(dt_utc, geo["lat"], geo["lon"])
    houses = compute_houses(dt_utc, geo["lat"], geo["lon"])
    positions = assign_planets_to_houses(positions, houses)
    aspects = compute_aspects(positions)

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
            "note": "" if time_known else "Heure inconnue - Ascendant approximatif",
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
            for a in aspects[:15]
        ],
    }

    return json.dumps(result, ensure_ascii=False, indent=2)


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

    Args:
        natal_sun_sign: Signe solaire natal (ex: "Bélier", "Taureau").
        natal_sun_degree: Degré absolu du Soleil natal (0-360). Défaut 0.
        natal_moon_sign: Signe lunaire natal (optionnel).
        natal_moon_degree: Degré absolu de la Lune natale (0-360). Défaut 0.
        natal_asc_sign: Signe de l'Ascendant natal (optionnel).
        natal_asc_degree: Degré absolu de l'Ascendant natal (0-360). Défaut 0.

    Returns:
        JSON avec les transits actuels et aspects significatifs.
    """
    from datetime import datetime, timezone

    now_utc = datetime.now(timezone.utc)
    transit_positions = compute_planet_positions(now_utc, 48.8566, 2.3522)

    natal_positions: dict = {}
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

    transit_aspects = []
    if natal_positions:
        transit_aspects = compute_aspects(transit_positions, natal_positions, orb_factor=0.8)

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


@mcp.tool()
def get_horoscope(sign: str, period: str = "today") -> str:
    """Génère les données d'horoscope pour un signe du zodiaque.

    Args:
        sign: Signe du zodiaque en français (ex: "Bélier", "Taureau", "Gémeaux",
              "Cancer", "Lion", "Vierge", "Balance", "Scorpion", "Sagittaire",
              "Capricorne", "Verseau", "Poissons").
        period: Période — "today" (aujourd'hui), "week" (cette semaine),
                "month" (ce mois).

    Returns:
        JSON avec les transits significatifs et influences pour le signe.
    """
    from datetime import datetime, timezone

    SIGN_MIDPOINTS = {s: i * 30 + 15 for i, s in enumerate(ZODIAC_SIGNS)}

    sign_normalized = _normalize_sign(sign)
    if not sign_normalized:
        return json.dumps(
            {"error": f"Signe inconnu : '{sign}'. Utilisez un des 12 signes en français."},
            ensure_ascii=False,
        )

    sign_index = ZODIAC_SIGNS.index(sign_normalized)
    sign_degree = SIGN_MIDPOINTS[sign_normalized]

    now_utc = datetime.now(timezone.utc)
    transit_positions = compute_planet_positions(now_utc, 48.8566, 2.3522)

    sign_positions = {
        "Point Solaire": {
            "absolute_degree": sign_degree,
            "sign_fr": sign_normalized,
        }
    }

    sign_aspects = compute_aspects(transit_positions, sign_positions, orb_factor=1.2)

    _planet_domains = {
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
        "Noeud Nord": "destinée et évolution karmique",
        "Noeud Sud": "acquis passés et zone de confort",
        "Chiron": "blessure intérieure et guérison",
    }

    _aspect_tones = {
        "Conjonction": "fusion intense",
        "Trigone": "harmonie et fluidité",
        "Sextile": "opportunité favorable",
        "Carré": "tension et défi",
        "Opposition": "confrontation et conscience",
        "Quinconce": "ajustement nécessaire",
        "Semi-sextile": "légère stimulation",
    }

    influences = []
    for a in sign_aspects[:8]:
        influences.append({
            "planet": a["planet_a"],
            "aspect": a["aspect"],
            "symbol": a["symbol"],
            "intensity": a["intensity"],
            "domain": _planet_domains.get(a["planet_a"], "influence générale"),
            "tone": _aspect_tones.get(a["aspect"], "influence neutre"),
        })

    period_labels = {"today": "aujourd'hui", "week": "cette semaine", "month": "ce mois-ci"}

    positive = sum(1 for i in influences if i["aspect"] in ("Trigone", "Sextile", "Conjonction"))
    challenging = sum(1 for i in influences if i["aspect"] in ("Carré", "Opposition"))
    if positive > challenging * 2:
        general_tone = "très favorable"
    elif positive > challenging:
        general_tone = "favorable"
    elif challenging > positive:
        general_tone = "tendu mais stimulant"
    else:
        general_tone = "mixte"

    result = {
        "type": "horoscope",
        "sign": sign_normalized,
        "sign_symbol": ZODIAC_SYMBOLS[sign_index],
        "period": period_labels.get(period, period),
        "date": now_utc.strftime("%d/%m/%Y"),
        "influences": influences,
        "dominant_planets": [i["planet"] for i in influences[:3]],
        "general_tone": general_tone,
    }

    return json.dumps(result, ensure_ascii=False, indent=2)


def _normalize_sign(sign: str) -> str | None:
    """Normalize a sign name to canonical French form."""
    sign_lower = sign.lower().strip()
    for s in ZODIAC_SIGNS:
        if s.lower() == sign_lower:
            return s
    aliases = {
        "belier": "Bélier",
        "gemeaux": "Gémeaux",
        "vierge": "Vierge",
        "poisson": "Poissons",
    }
    return aliases.get(sign_lower)


# ═══════════════════════════════════════════════════════════════════════════════
# RESOURCES
# ═══════════════════════════════════════════════════════════════════════════════


@mcp.resource("astro://signs/{sign}")
def get_sign_resource(sign: str) -> str:
    """Retourne les informations de référence d'un signe du zodiaque.

    Args:
        sign: Nom du signe en français (ex: "Bélier", "Taureau").
    """
    normalized = _normalize_sign(sign)
    if not normalized or normalized not in SIGN_DATA:
        return json.dumps(
            {"error": f"Signe inconnu : '{sign}'. Signes valides : {', '.join(SIGN_DATA.keys())}"},
            ensure_ascii=False,
        )
    return json.dumps(SIGN_DATA[normalized], ensure_ascii=False, indent=2)


@mcp.resource("astro://planets/{planet}")
def get_planet_resource(planet: str) -> str:
    """Retourne les informations de référence d'une planète.

    Args:
        planet: Nom de la planète en français (ex: "Soleil", "Lune", "Mercure").
    """
    # Try exact match first, then case-insensitive
    data = PLANET_DATA.get(planet)
    if not data:
        planet_lower = planet.lower().strip()
        for key, val in PLANET_DATA.items():
            if key.lower() == planet_lower:
                data = val
                break
    if not data:
        return json.dumps(
            {"error": f"Planète inconnue : '{planet}'. Planètes valides : {', '.join(PLANET_DATA.keys())}"},
            ensure_ascii=False,
        )
    return json.dumps(data, ensure_ascii=False, indent=2)


@mcp.resource("astro://houses/{house_number}")
def get_house_resource(house_number: int) -> str:
    """Retourne la signification d'une maison astrologique.

    Args:
        house_number: Numéro de la maison (1 à 12).
    """
    if house_number not in HOUSE_MEANINGS_FR:
        return json.dumps(
            {"error": f"Maison invalide : {house_number}. Valeurs valides : 1 à 12."},
            ensure_ascii=False,
        )
    return json.dumps(
        {
            "house": house_number,
            "meaning_fr": HOUSE_MEANINGS_FR[house_number],
        },
        ensure_ascii=False,
        indent=2,
    )


@mcp.resource("astro://aspects/{aspect_name}")
def get_aspect_resource(aspect_name: str) -> str:
    """Retourne la définition d'un aspect astrologique.

    Args:
        aspect_name: Nom de l'aspect (ex: "Conjonction", "Trigone", "Carré").
    """
    data = ASPECTS.get(aspect_name)
    if not data:
        # Case-insensitive fallback
        name_lower = aspect_name.lower().strip()
        for key, val in ASPECTS.items():
            if key.lower() == name_lower:
                data = val
                aspect_name = key
                break
    if not data:
        return json.dumps(
            {"error": f"Aspect inconnu : '{aspect_name}'. Aspects valides : {', '.join(ASPECTS.keys())}"},
            ensure_ascii=False,
        )
    return json.dumps(
        {"name": aspect_name, **data},
        ensure_ascii=False,
        indent=2,
    )


# ═══════════════════════════════════════════════════════════════════════════════
# ENTRYPOINT
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    mcp.run()
