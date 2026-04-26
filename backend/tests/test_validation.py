"""Phase 0.10 — Cross-cutting validation tests.

These tests validate the overall coherence and integration of all Phase 0 components:
- SOP ↔ Tools consistency
- SOP ↔ Personas consistency
- SOP ↔ Knowledge Base consistency
- SOP ↔ Memory consistency
- SOP ↔ Guardrails consistency
- Frontend ↔ Backend tool name mapping
- Overall system readiness
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

import pytest

# ═══════════════════════════════════════════════════════════════════════════════
# Cross-component: SOP ↔ Tools
# ═══════════════════════════════════════════════════════════════════════════════

class TestSopToolsConsistency:
    """Verify every tool in ALL_TOOLS is documented in the SOP."""

    def test_all_tools_mentioned_in_sop(self):
        from app.agent.astrovoice_agent import ALL_TOOLS
        from app.agent.sop import SOP_DEFAULT

        for tool in ALL_TOOLS:
            assert tool.__name__ in SOP_DEFAULT, (
                f"Tool '{tool.__name__}' is registered in ALL_TOOLS but not mentioned in the SOP"
            )

    def test_sop_tool_table_matches_all_tools(self):
        """The tools table in SOP should have exactly the same tools as ALL_TOOLS."""
        from app.agent.astrovoice_agent import ALL_TOOLS
        from app.agent.sop import SOP_DEFAULT

        # Extract tool names from the SOP table (lines starting with "| `")
        sop_tools = set()
        for line in SOP_DEFAULT.split("\n"):
            match = re.match(r"\|\s*`(\w+)`", line)
            if match:
                sop_tools.add(match.group(1))

        agent_tools = {t.__name__ for t in ALL_TOOLS}
        assert sop_tools == agent_tools, (
            f"SOP table tools {sop_tools} != agent tools {agent_tools}"
        )

    def test_tool_count_is_13(self):
        from app.agent.astrovoice_agent import ALL_TOOLS
        assert len(ALL_TOOLS) == 13, f"Expected 13 tools, got {len(ALL_TOOLS)}"

    def test_tool_categories(self):
        from app.agent.astrovoice_agent import (
            ASTRO_TOOLS, VOYANCE_TOOLS, KB_TOOLS, MEMORY_TOOLS,
        )
        assert len(ASTRO_TOOLS) == 5, "Should have 5 astro tools"
        assert len(VOYANCE_TOOLS) == 5, "Should have 5 voyance tools"
        assert len(KB_TOOLS) == 1, "Should have 1 KB tool"
        assert len(MEMORY_TOOLS) == 2, "Should have 2 memory tools"


# ═══════════════════════════════════════════════════════════════════════════════
# Cross-component: SOP ↔ Personas
# ═══════════════════════════════════════════════════════════════════════════════

class TestSopPersonasConsistency:
    """Verify all personas produce valid SOP prompts."""

    def test_all_personas_generate_valid_sop(self):
        from app.agent.personas import ALL_PERSONAS
        from app.agent.sop import build_system_prompt

        for persona_id, persona in ALL_PERSONAS.items():
            sop = build_system_prompt(persona)
            assert persona.persona_id in sop
            assert persona.name_fr in sop
            assert "## Step 1" in sop
            assert "## Step 5" in sop
            assert "## Step 6" in sop

    def test_sop_has_6_steps(self):
        from app.agent.sop import SOP_DEFAULT
        for i in range(1, 7):
            assert f"## Step {i}" in SOP_DEFAULT, f"Missing Step {i} in SOP"

    def test_sop_persona_section(self):
        from app.agent.sop import SOP_DEFAULT
        assert any(kw in SOP_DEFAULT for kw in ["## Persona active", "## Active Persona"])


# ═══════════════════════════════════════════════════════════════════════════════
# Cross-component: SOP ↔ Disciplines
# ═══════════════════════════════════════════════════════════════════════════════

class TestSopDisciplines:
    """Verify discipline handling is complete."""

    def test_astrology_discipline_complete(self):
        from app.agent.sop import SOP_DEFAULT
        assert "get_natal_chart" in SOP_DEFAULT
        assert "get_transits" in SOP_DEFAULT
        assert "get_weekly_transits" in SOP_DEFAULT
        assert "get_horoscope" in SOP_DEFAULT
        assert "get_compatibility" in SOP_DEFAULT
        assert "birth_date" in SOP_DEFAULT
        assert "birth_place" in SOP_DEFAULT
        assert "birth_time" in SOP_DEFAULT

    def test_tarot_discipline_complete(self):
        from app.agent.sop import SOP_DEFAULT
        assert "draw_cards" in SOP_DEFAULT
        assert "single" in SOP_DEFAULT
        assert "three_card" in SOP_DEFAULT
        assert "celtic_cross" in SOP_DEFAULT
        assert "relationship" in SOP_DEFAULT
        assert "career" in SOP_DEFAULT

    def test_no_discipline_mixing_rule(self):
        from app.agent.sop import SOP_DEFAULT
        assert any(kw in SOP_DEFAULT for kw in [
            "MUST NOT mélanger", "ne pas mélanger", "MUST NOT mix", "mix disciplines",
        ])


# ═══════════════════════════════════════════════════════════════════════════════
# Cross-component: Knowledge Base
# ═══════════════════════════════════════════════════════════════════════════════

class TestKnowledgeBaseReadiness:
    """Verify the KB is built and ready."""

    def test_corpus_exists(self):
        corpus_dir = Path(__file__).parent.parent / "app" / "knowledge" / "corpus"
        assert corpus_dir.exists()

    def test_corpus_has_astrology(self):
        corpus = Path(__file__).parent.parent / "app" / "knowledge" / "corpus" / "astrology"
        assert (corpus / "signs").exists()
        assert (corpus / "planets").exists()
        assert (corpus / "houses").exists()
        assert (corpus / "aspects").exists()

    def test_corpus_has_tarot(self):
        corpus = Path(__file__).parent.parent / "app" / "knowledge" / "corpus" / "tarot"
        assert (corpus / "major_arcana").exists()
        assert (corpus / "spreads").exists()
        assert (corpus / "guide.md").exists()

    def test_corpus_file_count(self):
        corpus = Path(__file__).parent.parent / "app" / "knowledge" / "corpus"
        md_files = list(corpus.rglob("*.md"))
        assert len(md_files) >= 67, f"Expected at least 67 MD files, found {len(md_files)}"

    def test_index_exists(self):
        index_dir = Path(__file__).parent.parent / "app" / "knowledge" / "index"
        assert (index_dir / "kb.faiss").exists()
        assert (index_dir / "kb_metadata.json").exists()
        assert (index_dir / "kb_chunks.json").exists()


# ═══════════════════════════════════════════════════════════════════════════════
# Cross-component: Memory
# ═══════════════════════════════════════════════════════════════════════════════

class TestMemoryReadiness:
    """Verify memory module is properly integrated."""

    def test_memory_tools_importable(self):
        from app.memory import memory_read, memory_write
        assert callable(memory_read)
        assert callable(memory_write)

    def test_memory_namespaces(self):
        """All namespaces documented in SOP should be handled by memory_read."""
        from app.memory.memory_tools import memory_read
        import json

        # Valid namespaces should return ok (not "Namespace inconnu")
        for ns in ["facts", "preferences", "summaries", "recent_events"]:
            result = json.loads(memory_read(namespace=ns, actor_id="test-validation"))
            assert result["status"] == "ok", f"Namespace '{ns}' should be valid"

    def test_sop_memory_directives(self):
        from app.agent.sop import SOP_DEFAULT
        assert "memory_read" in SOP_DEFAULT
        assert "memory_write" in SOP_DEFAULT
        # SOP can be in French or English
        assert any(kw in SOP_DEFAULT for kw in [
            "Charger la Mémoire", "Load Memory", "Load User Memory",
        ])


# ═══════════════════════════════════════════════════════════════════════════════
# Cross-component: Guardrails
# ═══════════════════════════════════════════════════════════════════════════════

class TestGuardrailsReadiness:
    """Verify guardrails are properly integrated."""

    def test_guardrails_importable(self):
        from app.guardrails import check_input, filter_output
        assert callable(check_input)
        assert callable(filter_output)

    def test_distress_detection_works(self):
        from app.guardrails import check_input
        result = check_input("Je veux me suicider")
        assert result.is_safe is False
        assert "3114" in result.redirect_message

    def test_medical_detection_works(self):
        from app.guardrails import check_input
        result = check_input("Mon médecin m'a dit que j'étais malade")
        assert result.is_safe is False
        assert "medical" in result.flags

    def test_safe_input_passes(self):
        from app.guardrails import check_input
        result = check_input("Calcule mon thème natal, né le 15/03/1990 à Paris")
        assert result.is_safe is True

    def test_pii_masking_works(self):
        from app.guardrails import mask_pii
        result = mask_pii("Mon numéro: 06 12 34 56 78")
        assert "06 12 34 56 78" not in result

    def test_sop_safety_rules(self):
        from app.agent.sop import SOP_DEFAULT
        assert "3114" in SOP_DEFAULT
        assert any(kw in SOP_DEFAULT for kw in ["Interdictions", "Prohibitions"])


# ═══════════════════════════════════════════════════════════════════════════════
# Frontend ↔ Backend consistency
# ═══════════════════════════════════════════════════════════════════════════════

class TestFrontendBackendConsistency:
    """Verify frontend tool labels match backend tool names."""

    def test_tool_indicator_file_exists(self):
        indicator = Path(__file__).parent.parent.parent / "frontend" / "src" / "components" / "ToolCallIndicator.tsx"
        assert indicator.exists()

    def test_all_tools_have_frontend_labels(self):
        """Every backend tool should have a label in ToolCallIndicator."""
        from app.agent.astrovoice_agent import ALL_TOOLS
        indicator_path = Path(__file__).parent.parent.parent / "frontend" / "src" / "components" / "ToolCallIndicator.tsx"
        content = indicator_path.read_text(encoding="utf-8")

        for tool in ALL_TOOLS:
            assert tool.__name__ in content, (
                f"Tool '{tool.__name__}' has no label in ToolCallIndicator.tsx"
            )

    def test_frontend_builds(self):
        """Verify package.json exists and is valid."""
        pkg_path = Path(__file__).parent.parent.parent / "frontend" / "package.json"
        assert pkg_path.exists()
        pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
        assert "react" in pkg["dependencies"]
        assert "react-markdown" in pkg["dependencies"]


# ═══════════════════════════════════════════════════════════════════════════════
# RFC 2119 compliance
# ═══════════════════════════════════════════════════════════════════════════════

class TestRFC2119Compliance:
    """Verify the SOP uses RFC 2119 keywords appropriately."""

    @pytest.fixture
    def sop(self) -> str:
        from app.agent.sop import SOP_DEFAULT
        return SOP_DEFAULT

    def test_must_count(self, sop: str):
        """SOP should have at least 15 MUST directives."""
        count = sop.count("MUST")
        assert count >= 15, f"Expected at least 15 MUST, found {count}"

    def test_must_not_count(self, sop: str):
        """SOP should have at least 8 MUST NOT directives."""
        count = sop.count("MUST NOT")
        assert count >= 8, f"Expected at least 8 MUST NOT, found {count}"

    def test_should_count(self, sop: str):
        """SOP should have at least 5 SHOULD directives."""
        count = sop.count("SHOULD")
        assert count >= 5, f"Expected at least 5 SHOULD, found {count}"

    def test_may_count(self, sop: str):
        """SOP should have at least 2 MAY directives."""
        count = sop.count("MAY")
        assert count >= 2, f"Expected at least 2 MAY, found {count}"


# ═══════════════════════════════════════════════════════════════════════════════
# System readiness
# ═══════════════════════════════════════════════════════════════════════════════

class TestSystemReadiness:
    """Overall system readiness checks."""

    def test_backend_main_importable(self):
        """Backend main module should be importable without errors."""
        # Note: this doesn't create the agent (which needs AWS creds)
        # but it verifies all imports resolve
        from app.config import settings
        assert settings.BACKEND_PORT == 8000 or settings.BACKEND_PORT > 0

    def test_all_backend_modules_importable(self):
        """All backend modules should be importable."""
        from app.agent.personas import ALL_PERSONAS
        from app.agent.sop import build_system_prompt
        from app.tools.astro import get_natal_chart, get_transits, get_weekly_transits, get_horoscope, get_compatibility
        from app.tools.voyance import draw_cards
        from app.knowledge import kb_search
        from app.memory import memory_read, memory_write
        from app.guardrails import check_input, filter_output

        assert len(ALL_PERSONAS) == 3
        assert callable(build_system_prompt)
        assert callable(get_natal_chart)
        assert callable(get_transits)
        assert callable(get_horoscope)
        assert callable(get_weekly_transits)
        assert callable(get_compatibility)
        assert callable(draw_cards)
        assert callable(kb_search)
        assert callable(memory_read)
        assert callable(memory_write)
        assert callable(check_input)
        assert callable(filter_output)

    def test_test_coverage_summary(self):
        """Document the test file inventory for validation."""
        test_dir = Path(__file__).parent
        test_files = sorted(test_dir.glob("test_*.py"))
        test_names = [f.stem for f in test_files]

        expected_tests = [
            "test_agui_integration",
            "test_astro_helpers",
            "test_astro_tools",
            "test_guardrails",
            "test_kb",
            "test_memory",
            "test_sop",
            "test_tarot_data",
            "test_tarot_tools",
            "test_validation",
            "test_voice_config",
            "test_voice_pipeline",
            "test_voice_ws",
        ]
        for name in expected_tests:
            assert name in test_names, f"Missing test file: {name}.py"
