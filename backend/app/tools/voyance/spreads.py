"""Tarot spread definitions — 5 spread types with position meanings.

Each spread defines:
- spread_id: unique identifier matching the spec
- name_fr / name_en: display names
- card_count: number of cards to draw
- positions: ordered list of position meanings (FR)
- description_fr: guidance for interpretation
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class SpreadPosition:
    """One position in a tarot spread."""

    index: int  # 0-based
    name_fr: str
    name_en: str
    description_fr: str


@dataclass(frozen=True)
class TarotSpread:
    """Definition of a tarot spread (layout)."""

    spread_id: str
    name_fr: str
    name_en: str
    card_count: int
    positions: tuple[SpreadPosition, ...]
    description_fr: str


# ---------------------------------------------------------------------------
# 1. SINGLE — Tirage à 1 carte (réponse directe)
# ---------------------------------------------------------------------------

SINGLE = TarotSpread(
    spread_id="single",
    name_fr="Tirage à une carte",
    name_en="Single Card Draw",
    card_count=1,
    positions=(
        SpreadPosition(
            index=0,
            name_fr="Carte du moment",
            name_en="Card of the Moment",
            description_fr="La carte unique reflète l'énergie dominante du moment ou répond directement à la question posée.",
        ),
    ),
    description_fr="Le tirage à une carte est idéal pour une question simple, un conseil du jour, ou une guidance rapide. La carte tirée donne une réponse directe et synthétique.",
)

# ---------------------------------------------------------------------------
# 2. THREE_CARD — Tirage 3 cartes (Passé, Présent, Futur)
# ---------------------------------------------------------------------------

THREE_CARD = TarotSpread(
    spread_id="three_card",
    name_fr="Tirage en trois cartes",
    name_en="Three Card Spread",
    card_count=3,
    positions=(
        SpreadPosition(
            index=0,
            name_fr="Passé",
            name_en="Past",
            description_fr="Ce qui a mené à la situation actuelle. Les influences passées, les fondations, les expériences qui ont façonné le présent.",
        ),
        SpreadPosition(
            index=1,
            name_fr="Présent",
            name_en="Present",
            description_fr="L'énergie actuelle, la situation telle qu'elle est maintenant. Les défis et opportunités du moment.",
        ),
        SpreadPosition(
            index=2,
            name_fr="Futur",
            name_en="Future",
            description_fr="La direction probable si le chemin actuel continue. Les potentiels et les tendances qui se dessinent.",
        ),
    ),
    description_fr="Le tirage en trois cartes offre une vue linéaire de la situation : d'où l'on vient, où l'on est, où l'on va. Simple mais puissant, il convient à la plupart des questions.",
)

# ---------------------------------------------------------------------------
# 3. CELTIC_CROSS — Croix celtique (10 cartes)
# ---------------------------------------------------------------------------

CELTIC_CROSS = TarotSpread(
    spread_id="celtic_cross",
    name_fr="Croix celtique",
    name_en="Celtic Cross",
    card_count=10,
    positions=(
        SpreadPosition(
            index=0,
            name_fr="Situation présente",
            name_en="Present Situation",
            description_fr="Le cœur de la question. L'énergie centrale autour de laquelle tout s'articule.",
        ),
        SpreadPosition(
            index=1,
            name_fr="Obstacle ou défi",
            name_en="Challenge",
            description_fr="Ce qui croise le chemin. L'obstacle principal ou le défi à surmonter. Peut aussi être une influence complémentaire.",
        ),
        SpreadPosition(
            index=2,
            name_fr="Fondation",
            name_en="Foundation",
            description_fr="La base inconsciente. Les racines profondes de la situation, ce qui sous-tend le questionnement.",
        ),
        SpreadPosition(
            index=3,
            name_fr="Passé récent",
            name_en="Recent Past",
            description_fr="Les événements récents qui ont directement influencé la situation actuelle.",
        ),
        SpreadPosition(
            index=4,
            name_fr="Couronne — meilleur résultat possible",
            name_en="Crown — Best Possible Outcome",
            description_fr="L'aspiration, le meilleur résultat que la situation pourrait produire. Ce vers quoi il faut tendre.",
        ),
        SpreadPosition(
            index=5,
            name_fr="Futur proche",
            name_en="Near Future",
            description_fr="Ce qui va se manifester dans les prochaines semaines. L'énergie entrante.",
        ),
        SpreadPosition(
            index=6,
            name_fr="Le consultant",
            name_en="The Querent",
            description_fr="L'attitude du consultant face à la situation. Comment il/elle se positionne intérieurement.",
        ),
        SpreadPosition(
            index=7,
            name_fr="Environnement",
            name_en="Environment",
            description_fr="Les influences extérieures. L'entourage, le contexte social, les facteurs externes qui pèsent.",
        ),
        SpreadPosition(
            index=8,
            name_fr="Espoirs et craintes",
            name_en="Hopes and Fears",
            description_fr="Ce que le consultant espère ou redoute. Souvent les deux faces d'une même émotion.",
        ),
        SpreadPosition(
            index=9,
            name_fr="Résultat final",
            name_en="Final Outcome",
            description_fr="La synthèse. Le résultat probable de la situation si les énergies en jeu continuent leur cours.",
        ),
    ),
    description_fr="La Croix Celtique est le tirage le plus complet et le plus ancien du tarot. Avec 10 cartes, elle offre une analyse profonde de la situation sous tous ses aspects : passé, présent, futur, influences internes et externes.",
)

# ---------------------------------------------------------------------------
# 4. RELATIONSHIP — Tirage relation (7 cartes)
# ---------------------------------------------------------------------------

RELATIONSHIP = TarotSpread(
    spread_id="relationship",
    name_fr="Tirage relationnel",
    name_en="Relationship Spread",
    card_count=7,
    positions=(
        SpreadPosition(
            index=0,
            name_fr="Vous dans la relation",
            name_en="You in the Relationship",
            description_fr="Votre énergie, votre attitude et votre rôle dans cette relation.",
        ),
        SpreadPosition(
            index=1,
            name_fr="L'autre dans la relation",
            name_en="The Other in the Relationship",
            description_fr="L'énergie de l'autre personne, sa perspective et son rôle dans la dynamique.",
        ),
        SpreadPosition(
            index=2,
            name_fr="La connexion entre vous",
            name_en="The Connection Between You",
            description_fr="Ce qui vous lie. L'essence du lien, la qualité de la connexion émotionnelle ou spirituelle.",
        ),
        SpreadPosition(
            index=3,
            name_fr="Les forces de la relation",
            name_en="Strengths of the Relationship",
            description_fr="Les atouts, les qualités, ce qui fonctionne bien et peut être cultivé.",
        ),
        SpreadPosition(
            index=4,
            name_fr="Les défis de la relation",
            name_en="Challenges of the Relationship",
            description_fr="Les difficultés, les zones de friction, les points à travailler ensemble.",
        ),
        SpreadPosition(
            index=5,
            name_fr="Conseil pour avancer",
            name_en="Advice for Moving Forward",
            description_fr="La guidance du tarot. L'attitude ou l'action recommandée pour l'évolution de la relation.",
        ),
        SpreadPosition(
            index=6,
            name_fr="Potentiel de la relation",
            name_en="Potential of the Relationship",
            description_fr="Où cette relation peut mener. Le potentiel d'épanouissement ou de transformation.",
        ),
    ),
    description_fr="Le tirage relationnel explore en profondeur la dynamique entre deux personnes. Il éclaire les forces, les défis et le potentiel de la relation, qu'elle soit amoureuse, amicale ou professionnelle.",
)

# ---------------------------------------------------------------------------
# 5. CAREER — Tirage travail/carrière (5 cartes)
# ---------------------------------------------------------------------------

CAREER = TarotSpread(
    spread_id="career",
    name_fr="Tirage carrière",
    name_en="Career Spread",
    card_count=5,
    positions=(
        SpreadPosition(
            index=0,
            name_fr="Situation professionnelle actuelle",
            name_en="Current Professional Situation",
            description_fr="L'état actuel de votre vie professionnelle. L'énergie dominante au travail.",
        ),
        SpreadPosition(
            index=1,
            name_fr="Obstacle principal",
            name_en="Main Obstacle",
            description_fr="Le défi ou le blocage qui freine votre progression professionnelle.",
        ),
        SpreadPosition(
            index=2,
            name_fr="Force cachée",
            name_en="Hidden Strength",
            description_fr="Une compétence, une qualité ou une ressource que vous sous-estimez et qui peut vous aider.",
        ),
        SpreadPosition(
            index=3,
            name_fr="Action recommandée",
            name_en="Recommended Action",
            description_fr="L'action concrète ou le changement d'attitude suggéré pour avancer dans votre carrière.",
        ),
        SpreadPosition(
            index=4,
            name_fr="Résultat probable",
            name_en="Likely Outcome",
            description_fr="La direction vers laquelle se dirige votre carrière avec les énergies actuelles.",
        ),
    ),
    description_fr="Le tirage carrière offre une perspective ciblée sur votre vie professionnelle. Il identifie les obstacles, révèle les forces cachées et suggère une voie d'action.",
)

# ---------------------------------------------------------------------------
# Registry — lookup by spread_id
# ---------------------------------------------------------------------------

ALL_SPREADS: dict[str, TarotSpread] = {
    s.spread_id: s
    for s in (SINGLE, THREE_CARD, CELTIC_CROSS, RELATIONSHIP, CAREER)
}

VALID_SPREAD_TYPES = tuple(ALL_SPREADS.keys())
