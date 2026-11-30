"""Export deterministic API schema; --check fails when the committed contract is stale."""

import argparse
import json
from pathlib import Path

from backend.app.main import app


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    destination = Path(__file__).resolve().parents[1] / "docs/api/openapi.json"
    content = json.dumps(app.openapi(), indent=2, sort_keys=True) + "\n"
    if args.check:
        if not destination.exists() or destination.read_text() != content:
            parser.exit(1, "OpenAPI contract is stale. Run python -m scripts.export_openapi.\n")
    else:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content)


if __name__ == "__main__":
    main()
