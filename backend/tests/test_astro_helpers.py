"""Unit tests for app.tools.astro.helpers — core astronomy calculations.

Tests cover:
- Zodiac degree-to-sign conversion
- Planetary position computation via Swiss Ephemeris (swisseph)
- House cusp computation (Placidus house system)
- Planet-to-house assignment
- Aspect detection and orb computation
- Part of Fortune calculation
- Lunar Nodes and Chiron presence
- Retrograde detection
- Geocoding (network-dependent, marked accordingly)
"""

import math
from datetime import datetime, timezone

import pytest

from app.tools.astro.helpers import (
    ZODIAC_SIGNS,
    ZODIAC_SYMBOLS,
    ASPECTS,
    HOUSE_MEANINGS_FR,
    degree_to_sign,
    compute_planet_positions,
    compute_houses,
    compute_part_of_fortune,
    assign_planets_to_houses,
    compute_aspects,
    geocode_place,
)


# ── degree_to_sign ───────────────────────────────────────────────────────────


class TestDegreeToSign:
    """Verify ecliptic degree → zodiac sign conversion."""

    @pytest.mark.parametrize(
        "degree, expected_sign",
        [
            (0.0, "Bélier"),
            (15.5, "Bélier"),
            (29.99, "Bélier"),
            (30.0, "Taureau"),
            (60.0, "Gémeaux"),
            (90.0, "Cancer"),
            (120.0, "Lion"),
            (150.0, "Vierge"),
            (180.0, "Balance"),
            (210.0, "Scorpion"),
            (240.0, "Sagittaire"),
            (270.0, "Capricorne"),
            (300.0, "Verseau"),
            (330.0, "Poissons"),
            (359.99, "Poissons"),
        ],
    )
    def test_sign_boundaries(self, degree: float, expected_sign: str):
        result = degree_to_sign(degree)
        assert result["sign_fr"] == expected_sign

    def test_returns_all_expected_keys(self):
        result = degree_to_sign(123.45)
        expected_keys = {
            "sign_index",
            "sign_fr",
            "sign_en",
            "sign_symbol",
            "degree_in_sign",
            "absolute_degree",
            "dms",
        }
        assert set(result.keys()) == expected_keys

    def test_degree_in_sign_range(self):
        """degree_in_sign must always be in [0, 30)."""
        for deg in [0, 45.7, 90, 180, 270, 359.9]:
            result = degree_to_sign(deg)
            assert 0 <= result["degree_in_sign"] < 30

    def test_dms_format(self):
        result = degree_to_sign(45.5)
        # Should look like "15°30'00\"" (approx)
        assert "°" in result["dms"]
        assert "'" in result["dms"]

    def test_sign_symbol_is_valid(self):
        for deg in range(0, 360, 30):
            result = degree_to_sign(float(deg))
            assert result["sign_symbol"] in ZODIAC_SYMBOLS


# ── compute_planet_positions ────────────────────────────────────────────────


class TestComputePlanetPositions:
    """Verify planetary position computation for known dates."""

    def test_returns_all_planets_including_nodes_and_chiron(self, birth_dt_utc, paris_coords):
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        expected_planets = {
            "Soleil", "Lune", "Mercure", "Vénus", "Mars",
            "Jupiter", "Saturne", "Uranus", "Neptune", "Pluton",
            "Nœud Nord", "Nœud Sud", "Chiron",
        }
        assert set(positions.keys()) == expected_planets

    def test_each_planet_has_required_keys(self, birth_dt_utc, paris_coords):
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        required_keys = {"name", "sign_fr", "sign_symbol", "absolute_degree", "dms"}
        for name, pos in positions.items():
            missing = required_keys - set(pos.keys())
            assert not missing, f"{name} missing keys: {missing}"

    def test_sun_in_pisces_for_march_15_1990(self, birth_dt_utc, paris_coords):
        """On 15/03/1990, Sun should be in Pisces (Poissons)."""
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        sun = positions["Soleil"]
        assert sun["sign_fr"] == "Poissons", (
            f"Expected Sun in Poissons, got {sun['sign_fr']} at {sun['absolute_degree']}°"
        )

    def test_absolute_degree_in_valid_range(self, birth_dt_utc, paris_coords):
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        for name, pos in positions.items():
            assert 0 <= pos["absolute_degree"] < 360, (
                f"{name} has invalid degree: {pos['absolute_degree']}"
            )

    def test_different_dates_yield_different_positions(self, paris_coords):
        dt1 = datetime(1990, 3, 15, 12, 0, tzinfo=timezone.utc)
        dt2 = datetime(2000, 7, 4, 12, 0, tzinfo=timezone.utc)

        pos1 = compute_planet_positions(dt1, paris_coords["lat"], paris_coords["lon"])
        pos2 = compute_planet_positions(dt2, paris_coords["lat"], paris_coords["lon"])

        assert pos1["Soleil"]["absolute_degree"] != pos2["Soleil"]["absolute_degree"]

    def test_north_node_present(self, birth_dt_utc, paris_coords):
        """North Node (Noeud Nord) should be present in positions."""
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        assert "Nœud Nord" in positions
        assert positions["Nœud Nord"]["name"] == "Nœud Nord"

    def test_south_node_opposite_north_node(self, birth_dt_utc, paris_coords):
        """South Node should be ~180° from North Node."""
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        nn_deg = positions["Nœud Nord"]["absolute_degree"]
        sn_deg = positions["Nœud Sud"]["absolute_degree"]
        diff = abs(nn_deg - sn_deg)
        if diff > 180:
            diff = 360 - diff
        assert abs(diff - 180) < 0.1, (
            f"North-South node difference should be ~180°, got {diff}°"
        )

    def test_south_node_always_retrograde(self, birth_dt_utc, paris_coords):
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        assert positions["Nœud Sud"]["retrograde"] is True

    def test_chiron_present(self, birth_dt_utc, paris_coords):
        """Chiron should be present in positions."""
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        assert "Chiron" in positions
        assert positions["Chiron"]["name"] == "Chiron"
        assert 0 <= positions["Chiron"]["absolute_degree"] < 360

    def test_sun_never_retrograde(self, birth_dt_utc, paris_coords):
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        assert positions["Soleil"]["retrograde"] is False

    def test_moon_never_retrograde(self, birth_dt_utc, paris_coords):
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        assert positions["Lune"]["retrograde"] is False

    def test_mercury_retrograde_jan_2023(self, paris_coords):
        """Mercury was retrograde around Jan 5 2023. Verify detection."""
        # Mercury retrograde period: Dec 29 2022 - Jan 18 2023
        dt_retro = datetime(2023, 1, 5, 12, 0, tzinfo=timezone.utc)
        positions = compute_planet_positions(
            dt_retro, paris_coords["lat"], paris_coords["lon"]
        )
        assert positions["Mercure"]["retrograde"] is True, (
            "Mercury should be retrograde around Jan 5, 2023"
        )


# ── compute_houses ──────────────────────────────────────────────────────────


class TestComputeHouses:
    """Verify Placidus house system computations."""

    def test_returns_12_houses(self, birth_dt_utc, paris_coords):
        houses = compute_houses(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        assert len(houses["houses"]) == 12

    def test_has_ascendant_and_midheaven(self, birth_dt_utc, paris_coords):
        houses = compute_houses(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        assert "ascendant" in houses
        assert "midheaven" in houses
        assert "sign_fr" in houses["ascendant"]
        assert "sign_fr" in houses["midheaven"]

    def test_placidus_house_system(self, birth_dt_utc, paris_coords):
        """House system should be Placidus."""
        houses = compute_houses(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        assert houses["house_system"] == "Placidus"

    def test_placidus_unequal_house_sizes(self, birth_dt_utc, paris_coords):
        """Placidus houses should NOT all be exactly 30° apart (unlike Equal House)."""
        houses = compute_houses(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        cusps = [houses["houses"][i]["cusp_degree"] for i in range(1, 13)]
        diffs = []
        for i in range(12):
            next_i = (i + 1) % 12
            diff = (cusps[next_i] - cusps[i]) % 360
            diffs.append(diff)
        # In Placidus, at least some houses should differ from 30°
        not_thirty = [d for d in diffs if abs(d - 30) > 0.5]
        assert len(not_thirty) > 0, "Placidus houses should have unequal sizes"

    def test_house_meanings_all_present(self, birth_dt_utc, paris_coords):
        houses = compute_houses(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        for i in range(1, 13):
            assert houses["houses"][i]["meaning"] == HOUSE_MEANINGS_FR[i]

    def test_ascendant_degree_valid(self, birth_dt_utc, paris_coords):
        houses = compute_houses(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        asc_deg = houses["ascendant"]["degree"]
        assert 0 <= asc_deg < 360

    def test_house1_cusp_matches_ascendant(self, birth_dt_utc, paris_coords):
        """In Placidus, House 1 cusp should equal the Ascendant degree."""
        houses = compute_houses(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        asc_deg = houses["ascendant"]["degree"]
        h1_deg = houses["houses"][1]["cusp_degree"]
        assert abs(asc_deg - h1_deg) < 0.01, (
            f"ASC ({asc_deg}) should match House 1 cusp ({h1_deg})"
        )


# ── compute_part_of_fortune ────────────────────────────────────────────────


class TestComputePartOfFortune:
    """Verify Part of Fortune (Pars Fortunae) calculation."""

    def test_day_chart_formula(self):
        """Day chart: POF = ASC + Moon - Sun."""
        # ASC=100, Moon=200, Sun=50 → POF = 100 + 200 - 50 = 250
        result = compute_part_of_fortune(sun_deg=50.0, moon_deg=200.0, asc_deg=100.0, is_night=False)
        assert abs(result["degree"] - 250.0) < 0.01

    def test_night_chart_formula(self):
        """Night chart: POF = ASC + Sun - Moon."""
        # ASC=100, Sun=50, Moon=200 → POF = 100 + 50 - 200 = -50 → 310
        result = compute_part_of_fortune(sun_deg=50.0, moon_deg=200.0, asc_deg=100.0, is_night=True)
        assert abs(result["degree"] - 310.0) < 0.01

    def test_wraps_around_360(self):
        """Result should wrap correctly past 360°."""
        result = compute_part_of_fortune(sun_deg=10.0, moon_deg=350.0, asc_deg=30.0, is_night=False)
        expected = (30 + 350 - 10) % 360  # 370 % 360 = 10
        assert abs(result["degree"] - expected) < 0.01

    def test_returns_sign_info(self):
        result = compute_part_of_fortune(sun_deg=0.0, moon_deg=90.0, asc_deg=0.0)
        assert "sign_fr" in result
        assert "sign_symbol" in result
        assert "absolute_degree" in result


# ── assign_planets_to_houses ────────────────────────────────────────────────


class TestAssignPlanetsToHouses:
    """Verify planet-to-house assignment logic."""

    def test_all_planets_get_house_number(self, birth_dt_utc, paris_coords):
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        houses = compute_houses(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        assigned = assign_planets_to_houses(positions, houses)

        for name, pos in assigned.items():
            assert "house" in pos, f"{name} has no house assignment"
            assert 1 <= pos["house"] <= 12, f"{name} house={pos['house']} out of range"

    def test_house_meaning_added(self, birth_dt_utc, paris_coords):
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        houses = compute_houses(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        assigned = assign_planets_to_houses(positions, houses)

        for name, pos in assigned.items():
            assert "house_meaning" in pos
            assert isinstance(pos["house_meaning"], str)


# ── compute_aspects ─────────────────────────────────────────────────────────


class TestComputeAspects:
    """Verify aspect detection between planets."""

    def test_self_aspects_no_duplicates(self, birth_dt_utc, paris_coords):
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        aspects = compute_aspects(positions)
        # No planet should aspect itself
        for a in aspects:
            assert a["planet_a"] != a["planet_b"]

    def test_aspects_sorted_by_intensity(self, birth_dt_utc, paris_coords):
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        aspects = compute_aspects(positions)
        if len(aspects) >= 2:
            for i in range(len(aspects) - 1):
                assert aspects[i]["intensity"] >= aspects[i + 1]["intensity"]

    def test_aspect_has_required_fields(self, birth_dt_utc, paris_coords):
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        aspects = compute_aspects(positions)
        required = {
            "planet_a", "planet_b", "aspect", "symbol",
            "nature", "exact_angle", "actual_angle", "orb", "intensity",
        }
        for a in aspects[:5]:
            missing = required - set(a.keys())
            assert not missing, f"Aspect missing keys: {missing}"

    def test_intensity_in_valid_range(self, birth_dt_utc, paris_coords):
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        aspects = compute_aspects(positions)
        for a in aspects:
            assert 0 <= a["intensity"] <= 1.0, (
                f"Intensity {a['intensity']} out of [0,1] for {a['aspect']}"
            )

    def test_orb_factor_affects_result_count(self, birth_dt_utc, paris_coords):
        positions = compute_planet_positions(
            birth_dt_utc, paris_coords["lat"], paris_coords["lon"]
        )
        tight = compute_aspects(positions, orb_factor=0.3)
        wide = compute_aspects(positions, orb_factor=1.5)
        assert len(tight) <= len(wide)

    def test_cross_aspects_between_two_sets(self):
        """Transit-to-natal aspect computation with synthetic positions."""
        natal = {
            "Soleil natal": {"absolute_degree": 354.5, "sign_fr": "Poissons"},
        }
        transit = {
            "Mars transit": {"absolute_degree": 355.0, "sign_fr": "Poissons"},
        }
        aspects = compute_aspects(transit, natal, orb_factor=1.0)
        # Mars at 355° and Sun at 354.5° → 0.5° apart → Conjunction
        assert len(aspects) >= 1
        assert aspects[0]["aspect"] == "Conjonction"


# ── geocode_place (network-dependent) ───────────────────────────────────────


class TestGeocodePlace:
    """Test geocoding — requires network access. Marked with 'network' marker."""

    @pytest.mark.network
    def test_geocode_paris(self):
        result = geocode_place("Paris, France")
        assert abs(result["lat"] - 48.86) < 0.1
        assert abs(result["lon"] - 2.35) < 0.1
        assert result["timezone"] == "Europe/Paris"
        assert "display_name" in result

    @pytest.mark.network
    def test_geocode_unknown_place_raises(self):
        with pytest.raises(ValueError, match="Lieu introuvable"):
            geocode_place("XyzzyNonExistentPlace12345")
