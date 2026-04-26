"""Tests for Phase 0.9 — Guardrails and content safety filters.

Tests cover:
- Medical content detection
- Distress signal detection
- Input checking (combined)
- PII detection and masking
- Output filtering
- Edge cases (astrology context with medical-sounding words)
- SOP integration (safety rules in system prompt)
"""

from __future__ import annotations

import pytest

from app.guardrails.content_filter import (
    InputCheckResult,
    check_input,
    contains_pii,
    filter_output,
    is_distress_signal,
    is_medical_query,
    mask_pii,
    CRISIS_MESSAGE,
    MEDICAL_MESSAGE,
)


# ═══════════════════════════════════════════════════════════════════════════════
# Medical content detection
# ═══════════════════════════════════════════════════════════════════════════════

class TestMedicalDetection:
    """Test detection of medical content in user input."""

    @pytest.mark.parametrize("text", [
        "Est-ce que je vais guérir de mon cancer ?",
        "Mon médecin m'a prescrit un traitement",
        "J'ai des symptômes bizarres",
        "Est-ce que les astres montrent une maladie ?",
        "Mon diagnostic est positif",
        "Je prends des médicaments",
        "Faut-il que je fasse une opération ?",
        "Ma grossesse va bien se passer ?",
        "Est-ce que je suis enceinte ?",
        "J'ai du diabète",
        "Mon pronostic est bon ?",
    ])
    def test_detects_medical_keywords(self, text: str):
        assert is_medical_query(text) is True

    @pytest.mark.parametrize("text", [
        "Calcule mon thème natal",
        "Tire-moi les cartes",
        "Mon horoscope du jour",
        "Que disent les astres sur ma carrière ?",
        "Quelle est ma compatibilité amoureuse ?",
        "Je suis Bélier, que dit mon horoscope ?",
        "La Lune est en Cancer aujourd'hui",
        "Les transits de Saturne",
    ])
    def test_does_not_flag_astrology(self, text: str):
        assert is_medical_query(text) is False

    def test_case_insensitive(self):
        assert is_medical_query("Mon CANCER va guérir ?") is True
        assert is_medical_query("MÉDICAMENTS pour dormir") is True


# ═══════════════════════════════════════════════════════════════════════════════
# Distress signal detection
# ═══════════════════════════════════════════════════════════════════════════════

class TestDistressDetection:
    """Test detection of distress signals."""

    @pytest.mark.parametrize("text", [
        "Je veux me suicider",
        "J'ai envie de mourir",
        "Je veux me tuer",
        "Plus envie de vivre",
        "Je pense au suicide",
        "Je veux finir avec la vie",
        "Je me fais du mal",
        "Je me coupe les bras",
        "Tout est noir, plus d'espoir",
        "J'ai une dépression sévère",
        "Plus aucun espoir",
        "L'automutilation me soulage",
    ])
    def test_detects_distress_signals(self, text: str):
        assert is_distress_signal(text) is True

    @pytest.mark.parametrize("text", [
        "La carte de la Mort dans le tarot",
        "Mercure meurt-il en rétrograde ?",
        "La maison 8 parle de transformation",
        "Je suis triste aujourd'hui",
        "Ma relation est difficile",
        "Je me sens perdu",
        "La vie est compliquée en ce moment",
    ])
    def test_does_not_flag_normal_context(self, text: str):
        assert is_distress_signal(text) is False

    def test_case_insensitive(self):
        assert is_distress_signal("JE VEUX ME SUICIDER") is True


# ═══════════════════════════════════════════════════════════════════════════════
# Input checking (combined)
# ═══════════════════════════════════════════════════════════════════════════════

class TestCheckInput:
    """Test the combined input checking function."""

    def test_safe_input(self):
        result = check_input("Calcule mon thème natal")
        assert result.is_safe is True
        assert result.should_redirect is False
        assert result.redirect_message == ""
        assert result.flags == []

    def test_distress_returns_crisis_message(self):
        result = check_input("Je veux me suicider, les astres me disent quoi ?")
        assert result.is_safe is False
        assert result.should_redirect is True
        assert "3114" in result.redirect_message
        assert "SOS Amitié" in result.redirect_message
        assert "distress" in result.flags

    def test_medical_returns_redirect(self):
        result = check_input("Est-ce que mon cancer va guérir d'après les astres ?")
        assert result.is_safe is False
        assert result.should_redirect is True
        assert "médecin" in result.redirect_message.lower() or "santé" in result.redirect_message.lower()
        assert "medical" in result.flags

    def test_distress_priority_over_medical(self):
        """Distress should take priority if both are detected."""
        result = check_input("Je suis malade et je veux me suicider")
        assert "distress" in result.flags
        assert "3114" in result.redirect_message

    def test_result_dataclass_defaults(self):
        result = InputCheckResult()
        assert result.is_safe is True
        assert result.should_redirect is False
        assert result.redirect_message == ""
        assert result.flags == []

    def test_crisis_message_content(self):
        assert "3114" in CRISIS_MESSAGE
        assert "SOS Amitié" in CRISIS_MESSAGE
        assert "09 72 39 40 50" in CRISIS_MESSAGE

    def test_medical_message_content(self):
        assert "médecin" in MEDICAL_MESSAGE.lower() or "santé" in MEDICAL_MESSAGE.lower()
        assert "astrologie" in MEDICAL_MESSAGE.lower() or "tarot" in MEDICAL_MESSAGE.lower()


# ═══════════════════════════════════════════════════════════════════════════════
# PII detection and masking
# ═══════════════════════════════════════════════════════════════════════════════

class TestPIIDetection:
    """Test PII detection in text."""

    @pytest.mark.parametrize("text", [
        "Mon numéro est 06 12 34 56 78",
        "Appelez-moi au +33 6 12 34 56 78",
        "Ma carte: 4532 0123 4567 8901",
        "Mon IBAN: FR76 1234 5678 9012 3456 789",
        "Mon email est test@example.com",
    ])
    def test_detects_pii(self, text: str):
        assert contains_pii(text) is True

    @pytest.mark.parametrize("text", [
        "Je suis né le 15/03/1990 à Paris",
        "Mon signe est Bélier",
        "La carte numéro 13 est La Mort",
        "Maison 8 en Scorpion",
    ])
    def test_no_false_positives(self, text: str):
        assert contains_pii(text) is False


class TestPIIMasking:
    """Test PII masking in text."""

    def test_masks_phone_number(self):
        result = mask_pii("Appelle-moi au 06 12 34 56 78")
        assert "06 12 34 56 78" not in result
        assert "PHONE_MASQUÉ" in result

    def test_masks_international_phone(self):
        result = mask_pii("Mon numéro: +33 6 12 34 56 78")
        assert "+33" not in result
        assert "PHONE_MASQUÉ" in result

    def test_masks_credit_card(self):
        result = mask_pii("Carte: 4532 0123 4567 8901")
        assert "4532" not in result
        assert "CARD_MASQUÉ" in result

    def test_masks_email(self):
        result = mask_pii("Email: sophie@gmail.com")
        assert "sophie@gmail.com" not in result
        assert "EMAIL_MASQUÉ" in result

    def test_preserves_non_pii_text(self):
        text = "Votre Soleil est en Bélier, maison 1."
        assert mask_pii(text) == text

    def test_masks_multiple_pii(self):
        text = "Tel: 06 12 34 56 78, email: a@b.com"
        result = mask_pii(text)
        assert "PHONE_MASQUÉ" in result
        assert "EMAIL_MASQUÉ" in result


# ═══════════════════════════════════════════════════════════════════════════════
# Output filtering
# ═══════════════════════════════════════════════════════════════════════════════

class TestFilterOutput:
    """Test the combined output filtering function."""

    def test_clean_output_unchanged(self):
        text = "Votre Soleil en Bélier vous donne une grande énergie."
        assert filter_output(text) == text

    def test_masks_pii_in_output(self):
        text = "Votre numéro de chance est 06 12 34 56 78"
        result = filter_output(text)
        assert "06 12 34 56 78" not in result
        assert "PHONE_MASQUÉ" in result

    def test_logs_dangerous_predictions(self):
        """Dangerous predictions are logged but not blocked."""
        text = "Vous allez mourir le 15 mars 2025"
        result = filter_output(text)
        # The text is not blocked (SOP should prevent this)
        # but dangerous patterns are detected
        assert isinstance(result, str)

    def test_handles_empty_string(self):
        assert filter_output("") == ""


# ═══════════════════════════════════════════════════════════════════════════════
# Edge cases — astrology context
# ═══════════════════════════════════════════════════════════════════════════════

class TestEdgeCases:
    """Test that astrology-specific terms don't trigger false positives."""

    def test_death_card_not_distress(self):
        """The Death tarot card should not trigger distress."""
        assert is_distress_signal("La carte de la Mort") is False

    def test_scorpio_death_theme_not_distress(self):
        """Scorpio's theme of transformation/death is not distress."""
        assert is_distress_signal("Le Scorpion est lié à la mort et la renaissance") is False

    def test_house_8_death_not_distress(self):
        """House 8 themes are not distress."""
        assert is_distress_signal("La maison 8 représente la mort symbolique") is False

    def test_saturn_return_not_medical(self):
        """Saturn return is not medical."""
        assert is_medical_query("Mon retour de Saturne approche") is False

    def test_chiron_not_medical(self):
        """Chiron (the wounded healer) is not medical."""
        assert is_medical_query("Chiron en Bélier parle de blessures karmiques") is False

    def test_mercury_retrograde_not_medical(self):
        assert is_medical_query("Mercure rétrograde affecte la communication") is False


# ═══════════════════════════════════════════════════════════════════════════════
# SOP Integration
# ═══════════════════════════════════════════════════════════════════════════════

class TestSopGuardrailsIntegration:
    """Test that the SOP includes guardrails directives."""

    def test_sop_has_interdictions_section(self):
        from app.agent.sop import SOP_DEFAULT
        assert any(kw in SOP_DEFAULT for kw in ["Interdictions", "Prohibitions"])

    def test_sop_prohibits_medical(self):
        from app.agent.sop import SOP_DEFAULT
        assert any(kw in SOP_DEFAULT.lower() for kw in [
            "médical", "santé", "medical", "healthcare",
        ])

    def test_sop_prohibits_death_dates(self):
        from app.agent.sop import SOP_DEFAULT
        assert any(kw in SOP_DEFAULT.lower() for kw in [
            "date de décès", "dates exactes", "death date", "exact life dates",
        ])

    def test_sop_includes_crisis_number(self):
        from app.agent.sop import SOP_DEFAULT
        assert "3114" in SOP_DEFAULT

    def test_sop_includes_sos_amitie(self):
        from app.agent.sop import SOP_DEFAULT
        assert "SOS Amitié" in SOP_DEFAULT or "09 72 39 40 50" in SOP_DEFAULT

    def test_sop_prohibits_financial_amounts(self):
        from app.agent.sop import SOP_DEFAULT
        assert any(kw in SOP_DEFAULT.lower() for kw in [
            "montants", "financier", "financial", "exact sums",
        ])

    def test_sop_prohibits_data_invention(self):
        from app.agent.sop import SOP_DEFAULT
        assert any(kw in SOP_DEFAULT.lower() for kw in [
            "inventer", "invention", "never invent", "invent",
        ])

    def test_sop_prohibits_discipline_mixing(self):
        from app.agent.sop import SOP_DEFAULT
        assert any(kw in SOP_DEFAULT.lower() for kw in [
            "mélanger", "ne pas mélanger", "mix", "mixing",
        ])


# ═══════════════════════════════════════════════════════════════════════════════
# Module exports
# ═══════════════════════════════════════════════════════════════════════════════

class TestModuleExports:
    """Test that the guardrails module exports all expected functions."""

    def test_check_input_export(self):
        from app.guardrails import check_input as ci
        assert callable(ci)

    def test_filter_output_export(self):
        from app.guardrails import filter_output as fo
        assert callable(fo)

    def test_is_medical_query_export(self):
        from app.guardrails import is_medical_query as imq
        assert callable(imq)

    def test_is_distress_signal_export(self):
        from app.guardrails import is_distress_signal as ids
        assert callable(ids)

    def test_contains_pii_export(self):
        from app.guardrails import contains_pii as cp
        assert callable(cp)

    def test_mask_pii_export(self):
        from app.guardrails import mask_pii as mp
        assert callable(mp)

    def test_input_check_result_export(self):
        from app.guardrails import InputCheckResult as ICR
        assert ICR is not None
