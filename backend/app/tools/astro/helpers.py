"""Astrology helper functions using Swiss Ephemeris (pyswisseph).

Provides common astronomical calculations for natal charts, transits, and aspects.
Uses the Swiss Ephemeris via the swisseph Python binding for arc-second precision,
Placidus house system, lunar nodes, and Chiron.
"""

import logging
import math
import os
import shutil
from datetime import datetime, timezone
from typing import Optional

from pathlib import Path

# Must set SE_EPHE_PATH env var BEFORE importing swisseph
# (swisseph reads this at C library init, which happens at import time)
_EPHE_DIR = Path(__file__).resolve().parent.parent.parent.parent / "ephe"
os.environ["SE_EPHE_PATH"] = str(_EPHE_DIR).replace("\\", "/")

import swisseph as swe
from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder

logger = logging.getLogger(__name__)

# Point swisseph to the ephemeris data directory
# Use forward slashes — swisseph C library can fail with Windows backslashes
_EPHE_PATH = Path(__file__).resolve().parent.parent.parent.parent / "ephe"
swe.set_ephe_path(str(_EPHE_PATH).replace("\\", "/"))

# ── Thread-safety fix for Chiron ephemeris files ─────────────────────────────
# swe.set_ephe_path() stores the path in a C global that can be lost or reset
# in certain thread/process configurations (uvicorn workers, Strands SDK worker
# threads).  Chiron (unlike the main planets) has no Moshier analytical fallback
# and REQUIRES the seas_18.se1 file from the Swiss Ephemeris data set.
#
# Belt-and-suspenders: copy the .se1 file to the compiled-in default search path
# (\sweph\ephe\ on Windows, resolved relative to the current drive root) so that
# even if set_ephe_path is lost, swe.calc_ut can still locate the file.
_CHIRON_SE1 = "seas_18.se1"
_SRC_SE1 = _EPHE_PATH / _CHIRON_SE1

def _ensure_chiron_on_default_path() -> None:
    """Copy seas_18.se1 to the swisseph compiled-in default path as a fallback."""
    if not _SRC_SE1.exists():
        return
    # swe.EPHE_PATH is the compiled-in default, e.g. "\\sweph\\ephe\\"
    # On Windows this is relative to the current drive root.
    default_dir = Path(swe.EPHE_PATH)
    if not default_dir.is_absolute():
        # Resolve relative to the drive of the source file
        drive = Path(_SRC_SE1.anchor)
        default_dir = drive / str(default_dir).lstrip("/\\")
    dest = default_dir / _CHIRON_SE1
    if dest.exists():
        return
    try:
        default_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(_SRC_SE1), str(dest))
        logger.info("Copied %s to default swisseph path %s", _CHIRON_SE1, default_dir)
    except OSError as exc:
        logger.warning("Could not copy %s to %s: %s", _CHIRON_SE1, default_dir, exc)

_ensure_chiron_on_default_path()

# ── Zodiac Signs ──────────────────────────────────────────────────────────────

ZODIAC_SIGNS = [
    "Bélier", "Taureau", "Gémeaux", "Cancer",
    "Lion", "Vierge", "Balance", "Scorpion",
    "Sagittaire", "Capricorne", "Verseau", "Poissons",
]

ZODIAC_SIGNS_EN = [
    "Aries", "Taurus", "Gemini", "Cancer",
    "Leo", "Virgo", "Libra", "Scorpio",
    "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]

ZODIAC_SYMBOLS = ["♈", "♉", "♊", "♋", "♌", "♍", "♎", "♏", "♐", "♑", "♒", "♓"]

# ── Planet Definitions ────────────────────────────────────────────────────────

PLANETS = {
    "Soleil": swe.SUN,
    "Lune": swe.MOON,
    "Mercure": swe.MERCURY,
    "Vénus": swe.VENUS,
    "Mars": swe.MARS,
    "Jupiter": swe.JUPITER,
    "Saturne": swe.SATURN,
    "Uranus": swe.URANUS,
    "Neptune": swe.NEPTUNE,
    "Pluton": swe.PLUTO,
    "Nœud Nord": swe.MEAN_NODE,
    "Chiron": swe.CHIRON,
}

# Chiron (and other asteroid bodies) require .se1 ephemeris files —
# they have no Moshier analytical fallback.  Use FLG_SWIEPH for these.
_FILE_BASED_BODIES = frozenset({swe.CHIRON})

# ── Aspect Definitions ────────────────────────────────────────────────────────

ASPECTS = {
    "Conjonction": {"angle": 0, "orb": 8, "symbol": "☌", "nature": "majeur"},
    "Sextile": {"angle": 60, "orb": 6, "symbol": "⚹", "nature": "majeur"},
    "Carré": {"angle": 90, "orb": 7, "symbol": "□", "nature": "majeur"},
    "Trigone": {"angle": 120, "orb": 8, "symbol": "△", "nature": "majeur"},
    "Opposition": {"angle": 180, "orb": 8, "symbol": "☍", "nature": "majeur"},
    "Quinconce": {"angle": 150, "orb": 3, "symbol": "⚻", "nature": "mineur"},
    "Semi-sextile": {"angle": 30, "orb": 2, "symbol": "⚺", "nature": "mineur"},
}

# ── House Meanings ────────────────────────────────────────────────────────────

HOUSE_MEANINGS_FR = {
    1: "Personnalité, apparence, ego",
    2: "Finances, possessions, valeurs",
    3: "Communication, fratrie, études courtes",
    4: "Foyer, famille, racines",
    5: "Créativité, amour, enfants",
    6: "Santé, travail quotidien, service",
    7: "Relations, mariage, partenariats",
    8: "Transformation, sexualité, héritages",
    9: "Voyages, philosophie, études supérieures",
    10: "Carrière, réputation, ambition",
    11: "Amis, projets, espoirs",
    12: "Inconscient, secrets, spiritualité",
}


# ── Geocoding ─────────────────────────────────────────────────────────────────

_geolocator = Nominatim(user_agent="astrovoice-mvp")
_tz_finder = TimezoneFinder()


def geocode_place(place: str) -> dict:
    """Geocode a place name to latitude, longitude, and timezone.

    Args:
        place: City name or address (e.g., "Paris, France").

    Returns:
        Dict with keys: lat, lon, timezone, display_name.

    Raises:
        ValueError: If the place cannot be geocoded.
    """
    location = _geolocator.geocode(place)
    if not location:
        raise ValueError(f"Lieu introuvable : '{place}'. Veuillez préciser la ville et le pays.")

    tz_name = _tz_finder.timezone_at(lat=location.latitude, lng=location.longitude)
    if not tz_name:
        tz_name = "UTC"

    return {
        "lat": location.latitude,
        "lon": location.longitude,
        "timezone": tz_name,
        "display_name": location.address,
    }


# ── Astronomical Calculations ─────────────────────────────────────────────────


def degree_to_sign(degree: float) -> dict:
    """Convert ecliptic degree (0-360) to zodiac sign and position.

    Returns:
        Dict with sign_index, sign_fr, sign_symbol, degree_in_sign, dms_str.
    """
    sign_index = int(degree / 30) % 12
    degree_in_sign = degree % 30
    d = int(degree_in_sign)
    m = int((degree_in_sign - d) * 60)
    s = int(((degree_in_sign - d) * 60 - m) * 60)

    return {
        "sign_index": sign_index,
        "sign_fr": ZODIAC_SIGNS[sign_index],
        "sign_en": ZODIAC_SIGNS_EN[sign_index],
        "sign_symbol": ZODIAC_SYMBOLS[sign_index],
        "degree_in_sign": round(degree_in_sign, 2),
        "absolute_degree": round(degree, 2),
        "dms": f"{d}°{m:02d}'{s:02d}\"",
    }


def compute_planet_positions(dt: datetime, lat: float, lon: float) -> dict:
    """Compute positions of all planets for a given date/time and location.

    Uses Swiss Ephemeris for arc-second precision. Includes Sun through Pluto,
    North/South lunar nodes, and Chiron. Retrograde detection uses longitude
    speed (negative = retrograde).

    Args:
        dt: Datetime in UTC.
        lat: Latitude in degrees.
        lon: Longitude in degrees.

    Returns:
        Dict mapping planet names to their position data.
    """
    # Re-set ephemeris path each call (thread-safety: Strands runs tools in worker threads)
    _ephe_str = str(_EPHE_PATH).replace("\\", "/")
    swe.set_ephe_path(_ephe_str)

    jd = swe.julday(dt.year, dt.month, dt.day,
                     dt.hour + dt.minute / 60 + dt.second / 3600)

    positions = {}
    for name, planet_id in PLANETS.items():
        # Chiron has no Moshier analytical model — it needs the .se1 file,
        # so we must use FLG_SWIEPH.  Other planets use FLG_MOSEPH (no file I/O).
        if planet_id in _FILE_BASED_BODIES:
            flags = swe.FLG_SWIEPH | swe.FLG_SPEED
        else:
            flags = swe.FLG_MOSEPH | swe.FLG_SPEED
        try:
            result, _ret_flags = swe.calc_ut(jd, planet_id, flags)
        except swe.Error:
            # Last resort: re-set the path and retry once
            swe.set_ephe_path(_ephe_str)
            result, _ret_flags = swe.calc_ut(jd, planet_id, flags)
        lon_deg = result[0]   # ecliptic longitude
        speed = result[3]     # longitude speed (deg/day)

        sign_info = degree_to_sign(lon_deg)

        # South Node = North Node + 180°
        if name == "Nœud Nord":
            south_lon = (lon_deg + 180) % 360
            positions["Nœud Sud"] = {
                "name": "Nœud Sud",
                **degree_to_sign(south_lon),
                "retrograde": True,  # nodes are always retrograde
            }

        positions[name] = {
            "name": name,
            **sign_info,
            "retrograde": name not in ("Soleil", "Lune") and speed < 0,
        }

    return positions


def compute_houses(dt: datetime, lat: float, lon: float) -> dict:
    """Compute house cusps using the Placidus house system.

    Uses Swiss Ephemeris swe.houses() for precise Placidus house cusps,
    Ascendant, and Midheaven.

    Args:
        dt: Datetime in UTC.
        lat: Latitude in degrees.
        lon: Longitude in degrees.

    Returns:
        Dict with ascendant, midheaven, house_system, and house cusps.
    """
    swe.set_ephe_path(str(_EPHE_PATH).replace("\\", "/"))

    jd = swe.julday(dt.year, dt.month, dt.day,
                     dt.hour + dt.minute / 60 + dt.second / 3600)
    cusps, ascmc = swe.houses(jd, lat, lon, b"P")  # Placidus

    asc_deg = ascmc[0]
    mc_deg = ascmc[1]

    houses = {}
    for i in range(12):
        cusp_deg = cusps[i]
        houses[i + 1] = {
            "house": i + 1,
            "cusp_degree": round(cusp_deg, 2),
            **degree_to_sign(cusp_deg),
            "meaning": HOUSE_MEANINGS_FR.get(i + 1, ""),
        }

    return {
        "ascendant": {"degree": round(asc_deg, 2), **degree_to_sign(asc_deg)},
        "midheaven": {"degree": round(mc_deg, 2), **degree_to_sign(mc_deg)},
        "house_system": "Placidus",
        "houses": houses,
    }


def compute_part_of_fortune(
    sun_deg: float, moon_deg: float, asc_deg: float, is_night: bool = False
) -> dict:
    """Compute the Part of Fortune (Pars Fortunae) arabic lot.

    Day formula:  POF = ASC + Moon - Sun
    Night formula: POF = ASC + Sun - Moon

    Args:
        sun_deg: Sun ecliptic longitude in degrees.
        moon_deg: Moon ecliptic longitude in degrees.
        asc_deg: Ascendant degree.
        is_night: True if birth is a night chart (Sun below horizon).

    Returns:
        Dict with degree and zodiac sign info.
    """
    if is_night:
        pof_deg = (asc_deg + sun_deg - moon_deg) % 360
    else:
        pof_deg = (asc_deg + moon_deg - sun_deg) % 360
    return {"degree": round(pof_deg, 2), **degree_to_sign(pof_deg)}


def assign_planets_to_houses(
    planet_positions: dict, houses: dict
) -> dict:
    """Assign each planet to its house based on ecliptic longitude.

    Args:
        planet_positions: Output of compute_planet_positions.
        houses: Output of compute_houses.

    Returns:
        Updated planet_positions with 'house' key added.
    """
    cusps = [(h, houses["houses"][h]["cusp_degree"]) for h in range(1, 13)]

    for name, pos in planet_positions.items():
        planet_deg = pos["absolute_degree"]
        assigned_house = 12  # Default to 12th house

        for i in range(12):
            h_num = cusps[i][0]
            h_deg = cusps[i][1]
            next_deg = cusps[(i + 1) % 12][1]

            if next_deg > h_deg:
                if h_deg <= planet_deg < next_deg:
                    assigned_house = h_num
                    break
            else:  # Wraps around 360°
                if planet_deg >= h_deg or planet_deg < next_deg:
                    assigned_house = h_num
                    break

        pos["house"] = assigned_house
        pos["house_meaning"] = HOUSE_MEANINGS_FR.get(assigned_house, "")

    return planet_positions


def compute_aspects(
    positions_a: dict,
    positions_b: Optional[dict] = None,
    orb_factor: float = 1.0,
) -> list:
    """Compute aspects between two sets of planetary positions.

    If positions_b is None, computes aspects within positions_a (natal chart).

    Args:
        positions_a: First set of planet positions.
        positions_b: Second set (optional, for synastry/transits).
        orb_factor: Multiplier for orb tolerance (default 1.0).

    Returns:
        List of aspect dicts with planet_a, planet_b, aspect_name, etc.
    """
    if positions_b is None:
        positions_b = positions_a
        is_same = True
    else:
        is_same = False

    aspects_found = []
    planets_a = list(positions_a.items())
    planets_b = list(positions_b.items())

    for i, (name_a, pos_a) in enumerate(planets_a):
        start_j = i + 1 if is_same else 0
        for j in range(start_j, len(planets_b)):
            name_b, pos_b = planets_b[j]
            if is_same and name_a == name_b:
                continue

            deg_a = pos_a["absolute_degree"]
            deg_b = pos_b["absolute_degree"]
            diff = abs(deg_a - deg_b)
            if diff > 180:
                diff = 360 - diff

            for aspect_name, aspect_def in ASPECTS.items():
                orb = aspect_def["orb"] * orb_factor
                angle = aspect_def["angle"]
                deviation = abs(diff - angle)

                if deviation <= orb:
                    intensity = round(1 - (deviation / orb), 2)
                    aspects_found.append({
                        "planet_a": name_a,
                        "planet_b": name_b,
                        "aspect": aspect_name,
                        "symbol": aspect_def["symbol"],
                        "nature": aspect_def["nature"],
                        "exact_angle": angle,
                        "actual_angle": round(diff, 2),
                        "orb": round(deviation, 2),
                        "intensity": intensity,
                    })

    # Sort by intensity (strongest first)
    aspects_found.sort(key=lambda a: a["intensity"], reverse=True)
    return aspects_found
