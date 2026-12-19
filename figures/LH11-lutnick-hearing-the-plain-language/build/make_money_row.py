#!/usr/bin/env python3
"""Make record/member_money_van_hollen.tsv, the one row of the members' totals of gifts from people who name Anthropic as
their employer (member_totals.tsv of the entry PN3-note-on-the-members-table-corrected-on-dec-18 of this repository;
sources.tsv row S11) that names Senator Chris Van Hollen (member key vanhollen). The table itself is not held in this entry;
the row names the source file and its sha256, and this script refuses another copy.

    python3 -I -B build/make_money_row.py PATH/TO/member_totals.tsv
"""
import csv, hashlib, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
SHA = "e435e748c6d1269f66acad3927ffaea13b654afa605a9852e83455a18451ff00"
SOURCE = "member_totals.tsv of the entry PN3-note-on-the-members-table-corrected-on-dec-18"
KEY = "vanhollen"


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr); return 2
    raw = Path(argv[0]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        print("this is not the members' totals named in the row", file=sys.stderr); return 1
    reader = csv.DictReader(raw.decode("utf-8").splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE)
    cols = reader.fieldnames
    rows = [r for r in reader if r["member_key"] == KEY]
    assert len(rows) == 1
    out = [rows[0][c] for c in cols] + [SOURCE, SHA]
    (HERE / "record" / "member_money_van_hollen.tsv").write_text("\t".join(cols + ["source_file", "source_sha256"]) + "\n" + "\t".join(out) + "\n", encoding="utf-8")
    print("make_money_row: one row;", KEY, "corrected_usd", rows[0]["corrected_usd"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
