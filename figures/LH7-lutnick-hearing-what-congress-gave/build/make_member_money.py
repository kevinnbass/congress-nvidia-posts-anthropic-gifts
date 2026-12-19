#!/usr/bin/env python3
"""Make record/member_money_cramer.tsv: the one row "cramer" of the members' totals of the note PN3 of this repository
(figures/PN3-note-on-the-members-table-corrected-on-dec-18/member_totals.tsv: gifts from people who name Anthropic as their
employer to the committees of serving members, as corrected on Dec. 18, 2026), with cells added from the same note: the
number of people under the senator's key in its employee_gifts.tsv (distinct name_on_cards of the lines not left out), and
the note's sentence that gives the last day of the reports it adds. The note's files are not held here; the row names the
sha256 of each file it was read from, and this script refuses another copy of member_totals.tsv.

    python3 -I -B build/make_member_money.py PATH/TO/PN3-note-on-the-members-table-corrected-on-dec-18
"""
import csv, hashlib, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
ENTRY = "figures/PN3-note-on-the-members-table-corrected-on-dec-18"
SHA = "e435e748c6d1269f66acad3927ffaea13b654afa605a9852e83455a18451ff00"
SENT = r"43 gifts to members' committees were first filed in reports received Nov\. 29 to Dec\. 9, 2026\."


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr); return 2
    d = Path(argv[0])
    if sha(d / "member_totals.tsv") != SHA:
        print("member_totals.tsv is not the copy named here", file=sys.stderr); return 1
    rows = [r for r in csv.DictReader((d / "member_totals.tsv").open(encoding="utf-8"), delimiter="\t") if r["member_key"] == "cramer"]
    assert len(rows) == 1
    r = rows[0]
    gifts = [g for g in csv.DictReader((d / "employee_gifts.tsv").open(encoding="utf-8"), delimiter="\t")
             if g["member_key"] == "cramer" and not g["correction"].startswith("left out")]
    assert len(gifts) == int(r["corrected_lines"]), "the gift lines are not the corrected lines"
    assert abs(sum(float(g["usd"]) for g in gifts) - float(r["corrected_usd"])) < 0.005, "the gift lines do not sum to the total"
    note = " ".join((d / "NOTE.md").read_text(encoding="utf-8").split())
    m = re.search(SENT, note)
    assert m, "the note's sentence is not found"
    cols = list(r.keys()) + ["people", "read_from", "member_totals_sha256", "employee_gifts_sha256", "note_sentence", "note_sha256"]
    people = str(len({g["name_on_cards"] for g in gifts}))
    vals = list(r.values()) + [people, ENTRY, sha(d / "member_totals.tsv"), sha(d / "employee_gifts.tsv"), m.group(0), sha(d / "NOTE.md")]
    (HERE / "record" / "member_money_cramer.tsv").write_text("\t".join(cols) + "\n" + "\t".join(vals) + "\n", encoding="utf-8")
    print(f"make_member_money: one row; {r['corrected_lines']} lines, {r['corrected_usd']} dollars, {people} people")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
