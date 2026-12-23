"""NASA NeoWs feed access, normalization, and local window caching."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import os
import tempfile
from typing import Any, Iterator

import pandas as pd
import requests
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

FEED_URL = "https://api.nasa.gov/neo/rest/v1/feed"
LUNAR_DISTANCE_KM = 384400.0
DEFAULT_CACHE = Path(__file__).resolve().parents[1] / "data" / "cache"
COLUMNS = [
    "name", "neo_id", "date", "diameter_min_m", "diameter_max_m",
    "diameter_mid_m", "miss_km", "lunar_distances", "speed_kmh", "hazardous",
]


class NeoWsError(RuntimeError):
    """A user-facing feed or cache error."""


def date_chunks(start: date, end: date) -> Iterator[tuple[date, date]]:
    """Yield inclusive, nonoverlapping windows of at most seven calendar days."""
    if end < start:
        raise ValueError("End date must be on or after start date.")
    current = start
    while current <= end:
        last = current + timedelta(days=min(6, (end - current).days))
        yield current, last
        if last == end:
            break
        current = last + timedelta(days=1)


def get_api_key() -> str:
    """Load the key from the environment or the repository's .env file."""
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    key = os.getenv("NASA_API_KEY", "").strip()
    if not key or key == "your-key-here":
        raise NeoWsError("Set NASA_API_KEY in .env or your environment. See .env.example.")
    return key


def create_session() -> requests.Session:
    """Create a session that retries transient server failures on GET."""
    session = requests.Session()
    retry = Retry(total=3, backoff_factor=0.5, status_forcelist=(500, 502, 503, 504),
                  allowed_methods=frozenset({"GET"}), raise_on_status=False)
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session


def fetch_window(start: date, end: date, session: requests.Session) -> dict[str, Any]:
    """Fetch one inclusive window and translate HTTP failures into useful messages."""
    if end < start or (end - start).days > 6:
        raise ValueError("A feed window must contain one to seven days.")
    try:
        response = session.get(FEED_URL, params={
            "start_date": start.isoformat(), "end_date": end.isoformat(),
            "api_key": get_api_key(),
        }, timeout=30)
    except requests.RequestException as exc:
        raise NeoWsError("Could not reach NASA NeoWs. Check your connection and try again.") from exc
    if response.status_code == 429:
        raise NeoWsError("NASA rate limit reached (429). Wait before retrying or use cached windows.")
    if response.status_code in (401, 403):
        raise NeoWsError("NASA rejected the API key (401/403). Check NASA_API_KEY and its access.")
    if not response.ok:
        raise NeoWsError(f"NASA NeoWs returned HTTP {response.status_code}. Try again later.")
    try:
        payload = response.json()
    except ValueError as exc:
        raise NeoWsError("NASA returned an unreadable response. Try again later.") from exc
    if not isinstance(payload, dict) or not isinstance(payload.get("near_earth_objects"), dict):
        raise NeoWsError("NASA returned an unexpected feed format.")
    return payload


def flatten_feed(payload: dict[str, Any]) -> pd.DataFrame:
    """Normalize date-grouped objects, using the Earth approach for each date."""
    rows: list[dict[str, Any]] = []
    try:
        for day, objects in payload["near_earth_objects"].items():
            for obj in objects:
                approaches = obj["close_approach_data"]
                approach = next((a for a in approaches
                                 if a.get("close_approach_date") == day
                                 and a.get("orbiting_body", "Earth") == "Earth"), None)
                if approach is None:
                    raise ValueError("No matching Earth approach")
                diameter = obj["estimated_diameter"]["meters"]
                low = float(diameter["estimated_diameter_min"])
                high = float(diameter["estimated_diameter_max"])
                miss = float(approach["miss_distance"]["kilometers"])
                speed = float(approach["relative_velocity"]["kilometers_per_hour"])
                hazardous = obj["is_potentially_hazardous_asteroid"]
                if not isinstance(hazardous, bool):
                    raise ValueError("Invalid hazard classification")
                rows.append({
                    "name": str(obj["name"]), "neo_id": str(obj["id"]), "date": day,
                    "diameter_min_m": low, "diameter_max_m": high,
                    "diameter_mid_m": (low + high) / 2, "miss_km": miss,
                    "lunar_distances": miss / LUNAR_DISTANCE_KM,
                    "speed_kmh": speed, "hazardous": hazardous,
                })
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise NeoWsError("NASA returned incomplete or invalid asteroid data.") from exc
    frame = pd.DataFrame(rows, columns=COLUMNS)
    validate_frame(frame)
    return frame


def validate_frame(frame: pd.DataFrame) -> None:
    """Validate the normalized schema and numeric values before use."""
    if list(frame.columns) != COLUMNS:
        raise NeoWsError("Invalid asteroid data columns. Refresh the affected cache.")
    if frame.empty:
        return
    numeric = ["diameter_min_m", "diameter_max_m", "diameter_mid_m",
               "miss_km", "lunar_distances", "speed_kmh"]
    import numpy as np
    try:
        values = frame[numeric].to_numpy(dtype=float)
        if not np.isfinite(values).all() or (values < 0).any():
            raise ValueError("Invalid numeric values")
        if (frame["diameter_min_m"] > frame["diameter_max_m"]).any():
            raise ValueError("Invalid diameter range")
        for day in frame["date"]:
            date.fromisoformat(str(day))
        if not frame["hazardous"].isin([True, False]).all():
            raise ValueError("Invalid hazard classification")
    except (TypeError, ValueError) as exc:
        raise NeoWsError("Asteroid data failed validation. Refresh the affected cache.") from exc


def cache_path(cache_dir: Path, start: date, end: date) -> Path:
    """Return the deterministic CSV path for a requested window."""
    return cache_dir / f"neows_{start.isoformat()}_{end.isoformat()}.csv"


def read_cache(path: Path) -> pd.DataFrame:
    """Read and validate a cached window, preserving object IDs as strings."""
    try:
        frame = pd.read_csv(path, dtype={"neo_id": str, "hazardous": bool},
                            keep_default_na=False)
        validate_frame(frame)
        return frame
    except (OSError, ValueError, pd.errors.ParserError) as exc:
        raise NeoWsError(f"Could not read {path.name}. Refresh to replace it.") from exc


def write_cache(frame: pd.DataFrame, path: Path) -> None:
    """Write a CSV atomically so concurrent readers never see a partial file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                         dir=path.parent, suffix=".tmp", delete=False) as handle:
            temporary = Path(handle.name)
            frame.to_csv(handle, index=False)
        temporary.replace(path)
    except OSError as exc:
        raise NeoWsError("Could not write the local cache. Check directory permissions.") from exc
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def load_objects(start: date, end: date, refresh: bool = False,
                 cache_dir: Path = DEFAULT_CACHE) -> pd.DataFrame:
    """Load all requested dates, fetching only uncached windows unless refreshed."""
    windows = list(date_chunks(start, end))
    frames = []
    with create_session() as session:
        for first, last in windows:
            path = cache_path(cache_dir, first, last)
            if path.exists() and not refresh:
                frame = read_cache(path)
            else:
                frame = flatten_feed(fetch_window(first, last, session))
                write_cache(frame, path)
            frames.append(frame)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=COLUMNS)


def cache_pull_dates(start: date, end: date, cache_dir: Path = DEFAULT_CACHE) -> list[str]:
    """Return UTC modification dates for cached windows in the range."""
    paths = [cache_path(cache_dir, a, b) for a, b in date_chunks(start, end)]
    return sorted({datetime.fromtimestamp(p.stat().st_mtime, timezone.utc).date().isoformat()
                   for p in paths if p.exists()})
