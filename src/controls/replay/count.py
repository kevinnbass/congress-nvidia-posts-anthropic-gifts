"""Run the saved member-committee, earmark and notice rules for one employer."""
from __future__ import annotations
import collections
import functools
import re
from datetime import date

from common import M
from replay_patterns import PATTERNS, REFERENCES
import fec_dossier as fd
import fec_member_money as fmm
import reattributions as ra
import person_aliases as pa

KEYS = ()
OWN = {}
assert fmm.WORD.pattern == REFERENCES["anthropic"].pattern, "reference employer pattern drifted"

_load = fd.load_committee
fd.load_committee = functools.lru_cache(maxsize=None)(_load)       # lines_for reads fd.load_committee: one parse per committee


def kinds(key: str) -> list[tuple[str, str]]:
    """= fec_member_money.money(): the committees and their kinds (campaign, own joint, leadership), shared joint committees excluded."""
    race = fd.RACES[key]
    camp = list(fd.campaign_ids(race))
    sur = re.sub(r"[^A-Z]", "", (race.get("member") or key).split()[-1].upper().replace("JR", "")) or key.upper()
    found = fmm.jfcs(key)
    shared_ids = set(race.get("shared_joint", []))
    joint = (set(race.get("joint", [])) | {j for j, n, _ in found if sur in re.sub(r"[^A-Z]", "", n.upper())}) - shared_ids
    return [(c, "campaign committee") for c in camp if c not in joint] + [(c, "joint fundraising committee") for c in sorted(joint)] \
        + [(c, "leadership PAC") for c in race.get("leadership", [])]


def zip5(z: str) -> str:
    return re.sub(r"\D", "", z or "")[:5]


def run(mode: str, conduits: list[dict], notices: list[dict], keys=KEYS, plants=(), clear_cache=True, prepared=None) -> dict:
    rx = PATTERNS[mode]
    fmm.WORD = rx
    ra.WORD = rx
    rows, info, memo_rows, broad = [], [], [], []
    for key in keys:
        ks = OWN.get(key) or kinds(key)
        mine = {c for c, _ in ks}
        member_lines = []
        for cid, kind in ks:
            for plant in plants:
                if plant["committee_id"] == cid:
                    c = fd.load_committee(cid)
                    if not any(a.get("tran") == plant["tran"] for a in c["A"]):
                        c["A"].append(dict(plant))
            c = fd.load_committee(cid)
            group = prepared[cid] if prepared is not None else None
            if group is None:
                ls, _, inf = fmm.lines_for(cid, kind)
                memo = c["A"]
                idx = {(a["file"], a["line_no"]): a for a in c["A"]}
                idx.update({("B", b["file"], b["line_no"]): b for b in c["B"]})
            else:
                ls, _, inf = group.direct(mode, cid, kind)
                memo = group.by_employer[mode]
                idx = group.index
            reports = c["reports"]
            last = max(reports.values(), key=lambda r: (r["to"], r["file"]), default={})
            info.append(dict(member=key, **inf, kind=kind, last=last, all_reports=list(reports.values())))
            used = {(l["file"], l["line_no"]) for l in ls}
            for l in ls:
                if l["why"] != "employer Anthropic":
                    continue
                a = idx.get((l["file"], l["line_no"])) or idx.get(("B", l["file"], l["line_no"])) or {}
                k = "refunded (not counted)" if l.get("refunded") else ("refund" if l["amount"] < 0 and l.get("partial_of") else
                                                                       "counted (reattribution)" if l.get("reattribution") else "counted")
                member_lines.append(dict(member=key, committee_id=cid, committee=l["committee"], committee_kind=kind, giver=l["name"], employer=l["employer"],
                                         occupation=l["occupation"], city=l["city"], state=l["state"], zip5=zip5(a.get("zip", "")), date=l["date"],
                                         amount=round(l["amount"], 2), election=a.get("election", ""), filing=l["file"], line_no=l["line_no"], tran=l["tran"],
                                         kind=k, source="committee report", note=(f"refunded {l['refunded']}" if l.get("refunded") else "")
                                         + (f"partial refund of tran {l['partial_of']}" if l.get("partial_of") else "")
                                         + (f"R200 {l['reattribution']} ({l.get('reattrib_paired_by', '')})" if l.get("reattribution") else "")))
            for a in memo:
                txt = (a["employer"] + " | " + a.get("occupation", "")).upper()
                if a["entity"] == "IND" and rx.search(txt) and a["memo_code"] == "X" and (a["file"], a["line_no"]) not in used:
                    memo_rows.append(dict(member=key, committee_id=cid, committee=c["name"], committee_kind=kind, giver=a["name"], employer=a["employer"],
                                          occupation=a["occupation"], city=a["city"], state=a["state"], zip5=zip5(a["zip"]), date=a["date"],
                                          amount=a["amount"], election=a["election"], filing=a["file"], line_no=a["line_no"], tran=a["tran"],
                                          kind="memo not counted", source="committee report", note="filed memo line"))
        # conduit earmarks to the member's own committees
        # a conduit's earmark and the committee's receipt of the same gift may carry dates a few days apart: matched within 3 days
        counted_sig = collections.defaultdict(list)      # (person, committee) -> [[date, amount, used]]
        for r in member_lines:
            if r["kind"].startswith("counted") or r["kind"] == "refunded (not counted)":
                counted_sig[(pa.key(r["giver"]), r["committee_id"])].append([r["date"], round(r["amount"], 2), False])

        def near(d1, d2, days=3):
            return abs((date.fromisoformat(d1) - date.fromisoformat(d2)).days) <= days if d1 and d2 else False
        own_donors = {}
        for e in conduits:
            if e["earmarked_for"] not in mine or e["entity"] != "IND" or e["date"] < "2025-01-01":
                continue
            txt = (e["employer"] + " | " + e["occupation"]).upper()
            if not rx.search(txt):
                continue
            sig = (pa.key(e["name"]), e["earmarked_for"])
            base = dict(member=key, committee_id=e["earmarked_for"], committee=dict(ks and [(c, fd.committee_name(c)) for c, _ in ks]).get(e["earmarked_for"], ""),
                        committee_kind=dict(ks)[e["earmarked_for"]], giver=e["name"], employer=e["employer"], occupation=e["occupation"], city=e["city"],
                        state=e["state"], zip5=zip5(e["zip"]), date=e["date"], amount=e["amount"], election=e["election"], filing=e["file"],
                        line_no=e["line_no"], tran=e["tran"], source=f"conduit {e['conduit']} ({e['conduit_id']}) earmark")
            # the committee may book one conduit gift as one line, or split it by election (a $7,000 earmark = $3,500 primary + $3,500 general)
            cand = [q for q in counted_sig.get(sig, []) if not q[2] and near(q[0], e["date"])]
            one = next((q for q in sorted(cand, key=lambda q: q[0] != e["date"]) if abs(q[1] - e["amount"]) < 0.005), None)
            hit = [one] if one else ([q for q in cand if q[0] == cand[0][0]] if cand and abs(sum(q[1] for q in cand if q[0] == cand[0][0]) - e["amount"]) < 0.005
                                     else (cand if cand and abs(sum(q[1] for q in cand) - e["amount"]) < 0.005 else []))
            if hit:
                for q in hit:
                    q[2] = True
                memo_rows.append(dict(base, kind="memo not counted", note="the same gift is counted from the committee's own report"))
                continue
            # does the committee itself report this gift (any employer)?
            recipient = e["earmarked_for"]
            if prepared is not None:
                own_donors[recipient] = prepared[recipient].donor_index
            if recipient not in own_donors:
                wanted = {pa.key(q["name"]) for q in conduits if q["earmarked_for"] == recipient and q["entity"] == "IND"}
                donor_index = collections.defaultdict(list)
                for a in fd.load_committee(recipient)["A"]:
                    if a["entity"] == "IND" and (person := pa.key(a["name"])) in wanted:
                        donor_index[person].append(a)
                own_donors[recipient] = donor_index
            own = [a for a in own_donors[recipient].get(sig[0], []) if near(a["date"], e["date"])]
            own = [a for a in own if abs(a["amount"] - e["amount"]) < 0.005] or (own if abs(sum(a["amount"] for a in own if a["memo_code"] != "X") - e["amount"]) < 0.005 else [])
            note = (f"employer conflict: the committee's own line {own[0]['file']}:{own[0]['line_no']} files employer '{own[0]['employer']}', "
                    f"occupation '{own[0]['occupation']}'" if own else "only the conduit itemizes it (the committee's reports do not list this gift)")
            rows_kind = "counted (conduit)"
            member_lines.append(dict(base, kind=rows_kind, note=note))
        # 48-hour notice lines no report covers yet (RULINGS_final6 (2): counted): a notice line dated after the committee's last report's
        # close, from a person whose employer or occupation matches, not already counted from a report or a conduit line
        last_to = {i["cid"]: i["to"] for i in info if i["member"] == key}
        seen_n = set()
        for n in notices:
            if n["committee_id"] not in mine or n["entity"] != "IND" or not rx.search((n["employer"] + " | " + n["occupation"]).upper()):
                continue
            k_ = (n["committee_id"], n["tran"], n["date"], n["amount"])
            if k_ in seen_n:          # the same notice line refiled
                continue
            seen_n.add(k_)
            lt = last_to.get(n["committee_id"], "")
            dup = any(r["committee_id"] == n["committee_id"] and pa.key(r["giver"]) == pa.key(n["name"]) and r["date"] == n["date"]
                      and abs(r["amount"] - n["amount"]) < 0.005 for r in member_lines if r["kind"].startswith("counted"))
            base = dict(member=key, committee_id=n["committee_id"], committee=fd.committee_name(n["committee_id"]), committee_kind=dict(ks)[n["committee_id"]],
                        giver=n["name"], employer=n["employer"], occupation=n["occupation"], city=n["city"], state=n["state"], zip5=zip5(n["zip"]),
                        date=n["date"], amount=n["amount"], election="", filing=n["file"], line_no=n["line_no"], tran=n["tran"], source="48-hour notice (Form 6)")
            if dup or (lt and n["date"] <= lt):
                memo_rows.append(dict(base, kind="memo not counted", note="notice inside a period a report covers" + (" (the report line is counted)" if dup else "")))
            else:
                member_lines.append(dict(base, kind="counted (notice)", note=f"dated after the committee's last report on file (covers to {lt}); no report holds it yet"))
        rows += member_lines
        if clear_cache:
            fd.load_committee.cache_clear()
    return dict(rows=rows, info=info, memo=memo_rows, broad=broad)




