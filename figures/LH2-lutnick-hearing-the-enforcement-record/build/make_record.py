#!/usr/bin/env python3
"""Make this entry's tables from the files in record/ and the two specs in build/.

    python3 -I -B build/make_record.py

Reads  record/committee_captions_lines.tsv (the Senate Banking Committee's webcast captions of Dec. 17, 2026),
       record/sound_reading_of_record_1.tsv (the lines as read against the sound of the committee's webcast),
       the three texts build/make_pages.py made from the held PDFs (the Bureau of Industry and Security's annual reports for
       fiscal 2025 and 2023, the Secretary's written testimony), record/crop.tsv (what the crop shows),
       record/cspan_checks.tsv (counts made from C-SPAN's captions, which are not held here),
       build/spec.json (what the card prints) and build/quotes_spec.tsv (the quotation of the hearing).
Writes record/turns.tsv, record/said_aloud.tsv, quotes.tsv, record.tsv, elements.tsv, claims.tsv.
Every number is read here from a held text by its sentence; nothing is typed.
"""
import csv, hashlib, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
LABEL = re.compile(r"^((?:CHAIR|CHAIRMAN|SEN\.|SENATOR|SEC\.|SECRETARY|MR\.|MS\.|THE)\s+[A-Z][A-Z .'\-]{1,28}):\s*(.*)$")
FIX = {"SEN. MAST": "SEN. CORTEZ MASTO", "SEN. VAN SHOTTEN": "SEN. VAN HOLLEN"}
FY25, FY23, TEST = "fy2025-bis-annual-report", "bis-fiscal-year-2023-annual-report", "Lutnick-Testimony-12-17-26"
# each figure the card or the text uses: key, file, the sentence as the file prints it (white space aside), and where its numbers stand
PASSAGES = [
    ("P.penalties", FY25, r"In calendar year 2025, BIS imposed penalties of approximately \$(?P<pen2025>324) million \(civil and criminal\)\. This is an (?P<fold>18)-fold increase in the penalties collected in 2024, which were approximately \$(?P<pen2024>16) million\."),
    ("P.civil", FY25, r"1\. Administrative Penalties Imposed: (?:Bureau of Industry and Security \| \d+ FY 2025 Annual Report )?Calendar Year 2025 – \$(?P<civil2025>108) million Calendar Year 2024 – \$(?P<civil2024>10) million"),
    ("P.criminal", FY25, r"2\. Criminal Fines, Forfeitures, and Restitution: Calendar year 2025 – \$(?P<crim2025>216) million Calendar year 2024 – \$(?P<crim2024>6) million"),
    ("P.indictments", FY25, r"3\. Indictments and Arrests: Calendar year 2025 – (?P<ind2025>162) indictments Calendar year 2024 – (?P<ind2024>112) indictments"),
    ("P.checks2025", FY25, r"In FY25, BIS completed (?P<euc2025>1,840) end-use checks in (?P<countries>73) countries\."),
    ("P.cadence", FY25, r"BIS closed out landmark enforcement actions, such as a \$(?P<cadence>95) million penalty on Cadence Design Systems for exporting Electronic Design Automation \(EDA\) software and hardware to Entity List parties\."),
    ("P.h20", FY25, r"BIS restricted the export of the Nvidia H20 and equivalent chips, which the Biden Administration had allowed to be exported unlicensed and uncontrolled\."),
    ("P.checks2023", FY23, r"In FY 2023, BIS completed (?P<euc2023>1,509) end-use checks in 62 countries, the highest number in BIS history\."),
    ("P.civil2023", FY23, r"the imposition of a total of \$(?P<civil2023>303,401,583) in civil penalties in FY 2023\."),
    ("P.testimony", TEST, r"export control penalties grew from \$(?P<t2024>16) million in 2024 to \$(?P<t2025>324) million in 2025 – a (?P<tfold>20)-fold increase from the last administration to ours\."),
]
# the figures searched for in the hearing's captions (said aloud or not), and words that show the search can find such talk
FIGURES = re.compile(r"\b324\b|\b16 MILLION\b|18[- ]FOLD|EIGHTEEN[- ]FOLD|20[- ]FOLD|TWENTY[- ]FOLD|\b20X\b|\b162\b|\b112\b|\b1,?840\b|\b1,?509\b|\b95 MILLION\b|CADENCE")
SEARCHED = "324; 16 MILLION; 18-FOLD; 20-FOLD; 20X; 162; 112; 1,840; 1,509; 95 MILLION; CADENCE"
NEAR = re.compile(r"\b20 TIMES\b")
CONTROLS = {"PENALT": re.compile(r"PENALT"), "INDICTMENT": re.compile(r"INDICTMENT"), "END-USE CHECK": re.compile(r"END[- ]USE CHECK")}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9$%' ]+", " ", s.upper().replace("’", "'"))).strip()


def tsv(path):
    return list(csv.DictReader(Path(path).open(encoding="utf-8"), delimiter="\t"))


def write(path, cols, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c, "") if isinstance(r, dict) else r[i] for i, c in enumerate(cols)])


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


def passages():
    """Each passage found in its held text: key -> (file, page of the file, the sentence as printed, the numbers in it)."""
    out = {}
    for key, name, pat in PASSAGES:
        pages = (REC / (name + ".txt")).read_text(encoding="utf-8").split("\f")
        flat, starts, pos = "", [], 0
        for p in pages:
            f = " ".join(p.split()); starts.append(len(flat)); flat += f + " "
        m = re.search(pat, flat)
        assert m, f"{key}: the sentence is not in record/{name}.txt"
        page = max(i for i, s in enumerate(starts) if s <= m.start()) + 1
        out[key] = {"file": "record/" + name + ".txt", "page": page, "sentence": m.group(0), "numbers": m.groupdict()}
    return out


def said_aloud(turns):
    """Turns of the committee's captions that carry one of the figures, the near hits, and the controls."""
    hits = [(t, m.group(0)) for t in turns for m in FIGURES.finditer(t["text"])]
    near = [(t, m.group(0)) for t in turns for m in NEAR.finditer(t["text"])]
    ctl = {k: sorted({t["turn"] for t in turns if p.search(t["text"])}) for k, p in CONTROLS.items()}
    return hits, near, ctl


def highlights(text):
    return re.findall(r"\[\[(.*?)\]\]", text)


def number(s):
    return int(str(s).replace(",", ""))


def main():
    lines, turns = committee_turns()
    write(REC / "turns.tsv", ["turn", "start", "end", "speaker", "label_as_captioned", "text"], [dict(t, label_as_captioned=t["label"]) for t in turns])
    P = passages()
    N = {k: v for p in P.values() for k, v in p["numbers"].items()}
    cs = {r["key"]: r["value"] for r in tsv(REC / "cspan_checks.tsv")}
    crop = tsv(REC / "crop.tsv")[0]
    hits, near, ctl = said_aloud(turns)
    phrase = {n: len(re.findall("highest number", " ".join((REC / (n + ".txt")).read_text(encoding="utf-8").split()))) for n in (FY25, FY23)}
    write(REC / "said_aloud.tsv", ["kind", "turn", "clock", "speaker", "found", "words_around"],
          [("figure", t["turn"], t["start"], t["speaker"], f, t["text"][max(0, t["text"].find(f) - 90):t["text"].find(f) + 90]) for t, f in hits]
          + [("near hit, another matter", t["turn"], t["start"], t["speaker"], f, t["text"][max(0, t["text"].find(f) - 90):t["text"].find(f) + 90]) for t, f in near]
          + [("control " + k, n, next(t["start"] for t in turns if t["turn"] == n), next(t["speaker"] for t in turns if t["turn"] == n), k, "") for k, v in ctl.items() for n in v])

    # the quotation: the committee's captions, the reading against the sound, what is printed
    heard = {r["id"]: r for r in tsv(REC / "sound_reading_of_record_1.tsv")}
    quotes = []
    for q in tsv(HERE / "build" / "quotes_spec.tsv"):
        cap = norm(q["caption_words"])
        turn = next(t for t in turns if cap in norm(t["text"]))
        sworn = next(t for t in turns if "RAISE YOUR RIGHT HAND TO SWEAR YOU IN" in t["text"])
        s = heard[q["sound_id"]]
        quotes.append({"id": q["id"], "speaker": q["speaker"], "turn": turn["turn"], "turn_start": turn["start"], "turn_end": turn["end"],
                       "before_the_witness_is_sworn": "yes" if turn["turn"] < sworn["turn"] else "no", "committee_captions": cap,
                       "sound_reading": s["as_heard"], "sound_differs_from_the_committee_track": s["differs_from_the_committee_track"],
                       "not_settled_by_the_sound": s["not_settled_by_the_sound"], "sound_readings": s["readings"],
                       "printed_on_the_card": q["printed_on_the_card"], "printed_in_the_text": q["printed_in_the_text"],
                       "kept_out_of_the_quotation": q["kept_out_of_the_quotation"]})
    write(HERE / "quotes.tsv", list(quotes[0].keys()), quotes)
    w = quotes[0]

    def row(key, value, basis):
        p = P[key]
        return (key, value, f"{p['file']}, page {p['page']} of the file: {p['sentence']}" + (" " + basis if basis else ""), sha(HERE / p["file"]))
    rec = [
        ("H.date", "2026-12-17", "the hearing's date", ""),
        ("T.opening", f"turn {w['turn']}", f"Senator Warren's turn {w['turn']} (webcast {w['turn_start']} to {w['turn_end']}) stands before the turn in which the witness is sworn: the opening statement", sha(REC / "committee_captions_lines.tsv")),
        row("P.penalties", f"${N['pen2025']} million; ${N['pen2024']} million; {N['fold']}-fold", ""),
        row("P.civil", f"${N['civil2025']} million; ${N['civil2024']} million", "(the administrative part of the penalties)"),
        row("P.criminal", f"${N['crim2025']} million; ${N['crim2024']} million", "(the criminal part)"),
        row("P.indictments", f"{N['ind2025']}; {N['ind2024']}", ""),
        row("P.checks2025", N["euc2025"], "(fiscal 2025)"),
        row("P.checks2023", N["euc2023"], "(fiscal 2023)"),
        row("P.civil2023", "$" + N["civil2023"], "(fiscal 2023, civil penalties alone)"),
        row("P.cadence", f"${N['cadence']} million", ""),
        row("P.h20", "the H20", ""),
        row("P.testimony", f"${N['t2024']} million; ${N['t2025']} million; {N['tfold']}-fold", "(the written testimony)"),
        ("C.crop", f"page {crop['page_of_the_file']} of {crop['file']}", "the crop shows the line \"" + crop["line_kept_above"] + "\" and, under the highlight: " + crop["words_under_the_highlight"], sha(REC / "crop.tsv")),
        ("N.said_aloud", len({t["turn"] for t, _ in hits}), "turns of the committee's captions that carry one of the figures (searched: " + SEARCHED + ")"
         + ("; near hits on another matter: " + "; ".join(f"turn {t['turn']} ({t['speaker']}: \"{f}\")" for t, f in near) if near else "")
         + "; the controls are found: " + "; ".join(f"{k} in {len(v)} turns" for k, v in ctl.items()), sha(REC / "committee_captions_lines.tsv")),
        ("N.highest_phrase", f"{phrase[FY25]}; {phrase[FY23]}", "times the words \"highest number\" stand in the text of the report for fiscal 2025, and in the text of the report for fiscal 2023 (the control)", sha(REC / (FY25 + ".txt"))),
        ("N.said_aloud_cspan", cs["figures.turns"], f"the same search on C-SPAN's captions; its controls are found: PENALT in {cs['control.penalt.turns']} turns, INDICTMENT in {cs['control.indictment.turns']} turns", sha(REC / "cspan_checks.tsv")),
    ]
    write(HERE / "record.tsv", ["key", "value", "basis", "read_from_sha256"], rec)

    spec = json.loads((HERE / "build" / "spec.json").read_text())
    rests = [("P.penalties", "P.penalties"), ("P.indictments", "P.indictments"), ("P.checks2023", "P.checks2025")]
    el = [("kicker", "kicker", spec["kicker"], "H.date"),
          ("title", "title", "".join(t for t, _ in spec["headline"]), "quote W4; P.penalties"),
          ("big.num", "big", spec["number"], "P.penalties"), ("big.label", "big", spec["number_label"], "P.penalties")]
    for i, r in enumerate(spec["rows"], 1):
        el.append((f"row{i}.who", "row", r["who"], "quotes.tsv " + r["quote_id"]))
        if r.get("when"):
            el.append((f"row{i}.when", "row", r["when"], "T.opening"))
        el.append((f"row{i}.text", "row", r["text"].replace("[[", "").replace("]]", ""), "quotes.tsv " + r["quote_id"]))
        for j, h in enumerate(highlights(r["text"]), 1):
            el.append((f"row{i}.highlight{j}", "highlight", h, "quotes.tsv " + r["quote_id"] + ": the words the title quotes"))
    for i, (b, (ka, kb)) in enumerate(zip(spec["bars"], rests), 1):
        el += [(f"bar{i}.label", "bars", b["label"], f"{ka}; {kb}"), (f"bar{i}.a.when", "bars", b["a_when"], ka), (f"bar{i}.a.value", "bars", b["a_text"], ka),
               (f"bar{i}.b.when", "bars", b["b_when"], kb), (f"bar{i}.b.value", "bars", b["b_text"], kb)]
    el += [("bars.note", "bars", spec["bars_note"], "P.checks2023"),
           ("crop.picture", "crop", spec["crop"]["image"], "C.crop"),
           ("crop.highlight", "highlight", crop["words_under_the_highlight"], "P.penalties: the report's two sentences the number and the bars rest on"),
           ("crop.caption", "crop", spec["crop"]["caption"], "C.crop; sources.tsv S3"),
           ("foot.bold", "foot", spec["foot_bold"], "P.testimony")]
    for i, x in enumerate(spec.get("foot_small", []), 1):
        el.append((f"foot.small{i}", "foot", x, "sources.tsv"))
    write(HERE / "elements.tsv", ["element_id", "part", "text", "rests_on"], el)
    claims = [
        (1, "CARD", "In the opening statement Senator Warren said that the Secretary refused to enforce the export control laws.", "quote W4; T.opening"),
        (2, "CARD", f"The Bureau of Industry and Security's annual report for fiscal 2025 says penalties of approximately ${N['pen2025']} million were imposed in calendar 2025, an {N['fold']}-fold increase on approximately ${N['pen2024']} million in 2024.", "P.penalties"),
        (3, "CARD", f"The same report gives {N['ind2025']} indictments in calendar 2025 and {N['ind2024']} in 2024, and {N['euc2025']} end-use checks in fiscal 2025; the report for fiscal 2023 gives {N['euc2023']} and calls it the highest number in BIS history.", "P.indictments; P.checks2025; P.checks2023"),
        (4, "CARD", f"The Secretary's written testimony, page {P['P.testimony']['page']}, says penalties grew from ${N['t2024']} million in 2024 to ${N['t2025']} million in 2025.", "P.testimony"),
        (5, "TEXT", f"The report names a ${N['cadence']} million penalty on Cadence Design Systems for exports to Entity List parties.", "P.cadence"),
        (6, "TEXT", "The report says the Bureau restricted the export of the Nvidia H20, which the Biden Administration had allowed to be exported unlicensed.", "P.h20"),
        (7, "TEXT", "None of these figures was said aloud at the hearing.", "N.said_aloud; N.said_aloud_cspan; record/said_aloud.tsv"),
        (8, "TEXT", "20 of the 24 senators who questioned the Secretary of Commerce have money from Anthropic's side; Anthropic was not named at the hearing.", "not counted here: cards 1 and 5 of the entry BH2-senate-banking-lutnick-hearing-six-cards and the entry LH1-lutnick-hearing-the-h20-exchange of this repository"),
    ]
    write(HERE / "claims.tsv", ["n", "where", "sentence", "rests_on"], claims)
    print(f"make_record: {len(turns)} turns; passages {len(P)}; penalties ${N['pen2024']}M to ${N['pen2025']}M ({N['fold']}-fold); indictments {N['ind2024']} to {N['ind2025']}; "
          f"end-use checks {N['euc2023']} to {N['euc2025']}; figures said aloud in {len({t['turn'] for t, _ in hits})} turns (C-SPAN {cs['figures.turns']}); "
          f"controls {', '.join(k + ' ' + str(len(v)) for k, v in ctl.items())}; near hits {len(near)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
