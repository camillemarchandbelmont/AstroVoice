"""Complete Tarot deck data — 78 cards (22 Major Arcana + 56 Minor Arcana).

Each card has: card_id, name_fr, name_en, arcana, suit (minor only),
number, keywords_upright, keywords_reversed, description_fr.

Both Marseille and Rider-Waite-Smith traditions are represented
through the same structure — the interpretation layer handles tradition-specific nuances.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class TarotCard:
    """Immutable Tarot card definition."""

    card_id: str
    name_fr: str
    name_en: str
    arcana: str  # "major" | "minor"
    number: int
    suit: Optional[str] = None  # "wands" | "cups" | "swords" | "pentacles" (minor only)
    keywords_upright: tuple[str, ...] = field(default_factory=tuple)
    keywords_reversed: tuple[str, ...] = field(default_factory=tuple)
    description_fr: str = ""


# ---------------------------------------------------------------------------
# 22 MAJOR ARCANA (Arcanes Majeurs)
# ---------------------------------------------------------------------------

MAJOR_ARCANA: tuple[TarotCard, ...] = (
    TarotCard(
        card_id="major_00",
        name_fr="Le Mat",
        name_en="The Fool",
        arcana="major",
        number=0,
        keywords_upright=("liberté", "aventure", "spontanéité", "nouveau départ", "innocence"),
        keywords_reversed=("imprudence", "inconscience", "errance", "naïveté", "prise de risque"),
        description_fr="Le Mat représente le voyageur cosmique, l'énergie pure du commencement sans attache. Il incarne la foi dans l'inconnu et le potentiel infini.",
    ),
    TarotCard(
        card_id="major_01",
        name_fr="Le Bateleur",
        name_en="The Magician",
        arcana="major",
        number=1,
        keywords_upright=("volonté", "habileté", "initiative", "création", "maîtrise"),
        keywords_reversed=("manipulation", "dispersion", "manque de confiance", "tromperie", "blocage"),
        description_fr="Le Bateleur est le maître des éléments, celui qui transforme les idées en réalité. Il symbolise le pouvoir créateur et la capacité d'agir.",
    ),
    TarotCard(
        card_id="major_02",
        name_fr="La Papesse",
        name_en="The High Priestess",
        arcana="major",
        number=2,
        keywords_upright=("intuition", "sagesse", "mystère", "connaissance cachée", "patience"),
        keywords_reversed=("secrets", "repli sur soi", "confusion", "superficialité", "refus d'écouter"),
        description_fr="La Papesse garde les mystères du monde intérieur. Elle invite à l'introspection, à écouter la voix silencieuse de l'intuition.",
    ),
    TarotCard(
        card_id="major_03",
        name_fr="L'Impératrice",
        name_en="The Empress",
        arcana="major",
        number=3,
        keywords_upright=("abondance", "fertilité", "créativité", "nature", "sensualité"),
        keywords_reversed=("dépendance", "stérilité créative", "excès", "étouffement", "négligence"),
        description_fr="L'Impératrice incarne la force féminine créatrice, la nature généreuse et l'abondance. Elle est la mère nourricière du tarot.",
    ),
    TarotCard(
        card_id="major_04",
        name_fr="L'Empereur",
        name_en="The Emperor",
        arcana="major",
        number=4,
        keywords_upright=("autorité", "structure", "stabilité", "leadership", "protection"),
        keywords_reversed=("rigidité", "tyrannie", "domination", "inflexibilité", "abus de pouvoir"),
        description_fr="L'Empereur est le bâtisseur et le protecteur. Il représente l'ordre, la structure et la capacité à gouverner sa vie avec discernement.",
    ),
    TarotCard(
        card_id="major_05",
        name_fr="Le Pape",
        name_en="The Hierophant",
        arcana="major",
        number=5,
        keywords_upright=("tradition", "enseignement", "spiritualité", "guidance", "conformité"),
        keywords_reversed=("dogmatisme", "rébellion", "non-conformisme", "rigidité mentale", "faux guide"),
        description_fr="Le Pape est le pont entre le ciel et la terre, le guide spirituel qui transmet la sagesse traditionnelle et les valeurs morales.",
    ),
    TarotCard(
        card_id="major_06",
        name_fr="L'Amoureux",
        name_en="The Lovers",
        arcana="major",
        number=6,
        keywords_upright=("amour", "choix", "harmonie", "union", "valeurs"),
        keywords_reversed=("indécision", "désaccord", "déséquilibre", "conflit intérieur", "tentations"),
        description_fr="L'Amoureux symbolise le choix fondamental, l'union des contraires et l'épreuve du cœur. Il parle d'amour mais aussi de toute décision cruciale.",
    ),
    TarotCard(
        card_id="major_07",
        name_fr="Le Chariot",
        name_en="The Chariot",
        arcana="major",
        number=7,
        keywords_upright=("victoire", "détermination", "conquête", "avancée", "volonté"),
        keywords_reversed=("défaite", "perte de contrôle", "agressivité", "stagnation", "dispersion"),
        description_fr="Le Chariot est le triomphe par la volonté. Il représente la maîtrise de soi qui permet de surmonter les obstacles et d'avancer avec puissance.",
    ),
    TarotCard(
        card_id="major_08",
        name_fr="La Justice",
        name_en="Justice",
        arcana="major",
        number=8,
        keywords_upright=("équité", "vérité", "équilibre", "responsabilité", "karma"),
        keywords_reversed=("injustice", "malhonnêteté", "déséquilibre", "parti pris", "refus d'assumer"),
        description_fr="La Justice pèse les actes et les intentions. Elle rappelle la loi de cause à effet et invite à l'honnêteté envers soi-même.",
    ),
    TarotCard(
        card_id="major_09",
        name_fr="L'Hermite",
        name_en="The Hermit",
        arcana="major",
        number=9,
        keywords_upright=("solitude", "introspection", "sagesse", "recherche intérieure", "guide"),
        keywords_reversed=("isolement", "refus d'aide", "solitude subie", "repli", "égarement"),
        description_fr="L'Hermite éclaire le chemin intérieur. Il symbolise la quête de sens, le retrait volontaire pour mieux comprendre et la sagesse acquise par l'expérience.",
    ),
    TarotCard(
        card_id="major_10",
        name_fr="La Roue de Fortune",
        name_en="Wheel of Fortune",
        arcana="major",
        number=10,
        keywords_upright=("destin", "cycles", "changement", "chance", "tournant"),
        keywords_reversed=("malchance", "résistance au changement", "stagnation", "karma négatif", "imprévus"),
        description_fr="La Roue de Fortune rappelle que tout est cyclique. Elle annonce un tournant, un changement de fortune qui peut transformer la situation.",
    ),
    TarotCard(
        card_id="major_11",
        name_fr="La Force",
        name_en="Strength",
        arcana="major",
        number=11,
        keywords_upright=("courage", "force intérieure", "patience", "douceur", "maîtrise"),
        keywords_reversed=("faiblesse", "doute de soi", "impulsivité", "peur", "brutalité"),
        description_fr="La Force n'est pas la violence mais la maîtrise douce. Elle dompte les instincts par la patience et le courage intérieur.",
    ),
    TarotCard(
        card_id="major_12",
        name_fr="Le Pendu",
        name_en="The Hanged Man",
        arcana="major",
        number=12,
        keywords_upright=("sacrifice", "lâcher prise", "perspective nouvelle", "patience", "suspension"),
        keywords_reversed=("résistance", "martyre", "stagnation volontaire", "égoïsme", "indécision"),
        description_fr="Le Pendu invite à voir le monde autrement. Suspendu entre ciel et terre, il enseigne que le lâcher-prise ouvre de nouvelles perspectives.",
    ),
    TarotCard(
        card_id="major_13",
        name_fr="L'Arcane sans Nom",
        name_en="Death",
        arcana="major",
        number=13,
        keywords_upright=("transformation", "fin d'un cycle", "renouveau", "transition", "libération"),
        keywords_reversed=("résistance au changement", "stagnation", "peur de l'inconnu", "blocage", "deuil prolongé"),
        description_fr="L'Arcane sans Nom n'est pas la mort physique mais la transformation profonde. Ce qui doit finir prend fin pour que le nouveau puisse naître.",
    ),
    TarotCard(
        card_id="major_14",
        name_fr="La Tempérance",
        name_en="Temperance",
        arcana="major",
        number=14,
        keywords_upright=("équilibre", "modération", "harmonie", "patience", "guérison"),
        keywords_reversed=("excès", "impatience", "déséquilibre", "conflits internes", "précipitation"),
        description_fr="La Tempérance mélange les eaux du conscient et de l'inconscient. Elle enseigne la patience, la modération et l'art de trouver le juste milieu.",
    ),
    TarotCard(
        card_id="major_15",
        name_fr="Le Diable",
        name_en="The Devil",
        arcana="major",
        number=15,
        keywords_upright=("passion", "attachement", "tentation", "ombre", "matérialisme"),
        keywords_reversed=("libération", "détachement", "prise de conscience", "rupture de chaînes", "acceptation"),
        description_fr="Le Diable confronte à nos attachements et nos ombres. Il révèle les chaînes que l'on se forge soi-même et invite à reconnaître ses pulsions.",
    ),
    TarotCard(
        card_id="major_16",
        name_fr="La Maison Dieu",
        name_en="The Tower",
        arcana="major",
        number=16,
        keywords_upright=("destruction", "révélation", "choc", "effondrement", "libération soudaine"),
        keywords_reversed=("catastrophe évitée", "résistance", "peur du changement", "avertissement", "instabilité"),
        description_fr="La Maison Dieu est la foudre qui détruit les structures fausses. Choc salutaire, elle libère de ce qui emprisonnait pour reconstruire sur des bases saines.",
    ),
    TarotCard(
        card_id="major_17",
        name_fr="L'Étoile",
        name_en="The Star",
        arcana="major",
        number=17,
        keywords_upright=("espoir", "inspiration", "sérénité", "guidance cosmique", "renouveau"),
        keywords_reversed=("désespoir", "manque de foi", "déception", "pessimisme", "perte de direction"),
        description_fr="L'Étoile brille après la tempête. Elle apporte espoir, inspiration et connexion avec le divin. C'est la lumière qui guide dans l'obscurité.",
    ),
    TarotCard(
        card_id="major_18",
        name_fr="La Lune",
        name_en="The Moon",
        arcana="major",
        number=18,
        keywords_upright=("inconscient", "rêves", "illusions", "intuition profonde", "mystère"),
        keywords_reversed=("confusion", "peurs irrationnelles", "mensonges révélés", "anxiété", "tromperie"),
        description_fr="La Lune éclaire le monde des ombres et des rêves. Elle invite à explorer l'inconscient tout en restant vigilant face aux illusions.",
    ),
    TarotCard(
        card_id="major_19",
        name_fr="Le Soleil",
        name_en="The Sun",
        arcana="major",
        number=19,
        keywords_upright=("joie", "succès", "vitalité", "clarté", "épanouissement"),
        keywords_reversed=("pessimisme temporaire", "succès retardé", "égo", "brûlure", "orgueil"),
        description_fr="Le Soleil est la carte la plus lumineuse du tarot. Il apporte chaleur, joie pure et réussite. Tout est illuminé et clarifié sous ses rayons.",
    ),
    TarotCard(
        card_id="major_20",
        name_fr="Le Jugement",
        name_en="Judgement",
        arcana="major",
        number=20,
        keywords_upright=("renaissance", "appel", "éveil", "bilan", "absolution"),
        keywords_reversed=("regrets", "refus d'évoluer", "auto-jugement sévère", "stagnation", "déni"),
        description_fr="Le Jugement sonne l'heure du grand bilan. Il annonce une renaissance, un appel intérieur à se relever et à répondre à sa vocation profonde.",
    ),
    TarotCard(
        card_id="major_21",
        name_fr="Le Monde",
        name_en="The World",
        arcana="major",
        number=21,
        keywords_upright=("accomplissement", "plénitude", "achèvement", "voyage", "réalisation"),
        keywords_reversed=("inachèvement", "retard", "manque de clôture", "stagnation finale", "insatisfaction"),
        description_fr="Le Monde est l'aboutissement du voyage du Mat. Il symbolise la plénitude, l'harmonie totale et l'accomplissement d'un grand cycle de vie.",
    ),
)


# ---------------------------------------------------------------------------
# 56 MINOR ARCANA (Arcanes Mineurs) — 4 suits × 14 cards
# ---------------------------------------------------------------------------

# --- Suit names and their French equivalents ---
# Wands (Bâtons) — Fire — Creativity, passion, action
# Cups (Coupes) — Water — Emotions, intuition, love
# Swords (Épées) — Air — Mind, truth, conflict
# Pentacles (Deniers) — Earth — Material, work, health

_SUIT_FR = {
    "wands": "de Bâton",
    "cups": "de Coupe",
    "swords": "d'Épée",
    "pentacles": "de Denier",
}

_COURT_NAMES = {
    11: ("Valet", "Page"),
    12: ("Cavalier", "Knight"),
    13: ("Reine", "Queen"),
    14: ("Roi", "King"),
}


def _number_name_fr(n: int, suit: str) -> str:
    """French name for a minor arcana card number."""
    if n in _COURT_NAMES:
        return f"{_COURT_NAMES[n][0]} {_SUIT_FR[suit]}"
    if n == 1:
        return f"As {_SUIT_FR[suit]}"
    return f"{n} {_SUIT_FR[suit]}"


def _number_name_en(n: int, suit: str) -> str:
    """English name for a minor arcana card number."""
    suit_en = {"wands": "of Wands", "cups": "of Cups", "swords": "of Swords", "pentacles": "of Pentacles"}
    if n in _COURT_NAMES:
        return f"{_COURT_NAMES[n][1]} {suit_en[suit]}"
    if n == 1:
        return f"Ace {suit_en[suit]}"
    return f"{n} {suit_en[suit]}"


# --- Minor Arcana keyword tables ---
# Each suit has 14 entries (1=Ace through 14=King)

_WANDS_KEYWORDS: dict[int, tuple[tuple[str, ...], tuple[str, ...]]] = {
    1: (("inspiration", "potentiel", "élan créatif", "nouveau projet", "passion"),
        ("retard", "manque d'énergie", "faux départ", "hésitation", "blocage créatif")),
    2: (("planification", "décision", "pouvoir personnel", "vision", "ambition"),
        ("indécision", "peur du changement", "manque de planification", "impatience", "retard")),
    3: (("expansion", "prévoyance", "commerce", "exploration", "leadership"),
        ("obstacles", "retards", "manque de vision", "frustration", "déceptions")),
    4: (("célébration", "harmonie", "foyer", "repos mérité", "fondation"),
        ("conflit domestique", "instabilité", "transition difficile", "insécurité", "manque de racines")),
    5: (("compétition", "conflit", "tension", "défi", "rivalité"),
        ("évitement du conflit", "harmonie retrouvée", "compromis", "fin de rivalité", "paix")),
    6: (("victoire", "reconnaissance", "triomphe", "fierté", "succès public"),
        ("chute après victoire", "égo blessé", "manque de reconnaissance", "arrogance", "défaite")),
    7: (("courage", "persévérance", "défense", "avantage", "position de force"),
        ("abandon", "fatigue", "overwhelm", "capitulation", "épuisement")),
    8: (("vitesse", "mouvement rapide", "voyage", "communication", "nouvelles"),
        ("retard", "précipitation", "chaos", "dispersion", "mauvaise direction")),
    9: (("résilience", "dernier effort", "endurance", "persévérance", "vigilance"),
        ("épuisement", "paranoia", "rigidité", "burn-out", "surcharge")),
    10: (("surcharge", "responsabilité", "fardeau", "stress", "acharnement"),
         ("délégation", "lâcher prise", "libération", "alléger sa charge", "repos")),
    11: (("enthousiasme", "exploration", "curiosité", "message", "nouveau talent"),
         ("immaturité", "impulsivité", "manque de direction", "distraction", "superficialité")),
    12: (("énergie", "passion", "aventure", "courage", "action rapide"),
         ("impulsivité", "colère", "hâte excessive", "agressivité", "impatience")),
    13: (("confiance", "indépendance", "détermination", "charisme", "courage"),
         ("jalousie", "possessivité", "vengeance", "exigence", "tyrannie")),
    14: (("leadership naturel", "vision", "honneur", "expérience", "entreprise"),
         ("impulsivité", "tyrannie", "rigidité", "intolérance", "arrogance")),
}

_CUPS_KEYWORDS: dict[int, tuple[tuple[str, ...], tuple[str, ...]]] = {
    1: (("amour nouveau", "émotion", "joie", "intuition", "offrande du cœur"),
        ("amour bloqué", "vide émotionnel", "illusion sentimentale", "repli", "déception")),
    2: (("union", "partenariat", "attraction", "réciprocité", "harmonie"),
        ("déséquilibre", "rupture", "mésentente", "incompatibilité", "éloignement")),
    3: (("célébration", "amitié", "communauté", "fête", "bonheur partagé"),
        ("excès", "superficialité", "fête gâchée", "indulgence", "solitude dans la foule")),
    4: (("méditation", "contemplation", "apathie", "introspection", "ennui"),
        ("motivation retrouvée", "action", "opportunité saisie", "éveil", "nouveau regard")),
    5: (("perte", "deuil", "regret", "déception", "tristesse"),
        ("acceptation", "pardon", "guérison", "espoir retrouvé", "avancer")),
    6: (("nostalgie", "souvenirs", "innocence", "enfance", "bonheur simple"),
        ("vivre dans le passé", "idéalisation", "refus de grandir", "illusions", "maturité")),
    7: (("choix", "illusions", "rêves", "tentation", "imagination"),
        ("clarté", "décision prise", "réalisme", "fin des illusions", "choix assumé")),
    8: (("abandon", "départ", "lâcher prise", "recherche de sens", "transition"),
        ("peur de l'inconnu", "attachement", "stagnation", "refus de partir", "indécision")),
    9: (("satisfaction", "contentement", "vœu exaucé", "gratitude", "bien-être"),
        ("insatisfaction", "cupidité", "matérialisme émotionnel", "suffisance", "ingratitude")),
    10: (("bonheur familial", "harmonie", "plénitude", "bénédiction", "amour durable"),
         ("famille brisée", "conflit familial", "dysharmonie", "idéal brisé", "éloignement")),
    11: (("message émotionnel", "intuition", "créativité", "rêve prémonitoire", "offre"),
         ("immaturité émotionnelle", "illusion", "mauvaise nouvelle", "déception sentimentale", "caprice")),
    12: (("romance", "charme", "invitation", "séduction", "proposition"),
         ("manipulation émotionnelle", "inconstance", "malhonnêteté", "jalousie", "instabilité")),
    13: (("compassion", "intuition", "guérison émotionnelle", "empathie", "bienveillance"),
         ("dépendance émotionnelle", "étouffement", "manipulation", "insécurité", "sacrifices excessifs")),
    14: (("sagesse émotionnelle", "calme", "diplomatie", "conseil", "maîtrise des émotions"),
         ("froideur", "manipulation", "détachement excessif", "répression émotionnelle", "passivité")),
}

_SWORDS_KEYWORDS: dict[int, tuple[tuple[str, ...], tuple[str, ...]]] = {
    1: (("vérité", "clarté mentale", "percée", "idée nouvelle", "justice"),
        ("confusion", "chaos mental", "abus de pouvoir", "cruauté verbale", "blocage intellectuel")),
    2: (("indécision", "impasse", "blocage", "déni", "paix fragile"),
        ("confusion", "surcharge mentale", "vérité cachée", "anxiété", "fuite")),
    3: (("chagrin", "peine de cœur", "séparation", "douleur", "trahison"),
        ("guérison", "pardon", "optimisme", "réconciliation", "libération")),
    4: (("repos", "récupération", "méditation", "retrait", "convalescence"),
        ("agitation", "burn-out", "insomnie", "refus de repos", "épuisement")),
    5: (("conflit", "défaite", "humiliation", "malhonnêteté", "victoire creuse"),
        ("réconciliation", "fin du conflit", "pardon", "reconstruction", "paix")),
    6: (("transition", "voyage", "passage difficile", "guérison lente", "changement"),
        ("stagnation", "bagages émotionnels", "résistance", "refus d'avancer", "blocage")),
    7: (("stratégie", "ruse", "duplicité", "planification secrète", "tactique"),
        ("confession", "honnêteté", "être découvert", "remords", "transparence")),
    8: (("emprisonnement", "restriction", "impuissance", "victimisation", "piège mental"),
        ("libération", "nouvelle perspective", "acceptation", "fin des restrictions", "courage")),
    9: (("angoisse", "cauchemars", "anxiété", "désespoir", "nuit noire de l'âme"),
        ("espoir", "lumière au bout du tunnel", "guérison mentale", "optimisme", "soulagement")),
    10: (("fin douloureuse", "trahison", "effondrement", "point le plus bas", "défaite totale"),
         ("renaissance", "survivre", "résilience", "impossible retour", "reconstruction")),
    11: (("curiosité", "espion", "information", "vigilance", "nouvelle idée"),
         ("rumeur", "espionnage", "paranoïa", "immaturité", "manque de tact")),
    12: (("action rapide", "ambition", "audace", "impétuosité", "confrontation"),
         ("agressivité", "cruauté", "brutalité", "précipitation", "conflit inutile")),
    13: (("indépendance", "vérité", "intelligence", "discernement", "clarté d'esprit"),
         ("cruauté", "amertume", "froideur", "isolement", "sévérité excessive")),
    14: (("autorité intellectuelle", "vérité", "éthique", "analyse", "jugement clair"),
         ("tyrannie intellectuelle", "manipulation", "abus de pouvoir", "rigidité", "injustice")),
}

_PENTACLES_KEYWORDS: dict[int, tuple[tuple[str, ...], tuple[str, ...]]] = {
    1: (("opportunité matérielle", "prospérité", "nouveau projet", "abondance", "ancrage"),
        ("opportunité manquée", "manque de planification", "perte financière", "insécurité", "cupidité")),
    2: (("équilibre", "adaptabilité", "gestion", "jonglage", "multitâche"),
        ("déséquilibre", "surcharge", "mauvaise gestion", "désorganisation", "dispersion")),
    3: (("travail d'équipe", "compétence", "maîtrise", "collaboration", "qualité"),
        ("médiocrité", "manque d'effort", "paresse", "travail bâclé", "conflit professionnel")),
    4: (("sécurité", "conservation", "contrôle", "possessivité", "stabilité financière"),
        ("avarice", "insécurité", "peur de perdre", "blocage matériel", "matérialisme")),
    5: (("pauvreté", "isolement", "difficulté matérielle", "insécurité", "exclusion"),
        ("amélioration", "aide trouvée", "fin de la crise", "espoir", "soutien")),
    6: (("générosité", "charité", "partage", "don", "équité"),
        ("dette", "abus de générosité", "inégalité", "cupidité", "manipulation financière")),
    7: (("patience", "investissement", "attente", "croissance lente", "persévérance"),
        ("impatience", "mauvais investissement", "déception", "résultats tardifs", "découragement")),
    8: (("apprentissage", "artisanat", "discipline", "perfectionnement", "maîtrise"),
        ("perfectionnisme", "monotonie", "manque d'ambition", "travail sans fin", "stagnation")),
    9: (("abondance", "luxe", "indépendance", "récolte", "bien-être matériel"),
        ("perte financière", "insécurité", "superficialité", "dépendance matérielle", "excès")),
    10: (("héritage", "famille", "richesse durable", "tradition", "accomplissement matériel"),
         ("conflit familial", "perte d'héritage", "instabilité", "fardeau familial", "rupture")),
    11: (("étude", "opportunité", "curiosité pratique", "bourse", "nouveau départ matériel"),
         ("procrastination", "manque de focus", "échec d'apprentissage", "gaspillage", "distraction")),
    12: (("fiabilité", "travail acharné", "patience", "méthode", "endurance"),
         ("ennui", "routine", "workaholisme", "manque de vision", "obstination")),
    13: (("prospérité", "confort", "luxe", "mécénat", "abondance partagée"),
         ("matérialisme", "corruption", "avarice", "ostentation", "vide intérieur")),
    14: (("réussite matérielle", "entreprise", "leadership financier", "discipline", "héritage"),
         ("matérialisme extrême", "corruption", "abus financier", "autoritarisme", "cupidité")),
}

_SUIT_DESCRIPTIONS: dict[str, dict[int, str]] = {
    "wands": {
        1: "L'As de Bâton jaillit comme une flamme nouvelle. Il annonce un élan créatif, un projet passionnant qui demande à naître.",
        2: "Le 2 de Bâton contemple l'horizon. Il symbolise les choix stratégiques et la planification de grands projets.",
        3: "Le 3 de Bâton regarde au loin ses navires. L'expansion est en route, les efforts portent leurs fruits à l'international.",
        4: "Le 4 de Bâton célèbre sous les guirlandes. C'est la fête du foyer, la joie d'un accomplissement partagé.",
        5: "Le 5 de Bâton montre des jeunes en compétition. Le conflit est nécessaire pour faire émerger la meilleure idée.",
        6: "Le 6 de Bâton avance couronné de lauriers. La victoire est publique, la reconnaissance est méritée.",
        7: "Le 7 de Bâton défend sa position élevée. Il faut du courage pour maintenir ce qui a été conquis.",
        8: "Le 8 de Bâton file à travers le ciel. Les nouvelles arrivent vite, le mouvement est rapide et irrésistible.",
        9: "Le 9 de Bâton se tient debout malgré les blessures. La persévérance est testée une dernière fois avant la victoire.",
        10: "Le 10 de Bâton porte un fardeau écrasant. Il faut savoir demander de l'aide ou déléguer.",
        11: "Le Valet de Bâton apporte un message d'enthousiasme. Un nouveau talent ou une opportunité créative se présente.",
        12: "Le Cavalier de Bâton charge avec passion. L'action est rapide, l'énergie est contagieuse mais peut être imprudente.",
        13: "La Reine de Bâton rayonne de confiance. Elle inspire par son charisme naturel et sa détermination joyeuse.",
        14: "Le Roi de Bâton dirige avec vision et honneur. C'est le leader naturel, l'entrepreneur, le visionnaire.",
    },
    "cups": {
        1: "L'As de Coupe déborde d'amour. Une nouvelle émotion, une relation ou une inspiration artistique commence.",
        2: "Le 2 de Coupe unit deux âmes. L'attraction mutuelle, le partenariat équilibré, la réciprocité du cœur.",
        3: "Le 3 de Coupe danse avec des amis. La célébration, la communauté, le bonheur partagé entre proches.",
        4: "Le 4 de Coupe s'ennuie devant l'abondance. L'apathie cache parfois de nouvelles opportunités déjà présentes.",
        5: "Le 5 de Coupe pleure ses pertes. Mais derrière lui, des coupes encore pleines attendent d'être découvertes.",
        6: "Le 6 de Coupe offre des fleurs d'enfance. La nostalgie éclaire le présent, les souvenirs nourrissent l'âme.",
        7: "Le 7 de Coupe rêve devant des nuages d'illusions. Tous les choix ne sont pas ce qu'ils semblent être.",
        8: "Le 8 de Coupe s'éloigne sous la lune. Le courage de quitter ce qui ne nourrit plus l'âme.",
        9: "Le 9 de Coupe sourit devant l'abondance. Le vœu est exaucé, la satisfaction est profonde et sincère.",
        10: "Le 10 de Coupe illumine une famille sous l'arc-en-ciel. Le bonheur est complet et partagé.",
        11: "Le Valet de Coupe porte un message du cœur. Une intuition, un rêve prémonitoire ou une offre sentimentale.",
        12: "Le Cavalier de Coupe arrive en chevalier romantique. L'invitation au voyage émotionnel, la proposition sincère.",
        13: "La Reine de Coupe écoute avec le cœur. Elle incarne la compassion, l'intuition et la guérison émotionnelle.",
        14: "Le Roi de Coupe maîtrise ses émotions avec sagesse. Diplomate, il guide par la compassion et le calme.",
    },
    "swords": {
        1: "L'As d'Épée perce les nuages. Une vérité émerge, une idée brillante tranche le doute.",
        2: "Le 2 d'Épée hésite les yeux bandés. L'indécision est temporaire, la vérité attend d'être vue.",
        3: "Le 3 d'Épée transperce le cœur. La douleur est réelle mais nécessaire pour guérir et avancer.",
        4: "Le 4 d'Épée repose en méditation. Le repos est vital après le combat, la convalescence nourrit l'esprit.",
        5: "Le 5 d'Épée ramasse les épées des vaincus. La victoire creuse laisse un goût amer.",
        6: "Le 6 d'Épée traverse les eaux calmes. Le passage difficile mène vers des eaux plus paisibles.",
        7: "Le 7 d'Épée s'éclipse avec son butin. La stratégie peut tourner à la tromperie si l'intention est impure.",
        8: "Le 8 d'Épée se sent emprisonné. Les liens sont mentaux — la clé de la libération est dans l'esprit.",
        9: "Le 9 d'Épée se réveille en sueur. L'angoisse nocturne est souvent pire que la réalité du jour.",
        10: "Le 10 d'Épée gît face contre terre. C'est la fin absolue, mais aussi le point de départ d'un renouveau.",
        11: "Le Valet d'Épée observe et analyse. L'information est son arme, la curiosité est son moteur.",
        12: "Le Cavalier d'Épée charge sans peur. L'action est décisive mais peut manquer de diplomatie.",
        13: "La Reine d'Épée tranche avec discernement. L'indépendance d'esprit et la vérité sont ses piliers.",
        14: "Le Roi d'Épée juge avec impartialité. L'autorité intellectuelle au service de la justice et de l'éthique.",
    },
    "pentacles": {
        1: "L'As de Denier brille comme une pièce d'or. Une opportunité matérielle se concrétise, un nouveau projet prend forme.",
        2: "Le 2 de Denier jongle entre deux priorités. L'équilibre est un art, l'adaptabilité est la clé.",
        3: "Le 3 de Denier travaille avec d'autres artisans. L'expertise reconnue, la collaboration fructueuse.",
        4: "Le 4 de Denier serre ses pièces. La sécurité financière peut devenir prison si l'on s'y accroche trop.",
        5: "Le 5 de Denier marche dans la neige. La difficulté est temporaire, l'aide est souvent plus proche qu'on ne croit.",
        6: "Le 6 de Denier distribue avec équité. La générosité sincère crée un cercle vertueux.",
        7: "Le 7 de Denier contemple sa récolte en devenir. La patience est requise, les résultats viendront.",
        8: "Le 8 de Denier sculpte avec soin. La maîtrise vient de la pratique régulière et de la discipline.",
        9: "Le 9 de Denier savoure son jardin d'abondance. L'indépendance matérielle et le bien-être sont mérités.",
        10: "Le 10 de Denier rassemble les générations. La richesse transmise, l'héritage familial, la pérennité.",
        11: "Le Valet de Denier étudie avec attention. Une opportunité d'apprentissage ou un nouveau départ matériel.",
        12: "Le Cavalier de Denier avance avec méthode. La fiabilité et le travail acharné mènent au succès durable.",
        13: "La Reine de Denier crée un foyer d'abondance. La prospérité partagée, le confort bienveillant.",
        14: "Le Roi de Denier règne sur la prospérité. L'entreprise, la discipline financière et la vision à long terme.",
    },
}


def _build_minor_arcana() -> tuple[TarotCard, ...]:
    """Generate all 56 minor arcana cards."""
    cards: list[TarotCard] = []
    suit_keywords = {
        "wands": _WANDS_KEYWORDS,
        "cups": _CUPS_KEYWORDS,
        "swords": _SWORDS_KEYWORDS,
        "pentacles": _PENTACLES_KEYWORDS,
    }

    for suit, kw_table in suit_keywords.items():
        for num in range(1, 15):
            upright, reversed_ = kw_table[num]
            cards.append(
                TarotCard(
                    card_id=f"{suit}_{num:02d}",
                    name_fr=_number_name_fr(num, suit),
                    name_en=_number_name_en(num, suit),
                    arcana="minor",
                    number=num,
                    suit=suit,
                    keywords_upright=upright,
                    keywords_reversed=reversed_,
                    description_fr=_SUIT_DESCRIPTIONS[suit][num],
                )
            )
    return tuple(cards)


MINOR_ARCANA: tuple[TarotCard, ...] = _build_minor_arcana()

# ---------------------------------------------------------------------------
# FULL DECK — All 78 cards
# ---------------------------------------------------------------------------

FULL_DECK: tuple[TarotCard, ...] = MAJOR_ARCANA + MINOR_ARCANA

# Quick lookup by card_id
CARD_BY_ID: dict[str, TarotCard] = {card.card_id: card for card in FULL_DECK}

# Validation
assert len(MAJOR_ARCANA) == 22, f"Expected 22 Major Arcana, got {len(MAJOR_ARCANA)}"
assert len(MINOR_ARCANA) == 56, f"Expected 56 Minor Arcana, got {len(MINOR_ARCANA)}"
assert len(FULL_DECK) == 78, f"Expected 78 cards total, got {len(FULL_DECK)}"
assert len(CARD_BY_ID) == 78, "Duplicate card_id detected!"
