"""Strands tool: calculate_numerology — Numerology profile calculator.

Computes the complete numerological profile from birth date and full name:
- Life Path Number (Chemin de vie)
- Expression Number (Nombre d'expression)
- Intimate Number (Nombre intime / âme)
- Realization Number (Nombre de réalisation)
- Personal Year Number
- Personal Month Number
- Karmic Debt Detection (13, 14, 16, 19)
- Master Numbers (11, 22, 33)
"""

from __future__ import annotations

import json
import logging
import re
from datetime import date, datetime

from strands import tool

logger = logging.getLogger(__name__)

# ─── Pythagorean letter-to-number mapping ─────────────────────────────────────
PYTHAGOREAN: dict[str, int] = {
    "a": 1, "b": 2, "c": 3, "d": 4, "e": 5, "f": 6, "g": 7, "h": 8, "i": 9,
    "j": 1, "k": 2, "l": 3, "m": 4, "n": 5, "o": 6, "p": 7, "q": 8, "r": 9,
    "s": 1, "t": 2, "u": 3, "v": 4, "w": 5, "x": 6, "y": 7, "z": 8,
    # French accented vowels
    "é": 5, "è": 5, "ê": 5, "ë": 5, "à": 1, "â": 1, "ä": 1,
    "î": 9, "ï": 9, "ô": 6, "ö": 6, "ù": 3, "û": 3, "ü": 3, "ç": 3,
    "ñ": 5,  # Spanish
}

VOWELS = set("aeiouyéèêëàâäîïôöùûü")
KARMIC_DEBTS = {13, 14, 16, 19}
MASTER_NUMBERS = {11, 22, 33}

# ─── Number meanings ──────────────────────────────────────────────────────────
NUMBER_MEANINGS: dict[int, dict] = {
    1: {
        "fr": "Le Pionnier — Leadership, indépendance, originalité, courage",
        "en": "The Pioneer — Leadership, independence, originality, courage",
        "es": "El Pionero — Liderazgo, independencia, originalidad, coraje",
    },
    2: {
        "fr": "Le Diplomate — Coopération, sensibilité, patience, équilibre",
        "en": "The Diplomat — Cooperation, sensitivity, patience, balance",
        "es": "El Diplomático — Cooperación, sensibilidad, paciencia, equilibrio",
    },
    3: {
        "fr": "Le Créateur — Expression, joie, communication, créativité",
        "en": "The Creator — Expression, joy, communication, creativity",
        "es": "El Creador — Expresión, alegría, comunicación, creatividad",
    },
    4: {
        "fr": "Le Bâtisseur — Travail, ordre, stabilité, pragmatisme",
        "en": "The Builder — Work, order, stability, pragmatism",
        "es": "El Constructor — Trabajo, orden, estabilidad, pragmatismo",
    },
    5: {
        "fr": "L'Aventurier — Liberté, changement, adaptabilité, curiosité",
        "en": "The Adventurer — Freedom, change, adaptability, curiosity",
        "es": "El Aventurero — Libertad, cambio, adaptabilidad, curiosidad",
    },
    6: {
        "fr": "Le Gardien — Responsabilité, amour, famille, harmonie",
        "en": "The Nurturer — Responsibility, love, family, harmony",
        "es": "El Guardián — Responsabilidad, amor, familia, armonía",
    },
    7: {
        "fr": "Le Sage — Intuition, analyse, spiritualité, perfectionnisme",
        "en": "The Seeker — Intuition, analysis, spirituality, perfectionism",
        "es": "El Sabio — Intuición, análisis, espiritualidad, perfeccionismo",
    },
    8: {
        "fr": "L'Ambitieux — Pouvoir, réussite matérielle, autorité, ambition",
        "en": "The Achiever — Power, material success, authority, ambition",
        "es": "El Ambicioso — Poder, éxito material, autoridad, ambición",
    },
    9: {
        "fr": "L'Humaniste — Compassion, universalité, don de soi, sagesse",
        "en": "The Humanitarian — Compassion, universality, selflessness, wisdom",
        "es": "El Humanitario — Compasión, universalidad, abnegación, sabiduría",
    },
    11: {
        "fr": "Maître 11 — Illumination, intuition supérieure, révélation spirituelle",
        "en": "Master 11 — Illumination, higher intuition, spiritual revelation",
        "es": "Maestro 11 — Iluminación, intuición superior, revelación espiritual",
    },
    22: {
        "fr": "Maître 22 — Le Grand Bâtisseur — Réalisations concrètes à grande échelle",
        "en": "Master 22 — The Master Builder — Large-scale concrete achievements",
        "es": "Maestro 22 — El Gran Constructor — Logros concretos a gran escala",
    },
    33: {
        "fr": "Maître 33 — Le Maître Enseignant — Compassion universelle et don total",
        "en": "Master 33 — The Master Teacher — Universal compassion and total giving",
        "es": "Maestro 33 — El Maestro Enseñador — Compasión universal y entrega total",
    },
}

KARMIC_MEANINGS: dict[int, dict] = {
    13: {
        "fr": "Dette karmique 13 — Travail et effort : succès par la persévérance, éviter la paresse",
        "en": "Karmic Debt 13 — Work and effort: success through perseverance, avoid laziness",
        "es": "Deuda kármica 13 — Trabajo y esfuerzo: éxito por perseverancia, evitar la pereza",
    },
    14: {
        "fr": "Dette karmique 14 — Liberté et maîtrise de soi : maîtriser les excès et les addictions",
        "en": "Karmic Debt 14 — Freedom and self-mastery: overcoming excesses and addictions",
        "es": "Deuda kármica 14 — Libertad y autodominio: superar excesos y adicciones",
    },
    16: {
        "fr": "Dette karmique 16 — Transformation de l'ego : lâcher le contrôle pour renaître",
        "en": "Karmic Debt 16 — Ego transformation: releasing control to be reborn",
        "es": "Deuda kármica 16 — Transformación del ego: soltar el control para renacer",
    },
    19: {
        "fr": "Dette karmique 19 — Indépendance et utilisation du pouvoir : apprendre à recevoir l'aide",
        "en": "Karmic Debt 19 — Independence and power use: learning to receive help",
        "es": "Deuda kármica 19 — Independencia y uso del poder: aprender a recibir ayuda",
    },
}


# ─── Core computation functions ───────────────────────────────────────────────

def _normalize_name(name: str) -> str:
    """Normalize a name: lowercase, remove spaces/hyphens, keep letters."""
    return re.sub(r"[^a-záàâäéèêëîïôöùûüçñ]", "", name.lower())


def _letters_to_digits(name: str) -> list[int]:
    """Convert each letter in a name to its Pythagorean digit."""
    normalized = _normalize_name(name)
    return [PYTHAGOREAN.get(c, 0) for c in normalized]


def _reduce(n: int, preserve_master: bool = True) -> int:
    """Reduce a number to a single digit, preserving master numbers 11/22/33."""
    while n > 9:
        if preserve_master and n in MASTER_NUMBERS:
            break
        n = sum(int(d) for d in str(n))
    return n


def _reduce_with_karmic(n: int) -> tuple[int, int | None]:
    """Reduce tracking the intermediate value for karmic debt detection.

    Returns (reduced_value, karmic_debt_if_any).
    """
    karmic = None
    # First reduction step
    if n > 9:
        intermediate = sum(int(d) for d in str(n))
        if intermediate in KARMIC_DEBTS:
            karmic = intermediate
        n = _reduce(intermediate)
    return n, karmic


def _life_path(birth_date: str) -> tuple[int, int | None, list[int]]:
    """Compute life path number from DD/MM/YYYY.

    Returns (life_path, karmic_debt_or_none, [day_num, month_num, year_num]).
    """
    # Parse date
    parts = re.split(r"[/\-.]", birth_date.strip())
    if len(parts) != 3:
        raise ValueError(f"Invalid date format: {birth_date}")
    day, month, year = int(parts[0]), int(parts[1]), int(parts[2])

    day_num = _reduce(day)
    month_num = _reduce(month)
    year_sum = sum(int(d) for d in str(year))
    year_num = _reduce(year_sum)

    total = day_num + month_num + year_num
    life_path, karmic = _reduce_with_karmic(total)
    return life_path, karmic, [day_num, month_num, year_num]


def _expression_number(full_name: str) -> tuple[int, int | None]:
    """Compute expression number from full birth name (all letters)."""
    digits = _letters_to_digits(full_name)
    total = sum(digits)
    return _reduce_with_karmic(total)


def _intimate_number(full_name: str) -> tuple[int, int | None]:
    """Compute soul urge / intimate number (vowels only)."""
    normalized = _normalize_name(full_name)
    digits = [PYTHAGOREAN.get(c, 0) for c in normalized if c in VOWELS]
    total = sum(digits)
    return _reduce_with_karmic(total)


def _realization_number(full_name: str) -> tuple[int, int | None]:
    """Compute personality / realization number (consonants only)."""
    normalized = _normalize_name(full_name)
    digits = [PYTHAGOREAN.get(c, 0) for c in normalized if c not in VOWELS and c in PYTHAGOREAN]
    total = sum(digits)
    return _reduce_with_karmic(total)


def _personal_year(birth_date: str, reference_year: int | None = None) -> int:
    """Compute personal year number for the reference year (default: current year)."""
    parts = re.split(r"[/\-.]", birth_date.strip())
    day, month = int(parts[0]), int(parts[1])
    year = reference_year or date.today().year
    total = _reduce(day) + _reduce(month) + _reduce(sum(int(d) for d in str(year)))
    return _reduce(total)


def _personal_month(birth_date: str, reference_year: int | None = None) -> int:
    """Compute personal month number for the current month."""
    py = _personal_year(birth_date, reference_year)
    current_month = date.today().month
    return _reduce(py + current_month)


def _get_meaning(number: int, lang: str = "fr") -> str:
    """Get the meaning of a number in the specified language."""
    lang = lang if lang in ("fr", "en", "es") else "fr"
    entry = NUMBER_MEANINGS.get(number)
    if entry:
        return entry.get(lang, entry["fr"])
    return f"Nombre {number}"


def _get_karmic_meaning(karmic: int, lang: str = "fr") -> str:
    lang = lang if lang in ("fr", "en", "es") else "fr"
    entry = KARMIC_MEANINGS.get(karmic)
    if entry:
        return entry.get(lang, entry["fr"])
    return f"Dette karmique {karmic}"


# ─── Strands tool ─────────────────────────────────────────────────────────────

@tool
def calculate_numerology(
    birth_date: str,
    birth_name: str,
    language: str = "fr",
) -> str:
    """Calcule le profil numérologique complet à partir de la date de naissance et du prénom+nom complet.

    Calcule les nombres principaux selon la méthode pythagoricienne :
    - Chemin de vie (Life Path Number)
    - Nombre d'expression (Expression Number)
    - Nombre intime (Soul Urge / Intimate Number — voyelles)
    - Nombre de réalisation (Personality Number — consonnes)
    - Année personnelle et mois personnel en cours
    - Détection des nombres maîtres (11, 22, 33) et dettes karmiques (13, 14, 16, 19)

    Args:
        birth_date: Date de naissance au format JJ/MM/AAAA (ex: "15/03/1990").
        birth_name: Prénom ET nom complet à la naissance (ex: "Marie Dupont").
                    Utiliser le nom officiel sur l'acte de naissance, sans pseudonyme.
        language: Langue des interprétations — "fr", "en" ou "es". Défaut: "fr".

    Returns:
        JSON string avec le profil numérologique complet et les interprétations.
    """
    try:
        lang = language.lower()[:2]
        if lang not in ("fr", "en", "es"):
            lang = "fr"

        # Compute all numbers
        life_path, lp_karmic, lp_parts = _life_path(birth_date)
        expression, exp_karmic = _expression_number(birth_name)
        intimate, int_karmic = _intimate_number(birth_name)
        realization, real_karmic = _realization_number(birth_name)
        personal_year = _personal_year(birth_date)
        personal_month = _personal_month(birth_date)

        # Collect all karmic debts found
        karmic_debts = list({k for k in [lp_karmic, exp_karmic, int_karmic, real_karmic] if k})

        # Identify master numbers
        master_found = [n for n in [life_path, expression, intimate, realization] if n in MASTER_NUMBERS]

        def num_entry(n: int, karmic: int | None) -> dict:
            return {
                "value": n,
                "is_master": n in MASTER_NUMBERS,
                "karmic_debt": karmic,
                "meaning": _get_meaning(n, lang),
                "karmic_meaning": _get_karmic_meaning(karmic, lang) if karmic else None,
            }

        # Labels per language
        labels = {
            "fr": {
                "life_path": "Chemin de vie",
                "expression": "Nombre d'expression",
                "intimate": "Nombre intime (âme)",
                "realization": "Nombre de réalisation",
                "personal_year": "Année personnelle",
                "personal_month": "Mois personnel",
            },
            "en": {
                "life_path": "Life Path Number",
                "expression": "Expression Number",
                "intimate": "Soul Urge Number",
                "realization": "Personality Number",
                "personal_year": "Personal Year",
                "personal_month": "Personal Month",
            },
            "es": {
                "life_path": "Número de Camino de Vida",
                "expression": "Número de Expresión",
                "intimate": "Número del Alma",
                "realization": "Número de Personalidad",
                "personal_year": "Año Personal",
                "personal_month": "Mes Personal",
            },
        }[lang]

        result = {
            "input": {
                "birth_date": birth_date,
                "birth_name": birth_name,
                "language": lang,
            },
            "life_path": {
                "label": labels["life_path"],
                "components": {
                    "day": lp_parts[0],
                    "month": lp_parts[1],
                    "year": lp_parts[2],
                },
                **num_entry(life_path, lp_karmic),
            },
            "expression": {
                "label": labels["expression"],
                **num_entry(expression, exp_karmic),
            },
            "intimate": {
                "label": labels["intimate"],
                **num_entry(intimate, int_karmic),
            },
            "realization": {
                "label": labels["realization"],
                **num_entry(realization, real_karmic),
            },
            "personal_year": {
                "label": labels["personal_year"],
                "value": personal_year,
                "year": date.today().year,
                "meaning": _get_meaning(personal_year, lang),
            },
            "personal_month": {
                "label": labels["personal_month"],
                "value": personal_month,
                "month": date.today().month,
                "meaning": _get_meaning(personal_month, lang),
            },
            "karmic_debts": [
                {
                    "number": k,
                    "meaning": _get_karmic_meaning(k, lang),
                }
                for k in karmic_debts
            ],
            "master_numbers_found": master_found,
            "summary": _build_numerology_summary(
                life_path, expression, intimate, realization,
                personal_year, karmic_debts, lang,
            ),
        }

        logger.info(
            "Numerology computed for %s (birth: %s): LP=%d EXP=%d INT=%d REAL=%d PY=%d",
            birth_name, birth_date, life_path, expression, intimate, realization, personal_year,
        )

        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        logger.exception("Numerology computation error")
        return json.dumps({"error": f"Numerology error: {str(e)}"}, ensure_ascii=False)


def _build_numerology_summary(
    life_path: int, expression: int, intimate: int, realization: int,
    personal_year: int, karmic_debts: list[int], lang: str,
) -> str:
    """Build a short synthesis for the agent."""
    if lang == "en":
        parts = [
            f"Life Path {life_path} guides your soul's journey.",
            f"Expression {expression} reveals how you manifest your talents.",
            f"Soul Urge {intimate} reflects your deepest inner motivations.",
            f"Personality {realization} is how others perceive you.",
            f"Personal Year {personal_year}: {_get_meaning(personal_year, lang)}.",
        ]
        if karmic_debts:
            parts.append(f"Karmic debts present: {', '.join(str(k) for k in karmic_debts)} — past life lessons to integrate.")
    elif lang == "es":
        parts = [
            f"Camino de vida {life_path} guía el viaje de tu alma.",
            f"Expresión {expression} revela cómo manifiestas tus talentos.",
            f"Número del alma {intimate} refleja tus motivaciones más profundas.",
            f"Personalidad {realization} es cómo te perciben los demás.",
            f"Año personal {personal_year}: {_get_meaning(personal_year, lang)}.",
        ]
        if karmic_debts:
            parts.append(f"Deudas kármicas: {', '.join(str(k) for k in karmic_debts)} — lecciones de vidas pasadas a integrar.")
    else:
        parts = [
            f"Le chemin de vie {life_path} guide la mission de votre âme.",
            f"L'expression {expression} révèle comment vous manifestez vos talents.",
            f"Le nombre intime {intimate} reflète vos motivations profondes.",
            f"La réalisation {realization} est la façon dont les autres vous perçoivent.",
            f"Année personnelle {personal_year} : {_get_meaning(personal_year, lang)}.",
        ]
        if karmic_debts:
            parts.append(f"Dettes karmiques présentes : {', '.join(str(k) for k in karmic_debts)} — leçons de vies antérieures à intégrer.")

    return " ".join(parts)
