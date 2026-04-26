"""Strands tool: draw_runes — Elder Futhark rune drawing with CSPRNG.

Draws 1, 3, or 5 runes from the Elder Futhark alphabet using a
cryptographically secure random number generator (secrets.SystemRandom).
Each rune can be upright or reversed (merkstave) — 50/50.
"""

from __future__ import annotations

import json
import logging
import secrets
from dataclasses import dataclass

from strands import tool

logger = logging.getLogger(__name__)

_csprng = secrets.SystemRandom()


# ─── Elder Futhark data ───────────────────────────────────────────────────────

@dataclass(frozen=True)
class Rune:
    rune_id: str            # e.g. "fehu"
    symbol: str             # Unicode rune character e.g. "ᚠ"
    name: str               # English name e.g. "Fehu"
    name_fr: str            # French name
    aett: str               # "freyr", "heimdall", or "tyr"
    keywords_upright: tuple[str, ...]
    keywords_reversed: tuple[str, ...]
    meaning_fr: str
    meaning_en: str
    reversed_meaning_fr: str
    reversed_meaning_en: str
    domain: str             # primary domain: "prosperity", "protection", etc.


ELDER_FUTHARK: list[Rune] = [
    # ── Freyr's Aett ──
    Rune("fehu", "ᚠ", "Fehu", "Féhu",
         "freyr",
         ("prosperity", "abundance", "wealth", "success", "new beginnings"),
         ("loss", "greed", "stagnation", "blocked energy"),
         "Prospérité, abondance matérielle et spirituelle, succès dans les entreprises.",
         "Prosperity, abundance (material and spiritual), success in endeavors.",
         "Perte, avarice, énergie bloquée — attention à la gestion des ressources.",
         "Loss, greed, blocked energy — pay attention to resource management.",
         "prosperity"),
    Rune("uruz", "ᚢ", "Uruz", "Uruz",
         "freyr",
         ("strength", "vitality", "raw power", "health", "courage"),
         ("weakness", "missed opportunity", "lack of will"),
         "Force vitale, santé, courage brut — énergie primordiale de transformation.",
         "Vital force, health, raw courage — primal energy of transformation.",
         "Faiblesse, occasion manquée, manque de volonté — récupération nécessaire.",
         "Weakness, missed opportunity, lack of will — recovery needed.",
         "health"),
    Rune("thurisaz", "ᚦ", "Thurisaz", "Thurisaz",
         "freyr",
         ("protection", "gateway", "catalyst", "challenge", "defense"),
         ("danger", "weakness", "hasty action", "vulnerability"),
         "Protection, portail vers l'inconnu, force défensive et catalyseur de changement.",
         "Protection, gateway to the unknown, defensive force and catalyst for change.",
         "Danger, action précipitée, vulnérabilité — prendre le temps de réfléchir.",
         "Danger, hasty action, vulnerability — take time to reflect.",
         "protection"),
    Rune("ansuz", "ᚨ", "Ansuz", "Ansuz",
         "freyr",
         ("communication", "wisdom", "divine message", "inspiration", "revelation"),
         ("blocked communication", "deceit", "confusion", "manipulation"),
         "Communication divine, sagesse, inspiration — messages importants à recevoir.",
         "Divine communication, wisdom, inspiration — important messages to receive.",
         "Communication bloquée, tromperie, confusion — méfiance envers les informations.",
         "Blocked communication, deceit, confusion — beware of information.",
         "communication"),
    Rune("raido", "ᚱ", "Raido", "Raido",
         "freyr",
         ("journey", "movement", "progress", "direction", "rhythm"),
         ("stagnation", "crisis", "wrong direction", "delays"),
         "Voyage, mouvement, progression — être sur le bon chemin dans sa vie.",
         "Journey, movement, progress — being on the right path in life.",
         "Stagnation, crise, mauvaise direction — reconsidérer la voie empruntée.",
         "Stagnation, crisis, wrong direction — reconsider the path taken.",
         "journey"),
    Rune("kenaz", "ᚲ", "Kenaz", "Kenaz",
         "freyr",
         ("creativity", "light", "knowledge", "transformation", "passion"),
         ("darkness", "blocked creativity", "disease", "endings"),
         "Créativité, lumière intérieure, connaissance et transformation par l'art.",
         "Creativity, inner light, knowledge and transformation through art.",
         "Obscurité, créativité bloquée, fin d'une phase — accepter la transformation.",
         "Darkness, blocked creativity, endings — accept transformation.",
         "creativity"),
    Rune("gebo", "ᚷ", "Gebo", "Gebo",
         "freyr",
         ("gift", "partnership", "generosity", "balance", "exchange"),
         (),  # Gebo has no reversed meaning
         "Don, partenariat équilibré, générosité mutuelle et échange harmonieux.",
         "Gift, balanced partnership, mutual generosity and harmonious exchange.",
         "Gebo n'a pas de position renversée — la rune est toujours bénéfique.",
         "Gebo has no reversed meaning — the rune is always beneficial.",
         "love"),
    Rune("wunjo", "ᚹ", "Wunjo", "Wunjo",
         "freyr",
         ("joy", "happiness", "harmony", "success", "well-being"),
         ("sorrow", "strife", "alienation", "unhappiness"),
         "Joie, bonheur, harmonie dans les relations — période de bien-être et de succès.",
         "Joy, happiness, harmony in relationships — period of well-being and success.",
         "Chagrin, discorde, aliénation — traverser une période difficile mais temporaire.",
         "Sorrow, strife, alienation — going through a difficult but temporary period.",
         "happiness"),
    # ── Heimdall's Aett ──
    Rune("hagalaz", "ᚺ", "Hagalaz", "Hagalaz",
         "heimdall",
         ("disruption", "transformation", "elemental forces", "challenge"),
         (),  # No reversed
         "Disruption transformatrice, forces élémentaires, chaos précurseur de renouveau.",
         "Transformative disruption, elemental forces, chaos that precedes renewal.",
         "Hagalaz n'a pas de position renversée — la disruption est inévitable.",
         "Hagalaz has no reversed meaning — disruption is inevitable.",
         "transformation"),
    Rune("nauthiz", "ᚾ", "Nauthiz", "Nauthiz",
         "heimdall",
         ("need", "constraint", "patience", "necessity", "endurance"),
         ("impatience", "wrong path", "compulsion", "weakness"),
         "Nécessité, contrainte et patience — apprendre de la résistance pour grandir.",
         "Need, constraint and patience — learning from resistance to grow.",
         "Impatience, mauvais chemin, compulsion — remettre en question ses actions.",
         "Impatience, wrong path, compulsion — question your actions.",
         "endurance"),
    Rune("isa", "ᛁ", "Isa", "Isa",
         "heimdall",
         ("stillness", "stasis", "clarity", "pause", "concentration"),
         (),  # No reversed
         "Immobilité, pause nécessaire, clarté intérieure — temps de contemplation.",
         "Stillness, necessary pause, inner clarity — time for contemplation.",
         "Isa n'a pas de position renversée — la pause est toujours nécessaire.",
         "Isa has no reversed meaning — the pause is always needed.",
         "meditation"),
    Rune("jera", "ᛃ", "Jera", "Jera",
         "heimdall",
         ("harvest", "cycle", "rewards", "patience", "right timing"),
         (),  # No reversed
         "Récolte, cycle naturel, récompenses du travail accompli — la patience est récompensée.",
         "Harvest, natural cycle, rewards for work done — patience is rewarded.",
         "Jera n'a pas de position renversée — les cycles sont immuables.",
         "Jera has no reversed meaning — cycles are immutable.",
         "prosperity"),
    Rune("eihwaz", "ᛇ", "Eihwaz", "Eihwaz",
         "heimdall",
         ("endurance", "defense", "transformation", "axis", "stability"),
         ("weakness", "blocked", "confusion"),
         "Endurance, axe du monde, transformation profonde et connection entre les mondes.",
         "Endurance, world axis, deep transformation and connection between worlds.",
         "Faiblesse, blocage, confusion — retrouver son centre et sa stabilité.",
         "Weakness, blockage, confusion — find your center and stability.",
         "protection"),
    Rune("perthro", "ᛈ", "Perthro", "Pertho",
         "heimdall",
         ("mystery", "fate", "chance", "hidden knowledge", "initiation"),
         ("stagnation", "hidden things coming to light", "addiction"),
         "Mystère, destin, chance et connaissances cachées — les secrets du wyrd.",
         "Mystery, fate, chance and hidden knowledge — the secrets of wyrd.",
         "Stagnation, choses cachées révélées, addictions — faire face à ses ombres.",
         "Stagnation, hidden things revealed, addictions — face your shadows.",
         "mystery"),
    Rune("algiz", "ᛉ", "Algiz", "Algiz",
         "heimdall",
         ("protection", "guardian", "awakening", "divine connection", "higher self"),
         ("vulnerability", "danger", "hidden warning", "sacrifice"),
         "Protection divine, connexion au Soi supérieur, éveil spirituel et guidance.",
         "Divine protection, connection to the Higher Self, spiritual awakening and guidance.",
         "Vulnérabilité, danger, avertissement caché — être plus vigilant.",
         "Vulnerability, danger, hidden warning — be more vigilant.",
         "protection"),
    Rune("sowilo", "ᛊ", "Sowilo", "Sowilo",
         "heimdall",
         ("success", "sun energy", "vitality", "victory", "clarity"),
         (),  # No reversed
         "Énergie solaire, succès, victoire et clarté — lumière qui dissipe toute obscurité.",
         "Solar energy, success, victory and clarity — light that dispels all darkness.",
         "Sowilo n'a pas de position renversée — le soleil brille toujours.",
         "Sowilo has no reversed meaning — the sun always shines.",
         "success"),
    # ── Tyr's Aett ──
    Rune("tiwaz", "ᛏ", "Tiwaz", "Tiwaz",
         "tyr",
         ("justice", "sacrifice", "honor", "victory", "law"),
         ("injustice", "imbalance", "lack of courage", "defeat"),
         "Justice, honneur, sacrifice consenti pour la victoire — courage et intégrité.",
         "Justice, honor, sacrifice for victory — courage and integrity.",
         "Injustice, déséquilibre, manque de courage — reconsidérer ses priorités.",
         "Injustice, imbalance, lack of courage — reconsider your priorities.",
         "justice"),
    Rune("berkano", "ᛒ", "Berkano", "Berkano",
         "tyr",
         ("growth", "fertility", "new beginnings", "renewal", "nurturing"),
         ("stagnation", "blocked growth", "anxiety", "hidden problems"),
         "Croissance, fertilité, nouveaux commencements — renouveau et soin maternel.",
         "Growth, fertility, new beginnings — renewal and maternal care.",
         "Stagnation, croissance bloquée, anxiété — identifier ce qui freine.",
         "Stagnation, blocked growth, anxiety — identify what is holding back.",
         "fertility"),
    Rune("ehwaz", "ᛖ", "Ehwaz", "Ehwaz",
         "tyr",
         ("partnership", "movement", "trust", "progress", "teamwork"),
         ("betrayal", "mistrust", "blocked movement", "recklessness"),
         "Partenariat, confiance mutuelle, mouvement et progrès — alliance harmonieuse.",
         "Partnership, mutual trust, movement and progress — harmonious alliance.",
         "Trahison, méfiance, mouvement bloqué — reconsidérer les associations.",
         "Betrayal, mistrust, blocked movement — reconsider associations.",
         "partnership"),
    Rune("mannaz", "ᛗ", "Mannaz", "Mannaz",
         "tyr",
         ("humanity", "self", "community", "intelligence", "cooperation"),
         ("isolation", "self-deception", "enemy", "blocked potential"),
         "Humanité, Soi, communauté et intelligence — miroir de notre nature profonde.",
         "Humanity, Self, community and intelligence — mirror of our deep nature.",
         "Isolement, tromperie de soi, ennemi — regarder en face ses propres illusions.",
         "Isolation, self-deception, enemy — face your own illusions.",
         "community"),
    Rune("laguz", "ᛚ", "Laguz", "Laguz",
         "tyr",
         ("water", "intuition", "flow", "unconscious", "psychic ability"),
         ("fear", "blocked emotions", "confusion", "out of depth"),
         "Eau, intuition, flux des émotions — suivre le courant et faire confiance à l'instinct.",
         "Water, intuition, flow of emotions — follow the current and trust instinct.",
         "Peur, émotions bloquées, confusion — apprendre à laisser aller.",
         "Fear, blocked emotions, confusion — learn to let go.",
         "intuition"),
    Rune("ingwaz", "ᛜ", "Ingwaz", "Ingwaz",
         "tyr",
         ("fertility", "home", "love", "gestation", "completion"),
         (),  # No reversed
         "Fertilité, foyer, amour — gestation d'un projet et accomplissement intérieur.",
         "Fertility, home, love — gestation of a project and inner completion.",
         "Ingwaz n'a pas de position renversée — la gestation suit son cours.",
         "Ingwaz has no reversed meaning — gestation follows its course.",
         "love"),
    Rune("dagaz", "ᛞ", "Dagaz", "Dagaz",
         "tyr",
         ("breakthrough", "transformation", "clarity", "dawn", "awakening"),
         (),  # No reversed
         "Percée, transformation majeure, clarté soudaine — l'aube d'une nouvelle ère.",
         "Breakthrough, major transformation, sudden clarity — the dawn of a new era.",
         "Dagaz n'a pas de position renversée — l'aube arrive toujours.",
         "Dagaz has no reversed meaning — dawn always comes.",
         "transformation"),
    Rune("othala", "ᛟ", "Othala", "Othala",
         "tyr",
         ("ancestry", "heritage", "home", "prosperity", "legacy"),
         ("rootlessness", "clinging to the past", "loss of home", "blocked inheritance"),
         "Héritage ancestral, foyer, prospérité — l'importance des racines et de la famille.",
         "Ancestral heritage, home, prosperity — the importance of roots and family.",
         "Sans-racines, attachement au passé, perte — renouveler son lien aux origines.",
         "Rootlessness, clinging to the past, loss — renew your connection to origins.",
         "ancestry"),
]

# Index for quick lookup
RUNE_BY_ID: dict[str, Rune] = {r.rune_id: r for r in ELDER_FUTHARK}

# Valid draw counts
VALID_COUNTS = {1, 3, 5}

# Spread position names per count
SPREAD_POSITIONS: dict[int, list[dict]] = {
    1: [
        {"fr": "Message du moment", "en": "Present message", "es": "Mensaje del momento"},
    ],
    3: [
        {"fr": "Passé", "en": "Past", "es": "Pasado"},
        {"fr": "Présent", "en": "Present", "es": "Presente"},
        {"fr": "Futur", "en": "Future", "es": "Futuro"},
    ],
    5: [
        {"fr": "La situation", "en": "The situation", "es": "La situación"},
        {"fr": "Le défi", "en": "The challenge", "es": "El desafío"},
        {"fr": "Le passé", "en": "The past", "es": "El pasado"},
        {"fr": "L'aide extérieure", "en": "External help", "es": "Ayuda externa"},
        {"fr": "Le résultat potentiel", "en": "Potential outcome", "es": "Resultado potencial"},
    ],
}


@tool
def draw_runes(
    count: int = 3,
    question: str = "",
    language: str = "fr",
) -> str:
    """Effectue un tirage de runes Elder Futhark avec un générateur sécurisé (CSPRNG).

    Tire 1, 3 ou 5 runes de l'alphabet Futhark Elder.
    Utilise un générateur aléatoire cryptographiquement sécurisé (secrets.SystemRandom).
    Chaque rune peut être droite ou en merkstave/renversée (50/50), sauf les runes sans position inversée.

    Args:
        count: Nombre de runes à tirer — 1 (conseil), 3 (passé/présent/futur) ou 5 (tirage complet).
               Défaut: 3.
        question: Question ou intention optionnelle pour contextualiser le tirage.
        language: Langue des interprétations — "fr", "en" ou "es". Défaut: "fr".

    Returns:
        JSON string avec les runes tirées et leurs interprétations.
    """
    try:
        lang = language.lower()[:2]
        if lang not in ("fr", "en", "es"):
            lang = "fr"

        if count not in VALID_COUNTS:
            return json.dumps({
                "error": f"Nombre de runes invalide: {count}. Valeurs valides: 1, 3, 5",
            }, ensure_ascii=False)

        # CSPRNG draw without replacement
        drawn: list[Rune] = _csprng.sample(ELDER_FUTHARK, k=count)

        positions = SPREAD_POSITIONS[count]

        runes_result = []
        for i, rune in enumerate(drawn):
            # Runes without reversed meaning stay upright
            has_reversed = bool(rune.keywords_reversed)
            is_reversed = has_reversed and (_csprng.random() < 0.5)
            orientation = "reversed" if is_reversed else "upright"

            pos = positions[i]
            runes_result.append({
                "position_index": i,
                "position_name": pos.get(lang, pos["fr"]),
                "rune_id": rune.rune_id,
                "symbol": rune.symbol,
                "name": rune.name,
                "name_fr": rune.name_fr,
                "aett": rune.aett,
                "orientation": orientation,
                "has_reversed_meaning": has_reversed,
                "keywords": list(rune.keywords_upright if not is_reversed else rune.keywords_reversed),
                "meaning": rune.meaning_fr if lang == "fr" else rune.meaning_en if lang == "en" else rune.meaning_en,
                "reversed_meaning": (
                    (rune.reversed_meaning_fr if lang == "fr" else rune.reversed_meaning_en)
                    if is_reversed else None
                ),
                "domain": rune.domain,
            })

        spread_name = {
            1: {"fr": "Rune conseil", "en": "Guidance rune", "es": "Runa consejo"},
            3: {"fr": "Tirage 3 runes", "en": "3-rune spread", "es": "Tirada 3 runas"},
            5: {"fr": "Tirage 5 runes", "en": "5-rune spread", "es": "Tirada 5 runas"},
        }[count]

        result = {
            "tirage": {
                "type": f"runes_{count}",
                "spread_name": spread_name.get(lang, spread_name["fr"]),
                "alphabet": "Elder Futhark",
                "count": count,
                "question": question or None,
                "language": lang,
            },
            "runes": runes_result,
            "guide": _build_rune_guide(runes_result, lang),
        }

        logger.info("Drew %d runes (lang=%s)", count, lang)
        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        logger.exception("Rune draw error")
        return json.dumps({"error": f"Rune draw error: {str(e)}"}, ensure_ascii=False)


def _build_rune_guide(runes: list[dict], lang: str) -> dict:
    """Build interpretation guidance for the agent."""
    reversed_count = sum(1 for r in runes if r["orientation"] == "reversed")
    dominant_domains = {}
    for r in runes:
        d = r["domain"]
        dominant_domains[d] = dominant_domains.get(d, 0) + 1

    top_domains = sorted(dominant_domains.items(), key=lambda x: x[1], reverse=True)

    if lang == "en":
        note = (
            "Strong merkstave energy — obstacles and internal blockages to work through."
            if reversed_count > len(runes) / 2
            else "Mostly upright energy — favorable conditions and clear paths."
            if reversed_count == 0
            else "Mixed energy — some paths clear, others require attention."
        )
    elif lang == "es":
        note = (
            "Fuerte energía merkstave — obstáculos y bloqueos internos a superar."
            if reversed_count > len(runes) / 2
            else "Energía principalmente directa — condiciones favorables y caminos claros."
            if reversed_count == 0
            else "Energía mixta — algunos caminos claros, otros requieren atención."
        )
    else:
        note = (
            "Forte énergie merkstave — obstacles et blocages internes à travailler."
            if reversed_count > len(runes) / 2
            else "Énergie principalement droite — conditions favorables et chemins ouverts."
            if reversed_count == 0
            else "Énergie mixte — certains chemins ouverts, d'autres demandent attention."
        )

    return {
        "reversed_count": reversed_count,
        "energy_note": note,
        "dominant_themes": [d for d, _ in top_domains[:3]],
        "all_keywords": list(dict.fromkeys(
            kw for r in runes for kw in r["keywords"][:2]
        ))[:8],
    }
