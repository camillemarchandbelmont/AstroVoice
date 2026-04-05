"""Generate the corpus Markdown files for the AstroVoice Knowledge Base.

Run once to create all corpus files:
    python -m app.knowledge.generate_corpus
"""

from pathlib import Path

CORPUS_DIR = Path(__file__).parent / "corpus"


def _write(subdir: str, filename: str, content: str):
    path = CORPUS_DIR / subdir / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")


def _fm(discipline, subdiscipline, domain="general", tone="interpretive"):
    return f"""---
discipline: {discipline}
subdiscipline: {subdiscipline}
domain: {domain}
language: fr
tone: {tone}
source: corpus_v1
---"""


def generate_signs():
    signs = [
        ("aries", "Bélier", "Feu", "Cardinal", "Mars", "21 mars – 19 avril",
         "Courage, énergie pionnière, impulsivité, leadership naturel",
         "Premier signe du zodiaque, l'élan vital et la conquête. Énergie brute, courage et volonté d'agir.",
         "Passionné et direct. Aime la conquête.", "Leadership, entrepreneuriat, sport.",
         "Tête, migraines."),
        ("taurus", "Taureau", "Terre", "Fixe", "Vénus", "20 avril – 20 mai",
         "Stabilité, sensualité, persévérance, possessivité",
         "Ancré dans la matière et les plaisirs sensoriels. Patience, détermination et ténacité.",
         "Fidèle et sensuel. Cherche la sécurité émotionnelle.", "Finance, immobilier, gastronomie, art.",
         "Gorge, cou, thyroïde."),
        ("gemini", "Gémeaux", "Air", "Mutable", "Mercure", "21 mai – 20 juin",
         "Communication, curiosité, adaptabilité, dualité",
         "Dualité, communication et échange d'idées. Intelligence vive et curiosité insatiable.",
         "Stimulation intellectuelle essentielle. La conversation est son aphrodisiaque.", "Journalisme, enseignement, commerce, médias.",
         "Mains, bras, poumons, système nerveux."),
        ("cancer", "Cancer", "Eau", "Cardinal", "Lune", "21 juin – 22 juillet",
         "Sensibilité, intuition, protection, nostalgie",
         "Gardien du foyer, de la mémoire et des émotions profondes. Sensibilité et intuition maternelle.",
         "Cherche la fusion émotionnelle et un cocon intime.", "Santé, enfance, immobilier, psychologie.",
         "Estomac, poitrine, système digestif."),
        ("leo", "Lion", "Feu", "Fixe", "Soleil", "23 juillet – 22 août",
         "Charisme, générosité, fierté, créativité",
         "Roi du zodiaque. Créativité, générosité et rayonnement personnel. Lumière et chaleur.",
         "Passionné et romantique. Aime grand, a besoin d'être admiré.", "Spectacle, management, politique, luxe.",
         "Cœur, dos, colonne vertébrale."),
        ("virgo", "Vierge", "Terre", "Mutable", "Mercure", "23 août – 22 septembre",
         "Analyse, perfectionnisme, service, humilité",
         "Analyse, service et perfection dans les détails. Intelligence pratique et discernement.",
         "Exprime son amour par des actes concrets de service.", "Santé, comptabilité, recherche, nutrition.",
         "Intestins, système digestif, système nerveux."),
        ("libra", "Balance", "Air", "Cardinal", "Vénus", "23 septembre – 22 octobre",
         "Harmonie, diplomatie, esthétisme, indécision",
         "Équilibre, justice et harmonie dans les relations. Diplomatie et besoin de partenariat.",
         "Vit pour le couple. Romantique et cherche l'âme sœur.", "Droit, diplomatie, décoration, mode.",
         "Reins, bas du dos, vessie."),
        ("scorpio", "Scorpion", "Eau", "Fixe", "Pluton", "23 octobre – 21 novembre",
         "Intensité, transformation, passion, secret",
         "Gardien des mystères et de la transformation. Puissance de régénération et intensité émotionnelle.",
         "Aime avec une intensité totale. Fusion corps-âme.", "Psychologie, recherche, criminologie, chirurgie.",
         "Organes génitaux, système reproducteur."),
        ("sagittarius", "Sagittaire", "Feu", "Mutable", "Jupiter", "22 novembre – 21 décembre",
         "Optimisme, aventure, philosophie, liberté",
         "Explorateur, philosophe et éternel optimiste. Expansion, chance et quête de sens.",
         "Besoin de liberté dans le couple. Enthousiaste et généreux.", "Enseignement, tourisme, édition, sport.",
         "Hanches, cuisses, foie."),
        ("capricorn", "Capricorne", "Terre", "Cardinal", "Saturne", "22 décembre – 19 janvier",
         "Ambition, discipline, responsabilité, endurance",
         "Ambition, structure et réalisation à long terme. Discipline, patience et sagesse.",
         "Fidèle et engagé. S'ouvre avec le temps.", "Direction d'entreprise, politique, ingénierie.",
         "Os, genoux, articulations, dents."),
        ("aquarius", "Verseau", "Air", "Fixe", "Uranus", "20 janvier – 18 février",
         "Innovation, indépendance, humanisme, originalité",
         "Visionnaire, rebelle et porteur d'eau de la conscience collective. Innovation et liberté de pensée.",
         "Besoin de liberté et d'idéaux partagés. Amitié amoureuse.", "Technologies, sciences, humanitaire.",
         "Chevilles, système circulatoire."),
        ("pisces", "Poissons", "Eau", "Mutable", "Neptune", "19 février – 20 mars",
         "Empathie, intuition, rêverie, compassion",
         "Synthèse de tous les signes. Dissolution des frontières, spiritualité et compassion universelle.",
         "Vit l'amour comme une expérience mystique. Romantique et dévoué.", "Arts, musique, cinéma, spiritualité.",
         "Pieds, système lymphatique, immunitaire."),
    ]
    for sid, name, elem, mod, ruler, dates, traits, desc, love, career, health in signs:
        content = f"""{_fm("astrology", "signs")}

# {name} ({sid.capitalize()})

**Élément** : {elem} | **Modalité** : {mod} | **Planète maîtresse** : {ruler}
**Dates** : {dates}

## Traits principaux
{traits}

## Description
{desc}

## En amour
{love}

## Carrière
{career}

## Santé
Zones sensibles : {health}
"""
        _write("astrology/signs", f"{sid}.md", content)
    print(f"  ✓ 12 signs")


def generate_planets():
    planets = [
        ("sun", "Soleil", "Identité, énergie vitale, ego, père, créativité",
         "Centre du thème natal, la lumière intérieure. Identité profonde, volonté et chemin de réalisation."),
        ("moon", "Lune", "Émotions, instincts, mère, foyer, subconscient",
         "Astre des émotions et de l'instinct. Besoins émotionnels fondamentaux, la mère, le foyer."),
        ("mercury", "Mercure", "Communication, intellect, commerce, fratrie",
         "Planète de la communication et de l'intellect. Pensée, parole, écriture, déplacements courts."),
        ("venus", "Vénus", "Amour, beauté, valeurs, argent, harmonie",
         "Planète de l'amour et de la beauté. Relations affectives, sens esthétique, plaisir, argent."),
        ("mars", "Mars", "Action, énergie, conflit, désir, courage",
         "Planète de l'action et de l'énergie. Volonté d'agir, agressivité, courage, sexualité."),
        ("jupiter", "Jupiter", "Expansion, chance, sagesse, excès, voyages",
         "Grand Bénéfique. Croissance, optimisme, philosophie, voyages lointains, enseignement."),
        ("saturn", "Saturne", "Structure, limites, responsabilité, temps, karma",
         "Planète de la structure et des limites. Discipline, maturité, temps et leçons karmiques. Retour de Saturne à ~29 ans."),
        ("uranus", "Uranus", "Révolution, liberté, originalité, surprise, technologie",
         "Planète de la révolution et de la liberté. Changements soudains, innovation, rébellion."),
        ("neptune", "Neptune", "Spiritualité, illusion, intuition, compassion, dissolution",
         "Planète de la spiritualité et de l'intuition. Rêves, imagination, compassion, illusions."),
        ("pluto", "Pluton", "Transformation, pouvoir, mort-renaissance, inconscient",
         "Planète de la transformation profonde. Crises existentielles, pouvoir, régénération."),
    ]
    for pid, name, domain, desc in planets:
        content = f"""{_fm("astrology", "planets")}

# {name}

**Domaines** : {domain}

## Description
{desc}

## En thème natal
Le signe de {name} révèle comment la personne exprime cette énergie.
La maison de {name} indique le domaine de vie où cette énergie s'investit le plus.

## En transit
Les transits de {name} activent les thèmes liés à ses domaines dans la vie du consultant.
"""
        _write("astrology/planets", f"{pid}.md", content)
    print(f"  ✓ 10 planets")


def generate_houses():
    houses = [
        (1, "Maison I — L'Ascendant", "Identité, apparence, approche de la vie",
         "Le masque social, la première impression. Apparence physique, tempérament, approche instinctive."),
        (2, "Maison II — Les Ressources", "Argent, possessions, valeurs, estime de soi",
         "Ressources matérielles, talents innés, estime de soi, rapport à l'argent."),
        (3, "Maison III — La Communication", "Communication, fratrie, déplacements, apprentissage",
         "Communication quotidienne, frères et sœurs, voisins, déplacements courts, apprentissage."),
        (4, "Maison IV — Le Foyer", "Foyer, famille, racines, père/mère, fin de vie",
         "Le Fond du Ciel. Foyer, origines familiales, racines, le père, fin de vie. Fondement de la personnalité."),
        (5, "Maison V — La Créativité", "Créativité, enfants, amour, plaisir, jeu",
         "Créativité, amours passionnels, enfants, jeux et plaisirs. Ce qui rend joyeux."),
        (6, "Maison VI — Le Service", "Santé, travail quotidien, routine, service",
         "Santé, travail quotidien, routines, service aux autres. Attitude face aux obligations."),
        (7, "Maison VII — Le Partenariat", "Mariage, partenariat, ennemis déclarés",
         "Le Descendant. Couple, mariage, associations et ennemis déclarés. Ce qu'on cherche chez l'autre."),
        (8, "Maison VIII — La Transformation", "Mort, transformation, sexualité, héritage",
         "Transformation profonde, mort symbolique, sexualité, héritages, crises et occultisme."),
        (9, "Maison IX — L'Expansion", "Voyages, philosophie, enseignement supérieur",
         "Voyages lointains, philosophie, religion, enseignement supérieur, quête de sens."),
        (10, "Maison X — La Carrière", "Carrière, réputation, ambition, vocation",
         "Le Milieu du Ciel. Carrière, vocation, réputation publique et ambition."),
        (11, "Maison XI — Les Amis", "Amis, groupes, projets, espoirs, idéaux",
         "Amitiés, groupes, associations, projets futurs et idéaux collectifs."),
        (12, "Maison XII — L'Invisible", "Inconscient, isolement, karma, spiritualité",
         "Inconscient, isolement, karma, épreuves cachées et spiritualité profonde."),
    ]
    for num, name, keywords, desc in houses:
        content = f"""{_fm("astrology", "houses")}

# {name}

**Mots-clés** : {keywords}

## Description
{desc}

## Planètes en Maison {num}
Chaque planète présente en Maison {num} colore ce domaine de vie avec son énergie propre.
Le Soleil y apporte identité et vitalité, la Lune les émotions, Mercure la communication, etc.
"""
        _write("astrology/houses", f"house_{num:02d}.md", content)
    print(f"  ✓ 12 houses")


def generate_aspects():
    aspects = [
        ("conjunction", "Conjonction", "0°", "8°", "Neutre (fusion)",
         "Fusion de deux énergies planétaires. L'aspect le plus puissant. Les deux planètes agissent ensemble, amplifiant mutuellement leurs effets. La nature dépend des planètes impliquées."),
        ("opposition", "Opposition", "180°", "8°", "Tendu (polarité)",
         "Tension entre deux forces opposées qui doivent trouver un équilibre. Aspect de conscience. Se manifeste souvent dans les relations (projection sur l'autre). Croissance par la confrontation."),
        ("trine", "Trigone", "120°", "8°", "Harmonique (fluidité)",
         "L'aspect le plus harmonique. Flux naturel entre planètes du même élément. Talents naturels, facilités innées. Peut créer de la passivité si on prend pour acquis."),
        ("square", "Carré", "90°", "7°", "Tendu (friction)",
         "Friction et tension dynamique. Obstacles qui poussent à l'action et à la croissance. L'aspect le plus motivant. Les plus grandes réalisations viennent souvent de carrés bien gérés."),
        ("sextile", "Sextile", "60°", "5°", "Harmonique (opportunité)",
         "Opportunité et stimulation mentale. Moins puissant que le trigone, demande une action consciente pour activer ses bienfaits. Fenêtres d'opportunité à saisir."),
    ]
    for aid, name, angle, orb, nature, desc in aspects:
        content = f"""{_fm("astrology", "aspects")}

# {name} ({angle})

**Orbe standard** : {orb} | **Nature** : {nature}

## Description
{desc}

## En transit
Les transits en {name.lower()} activent l'énergie correspondante dans le thème natal.
"""
        _write("astrology/aspects", f"{aid}.md", content)
    print(f"  ✓ 5 aspects")


def generate_major_arcana():
    cards = [
        ("00_fool", "Le Mat", 0, "Voyage, commencement, liberté totale, innocence",
         "Nouveau départ, spontanéité, foi en l'avenir, potentiel illimité, lâcher-prise",
         "Imprudence, irresponsabilité, folie, prise de risque excessive, naïveté"),
        ("01_magician", "Le Bateleur", 1, "Volonté, pouvoir créateur, maîtrise des outils",
         "Habileté, confiance en soi, initiative, communication, commencement maîtrisé",
         "Manipulation, tromperie, manque de confiance, potentiel gaspillé"),
        ("02_high_priestess", "La Papesse", 2, "Intuition, sagesse cachée, mystère",
         "Sagesse intérieure, patience, savoir caché, contemplation, réceptivité",
         "Secrets nocifs, intuition bloquée, superficialité"),
        ("03_empress", "L'Impératrice", 3, "Féminité, créativité, abondance, maternité",
         "Fertilité, abondance, sensualité, nature, beauté, épanouissement",
         "Blocage créatif, dépendance affective, étouffement, stérilité"),
        ("04_emperor", "L'Empereur", 4, "Autorité, structure, pouvoir stable, père",
         "Stabilité, protection, leadership, discipline, contrôle maîtrisé",
         "Tyrannie, rigidité, abus de pouvoir, inflexibilité"),
        ("05_hierophant", "Le Pape", 5, "Sagesse spirituelle, enseignement, tradition",
         "Enseignement, spiritualité, conseil, mentor, morale",
         "Dogmatisme, fanatisme, conformisme aveugle, faux prophète"),
        ("06_lovers", "L'Amoureux", 6, "Choix, union, amour, valeurs",
         "Amour, harmonie, attirance, décision du cœur, relation",
         "Indécision, tentation, infidélité, désalignement des valeurs"),
        ("07_chariot", "Le Chariot", 7, "Victoire, détermination, avancée triomphale",
         "Maîtrise de soi, voyage, confiance, ambition réalisée",
         "Perte de contrôle, défaite, agressivité, obstacles"),
        ("08_justice", "La Justice", 8, "Équilibre, loi, vérité, karma",
         "Équité, vérité, responsabilité, cause et effet, honnêteté",
         "Injustice, malhonnêteté, jugement biaisé, refus de responsabilité"),
        ("09_hermit", "L'Hermite", 9, "Quête intérieure, sagesse, solitude éclairée",
         "Introspection, recherche de vérité, prudence, guide intérieur",
         "Isolement, peur de la solitude, rigidité"),
        ("10_wheel", "La Roue de Fortune", 10, "Destin, cycles, changement inévitable",
         "Changement positif, coup de chance, nouveau cycle, synchronicité",
         "Malchance, résistance au changement, cycle défavorable"),
        ("11_strength", "La Force", 11, "Courage intérieur, maîtrise douce, résilience",
         "Force intérieure, patience, maîtrise des instincts, compassion",
         "Faiblesse, doute de soi, pulsions non maîtrisées"),
        ("12_hanged_man", "Le Pendu", 12, "Sacrifice, lâcher-prise, nouvelle perspective",
         "Pause nécessaire, méditation, illumination, changement de vision",
         "Sacrifice inutile, victimisation, refus de lâcher prise"),
        ("13_death", "L'Arcane sans Nom", 13, "Transformation radicale, fin de cycle, renouveau",
         "Fin nécessaire, libération, changement profond, renaissance",
         "Résistance au changement, peur, stagnation, attachement au passé"),
        ("14_temperance", "Tempérance", 14, "Équilibre, alchimie, guérison, patience",
         "Modération, harmonie intérieure, patience, mélange harmonieux",
         "Déséquilibre, excès, impatience, conflit intérieur"),
        ("15_devil", "Le Diable", 15, "Attachement, tentation, ombre, dépendance",
         "Prise de conscience des chaînes, passion, énergie vitale brute",
         "Dépendance, manipulation, matérialisme excessif, addiction"),
        ("16_tower", "La Maison Dieu", 16, "Destruction, révélation soudaine, libération",
         "Effondrement nécessaire, vérité éclatante, libération brutale",
         "Destruction évitée, peur du changement, résistance à la vérité"),
        ("17_star", "L'Étoile", 17, "Espoir, inspiration, sérénité, guérison spirituelle",
         "Espoir renouvelé, paix intérieure, inspiration, connexion cosmique",
         "Désespoir, perte de foi, découragement, déconnexion"),
        ("18_moon", "La Lune", 18, "Intuition, illusions, peurs, inconscient",
         "Monde intérieur riche, rêves prophétiques, cycle lunaire",
         "Peurs irrationnelles, illusions, confusion, anxiété"),
        ("19_sun", "Le Soleil", 19, "Joie, succès, vitalité, clarté, enfant intérieur",
         "Bonheur, réussite, confiance, énergie positive, épanouissement",
         "Égo surdimensionné, superficialité, aveuglement optimiste"),
        ("20_judgement", "Le Jugement", 20, "Renaissance, appel, bilan, absolution",
         "Renouveau, prise de conscience, vocation, libération du passé",
         "Refus de l'appel, culpabilité, jugement sévère"),
        ("21_world", "Le Monde", 21, "Accomplissement, complétude, réalisation, voyage",
         "Succès total, cycle accompli, harmonie universelle, liberté",
         "Inachèvement, manque de clôture, voyage non terminé"),
    ]
    for cid, name, number, themes, upright, reversed in cards:
        content = f"""{_fm("tarot", "major_arcana")}

# {name} ({number})

**Thèmes** : {themes}

## Droite (à l'endroit)
{upright}

## Renversée (à l'envers)
{reversed}

## En amour
Droite : cette carte apporte ses thèmes positifs dans la relation.
Renversée : ses défis se manifestent dans la sphère amoureuse.

## En carrière
Droite : les énergies de la carte soutiennent le développement professionnel.
Renversée : des obstacles liés à ses thèmes apparaissent au travail.

## Note d'interprétation
{name} est la carte numéro {number} des arcanes majeurs.
Elle représente une étape importante du voyage initiatique du Mat à travers les arcanes.
"""
        _write("tarot/major_arcana", f"{cid}.md", content)
    print(f"  ✓ 22 major arcana")


def generate_spreads():
    spreads = [
        ("single", "Carte unique", "1 carte",
         "Le tirage le plus simple : une seule carte pour une réponse directe. Idéal pour une question rapide, un conseil du jour ou une guidance ponctuelle. La carte tirée donne le message essentiel."),
        ("three_card", "Tirage en trois cartes", "3 cartes",
         "Tirage classique Passé-Présent-Futur. Position 1 (Passé) : les influences passées. Position 2 (Présent) : la situation actuelle. Position 3 (Futur) : la direction probable. Simple mais puissant."),
        ("celtic_cross", "Croix celtique", "10 cartes",
         "Le tirage le plus complet et traditionnel. Position 1 : Situation présente. Position 2 : Défi/Obstacle. Position 3 : Fondement. Position 4 : Passé récent. Position 5 : Couronnement. Position 6 : Futur proche. Position 7 : Le consultant. Position 8 : Environnement. Position 9 : Espoirs/Craintes. Position 10 : Résultat final."),
        ("relationship", "Tirage relationnel", "7 cartes",
         "Tirage spécialisé pour les questions amoureuses. Position 1 : Vous. Position 2 : L'autre. Position 3 : La relation. Position 4 : Forces du couple. Position 5 : Défis. Position 6 : Conseil. Position 7 : Évolution."),
        ("career", "Tirage professionnel", "5 cartes",
         "Tirage pour les questions de carrière. Position 1 : Situation actuelle. Position 2 : Obstacles. Position 3 : Atouts cachés. Position 4 : Action recommandée. Position 5 : Résultat potentiel."),
    ]
    for sid, name, count, desc in spreads:
        content = f"""{_fm("tarot", "spreads", tone="pedagogical")}

# {name} ({count})

## Description
{desc}

## Conseils d'interprétation
- Lire d'abord les arcanes majeurs pour la trame générale
- Observer l'orientation (droite/renversée) pour la nuance
- Chercher les thèmes récurrents entre les cartes
- La synthèse est plus importante que chaque carte isolée
"""
        _write("tarot/spreads", f"{sid}.md", content)
    print(f"  ✓ 5 spreads")


def generate_guide():
    content = f"""{_fm("tarot", "guide", tone="pedagogical")}

# Guide d'interprétation du Tarot

## Principes fondamentaux

Le tarot est un outil de réflexion et d'introspection, pas de prédiction absolue.
Chaque carte est un miroir qui reflète les énergies du moment et les potentialités.

## Les Arcanes Majeurs (22 cartes)
Les arcanes majeurs représentent les grandes étapes de la vie et les forces
archétypales. Ils racontent le voyage initiatique du Mat (0) au Monde (21).
Quand ils dominent un tirage, les enjeux sont importants et les transformations profondes.

## Les Arcanes Mineurs (56 cartes)
Les arcanes mineurs représentent les situations quotidiennes réparties en 4 suites :
- **Bâtons (Feu)** : action, créativité, énergie, passion, travail
- **Coupes (Eau)** : émotions, relations, intuition, amour, sentiments
- **Épées (Air)** : mental, communication, conflits, vérité, décisions
- **Deniers (Terre)** : matériel, argent, santé, travail concret, stabilité

## Orientation des cartes
- **Droite** : l'énergie de la carte s'exprime pleinement et positivement
- **Renversée** : l'énergie est bloquée, retardée, internalisée ou inversée

## Dominantes d'un tirage
- Majorité d'arcanes majeurs → enjeux de vie importants
- Majorité de Bâtons → période d'action et de créativité
- Majorité de Coupes → période émotionnelle et relationnelle
- Majorité d'Épées → période de réflexion et de décisions
- Majorité de Deniers → période matérielle et pratique
- Majorité de cartes renversées → blocages ou période d'introspection
"""
    _write("tarot", "guide.md", content)
    print(f"  ✓ 1 guide")


if __name__ == "__main__":
    print("Generating AstroVoice corpus...")
    generate_signs()
    generate_planets()
    generate_houses()
    generate_aspects()
    generate_major_arcana()
    generate_spreads()
    generate_guide()
    total = 12 + 10 + 12 + 5 + 22 + 5 + 1
    print(f"\n✅ Corpus generated: {total} files in {CORPUS_DIR}")
