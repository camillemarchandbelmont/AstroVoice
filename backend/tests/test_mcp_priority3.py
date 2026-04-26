"""Tests pour la Priorité 3 — MCP Resources, Prompts et Apps.

Vérifie :
- MCP Resources : 9 schémas URI (astro://, tarot://, numerology://, runes://, oracle://, ui://)
- MCP Prompts : 11 templates multilingues (FR/EN/ES) pour chaque discipline
- MCP Apps : 2 applications HTML/SVG interactives
- Imports et intégrité du module combined_server.py
"""

from __future__ import annotations

import json

import pytest


# ── helpers ──────────────────────────────────────────────────────────────────

def _import_server():
    """Importe le combined_server sans démarrer MCP."""
    import importlib
    return importlib.import_module("app.mcp.combined_server")


# ═════════════════════════════════════════════════════════════════════════════
# Module import
# ═════════════════════════════════════════════════════════════════════════════

class TestModuleImport:
    """Le module combined_server doit s'importer sans erreur."""

    def test_server_imports(self):
        srv = _import_server()
        assert srv is not None

    def test_mcp_instance_exists(self):
        srv = _import_server()
        assert hasattr(srv, "mcp")

    def test_all_resource_handlers_exist(self):
        srv = _import_server()
        expected = [
            "get_sign_resource",
            "get_planet_resource",
            "get_house_resource",
            "get_aspect_resource",
            "get_tarot_card_resource",
            "get_tarot_spread_resource",
            "get_numerology_number_resource",
            "get_rune_resource",
            "get_lenormand_card_resource",
            "get_natal_chart_wheel_app",
            "get_tarot_card_reveal_app",
        ]
        for name in expected:
            assert hasattr(srv, name), f"Missing resource handler: {name}"

    def test_all_prompt_handlers_exist(self):
        srv = _import_server()
        expected = [
            "natal_chart_narrative_fr",
            "natal_chart_narrative_en",
            "natal_chart_narrative_es",
            "tarot_spread_narrative_fr",
            "tarot_spread_narrative_en",
            "tarot_spread_narrative_es",
            "numerology_reading_fr",
            "numerology_reading_en",
            "runes_casting_narrative_fr",
            "oracle_reading_fr",
            "daily_guidance_fr",
            "daily_guidance_en",
            "daily_guidance_es",
        ]
        for name in expected:
            assert hasattr(srv, name), f"Missing prompt handler: {name}"

    def test_all_tool_handlers_exist(self):
        srv = _import_server()
        expected = [
            "get_natal_chart", "get_transits", "get_weekly_transits",
            "get_horoscope", "get_compatibility",
            "draw_cards", "calculate_numerology", "draw_runes",
            "draw_oracle", "channel_intuitive",
            "kb_search", "memory_read", "memory_write",
        ]
        for name in expected:
            assert hasattr(srv, name), f"Missing tool handler: {name}"


# ═════════════════════════════════════════════════════════════════════════════
# RESOURCES — Astrology Signs
# ═════════════════════════════════════════════════════════════════════════════

class TestAstroSignsResource:
    """astro://signs/{sign_name}"""

    def test_aries_returns_valid_json(self):
        from app.mcp.combined_server import get_sign_resource
        result = json.loads(get_sign_resource("aries"))
        assert "name_fr" in result
        assert result["name_fr"] == "Bélier"

    def test_scorpio_element_is_water(self):
        from app.mcp.combined_server import get_sign_resource
        result = json.loads(get_sign_resource("scorpio"))
        assert result["element"] == "eau"

    def test_all_12_signs_return_data(self):
        from app.mcp.combined_server import get_sign_resource
        signs = ["aries", "taurus", "gemini", "cancer", "leo", "virgo",
                 "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces"]
        for sign in signs:
            result = json.loads(get_sign_resource(sign))
            assert "name_fr" in result, f"No name_fr for {sign}"
            assert "element" in result
            assert "keywords" in result

    def test_sign_has_required_fields(self):
        from app.mcp.combined_server import get_sign_resource
        result = json.loads(get_sign_resource("leo"))
        for field in ["name_fr", "name_en", "symbol", "element", "modality", "ruler", "keywords", "description_fr"]:
            assert field in result, f"Missing field: {field}"

    def test_unknown_sign_returns_error(self):
        from app.mcp.combined_server import get_sign_resource
        result = json.loads(get_sign_resource("unknown_sign"))
        assert "error" in result
        assert "available" in result

    def test_case_insensitive_lookup(self):
        from app.mcp.combined_server import get_sign_resource
        result = json.loads(get_sign_resource("ARIES"))
        assert "name_fr" in result


# ═════════════════════════════════════════════════════════════════════════════
# RESOURCES — Planets
# ═════════════════════════════════════════════════════════════════════════════

class TestPlanetsResource:
    """astro://planets/{planet}"""

    def test_soleil_returns_data(self):
        from app.mcp.combined_server import get_planet_resource
        result = json.loads(get_planet_resource("soleil"))
        assert result["name_fr"] == "Soleil"
        assert result["symbol"] == "☉"

    def test_all_10_planets_present(self):
        from app.mcp.combined_server import get_planet_resource
        planets = ["soleil", "lune", "mercure", "venus", "mars",
                   "jupiter", "saturne", "uranus", "neptune", "pluton"]
        for planet in planets:
            result = json.loads(get_planet_resource(planet))
            assert "name_fr" in result, f"No data for {planet}"

    def test_planet_has_required_fields(self):
        from app.mcp.combined_server import get_planet_resource
        result = json.loads(get_planet_resource("mars"))
        for field in ["name_fr", "name_en", "symbol", "type", "rules", "keywords", "description_fr"]:
            assert field in result

    def test_unknown_planet_returns_error(self):
        from app.mcp.combined_server import get_planet_resource
        result = json.loads(get_planet_resource("eris"))
        assert "error" in result


# ═════════════════════════════════════════════════════════════════════════════
# RESOURCES — Houses
# ═════════════════════════════════════════════════════════════════════════════

class TestHousesResource:
    """astro://houses/{n}"""

    def test_house_1_returns_data(self):
        from app.mcp.combined_server import get_house_resource
        result = json.loads(get_house_resource("1"))
        assert result["house"] == 1
        assert "Ascendant" in result["name_fr"]

    def test_all_12_houses_return_data(self):
        from app.mcp.combined_server import get_house_resource
        for n in range(1, 13):
            result = json.loads(get_house_resource(str(n)))
            assert "house" in result
            assert result["house"] == n

    def test_house_out_of_range_returns_error(self):
        from app.mcp.combined_server import get_house_resource
        result = json.loads(get_house_resource("13"))
        assert "error" in result

    def test_house_invalid_value_returns_error(self):
        from app.mcp.combined_server import get_house_resource
        result = json.loads(get_house_resource("abc"))
        assert "error" in result

    def test_house_has_keywords(self):
        from app.mcp.combined_server import get_house_resource
        result = json.loads(get_house_resource("7"))
        assert "keywords" in result
        assert len(result["keywords"]) > 0


# ═════════════════════════════════════════════════════════════════════════════
# RESOURCES — Aspects
# ═════════════════════════════════════════════════════════════════════════════

class TestAspectsResource:
    """astro://aspects/{aspect}"""

    def test_conjonction_returns_data(self):
        from app.mcp.combined_server import get_aspect_resource
        result = json.loads(get_aspect_resource("conjonction"))
        assert result["angle"] == 0
        assert "description_fr" in result

    def test_trigone_is_harmonious(self):
        from app.mcp.combined_server import get_aspect_resource
        result = json.loads(get_aspect_resource("trigone"))
        assert "harmonieux" in result["nature"]

    def test_all_6_aspects_present(self):
        from app.mcp.combined_server import get_aspect_resource
        aspects = ["conjonction", "sextile", "carre", "trigone", "opposition", "quinconce"]
        for asp in aspects:
            result = json.loads(get_aspect_resource(asp))
            assert "angle" in result, f"No angle for {asp}"

    def test_unknown_aspect_returns_error(self):
        from app.mcp.combined_server import get_aspect_resource
        result = json.loads(get_aspect_resource("quintile"))
        assert "error" in result


# ═════════════════════════════════════════════════════════════════════════════
# RESOURCES — Tarot Cards
# ═════════════════════════════════════════════════════════════════════════════

class TestTarotCardResource:
    """tarot://cards/{card_id}"""

    def test_major_00_le_mat(self):
        from app.mcp.combined_server import get_tarot_card_resource
        result = json.loads(get_tarot_card_resource("major_00"))
        assert result["name_fr"] == "Le Mat"
        assert result["arcana"] == "major"

    def test_card_has_image_url(self):
        from app.mcp.combined_server import get_tarot_card_resource
        result = json.loads(get_tarot_card_resource("major_01"))
        assert "image_url" in result
        assert result["image_url"] == "/tarot/major_01.jpg"

    def test_minor_card_wands_01(self):
        from app.mcp.combined_server import get_tarot_card_resource
        result = json.loads(get_tarot_card_resource("wands_01"))
        assert result["arcana"] == "minor"
        assert result["suit"] == "wands"

    def test_card_has_keywords(self):
        from app.mcp.combined_server import get_tarot_card_resource
        result = json.loads(get_tarot_card_resource("major_10"))
        assert "keywords_upright" in result
        assert len(result["keywords_upright"]) > 0

    def test_unknown_card_returns_error(self):
        from app.mcp.combined_server import get_tarot_card_resource
        result = json.loads(get_tarot_card_resource("major_99"))
        assert "error" in result


# ═════════════════════════════════════════════════════════════════════════════
# RESOURCES — Tarot Spreads
# ═════════════════════════════════════════════════════════════════════════════

class TestTarotSpreadsResource:
    """tarot://spreads/{spread_type}"""

    def test_three_card_spread(self):
        from app.mcp.combined_server import get_tarot_spread_resource
        result = json.loads(get_tarot_spread_resource("three_card"))
        assert result["card_count"] == 3
        assert len(result["positions"]) == 3

    def test_celtic_cross_has_10_positions(self):
        from app.mcp.combined_server import get_tarot_spread_resource
        result = json.loads(get_tarot_spread_resource("celtic_cross"))
        assert result["card_count"] == 10
        assert len(result["positions"]) == 10

    def test_all_5_spread_types(self):
        from app.mcp.combined_server import get_tarot_spread_resource
        spreads = ["single", "three_card", "celtic_cross", "relationship", "career"]
        for spread in spreads:
            result = json.loads(get_tarot_spread_resource(spread))
            assert "positions" in result, f"No positions for {spread}"

    def test_unknown_spread_returns_error(self):
        from app.mcp.combined_server import get_tarot_spread_resource
        result = json.loads(get_tarot_spread_resource("horseshoe"))
        assert "error" in result
        assert "available" in result


# ═════════════════════════════════════════════════════════════════════════════
# RESOURCES — Numerology
# ═════════════════════════════════════════════════════════════════════════════

class TestNumerologyResource:
    """numerology://numbers/{n}"""

    def test_number_1(self):
        from app.mcp.combined_server import get_numerology_number_resource
        result = json.loads(get_numerology_number_resource("1"))
        assert result["number"] == 1
        assert result["is_master"] is False

    def test_master_number_11(self):
        from app.mcp.combined_server import get_numerology_number_resource
        result = json.loads(get_numerology_number_resource("11"))
        assert result["is_master"] is True
        assert result["number"] == 11

    def test_master_number_22(self):
        from app.mcp.combined_server import get_numerology_number_resource
        result = json.loads(get_numerology_number_resource("22"))
        assert result["is_master"] is True

    def test_master_number_33(self):
        from app.mcp.combined_server import get_numerology_number_resource
        result = json.loads(get_numerology_number_resource("33"))
        assert result["is_master"] is True

    def test_all_base_numbers_1_to_9(self):
        from app.mcp.combined_server import get_numerology_number_resource
        for n in range(1, 10):
            result = json.loads(get_numerology_number_resource(str(n)))
            assert result["number"] == n
            assert "keywords" in result

    def test_number_has_life_path_fr(self):
        from app.mcp.combined_server import get_numerology_number_resource
        result = json.loads(get_numerology_number_resource("7"))
        assert "life_path_fr" in result

    def test_invalid_number_returns_error(self):
        from app.mcp.combined_server import get_numerology_number_resource
        result = json.loads(get_numerology_number_resource("13"))
        assert "error" in result

    def test_non_numeric_returns_error(self):
        from app.mcp.combined_server import get_numerology_number_resource
        result = json.loads(get_numerology_number_resource("abc"))
        assert "error" in result


# ═════════════════════════════════════════════════════════════════════════════
# RESOURCES — Runes
# ═════════════════════════════════════════════════════════════════════════════

class TestRunesResource:
    """runes://futhark/{rune_id}"""

    def test_fehu_returns_data(self):
        from app.mcp.combined_server import get_rune_resource
        result = json.loads(get_rune_resource("fehu"))
        assert result["rune_id"] == "fehu"
        assert result["symbol"] == "ᚠ"

    def test_rune_has_required_fields(self):
        from app.mcp.combined_server import get_rune_resource
        result = json.loads(get_rune_resource("uruz"))
        for field in ["rune_id", "symbol", "name", "name_fr", "aett",
                      "keywords_upright", "meaning_fr", "reversed_meaning_fr"]:
            assert field in result, f"Missing field: {field}"

    def test_all_24_runes_present(self):
        from app.mcp.combined_server import get_rune_resource
        rune_ids = [
            "fehu", "uruz", "thurisaz", "ansuz", "raido", "kenaz",
            "gebo", "wunjo", "hagalaz", "nauthiz", "isa", "jera",
            "eihwaz", "perthro", "algiz", "sowilo", "tiwaz", "berkano",
            "ehwaz", "mannaz", "laguz", "ingwaz", "dagaz", "othala",
        ]
        for rune_id in rune_ids:
            result = json.loads(get_rune_resource(rune_id))
            assert "symbol" in result, f"No data for rune: {rune_id}"

    def test_unknown_rune_returns_error(self):
        from app.mcp.combined_server import get_rune_resource
        result = json.loads(get_rune_resource("bindrune"))
        assert "error" in result

    def test_case_insensitive(self):
        from app.mcp.combined_server import get_rune_resource
        result = json.loads(get_rune_resource("FEHU"))
        assert result["rune_id"] == "fehu"


# ═════════════════════════════════════════════════════════════════════════════
# RESOURCES — Oracle Lenormand
# ═════════════════════════════════════════════════════════════════════════════

class TestLenormandResource:
    """oracle://lenormand/{card_id}"""

    def test_card_1_by_number(self):
        from app.mcp.combined_server import get_lenormand_card_resource
        result = json.loads(get_lenormand_card_resource("1"))
        assert result["number"] == 1
        assert "name_fr" in result

    def test_card_has_required_fields(self):
        from app.mcp.combined_server import get_lenormand_card_resource
        result = json.loads(get_lenormand_card_resource("1"))
        for field in ["card_id", "number", "name_fr", "name_en", "symbol",
                      "keywords_fr", "meaning_fr"]:
            assert field in result, f"Missing field: {field}"

    def test_card_by_text_id(self):
        from app.mcp.combined_server import get_lenormand_card_resource
        result = json.loads(get_lenormand_card_resource("len_01"))
        assert result["number"] == 1

    def test_unknown_card_returns_error(self):
        from app.mcp.combined_server import get_lenormand_card_resource
        result = json.loads(get_lenormand_card_resource("99"))
        assert "error" in result


# ═════════════════════════════════════════════════════════════════════════════
# PROMPTS — Natal Chart
# ═════════════════════════════════════════════════════════════════════════════

class TestNatalChartPrompts:
    """Prompts multilingues pour le thème natal."""

    def test_natal_fr_returns_string(self):
        from app.mcp.combined_server import natal_chart_narrative_fr
        result = natal_chart_narrative_fr(name="Marie", sun_sign="Scorpion")
        assert isinstance(result, str)
        assert len(result) > 100

    def test_natal_fr_contains_name(self):
        from app.mcp.combined_server import natal_chart_narrative_fr
        result = natal_chart_narrative_fr(name="Alice", sun_sign="Bélier")
        assert "Alice" in result

    def test_natal_fr_contains_sign(self):
        from app.mcp.combined_server import natal_chart_narrative_fr
        result = natal_chart_narrative_fr(sun_sign="Cancer")
        assert "Cancer" in result

    def test_natal_en_returns_english_directives(self):
        from app.mcp.combined_server import natal_chart_narrative_en
        result = natal_chart_narrative_en(sun_sign="Scorpio")
        assert "NARRATION DIRECTIVES" in result
        assert "Scorpio" in result

    def test_natal_es_returns_spanish_directives(self):
        from app.mcp.combined_server import natal_chart_narrative_es
        result = natal_chart_narrative_es(sun_sign="Escorpio")
        assert "DIRECTIVAS" in result
        assert "Escorpio" in result

    def test_natal_fr_empty_args_still_works(self):
        from app.mcp.combined_server import natal_chart_narrative_fr
        result = natal_chart_narrative_fr()
        assert isinstance(result, str)
        assert len(result) > 50


# ═════════════════════════════════════════════════════════════════════════════
# PROMPTS — Tarot Spread
# ═════════════════════════════════════════════════════════════════════════════

class TestTarotSpreadPrompts:

    def test_tarot_fr_with_question(self):
        from app.mcp.combined_server import tarot_spread_narrative_fr
        result = tarot_spread_narrative_fr(spread_type="celtic_cross", question="Mon avenir professionnel")
        assert "Mon avenir professionnel" in result
        assert "celtic_cross" in result

    def test_tarot_en_contains_directives(self):
        from app.mcp.combined_server import tarot_spread_narrative_en
        result = tarot_spread_narrative_en()
        assert "NARRATION DIRECTIVES" in result

    def test_tarot_es_contains_directives(self):
        from app.mcp.combined_server import tarot_spread_narrative_es
        result = tarot_spread_narrative_es()
        assert "DIRECTIVAS" in result

    def test_tarot_fr_mentions_reversed_cards(self):
        from app.mcp.combined_server import tarot_spread_narrative_fr
        result = tarot_spread_narrative_fr()
        assert "renversée" in result.lower() or "renversé" in result.lower()


# ═════════════════════════════════════════════════════════════════════════════
# PROMPTS — Numerology
# ═════════════════════════════════════════════════════════════════════════════

class TestNumerologyPrompts:

    def test_numerology_fr_with_life_path(self):
        from app.mcp.combined_server import numerology_reading_fr
        result = numerology_reading_fr(life_path=7, expression=3)
        assert "7" in result
        assert "3" in result

    def test_numerology_fr_master_number_note(self):
        from app.mcp.combined_server import numerology_reading_fr
        result = numerology_reading_fr(life_path=11)
        assert "Maître" in result or "Master" in result or "master" in result.lower()

    def test_numerology_en_returns_string(self):
        from app.mcp.combined_server import numerology_reading_en
        result = numerology_reading_en(life_path=5)
        assert isinstance(result, str)
        assert "Life Path" in result


# ═════════════════════════════════════════════════════════════════════════════
# PROMPTS — Runes
# ═════════════════════════════════════════════════════════════════════════════

class TestRunesCastingPrompts:

    def test_runes_fr_with_question(self):
        from app.mcp.combined_server import runes_casting_narrative_fr
        result = runes_casting_narrative_fr(count=3, question="Mes finances")
        assert "Mes finances" in result
        assert "3" in result

    def test_runes_fr_mentions_merkstave(self):
        from app.mcp.combined_server import runes_casting_narrative_fr
        result = runes_casting_narrative_fr()
        assert "merkstave" in result.lower()


# ═════════════════════════════════════════════════════════════════════════════
# PROMPTS — Oracle
# ═════════════════════════════════════════════════════════════════════════════

class TestOracleReadingPrompts:

    def test_oracle_fr_generic(self):
        from app.mcp.combined_server import oracle_reading_fr
        result = oracle_reading_fr(deck_type="generic")
        assert "Oracle" in result

    def test_oracle_fr_lenormand(self):
        from app.mcp.combined_server import oracle_reading_fr
        result = oracle_reading_fr(deck_type="lenormand")
        assert "Lenormand" in result


# ═════════════════════════════════════════════════════════════════════════════
# PROMPTS — Daily Guidance
# ═════════════════════════════════════════════════════════════════════════════

class TestDailyGuidancePrompts:

    def test_daily_fr_with_date(self):
        from app.mcp.combined_server import daily_guidance_fr
        result = daily_guidance_fr(date="20/04/2026")
        assert "20/04/2026" in result

    def test_daily_fr_with_moon_phase(self):
        from app.mcp.combined_server import daily_guidance_fr
        result = daily_guidance_fr(moon_phase="pleine lune")
        assert "pleine lune" in result

    def test_daily_en_returns_english(self):
        from app.mcp.combined_server import daily_guidance_en
        result = daily_guidance_en()
        assert "DIRECTIVES" in result

    def test_daily_es_returns_spanish(self):
        from app.mcp.combined_server import daily_guidance_es
        result = daily_guidance_es()
        assert "DIRECTIVAS" in result

    def test_daily_fr_empty_args(self):
        from app.mcp.combined_server import daily_guidance_fr
        result = daily_guidance_fr()
        assert isinstance(result, str)
        assert len(result) > 100


# ═════════════════════════════════════════════════════════════════════════════
# MCP APPS — UI Components
# ═════════════════════════════════════════════════════════════════════════════

class TestNatalChartWheelApp:
    """ui://astro/natal_chart_wheel — Roue SVG du thème natal."""

    def test_returns_html_string(self):
        from app.mcp.combined_server import get_natal_chart_wheel_app
        result = get_natal_chart_wheel_app()
        assert isinstance(result, str)
        assert len(result) > 1000

    def test_is_valid_html(self):
        from app.mcp.combined_server import get_natal_chart_wheel_app
        result = get_natal_chart_wheel_app()
        assert "<!DOCTYPE html>" in result
        assert "<html" in result
        assert "</html>" in result

    def test_contains_svg_element(self):
        from app.mcp.combined_server import get_natal_chart_wheel_app
        result = get_natal_chart_wheel_app()
        assert "<svg" in result

    def test_contains_zodiac_symbols(self):
        from app.mcp.combined_server import get_natal_chart_wheel_app
        result = get_natal_chart_wheel_app()
        # At least some zodiac symbols
        assert "♈" in result or "♉" in result or "♊" in result

    def test_contains_planet_symbols(self):
        from app.mcp.combined_server import get_natal_chart_wheel_app
        result = get_natal_chart_wheel_app()
        assert "☉" in result or "☽" in result  # Sun or Moon

    def test_has_postmessage_listener(self):
        from app.mcp.combined_server import get_natal_chart_wheel_app
        result = get_natal_chart_wheel_app()
        assert "addEventListener" in result
        assert "message" in result

    def test_has_dark_theme(self):
        from app.mcp.combined_server import get_natal_chart_wheel_app
        result = get_natal_chart_wheel_app()
        assert "#0a0a1a" in result or "background" in result

    def test_is_self_contained(self):
        """L'app ne doit pas dépendre de CDN externe."""
        from app.mcp.combined_server import get_natal_chart_wheel_app
        result = get_natal_chart_wheel_app()
        assert "cdn.jsdelivr.net" not in result
        assert "unpkg.com" not in result


class TestTarotCardRevealApp:
    """ui://tarot/card_reveal — Animation flip des cartes tarot."""

    def test_returns_html_string(self):
        from app.mcp.combined_server import get_tarot_card_reveal_app
        result = get_tarot_card_reveal_app()
        assert isinstance(result, str)
        assert len(result) > 1000

    def test_is_valid_html(self):
        from app.mcp.combined_server import get_tarot_card_reveal_app
        result = get_tarot_card_reveal_app()
        assert "<!DOCTYPE html>" in result
        assert "</html>" in result

    def test_has_flip_animation(self):
        from app.mcp.combined_server import get_tarot_card_reveal_app
        result = get_tarot_card_reveal_app()
        assert "flipped" in result or "rotateY" in result

    def test_has_card_back_and_front(self):
        from app.mcp.combined_server import get_tarot_card_reveal_app
        result = get_tarot_card_reveal_app()
        assert "card-back" in result
        assert "card-front" in result

    def test_has_reversed_orientation_support(self):
        from app.mcp.combined_server import get_tarot_card_reveal_app
        result = get_tarot_card_reveal_app()
        assert "reversed" in result

    def test_loads_tarot_images_from_public(self):
        from app.mcp.combined_server import get_tarot_card_reveal_app
        result = get_tarot_card_reveal_app()
        assert "/tarot/" in result

    def test_has_postmessage_listener(self):
        from app.mcp.combined_server import get_tarot_card_reveal_app
        result = get_tarot_card_reveal_app()
        assert "addEventListener" in result
        assert "tarot_spread" in result

    def test_has_reveal_all_button(self):
        from app.mcp.combined_server import get_tarot_card_reveal_app
        result = get_tarot_card_reveal_app()
        assert "revealAll" in result or "Révéler" in result

    def test_is_self_contained(self):
        from app.mcp.combined_server import get_tarot_card_reveal_app
        result = get_tarot_card_reveal_app()
        assert "cdn.jsdelivr.net" not in result


# ═════════════════════════════════════════════════════════════════════════════
# Data integrity
# ═════════════════════════════════════════════════════════════════════════════

class TestDataIntegrity:
    """Vérifications de cohérence des données statiques."""

    def test_all_zodiac_signs_have_house(self):
        from app.mcp.combined_server import _ZODIAC_SIGNS
        for sign, data in _ZODIAC_SIGNS.items():
            assert "house" in data, f"No house for {sign}"
            assert 1 <= data["house"] <= 12

    def test_numerology_masters_are_flagged(self):
        from app.mcp.combined_server import _NUMEROLOGY_MEANINGS
        masters = {11, 22, 33}
        for n, data in _NUMEROLOGY_MEANINGS.items():
            if n in masters:
                assert data["is_master"] is True, f"{n} should be master"
            else:
                assert data["is_master"] is False, f"{n} should not be master"

    def test_spread_positions_match_card_count(self):
        from app.mcp.combined_server import _TAROT_SPREADS
        for name, spread in _TAROT_SPREADS.items():
            assert len(spread["positions"]) == spread["card_count"], \
                f"Position count mismatch for {name}"

    def test_aspects_have_valid_angles(self):
        from app.mcp.combined_server import _ASPECTS
        valid_angles = {0, 60, 90, 120, 150, 180}
        for name, asp in _ASPECTS.items():
            assert asp["angle"] in valid_angles, f"Unexpected angle for {name}: {asp['angle']}"

    def test_planets_have_rules(self):
        from app.mcp.combined_server import _PLANETS
        for planet, data in _PLANETS.items():
            assert "rules" in data, f"No rules for {planet}"
            assert isinstance(data["rules"], list)


# ═════════════════════════════════════════════════════════════════════════════
# Count summary
# ═════════════════════════════════════════════════════════════════════════════

class TestResourceCounts:
    """Vérifie le nombre total de ressources disponibles."""

    def test_zodiac_signs_count(self):
        from app.mcp.combined_server import _ZODIAC_SIGNS
        assert len(_ZODIAC_SIGNS) == 12

    def test_planets_count(self):
        from app.mcp.combined_server import _PLANETS
        assert len(_PLANETS) == 10

    def test_houses_count(self):
        from app.mcp.combined_server import _HOUSES
        assert len(_HOUSES) == 12

    def test_aspects_count(self):
        from app.mcp.combined_server import _ASPECTS
        assert len(_ASPECTS) == 6

    def test_numerology_numbers_count(self):
        from app.mcp.combined_server import _NUMEROLOGY_MEANINGS
        # 1-9 + 11, 22, 33 = 12 entries
        assert len(_NUMEROLOGY_MEANINGS) == 12

    def test_tarot_spreads_count(self):
        from app.mcp.combined_server import _TAROT_SPREADS
        assert len(_TAROT_SPREADS) == 5
