#!/usr/bin/env python3
"""Counts the gifts from Anthropic's employees to the members of every full committee of both chambers.

Reads (all in the folder --record names; data/committees/MA1-all-committees/ of the repository): seats.tsv (every seat row the chambers' committee pages list, matched to the study's members),
committees.tsv (each committee's kind), members.tsv (the study's members and their gifts, column anthropic_employee_all),
chamber_changes.tsv (members whose seat changed after the study's date, with the page words that show it).
Writes to the folder named by --out: gifts_by_committee.tsv (the 42 ranked committees), apart.tsv (the 6 rows kept out),
chambers.tsv (each chamber's line), points_vs_chamber.tsv (each committee's share minus its chamber's, exact then rounded).

Counting rules (each is also named in a row's note):
  1. rosters of the day: a member who changed chamber after the study's date (Kevin Hern) counts on the committees he sits on now;
  2. ex officio seats (Senate Intelligence) are counted apart, never in the committee's row;
  3. delegates, the resident commissioner, vacancies and a member with no row in the study (Mark Tedford) are in no count;
  4. joint committees and the one select subcommittee the Clerk lists among committees are kept out of the ranking (apart.tsv).
Usage: python3 -I -B build/tables.py --record <the tables folder> --out <folder>. Writes only into <folder>; removes nothing."""
import argparse
import collections
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--record", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
R, OUT = Path(a.record), Path(a.out)
OUT.mkdir(parents=True, exist_ok=True)


def rd(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def pct(x, y):
    return str((Decimal(x) * 100 / Decimal(y)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)) if y else ""


study = {r["bioguide"]: r for r in rd(R / "members.tsv")}
gift = {b: Decimal(r["anthropic_employee_all"] or "0") for b, r in study.items()}
match = rd(R / "seats.tsv")
comm = {(r["chamber"], r["code"]): r for r in rd(R / "committees.tsv")}
chg = rd(R / "chamber_changes.tsv")
one = lambda kind: sorted({c["study_bioguide"] for c in chg if c["change"] == kind})
(HERN,), (GOMEZ,), (ARM,) = one("moved_to_senate"), one("resigned_house"), one("not_on_senate_page")
assert study[HERN]["name"] == "Kevin Hern" and study[HERN]["chamber"] == "House" and study[HERN]["state"] == "OK"
assert study[GOMEZ]["name"] == "Jimmy Gomez" and study[ARM]["name"] == "Alan Armstrong" and study[ARM]["chamber"] == "Senate"

senate_now = sorted(b for b, r in study.items() if r["chamber"] == "Senate" and b != ARM) + [HERN]
house_now = sorted(b for b, r in study.items() if r["chamber"] == "House" and b not in (HERN, GOMEZ))
assert len(senate_now) == 100 and len(house_now) == 431
on_roster_sen = {m["study_bioguide"] for m in match if m["chamber"] == "Senate" and m["study_bioguide"]}
assert on_roster_sen == set(senate_now) - {HERN}, "the study's senators on a roster are not the 99"


def stats(bios):
    bios = sorted(set(bios))
    return len(bios), sum(1 for b in bios if gift[b] > 0), sum(1 for b in bios if gift[b] >= 10000), sum((gift[b] for b in bios), Decimal(0))


CH = {"Senate": stats(senate_now), "House": stats(house_now)}
STUDY_CH = {c: stats([b for b, r in study.items() if r["chamber"] == c]) for c in ("House", "Senate")}

by_code = collections.defaultdict(list)
for m in match:
    by_code[(m["chamber"], m["committee_code"])].append(m)
rows, apart = [], []
for (ch, code), ms in sorted(by_code.items()):
    kind = comm[(ch, code)]["kind"]
    name = ms[0]["committee_name_as_printed"]
    notes, bios, exo = [], [], []
    n_del = n_vac = 0
    for m in ms:
        sk = m["seat_kind"].lower()
        if "vacan" in sk:
            n_vac += 1
        elif "delegate" in sk or "resident" in sk:
            n_del += 1
        elif "ex officio" in sk:
            exo.append(m["study_bioguide"])
        elif m["study_bioguide"]:
            bios.append(m["study_bioguide"])
        elif ch == "Senate" and m["member_name_as_printed"].startswith("Hern, Kevin") and m["state"] == "OK":
            bios.append(HERN)
            notes.append(f"Kevin Hern (${gift[HERN]:,.0f}) is counted here: the Senate's page lists him and the Clerk's page shows he resigned his House seat on Nov. 27, 2026; the study's table has him in the House")
        else:
            notes.append(f"no gift figure for {m['member_name_as_printed']} ({m['unmatched_reason']})")
    assert len(bios) == len(set(bios)), (ch, code)
    n, w, t, d = stats(bios)
    if exo:
        en, ea, et, ed = stats(exo)
        notes.append(f"{en} ex officio members counted apart ({', '.join(study[b]['name'] + ' $' + format(gift[b], ',.0f') for b in exo)}); with them {n + en} members, {w + ea} with a gift, {t + et} with $10,000 or more, ${d + ed:,.2f}")
    if n_del:
        notes.append(f"{n_del} delegate or resident-commissioner seats not counted (not in the study)")
    if n_vac:
        notes.append(f"{n_vac} vacant")
    cs = CH[ch]
    row = [ch, code, name, kind, n, w, t, f"{d:.2f}", pct(w, n), pct(cs[1], cs[0]), pct(t, n), pct(cs[2], cs[0]),
           f"{(d / n).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}" if n else "", f"{(cs[3] / cs[0]).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}",
           len(ms), "; ".join(dict.fromkeys(notes))]
    if kind.startswith("joint") or "subcommittee" in kind:
        apart.append(row + ["joint committee: the House side was not read from a page that prints its members with their states" if kind.startswith("joint") else "a subcommittee by its printed name"])
    else:
        rows.append(row)
rows.sort(key=lambda r: -Decimal(r[7]))
HEAD = ["chamber", "code", "committee_as_printed", "kind", "members_counted", "with_any_gift", "with_10000_plus", "dollars", "pct_with_any_gift", "chamber_pct_with_any_gift",
        "pct_with_10000_plus", "chamber_pct_with_10000_plus", "dollars_per_member", "chamber_dollars_per_member", "seat_rows_on_the_page", "note"]


def wr(name, head, data, **kw):
    with open(OUT / name, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n", **kw)
        w.writerow(head)
        w.writerows(data)


wr("gifts_by_committee.tsv", ["rank_by_dollars"] + HEAD, [[i] + r for i, r in enumerate(rows, 1)])
wr("apart.tsv", HEAD + ["why_apart"], apart)
wr("chambers.tsv", ["chamber", "basis", "members", "with_any_gift", "with_10000_plus", "dollars", "note"], [
    ["Senate", "as listed on senate.gov, read 2026-12-08 (UTC)", *CH["Senate"][:3], f"{CH['Senate'][3]:.2f}", "the study's 100 senators without Alan Armstrong (not on the page), with Kevin Hern"],
    ["House", "as the Clerk lists them, read 2026-12-08 (UTC)", *CH["House"][:3], f"{CH['House'][3]:.2f}", "the study's 433 House members without Kevin Hern (now a senator) and Jimmy Gomez (resigned Dec. 3, 2026); Mark Tedford, sworn in Nov. 30, 2026, is seated and has no row in the study: 432 seated, 431 with a figure"],
    ["Senate", "the study's members of Nov. 26, 2026", *STUDY_CH["Senate"][:3], f"{STUDY_CH['Senate'][3]:.2f}", "as published in the study"],
    ["House", "the study's members of Nov. 26, 2026", *STUDY_CH["House"][:3], f"{STUDY_CH['House'][3]:.2f}", "as published in the study"]])
# each committee's share minus its chamber's line, in points: exact, then rounded half up to 0.1
D = Decimal
hu = lambda x: D(x).quantize(D("0.1"), rounding=ROUND_HALF_UP)
pts = []
for i, r in enumerate(rows, 1):
    c = CH[r[0]]
    share, line = D(r[5]) * 100 / D(r[4]), D(c[1]) * 100 / D(c[0])
    exact, of_rounded = hu(share - line), hu(share) - hu(line)
    pts.append([i, r[0], r[1], r[2], r[5], r[4], c[1], c[0], str(exact), str(of_rounded), "yes" if exact != of_rounded else ""])
wr("points_vs_chamber.tsv", ["rank_by_dollars", "chamber", "code", "committee_as_printed", "with_any_gift", "members_counted", "chamber_with_any_gift", "chamber_members",
   "points_vs_chamber_exact_then_rounded", "difference_of_the_two_rounded_shares", "the_two_differ"], pts, quoting=csv.QUOTE_NONE)
for c, s in CH.items():
    print(f"{c} as listed: {s[0]} members, {s[1]} with a gift, {s[2]} with $10,000 or more, ${s[3]:,.2f}")
print(f"ranked {len(rows)}; apart {len(apart)}; rows whose exact difference differs from the difference of the rounded shares: {sum(1 for p in pts if p[10])}")
