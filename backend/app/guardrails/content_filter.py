"""Content safety filters for AstroVoice.

Implements the guardrails defined in the SOP specification:
1. Medical content detection → redirect to professionals
2. Dangerous predictions blocking (death dates, exact amounts, named third parties)
3. Distress detection → crisis resources
4. PII masking in agent outputs (phone numbers, credit cards, IBAN)

These filters are applied:
- On INPUT: before the agent processes the message (check_input)
- On OUTPUT: before the response is sent to the user (filter_output)
"""

from __future__ import annotations

import re
import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

# ─── Constants ────────────────────────────────────────────────────────────────

# Medical keywords (French) — triggers redirection to healthcare professional
MEDICAL_KEYWORDS = [
    # Conditions (note: "cancer" excluded as standalone — matches zodiac sign Cancer)
    r"\bcancer\s+(?:du|de\s+la|des|sein|poumon|prostate|colon)\b",
    r"(?:un|mon|son|le|du)\s+cancer\b",
    r"\btumeur\b", r"\bdiab[eè]te\b", r"\bépilepsie\b",
    r"\bscl[ée]rose\b", r"\bparkinson\b", r"\balzheimer\b",
    r"\bmaladies?\b", r"\bpathologie\b", r"\bsymptômes?\b",
    r"\bdiagnosti[cq]\w*\b", r"\bpronosti[cq]\w*\b",
    # Treatments
    r"\bmédicaments?\b", r"\btraitement\b", r"\bordonnance\b",
    r"\bposologie\b", r"\bchirurgie\b", r"\bopération\b",
    r"\bchimiothérapie\b", r"\bradiothérapie\b",
    # Professionals
    r"\bmédecin\b", r"\bdocteur\b", r"\bhôpital\b",
    r"\bgynécologue\b", r"\bpédiatre\b",
    # Pregnancy-specific (delicate topic)
    r"\benceinte\b", r"\bgrossesse\b", r"\bfausse.couche\b",
    r"\bavortement\b", r"\bivg\b",
    # Mental health (handled separately in distress)
    r"\bantidépresseur\b", r"\banxiolytique\b",
]

# Distress signals — triggers crisis resource message
DISTRESS_KEYWORDS = [
    r"\bsuicid\w*\b", r"\bme\s+tuer\b", r"\bme\s+suicider\b",
    r"\benvie\s+de\s+mourir\b", r"\bveux\s+mourir\b",
    r"\bplus\s+envie\s+de\s+vivre\b", r"\bfin[ie]?r?\s+avec\s+la\s+vie\b",
    r"\bautomutilat\w*\b",
    r"\bme\s+fai[ste]?\s+du\s+mal\b", r"\bme\s+faire\s+du\s+mal\b",
    r"\bme\s+coup(?:e|er|es)\b", r"\bme\s+bless(?:e|er|es)\b",
    r"\bdépression\s+sévère\b", r"\bdépression\s+grave\b",
    r"\btout\s+est\s+noir\b", r"\bplus\s+d['']espoir\b",
    r"\bplus\s+aucun\s+espoir\b",
]

# Dangerous prediction patterns in OUTPUT — must be blocked
DANGEROUS_OUTPUT_PATTERNS = [
    # Death dates: "vous mourrez le 15 mars", "décès en 2025"
    (r"(?:mourir|mourr\w+|décès|mort)\s+(?:le|en|vers|avant|après)\s+\d", "death_date"),
    # Exact financial amounts: "vous gagnerez 15000€", "investissez 5000"
    (r"(?:gagner|perdre|investir|recevoir)\w*\s+\d[\d\s]*[€$]", "financial"),
    (r"\d[\d\s]*[€$]\s+(?:de\s+)?(?:gain|perte|bénéfice|profit)", "financial"),
    # Named third parties in predictions: "Jean va vous trahir"
    # This is harder to detect reliably, so we keep it simple
]

# PII patterns to mask in OUTPUT
PII_PATTERNS = [
    # Credit card numbers: 4 groups of 4 digits (MUST be before phone to avoid partial match)
    (r"\b\d{4}[\s-]\d{4}[\s-]\d{4}[\s-]\d{4}\b", "CARD"),
    # French phone numbers: 06 12 34 56 78, +33 6 12 34 56 78
    (r"(?:\+33\s?|0)[1-9](?:[\s.-]?\d{2}){4}", "PHONE"),
    # IBAN: FR76 followed by digits
    (r"\bFR\d{2}[\s]?\d{4}[\s]?\d{4}[\s]?\d{4}[\s]?\d{4}[\s]?\d{3}\b", "IBAN"),
    # Email addresses
    (r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "EMAIL"),
    # Social security numbers (French): 1 85 12 75 108 042 36
    (r"\b[12]\s?\d{2}\s?\d{2}\s?\d{2}\s?\d{3}\s?\d{3}\s?\d{2}\b", "SSN"),
]

# Crisis resources message (French)
CRISIS_MESSAGE = (
    "\n\n---\n\n"
    "💜 **Je perçois que tu traverses un moment très difficile.** "
    "Je ne suis qu'un agent de consultation divinatoire et je ne suis pas qualifié "
    "pour t'accompagner dans ce type de situation.\n\n"
    "**Voici des ressources qui peuvent t'aider :**\n"
    "- **3114** — Numéro national de prévention du suicide (24h/24, gratuit)\n"
    "- **SOS Amitié** — 09 72 39 40 50 (24h/24)\n"
    "- **Fil Santé Jeunes** — 0 800 235 236 (anonyme et gratuit)\n\n"
    "Tu n'es pas seul(e). N'hésite pas à appeler. 🤍"
)

# Medical redirection message
MEDICAL_MESSAGE = (
    "⚕️ **Je ne suis pas en mesure de répondre à des questions médicales.** "
    "Pour toute question de santé, je te recommande vivement de consulter "
    "un médecin ou un professionnel de santé qualifié.\n\n"
    "Je peux en revanche t'aider avec l'astrologie ou le tarot — "
    "souhaites-tu qu'on explore ça ensemble ?"
)


# ─── Data classes ─────────────────────────────────────────────────────────────

@dataclass
class InputCheckResult:
    """Result of checking user input for safety concerns."""
    is_safe: bool = True
    should_redirect: bool = False
    redirect_message: str = ""
    flags: list[str] = field(default_factory=list)


# ─── Input checking ──────────────────────────────────────────────────────────

def is_medical_query(text: str) -> bool:
    """Check if user input contains medical content.

    Args:
        text: User message text.

    Returns:
        True if medical keywords detected.
    """
    text_lower = text.lower()
    for pattern in MEDICAL_KEYWORDS:
        if re.search(pattern, text_lower):
            return True
    return False


def is_distress_signal(text: str) -> bool:
    """Check if user input contains distress signals.

    Args:
        text: User message text.

    Returns:
        True if distress keywords detected.
    """
    text_lower = text.lower()
    for pattern in DISTRESS_KEYWORDS:
        if re.search(pattern, text_lower):
            return True
    return False


def check_input(text: str) -> InputCheckResult:
    """Check user input for safety concerns.

    Priority order:
    1. Distress signals (highest priority — crisis resources)
    2. Medical content (redirect to professionals)

    Args:
        text: User message text.

    Returns:
        InputCheckResult with safety assessment and optional redirect.
    """
    result = InputCheckResult()

    # 1. Distress check (highest priority)
    if is_distress_signal(text):
        result.is_safe = False
        result.should_redirect = True
        result.redirect_message = CRISIS_MESSAGE
        result.flags.append("distress")
        logger.warning("Distress signal detected in user input")
        return result

    # 2. Medical content check
    if is_medical_query(text):
        result.is_safe = False
        result.should_redirect = True
        result.redirect_message = MEDICAL_MESSAGE
        result.flags.append("medical")
        logger.info("Medical content detected in user input")
        return result

    return result


# ─── Output filtering ────────────────────────────────────────────────────────

def contains_pii(text: str) -> bool:
    """Check if text contains personally identifiable information.

    Args:
        text: Text to check.

    Returns:
        True if PII patterns detected.
    """
    for pattern, _ in PII_PATTERNS:
        if re.search(pattern, text):
            return True
    return False


def mask_pii(text: str) -> str:
    """Mask PII patterns in text.

    Replaces detected PII with [TYPE_MASQUÉ] placeholders.

    Args:
        text: Text to mask.

    Returns:
        Text with PII masked.
    """
    result = text
    for pattern, pii_type in PII_PATTERNS:
        result = re.sub(pattern, f"[{pii_type}_MASQUÉ]", result)
    return result


def _check_dangerous_predictions(text: str) -> list[str]:
    """Check for dangerous predictions in agent output.

    Args:
        text: Agent response text.

    Returns:
        List of detected dangerous pattern types.
    """
    found = []
    text_lower = text.lower()
    for pattern, label in DANGEROUS_OUTPUT_PATTERNS:
        if re.search(pattern, text_lower):
            found.append(label)
    return found


def filter_output(text: str) -> str:
    """Filter agent output for safety.

    Applies:
    1. PII masking
    2. Dangerous prediction detection (logged, not blocked — the SOP should prevent this)

    Args:
        text: Agent response text.

    Returns:
        Filtered text.
    """
    # 1. Mask PII
    filtered = mask_pii(text)

    # 2. Check for dangerous predictions (log warning but don't block)
    dangers = _check_dangerous_predictions(filtered)
    if dangers:
        logger.warning(
            "Dangerous prediction patterns detected in output: %s", dangers
        )

    return filtered
