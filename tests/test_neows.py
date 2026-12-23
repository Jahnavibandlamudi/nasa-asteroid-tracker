"""Offline tests for NeoWs normalization, windows, HTTP handling, and caching."""

from datetime import date
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from src.neows import (COLUMNS, NeoWsError, cache_path, date_chunks, fetch_window,
                       flatten_feed, load_objects, read_cache, write_cache)


@pytest.fixture
def payload():
    """Return a small date-grouped feed with NASA's numeric strings."""
    return {"near_earth_objects": {"2025-01-01": [{
        "id": "00123", "name": "Example", "is_potentially_hazardous_asteroid": True,
        "estimated_diameter": {"meters": {"estimated_diameter_min": 10,
                                           "estimated_diameter_max": 30}},
        "close_approach_data": [{
            "close_approach_date": "2025-01-01", "orbiting_body": "Earth",
            "miss_distance": {"kilometers": "384400"},
            "relative_velocity": {"kilometers_per_hour": "12345.6"},
        }],
    }]}}


def test_chunks_are_inclusive_and_nonoverlapping():
    windows = list(date_chunks(date(2025, 1, 1), date(2025, 1, 16)))
    assert windows == [(date(2025, 1, 1), date(2025, 1, 7)),
                       (date(2025, 1, 8), date(2025, 1, 14)),
                       (date(2025, 1, 15), date(2025, 1, 16))]
    assert list(date_chunks(date(2025, 1, 1), date(2025, 1, 1))) == [
        (date(2025, 1, 1), date(2025, 1, 1))]
    with pytest.raises(ValueError):
        list(date_chunks(date(2025, 1, 2), date(2025, 1, 1)))


def test_flatten_casts_and_calculates(payload):
    frame = flatten_feed(payload)
    assert list(frame.columns) == COLUMNS
    row = frame.iloc[0]
    assert row["neo_id"] == "00123"
    assert row["diameter_mid_m"] == 20
    assert isinstance(row["miss_km"], float)
    assert isinstance(row["speed_kmh"], float)
    assert row["speed_kmh"] == pytest.approx(12345.6)
    assert row["lunar_distances"] == pytest.approx(1.0)
    assert bool(row["hazardous"])


def test_empty_and_invalid_payload(payload):
    assert flatten_feed({"near_earth_objects": {}}).empty
    del payload["near_earth_objects"]["2025-01-01"][0]["estimated_diameter"]
    with pytest.raises(NeoWsError, match="invalid"):
        flatten_feed(payload)


def test_cache_round_trip(tmp_path, payload):
    path = cache_path(tmp_path, date(2025, 1, 1), date(2025, 1, 7))
    frame = flatten_feed(payload)
    write_cache(frame, path)
    pd.testing.assert_frame_equal(read_cache(path), frame)


def test_cached_windows_and_refresh(tmp_path, payload):
    start, end = date(2025, 1, 1), date(2025, 1, 7)
    with patch("src.neows.fetch_window", return_value=payload) as fetch:
        first = load_objects(start, end, cache_dir=tmp_path)
        second = load_objects(start, end, cache_dir=tmp_path)
        assert fetch.call_count == 1
        pd.testing.assert_frame_equal(first, second)
        load_objects(start, end, refresh=True, cache_dir=tmp_path)
        assert fetch.call_count == 2


@pytest.mark.parametrize(("status", "message"), [(429, "rate limit"), (403, "API key"),
                                                 (401, "API key"), (500, "HTTP 500")])
def test_http_errors(status, message):
    session = MagicMock()
    session.get.return_value.status_code = status
    session.get.return_value.ok = False
    with patch("src.neows.get_api_key", return_value="test"):
        with pytest.raises(NeoWsError, match=message):
            fetch_window(date(2025, 1, 1), date(2025, 1, 1), session)


def test_missing_key(monkeypatch):
    monkeypatch.delenv("NASA_API_KEY", raising=False)
    with patch("src.neows.load_dotenv"):
        from src.neows import get_api_key
        with pytest.raises(NeoWsError, match="NASA_API_KEY"):
            get_api_key()
