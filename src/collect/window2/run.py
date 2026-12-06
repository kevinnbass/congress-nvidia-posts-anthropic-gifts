"""Collect and export a later window using the two-pass public timeline method."""
import argparse
import csv
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))

import collect as c
import harvest
import finalize
import export_round2
import probe404
import resume
import closing_pass
import retry_round3
import export_round3


def setup(args):
    c.ROOT = args.out.resolve()
    c.RAW, c.STATE, c.LOG = (c.ROOT / name for name in ("raw", "state", "collection-output.txt"))
    c.ACCOUNTS, c.ROSTER = args.accounts.resolve(), args.members.resolve()
    c.PRIOR_POSTS = args.prior_posts.resolve() if args.prior_posts else None
    c.HISTORICAL_RAW = args.historical_raw.resolve() if args.historical_raw else None
    c.SELECTOR = HERE.parents[1] / "select/select_for_coding.py"
    c.ONLY_HANDLE = harvest.norm(args.only_handle) if args.only_handle else None
    c.START = args.start.replace(tzinfo=c.CHI)
    c.END = args.end_exclusive
    if c.END.tzinfo is None or c.END <= c.START:
        raise ValueError("Supply an exclusive end after the start with an explicit UTC offset")
    c.OVERLAP_START = c.START - timedelta(days=3) if c.PRIOR_POSTS else c.START
    c.DEADLINE = time.time() + args.max_minutes * 60
    c.SERVICE_STOP.clear()
    finalize.OUT = c.ROOT / "out"
    probe404.PROBE = c.STATE / "probe404"
    for path in (c.RAW, c.STATE / "profiles", finalize.OUT):
        path.mkdir(parents=True, exist_ok=True)
    settings = json.dumps({
        "start": c.START.isoformat(), "end_exclusive": c.END.isoformat(),
        "handle": c.ONLY_HANDLE, "accounts": str(c.ACCOUNTS), "members": str(c.ROSTER),
        "prior_posts": str(c.PRIOR_POSTS), "historical_raw": str(c.HISTORICAL_RAW),
    }, sort_keys=True)
    saved = c.STATE / "window.json"
    if saved.is_file() and saved.read_text() != settings:
        raise ValueError("The output folder already holds a different collection")
    saved.write_text(settings)
    if (c.STATE / "source_stop").is_file():
        c.SERVICE_STOP.set()


def first_export():
    first = c.ROOT / "first_export"
    if not first.exists():
        finalize.make_exports(write_checks=False)
        first.mkdir()
        for name in ("posts_all_ext.tsv", "posts_ext_topic.tsv", "remaining_handles.tsv"):
            source, target = finalize.OUT / name, first / name
            target.write_bytes(source.read_bytes())
    return first / "posts_all_ext.tsv"


def run(args):
    csv.field_size_limit(32 * 1024 * 1024)
    setup(args)
    first = c.ROOT / "first_export/posts_all_ext.tsv"
    if args.stage == "first" and not c.SERVICE_STOP.is_set():
        harvest.main()
        first = first_export()
    elif args.stage == "follow-up" and not c.SERVICE_STOP.is_set():
        if not first.is_file():
            raise ValueError("Finish the first stage in this output folder before following up")
        stamp = c.STATE / "second_pass_utc.txt"
        if not stamp.exists():
            stamp.write_text(datetime.now(timezone.utc).isoformat() + "\n")
        probe404.main()
        if not c.SERVICE_STOP.is_set():
            resume.main()
        if not c.SERVICE_STOP.is_set() and (c.STATE / "walk_plan.tsv").is_file():
            closing_pass.main()
            closing_pass.profile_followup()
    elif args.stage in {"retry", "retry-export"}:
        if args.stage == "retry" and not c.SERVICE_STOP.is_set():
            retry_round3.collect_round()
        return export_round3.build()
    return export_round2.build(first)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start", required=True, type=lambda value: datetime.strptime(value, "%Y-%m-%d"))
    p.add_argument("--end-exclusive", required=True, type=datetime.fromisoformat)
    p.add_argument("--accounts", required=True, type=Path)
    p.add_argument("--members", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--prior-posts", type=Path, help="Earlier all-posts TSV for the seeded overlap comparison.")
    p.add_argument("--historical-raw", type=Path, help="Optional earlier collection's raw envelope directory.")
    p.add_argument("--only-handle", help="Pilot one registered account in a separate output folder.")
    p.add_argument("--max-minutes", type=int, default=360)
    p.add_argument("--stage", choices=("first", "follow-up", "export", "retry", "retry-export"), default="first")
    args = p.parse_args()
    try:
        raise SystemExit(run(args))
    except (OSError, KeyError, ValueError) as error:
        p.exit(1, f"{error}\n")
