#!/usr/bin/env python3
"""Write LIMITS.md from build/LIMITS.template.md, filling item 1's figures as first filed and by the newest reports, item 2's
bills and item 5's dates, the shares of the gifts to the Banks Victory Fund and the Nvidia PAC's reports from the held tables (nothing typed).

    python3 -I -B build/make_limits.py

{FF.*}           item 1: the employees' line as first filed and by the committees' newest reports, the two groups of the
                 twelve lines read in both versions, their dates and four file numbers: build/make_record.py first_filed(),
                 from record/banks_lines_read.tsv and record/banks_lines_by_rule.tsv
{CUT.*}          a date of record/cutoffs_stated.tsv (the keeper's table of five dates)
{NVPAC.*}        the Nvidia PAC's report files and their coverage: record/pac_reports.tsv
{JFC.*}          item 5: the gifts to the Banks Victory Fund, the share that reached the senator's own two committees and the
                 share that reached the NRSC, and the number of gifts: build/make_record.py victory_fund(), from
                 record/banks_victory_fund_shares.tsv
{BILLS.reads}    the reports read for each company        record/bills_named_counts.tsv, column reports_read
{BILLS.pairs}    each bill's short title beside its number, Anthropic's count then Nvidia's (by_senate_or_house_number)
                 record/bills_named.tsv (short_title) and record/bills_named_counts.tsv
{BILLS.titles}   the two short titles of the bills the senator names in row S.B1 (LH9-B1), each found in that row's words
{BILLS.sponsor}  for each bill whose sponsor_id equals the bioguide id of record/member_banks.tsv, that the table gives the
                 senator as its sponsor; where the member row carries no bioguide id, a sentence that says so
"""
import csv, importlib.util, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
NAMED_IN_B1 = ["S. 4456", "S. 3150"]     # the order of the senator's words: "my AI Overwatch, the GAIN AI bill"


def tsv(path):
    return list(csv.DictReader(Path(path).open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9$%' ]+", " ", s.upper().replace("’", "'"))).strip()


def title_words(title):
    """A short title less its closing "Act" and year: the words a speaker would use for the bill."""
    return re.sub(r"\s+Act(\s+of\s+\d{4})?$", "", title)


def parts():
    counts = tsv(REC / "bills_named_counts.tsv")
    names = {r["bill"]: r for r in tsv(REC / "bills_named.tsv")}
    member = tsv(REC / "member_banks.tsv")[0]
    b1 = next(r for r in tsv(REC / "sound_reading_of_record_3_lh9.tsv") if r["id"] == "LH9-B1")["as_heard"]
    cnt = {(r["client"], r["bill"]): r["by_senate_or_house_number"] for r in counts}
    bills = []
    for r in counts:
        if r["bill"] not in bills: bills.append(r["bill"])
    assert set(bills) == set(names), "the two tables do not hold the same bills"
    rd = {r["client"]: r["reports_read"] for r in counts}
    reads = f"{rd['Anthropic']} reports read for Anthropic, {rd['Nvidia']} for Nvidia"
    pairs = "; ".join(f"the {names[b]['short_title']} ({b}), {cnt[('Anthropic', b)]} and {cnt[('Nvidia', b)]}" for b in bills)
    for b in NAMED_IN_B1:
        assert norm(title_words(names[b]["short_title"])) in norm(b1), f"the senator's line does not name {b} by its title"
    i1 = b1.index("my AI Overwatch"); i2 = b1.index("GAIN AI bill") + len("GAIN AI bill")
    titles = ("The table's short titles " + " and ".join(f"\"{names[b]['short_title']}\" ({b})" for b in NAMED_IN_B1)
              + f" are the two bills the senator names in the line as heard (\"{b1[i1:i2]}\": row S.B1), by their titles.")
    bio = (member.get("bioguide") or "").strip()
    if not bio:
        sponsor = ("The member row held here (`record/member_banks.tsv`) carries no bioguide id, so this entry does not set the "
                   "table's sponsor ids beside the senator.")
    else:
        same = [b for b in bills if names[b]["sponsor_id"] == bio]
        sponsor = " ".join(f"For the {names[b]['short_title']} ({b}) the table gives the senator as its sponsor." for b in same)
    return {"BILLS.reads": reads, "BILLS.pairs": pairs, "BILLS.titles": titles, "BILLS.sponsor": sponsor}


def record_module():
    sp = importlib.util.spec_from_file_location("make_record", HERE / "build" / "make_record.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def first_filed_parts():
    """Item 1's figures, the four file numbers and the dates, and item 5's dates and the Nvidia PAC's two reports."""
    mk = record_module()
    ff = mk.first_filed()
    money = lambda c: f"${c // 100:,}.{c % 100:02d}"
    P = {"FF.first": money(ff["all_cents"]), "FF.first_lines": str(ff["all_lines"]), "FF.read": money(ff["read_cents"]), "FF.read_lines": str(ff["read_lines"]),
         "FF.newest": money(ff["newest_cents"]), "FF.newest_lines": str(ff["newest_lines"])}
    for g in ff["groups"]:
        k = "bfs" if g["name"] == "Banks for Senate" else "bvf"
        P.update({f"FF.{k}": money(g["cents"]), f"FF.{k}_lines": str(g["lines"]), f"FF.{k}_from": g["from"], f"FF.{k}_to": g["to"],
                  f"FF.{k}_first": g["first_file"], f"FF.{k}_amended": g["amended_file"], f"FF.{k}_name": g["name"]})
    P.update({k: r["date"] for k, r in mk.cutoffs().items()})
    vf = mk.victory_fund()
    P.update({"JFC.all": money(vf["all_cents"]), "JFC.own": money(vf["own_cents"]), "JFC.nrsc": money(vf["party_cents"]),
              "JFC.gifts": {1: "one", 2: "two", 3: "three", 4: "four"}[vf["gifts"]]})
    nv = mk.pac_reports("nvidia")
    P.update({"NVPAC.files": " and ".join(r["file_number"] for r in nv), "NVPAC.from": mk.day(nv[0]["coverage_from"]), "NVPAC.through": mk.day(nv[-1]["coverage_through"])})
    return P


def render():
    t = (HERE / "build" / "LIMITS.template.md").read_text(encoding="utf-8")
    P = parts()
    P.update(first_filed_parts())
    return re.sub(r"\{((?:BILLS|FF|CUT|NVPAC|JFC)\.[a-z_]+)\}", lambda m: P[m.group(1)], t)


def main():
    (HERE / "LIMITS.md").write_text(render(), encoding="utf-8")
    print("make_limits: LIMITS.md written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
