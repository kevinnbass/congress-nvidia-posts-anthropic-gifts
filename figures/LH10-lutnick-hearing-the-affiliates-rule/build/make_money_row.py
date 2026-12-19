#!/usr/bin/env python3
"""Make record/member_money_scott.tsv, the one row "scott" of the members' totals of the note PN3 of this repository
(PN3-note-on-the-members-table-corrected-on-dec-18, member_totals.tsv: gifts from people who name Anthropic as their employer
to the committees of serving members, reports received by Dec. 9, 2026; sources.tsv row S9). The table itself is not held
here; the row names the table's file name and sha256, and this script refuses another copy.

    python3 -I -B build/make_money_row.py PATH/TO/member_totals.tsv
"""
import csv, hashlib, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
SHA = "e435e748c6d1269f66acad3927ffaea13b654afa605a9852e83455a18451ff00"
NAME = "member_totals.tsv"


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr); return 2
    raw = Path(argv[0]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA or Path(argv[0]).name != NAME:
        print("this is not the members' totals named in the row", file=sys.stderr); return 1
    lines = raw.decode("utf-8").splitlines()
    rows = [l for l in lines[1:] if l.split("\t", 1)[0] == "scott"]
    assert len(rows) == 1
    (HERE / "record" / "member_money_scott.tsv").write_text(lines[0] + "\tsource_file\tsource_sha256\n" + rows[0] + f"\t{NAME}\t{SHA}\n", encoding="utf-8")
    print("make_money_row: one row:", rows[0])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
