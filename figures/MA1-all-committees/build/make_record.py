#!/usr/bin/env python3
"""Writes figure_record.tsv: every string and number the figure draws, copied or computed by script from the count's tables
(gifts_by_committee.tsv, chambers.tsv, apart.tsv, points_vs_chamber.tsv), each with the table, row and column it comes from.
Usage: python3 -I -B build/make_record.py --tables <folder with the four tables> --out <file>. Writes only <file>; removes nothing."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import csv
from common import *

G = rows(GIFTS); C = chamber_lines(); A = rows(APART)
PV = {r["code"]: (i, r) for i, r in enumerate(rows(POINTS), start=1)}
BUILT = "Dec. 8, 2026"  # the date the figure was built
REC = []
def add(i, v, kind, f, row, col, words):
    REC.append([i, str(v), kind, f, str(row), col, str(words)])

GF = "gifts_by_committee.tsv"; CF = "chambers.tsv"; AF = "apart.tsv"; FD = "counting_rules.md"; ME = "build/make_record.py"
cl = {}
for ch in ("Senate", "House"):
    r = C[ch]; n, m = int(r["with_any_gift"]), int(r["members"]); cl[ch] = pct1(n, m)
    add(f"CH.{ch}.with", n, "chamber line: members with a gift", CF, f"data row {r['_row']} ({ch}, {r['basis']})", "with_any_gift", r["with_any_gift"])
    add(f"CH.{ch}.members", m, "chamber line: members", CF, f"data row {r['_row']} ({ch})", "members", r["members"])
    add(f"CH.{ch}.pct", f"{cl[ch]:.1f}", "chamber line share, recomputed", CF, f"data row {r['_row']} ({ch})", "with_any_gift/members", f"{n}/{m}")

for i, r in enumerate(G, start=1):
    k = f"C{i:02d}"; src = f"data row {i} ({r['code']})"
    assert int(r["rank_by_dollars"]) == i
    ch = r["chamber"]; n, m = int(r["with_any_gift"]), int(r["members_counted"]); p = pct1(n, m)
    assert abs(p - float(r["pct_with_any_gift"])) < 1e-9 and abs(cl[ch] - float(r["chamber_pct_with_any_gift"])) < 1e-9
    nm = short_name(ch, r["committee_as_printed"])
    add(f"{k}.rank", i, "rank by dollars", GF, src, "rank_by_dollars", r["rank_by_dollars"])
    add(f"{k}.chamber", ch, "chamber", GF, src, "chamber", ch)
    add(f"{k}.code", r["code"], "committee code", GF, src, "code", r["code"])
    add(f"{k}.name", nm, "committee name by the name rule", GF, src, "committee_as_printed", r["committee_as_printed"])
    add(f"{k}.members", m, "members counted", GF, src, "members_counted", r["members_counted"])
    add(f"{k}.with", n, "members with a gift", GF, src, "with_any_gift", r["with_any_gift"])
    add(f"{k}.nofm", f"{n} of {m}", "label: members with a gift of members counted", GF, src, "with_any_gift; members_counted", f"{n}; {m}")
    add(f"{k}.dollars", r["dollars"], "dollars to the committee's members (bar length)", GF, src, "dollars", r["dollars"])
    add(f"{k}.dollars_label", money0(r["dollars"]), "bar label, rounded to the dollar", GF, src, "dollars", r["dollars"])
    add(f"{k}.pct", f"{p:.1f}", "share with a gift, recomputed (dot)", GF, src, "with_any_gift/members_counted; pct_with_any_gift", f"{n}/{m}; {r['pct_with_any_gift']}")
    add(f"{k}.line", f"{cl[ch]:.1f}", f"its chamber's line ({ch}) (tick)", CF, f"{ch} as listed on the day", "with_any_gift/members", f"{C[ch]['with_any_gift']}/{C[ch]['members']}")
    pi, pr = PV[r["code"]]  # the row's own counts, exact then rounded, from the table's column
    assert (int(pr["rank_by_dollars"]), int(pr["with_any_gift"]), int(pr["members_counted"]), int(pr["chamber_with_any_gift"]), int(pr["chamber_members"])) == \
        (i, n, m, int(C[ch]["with_any_gift"]), int(C[ch]["members"])), r["code"]
    assert exact_points(n, m, int(C[ch]["with_any_gift"]), int(C[ch]["members"])) == float(pr["points_vs_chamber_exact_then_rounded"]), r["code"]
    add(f"{k}.points", points_label(pr["points_vs_chamber_exact_then_rounded"]), "share minus its chamber's line, points (exact, then rounded)", "points_vs_chamber.tsv",
        f"data row {pi} ({r['code']})", "points_vs_chamber_exact_then_rounded", f"{pr['points_vs_chamber_exact_then_rounded']} ({n}/{m} - {C[ch]['with_any_gift']}/{C[ch]['members']})")
    if r["code"] == "SLIN":
        add(f"{k}.mark", "*", "marker to the foot note on ex officio members", GF, src, "note", r["note"])

over = [r for r in G if float(r["dollars"]) > 1_000_000]
sen_over = sum(r["chamber"] == "Senate" for r in over)
house_over = [short_name(r["chamber"], r["committee_as_printed"]) for r in over if r["chamber"] == "House"]
above = {}
for ch in ("Senate", "House"):
    sub = [r for r in G if r["chamber"] == ch]
    above[ch] = (sum(int(r["with_any_gift"]) * int(C[ch]["members"]) > int(C[ch]["with_any_gift"]) * int(r["members_counted"]) for r in sub), len(sub))
top15 = sum(r["chamber"] == "Senate" for r in G[:15])
add("T.over_1m", len(over), "committees with dollars over 1,000,000", GF, "all 42 rows", "dollars > 1000000", ", ".join(r["code"] for r in over))
add("T.senate_over_1m", sen_over, "of them Senate", GF, "rows over 1,000,000", "chamber", sen_over)
add("T.senate_top15", top15, "Senate committees among the first 15", GF, "rows 1-15", "chamber", top15)
for ch in ("Senate", "House"):
    add(f"T.above.{ch}", above[ch][0], f"{ch} committees above their chamber's share", GF + "; " + CF, f"{ch} rows", "with_any_gift/members_counted > chamber line", f"{above[ch][0]} of {above[ch][1]}")
    add(f"T.count.{ch}", above[ch][1], f"{ch} committees ranked", GF, f"{ch} rows", "chamber", above[ch][1])
assert above["Senate"] == (9, 20) and above["House"] == (8, 22)

S, H = C["Senate"], C["House"]
# Senate Intelligence with its 4 ex officio members, read from the row's own note
import re as _re
_ix = [r for r in G if r["code"] == "SLIN"][0]["note"]
_m = _re.search(r"with them (\d+) members, (\d+) with a gift, \d+ with \$10,000 or more, \$([\d,]+\.\d\d)$", _ix)
IX_MEM, IX_WITH, IX_DOL = int(_m.group(1)), int(_m.group(2)), _m.group(3).replace(",", "")
_s = [r for r in G if r["code"] == "SLIN"][0]
assert IX_DOL == f"{float(_s['dollars']) + 108000 + 112000 + 58500 + 0:.2f}" and IX_WITH == int(_s["with_any_gift"]) + 3 and IX_MEM == int(_s["members_counted"]) + 4
F = {
 "F.kicker": "CONGRESS · EVERY FULL COMMITTEE · GIFTS FROM ANTHROPIC'S EMPLOYEES",
 "H.headline": f"On each of {len(over)} committees of Congress, the members together received more than $1 million from Anthropic's employees",
 "F.subtitle": f"All 42 full committees of the Senate ({above['Senate'][1]}) and the House ({above['House'][1]}), ranked by the gifts their members received from people who gave Anthropic as their employer. {sen_over} of the {len(over)} past $1 million are Senate committees; the other is {house_over[0]}.",
 "F.strip_senate_num": f"{S['with_any_gift']} of {S['members']}",
 "F.strip_senate_cap": "senators have a gift: the Senate's line",
 "F.strip_house_num": f"{H['with_any_gift']} of {H['members']}",
 "F.strip_house_cap": "House members have a gift: the House's line",
 "F.strip_above": f"Each committee's share is set against its own chamber's line. {above['Senate'][0]} of the {above['Senate'][1]} Senate committees and {above['House'][0]} of the {above['House'][1]} House committees are above it.",
 "F.leg_senate": "Senate committee",
 "F.leg_house": "House committee",
 "F.leg_track": "dot: the committee's share of members with a gift   tick: its own chamber's line",
 "F.leg_scale": "One dollar scale for every committee. Bar labels rounded to the dollar.",
 "F.col_dollars": "Gifts its members received",
 "F.col_nofm": "With a gift",
 "F.col_share": "Share, against its chamber's line",
 "F.million": "$1 million",
 "F.intel_note": "* Senate Select Committee on Intelligence: its 17 members. 4 ex officio members counted apart (John Thune $108,000, Roger F. Wicker $112,000, Jack Reed $58,500, Charles E. Schumer $0)" + f"; with them, {IX_WITH} of {IX_MEM} and {money0(IX_DOL)}.",
 "F.apart_line": "Not ranked: the joint committees (their House sides were not read from a page that prints members with their states) and one select subcommittee the Clerk lists among committees.",
 "F.uncounted_line": "Delegates, the resident commissioner, vacant seats and one newly seated member with no figure are in no count. The company's PAC and lobbyists are not in these gifts.",
 "FOOT.1": "A record of gifts shows who received them, not why.",
 "FOOT.2": "A roster shows who sits on a committee.",
 "FOOT.3": "Members as each chamber's page listed them on Dec. 7, 2026.",
 "FOOT.4": "A member who sits on several committees is counted on each, so the committees' dollars cannot be added.",
 "F.source": f"Counted by script from the filings and the chambers' committee pages. Sources: Federal Election Commission filings as counted in the public gifts study; the Clerk of the House's and senate.gov's committee pages. Built {BUILT}.",
}
# the ex officio note must match the table's row note character for character (its first part)
intel = [r for r in G if r["code"] == "SLIN"][0]
assert intel["note"].split(";")[0] + ";" in F["F.intel_note"], intel["note"]
srcs = {
 "H.headline": (GF, "all 42 rows", "dollars > 1000000", f"{len(over)}"),
 "F.subtitle": (GF, "all rows; rows over 1,000,000", "chamber; dollars", f"{above['Senate'][1]}; {above['House'][1]}; {sen_over}; {len(over)}; {house_over[0]}"),
 "F.strip_senate_num": (CF, f"data row {S['_row']}", "with_any_gift; members", f"{S['with_any_gift']}; {S['members']}"),
 "F.strip_house_num": (CF, f"data row {H['_row']}", "with_any_gift; members", f"{H['with_any_gift']}; {H['members']}"),
 "F.strip_above": (GF + "; " + CF + "; " + FD, "all rows", "recomputed", "9 of the 20 Senate committees and 8 of the 22 House committees have a larger share of members with a gift than their chamber"),
 "F.intel_note": (GF + "; " + FD, "data row 7 (SLIN)", "note; members_counted", intel["note"]),
 "F.apart_line": (AF + "; " + FD, "all 6 rows", "why_apart", "joint committee: the House side was not read from a page that prints its members with their states | a subcommittee by its printed name | one select subcommittee the Clerk lists among committees"),
 "F.uncounted_line": (FD, "rule 3; wording", "text", "Delegates, the resident commissioner, vacant seats and Mark Tedford are in no count | NOT the company's PAC, not lobbyists"),
 "FOOT.1": (FD, "wording", "text", "A record of gifts shows who received them, not why."),
 "FOOT.2": (FD, "wording", "text", "A roster shows who sits on a committee."),
 "FOOT.3": (FD, "dates", "text", "as each chamber's page listed them on Dec. 7, 2026"),
 "FOOT.4": (FD, "adding", "text", "A member who sits on several committees is counted on each, so the committees' dollars cannot be added."),
 "F.source": (FD, "source line", "text", "Counted by script from the filings and the chambers' committee pages."),
}
for k, v in F.items():
    f, row, col, w = srcs.get(k, (ME, "figure wording", "text", "wording of the figure"))
    add(k, v, "figure text", f, row, col, w)
for v in range(0, 1000001, 500000):
    add(f"AX.{v}", f"${v:,}" if v else "$0", "axis tick", ME, "scale", "dollars", v)
add("RULE.name", NAME_RULE, "the name rule applied to all 42", ME, "rule", "committee_as_printed", FD + ", names")

out = sys.argv[sys.argv.index("--out") + 1]
with open(out + ".new", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh, delimiter="\t", lineterminator="\n")
    w.writerow(["id", "value", "kind", "source_file", "source_row", "source_column", "source_words"])
    w.writerows(REC)
os.replace(out + ".new", out)
print("record rows:", len(REC))
