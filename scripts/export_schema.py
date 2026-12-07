"""Write schema/report.schema.json from the Pydantic models. ``--check`` fails if it's stale."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from lockframe.report import export_schema

TARGET = Path(__file__).resolve().parents[1] / "schema" / "report.schema.json"


def render() -> str:
    return json.dumps(export_schema(), indent=2, sort_keys=True) + "\n"


def main(argv: list[str]) -> int:
    text = render()
    if "--check" in argv:
        current = TARGET.read_text("utf-8") if TARGET.exists() else ""
        if current != text:
            print(f"{TARGET} is out of date. Run: uv run python scripts/export_schema.py")
            return 1
        print("Report schema is up to date.")
        return 0
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(text, encoding="utf-8")
    print(f"Wrote {TARGET}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
