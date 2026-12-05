"""Resolve the contribution reattributions recorded in the filings."""
import collections
import re

WORD = re.compile(r"\b(ANTHROPIC|ANTROPIC|ANTRHOPIC|ANTHROPICAI)\b")      # = fec_member_money.WORD (check() asserts it)

RE_REAT = re.compile(r"RE-?ATT?RIB|REATRIB|FROM SPOUSE|TO SPOUSE", re.I)

NEAR = 4

APPLIED = ("reattributed_in", "reattributed_out")

def _pid(name: str) -> str:
    import person_aliases as pa
    return pa.pid(name or "")

def anthropic_filed(a: dict) -> bool:
    return a.get("entity") == "IND" and bool(WORD.search(((a.get("employer") or "") + " | " + (a.get("occupation") or "")).upper()))

def _memo(a: dict) -> bool:
    return (a.get("memo_code") or "").strip().upper() == "X"

def _ind11(a: dict) -> bool:
    return (a.get("line") or "").startswith("SA11") and a.get("entity") == "IND"

def resolve(A: list[dict]) -> list[dict]:
    """THE rule. A = one committee's schedule A rows (fec_dossier.load_committee(cid)["A"]: file, line_no, line, tran, back_ref, entity,
    name, employer, occupation, date, amount, memo_code, memo_text, election). Returns one dict per part that touches an Anthropic-filed
    person: the source row's fields plus kind (reattributed_in | reattributed_out | unresolved), amount (signed, as counted), paired_by,
    counterpart. Redesignation parts and pairs touching no Anthropic-filed person return nothing."""
    out = []
    by_file = collections.defaultdict(list)
    for a in A:
        by_file[a["file"]].append(a)
    for fn, rows in by_file.items():
        rows = sorted(rows, key=lambda a: a["line_no"])
        pos_i = {id(a): i for i, a in enumerate(rows)}
        claimed: set[int] = set()
        okpos = lambda q: _memo(q) and _ind11(q) and q["amount"] > 0 and id(q) not in claimed      # noqa: E731
        by_ref = collections.defaultdict(list)
        for q in rows:
            if q.get("back_ref") and _memo(q) and q["amount"] > 0:
                by_ref[q["back_ref"]].append(q)
        negs = [a for a in rows if _memo(a) and _ind11(a) and a["amount"] < 0]
        for n in negs:
            want = -n["amount"]
            parts, how = [], ""
            if n.get("tran"):
                br = [q for q in by_ref.get(n["tran"], []) if okpos(q)]
                if br and abs(sum(q["amount"] for q in br) - want) < 0.005:
                    parts, how = br, "back_ref"
            if not parts:
                i0 = pos_i[id(n)]
                near = sorted((rows[j] for j in range(max(0, i0 - NEAR), min(len(rows), i0 + NEAR + 1))
                               if j != i0 and okpos(rows[j]) and rows[j]["date"] == n["date"]), key=lambda q: abs(pos_i[id(q)] - i0))
                tot, take = 0.0, []
                for q in near:
                    if tot + q["amount"] <= want + 0.005:
                        take.append(q)
                        tot += q["amount"]
                    if abs(tot - want) < 0.005:
                        break
                if take and abs(tot - want) < 0.005:
                    parts, how = take, "adjacent, same date"
            if not parts:
                if anthropic_filed(n):
                    out.append(dict(n, kind="unresolved", paired_by="", counterpart="no positive memo parts adding up to it (by back reference or adjacent, same date)"))
                continue
            claimed |= {id(q) for q in parts}
            me = _pid(n["name"])
            other = [q for q in parts if _pid(q["name"]) != me]          # same person: a redesignation part, unchanged
            if not other:
                continue
            desc = lambda qs: "; ".join(f"{q['name']} {q['amount']:.2f} {q.get('election', '')} emp={q.get('employer', '')} tran={q.get('tran', '')}" for q in qs)[:400]
            if anthropic_filed(n):
                out.append(dict(n, kind="reattributed_out", amount=-round(sum(q["amount"] for q in other), 2), paired_by=how, counterpart=desc(other)))
            for q in other:
                if anthropic_filed(q):
                    out.append(dict(q, kind="reattributed_in", amount=q["amount"], paired_by=how, counterpart=desc([n])))
        # a positive Anthropic-filed memo line that says it was reattributed, with no negative part found in its filing
        for q in rows:
            if id(q) not in claimed and _memo(q) and _ind11(q) and q["amount"] > 0 and anthropic_filed(q) and RE_REAT.search(q.get("memo_text") or ""):
                out.append(dict(q, kind="unresolved", paired_by="", counterpart="memo text says reattributed; no negative part found in the filing"))
    return out
