#!/usr/bin/env python3
"""Checks claims.tsv against the record: every number in a claim must be a number of the record rows it names (column
rests_on_record_ids; commas, signs and units ignored), and every capitalised word after a claim's first must occur in the record
(figure_record.tsv) or elements.tsv. Usage: python3 -I -B figures/MA1-all-committees/build/check_claims.py [claims.tsv]. Prints each finding; last line
'claims: PASS (n claims)' (exit 0) or 'claims: FAIL (n findings)' (exit 1). Reads only."""
import csv, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
DATA = HERE.parent.parent / "data" / "committees" / "MA1-all-committees"
cl = sys.argv[1] if len(sys.argv) > 1 else HERE / "claims.tsv"
R = {r["id"]: r["value"] for r in csv.DictReader(open(DATA / "figure_record.tsv", encoding="utf-8"), delimiter="\t")}
words = set(re.sub(r"'s?$", "", w) for w in re.findall(r"[A-Z][\w']*", " ".join(R.values()) + " " + (HERE / "elements.tsv").read_text(encoding="utf-8")))
num = lambda s: {x.replace(",", "") for x in re.findall(r"\d[\d,]*(?:\.\d+)?", s)}
bad, n = [], 0
for c in csv.DictReader(open(cl, encoding="utf-8"), delimiter="\t"):
    n += 1
    ids = c["rests_on_record_ids"].split(";")
    miss = [i for i in ids if i not in R]
    if miss:
        bad.append(f"claim {c['claim']}: record ids not in the record: {miss}")
        continue
    have = set().union(*(num(R[i]) for i in ids))
    for x in sorted(num(c["sentence"]) - have):
        bad.append(f"claim {c['claim']}: number {x} is not in its record rows {ids}")
    for w in re.findall(r"[A-Z][\w']*", c["sentence"])[1:]:
        w = re.sub(r"'s?$", "", w)
        if w not in words:
            bad.append(f"claim {c['claim']}: name word {w!r} is not in the record or the elements")
for b in bad:
    print(b)
print(f"claims: PASS ({n} claims)" if not bad else f"claims: FAIL ({len(bad)} findings)")
sys.exit(1 if bad else 0)
