"""Shared pytest fixtures for AstroVoice backend tests."""

import pytest
from datetime import datetime, timezone


@pytest.fixture
def paris_coords() -> dict:
    """Known coordinates for Paris, France."""
    return {"lat": 48.8566, "lon": 2.3522, "timezone": "Europe/Paris"}


@pytest.fixture
def birth_dt_utc() -> datetime:
    """Standard test birth datetime: 15/03/1990 14:30 Paris → 13:30 UTC."""
    return datetime(1990, 3, 15, 13, 30, 0, tzinfo=timezone.utc)


@pytest.fixture
def now_utc() -> datetime:
    """Current UTC datetime for transit tests."""
    return datetime.now(timezone.utc)
