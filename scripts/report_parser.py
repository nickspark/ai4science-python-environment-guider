"""Parse APEG community reports.

This script is intentionally lightweight for v1.0.
It validates report JSON files against basic required fields.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


REQUIRED = {"repo", "result", "environment"}
VALID_RESULTS = {"success", "partial", "fail"}


def validate_report(path: Path) -> bool:
    data = json.loads(path.read_text(encoding="utf-8"))
    missing = REQUIRED - set(data)
    if missing:
        raise ValueError(f"{path}: missing required fields: {sorted(missing)}")
    if data["result"] not in VALID_RESULTS:
        raise ValueError(f"{path}: invalid result {data['result']!r}")
    if not isinstance(data["environment"], dict):
        raise ValueError(f"{path}: environment must be an object")
    return True


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python scripts/report_parser.py report.json [report2.json ...]")
        return 2

    for arg in sys.argv[1:]:
        validate_report(Path(arg))
        print(f"OK: {arg}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
