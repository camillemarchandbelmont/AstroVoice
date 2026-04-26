"""MCP server exposing ALL AstroVoice tools via a single FastMCP instance.

Combines astrology, tarot, numerology, runes, oracle, knowledge-base tools,
MCP Resources (readable data), MCP Prompts (multilingual templates),
and MCP Apps (interactive SVG/HTML UIs) into one server.

Tools exposed (13):
    - get_natal_chart, get_transits, get_weekly_transits, get_horoscope, get_compatibility
    - draw_cards, calculate_numerology, draw_runes, draw_oracle, channel_intuitive
    - kb_search, memory_read, memory_write

Resources exposed (9 URI schemes):
    - astro://signs/{sign_name}           — zodiac sign data
    - astro://planets/{planet}            — planet symbolism
    - astro://houses/{n}                  — astrological house meanings
    - astro://aspects/{aspect}            — aspect interpretations
    - tarot://cards/{card_id}             — individual tarot card data
    - tarot://spreads/{spread_type}       — spread layouts
    - numerology://numbers/{n}            — numerology number meanings
    - runes://futhark/{rune_id}           — Elder Futhark rune data
    - oracle://lenormand/{id}             — Lenormand card meanings

Prompts exposed (6 multilingual templates):
    - natal_chart_narrative_{lang}        — natal chart reading template
    - tarot_spread_narrative_{lang}       — tarot reading template
    - numerology_reading_{lang}           — numerology reading template
    - runes_casting_narrative_{lang}      — runes reading template
    - oracle_reading_{lang}               — oracle reading template
    - daily_guidance_{lang}               — daily guidance template

MCP Apps (2 interactive UIs):
    - ui://astro/natal_chart_wheel        — interactive SVG zodiac wheel
    - ui://tarot/card_reveal              — tarot card flip animation

Usage:
    # stdio transport (default)
    python -m app.mcp.combined_server

    # SSE transport
    python -m app.mcp.combined_server --transport sse
"""

from __future__ import annotations

import json
import sys

from fastmcp import FastMCP

mcp = FastMCP("AstroVoice - Complet")


# ═════════════════════════════════════════════════════════════════════════════
# TOOLS — Astrology
# ═════════════════════════════════════════════════════════════════════════════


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
        birth_date_a: Date de naissance de la personne A au format DD/MM/YYYY.
        birth_time_a: Heure de naissance de la personne A au format HH:MM. Par défaut "12:00".
        birth_place_a: Lieu de naissance de la personne A (ex: "Paris, France").
        birth_date_b: Date de naissance de la personne B au format DD/MM/YYYY.
        birth_time_b: Heure de naissance de la personne B au format HH:MM. Par défaut "12:00".
        birth_place_b: Lieu de naissance de la personne B (ex: "Lyon, France").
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


# ═════════════════════════════════════════════════════════════════════════════
# TOOLS — Voyance
# ═════════════════════════════════════════════════════════════════════════════


@mcp.tool()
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
    from app.tools.voyance.tarot import draw_cards as _impl

    return _impl(spread_type=spread_type, deck=deck, question=question)


@mcp.tool()
def calculate_numerology(
    birth_date: str,
    birth_name: str = "",
    language: str = "fr",
) -> str:
    """Calcule les chiffres numéraux principaux à partir de la date et du nom de naissance.

    Calcule le Chemin de Vie, l'Expression, l'Intime, la Réalisation,
    l'Année Personnelle, les dettes karmiques, et identifie les nombres maîtres.

    Args:
        birth_date: Date de naissance au format DD/MM/YYYY (ex: "15/03/1990").
        birth_name: Nom complet à la naissance (prénom + nom). Optionnel.
        language: Langue de l'interprétation — "fr", "en", "es". Défaut: "fr".

    Returns:
        JSON avec tous les chiffres numéraux et leurs interprétations.
    """
    from app.tools.voyance.numerology import calculate_numerology as _impl

    return _impl(birth_date=birth_date, birth_name=birth_name, language=language)


@mcp.tool()
def draw_runes(
    count: int = 3,
    question: str = "",
    language: str = "fr",
) -> str:
    """Tire des runes de l'alphabet Elder Futhark (CSPRNG).

    Tire 1, 3 ou 5 runes de l'Elder Futhark avec orientation (droite/renversée).
    Utilise un générateur aléatoire cryptographiquement sécurisé (secrets.SystemRandom).

    Args:
        count: Nombre de runes à tirer — 1, 3, ou 5. Défaut: 3.
        question: Question optionnelle du consultant pour contextualiser le tirage.
        language: Langue de l'interprétation — "fr", "en", "es". Défaut: "fr".

    Returns:
        JSON avec les runes tirées, leurs significations et une interprétation globale.
    """
    from app.tools.voyance.runes import draw_runes as _impl

    return _impl(count=count, question=question, language=language)


@mcp.tool()
def draw_oracle(
    deck_type: str = "generic",
    count: int = 3,
    question: str = "",
    language: str = "fr",
) -> str:
    """Effectue un tirage d'oracle (générique ou Lenormand).

    Tire des cartes d'oracle avec CSPRNG. Supporte le deck générique (44 cartes)
    et le Petit Lenormand (36 cartes) avec leurs combinaisons spécifiques.

    Args:
        deck_type: Type de deck — "generic" (44 cartes) ou "lenormand" (36 cartes). Défaut: "generic".
        count: Nombre de cartes à tirer — 1 à 5. Défaut: 3.
        question: Question optionnelle du consultant.
        language: Langue de l'interprétation — "fr", "en", "es". Défaut: "fr".

    Returns:
        JSON avec les cartes tirées et une interprétation globale.
    """
    from app.tools.voyance.oracle import draw_oracle as _impl

    return _impl(deck_type=deck_type, count=count, question=question, language=language)


@mcp.tool()
def channel_intuitive(
    intention: str = "",
    energy_note: str = "",
    language: str = "fr",
) -> str:
    """Canal intuitif — lecture d'énergie et des chakras via la base de connaissances.

    Interroge la base de connaissances pour fournir un guidage intuitif basé sur
    le système des chakras et les axes énergétiques. Aucun calcul — pure lecture d'énergie.

    Args:
        intention: Intention ou domaine de vie à explorer (ex: "relation amoureuse", "travail").
        energy_note: Note subjective sur l'état énergétique actuel (ex: "je me sens bloqué").
        language: Langue de l'interprétation — "fr", "en", "es". Défaut: "fr".

    Returns:
        JSON avec le profil chakra, les axes énergétiques et le message intuitif.
    """
    from app.tools.voyance.intuitive import channel_intuitive as _impl

    return _impl(intention=intention, energy_note=energy_note, language=language)


# ═════════════════════════════════════════════════════════════════════════════
# TOOLS — Knowledge Base & Memory
# ═════════════════════════════════════════════════════════════════════════════


@mcp.tool()
def kb_search(
    query: str,
    discipline: str = "",
    domain: str = "",
    top_k: int = 5,
) -> str:
    """Recherche sémantique dans la base de connaissances AstroVoice.

    Cherche les fragments les plus pertinents dans le corpus d'astrologie
    et de tarot pour enrichir les interprétations. Utilise cette fonction
    dans l'étape 4 du SOP pour enrichir le contexte.

    Args:
        query: Requête en langage naturel (ex: "Soleil en Scorpion maison 8 amour").
        discipline: Filtre par discipline : "astrology" ou "tarot". Laisser vide pour tout.
        domain: Filtre par domaine : "love", "career", "health", "spirituality",
                "money", "family", "general". Laisser vide pour tout.
        top_k: Nombre maximum de résultats (défaut: 5).

    Returns:
        JSON avec les fragments pertinents trouvés dans la KB.
    """
    from app.knowledge.kb_search import kb_search as _impl

    return _impl(query=query, discipline=discipline, domain=domain, top_k=top_k)


@mcp.tool()
def memory_read(
    namespace: str,
    actor_id: str = "default",
    session_id: str = "",
    key: str = "",
    limit: int = 10,
) -> str:
    """Lit des données depuis la mémoire persistante (SQLite 3 niveaux).

    Accède aux faits sémantiques, préférences, résumés de sessions ou événements
    épisodiques pour un utilisateur ou une session donnée.

    Args:
        namespace: Espace de données — "facts", "preferences", "summaries", "events".
        actor_id: Identifiant de l'utilisateur. Défaut: "default".
        session_id: Identifiant de session (requis pour "summaries" et "events").
        key: Clé spécifique à lire (pour "facts" et "preferences"). Optionnel.
        limit: Nombre maximum d'entrées à retourner. Défaut: 10.

    Returns:
        JSON avec les données mémorisées trouvées.
    """
    from app.memory.memory_tools import memory_read as _impl

    return _impl(
        namespace=namespace,
        actor_id=actor_id,
        session_id=session_id,
        key=key,
        limit=limit,
    )


@mcp.tool()
def memory_write(
    namespace: str,
    data: str,
    actor_id: str = "default",
    session_id: str = "",
) -> str:
    """Écrit des données dans la mémoire persistante (SQLite 3 niveaux).

    Stocke des faits sémantiques, préférences utilisateur, résumés de sessions
    ou événements épisodiques pour une utilisation future.

    Args:
        namespace: Espace de données — "facts", "preferences", "summaries", "events".
        data: Données à stocker au format JSON string.
        actor_id: Identifiant de l'utilisateur. Défaut: "default".
        session_id: Identifiant de session (requis pour "summaries" et "events").

    Returns:
        JSON confirmant l'écriture ou indiquant une erreur.
    """
    from app.memory.memory_tools import memory_write as _impl

    return _impl(
        namespace=namespace,
        data=data,
        actor_id=actor_id,
        session_id=session_id,
    )


# ═════════════════════════════════════════════════════════════════════════════
# RESOURCES — Astrology Data
# ═════════════════════════════════════════════════════════════════════════════

_ZODIAC_SIGNS: dict[str, dict] = {
    "aries": {
        "name_fr": "Bélier", "name_en": "Aries", "symbol": "♈",
        "element": "feu", "modality": "cardinal", "ruler": "Mars",
        "house": 1, "dates": "21 mars – 19 avril",
        "keywords": ["initiative", "courage", "impulsivité", "énergie", "leadership"],
        "description_fr": "Le Bélier est le premier signe du zodiaque, porteur de l'énergie du commencement. Gouverné par Mars, il incarne la force vitale, le courage et l'action directe.",
    },
    "taurus": {
        "name_fr": "Taureau", "name_en": "Taurus", "symbol": "♉",
        "element": "terre", "modality": "fixe", "ruler": "Vénus",
        "house": 2, "dates": "20 avril – 20 mai",
        "keywords": ["stabilité", "sensualité", "persévérance", "matériel", "patience"],
        "description_fr": "Le Taureau cherche la sécurité et la beauté. Vénus lui confère un sens aigu des plaisirs matériels et une grande fidélité.",
    },
    "gemini": {
        "name_fr": "Gémeaux", "name_en": "Gemini", "symbol": "♊",
        "element": "air", "modality": "mutable", "ruler": "Mercure",
        "house": 3, "dates": "21 mai – 20 juin",
        "keywords": ["communication", "dualité", "curiosité", "adaptabilité", "intellect"],
        "description_fr": "Les Gémeaux sont les messagers du zodiaque. Mercure les dote d'une soif d'apprendre et d'une vivacité intellectuelle insatiable.",
    },
    "cancer": {
        "name_fr": "Cancer", "name_en": "Cancer", "symbol": "♋",
        "element": "eau", "modality": "cardinal", "ruler": "Lune",
        "house": 4, "dates": "21 juin – 22 juillet",
        "keywords": ["émotions", "famille", "intuition", "mémoire", "protection"],
        "description_fr": "Le Cancer est le signe de la mère, du foyer et de la mémoire émotionnelle. La Lune amplifie son intuition et sa sensibilité.",
    },
    "leo": {
        "name_fr": "Lion", "name_en": "Leo", "symbol": "♌",
        "element": "feu", "modality": "fixe", "ruler": "Soleil",
        "house": 5, "dates": "23 juillet – 22 août",
        "keywords": ["créativité", "générosité", "fierté", "expression", "royauté"],
        "description_fr": "Le Lion rayonne sous l'influence du Soleil. Magnétique et généreux, il cherche à créer, à briller et à inspirer les autres.",
    },
    "virgo": {
        "name_fr": "Vierge", "name_en": "Virgo", "symbol": "♍",
        "element": "terre", "modality": "mutable", "ruler": "Mercure",
        "house": 6, "dates": "23 août – 22 septembre",
        "keywords": ["analyse", "service", "perfectionnisme", "santé", "discernement"],
        "description_fr": "La Vierge est le signe de l'artisan et du guérisseur. Gouvernée par Mercure, elle cherche la perfection et l'utilité dans chaque action.",
    },
    "libra": {
        "name_fr": "Balance", "name_en": "Libra", "symbol": "♎",
        "element": "air", "modality": "cardinal", "ruler": "Vénus",
        "house": 7, "dates": "23 septembre – 22 octobre",
        "keywords": ["harmonie", "justice", "diplomatie", "relation", "équilibre"],
        "description_fr": "La Balance est le signe des relations et de la justice. Vénus lui inspire un sens profond de l'harmonie et de la beauté dans les liens humains.",
    },
    "scorpio": {
        "name_fr": "Scorpion", "name_en": "Scorpio", "symbol": "♏",
        "element": "eau", "modality": "fixe", "ruler": "Pluton / Mars",
        "house": 8, "dates": "23 octobre – 21 novembre",
        "keywords": ["transformation", "profondeur", "mystère", "pouvoir", "régénération"],
        "description_fr": "Le Scorpion plonge dans les abysses de l'âme humaine. Pluton lui confère une puissance transformatrice et une fascination pour le caché.",
    },
    "sagittarius": {
        "name_fr": "Sagittaire", "name_en": "Sagittarius", "symbol": "♐",
        "element": "feu", "modality": "mutable", "ruler": "Jupiter",
        "house": 9, "dates": "22 novembre – 21 décembre",
        "keywords": ["philosophie", "voyage", "liberté", "optimisme", "sagesse"],
        "description_fr": "Le Sagittaire est l'explorateur du zodiaque. Jupiter lui ouvre les horizons de la philosophie, du voyage et de la quête de sens.",
    },
    "capricorn": {
        "name_fr": "Capricorne", "name_en": "Capricorn", "symbol": "♑",
        "element": "terre", "modality": "cardinal", "ruler": "Saturne",
        "house": 10, "dates": "22 décembre – 19 janvier",
        "keywords": ["ambition", "discipline", "structure", "responsabilité", "persévérance"],
        "description_fr": "Le Capricorne gravit méthodiquement la montagne du succès. Saturne lui enseigne la patience, la rigueur et la maîtrise de soi.",
    },
    "aquarius": {
        "name_fr": "Verseau", "name_en": "Aquarius", "symbol": "♒",
        "element": "air", "modality": "fixe", "ruler": "Uranus / Saturne",
        "house": 11, "dates": "20 janvier – 18 février",
        "keywords": ["originalité", "humanisme", "liberté", "innovation", "communauté"],
        "description_fr": "Le Verseau est le visionnaire du zodiaque. Uranus lui insuffle un désir de révolutionner le monde et de défendre les idéaux humanistes.",
    },
    "pisces": {
        "name_fr": "Poissons", "name_en": "Pisces", "symbol": "♓",
        "element": "eau", "modality": "mutable", "ruler": "Neptune / Jupiter",
        "house": 12, "dates": "19 février – 20 mars",
        "keywords": ["spiritualité", "empathie", "rêve", "sacrifice", "dissolution"],
        "description_fr": "Les Poissons naviguent entre les mondes visible et invisible. Neptune les baigne dans l'empathie universelle et la créativité mystique.",
    },
}

_PLANETS: dict[str, dict] = {
    "soleil": {
        "name_fr": "Soleil", "name_en": "Sun", "symbol": "☉",
        "type": "luminaire", "rules": ["Lion"],
        "domain": "identité, vitalité, expression de soi, ego, père",
        "keywords": ["identité", "vitalité", "volonté", "leadership", "conscience"],
        "description_fr": "Le Soleil représente le cœur de l'être, l'identité consciente et la force vitale. Il symbolise le chemin vers la réalisation de soi.",
    },
    "lune": {
        "name_fr": "Lune", "name_en": "Moon", "symbol": "☽",
        "type": "luminaire", "rules": ["Cancer"],
        "domain": "émotions, instincts, mémoire, mère, inconscient",
        "keywords": ["émotions", "instinct", "mémoire", "besoin", "réceptivité"],
        "description_fr": "La Lune gouverne le monde émotionnel et les réactions instinctives. Elle représente la mère, le passé et notre rapport au sécurité.",
    },
    "mercure": {
        "name_fr": "Mercure", "name_en": "Mercury", "symbol": "☿",
        "type": "personnel", "rules": ["Gémeaux", "Vierge"],
        "domain": "communication, intellect, commerce, déplacements",
        "keywords": ["communication", "intellect", "adaptabilité", "analyse", "échange"],
        "description_fr": "Mercure est le messager du zodiaque. Il gouverne la pensée, la communication, les contrats et les déplacements quotidiens.",
    },
    "venus": {
        "name_fr": "Vénus", "name_en": "Venus", "symbol": "♀",
        "type": "personnel", "rules": ["Taureau", "Balance"],
        "domain": "amour, beauté, plaisir, argent, harmonie",
        "keywords": ["amour", "beauté", "harmonie", "plaisir", "valeurs"],
        "description_fr": "Vénus gouverne l'amour, la beauté et les valeurs. Elle représente notre capacité à attirer et à apprécier ce qui nous est cher.",
    },
    "mars": {
        "name_fr": "Mars", "name_en": "Mars", "symbol": "♂",
        "type": "personnel", "rules": ["Bélier", "Scorpion"],
        "domain": "action, désir, courage, conflit, énergie physique",
        "keywords": ["action", "désir", "courage", "combativité", "dynamisme"],
        "description_fr": "Mars est la planète de l'action et du désir. Il représente l'énergie physique, le courage et notre façon d'affirmer notre volonté.",
    },
    "jupiter": {
        "name_fr": "Jupiter", "name_en": "Jupiter", "symbol": "♃",
        "type": "social", "rules": ["Sagittaire", "Poissons"],
        "domain": "expansion, chance, philosophie, loi, voyage",
        "keywords": ["expansion", "chance", "optimisme", "sagesse", "abondance"],
        "description_fr": "Jupiter est la planète de la chance et de l'expansion. Il représente la croissance spirituelle, philosophique et matérielle.",
    },
    "saturne": {
        "name_fr": "Saturne", "name_en": "Saturn", "symbol": "♄",
        "type": "social", "rules": ["Capricorne", "Verseau"],
        "domain": "structure, discipline, karma, temps, restriction",
        "keywords": ["discipline", "structure", "responsabilité", "karma", "patience"],
        "description_fr": "Saturne est le grand enseignant du zodiaque. Il impose des limites et des épreuves pour nous faire grandir en sagesse et en maturité.",
    },
    "uranus": {
        "name_fr": "Uranus", "name_en": "Uranus", "symbol": "⛢",
        "type": "transpersonnel", "rules": ["Verseau"],
        "domain": "révolution, originalité, liberté, technologie, éveil",
        "keywords": ["révolution", "originalité", "liberté", "rupture", "innovation"],
        "description_fr": "Uranus est la planète de l'éveil et de la révolution. Il représente le changement soudain, l'originalité et la libération des structures obsolètes.",
    },
    "neptune": {
        "name_fr": "Neptune", "name_en": "Neptune", "symbol": "♆",
        "type": "transpersonnel", "rules": ["Poissons"],
        "domain": "spiritualité, illusion, rêve, compassion, mystique",
        "keywords": ["spiritualité", "illusion", "rêve", "compassion", "dissolution"],
        "description_fr": "Neptune dissout les frontières entre le réel et l'imaginaire. Il représente la spiritualité, l'empathie universelle et la quête d'absolu.",
    },
    "pluton": {
        "name_fr": "Pluton", "name_en": "Pluto", "symbol": "♇",
        "type": "transpersonnel", "rules": ["Scorpion"],
        "domain": "transformation, mort, renaissance, pouvoir, abysses",
        "keywords": ["transformation", "pouvoir", "mort-renaissance", "profondeur", "régénération"],
        "description_fr": "Pluton est la planète de la transformation profonde. Il représente les forces souterraines, la mort symbolique et la renaissance de l'âme.",
    },
}

_HOUSES: dict[int, dict] = {
    1: {"name_fr": "Maison I — Ascendant", "domain": "Personnalité, apparence, identité", "keywords": ["soi", "corps", "début", "apparence", "identité"]},
    2: {"name_fr": "Maison II — Possessions", "domain": "Argent, valeurs, biens matériels", "keywords": ["argent", "valeurs", "ressources", "biens", "sécurité"]},
    3: {"name_fr": "Maison III — Communication", "domain": "Frères, déplacements courts, intellect", "keywords": ["communication", "intellect", "fratrie", "déplacements", "apprentissage"]},
    4: {"name_fr": "Maison IV — Foyer", "domain": "Famille, origines, maison, racines", "keywords": ["famille", "maison", "racines", "mère", "origines"]},
    5: {"name_fr": "Maison V — Créativité", "domain": "Amour, enfants, créativité, plaisirs", "keywords": ["créativité", "amour", "enfants", "jeu", "expression"]},
    6: {"name_fr": "Maison VI — Santé", "domain": "Travail quotidien, santé, service", "keywords": ["santé", "travail", "service", "routine", "analyse"]},
    7: {"name_fr": "Maison VII — Partenariat", "domain": "Relations, mariage, associés, adversaires", "keywords": ["partenariat", "mariage", "contrats", "opposition", "coopération"]},
    8: {"name_fr": "Maison VIII — Transformation", "domain": "Mort, héritage, sexualité, crise", "keywords": ["transformation", "héritage", "sexualité", "crise", "régénération"]},
    9: {"name_fr": "Maison IX — Philosophie", "domain": "Voyages lointains, études supérieures, religion", "keywords": ["voyage", "philosophie", "religion", "études", "expansion"]},
    10: {"name_fr": "Maison X — Carrière (MC)", "domain": "Carrière, statut social, ambitions", "keywords": ["carrière", "ambition", "statut", "réputation", "père"]},
    11: {"name_fr": "Maison XI — Amis", "domain": "Amis, groupes, idéaux, projets futurs", "keywords": ["amitié", "communauté", "idéaux", "projets", "réseaux"]},
    12: {"name_fr": "Maison XII — Inconscient", "domain": "Karma, isolement, spiritualité, inconscient", "keywords": ["karma", "inconscient", "isolement", "spiritualité", "sacrifice"]},
}

_ASPECTS: dict[str, dict] = {
    "conjonction": {
        "angle": 0, "orbe": 8, "nature": "neutre/intense",
        "keywords": ["fusion", "intensité", "concentration", "départ"],
        "description_fr": "La conjonction fusionne les énergies des deux planètes. Son caractère dépend des planètes impliquées — elle amplifie et concentre.",
    },
    "sextile": {
        "angle": 60, "orbe": 6, "nature": "harmonieux",
        "keywords": ["opportunité", "coopération", "talent", "facilité"],
        "description_fr": "Le sextile favorise les opportunités et la coopération. Il représente un talent latent qui demande un effort conscient pour s'exprimer.",
    },
    "carre": {
        "angle": 90, "orbe": 8, "nature": "tendu",
        "keywords": ["tension", "action", "obstacle", "croissance forcée"],
        "description_fr": "Le carré crée une friction productive. Il pousse à l'action et génère une croissance par la résolution de conflits internes ou externes.",
    },
    "trigone": {
        "angle": 120, "orbe": 8, "nature": "harmonieux",
        "keywords": ["harmonie", "talent naturel", "flux", "facilité"],
        "description_fr": "Le trigone est l'aspect le plus harmonieux. Il représente des dons naturels, une circulation fluide de l'énergie et des circonstances favorables.",
    },
    "opposition": {
        "angle": 180, "orbe": 8, "nature": "tendu/polarisant",
        "keywords": ["polarité", "équilibre", "projection", "tension relationnelle"],
        "description_fr": "L'opposition crée une polarité entre deux forces. Elle invite à l'intégration des contraires et peut se manifester par des tensions dans les relations.",
    },
    "quinconce": {
        "angle": 150, "orbe": 3, "nature": "inconfortable",
        "keywords": ["ajustement", "inadaptation", "crise mineure", "réévaluation"],
        "description_fr": "Le quinconce demande un ajustement constant entre deux énergies incompatibles. Il est souvent associé à des situations qui nécessitent une adaptation.",
    },
}


@mcp.resource("astro://signs/{sign_name}")
def get_sign_resource(sign_name: str) -> str:
    """Données complètes d'un signe zodiacal (symbole, élément, maître, mots-clés).

    Args:
        sign_name: Nom du signe en anglais minuscules (ex: "aries", "taurus", "gemini",
                   "cancer", "leo", "virgo", "libra", "scorpio", "sagittarius",
                   "capricorn", "aquarius", "pisces").

    Returns:
        JSON avec toutes les données du signe zodiacal.
    """
    key = sign_name.lower().strip()
    if key in _ZODIAC_SIGNS:
        return json.dumps(_ZODIAC_SIGNS[key], ensure_ascii=False)
    return json.dumps({"error": f"Signe inconnu: {sign_name}", "available": list(_ZODIAC_SIGNS.keys())})


@mcp.resource("astro://planets/{planet}")
def get_planet_resource(planet: str) -> str:
    """Symbolisme et domaines d'une planète astrologique.

    Args:
        planet: Nom de la planète en français minuscules (ex: "soleil", "lune",
                "mercure", "venus", "mars", "jupiter", "saturne", "uranus",
                "neptune", "pluton").

    Returns:
        JSON avec le symbolisme, les maisons et les domaines de la planète.
    """
    key = planet.lower().strip()
    if key in _PLANETS:
        return json.dumps(_PLANETS[key], ensure_ascii=False)
    return json.dumps({"error": f"Planète inconnue: {planet}", "available": list(_PLANETS.keys())})


@mcp.resource("astro://houses/{n}")
def get_house_resource(n: str) -> str:
    """Signification d'une maison astrologique (1 à 12).

    Args:
        n: Numéro de la maison entre 1 et 12.

    Returns:
        JSON avec le nom, le domaine et les mots-clés de la maison.
    """
    try:
        num = int(n)
        if num in _HOUSES:
            return json.dumps({"house": num, **_HOUSES[num]}, ensure_ascii=False)
        return json.dumps({"error": f"Maison invalide: {n}. Doit être entre 1 et 12."})
    except ValueError:
        return json.dumps({"error": f"Numéro de maison invalide: {n}"})


@mcp.resource("astro://aspects/{aspect}")
def get_aspect_resource(aspect: str) -> str:
    """Description et nature d'un aspect astrologique.

    Args:
        aspect: Nom de l'aspect en français minuscules (ex: "conjonction", "sextile",
                "carre", "trigone", "opposition", "quinconce").

    Returns:
        JSON avec l'angle, l'orbe, la nature et la description de l'aspect.
    """
    key = aspect.lower().strip()
    if key in _ASPECTS:
        return json.dumps({"aspect": key, **_ASPECTS[key]}, ensure_ascii=False)
    return json.dumps({"error": f"Aspect inconnu: {aspect}", "available": list(_ASPECTS.keys())})


# ═════════════════════════════════════════════════════════════════════════════
# RESOURCES — Tarot Data
# ═════════════════════════════════════════════════════════════════════════════

_TAROT_SPREADS: dict[str, dict] = {
    "single": {
        "name_fr": "Tirage Simple", "card_count": 1,
        "positions": [{"id": 0, "name_fr": "La carte du moment", "name_en": "Card of the moment"}],
        "description_fr": "Une seule carte pour une réponse directe ou un message quotidien.",
    },
    "three_card": {
        "name_fr": "Tirage en Croix (3 cartes)", "card_count": 3,
        "positions": [
            {"id": 0, "name_fr": "Passé", "name_en": "Past"},
            {"id": 1, "name_fr": "Présent", "name_en": "Present"},
            {"id": 2, "name_fr": "Futur", "name_en": "Future"},
        ],
        "description_fr": "Le classique passé-présent-futur. Révèle l'évolution d'une situation.",
    },
    "celtic_cross": {
        "name_fr": "Croix Celtique (10 cartes)", "card_count": 10,
        "positions": [
            {"id": 0, "name_fr": "Situation actuelle", "name_en": "Present situation"},
            {"id": 1, "name_fr": "Ce qui croise", "name_en": "Crossing"},
            {"id": 2, "name_fr": "Fondation", "name_en": "Foundation"},
            {"id": 3, "name_fr": "Passé récent", "name_en": "Recent past"},
            {"id": 4, "name_fr": "Possible futur", "name_en": "Possible future"},
            {"id": 5, "name_fr": "Futur proche", "name_en": "Near future"},
            {"id": 6, "name_fr": "Votre attitude", "name_en": "Your attitude"},
            {"id": 7, "name_fr": "Influences externes", "name_en": "External influences"},
            {"id": 8, "name_fr": "Espoirs et craintes", "name_en": "Hopes and fears"},
            {"id": 9, "name_fr": "Résultat final", "name_en": "Final outcome"},
        ],
        "description_fr": "Le tirage le plus complet et traditionnel. Analyse en profondeur une question.",
    },
    "relationship": {
        "name_fr": "Tirage Relation (5 cartes)", "card_count": 5,
        "positions": [
            {"id": 0, "name_fr": "Vous", "name_en": "You"},
            {"id": 1, "name_fr": "L'autre", "name_en": "The other"},
            {"id": 2, "name_fr": "La relation", "name_en": "The relationship"},
            {"id": 3, "name_fr": "Ce qui unit", "name_en": "What unites"},
            {"id": 4, "name_fr": "Potentiel", "name_en": "Potential"},
        ],
        "description_fr": "Explore la dynamique entre deux personnes et le potentiel relationnel.",
    },
    "career": {
        "name_fr": "Tirage Carrière (5 cartes)", "card_count": 5,
        "positions": [
            {"id": 0, "name_fr": "Situation professionnelle actuelle", "name_en": "Current situation"},
            {"id": 1, "name_fr": "Forces à exploiter", "name_en": "Strengths"},
            {"id": 2, "name_fr": "Obstacles à surmonter", "name_en": "Obstacles"},
            {"id": 3, "name_fr": "Action recommandée", "name_en": "Recommended action"},
            {"id": 4, "name_fr": "Résultat probable", "name_en": "Likely outcome"},
        ],
        "description_fr": "Analyse la situation professionnelle et les perspectives de carrière.",
    },
}


@mcp.resource("tarot://cards/{card_id}")
def get_tarot_card_resource(card_id: str) -> str:
    """Données complètes d'une carte de tarot (mots-clés, description, arcane).

    Args:
        card_id: Identifiant de la carte (ex: "major_00", "major_01", ..., "major_21",
                 "wands_01", "cups_01", "swords_01", "pentacles_01").

    Returns:
        JSON avec toutes les données de la carte (nom FR/EN, arcane, mots-clés).
    """
    from app.tools.voyance.tarot_data import MAJOR_ARCANA, MINOR_ARCANA

    all_cards = list(MAJOR_ARCANA) + list(MINOR_ARCANA)
    for card in all_cards:
        if card.card_id == card_id:
            return json.dumps({
                "card_id": card.card_id,
                "name_fr": card.name_fr,
                "name_en": card.name_en,
                "arcana": card.arcana,
                "number": card.number,
                "suit": card.suit,
                "keywords_upright": list(card.keywords_upright),
                "keywords_reversed": list(card.keywords_reversed),
                "description_fr": card.description_fr,
                "image_url": f"/tarot/{card.card_id}.jpg",
            }, ensure_ascii=False)
    return json.dumps({"error": f"Carte inconnue: {card_id}"})


@mcp.resource("tarot://spreads/{spread_type}")
def get_tarot_spread_resource(spread_type: str) -> str:
    """Disposition et positions d'un type de tirage tarot.

    Args:
        spread_type: Type de tirage (ex: "single", "three_card", "celtic_cross",
                     "relationship", "career").

    Returns:
        JSON avec les positions du tirage et leur signification.
    """
    key = spread_type.lower().strip()
    if key in _TAROT_SPREADS:
        return json.dumps(_TAROT_SPREADS[key], ensure_ascii=False)
    return json.dumps({"error": f"Type de tirage inconnu: {spread_type}", "available": list(_TAROT_SPREADS.keys())})


# ═════════════════════════════════════════════════════════════════════════════
# RESOURCES — Numerology Data
# ═════════════════════════════════════════════════════════════════════════════

_NUMEROLOGY_MEANINGS: dict[int, dict] = {
    1: {
        "name_fr": "L'Initiateur", "element": "feu",
        "keywords": ["indépendance", "leadership", "originalité", "courage", "ambition"],
        "description_fr": "Le 1 est le nombre de l'individualité et du leadership. Il symbolise le commencement, la volonté créatrice et la capacité à tracer sa propre voie.",
        "life_path_fr": "Vous êtes né(e) pour diriger et innover. Votre vie est jalonnée d'occasions d'affirmer votre unicité.",
        "is_master": False,
    },
    2: {
        "name_fr": "Le Diplomate", "element": "eau",
        "keywords": ["coopération", "sensibilité", "diplomatie", "dualité", "patience"],
        "description_fr": "Le 2 est le nombre de la dualité et de l'harmonie. Il représente la capacité à s'associer, à écouter et à créer des ponts entre les opposés.",
        "life_path_fr": "Vous avez un talent naturel pour la médiation et les relations. Votre force réside dans la douceur et l'intuition.",
        "is_master": False,
    },
    3: {
        "name_fr": "L'Expressif", "element": "feu",
        "keywords": ["créativité", "expression", "joie", "communication", "optimisme"],
        "description_fr": "Le 3 est le nombre de la créativité et de l'expression. Il symbolise l'enfant intérieur, la joie de vivre et le don de communication.",
        "life_path_fr": "Vous êtes ici pour créer et communiquer. L'art, les mots et les connexions sont au cœur de votre chemin.",
        "is_master": False,
    },
    4: {
        "name_fr": "Le Bâtisseur", "element": "terre",
        "keywords": ["stabilité", "travail", "méthode", "discipline", "fondation"],
        "description_fr": "Le 4 est le nombre de la construction et de l'ordre. Il représente le travail acharné, la méthode et la capacité à bâtir sur des fondations solides.",
        "life_path_fr": "Vous êtes le pilier sur lequel les autres s'appuient. Votre mission est de créer de la durabilité et de la sécurité.",
        "is_master": False,
    },
    5: {
        "name_fr": "L'Aventurier", "element": "air",
        "keywords": ["liberté", "changement", "aventure", "adaptabilité", "expérience"],
        "description_fr": "Le 5 est le nombre de la liberté et du mouvement. Il symbolise la soif d'expérience, l'adaptabilité et le besoin de changement constant.",
        "life_path_fr": "Votre vie est un voyage d'exploration. La variété, la liberté et l'expérience directe sont essentielles à votre épanouissement.",
        "is_master": False,
    },
    6: {
        "name_fr": "Le Nourrisseur", "element": "terre",
        "keywords": ["harmonie", "famille", "responsabilité", "service", "amour"],
        "description_fr": "Le 6 est le nombre de l'amour et de la responsabilité. Il représente le soin, la famille et la vocation à servir et harmoniser.",
        "life_path_fr": "Vous êtes le gardien de l'harmonie. Votre chemin passe par le soin des autres et la création d'un foyer sécurisant.",
        "is_master": False,
    },
    7: {
        "name_fr": "Le Chercheur", "element": "eau",
        "keywords": ["analyse", "mystère", "spiritualité", "introspection", "sagesse"],
        "description_fr": "Le 7 est le nombre de la sagesse et de la quête intérieure. Il symbolise l'analyste, le philosophe et le mystique cherchant la vérité cachée.",
        "life_path_fr": "Votre chemin est celui de la connaissance profonde. La solitude, l'étude et la spiritualité sont vos compagnons naturels.",
        "is_master": False,
    },
    8: {
        "name_fr": "Le Maître du Pouvoir", "element": "terre",
        "keywords": ["pouvoir", "matériel", "ambition", "réussite", "karma"],
        "description_fr": "Le 8 est le nombre du pouvoir et de l'abondance matérielle. Il représente le cycle karmique de la récompense du travail accompli.",
        "life_path_fr": "Vous êtes destiné(e) à une position d'influence. Le succès matériel et le leadership sont des thèmes centraux de votre vie.",
        "is_master": False,
    },
    9: {
        "name_fr": "L'Humaniste", "element": "feu",
        "keywords": ["sagesse", "compassion", "humanisme", "idéalisme", "fin de cycle"],
        "description_fr": "Le 9 est le nombre de l'achèvement et de la sagesse universelle. Il représente la compassion, l'idéalisme et la fin d'un grand cycle.",
        "life_path_fr": "Vous portez la sagesse de toutes les expériences. Votre mission est de servir l'humanité avec amour et discernement.",
        "is_master": False,
    },
    11: {
        "name_fr": "Maître Intuitif (11/2)", "element": "air",
        "keywords": ["intuition", "illumination", "inspiration", "sensibilité accrue", "messager"],
        "description_fr": "Le 11 est un Nombre Maître — l'Intuition Éclairée. Il vibre à une fréquence très haute et représente le messager spirituel, le canal entre les mondes.",
        "life_path_fr": "Votre mission est d'éveiller les consciences. Votre intuition et votre sensibilité sont des dons à cultiver, non des faiblesses.",
        "is_master": True,
    },
    22: {
        "name_fr": "Maître Bâtisseur (22/4)", "element": "terre",
        "keywords": ["vision", "réalisation", "pouvoir constructeur", "transformation", "héritage"],
        "description_fr": "Le 22 est le Nombre Maître du Grand Bâtisseur. Il combine la vision du 11 avec la capacité de manifestation concrète du 4.",
        "life_path_fr": "Vous avez la capacité de réaliser de grandes choses pour l'humanité. Votre défi est de canaliser cette énergie intense vers un but noble.",
        "is_master": True,
    },
    33: {
        "name_fr": "Maître Enseignant (33/6)", "element": "feu",
        "keywords": ["amour inconditionnel", "guérison", "enseignement", "sacrifice", "lumière"],
        "description_fr": "Le 33 est le Nombre Maître de l'Amour Universel. Il représente le maître enseignant, celui qui guérit et élève par l'amour inconditionnel.",
        "life_path_fr": "Votre vie entière est un enseignement. La compassion, la guérison et l'amour inconditionnel sont votre raison d'être.",
        "is_master": True,
    },
}


@mcp.resource("numerology://numbers/{n}")
def get_numerology_number_resource(n: str) -> str:
    """Signification numérologique d'un chiffre (1-9, 11, 22, 33).

    Args:
        n: Le chiffre numérologique (1-9 ou nombres maîtres 11, 22, 33).

    Returns:
        JSON avec le nom symbolique, les mots-clés et l'interprétation du chiffre.
    """
    try:
        num = int(n)
        if num in _NUMEROLOGY_MEANINGS:
            return json.dumps({"number": num, **_NUMEROLOGY_MEANINGS[num]}, ensure_ascii=False)
        return json.dumps({"error": f"Chiffre invalide: {n}. Valeurs acceptées: 1-9, 11, 22, 33."})
    except ValueError:
        return json.dumps({"error": f"Valeur non numérique: {n}"})


# ═════════════════════════════════════════════════════════════════════════════
# RESOURCES — Runes Data
# ═════════════════════════════════════════════════════════════════════════════

@mcp.resource("runes://futhark/{rune_id}")
def get_rune_resource(rune_id: str) -> str:
    """Données complètes d'une rune Elder Futhark (symbole, aett, significations).

    Args:
        rune_id: Identifiant de la rune en minuscules (ex: "fehu", "uruz", "thurisaz",
                 "ansuz", "raido", "kenaz", "gebo", "wunjo", "hagalaz", "nauthiz",
                 "isa", "jera", "eihwaz", "perthro", "algiz", "sowilo", "tiwaz",
                 "berkano", "ehwaz", "mannaz", "laguz", "ingwaz", "dagaz", "othala").

    Returns:
        JSON avec le symbole, l'aett, les mots-clés et les significations FR/EN.
    """
    from app.tools.voyance.runes import ELDER_FUTHARK

    key = rune_id.lower().strip()
    for rune in ELDER_FUTHARK:
        if rune.rune_id == key:
            return json.dumps({
                "rune_id": rune.rune_id,
                "symbol": rune.symbol,
                "name": rune.name,
                "name_fr": rune.name_fr,
                "aett": rune.aett,
                "domain": rune.domain,
                "keywords_upright": list(rune.keywords_upright),
                "keywords_reversed": list(rune.keywords_reversed),
                "meaning_fr": rune.meaning_fr,
                "meaning_en": rune.meaning_en,
                "reversed_meaning_fr": rune.reversed_meaning_fr,
                "reversed_meaning_en": rune.reversed_meaning_en,
            }, ensure_ascii=False)
    return json.dumps({"error": f"Rune inconnue: {rune_id}"})


# ═════════════════════════════════════════════════════════════════════════════
# RESOURCES — Oracle / Lenormand Data
# ═════════════════════════════════════════════════════════════════════════════

@mcp.resource("oracle://lenormand/{card_id}")
def get_lenormand_card_resource(card_id: str) -> str:
    """Données d'une carte du Petit Lenormand (1-36).

    Args:
        card_id: Identifiant de la carte — numéro de 1 à 36 ou identifiant textuel
                 (ex: "1", "cavalier", "trefle", "navire", "maison", "arbre").

    Returns:
        JSON avec le numéro, le nom, les mots-clés et les combinaisons notables.
    """
    from app.tools.voyance.oracle import LENORMAND_DECK

    key = card_id.lower().strip()
    # Try numeric lookup first (e.g. "1", "12")
    try:
        num = int(key)
        for card in LENORMAND_DECK:
            if card.number == num:
                return json.dumps({
                    "card_id": card.card_id,
                    "number": card.number,
                    "name_fr": card.name_fr,
                    "name_en": card.name_en,
                    "symbol": card.symbol,
                    "keywords_fr": list(card.keywords_fr),
                    "keywords_en": list(card.keywords_en),
                    "meaning_fr": card.meaning_fr,
                    "meaning_en": card.meaning_en,
                    "key_combinations": card.key_combinations,
                }, ensure_ascii=False)
    except ValueError:
        pass
    # Text lookup (by card_id e.g. "len_01", or name)
    for card in LENORMAND_DECK:
        if card.card_id == key or card.name_fr.lower() == key or card.name_en.lower() == key:
            return json.dumps({
                "card_id": card.card_id,
                "number": card.number,
                "name_fr": card.name_fr,
                "name_en": card.name_en,
                "symbol": card.symbol,
                "keywords_fr": list(card.keywords_fr),
                "keywords_en": list(card.keywords_en),
                "meaning_fr": card.meaning_fr,
                "meaning_en": card.meaning_en,
                "key_combinations": card.key_combinations,
            }, ensure_ascii=False)
    return json.dumps({"error": f"Carte Lenormand inconnue: {card_id}"})


# ═════════════════════════════════════════════════════════════════════════════
# PROMPTS — Multilingual Narrative Templates
# ═════════════════════════════════════════════════════════════════════════════


@mcp.prompt()
def natal_chart_narrative_fr(
    name: str = "",
    sun_sign: str = "",
    moon_sign: str = "",
    ascendant: str = "",
    dominant_planet: str = "",
) -> str:
    """Template narratif FR pour la lecture d'un thème natal.

    Args:
        name: Prénom du consultant (ex: "Marie").
        sun_sign: Signe solaire (ex: "Scorpion").
        moon_sign: Signe lunaire (ex: "Cancer").
        ascendant: Signe ascendant (ex: "Verseau").
        dominant_planet: Planète dominante (ex: "Pluton").

    Returns:
        Prompt narratif à injecter dans le contexte de l'agent.
    """
    name_part = f"pour {name}" if name else "pour le consultant"
    return f"""Tu réalises une lecture de thème natal {name_part}.

DONNÉES CLÉS :
- Soleil en {sun_sign or "[signe solaire]"} : identité consciente, expression de soi
- Lune en {moon_sign or "[signe lunaire]"} : vie émotionnelle, besoins profonds
- Ascendant {ascendant or "[ascendant]"} : masque social, apparence extérieure
- Planète dominante : {dominant_planet or "[planète]"}

DIRECTIVES DE NARRATION (FR) :
1. Commence par une synthèse poétique de la personnalité globale (2-3 phrases)
2. Explore la tension/harmonie entre le Soleil, la Lune et l'Ascendant
3. Identifie les 2-3 thèmes de vie majeurs révélés par les aspects dominants
4. Termine par un message d'encouragement ancré dans les forces du thème
5. Utilise un ton chaleureux, précis et bienveillant — jamais fataliste
6. Parle à la 2ème personne (vous/tu selon le contexte)
"""


@mcp.prompt()
def natal_chart_narrative_en(
    name: str = "",
    sun_sign: str = "",
    moon_sign: str = "",
    ascendant: str = "",
    dominant_planet: str = "",
) -> str:
    """Narrative template EN for natal chart reading.

    Args:
        name: Consultant's first name.
        sun_sign: Sun sign (e.g., "Scorpio").
        moon_sign: Moon sign (e.g., "Cancer").
        ascendant: Rising sign (e.g., "Aquarius").
        dominant_planet: Dominant planet (e.g., "Pluto").

    Returns:
        Narrative prompt to inject into agent context.
    """
    name_part = f"for {name}" if name else "for the consultant"
    return f"""You are performing a natal chart reading {name_part}.

KEY DATA:
- Sun in {sun_sign or "[sun sign]"}: conscious identity, self-expression
- Moon in {moon_sign or "[moon sign]"}: emotional life, deep needs
- Rising {ascendant or "[ascendant]"}: social mask, outer appearance
- Dominant planet: {dominant_planet or "[planet]"}

NARRATION DIRECTIVES (EN):
1. Open with a poetic synthesis of the overall personality (2-3 sentences)
2. Explore the tension/harmony between Sun, Moon and Rising sign
3. Identify the 2-3 major life themes revealed by dominant aspects
4. Close with an encouraging message anchored in the chart's strengths
5. Use a warm, precise, compassionate tone — never fatalistic
6. Address the consultant directly (you/your)
"""


@mcp.prompt()
def natal_chart_narrative_es(
    name: str = "",
    sun_sign: str = "",
    moon_sign: str = "",
    ascendant: str = "",
    dominant_planet: str = "",
) -> str:
    """Plantilla narrativa ES para la lectura de la carta natal.

    Args:
        name: Nombre del consultante.
        sun_sign: Signo solar (ej: "Escorpio").
        moon_sign: Signo lunar (ej: "Cáncer").
        ascendant: Signo ascendente (ej: "Acuario").
        dominant_planet: Planeta dominante (ej: "Plutón").

    Returns:
        Prompt narrativo para inyectar en el contexto del agente.
    """
    name_part = f"para {name}" if name else "para el/la consultante"
    return f"""Estás realizando una lectura de carta natal {name_part}.

DATOS CLAVE:
- Sol en {sun_sign or "[signo solar]"}: identidad consciente, expresión personal
- Luna en {moon_sign or "[signo lunar]"}: vida emocional, necesidades profundas
- Ascendente {ascendant or "[ascendente]"}: máscara social, apariencia exterior
- Planeta dominante: {dominant_planet or "[planeta]"}

DIRECTIVAS DE NARRACIÓN (ES):
1. Comienza con una síntesis poética de la personalidad global (2-3 frases)
2. Explora la tensión/armonía entre el Sol, la Luna y el Ascendente
3. Identifica los 2-3 temas de vida principales revelados por los aspectos dominantes
4. Termina con un mensaje alentador anclado en las fortalezas del tema
5. Usa un tono cálido, preciso y compasivo — nunca fatalista
6. Dirígete al consultante en segunda persona (tú/usted)
"""


@mcp.prompt()
def tarot_spread_narrative_fr(
    spread_type: str = "three_card",
    question: str = "",
    card_count: int = 3,
) -> str:
    """Template narratif FR pour la lecture d'un tirage tarot.

    Args:
        spread_type: Type de tirage (ex: "three_card", "celtic_cross").
        question: Question posée par le consultant.
        card_count: Nombre de cartes tirées.

    Returns:
        Prompt narratif à injecter dans le contexte de l'agent.
    """
    q = f'sur la question : "{question}"' if question else ""
    return f"""Tu réalises une lecture de tarot — tirage {spread_type} ({card_count} cartes) {q}.

DIRECTIVES DE NARRATION (FR) :
1. Présente chaque carte avec son nom et son orientation (droite/renversée)
2. Tisse un fil narratif entre les cartes plutôt que de les lire isolément
3. Relie les archétypes à la situation concrète du consultant
4. Pour les cartes renversées : souligne le blocage ou l'aspect intérieur, pas la malchance
5. Conclus sur le message global du tirage en une synthèse inspirante
6. Évite le jargon ésotérique obscur — reste accessible et ancré
7. Ton : mystérieux mais bienveillant, profond mais clair
"""


@mcp.prompt()
def tarot_spread_narrative_en(
    spread_type: str = "three_card",
    question: str = "",
    card_count: int = 3,
) -> str:
    """Narrative template EN for tarot spread reading.

    Args:
        spread_type: Spread type (e.g., "three_card", "celtic_cross").
        question: Question asked by the consultant.
        card_count: Number of cards drawn.

    Returns:
        Narrative prompt to inject into agent context.
    """
    q = f'on the question: "{question}"' if question else ""
    return f"""You are performing a tarot reading — {spread_type} spread ({card_count} cards) {q}.

NARRATION DIRECTIVES (EN):
1. Present each card with its name and orientation (upright/reversed)
2. Weave a narrative thread between the cards rather than reading them in isolation
3. Connect the archetypes to the consultant's concrete situation
4. For reversed cards: highlight the block or inner aspect, not bad luck
5. Conclude with the spread's overall message in an inspiring synthesis
6. Avoid obscure esoteric jargon — stay accessible and grounded
7. Tone: mysterious yet compassionate, deep yet clear
"""


@mcp.prompt()
def tarot_spread_narrative_es(
    spread_type: str = "three_card",
    question: str = "",
    card_count: int = 3,
) -> str:
    """Plantilla narrativa ES para la lectura de tirada de tarot.

    Args:
        spread_type: Tipo de tirada (ej: "three_card", "celtic_cross").
        question: Pregunta formulada por el consultante.
        card_count: Número de cartas extraídas.

    Returns:
        Prompt narrativo para inyectar en el contexto del agente.
    """
    q = f'sobre la pregunta: "{question}"' if question else ""
    return f"""Estás realizando una lectura de tarot — tirada {spread_type} ({card_count} cartas) {q}.

DIRECTIVAS DE NARRACIÓN (ES):
1. Presenta cada carta con su nombre y orientación (derecha/invertida)
2. Teje un hilo narrativo entre las cartas en lugar de leerlas por separado
3. Conecta los arquetipos con la situación concreta del consultante
4. Para cartas invertidas: resalta el bloqueo o aspecto interior, no la mala suerte
5. Concluye con el mensaje global de la tirada en una síntesis inspiradora
6. Evita el lenguaje esotérico oscuro — mantente accesible y concreto/a
7. Tono: misterioso pero compasivo, profundo pero claro
"""


@mcp.prompt()
def numerology_reading_fr(
    life_path: int = 0,
    expression: int = 0,
    name: str = "",
) -> str:
    """Template narratif FR pour la lecture numérologique.

    Args:
        life_path: Chiffre du Chemin de Vie (1-9, 11, 22, 33).
        expression: Chiffre d'Expression (1-9, 11, 22, 33).
        name: Prénom du consultant.

    Returns:
        Prompt narratif à injecter dans le contexte de l'agent.
    """
    name_part = f"de {name}" if name else "du consultant"
    master_note = " (Nombre Maître — vibration élevée)" if life_path in (11, 22, 33) else ""
    return f"""Tu réalises une lecture numérologique {name_part}.

CHIFFRES CLÉS :
- Chemin de Vie : {life_path}{master_note} — mission de vie, talent naturel
- Expression : {expression} — façon d'interagir avec le monde, dons manifestes

DIRECTIVES DE NARRATION (FR) :
1. Explique la signification profonde du Chemin de Vie comme "plan de vie"
2. Montre comment l'Expression complète ou nuance le Chemin de Vie
3. Si des dettes karmiques sont présentes, présente-les comme des défis évolutifs
4. Si c'est un Nombre Maître, souligne la responsabilité et les dons exceptionnels
5. Termine par des conseils pratiques pour activer les énergies positives
6. Ton : précis, encourageant, ancré dans le quotidien
"""


@mcp.prompt()
def numerology_reading_en(
    life_path: int = 0,
    expression: int = 0,
    name: str = "",
) -> str:
    """Narrative template EN for numerology reading.

    Args:
        life_path: Life Path number (1-9, 11, 22, 33).
        expression: Expression number (1-9, 11, 22, 33).
        name: Consultant's first name.

    Returns:
        Narrative prompt to inject into agent context.
    """
    name_part = f"for {name}" if name else "for the consultant"
    master_note = " (Master Number — elevated vibration)" if life_path in (11, 22, 33) else ""
    return f"""You are performing a numerology reading {name_part}.

KEY NUMBERS:
- Life Path: {life_path}{master_note} — life mission, natural talent
- Expression: {expression} — way of engaging with the world, manifest gifts

NARRATION DIRECTIVES (EN):
1. Explain the deep meaning of the Life Path as a "life blueprint"
2. Show how Expression complements or nuances the Life Path
3. If karmic debts are present, frame them as evolutionary challenges
4. If it's a Master Number, highlight the responsibility and exceptional gifts
5. Close with practical advice for activating positive energies
6. Tone: precise, encouraging, grounded in everyday life
"""


@mcp.prompt()
def runes_casting_narrative_fr(
    count: int = 3,
    question: str = "",
) -> str:
    """Template narratif FR pour la lecture d'un tirage de runes.

    Args:
        count: Nombre de runes tirées (1, 3 ou 5).
        question: Question ou intention du consultant.

    Returns:
        Prompt narratif à injecter dans le contexte de l'agent.
    """
    q = f'autour de : "{question}"' if question else ""
    return f"""Tu réalises une lecture de runes Elder Futhark — {count} rune(s) {q}.

DIRECTIVES DE NARRATION (FR) :
1. Présente chaque rune avec son symbole, son nom et son orientation
2. Les runes merkstave (renversées) ne sont pas négatives — elles indiquent l'énergie intérieure
3. Relie les runes entre elles pour former un message cohérent
4. Ancre les énergies runiques dans des situations concrètes de la vie du consultant
5. Utilise un langage chamanique et ancêtral, accessible mais poétique
6. Mentionne l'aett (famille) de la rune quand pertinent pour le contexte
7. Conclus avec le "conseil runique" global du tirage
"""


@mcp.prompt()
def oracle_reading_fr(
    deck_type: str = "generic",
    count: int = 3,
    question: str = "",
) -> str:
    """Template narratif FR pour la lecture d'un oracle.

    Args:
        deck_type: Type d'oracle — "generic" ou "lenormand".
        count: Nombre de cartes tirées.
        question: Question ou intention du consultant.

    Returns:
        Prompt narratif à injecter dans le contexte de l'agent.
    """
    q = f'sur : "{question}"' if question else ""
    deck_name = "Lenormand" if deck_type == "lenormand" else "Oracle"
    return f"""Tu réalises une lecture d'{deck_name} — {count} carte(s) {q}.

DIRECTIVES DE NARRATION (FR) :
1. Présente chaque carte avec son numéro, son nom et son image symbolique
2. Pour le Lenormand : les combinaisons entre cartes adjacentes sont essentielles
3. Construis une histoire fluide qui relie toutes les cartes
4. L'oracle parle en images et symboles — reste dans le registre poétique
5. Applique les messages à la situation présente du consultant
6. Évite les interprétations trop littérales ou trop abstraites
7. Ton : doux, intuitif, ancré dans l'énergie du moment
"""


@mcp.prompt()
def daily_guidance_fr(
    date: str = "",
    moon_phase: str = "",
    energy_theme: str = "",
) -> str:
    """Template narratif FR pour un guidage quotidien.

    Args:
        date: Date du jour au format DD/MM/YYYY.
        moon_phase: Phase lunaire actuelle (ex: "pleine lune", "croissant").
        energy_theme: Thème énergétique du jour (ex: "communication", "transformation").

    Returns:
        Prompt narratif pour un message quotidien inspirant.
    """
    date_part = f"pour le {date}" if date else "pour aujourd'hui"
    moon_part = f"Phase lunaire : {moon_phase}. " if moon_phase else ""
    theme_part = f"Énergie du jour : {energy_theme}." if energy_theme else ""
    return f"""Tu transmets un message de guidage quotidien {date_part}.

{moon_part}{theme_part}

DIRECTIVES (FR) :
1. Ouvre avec une observation sur l'énergie du moment (céleste ou intuitive)
2. Propose un focus pour la journée — une qualité à cultiver
3. Suggère une action concrète simple à accomplir aujourd'hui
4. Offre une affirmation positive courte et puissante
5. Ferme avec un message d'encouragement chaleureux
6. Longueur : 3-5 phrases par section — concis mais profond
"""


@mcp.prompt()
def daily_guidance_en(
    date: str = "",
    moon_phase: str = "",
    energy_theme: str = "",
) -> str:
    """Narrative template EN for daily guidance.

    Args:
        date: Today's date in DD/MM/YYYY format.
        moon_phase: Current lunar phase (e.g., "full moon", "waxing crescent").
        energy_theme: Day's energy theme (e.g., "communication", "transformation").

    Returns:
        Narrative prompt for an inspiring daily message.
    """
    date_part = f"for {date}" if date else "for today"
    moon_part = f"Lunar phase: {moon_phase}. " if moon_phase else ""
    theme_part = f"Day's energy: {energy_theme}." if energy_theme else ""
    return f"""You are channeling a daily guidance message {date_part}.

{moon_part}{theme_part}

DIRECTIVES (EN):
1. Open with an observation about the energy of the moment (celestial or intuitive)
2. Propose a focus for the day — a quality to cultivate
3. Suggest one simple concrete action to take today
4. Offer a short, powerful positive affirmation
5. Close with a warm encouraging message
6. Length: 3-5 sentences per section — concise yet deep
"""


@mcp.prompt()
def daily_guidance_es(
    date: str = "",
    moon_phase: str = "",
    energy_theme: str = "",
) -> str:
    """Plantilla narrativa ES para la guía diaria.

    Args:
        date: Fecha de hoy en formato DD/MM/YYYY.
        moon_phase: Fase lunar actual (ej: "luna llena", "cuarto creciente").
        energy_theme: Tema energético del día (ej: "comunicación", "transformación").

    Returns:
        Prompt narrativo para un mensaje diario inspirador.
    """
    date_part = f"para el {date}" if date else "para hoy"
    moon_part = f"Fase lunar: {moon_phase}. " if moon_phase else ""
    theme_part = f"Energía del día: {energy_theme}." if energy_theme else ""
    return f"""Estás canalizando un mensaje de guía diaria {date_part}.

{moon_part}{theme_part}

DIRECTIVAS (ES):
1. Abre con una observación sobre la energía del momento (celeste o intuitiva)
2. Propón un enfoque para el día — una cualidad a cultivar
3. Sugiere una acción concreta y sencilla para realizar hoy
4. Ofrece una afirmación positiva corta y poderosa
5. Cierra con un mensaje alentador y cálido
6. Extensión: 3-5 frases por sección — conciso pero profundo
"""


# ═════════════════════════════════════════════════════════════════════════════
# MCP APPS — Interactive UI Components (ui:// scheme)
# ═════════════════════════════════════════════════════════════════════════════

_NATAL_CHART_WHEEL_HTML = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Roue du Thème Natal — AstroVoice</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    background: #0a0a1a;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 100vh;
    font-family: 'Georgia', serif;
    color: #e2c97e;
  }
  h1 { font-size: 1.1rem; letter-spacing: 0.15em; margin-bottom: 1rem; opacity: 0.8; }
  .wheel-container { position: relative; width: 420px; height: 420px; }
  svg { width: 100%; height: 100%; }
  .house-arc { fill: none; stroke: #2a2a4a; stroke-width: 1; }
  .house-arc-active { fill: rgba(99,102,241,0.08); stroke: #6366f1; stroke-width: 1.5; }
  .sign-symbol { font-size: 14px; fill: #e2c97e; text-anchor: middle; dominant-baseline: middle; cursor: default; }
  .sign-symbol:hover { fill: #fff; font-size: 16px; }
  .planet-dot { fill: #a78bfa; stroke: #0a0a1a; stroke-width: 1.5; cursor: pointer; transition: r 0.2s; }
  .planet-dot:hover { r: 7; }
  .planet-label { font-size: 9px; fill: #c4b5fd; text-anchor: middle; pointer-events: none; }
  .axis-line { stroke: #4a4a7a; stroke-width: 0.5; stroke-dasharray: 3,3; }
  .center-glow { fill: radial-gradient(circle, rgba(99,102,241,0.3) 0%, transparent 70%); }
  .tooltip {
    position: absolute; background: rgba(10,10,26,0.95); border: 1px solid #6366f1;
    border-radius: 8px; padding: 8px 12px; font-size: 0.75rem; pointer-events: none;
    opacity: 0; transition: opacity 0.2s; white-space: nowrap; z-index: 10;
    color: #e2c97e; box-shadow: 0 4px 20px rgba(99,102,241,0.3);
  }
  .legend {
    display: flex; flex-wrap: wrap; gap: 8px; margin-top: 1rem;
    justify-content: center; max-width: 420px;
  }
  .legend-item { font-size: 0.7rem; color: #9ca3af; display: flex; align-items: center; gap: 4px; }
  .legend-dot { width: 8px; height: 8px; border-radius: 50%; background: #a78bfa; }
  .info-panel {
    margin-top: 1rem; padding: 12px 20px; background: rgba(99,102,241,0.1);
    border: 1px solid rgba(99,102,241,0.3); border-radius: 10px;
    font-size: 0.75rem; color: #c4b5fd; text-align: center; min-width: 300px;
  }
</style>
</head>
<body>
<h1>✨ ROUE DU THÈME NATAL</h1>
<div class="wheel-container">
  <div class="tooltip" id="tooltip"></div>
  <svg viewBox="0 0 400 400" id="wheel">
    <defs>
      <radialGradient id="bgGrad" cx="50%" cy="50%" r="50%">
        <stop offset="0%" style="stop-color:#1a1a3a;stop-opacity:1"/>
        <stop offset="100%" style="stop-color:#0a0a1a;stop-opacity:1"/>
      </radialGradient>
    </defs>
    <circle cx="200" cy="200" r="195" fill="url(#bgGrad)" stroke="#2a2a4a" stroke-width="1"/>
    <!-- Houses will be drawn by JS -->
    <g id="houses"></g>
    <!-- Sign symbols ring -->
    <g id="signs"></g>
    <!-- Aspect lines -->
    <g id="aspects"></g>
    <!-- Planets -->
    <g id="planets"></g>
    <!-- Center -->
    <circle cx="200" cy="200" r="35" fill="#0a0a1a" stroke="#3a3a6a" stroke-width="1"/>
    <text x="200" y="196" text-anchor="middle" font-size="16" fill="#e2c97e">⊕</text>
    <text x="200" y="212" text-anchor="middle" font-size="8" fill="#9ca3af" letter-spacing="1">NATAL</text>
  </svg>
</div>
<div class="info-panel" id="info-panel">
  Cliquez sur une planète pour voir ses détails
</div>
<div class="legend">
  <div class="legend-item"><div class="legend-dot" style="background:#fbbf24"></div>Soleil ☉</div>
  <div class="legend-item"><div class="legend-dot" style="background:#e2e8f0"></div>Lune ☽</div>
  <div class="legend-item"><div class="legend-dot" style="background:#f97316"></div>Mars ♂</div>
  <div class="legend-item"><div class="legend-dot" style="background:#06b6d4"></div>Vénus ♀</div>
  <div class="legend-item"><div class="legend-dot" style="background:#84cc16"></div>Mercure ☿</div>
  <div class="legend-item"><div class="legend-dot" style="background:#f59e0b"></div>Jupiter ♃</div>
  <div class="legend-item"><div class="legend-dot" style="background:#6366f1"></div>Saturne ♄</div>
</div>
<script>
const SIGNS = ['♈','♉','♊','♋','♌','♍','♎','♏','♐','♑','♒','♓'];
const SIGN_NAMES = ['Bélier','Taureau','Gémeaux','Cancer','Lion','Vierge','Balance','Scorpion','Sagittaire','Capricorne','Verseau','Poissons'];
const SIGN_COLORS = ['#ef4444','#84cc16','#f59e0b','#06b6d4','#fbbf24','#84cc16','#06b6d4','#8b5cf6','#f97316','#6b7280','#3b82f6','#8b5cf6'];

const cx = 200, cy = 200;
const R_OUTER = 190, R_SIGNS = 165, R_SIGN_TEXT = 178, R_HOUSES = 140, R_PLANET = 110;

function polarToCart(angle, r) {
  const rad = (angle - 90) * Math.PI / 180;
  return { x: cx + r * Math.cos(rad), y: cy + r * Math.sin(rad) };
}

function drawHouses() {
  const g = document.getElementById('houses');
  for (let i = 0; i < 12; i++) {
    const a1 = i * 30, a2 = (i + 1) * 30;
    const p1 = polarToCart(a1, R_HOUSES), p2 = polarToCart(a2, R_HOUSES);
    const p3 = polarToCart(a2, 35), p4 = polarToCart(a1, 35);
    const path = `M ${p1.x} ${p1.y} A ${R_HOUSES} ${R_HOUSES} 0 0 1 ${p2.x} ${p2.y} L ${p3.x} ${p3.y} A 35 35 0 0 0 ${p4.x} ${p4.y} Z`;
    const el = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    el.setAttribute('d', path);
    el.setAttribute('class', 'house-arc');
    el.setAttribute('data-house', i + 1);
    g.appendChild(el);
    // House number
    const mid = polarToCart(a1 + 15, 90);
    const txt = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    txt.setAttribute('x', mid.x); txt.setAttribute('y', mid.y);
    txt.setAttribute('text-anchor', 'middle'); txt.setAttribute('dominant-baseline', 'middle');
    txt.setAttribute('font-size', '9'); txt.setAttribute('fill', '#4a4a7a');
    txt.textContent = i + 1;
    g.appendChild(txt);
    // Dividing line
    const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
    const lp = polarToCart(a1, R_HOUSES), lc = polarToCart(a1, 35);
    line.setAttribute('x1', lp.x); line.setAttribute('y1', lp.y);
    line.setAttribute('x2', lc.x); line.setAttribute('y2', lc.y);
    line.setAttribute('class', 'axis-line');
    g.appendChild(line);
  }
}

function drawSigns() {
  const g = document.getElementById('signs');
  for (let i = 0; i < 12; i++) {
    const angle = i * 30 + 15;
    const p = polarToCart(angle, R_SIGN_TEXT);
    const arc1 = polarToCart(i * 30, R_SIGNS), arc2 = polarToCart((i+1)*30, R_SIGNS);
    const arcOuter1 = polarToCart(i*30, R_OUTER), arcOuter2 = polarToCart((i+1)*30, R_OUTER);
    // Sign sector
    const path = `M ${arc1.x} ${arc1.y} A ${R_SIGNS} ${R_SIGNS} 0 0 1 ${arc2.x} ${arc2.y} L ${arcOuter2.x} ${arcOuter2.y} A ${R_OUTER} ${R_OUTER} 0 0 0 ${arcOuter1.x} ${arcOuter1.y} Z`;
    const sector = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    sector.setAttribute('d', path);
    sector.setAttribute('fill', SIGN_COLORS[i] + '20');
    sector.setAttribute('stroke', SIGN_COLORS[i] + '40');
    sector.setAttribute('stroke-width', '0.5');
    g.appendChild(sector);
    // Symbol
    const txt = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    txt.setAttribute('x', p.x); txt.setAttribute('y', p.y);
    txt.setAttribute('class', 'sign-symbol');
    txt.setAttribute('fill', SIGN_COLORS[i]);
    txt.setAttribute('font-size', '13');
    txt.textContent = SIGNS[i];
    const title = document.createElementNS('http://www.w3.org/2000/svg', 'title');
    title.textContent = SIGN_NAMES[i];
    txt.appendChild(title);
    g.appendChild(txt);
  }
}

// Sample planet positions (degrees 0-360)
const PLANETS = [
  { name: 'Soleil', symbol: '☉', color: '#fbbf24', degree: 45, meaning: 'Identité · Vitalité · Expression' },
  { name: 'Lune', symbol: '☽', color: '#e2e8f0', degree: 120, meaning: 'Émotions · Instinct · Mémoire' },
  { name: 'Mercure', symbol: '☿', color: '#84cc16', degree: 60, meaning: 'Communication · Intellect · Pensée' },
  { name: 'Vénus', symbol: '♀', color: '#06b6d4', degree: 210, meaning: 'Amour · Beauté · Harmonie' },
  { name: 'Mars', symbol: '♂', color: '#f97316', degree: 290, meaning: 'Action · Désir · Courage' },
  { name: 'Jupiter', symbol: '♃', color: '#f59e0b', degree: 175, meaning: 'Expansion · Chance · Sagesse' },
  { name: 'Saturne', symbol: '♄', color: '#6366f1', degree: 330, meaning: 'Structure · Discipline · Karma' },
];

function drawAspects() {
  const g = document.getElementById('aspects');
  const aspectAngles = [0, 60, 90, 120, 180];
  const aspectColors = {'0': '#a78bfa40', '60': '#22c55e40', '90': '#ef444440', '120': '#3b82f640', '180': '#f97316'};
  for (let i = 0; i < PLANETS.length; i++) {
    for (let j = i + 1; j < PLANETS.length; j++) {
      const diff = Math.abs(PLANETS[i].degree - PLANETS[j].degree);
      const normalDiff = diff > 180 ? 360 - diff : diff;
      for (const a of aspectAngles) {
        if (Math.abs(normalDiff - a) < 8) {
          const p1 = polarToCart(PLANETS[i].degree, R_PLANET - 10);
          const p2 = polarToCart(PLANETS[j].degree, R_PLANET - 10);
          const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
          line.setAttribute('x1', p1.x); line.setAttribute('y1', p1.y);
          line.setAttribute('x2', p2.x); line.setAttribute('y2', p2.y);
          line.setAttribute('stroke', aspectColors[String(a)] || '#ffffff20');
          line.setAttribute('stroke-width', '0.8');
          line.setAttribute('stroke-dasharray', a === 90 ? '3,2' : '');
          g.appendChild(line);
        }
      }
    }
  }
}

function drawPlanets() {
  const g = document.getElementById('planets');
  const tooltip = document.getElementById('tooltip');
  const infoPanel = document.getElementById('info-panel');

  PLANETS.forEach(p => {
    const pos = polarToCart(p.degree, R_PLANET);
    const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    circle.setAttribute('cx', pos.x); circle.setAttribute('cy', pos.y);
    circle.setAttribute('r', '5');
    circle.setAttribute('fill', p.color);
    circle.setAttribute('stroke', '#0a0a1a'); circle.setAttribute('stroke-width', '1.5');
    circle.setAttribute('class', 'planet-dot');
    circle.style.cursor = 'pointer';
    circle.addEventListener('mouseenter', (e) => {
      const sign = SIGN_NAMES[Math.floor(p.degree / 30)];
      tooltip.style.opacity = '1';
      tooltip.style.left = (e.clientX + 12) + 'px';
      tooltip.style.top = (e.clientY - 8) + 'px';
      tooltip.textContent = `${p.symbol} ${p.name} · ${sign}`;
    });
    circle.addEventListener('mouseleave', () => { tooltip.style.opacity = '0'; });
    circle.addEventListener('click', () => {
      const sign = SIGN_NAMES[Math.floor(p.degree / 30)];
      infoPanel.innerHTML = `<strong style="color:${p.color}">${p.symbol} ${p.name}</strong> en <strong>${sign}</strong> (${p.degree}°)<br/><span style="color:#9ca3af">${p.meaning}</span>`;
    });
    g.appendChild(circle);
    const label = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    const lpos = polarToCart(p.degree, R_PLANET + 16);
    label.setAttribute('x', lpos.x); label.setAttribute('y', lpos.y);
    label.setAttribute('class', 'planet-label');
    label.setAttribute('fill', p.color);
    label.textContent = p.symbol;
    g.appendChild(label);
  });
}

drawHouses();
drawSigns();
drawAspects();
drawPlanets();

// Listen for data from parent
window.addEventListener('message', (e) => {
  if (e.data && e.data.type === 'natal_chart_data') {
    // Future: update wheel with real data from agent
    document.getElementById('info-panel').innerHTML =
      '<strong>Thème natal chargé</strong> · ' + (e.data.name || 'Consultant');
  }
});
</script>
</body>
</html>"""


_TAROT_CARD_REVEAL_HTML = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Révélation des Cartes — AstroVoice</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    background: linear-gradient(135deg, #0a0a1a 0%, #1a0a2e 100%);
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    font-family: 'Georgia', serif;
    color: #e2c97e;
    overflow-x: hidden;
  }
  h1 { font-size: 1rem; letter-spacing: 0.2em; margin-bottom: 2rem; opacity: 0.7; }
  .spread-container {
    display: flex;
    gap: 20px;
    flex-wrap: wrap;
    justify-content: center;
    padding: 20px;
  }
  .card-slot {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
  }
  .card-position-label {
    font-size: 0.65rem;
    color: #9ca3af;
    letter-spacing: 0.1em;
    text-align: center;
    max-width: 100px;
  }
  .card-scene {
    width: 90px;
    height: 150px;
    perspective: 800px;
    cursor: pointer;
  }
  .card-inner {
    width: 100%;
    height: 100%;
    transform-style: preserve-3d;
    transition: transform 0.7s cubic-bezier(0.4, 0, 0.2, 1);
    border-radius: 8px;
    position: relative;
  }
  .card-inner.flipped { transform: rotateY(180deg); }
  .card-inner.reversed-orientation { transform: rotateY(180deg) rotateZ(180deg); }
  .card-face {
    position: absolute;
    width: 100%;
    height: 100%;
    backface-visibility: hidden;
    border-radius: 8px;
    overflow: hidden;
    border: 1px solid rgba(99,102,241,0.4);
    box-shadow: 0 4px 20px rgba(0,0,0,0.5), 0 0 15px rgba(99,102,241,0.2);
  }
  .card-back {
    background: linear-gradient(135deg, #1a1a3a, #2d1b69);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 2rem;
  }
  .card-back::after {
    content: '';
    position: absolute;
    inset: 6px;
    border: 1px solid rgba(99,102,241,0.5);
    border-radius: 4px;
  }
  .card-front {
    transform: rotateY(180deg);
    background: #0a0a1a;
  }
  .card-front img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
  .card-front .card-name {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    background: linear-gradient(transparent, rgba(0,0,0,0.9));
    padding: 6px 4px 4px;
    font-size: 0.55rem;
    text-align: center;
    color: #e2c97e;
    letter-spacing: 0.05em;
  }
  .card-scene:hover .card-face { box-shadow: 0 8px 30px rgba(99,102,241,0.4); }
  .card-info {
    font-size: 0.6rem;
    color: #6366f1;
    text-align: center;
    max-width: 90px;
    min-height: 20px;
  }
  .reveal-all-btn {
    margin-top: 2rem;
    padding: 10px 28px;
    background: linear-gradient(135deg, #4f46e5, #7c3aed);
    border: none;
    border-radius: 30px;
    color: #fff;
    font-family: 'Georgia', serif;
    font-size: 0.85rem;
    letter-spacing: 0.1em;
    cursor: pointer;
    transition: all 0.3s;
    box-shadow: 0 4px 15px rgba(99,102,241,0.4);
  }
  .reveal-all-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(99,102,241,0.6);
  }
  .stars {
    position: fixed;
    top: 0; left: 0;
    width: 100%; height: 100%;
    pointer-events: none;
    z-index: 0;
  }
  .stars::before, .stars::after {
    content: '';
    position: absolute;
    width: 2px; height: 2px;
    background: white;
    border-radius: 50%;
    box-shadow:
      100px 200px white, 250px 80px white, 400px 300px white,
      50px 450px white, 350px 150px white, 500px 250px white,
      150px 350px white, 450px 50px white, 300px 400px white,
      200px 150px white, 80px 300px white, 480px 380px white;
    opacity: 0.4;
  }
  .spread-container, h1, .reveal-all-btn { position: relative; z-index: 1; }
  .interpretation {
    position: relative; z-index: 1;
    max-width: 500px;
    margin-top: 1.5rem;
    padding: 12px 20px;
    background: rgba(99,102,241,0.08);
    border: 1px solid rgba(99,102,241,0.25);
    border-radius: 12px;
    font-size: 0.75rem;
    color: #c4b5fd;
    text-align: center;
    line-height: 1.6;
    min-height: 50px;
  }
</style>
</head>
<body>
<div class="stars"></div>
<h1>✦ TIRAGE DE TAROT ✦</h1>
<div class="spread-container" id="spread-container"></div>
<div class="interpretation" id="interpretation">
  Cliquez sur chaque carte pour la révéler
</div>
<button class="reveal-all-btn" onclick="revealAll()">Révéler toutes les cartes</button>
<script>
// Default sample spread — can be overridden via postMessage
let SPREAD_DATA = {
  spread_type: "three_card",
  positions: ["Passé", "Présent", "Futur"],
  cards: [
    { card_id: "major_00", name_fr: "Le Mat", orientation: "upright", keywords: "liberté · aventure" },
    { card_id: "major_01", name_fr: "Le Bateleur", orientation: "upright", keywords: "volonté · création" },
    { card_id: "major_17", name_fr: "L'Étoile", orientation: "reversed", keywords: "espoir · renouveau" },
  ]
};

let revealedCount = 0;

function buildSpread(data) {
  const container = document.getElementById('spread-container');
  container.innerHTML = '';
  revealedCount = 0;
  data.cards.forEach((card, i) => {
    const position = (data.positions && data.positions[i]) || `Carte ${i+1}`;
    const slot = document.createElement('div');
    slot.className = 'card-slot';
    slot.innerHTML = `
      <div class="card-position-label">${position}</div>
      <div class="card-scene" onclick="revealCard(${i})">
        <div class="card-inner" id="card-${i}">
          <div class="card-face card-back">🌟</div>
          <div class="card-face card-front">
            <img src="/tarot/${card.card_id}.jpg" alt="${card.name_fr}"
                 onerror="this.style.display='none';this.parentNode.style.background='linear-gradient(135deg,#1a0a2e,#2d1b69)'"
                 loading="lazy"/>
            <div class="card-name">${card.name_fr}${card.orientation === 'reversed' ? ' ↑' : ''}</div>
          </div>
        </div>
      </div>
      <div class="card-info" id="info-${i}"></div>
    `;
    container.appendChild(slot);
  });
}

function revealCard(idx) {
  const cardInner = document.getElementById(`card-${idx}`);
  const info = document.getElementById(`info-${idx}`);
  const card = SPREAD_DATA.cards[idx];
  if (!cardInner.classList.contains('flipped') && !cardInner.classList.contains('reversed-orientation')) {
    revealedCount++;
    if (card.orientation === 'reversed') {
      cardInner.classList.add('reversed-orientation');
    } else {
      cardInner.classList.add('flipped');
    }
    info.textContent = card.keywords || '';
    if (revealedCount === SPREAD_DATA.cards.length) {
      setTimeout(() => {
        document.getElementById('interpretation').textContent =
          'Toutes les cartes sont révélées. Consultez votre lecture complète.';
      }, 800);
    }
  }
}

function revealAll() {
  SPREAD_DATA.cards.forEach((_, i) => revealCard(i));
}

// Initial render
buildSpread(SPREAD_DATA);

// Listen for real spread data from parent window/agent
window.addEventListener('message', (e) => {
  if (e.data && e.data.type === 'tarot_spread') {
    SPREAD_DATA = e.data;
    buildSpread(e.data);
    if (e.data.interpretation) {
      document.getElementById('interpretation').textContent = e.data.interpretation;
    }
  }
});
</script>
</body>
</html>"""


@mcp.resource("ui://astro/natal_chart_wheel")
def get_natal_chart_wheel_app() -> str:
    """Application interactive — Roue du thème natal en SVG/HTML.

    Retourne une page HTML autonome avec :
    - Roue zodiacale SVG avec les 12 maisons et les 12 signes
    - Points planétaires interactifs avec tooltips
    - Lignes d'aspects colorées (trigone, carré, sextile, opposition)
    - Récepteur postMessage pour recevoir les données réelles du thème natal

    Returns:
        HTML complet de la roue du thème natal (MCP App).
    """
    return _NATAL_CHART_WHEEL_HTML


@mcp.resource("ui://tarot/card_reveal")
def get_tarot_card_reveal_app() -> str:
    """Application interactive — Animation de révélation des cartes de tarot.

    Retourne une page HTML autonome avec :
    - Animation flip 3D pour chaque carte (verso → recto)
    - Support des cartes renversées (rotation 180°)
    - Affichage de l'image de la carte depuis /public/tarot/
    - Récepteur postMessage pour recevoir les données du tirage réel

    Returns:
        HTML complet de l'animation de révélation tarot (MCP App).
    """
    return _TAROT_CARD_REVEAL_HTML


# ── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    transport = "sse" if "--transport" in sys.argv and "sse" in sys.argv else "stdio"
    mcp.run(transport=transport)