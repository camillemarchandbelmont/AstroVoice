"""Unit tests for tarot_data.py — validate the 78-card deck structure."""

import pytest

from app.tools.voyance.tarot_data import (
    FULL_DECK,
    MAJOR_ARCANA,
    MINOR_ARCANA,
    CARD_BY_ID,
    TarotCard,
)


# ──────────────────────────────────────────────────────────────
# Deck completeness
# ──────────────────────────────────────────────────────────────


class TestDeckCompleteness:
    """Verify the full deck has exactly 78 cards with correct structure."""

    def test_full_deck_count(self):
        assert len(FULL_DECK) == 78

    def test_major_arcana_count(self):
        assert len(MAJOR_ARCANA) == 22

    def test_minor_arcana_count(self):
        assert len(MINOR_ARCANA) == 56

    def test_card_by_id_count(self):
        assert len(CARD_BY_ID) == 78

    def test_no_duplicate_card_ids(self):
        ids = [c.card_id for c in FULL_DECK]
        assert len(ids) == len(set(ids)), "Duplicate card_id found!"

    def test_no_duplicate_names_fr(self):
        names = [c.name_fr for c in FULL_DECK]
        assert len(names) == len(set(names)), "Duplicate name_fr found!"


# ──────────────────────────────────────────────────────────────
# Major Arcana validation
# ──────────────────────────────────────────────────────────────


class TestMajorArcana:
    """Validate Major Arcana structure and content."""

    def test_all_major_have_correct_arcana(self):
        for card in MAJOR_ARCANA:
            assert card.arcana == "major", f"{card.card_id} should be major"

    def test_major_numbers_0_to_21(self):
        numbers = sorted(c.number for c in MAJOR_ARCANA)
        assert numbers == list(range(22))

    def test_major_have_no_suit(self):
        for card in MAJOR_ARCANA:
            assert card.suit is None, f"{card.card_id} should have no suit"

    def test_major_card_ids_format(self):
        for card in MAJOR_ARCANA:
            assert card.card_id.startswith("major_"), f"{card.card_id} bad format"

    @pytest.mark.parametrize(
        "card_id,expected_name_fr",
        [
            ("major_00", "Le Mat"),
            ("major_01", "Le Bateleur"),
            ("major_13", "L'Arcane sans Nom"),
            ("major_21", "Le Monde"),
        ],
    )
    def test_known_major_cards(self, card_id: str, expected_name_fr: str):
        card = CARD_BY_ID[card_id]
        assert card.name_fr == expected_name_fr

    def test_all_major_have_keywords(self):
        for card in MAJOR_ARCANA:
            assert len(card.keywords_upright) >= 3, f"{card.card_id} needs upright keywords"
            assert len(card.keywords_reversed) >= 3, f"{card.card_id} needs reversed keywords"

    def test_all_major_have_description(self):
        for card in MAJOR_ARCANA:
            assert len(card.description_fr) > 20, f"{card.card_id} needs a description"


# ──────────────────────────────────────────────────────────────
# Minor Arcana validation
# ──────────────────────────────────────────────────────────────


class TestMinorArcana:
    """Validate Minor Arcana structure and content."""

    SUITS = ("wands", "cups", "swords", "pentacles")

    def test_all_minor_have_correct_arcana(self):
        for card in MINOR_ARCANA:
            assert card.arcana == "minor", f"{card.card_id} should be minor"

    def test_minor_have_suit(self):
        for card in MINOR_ARCANA:
            assert card.suit in self.SUITS, f"{card.card_id} has invalid suit: {card.suit}"

    def test_14_cards_per_suit(self):
        for suit in self.SUITS:
            cards = [c for c in MINOR_ARCANA if c.suit == suit]
            assert len(cards) == 14, f"Suit {suit} has {len(cards)} cards, expected 14"

    def test_numbers_1_to_14_per_suit(self):
        for suit in self.SUITS:
            numbers = sorted(c.number for c in MINOR_ARCANA if c.suit == suit)
            assert numbers == list(range(1, 15)), f"Suit {suit} numbers: {numbers}"

    def test_minor_card_ids_format(self):
        for card in MINOR_ARCANA:
            assert "_" in card.card_id, f"{card.card_id} bad format"
            suit_part = card.card_id.split("_")[0]
            assert suit_part in self.SUITS, f"{card.card_id} suit part invalid"

    @pytest.mark.parametrize(
        "card_id,expected_name_fr",
        [
            ("wands_01", "As de Bâton"),
            ("cups_13", "Reine de Coupe"),
            ("swords_14", "Roi d'Épée"),
            ("pentacles_11", "Valet de Denier"),
        ],
    )
    def test_known_minor_cards(self, card_id: str, expected_name_fr: str):
        card = CARD_BY_ID[card_id]
        assert card.name_fr == expected_name_fr

    def test_all_minor_have_keywords(self):
        for card in MINOR_ARCANA:
            assert len(card.keywords_upright) >= 3, f"{card.card_id} needs upright keywords"
            assert len(card.keywords_reversed) >= 3, f"{card.card_id} needs reversed keywords"

    def test_all_minor_have_description(self):
        for card in MINOR_ARCANA:
            assert len(card.description_fr) > 20, f"{card.card_id} needs a description"


# ──────────────────────────────────────────────────────────────
# TarotCard immutability
# ──────────────────────────────────────────────────────────────


class TestCardImmutability:
    """Verify TarotCard is frozen (immutable)."""

    def test_cannot_modify_card_id(self):
        card = FULL_DECK[0]
        with pytest.raises(AttributeError):
            card.card_id = "hacked"  # type: ignore[misc]

    def test_cannot_modify_name(self):
        card = FULL_DECK[0]
        with pytest.raises(AttributeError):
            card.name_fr = "Hacked"  # type: ignore[misc]


# ──────────────────────────────────────────────────────────────
# English names
# ──────────────────────────────────────────────────────────────


class TestEnglishNames:
    """Verify English names are present and well-formed."""

    def test_all_cards_have_english_name(self):
        for card in FULL_DECK:
            assert len(card.name_en) > 0, f"{card.card_id} missing name_en"

    @pytest.mark.parametrize(
        "card_id,expected_name_en",
        [
            ("major_00", "The Fool"),
            ("major_01", "The Magician"),
            ("major_21", "The World"),
            ("wands_01", "Ace of Wands"),
            ("cups_14", "King of Cups"),
            ("swords_12", "Knight of Swords"),
            ("pentacles_01", "Ace of Pentacles"),
        ],
    )
    def test_known_english_names(self, card_id: str, expected_name_en: str):
        assert CARD_BY_ID[card_id].name_en == expected_name_en
