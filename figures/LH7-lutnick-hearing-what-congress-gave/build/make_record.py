#!/usr/bin/env python3
"""Make this entry's tables from the files in record/ and the two specs in build/.

    python3 -I -B build/make_record.py

Reads  record/committee_captions_lines.tsv (the Senate Banking Committee's webcast captions of Dec. 17, 2026),
       record/sound_reading_of_record_3_lh7.tsv (the keeper's reading of the hearing's lines against the sound, the file of
       record), record/sound_readings_public_3_lh7.tsv (its LH7 rows of the answers as returned: clip times),
       the texts build/make_pages.py made from the government PDFs, the two saved law pages (PLAW-118publ42.htm,
       PLAW-119publ4.htm), record/crops.tsv, record/member_cramer.tsv, record/member_money_cramer.tsv, build/spec.json and
       build/quotes_spec.tsv.
Writes record/turns.tsv, quotes.tsv, record.tsv, elements.tsv, claims.tsv.
Every number is read here from a held text by its sentence; nothing is typed. The $68 million is computed from two of them.
"""
import csv, hashlib, html as H, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
LABEL = re.compile(r"^((?:CHAIR|CHAIRMAN|SEN\.|SENATOR|SEC\.|SECRETARY|MR\.|MS\.|THE)\s+[A-Z][A-Z .'\-]{1,28}):\s*(.*)$")
FIX = {"SEN. MAST": "SEN. CORTEZ MASTO", "SEN. VAN SHOTTEN": "SEN. VAN HOLLEN"}
SOUND = "record/sound_reading_of_record_3_lh7.tsv"
PUBLIC = "record/sound_readings_public_3_lh7.tsv"
MONEY = "record/member_money_cramer.tsv"
BH2_SENTENCE = "20 of the 24 senators who questioned the Secretary of Commerce have money from Anthropic’s side"   # card 1 of BH2, letter for letter
BH2_CITE = "not counted here: card 1 of the entry BH2-senate-banking-lutnick-hearing-six-cards of this repository, whose sentence this is"
SAID = "YOU HAVE GIVEN ME $235 MILLION"            # the caption line of the Secretary's sentence the title quotes
TRIED = "BUT I HAVE TRIED"                         # the caption line where the sentence of claim T4 (LH7-L4b) begins
NEG_WORD, NEG_CONTROL = r"\bBUDGET", r"\bENTIT(?:Y|IES) LIST"   # claim T5: the word counted, and the control
CAPTION_TURNS = {"CAP.34": (34, "290 LAW-ENFORCEMENT AGENTS"), "CAP.661": (661, "290 LAW ENFORCEMENT OFFICIALS"),
                 "CAP.123": (123, "IS IT TRUE YOU'VE TAKEN BIS AGENTS OFF THE JOB AND ADDED THEM TO YOUR PERSONAL SECURITY DETILL?"),
                 "CAP.124": (124, "I DID NOT. THERE WAS A PERIOD OF TIME THAT PEOPLE WHO RUN THAT GROUP WERE VOLUNTEERS, BUT I WAS NOT INVOLVED. I DIDN'T KNOW."),
                 "CAP.125": (125, "YOU KIND OF KNOW WHO THE GUYS ARE."), "CAP.126": (126, "NO, I DIDN'T KNOW.")}
SWORN = "RAISE YOUR RIGHT HAND TO SWEAR YOU IN"
B26, B27, LAW, KES = "BUDGET-2026-APP-2-6.txt", "BUDGET-2027-APP-2-6.txt", "PLAW-119publ74.txt", "HHRG-119-FA00-Wstate-KesslerJ-20260714.txt"
K25 = "HHRG-119-FA19-Wstate-KesslerJ-20250612-U1.txt"
LET, P118, P1194 = "20260727_letter_to_bis_re_staffing_enforcement_reg_slowdown.txt", "PLAW-118publ42.htm", "PLAW-119publ4.htm"
PARA = r"For necessary expenses for export administration and national security activities of the Department of Commerce, [^$]*?\$13,500 [^$]*?"
# key, file, the sentence as the file prints it (white space aside), and where its numbers stand
PASSAGES = [
    ("B26.year", B26, r"Identification code 013–0300–0–1–999 (?P<b26y1>2024) actual (?P<b26y2>2025) est\. (?P<b26y3>2026) est\."),
    ("B26.amount", B26, PARA + r"otherwise established by law, \$(?P<b26>303,000,000), of which \$(?P<b26n>122,000,000) shall remain available until expended"),
    ("B26.note", B26, r"(?<=other governments\. )Note\.—This account is operating under the Full-Year Continuing Appropriations and Exten- ?sions Act, (?P<b26cr>2025) \(Division A of Public Law 119–4\)\."),
    ("B26.enf", B26, r"Identification code 013–0300–0–1–999 2024 actual 2025 est\. 2026 est\. Obligations by program activity: 0001 Management and policy coordination \.+ \d+ \d+ \d+ 0002 Export administration \.+ \d+ \d+ \d+ 0003 Export enforcement \.+ (?P<b26e1>\d+) (?P<b26e2>\d+) (?P<b26e3>\d+)"),
    ("B26.ba", B26, r"Identification code 013–0300–0–1–999 2024 actual(?:(?!Identification code).)*?4000 Budget authority, gross \.+ (?P<b26ba1>\d+) (?P<b26ba2>\d+) (?P<b26ba3>\d+)"),
    ("B27.year", B27, r"Identification code 013–0300–0–1–999 (?P<b27y1>2025) actual (?P<b27y2>2026) est\. (?P<b27y3>2027) est\."),
    ("B27.amount", B27, PARA + r"otherwise established by law, \$(?P<b27>450,000,000), of which \$(?P<b27n>180,000,000) shall remain available until expended"),
    ("B27.enf", B27, r"Identification code 013–0300–0–1–999 2025 actual 2026 est\. 2027 est\. Obligations by program activity: 0001 Management and policy coordination \.+ \d+ \d+ \d+ 0002 Export administration \.+ \d+ \d+ \d+ 0003 Export enforcement \.+ (?P<b27e1>\d+) (?P<b27e2>\d+) (?P<b27e3>\d+)"),
    ("L.title", LAW, r"Public Law (?P<lno>119–74) 119th Congress An Act Making consolidated appropriations for the fiscal year ending September 30, (?P<lfy>2026), and for other purposes\."),
    ("L.date", LAW, r"PUBLIC LAW 119–74—JAN\. (?P<lday>23), (?P<lyear>2026)"),
    ("L.short", LAW, r"This Act may be cited as the ‘‘Commerce, Justice, Science; Energy and Water Development; and Interior and Environment Appropriations Act, 2026''\."),
    ("L.sums", LAW, r"The following sums in this Act are appropriated, out of any money in the Treasury not otherwise appropriated, for the fiscal year ending September 30, 2026\."),
    ("L.heading", LAW, r"BUREAU OF INDUSTRY AND SECURITY OPERATIONS AND ADMINISTRATION For necessary expenses"),
    ("L.amount", LAW, PARA + r"otherwise established by law, \$(?P<l>235,000,000), of which \$(?P<ln>94,000,000) shall remain available until expended"),
    ("K25.who", K25, r"Bureau of Industry and Security HFAC - South and Central Asia Subcommittee Under Secretary Kessler Budget Hearing Testimony June (?P<k25day>12), (?P<k25year>2025)"),
    ("K25.request", K25, r"The (?P<k25fy>2026) President's Budget builds on these tremendous accomplishments by requesting \$(?P<k25m>303) million for BIS, the single largest investment in BIS history and one that will significantly bolster our ability to protect national security\."),
    ("K25.agents", K25, r"Specifically, we would hire almost (?P<k25a>200) Export Enforcement Special Agents stationed across the United States and responsible for apprehending and charging criminals who seek to profit by unlawfully transmitting American technologies to our adversaries\."),
    ("K.who", KES, r"Under Secretary of Commerce for Industry and Security Jeffrey I\. Kessler House Foreign Affairs Committee \S+ BIS Budget: the AI Arms Race and the ICTS Office\S? July (?P<kday>14), (?P<kyear>2026)"),
    ("K.request", KES, r"That is why the President's Budget requests an increase for BIS's enforcement unit, from \$(?P<k122>122) million in FY(?P<kfy1>26) to \$(?P<k301>301) million in FY(?P<kfy2>27) – a (?P<k147>147)% increase\."),
    ("K.positions", KES, r"This would enable the enforcement unit to increase from (?P<k299>299) positions to (?P<k669>669) positions\."),
    ("W.date", LET, r"^July (?P<wday>29), (?P<wyear>2026)"),
    ("W.from", LET, r"As the Ranking Member of the Senate Committee on Banking, Housing, and Urban Affairs, and to inform the Committee's oversight of the Export Control Reform Act \(ECRA\)'s implementation, I write to request information"),
    ("W.signed", LET, r"Sincerely, Elizabeth Warren Ranking Member"),
    ("W.staff", LET, r"The Department of Commerce has lost roughly (?P<w20>20)% of its staff – contributing to major delays in standard BIS activities\."),
    ("P118.title", P118, r"Public Law 118-42 118th Congress An Act Making consolidated appropriations for the fiscal year ending September 30, (?P<p118fy>2024), and for other purposes\."),
    ("P118.amount", P118, r"Bureau of Industry and Security operations and administration " + PARA + r"otherwise established by law, \$(?P<p118>191,000,000), of which \$(?P<p118n>76,000,000) shall remain available until expended"),
    ("P1194.title", P1194, r"Public Law 119-4 119th Congress An Act Making further continuing appropriations and other extensions for the fiscal year ending September 30, (?P<p1194fy>2025), and for other purposes\."),
    ("P1194.level", P1194, r"Sec\. 1101\. \(a\) Such amounts as may be necessary, at the level specified in subsection \(c\) and under the authority and conditions provided in applicable appropriations Acts for fiscal year 2024, for projects or activities"),
    ("P1194.cjs", P1194, r"\(2\) The Commerce, Justice, Science, and Related Agencies Appropriations Act, 2024 \(division C of Public Law 118-42\)"),
]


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


def pages_of(name):
    """The held text as pages, each flattened (white space to one space, curly apostrophes straight)."""
    raw = (REC / name).read_text(encoding="utf-8")
    if name.endswith(".htm"):
        raw = H.unescape(re.sub(r"<[^>]+>", " ", raw))
    return [" ".join(p.split()).replace("’", "'") for p in raw.split("\f")]


def passages():
    """Each passage found in its held text (pages joined, so a sentence may run over a page break): key -> (file, the
    page or pages of the file, sentence, numbers)."""
    out, cache = {}, {}
    for key, name, pat in PASSAGES:
        if name not in cache:
            pages = pages_of(name); flat, starts = "", []
            for pg in pages:
                starts.append(len(flat)); flat += pg + " "
            cache[name] = (flat, starts)
        flat, starts = cache[name]
        m = re.search(pat, flat, re.S)
        assert m, f"{key}: the sentence is not in record/{name}"
        a = max(i for i, s in enumerate(starts) if s <= m.start()) + 1
        b = max(i for i, s in enumerate(starts) if s <= m.end() - 1) + 1
        out[key] = {"file": "record/" + name, "page": str(a) if a == b else f"{a} to {b}", "sentence": m.group(0), "numbers": m.groupdict()}
    return out


def money(s):
    return int(s.replace(",", ""))


def bis_named_in_continuing_act():
    """How often the saved text of Public Law 119-4 names the Bureau, with the same search on Public Law 118-42 as control."""
    pat = re.compile(r"Industry and Security", re.I)
    return len(pat.findall(" ".join(pages_of(P1194)))), len(pat.findall(" ".join(pages_of(P118))))


PUBLIC_SOURCE_SHA = "b4bbdb92708f04ad592a67c172f13a3798b2d4a9be26ab72a91b532f283da9e5"


def sound_rows():
    return {r["id"]: r for r in tsv(HERE / SOUND)}


def quote_specs():
    return list(tsv(HERE / "build" / "quotes_spec.tsv"))


def row_text(q):
    return q["card_row"]


def pieces_of_row(text):
    """The quoted pieces of a row: each stretch between a pair of quotation marks (the three dots of a cut stand outside
    the marks, between two pieces)."""
    return [x.strip() for x in re.findall(r'"([^"]*)"', text.replace("[[", "").replace("]]", "")) if x.strip()]


def secs(hms):
    h, m, s = hms.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def caption_line(lines, words):
    """The first caption line that carries the words (white space and marks aside): (time, text)."""
    w = norm(words)
    return next((t, text) for t, _, text in lines if w in norm(text))


def counts(turns):
    """Claim T5: the turns whose captions carry the word BUDGET, and the control (ENTITY LIST or ENTITIES LIST)."""
    senator = lambda t: t["speaker"].startswith(("SEN.", "CHAIR "))
    word = [t for t in turns if re.search(NEG_WORD, t["text"])]
    ctrl = [t for t in turns if re.search(NEG_CONTROL, t["text"])]
    return {"word_turns": len(word), "word_secretary": sum(t["speaker"] == "SEC. LUTNICK" for t in word), "word_senator": sum(map(senator, word)),
            "word_turn_list": [t["turn"] for t in word], "control_turns": len(ctrl), "control_not_secretary": sum(t["speaker"] != "SEC. LUTNICK" for t in ctrl)}


def public_rows():
    return {r["id"]: r for r in tsv(HERE / PUBLIC)}


def highlights(text):
    return re.findall(r"\[\[(.*?)\]\]", text)


def party(ps):
    p, s = ps.split("-")
    return f"{p}-{s[0]}.{s[1]}."


def resolved_spec():
    """build/spec.json with the hearing's words put in from build/quotes_spec.tsv (the one file that holds them)."""
    spec = json.loads((HERE / "build" / "spec.json").read_text())
    Q = {q["id"]: q for q in quote_specs()}
    spec["headline"] = [[t.replace("{L1.title}", Q["L1"]["title_quote"]), k] for t, k in spec["headline"]]
    for r in spec["rows"]:
        if r.get("quote_id") in Q:
            r["text"] = row_text(Q[r["quote_id"]])
    return spec


def figures(P):
    """The card's figures, in dollars, read from the held texts; and the difference the big number gives."""
    req26, law26, req27 = money(P["B26.amount"]["numbers"]["b26"]), money(P["L.amount"]["numbers"]["l"]), money(P["B27.amount"]["numbers"]["b27"])
    return {"req26": req26, "law26": law26, "req27": req27, "gap": req26 - law26}


def main():
    lines, turns = committee_turns()
    with open(REC / "turns.tsv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["turn", "start", "end", "speaker", "label_as_captioned", "text"])
        for t in turns:
            w.writerow([t["turn"], t["start"], t["end"], t["speaker"], t["label"], t["text"]])
    P = passages(); F = figures(P)
    S = sound_rows()
    M = tsv(REC / "member_cramer.tsv")[0]
    crops = tsv(REC / "crops.tsv")
    spec = resolved_spec()
    sworn = next(t for t in turns if SWORN in t["text"])
    capsha, soundsha = sha(REC / "committee_captions_lines.tsv"), sha(HERE / SOUND)

    quotes, qturn = [], {}
    for q in quote_specs():
        cap = norm(q["caption_words"])
        turn = next(t for t in turns if cap in norm(t["text"]))
        prev = next(t for t in turns if t["turn"] == turn["turn"] - 1)
        qturn[q["id"]] = (turn, prev)
        ids = [x.strip() for x in q["sound_ids"].split("|")]
        printed = pieces_of_row(q["card_row"]) + ([q["title_quote"]] if q["title_quote"] else []) if q["card_row"] else []
        printed_limits = [x for x in q["printed_in_limits"].split(" | ") if x.strip()]
        quotes.append({"id": q["id"], "speaker": q["speaker"], "sound_ids": " | ".join(ids), "turn": turn["turn"], "turn_start": turn["start"],
                       "turn_end": turn["end"], "turn_before": f"{prev['turn']} ({prev['speaker']})", "sworn_in_turn": sworn["turn"],
                       "committee_captions": cap, "sound_reading": " | ".join(S[i]["as_heard"] for i in ids),
                       "sound_note": " | ".join(S[i]["note"] for i in ids), "not_settled_by_the_sound": " | ".join(S[i]["not_settled_by_the_sound"] for i in ids),
                       "printed_on_the_card": " | ".join(printed), "printed_in_limits": " | ".join(printed_limits),
                       "kept_out_of_the_quotation": q["kept_out_of_the_quotation"]})
    write(HERE / "quotes.tsv", list(quotes[0].keys()), quotes)

    def prow(key, value, note=""):
        p = P[key]
        return (key, value, f"{p['file']}, {'pages' if ' to ' in p['page'] else 'page'} {p['page']} of the file: \"{p['sentence']}\"" + (" " + note if note else ""), sha(HERE / p["file"]))
    def srow(key, sid):
        r = S[sid]
        return (key, sid, f"{SOUND}, row {sid}, as_heard: \"{r['as_heard']}\"" + (f" (note: {r['note']})" if r["note"] else ""), soundsha)
    N = {k: v for p in P.values() for k, v in p["numbers"].items()}
    t1, p1 = qturn["L1"]
    idx = sworn["text"].find("SECRETARY LUTNICK")
    named, control = bis_named_in_continuing_act()
    PB = public_rows()
    MN = tsv(REC / "member_money_cramer.tsv")[0]
    C = counts(turns)
    turn_of = {t["turn"]: t for t in turns}
    first_t, _, first_text = lines[0]
    said_t, said_text = caption_line(lines, SAID)
    tried_t, tried_text = caption_line(lines, TRIED)
    el_s = int(secs(said_t) - secs(first_t))
    tr_s = int(secs(said_t) - secs(tried_t))
    tried_turn = next(t for t in turns if norm("I HAVE TRIED TO DOUBLE THEIR BUDGET") in norm(t["text"]))
    tried_prev = turn_of[tried_turn["turn"] - 1]
    rec = [
        ("H.date", "2026-12-17", "the hearing's date", ""),
        ("H.sworn", "yes", f"turn {sworn['turn']} ({sworn['speaker']}, webcast {sworn['start']}), as captioned: \"{sworn['text'][max(0, idx):][:260]}\"", capsha),
        ("T.quoted", f"turn {t1['turn']}", f"the Secretary's quoted turn, turn {t1['turn']} ({t1['speaker']}, webcast {t1['start']} to {t1['end']}), answers turn {p1['turn']} ({p1['speaker']}); the witness was sworn in turn {sworn['turn']}", capsha),
        ("M.cramer", M["party_state"], f"record/member_cramer.tsv: {M['senator']}, {M['party_state']}, a member of the committee who spoke at the hearing ({M['spoke']}), labelled {M['label_as_captioned']}", sha(REC / "member_cramer.tsv")),
        srow("S.L2", "LH7-L2"), srow("S.L2b", "LH7-L2b"), srow("S.L3", "LH7-L3"), srow("S.L3b", "LH7-L3b"), srow("S.L4b", "LH7-L4b"), srow("S.L5", "LH7-L5"),
        ("S.public", str(len(PB)), f"{PUBLIC}: the {len(PB)} rows of the keeper's table of the answers as returned (sound_readings_public_3.tsv, sha256 "
         f"{PUBLIC_SOURCE_SHA}, sources.tsv row S12) whose id begins LH7-: {', '.join(PB)}", sha(HERE / PUBLIC)),
        ("CAP.elapsed", f"{el_s // 3600} hours {el_s % 3600 // 60} minutes", f"the committee captions' clock: the first caption line starts at {first_t} "
         f"(\"{first_text}\"), the line \"{said_text}\" at {said_t}; {el_s} seconds apart", capsha),
        ("CAP.tried", f"{tr_s // 60} minutes {tr_s % 60} seconds", f"the committee captions' clock: the line \"{tried_text}\" (sound line LH7-L4b) at {tried_t}, "
         f"in turn {tried_turn['turn']} ({tried_turn['speaker']}), which answers turn {tried_prev['turn']} ({tried_prev['speaker']}); the line \"{said_text}\" at {said_t}", capsha),
        ("CAP.budget", f"{C['word_turns']}; {C['word_secretary']}; {C['word_senator']}", f"turns of the committee's captions whose text carries the word BUDGET "
         f"(search {NEG_WORD}): {C['word_turns']} (turns {', '.join(map(str, C['word_turn_list']))}); of them the Secretary's {C['word_secretary']}, a senator's "
         f"(labels SEN. or CHAIR) {C['word_senator']}", capsha),
        ("CAP.control", f"{C['control_turns']}; {C['control_not_secretary']}", f"control for CAP.budget, the same count on {NEG_CONTROL} (ENTITY LIST or ENTITIES LIST): "
         f"{C['control_turns']} turns, {C['control_not_secretary']} of them not the Secretary's", capsha),
        *[(key, f"turn {n}", f"turn {n} ({tt['speaker']}, labelled {tt['label']}, webcast {tt['start']} to {tt['end']}), as captioned, uncorrected and not read against "
           f"the sound, carries: {words}", capsha) for key, (n, words), tt in ((k, v, turn_of[v[0]]) for k, v in CAPTION_TURNS.items())],
        ("MONEY.cramer", f"{MN['corrected_usd']}; {MN['corrected_lines']}; {MN['people']}", f"{MONEY}: the row cramer of {MN['read_from']}/member_totals.tsv "
         f"(sha256 {MN['member_totals_sha256']}): {MN['corrected_lines']} lines, {MN['corrected_usd']} dollars after the corrections; {MN['people']} people by "
         f"name in its employee_gifts.tsv (sha256 {MN['employee_gifts_sha256']}); the note's sentence: \"{MN['note_sentence']}\"", sha(REC / "member_money_cramer.tsv")),
        prow("B26.year", f"{N['b26y1']}; {N['b26y2']}; {N['b26y3']}", "(the columns of the Bureau's table: the last is the year the budget asks for)"),
        prow("B26.amount", f"{N['b26']}; {N['b26n']}"),
        prow("B26.note", N["b26cr"]),
        prow("B26.enf", f"{N['b26e1']}; {N['b26e2']}; {N['b26e3']}", "(obligations for export enforcement, in millions of dollars: 2024 actual, 2025 estimate, 2026 estimate)"),
        prow("B26.ba", f"{N['b26ba1']}; {N['b26ba2']}; {N['b26ba3']}", "(budget authority, gross, in millions of dollars: 2024 actual, 2025 estimate, 2026 estimate)"),
        prow("B27.year", f"{N['b27y1']}; {N['b27y2']}; {N['b27y3']}"),
        prow("B27.amount", f"{N['b27']}; {N['b27n']}"),
        prow("B27.enf", f"{N['b27e1']}; {N['b27e2']}; {N['b27e3']}", "(obligations for export enforcement, in millions of dollars: 2025 actual, 2026 estimate, 2027 estimate)"),
        prow("L.title", f"{N['lno']}; {N['lfy']}"),
        prow("L.date", f"{N['lday']}; {N['lyear']}"),
        prow("L.short", "the law's short title"),
        prow("L.sums", "the fiscal year the sums are for"),
        prow("L.heading", "the paragraph's heading"),
        prow("L.amount", f"{N['l']}; {N['ln']}"),
        ("F.gap", str(F["gap"]), f"computed: {N['b26']} (B26.amount) less {N['l']} (L.amount)", ""),
        prow("K25.who", f"{N['k25day']}; {N['k25year']}"),
        prow("K25.request", f"{N['k25fy']}; {N['k25m']}"),
        prow("K25.agents", N["k25a"]),
        ("F.k25", str(int(N["k25m"]) * 1_000_000), f"the testimony's {N['k25m']} million (K25.request) in dollars; equal to the {N['b26']} of the fiscal 2026 Budget Appendix (B26.amount)", ""),
        prow("K.who", f"{N['kday']}; {N['kyear']}"),
        prow("K.request", f"{N['k122']}; {N['k301']}; {N['k147']}"),
        prow("K.positions", f"{N['k299']}; {N['k669']}"),
        prow("W.date", f"{N['wday']}; {N['wyear']}", "(the date the letter carries; its file name carries 20260727)"),
        prow("W.from", "the letter's sender"),
        prow("W.signed", "the letter's signature"),
        prow("W.staff", N["w20"]),
        prow("P118.title", N["p118fy"]),
        prow("P118.amount", f"{N['p118']}; {N['p118n']}"),
        prow("P1194.title", N["p1194fy"]),
        prow("P1194.level", "fiscal 2025 at the fiscal 2024 level"),
        prow("P1194.cjs", "the fiscal 2024 Act it continues"),
        ("P1194.bis", str(named), f"how often the saved text of {P1194} names \"Industry and Security\" (a line of its own for the Bureau); control: the same search finds {control} in {P118}", sha(REC / P1194)),
    ]
    for c in crops:
        rec.append((f"C.{c['crop'].split('.')[0]}", f"page {c['page_of_the_file']} of {c['file']}, {c['lines_kept']} lines",
                    f"the crop shows whole lines from \"{c['first_line_kept']}\" to \"{c['last_line_kept']}\"; under the highlight: \"{c['words_under_the_highlight']}\"", sha(REC / "crops.tsv")))
    write(HERE / "record.tsv", ["key", "value", "basis", "read_from_sha256"], rec)

    el = [("kicker", "kicker", spec["kicker"], "H.date"),
          ("title.ink", "title", spec["headline"][0][0].strip(), "quote L1; S.L3; T.quoted"),
          ("title.second", "title", spec["headline"][1][0].strip(), "B26.amount; K25.request")]
    for i, r in enumerate(spec["rows"], 1):
        q = r["quote_id"]
        el.append((f"row{i}.who", "row", r["who"], "quotes.tsv L1" if q == "L1" else "K25.who"))
        if r.get("when"):
            el.append((f"row{i}.when", "row", r["when"], "T.quoted; M.cramer; H.sworn" if q == "L1" else "K25.who"))
        el.append((f"row{i}.text", "row", r["text"].replace("[[", "").replace("]]", ""), "quotes.tsv L1; S.L2; S.L3" if q == "L1" else "K25.request; K25.agents"))
        for j, h in enumerate(highlights(r["text"]), 1):
            el.append((f"row{i}.highlight{j}", "highlight", h, "quotes.tsv L1; S.L3: the words the title rests on" if q == "L1" else
                       ("K25.request; F.k25: the request the title's second sentence rests on" if j == 1 else "K25.agents: what the request was for")))
    b = spec["bars"]
    el.append(("bars.head", "bars", b["head"], "B26.amount; L.amount; B27.amount"))
    for i, x in enumerate(b["items"], 1):
        el.append((f"bars.{i}.when", "bars", x["when"], x["key"]))
        el.append((f"bars.{i}.who", "bars", x["who"], x["key"]))
        el.append((f"bars.{i}.value", "bars", x["text"], x["key"]))
        el.append((f"bars.{i}.doc", "bars", x["doc"], x["key"]))
        el.append((f"bars.{i}.bar", "bars", f"(a bar {x['value']} long on the scale of {max(y['value'] for y in b['items'])}{', accent' if x.get('accent') else ', grey'})", x["key"]))
    el += [("big.rule", "big", "(the accent rule beside the number)", "F.gap"), ("big.num", "big", spec["number"], "F.gap"),
           ("big.label", "big", spec["number_label"], "B26.amount; L.amount")]
    for k, c in enumerate(spec["crops"], 1):
        for img in c["images"]:
            n = img.split(".")[0]
            el.append((f"{n}.picture", "crop", img, "C." + n))
            cr = next(x for x in crops if x["crop"] == img)
            for j, h in enumerate([x for x in cr["words_under_the_highlight"].split(" | ") if x], 1):
                el.append((f"{n}.highlight{j}", "highlight", h, "C." + n))
        if c.get("gap"):
            el.append((f"crops{k}.gap", "crop", "...", "the lines between the two pieces are left out"))
        el.append((f"crops{k}.caption", "crop", c["caption"], "L.title" if k == 1 else "B26.amount"))
    for i, x in enumerate(spec.get("foot_small", []), 1):
        el.append((f"foot.small{i}", "foot", x, "sources.tsv"))
    write(HERE / "elements.tsv", ["element_id", "part", "text", "rests_on"], el)

    mil = lambda d: d // 1_000_000
    claims = [
        (1, "CARD", f"At the hearing, under oath, answering Senator Cramer, the Secretary said: \"{quote_specs()[0]['title_quote']}\"", "quote L1; S.L3; T.quoted; H.sworn; M.cramer"),
        (2, "CARD", f"The President's Budget for fiscal {N['b26y3']} asked ${mil(F['req26'])} million for the Bureau of Industry and Security, operations and administration.", "B26.amount; B26.year"),
        (3, "CARD", f"Congress enacted ${mil(F['law26'])} million for the same paragraph for fiscal {N['lfy']}, in Public Law {N['lno'].replace('–', '-')}.", "L.amount; L.title; L.heading"),
        (4, "CARD", f"The enacted sum is ${mil(F['gap'])} million less than the request.", "F.gap"),
        (5, "CARD", f"The President's Budget for fiscal {N['b27y3']} asks ${mil(F['req27'])} million for the same paragraph.", "B27.amount; B27.year"),
        (6, "CARD", f"The Under Secretary's written testimony of June {N['k25day']}, {N['k25year']}: the {N['k25fy']} President's Budget requested ${N['k25m']} million for BIS, the same sum as the Budget Appendix's; with it the Bureau would hire almost {N['k25a']} Export Enforcement Special Agents.", "K25.who; K25.request; K25.agents; F.k25; B26.amount"),
        ("T1", "TEXT", f"When the Secretary said it the hearing had run almost three hours: {el_s // 3600} hours {el_s % 3600 // 60} minutes by the committee captions' clock, from the first turn's start to the start of the line the title quotes.", "CAP.elapsed"),
        ("T2", "TEXT", f"The Under Secretary's written testimony of July {N['kday']}, {N['kyear']}: the budget requests an increase for the enforcement unit from ${N['k122']} million in FY{N['kfy1']} to ${N['k301']} million in FY{N['kfy2']}, \"a {N['k147']}% increase\", from {N['k299']} positions to {N['k669']} positions.", "K.who; K.request; K.positions"),
        ("T3", "TEXT", f"Public Law {N['lno'].replace('–', '-')} is dated Jan. {N['lday']}, {N['lyear']} (its page header).", "L.date; L.title"),
        ("T4", "TEXT", f"The Secretary to Senator Cramer a few minutes earlier ({tr_s // 60} minutes by the captions' clock), as heard: \"I have tried to double their budget.\"", "S.L4b; CAP.tried"),
        ("T5", "TEXT", f"In the committee's captions the word BUDGET stands in {C['word_turns']} turns, {('both' if C['word_turns'] == 2 else 'all') if C['word_secretary'] == C['word_turns'] else str(C['word_secretary']) + ' of them'} the Secretary's, and in {C['word_senator']} turns of a senator; control: ENTITY LIST or ENTITIES LIST stands in {C['control_turns']} turns, {C['control_not_secretary']} of them not the Secretary's.", "CAP.budget; CAP.control"),
        ("T6", "TEXT", BH2_SENTENCE + ".", BH2_CITE),
        ("T7", "TEXT", f"People who name Anthropic as their employer gave Senator Cramer's committees ${float(MN['corrected_usd']):,.2f} ({MN['corrected_lines']} gifts, {MN['people']} people; reports received through {re.search(r"to (Dec\. \d+, \d+)\.$", MN['note_sentence']).group(1)}), by the members' table of the note PN3-note-on-the-members-table-corrected-on-dec-18 of this repository. The card prints no money.", "MONEY.cramer"),
    ]
    write(HERE / "claims.tsv", ["n", "where", "sentence", "rests_on"], claims)
    print(f"make_record: {len(turns)} turns; BUDGET in {C['word_turns']} turns (control {C['control_turns']}); sworn in turn {sworn['turn']}; quoted turn {t1['turn']} after {p1['speaker']}; requested {F['req26']}, "
          f"enacted {F['law26']}, gap {F['gap']}, fiscal 2027 request {F['req27']}; Bureau named in Public Law 119-4 {named} times (control {control})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
