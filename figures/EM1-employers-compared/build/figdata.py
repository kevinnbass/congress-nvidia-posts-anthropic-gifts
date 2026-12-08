#!/usr/bin/env python3
"""The numbers behind the nine figures of this entry: employees' gifts to members of Congress, Anthropic beside other employers.

Reads only tables of this repository:
  data/controls/employee_lines/part-*.tsv   one line per counted gift or adjustment, 21 employers, the matched filing count,
                                             dated Jan. 1, 2025 or later
  data/controls/controls_by_member.tsv       the same count per member
  data/money/by_member_all.tsv               each member's name, party, state, chamber
  data/money/member_totals.tsv               the study's main count for Anthropic (for one foot line and two controls)
  data/committees/MA1-all-committees/seats.tsv, gifts_by_committee.tsv, chamber_changes.tsv
                                             committee seats as each chamber's page listed them on Dec. 7, 2026
  data/controls/reference_committee_coverage.tsv
                                             each member's committees and the kind of each (for top_five_by_recipient.tsv only)
Writes <outdir>/data.json (the numbers the figures draw, and more that no figure draws) and <outdir>/top_five_by_recipient.tsv,
and prints a summary.
Refuses to overwrite data.json.

Basis, the same for every employer: a member's amount is the net of that employer's lines for the member; a member "has gifts"
when that net is above zero; an employer's dollars and gifts are summed over the members with gifts. Gift sizes are counted over the
gift lines (gift = 1, dollars above zero) of those members. A giver is a value of the column giver_id; a giver's amount is the net
of that giver's lines to those members.

Controls (the script stops if one fails): (1) the lines, summed per member and employer, equal controls_by_member.tsv to the cent
and to the gift, for all 21 employers; (2) Anthropic and Nvidia equal the replay columns of data/money/member_totals.tsv;
(3) each committee's members number what the all-committees table counts, and their main-count dollars equal that table's, for all
42 committees; (4) each employer's givers' amounts add to the employer's dollars.
Usage: python3 -I -B build/figdata.py <repository root> <outdir>"""
import csv
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

P, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
assert not (OUT / "data.json").exists(), "data.json exists"


def T(p, plain=False):
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE) if plain else csv.DictReader(fh, delimiter="\t"))


lines = []
for f in sorted((P / "data/controls/employee_lines").glob("part-*.tsv")):
    lines += T(f, plain=True)
ctl = {r["member_key"]: r for r in T(P / "data/controls/controls_by_member.tsv")}
mem = {r["member_key"]: r for r in T(P / "data/money/by_member_all.tsv")}
tot = {r["member_key"]: r for r in T(P / "data/money/member_totals.tsv")}
assert set(ctl) == set(mem) == set(tot) and len(ctl) == 533
EMP = sorted({r["company"] for r in lines})
assert len(EMP) == 21 and all(r["channel"] == "employees" for r in lines) and min(r["date"] for r in lines) >= "2025-01-01"
SIX = ["anthropic", "google", "microsoft", "amazon", "meta", "nvidia"]
FOUR = ["google", "microsoft", "amazon", "meta"]
NAME = {"anthropic": "Anthropic", "google": "Google", "microsoft": "Microsoft", "amazon": "Amazon", "meta": "Meta", "nvidia": "Nvidia",
        "openai": "OpenAI", "apple": "Apple", "amd": "AMD", "intel": "Intel", "qualcomm": "Qualcomm", "micron": "Micron",
        "broadcom": "Broadcom", "jpmorgan_chase": "JPMorgan Chase", "goldman_sachs": "Goldman Sachs", "boeing": "Boeing",
        "lockheed_martin": "Lockheed Martin", "pfizer": "Pfizer", "walmart": "Walmart", "comcast": "Comcast", "att": "AT&T"}
assert set(NAME) == set(EMP)

# control 1: lines against the published per-member table
net = {c: defaultdict(float) for c in EMP}
ngift = {c: defaultdict(int) for c in EMP}
for r in lines:
    net[r["company"]][r["member_key"]] += float(r["dollars"])
    ngift[r["company"]][r["member_key"]] += int(r["gift"])
for c in EMP:
    for k, row in ctl.items():
        assert abs(net[c].get(k, 0.0) - float(row[f"{c}_dollars_since_2025"])) < 0.005, (c, k)
        assert ngift[c].get(k, 0) == int(float(row[f"{c}_gifts_since_2025"])), (c, k)
print("control 1: lines equal controls_by_member.tsv for 21 employers x 533 members: yes")
# control 2
for c, col in (("anthropic", "anthropic_employee_replay_since_2025"), ("nvidia", "nvidia_employee_since_2025")):
    a = sum(v for v in net[c].values() if v > 0)
    b = sum(float(r[col]) for r in tot.values())
    assert abs(a - b) < 0.005, (c, a, b)
print("control 2: Anthropic and Nvidia equal member_totals.tsv replay columns: yes")

BINS = [("under $200", 0, 200), ("$200 to $999", 200, 1000), ("$1,000 to $3,499", 1000, 3500), ("$3,500 or more", 3500, 10 ** 9)]


def route(basis):
    b = basis.lower()
    if b.startswith("conduit actblue"):
        return "ActBlue"
    if b.startswith("conduit winred"):
        return "WinRed"
    if b.startswith("conduit"):
        return "another conduit"
    if "jfc" in b:
        return "joint fundraising committee share"
    if b.startswith("48-hour"):
        return "48-hour notice"
    if b.startswith("committee report"):
        return "the committee's own report"
    return "other"


comp = {}
for c in EMP:
    d = {k: v for k, v in net[c].items() if v > 0.005}
    w = set(d)
    neg = {k: v for k, v in net[c].items() if v < -0.005}
    total = sum(d.values())
    gl = [r for r in lines if r["company"] == c and r["member_key"] in w and r["gift"] == "1" and float(r["dollars"]) > 0]
    amounts = [float(r["dollars"]) for r in gl]
    gross = sum(amounts)
    # a giver's amount is the net of that giver's lines (gifts and adjustments) to the members with gifts; givers with a net above zero count
    gnet = defaultdict(float)
    for r in lines:
        if r["company"] == c and r["member_key"] in w:
            gnet[r["giver_id"]] += float(r["dollars"])
    givers = {k: v for k, v in gnet.items() if v > 0.005}
    assert abs(sum(gnet.values()) - total) < 0.01, (c, sum(gnet.values()), total)
    givers_not_positive = len(gnet) - len(givers)
    givers_not_positive_dollars = sum(v for v in gnet.values() if v <= 0.005)
    by_p = {p: sum(v for k, v in d.items() if mem[k]["party"] == p) for p in ("D", "R", "I")}
    n_p = {p: sum(1 for k in d if mem[k]["party"] == p) for p in ("D", "R", "I")}
    by_ch = {ch: sum(v for k, v in d.items() if mem[k]["chamber"] == ch) for ch in ("Senate", "House")}
    n_ch = {ch: sum(1 for k in d if mem[k]["chamber"] == ch) for ch in ("Senate", "House")}
    rank = sorted(d, key=lambda k: -d[k])
    month = defaultdict(float)
    for r in lines:
        if r["company"] == c and r["member_key"] in w:
            month[r["date"][:7]] += float(r["dollars"])
    bins = []
    for label, lo, hi in BINS:
        a = [x for x in amounts if lo <= x < hi]
        bins.append({"label": label, "gifts": len(a), "dollars": round(sum(a), 2)})
    rt = defaultdict(lambda: [0, 0.0])
    for r in gl:
        k = route(r["basis"])
        rt[k][0] += 1
        rt[k][1] += float(r["dollars"])
    comp[c] = {
        "name": NAME[c], "members": len(w), "senators": n_ch["Senate"], "house": n_ch["House"],
        "dollars": round(total, 2), "gifts": sum(ngift[c][k] for k in w), "gift_lines": len(gl), "gross_gift_dollars": round(gross, 2),
        "per_gift": round(total / max(1, sum(ngift[c][k] for k in w)), 2), "median_gift": round(statistics.median(amounts), 2) if amounts else 0,
        "members_10k": sum(1 for v in d.values() if v >= 10000), "members_50k": sum(1 for v in d.values() if v >= 50000),
        "members_100k": sum(1 for v in d.values() if v >= 100000),
        "dem_dollars": round(by_p["D"], 2), "rep_dollars": round(by_p["R"], 2), "ind_dollars": round(by_p["I"], 2),
        "dem_members": n_p["D"], "rep_members": n_p["R"], "ind_members": n_p["I"],
        "senate_dollars": round(by_ch["Senate"], 2), "house_dollars": round(by_ch["House"], 2),
        "dollars_2026": round(sum(v for m, v in month.items() if m >= "2026-01"), 2),
        "top10_dollars": round(sum(d[k] for k in rank[:10]), 2),
        "top": [{"key": k, "name": mem[k]["name"], "party": mem[k]["party"], "state": mem[k]["state"], "chamber": mem[k]["chamber"],
                 "dollars": round(d[k], 2)} for k in rank[:10]],
        "givers": len(givers), "per_giver": round(total / max(1, len(givers)), 2), "givers_not_positive": givers_not_positive,
        "givers_not_positive_dollars": round(givers_not_positive_dollars, 2),
        "givers_10k": sum(1 for v in givers.values() if v >= 10000), "givers_50k": sum(1 for v in givers.values() if v >= 50000),
        "median_giver": round(statistics.median(givers.values()), 2) if givers else 0,
        "giver_totals": sorted((round(v, 2) for v in givers.values()), reverse=True) if c in SIX or c == "openai" else [],
        "givers_50k_dollars": round(sum(v for v in givers.values() if v >= 50000), 2),
        "top10_givers_dollars": round(sum(sorted(givers.values(), reverse=True)[:10]), 2),
        "largest_giver": round(max(givers.values()), 2) if givers else 0,
        "largest_giver_members": max((len({r["member_key"] for r in gl if r["giver_id"] == g}) for g in [max(givers, key=givers.get)]), default=0) if givers else 0,
        "gifts_exactly_3500": sum(1 for x in amounts if abs(x - 3500) < 0.005),
        "gifts_over_3500": sum(1 for x in amounts if x > 3500.005),
        "bins": bins, "months": {m: round(v, 2) for m, v in sorted(month.items())},
        "routes": {k: {"gifts": v[0], "dollars": round(v[1], 2)} for k, v in sorted(rt.items())},
        "net_negative_members": len(neg), "net_negative_dollars": round(sum(neg.values()), 2),
        "first_date": min((r["date"] for r in gl), default=""), "last_date": max((r["date"] for r in gl), default=""),
    }

# per member: Anthropic beside the four together
per_member = []
for k, m in mem.items():
    row = {"key": k, "name": m["name"], "party": m["party"], "state": m["state"], "chamber": m["chamber"]}
    for c in SIX + ["openai", "apple"]:
        row[c] = round(max(net[c].get(k, 0.0), 0.0), 2)
    row["four"] = round(sum(row[c] for c in FOUR), 2)
    per_member.append(row)
ant_more = [r for r in per_member if r["anthropic"] > r["four"] and r["anthropic"] > 0]
four_more = [r for r in per_member if r["four"] > r["anthropic"] and r["four"] > 0]

# committees
seats = T(P / "data/committees/MA1-all-committees/seats.tsv")
gbc = T(P / "data/committees/MA1-all-committees/gifts_by_committee.tsv")
by_bio = {m["bioguide"]: k for k, m in mem.items()}
# the all-committees entry's rule 1: a member who changed chamber after the study's date counts on the committees he sits on now
# (chamber_changes.tsv, change moved_to_senate: his Senate seat rows carry no study id and take his study row)
moved = {}
for r in T(P / "data/committees/MA1-all-committees/chamber_changes.tsv"):
    if r["change"] == "moved_to_senate":
        first, last = r["name"].split(" ", 1)
        moved[f"{last}, {first}"] = r["study_bioguide"]
assert len(moved) == 1


def seat_bio(s):
    if s["study_bioguide"]:
        return s["study_bioguide"]
    if s["chamber"] == "Senate":
        for nm, bio in moved.items():
            if s["member_name_as_printed"].startswith(nm):
                return bio
    return ""


committees = []
for g in gbc:
    ms = sorted({by_bio[seat_bio(s)] for s in seats if s["committee_code"] == g["code"] and s["chamber"] == g["chamber"]
                 and seat_bio(s) in by_bio and s["seat_kind"] == "voting member"})
    assert len(ms) == int(g["members_counted"]), (g["code"], len(ms), g["members_counted"])
    main_sum = sum(float(tot[k]["anthropic_employee_all"]) for k in ms)
    assert abs(main_sum - float(g["dollars"])) < 0.005, (g["code"], main_sum, g["dollars"])
    row = {"rank": int(g["rank_by_dollars"]), "chamber": g["chamber"], "code": g["code"], "name": g["committee_as_printed"],
           "members_counted_in_MA1": int(g["members_counted"]), "members_here": len(ms), "anthropic_in_MA1_main_count": float(g["dollars"])}
    for c in SIX:
        row[c] = round(sum(max(net[c].get(k, 0.0), 0.0) for k in ms), 2)
        row[c + "_members"] = sum(1 for k in ms if net[c].get(k, 0.0) > 0.005)
    row["four"] = round(sum(row[c] for c in FOUR), 2)
    committees.append(row)

four_total = {"dollars": round(sum(comp[c]["dollars"] for c in FOUR), 2), "gifts": sum(comp[c]["gifts"] for c in FOUR),
              "rep_dollars": round(sum(comp[c]["rep_dollars"] for c in FOUR), 2), "dem_dollars": round(sum(comp[c]["dem_dollars"] for c in FOUR), 2),
              "members_10k_any": sum(1 for r in per_member if r["four"] >= 10000),
              "members_any": sum(1 for r in per_member if r["four"] > 0),
              "max_gifts_3300": sum(comp[c]["bins"][3]["gifts"] for c in FOUR), "max_dollars_3300": round(sum(comp[c]["bins"][3]["dollars"] for c in FOUR), 2)}
data = {"basis": "matched filing count; gifts dated Jan. 1, 2025 or later; the 533 members serving on Nov. 26, 2026; employees only",
        "members": {"all": 533, "Senate": sum(1 for m in mem.values() if m["chamber"] == "Senate"), "House": sum(1 for m in mem.values() if m["chamber"] == "House"),
                    "D": sum(1 for m in mem.values() if m["party"] == "D"), "R": sum(1 for m in mem.values() if m["party"] == "R"),
                    "I": sum(1 for m in mem.values() if m["party"] == "I")},
        "companies": comp, "six": SIX, "four": FOUR, "four_total": four_total, "per_member": per_member, "committees": committees,
        "anthropic_more_than_four_members": len(ant_more), "four_more_than_anthropic_members": len(four_more),
        "last_line_date": max(r["date"] for r in lines),
        "anthropic_main_count": {"dollars": round(sum(float(r["anthropic_employee_all"]) for r in tot.values()), 2),
                                 "members": sum(1 for r in tot.values() if float(r["anthropic_employee_all"]) > 0)}}
print("control 3: each of the 42 committees has the members and the main-count dollars of the all-committees table: yes")
print("control 4: each employer's givers' amounts add to the employer's dollars: yes")
# the five largest recipients of each of the six companies, by the committee that received the gifts, as the lines print it
ckind = {(r["member_key"], r["committee_id"]): r["kind"] for r in T(P / "data/controls/reference_committee_coverage.tsv")}
t5 = [["company", "member", "party", "state", "committee_id", "kind", "recipient_as_the_line_prints_it", "gift_lines", "net_dollars"]]
for c in SIX:
    for t in comp[c]["top"][:5]:
        agg = defaultdict(lambda: [0, 0.0])
        for r in lines:
            if r["company"] == c and r["member_key"] == t["key"]:
                k = (r["committee_id"], r["recipient"])
                agg[k][0] += int(r["gift"])
                agg[k][1] += float(r["dollars"])
        assert abs(sum(v[1] for v in agg.values()) - t["dollars"]) < 0.01, (c, t["key"])
        for (cid, rec), (ng, usd) in sorted(agg.items(), key=lambda kv: -kv[1][1]):
            t5.append([comp[c]["name"], t["name"], t["party"], t["state"], cid, ckind[(t["key"], cid)], rec, str(ng), f"{usd:.2f}"])
assert not any("\t" in x or "\n" in x for r in t5 for x in r)
(OUT / "top_five_by_recipient.tsv").write_text("".join("\t".join(r) + "\n" for r in t5), encoding="utf-8")
(OUT / "data.json").write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")

f = lambda x: f"{x:,.0f}"
print("\nALL 21 EMPLOYERS, by dollars:")
for c in sorted(EMP, key=lambda c: -comp[c]["dollars"]):
    x = comp[c]
    print(f"  {x['name']:16s} ${f(x['dollars']):>10s} gifts {x['gifts']:>6d} per gift ${x['per_gift']:>8,.0f} median gift ${x['median_gift']:>7,.0f} members {x['members']:>3d} "
          f">=10k {x['members_10k']:>3d} givers {x['givers']:>5d} per giver ${x['per_giver']:>7,.0f} R% {x['rep_dollars'] / x['dollars'] * 100:4.1f} 2026% {x['dollars_2026'] / x['dollars'] * 100:4.1f} "
          f"max-size gifts {x['bins'][3]['gifts']:>4d} (${f(x['bins'][3]['dollars'])}) neg members {x['net_negative_members']}")
print("\nSIX, more:")
for c in SIX:
    x = comp[c]
    print(f"  {x['name']}: bins {[(b['label'], b['gifts'], f(b['dollars'])) for b in x['bins']]}")
    print(f"     routes {[(k, v['gifts'], f(v['dollars'])) for k, v in x['routes'].items()]}")
    print(f"     givers {x['givers']} >=10k {x['givers_10k']} >=50k {x['givers_50k']} median giver ${x['median_giver']:,.0f}; members >=50k {x['members_50k']} >=100k {x['members_100k']}; "
          f"senate ${f(x['senate_dollars'])} house ${f(x['house_dollars'])}; D ${f(x['dem_dollars'])} R ${f(x['rep_dollars'])} I ${f(x['ind_dollars'])}; dates {x['first_date']}..{x['last_date']}")
    print(f"     top5 {[(t['name'], t['party'] + '-' + t['state'], f(t['dollars'])) for t in x['top'][:5]]}")
for c in SIX:
    x = comp[c]
    print(f"  {x['name']}: gifts of exactly $3,500: {x['gifts_exactly_3500']}; over $3,500: {x['gifts_over_3500']}; givers >=50k {x['givers_50k']} giving ${f(x['givers_50k_dollars'])}; ten largest givers ${f(x['top10_givers_dollars'])}; largest ${f(x['largest_giver'])} to {x['largest_giver_members']} members")
print("committees, first eight by Anthropic (matched filing count) beside MA1 (main count):")
for r in sorted(committees, key=lambda r: -r["anthropic"])[:8]:
    print(f"   {r['chamber']} {r['name'][:44]:44s} members {r['members_here']} (MA1 {r['members_counted_in_MA1']}) anthropic ${f(r['anthropic'])} (MA1 main ${f(r['anthropic_in_MA1_main_count'])}) four ${f(r['four'])} google ${f(r['google'])}")
print("committees where the four together are ahead:", [(r["chamber"], r["name"], f(r["anthropic"]), f(r["four"])) for r in committees if r["four"] >= r["anthropic"]])
print("\nFOUR TOGETHER:", four_total)
print("members where Anthropic's employees gave more than the four together:", len(ant_more), "| the four more than Anthropic:", len(four_more),
      "| neither:", 533 - len(ant_more) - len(four_more))
print("committees (42) where Anthropic > the four together:", sum(1 for r in committees if r["anthropic"] > r["four"]), "of", len(committees))
print("months, Anthropic:", {m: f(v) for m, v in comp["anthropic"]["months"].items()})
print("months, four together:", {m: f(sum(comp[c]["months"].get(m, 0) for c in FOUR)) for m in sorted({m for c in FOUR for m in comp[c]["months"]})})
