"""Apply the filed employer, reattribution and refund rules to saved receipts."""
import collections
import re

import fec_dossier as fd
import reattributions as ra

ANTHROPAC = "C00946111"

WORD = re.compile(r"\b(ANTHROPIC|ANTROPIC|ANTRHOPIC|ANTHROPICAI)\b")

def person(name: str) -> str:
    t = re.sub(r"[^A-Z, ]", "", name.upper()).split(",")
    return t[0].strip() + "," + (t[1].split()[0] if len(t) > 1 and t[1].split() else "")

def jfcs(key: str) -> list[tuple[str, str, float]]:
    """Committees that transferred money to the principal committee on line 12 (transfers from authorized committees: joint fundraisers)."""
    race = fd.RACES[key]
    if not race["campaign"]:  # no campaign committee on file (an appointed senator who has not filed)
        return []
    c = fd.load_committee(race["campaign"][0] if isinstance(race["campaign"], list) else fd.campaign_ids(race)[0])
    tot = collections.defaultdict(float)
    names = {}
    for a in c["A"]:
        if a["line"].startswith("SA12") and a["memo_code"] != "X" and a["donor_committee_id"]:
            tot[a["donor_committee_id"]] += a["amount"]
            names[a["donor_committee_id"]] = a["donor_committee"] or a["name"]
    return sorted(((k, names[k], v) for k, v in tot.items()), key=lambda x: -x[2])

def lines_for(cid: str, kind: str) -> tuple[list[dict], list[dict], dict]:
    if not (fd.FIL / cid).is_dir():
        return [], [], dict(cid=cid, name="(no filings on disk)", reports=0, receipts=0.0, frm="", to="")
    c = fd.load_committee(cid)
    out = []
    memo_of: dict[int, str] = {}
    elec_of: dict[int, str] = {}
    for a in c["A"]:
        if a["memo_code"] == "X":
            continue
        why = ("AnthroPAC" if a["donor_committee_id"] == ANTHROPAC or "ANTHROPAC" in (a["name"] + a["donor_committee"]).upper()
               else "employer Anthropic" if a["entity"] == "IND" and WORD.search((a["employer"] + " | " + a.get("occupation", "")).upper())
               else "surname Amodei" if "AMODEI" in a["name"].upper() else "")
        if why:
            out.append(dict(kind=kind, committee_id=cid, committee=c["name"], why=why, date=a["date"], amount=a["amount"], name=a["name"], employer=a["employer"],
                            occupation=a["occupation"], city=a["city"], state=a["state"], line=a["line"], tran=a["tran"], file=a["file"], line_no=a["line_no"],
                            donor_committee_id=a["donor_committee_id"]))
            memo_of[id(out[-1])] = a.get("memo_text") or ""
            elec_of[id(out[-1])] = a.get("election") or ""
    # R200 (2026-11-30, rulings.tsv): a reattribution the committee reports (11 CFR 110.1(k), 104.8(d)(3)) is counted for the person it names:
    # the positive memo part filed with Anthropic as employer is added (dated by its own line), the negative part of an Anthropic-filed giver is
    # subtracted (the builder's apply_filings nets it against that giver's gift to this committee). Decided only in scripts/reattributions.py
    # (resolve); redesignations and joint-fundraising memos return nothing there. Unresolved pairs count as before (listed in its table).
    for r in ra.resolve(c["A"]):
        if r["kind"] not in ra.APPLIED:
            continue
        out.append(dict(kind=kind, committee_id=cid, committee=c["name"], why="employer Anthropic", date=r["date"], amount=r["amount"], name=r["name"], employer=r["employer"],
                        occupation=r["occupation"], city=r["city"], state=r["state"], line=r["line"], tran=r["tran"], file=r["file"], line_no=r["line_no"],
                        donor_committee_id="", reattribution=r["kind"], reattrib_paired_by=r["paired_by"]))
        memo_of[id(out[-1])] = r.get("memo_text") or ""
        elec_of[id(out[-1])] = r.get("election") or ""
    refunds = [b for b in c["B"] if b["line"].startswith(("SB20", "SB28")) and b["memo_code"] != "X"]
    cancelled = []
    for b in sorted(refunds, key=lambda b: b["date"]):
        # among the person's gifts of that amount, the one whose own line says it was refunded goes first (Pappas: Bills gave 3,500 three
        # times; the 2026-08-08 line's memo reads "Contribution Refunded or Reattribu..." and the refund is dated 2026-10-12; audit a1),
        # otherwise the earliest
        # audit a5 (Krishnamoorthi: Bills gave 3,500 for the primary and 1,500 + 2,000 for the general; the refund of 3,500 is filed for
        # the general, G2026): after the memo rule, a gift of the refund's own election designation goes before one of another election; and
        # where no gift of that election has the refund's amount but the person's gifts of that election add up to it, those are the gifts
        # refunded. Measured 2026-11-27: 12 of 36 refunded lines had been matched to the other election's gift (11 with a same-day,
        # same-amount twin, so no card figure moved; Bills's the one that did).
        be = b.get("election") or ""
        mine = [g for g in out if g["why"] != "AnthroPAC" and person(g["name"]) == person(b["payee"]) and g["date"] <= b["date"] and not g.get("refunded") and g["amount"] > 0]
        exact = [g for g in mine if abs(g["amount"] - b["amount"]) < 0.005]
        same_el = [g for g in mine if be and elec_of.get(id(g), "") == be]
        if (be and not any(re.search(r"REFUND", memo_of.get(id(g), ""), re.I) for g in exact) and not any(g in same_el for g in exact)
                and len(same_el) > 1 and abs(sum(g["amount"] for g in same_el) - b["amount"]) < 0.005):
            for g in same_el:
                g["refunded"] = b["date"]
                cancelled.append(g)
            continue
        for g in sorted(out, key=lambda g: (not re.search(r"REFUND", memo_of.get(id(g), ""), re.I), not (be and elec_of.get(id(g), "") == be), g["date"])):
            if g["why"] != "AnthroPAC" and person(g["name"]) == person(b["payee"]) and abs(g["amount"] - b["amount"]) < 0.005 and g["date"] <= b["date"] and not g.get("refunded"):
                g["refunded"] = b["date"]
                cancelled.append(g)
                break
        else:
            # a refund of part of a gift (Fong: 7,000 given 2026-06-28/29, 3,500 of each returned 2026-06-30; audit a2): no gift of
            # that amount exists, so the earliest larger gift by the same person, not later than the refund, is cut by it. Written as a
            # negative line, which the card builder nets against that person's gift (as for a filed negative receipt).
            g = next((g for g in sorted(out, key=lambda g: g["date"]) if g["why"] == "employer Anthropic" and person(g["name"]) == person(b["payee"])
                      and g["amount"] > b["amount"] + 0.005 and g["date"] <= b["date"] and not g.get("refunded")
                      and g["amount"] - sum(-q["amount"] for q in out if q.get("partial_of") == g["tran"]) >= b["amount"] - 0.005), None)
            if g is not None:
                out.append(dict(kind=kind, committee_id=cid, committee=c["name"], why=g["why"], date=b["date"], amount=-b["amount"], name=g["name"], employer=g["employer"],
                                occupation=g["occupation"], city=g["city"], state=g["state"], line=b["line"], tran=b["tran"], file=b["file"], line_no=b["line_no"],
                                donor_committee_id="", partial_of=g["tran"]))
    reps = sorted(c["reports"].values(), key=lambda r: r["to"])
    info = dict(cid=cid, name=c["name"], reports=len(reps), receipts=sum(r["receipts"] for r in reps), frm=reps[0]["frm"] if reps else "", to=reps[-1]["to"] if reps else "")
    return out, cancelled, info
