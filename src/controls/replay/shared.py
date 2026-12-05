"""Count the member's reported share of a shared JFC gift under the cards' G47 rule."""
import collections
import re
import zipfile
from datetime import date, timedelta

from common import ARCHIVE as B
from count import M, PATTERNS, fd, pa
from replay_patterns import matches


def fields(row, predicate):
    with zipfile.ZipFile(B / f"{row['day']}.zip") as z, z.open(row["member"]) as f:
        for line_no, line in enumerate(f, 1):
            if predicate(line.lstrip(b'"')):
                fields = line.decode("latin-1").rstrip("\r\n").split("\x1c")
                fields[0] = fields[0].strip('"')
                yield line_no, fields


def designations():
    master = sorted((M / "bulk").glob("cm26-*.zip"))[-1]
    with zipfile.ZipFile(master) as z, z.open(z.namelist()[0]) as f:
        rows = [raw.decode("latin-1").rstrip("\r\n").split("|") for raw in f]
    return {r[0]: r[1] for r in rows if r[8] == "J"}


def letters(s):
    return re.sub(r"[^A-Z]", "", s.upper())


def member_memos(data, index, jfc):
    by_file = collections.defaultdict(lambda: collections.defaultdict(list))
    own = data["own"]
    for mode, result in data["res"].items():
        for r in result["memo"]:
            if (r["source"] == "committee report" and r["date"] >= "2025-01-01" and r["amount"] > 0
                    and r["committee_kind"] != "joint fundraising committee"):
                by_file[str(r["filing"])][int(r["line_no"])].append((mode, r))
    out = []
    for fn, ok in by_file.items():
        if fn not in index:
            continue
        forms = dict(fields(index[fn], lambda line: line.startswith(b"SA12")))
        parents = {fd.g(x, 2): x for x in forms.values() if fd.g(x, 5) != "IND" and fd.g(x, 42) != "X"}
        for number, labelled in ok.items():
            if number not in forms:
                continue
            x = forms[number]
            parent = parents.get(fd.g(x, 3), [])
            text = fd.g(x, 43) + " " + fd.g(x, 22)
            cid = fd.g(parent, 25)
            if cid not in jfc:
                cid = next((c for c in re.findall(r"C\d{8}", text) if c in jfc), "")
            if not cid:
                name_text = letters(text) + "|" + letters(fd.g(parent, 26))
                names = [c for c, name in jfc.items() if len(letters(name)) >= 8 and letters(name) in name_text]
                cid = names[0] if len(names) == 1 else ""
            for mode, r in labelled:
                if cid and cid not in own[r["member"]]:
                    out.append((mode, cid, r))
    return out


def count_shared(data, index):
    jfc = designations()
    candidates = member_memos(data, index, jfc)
    need_by_cid = collections.defaultdict(set)
    donors = set()
    for mode, cid, row in candidates:
        need_by_cid[cid].add(mode)
        donors.add((mode, cid, pa.key(row["giver"])))
    need = set(need_by_cid)
    reports = latest(r for r in index.values() if r["filer_id"] in need and r["base_form"] in ("F3", "F3X"))
    gross = collections.defaultdict(list)
    for report in reports:
        for n, x in fields(report, lambda line: line.startswith(b"SA11")):
            if fd.g(x, 5) != "IND" or fd.g(x, 42) == "X":
                continue
            for mode in matches(fd.g(x, 23), fd.g(x, 24)):
                if mode in need_by_cid[report["filer_id"]]:
                    k = (mode, report["filer_id"], pa.key(fd.person(x, 6)))
                    if k in donors:
                        gross[k].append((fd.iso(fd.g(x, 19)), fd.num(fd.g(x, 20)), f"{report['file_number']}:{n}"))
    out = collections.defaultdict(list)
    accepted = collections.defaultdict(list)
    for mode, cid, r in candidates:
        who = pa.key(r["giver"])
        donor = gross[(mode, cid, who)]
        if not donor:
            continue
        first_gift = min(d for d, _, _ in donor)
        if date.fromisoformat(r["date"]) + timedelta(days=60) < date.fromisoformat(first_gift):
            continue
        accepted[(mode, cid, who)].append(r)
        out[mode].append(dict(r, kind="counted (shared allocation)", source="committee shared JFC allocation",
                              shared_id=cid, gift_group=f"share:{r['member']}:{cid}:{who}", gross_pointers=";".join(p for _, _, p in donor),
                              note=f"Reported share of the donor's gross gift to {jfc[cid]} ({cid})"))
    over = {k: round(sum(r["amount"] for r in rs) - sum(a for _, a, _ in gross[k]), 2)
            for k, rs in accepted.items() if sum(r["amount"] for r in rs) > sum(a for _, a, _ in gross[k]) + 0.005}
    return out, reports, len(candidates), over
