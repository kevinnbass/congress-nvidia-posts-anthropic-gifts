#!/usr/bin/env python3
"""Make this entry's tables, its card spec and its two notes from the files in record/ and the specs in build/.

    python3 -I -B build/make_record.py

Reads  record/committee_captions_lines.tsv (the Senate Banking Committee's webcast captions of Dec. 17, 2026),
       record/sound_reading_of_record_3_lh6.tsv (the keeper's reading of record of the hearing's lines against the sound,
       15 rows), the texts of the held government files (the AI diffusion rule of Jan. 15, 2025, the remote access rule of
       Nov. 19, 2026, the Commerce Department's release page dated May 13, 2025 and the same release as a PDF dated May 12,
       2025, the joint statement of the Commerce and Justice Departments on Megaspeed, the text copy of the Justice
       Department's release of the superseding indictment), record/crop.tsv,
       record/member_van_hollen.tsv, record/member_money_van_hollen.tsv, build/quotes_spec.tsv (every quoted string of the hearing, in one file),
       build/card_template.json, build/README.template.md and build/LIMITS.template.md.
Writes record/turns.tsv, build/spec.json (every word and number the card prints), quotes.tsv, record.tsv, elements.tsv,
       claims.tsv, README.md and LIMITS.md.
Every number and date is read here from a held text by its sentence; the card's 0 is computed from two of them.
"""
import csv, datetime as dt, hashlib, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
LABEL = re.compile(r"^((?:CHAIR|CHAIRMAN|SEN\.|SENATOR|SEC\.|SECRETARY|MR\.|MS\.|THE)\s+[A-Z][A-Z .'\-]{1,28}):\s*(.*)$")
FIX = {"SEN. MAST": "SEN. CORTEZ MASTO", "SEN. VAN SHOTTEN": "SEN. VAN HOLLEN"}
SOUND = "record/sound_reading_of_record_3_lh6.tsv"
R25, R26, PR = "record/fr-2025-00636.txt", "record/fr-2026-23529.txt", "record/bis-pr-20250513.txt"
PDFR, JS, SUP = "record/bis-release-pdf-20250512.txt", "record/doj-joint-statement-megaspeed.txt", "record/doj-superseding-20261208.txt"
# the turns of the committee's captions that carry a phrase (claims.tsv T6): every spelling searched, as whole words
COUNTS = [("C.n.compliance_date", "COMPLIANCE DATE", ["COMPLIANCE DATE", "COMPLIANCE DATES"]),
          ("C.n.may15", "MAY 15", ["MAY 15", "MAY 15TH", "MAY FIFTEEN", "MAY FIFTEENTH", "MAY THE 15TH", "MAY THE FIFTEENTH"]),
          ("C.n.diffusion", "DIFFUSION", ["DIFFUSION"])]
CONTROL = "C.n.diffusion"
DATE = r"(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}[,.] \d{4}"
# each sentence the card or its notes use: key, held text, the sentence as the text prints it (white space aside, curly
# apostrophes read as straight ones), and the named parts read from it
PASSAGES = [
    ("R.header", R25, rf"(?P<fr_page>\d+) Federal Register / Vol\. (?P<vol>\d+), No\. (?P<no>\d+) / Wednesday, (?P<printed>{DATE}) / Rules and Regulations"),
    ("R.title", R25, r"Framework for Artificial Intelligence Diffusion"),
    ("R.effective", R25, rf"Effective date: This rule is effective (?P<effective>{DATE})\."),
    ("R.compliance", R25, rf"Compliance date: As explained in the SUPPLEMENTARY INFORMATION section, exporters, reexporters, and transferors are not required to comply with the changes made in this rule until (?P<compliance>{DATE}), except that paragraphs 14, 15, and 18 of supplement no\. 10 to part 748 have a delayed compliance date of (?P<delayed>{DATE})\."),
    ("R.lpp", R25, r"License Exception LPP authorizes the export and reexport of up to (?P<lpp>[\d,]+) cumulative total processing performance \(TPP\) of advanced computing integrated circuits per-calendar year directly to a single ultimate consignee\."),
    ("R.worldwide", R25, r"With this IFR, BIS establishes a worldwide license requirement for ECCNs 3A090\.a, 4A090\.a, and corresponding \.z items in new § 742\.6\(a\)\(6\)\(iii\)\(A\)\."),
    ("R.train", R25, r"The VEU, to include all subsidiary and parent entities, may not, without authorization from BIS, train an AI model specified in ECCN 4E091, in whole or in part, in a location outside of, or as Infrastructure-as-a-Service \(IaaS\) for an entity headquartered outside of, countries listed in paragraph \(a\) to Supplement No\. 5 to Part 740\."),
    ("R.inference", R25, r"Provision of application programming interface \(API\) access to AI models or infrastructure-as-a-service \(IaaS\) access for AI inference are not prohibited"),
    ("X.header", R26, rf"(?P<fr_page2>\d+) Federal Register / Vol\. (?P<vol2>\d+), No\. (?P<no2>\d+) / Thursday, (?P<printed2>{DATE}) / Rules and Regulations"),
    ("X.title", R26, r"(?P<title2>Addressing Remote Access to Advanced Semiconductors)"),
    ("X.effective", R26, rf"Effective date: This rule is effective (?P<effective2>{DATE})\."),
    ("X.rescinds", R26, r"Finally, the IFR formally rescinds the regulations implementing the Biden-era AI Diffusion Rule\."),
    ("X.never", R26, r"The AI Diffusion Rule has never been enforced\."),
    ("X.acs", R26, r"As stated in BIS's (?P<acs>October 2023) Advanced Computing/Supercomputing"),
    ("X.remote", R26, r"This end-use control thus is not, and has never been limited only to exports, reexports, and transfers \(in-country\) destined to such entities of concern as ultimate consignees or end users, but extends to exports, reexports, or transfers \(incountry\) on behalf of these entities of concern, e\.g\., if an entity of concern was the purchaser in the transaction \(directly or indirectly\) or was the exclusive or primary \(greater than (?P<share>\d+) percent of total compute\) remote end user of the data center computing capacity\."),
    ("P.dateline", PR, rf"FOR IMMEDIATE RELEASE \| (?P<announced>{DATE}) \|"),
    ("P.today", PR, r"Today, the Department of Commerce \(DOC\) announced a rescission of the Biden Administration's AI Diffusion Rule, while rolling out additional steps to strengthen export controls on semiconductors worldwide\."),
    ("P.issued", PR, rf"The AI Diffusion Rule was issued on (?P<issued>{DATE}), with compliance requirements that were set to come into effect on (?P<pr_compliance>{DATE})\."),
    ("P.instructed", PR, r"Under Secretary of Commerce for Industry and Security Jeffery Kessler has instructed BIS enforcement officials not to enforce the Biden Administration's AI Diffusion Rule"),
    ("X.agency", R26, r"(?P<agency>Bureau of Industry and Security) 15 CFR Parts 732"),
    ("D.date", PDFR, rf"Strengthens Chip-Related Export Controls (?P<pdf_date>{DATE}) WASHINGTON"),
    ("D.today", PDFR, r"Today, the Department of Commerce \(DOC\) initiated a rescission of the Biden Administration's AI Diffusion Rule, while announcing additional steps to strengthen export controls on semiconductors worldwide\."),
    ("D.issued", PDFR, rf"The AI Diffusion Rule was issued on (?P<pdf_issued>{DATE}), with compliance requirements that were set to come into effect on (?P<pdf_compliance>{DATE})\."),
    ("J.date", JS, rf"ON MEGASPEED INVESTIGATION Tuesday, (?P<joint_date>{DATE}) Share"),
    ("J.opened", JS, r"After identifying suspicious activity through proactive monitoring of potential sensitive semiconductor diversion, the Department of Commerce initiated an investigation into Megaspeed in (?P<opened>\d{4}) for potential export control violations\."),
    ("J.records", JS, r"In (?P<records>May \d{4}), Department of Commerce investigators requested records from Nvidia concerning direct or indirect sales to Megaspeed\."),
    ("J.nosell", JS, r"In (?P<nosell>June \d{4}), Nvidia placed Megaspeed on its “no sell” list\."),
    ("I.date", SUP, rf"Conspiring to Divert U\.S\. Technology to China Tuesday, (?P<sup_date>{DATE}) Share"),
    ("I.hold", SUP, r"Despite the U\.S\. Manufacturer having placed a compliance hold on dealings with Megaspeed in or around (?P<hold>late February \d{4}), Liaw continued to work with Shao to procure servers from the U\.S\. Manufacturer on behalf of Megaspeed and its customers in China\."),
    ("I.july", SUP, rf"For example, on or about (?P<july>{DATE}), Liaw encouraged Shao to place purchase orders with the U\.S\. Manufacturer to ensure allocations of servers with Nvidia GPUs and asked, “which company are you choosing to work with\?”"),
]
# claims.tsv T9: the sentence of card 1 of the entry BH2 of this repository, letter for letter (its curly apostrophe kept), cited as LH1 and LH7 cite it
BH2_SENTENCE = "20 of the 24 senators who questioned the Secretary of Commerce have money from Anthropic’s side"
BH2_CITE = "not counted here: card 1 of the entry BH2-senate-banking-lutnick-hearing-six-cards of this repository, whose sentence this is"
STATES = {"LA": "La.", "MD": "Md."}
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
    D = {k: day(N[k]) for k in ("printed", "effective", "compliance", "delayed", "printed2", "effective2", "announced", "issued", "pr_compliance",
                                "pdf_date", "pdf_issued", "pdf_compliance", "joint_date", "sup_date", "july")}
    required = max(0, (D["announced"] - D["compliance"]).days)      # days of required compliance before the announcement
    before = (D["compliance"] - D["announced"]).days                # how many days before the compliance date it came
    return N, D, required, before


def heard():
    return {r["id"]: r for r in tsv(REC / SOUND.split("/")[1])}


def straight(s):
    return s.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")


def pieces(q, col):
    return [x.strip() for x in q[col].split(" | ") if x.strip()]


def caption_counts(turns):
    """For each phrase of COUNTS: the turns of the committee's captions that carry one of its spellings as whole words."""
    out = {}
    for key, what, spellings in COUNTS:
        out[key] = (what, spellings, [t["turn"] for t in turns if any(f" {norm(sp)} " in f" {norm(t['text'])} " for sp in spellings)])
    return out


def highlights(text):
    return re.findall(r"\[\[(.*?)\]\]", text)


def party(ps):
    p, s = ps.split("-")
    return f"{p}-{STATES.get(s, s[0] + '.' + s[1] + '.')}"


def senator_row(qs):
    """The senator's row: the pieces of build/quotes_spec.tsv printed on the card (ids V), in order, each in its own marks,
    the three dots outside them; the words of column highlighted (a run of the piece) set in the highlight."""
    out = []
    for q in qs:
        if not (q["printed_on_the_card"] and q["id"].startswith("V")):
            continue
        x, h = q["printed_on_the_card"], q["highlighted"]
        if h:
            assert x.count(h) == 1, q["id"] + ": the highlighted words are not one run of the piece"
            x = x.replace(h, "[[" + h + "]]")
        out.append(x)
    return " ... ".join('"' + x + '"' for x in out)


def title_pieces(qs):
    return [x.strip() for q in qs if q["title_piece"] for x in q["title_piece"].split(" | ")]


def reply_v3(S):
    """The Secretary's reply to LH6-V3 as the reading's note gives it (a note of the reading, not its column as_heard)."""
    m = re.search(r"the Secretary's reply begins \"([^\"]+)\"", S["LH6-V3"]["note"])
    assert m, "the reading's note to LH6-V3 gives no reply"
    return m.group(1)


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


def values():
    """Everything the templates take, read from the held files."""
    P = passages(); N, D, required, before = dates(P)
    qs = tsv(HERE / "build" / "quotes_spec.tsv")
    S = heard(); M = tsv(REC / "member_van_hollen.tsv")[0]
    t1, t2 = title_pieces(qs)
    v = {"TITLE_1": t1, "TITLE_2": t2, "COMPLIANCE": ap(D["compliance"]), "PR_COMPLIANCE": ap(D["pr_compliance"]), "ANNOUNCED": ap(D["announced"]),
         "PRINTED": ap(D["printed"]), "PRINTED2": ap(D["printed2"]), "EFFECTIVE2": ap(D["effective2"]), "FR_PAGE": N["fr_page"], "FR_PAGE2": N["fr_page2"],
         "VOL": N["vol"], "VOL2": N["vol2"], "NO": N["no"], "TITLE2": N["title2"], "ZERO": required, "BEFORE": before, "PARTY": party(M["party_state"]),
         "SENATOR_ROW": senator_row(qs).replace('"', '\\"'), "HEARING_WORDS": "the words checked against the sound"}
    return P, N, D, required, before, qs, S, M, v


def main():
    lines, turns = committee_turns()
    with open(REC / "turns.tsv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["turn", "start", "end", "speaker", "label_as_captioned", "text"])
        for t in turns:
            w.writerow([t["turn"], t["start"], t["end"], t["speaker"], t["label"], t["text"]])
    P, N, D, required, before, qs, S, M, v = values()
    MONEY = tsv(REC / "member_money_van_hollen.tsv")[0]
    tmpl = (HERE / "build" / "card_template.json").read_text(encoding="utf-8")
    spec = json.loads(fill(tmpl, v))
    for p in spec["strip"]:      # all four points are drawn alike: the compliance date came, with the rule in the regulations
        p["hollow"] = False
    (HERE / "build" / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    crop = tsv(REC / "crop.tsv")[0]
    pdf_before = (D["compliance"] - D["pdf_date"]).days                 # by the PDF's date
    pdf_zero = max(0, (D["pdf_date"] - D["compliance"]).days)
    unrequired = (D["compliance"] - D["printed"]).days                  # from the print to the compliance date
    stood = (D["effective2"] - D["compliance"]).days                    # from the compliance date to the effective date of the rule that rescinds it
    counts = caption_counts(turns)

    # the quotations of the hearing: the committee's captions, the reading against the sound, what is printed
    quotes = []
    for q in qs:
        turn = next(t for t in turns if norm(q["caption_words"]) in norm(t["text"]))
        s = S[q["sound_id"]]
        quotes.append({"id": q["id"], "speaker": q["speaker"], "turn": turn["turn"], "turn_start": turn["start"], "turn_end": turn["end"],
                       "committee_captions": turn["text"], "sound_id": q["sound_id"], "sound_reading": s["as_heard"],
                       "sound_differs_from_the_committee_track": s["differs_from_the_committee_track"], "not_settled_by_the_sound": s["not_settled_by_the_sound"],
                       "sound_readings": s["readings"], "sound_note": s["note"], "printed_on_the_card": " | ".join(x for x in (q["printed_on_the_card"], q["title_piece"]) if x),
                       "printed_in_the_text": q["printed_in_the_text"], "kept_out_of_the_quotation": q["kept_out_of_the_quotation"]})
    write(HERE / "quotes.tsv", list(quotes[0].keys()), quotes)
    Q = {q["id"]: q for q in quotes}
    T = {q["id"]: pieces(q, "printed_in_the_text") for q in qs}

    capsha, soundsha = sha(REC / "committee_captions_lines.tsv"), sha(HERE / SOUND)
    def prow(key, value, note=""):
        p = P[key]
        return (key, value, f"{p['file']}, page {p['page']} of the file: \"{straight(p['sentence'])}\"" + (" " + note if note else ""), sha(HERE / p["file"]))
    def srow(qid, value):
        q = Q[qid]
        return (f"S.{qid}", value, f"{SOUND}, row {q['sound_id']}, as_heard: \"{q['sound_reading']}\"; readings: {q['sound_readings']} (committee captions, turn {q['turn']}, webcast {q['turn_start']})", soundsha)
    sec_before = [t["turn"] for t in turns if t["turn"] == Q["V1"]["turn"] - 1 and t["speaker"] == "SEC. LUTNICK"]
    lummis = [t for t in turns if Q["L3"]["turn"] - 3 <= t["turn"] <= Q["L3"]["turn"]]
    rec = [("H.date", "2026-12-17", "the hearing's date", "")]
    what = {"V1": "the row's first piece, its highlight and the title's two quotations; LIMITS.md, items 3 and 6", "V2": "the row's second piece; LIMITS.md, item 1; claims.tsv T1 and T7",
            "V3": "claims.tsv T1; LIMITS.md, item 1", "V4": "LIMITS.md, item 7", "K3": "LIMITS.md, item 6", "L3": "claims.tsv T5", "R1": "LIMITS.md, item 4", "R1b": "LIMITS.md, item 4"}
    assert set(what) == {q["id"] for q in qs}
    rec += [srow(q["id"], what[q["id"]]) for q in qs]
    rec += [
        ("T.v_turns", f"turn {Q['V1']['turn']}" if Q["V1"]["turn"] == Q["V2"]["turn"] else f"turns {Q['V1']['turn']} and {Q['V2']['turn']}",
         (f"both of the row's pieces stand in turn {Q['V1']['turn']}" if Q["V1"]["turn"] == Q["V2"]["turn"] else f"the row's two pieces stand in turns {Q['V1']['turn']} and {Q['V2']['turn']}") + f" of the committee's captions ({next(t['speaker'] for t in turns if t['turn'] == Q['V1']['turn'])}); the turn before, "
         + ", ".join(map(str, sec_before)) + ", is the Secretary's, whose words the reading's note to row LH6-V1 sets over the senator's first words; the reading's note to row LH6-V2: " + S["LH6-V2"]["note"], capsha),
        ("T.lummis", f"turns {lummis[0]['turn']} to {lummis[-1]['turn']}", "the committee's captions, speakers of the turns up to the Secretary's line LH6-L3: " + "; ".join(f"turn {t['turn']} {t['speaker']}" for t in lummis), capsha),
        prow("R.header", f"{N['fr_page']}; {N['vol']}; {N['no']}; {N['printed']}"),
        prow("R.title", "the rule's title"),
        prow("R.effective", N["effective"], "(the print has a full stop after the day)"),
        prow("R.compliance", f"{N['compliance']}; {N['delayed']}"),
        prow("R.lpp", N["lpp"]),
        prow("R.worldwide", "the rule's worldwide license requirement"),
        prow("R.train", "the authorisation's limit on training as IaaS"),
        prow("R.inference", "IaaS access for inference not prohibited"),
        prow("X.header", f"{N['fr_page2']}; {N['vol2']}; {N['no2']}; {N['printed2']}"),
        prow("X.title", N["title2"]),
        prow("X.agency", N["agency"]),
        prow("X.effective", N["effective2"]),
        prow("X.rescinds", "the 2026 rule rescinds the diffusion rule's regulations"),
        prow("X.never", "never enforced: the Commerce Department's own sentence, in the rule that rescinds the diffusion rule"),
        prow("X.acs", N["acs"]),
        prow("X.remote", N["share"]),
        prow("P.dateline", N["announced"], "(the release page's date)"),
        prow("P.today", "announced a rescission"),
        prow("P.issued", f"{N['issued']}; {N['pr_compliance']}"),
        prow("P.instructed", "the instruction not to enforce"),
        prow("D.date", N["pdf_date"], "(the date the PDF of the same release prints)"),
        prow("D.today", "initiated a rescission"),
        prow("D.issued", f"{N['pdf_issued']}; {N['pdf_compliance']}"),
        prow("J.date", N["joint_date"], "(the joint statement's page gives its date: Tuesday)"),
        prow("J.opened", N["opened"]),
        prow("J.records", N["records"]),
        prow("J.nosell", N["nosell"]),
        prow("I.date", N["sup_date"], "(the date the page gives; this file is a text copy of the page, not its own bytes)"),
        prow("I.hold", N["hold"]),
        prow("I.july", N["july"]),
        ("N.zero", str(required), f"days from the compliance date ({N['compliance']}, row R.compliance) to the announcement ({N['announced']}, row P.dateline), counted only where the announcement came after the compliance date: max(0, {D['announced'].isoformat()} minus {D['compliance'].isoformat()})", ""),
        ("N.before", f"{before} days before", f"the release page's date ({D['announced'].isoformat()}) came {before} days before the compliance date ({D['compliance'].isoformat()})", ""),
        ("N.same", "yes" if D["compliance"] == D["pr_compliance"] else "no", "the release page's compliance date (row P.issued) is the rule's (row R.compliance)", ""),
        ("N.pdf_before", f"{pdf_before} days before", f"by the PDF's date ({D['pdf_date'].isoformat()}, row D.date) the release came {pdf_before} days before the compliance date ({D['compliance'].isoformat()})", ""),
        ("N.pdf_zero", str(pdf_zero), f"by the PDF's date: max(0, {D['pdf_date'].isoformat()} minus {D['compliance'].isoformat()}) days of required compliance before the release", ""),
        ("N.pdf_same", "yes" if D["compliance"] == D["pdf_compliance"] else "no", "the PDF's compliance date (row D.issued) is the rule's (row R.compliance)", ""),
        ("N.unrequired", str(unrequired), f"days from the print ({D['printed'].isoformat()}, row R.header) to the compliance date ({D['compliance'].isoformat()}, row R.compliance), on which the rule required no exporter, reexporter or transferor to comply with its changes", ""),
        ("N.stood", str(stood), f"days from the compliance date ({D['compliance'].isoformat()}, row R.compliance) to the effective date of the rule that rescinds the diffusion rule ({D['effective2'].isoformat()}, row X.effective), on which the regulations stood with their compliance date passed", ""),
        ("N.joint_date", f"page {ap(D['joint_date'])}; senator, as heard: {T['R1b'][0]}", "the joint statement's date as its page gives it (row J.date) and as Senator Rounds gave it (row S.R1b)", ""),
    ]
    for key, (what, spellings, hit) in counts.items():
        rec.append((key, str(len(hit)), f"turns of the committee's captions (record/turns.tsv, made from record/committee_captions_lines.tsv) that carry {what} in any of these spellings, as whole words, capitals as captioned: "
                    + "; ".join(spellings) + (". Turns: " + ", ".join(map(str, hit)) if hit else ". Turns: none")
                    + (" (the control: a word the exchange is known to carry)" if key == CONTROL else ""), capsha))
    rec += [("M.van_hollen", M["party_state"], f"record/member_van_hollen.tsv: {M['senator']}, {M['party_state']}, a member of the committee who spoke at the hearing ({M['spoke']})", sha(REC / "member_van_hollen.tsv")),
            ("M.money", MONEY["corrected_usd"], f"record/member_money_van_hollen.tsv: member key {MONEY['member_key']}, column corrected_usd ({MONEY['corrected_lines']} lines), read from {MONEY['source_file']} (sha256 {MONEY['source_sha256']}): gifts from people who name Anthropic as their employer to the senator's committees, reports received through Dec. 9, 2026", sha(REC / "member_money_van_hollen.tsv")),
            ("C.crop", f"page {crop['page_of_the_file']} of {crop['file']}, column {crop['column']}, {crop['lines_kept']} lines",
             f"the crop shows whole lines from \"{crop['first_line_kept']}\" to \"{crop['last_line_kept']}\"; under the highlight: \"{crop['words_under_the_highlight']}\"", sha(REC / "crop.tsv"))]
    write(HERE / "record.tsv", ["key", "value", "basis", "read_from_sha256"], rec)

    rests = {"V": "quotes.tsv V1, V2; S.V1; S.V2", "R.compliance": "R.compliance", "P.today; P.issued": "P.today; P.issued"}
    el = [("kicker", "kicker", spec["kicker"], "H.date"),
          ("title.ink", "title", spec["headline"][0][0].strip(), "quotes.tsv V1; S.V1"),
          ("title.accent", "title", spec["headline"][1][0].strip(), "R.compliance")]
    for i, r in enumerate(spec["rows"], 1):
        el.append((f"row{i}.who", "row", r["who"], rests[r["quote_id"]] + ("; M.van_hollen" if i == 1 else "")))
        el.append((f"row{i}.when", "row", r["when"], {1: "T.v_turns", 2: "R.header; R.title", 3: "P.dateline"}[i]))
        el.append((f"row{i}.text", "row", r["text"].replace("[[", "").replace("]]", ""), rests[r["quote_id"]]))
        for j, h in enumerate(highlights(r["text"]), 1):
            el.append((f"row{i}.highlight{j}", "highlight", h, rests[r["quote_id"]] + ": the words the " + ("title quotes" if i == 1 else "title and the number rest on")))
        if r.get("crop"):
            el.append(("crop.picture", "crop", r["crop"]["image"], "C.crop"))
            el.append(("crop.highlight1", "highlight", crop["words_under_the_highlight"], "C.crop; R.compliance: the words the title and the number rest on"))
            el.append(("crop.caption", "crop", r["crop"]["caption"], "R.header; sources.tsv S3"))
    for i, p in enumerate(spec["strip"], 1):
        el.append((f"strip{i}.date", "strip", p["date"], p["key"]))
        el.append((f"strip{i}.event", "strip", p["event"], p["key"]))
    el += [("big.rule", "big", "(the accent rule beside the number)", "N.zero"),
           ("big.num", "big", spec["number"], "N.zero; R.compliance; P.dateline"),
           ("big.label", "big", spec["number_label"], "N.zero; N.before; P.dateline")]
    for i, x in enumerate(spec.get("foot_small", []), 1):
        el.append((f"foot.small{i}", "foot", x, "sources.tsv"))
    write(HERE / "elements.tsv", ["element_id", "part", "text", "rests_on"], el)

    nc, nm, nd = (len(counts[k][2]) for k in ("C.n.compliance_date", "C.n.may15", CONTROL))
    claims = [
        ("1", "CARD", "At the hearing Senator Van Hollen told the Secretary that by the plain language of the Biden diffusion rule in the Federal Register Nvidia would have had to get a license before transferring any of these chips to Megaspeed or any of its affiliates, and that the Secretary decided to torpedo that rule.", "quotes.tsv V1, V2; S.V1; S.V2"),
        ("2", "CARD", f"The diffusion rule as printed in the Federal Register of {ap(D['printed'])} says exporters, reexporters, and transferors are not required to comply with its changes until {ap(D['compliance'])}.", "R.header; R.compliance"),
        ("3", "CARD", f"The Commerce Department's release page dated {ap(D['announced'])} says the department announced a rescission of the rule, {before} days before that compliance date; the release says the compliance requirements were set to come into effect on {ap(D['pr_compliance'])}.", "P.dateline; P.today; P.issued; N.before"),
        ("4", "CARD", f"So the rule required no one to comply on any day before the date of the release page: {required} days.", "N.zero"),
        ("5", "CARD", f"Commerce's rule \"{N['title2']}\" took effect on {ap(D['effective2'])}.", "X.title; X.effective"),
        ("T1", "TEXT", f"Senator Van Hollen asked whether Commerce \"{T['V3'][0]}\" (as heard, with the word the said twice) and said the Secretary \"{T['V2'][1]}\".", "S.V3; S.V2"),
        ("T2", "TEXT", f"For about four months after it was printed the rule required no exporter to comply: {unrequired} days, from {ap(D['printed'])} to {ap(D['compliance'])}.", "R.header; R.compliance; N.unrequired"),
        ("T3", "TEXT", f"The joint statement of the Commerce and Justice Departments says Commerce opened its investigation of Megaspeed in {N['opened']} and that Nvidia placed Megaspeed on its \"no sell\" list in {N['nosell']}; the middle of May to {N['nosell']} is a few weeks.", "J.date; J.opened; J.nosell; R.compliance"),
        ("T4", "TEXT", f"A rule named \"{N['title2']}\", issued by the Commerce Department's {N['agency']}, took effect {ap(D['effective2'])}.", "X.title; X.agency; X.effective"),
        ("T5", "TEXT", f"The Secretary told Senator Lummis at the same hearing: \"{T['L3'][0]}\"", "S.L3; T.lummis"),
        ("T6", "TEXT", f"In the committee's captions of the hearing the words COMPLIANCE DATE and MAY 15 stand in {nc if nc == nm else str(nc) + ' and ' + str(nm)} turns; control: DIFFUSION stands in {nd} turns.", "C.n.compliance_date; C.n.may15; C.n.diffusion"),
        ("T7", "TEXT", f"The senator said: \"{T['V2'][2]}\" The rule named \"{N['title2']}\" took effect {ap(D['effective2'])}.", "S.V2; X.title; X.effective"),
        ("T8", "TEXT", "The 2026 rule formally rescinds the diffusion rule's regulations, and the Commerce Department says in it that the diffusion rule has never been enforced.", "X.rescinds; X.never"),
        ("T9", "TEXT", BH2_SENTENCE, BH2_CITE),
        ("T10", "TEXT", f"People who name Anthropic as their employer gave Senator Van Hollen's committees ${int(float(MONEY['corrected_usd'])):,}.{MONEY['corrected_usd'].split('.')[1]} (reports received through Dec. 9, 2026).", "M.money"),
    ]
    write(HERE / "claims.tsv", ["n", "where", "sentence", "rests_on"], claims)

    st = lambda k: straight(P[k]["sentence"])
    opened = st("J.opened"); opened = opened[opened.index("the Department of Commerce initiated"):]
    tv = dict(v, T_V1=Q["V1"]["turn"], T_V2=Q["V2"]["turn"], SEC_BEFORE=", ".join(map(str, sec_before)),
              Q_V1_HAD=T["V1"][0], Q_V1_ANY=T["V1"][1], Q_V2_TORPEDO=T["V2"][0], Q_V3_ANNOUNCED=T["V3"][1], Q_V4=T["V4"][0], Q_K3_ANY=T["K3"][0],
              V3_REPLY=reply_v3(S), V2_NOTE=S["LH6-V2"]["note"], Q_R1=T["R1"][0], Q_R1B=T["R1b"][0],
              MONEY=f"${int(float(MONEY['corrected_usd'])):,}.{MONEY['corrected_usd'].split('.')[1]}", R_WORLDWIDE=st("R.worldwide"),
              P_TODAY=st("P.today"), P_INSTRUCTED=st("P.instructed"), R_COMPLIANCE=st("R.compliance"), R_EFFECTIVE=st("R.effective"), R_LPP=st("R.lpp"),
              R_TRAIN=st("R.train"), R_INFERENCE=st("R.inference"), X_NEVER=st("X.never"), X_RESCINDS=st("X.rescinds"), X_REMOTE=st("X.remote"),
              D_TODAY=st("D.today"), J_OPENED=opened, J_RECORDS=st("J.records"), J_NOSELL=st("J.nosell"), I_HOLD=st("I.hold"), I_JULY=st("I.july"),
              JOINT_DATE=ap(D["joint_date"]), SUP_DATE=ap(D["sup_date"]), PDF_DATE=ap(D["pdf_date"]), PDF_BEFORE=pdf_before, PDF_ZERO=pdf_zero, STOOD=stood,
              ACS=N["acs"], EFFECTIVE=N["effective"])
    for name in ("README", "LIMITS"):
        (HERE / (name + ".md")).write_text(fill((HERE / "build" / (name + ".template.md")).read_text(encoding="utf-8"), tv), encoding="utf-8")
    print(f"make_record: {len(turns)} turns; Van Hollen turns {Q['V1']['turn']} and {Q['V2']['turn']}; compliance {D['compliance']}, release page {D['announced']}: "
          f"{required} days required ({before} days before; by the PDF's date {D['pdf_date']}, {pdf_before} days before); strip {', '.join(p['date'] for p in spec['strip'])}; "
          f"caption turns: compliance date {nc}, May 15 {nm}, control diffusion {nd}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
