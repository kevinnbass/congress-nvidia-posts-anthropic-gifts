"""Read saved committee filings and local report metadata."""
import collections
import json
import re
from pathlib import Path

from common import M

FIL = M / "filings"
RAW = M / "raw"
RACES = json.loads((M / "races.json").read_text())

def campaign_ids(race: dict) -> tuple[str, ...]:
    return (race["campaign"],) if isinstance(race["campaign"], str) else tuple(race["campaign"])

def api_pages(tag: str) -> list[dict]:
    out = []
    for p in sorted(RAW.glob(f"{tag}-p*.json")):
        out += json.loads(p.read_text(encoding="utf-8")).get("results", [])
    return out

def iso(d: str) -> str:
    return f"{d[:4]}-{d[4:6]}-{d[6:8]}" if re.fullmatch(r"\d{8}", d or "") else ""

def num(x) -> float:
    try:
        return float(x or 0)
    except (TypeError, ValueError):
        return 0.0

def g(x: list[str], i: int) -> str:
    return x[i].strip().strip('"').strip() if len(x) > i else ""       # some filers wrap every field in quotes

def person(x: list[str], i: int) -> str:
    """Organisation name at i, else LAST, FIRST at i+1, i+2."""
    return g(x, i) or ", ".join(v for v in (g(x, i + 1), " ".join(v for v in (g(x, i + 2), g(x, i + 3)) if v)) if v)

def numbered(p: Path) -> tuple[str, list[tuple[int, list[str]]]]:
    """The form of a filing and its lines with their line numbers in the file (1 is the header)."""
    out = []
    for n, ln in enumerate(p.read_text(encoding="latin-1").split("\n"), 1):
        if ln.strip():
            x = ln.rstrip("\r").split("\x1c")
            x[0] = x[0].strip('"')
            out.append((n, x))
    return (out[1][1][0] if len(out) > 1 else ""), out

RANK = {"paid, in a report": 0, "run, not yet paid at the last report": 1, "notice after the last report": 2,
        "notice for an ad paid after the last report's close": 2, "notice for an ad owed at the last report's close": 2}

def tail(tran: str) -> str:
    m = re.search(r"(\d+)$", tran or "")
    return m.group(1) if m else ""

def alike(e: dict) -> tuple:
    return (round(e["amount"] * 100), e["payee"].casefold(), e["candidate_last"], e["support_oppose"], e["run_date"])

def mark_repeats(E: list[dict]) -> tuple[list[dict], list[dict], list[dict]]:
    """Count one expenditure once (rules in the module text). Returns the repeats left out, the look-alike pairs kept, and memo lines never answered."""
    rank = {id(e): RANK[e["basis"]] for e in E if e["counted"]}
    was = {id(e): e["basis"] for e in E}
    kept, repeats, suspects = collections.defaultdict(list), [], []

    def pair(a: dict, b: dict, why: str) -> dict:
        return dict(committee_id=b["committee_id"], committee=b["committee"], amount=b["amount"], candidate_last=b["candidate_last"], support_oppose=b["support_oppose"],
                    payee=b["payee"], office=b["office"], district=b["district"], cand_state=b["cand_state"], why=why,
                    file=b["file"], line_no=b["line_no"], filing=b["filing"], basis_before=was[id(b)], tran=b["tran"], run_date=b["run_date"], paid_date=b["paid_date"], purpose=b["purpose"],
                    other_file=a["file"], other_line_no=a["line_no"], other_filing=a["filing"], other_basis=was[id(a)], other_tran=a["tran"], other_run_date=a["run_date"],
                    other_paid_date=a["paid_date"], other_purpose=a["purpose"])

    for e in sorted((e for e in E if e["counted"]), key=lambda e: (rank[id(e)], -e["file"], e["line_no"])):
        if not e["tran"] or not e["run_date"]:
            continue
        k = (e["tran"],) + alike(e)
        prior = None
        for p in kept[k]:
            if p["file"] == e["file"]:
                continue
            ra, rb = rank[id(p)], rank[id(e)]
            if p["paid_date"] == e["paid_date"] or {ra, rb} == {0, 1} or (ra == 0 and rb == 2 and not e["paid_date"]):
                prior = p
                break
        if prior is None:
            if kept[k]:
                suspects.append(pair(kept[k][0], e, "same transaction id, amount, payee, candidate, side and run date, but not proven one expenditure (same filing, or payment dates differ)"))
            kept[k].append(e)
        else:
            repeats.append(pair(prior, e, "same expenditure: transaction id, amount, payee, candidate, side and run date agree"))
            e["counted"], e["basis"] = 0, f"same expenditure as file {prior['file']} line {prior['line_no']} ({was[id(prior)]})"
    # a notice after the last report for an ad the reports already hold (paid, or owed, before it ran), numbered PDT.E.44 there and BE44 here
    loose = collections.defaultdict(list)
    for e in E:
        if e["counted"] and rank[id(e)] < 2:
            loose[alike(e)[:1] + alike(e)[2:4]].append(e)                # amount, candidate, side
    used = set()
    for e in sorted((e for e in E if e["counted"] and rank[id(e)] == 2), key=lambda e: (e["file"], e["line_no"])):
        cands = [p for p in loose[alike(e)[:1] + alike(e)[2:4]] if id(p) not in used]
        strict = [p for p in cands if p["payee"].casefold() == e["payee"].casefold()
                  and ((tail(p["tran"]) and tail(p["tran"]) == tail(e["tran"])) or (e["paid_date"] and p["paid_date"] == e["paid_date"]))]
        strict.sort(key=lambda p: (p["run_date"] != e["run_date"], rank[id(p)]))
        if strict:
            prior = strict[0]
            used.add(id(prior))
            repeats.append(pair(prior, e, "same expenditure, already in a report: amount, payee, candidate and side agree, and so does the transaction number or the payment date"
                                + ("" if prior["run_date"] == e["run_date"] else " (the run dates differ)")))
            e["counted"], e["basis"] = 0, f"same expenditure as file {prior['file']} line {prior['line_no']} ({was[id(prior)]})"
        else:
            near = [p for p in cands if p["payee"].casefold() == e["payee"].casefold() or p["run_date"] == e["run_date"]]
            if near:
                suspects.append(pair(near[0], e, "a report line has the same amount, candidate and side and the same payee or run date, but neither the transaction number nor the payment date agrees"))
    # look-alikes under another transaction id, in another filing: kept, listed for reading
    by = collections.defaultdict(list)
    for e in E:
        if e["counted"] and e["run_date"]:
            by[alike(e)].append(e)
    for rows in by.values():
        rows.sort(key=lambda e: (rank[id(e)], -e["file"], e["line_no"]))
        for b in rows[1:]:
            a = rows[0]
            if b["file"] != a["file"] and b["tran"] != a["tran"] and rank[id(a)] == rank[id(b)] == 2:
                suspects.append(pair(a, b, "same amount, payee, candidate, side and run date under another transaction id in another filing"))
    # memo lines of earlier reports (the ad ran, the bill was unpaid) that no paid line in any report answers, nor a memo line the last report still carries
    # The second recount found that the Alice B. Toklas club's BE34, $253.75, is a memo line
    # in both reports and was being added a second time from the debt schedule.
    paid = [e for e in E if e["filing"] == "periodic report" and (e["memo_code"] != "X" or e["counted"])]
    answered = {e["tran"] for e in paid} | {e["back_ref"] for e in paid if e["back_ref"]}
    paid_alike = {alike(e)[:1] + alike(e)[2:] for e in paid}
    open_memos = [e for e in E if e["filing"] == "periodic report" and e["memo_code"] == "X" and not e["back_ref"] and not e["counted"]
                  and was[id(e)].startswith("memo line (counted") and e["tran"] not in answered and alike(e)[:1] + alike(e)[2:] not in paid_alike]
    return repeats, suspects, open_memos

def still_owed(open_memos: list[dict], debts: list[dict], last_file: int) -> tuple[list[dict], list[dict]]:
    """Memo lines of earlier reports answered by a debt line of the last report: the balance at its close, as lines of their own."""
    lines, rest, used = [], [], set()
    for m in sorted(open_memos, key=lambda e: (e["file"], e["line_no"])):
        ds = [d for d in debts if id(d) not in used and d["close"] > 0 and round(d["begin"] * 100) == round(m["amount"] * 100)
              and d["creditor"].casefold() == m["payee"].casefold()]
        ds.sort(key=lambda d: m["candidate_last"] not in d["purpose"].upper())  # Prefer a debt whose purpose names the candidate.
        d = ds[0] if ds else None
        if d is None:
            rest.append(m)
            continue
        used.add(id(d))
        lines.append(dict(m, file=last_file, form=d["form"], covers_from=d["covers_from"], covers_to=d["covers_to"], line_no=d["line_no"], tran=d["tran"], amount=d["close"], memo_code="",
                          memo_text=f"debt line: opened the period at {d['begin']:.2f}, paid {d['paid']:.2f}, owed at close {d['close']:.2f}; the ad is memo line {m['line_no']} ({m['tran']}) of file {m['file']}",
                          counted=1, basis="run, still owed at the last report"))
    return lines, rest

def committee_name(cid: str) -> str:
    info = api_pages(f"{cid}-info")
    if info:
        return info[0]["name"]
    reps = api_pages(f"{cid}-reports")
    return (reps[0].get("committee_name") if reps else "") or cid

def reports_of(cid: str) -> dict[int, dict]:
    out = {}
    for r in api_pages(f"{cid}-reports"):
        if r.get("most_recent") and r.get("file_number"):
            out[int(r["file_number"])] = dict(
                cid=cid, file=int(r["file_number"]), form=r.get("report_form") or "", kind=r.get("report_type_full") or r.get("report_type") or "",
                frm=str(r.get("coverage_start_date"))[:10], to=str(r.get("coverage_end_date"))[:10], filed=str(r.get("receipt_date"))[:10],
                receipts=num(r.get("total_receipts_period")), spent=num(r.get("total_disbursements_period")),
                ads=num(r.get("independent_expenditures_period")), cash=num(r.get("cash_on_hand_end_period")), debts=num(r.get("debts_owed_by_committee")),
                itemized_ind=num(r.get("individual_itemized_contributions_period")), unitemized_ind=num(r.get("individual_unitemized_contributions_period")))
    return out

def load_committee(cid: str) -> dict:
    """All lines of one committee, as filed: receipts, payments, ad lines, with what each file is."""
    name = committee_name(cid)
    reps = reports_of(cid)
    last_to = max((r["to"] for r in reps.values()), default="")
    last_file = max((r["file"] for r in reps.values() if r["to"] == last_to), default=0)
    A, B, E, D = [], [], [], []
    for p in sorted((FIL / cid).glob("*.fec")):
        fn = int(p.stem)
        form, lines = numbered(p)
        rep = reps.get(fn)
        kind = "report" if rep else "notice"
        base = dict(committee_id=cid, committee=name, file=fn, form=form, filing="periodic report" if rep else "24/48-hour notice",
                    covers_from=rep["frm"] if rep else "", covers_to=rep["to"] if rep else "")
        for n, x in lines:
            base["line_no"] = n
            t = x[0]
            if t.startswith("SA") and kind == "report":
                A.append(dict(base, line=t, tran=g(x, 2), back_ref=g(x, 3), entity=g(x, 5), name=person(x, 6), city=g(x, 14), state=g(x, 15), zip=g(x, 16),
                              employer=g(x, 23), occupation=g(x, 24), date=iso(g(x, 19)), amount=num(g(x, 20)), aggregate=num(g(x, 21)), purpose=g(x, 22),
                              donor_committee_id=g(x, 25), donor_committee=g(x, 26), memo_code=g(x, 42), memo_text=g(x, 43), election=g(x, 17)))
            elif t.startswith("SB") and kind == "report":
                B.append(dict(base, line=t, tran=g(x, 2), back_ref=g(x, 3), entity=g(x, 5), payee=person(x, 6), city=g(x, 14), state=g(x, 15),
                              date=iso(g(x, 19)), amount=num(g(x, 20)), purpose=g(x, 22), category=g(x, 23), to_committee_id=g(x, 24), to_committee=g(x, 25),
                              to_candidate_id=g(x, 26), to_candidate=", ".join(v for v in (g(x, 27), g(x, 28)) if v), memo_code=g(x, 41), memo_text=g(x, 42), election=g(x, 17)))
            elif t.startswith("SD") and fn == last_file:
                D.append(dict(form=form, covers_from=rep["frm"], covers_to=rep["to"], line_no=n, tran=g(x, 2), creditor=person(x, 4), purpose=g(x, 15),
                              begin=num(g(x, 16)), incurred=num(g(x, 17)), paid=num(g(x, 18)), close=num(g(x, 19))))
            elif t.startswith("SE"):
                E.append(dict(base, tran=g(x, 2), back_ref=g(x, 3), payee=person(x, 6), run_date=iso(g(x, 19)), amount=num(g(x, 20)), paid_date=iso(g(x, 21)),
                              purpose=g(x, 23), support_oppose=g(x, 26), candidate_committee_or_id=g(x, 27) or g(x, 25), candidate_last=g(x, 28).upper(),
                              candidate_first=g(x, 29), office=g(x, 33), district=g(x, 34).lstrip("0"), cand_state=g(x, 35), election=g(x, 17),
                              memo_code=g(x, 42), memo_text=g(x, 43)))
    for e in E:
        day = e["run_date"] or e["paid_date"]
        if e["filing"] == "periodic report":
            if e["memo_code"] != "X":
                e["counted"], e["basis"] = 1, "paid, in a report"
            elif e["file"] == last_file and not e["back_ref"]:
                e["counted"], e["basis"] = 1, "run, not yet paid at the last report"
            else:
                e["counted"], e["basis"] = 0, "memo line (counted where it is paid, or a split's child)"
        elif day > last_to:
            e["counted"], e["basis"] = 1, "notice after the last report"
        else:
            e["counted"], e["basis"] = 0, "notice inside a period a report covers"
    # Memo lines in the last report can break down a paid line in the same report. They sum to it to the cent.
    lastm = collections.defaultdict(list)
    for e in E:
        if e["file"] == last_file and e["counted"] and e["basis"].startswith("run, not yet paid"):
            lastm[(e["candidate_last"], e["support_oppose"])].append(e)
    for (cand, side), ms in lastm.items():
        paid_here = [e for e in E if e["file"] == last_file and e["memo_code"] != "X" and e["candidate_last"] == cand and e["support_oppose"] == side]
        groups = collections.defaultdict(list)
        for m in ms:
            groups[m["memo_text"]].append(m)
        for grp in list(groups.values()) + [ms]:
            if len(grp) < 2 or not all(m["counted"] for m in grp):
                continue
            hit = next((e for e in paid_here if round(e["amount"] * 100) == round(sum(m["amount"] for m in grp) * 100)), None)
            if hit:
                for m in grp:
                    m["counted"], m["basis"] = 0, f"memo line: with {len(grp) - 1} others it breaks down the paid line {hit['line_no']} of this report (they sum to it)"
    # notices dated inside a covered period that the reports cannot hold yet, or hold only as a debt
    held = collections.Counter((round(e["amount"] * 100), e["candidate_last"], e["support_oppose"]) for e in E if e["filing"] == "periodic report")
    seen_n, used_d = collections.Counter(), set()
    for e in sorted(E, key=lambda e: (-e["file"], e["line_no"])):
        if not e.get("basis", "").startswith("notice inside"):
            continue
        k = (round(e["amount"] * 100), e["candidate_last"], e["support_oppose"])
        if seen_n[k] < held[k]:              # a report line of that amount, candidate and side answers it
            seen_n[k] += 1
            continue
        if e["paid_date"] and e["paid_date"] > last_to:
            e["counted"], e["basis"] = 1, "notice for an ad paid after the last report's close"
            continue
        d = None if e["paid_date"] else next((d for d in D if id(d) not in used_d and round(d["incurred"] * 100) == k[0] and d["creditor"].casefold() == e["payee"].casefold()), None)
        if d:
            used_d.add(id(d))
            e["counted"], e["basis"] = 1, "notice for an ad owed at the last report's close"
            e["memo_text"] = (e["memo_text"] + " | " if e["memo_text"] else "") + f"debt line {d['line_no']} of file {last_file}: newly incurred {d['incurred']:.2f}, owed at close {d['close']:.2f}"
        else:
            e["unanswered"] = 1
    repeats, suspects, open_memos = mark_repeats(E)
    owed, open_memos = still_owed(open_memos, D, last_file)
    E += owed
    return dict(cid=cid, name=name, reports=reps, last_to=last_to, A=A, B=B, E=E, D=D, repeats=repeats, suspects=suspects, open_memos=open_memos)
