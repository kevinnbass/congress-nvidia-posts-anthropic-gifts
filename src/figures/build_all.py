"""Build all card views and join the browser capture manifests."""
import argparse
from datetime import date
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEGACY_GROUPS = ("shares", "names", "comparisons")
GROUPS = ("a", "d", "c")
WINDOWS = {"w1": "window1", "w2": "window2", "both": "both"}


def build_all(analysis, output, start, end, built, events=None, *, legacy=False, roster=None, label=None, controls=None):
    output.mkdir(parents=True, exist_ok=False)
    jobs = []
    for group in LEGACY_GROUPS if legacy else GROUPS:
        target = output / group
        command = [sys.executable, "-I", str(HERE / group / "build.py"),
                   "--analysis", str(analysis), "--window-start", str(start), "--window-end", str(end),
                   "--built-date", str(built), "--out", str(target)]
        if group in {"names", "c"} and events is not None:
            command += ["--events", str(events)]
        if not legacy:
            if controls is not None:
                command += ["--controls", str(controls)]
            if roster is not None:
                command += ["--roster", str(roster)]
            if label is not None:
                command += ["--window-label", label]
        subprocess.run(command, check=True)
        for job in json.loads((target / "jobs.json").read_text(encoding="utf-8")):
            for field in ("html", "png"):
                job[field] = (Path(group) / Path(job[field]).name).as_posix()
            jobs.append(job)
    if len({job["html"] for job in jobs}) != len(jobs):
        raise ValueError("Repeated card in capture manifest")
    (output / "jobs.json").write_text(json.dumps(jobs, indent=2) + "\n", encoding="utf-8")
    return jobs


def build_release(analysis, output, built, meta, controls=None):
    legacy = meta["cards_mode"] == "first-release"
    if not legacy:
        output.mkdir(parents=True, exist_ok=False)
    all_jobs = []
    for window, sub in WINDOWS.items():
        if legacy and window != "w1":
            break
        suffix = Path() if legacy else Path(sub)
        target = output / suffix
        start = meta["next_window_start" if window == "w2" else "window_start"]
        end = meta["window_end" if window == "w1" else "next_window_end"]
        labels = meta.get("card_window_labels", {})
        date_on_cards = date.fromisoformat(meta.get("card_build_dates", {}).get(window, meta["published_build_date"]))
        jobs = build_all(analysis / f"analysis-{window}", target, start, end, built or date_on_cards,
                         legacy=legacy, roster=analysis / "analysis-w1/member_table.tsv", label=labels.get(window),
                         controls=controls)
        yield (ROOT / "cards" / suffix, ROOT / "expected/cards" / suffix, target, jobs, date_on_cards)
        for job in jobs:
            all_jobs.append(dict(job, html=(suffix / job["html"]).as_posix(), png=(suffix / job["png"]).as_posix()))
    (output / "jobs.json").write_text(json.dumps(all_jobs, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--window-start", required=True, type=date.fromisoformat)
    parser.add_argument("--window-end", required=True, type=date.fromisoformat)
    parser.add_argument("--built-date", required=True, type=date.fromisoformat)
    parser.add_argument("--events", type=Path)
    parser.add_argument("--controls", type=Path)
    parser.add_argument("--roster", type=Path)
    parser.add_argument("--window-label")
    args = parser.parse_args()
    meta = json.loads((ROOT / "data/study.json").read_text())
    build_all(args.analysis, args.out, args.window_start, args.window_end, args.built_date, args.events,
              legacy=meta["cards_mode"] == "first-release", roster=args.roster, label=args.window_label,
              controls=args.controls)


if __name__ == "__main__":
    main()
