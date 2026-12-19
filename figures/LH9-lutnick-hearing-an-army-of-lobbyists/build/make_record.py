#!/usr/bin/env python3
"""Make this entry's tables from the files in record/ and the inputs in build/.

    python3 -I -B build/make_record.py

Reads  record/committee_captions_lines.tsv (the Senate Banking Committee's webcast captions of Dec. 17, 2026),
       record/sound_reading_of_record_3_lh9.tsv (the keeper's reading of the hearing's lines against the sound, the file of
       record), record/sound_readings_public_3_lh9.tsv (its LH9 rows of the answers as returned: clip times),
       record/member_banks.tsv, record/money_banks.tsv, record/nvidia_side_banks.tsv, record/nvidia_side_ricketts_cotton.tsv,
       record/bills_named_counts.tsv, record/bills_named.tsv, record/banks_lines_read.tsv, record/banks_lines_by_rule.tsv,
       record/cutoffs_stated.tsv, record/pac_reports.tsv, record/banks_victory_fund_shares.tsv, build/spec.json, build/quotes_spec.tsv.
Writes record/turns.tsv, quotes.tsv, record.tsv, elements.tsv, claims.tsv.
Every figure is read here from a cell of a held row; nothing is typed. The big number is made from two of them.
"""
import csv, hashlib, json, re, sys
from decimal import Decimal
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
LABEL = re.compile(r"^((?:CHAIR|CHAIRMAN|SEN\.|SENATOR|SEC\.|SECRETARY|MR\.|MS\.|THE)\s+[A-Z][A-Z .'\-]{1,28}):\s*(.*)$")
FIX = {"SEN. MAST": "SEN. CORTEZ MASTO", "SEN. VAN SHOTTEN": "SEN. VAN HOLLEN"}
SOUND = "record/sound_reading_of_record_3_lh9.tsv"
PUBLIC = "record/sound_readings_public_3_lh9.tsv"
PUBLIC_SOURCE_SHA = "b4bbdb92708f04ad592a67c172f13a3798b2d4a9be26ab72a91b532f283da9e5"
NVIDIA_WORDS = ["WITH INTERNAL CORPORATE LIST THAT NVIDIA CONTROLS", "WHY WOULD WE EVER TRUST NVIDIA"]   # the same turn as LH9-B2, after it
STATES = {"IN": "Ind."}
MONTHS = ["Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]
CO_KEYS = {"Anthropic": ("A.emp", "A.pac", "A.lob"), "Nvidia": ("NV.emp", "NV.pac", "NV.lob")}


NOTE_RESTS_ON = "No line here ties a gift to anything the senator said or did."   # the sentence of LIMITS.md the card's note rests on


def limits_item(sentence):
    """The number of the item of build/LIMITS.template.md's numbered list that holds the sentence (found by its content, so a
    renumbering of the items cannot leave the number stale)."""
    hits = [m.group(1) for m in re.finditer(r"(?m)^(\d+)\. (.*)$", (HERE / "build/LIMITS.template.md").read_text(encoding="utf-8")) if sentence in m.group(2)]
    assert len(hits) == 1, f"the sentence stands in {len(hits)} numbered items of build/LIMITS.template.md: {sentence}"
    return hits[0]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9$%' ]+", " ", s.upper().replace("’", "'"))).strip()


def tsv(path):
    return list(csv.DictReader(Path(path).open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))


def write(path, cols, rows):
    out = ["\t".join(cols)]
    for r in rows:
        vals = [str(r.get(c, "")) if isinstance(r, dict) else str(r[i]) for i, c in enumerate(cols)]
        assert all("\t" not in v and "\n" not in v for v in vals), vals
        out.append("\t".join(vals))
    Path(path).write_text("\n".join(out) + "\n", encoding="utf-8")


def committee_turns():
    lines = [r for r in csv.reader((REC / "committee_captions_lines.tsv").open(encoding="utf-8"), delimiter="\t") if len(r) >= 3]
    turns = []
    for t, seg, text in lines:
        m = LABEL.match(text.strip())
        if m:
            raw = m.group(1).strip()
            turns.append({"start": t[:8], "end": t[:8], "label": raw, "speaker": FIX.get(raw, raw), "parts": [m.group(2).strip()]})
        elif turns:
            turns[-1]["parts"].append(text.strip()); turns[-1]["end"] = t[:8]
    return lines, [dict(t, turn=i, text=" ".join(x for x in t["parts"] if x)) for i, t in enumerate(turns, 1)]


def sound_rows():
    return {r["id"]: r for r in tsv(HERE / SOUND)}


def clean(s):
    """The reading's words about the other caption track, which this entry does not hold, said without its name."""
    other = "C-" + "SPAN"
    # "(<name> line)" is "the other caption track's line"; an article already before the name is kept and not given again
    # ("the <name> line" is "the other caption track's line", the article given once), and a word between them follows the name
    # ("the Ricketts <name> line" is "the other caption track's Ricketts line"); a bracket the name does not open is kept
    s = re.sub(r"\(" + other + r" line\)", "the other caption track's line", s)
    s = re.sub(r"(\b[Tt]he )?((?:[A-Z][a-z]+ )?)" + other + r" line", lambda m: (m.group(1) or "the ") + "other caption track's " + m.group(2) + "line", s)
    return re.sub(r"(\b[Tt]he )?" + other, lambda m: (m.group(1) or "the ") + "other caption track", s)


def public_rows():
    return {r["id"]: r for r in tsv(HERE / PUBLIC)}


def quote_specs():
    return list(tsv(HERE / "build" / "quotes_spec.tsv"))


def pieces_of_row(text):
    return [x.strip() for x in re.findall(r'"([^"]*)"', text.replace("[[", "").replace("]]", "")) if x.strip()]


def highlights(text):
    return re.findall(r"\[\[(.*?)\]\]", text)


def party(ps):
    p, s = ps.split("-")
    return f"{p}-{STATES[s]}"


def day(iso):
    y, m, d = iso.split("-")
    return f"{MONTHS[int(m) - 1]} {int(d)}, {y}"


def cents(s):
    return int(Decimal(s) * 100)


def dollars(c):
    assert c % 100 == 0, "a figure with cents"
    return f"${c // 100:,}"


def held():
    """The held rows: Anthropic's side (money_banks.tsv), both sides by one rule (nvidia_side_banks.tsv), the two other
    senators' rows (nvidia_side_ricketts_cotton.tsv), the counts of lobbying reports (bills_named_counts.tsv)."""
    mb, = tsv(REC / "money_banks.tsv")
    ns, = tsv(REC / "nvidia_side_banks.tsv")
    other = {r["member_key"]: r for r in tsv(REC / "nvidia_side_ricketts_cotton.tsv")}
    bills = tsv(REC / "bills_named_counts.tsv")
    assert mb["member_key"] == ns["member_key"] == "banks" and set(other) == {"ricketts", "cotton"}
    return mb, ns, other, bills


def bill_names():
    """The short title and sponsor id of each bill (record/bills_named.tsv), by bill number."""
    return {r["bill"]: r for r in tsv(REC / "bills_named.tsv")}


def key_of(bill):
    return bill.replace(" ", "").replace(".", "")


def figures():
    """The six figures of the card, in cents, read from the held rows; Anthropic's three are in both tables and must agree."""
    mb, ns, _, _ = held()
    pac_col = next(c for c in ns if c.startswith("nvidia_pac_usd_reports_through_"))
    F = {"A.emp": cents(mb["employees_usd_corrected_table"]), "A.pac": cents(mb["anthropac_usd"]), "A.lob": cents(mb["lobbyists_usd"]),
         "NV.emp": cents(ns["nvidia_employees_usd_2025_on_by_the_corrected_lines_rule"]) + cents(ns["nvidia_employees_usd_before_2025_study_lines"]),
         "NV.pac": cents(ns[pac_col]), "NV.lob": cents(ns["nvidia_lobbyists_usd_all_dates"])}
    assert (F["A.emp"], F["A.pac"], F["A.lob"]) == (cents(ns["anthropic_employees_usd_corrected_line_all_dates"]), cents(ns["anthropic_pac_usd"]),
                                                     cents(ns["anthropic_lobbyists_usd"])), "the two tables differ on Anthropic's side"
    return F, day(pac_col.rsplit("_", 1)[1])


def cutoffs():
    """The five dates of record/cutoffs_stated.tsv (the gifts study's keeper's table, each with where it stands), each set as
    a date of the card ("date") beside the table's own cell ("iso")."""
    return {r["key"]: dict(r, iso=r["date"], date=day(r["date"])) for r in tsv(REC / "cutoffs_stated.tsv")}


def pac_reports(company):
    """The rows of record/pac_reports.tsv (the keeper's table of both PACs' reports on file) of one company, in date order."""
    return sorted((r for r in tsv(REC / "pac_reports.tsv") if r["company"] == company), key=lambda r: r["coverage_from"])


def first_filed():
    """The employees' line for the senator as first filed and by the committees' newest reports, from the two held tables:
    record/banks_lines_read.tsv (the twelve lines read in both versions) and record/banks_lines_by_rule.tsv (the split of the
    line's 15 lines). Each group of the read lines (one committee, one first report, one amended report) must be one row of
    the split in lines and dollars; the read lines and the newest-reports row must make the split's row "all"; and the row
    "all" must be the line on the card (record/money_banks.tsv: employees_usd_corrected_table, employees_gifts)."""
    read = tsv(REC / "banks_lines_read.tsv")
    split = tsv(REC / "banks_lines_by_rule.tsv")
    gcol = "group_of_the_corrected_line_for_banks"
    for r in read:
        assert r["first_employer"].startswith("ANTHROPIC"), f"a read line does not name Anthropic as first filed: {r['transaction_id']}"
        assert r["amended_employer"] == "INFORMATION REQUESTED", f"a read line's amended employer is not INFORMATION REQUESTED: {r['transaction_id']}"
        assert r["amount"] == r["amended_amount"] and r["first_occupation"] == r["amended_occupation"], f"a read line differs between the versions: {r['transaction_id']}"
        assert r["amended_lines"] == "1", f"a read line is not one line of the amended report: {r['transaction_id']}"
    groups = {}
    for r in read:
        groups.setdefault((r["committee"], r["first_file"], r["amended_file"]), []).append(r)
    rows_left = [s for s in split if s[gcol] != "all"]
    out = []
    for (cmte, f1, f2), rs in groups.items():
        lines, c = len(rs), sum(cents(r["amount"]) for r in rs)
        match = [s for s in rows_left if int(s["lines"]) == lines and cents(s["usd"]) == c]
        assert len(match) == 1, f"the read lines of {cmte} are not one row of the split"
        rows_left.remove(match[0])
        name = re.match(r"^to (.+?)(?:,| \()", match[0][gcol]).group(1)
        dates = sorted(r["date"] for r in rs)
        iso = lambda d: f"{d[:4]}-{d[4:6]}-{d[6:]}"
        out.append({"committee": cmte, "name": name, "first_file": f1, "amended_file": f2, "lines": lines, "cents": c,
                    "from": day(iso(dates[0])), "to": day(iso(dates[-1])), "split_row": match[0][gcol]})
    assert len(rows_left) == 1, "the split does not leave one row for the newest reports"
    newest = rows_left[0]
    allrow = next(s for s in split if s[gcol] == "all")
    read_lines, read_c = len(read), sum(cents(r["amount"]) for r in read)
    assert read_lines + int(newest["lines"]) == int(allrow["lines"]) and read_c + cents(newest["usd"]) == cents(allrow["usd"]), "the read lines and the newest reports do not make the line"
    mb = tsv(REC / "money_banks.tsv")[0]
    assert cents(allrow["usd"]) == cents(mb["employees_usd_corrected_table"]) and int(allrow["lines"]) == int(mb["employees_gifts"]), "the split's row all is not the line on the card"
    out.sort(key=lambda g: g["first_file"], reverse=True)          # Banks for Senate (1994865) first, as the keeper names them
    return {"groups": out, "read_lines": read_lines, "read_cents": read_c, "newest_lines": int(newest["lines"]), "newest_cents": cents(newest["usd"]),
            "newest_row": newest[gcol], "all_lines": int(allrow["lines"]), "all_cents": cents(allrow["usd"])}


VF = "record/banks_victory_fund_shares.tsv"
VF_OWN = ("the senator's campaign committee", "the senator's leadership PAC")
VF_PARTY = "a party committee"


def victory_fund():
    """The three gifts to the Banks Victory Fund by where they reached (record/banks_victory_fund_shares.tsv, the gifts study's
    keeper's table, held whole): the senator's own two committees (the campaign committee and the leadership PAC), the party
    committee, and all three. Each sum is made here from the three receiving rows and must equal the table's own summed row;
    own plus party must be all; and all must be the three read lines to the Banks Victory Fund (row FF.bvf)."""
    rows = tsv(REC / "banks_victory_fund_shares.tsv")
    got = [r for r in rows if r["receiving_committee_id"]]
    summed = {r["receiving_committee"]: r for r in rows if not r["receiving_committee_id"]}
    assert [r["what_it_is"] for r in got] == [*VF_OWN, VF_PARTY], "the table's receiving rows are not the campaign committee, the leadership PAC and a party committee"
    own = [r for r in got if r["what_it_is"] in VF_OWN]
    party = [r for r in got if r["what_it_is"] == VF_PARTY]
    oc, pc = sum(cents(r["usd"]) for r in own), sum(cents(r["usd"]) for r in party)
    allc = oc + pc
    own_row = summed["the senator's own two committees"]
    all_row = next(r for k, r in summed.items() if k.startswith("all three"))
    assert cents(own_row["usd"]) == oc and int(own_row["memo_receipts"]) == sum(int(r["memo_receipts"]) for r in own), "the own two committees' row is not the sum of its rows"
    assert cents(all_row["usd"]) == allc and int(all_row["memo_receipts"]) == sum(int(r["memo_receipts"]) for r in got), "the row all three is not the sum of the three"
    bvf = next(g for g in first_filed()["groups"] if g["name"] != "Banks for Senate")
    assert bvf["cents"] == allc and bvf["lines"] == 3, "the gifts to the Banks Victory Fund are not the three read lines (FF.bvf)"
    return {"own": own, "party": party, "own_cents": oc, "party_cents": pc, "all_cents": allc, "all_row": all_row, "own_row": own_row, "gifts": bvf["lines"]}


def usd(c):
    return f"{c // 100}.{c % 100:02d}"


def fill(t, V):
    return re.sub(r"\{([A-Za-z_.0-9]+)\}", lambda m: V[m.group(1)], t)


def values():
    F, pac_through = figures()
    M = tsv(REC / "member_banks.tsv")[0]
    Q = {q["id"]: q for q in quote_specs()}
    V = {k: dollars(v) for k, v in F.items()}
    V.update({k: r["date"] for k, r in cutoffs().items()})
    V.update({"NV.pac_through": pac_through, "M.banks": party(M["party_state"]), "B2.title": Q["B2"]["title_quote"]})
    return F, V


def resolved_spec():
    """build/spec.json with every figure filled from the held rows, every date from record/cutoffs_stated.tsv or a held column, and the
    hearing's words from build/quotes_spec.tsv (the one file that holds them)."""
    spec = json.loads((HERE / "build" / "spec.json").read_text())
    F, V = values()
    Q = {q["id"]: q for q in quote_specs()}
    spec["headline"] = [[fill(t, V), k] for t, k in spec["headline"]]
    for r in spec["rows"]:
        r["who"], r["when"] = fill(r["who"], V), fill(r["when"], V)
        if r.get("quote_id") in Q:
            r["text"] = Q[r["quote_id"]]["card_row"]
    for ln in spec["pairs"]["lines"]:
        ln["note"] = fill(ln["note"], V)
        for b in ln["bars"]:
            b["value"], b["text"] = F[b["key"]] // 100, V[b["key"]]
    for k in ("number", "number_label", "note"):
        spec[k] = fill(spec[k], V)
    return spec


def main():
    lines, turns = committee_turns()
    with open(REC / "turns.tsv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["turn", "start", "end", "speaker", "label_as_captioned", "text"])
        for t in turns:
            w.writerow([t["turn"], t["start"], t["end"], t["speaker"], t["label"], t["text"]])
    S, PB = sound_rows(), public_rows()
    M = tsv(REC / "member_banks.tsv")[0]
    mb, ns, other, bills = held()
    F, V = values()
    spec = resolved_spec()
    capsha, soundsha = sha(REC / "committee_captions_lines.tsv"), sha(HERE / SOUND)
    turn_of = {t["turn"]: t for t in turns}

    quotes, qturn = [], {}
    for q in quote_specs():
        turn = next(t for t in turns if norm(q["caption_words"]) in norm(t["text"]))
        qturn[q["id"]] = turn
        ids = [x.strip() for x in q["sound_ids"].split("|")]
        printed = (pieces_of_row(q["card_row"]) + [q["title_quote"]]) if q["card_row"] else []
        quotes.append({"id": q["id"], "speaker": q["speaker"], "sound_ids": " | ".join(ids), "turn": turn["turn"], "turn_start": turn["start"], "turn_end": turn["end"],
                       "turn_before": f"{turn['turn'] - 1} ({turn_of[turn['turn'] - 1]['speaker']})", "turn_after": f"{turn['turn'] + 1} ({turn_of[turn['turn'] + 1]['speaker']})",
                       "committee_captions": norm(q["caption_words"]), "sound_reading": " | ".join(S[i]["as_heard"] for i in ids),
                       "sound_note": clean(" | ".join(S[i]["note"] for i in ids)), "not_settled_by_the_sound": clean(" | ".join(S[i]["not_settled_by_the_sound"] for i in ids)),
                       "printed_on_the_card": " | ".join(printed), "printed_in_limits": q["printed_in_limits"], "kept_out_of_the_quotation": q["kept_out_of_the_quotation"]})
    write(HERE / "quotes.tsv", list(quotes[0].keys()), quotes)

    tb = qturn["B2"]
    nv_hits = [w for w in NVIDIA_WORDS if norm(w) in norm(tb["text"])]
    def srow(key, sid):
        r = S[sid]
        return (key, sid, clean(f"{SOUND}, row {sid}, as_heard: \"{r['as_heard']}\"" + (f" (not settled by the sound: {r['not_settled_by_the_sound']})" if r["not_settled_by_the_sound"] else "")
                + (f" (note: {r['note']})" if r["note"] else "") + f"; committee captions, turn {qturn[sid.split('-')[1]]['turn']}"), soundsha)
    mbsha, nssha, otsha, bsha = (sha(REC / n) for n in ("money_banks.tsv", "nvidia_side_banks.tsv", "nvidia_side_ricketts_cotton.tsv", "bills_named_counts.tsv"))
    C = cutoffs()
    FFd = first_filed()
    VFd, vfsha = victory_fund(), sha(HERE / VF)
    NVR = pac_reports("nvidia")
    assert NVR[-1]["coverage_through"] == C["CUT.nvpac_reports"]["iso"] and day(NVR[-1]["coverage_through"]) == V["NV.pac_through"], "the Nvidia PAC's dates disagree"
    ctsha, prsha, blsha, brsha = (sha(REC / n) for n in ("cutoffs_stated.tsv", "pac_reports.tsv", "banks_lines_read.tsv", "banks_lines_by_rule.tsv"))
    rec = [
        ("H.date", "2026-12-17", "the hearing's date", ""),
        ("H.captions", str(len(turns)), f"record/committee_captions_lines.tsv: the committee's webcast captions, {len(lines)} lines, grouped by their speakers' labels into {len(turns)} turns (record/turns.tsv)", capsha),
        ("T.banks", f"turn {tb['turn']}", f"turn {tb['turn']} ({tb['speaker']}, webcast {tb['start']} to {tb['end']}) carries LH9-B2, LH9-B2b and LH9-B2c; the turn before, {tb['turn'] - 1}, is {turn_of[tb['turn'] - 1]['speaker']}'s, the turn after, {tb['turn'] + 1}, {turn_of[tb['turn'] + 1]['speaker']}'s", capsha),
        ("N.nvidia", "Nvidia", f"the corporation of LH9-B2 is Nvidia: the same turn {tb['turn']}, as captioned (uncorrected), goes on after the row's words: " + "; ".join(nv_hits)
         + f". The reading's note to LH9-B2c (the words after that row, as heard): {S['LH9-B2c']['note']}. Its note to LH9-B2 (the words before): {S['LH9-B2']['note']}", soundsha),
        ("M.banks", f"{M['party_state']}", f"record/member_banks.tsv: {M['senator']}, {M['party_state']}, a member of the committee who spoke at the hearing ({M['spoke']}), labelled {M['label_as_captioned']}", sha(REC / "member_banks.tsv")),
        srow("S.B2", "LH9-B2"), srow("S.B2b", "LH9-B2b"), srow("S.B2c", "LH9-B2c"), srow("S.B1", "LH9-B1"), srow("S.B3", "LH9-B3"),
        ("S.public", str(len(PB)), f"{PUBLIC}: the {len(PB)} rows of the keeper's table of the answers as returned (sha256 {PUBLIC_SOURCE_SHA}) whose id begins LH9-: {', '.join(PB)}", sha(HERE / PUBLIC)),
        ("A.emp", mb["employees_usd_corrected_table"], f"record/money_banks.tsv, row banks: employees_usd_corrected_table {mb['employees_usd_corrected_table']} (gifts of people who name Anthropic as their employer to the senator's committees); employees_gifts {mb['employees_gifts']}, employees_people {mb['employees_people']}, first gift {mb['employees_first_gift']}, last gift {mb['employees_last_gift']}; the same {ns['anthropic_employees_usd_corrected_line_all_dates']} in record/nvidia_side_banks.tsv, anthropic_employees_usd_corrected_line_all_dates", mbsha),
        ("A.pac", mb["anthropac_usd"], f"record/money_banks.tsv, row banks: anthropac_usd {mb['anthropac_usd']}, anthropac_gifts {mb['anthropac_gifts']}, anthropac_gift_dates {mb['anthropac_gift_dates']}; the same {ns['anthropic_pac_usd']} in record/nvidia_side_banks.tsv, anthropic_pac_usd", mbsha),
        ("A.lob", mb["lobbyists_usd"], f"record/money_banks.tsv, row banks: lobbyists_usd {mb['lobbyists_usd']}, lobbyists_gifts {mb['lobbyists_gifts']}, lobbyists_people {mb['lobbyists_people']}, first gift {mb['lobbyists_first_gift']}, last gift {mb['lobbyists_last_gift']}; the same {ns['anthropic_lobbyists_usd']} in record/nvidia_side_banks.tsv, anthropic_lobbyists_usd", mbsha),
        ("NV.emp", f"{F['NV.emp'] // 100}.{F['NV.emp'] % 100:02d}", f"record/nvidia_side_banks.tsv, row banks: nvidia_employees_usd_2025_on_by_the_corrected_lines_rule {ns['nvidia_employees_usd_2025_on_by_the_corrected_lines_rule']} plus nvidia_employees_usd_before_2025_study_lines {ns['nvidia_employees_usd_before_2025_study_lines']} (nvidia_employees_lines_before_2025 {ns['nvidia_employees_lines_before_2025']})", nssha),
        ("NV.pac", ns[next(c for c in ns if c.startswith("nvidia_pac_usd"))], f"record/nvidia_side_banks.tsv, row banks: {next(c for c in ns if c.startswith('nvidia_pac_usd'))} {ns[next(c for c in ns if c.startswith('nvidia_pac_usd'))]}", nssha),
        ("NV.pac_through", V["NV.pac_through"], f"record/nvidia_side_banks.tsv: the column's own name, {next(c for c in ns if c.startswith('nvidia_pac_usd'))}", nssha),
        ("NV.lob", ns["nvidia_lobbyists_usd_all_dates"], f"record/nvidia_side_banks.tsv, row banks: nvidia_lobbyists_usd_all_dates {ns['nvidia_lobbyists_usd_all_dates']}, nvidia_lobbyists_gifts {ns['nvidia_lobbyists_gifts']}, nvidia_lobbyists_people {ns['nvidia_lobbyists_people']}, first gift {ns['nvidia_lobbyists_first_gift']}, last gift {ns['nvidia_lobbyists_last_gift']}", nssha),
        ("F.big", f"{F['A.emp'] // 100} to {F['NV.emp'] // 100}", "made from A.emp and NV.emp: Anthropic's side of the employees' line, then Nvidia's", ""),
        *[(f"OTHER.{k}", f"{other[k]['anthropic_lobbyists_usd']}; {other[k]['nvidia_lobbyists_usd_all_dates']}", f"record/nvidia_side_ricketts_cotton.tsv, row {k}: anthropic_lobbyists_usd {other[k]['anthropic_lobbyists_usd']}, nvidia_lobbyists_usd_all_dates {other[k]['nvidia_lobbyists_usd_all_dates']}", otsha) for k in ("ricketts", "cotton")],
        *[(f"BILL.{b['client']}.{b['bill'].replace(' ', '').replace('.', '')}", b["by_senate_or_house_number"], f"record/bills_named_counts.tsv, row {b['client']} {b['bill']}: by_senate_or_house_number {b['by_senate_or_house_number']} of reports_read {b['reports_read']}"
           + (f"; first_filed_by_number {b['first_filed_by_number']}" if b["first_filed_by_number"] else "") + (f"; by_title_alone {b['by_title_alone']}, by_number_or_title {b['by_number_or_title']}, first_filed_any {b['first_filed_any']}" if b["by_title_alone"] != "0" else ""), bsha) for b in bills],
        *[(f"BILLNAME.{key_of(b)}", r["short_title"], f"record/bills_named.tsv, row {b}: short_title {r['short_title']}, sponsor_id {r['sponsor_id']}", sha(REC / "bills_named.tsv")) for b, r in bill_names().items()],
        *[(k, r["date"], f"record/cutoffs_stated.tsv, row {k}: date {r['iso']}, {r['what']}; where it stands: {r['where_it_stands']}", ctsha) for k, r in C.items()],
        ("NV.pac_reports", "; ".join(r["file_number"] for r in NVR), f"record/pac_reports.tsv, the rows of company nvidia ({NVR[0]['pac_name_as_filed']}, {NVR[0]['pac_id']}): "
         + "; ".join(f"file {r['file_number']}, form {r['form']}, report {r['report_code']}, coverage {r['coverage_from']} to {r['coverage_through']}" for r in NVR)
         + f"; coverage of the two together {day(NVR[0]['coverage_from'])} to {day(NVR[-1]['coverage_through'])}", prsha),
        ("FF.first", usd(FFd["all_cents"]), f"record/banks_lines_by_rule.tsv, row all: lines {FFd['all_lines']}, usd {usd(FFd['all_cents'])}: the employees' line for the senator as first filed (the study's rule keeps a gift as first filed); the same as A.emp ({mb['employees_usd_corrected_table']}) and employees_gifts {mb['employees_gifts']} of record/money_banks.tsv", brsha),
        ("FF.read12", usd(FFd["read_cents"]), f"record/banks_lines_read.tsv: {FFd['read_lines']} lines, read in the reports as first filed and as amended, their amounts summed: {usd(FFd['read_cents'])}; each names Anthropic as employer as first filed (ANTHROPIC or ANTHROPIC PBC) and reads INFORMATION REQUESTED as amended, with the same amount and occupation in both columns; each transaction is one row with one giver and one date", blsha),
        *[(f"FF.{'bfs' if g['name'] == 'Banks for Senate' else 'bvf'}", usd(g["cents"]), f"record/banks_lines_read.tsv, the {g['lines']} lines of committee {g['committee']} ({g['name']}, by the row of record/banks_lines_by_rule.tsv of the same lines and dollars: {g['split_row']}), dated {g['from']} to {g['to']}: first report file {g['first_file']}, amended report file {g['amended_file']}; amounts summed {usd(g['cents'])}", blsha) for g in FFd["groups"]],
        ("FF.newest", usd(FFd["newest_cents"]), f"record/banks_lines_by_rule.tsv, row {FFd['newest_row']}: lines {FFd['newest_lines']}, usd {usd(FFd['newest_cents'])}: the employees' line by the committees' newest reports, row all less the {FFd['read_lines']} lines of record/banks_lines_read.tsv ({usd(FFd['all_cents'])} less {usd(FFd['read_cents'])}); that these lines name Anthropic in the newest reports is the gifts study's keeper's statement, not a cell of a held table", brsha),
        ("JFC.all", usd(VFd["all_cents"]), f"{VF}, the three receiving rows summed: {usd(VFd['all_cents'])}, {VFd['all_row']['memo_receipts']} memo receipts; the table's row \"{VFd['all_row']['receiving_committee']}\" gives {VFd['all_row']['usd']}; the same as row FF.bvf, the {VFd['gifts']} gifts to the Banks Victory Fund, a joint fundraising committee", vfsha),
        ("JFC.own", usd(VFd["own_cents"]), f"{VF}: " + " plus ".join(f"{r['receiving_committee']} ({r['what_it_is']}, {r['receiving_committee_id']}), {r['usd']}, {r['memo_receipts']} memo receipts, report file {r['reports']}" for r in VFd["own"])
         + f": the share of the gifts to the Banks Victory Fund that reached the senator's own two committees, {usd(VFd['own_cents'])}; the table's row \"{VFd['own_row']['receiving_committee']}\" gives {VFd['own_row']['usd']}", vfsha),
        ("JFC.nrsc", usd(VFd["party_cents"]), f"{VF}: " + " plus ".join(f"{r['receiving_committee']} ({r['what_it_is']}, {r['receiving_committee_id']}), {r['usd']}, {r['memo_receipts']} memo receipt{'s' if r['memo_receipts'] != '1' else ''}, report file {r['reports']}" for r in VFd["party"])
         + f": the share that reached a party committee; JFC.own plus JFC.nrsc is JFC.all ({usd(VFd['own_cents'])} plus {usd(VFd['party_cents'])} is {usd(VFd['all_cents'])})", vfsha),
    ]
    write(HERE / "record.tsv", ["key", "value", "basis", "read_from_sha256"], rec)

    el = [("kicker", "kicker", spec["kicker"], "H.date"),
          ("title.ink", "title", spec["headline"][0][0].strip(), "quotes.tsv B2; S.B2; N.nvidia; T.banks"),
          ("title.accent", "title", spec["headline"][1][0].strip(), "A.emp; NV.emp")]
    r = spec["rows"][0]
    el += [("row1.who", "row", r["who"], "M.banks; T.banks"), ("row1.when", "row", r["when"], "T.banks; N.nvidia"),
           ("row1.text", "row", r["text"].replace("[[", "").replace("]]", ""), "quotes.tsv B2; S.B2")]
    el += [(f"row1.highlight{j}", "highlight", h, "quotes.tsv B2; S.B2: the words the title quotes") for j, h in enumerate(highlights(r["text"]), 1)]
    el.append(("pairs.head", "pairs", spec["pairs"]["head"], "A.emp; A.pac; A.lob; NV.emp; NV.pac; NV.lob"))
    for ln in spec["pairs"]["lines"]:
        keys = "; ".join(b["key"] for b in ln["bars"])
        el.append((f"pairs.{ln['key']}.label", "pairs", ln["label"], keys))
        el.append((f"pairs.{ln['key']}.note", "pairs", ln["note"], {"emp": "CUT.employees; FF.first", "pac": "CUT.anthropac; CUT.nvpac_registered; NV.pac_through", "lob": "CUT.lobbyists"}[ln["key"]]))
        for b in ln["bars"]:
            el.append((f"pairs.{ln['key']}.{b['co']}.name", "pairs", b["co"], b["key"]))
            el.append((f"pairs.{ln['key']}.{b['co']}.value", "pairs", b["text"], b["key"]))
            el.append((f"pairs.{ln['key']}.{b['co']}.bar", "pairs", f"(a bar {b['value']} long on the scale of {max(x['value'] for l in spec['pairs']['lines'] for x in l['bars'])}, {'accent' if b['co'] == 'Anthropic' else 'grey'})" if b["value"] else "(no bar: the value is 0)", b["key"]))
    el += [("big.rule", "big", "(the accent rule beside the number)", "F.big"), ("big.num", "big", spec["number"], "F.big"),
           ("big.label", "big", spec["number_label"], "A.emp; NV.emp; CUT.employees; FF.first"), ("note", "note", spec["note"], f"LIMITS.md item {limits_item(NOTE_RESTS_ON)}")]
    el += [(f"foot.small{i}", "foot", x, "sources.tsv") for i, x in enumerate(spec.get("foot_small", []), 1)]
    write(HERE / "elements.tsv", ["element_id", "part", "text", "rests_on"], el)

    d = lambda k: f"{F[k] // 100:,}"
    d2 = lambda c: f"{c // 100:,}"
    FG = {("bfs" if g["name"] == "Banks for Senate" else "bvf"): g for g in FFd["groups"]}
    BN = bill_names()
    qs_title = {q["id"]: q for q in quote_specs()}["B2"]["title_quote"]
    b1 = S["LH9-B1"]["as_heard"]
    b1_piece = b1[b1.index("my AI Overwatch"):b1.index("that I introduced last year") + len("that I introduced last year")]
    claims = [
        ("1", "CARD", "", f"At the hearing Senator Banks said to the Secretary of Commerce, of a corporation: \"{pieces_of_row(r['text'])[0]}\"", "quotes.tsv B2; S.B2; T.banks"),
        ("2", "CARD", "", "The corporation spoken of is Nvidia.", "N.nvidia; T.banks"),
        ("3", "CARD", "", f"People who name Anthropic as their employer gave Senator Banks's committees ${d('A.emp')} (reports as first filed, received through {C['CUT.employees']['date']}).", "A.emp; FF.first; CUT.employees"),
        ("4", "CARD", "", f"People who name Nvidia as their employer gave them ${d('NV.emp')}.", "NV.emp; CUT.employees"),
        ("5", "CARD", "", f"Anthropic's PAC gave ${d('A.pac')} (through {C['CUT.anthropac']['date']}).", "A.pac; CUT.anthropac"),
        ("6", "CARD", "", f"Nvidia's PAC gave ${d('NV.pac')} (registered {C['CUT.nvpac_registered']['date']}, the day of its first Form 1; reports through {V['NV.pac_through']}).", "NV.pac; NV.pac_through; CUT.nvpac_registered; CUT.nvpac_reports"),
        ("7", "CARD", "", f"Lobbyists named on Anthropic's reports gave ${d('A.lob')} (the lobbyists' own reports through {C['CUT.lobbyists']['date']}).", "A.lob; CUT.lobbyists"),
        ("8", "CARD", "", f"Lobbyists named on Nvidia's reports gave ${d('NV.lob')} (the same reports).", "NV.lob; CUT.lobbyists"),
        ("9", "CARD", "", f"The big number: {spec['number']}, the employees' line, Anthropic's side then Nvidia's (reports as first filed).", "F.big; A.emp; NV.emp; FF.first"),
        ("T1", "TEXT", "claim; medium; long", f"Senator Jim Banks described Nvidia to the Secretary of Commerce, Howard Lutnick, as \"{S['LH9-B2']['as_heard']}\" (the medium and the long text; the claim gives the words \"{qs_title}\").", "S.B2; T.banks; N.nvidia"),
        ("T2", "TEXT", "long", "Senator Banks, questioning the Secretary of Commerce, Howard Lutnick, the hearing's witness, described Nvidia.", "T.banks; N.nvidia"),
        ("T3", "TEXT", "long", f"Then Senator Banks said what that corporation opposes, in two rows of the reading printed apart: \"{S['LH9-B2b']['as_heard']}\" (row S.B2b) and \"{S['LH9-B2c']['as_heard']}\" (row S.B2c); the long text quotes the second.", "S.B2b; S.B2c"),
        ("T4", "TEXT", "long", f"Senator Banks named two of the bills: \"{b1_piece}\" (row S.B1); the bills table's short titles are \"{BN['S. 4456']['short_title']}\" (S. 4456) and \"{BN['S. 3150']['short_title']}\" (S. 3150).", "S.B1; BILLNAME.S4456; BILLNAME.S3150"),
        ("T5", "TEXT", "claim; medium; long", f"Senator Banks's committees first reported {d('A.emp')} dollars from people who name Anthropic as their employer: the line as first filed, {FFd['all_lines']} lines ({d2(FFd['newest_cents'])} dollars by the amended reports; the claim: \"first reported 67,000 dollars from Anthropic employees\"; the medium and the long text: \"first reported 67,000 dollars from people who list Anthropic as their employer\").", "A.emp; FF.first; FF.newest; CUT.employees"),
        ("T6", "TEXT", "medium; long", f"By the committees' amended reports the line from people who name Anthropic as their employer is {d2(FFd['newest_cents'])} dollars, {FFd['newest_lines']} lines; the other {d2(FFd['read_cents'])} dollars, {FFd['read_lines']} lines, stands in the reports as first filed (the medium and the long text: \"By the amended reports it is 10,500.\").", "FF.newest; FF.read12; FF.first"),
        ("T7", "TEXT", "claim; medium; long", f"People who name Nvidia as their employer gave Senator Banks's committees nothing: the line as first filed is {d('NV.emp')} dollars (the claim and the medium text print {d('NV.emp')}; the long text: \"they reported nothing. In any version.\").", "NV.emp; CUT.employees"),
        ("T8", "TEXT", "medium; long", f"The companies' own political committees: Anthropic's PAC gave Senator Banks's committees {d('A.pac')} dollars; Nvidia's PAC gave nothing.", "A.pac; NV.pac; CUT.anthropac; NV.pac_through"),
        ("T9", "TEXT", "long", f"Lobbyists named on Anthropic's reports gave Senator Banks's committees {d('A.lob')} dollars; lobbyists named on Nvidia's reports gave {d('NV.lob')} dollars.", "A.lob; NV.lob; CUT.lobbyists"),
        ("T10", "TEXT", "long", f"On each of the three lines, each pair compared and never summed, more reached Senator Banks's committees from Anthropic's side than from Nvidia's: people who name the company as their employer, {d('A.emp')} dollars as first filed ({d2(FFd['newest_cents'])} by the amended reports) against {d('NV.emp')}; the PACs, {d('A.pac')} against {d('NV.pac')}; lobbyists named on the company's reports, {d('A.lob')} against {d('NV.lob')} (the long text: \"on each of the three lines, more reached that senator from Anthropic's column than from Nvidia's\").", "A.emp; FF.first; FF.newest; NV.emp; A.pac; NV.pac; A.lob; NV.lob"),
        ("T11", "TEXT", "claim", f"A question of the claim put to the text's readers: \"Was the senator this upset about the 67,000 dollars?\" The {d('A.emp')} dollars is the line the claim gives before it, gifts to Senator Banks's committees from people who name Anthropic as their employer as first filed ({d2(FFd['newest_cents'])} dollars by the amended reports).", "A.emp; FF.first; FF.newest"),
        ("T12", "TEXT", "medium; long", f"A question of the medium and the long text put to the texts' readers: whether Senator Banks was \"this upset\" when the senator's committees \"first reported 67,000 dollars from Anthropic employees\". The committees first reported {d('A.emp')} dollars from people who name Anthropic as their employer ({d2(FFd['newest_cents'])} dollars by the amended reports).", "A.emp; FF.first; FF.newest"),
        ("T13", "TEXT", "long", "A question of the long text: what Senator Banks said about lobbyists at the Lutnick hearing.", "S.B2; T.banks"),
        ("T14", "TEXT", "long", "The long text sends the reader to this repository for Senator Banks's words and the three lines of gifts for each company; this entry holds the words as read against the sound (record/sound_reading_of_record_3_lh9.tsv) and the three lines of each side (record.tsv, rows A.emp to NV.lob).", "S.B2; S.B2b; S.B2c; S.B1; A.emp; A.pac; A.lob; NV.emp; NV.pac; NV.lob; H.captions"),
        ("T15", "TEXT", "notes", f"By the committees' amended reports the figure is ${d2(FFd['newest_cents'])}; the other ${d2(FFd['read_cents'])} stands in the reports as first filed.", "FF.newest; FF.read12; FF.first"),
    ]
    write(HERE / "claims.tsv", ["n", "where", "texts", "sentence", "rests_on"], claims)
    print(f"make_record: {len(turns)} turns; LH9-B2 in turn {tb['turn']} ({tb['speaker']}); Nvidia named in it: {len(nv_hits)} of {len(NVIDIA_WORDS)}; "
          f"Anthropic {F['A.emp']//100}, {F['A.pac']//100}, {F['A.lob']//100}; Nvidia {F['NV.emp']//100}, {F['NV.pac']//100}, {F['NV.lob']//100}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
