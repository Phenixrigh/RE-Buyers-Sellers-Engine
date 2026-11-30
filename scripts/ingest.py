"""Run from repository root: python -m scripts.ingest --demo or --year 2023 --state 06."""

import argparse
import os
from pathlib import Path

from pipelines.census.acs import fetch_counties, ingest_bytes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--demo", action="store_true", help="Explicitly load synthetic fixture data"
    )
    parser.add_argument("--year", type=int, default=2023)
    parser.add_argument("--state", default="06", help="Two-digit state FIPS for live ACS download")
    parser.add_argument("--data-dir", type=Path, default=Path(os.getenv("RE_DATA_DIR", "data")))
    args = parser.parse_args()
    if args.demo:
        fixture = Path(__file__).resolve().parents[1] / "tests/fixtures/acs_counties_synthetic.json"
        snapshot = ingest_bytes(
            fixture.read_bytes(), year=args.year, root=args.data_dir, synthetic=True
        )
    else:
        snapshot = fetch_counties(year=args.year, state=args.state, root=args.data_dir)
    print(f"Published {'SYNTHETIC' if args.demo else 'ACS'} snapshot: {snapshot}")


if __name__ == "__main__":
    main()
