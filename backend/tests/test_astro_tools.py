"""Unit tests for Strands @tool functions — astro tools.

Tests cover:
- get_natal_chart: JSON output structure, error handling, known Sun sign
- get_transits: JSON output structure, transit positions
- get_horoscope: JSON output structure, sign normalization, invalid input
"""

import json

import pytest

from app.tools.astro.natal_chart import get_natal_chart
from app.tools.astro.transits import get_transits
from app.tools.astro.horoscope import get_horoscope


# ── get_natal_chart ─────────────────────────────────────────────────────────


class TestGetNatalChart:
    """Test the get_natal_chart @tool function."""

    @pytest.mark.network
    def test_returns_valid_json_with_expected_structure(self):
        """Full natal chart for a known date should return structured JSON."""
        result_str = get_natal_chart(
            birth_date="15/03/1990",
            birth_place="Paris, France",
            birth_time="14:30",
        )
        data = json.loads(result_str)

        assert data["type"] == "natal_chart"
        assert "birth_data" in data
        assert "planets" in data
        assert "ascendant" in data
        assert "midheaven" in data
        assert "houses" in data
        assert "aspects" in data
        assert "summary" in data

    @pytest.mark.network
    def test_planets_contains_all_13(self):
        result_str = get_natal_chart(
            birth_date="15/03/1990",
            birth_place="Paris",
            birth_time="14:30",
        )
        data = json.loads(result_str)
        expected = {
            "Soleil", "Lune", "Mercure", "Vénus", "Mars",
            "Jupiter", "Saturne", "Uranus", "Neptune", "Pluton",
            "Nœud Nord", "Nœud Sud", "Chiron",
        }
        assert set(data["planets"].keys()) == expected

    @pytest.mark.network
    def test_sun_in_pisces_march_15(self):
        result_str = get_natal_chart(
            birth_date="15/03/1990",
            birth_place="Paris",
            birth_time="12:00",
        )
        data = json.loads(result_str)
        assert data["planets"]["Soleil"]["sign_fr"] == "Poissons"

    @pytest.mark.network
    def test_birth_data_populated(self):
        result_str = get_natal_chart(
            birth_date="01/07/2000",
            birth_place="Lyon, France",
            birth_time="09:15",
        )
        data = json.loads(result_str)
        assert data["birth_data"]["date"] == "01/07/2000"
        assert data["birth_data"]["time"] == "09:15"
        assert data["birth_data"]["time_known"] is True

    @pytest.mark.network
    def test_unknown_time_flag(self):
        result_str = get_natal_chart(
            birth_date="01/07/2000",
            birth_place="Lyon",
        )
        data = json.loads(result_str)
        assert data["birth_data"]["time_known"] is False

    def test_invalid_date_format_returns_error(self):
        result_str = get_natal_chart(
            birth_date="1990-03-15",  # Wrong format
            birth_place="Paris",
            birth_time="14:30",
        )
        data = json.loads(result_str)
        assert "error" in data
        assert "Format de date invalide" in data["error"]

    @pytest.mark.network
    def test_aspects_limited_to_15(self):
        result_str = get_natal_chart(
            birth_date="15/03/1990",
            birth_place="Paris",
            birth_time="14:30",
        )
        data = json.loads(result_str)
        assert len(data["aspects"]) <= 15

    @pytest.mark.network
    def test_houses_12_present(self):
        result_str = get_natal_chart(
            birth_date="15/03/1990",
            birth_place="Paris",
            birth_time="14:30",
        )
        data = json.loads(result_str)
        assert len(data["houses"]) == 12
        for i in range(1, 13):
            assert str(i) in data["houses"]


# ── get_transits ────────────────────────────────────────────────────────────


class TestGetTransits:
    """Test the get_transits @tool function."""

    def test_returns_valid_json_structure(self):
        result_str = get_transits(
            natal_sun_sign="Poissons",
            natal_sun_degree=354.5,
        )
        data = json.loads(result_str)

        assert data["type"] == "transits"
        assert "date" in data
        assert "current_positions" in data
        assert "transit_natal_aspects" in data
        assert "sky_aspects" in data

    def test_current_positions_all_13_planets(self):
        result_str = get_transits(natal_sun_sign="Bélier")
        data = json.loads(result_str)
        expected = {
            "Soleil", "Lune", "Mercure", "Vénus", "Mars",
            "Jupiter", "Saturne", "Uranus", "Neptune", "Pluton",
            "Nœud Nord", "Nœud Sud", "Chiron",
        }
        assert set(data["current_positions"].keys()) == expected

    def test_with_full_natal_data(self):
        result_str = get_transits(
            natal_sun_sign="Poissons",
            natal_sun_degree=354.5,
            natal_moon_sign="Gémeaux",
            natal_moon_degree=75.0,
            natal_asc_sign="Lion",
            natal_asc_degree=130.0,
        )
        data = json.loads(result_str)
        # Should have transit-natal aspects if any match
        assert isinstance(data["transit_natal_aspects"], list)

    def test_sky_aspects_are_limited(self):
        result_str = get_transits(natal_sun_sign="Cancer")
        data = json.loads(result_str)
        assert len(data["sky_aspects"]) <= 8


# ── get_horoscope ───────────────────────────────────────────────────────────


class TestGetHoroscope:
    """Test the get_horoscope @tool function."""

    @pytest.mark.parametrize("sign", [
        "Bélier", "Taureau", "Gémeaux", "Cancer",
        "Lion", "Vierge", "Balance", "Scorpion",
        "Sagittaire", "Capricorne", "Verseau", "Poissons",
    ])
    def test_all_12_signs_return_valid_json(self, sign: str):
        result_str = get_horoscope(sign=sign, period="today")
        data = json.loads(result_str)
        assert data["type"] == "horoscope"
        assert data["sign"] == sign

    def test_horoscope_structure(self):
        result_str = get_horoscope(sign="Lion", period="week")
        data = json.loads(result_str)

        assert "sign_symbol" in data
        assert "period" in data
        assert "date" in data
        assert "influences" in data
        assert "dominant_planets" in data
        assert "general_tone" in data

    def test_period_label_french(self):
        result_str = get_horoscope(sign="Vierge", period="today")
        data = json.loads(result_str)
        assert data["period"] == "aujourd'hui"

        result_str = get_horoscope(sign="Vierge", period="month")
        data = json.loads(result_str)
        assert data["period"] == "ce mois-ci"

    def test_sign_normalization_accent_free(self):
        """'belier' without accent should still work."""
        result_str = get_horoscope(sign="belier", period="today")
        data = json.loads(result_str)
        assert data["sign"] == "Bélier"

    def test_sign_normalization_gemeaux(self):
        result_str = get_horoscope(sign="gemeaux", period="today")
        data = json.loads(result_str)
        assert data["sign"] == "Gémeaux"

    def test_invalid_sign_returns_error(self):
        result_str = get_horoscope(sign="Licorne", period="today")
        data = json.loads(result_str)
        assert "error" in data
        assert "Signe inconnu" in data["error"]

    def test_influences_have_required_fields(self):
        result_str = get_horoscope(sign="Scorpion", period="today")
        data = json.loads(result_str)
        required = {"planet", "aspect", "symbol", "intensity", "domain", "tone"}
        for influence in data.get("influences", []):
            missing = required - set(influence.keys())
            assert not missing, f"Influence missing keys: {missing}"

    def test_general_tone_is_string(self):
        result_str = get_horoscope(sign="Cancer", period="week")
        data = json.loads(result_str)
        assert isinstance(data["general_tone"], str)
        assert len(data["general_tone"]) > 0
