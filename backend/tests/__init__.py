"""Shared fixtures for AstroVoice backend tests."""

import pytest


@pytest.fixture
def paris_coords():
    """Known coordinates for Paris, France."""
    return {"lat": 48.8566, "lon": 2.3522, "timezone": "Europe/Paris"}


@pytest.fixture
def birth_dt_utc():
    """Standard test birth datetime: 15/03/1990 14:30 Paris → 13:30 UTC."""
    from datetime import datetime, timezone

    return datetime(1990, 3, 15, 13, 30, 0, tzinfo=timezone.utc)
