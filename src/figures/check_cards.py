"""Run the source, geometry and wording checks for the complete card set."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis", required=True, type=Path)
    parser.add_argument("--cards", required=True, type=Path)
    parser.add_argument("--window-start")
    parser.add_argument("--window-end")
    args = parser.parse_args()
    study = json.loads((HERE.parents[1] / "data/study.json").read_text(encoding="utf-8"))
    success = True
    for group in ("shares", "names", "comparisons"):
        check = subprocess.run([sys.executable, "-I", str(HERE / group / "check.py"),
                                "--analysis", str(args.analysis), "--out", str(args.cards / group),
                                "--window-start", args.window_start or study["window_start"],
                                "--window-end", args.window_end or study["window_end"]])
        success &= check.returncode == 0
    return int(not success)


if __name__ == "__main__":
    raise SystemExit(main())
