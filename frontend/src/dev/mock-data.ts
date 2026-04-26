/**
 * Mock data for all visual components — used in ComponentPlayground.
 * Based on realistic tool output shapes.
 */

import type { TarotSpreadData } from "../components/tarot";
import type { NatalChartData, HoroscopeData, TransitsData, CompatibilityData } from "../components/astro";
import type { NumerologyData, RunesData, OracleData, IntuitiveData } from "../components/voyance";

// ─── Tarot ────────────────────────────────────────────────────────────────────

export const MOCK_TAROT: TarotSpreadData = {
  spread_type: "three_card",
  spread_name_fr: "Tirage 3 Cartes",
  spread_description: "Passé, présent, futur",
  deck: "marseille",
  card_count: 3,
  question: "Que me réserve ma situation amoureuse ?",
  cards: [
    {
      position_index: 0, position_name_fr: "Passé", position_name_en: "Past",
      position_description: "Ce qui est derrière vous",
      card_id: "major_00", card_name_fr: "Le Mat", card_name_en: "The Fool",
      arcana: "major", suit: null, number: 0,
      orientation: "upright", orientation_fr: "droite",
      keywords: ["liberté", "nouveau départ", "innocence", "spontanéité"],
      description_fr: "Le Mat représente le commencement absolu — l'élan vers l'inconnu.",
    },
    {
      position_index: 1, position_name_fr: "Présent", position_name_en: "Present",
      position_description: "Votre situation actuelle",
      card_id: "major_06", card_name_fr: "L'Amoureux", card_name_en: "The Lovers",
      arcana: "major", suit: null, number: 6,
      orientation: "upright", orientation_fr: "droite",
      keywords: ["amour", "choix", "union", "harmonie"],
      description_fr: "L'Amoureux évoque une union, un choix cornélien ou une attirance forte.",
    },
    {
      position_index: 2, position_name_fr: "Futur", position_name_en: "Future",
      position_description: "Ce qui se profile",
      card_id: "major_17", card_name_fr: "L'Étoile", card_name_en: "The Star",
      arcana: "major", suit: null, number: 17,
      orientation: "upright", orientation_fr: "droite",
      keywords: ["espoir", "renouveau", "guidance", "inspiration"],
      description_fr: "L'Étoile annonce une période de renouveau lumineux et d'espoir retrouvé.",
    },
  ],
  interpretation_guide: {
    major_arcana_count: 3,
    minor_arcana_count: 0,
    major_arcana_note: "Présence forte des Arcanes Majeurs — thèmes karmiques importants.",
    reversed_count: 0,
    reversed_ratio: "0/3",
    reversed_note: "Peu de cartes renversées — énergie fluide.",
    dominant_elements: [],
    key_themes: ["liberté", "nouveau départ", "amour", "choix", "espoir"],
  },
};

// ─── Natal Chart ─────────────────────────────────────────────────────────────

export const MOCK_NATAL: NatalChartData = {
  type: "natal_chart",
  birth_data: {
    date: "15/03/1990",
    time: "14:30",
    time_known: true,
    place: "Paris, France",
    latitude: 48.8566,
    longitude: 2.3522,
    timezone: "Europe/Paris",
  },
  planets: {
    "Soleil":   { sign_fr: "Poissons",    sign_symbol: "♓", degree: "24°58'", absolute_degree: 354.97, house: 7, house_meaning: "Relations" },
    "Lune":     { sign_fr: "Scorpion",    sign_symbol: "♏", degree: "12°15'", absolute_degree: 222.25, house: 3, house_meaning: "Communication" },
    "Mercure":  { sign_fr: "Poissons",    sign_symbol: "♓", degree: "6°23'",  absolute_degree: 336.38, house: 7, house_meaning: "Relations" },
    "Vénus":    { sign_fr: "Bélier",      sign_symbol: "♈", degree: "2°11'",  absolute_degree: 2.18,   house: 8, house_meaning: "Transformation" },
    "Mars":     { sign_fr: "Capricorne",  sign_symbol: "♑", degree: "17°44'", absolute_degree: 287.73, house: 5, house_meaning: "Créativité" },
    "Jupiter":  { sign_fr: "Cancer",      sign_symbol: "♋", degree: "3°28'",  absolute_degree: 93.47,  house: 11, house_meaning: "Amis & projets" },
    "Saturne":  { sign_fr: "Capricorne",  sign_symbol: "♑", degree: "22°12'", absolute_degree: 292.2,  house: 5, house_meaning: "Créativité" },
    "Uranus":   { sign_fr: "Capricorne",  sign_symbol: "♑", degree: "8°31'",  absolute_degree: 278.52, house: 5, house_meaning: "Créativité" },
    "Neptune":  { sign_fr: "Capricorne",  sign_symbol: "♑", degree: "14°19'", absolute_degree: 284.32, house: 5, house_meaning: "Créativité" },
    "Pluton":   { sign_fr: "Scorpion",    sign_symbol: "♏", degree: "16°31'", absolute_degree: 226.52, house: 3, house_meaning: "Communication" },
  },
  houses: {
    ascendant: { sign_fr: "Vierge", sign_symbol: "♍", degree: "22°34'" },
    midheaven: { sign_fr: "Gémeaux", sign_symbol: "♊", degree: "17°22'" },
    house_system: "Placidus",
    cusps: [22.57, 48.3, 78.5, 102.7, 132.1, 162.8, 202.57, 228.3, 258.5, 282.7, 312.1, 342.8],
  },
  aspects: [
    { planet_a: "Soleil", planet_b: "Lune", aspect: "Carré", symbol: "□", orb: "2°43'", intensity: 0.82 },
    { planet_a: "Vénus", planet_b: "Mars", aspect: "Trigone", symbol: "△", orb: "0°27'", intensity: 0.95 },
    { planet_a: "Soleil", planet_b: "Neptune", aspect: "Conjonction", symbol: "☌", orb: "10°39'", intensity: 0.45 },
    { planet_a: "Lune", planet_b: "Pluton", aspect: "Conjonction", symbol: "☌", orb: "4°16'", intensity: 0.71 },
    { planet_a: "Jupiter", planet_b: "Saturne", aspect: "Opposition", symbol: "☍", orb: "11°16'", intensity: 0.38 },
  ],
};

// ─── Horoscope ────────────────────────────────────────────────────────────────

export const MOCK_HOROSCOPE: HoroscopeData = {
  type: "horoscope",
  sign: "Poissons",
  sign_symbol: "♓",
  period: "semaine",
  date: "14–20 avril 2026",
  influences: [
    { planet: "Vénus", aspect: "Trigone", symbol: "△", intensity: 0.85, domain: "Amour & relations", tone: "harmonie et fluidité" },
    { planet: "Mercure", aspect: "Sextile", symbol: "⚹", intensity: 0.62, domain: "Communication", tone: "opportunité favorable" },
    { planet: "Saturne", aspect: "Carré", symbol: "□", intensity: 0.73, domain: "Carrière", tone: "tension et défi" },
  ],
  dominant_planets: ["Vénus", "Saturne"],
  general_tone: "favorable",
};

// ─── Transits ────────────────────────────────────────────────────────────────

export const MOCK_TRANSITS: TransitsData = {
  type: "transits",
  date: "18/04/2026",
  current_positions: {
    "Jupiter": { sign_fr: "Cancer", sign_symbol: "♋", degree: "22°9'", absolute_degree: 112.15 },
    "Saturne": { sign_fr: "Verseau", sign_symbol: "♒", degree: "15°0'", absolute_degree: 315.0 },
    "Mars":    { sign_fr: "Taureau", sign_symbol: "♉", degree: "8°22'", absolute_degree: 38.37 },
  },
  transit_natal_aspects: [
    { transit_planet: "Jupiter", natal_point: "Soleil natal", aspect: "Trigone", symbol: "△", orb: "1°12'", intensity: 0.88 },
    { transit_planet: "Saturne", natal_point: "Lune natale", aspect: "Carré", symbol: "□", orb: "2°45'", intensity: 0.72 },
  ],
};

// ─── Compatibility ────────────────────────────────────────────────────────────

export const MOCK_COMPATIBILITY: CompatibilityData = {
  type: "compatibility",
  focus: "amour",
  person_a: { birth_date: "15/03/1990", sun_sign: "Poissons", moon_sign: "Scorpion" },
  person_b: { birth_date: "22/10/1988", sun_sign: "Scorpion", moon_sign: "Cancer" },
  scores: {
    amour: { score: 87, nb_aspects_harmonieux: 5, nb_aspects_tendus: 2, details_harmonieux: ["Trigone", "Sextile"], details_tendus: ["Carré"] },
    general: { score: 80, nb_aspects_harmonieux: 4, nb_aspects_tendus: 2, details_harmonieux: ["Conjonction"], details_tendus: ["Opposition"] },
  },
  cross_aspects: [
    { planet_a: "Soleil A", planet_b: "Lune B", aspect: "Trigone", symbol: "△", orb: "1°20'", intensity: 0.88 },
    { planet_a: "Vénus A", planet_b: "Mars B", aspect: "Conjonction", symbol: "☌", orb: "0°45'", intensity: 0.92 },
    { planet_a: "Lune A", planet_b: "Soleil B", aspect: "Sextile", symbol: "⚹", orb: "2°11'", intensity: 0.78 },
    { planet_a: "Mars A", planet_b: "Saturne B", aspect: "Carré", symbol: "□", orb: "3°10'", intensity: 0.61 },
  ],
};

// ─── Numerology ───────────────────────────────────────────────────────────────

export const MOCK_NUMEROLOGY: NumerologyData = {
  input: { birth_date: "22/07/1995", birth_name: "Marie Dupont", language: "fr" },
  life_path: {
    label: "Chemin de vie",
    value: 8,
    is_master: false,
    karmic_debt: null,
    meaning: "L'Ambitieux — Pouvoir, réussite matérielle, autorité, ambition",
    karmic_meaning: null,
    components: { day: 4, month: 7, year: 8 },
  },
  expression: {
    label: "Nombre d'expression",
    value: 1,
    is_master: false,
    karmic_debt: null,
    meaning: "Le Pionnier — Leadership, indépendance, originalité, courage",
    karmic_meaning: null,
  },
  intimate: {
    label: "Nombre intime (âme)",
    value: 6,
    is_master: false,
    karmic_debt: null,
    meaning: "Le Gardien — Responsabilité, amour, famille, harmonie",
    karmic_meaning: null,
  },
  realization: {
    label: "Nombre de réalisation",
    value: 4,
    is_master: false,
    karmic_debt: null,
    meaning: "Le Bâtisseur — Travail, ordre, stabilité, pragmatisme",
    karmic_meaning: null,
  },
  personal_year: {
    label: "Année personnelle",
    value: 3,
    year: 2026,
    meaning: "Le Créateur — Expression, joie, communication, créativité",
  },
  personal_month: {
    label: "Mois personnel",
    value: 7,
    month: 4,
    meaning: "Le Sage — Intuition, analyse, spiritualité",
  },
  karmic_debts: [
    { number: 14, meaning: "Dette karmique 14 — Liberté et maîtrise de soi : maîtriser les excès et les addictions." },
  ],
  master_numbers_found: [],
  summary: "Le chemin de vie 8 guide la mission de votre âme vers le pouvoir et l'accomplissement. L'expression 1 révèle un leadership naturel. Le nombre intime 6 reflète un besoin profond d'harmonie et de famille. La réalisation 4 est votre façon de construire solidement.",
};

// ─── Runes ────────────────────────────────────────────────────────────────────

export const MOCK_RUNES: RunesData = {
  tirage: {
    type: "runes_3",
    spread_name: "Tirage 3 runes",
    alphabet: "Elder Futhark",
    count: 3,
    question: "Que me conseillent les runes sur ma situation professionnelle ?",
    language: "fr",
  },
  runes: [
    {
      position_index: 0,
      position_name: "Passé",
      rune_id: "fehu",
      symbol: "ᚠ",
      name: "Fehu",
      name_fr: "Féhu",
      aett: "freyr",
      orientation: "upright",
      has_reversed_meaning: true,
      keywords: ["prospérité", "abondance", "succès", "nouveau départ"],
      meaning: "Prospérité, abondance matérielle et spirituelle, succès dans les entreprises.",
      reversed_meaning: null,
      domain: "prosperity",
    },
    {
      position_index: 1,
      position_name: "Présent",
      rune_id: "nauthiz",
      symbol: "ᚾ",
      name: "Nauthiz",
      name_fr: "Nauthiz",
      aett: "heimdall",
      orientation: "reversed",
      has_reversed_meaning: true,
      keywords: ["impatience", "mauvais chemin", "compulsion"],
      meaning: "Nécessité, contrainte et patience — apprendre de la résistance pour grandir.",
      reversed_meaning: "Impatience, mauvais chemin, compulsion — remettre en question ses actions.",
      domain: "endurance",
    },
    {
      position_index: 2,
      position_name: "Futur",
      rune_id: "sowilo",
      symbol: "ᛊ",
      name: "Sowilo",
      name_fr: "Sowilo",
      aett: "heimdall",
      orientation: "upright",
      has_reversed_meaning: false,
      keywords: ["succès", "énergie solaire", "victoire", "clarté"],
      meaning: "Énergie solaire, succès, victoire et clarté — lumière qui dissipe toute obscurité.",
      reversed_meaning: null,
      domain: "success",
    },
  ],
  guide: {
    reversed_count: 1,
    energy_note: "Énergie mixte — certains chemins ouverts, d'autres demandent attention.",
    dominant_themes: ["prosperity", "success", "endurance"],
    all_keywords: ["prospérité", "abondance", "impatience", "mauvais chemin", "succès", "victoire"],
  },
};

// ─── Oracle ───────────────────────────────────────────────────────────────────

export const MOCK_ORACLE: OracleData = {
  tirage: {
    deck_type: "oracle_generic",
    deck_name: "Oracle Guidance",
    count: 3,
    question: "Quelle guidance pour mon chemin de vie ?",
    language: "fr",
  },
  cards: [
    {
      position_index: 0,
      position_name: "Passé / Contexte",
      card_id: "oracle_07",
      number: 7,
      name: "L'Intuition",
      name_fr: "L'Intuition",
      name_en: "Intuition",
      keywords: ["intuition", "voix intérieure", "clairvoyance", "sixième sens"],
      message: "Votre intuition vous guide. Faites confiance aux signaux subtils.",
      domain: "spirituality",
      deck: "oracle_generic",
    },
    {
      position_index: 1,
      position_name: "Présent / Situation",
      card_id: "oracle_03",
      number: 3,
      name: "La Transformation",
      name_fr: "La Transformation",
      name_en: "Transformation",
      keywords: ["changement profond", "renaissance", "renouveau", "métamorphose"],
      message: "Une transformation profonde est en cours. Accueillez-la avec grâce.",
      domain: "transformation",
      deck: "oracle_generic",
    },
    {
      position_index: 2,
      position_name: "Futur / Conseil",
      card_id: "oracle_04",
      number: 4,
      name: "L'Abondance",
      name_fr: "L'Abondance",
      name_en: "Abundance",
      keywords: ["prospérité", "gratitude", "richesse", "flux naturel"],
      message: "L'abondance vous est accordée. Recevez avec gratitude.",
      domain: "prosperity",
      deck: "oracle_generic",
    },
  ],
  guide: {
    dominant_themes: ["spirituality", "transformation", "prosperity"],
    all_keywords: ["intuition", "voix intérieure", "changement profond", "renaissance", "prospérité", "gratitude"],
    note: "Chaque carte apporte un message spécifique à intégrer dans votre situation.",
  },
};

// ─── Lenormand ────────────────────────────────────────────────────────────────

export const MOCK_LENORMAND: OracleData = {
  tirage: {
    deck_type: "lenormand",
    deck_name: "Tarot Lenormand",
    count: 3,
    question: "Comment va évoluer ma relation amoureuse ?",
    language: "fr",
  },
  cards: [
    {
      position_index: 0,
      position_name: "Passé / Contexte",
      card_id: "len_24",
      number: 24,
      name: "Le Cœur",
      name_fr: "Le Cœur",
      name_en: "The Heart",
      symbol: "❤️",
      keywords: ["amour romantique", "sentiments", "passion", "désir"],
      meaning: "L'amour romantique et les sentiments profonds. La générosité du cœur.",
      domain: "love",
      deck: "lenormand",
      key_combinations: [{ with_card: 25, meaning: "Relation sérieuse ou fiançailles" }],
    },
    {
      position_index: 1,
      position_name: "Présent / Situation",
      card_id: "len_16",
      number: 16,
      name: "Les Étoiles",
      name_fr: "Les Étoiles",
      name_en: "The Stars",
      symbol: "⭐",
      keywords: ["espoir", "guidance divine", "succès", "inspiration"],
      meaning: "Espoir et guidance divine. Les étoiles vous guident vers le succès.",
      domain: "spirituality",
      deck: "lenormand",
    },
    {
      position_index: 2,
      position_name: "Futur / Conseil",
      card_id: "len_25",
      number: 25,
      name: "L'Anneau",
      name_fr: "L'Anneau",
      name_en: "The Ring",
      symbol: "💍",
      keywords: ["engagement", "contrat", "mariage", "cycle", "promesse"],
      meaning: "Engagement, contrat ou mariage. Une promesse durable.",
      domain: "love",
      deck: "lenormand",
      key_combinations: [{ with_card: 24, meaning: "Mariage ou relation sérieuse" }],
    },
  ],
  guide: {
    dominant_themes: ["love", "spirituality"],
    all_keywords: ["amour romantique", "sentiments", "espoir", "guidance", "engagement", "promesse"],
    note: "Les combinaisons Lenormand renforcent ou modifient les significations individuelles.",
  },
};

// ─── Intuitive ────────────────────────────────────────────────────────────────

export const MOCK_INTUITIVE: IntuitiveData = {
  input: {
    intention: "J'ai besoin de guidance sur mon énergie et ma direction de vie en ce moment.",
    energy_note: "Je me sens en transition, comme entre deux chapitres.",
    language: "fr",
  },
  chakra_analysis: {
    relevant_chakras: [
      {
        chakra_id: "anahata",
        number: 4,
        name: "Cœur (Anahata)",
        color: "green",
        element: "air",
        themes: ["amour", "compassion", "pardon", "relations", "guérison"],
        guiding_question: "Votre cœur est-il ouvert ? Qui mérite votre pardon (vous inclus) ?",
      },
      {
        chakra_id: "vishuddha",
        number: 5,
        name: "Gorge (Vishuddha)",
        color: "blue",
        element: "ether",
        themes: ["communication", "vérité", "expression", "authenticité", "créativité"],
        guiding_question: "Exprimez-vous votre vérité ? Y a-t-il quelque chose de non-dit ?",
      },
      {
        chakra_id: "sahasrara",
        number: 7,
        name: "Couronne (Sahasrara)",
        color: "violet",
        element: "thought",
        themes: ["conscience", "connexion divine", "mission de vie", "éveil", "vérité universelle"],
        guiding_question: "Quel est votre sens profond ? Êtes-vous en connexion avec votre mission ?",
      },
    ],
    energy_axes: [
      {
        axis_id: "heart_bridge",
        description: "Pont du cœur — amour, compassion, guérison",
        chakras: ["anahata"],
      },
      {
        axis_id: "expression",
        description: "Axe de l'expression — vérité, intuition, clairvoyance",
        chakras: ["vishuddha", "ajna"],
      },
      {
        axis_id: "connection",
        description: "Connexion divine — conscience élargie, mission de vie",
        chakras: ["sahasrara"],
      },
    ],
  },
  domains_involved: ["love", "communication", "spirituality", "creativity", "consciousness"],
  kb_search_suggestions: [
    "love chakra anahata guidance intuitive",
    "communication chakra vishuddha guidance intuitive",
  ],
  agent_instructions: {
    fr: "Utilisez ces informations chakrales pour formuler une guidance intuitive personnalisée.",
    en: "Use these chakra insights to formulate personalized intuitive guidance.",
    es: "Usa estos conocimientos chakrales para formular una guía intuitiva personalizada.",
  },
};
