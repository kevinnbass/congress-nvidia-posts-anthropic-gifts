#!/usr/bin/env python3
"""Make this entry's tables, its card spec and its two notes from the files in record/ and the specs in build/.

    python3 -I -B build/make_record.py

Reads  record/committee_captions_lines.tsv (the Senate Banking Committee's webcast captions of Dec. 17, 2026), the keeper's
       two readings of record of the hearing's lines against the sound (record/sound_reading_of_record_3_lh10.tsv, whole, and
       record/sound_reading_of_record_5_lh9_roster.tsv, of which only rows LH9-S1 and LH9-S1b are used), the texts of the held
       government files (the affiliates rule of Sept. 30, 2025, its suspension of Nov. 12, 2025, the extension of Nov. 9, 2026,
       the White House fact sheet dated Nov. 1, 2025), record/crop.tsv, record/members.tsv, record/member_money_scott.tsv,
       build/quotes_spec.tsv (every quoted string of the hearing, in one file), build/card_template.json,
       build/README.template.md and build/LIMITS.template.md.
Writes record/turns.tsv, build/spec.json (every word and number the card prints), quotes.tsv, record.tsv, elements.tsv,
       claims.tsv, README.md and LIMITS.md.
Every number and date is read here from a held text by its sentence; the card's big number, 50%, is the figure of the rule's own
summary sentence (row R.fifty); the 42 days the rule was in effect are computed from two dates (row N.days) and printed in
LIMITS.md only.
"""
import csv, datetime as dt, hashlib, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
LABEL = re.compile(r"^((?:CHAIR|CHAIRMAN|SEN\.|SENATOR|SEC\.|SECRETARY|MR\.|MS\.|THE)\s+[A-Z][A-Z .'\-]{1,28}):\s*(.*)$")
FIX = {"SEN. MAST": "SEN. CORTEZ MASTO", "SEN. VAN SHOTTEN": "SEN. VAN HOLLEN"}
SOUNDS = ["record/sound_reading_of_record_3_lh10.tsv", "record/sound_reading_of_record_5_lh9_roster.tsv"]
USED_FROM_ROSTER = ["LH9-S1", "LH9-S1b"]
RULE, SUSP, SUSPW, EXT, WH = ("record/fr-2025-19001.txt", "record/fr-2025-19846.txt", "record/fr-2025-19846.words.txt",
                              "record/fr-2026-22793.txt", "record/wh-factsheet-china-deal.txt")
OATH = "DO YOU SOLEMNLY SWEAR"
HEARING = "2026-12-17"      # the hearing's date, as sources.tsv row S1 gives it for the committee's webcast
DATE = r"(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}[,.] \d{4}"
# each sentence the card or its notes use: key, held text, the sentence as the text prints it (white space aside, curly
# apostrophes read as straight ones), and the named parts read from it
PASSAGES = [
    ("R.header", RULE, rf"Federal Register / Vol\. (?P<vol>\d+), No\. (?P<no>\d+) / Tuesday, (?P<printed>{DATE}) / Rules and Regulations"),
    ("R.page", RULE, r"Sfmt \d{4} (?P<fr_page>\d{5}) corresponding non-confidential version"),
    ("R.title", RULE, r"(?P<title>Expansion of End-User Controls To Cover Affiliates of Certain Listed Entities)"),
    ("R.agency", RULE, r"AGENCY: (?P<agency>Bureau of Industry and Security, Department of Commerce)\. ACTION: (?P<action>Interim final rule)\."),
    ("R.effective", RULE, rf"Effective date: This rule is effective (?P<effective>{DATE})\."),
    ("R.fifty", RULE, r"Under this IFR, any entity that is at least (?P<fifty>50) percent owned by one or more entities on the Entity List (?P<fifty_run>will itself automatically be subject to Entity List restrictions)\."),
    ("R.consult", RULE, r"BIS, in consultation with the Departments of Defense, Energy, State, and the Treasury, is adopting for the Entity List the 50 percent rule that OFAC has used for many years for the SDN List, which for EAR purposes will be referred to as the Affiliates rule\."),
    ("U.header", SUSP, rf"(?P<fr_page2>\d{{5}}) Rules and Regulations Federal Register Vol\. (?P<vol2>\d+), No\. (?P<no2>\d+) Wednesday, (?P<printed2>{DATE})"),
    ("U.action", SUSP, r"One Year Suspension of Expansion of End-User Controls for Affiliates of Certain Listed Entities AGENCY: (?P<agency2>Bureau of Industry and Security, Department of Commerce)\. ACTION: (?P<action2>Final rule; stay)\."),
    ("U.imposes", SUSPW, r"In this final rule, BIS imposes a one- year suspension of the Affiliates Rule\."),
    ("U.phase", SUSP, rf"The first phase, effective on (?P<susp_from>{DATE}), and ending (?P<susp_end>{DATE}), is a one-year suspension of the Affiliates Rule\."),
    ("E.header", EXT, rf"Federal Register / Vol\. (?P<vol3>\d+), No\. (?P<no3>\d+) / Monday, (?P<printed3>{DATE}) / Rules and Regulations"),
    ("E.action", EXT, r"(?P<fr_page3>\d{5}) Extension of the Suspension of Expansion of End-User Controls for Affiliates of Certain Listed Entities AGENCY: (?P<agency3>Bureau of Industry and Security, Department of Commerce)\. ACTION: (?P<action3>Final rule; stay)\."),
    ("E.extends", EXT, rf"The suspension was set to end (?P<was_end>{DATE})\. This final rule extends the suspension through (?P<ext_to>{DATE})\."),
    ("E.dates", EXT, rf"DATES: Effective (?P<ext_from>{DATE}), the amendments to 15 CFR parts 732, 734, 736, 744, and 748 in the interim final rule published at 90 FR 47201, on September 30, 2025, and stayed on November 10, 2025, at 90 FR 50857, are further stayed until (?P<ext_until>{DATE})\."),
    ("E.published", EXT, rf"On (?P<ext_says_published>{DATE}), BIS published the IFR"),
    ("W.date", WH, rf"Strikes Deal on Economic and Trade Relations with China The White House (?P<ws_date>{DATE}) REBALANCING TRADE WITH CHINA"),
    ("W.suspend", WH, rf"The United States will suspend for one year, starting on (?P<ws_from>{DATE}), the implementation of the interim final rule titled Expansion of End-User Controls to Cover Affiliates of Certain Listed Entities \."),
]
STATES = {"SC": "S.C.", "OH": "Ohio", "NE": "Neb."}
MONTHS = {1: "Jan.", 2: "Feb.", 8: "Aug.", 9: "Sept.", 10: "Oct.", 11: "Nov.", 12: "Dec."}      # AP: March to July in full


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


def flat_pages(name):
    pages = (HERE / name).read_text(encoding="utf-8").split("\f")
    flat, starts = "", []
    for p in pages:
        starts.append(len(flat)); flat += " ".join(p.split()).replace("’", "'") + " "
    return flat, starts


def passages():
    """Each passage found in its held text: key -> file, page of the file, the sentence as printed, the parts read."""
    out, cache = {}, {}
    for key, name, pat in PASSAGES:
        flat, starts = cache.setdefault(name, flat_pages(name))
        m = re.search(pat, flat)
        assert m, f"{key}: the sentence is not in {name}"
        page = max(i for i, s in enumerate(starts) if s <= m.start()) + 1
        out[key] = {"file": name, "page": page, "sentence": m.group(0), "numbers": m.groupdict()}
    return out


def day(s):
    return dt.datetime.strptime(s.replace(".", ","), "%B %d, %Y").date()


def ap(d):
    return f"{MONTHS.get(d.month, d.strftime('%B'))} {d.day}, {d.year}"


def dates(P):
    N = {k: v for p in P.values() for k, v in p["numbers"].items()}
    D = {k: day(N[k]) for k in ("printed", "effective", "printed2", "susp_from", "susp_end", "printed3", "was_end", "ext_to", "ext_from",
                                "ext_until", "ext_says_published", "ws_date", "ws_from")}
    D["hearing"] = dt.date.fromisoformat(HEARING)
    days = (D["susp_from"] - D["effective"]).days            # from the effective date to the first day of the suspension
    return N, D, days


def heard():
    out = {}
    for name in SOUNDS:
        for r in tsv(HERE / name):
            if name.endswith("lh10.tsv") or r["id"] in USED_FROM_ROSTER:
                out[r["id"]] = dict(r, file=name)
    return out


def straight(s):
    return s.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")


def pieces(q, col):
    return [x.strip() for x in q[col].split(" | ") if x.strip()]


def highlights(text):
    return re.findall(r"\[\[(.*?)\]\]", text)


def party(ps):
    p, s = ps.split("-")
    return f"{p}-{STATES.get(s, s)}"


def card_row(qs, ids):
    """The card pieces of the named quotations, each in its own marks, the highlighted words inside [[ ]], three dots between."""
    out = []
    for i in ids:
        q = next(x for x in qs if x["id"] == i)
        t = q["printed_on_the_card"]
        if q["highlighted"]:
            assert q["highlighted"] in t
            t = t.replace(q["highlighted"], "[[" + q["highlighted"] + "]]", 1)
        out.append('"' + t + '"')
    return " ... ".join(out)


def fill(obj, values):
    if isinstance(obj, str):
        for k, v in values.items():
            obj = obj.replace("{" + k + "}", str(v))
        assert not re.search(r"\{[A-Z_0-9]+\}", obj), obj
        return obj
    if isinstance(obj, list):
        return [fill(x, values) for x in obj]
    if isinstance(obj, dict):
        return {k: fill(v, values) for k, v in obj.items()}
    return obj


def members():
    return {r["senator"]: r for r in tsv(REC / "members.tsv")}


def values():
    """Everything the templates take, read from the held files."""
    P = passages(); N, D, days = dates(P)
    qs = tsv(HERE / "build" / "quotes_spec.tsv")
    S = heard(); M = members()
    title = next(q["title_piece"] for q in qs if q["title_piece"])
    v = {"TITLE_PIECE": title, "DAYS": days, "FIFTY": N["fifty"], "FIFTY_RUN": N["fifty_run"], "HEARING": ap(D["hearing"]), "EFFECTIVE": ap(D["effective"]), "SUSP_FROM": ap(D["susp_from"]),
         "EXT_FROM": ap(D["ext_from"]), "EXT_TO": ap(D["ext_to"]), "PRINTED": ap(D["printed"]), "PRINTED2": ap(D["printed2"]), "PRINTED3": ap(D["printed3"]),
         "WS_DATE": ap(D["ws_date"]), "FR_PAGE": N["fr_page"], "FR_PAGE2": N["fr_page2"], "FR_PAGE3": N["fr_page3"], "VOL": N["vol"], "VOL2": N["vol2"],
         "VOL3": N["vol3"], "NO": N["no"], "TITLE": N["title"], "AGENCY": N["agency"], "ACTION": N["action"],
         "PARTY_SCOTT": party(M["Tim Scott"]["party_state"]), "PARTY_MORENO": party(M["Bernie Moreno"]["party_state"]),
         "PARTY_RICKETTS": party(M["Pete Ricketts"]["party_state"]),
         "SCOTT_ROW": card_row(qs, ["S1"]).replace('"', '\\"'), "LUTNICK_ROW": card_row(qs, ["L1d", "L2c"]).replace('"', '\\"'),
         "HEARING_WORDS": "the words checked against the sound"}
    return P, N, D, days, qs, S, M, v


def main():
    lines, turns = committee_turns()
    with open(REC / "turns.tsv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["turn", "start", "end", "speaker", "label_as_captioned", "text"])
        for t in turns:
            w.writerow([t["turn"], t["start"], t["end"], t["speaker"], t["label"], t["text"]])
    P, N, D, days, qs, S, M, v = values()
    tmpl = (HERE / "build" / "card_template.json").read_text(encoding="utf-8")
    spec = json.loads(fill(tmpl, v))
    for p in spec["strip"]:      # all four points are drawn alike
        p.pop("hollow", None)
    (HERE / "build" / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    crop = tsv(REC / "crop.tsv")[0]
    off = (D["hearing"] - D["susp_from"]).days                   # days from the first day of the suspension to the hearing
    span = (D["hearing"] - D["effective"]).days                  # days from the effective date to the hearing
    ext_days = (D["ext_from"] - D["effective"]).days             # from the effective date to the extension
    months = (D["ext_from"].year - D["effective"].year) * 12 + D["ext_from"].month - D["effective"].month - (D["ext_from"].day < D["effective"].day)
    money = tsv(REC / "member_money_scott.tsv")[0]
    clock = lambda s: int(s[:2]) * 3600 + int(s[3:5]) * 60 + int(s[6:8])
    length = (clock(lines[-1][0]) - clock(lines[0][0])) // 60

    quotes = []
    for q in qs:
        turn = next(t for t in turns if norm(q["caption_words"]) in norm(t["text"]))
        s = S[q["sound_id"]]
        quotes.append({"id": q["id"], "speaker": q["speaker"], "turn": turn["turn"], "turn_start": turn["start"], "turn_end": turn["end"],
                       "committee_captions": turn["text"], "sound_file": s["file"], "sound_id": q["sound_id"], "sound_reading": s["as_heard"],
                       "sound_differs_from_the_committee_track": s["differs_from_the_committee_track"], "not_settled_by_the_sound": s["not_settled_by_the_sound"],
                       "sound_readings": s["readings"], "sound_note": s["note"], "printed_on_the_card": " | ".join(x for x in (q["printed_on_the_card"], q["title_piece"]) if x),
                       "printed_in_the_text": q["printed_in_the_text"], "kept_out_of_the_quotation": q["kept_out_of_the_quotation"]})
    write(HERE / "quotes.tsv", list(quotes[0].keys()), quotes)
    Q = {q["id"]: q for q in quotes}
    QS = {q["id"]: q for q in qs}
    T = {q["id"]: pieces(q, "printed_in_the_text") for q in qs}

    capsha = sha(REC / "committee_captions_lines.tsv")
    def prow(key, value, note=""):
        p = P[key]
        return (key, value, f"{p['file']}, page {p['page']} of the file: \"{straight(p['sentence'])}\"" + (" " + note if note else ""), sha(HERE / p["file"]))
    def srow(qid, value):
        q = Q[qid]
        return (f"S.{qid}", value, f"{q['sound_file']}, row {q['sound_id']}, as_heard: \"{q['sound_reading']}\"; readings: {q['sound_readings']} (committee captions, turn {q['turn']}, webcast {q['turn_start']})", sha(HERE / q["sound_file"]))
    oath = next(t for t in turns if OATH in t["text"])
    idx = oath["text"].find("SECRETARY LUTNICK")
    after = all(Q[i]["turn"] > oath["turn"] for i in ("L1d", "L2c", "L3", "L4b"))
    rec = [("H.date", HEARING, "the hearing's date, as sources.tsv row S1 gives it for the committee's webcast", ""),
           ("H.oath", "yes" if after else "no", f"turn {oath['turn']} ({oath['speaker']}, webcast {oath['start']}), as captioned: \"{oath['text'][max(0, idx):]}\"; the Secretary's lines quoted here stand in later turns ({', '.join(str(Q[i]['turn']) for i in ('L1d', 'L2c', 'L3'))})", capsha)]
    what = {"S1": "row 1 and the title's quotation; claims.tsv T1", "S1b": "LIMITS.md, item 3", "M1": "claims.tsv T5",
            "L1": "claims.tsv T7", "L1b": "claims.tsv T7", "L1c": "claims.tsv T7", "L1d": "row 2, first piece; claims.tsv T6",
            "L1e": "claims.tsv T8; LIMITS.md, item 6", "L2": "claims.tsv T9, T12", "L2c": "row 2, second piece; claims.tsv T3, T10; LIMITS.md, item 4", "L3": "LIMITS.md, item 5",
            "L3b": "LIMITS.md, item 5", "L4b": "LIMITS.md, item 6"}
    sec = next(t for t in turns if "I AM THE SECRETARY OF COMMERCE" in t["text"])
    j = sec["text"].find("I AM THE SECRETARY OF COMMERCE")
    rec.append(("H.commerce", "yes" if sec["speaker"] == "SEC. LUTNICK" else "no", f"turn {sec['turn']} ({sec['speaker']}), as captioned (the committee's captions, uncorrected, not read against the sound): \"{sec['text'][max(0, j - 60):j + 31].strip()}\"", capsha))
    rec += [srow(q["id"], what[q["id"]]) for q in qs]
    rec += [
        prow("R.header", f"{N['vol']}; {N['no']}; {N['printed']}"),
        prow("R.page", N["fr_page"], "(the page number printed on the rule's first page)"),
        prow("R.title", N["title"]),
        prow("R.agency", f"{N['agency']}; {N['action']}"),
        prow("R.effective", N["effective"]),
        prow("R.fifty", N["fifty"] + " percent"),
        prow("R.consult", "the departments BIS consulted"),
        prow("U.header", f"{N['fr_page2']}; {N['vol2']}; {N['no2']}; {N['printed2']}"),
        prow("U.action", f"{N['agency2']}; {N['action2']}"),
        prow("U.imposes", "the suspension imposed by BIS", "(the PDF's own word places: \"one-\" ends a line and \"year\" opens the next; pdftotext's reading order joins them as \"oneyear\")"),
        prow("U.phase", f"{N['susp_from']}; {N['susp_end']}"),
        prow("E.header", f"{N['vol3']}; {N['no3']}; {N['printed3']}"),
        prow("E.action", f"{N['fr_page3']}; {N['agency3']}; {N['action3']}"),
        prow("E.extends", f"{N['was_end']}; {N['ext_to']}"),
        prow("E.dates", f"{N['ext_from']}; {N['ext_until']}"),
        prow("E.published", N["ext_says_published"], "(the extension's own background gives this date for the IFR; the IFR as printed is dated in row R.header)"),
        prow("W.date", N["ws_date"], "(the fact sheet's page gives its date)"),
        prow("W.suspend", N["ws_from"], "(the page sets the rule's title as a link, and its full stop after it)"),
        ("N.days", str(days), f"days from the effective date ({D['effective'].isoformat()}, row R.effective) to the first day of the suspension ({D['susp_from'].isoformat()}, row U.phase): {D['susp_from'].isoformat()} minus {D['effective'].isoformat()}", ""),
        ("N.same_start", "yes" if D["ws_from"] == D["susp_from"] else "no", "the fact sheet's first day of the suspension (row W.suspend) is the suspension rule's (row U.phase)", ""),
        ("N.off", str(off), f"days from the first day of the suspension ({D['susp_from'].isoformat()}, row U.phase) to the hearing ({HEARING}, row H.date), on which the rule was not in effect: {HEARING} minus {D['susp_from'].isoformat()}, counted as the {days} is", ""),
        ("N.span", str(span), f"days from the effective date ({D['effective'].isoformat()}) to the hearing ({HEARING}): {days} in effect and {off} suspended", ""),
        ("N.ext_months", f"{months} months", f"whole months from the effective date ({D['effective'].isoformat()}, row R.effective) to the extension ({D['ext_from'].isoformat()}, row E.dates); {ext_days} days", ""),
        ("N.last_turn", f"{Q['S1']['turn']} of {len(turns)}", f"the chairman's closing (row S.S1) stands in turn {Q['S1']['turn']} ({Q['S1']['speaker']}) of the {len(turns)} turns of record/turns.tsv, the last; its last caption line: \"{lines[-2][2]} {lines[-1][2]}\"", capsha),
        ("N.moreno_turn", f"{Q['M1']['turn']} of {len(turns)}", f"Senator Moreno's question (row S.M1) stands in turn {Q['M1']['turn']} of the {len(turns)} turns of record/turns.tsv", capsha),
        ("N.length", f"{length} minutes", f"whole minutes from the first caption line (webcast {lines[0][0][:8]}) to the last (webcast {lines[-1][0][:8]}) of record/committee_captions_lines.tsv", capsha),
        ("M.scott", M["Tim Scott"]["party_state"], f"record/members.tsv: Tim Scott, {M['Tim Scott']['party_state']}, label as captioned {M['Tim Scott']['label_as_captioned']}", sha(REC / "members.tsv")),
        ("M.moreno", M["Bernie Moreno"]["party_state"], f"record/members.tsv: Bernie Moreno, {M['Bernie Moreno']['party_state']}, label as captioned {M['Bernie Moreno']['label_as_captioned']}", sha(REC / "members.tsv")),
        ("M.ricketts", M["Pete Ricketts"]["party_state"], f"record/members.tsv: Pete Ricketts, {M['Pete Ricketts']['party_state']}, label as captioned {M['Pete Ricketts']['label_as_captioned']}", sha(REC / "members.tsv")),
        ("G.scott", money["corrected_usd"], f"record/member_money_scott.tsv: row {money['member_key']} of {money['source_file']} (sha256 {money['source_sha256']}), column corrected_usd: gifts from people who name Anthropic as their employer to the member's committees, reports received by Dec. 9, 2026, in {money['corrected_lines']} lines", sha(REC / "member_money_scott.tsv")),
        ("C.crop", f"page {crop['page_of_the_file']} of {crop['file']}, column {crop['column']}, {crop['lines_kept']} lines",
         f"the crop shows whole lines from \"{crop['first_line_kept']}\" to \"{crop['last_line_kept']}\"; under the highlight: \"{crop['words_under_the_highlight']}\"", sha(REC / "crop.tsv")),
    ]
    write(HERE / "record.tsv", ["key", "value", "basis", "read_from_sha256"], rec)

    rests = {"S": "quotes.tsv S1; S.S1; M.scott", "L": "quotes.tsv L1d, L2c; S.L1d; S.L2c; H.oath; M.moreno", "R.agency": "R.agency; R.title; R.header; R.page"}
    el = [("kicker", "kicker", spec["kicker"], "H.date"),
          ("title.ink", "title", spec["headline"][0][0].strip(), "quotes.tsv S1; S.S1"),
          ("title.accent", "title", spec["headline"][1][0].strip(), "R.agency; H.commerce; S.L2c")]
    for i, r in enumerate(spec["rows"], 1):
        el.append((f"row{i}.who", "row", r["who"], rests[r["quote_id"]]))
        el.append((f"row{i}.when", "row", r["when"], {1: "quotes.tsv S1 (its turn)", 2: "H.oath; M.moreno", 3: "R.header; R.page; R.title"}[i]))
        el.append((f"row{i}.text", "row", r["text"].replace("[[", "").replace("]]", ""), rests[r["quote_id"]]))
        for j, h in enumerate(highlights(r["text"]), 1):
            el.append((f"row{i}.highlight{j}", "highlight", h, rests[r["quote_id"]] + ": the words the " + ("title quotes" if i == 1 else "title rests on")))
        if r.get("crop"):
            el.append(("crop.picture", "crop", r["crop"]["image"], "C.crop"))
            for j, h in enumerate(crop["words_under_the_highlight"].split(" | "), 1):
                el.append((f"crop.highlight{j}", "highlight", h, "C.crop; R.title; R.agency: the words the title rests on"))
            el.append(("crop.caption", "crop", r["crop"]["caption"], "R.header; R.page; sources.tsv S3"))
    for i, p in enumerate(spec["strip"], 1):
        el.append((f"strip{i}.date", "strip", p["date"], p["key"]))
        el.append((f"strip{i}.point", "strip", "(a point, drawn as the other three)", p["key"]))
        el.append((f"strip{i}.event", "strip", p["event"], p["key"]))
    el += [("big.rule", "big", "(the accent rule beside the number)", "R.fifty"),
           ("big.num", "big", spec["number"], "R.fifty"),
           ("big.label", "big", spec["number_label"], "R.fifty; R.agency; R.effective; U.phase")]
    for i, x in enumerate(spec.get("foot_small", []), 1):
        el.append((f"foot.small{i}", "foot", x, "sources.tsv"))
    write(HERE / "elements.tsv", ["element_id", "part", "text", "rests_on"], el)

    # CARD rows: the card's sentences. TEXT rows: every statement of fact in the lead's three texts (texts/claim.txt,
    # texts/medium_post.txt, texts/long_post.txt of the pair's folder), each resting on rows of record.tsv; column texts names
    # the texts that carry the statement (claim, medium, long).
    fifty = straight(P["R.fifty"]["sentence"])
    claims = [
        ("1", "CARD", "card", f"Closing the hearing, the chairman said: \"{QS['S1']['printed_on_the_card']}\"", "quotes.tsv S1; S.S1"),
        ("2", "CARD", "card", f"The Secretary told Senator Moreno, under oath: \"{QS['L1d']['printed_on_the_card']}\" ... \"{QS['L2c']['printed_on_the_card']}\"", "quotes.tsv L1d, L2c; S.L1d; S.L2c; H.oath"),
        ("3", "CARD", "card", f"The affiliates rule, \"{N['title']}\", printed in the Federal Register of {ap(D['printed'])} at page {N['fr_page']}, names as its agency the {N['agency']}; it took effect on {ap(D['effective'])}.", "R.header; R.page; R.title; R.agency; R.effective"),
        ("4", "CARD", "card", f"The rule was suspended from {ap(D['susp_from'])} under the trade deal with China; the suspension was extended on {ap(D['ext_from'])} through {ap(D['ext_to'])}.", "U.phase; W.suspend; E.dates; E.extends"),
        ("5", "CARD", "card", f"The rule's summary: \"{fifty}\"", "R.fifty"),
        ("T1", "TEXT", "claim; medium; long", f"The chairman, Senator Tim Scott, had the hearing's last turn (turn {Q['S1']['turn']} of {len(turns)} in the committee's captions) and said: \"{T['S1'][0]}\" (the claim and the medium post quote it from \"{T['S1'][1]}\"). The hearing, three hours on Lutnick: the captions run {length} minutes from the opening to the adjournment, and the one witness put under oath is the Secretary (row H.oath).", "S.S1; N.last_turn; M.scott; N.length; H.oath"),
        ("T2", "TEXT", "claim; medium; long", f"Lutnick's department, Commerce, wrote the rule: the rule's AGENCY line names the {N['agency']}; and the Secretary said in the hearing, as the committee's captions carry it (not read against the sound, so given without quotation marks), I am the Secretary of Commerce (row H.commerce).", "R.agency; R.title; H.commerce"),
        ("T3", "TEXT", "claim; medium", f"The Secretary told the senators under oath: \"{T['L2c'][2]}\"", "S.L2c; H.oath"),
        ("T4", "TEXT", "medium; long", f"The rule was printed in the Federal Register of {ap(D['printed'])}; the agency on its first lines is the {N['agency']}.", "R.header; R.page; R.agency"),
        ("T5", "TEXT", "long", f"Late in the hearing (turn {Q['M1']['turn']} of {len(turns)}), Senator Bernie Moreno asked: \"{T['M1'][0]}\"", "S.M1; N.moreno_turn; M.moreno"),
        ("T6", "TEXT", "long", f"The Secretary answered: \"{T['L1d'][0]}\"", "S.L1d"),
        ("T7", "TEXT", "long", f"The Secretary's example (the text: put one company on the list, and its lawyers make another name), as heard: \"{T['L1'][0]}\" ... \"{T['L1b'][0]}\" ... \"{T['L1c'][0]}\"", "S.L1; S.L1b; S.L1c"),
        ("T8", "TEXT", "long", f"The Secretary: \"{T['L1e'][0]}\"", "S.L1e"),
        ("T9", "TEXT", "long", f"The Secretary: \"{T['L2'][0]}\"", "S.L2"),
        ("T10", "TEXT", "long", f"The Secretary told the senators who wrote the rule: \"{QS['L2c']['printed_on_the_card']}\"", "S.L2c; H.oath"),
        ("T11", "TEXT", "long", f"Any company at least {N['fifty']} percent owned by a listed company falls under the list automatically: \"{fifty}\"", "R.fifty"),
        ("T12", "TEXT", "long", f"That is Huawei and affiliates: the rule's sentence (row R.fifty) beside the Secretary's \"{T['L2'][0]}\"", "R.fifty; S.L2"),
        ("T13", "TEXT", "medium; long", f"People who name Anthropic as their employer gave Senator Scott's committees ${float(money['corrected_usd']):,.2f} (reports received by Dec. 9, 2026); the texts say 75,000 dollars.", "G.scott: the entry PN3-note-on-the-members-table-corrected-on-dec-18 of this repository"),
        ("T14", "TEXT", "long", "The repository holds the rule, the suspension and the full captions of the hearing: record/fr-2025-19001.pdf, record/fr-2025-19846.pdf and record/committee_captions_lines.tsv of this entry.", "record/originals.tsv; sources.tsv S1"),
    ]
    write(HERE / "claims.tsv", ["n", "where", "texts", "sentence", "rests_on"], claims)

    st = lambda k: straight(P[k]["sentence"])
    tv = dict(v, T_S1=Q["S1"]["turn"], T_L2C=Q["L2c"]["turn"], T_L3=Q["L3"]["turn"], T_M1=Q["M1"]["turn"],
              Q_S1B=T["S1b"][0], Q_L2C_A=T["L2c"][0], Q_L2C_B=T["L2c"][1], Q_L2C_CARD=QS["L2c"]["printed_on_the_card"], Q_L3=T["L3"][0], Q_L3B=T["L3b"][0],
              Q_L1E=T["L1e"][0], Q_L4B=T["L4b"][0],
              W_SUSPEND=st("W.suspend").replace(" .", "."), U_IMPOSES=st("U.imposes").replace("one- year", "one-year"), U_PHASE=st("U.phase"),
              E_EXTENDS=st("E.extends"), E_DATES=st("E.dates"), R_FIFTY=st("R.fifty"), R_CONSULT=st("R.consult"), R_EFFECTIVE=st("R.effective"),
              OFF=off, SPAN=span, MONTHS=months, EXT_DAYS=ext_days, EXT_SAYS=ap(D["ext_says_published"]), SUSP_END=ap(D["susp_end"]),
              AGENCY2=N["agency2"], MONEY=f"${float(money['corrected_usd']):,.2f}",
              MONEY_ROW=next(c[0] for c in claims if c[1] == "TEXT" and c[4].startswith("G.scott")))      # README names the money row by its id in claims.tsv
    for name in ("README", "LIMITS"):
        (HERE / (name + ".md")).write_text(fill((HERE / "build" / (name + ".template.md")).read_text(encoding="utf-8"), tv), encoding="utf-8")
    print(f"make_record: {len(turns)} turns; chairman turn {Q['S1']['turn']}, Secretary turns {Q['L2c']['turn']} and {Q['L3']['turn']}; effective {D['effective']}, "
          f"suspended from {D['susp_from']}: {days} days in effect, {off} days suspended to the hearing; strip {', '.join(p['date'] for p in spec['strip'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
