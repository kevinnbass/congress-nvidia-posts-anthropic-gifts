#!/usr/bin/env python3
"""Rebuild the entry from the saved inputs with python3 -I -B build/rebuild.py."""

import csv
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parents[1]
STEPS = (
    ("build/make_pages.py",),
    ("build/make_sources.py",),
    ("build/make_record.py",),
    ("build/build_card.py", "build/spec.json", "figure"),
    ("build/make_readme.py",),
    ("build/make_manifest.py",),
)


def main():
    if len(sys.argv) != 1:
        raise SystemExit("Usage: python3 -I -B build/rebuild.py")
    for step in STEPS:
        result = subprocess.run([sys.executable, "-I", "-B", *step], cwd=HERE)
        if result.returncode:
            print(f"Rebuild stopped at {step[0]}", file=sys.stderr)
            return result.returncode
        if step[0] == "build/make_sources.py":
            with (HERE / "sources.tsv").open(encoding="utf-8", newline="") as stream:
                rows = csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE)
                ids = [row["source_id"] for row in rows]
            if ids != [f"S{i}" for i in range(1, 21)]:
                raise SystemExit("Expected source rows S1 through S20 in sources.tsv")
    print("rebuild: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
