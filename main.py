"""Command-line interface for the Near-Earth Asteroid Tracker."""

import argparse
from datetime import date
import sys

from src.neows import NeoWsError, cache_pull_dates, load_objects, validate_frame


def main() -> int:
    """Fetch and display the closest approaches in an inclusive date range."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", required=True, type=date.fromisoformat, help="Start date YYYY-MM-DD")
    parser.add_argument("--end", required=True, type=date.fromisoformat, help="End date YYYY-MM-DD")
    parser.add_argument("--refresh", action="store_true", help="Replace cached windows")
    parser.add_argument("--top", type=int, default=15, help="Number of closest approaches")
    args = parser.parse_args()
    if args.top < 1:
        parser.error("--top must be positive")
    try:
        frame = load_objects(args.start, args.end, args.refresh)
        validate_frame(frame)
        if frame.empty:
            print("No asteroid approaches found for this date range.")
            return 0
        columns = ["name", "neo_id", "date", "diameter_mid_m", "miss_km",
                   "lunar_distances", "speed_kmh", "hazardous"]
        print(frame.sort_values("miss_km")[columns].head(args.top).to_string(index=False))
        print("Units: diameter_mid_m = m; miss_km = km; lunar_distances = LD; speed_kmh = km/h.")
        print("Diameter is a brightness-based estimate. Hazard classification is not an impact prediction.")
        print("Cache pull dates (UTC):", ", ".join(cache_pull_dates(args.start, args.end)))
        return 0
    except (NeoWsError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
