"""Build the complete draft card set and join the browser capture manifests."""
import argparse
from datetime import date
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
GROUPS = ("shares", "names", "comparisons")


def build_all(analysis, output, start, end, built, events=None):
    output.mkdir(parents=True, exist_ok=False)
    jobs = []
    for group in GROUPS:
        target = output / group
        command = [sys.executable, "-I", str(HERE / group / "build.py"),
                   "--analysis", str(analysis), "--window-start", str(start), "--window-end", str(end),
                   "--built-date", str(built), "--out", str(target)]
        if group == "names" and events is not None:
            command += ["--events", str(events)]
        subprocess.run(command, check=True)
        for job in json.loads((target / "jobs.json").read_text(encoding="utf-8")):
            for field in ("html", "png"):
                job[field] = (Path(group) / job[field]).as_posix()
            jobs.append(job)
    if len({job["html"] for job in jobs}) != len(jobs):
        raise ValueError("Repeated card in capture manifest")
    (output / "jobs.json").write_text(json.dumps(jobs, indent=2) + "\n", encoding="utf-8")
    return jobs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--window-start", required=True, type=date.fromisoformat)
    parser.add_argument("--window-end", required=True, type=date.fromisoformat)
    parser.add_argument("--built-date", required=True, type=date.fromisoformat)
    parser.add_argument("--events", type=Path)
    args = parser.parse_args()
    build_all(args.analysis, args.out, args.window_start, args.window_end, args.built_date, args.events)


if __name__ == "__main__":
    main()
