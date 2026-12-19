#!/usr/bin/env python3
"""Make record/member_cortez_masto.tsv, the one row of the committee's member table that names Senator Catherine Cortez Masto's party and
state, from that table (who_spoke.tsv of the six-card set BH2-senate-banking-lutnick-hearing-six-cards; sources.tsv row
S6). The member table itself is not held in this entry; the row names its sha256, and this script refuses another.

    python3 -I -B build/make_member_row.py PATH/TO/who_spoke.tsv
"""
import csv, hashlib, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
SHA = "a863191274aa7cdbb5ef7618e281764d65f3ff0538ec26d755a1b21c4f7678bc"
COLS = ["order", "senator", "party_state", "spoke", "label_as_captioned"]


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr); return 2
    raw = Path(argv[0]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        print("this is not the member table named in the row", file=sys.stderr); return 1
    rows = [r for r in csv.DictReader(raw.decode("utf-8").splitlines(), delimiter="\t") if r["senator"] == "Catherine Cortez Masto"]
    assert len(rows) == 1
    out = [rows[0][c] for c in COLS] + [SHA]
    (HERE / "record" / "member_cortez_masto.tsv").write_text("\t".join(COLS + ["member_table_sha256"]) + "\n" + "\t".join(out) + "\n", encoding="utf-8")
    print("make_member_row: one row;", out[1], out[2])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
