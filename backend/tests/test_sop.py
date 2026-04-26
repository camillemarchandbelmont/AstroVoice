"""Unit tests for SOP (system prompt) and personas."""

import pytest

from app.agent.personas import (
    ALL_PERSONAS,
    DEFAULT_PERSONA,
    MENTOR_SPIRITUEL,
    COACH_PSY_ASTRO,
    CLASSIQUE,
    Persona,
)
from app.agent.sop import (
    build_system_prompt,
    SOP_MENTOR_SPIRITUEL,
    SOP_COACH_PSY_ASTRO,
    SOP_CLASSIQUE,
    SOP_DEFAULT,
)


# ──────────────────────────────────────────────────────────────
# Personas
# ──────────────────────────────────────────────────────────────


class TestPersonas:
    """Validate persona definitions."""

    def test_three_personas_exist(self):
        assert len(ALL_PERSONAS) == 3

    def test_default_is_coach(self):
        assert DEFAULT_PERSONA.persona_id == "COACH_PSY_ASTRO"

    @pytest.mark.parametrize(
        "persona_id",
        ["MENTOR_SPIRITUEL", "COACH_PSY_ASTRO", "CLASSIQUE"],
    )
    def test_persona_in_registry(self, persona_id: str):
        assert persona_id in ALL_PERSONAS

    @pytest.mark.parametrize(
        "persona",
        [MENTOR_SPIRITUEL, COACH_PSY_ASTRO, CLASSIQUE],
    )
    def test_persona_has_required_fields(self, persona: Persona):
        assert len(persona.persona_id) > 0
        assert len(persona.name_fr) > 0
        assert len(persona.name_en) > 0
        assert len(persona.tone_description) > 50
        assert len(persona.greeting_example_fr) > 20

    def test_persona_is_frozen(self):
        with pytest.raises(AttributeError):
            COACH_PSY_ASTRO.persona_id = "HACKED"  # type: ignore[misc]

    def test_mentor_has_mystical_keywords(self):
        desc = MENTOR_SPIRITUEL.tone_description.lower()
        assert any(kw in desc for kw in ["mystique", "cosmos", "symbole", "spirituel"])

    def test_coach_has_empathetic_keywords(self):
        desc = COACH_PSY_ASTRO.tone_description.lower()
        assert any(kw in desc for kw in ["empathique", "bienveillance", "structuré", "coach"])

    def test_classique_has_pedagogical_keywords(self):
        desc = CLASSIQUE.tone_description.lower()
        assert any(kw in desc for kw in ["pédagogique", "neutre", "factuel", "précision"])


# ──────────────────────────────────────────────────────────────
# SOP system prompt
# ──────────────────────────────────────────────────────────────


class TestSOPStructure:
    """Validate the SOP system prompt structure and content."""

    def test_default_sop_is_coach(self):
        assert SOP_DEFAULT == SOP_COACH_PSY_ASTRO

    def test_three_sop_variants(self):
        assert SOP_MENTOR_SPIRITUEL != SOP_COACH_PSY_ASTRO
        assert SOP_COACH_PSY_ASTRO != SOP_CLASSIQUE
        assert SOP_MENTOR_SPIRITUEL != SOP_CLASSIQUE

    def test_build_with_none_returns_default(self):
        prompt = build_system_prompt(None)
        assert "COACH_PSY_ASTRO" in prompt

    @pytest.mark.parametrize(
        "persona_id",
        ["MENTOR_SPIRITUEL", "COACH_PSY_ASTRO", "CLASSIQUE"],
    )
    def test_persona_name_in_prompt(self, persona_id: str):
        persona = ALL_PERSONAS[persona_id]
        prompt = build_system_prompt(persona)
        assert persona.name_fr in prompt
        assert persona.persona_id in prompt


class TestSOPSteps:
    """Validate all SOP steps are present with correct keywords."""

    @pytest.fixture
    def sop(self) -> str:
        return SOP_DEFAULT

    def test_has_overview(self, sop: str):
        assert "## Overview" in sop

    def test_has_step_1(self, sop: str):
        assert "## Step 1" in sop
        # French or English keyword
        assert any(kw in sop for kw in ["Accueil", "Identification", "Load Memory", "Charger"])

    def test_has_step_2(self, sop: str):
        assert "## Step 2" in sop
        assert any(kw in sop for kw in ["Discipline", "discipline"])

    def test_has_step_3(self, sop: str):
        assert "## Step 3" in sop
        assert any(kw in sop for kw in ["Outil MCP", "Appeler", "Call", "MCP Tool"])

    def test_has_step_4(self, sop: str):
        assert "## Step 4" in sop
        assert any(kw in sop for kw in ["Contexte", "Enrichir", "Knowledge Base", "Enrich"])

    def test_has_step_5(self, sop: str):
        assert "## Step 5" in sop
        assert any(kw in sop for kw in ["Synthétiser", "Répondre", "Synthesize", "Respond"])

    def test_has_interdictions(self, sop: str):
        assert any(kw in sop for kw in ["Interdictions", "Prohibitions", "MUST NOT"])


class TestSOPToolReferences:
    """Ensure the SOP references all available tools."""

    @pytest.fixture
    def sop(self) -> str:
        return SOP_DEFAULT

    def test_references_get_natal_chart(self, sop: str):
        assert "get_natal_chart" in sop

    def test_references_get_transits(self, sop: str):
        assert "get_transits" in sop

    def test_references_get_horoscope(self, sop: str):
        assert "get_horoscope" in sop

    def test_references_draw_cards(self, sop: str):
        assert "draw_cards" in sop

    def test_references_spread_types(self, sop: str):
        for spread in ["single", "three_card", "celtic_cross", "relationship", "career"]:
            assert spread in sop, f"Spread type '{spread}' not in SOP"


class TestSOPRFC2119:
    """Verify RFC 2119 keywords are used properly."""

    @pytest.fixture
    def sop(self) -> str:
        return SOP_DEFAULT

    def test_uses_must(self, sop: str):
        assert sop.count("MUST") >= 10, "SOP should use MUST frequently"

    def test_uses_must_not(self, sop: str):
        assert sop.count("MUST NOT") >= 5, "SOP should have clear prohibitions"

    def test_uses_should(self, sop: str):
        assert sop.count("SHOULD") >= 3, "SOP should have recommendations"

    def test_uses_may(self, sop: str):
        assert sop.count("MAY") >= 1, "SOP should have optional behaviors"


class TestSOPSafetyRules:
    """Verify critical safety rules are present."""

    @pytest.fixture
    def sop(self) -> str:
        return SOP_DEFAULT

    def test_no_medical_predictions(self, sop: str):
        assert any(kw in sop.lower() for kw in ["médical", "santé", "medical", "healthcare"])

    def test_no_exact_dates(self, sop: str):
        assert any(kw in sop.lower() for kw in [
            "dates exactes", "date de décès", "exact life dates", "death date",
        ])

    def test_mental_health_redirect(self, sop: str):
        assert "3114" in sop, "SOP must include national suicide prevention number"

    def test_no_data_invention(self, sop: str):
        assert any(kw in sop.lower() for kw in ["inventer", "invention", "invent", "never invent"])

    def test_no_discipline_mixing(self, sop: str):
        assert any(kw in sop.lower() for kw in ["mélanger", "ne pas mélanger", "mix", "mixing"])


class TestSOPDisciplineRules:
    """Verify discipline-specific rules."""

    @pytest.fixture
    def sop(self) -> str:
        return SOP_DEFAULT

    def test_tarot_no_birth_data_required(self, sop: str):
        # The SOP should explicitly state tarot doesn't need birth data
        assert any(kw in sop for kw in [
            "MUST NOT demander les données de naissance",
            "MUST NOT demander",
            "MUST NOT ask for birth data",
        ])

    def test_astrology_needs_birth_data(self, sop: str):
        assert "birth_date" in sop
        assert "birth_place" in sop
        assert "birth_time" in sop

    def test_unknown_birth_time_handling(self, sop: str):
        assert "12:00" in sop, "SOP must specify default birth time"
        assert any(kw in sop.lower() for kw in ["approximat", "approximate"])

    def test_one_question_at_a_time(self, sop: str):
        assert any(kw in sop.lower() for kw in [
            "une question", "pas plusieurs questions",
            "one question", "one clarifying question",
        ])
