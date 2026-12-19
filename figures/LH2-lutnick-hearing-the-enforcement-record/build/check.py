#!/usr/bin/env python3
"""Check this entry: `python3 -I -B build/check.py [--cspan PATH/TO/cspan_transcript.json]` prints one line a test and ends
"check: PASS" or "check: FAIL".

 1 inputs    every file named in sources.tsv as held has the sha256 written there; record/originals.tsv names each held
             government page with its sha256
 2 numbers   every number the card prints (the big number, its label, the six bars, the note, the bold foot line) is the
             number its sentence carries in the held text of the report or the testimony
 3 sound     every piece printed inside quotation marks from the hearing stands word for word in the reading of record
             against the webcast's sound, and holds none of the words that reading leaves unsettled
 4 card      the quotation row is made of the piece quotes.tsv lists for it; the title's quotation is the other piece; the
             label "opening statement" stands on a turn before the witness is sworn
 5 bars      in figure.html each pair of bars is drawn in proportion to its two values, the longer one the full track
 6 crop      crop.png is there; the words under its highlight are the report's two sentences, and they stand on the page
             of the held file that record/crop.tsv names
 7 marks     every highlighted stretch is a row of elements.tsv
 8 figure    every text of elements.tsv is read back from figure.html, and the page shows crop.png
 9 shape     figure.png is 3000 px wide and at most 1.25 times as tall
10 words     no third-person pronoun for a named person in the public text files (quotations of the record aside)
11 said      the search for the figures in the hearing's captions is made again and equals record.tsv; its controls are found
12 cspan     C-SPAN's captions are not held: no transcript file; record/cspan_checks.tsv holds counts only; with --cspan,
             every run of seven or more words that a file shares with the transcript and that stands neither in the
             committee's captions nor in the sound reading is counted, at most 14 in all
13 paths     no file of build/ and no text file of the entry names a folder of the machine it was made on
14 manifest  MANIFEST.sha256 names every file and each sum is right
"""
import argparse, csv, hashlib, html, importlib.util, json, re, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
CSPAN_SHA = "6b9cd423ed068fe4c149a21dc50580f78ce54b7647f3963172b4ad66a9c362b9"
MOST = 14


def tsv(name):
    return list(csv.DictReader((HERE / name).open(encoding="utf-8"), delimiter="\t"))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9$%' ]+", " ", s.upper().replace("’", "'"))).strip()


def pieces(cell):
    return [x for x in cell.split(" | ") if x.strip()]


# words that are this entry's own to hold: the committee's captions, the readings against the sound, the held government texts
OWN = ["record/committee_captions_lines.tsv", "record/sound_reading_of_record_1.tsv", "record/sound_readings_public.tsv",
       "record/fy2025-bis-annual-report.txt", "record/bis-fiscal-year-2023-annual-report.txt", "record/Lutnick-Testimony-12-17-26.txt"]


def own_words():
    parts = []
    for f in OWN:
        body = (HERE / f).read_text(encoding="utf-8", errors="replace")
        if f == OWN[0]:      # the caption lines: the words only, so that a run can cross from one caption line to the next
            body = " ".join(line.split("\t")[-1] for line in body.splitlines())
        parts.append(body)
    return norm(" ".join(parts)).split()


def text_files():
    return [p for p in sorted(HERE.rglob("*")) if p.is_file() and p.suffix in (".md", ".tsv", ".py", ".json", ".html", ".txt", ".sha256") and "__pycache__" not in p.parts]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cspan", help="C-SPAN's caption transcript (not held in the entry), for the shared-run part of test 12")
    args = ap.parse_args()
    faults, notes = {}, []
    def test(name, bad):
        faults[name] = bad
        print(f"{name:9s} {'ok' if not bad else 'FAULT: ' + '; '.join(bad)[:400]}")

    spec = json.loads((HERE / "build" / "spec.json").read_text())
    sp = importlib.util.spec_from_file_location("mk", HERE / "build" / "make_record.py"); mk = importlib.util.module_from_spec(sp); sp.loader.exec_module(mk)
    # 1
    bad = []
    for r in tsv("sources.tsv"):
        if r["held_here"] == "not held here":
            continue
        p = HERE / r["held_here"]
        if not p.exists() or sha(p) != r["sha256_of_the_saved_copy_read"]:
            bad.append(r["held_here"])
    for r in tsv("record/originals.tsv"):
        p = HERE / "record" / r["file"]
        if not p.exists() or sha(p) != r["sha256"] or not re.match(r"https://[a-z.]*(bis\.gov|senate\.gov)/", r["address"]):
            bad.append("record/originals.tsv: " + r["file"])
    test("inputs", bad)
    # 2
    bad = []
    try:
        P = mk.passages()
        N = {k: v for p in P.values() for k, v in p["numbers"].items()}
    except AssertionError as e:
        P, N = {}, {}; bad.append(str(e))
    if N:
        want = [(spec["number"], f"${N['pen2025']} million"), (spec["number_label"], f"${N['pen2024']} million in 2024"), (spec["number_label"], f"\"an {N['fold']}-fold increase\""),
                (spec["number_label"], "in 2025"), ("".join(t for t, _ in spec["headline"]), f"{N['fold']}-fold"), (spec["bars_note"], f"fiscal 2023's {N['euc2023']}"),
                (spec["bars_note"], "\"the highest number in BIS history\""), (spec["foot_bold"], f"\"grew from ${N['t2024']} million in 2024 to ${N['t2025']} million in 2025\""),
                (spec["foot_bold"], f"page {P['P.testimony']['page']}")]
        for where, piece in want:
            if piece not in where:
                bad.append("the card does not print: " + piece)
        bars = [("Penalties", "2024", N["pen2024"], "$%s million", "2025", N["pen2025"], "$%s million"),
                ("Indictments", "2024", N["ind2024"], "%s", "2025", N["ind2025"], "%s"),
                ("End-use checks", "fiscal 2023", N["euc2023"], "%s", "fiscal 2025", N["euc2025"], "%s")]
        if len(spec["bars"]) != len(bars):
            bad.append("the card does not draw three pairs of bars")
        for b, (label, aw, av, af, bw, bv, bf) in zip(spec["bars"], bars):
            if (b["label"], b["a_when"], b["a_value"], b["a_text"], b["b_when"], b["b_value"], b["b_text"]) != (label, aw, mk.number(av), af % av, bw, mk.number(bv), bf % bv):
                bad.append(f"the bars of {label} are not the report's numbers")
        if "the highest number in BIS history" not in P["P.checks2023"]["sentence"] or "grew from" not in P["P.testimony"]["sentence"]:
            bad.append("a quoted phrase is not in its sentence")
    test("numbers", bad)
    # 3
    quotes = {q["id"]: q for q in tsv("quotes.tsv")}
    heard = {r["id"]: r["as_heard"] for r in tsv("record/sound_reading_of_record_1.tsv")}
    qspec = {q["id"]: q for q in tsv("build/quotes_spec.tsv")}
    bad, sound_ok = [], set()
    for q in quotes.values():
        reading = heard.get(qspec[q["id"]]["sound_id"], "")
        if not reading.strip() or reading != q["sound_reading"]:
            bad.append(f"{q['id']}: no sound reading, or not the reading of record"); continue
        mine = []
        for piece in pieces(q["printed_on_the_card"]) + pieces(q["printed_in_the_text"]):
            if norm(piece) not in norm(reading):
                mine.append(f"{q['id']}: not in the sound reading: {piece[:50]}")
            for out in pieces(q["kept_out_of_the_quotation"]):
                if norm(out) in norm(piece):
                    mine.append(f"{q['id']}: prints words the sound leaves unsettled: {out}")
        bad += mine
        if not mine:
            sound_ok.add(q["id"])
    test("sound", bad)
    # 4
    bad = []
    title_quotes = re.findall(r'"([^"]+)"', spec["headline"][0][0])
    for r in spec["rows"]:
        q = quotes.get(r.get("quote_id", ""))
        if not q:
            bad.append("a row without a quotation id"); continue
        shown = r["text"].replace("[[", "").replace("]]", "").strip()
        if not (shown.startswith('"') and shown.endswith('"')) or shown.count('"') != 2:
            bad.append(f"{q['id']}: the row is not one quotation")
        got = [norm(x) for x in re.split(r"\s*\.\.\.\s*", shown.strip('"')) if norm(x)]
        listed = [norm(x) for x in pieces(q["printed_on_the_card"])]
        if got != listed[:1] or [norm(x) for x in title_quotes] != listed[1:]:
            bad.append(f"{q['id']}: the card's pieces differ from quotes.tsv")
        if r.get("when") == "opening statement" and q["before_the_witness_is_sworn"] != "yes":
            bad.append(f"{q['id']}: not in an opening statement")
    test("card", bad)
    # 5
    page = (HERE / "figure.html").read_text() if (HERE / "figure.html").exists() else ""
    bad = []
    drawn = [(float(v), float(w)) for v, w in re.findall(r'class="bar [ab]" data-value="([\d.]+)" style="width:([\d.]+)%"', page)]
    if len(drawn) != 2 * len(spec["bars"]):
        bad.append("the page does not draw two bars for each row")
    for i in range(0, len(drawn) - 1, 2):
        (va, wa), (vb, wb) = drawn[i], drawn[i + 1]
        b = spec["bars"][i // 2]
        top = max(va, vb)
        if (va, vb) != (b["a_value"], b["b_value"]) or abs(wa - 100 * va / top) > 0.01 or abs(wb - 100 * vb / top) > 0.01:
            bad.append(f"the bars of {b['label']} are not in proportion")
    test("bars", bad)
    # 6
    bad = []
    crop = tsv("record/crop.tsv")[0]
    png = HERE / "crop.png"
    if not png.exists() or png.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
        bad.append("no crop.png")
    if P:
        two = P["P.penalties"]["sentence"]
        if " ".join(crop["words_under_the_highlight"].split()) != two:
            bad.append("the words under the highlight are not the report's two sentences")
        if str(P["P.penalties"]["page"]) != crop["page_of_the_file"] or P["P.penalties"]["file"] != "record/" + Path(crop["file"]).stem + ".txt":
            bad.append("the crop's page is not the page of the passage")
    if spec["crop"]["image"] != "crop.png" or "FY 2025 Annual Report" not in spec["crop"]["caption"]:
        bad.append("the card's crop block does not name the report")
    test("crop", bad)
    # 7
    el = tsv("elements.tsv")
    listed = [e["text"] for e in el if e["part"] == "highlight"]
    want = [h for r in spec["rows"] for h in mk.highlights(r["text"])] + [crop["words_under_the_highlight"]]
    bad = [] if listed == want else ["elements.tsv does not list the highlighted words as drawn"]
    for r in spec["rows"]:
        for h in mk.highlights(r["text"]):
            if r.get("quote_id") not in sound_ok or norm(h) not in norm(quotes[r["quote_id"]]["sound_reading"]):
                bad.append(f"{r.get('quote_id')}: a highlight outside the sound reading")
    test("marks", bad)
    # 8
    text = norm(html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page, flags=re.S)))
    bad = [e["element_id"] for e in el if e["part"] != "highlight" and e["element_id"] != "crop.picture" and norm(e["text"]) not in text]
    bad += [e["element_id"] for e in el if e["part"] == "highlight" and e["element_id"] != "crop.highlight" and norm(e["text"]) not in text]
    if '<img src="crop.png"' not in page: bad.append("the page does not show crop.png")
    if page.count('class="hl"') != len(want) - 1: bad.append("the page's highlights are not those of the spec")
    test("figure", bad)
    # 9
    bad = []
    fig = HERE / "figure.png"
    if fig.exists():
        w, h = struct.unpack(">II", fig.read_bytes()[16:24])
        if w != 3000 or h > 1.25 * w: bad.append(f"{w} by {h}")
    else:
        bad.append("no figure.png")
    test("shape", bad)
    # 10
    pron = re.compile(r"\b(he|she|him|his|her|hers|himself|herself)\b", re.I)
    bad = []
    for name in ["LIMITS.md", "CHECKS.md", "REPRODUCE.md", "README.md", "claims.tsv", "sources.tsv", "record.tsv"]:
        p = HERE / name
        if p.exists():
            body = re.sub(r'"[^"\n]*"', " ", p.read_text())      # quotations of the record are left as they are
            for m_ in pron.finditer(body):
                bad.append(f"{name}: {m_.group(0)}")
    for e in el:
        body = re.sub(r'"[^"\n]*"', " ", e["text"])
        if e["part"] != "highlight" and pron.search(body): bad.append("elements.tsv: " + e["element_id"])
    test("words", bad)
    # 11
    bad = []
    lines, turns = mk.committee_turns()
    hits, near, ctl = mk.said_aloud(turns)
    rec = {r["key"]: r for r in tsv("record.tsv")}
    cs = {r["key"]: r["value"] for r in tsv("record/cspan_checks.tsv")}
    if str(len({t["turn"] for t, _ in hits})) != rec["N.said_aloud"]["value"]: bad.append("the count of turns that carry a figure differs from record.tsv")
    if cs["figures.turns"] != rec["N.said_aloud_cspan"]["value"]: bad.append("C-SPAN's count differs from record.tsv")
    if min(len(v) for v in ctl.values()) < 2 or int(cs["control.penalt.turns"]) < 2: bad.append("a control finds too little")
    test("said", bad)
    # 12
    bad = []
    files = text_files()
    for p in sorted(HERE.rglob("*")):
        if p.is_file() and (re.search(r"cspan_(transcript|turns)", p.name) or sha(p) == CSPAN_SHA):
            bad.append("a file of C-SPAN's captions is held: " + p.relative_to(HERE).as_posix())
    for r in tsv("record/cspan_checks.tsv"):
        if list(r.keys()) != ["key", "value", "what"] or not re.fullmatch(r"\d+|[0-9a-f]{64}", r["value"]):
            bad.append("record/cspan_checks.tsv: " + r["key"])
    marked = []      # words a file gives as C-SPAN's own: a quotation right after "the other track's" (the sound reading) or after the broadcaster's name
    for p in files:
        body = p.read_text(encoding="utf-8", errors="replace")
        for m_ in re.finditer(r"(?:the other track's|C-SPAN's|C-SPAN has|C-SPAN:) \"([^\"\n]+)\"", body):
            marked += m_.group(1).split()
    held = len(marked)
    if args.cspan:
        tp = Path(args.cspan)
        if sha(tp) != CSPAN_SHA:
            bad.append("--cspan is not the copy of the transcript named in sources.tsv")
        else:
            cw = norm(" ".join(p_.get("text") or "" for p_ in json.loads(tp.read_text())["parts"])).split()
            grams = {tuple(cw[i:i + 7]) for i in range(len(cw) - 6)}
            own = own_words()
            owng = {tuple(own[i:i + 7]) for i in range(len(own) - 6)}
            for p in files:
                rel = p.relative_to(HERE).as_posix()
                if rel in OWN or rel == "record/turns.tsv" or rel.startswith("MANIFEST"):
                    continue
                w = norm(p.read_text(encoding="utf-8", errors="replace")).split()
                hit = set()
                for i in range(len(w) - 6):
                    g = tuple(w[i:i + 7])
                    if g in grams and g not in owng:
                        hit.update(range(i, i + 7))
                if hit:
                    held += len(hit); notes.append(f"{rel}: {len(hit)} words in runs shared with C-SPAN's captions alone")
    else:
        notes.append("the shared-run part was not run (no transcript given with --cspan)")
    if held > MOST:
        bad.append(f"{held} words of C-SPAN's captions are held (at most {MOST})" + ("; " + "; ".join(notes) if notes else ""))
    test("cspan", bad)
    # 13
    bad = []
    for p in files:
        rel = p.relative_to(HERE).as_posix()
        if (rel.startswith("record/") and rel not in ("record/cspan_checks.tsv", "record/crop.tsv", "record/said_aloud.tsv", "record/turns.tsv", "record/originals.tsv")) or rel == "build/check.py":
            continue      # the saved sources are as their publishers made them
        if re.search(r"(?<![\w.])/(mnt|home|tmp|Users)/", p.read_text(encoding="utf-8", errors="replace")):
            bad.append(rel)
    test("paths", bad)
    # 14
    bad = []
    mf = HERE / "MANIFEST.sha256"
    if mf.exists():
        listed = {}
        for line in mf.read_text().splitlines():
            s, _, name = line.partition("  ")
            listed[name] = s
        for p in sorted(HERE.rglob("*")):
            rel = p.relative_to(HERE).as_posix()
            if p.is_file() and not rel.startswith("MANIFEST") and "__pycache__" not in rel:
                if listed.get(rel) != sha(p): bad.append(rel)
        bad += [name for name in listed if not (HERE / name).exists()]
    else:
        bad.append("no MANIFEST.sha256")
    test("manifest", bad)
    k = sum(1 for v in faults.values() if v)
    print(f"C-SPAN words held: {held} of at most {MOST}" + (" (" + "; ".join(notes) + ")" if notes else ""))
    print(f"check: {'PASS' if not k else 'FAIL'} ({len(faults)} tests, {k} faults)")
    return 1 if k else 0


if __name__ == "__main__":
    sys.exit(main())
