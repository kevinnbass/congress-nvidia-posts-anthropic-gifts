#!/usr/bin/env python3
"""Make record/bills_named.tsv: the seven bills of the six-card set's bills table with their short titles and sponsors.

    python3 -I -B build/make_bills_named.py BILLS

BILLS  record/bills.tsv of the entry BH2-senate-banking-lutnick-hearing-six-cards of this repository. Accepted only if its
       sha256 is the one named below (and in sources.tsv, row S9). Written: a header "bill short_title sponsor_id" and, for
       each of the seven bills of record/bills_named_counts.tsv, those three cells of its row, unchanged.
"""
import csv, hashlib, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
SHA = "d52a58595f7206ef969f233fc6b9ac9ad7d6aef1fe3c3de9a7bae8278878e24b"
COLS = ["bill", "short_title", "sponsor_id"]


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr); return 2
    raw = Path(argv[0]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        print("bills: this is not the table named in sources.tsv", file=sys.stderr); return 1
    rows = list(csv.DictReader(raw.decode("utf-8").splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE))
    want = []
    for r in csv.DictReader((REC / "bills_named_counts.tsv").open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r["bill"] not in want: want.append(r["bill"])
    by_bill = {r["bill"]: r for r in rows}
    assert len(want) == 7 and all(b in by_bill for b in want), "the bills of the counts are not all in the table"
    out = ["\t".join(COLS)] + ["\t".join(by_bill[b][c] for c in COLS) for b in want]
    (REC / "bills_named.tsv").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"make_bills_named: {len(want)} bills")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
