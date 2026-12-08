#!/usr/bin/env python3
"""The figures LIMITS.md states beyond what the nine pictures draw: how the gift lines divide by kind of committee and by route,
the shares of gifts to joint fundraising committees shared by several members, the like-for-like figures of the study's main count,
and a few sums the sentences of LIMITS.md need. No picture draws any of them.

Reads only tables of this repository:
  data/controls/employee_lines/part-*.tsv              the gift lines (read with quoting off, as build/figdata.py reads them)
  data/controls/reference_committee_coverage.tsv       each member's committees and the kind of each
  data/money/member_totals.tsv, data/money/frozen_employee_gifts.tsv   the study's main count for Anthropic
  data/committees/MA1-all-committees/seats.tsv, gifts_by_committee.tsv
Writes <outdir>/limits_facts.tsv (id, value, what) and refuses to overwrite it. Exact decimal sums.

Basis, as in build/figdata.py: a member's amount is the net of an employer's lines for the member; a member has gifts when that net
is above zero; gifts are the gift lines (gift = 1) of those members; a gift's size is the amount on its line.
Usage: python3 -I -B build/limits_facts.py <repository root> <outdir>"""
import csv
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

P, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
assert not (OUT / "limits_facts.tsv").exists(), "limits_facts.tsv exists"
D = Decimal


def T(p, plain=False):
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE) if plain else csv.DictReader(fh, delimiter="\t"))


lines = []
for f in sorted((P / "data/controls/employee_lines").glob("part-*.tsv")):
    lines += T(f, plain=True)
kind = {}
for r in T(P / "data/controls/reference_committee_coverage.tsv"):
    kind[(r["member_key"], r["committee_id"])] = r["kind"]
KINDS = ["campaign committee", "joint fundraising committee", "leadership PAC"]
SIX = ["anthropic", "google", "microsoft", "amazon", "meta", "nvidia"]
FOUR = ["google", "microsoft", "amazon", "meta"]
NAME = {"anthropic": "Anthropic", "google": "Google", "microsoft": "Microsoft", "amazon": "Amazon", "meta": "Meta", "nvidia": "Nvidia"}
facts = []


def put(i, v, what):
    if isinstance(v, Decimal):
        v = f"{v:.2f}"
    facts.append([i, str(v), what])


def pct(a, b):
    return f"{(D(a) * 100 / D(b)).quantize(D('0.1'))}"


net = {}
for r in lines:
    net.setdefault(r["company"], defaultdict(D))[r["member_key"]] += D(r["dollars"])
EMP = sorted(net)
assert len(EMP) == 21
withg = {c: {k for k, v in net[c].items() if v > D("0.005")} for c in EMP}
mine = {c: [r for r in lines if r["company"] == c and r["member_key"] in withg[c]] for c in SIX}
gifts = {c: [r for r in mine[c] if r["gift"] == "1"] for c in SIX}
for c in SIX:
    assert all((r["member_key"], r["committee_id"]) in kind for r in mine[c]), c   # every line's committee has a kind

# 1. by kind of committee and by route, the six companies
for c in SIX:
    tot = sum(D(r["dollars"]) for r in mine[c])
    put(f"{c}.dollars", tot, f"{NAME[c]}: net dollars of the members with gifts (as the pictures count)")
    put(f"{c}.gifts", len(gifts[c]), f"{NAME[c]}: gift lines")
    for k in KINDS:
        v = sum(D(r["dollars"]) for r in mine[c] if kind[(r["member_key"], r["committee_id"])] == k)
        put(f"{c}.kind.{k.replace(' ', '_')}.dollars", v, f"{NAME[c]}: net dollars on lines to the members' committees of kind: {k}")
        put(f"{c}.kind.{k.replace(' ', '_')}.pct", pct(v, tot), "that as a share of the company's dollars, per cent")
    n_c = sum(1 for r in gifts[c] if r["basis"].lower().startswith(("conduit actblue", "conduit winred")))
    put(f"{c}.conduit.gifts", n_c, f"{NAME[c]}: gift lines whose basis is a conduit earmark through ActBlue or WinRed")
    put(f"{c}.conduit.pct", pct(n_c, len(gifts[c])), "that as a share of the company's gift lines, per cent")

# 2. Anthropic: shares of gifts to joint fundraising committees shared by several members
A = gifts["anthropic"]
sh = [r for r in mine["anthropic"] if r["basis"].startswith("committee shared JFC allocation")]
assert all(r["gift"] == "1" for r in sh)
pat = re.compile(r"gross gift to (.+?) \((C\d{8})\) \| (.+)$")
by_comm, gross, givers = Counter(), set(), set()
for r in sh:
    m = pat.search(r["basis"])
    assert m, r["basis"]
    by_comm[(m.group(2), m.group(1))] += 1
    gross.add((r["giver_id"], m.group(2), m.group(3)))
    givers.add(r["giver_id"])
put("anthropic.shared.lines", len(sh), "Anthropic: gift lines that are a reported share of a gift to a joint fundraising committee shared by several members")
put("anthropic.shared.dollars", sum(D(r["dollars"]) for r in sh), "their dollars")
put("anthropic.shared.gross_gifts", len(gross), "the gifts to the shared committees those lines are shares of (giver, committee and the committee's own receipt lines, distinct)")
put("anthropic.shared.givers", len(givers), "the givers of those gifts")
put("anthropic.shared.committees", len(by_comm), "the shared committees")
for (cid, nm), n in sorted(by_comm.items(), key=lambda kv: (-kv[1], kv[0])):
    put(f"anthropic.shared.committee.{cid}", n, f"share lines of gifts to {nm} ({cid})")
for k in KINDS:
    put(f"anthropic.shared.at.{k.replace(' ', '_')}", sum(1 for r in sh if kind[(r["member_key"], r["committee_id"])] == k), f"share lines reported by a committee of kind: {k}")
put("anthropic.shared.3500_or_more", sum(1 for r in sh if D(r["dollars"]) >= 3500), "share lines of $3,500 or more")
put("anthropic.shared.smallest", min(D(r["dollars"]) for r in sh), "the smallest share line")

# 2b. the five members who received the most from Anthropic's employees: by kind of committee, and the share lines inside
top5 = sorted(withg["anthropic"], key=lambda k: -net["anthropic"][k])[:5]
assert net["anthropic"][top5[4]] > sorted(net["anthropic"].values(), reverse=True)[5]   # no tie at fifth place
for i, k in enumerate(top5, 1):
    put(f"anthropic.top5.{i}.member_key", k, f"Anthropic: the member ranked {i} by dollars")
    put(f"anthropic.top5.{i}.dollars", net["anthropic"][k], "that member's dollars")
    for kd in KINDS:
        put(f"anthropic.top5.{i}.{kd.replace(' ', '_')}", sum(D(r["dollars"]) for r in mine["anthropic"] if r["member_key"] == k and kind[(k, r["committee_id"])] == kd),
            f"of them, on lines to the member's committees of kind: {kd}")
    put(f"anthropic.top5.{i}.shared_shares", sum(D(r["dollars"]) for r in sh if r["member_key"] == k),
        "of them, share lines of gifts to shared joint fundraising committees (they stand at the member's campaign committee or leadership PAC)")

# 3. Anthropic: the gifts of $3,500 or more and above $3,500, by kind of committee
big = [r for r in A if D(r["dollars"]) >= 3500]
over = [r for r in A if D(r["dollars"]) > 3500]
put("anthropic.3500_or_more", len(big), "Anthropic: gift lines of $3,500 or more")
put("anthropic.over_3500", len(over), "Anthropic: gift lines above $3,500")
put("anthropic.exactly_3500", len(big) - len(over), "Anthropic: gift lines of exactly $3,500")
for k in KINDS:
    kk = k.replace(" ", "_")
    put(f"anthropic.3500_or_more.{kk}", sum(1 for r in big if kind[(r["member_key"], r["committee_id"])] == k), f"of the gift lines of $3,500 or more, to a committee of kind: {k}")
    put(f"anthropic.over_3500.{kk}", sum(1 for r in over if kind[(r["member_key"], r["committee_id"])] == k), f"of the gift lines above $3,500, to a committee of kind: {k}")
put("anthropic.over_3500.campaign_committee.exactly_7000",
    sum(1 for r in over if kind[(r["member_key"], r["committee_id"])] == "campaign committee" and D(r["dollars"]) == 7000),
    "of the gift lines above $3,500 to a campaign committee, those of exactly $7,000 (two elections' limits on one line)")
put("anthropic.3500_or_more.dated_after_2026-11-03", sum(1 for r in big if r["date"] > "2026-11-03"), "gift lines of $3,500 or more dated after the general election of Nov. 3, 2026")

# 4. the study's main count for Anthropic, like for like
tot = T(P / "data/money/member_totals.tsv")
put("anthropic.main.since_2025.dollars", sum(D(r["anthropic_employee_since_2025"]) for r in tot), "the study's main count, gifts dated Jan. 1, 2025 or later (column anthropic_employee_since_2025)")
put("anthropic.main.since_2025.members", sum(1 for r in tot if D(r["anthropic_employee_since_2025"]) > 0), "members with such gifts in the main count")
fz = T(P / "data/money/frozen_employee_gifts.tsv")
last_main = max(r["date"] for r in fz)
put("anthropic.main.last_line_date", last_main, "the latest date on a line of the main count (data/money/frozen_employee_gifts.tsv)")
later = [r for r in mine["anthropic"] if r["date"] > last_main]
put("anthropic.matched.later_lines", len(later), "lines of the matched count dated after that day")
put("anthropic.matched.later_dollars", sum(D(r["dollars"]) for r in later), "their dollars")
put("anthropic.matched.last_line_date", max(r["date"] for r in mine["anthropic"]), "the latest date on a line of the matched count for Anthropic")

# 5. the first picture: the six bar labels below Anthropic's, rounded, against the headline's sum
emp_tot = {c: sum(v for v in net[c].values() if v > D("0.005")) for c in EMP}
order = sorted(EMP, key=lambda c: -emp_tot[c])
assert order[0] == "anthropic"
nxt = order[1:7]
put("first_picture.next_six", "; ".join(nxt), "the six employers ranked second to seventh by dollars")
put("first_picture.next_six.exact_sum", sum(emp_tot[c] for c in nxt), "their exact sum")
put("first_picture.next_six.sum_of_rounded_labels", sum(int(emp_tot[c].quantize(D("1"))) for c in nxt), "the six bar labels, each rounded to the dollar, added")
put("first_picture.next_six.rounded_sum", int(sum(emp_tot[c] for c in nxt).quantize(D("1"))), "the exact sum rounded to the dollar (the headline's figure)")

# 6. Senate Intelligence with its four ex officio members (the committees picture counts its 17 members)
seats = T(P / "data/committees/MA1-all-committees/seats.tsv")
by_bio = {r["bioguide"]: r["member_key"] for r in tot}
slin = [s for s in seats if s["committee_code"] == "SLIN" and s["chamber"] == "Senate"]
assert len(slin) == 21 and all(s["study_bioguide"] in by_bio for s in slin), len(slin)
all21 = {by_bio[s["study_bioguide"]] for s in slin}
gbc = {(r["chamber"], r["code"]): r for r in T(P / "data/committees/MA1-all-committees/gifts_by_committee.tsv")}
assert gbc[("Senate", "SLIN")]["members_counted"] == "17" and gbc[("Senate", "SLIN")]["seat_rows_on_the_page"] == "21"
a21 = sum(net["anthropic"].get(k, D(0)) for k in all21 if k in withg["anthropic"])
f21 = sum(net[c].get(k, D(0)) for c in FOUR for k in all21 if k in withg[c])
put("senate_intelligence.21_seat_rows.anthropic", a21, "Senate Intelligence with its four ex officio members (21 seat rows): Anthropic's employees, matched count")
put("senate_intelligence.21_seat_rows.four_companies", f21, "the same 21: employees of Google, Microsoft, Amazon and Meta together")

# 7. two name keys that may be one person
for g in ("KRIEGER,MICHEL", "KRIEGER,MIKE"):
    v = sum(D(r["dollars"]) for r in mine["anthropic"] if r["giver_id"] == g)
    put(f"anthropic.giver_key.{g}", v, f"Anthropic: net dollars of the name key {g}")
put("anthropic.givers", len({r["giver_id"] for r in mine["anthropic"]} - {g for g in {r["giver_id"] for r in mine["anthropic"]}
                                                                         if sum(D(r["dollars"]) for r in mine["anthropic"] if r["giver_id"] == g) <= D("0.005")}),
    "Anthropic: name keys with a net above zero")

assert not any("\t" in x or "\n" in x for r in facts for x in r)
assert len({r[0] for r in facts}) == len(facts)
(OUT / "limits_facts.tsv").write_text("id\tvalue\twhat\n" + "".join("\t".join(r) + "\n" for r in facts), encoding="utf-8")
print(f"limits_facts.tsv: {len(facts)} facts")
