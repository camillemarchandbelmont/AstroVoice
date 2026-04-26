"""Strands tool: draw_oracle — Oracle card drawing (generic + Lenormand) with CSPRNG.

Supports two oracle decks:
- oracle_generic: 44-card spiritual guidance oracle
- lenormand: 36 classical Lenormand cards with combination meanings
"""

from __future__ import annotations

import json
import logging
import secrets
from dataclasses import dataclass, field

from strands import tool

logger = logging.getLogger(__name__)
_csprng = secrets.SystemRandom()


# ─── Generic Oracle deck (44 cards) ─────────────────────────────────────────

@dataclass(frozen=True)
class OracleCard:
    card_id: str
    name_fr: str
    name_en: str
    number: int
    keywords_fr: tuple[str, ...]
    keywords_en: tuple[str, ...]
    message_fr: str
    message_en: str
    domain: str


ORACLE_GENERIC: list[OracleCard] = [
    OracleCard("oracle_01", "L'Amour", "Love", 1,
               ("amour inconditionnel", "compassion", "guérison du cœur", "connexion"),
               ("unconditional love", "compassion", "heart healing", "connection"),
               "L'amour inconditionnel vous entoure. Ouvrez votre cœur sans peur.",
               "Unconditional love surrounds you. Open your heart without fear.", "love"),
    OracleCard("oracle_02", "La Confiance", "Trust", 2,
               ("confiance", "foi", "lâcher prise", "certitude intérieure"),
               ("trust", "faith", "letting go", "inner certainty"),
               "Faites confiance au processus divin. Tout se déroule parfaitement.", 
               "Trust the divine process. Everything unfolds perfectly.", "spirituality"),
    OracleCard("oracle_03", "La Transformation", "Transformation", 3,
               ("changement profond", "renaissance", "renouveau", "métamorphose"),
               ("deep change", "rebirth", "renewal", "metamorphosis"),
               "Une transformation profonde est en cours. Accueillez-la avec grâce.",
               "A deep transformation is underway. Welcome it with grace.", "transformation"),
    OracleCard("oracle_04", "L'Abondance", "Abundance", 4,
               ("prospérité", "gratitude", "richesse", "flux naturel"),
               ("prosperity", "gratitude", "wealth", "natural flow"),
               "L'abondance vous est accordée. Recevez avec gratitude.",
               "Abundance is granted to you. Receive with gratitude.", "prosperity"),
    OracleCard("oracle_05", "La Paix", "Peace", 5,
               ("paix intérieure", "sérénité", "harmonie", "équilibre"),
               ("inner peace", "serenity", "harmony", "balance"),
               "La paix intérieure est disponible maintenant. Respirez et centrez-vous.",
               "Inner peace is available now. Breathe and center yourself.", "spirituality"),
    OracleCard("oracle_06", "La Guérison", "Healing", 6,
               ("guérison", "régénération", "soin de soi", "intégration"),
               ("healing", "regeneration", "self-care", "integration"),
               "Une guérison profonde est en route. Accordez-vous du temps et de la tendresse.",
               "Deep healing is underway. Give yourself time and tenderness.", "health"),
    OracleCard("oracle_07", "L'Intuition", "Intuition", 7,
               ("intuition", "voix intérieure", "clairvoyance", "sixième sens"),
               ("intuition", "inner voice", "clairvoyance", "sixth sense"),
               "Votre intuition vous guide. Faites confiance aux signaux subtils.",
               "Your intuition guides you. Trust the subtle signals.", "spirituality"),
    OracleCard("oracle_08", "Le Courage", "Courage", 8,
               ("bravoure", "force intérieure", "audace", "dépassement de soi"),
               ("bravery", "inner strength", "boldness", "self-surpassing"),
               "Le courage est en vous. Avancez malgré les peurs.",
               "Courage is within you. Move forward despite fears.", "transformation"),
    OracleCard("oracle_09", "La Clarté", "Clarity", 9,
               ("clarté mentale", "vérité", "discernement", "révélation"),
               ("mental clarity", "truth", "discernment", "revelation"),
               "La clarté arrive. La vérité se révèle en temps voulu.",
               "Clarity is coming. Truth reveals itself in due time.", "spirituality"),
    OracleCard("oracle_10", "La Gratitude", "Gratitude", 10,
               ("gratitude", "appréciation", "perspective positive", "bénédictions"),
               ("gratitude", "appreciation", "positive perspective", "blessings"),
               "La gratitude multiplie les bénédictions. Comptez vos richesses.",
               "Gratitude multiplies blessings. Count your riches.", "prosperity"),
    OracleCard("oracle_11", "Le Nouveau Départ", "New Beginning", 11,
               ("nouveau départ", "fraîcheur", "opportunité", "renouveau"),
               ("new start", "freshness", "opportunity", "renewal"),
               "Un nouveau chapitre s'ouvre. Embrassez ce renouveau avec enthousiasme.",
               "A new chapter opens. Embrace this renewal with enthusiasm.", "journey"),
    OracleCard("oracle_12", "La Connexion", "Connection", 12,
               ("connexion", "relations", "appartenance", "unité"),
               ("connection", "relationships", "belonging", "unity"),
               "Vous n'êtes jamais seul(e). Les connections importantes renforcent votre chemin.",
               "You are never alone. Important connections strengthen your path.", "love"),
    OracleCard("oracle_13", "La Lâcher Prise", "Release", 13,
               ("libération", "pardon", "détachement", "légèreté"),
               ("liberation", "forgiveness", "detachment", "lightness"),
               "Il est temps de lâcher prise. La libération vous apporte une légèreté nouvelle.",
               "It is time to let go. Liberation brings you new lightness.", "transformation"),
    OracleCard("oracle_14", "Le Soutien Divin", "Divine Support", 14,
               ("soutien céleste", "guides", "anges", "protection divine"),
               ("celestial support", "guides", "angels", "divine protection"),
               "Vous êtes entouré(e) de soutien divin. Demandez et vous recevrez.",
               "You are surrounded by divine support. Ask and you shall receive.", "spirituality"),
    OracleCard("oracle_15", "La Créativité", "Creativity", 15,
               ("créativité", "expression", "inspiration", "art"),
               ("creativity", "expression", "inspiration", "art"),
               "Votre créativité est un don précieux. Exprimez-vous sans retenue.",
               "Your creativity is a precious gift. Express yourself freely.", "creativity"),
    OracleCard("oracle_16", "La Sagesse", "Wisdom", 16,
               ("sagesse ancestrale", "leçons de vie", "maturité", "discernement"),
               ("ancestral wisdom", "life lessons", "maturity", "discernment"),
               "La sagesse vient de l'expérience. Chaque épreuve contient une leçon précieuse.",
               "Wisdom comes from experience. Every trial contains a precious lesson.", "spirituality"),
    OracleCard("oracle_17", "L'Espoir", "Hope", 17,
               ("espoir", "optimisme", "lumière au bout du tunnel", "renouveau"),
               ("hope", "optimism", "light at end of tunnel", "renewal"),
               "L'espoir est toujours présent. La lumière brille même dans l'obscurité.",
               "Hope is always present. Light shines even in darkness.", "happiness"),
    OracleCard("oracle_18", "Le Détachement", "Detachment", 18,
               ("détachement", "perspective", "non-attachement", "liberté intérieure"),
               ("detachment", "perspective", "non-attachment", "inner freedom"),
               "Le détachement ouvre à une perspective plus large. Observez sans jugement.",
               "Detachment opens a wider perspective. Observe without judgment.", "spirituality"),
    OracleCard("oracle_19", "L'Authenticité", "Authenticity", 19,
               ("authenticité", "vérité personnelle", "intégrité", "soi réel"),
               ("authenticity", "personal truth", "integrity", "true self"),
               "Soyez authentique. Votre vrai visage est votre plus grande force.",
               "Be authentic. Your true face is your greatest strength.", "identity"),
    OracleCard("oracle_20", "La Patience", "Patience", 20,
               ("patience", "timing divin", "attente sereine", "juste moment"),
               ("patience", "divine timing", "serene waiting", "right moment"),
               "La patience porte ses fruits. Le bon moment viendra.",
               "Patience bears fruit. The right moment will come.", "endurance"),
    OracleCard("oracle_21", "L'Équilibre", "Balance", 21,
               ("équilibre", "harmonie des contraires", "yin yang", "centre"),
               ("balance", "harmony of opposites", "yin yang", "center"),
               "Cherchez l'équilibre entre tous les aspects de votre vie.",
               "Seek balance between all aspects of your life.", "spirituality"),
    OracleCard("oracle_22", "La Famille", "Family", 22,
               ("famille", "ancêtres", "racines", "appartenance"),
               ("family", "ancestors", "roots", "belonging"),
               "Votre famille — choisie ou biologique — est votre fondation.",
               "Your family — chosen or biological — is your foundation.", "family"),
    OracleCard("oracle_23", "L'Illumination", "Illumination", 23,
               ("éveil spirituel", "illumination", "conscience élargie", "révélation"),
               ("spiritual awakening", "illumination", "expanded consciousness", "revelation"),
               "Un éveil est en cours. La lumière de la conscience transforme tout.",
               "An awakening is underway. The light of consciousness transforms everything.", "spirituality"),
    OracleCard("oracle_24", "La Passion", "Passion", 24,
               ("passion", "enthousiasme", "feu intérieur", "élan vital"),
               ("passion", "enthusiasm", "inner fire", "vital impulse"),
               "Suivez votre passion. Elle vous mène là où vous devez aller.",
               "Follow your passion. It leads you where you need to go.", "creativity"),
    OracleCard("oracle_25", "Le Mouvement", "Movement", 25,
               ("action", "mouvement", "progression", "dynamisme"),
               ("action", "movement", "progression", "dynamism"),
               "Mettez-vous en mouvement. L'action crée les opportunités.",
               "Set yourself in motion. Action creates opportunities.", "journey"),
    OracleCard("oracle_26", "La Résilience", "Resilience", 26,
               ("résilience", "force face à l'adversité", "rebondir", "endurance"),
               ("resilience", "strength in adversity", "bounce back", "endurance"),
               "Vous êtes plus fort(e) que vous ne le pensez. La résilience est votre nature.",
               "You are stronger than you think. Resilience is your nature.", "endurance"),
    OracleCard("oracle_27", "L'Harmonie", "Harmony", 27,
               ("harmonie", "coexistence pacifique", "accord", "consonance"),
               ("harmony", "peaceful coexistence", "accord", "consonance"),
               "L'harmonie est possible dans toutes vos relations. Cherchez le terrain commun.",
               "Harmony is possible in all your relationships. Seek common ground.", "love"),
    OracleCard("oracle_28", "La Manifestation", "Manifestation", 28,
               ("manifestation", "création consciente", "visualisation", "co-création"),
               ("manifestation", "conscious creation", "visualization", "co-creation"),
               "Vos pensées créent votre réalité. Focalisez sur ce que vous souhaitez attirer.",
               "Your thoughts create your reality. Focus on what you wish to attract.", "prosperity"),
    OracleCard("oracle_29", "Le Service", "Service", 29,
               ("service", "don de soi", "contribution", "vocation"),
               ("service", "giving", "contribution", "vocation"),
               "Servir les autres est une voie vers l'accomplissement. Votre contribution compte.",
               "Serving others is a path to fulfillment. Your contribution matters.", "community"),
    OracleCard("oracle_30", "L'Intégration", "Integration", 30,
               ("intégration", "acceptation des ombres", "totalité", "wholeness"),
               ("integration", "shadow acceptance", "totality", "wholeness"),
               "Intégrez toutes les parties de vous-même. La totalité vous rend entier(e).",
               "Integrate all parts of yourself. Wholeness makes you complete.", "transformation"),
    OracleCard("oracle_31", "La Protection", "Protection", 31,
               ("protection", "sécurité", "bouclier d'énergie", "frontières saines"),
               ("protection", "safety", "energy shield", "healthy boundaries"),
               "Vous êtes protégé(e). Posez des frontières saines et faites confiance.",
               "You are protected. Set healthy boundaries and trust.", "protection"),
    OracleCard("oracle_32", "La Célébration", "Celebration", 32,
               ("célébration", "joie", "reconnaissance des succès", "gratitude active"),
               ("celebration", "joy", "acknowledging success", "active gratitude"),
               "Célébrez vos victoires, petites ou grandes. La joie attire la joie.",
               "Celebrate your victories, small or large. Joy attracts joy.", "happiness"),
    OracleCard("oracle_33", "Le Miracle", "Miracle", 33,
               ("miracle", "synchronicité", "grâce divine", "événement inattendu"),
               ("miracle", "synchronicity", "divine grace", "unexpected event"),
               "Des miracles sont possibles. Ouvrez-vous à l'inattendu et à la grâce.",
               "Miracles are possible. Open yourself to the unexpected and to grace.", "spirituality"),
    OracleCard("oracle_34", "La Vérité", "Truth", 34,
               ("vérité", "honnêteté", "transparence", "authenticité"),
               ("truth", "honesty", "transparency", "authenticity"),
               "La vérité libère. Soyez honnête envers vous-même et les autres.",
               "Truth liberates. Be honest with yourself and others.", "identity"),
    OracleCard("oracle_35", "L'Évolution", "Evolution", 35,
               ("évolution", "croissance spirituelle", "expansion", "progrès de l'âme"),
               ("evolution", "spiritual growth", "expansion", "soul progress"),
               "Vous êtes en constante évolution. Chaque expérience vous fait avancer.",
               "You are in constant evolution. Every experience moves you forward.", "transformation"),
    OracleCard("oracle_36", "Le Repos", "Rest", 36,
               ("repos", "ressourcement", "sommeil", "récupération"),
               ("rest", "restoration", "sleep", "recovery"),
               "Le repos est sacré. Permettez-vous de vous ressourcer pleinement.",
               "Rest is sacred. Allow yourself to fully restore.", "health"),
    OracleCard("oracle_37", "L'Autonomie", "Autonomy", 37,
               ("autonomie", "indépendance", "confiance en soi", "autodétermination"),
               ("autonomy", "independence", "self-confidence", "self-determination"),
               "Vous êtes capable. Faites confiance à votre propre jugement.",
               "You are capable. Trust your own judgment.", "identity"),
    OracleCard("oracle_38", "La Compassion", "Compassion", 38,
               ("compassion", "empathie", "bienveillance", "compréhension"),
               ("compassion", "empathy", "kindness", "understanding"),
               "La compassion commence par soi-même. Soyez doux(ce) avec vous.",
               "Compassion starts with oneself. Be gentle with yourself.", "love"),
    OracleCard("oracle_39", "La Vision", "Vision", 39,
               ("vision", "clarté de la direction", "objectifs", "perspective à long terme"),
               ("vision", "directional clarity", "goals", "long-term perspective"),
               "Clarifiez votre vision. Où souhaitez-vous être dans un an, cinq ans ?",
               "Clarify your vision. Where do you want to be in one year, five years?", "journey"),
    OracleCard("oracle_40", "Le Lien", "Bond", 40,
               ("lien", "attachement sain", "relation profonde", "âme sœur"),
               ("bond", "healthy attachment", "deep relationship", "soulmate"),
               "Des liens profonds existent dans votre vie. Chérissez-les.",
               "Deep bonds exist in your life. Cherish them.", "love"),
    OracleCard("oracle_41", "La Magie", "Magic", 41,
               ("magie", "synchronicité", "enchantement", "merveille"),
               ("magic", "synchronicity", "enchantment", "wonder"),
               "La magie est présente dans le quotidien. Ouvrez les yeux sur les coïncidences.",
               "Magic is present in the everyday. Open your eyes to coincidences.", "spirituality"),
    OracleCard("oracle_42", "Le Foyer", "Home", 42,
               ("foyer", "sécurité intérieure", "enracinement", "sanctuaire"),
               ("home", "inner security", "rootedness", "sanctuary"),
               "Votre foyer intérieur est votre refuge. Créez un espace de paix.",
               "Your inner home is your refuge. Create a space of peace.", "family"),
    OracleCard("oracle_43", "L'Ouverture", "Openness", 43,
               ("ouverture", "réceptivité", "curiosité", "absence de jugement"),
               ("openness", "receptivity", "curiosity", "non-judgment"),
               "Restez ouvert(e) aux possibilités. L'Univers a plus à offrir que vous n'imaginez.",
               "Stay open to possibilities. The Universe has more to offer than you imagine.", "journey"),
    OracleCard("oracle_44", "L'Accomplissement", "Fulfillment", 44,
               ("accomplissement", "plénitude", "mission accomplie", "satisfaction profonde"),
               ("fulfillment", "wholeness", "mission accomplished", "deep satisfaction"),
               "Vous avez accompli quelque chose de précieux. Reconnaissez votre chemin parcouru.",
               "You have accomplished something precious. Acknowledge your journey so far.", "prosperity"),
]


# ─── Lenormand deck (36 cards) ───────────────────────────────────────────────

@dataclass(frozen=True)
class LenormandCard:
    card_id: str
    number: int
    name_fr: str
    name_en: str
    symbol: str
    keywords_fr: tuple[str, ...]
    keywords_en: tuple[str, ...]
    meaning_fr: str
    meaning_en: str
    # Key combinations (with other card numbers)
    key_combinations: dict[int, str] = field(default_factory=dict)


LENORMAND_DECK: list[LenormandCard] = [
    LenormandCard("len_01", 1, "Le Cavalier", "The Rider", "🏇",
                  ("nouvelles", "vitesse", "arrivée", "mouvement"),
                  ("news", "speed", "arrival", "movement"),
                  "Des nouvelles arrivent rapidement. Un message ou une visite imminente.",
                  "News arrives quickly. A message or visit is imminent.",
                  {7: "Nouvelles d'un serpent — tromperie possible", 31: "Nouvelles officielles importantes"}),
    LenormandCard("len_02", 2, "Le Trèfle", "The Clover", "🍀",
                  ("chance", "petite fortune", "optimisme", "hasard favorable"),
                  ("luck", "small fortune", "optimism", "favorable chance"),
                  "Petite chance et opportunité spontanée. Un coup de pouce du destin.",
                  "Small luck and spontaneous opportunity. A nudge from destiny.",
                  {11: "Chance soudaine", 25: "Chance en amour"}),
    LenormandCard("len_03", 3, "Le Navire", "The Ship", "⛵",
                  ("voyage", "mouvement", "commerce", "désir", "lointain"),
                  ("travel", "movement", "commerce", "desire", "distant"),
                  "Un voyage ou un désir fort vers l'ailleurs. Commerce et échanges.",
                  "A journey or strong desire toward the elsewhere. Commerce and exchanges.",
                  {4: "Voyage en maison", 6: "Nuages sur le voyage"}),
    LenormandCard("len_04", 4, "La Maison", "The House", "🏠",
                  ("maison", "famille", "sécurité", "tradition", "foyer"),
                  ("house", "family", "security", "tradition", "home"),
                  "La maison, la famille et la sécurité. Un foyer stable et protecteur.",
                  "House, family and security. A stable, protective home.",
                  {11: "Changement de domicile", 19: "Réunion de famille"}),
    LenormandCard("len_05", 5, "L'Arbre", "The Tree", "🌳",
                  ("santé", "croissance", "lenteur", "racines", "longévité"),
                  ("health", "growth", "slowness", "roots", "longevity"),
                  "La santé et les racines. Croissance lente mais solide. Longévité.",
                  "Health and roots. Slow but solid growth. Longevity.",
                  {6: "Maladie", 35: "Ancêtres et karma"}),
    LenormandCard("len_06", 6, "Les Nuages", "The Clouds", "☁️",
                  ("confusion", "incertitude", "doute", "obstacles cachés"),
                  ("confusion", "uncertainty", "doubt", "hidden obstacles"),
                  "Confusion et incertitude. Des obstacles cachés assombrissent la situation.",
                  "Confusion and uncertainty. Hidden obstacles cloud the situation.",
                  {1: "Messages confus", 19: "Réunion difficile"}),
    LenormandCard("len_07", 7, "Le Serpent", "The Snake", "🐍",
                  ("tromperie", "sagesse", "femme influente", "désir", "tentation"),
                  ("deception", "wisdom", "influential woman", "desire", "temptation"),
                  "Prudence face à la tromperie. Peut aussi symboliser une femme sage et influente.",
                  "Caution regarding deception. Can also symbolize a wise and influential woman.",
                  {11: "Rupture par tromperie", 30: "Femme au jugement"}),
    LenormandCard("len_08", 8, "Le Cercueil", "The Coffin", "⚰️",
                  ("fin", "transformation", "changement radical", "deuil"),
                  ("ending", "transformation", "radical change", "grief"),
                  "Une fin, mais aussi une transformation nécessaire. Ce qui se termine laisse place au nouveau.",
                  "An ending, but also a necessary transformation. What ends makes room for the new.",
                  {5: "Maladie grave", 13: "Fin d'un enfant ou projet"}),
    LenormandCard("len_09", 9, "Les Fleurs", "The Bouquet", "💐",
                  ("joie", "cadeau", "invitation", "beauté", "bonheur"),
                  ("joy", "gift", "invitation", "beauty", "happiness"),
                  "Joie, cadeaux et bonheur. Une invitation ou une belle surprise vous attend.",
                  "Joy, gifts and happiness. An invitation or beautiful surprise awaits.",
                  {25: "Coup de foudre", 6: "Joie assombrie"}),
    LenormandCard("len_10", 10, "La Faux", "The Scythe", "⚔️",
                  ("décision", "danger", "rupture soudaine", "récolte", "coupure"),
                  ("decision", "danger", "sudden break", "harvest", "cut"),
                  "Une décision tranchante. Rupture soudaine ou accident. Ce qui est coupé ne revient pas.",
                  "A sharp decision. Sudden break or accident. What is cut does not return.",
                  {6: "Danger imminent", 22: "Opération chirurgicale"}),
    LenormandCard("len_11", 11, "Le Fouet", "The Whip", "🪵",
                  ("conflit", "discussion", "répétition", "punishment", "sport"),
                  ("conflict", "discussion", "repetition", "punishment", "sport"),
                  "Conflits répétés et discussions animées. Des tensions à gérer.",
                  "Repeated conflicts and animated discussions. Tensions to manage.",
                  {24: "Débats intellectuels", 2: "Coup de chance après conflit"}),
    LenormandCard("len_12", 12, "Les Oiseaux", "The Birds", "🐦",
                  ("communication", "nouvelles", "anxiété", "couple âgé", "bavardage"),
                  ("communication", "news", "anxiety", "older couple", "gossip"),
                  "Communications actives, ragots et bavardages. Attention à l'anxiété.",
                  "Active communications, gossip and chatter. Beware of anxiety.",
                  {25: "Mariage ou couple", 19: "Appel téléphonique familial"}),
    LenormandCard("len_13", 13, "L'Enfant", "The Child", "👶",
                  ("nouveauté", "enfant", "innocence", "début", "naïveté"),
                  ("newness", "child", "innocence", "beginning", "naivety"),
                  "Un enfant ou un nouveau départ innocent. Fraîcheur et petits pas.",
                  "A child or innocent new beginning. Freshness and small steps.",
                  {29: "Faire une dame — rencontrer quelqu'un", 6: "Enfant malade"}),
    LenormandCard("len_14", 14, "Le Renard", "The Fox", "🦊",
                  ("ruse", "travail", "méfiance", "intelligence pratique", "discernement"),
                  ("cunning", "work", "mistrust", "practical intelligence", "discernment"),
                  "Intelligence pratique et ruse. Méfiez-vous des apparences au travail.",
                  "Practical intelligence and cunning. Beware of appearances at work.",
                  {6: "Mensonges au travail", 22: "Maladresse"}),
    LenormandCard("len_15", 15, "L'Ours", "The Bear", "🐻",
                  ("force", "protection", "figure d'autorité", "finances", "abondance"),
                  ("strength", "protection", "authority figure", "finances", "abundance"),
                  "Force, protection et abondance financière. Une figure d'autorité bienveillante.",
                  "Strength, protection and financial abundance. A benevolent authority figure.",
                  {12: "Patron influent", 32: "Financement important"}),
    LenormandCard("len_16", 16, "Les Étoiles", "The Stars", "⭐",
                  ("espoir", "guidance divine", "succès", "inspiration", "clarté"),
                  ("hope", "divine guidance", "success", "inspiration", "clarity"),
                  "Espoir et guidance divine. Les étoiles vous guident vers le succès.",
                  "Hope and divine guidance. The stars guide you toward success.",
                  {5: "Santé florissante", 24: "Succès intellectuel"}),
    LenormandCard("len_17", 17, "La Cigogne", "The Stork", "🦩",
                  ("changement", "retour", "mouvement positif", "naissance", "amélioration"),
                  ("change", "return", "positive movement", "birth", "improvement"),
                  "Changement positif en cours. Un retour ou une renaissance favorable.",
                  "Positive change underway. A favorable return or rebirth.",
                  {4: "Déménagement", 13: "Grossesse"}),
    LenormandCard("len_18", 18, "Le Chien", "The Dog", "🐕",
                  ("amitié", "loyauté", "soutien", "fidélité", "confiance"),
                  ("friendship", "loyalty", "support", "faithfulness", "trust"),
                  "Amitié loyale et soutien fidèle. Un ami de confiance est présent.",
                  "Loyal friendship and faithful support. A trusted friend is present.",
                  {14: "Faux ami", 25: "Relation amoureuse fidèle"}),
    LenormandCard("len_19", 19, "La Tour", "The Tower", "🏰",
                  ("institution", "isolation", "ambition", "gouvernement", "grande structure"),
                  ("institution", "isolation", "ambition", "government", "large structure"),
                  "Institutions, ambition et parfois isolement. Une grande structure dans votre vie.",
                  "Institutions, ambition and sometimes isolation. A large structure in your life.",
                  {22: "Chirurgie ou hôpital", 31: "Administration"}),
    LenormandCard("len_20", 20, "Le Jardin", "The Garden", "🌿",
                  ("vie sociale", "rencontres", "public", "événement", "communauté"),
                  ("social life", "meetings", "public", "event", "community"),
                  "Vie sociale active et rencontres importantes. Événements publics.",
                  "Active social life and important meetings. Public events.",
                  {25: "Rencontre amoureuse", 31: "Réunion officielle"}),
    LenormandCard("len_21", 21, "La Montagne", "The Mountain", "⛰️",
                  ("obstacle", "défi", "blocage", "ennemi", "difficulté persistante"),
                  ("obstacle", "challenge", "blockage", "enemy", "persistent difficulty"),
                  "Un obstacle majeur sur votre chemin. Patience et persévérance requises.",
                  "A major obstacle on your path. Patience and perseverance required.",
                  {5: "Maladie chronique", 6: "Problème très difficile"}),
    LenormandCard("len_22", 22, "Les Chemins", "The Crossroads", "🛤️",
                  ("choix", "décision", "alternatives", "bifurcation", "destin"),
                  ("choice", "decision", "alternatives", "fork", "destiny"),
                  "Un choix important vous attend. Quelle direction prendre ?",
                  "An important choice awaits you. Which direction to take?",
                  {14: "Choix professionnel", 24: "Choix intellectuel"}),
    LenormandCard("len_23", 23, "Les Souris", "The Mice", "🐭",
                  ("perte", "anxiété", "stress", "vol", "diminution"),
                  ("loss", "anxiety", "stress", "theft", "diminishment"),
                  "Des petites pertes et du stress s'accumulent. Attention aux vols et aux soucis.",
                  "Small losses and stress accumulate. Beware of theft and worries.",
                  {15: "Pertes financières", 4: "Problèmes de maison"}),
    LenormandCard("len_24", 24, "Le Cœur", "The Heart", "❤️",
                  ("amour romantique", "sentiments", "passion", "désir", "générosité"),
                  ("romantic love", "feelings", "passion", "desire", "generosity"),
                  "L'amour romantique et les sentiments profonds. La générosité du cœur.",
                  "Romantic love and deep feelings. The generosity of the heart.",
                  {25: "Relation sérieuse", 8: "Fin d'une relation"}),
    LenormandCard("len_25", 25, "L'Anneau", "The Ring", "💍",
                  ("engagement", "contrat", "mariage", "cycle", "promesse"),
                  ("commitment", "contract", "marriage", "cycle", "promise"),
                  "Engagement, contrat ou mariage. Une promesse durable.",
                  "Commitment, contract or marriage. A lasting promise.",
                  {24: "Mariage ou relation sérieuse", 8: "Rupture d'engagement"}),
    LenormandCard("len_26", 26, "Le Livre", "The Book", "📚",
                  ("secret", "savoir", "mystère", "éducation", "recherche"),
                  ("secret", "knowledge", "mystery", "education", "research"),
                  "Secrets, savoir et mystères. Une recherche ou une formation importante.",
                  "Secrets, knowledge and mysteries. An important search or training.",
                  {14: "Secret au travail", 7: "Secret dangereux"}),
    LenormandCard("len_27", 27, "La Lettre", "The Letter", "✉️",
                  ("message écrit", "documents", "communication officielle", "e-mail"),
                  ("written message", "documents", "official communication", "email"),
                  "Un message ou document important arrive. Communication officielle.",
                  "An important message or document arrives. Official communication.",
                  {31: "Document officiel", 6: "Message ambigu"}),
    LenormandCard("len_28", 28, "L'Homme", "The Man", "👨",
                  ("homme", "figure masculine", "client", "père", "partenaire masculin"),
                  ("man", "male figure", "client", "father", "male partner"),
                  "Une figure masculine importante dans votre vie ou vous-même si vous êtes un homme.",
                  "An important male figure in your life, or yourself if you are a man.",
                  {24: "Partenaire amoureux masculin", 14: "Homme rusé"}),
    LenormandCard("len_29", 29, "La Femme", "The Woman", "👩",
                  ("femme", "figure féminine", "cliente", "mère", "partenaire féminine"),
                  ("woman", "female figure", "client", "mother", "female partner"),
                  "Une figure féminine importante dans votre vie ou vous-même si vous êtes une femme.",
                  "An important female figure in your life, or yourself if you are a woman.",
                  {24: "Partenaire amoureuse féminine", 7: "Femme trompeuse"}),
    LenormandCard("len_30", 30, "Les Lys", "The Lily", "🌹",
                  ("plaisir", "maturité", "sensualité", "paix", "harmonie morale"),
                  ("pleasure", "maturity", "sensuality", "peace", "moral harmony"),
                  "Plaisir sensuel, maturité et paix intérieure. Harmonie dans les relations.",
                  "Sensual pleasure, maturity and inner peace. Harmony in relationships.",
                  {25: "Relation épanouie", 8: "Fin de période heureuse"}),
    LenormandCard("len_31", 31, "Le Soleil", "The Sun", "☀️",
                  ("succès", "énergie", "bonheur", "chaleur", "vitalité"),
                  ("success", "energy", "happiness", "warmth", "vitality"),
                  "Succès, énergie et bonheur. Une période lumineuse et victorieuse.",
                  "Success, energy and happiness. A bright and victorious period.",
                  {2: "Chance extraordinaire", 21: "Surmonter les obstacles"}),
    LenormandCard("len_32", 32, "La Lune", "The Moon", "🌙",
                  ("intuition", "émotions", "reconnaissance", "rêves", "subconscient"),
                  ("intuition", "emotions", "recognition", "dreams", "subconscious"),
                  "Intuition forte et reconnaissance sociale. Les rêves ont des messages.",
                  "Strong intuition and social recognition. Dreams carry messages.",
                  {16: "Guidance dans les rêves", 7: "Tromperie émotionnelle"}),
    LenormandCard("len_33", 33, "La Clé", "The Key", "🗝️",
                  ("solution", "révélation", "succès certain", "ouverture", "karma"),
                  ("solution", "revelation", "certain success", "opening", "karma"),
                  "La solution est trouvée. Une ouverture ou révélation clé se présente.",
                  "The solution is found. A key opening or revelation presents itself.",
                  {8: "Transformation karmique", 27: "Document clé"}),
    LenormandCard("len_34", 34, "Le Poisson", "The Fish", "🐟",
                  ("argent", "commerce", "abondance", "profondeur", "indépendance"),
                  ("money", "commerce", "abundance", "depth", "independence"),
                  "Argent, commerce et abondance. L'indépendance financière est possible.",
                  "Money, commerce and abundance. Financial independence is possible.",
                  {15: "Grande richesse", 8: "Pertes financières importantes"}),
    LenormandCard("len_35", 35, "L'Ancre", "The Anchor", "⚓",
                  ("stabilité", "travail durable", "persévérance", "sécurité", "obstination"),
                  ("stability", "lasting work", "perseverance", "security", "obstination"),
                  "Stabilité et sécurité à long terme. Le travail durable porte ses fruits.",
                  "Stability and long-term security. Lasting work bears fruit.",
                  {4: "Sécurité du foyer", 31: "Succès professionnel stable"}),
    LenormandCard("len_36", 36, "La Croix", "The Cross", "✝️",
                  ("fardeau", "destin", "karma", "épreuve spirituelle", "sacrifice"),
                  ("burden", "fate", "karma", "spiritual trial", "sacrifice"),
                  "Un fardeau karmique ou une épreuve spirituelle. Acceptation nécessaire.",
                  "A karmic burden or spiritual trial. Acceptance necessary.",
                  {33: "Destin et solution", 5: "Épreuve de santé karmique"}),
]


LENORMAND_BY_ID: dict[str, LenormandCard] = {c.card_id: c for c in LENORMAND_DECK}
ORACLE_BY_ID: dict[str, OracleCard] = {c.card_id: c for c in ORACLE_GENERIC}

# ─── Strands tool ─────────────────────────────────────────────────────────────

@tool
def draw_oracle(
    deck_type: str = "oracle_generic",
    count: int = 3,
    question: str = "",
    language: str = "fr",
) -> str:
    """Effectue un tirage de cartes oracle avec un générateur sécurisé (CSPRNG).

    Deux decks disponibles :
    - "oracle_generic" : Oracle spirituel générique de 44 cartes (conseils, guidance)
    - "lenormand" : 36 cartes Lenormand classiques avec significations de combinaisons

    Args:
        deck_type: Type de deck oracle — "oracle_generic" ou "lenormand". Défaut: "oracle_generic".
        count: Nombre de cartes à tirer — 1 à 5. Défaut: 3.
        question: Question ou intention optionnelle du consultant.
        language: Langue des interprétations — "fr", "en" ou "es". Défaut: "fr".

    Returns:
        JSON string avec les cartes tirées et leurs interprétations.
    """
    try:
        lang = language.lower()[:2]
        if lang not in ("fr", "en", "es"):
            lang = "fr"

        deck_type_clean = deck_type.strip().lower()
        if deck_type_clean not in ("oracle_generic", "lenormand"):
            return json.dumps({
                "error": "Deck oracle invalide. Options: 'oracle_generic', 'lenormand'",
            }, ensure_ascii=False)

        count = max(1, min(count, 5))

        if deck_type_clean == "oracle_generic":
            deck = ORACLE_GENERIC
            deck_name = {"fr": "Oracle Guidance", "en": "Guidance Oracle", "es": "Oráculo Guía"}
        else:
            deck = LENORMAND_DECK  # type: ignore[assignment]
            deck_name = {"fr": "Tarot Lenormand", "en": "Lenormand Cards", "es": "Cartas Lenormand"}

        drawn = _csprng.sample(deck, k=count)

        position_names = [
            {"fr": "1er message", "en": "1st message", "es": "1er mensaje"},
            {"fr": "2e message", "en": "2nd message", "es": "2do mensaje"},
            {"fr": "3e message", "en": "3rd message", "es": "3er mensaje"},
            {"fr": "4e message", "en": "4th message", "es": "4to mensaje"},
            {"fr": "5e message", "en": "5th message", "es": "5to mensaje"},
        ]
        if count == 3:
            position_names = [
                {"fr": "Passé / Contexte", "en": "Past / Context", "es": "Pasado / Contexto"},
                {"fr": "Présent / Situation", "en": "Present / Situation", "es": "Presente / Situación"},
                {"fr": "Futur / Conseil", "en": "Future / Advice", "es": "Futuro / Consejo"},
            ]

        cards_result = []
        for i, card in enumerate(drawn):
            pos = position_names[i] if i < len(position_names) else position_names[-1]

            if deck_type_clean == "oracle_generic":
                c = card  # OracleCard
                card_data = {
                    "position_index": i,
                    "position_name": pos.get(lang, pos["fr"]),
                    "card_id": c.card_id,
                    "number": c.number,
                    "name": c.name_fr if lang != "en" else c.name_en,
                    "name_fr": c.name_fr,
                    "name_en": c.name_en,
                    "keywords": list(c.keywords_fr if lang != "en" else c.keywords_en),
                    "message": c.message_fr if lang != "en" else c.message_en,
                    "domain": c.domain,
                    "deck": "oracle_generic",
                }
            else:
                c = card  # LenormandCard
                # Find combinations with other drawn cards
                other_numbers = [other.number for other in drawn if other.card_id != c.card_id]
                combinations = [
                    {"with_card": n, "meaning": c.key_combinations[n]}
                    for n in other_numbers
                    if n in c.key_combinations
                ]
                card_data = {
                    "position_index": i,
                    "position_name": pos.get(lang, pos["fr"]),
                    "card_id": c.card_id,
                    "number": c.number,
                    "symbol": c.symbol,
                    "name": c.name_fr if lang != "en" else c.name_en,
                    "name_fr": c.name_fr,
                    "name_en": c.name_en,
                    "keywords": list(c.keywords_fr if lang != "en" else c.keywords_en),
                    "meaning": c.meaning_fr if lang != "en" else c.meaning_en,
                    "key_combinations": combinations,
                    "deck": "lenormand",
                }

            cards_result.append(card_data)

        result = {
            "tirage": {
                "deck_type": deck_type_clean,
                "deck_name": deck_name.get(lang, deck_name["fr"]),
                "count": count,
                "question": question or None,
                "language": lang,
            },
            "cards": cards_result,
            "guide": _build_oracle_guide(cards_result, deck_type_clean, lang),
        }

        logger.info("Drew %d %s oracle cards (lang=%s)", count, deck_type_clean, lang)
        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        logger.exception("Oracle draw error")
        return json.dumps({"error": f"Oracle draw error: {str(e)}"}, ensure_ascii=False)


def _build_oracle_guide(cards: list[dict], deck_type: str, lang: str) -> dict:
    """Build interpretation guidance for the agent."""
    domains = [c.get("domain", "") for c in cards if c.get("domain")]
    domain_count: dict[str, int] = {}
    for d in domains:
        domain_count[d] = domain_count.get(d, 0) + 1
    top_domains = sorted(domain_count.items(), key=lambda x: x[1], reverse=True)

    all_keywords = list(dict.fromkeys(kw for c in cards for kw in c.get("keywords", [])[:2]))[:8]

    if deck_type == "lenormand":
        has_combinations = any(c.get("key_combinations") for c in cards)
        note_fr = "Les combinaisons Lenormand renforcent ou modifient les significations individuelles."
        note_en = "Lenormand combinations strengthen or modify individual meanings."
    else:
        note_fr = "Chaque carte apporte un message spécifique à intégrer dans votre situation."
        note_en = "Each card brings a specific message to integrate into your situation."

    return {
        "dominant_themes": [d for d, _ in top_domains[:3]],
        "all_keywords": all_keywords,
        "note": note_fr if lang != "en" else note_en,
    }
