#!/usr/bin/env python3
"""Make record/members.tsv, the rows of the committee's member table that name the three senators of this card (Tim Scott,
Bernie Moreno, Pete Ricketts) with party and state, from that table (who_spoke.tsv of the six-card set
BH2-senate-banking-lutnick-hearing-six-cards; sources.tsv row S8). The member table itself is not held in this entry; each
row names its sha256, and this script refuses another copy.

    python3 -I -B build/make_member_rows.py PATH/TO/who_spoke.tsv
"""
import csv, hashlib, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
SHA = "a863191274aa7cdbb5ef7618e281764d65f3ff0538ec26d755a1b21c4f7678bc"
COLS = ["order", "senator", "party_state", "spoke", "label_as_captioned"]
NAMES = ["Tim Scott", "Bernie Moreno", "Pete Ricketts"]


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr); return 2
    raw = Path(argv[0]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        print("this is not the member table named in the rows", file=sys.stderr); return 1
    rows = {r["senator"]: r for r in csv.DictReader(raw.decode("utf-8").splitlines(), delimiter="\t")}
    out = ["\t".join(COLS + ["member_table_sha256"])] + ["\t".join([rows[n][c] for c in COLS] + [SHA]) for n in NAMES]
    (HERE / "record" / "members.tsv").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("make_member_rows:", "; ".join(f"{n} {rows[n]['party_state']}" for n in NAMES))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
