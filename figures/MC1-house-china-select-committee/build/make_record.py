#!/usr/bin/env python3
"""Builds record.tsv from the tables in record/ (read only). Every number is recomputed here from the seat rows of
ZS00_house-china-select.tsv; summary.tsv and the all-committees row are compared in check.py, not used as values,
except two chamber figures that are not rows of this committee: the House's line (chamber_line of summary.tsv) and the
House's line for any of the three channels (chamber_lines_three_channels.tsv, the row N.any3_house); the committee's place among the
House's committees by points (points_vs_chamber.tsv, the row PV.place). Never removes or overwrites anything. Usage: python3 -I -B build/make_record.py [--out FILE]
(default out/record.tsv in this folder; refuses an existing file)."""
import csv, sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent   # this folder
OWN = ROOT / "record"
TABLE = OWN / "ZS00_house-china-select.tsv"
SUMMARY = OWN / "summary.tsv"
CH3 = OWN / "chamber_lines_three_channels.tsv"

_ARGS = sys.argv[1:]   # every option must be one this script takes, each followed by its value
if len(_ARGS) % 2 or any(a not in ('--out',) for a in _ARGS[::2]):
    sys.exit('unknown or incomplete option in: ' + ' '.join(sys.argv[1:]) + ' (this script takes --out FILE)')


def rows(p):
    with open(p, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def usd0(v):
    return "${:,}".format(int(Decimal(str(v)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)))


def pct1(n, m):
    return str((Decimal(n) * 100 / Decimal(m)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


REC = []
def add(i, value, kind, src, row, col, words):
    assert all(r[0] != i for r in REC), i
    REC.append([i, str(value), kind, src, row, col, str(words)])


def main():
    t = rows(TABLE)
    tn = TABLE.name
    for k, r in enumerate(t, 1):
        m = f"M{k:02d}"
        row = f"data row {k} (seat {r['seat_on_the_page']}, {r['bioguide']})"
        add(f"{m}.seat", r["seat_on_the_page"], "seat on the page", tn, row, "seat_on_the_page", r["seat_on_the_page"])
        add(f"{m}.side", r["side"], "side as the page orders it", tn, row, "side", r["side"])
        add(f"{m}.name", r["name_as_the_page_prints_it"], "name as the page prints it", tn, row, "name_as_the_page_prints_it", r["name_as_the_page_prints_it"])
        add(f"{m}.ps", f"{r['party']}-{r['state']}", "party and state", tn, row, "party; state", f"{r['party']}; {r['state']}")
        if r["title_as_printed"]:
            add(f"{m}.title", r["title_as_printed"], "title as printed", tn, row, "title_as_printed", r["title_as_printed"])
        add(f"{m}.in", r["in_the_count"], "in the count", tn, row, "in_the_count", r["in_the_count"])
        if r["what_must_be_said"]:
            add(f"{m}.must", r["what_must_be_said"], "what must be said", tn, row, "what_must_be_said", r["what_must_be_said"])
        add(f"{m}.usd", r["gifts_from_anthropic_employees_usd"], "gifts from Anthropic's employees (bar length)", tn, row, "gifts_from_anthropic_employees_usd", r["gifts_from_anthropic_employees_usd"])
        add(f"{m}.label", usd0(r["gifts_from_anthropic_employees_usd"]), "tile amount, rounded half-up to the dollar", tn, row, "gifts_from_anthropic_employees_usd", r["gifts_from_anthropic_employees_usd"])
        gift = "yes" if Decimal(r["gifts_from_anthropic_employees_usd"]) > 0 else "no"
        assert gift == r["with_a_gift"], (m, gift, r["with_a_gift"])
        add(f"{m}.gift", gift, "with a gift (tile filled)", tn, row, "gifts_from_anthropic_employees_usd > 0; with_a_gift", f"{r['gifts_from_anthropic_employees_usd']}; {r['with_a_gift']}")

    c = [r for r in t if r["in_the_count"] == "yes"]
    g = [r for r in c if Decimal(r["gifts_from_anthropic_employees_usd"]) > 0]
    tot = sum(Decimal(r["gifts_from_anthropic_employees_usd"]) for r in c)
    late = sum(Decimal(r["of_it_dated_2025_or_later_usd"]) for r in c)
    add("T.members", len(c), "members in the count", tn, "rows with in_the_count = yes", "in_the_count", len(c))
    add("T.seats", len(t), "seat rows on the page", tn, "all rows", "seat_on_the_page", len(t))
    add("T.out", len(t) - len(c), "seats not in the count", tn, "rows with in_the_count != yes", "in_the_count", len(t) - len(c))
    add("T.with", len(g), "members with a gift", tn, "rows in the count with gifts > 0", "gifts_from_anthropic_employees_usd", len(g))
    add("T.none", len(c) - len(g), "members with no gift", tn, "rows in the count with gifts = 0", "gifts_from_anthropic_employees_usd", len(c) - len(g))
    add("T.nofm", f"{len(g)} of {len(c)}", "N of M", tn, "rows in the count", "gifts_from_anthropic_employees_usd > 0", f"{len(g)}; {len(c)}")
    add("T.pct", pct1(len(g), len(c)), "share with a gift", tn, "rows in the count", "with/members", f"{len(g)}/{len(c)}")
    add("T.dollars", f"{tot:.2f}", "the members together (sum)", tn, "rows in the count", "gifts_from_anthropic_employees_usd (sum)", f"{tot:.2f}")
    add("T.dollars_label", usd0(tot), "the members together, rounded", tn, "rows in the count", "gifts_from_anthropic_employees_usd (sum)", f"{tot:.2f}")
    add("T.late_pct", pct1(late, tot), "share of dollars dated 2025 or later", tn, "rows in the count", "of_it_dated_2025_or_later_usd / gifts", f"{late:.2f}/{tot:.2f}")
    big = max(c, key=lambda r: Decimal(r["gifts_from_anthropic_employees_usd"]))
    add("T.largest", big["name_as_the_page_prints_it"], "largest figure on the committee", tn, "max of gifts", "name_as_the_page_prints_it", big["name_as_the_page_prints_it"])
    add("T.largest_label", usd0(big["gifts_from_anthropic_employees_usd"]), "largest figure, rounded", tn, "max of gifts", "gifts_from_anthropic_employees_usd", big["gifts_from_anthropic_employees_usd"])
    by_usd = sorted(c, key=lambda r: -Decimal(r["gifts_from_anthropic_employees_usd"]))
    assert Decimal(by_usd[0]["gifts_from_anthropic_employees_usd"]) > Decimal(by_usd[1]["gifts_from_anthropic_employees_usd"]) > Decimal(by_usd[2]["gifts_from_anthropic_employees_usd"])
    add("T.place2", 2, "place: the second largest figure on the committee", tn, "second of gifts", "name_as_the_page_prints_it; gifts_from_anthropic_employees_usd", f"{by_usd[1]['name_as_the_page_prints_it']}; {by_usd[1]['gifts_from_anthropic_employees_usd']}")
    for side, lab in (("majority", "maj"), ("minority", "min")):
        s = [r for r in t if r["side"] == side]
        add(f"T.{lab}_n", len(s), f"seats on the {side} side", tn, f"rows with side = {side}", "side", len(s))
        parties = sorted({r["party_as_printed"] for r in s})
        assert len(parties) == 1, parties
        add(f"T.{lab}_party", parties[0], f"party of every {side} seat", tn, f"rows with side = {side}", "party_as_printed", parties[0])
    for p, word in (("D", "Democrats"), ("R", "Republicans")):
        s = [r for r in c if r["party"] == p]
        sg = [r for r in s if Decimal(r["gifts_from_anthropic_employees_usd"]) > 0]
        su = sum(Decimal(r["gifts_from_anthropic_employees_usd"]) for r in s)
        add(f"P.{p}.n", len(s), f"{word} in the count", tn, f"party = {p}", "party", len(s))
        add(f"P.{p}.with", len(sg), f"{word} with a gift", tn, f"party = {p}", "gifts > 0", len(sg))
        add(f"P.{p}.usd", f"{su:.2f}", f"{word}' dollars", tn, f"party = {p}", "gifts (sum)", f"{su:.2f}")
        add(f"P.{p}.label", usd0(su), f"{word}' dollars, rounded", tn, f"party = {p}", "gifts (sum)", f"{su:.2f}")
    # the House's line (a chamber figure: summary.tsv chamber_line for this committee's row)
    srow = [r for r in rows(SUMMARY) if r["code"] == "ZS00"][0]
    n, _of, m = srow["chamber_line"].split(" ")
    add("CH.with", n, "House members with a gift", SUMMARY.name, "code ZS00", "chamber_line", srow["chamber_line"])
    add("CH.members", m, "House members with a row in the gifts study", SUMMARY.name, "code ZS00", "chamber_line", srow["chamber_line"])
    add("CH.nofm", f"{n} of {m}", "the House's line", SUMMARY.name, "code ZS00", "chamber_line", srow["chamber_line"])
    add("CH.pct", pct1(int(n), int(m)), "the House's share", SUMMARY.name, "code ZS00", "chamber_line (recomputed)", f"{n}/{m}")
    pts = (Decimal(len(g)) / Decimal(len(c)) - Decimal(n) / Decimal(m)) * 100
    add("T.points", str(pts.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)), "points above the House's share (exact, then rounded)", tn, "with/members - House line", "", f"{len(g)}/{len(c)} - {n}/{m}")
    exp = Decimal(len(c)) * Decimal(n) / Decimal(m)
    pv = sorted((r for r in rows(OWN / "points_vs_chamber.tsv") if r["chamber"] == "House"), key=lambda r: -Decimal(r["points_vs_chamber_exact_then_rounded"]))
    pl = [r["code"] for r in pv].index("ZS00") + 1
    assert len({r["points_vs_chamber_exact_then_rounded"] for r in pv[:pl + 1]}) == pl + 1   # no tie at or above this place
    add("PV.place", pl, "place among the House's committees by points above the House's share", "points_vs_chamber.tsv", "chamber = House, by points_vs_chamber_exact_then_rounded", "code; points_vs_chamber_exact_then_rounded", "; ".join(f"{r['code']} {r['points_vs_chamber_exact_then_rounded']}" for r in pv[:pl]))
    add("T.atshare", str(exp.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)), "members with a gift if at the House's share", tn, "members x House share", "", f"{len(c)} x {n}/{m}")
    # any of the three (notes only, not drawn)
    any3 = sum(1 for r in c if r["any_of_the_three"] == "yes")
    add("N.any3", any3, "members with any of the three channels (notes only)", tn, "rows in the count", "any_of_the_three", any3)
    h3 = [r for r in rows(CH3) if r["chamber"] == "House"][0]
    add("N.any3_house", f"{h3['with_any_of_the_three']} of {h3['members_as_listed']}", "House line, any of the three (notes only)", CH3.name, "House", "with_any_of_the_three; members_as_listed", f"{h3['with_any_of_the_three']}; {h3['members_as_listed']}")

    # figure strings (each built only from rows above)
    V = {r[0]: r[1] for r in REC}
    S = {
        "F.kicker": "HOUSE · SELECT COMMITTEE ON THE CHINESE COMMUNIST PARTY · EVERY MEMBER BY NAME",
        "H.headline": f"{V['T.with']} of the {V['T.members']} members of the House China select committee received gifts from Anthropic's employees",
        "F.subtitle": ("The House Select Committee on the Strategic Competition Between the United States and the Chinese Communist Party: "
                       "every member in the order the chamber's page printed them, with the gifts each received from people who gave Anthropic as their employer."),
        "F.s1_num": V["T.nofm"],
        "F.s1_cap": f"members of the committee have a gift ({V['T.pct']}%)",
        "F.s2_num": V["CH.nofm"],
        "F.s2_cap": f"House members have a gift ({V['CH.pct']}%): the House's line. At that share, {V['T.atshare']} of the {V['T.members']} would have one.",
        "F.s3_num": V["T.dollars_label"],
        "F.s3_cap": f"its {V['T.members']} members together received",
        "F.s4_d": f"Democrats: {V['P.D.with']} of {V['P.D.n']}, {V['P.D.label']}",
        "F.s4_r": f"Republicans: {V['P.R.with']} of {V['P.R.n']}, {V['P.R.label']}",
        "F.s4_cap": "by party: members with a gift, and their dollars",
        "F.side_maj": f"MAJORITY · {V['T.maj_n']} {V['T.maj_party'].upper()}S",
        "F.side_min": f"MINORITY · {V['T.min_n']} {V['T.min_party'].upper()}S",
        "F.leg_gift": "has a gift from Anthropic's employees",
        "F.leg_none": "none on file ($0)",
        "F.leg_scale": "Bars: one dollar scale for every member. Amounts rounded to the dollar.",
        "F.what": (f"Each figure is the gifts study's count for that member: gifts from people who gave Anthropic as their employer, "
                   f"in every year the study holds ({V['T.late_pct']}% of these dollars are dated 2025 or later). Not the company's PAC, not lobbyists."),
        "FOOT.1": "A record of gifts shows who received them, not why.",
        "FOOT.2": "A roster shows who sits on a committee.",
        "FOOT.3": "Members as the chamber's page listed them on Dec. 7, 2026.",
        "F.source": ("Counted by script from the filings and the chambers' committee pages. Sources: Federal Election Commission filings "
                     "as counted in the public gifts study; the Clerk of the House's committee page. Built Dec. 8, 2026."),
    }
    for k, v in S.items():
        add(k, v, "figure text", "record.tsv (built from the rows above)", "", "", "")
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else ROOT / "out" / "record.tsv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "x", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "value", "kind", "source_file", "source_row", "source_column", "source_words"])
        w.writerows(REC)
    print(f"record.tsv rows {len(REC)}; {V['T.nofm']} with a gift; together {V['T.dollars_label']}; House {V['CH.nofm']}; at share {V['T.atshare']}; points {V['T.points']}")


if __name__ == "__main__":
    main()
