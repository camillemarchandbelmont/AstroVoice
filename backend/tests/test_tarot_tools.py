"""Unit tests for tarot tool (draw_cards) and spreads."""

import json
from collections import Counter

import pytest

from app.tools.voyance.tarot import draw_cards
from app.tools.voyance.tarot_data import FULL_DECK, CARD_BY_ID
from app.tools.voyance.spreads import (
    ALL_SPREADS,
    VALID_SPREAD_TYPES,
    SINGLE,
    THREE_CARD,
    CELTIC_CROSS,
    RELATIONSHIP,
    CAREER,
)


# ──────────────────────────────────────────────────────────────
# Spread definitions
# ──────────────────────────────────────────────────────────────


class TestSpreadDefinitions:
    """Verify spread configurations are correct."""

    def test_five_spread_types(self):
        assert len(ALL_SPREADS) == 5

    def test_valid_spread_types_tuple(self):
        assert set(VALID_SPREAD_TYPES) == {"single", "three_card", "celtic_cross", "relationship", "career"}

    @pytest.mark.parametrize(
        "spread,expected_count",
        [
            (SINGLE, 1),
            (THREE_CARD, 3),
            (CELTIC_CROSS, 10),
            (RELATIONSHIP, 7),
            (CAREER, 5),
        ],
    )
    def test_card_counts(self, spread, expected_count):
        assert spread.card_count == expected_count

    @pytest.mark.parametrize("spread_id", VALID_SPREAD_TYPES)
    def test_positions_match_card_count(self, spread_id):
        spread = ALL_SPREADS[spread_id]
        assert len(spread.positions) == spread.card_count

    @pytest.mark.parametrize("spread_id", VALID_SPREAD_TYPES)
    def test_positions_have_sequential_indices(self, spread_id):
        spread = ALL_SPREADS[spread_id]
        indices = [p.index for p in spread.positions]
        assert indices == list(range(spread.card_count))

    @pytest.mark.parametrize("spread_id", VALID_SPREAD_TYPES)
    def test_positions_have_names(self, spread_id):
        spread = ALL_SPREADS[spread_id]
        for pos in spread.positions:
            assert len(pos.name_fr) > 0
            assert len(pos.name_en) > 0
            assert len(pos.description_fr) > 10


# ──────────────────────────────────────────────────────────────
# draw_cards — basic functionality
# ──────────────────────────────────────────────────────────────


class TestDrawCardsBasic:
    """Test draw_cards tool basic behavior."""

    def _draw(self, **kwargs) -> dict:
        """Helper: call draw_cards and parse JSON."""
        raw = draw_cards(**kwargs)
        # Strands @tool returns a dict with 'content' key or similar
        # but our tool returns a json string directly
        if isinstance(raw, str):
            return json.loads(raw)
        if isinstance(raw, dict) and "content" in raw:
            return json.loads(raw["content"][0]["text"])
        return raw

    @pytest.mark.parametrize("spread_type", VALID_SPREAD_TYPES)
    def test_draw_all_spread_types(self, spread_type):
        result = self._draw(spread_type=spread_type)
        assert "error" not in result
        assert "tirage" in result
        assert "cards" in result
        expected_count = ALL_SPREADS[spread_type].card_count
        assert len(result["cards"]) == expected_count

    def test_default_spread_is_three_card(self):
        result = self._draw()
        assert result["tirage"]["spread_type"] == "three_card"
        assert len(result["cards"]) == 3

    def test_default_deck_is_marseille(self):
        result = self._draw()
        assert result["tirage"]["deck"] == "marseille"

    def test_rider_waite_deck(self):
        result = self._draw(deck="rider_waite")
        assert result["tirage"]["deck"] == "rider_waite"

    def test_question_is_included(self):
        q = "Comment va évoluer ma situation amoureuse ?"
        result = self._draw(question=q)
        assert result["tirage"]["question"] == q

    def test_empty_question_is_null(self):
        result = self._draw(question="")
        assert result["tirage"]["question"] is None

    def test_timestamp_present(self):
        result = self._draw()
        assert "timestamp" in result["tirage"]
        assert "T" in result["tirage"]["timestamp"]  # ISO format


# ──────────────────────────────────────────────────────────────
# draw_cards — card structure validation
# ──────────────────────────────────────────────────────────────


class TestDrawCardsStructure:
    """Validate the structure of drawn cards."""

    def _draw(self, **kwargs) -> dict:
        raw = draw_cards(**kwargs)
        if isinstance(raw, str):
            return json.loads(raw)
        if isinstance(raw, dict) and "content" in raw:
            return json.loads(raw["content"][0]["text"])
        return raw

    def test_card_has_required_fields(self):
        result = self._draw()
        required = {
            "position_index", "position_name_fr", "position_name_en",
            "position_description", "card_id", "card_name_fr", "card_name_en",
            "arcana", "suit", "number", "orientation", "orientation_fr",
            "keywords", "description_fr",
        }
        for card in result["cards"]:
            assert required.issubset(card.keys()), f"Missing fields: {required - card.keys()}"

    def test_all_card_ids_exist_in_deck(self):
        result = self._draw(spread_type="celtic_cross")
        for card in result["cards"]:
            assert card["card_id"] in CARD_BY_ID, f"Unknown card_id: {card['card_id']}"

    def test_orientation_values(self):
        """Run 20 draws to ensure both orientations appear."""
        orientations_seen = set()
        for _ in range(20):
            result = self._draw(spread_type="celtic_cross")
            for card in result["cards"]:
                orientations_seen.add(card["orientation"])
                assert card["orientation"] in ("upright", "reversed")
                if card["orientation"] == "upright":
                    assert card["orientation_fr"] == "droite"
                else:
                    assert card["orientation_fr"] == "renversée"
        # With 200 coin flips, probability of all same is negligible
        assert orientations_seen == {"upright", "reversed"}

    def test_arcana_values(self):
        result = self._draw(spread_type="celtic_cross")
        for card in result["cards"]:
            assert card["arcana"] in ("major", "minor")

    def test_keywords_are_list(self):
        result = self._draw()
        for card in result["cards"]:
            assert isinstance(card["keywords"], list)
            assert len(card["keywords"]) >= 3

    def test_positions_match_spread(self):
        result = self._draw(spread_type="relationship")
        spread = ALL_SPREADS["relationship"]
        for i, card in enumerate(result["cards"]):
            assert card["position_index"] == i
            assert card["position_name_fr"] == spread.positions[i].name_fr


# ──────────────────────────────────────────────────────────────
# draw_cards — no duplicate cards
# ──────────────────────────────────────────────────────────────


class TestDrawCardsNoDuplicates:
    """Ensure no card is drawn twice in a single spread."""

    @pytest.mark.parametrize("spread_type", VALID_SPREAD_TYPES)
    def test_no_duplicates(self, spread_type):
        """Run multiple times to be confident."""
        for _ in range(10):
            raw = draw_cards(spread_type=spread_type)
            result = json.loads(raw) if isinstance(raw, str) else raw
            card_ids = [c["card_id"] for c in result["cards"]]
            assert len(card_ids) == len(set(card_ids)), f"Duplicate cards in {spread_type}: {card_ids}"


# ──────────────────────────────────────────────────────────────
# draw_cards — CSPRNG randomness
# ──────────────────────────────────────────────────────────────


class TestDrawCardsRandomness:
    """Verify the draw is truly random (statistically)."""

    def test_different_cards_across_draws(self):
        """10 draws of 3 cards should not all be identical."""
        draws = []
        for _ in range(10):
            raw = draw_cards(spread_type="three_card")
            result = json.loads(raw) if isinstance(raw, str) else raw
            ids = tuple(c["card_id"] for c in result["cards"])
            draws.append(ids)
        unique_draws = set(draws)
        # With 78 cards choose 3, the chance of 10 identical draws is astronomically small
        assert len(unique_draws) > 1, "All 10 draws returned the same cards — CSPRNG likely broken"

    def test_orientation_distribution(self):
        """Over many draws, both orientations should appear roughly equally."""
        counts = Counter()
        for _ in range(50):
            raw = draw_cards(spread_type="three_card")
            result = json.loads(raw) if isinstance(raw, str) else raw
            for card in result["cards"]:
                counts[card["orientation"]] += 1
        total = sum(counts.values())
        # At least 20% of each orientation (very generous margin)
        assert counts["upright"] > total * 0.2, f"Too few upright: {counts}"
        assert counts["reversed"] > total * 0.2, f"Too few reversed: {counts}"


# ──────────────────────────────────────────────────────────────
# draw_cards — interpretation guide
# ──────────────────────────────────────────────────────────────


class TestInterpretationGuide:
    """Validate the interpretation_guide section."""

    def _draw(self, **kwargs) -> dict:
        raw = draw_cards(**kwargs)
        if isinstance(raw, str):
            return json.loads(raw)
        return raw

    def test_guide_present(self):
        result = self._draw(spread_type="celtic_cross")
        assert "interpretation_guide" in result

    def test_guide_has_required_fields(self):
        result = self._draw(spread_type="celtic_cross")
        guide = result["interpretation_guide"]
        required = {
            "major_arcana_count", "minor_arcana_count", "major_arcana_note",
            "reversed_count", "reversed_ratio", "reversed_note",
            "dominant_elements", "key_themes",
        }
        assert required.issubset(guide.keys())

    def test_arcana_counts_add_up(self):
        result = self._draw(spread_type="celtic_cross")
        guide = result["interpretation_guide"]
        assert guide["major_arcana_count"] + guide["minor_arcana_count"] == 10

    def test_reversed_ratio_format(self):
        result = self._draw(spread_type="three_card")
        ratio = result["interpretation_guide"]["reversed_ratio"]
        parts = ratio.split("/")
        assert len(parts) == 2
        assert int(parts[1]) == 3  # total cards

    def test_key_themes_are_strings(self):
        result = self._draw(spread_type="celtic_cross")
        themes = result["interpretation_guide"]["key_themes"]
        assert isinstance(themes, list)
        assert all(isinstance(t, str) for t in themes)
        assert len(themes) <= 10


# ──────────────────────────────────────────────────────────────
# draw_cards — error handling
# ──────────────────────────────────────────────────────────────


class TestDrawCardsErrors:
    """Test error handling for invalid inputs."""

    def _draw(self, **kwargs) -> dict:
        raw = draw_cards(**kwargs)
        if isinstance(raw, str):
            return json.loads(raw)
        return raw

    def test_invalid_spread_type(self):
        result = self._draw(spread_type="invalid_type")
        assert "error" in result
        assert "invalid_type" in result["error"]

    def test_invalid_deck(self):
        result = self._draw(deck="invalid_deck")
        assert "error" in result
        assert "invalid_deck" in result["error"]

    def test_spread_type_normalization_hyphen(self):
        """Spread types with hyphens should be normalized."""
        result = self._draw(spread_type="three-card")
        assert "error" not in result
        assert result["tirage"]["spread_type"] == "three_card"

    def test_spread_type_normalization_spaces(self):
        result = self._draw(spread_type="celtic cross")
        assert "error" not in result
        assert result["tirage"]["spread_type"] == "celtic_cross"

    def test_spread_type_case_insensitive(self):
        result = self._draw(spread_type="THREE_CARD")
        assert "error" not in result
        assert result["tirage"]["spread_type"] == "three_card"
