#!/usr/bin/env python3
"""A second count of what the employer-comparison figures print, by a script that shares no code with figdata.py or build_figs.py:
exact decimal sums, the per-member table for whatever it holds, the gift lines for the rest. It recounts each number below from the
repository's tables and compares the text with the element of that name in elements.tsv (written by build_figs.py).
Arguments: 1 the repository clone; 2 elements.tsv. Exit 0 only if every compared element agrees. Prints the number of elements
compared and the first 20 differences."""
import csv
import sys
from collections import defaultdict
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

P, ELS = Path(sys.argv[1]), Path(sys.argv[2])
Z = Decimal(0)


def rows(p, plain=False):
    with open(p, encoding="utf-8", newline="") as fh:
        rd = csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE) if plain else csv.reader(fh, delimiter="\t")
        head = next(rd)
        return [dict(zip(head, r)) for r in rd]


def usd(x):
    return "$" + format(int(Decimal(x).quantize(Decimal(1), rounding=ROUND_HALF_EVEN)), ",")


def pct(a, b, places=1):
    return f"{float(a) / float(b) * 100:.{places}f}%"


def mil(x):
    return f"${float(x) / 1e6:.2f} million"


els = {}
with open(ELS, encoding="utf-8", newline="") as fh:
    next(fh)
    for line in fh:
        f, el, tx = line.rstrip("\n").split("\t")
        els[(f, el)] = tx
SIX = ["anthropic", "google", "microsoft", "amazon", "meta", "nvidia"]
FOUR = ["google", "microsoft", "amazon", "meta"]
ctl = rows(P / "data/controls/controls_by_member.tsv")
who = {r["member_key"]: r for r in rows(P / "data/money/by_member_all.tsv")}
# the employers are the rows of the study's pattern table; the per-member table also holds four group columns, which are not employers
emps = sorted(r["employer"] for r in rows(P / "data/controls/employer_patterns.tsv"))
assert len(emps) == 21 and all(f"{c}_dollars_since_2025" in ctl[0] for c in emps)
amt = {c: {r["member_key"]: Decimal(r[f"{c}_dollars_since_2025"]) for r in ctl if Decimal(r[f"{c}_dollars_since_2025"]) > 0} for c in emps}
gifts_tab = {c: sum(int(Decimal(r[f"{c}_gifts_since_2025"])) for r in ctl if Decimal(r[f"{c}_dollars_since_2025"]) > 0) for c in emps}
total = {c: sum(amt[c].values(), Z) for c in emps}
lines = []
for f in sorted((P / "data/controls/employee_lines").glob("part-*.tsv")):
    lines += [r for r in rows(f, plain=True) if r["company"] in SIX]
want = {}

# EM1
F = "EM1-employers-ranked"
order = sorted(emps, key=lambda c: -total[c])
for i, c in enumerate(order, 1):
    want[(F, f"row{i}.usd")] = usd(total[c])
run, k = Z, 0
while run + total[order[k + 1]] < total["anthropic"]:
    k += 1
    run += total[order[k]]
assert order[0] == "anthropic"
want[(F, "h1.black")] = f"People who list Anthropic as their employer gave members of Congress {usd(total['anthropic'])} since the start of 2025."
six_names = [els[(F, f"row{i}.name")] for i in range(2, k + 2)]
want[(F, "h1.red")] = f"More than the employees of {', '.join(six_names[:-1])} and {six_names[-1]} combined ({usd(run)})."
main = rows(P / "data/money/member_totals.tsv")
m_usd = sum((Decimal(r["anthropic_employee_all"]) for r in main), Z)
m_n = sum(1 for r in main if Decimal(r["anthropic_employee_all"]) > 0)
assert f"gives {usd(m_usd)} to {m_n} members" in els[(F, "foot.note1")] and f"gives {usd(total['anthropic'])} to {len(amt['anthropic'])}." in els[(F, "foot.note1")]

# gift lines of the six, for members with a positive amount
gl = {c: [] for c in SIX}
gnet = {c: defaultdict(lambda: Z) for c in SIX}
month = {c: defaultdict(lambda: Z) for c in SIX}
for r in lines:
    c = r["company"]
    if r["member_key"] not in amt[c]:
        continue
    v = Decimal(r["dollars"])
    gnet[c][r["giver_id"]] += v
    month[c][r["date"][:7]] += v
    if r["gift"] == "1" and v > 0:
        gl[c].append((v, r["giver_id"], r["member_key"]))
for c in SIX:
    assert sum(gnet[c].values(), Z) == total[c] and len(gl[c]) == gifts_tab[c], c
giv = {c: {g: v for g, v in gnet[c].items() if v > 0} for c in SIX}

# EM2
F = "EM2-givers"
for c in SIX:
    want[(F, f"{c}.givers")] = format(len(giv[c]), ",")
    want[(F, f"{c}.per_giver")] = usd(total[c] / len(giv[c]))
    want[(F, f"{c}.usd")] = usd(total[c])
want[(F, "h1.black")] = (f"{len(giv['anthropic'])} givers account for all {usd(total['anthropic'])} from Anthropic's employees: "
                         f"{usd(total['anthropic'] / len(giv['anthropic']))} each, on average.")
want[(F, "h1.red")] = (f"Google's {len(giv['google']):,} givers: {usd(total['google'] / len(giv['google']))} each. "
                       f"Amazon's {len(giv['amazon']):,}: {usd(total['amazon'] / len(giv['amazon']))} each.")

# EM3
F = "EM3-gift-size"
big, med = {}, {}
for c in SIX:
    a = sorted(v for v, _, _ in gl[c])
    big[c] = sum(1 for v in a if v >= 3500)
    n_ = len(a)
    med[c] = a[n_ // 2] if n_ % 2 else (a[n_ // 2 - 1] + a[n_ // 2]) / 2
    want[(F, f"{c}.share")] = pct(big[c], n_)
    want[(F, f"{c}.count")] = f"{big[c]:,} of {n_:,} gifts"
    want[(F, f"{c}.median")] = usd(med[c])
want[(F, "h1.black")] = (f"{big['anthropic']:,} of the {len(gl['anthropic']):,} gifts from Anthropic's employees were $3,500 or more. "
                         "$3,500 is the most a person may give a candidate per election.")
want[(F, "h1.red")] = f"From Google's employees: {big['google']:,} of {len(gl['google']):,}. Their median gift: {usd(med['google'])}."

# EM4
F = "EM4-party"
party = {c: {p: sum((v for k_, v in amt[c].items() if who[k_]["party"] == p), Z) for p in "DRI"} for c in SIX}
for c in SIX:
    want[(F, f"{c}.dem")] = pct(party[c]["D"], total[c])
    want[(F, f"{c}.rep")] = pct(party[c]["R"], total[c])
    want[(F, f"{c}.rep_usd")] = usd(party[c]["R"])
r4 = sum((party[c]["R"] for c in FOUR), Z)
d4 = sum((party[c]["D"] for c in FOUR), Z)
want[(F, "h1.black")] = (f"Anthropic's employees split it down the middle: {mil(party['anthropic']['D'])} to Democrats in Congress, "
                         f"{mil(party['anthropic']['R'])} to Republicans.")
want[(F, "h1.red")] = f"The employees of Google, Microsoft, Amazon and Meta together gave Republican members {mil(r4)}."
want[(F, "foot.note1")] = (f"Exact: Anthropic's employees gave Democrats {usd(party['anthropic']['D'])}, Republicans {usd(party['anthropic']['R'])} and independents "
                           f"{usd(party['anthropic']['I'])}. The four companies' employees gave Democrats {usd(d4)} and Republicans {usd(r4)}. Party as the study lists each member.")

# EM5
F = "EM5-months"
pk = max(month["anthropic"], key=lambda m: month["anthropic"][m])
assert pk == "2026-09"
want[(F, "h1.black")] = f"In September 2026 alone, Anthropic's employees gave members of Congress {usd(month['anthropic'][pk])}."
want[(F, "h1.red")] = f"More than Google's employees gave in all 23 months since the start of 2025: {usd(total['google'])}."
assert month["anthropic"][pk] > total["google"]
in26 = sum((v for m, v in month["anthropic"].items() if m >= "2026-01"), Z)
want[(F, "sub")] = f"Gifts by month. {pct(in26, total['anthropic'], 0)} of the {usd(total['anthropic'])} from Anthropic's employees is dated 2026."
want[(F, "peak.label")] = f"Sept. 2026: {usd(month['anthropic'][pk])}"
assert min(r["date"] for r in lines) >= "2025-01-01" and max(r["date"] for r in lines)[:7] == "2026-11"

# EM6
F = "EM6-members-by-level"
lev = {"members": Z, "members_10k": Decimal(10000), "members_50k": Decimal(50000), "members_100k": Decimal(100000)}
cnt = {c: {k_: sum(1 for v in amt[c].values() if v >= t and v > 0) for k_, t in lev.items()} for c in SIX}
for c in SIX:
    for k_ in lev:
        want[(F, f"{c}.{k_}")] = format(cnt[c][k_], ",")
o50 = [cnt[c]["members_50k"] for c in SIX if c != "anthropic"]
want[(F, "h1.black")] = (f"{cnt['anthropic']['members_10k']} members of Congress received $10,000 or more from Anthropic's employees. "
                         f"From Google's: {cnt['google']['members_10k']}.")
want[(F, "h1.red")] = f"{cnt['anthropic']['members_50k']} received $50,000 or more. From the other five companies' employees: {', '.join(map(str, o50[:-1]))} and {o50[-1]}."

# EM7
F = "EM7-top-five"
nr = {}
for c in SIX:
    top = sorted(amt[c], key=lambda k_: -amt[c][k_])[:5]
    assert amt[c][top[4]] > sorted(amt[c].values(), reverse=True)[5], ("tie at place five", c)
    nr[c] = sum(1 for k_ in top if who[k_]["party"] == "R")
    for i, k_ in enumerate(top, 1):
        want[(F, f"{c}.{i}.name")] = who[k_]["name"]
        want[(F, f"{c}.{i}.state")] = who[k_]["party"] + "-" + who[k_]["state"]
        want[(F, f"{c}.{i}.usd")] = usd(amt[c][k_])
W = {0: "none", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}
want[(F, "h1.black")] = f"{W[nr['anthropic']].capitalize()} of the five members of Congress who received the most from Anthropic's employees are Republicans."
want[(F, "h1.red")] = f"On the other five companies' lists, {W[sum(v for c, v in nr.items() if c != 'anthropic')]} of the 25 places is a Republican's."

# EM8
F = "EM8-committees"
seats = rows(P / "data/committees/MA1-all-committees/seats.tsv")
com = rows(P / "data/committees/MA1-all-committees/gifts_by_committee.tsv")
bio = {r["bioguide"]: k_ for k_, r in who.items()}
chg = [r for r in rows(P / "data/committees/MA1-all-committees/chamber_changes.tsv") if r["change"] == "moved_to_senate"]
assert len({r["study_bioguide"] for r in chg}) == 1
HERN = chg[0]["study_bioguide"]
HERN_PRINTED = ", ".join(reversed(chg[0]["name"].split(" ", 1)))
cs = []
for g in com:
    ms = set()
    for s in seats:
        if (s["chamber"], s["committee_code"]) != (g["chamber"], g["code"]) or s["seat_kind"] != "voting member":
            continue
        b_ = s["study_bioguide"]
        if not b_ and s["chamber"] == "Senate" and s["member_name_as_printed"].startswith(HERN_PRINTED):
            b_ = HERN  # the all-committees entry's rule 1 (chamber_changes.tsv): he counts on the committees he sits on now
        if b_ in bio:
            ms.add(bio[b_])
    assert len(ms) == int(g["members_counted"]), (g["code"], len(ms), g["members_counted"])
    a = sum((amt["anthropic"].get(k_, Z) for k_ in ms), Z)
    f4 = sum((amt[c].get(k_, Z) for c in FOUR for k_ in ms), Z)
    cs.append((a, f4, g))
ahead = sum(1 for a, f4, _ in cs if a > f4)
cs.sort(key=lambda t: -t[0])
for i, (a, f4, g) in enumerate(cs[:12], 1):
    want[(F, f"row{i}.anthropic")] = usd(a)
    want[(F, f"row{i}.four")] = usd(f4)
    assert els[(F, f"row{i}.name")].startswith(g["chamber"]), (i, g["chamber"])
want[(F, "h1.black")] = (f"On {ahead} of the {len(cs)} full committees of Congress, the members received more from Anthropic's employees than from the "
                         "employees of Google, Microsoft, Amazon and Meta combined.")
want[(F, "h1.red")] = f"{els[(F, 'row1.name')]}: {usd(cs[0][0])} against {usd(cs[0][1])}."
assert f"which gives {usd(Decimal(cs[0][2]['dollars']))} for" in els[(F, "foot.note1")]

# EM9
F = "EM9-anthropic-givers"
ga = sorted(giv["anthropic"].values(), reverse=True)
n50 = [v for v in ga if v >= 50000]
topg = max(giv["anthropic"], key=lambda g: giv["anthropic"][g])
topm = len({m for v, g, m in gl["anthropic"] if g == topg})
want[(F, "h1.black")] = f"{len(n50)} givers account for {usd(sum(n50, Z))} of the {usd(total['anthropic'])} from Anthropic's employees. Each gave $50,000 or more."
want[(F, "h1.red")] = f"The ten largest gave {usd(sum(ga[:10], Z))}."
want[(F, "largest")] = f"the largest: {usd(ga[0])}, to {topm} members of Congress"
want[(F, "split.left")] = f"{len(n50)} givers of $50,000 or more: {usd(sum(n50, Z))}"
want[(F, "split.right")] = f"the other {len(ga) - len(n50)} givers: {usd(sum(ga, Z) - sum(n50, Z))}"
for c in SIX:
    want[(F, f"cmp.{c}.n")] = str(sum(1 for v in giv[c].values() if v >= 50000))

bad = [(k_, v, els.get(k_)) for k_, v in want.items() if els.get(k_) != v]
print(f"elements compared {len(want)} of {len(els)} | differences {len(bad)}")
for k_, v, got in bad[:20]:
    print(f"  DIFF {k_[0]} {k_[1]}: recounted [{v}] drawn [{got}]")
print("CHECK PASSED" if not bad else "CHECK FAILED")
sys.exit(0 if not bad else 1)
