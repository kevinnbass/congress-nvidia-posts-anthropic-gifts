"""Rebuild from the four federal documents and four Senate and hearing files."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    if len(sys.argv) != 1:
        raise SystemExit("Run python3 -I -B build/rebuild.py")
    for step in ("make_record", "make_hearing", "make_card", "join_tables", "make_manifest"):
        subprocess.run([sys.executable, "-I", "-B", f"build/{step}.py"], cwd=ROOT, check=True)
    print("Rebuilt the figure and the tables.")


if __name__ == "__main__":
    main()
