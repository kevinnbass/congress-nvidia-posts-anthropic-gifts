#!/usr/bin/env python3
"""Rebuilds this figure's tables, record, elements table and picture from the files of this folder and compares each with the copy
held here. Run from the repository root:
  python3 -I -B figures/MA1-all-committees/build/reproduce.py --out <new folder> [--member-table <file>] [--self-test]
The member table is the file --member-table names, or else the repository's own expected/analysis_w1/member_table.tsv when it is
there. With a member table, step 0 makes members.tsv from it and compares it byte for byte with data/committees/MA1-all-committees/members.tsv; the count is
then rebuilt from data/committees/MA1-all-committees/ as held. Without one, step 0 is left out and the script says so.
Steps: (1) build/tables.py -> the four count tables; (2) build/make_record.py -> figure_record.tsv; (3) build/draw.py -> figure.png
and elements.tsv. Every output is compared byte for byte with the copy held here.
--self-test: each planted fault of SELF_TESTS is made in a copy of data/committees/MA1-all-committees/ and steps 1 to 3 are run on the copy. A fault counts as
caught only when every step ran and at least one value the figure prints (a record row elements.tsv cites) differs from the record
held here; a step that stops with an error is a FAIL, never a fault caught.
Writes only into <new folder>, which must not exist; removes nothing. Last line: REPRODUCED (exit 0) or NOT REPRODUCED (exit 1)."""
import argparse, csv, filecmp, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parent.parent
DATA = ROOT / "data" / "committees" / "MA1-all-committees"
MEMBER_TABLE = ROOT / "expected" / "analysis_w1" / "member_table.tsv"
SELF_TESTS = [
    "one dollar added to the gifts of the first senator with a gift in a copy of data/committees/MA1-all-committees/members.tsv",
]
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--member-table")
ap.add_argument("--self-test", action="store_true")
a = ap.parse_args()
OUT = Path(a.out).resolve()
if OUT.exists():
    print(f"FAIL | the output folder {a.out} exists: name a new one")
    print("NOT REPRODUCED")
    sys.exit(1)
OUT.mkdir(parents=True)


def run(*args, show=True):
    r = subprocess.run([sys.executable, "-I", "-B", *map(str, args)], cwd=HERE, capture_output=True, text=True)
    if show:
        for line in (r.stdout + r.stderr).splitlines()[-4:]:
            print("   ", line)
    if r.returncode:
        print(f"FAIL | step {Path(str(args[0])).name} stopped with exit {r.returncode}")
    return r.returncode == 0


def same(new, held, label, show=True):
    ok = Path(new).exists() and filecmp.cmp(new, held, shallow=False)
    if show:
        print(f"{'PASS' if ok else 'FAIL'} | {label}: {Path(new).name} {'equals' if ok else 'DIFFERS from'} {Path(held).relative_to(ROOT)}")
    return ok


def once(rec, out, show=True):
    """-> (every step ran, every output equals the copy held here)"""
    ran = run("build/tables.py", "--record", rec, "--out", out / "tables", show=show)
    eq = all([same(out / "tables" / f"{t}.tsv", DATA / f"{t}.tsv", "table", show) for t in ("gifts_by_committee", "apart", "chambers", "points_vs_chamber")])
    ran &= run("build/make_record.py", "--tables", out / "tables", "--out", out / "figure_record.tsv", show=show)
    eq &= same(out / "figure_record.tsv", DATA / "figure_record.tsv", "record", show)
    ran &= run("build/draw.py", "--record", out / "figure_record.tsv", "--fonts", HERE / "fonts", "--out", out / "drawn", show=show)
    eq &= same(out / "drawn" / "elements.tsv", HERE / "elements.tsv", "elements", show)
    eq &= same(out / "drawn" / "figure.png", HERE / "figure.png", "picture (byte for byte)", show)
    return ran, eq


def plant(i, folder):
    """Makes planted fault i of SELF_TESTS in the copy of data/committees/MA1-all-committees/ at folder."""
    if i == 0:
        rows = list(csv.reader(open(folder / "members.tsv", encoding="utf-8", newline=""), delimiter="\t"))
        k = next(k for k, r in enumerate(rows) if k and r[3] == "Senate" and float(r[5] or 0) > 0)
        rows[k][5] = f"{float(rows[k][5]) + 1:.2f}"
        with open(folder / "members.tsv", "w", newline="", encoding="utf-8") as f:
            csv.writer(f, delimiter="\t", lineterminator="\n").writerows(rows)


def printed_differences(new_record):
    """Record rows that elements.tsv cites whose value differs from the record held here."""
    held = {r["id"]: r["value"] for r in csv.DictReader(open(DATA / "figure_record.tsv", encoding="utf-8", newline=""), delimiter="\t")}
    if not Path(new_record).exists():
        return []
    new = {r["id"]: r["value"] for r in csv.DictReader(open(new_record, encoding="utf-8", newline=""), delimiter="\t")}
    cited = set()
    for e in csv.DictReader(open(HERE / "elements.tsv", encoding="utf-8", newline=""), delimiter="\t"):
        cited.update(x for x in e["record_ids"].split(";") if x)
    return sorted(i for i in cited if held.get(i) != new.get(i))


ok = True
mt = Path(a.member_table).resolve() if a.member_table else (MEMBER_TABLE if MEMBER_TABLE.exists() else None)
if mt:
    ok &= run("build/extract_members.py", mt, OUT / "members.tsv")
    ok &= same(OUT / "members.tsv", DATA / "members.tsv", "members from the member table")
else:
    print("no member table: step 0 is left out; the count is rebuilt from data/committees/MA1-all-committees/members.tsv as held")
ran, eq = once(DATA, OUT)
ok &= ran and eq
if a.self_test:
    for i, what in enumerate(SELF_TESTS):
        rec2 = OUT / f"selftest{i + 1}_record"
        shutil.copytree(DATA, rec2, copy_function=shutil.copyfile)  # contents only: a read-only checkout gives a writable copy
        try:
            plant(i, rec2)
        except Exception as ex:  # a fault that cannot be planted is a FAIL, never a fault caught
            print(f"FAIL | self-test {i + 1} ({what}): the fault could not be planted ({type(ex).__name__}): not counted as caught")
            ok = False
            continue
        ran, eq = once(rec2, OUT / f"selftest{i + 1}", show=False)
        diff = printed_differences(OUT / f"selftest{i + 1}" / "figure_record.tsv")
        caught = ran and not eq and bool(diff)
        print(f"{'PASS' if caught else 'FAIL'} | self-test {i + 1} ({what}): "
              + (f"every step ran; {len(diff)} values the figure prints differ" if ran else "a step stopped with an error: not counted as caught"))
        ok &= caught
print("REPRODUCED" if ok else "NOT REPRODUCED")
sys.exit(0 if ok else 1)
