#!/usr/bin/env python3
"""Makes data/committees/MA1-all-committees/members.tsv from the gifts study's member table (source S-STUDY in sources.tsv): the six columns the count uses.
Usage: python3 -I -B build/extract_members.py <member_table.tsv> <out members.tsv>. Writes only <out>; removes nothing."""
import csv, hashlib, sys
src, out = sys.argv[1], sys.argv[2]
print("member table sha256", hashlib.sha256(open(src, "rb").read()).hexdigest())
with open(src, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f, delimiter="\t"))
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["bioguide", "name", "party", "chamber", "state", "anthropic_employee_all"])
    w.writerows([[r["bioguide"], r["name"], r["party"], r["chamber"], r["state"], r["anthropic_employee_all"]] for r in rows])
print("members", len(rows))
