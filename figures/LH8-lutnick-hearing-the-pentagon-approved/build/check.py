#!/usr/bin/env python3
"""Check this entry: `python3 -I -B build/check.py` prints one line a test and ends "check: PASS" or "check: FAIL".

 1 inputs    every file named in sources.tsv as held has the sha256 written there; record/originals.tsv names each held
             government file and its text with its sha256 and an address on ecfr.gov, the House committee's site or
             govinfo.gov; the four government files and the reading of record are the copies named in the task (sha256);
             Executive Order 14347 (fr-2025-17508.pdf) and its text are named with their address on govinfo.gov; the table
             of every reading holds only rows LH8-; the member row names the table its script accepts
 2 numbers   the big number is the one computed again here from the rows (make_record.count); record.tsv holds the same;
             the three counted are the departments 750.3(b)(1) names (ACDA aside) and Commerce is in no count; the label
             names the approving and the one apart; row M.war rests on row E.2b (Executive Order 14347, Sec. 2(b)), whose
             sentence it quotes whole; every number drawn on the card (the crop's picture aside) is one read from a held file
 3 flow      the panel's boxes are the departments 750.3(b)(1) names, in its order; a tick and "approved" stand beside each
             department the count finds approving, a cross and "disagreed" beside the one apart, and nothing else; the
             words over the arrow are the regulation's; the line under the panel is the Secretary's line as heard, with its
             speaker and the senator it was said to (row H.tillis), and nothing else
 4 sound     every piece printed inside quotation marks from the hearing (rows, title, panel note, quotes.tsv, claims.tsv,
             LIMITS.md, record.tsv) stands word for word in record/sound_reading_of_record_3_lh8.tsv, or is in capitals (the
             committee's captions, named as such) or is a held government sentence; no word a row's not_settled_by_the_sound
             names is printed, and the spec gives no reason for keeping one (any is refused); no quotation of LH8-C1 on the
             card, in claims.tsv, README.md or the spec opens before "you approved"; no quotation joins two rows
 5 card      each row's line stands in a turn of its speaker in the committee's captions; the title's two quotations are
             the pieces the spec names, the second the row's first highlight; every quoted line comes after the oath; the
             senator's name carries the member row's party and state; the senator of LH8-L7 (row H.tillis) is computed
             from the captions and the line stands before the exchange
 6 crop      crop.png is there; the lines it keeps are the whole second bullet of page 1, its text equal to the held
             sentence of row H.approved; under its highlight: "BIS approved" and the four companies, each in that sentence;
             the caption is the one set; the crop is centred in the text column
 7 marks     every highlighted stretch is a row of elements.tsv and stands in its source; the accent colour is on the
             title's second sentence, the ticks and their word, the big number and its rule only; names and the cross are
             grey; a grey head holding "the Secretary's sworn account" stands over the column of the marks, before the first;
             the three rows' quotations are drawn alike (regular weight, no row heavier); README.md says each mark
 8 figure    every text of elements.tsv is read back from figure.html, and the page shows the crop
 9 shape     figure.png is 3000 px wide and at most 1.25 times as tall
10 words     no third-person pronoun for a named person in the public text files (quotations aside), and none of three
             words this repository keeps out
11 passages  the regulation's and the disclosure's sentences that the card, claims.tsv and LIMITS.md quote are as held;
             the order's sentences E.2b, E.2a and E.2e are read again here from record/fr-2025-17508.txt, letter for letter,
             and LIMITS.md item 6 gives E.2b and E.2e whole and E.2a's "additional secondary title";
             LIMITS.md's items stand in the order set and give the disclosure's two sentences whole
12 cspan     no file of the other caption track is held, and no text file of the entry names its broadcaster (the reading
             of record, copied unchanged, aside)
13 paths     no file of build/ and no text file of the entry names a folder of the machine it was made on
14 manifest  MANIFEST.sha256 names every file and each sum is right
15 record    every key of record.tsv is unique; every stretch a row of record.tsv or a cell of quotes.tsv presents inside
             quotation marks as a cell of the reading of record is a letter-for-letter run of that cell, from its start (an
             unquoted not_settled cell of quotes.tsv is the whole cell); the LIMITS.md item row M.war names holds
             "Executive Order 14347"
"""
import csv, hashlib, html, importlib.util, json, re, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
CSPAN_SHA = "6b9cd423ed068fe4c149a21dc50580f78ce54b7647f3963172b4ad66a9c362b9"     # the copy of the other track's transcript other entries read
GOV = {"ecfr_750_3_20261201.b.xml": "f308f009b287fe929ffd1ebb9daa2167a29ec400dcad5d56434c88b06af3b3f0",
       "ecfr_750_4_current_20261126.html": "203f20c85ada1e75eac4785c815203d3b9c00bed63c90491ead69bcda634096d",
       "hfac-ecra-disclosure-summary-20261119.pdf": "30561cce2526d35487249219193b94e6785bcec9b86e7e87f13b4bd70b602f27",
       "fr-2025-17508.pdf": "77e3350dd52f01a2b0167068685e3ad5d3f2975b12eee71386888f4994b4b335"}
EO_ADDRESS = "https://www.govinfo.gov/content/pkg/FR-2025-09-10/pdf/2025-17508.pdf"
# Executive Order 14347, Sec. 2(b), 2(a) and 2(e), as the task gives them: read again from the held text, letter for letter
EO_SENTENCES = {
    "E.2b": "The Department of Defense and the Office of the Secretary of Defense may be referred to as the Department of War and the Office of the Secretary of War, respectively, in the contexts described in subsection (a) of this section.",
    "E.2a": "The Secretary of Defense is authorized the use of this additional secondary title\u2014the Secretary of War\u2014and may be recognized by that title in official correspondence, public communications, ceremonial contexts, and non-statutory documents within the executive branch.",
    "E.2e": "Statutory references to the Department of Defense, Secretary of Defense, and subordinate officers and components shall remain controlling until changed subsequently by the law.",
}
SOUND_SHA = "38924bc088aec932845578a0d5dfdb54bda33afb0deb97442dcc76ffaeef556b"
KEPT_OUT = ["verif" + "ied", "audi" + "ted", "book" + "marks"]
BROADCASTER = re.compile("C-" + "SPAN", re.I)
GREY = ("#4a4843", "#77736a")
ACCENT = ("#c96442", "#9a3e20")


def tsv(name):
    return list(csv.DictReader((HERE / name).open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(name):
    sp = importlib.util.spec_from_file_location(name, HERE / "build" / (name + ".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def text_files():
    return [p for p in sorted(HERE.rglob("*")) if p.is_file() and p.suffix in (".md", ".tsv", ".py", ".json", ".html", ".txt", ".sha256", ".xml") and "__pycache__" not in p.parts]


def quoted(t):
    return re.findall(r'"([^"\n]+)"', t)


def main():
    faults = {}
    def test(name, bad):
        faults[name] = bad
        print(f"{name:9s} {'ok' if not bad else 'FAULT: ' + '; '.join(str(b) for b in bad)[:500]}")

    mk = load("make_record")
    norm, plain = mk.norm, mk.plain
    spec = json.loads((HERE / "build" / "spec.json").read_text(encoding="utf-8"))
    rows = spec["rows"]
    rec = {r["key"]: r for r in tsv("record.tsv")}
    page = (HERE / "figure.html").read_text(encoding="utf-8") if (HERE / "figure.html").exists() else ""
    text = norm(html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page, flags=re.S)))
    S = mk.heard()
    try:
        P = mk.passages(); N = {k: v for p in P.values() for k, v in p["numbers"].items()}
        four, approving, apart, said, apart_word = mk.count(P, S)
        big = f"{len(approving)} of {len(four)}"
        read_error = ""
    except (AssertionError, ValueError, KeyError) as e:
        P, N, four, approving, apart, big = {}, {}, [], [], [], None
        read_error = str(e) or "a held sentence is not found"
    qs = tsv("build/quotes_spec.tsv"); QS = {q["id"]: q for q in qs}
    lines, turns = mk.committee_turns()
    limits = (HERE / "LIMITS.md").read_text(encoding="utf-8") if (HERE / "LIMITS.md").exists() else ""
    claims = tsv("claims.tsv")
    el = tsv("elements.tsv")
    crop = tsv("record/crop.tsv")[0]

    # 1 inputs
    bad = []
    for r in tsv("sources.tsv"):
        p = HERE / r["held_here"]
        if not p.exists() or sha(p) != r["sha256_of_the_saved_copy_read"]:
            bad.append(r["held_here"])
    orig = tsv("record/originals.tsv")
    for r in orig:
        p = HERE / "record" / r["file"]
        if not p.exists() or sha(p) != r["sha256"] or not re.match(r"https://(www\.ecfr\.gov|democrats-foreignaffairs\.house\.gov|www\.govinfo\.gov)/", r["address"]):
            bad.append("record/originals.tsv: " + r["file"])
    for f, s in GOV.items():
        if not (HERE / "record" / f).exists() or sha(HERE / "record" / f) != s or f not in {r["file"] for r in orig}:
            bad.append("not the government file named in the task: " + f)
    eo_rows = {r["file"]: r["address"] for r in orig if r["file"].startswith("fr-2025-17508.")}
    if set(eo_rows) != {"fr-2025-17508.pdf", "fr-2025-17508.txt"} or any(a != EO_ADDRESS for a in eo_rows.values()):
        bad.append("record/originals.tsv does not name Executive Order 14347 and its text with the address on govinfo.gov")
    if not any(r["held_here"] == "record/fr-2025-17508.pdf" and r["public_address"] == EO_ADDRESS for r in tsv("sources.tsv")):
        bad.append("sources.tsv has no row for Executive Order 14347 at its govinfo.gov address")
    if sha(HERE / mk.SOUND) != SOUND_SHA:
        bad.append("the reading of record is not the copy named in the task")
    pub = (HERE / "record" / "sound_readings_public_3_lh8.tsv").read_text(encoding="utf-8").splitlines()
    if not pub[0].startswith("id\t") or any(not l.startswith("LH8-") for l in pub[1:]) or len(pub) < 2:
        bad.append("the table of every reading holds rows other than LH8-")
    if tsv("record/member_cortez_masto.tsv")[0]["member_table_sha256"] != load("make_member_row").SHA:
        bad.append("the member row names another table")
    test("inputs", bad)

    # 2 numbers
    bad = []
    if read_error:
        bad.append("a sentence or line is not read: " + read_error)
    else:
        if spec["number"] != big or rec.get("N.big", {}).get("value") != big:
            bad.append(f"the big number {spec['number']} is not the {big} computed from the rows")
        if rec.get("N.approving", {}).get("value") != "; ".join(approving) or rec.get("N.three", {}).get("value") != "; ".join(four):
            bad.append("record.tsv's rows N.approving or N.three are not those computed again")
        regs = [d.strip() for d in P["R3.b1"]["numbers"]["depts"].split(",")]
        if four != regs or len(four) != 3:
            bad.append("the departments counted are not the three 750.3(b)(1) names: " + ", ".join(four))
        if "Commerce" in four or "Commerce" in approving or "Commerce" in rec.get("N.approving", {}).get("value", "") or "Commerce" in rec.get("N.three", {}).get("value", ""):
            bad.append("Commerce, which issues the license, is counted")
        if not set(approving) <= set(regs) or set(approving) & set(apart) or len(apart) != 1:
            bad.append("the approving and the apart are not departments of the three, one apart")
        lab = spec["number_label"]
        back = {v: k for k, v in mk.NAMES.items()}
        if not lab.startswith("departments with the authority to review the license approved") or any(back.get(d, d) not in lab for d in approving) or f"{apart[0]} disagreed." not in lab or "Commerce" in lab:
            bad.append("the label does not name the approving and the one apart, or names Commerce")
        if not rec.get("M.war") or mk.NAMES.get("War") != "Defense":
            bad.append("the row that holds War as the regulation's Defense is missing")
        elif "row E.2b" not in rec["M.war"]["basis"] or f'"{P["E.2b"]["sentence"]}"' not in rec["M.war"]["basis"] or rec.get("E.2b", {}).get("read_from_sha256") != sha(HERE / mk.EO) or rec["M.war"]["read_from_sha256"] != sha(HERE / mk.EO):
            bad.append("row M.war does not rest on row E.2b (Executive Order 14347, Sec. 2(b)) as held")
        allowed = {n.strip(".,") for p in P.values() for n in re.findall(r"\d[\d,./]*\d|\d", p["sentence"])}
        allowed |= {str(len(approving)), str(len(four)), "17", "2026", "19", "1"}       # the count; the hearing's day (H.date); the disclosure's day (H.head) and its page
        drawn = " ".join(e["text"] for e in el if e["part"] != "highlight" and not e["element_id"].endswith(".picture"))
        for n in re.findall(r"(?<![A-Za-z])\d[\d,.]*\d|(?<![A-Za-z])\d", drawn):
            if n.strip(".,") not in allowed and not any(norm(n) in norm(s["as_heard"]) for s in S.values()):
                bad.append(f"a number drawn that no held file gives: {n}")
    test("numbers", bad)

    # 3 flow
    bad = []
    f = spec.get("flow", {})
    if not four:
        bad.append("the count could not be made: " + read_error)
    else:
        if [b["dept"] for b in f.get("boxes", [])] != four:
            bad.append("the panel's boxes are not the departments of 750.3(b)(1) in its order")
        want = [mk.mark_of(d, approving, apart) for d in four]
        if [b["mark"] for b in f["boxes"]] != want:
            bad.append("a mark is not the one the count gives: " + ", ".join(f"{b['dept']} {b['mark']}" for b in f["boxes"]))
        for b in f["boxes"]:
            others = [k for k, v in mk.NAMES.items() if v == b["dept"]]
            if b["box"] != b["dept"] + (f" ({others[0]})" if others else ""):
                bad.append("a box's name is not the regulation's: " + b["box"])
        if f["from"] != "Commerce":
            bad.append("the arrow does not start at Commerce")
        if quoted(f["words"])[0] not in P["R3.b1"]["sentence"]:
            bad.append("the words over the arrow are not the regulation's")
        d2 = P["R4.d2"]["sentence"]
        if not all(w in d2 for w in ("recommendation", "approve", "deny")) or f["under"] != "each recommends: approve or deny":
            bad.append("the line under the boxes does not rest on 750.4(d)(2)")
        marks_drawn = re.findall(r'<div class="fmark (\w+)">(<svg.*?</svg>)?<span>([^<]*)</span>', page)
        if [m[0] for m in marks_drawn] != want or [m[2] for m in marks_drawn] != [w if w != "none" else "" for w in want]:
            bad.append("the page's marks are not those of the spec")
        for kind, svg, _ in marks_drawn:
            if kind == "approved" and ("M6 23" not in svg or ACCENT[0] not in svg): bad.append("an approval not drawn as an accent tick")
            if kind == "disagreed" and ("M9 9" not in svg or GREY[1] not in svg): bad.append("a disagreement not drawn as a grey cross")
        if quoted(f["note"]) != [S["LH8-L7"]["as_heard"]]:
            bad.append("the line under the panel does not quote LH8-L7 as heard")
        if rec.get("H.tillis", {}).get("value") != "SEN. TILLIS" or f["note"] != f'Secretary Lutnick, to Sen. Tillis: "{S["LH8-L7"]["as_heard"]}"':
            bad.append("the line under the panel is not the quotation with its speaker alone")
        if "750.3" not in f["head"] or "750.4" not in f["head"]:
            bad.append("the panel's head does not name the two sections")
    test("flow", bad)

    # 4 sound
    bad = []
    gov_flat = " ".join(" ".join((HERE / p).read_text(encoding="utf-8").split()).replace("’", "'") for p in (mk.R3, mk.R4, mk.HD, mk.EO))
    readings = {k: norm(v["as_heard"]) for k, v in S.items()}
    notes = [norm(v["note"]) for v in S.values()]          # the readings' own notes give what the answers hold around a line
    for q in qs:
        s = S.get(q["sound_id"])
        if not s or not s["as_heard"].strip():
            bad.append(q["id"] + ": no sound reading"); continue
        if q.get("unsettled_word_kept", "").strip():
            bad.append(f"{q['id']}: gives a reason for keeping a word the sound leaves unsettled; none is accepted: {q['unsettled_word_kept'][:40]}")
        out = mk.unsettled(s)
        pieces = [plain(x) for x in (q["printed_on_the_card"], q["title_piece"], q["printed_in_the_text"]) if x.strip()]
        for piece in pieces:
            if norm(piece) not in readings[q["sound_id"]]:
                bad.append(f"{q['id']}: not in the sound reading: {piece[:50]}")
            for w in out:
                if mk.has_words(piece, w):
                    bad.append(f"{q['id']}: prints words the sound leaves unsettled: {w}")
    # every quotation in the entry's own text: a reading, the captions in capitals, or a held government sentence
    own = [plain(e["text"]) for e in el if e["part"] in ("title", "row", "flow")] + [c["sentence"] for c in claims] + [limits]
    for t in own:
        for piece in quoted(t):
            for part in [x for x in re.split(r"\s*\.\.\.\s*", piece) if x.strip()]:
                if part.upper() == part and re.search(r"[A-Z]{3}", part):
                    continue           # the committee's captions, given in capitals and named as such
                if " ".join(part.split()).replace("’", "'") in gov_flat:
                    continue
                if len(part.split()) < 2 or part == spec["number"] or part in {e["text"] for e in el if e["part"] == "flow"}:
                    continue           # a single word named, the card's number or a box of its panel: not a quotation of a line
                if not any(norm(part) in r for r in list(readings.values()) + notes):
                    bad.append("a quotation in no reading and no held text: " + part[:60])
    # LH8-C1: a quotation opens after the word the sound does not settle ("lead"/"need"), so at "you approved" or later
    c1 = norm(S["LH8-C1"]["as_heard"]); cut = c1.find(norm("you approved"))
    readme_t = (HERE / "README.md").read_text(encoding="utf-8") if (HERE / "README.md").exists() else ""
    pieces_c1 = [x for tx in own[:-1] + [readme_t] for x in quoted(tx)] + [plain(q[c]) for q in qs for c in ("printed_on_the_card", "title_piece", "printed_in_the_text") if q[c].strip()]
    for piece in pieces_c1:
        n_ = norm(piece)
        if len(n_.split()) < 2:
            continue
        if any(mk.has_words(piece, w) for w in mk.unsettled(S["LH8-C1"])):
            bad.append("a quotation carries the word of LH8-C1 the sound does not settle: " + piece[:60])
        elif n_ in c1 and n_ not in c1[cut:]:
            bad.append("a quotation of LH8-C1 opens before \"you approved\": " + piece[:60])
    for a, b in (("LH8-L6", "LH8-L6b"),):
        joined = norm(S[a]["as_heard"].split()[-1] + " " + S[b]["as_heard"].split()[0])
        for t in own:
            if any(joined in norm(piece) for piece in quoted(t)):
                bad.append(f"a quotation joins {a} and {b} across the reading's split")
    if "checked against the sound" not in spec["foot_small"][0]:
        bad.append("the foot does not say the words were checked against the sound")
    test("sound", bad)

    # 5 card
    bad = []
    def turn_of(q):
        return next((t for t in turns if mk.norm(q["caption_words"]) in mk.norm(t["text"])), None)
    who = {"C1": "SEN. CORTEZ MASTO", "C2": "SEN. CORTEZ MASTO", "C3": "SEN. CORTEZ MASTO", "L1": "SEC. LUTNICK", "L2": "SEC. LUTNICK", "L3": "SEC. LUTNICK",
           "L4": "SEC. LUTNICK", "L6": "SEC. LUTNICK", "L6b": "SEC. LUTNICK", "L7": "SEC. LUTNICK"}
    sworn = next(t for t in turns if mk.SWORN in t["text"])
    for q in qs:
        t = turn_of(q)
        if not t or t["speaker"] != who.get(q["id"]):
            bad.append(q["id"] + ": not in a turn of " + who.get(q["id"], "?"))
        elif t["turn"] <= sworn["turn"]:
            bad.append(q["id"] + ": before the oath")
    if rows[0]["text"] != '"' + QS["C1"]["printed_on_the_card"] + '"' or rows[1]["text"] != '"' + QS["L1"]["printed_on_the_card"] + '"':
        bad.append("a row is not its line of quotes_spec.tsv")
    if [x["text"] for x in rows[2]["lines"]] != ['"' + QS[x["quote_id"]]["printed_on_the_card"] + '"' for x in rows[2]["lines"]]:
        bad.append("row 3 is not its lines of quotes_spec.tsv")
    t_ink, t_acc = quoted(spec["headline"][0][0]), quoted(spec["headline"][1][0])
    if t_ink != [QS["C1"]["title_piece"]] or t_ink[0] not in plain(rows[0]["text"]):
        bad.append("the title's first quotation is not the senator's piece")
    if t_acc != [QS["L1"]["title_piece"]] or mk.highlights(rows[1]["text"])[:1] != [t_acc[0]]:
        bad.append("the title's second quotation is not the row's first highlight")
    if "under oath" not in spec["headline"][1][0] or rec.get("H.sworn", {}).get("value") != "yes" or rec.get("H.after", {}).get("value") != "yes":
        bad.append("\"under oath\" does not rest on the oath row")
    m = tsv("record/member_cortez_masto.tsv")[0]
    if m["senator"] != "Catherine Cortez Masto" or rows[0]["who"] != f"Sen. Catherine Cortez Masto ({m['party_state'].split('-')[0]}-Nev.)" or m["party_state"] != "D-NV":
        bad.append("the senator's name, party or state is not that of the member row")
    l7t, c1t = turn_of(QS["L7"]), turn_of(QS["C1"])
    if rec.get("H.tillis", {}).get("value") != "SEN. TILLIS" or not l7t or not c1t or l7t["turn"] >= c1t["turn"]:
        bad.append("the senator of LH8-L7 is not computed as SEN. TILLIS, or the line does not stand before the exchange")
    else:
        sen = [t for t in turns if t["speaker"].startswith("SEN.")]
        if next(t for t in reversed(sen) if t["turn"] < l7t["turn"])["speaker"] != "SEN. TILLIS" or next(t for t in sen if t["turn"] > l7t["turn"])["speaker"] != "SEN. TILLIS":
            bad.append("the senators' turns around LH8-L7 are not SEN. TILLIS")
    test("card", bad)

    # 6 crop
    bad = []
    if not (HERE / "crop.png").exists() or (HERE / "crop.png").read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
        bad.append("no crop.png")
    held = " ".join((HERE / mk.HD).read_text(encoding="utf-8").split()).replace("’", "'")
    kept_text = crop["text_kept"].replace("’", "'")
    body = kept_text[2:] if kept_text.startswith("• ") else kept_text
    if not P or body != P["H.approved"]["sentence"] or body not in held or crop["first_line_kept"][:14] != "• BIS approved" or crop["last_line_kept"] != "and 4,000 for BYD.":
        bad.append("the crop's lines are not the whole second bullet, the held sentence of row H.approved")
    under = [u.replace("’", "'") for u in crop["words_under_the_highlight"].split(" | ")]
    if under != ["BIS approved"] + mk.COMPANIES or any(u not in body for u in under):
        bad.append("the words under the crop's highlight are not \"BIS approved\" and the four companies")
    if crop["file"] != "hfac-ecra-disclosure-summary-20261119.pdf" or crop["page_of_the_file"] != "1":
        bad.append("not page 1 of the disclosure")
    if spec["crop"]["image"] != "crop.png" or spec["crop"]["caption"] != "House Foreign Affairs Committee disclosure, Nov. 19, 2026, page 1. The same page names each of the four as on the Department of War's 1260H list.":
        bad.append("the crop's caption is not the one set")
    if not re.search(r"\.cropblock img\{[^}]*margin:0 auto", page):
        bad.append("the crop is not centred in the text column")
    test("crop", bad)

    # 7 marks
    bad = []
    hl_rows = [h for r in rows for h in mk.highlights(r.get("text", ""))] + [h for r in rows for x in r.get("lines", []) for h in mk.highlights(x["text"])]
    hl_listed = [e["text"] for e in el if e["part"] == "highlight"]
    if hl_listed != hl_rows + crop["words_under_the_highlight"].split(" | "):
        bad.append("elements.tsv does not list the highlighted words as drawn")
    for h in hl_rows:
        if not any(norm(h) in r for r in readings.values()):
            bad.append("a highlight outside its line: " + h[:40])
    acc = re.findall(r'<span class="accent">([^<]*)</span>', page)
    if acc != [html.escape(spec["headline"][1][0], quote=False)] or page.count('class="bar0"') != 1:
        bad.append("the accent colour in the title is not on its second sentence alone")
    css = re.search(r"<style>(.*?)</style>", page, re.S).group(1) if "<style>" in page else ""
    colour = lambda sel, prop="color": (re.search(r"(?:^|[}\n])\s*" + re.escape(sel) + r"\{[^}]*?(?<![-\w])" + prop + r":(#[0-9a-f]{6})", css) or [None, None])[1]
    accents = {colour(".num"), colour(".bar0", "background"), colour("h1 .accent"), colour(".fmark.approved")}
    if None in accents or not accents <= set(ACCENT):
        bad.append("the accent colour is missing from the number, its rule, the title or the ticks' word")
    if colour(".who") not in GREY or colour(".when") not in GREY or colour(".fmark.disagreed") not in GREY or colour(".fhead") not in GREY or colour(".cropcap") not in GREY:
        bad.append("a speaker's or document's name, or the cross's word, is not grey")
    if any(colour(sel) in ACCENT for sel in (".who", ".when", ".said", ".numlabel", ".cropcap", ".foots", "body", ".fbox", ".fwords", ".fnote", ".fhead")):
        bad.append("the accent colour is on something other than the marks named")
    said_divs = re.findall(r'<div class="said[^>]*>', page)
    n_lines = sum(1 for r in rows if "text" in r) + sum(len(r.get("lines", [])) for r in rows)
    said_w = re.findall(r"(?:^|[}\n])\s*\.said\{[^}]*font-weight:(\d+)", css)
    if len(said_divs) != n_lines or set(said_divs) != {'<div class="said">'} or said_w != ["400"] or re.search(r"\.said[.\w]*\.\w+\{|\.heavy", css) \
            or any("heavy" in r for r in rows) or any("heavy" in x for r in rows for x in r.get("lines", [])):
        bad.append("the three rows' quotations are not drawn alike, in one regular weight")
    fh = spec.get("flow", {}).get("marks_head", "")
    m_head = re.search(r'<div class="fmhead">([^<]*)</div>', page)
    first_mark = page.find('<div class="fmark ')
    if "the Secretary's sworn account" not in fh or not m_head or "the Secretary's sworn account" not in html.unescape(m_head.group(1)) \
            or first_mark < 0 or not (page.find('<div class="fgrid">') < m_head.start() < first_mark) or colour(".fmhead") not in GREY \
            or int((re.search(r"\.fmhead\{[^}]*font-size:(\d+)px", css) or [0, 0])[1]) < 28:
        bad.append("no grey head \"the Secretary's sworn account\" over the column of the marks, before the first")
    readme = (HERE / "README.md").read_text(encoding="utf-8") if (HERE / "README.md").exists() else ""
    for must in ("accent colour marks the Secretary's answer and what it says happened", "grey cross marks the one department",
                 "every speaker's or document's name is grey", "quotations are drawn alike, in regular weight", "pink highlight marks",
                 "the ticks and the cross are the Secretary's sworn account, named in the head over them", "no document held shows any department's recommendation"):
        if must.lower() not in readme.lower(): bad.append("README.md does not say: " + must)
    test("marks", bad)

    # 8 figure
    bad = [e["element_id"] for e in el if e["part"] != "highlight" and not e["element_id"].endswith(".picture") and e["element_id"] != "big.rule" and norm(e["text"]) not in text]
    bad += [e["element_id"] for e in el if e["part"] == "highlight" and not e["element_id"].startswith("crop") and norm(e["text"]) not in text]
    if '<img src="crop.png"' not in page: bad.append("the page does not show crop.png")
    if page.count('class="hl"') != len(hl_rows): bad.append("the page's highlights are not those of the spec")
    test("figure", bad)

    # 9 shape
    bad = []
    fig = HERE / "figure.png"
    if fig.exists():
        w, h = struct.unpack(">II", fig.read_bytes()[16:24])
        if w != 3000 or h > 1.25 * w: bad.append(f"{w} by {h}")
    else:
        bad.append("no figure.png")
    test("shape", bad)

    # 10 words
    pron = re.compile(r"\b(he|she|him|his|her|hers|himself|herself)\b", re.I)
    bad = []
    for name in ["LIMITS.md", "CHECKS.md", "REPRODUCE.md", "README.md", "claims.tsv", "sources.tsv", "record.tsv"]:
        p = HERE / name
        if p.exists():
            body = re.sub(r'"[^"\n]*"', " ", p.read_text(encoding="utf-8"))
            for m_ in pron.finditer(body):
                bad.append(f"{name}: {m_.group(0)}")
    for e in el:
        if e["part"] != "highlight" and pron.search(re.sub(r'"[^"\n]*"', " ", e["text"])): bad.append("elements.tsv: " + e["element_id"])
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel.startswith("record/") and rel not in ("record/crop.tsv", "record/member_cortez_masto.tsv", "record/originals.tsv"):
            continue
        body = p.read_text(encoding="utf-8", errors="replace").lower()
        for wd in KEPT_OUT:
            if re.search(r"\b" + wd + r"\b", body): bad.append(f"{rel}: {wd}")
    test("words", bad)

    # 11 passages
    bad = []
    if not P:
        bad.append("the held texts could not be read: " + read_error)
    else:
        for key in ("H.military", "H.approved", "R3.b1", "R4.d2", "R4.f1i", "R3.justice", "H.covered", "E.2b", "E.2e"):
            if f'"{P[key]["sentence"]}"' not in limits:
                bad.append(f"LIMITS.md does not give {key} as held")
        eo_flat = " ".join((HERE / mk.EO).read_text(encoding="utf-8").split()) if (HERE / mk.EO).exists() else ""
        for key, s_ in EO_SENTENCES.items():
            if s_ not in eo_flat or P.get(key, {}).get("sentence") != s_ or rec.get(key, {}).get("basis", "").find(f'"{s_}"') < 0:
                bad.append(f"{key}: the order's sentence is not read letter for letter from the held text")
        item6 = next((l for l in limits.splitlines() if l.startswith("6. ")), "")
        if f'"{EO_SENTENCES["E.2b"]}" (row E.2b)' not in item6 or f'"{EO_SENTENCES["E.2e"]}" (row E.2e)' not in item6 or '"additional secondary title" (row E.2a)' not in item6 or not item6.endswith("(row M.war)."):
            bad.append("LIMITS.md item 6 does not rest the one department on Executive Order 14347 (rows E.2b, E.2a, E.2e, M.war)")
        items = re.findall(r"(?m)^(\d+)\. ", limits.split("## What cuts against the card")[1].split("##")[0]) if "## What cuts against the card" in limits else []
        if items != [str(i) for i in range(1, 11)]:
            bad.append("LIMITS.md's items are not 1 to 10")
        firsts = ["The senator's facts stand", "That the Pentagon approved the licenses is the Secretary's sworn statement", "The State Department disagreed",
                  "The senator's point was", "The card's row 1 opens the senator's quotation at \"you approved\"", "The regulation's list names a fourth body",
                  "The crop on the card shows what the Bureau approved for the four companies", f"The card's \"{big}\" counts the three departments",
                  "A model read the sound", "Nothing here says why a senator said something"]
        for i, fst in enumerate(firsts, 1):
            if f"\n{i}. {fst}" not in limits:
                bad.append(f"LIMITS.md item {i} is not \"{fst}\"")
        for n_, keys in (("6", ("ali", "ten", "bai", "byd")), ("T8", ("ali", "ten", "bai", "byd"))):
            s_ = next((c["sentence"] for c in claims if c["n"] == n_), "")
            if any(N[k] not in s_ for k in keys):
                bad.append(f"claims.tsv {n_} does not give the disclosure's numbers as held")
        c6 = next((c for c in claims if c["n"] == "6"), {})
        if not all(k in c6.get("rests_on", "") for k in ("H.approved", "H.military")) or c6.get("sentence", "").count(". ") < 1:
            bad.append("claims.tsv CARD row 6 is not two sentences on rows H.approved and H.military")
        t9 = next((c["sentence"] for c in claims if c["n"] == "T9"), "")
        if not quoted(t9) or quoted(t9)[0] not in P["R3.b1"]["sentence"]:
            bad.append("claims.tsv T9 is not the regulation's words")
        if any("20 of the 24" in c["sentence"] for c in claims):
            bad.append("claims.tsv still carries the sentence on the 20 of the 24 senators")
        t2 = next((c for c in claims if c["n"] == "T2"), {})
        if f"{mk.WORDS.get(int(rec['T.approved']['value']))} in the exchange" not in t2.get("sentence", "") or int(rec["T.approved"]["value"]) != len(re.findall(r"LH8-L\d", t2.get("sentence", ""))):
            bad.append("claims.tsv T2's count is not the lines counted")
        keys = set(rec)
        for c in claims:
            for tok in re.findall(r"\b([A-Z]\.[A-Za-z0-9]+)\b", c["rests_on"]):
                if tok not in keys:
                    bad.append(f"claims.tsv {c['n']} rests on a row record.tsv does not hold: {tok}")
    test("passages", bad)

    # 12 cspan
    bad = []
    for p in sorted(HERE.rglob("*")):
        if p.is_file() and (re.search(r"cspan|c-span", p.name, re.I) or sha(p) == CSPAN_SHA):
            bad.append("a file of the other caption track is held: " + p.relative_to(HERE).as_posix())
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel in ("build/check.py", "build/planted_faults.py") or (rel == mk.SOUND and sha(p) == SOUND_SHA):
            continue
        if BROADCASTER.search(p.read_text(encoding="utf-8", errors="replace")):
            bad.append("names the broadcaster: " + rel)
    test("cspan", bad)

    # 13 paths
    bad = []
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if (rel.startswith("record/") and rel not in ("record/crop.tsv", "record/turns.tsv", "record/originals.tsv", "record/member_cortez_masto.tsv",
                                                    "record/sound_reading_of_record_3_lh8.tsv", "record/sound_readings_public_3_lh8.tsv")) or rel == "build/check.py":
            continue      # the saved sources are as their publishers made them
        if re.search(r"(?<![\w.])/(mnt|home|tmp|Users)/", p.read_text(encoding="utf-8", errors="replace")):
            bad.append(rel)
    test("paths", bad)

    # 14 manifest
    bad = []
    mf = HERE / "MANIFEST.sha256"
    if mf.exists():
        listed_m = {}
        for line in mf.read_text().splitlines():
            s, _, name = line.partition("  ")
            listed_m[name] = s
        for p in sorted(HERE.rglob("*")):
            rel = p.relative_to(HERE).as_posix()
            if p.is_file() and not rel.startswith("MANIFEST") and "__pycache__" not in rel:
                if listed_m.get(rel) != sha(p): bad.append(rel)
        bad += [name for name in listed_m if not (HERE / name).exists()]
    else:
        bad.append("no MANIFEST.sha256")
    test("manifest", bad)
    # 15 record
    bad = []
    keys_raw = [r["key"] for r in tsv("record.tsv")]
    bad += [f"record.tsv: the key {k_} stands {keys_raw.count(k_)} times" for k_ in sorted(set(keys_raw)) if keys_raw.count(k_) > 1]
    cells = {sid: s for sid, s in S.items()}
    def run_after(text, at):
        """The stretch inside the quotation marks opened at text[at]: it closes at the first mark followed by "; ", " (" or
        the end of the text (the reading's cells hold quotation marks of their own, none followed by those)."""
        m = re.compile(r'"(?=; | \(|$)').search(text, at + 1)
        return text[at + 1:m.start()] if m else None
    for r in tsv("record.tsv"):
        for m in re.finditer(r"row (LH8-[\w]+), (\w+): \"", r["basis"]):
            sid, col = m.group(1), m.group(2)
            run = run_after(r["basis"], m.end() - 1)
            cell = cells.get(sid, {}).get(col)
            if cell is None or not run or not cell.startswith(run):
                bad.append(f"record.tsv {r['key']}: the quotation of {sid}'s {col} is not a run of that cell")
    for q in tsv("quotes.tsv"):
        s = S.get(q["sound_id"], {})
        for col_q, col_s in (("not_settled_by_the_sound", "not_settled_by_the_sound"), ("sound_reading", "as_heard"), ("sound_note", "note")):
            v_ = q[col_q]
            if v_.startswith('"') and col_q == "not_settled_by_the_sound" and not s.get(col_s, "").startswith('"'):
                run = run_after(v_, 0)
                if not run or not s.get(col_s, "").startswith(run) or BROADCASTER.search(v_):
                    bad.append(f"quotes.tsv {q['id']}: the quotation of the cell {col_s} is not a run of that cell")
            elif v_ != s.get(col_s):
                bad.append(f"quotes.tsv {q['id']}: {col_q} is not the cell {col_s} of the reading")
    mw = re.search(r"LIMITS\.md, item (\d+)\)", rec.get("M.war", {}).get("basis", ""))
    items = mk.limits_items(limits) if limits else {}
    if not mw or "Executive Order 14347" not in items.get(mw.group(1), ""):
        bad.append("row M.war names no item of LIMITS.md that holds \"Executive Order 14347\"")
    test("record", bad)

    k = sum(1 for v in faults.values() if v)
    print(f"check: {'PASS' if not k else 'FAIL'} ({len(faults)} tests, {k} faults)")
    return 1 if k else 0


if __name__ == "__main__":
    sys.exit(main())
