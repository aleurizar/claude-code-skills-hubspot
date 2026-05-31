#!/usr/bin/env python3
"""Print the standard output paths for a HubSpot RevOps skill run.

Usage:
    output_paths.py <skill-name> [timestamp]

The optional timestamp should already be in YYYY-MM-DD-HHMM form. When omitted,
the script uses the current local time.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import sys


def skill_type() -> str | None:
    skill_md = Path(__file__).resolve().parents[1] / "SKILL.md"
    if not skill_md.is_file():
        return None
    for line in skill_md.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("skill_type:"):
            return stripped.split(":", 1)[1].strip()
    return None


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print("Usage: output_paths.py <skill-name> [timestamp]", file=sys.stderr)
        return 2

    skill_name = sys.argv[1]
    timestamp = sys.argv[2] if len(sys.argv) == 3 else datetime.now().strftime("%Y-%m-%d-%H%M")
    output_dir = Path("outputs") / skill_name / timestamp

    print(f"output_dir={output_dir}")
    print(f"audit_csv={output_dir / 'audit.csv'}")
    print(f"summary_md={output_dir / 'summary.md'}")
    if skill_type() == "data":
        print(f"baseloop_url={output_dir / 'baseloop.url'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
