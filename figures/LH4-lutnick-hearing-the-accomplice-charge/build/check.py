#!/usr/bin/env python3
"""Check this entry: `python3 -I -B build/check.py` prints one line a test and ends "check: PASS (N tests, 0 faults)" or
"check: FAIL (...)".

 1 inputs    every file named in sources.tsv as held has the sha256 written there; record/originals.tsv names the three
             filings with the same sums
 2 numbers   every number the card prints outside the hearing's quotations is read from the sentence that carries it in a
             held filing (or from the post's time): the title, the big number, its label, the panel, the foot lines; the
             panel's "None" is the filing's own sentence, and its control (H20 revenue the same quarter from a customer
             outside China) is found in the same file; no other number stands on the card
 3 sound     every piece printed inside quotation marks from the hearing (rows and title) stands word for word in the
             reading of record against the webcast's sound, and holds none of the words that reading leaves unsettled
 4 card      each hearing row is made of the pieces quotes.tsv lists for it; the title's quotation is the piece listed for it
 5 times     "N minutes after that answer" holds: the whole minutes are the same from the earliest distance (the later
             line's clip start less the answer's caption start) to the latest (the later line's caption start less the
             answer's clip start); "to Sen. Gallego" stands on the senator's turn before the answer; "the same day" is the
             post's Eastern day; no clock time is printed
 6 marks     one row is the witness's and it is the Secretary's; every highlighted stretch is a row of elements.tsv and lies
             in a checked quotation; in figure.html the accent colour is used only for the title's second sentence, the
             rule beside the big number and the panel's figures, and every speaker's name is grey; README.md says so
 7 figure    every text of elements.tsv is read back from figure.html
 8 shape     figure.png is 3000 px wide and at most 1.25 times as tall
 9 words     no third-person pronoun for a named person in the public text files (quotations aside); none of the entry's own
             files holds the three barred words, a curly quotation mark, or the name of the second caption track; every
             quotation of three words or more in README.md, LIMITS.md and claims.tsv is found in a held source or on the card
10 passages  the filing sentences and the post's sentence stand in the held files; the post's table has its seven fields and
             names the reader's answer by sha256; the answer itself is not held
11 paths     no file of build/ and no text file of the entry names a folder of the machine it was made on
12 manifest  MANIFEST.sha256 names every file and each sum is right
"""
import csv, hashlib, html, importlib.util, json, re, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
ACCENTS = ("#c96442", "#9a3e20")
ACCENT_PLACES = {"h1 .accent", ".bar0", ".pfig", ".bar.b"}
GREYS = ("#4a4843", "#77736a")
BARRED = ["ver" + "ified", "aud" + "ited", "book" + "marks"]
TRACK2 = re.compile("c" + r"[-\s]?" + "span", re.I)
HELD_AS_PUBLISHED = {"record/committee_captions_lines.tsv", "record/nvda-8k-20250415.txt", "record/nvda-10q-20250727.txt",
                     "record/nvda-10q-20260726.txt", "record/who_spoke.tsv", "record/sound_reading_of_record_1.tsv",
                     "record/sound_readings_public.tsv", "record/turns.tsv", "record/x_post_2133616967063888160.tsv"}


def tsv(name):
    return list(csv.DictReader((HERE / name).open(encoding="utf-8"), delimiter="\t"))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9$%' ]+", " ", s.upper().replace("’", "'"))).strip()


def pieces(cell):
    return [x for x in cell.split(" | ") if x.strip()]


def text_files():
    return [p for p in sorted(HERE.rglob("*")) if p.is_file() and p.suffix in (".md", ".tsv", ".py", ".json", ".html", ".txt", ".sha256") and "__pycache__" not in p.parts]


def main():
    faults = {}
    def test(name, bad):
        faults[name] = bad
        print(f"{name:9s} {'ok' if not bad else 'FAULT: ' + '; '.join(bad)[:400]}")

    spec = json.loads((HERE / "build" / "spec.json").read_text())
    spec_ = importlib.util.spec_from_file_location("mk", HERE / "build" / "make_record.py"); mk = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(mk)
    title_ink, title_acc = spec["headline"][0][0], spec["headline"][1][0]
    title = title_ink + title_acc
    # 1
    bad = []
    srcs = tsv("sources.tsv")
    for r in srcs:
        if r["held_here"] == "not held here":
            continue
        p = HERE / r["held_here"]
        if not p.exists() or sha(p) != r["sha256_of_the_saved_copy_read"]:
            bad.append(r["held_here"])
    for r in tsv("record/originals.tsv"):
        p = HERE / "record" / r["file"]
        if not p.exists() or sha(p) != r["sha256"] or not r["address"].startswith("https://www.sec.gov/Archives/edgar/data/1045810/"):
            bad.append("record/originals.tsv: " + r["file"])
    test("inputs", bad)
    # 2
    bad = []
    try:
        P = mk.passages()
        N = {k: v for p in P.values() for k, v in p["numbers"].items()}
    except AssertionError as e:
        P, N = {}, {}; bad.append(str(e))
    post = mk.x_post()
    day, day_text = mk.eastern_day(post["posted_utc"])
    pn = spec["panel"]
    if N:
        charge, red = f"${N['charge']} billion", f"${N['reduction']} billion"
        want = [(title_acc, charge), (spec["number"], charge), (spec["number_label"], f"we incurred a {charge} charge"),
                (pn["rows"][0]["figure"], red), (pn["rows"][0]["text"], f"a {red} reduction in H20 sales"),
                (spec["foot_bold"], N["notice_date"]), (spec["foot_small"][0], N["filed_8k"]),
                (spec["foot_small"][0], f"quarter ended {N['quarter_end']}"), (spec["kicker"], day_text), (spec["foot_small"][0], day_text)]
        for where, piece in want:
            if piece not in where:
                bad.append("the card does not print: " + piece)
        if spec["number"] != charge or pn["rows"][0]["figure"] != red:
            bad.append("the big number or the panel's figure is not the filing's")
        q = re.search(r'"([^"]+)"', spec["number_label"])
        if not q or q.group(1) not in P["P.charge"]["sentence"]:
            bad.append("the label's quotation is not in the charge sentence")
        for r, key in zip(pn["rows"], ("P.reduction", "P.none")):
            t = r["text"]
            if not (t.startswith('"') and t.endswith('"')) or t.strip('"') not in P[key]["sentence"]:
                bad.append(f"the panel's sentence is not in {key}")
        if pn["rows"][1]["figure"] != "None" or pn["rows"][1]["text"].strip('"') != P["P.none"]["sentence"]:
            bad.append("the panel's None is not the filing's own sentence")
        if "P.outside" not in P or float(N["outside"]) <= 0:
            bad.append("the control of the negative (H20 revenue outside China) is not found")
        allowed = set()
        for v in [N["charge"], N["reduction"], N["notice_date"], N["filed_8k"], N["quarter_end"], day_text, "H20", "8-K", "10-Q"]:
            allowed |= set(re.findall(r"\d+(?:\.\d+)?", v))
        quoted_rows = [r["text"] for r in spec["rows"]]
        texts = [spec["kicker"], title_acc, spec["number"], spec["number_label"], pn["heading"], spec["foot_bold"]] + spec["foot_small"] + \
                [x for r in pn["rows"] for x in (r["figure"], r["text"])]
        for t in texts:
            for tok in re.findall(r"\d+(?:\.\d+)?", t):
                if tok not in allowed:
                    bad.append(f"a number not read from a held file: {tok} in {t[:40]}")
        for r in spec["rows"]:
            outside = r["who"] + " " + re.sub(r"\d+ minutes after that answer", "", r.get("when", ""))
            if re.search(r"\d", outside.replace("H20", "")):
                bad.append("a number in a row's name or note: " + outside)
    test("numbers", bad)
    # 3
    quotes = {q["id"]: q for q in tsv("quotes.tsv")}
    heard = {r["id"]: r for r in tsv("record/sound_reading_of_record_1.tsv")}
    qspec = {q["id"]: q for q in tsv("build/quotes_spec.tsv")}
    bad, sound_ok = [], set()
    for q in quotes.values():
        row = heard.get(qspec[q["id"]]["sound_id"], {})
        reading = row.get("as_heard", "")
        if not reading.strip() or reading != q["sound_reading"]:
            bad.append(f"{q['id']}: no sound reading, or not the reading of record"); continue
        printed = pieces(q["printed_on_the_card"]) + pieces(q["printed_in_the_title"]) + pieces(q["printed_in_the_text"])
        mine = []
        if not printed:
            mine.append(f"{q['id']}: nothing printed")
        kept = pieces(q["kept_out_of_the_quotation"])
        unsettled = row.get("not_settled_by_the_sound", "")
        kept += re.findall(r'"([^"]+)"', unsettled)
        for piece in printed:
            if norm(piece) not in norm(reading):
                mine.append(f"{q['id']}: not in the sound reading: {piece[:50]}")
            if "[not settled]" in piece.lower():
                mine.append(f"{q['id']}: prints the unsettled place")
            for out in kept:
                if re.search(r"(?<![A-Z0-9])" + re.escape(norm(out)) + r"(?![A-Z0-9])", norm(piece)):
                    mine.append(f"{q['id']}: prints words the sound leaves unsettled: {out}")
        bad += mine
        if not mine:
            sound_ok.add(q["id"])
    test("sound", bad)
    # 4
    bad = []
    for r in spec["rows"]:
        if r.get("post"):
            continue
        q = quotes.get(r.get("quote_id", ""))
        if not q:
            bad.append("a hearing row without a quotation id"); continue
        shown = r["text"].replace("[[", "").replace("]]", "").strip()
        if not (shown.startswith('"') and shown.endswith('"')) or shown.count('"') != 2:
            bad.append(f"{q['id']}: the row is not one quotation")
        got = [norm(x) for x in shown.strip('"').split(" ... ") if norm(x)]
        if got != [norm(x) for x in pieces(q["printed_on_the_card"])]:
            bad.append(f"{q['id']}: the card's pieces differ from quotes.tsv")
    tq = re.findall(r'"([^"]+)"', title)
    listed = [x for q in quotes.values() for x in pieces(q["printed_in_the_title"])]
    if tq != listed:
        bad.append("the title's quotation is not the piece quotes.tsv lists for it")
    test("card", bad)
    # 5
    bad = []
    lines, turns = mk.committee_turns()
    clips = {r["id"]: r for r in tsv("record/sound_readings_public.tsv")}
    spans = mk.caption_spans(lines)
    lo, hi = mk.distance(spans, clips)
    for r in spec["rows"]:
        when = r.get("when", "")
        ml = re.fullmatch(r"(\d+) minutes after that answer", when)
        if ml:
            if r.get("quote_id") != mk.LATER or not (lo > 0 and lo // 60 == hi // 60 == int(ml.group(1))):
                bad.append(f"prints {when}; the distance from the answer lies between {lo} and {hi} seconds")
        elif when == "minutes later":
            if lo > 0 and lo // 60 == hi // 60:
                bad.append("prints minutes later where the whole minutes hold")
        elif when == "to Sen. Gallego":
            t = mk.turn_of(turns, spans[r["quote_id"]]["first_line"])
            if turns[t["turn"] - 2]["speaker"] != "SEN. GALLEGO":
                bad.append("the answer does not follow a turn of Senator Gallego's")
        elif when == "on X, the same day":
            if not r.get("post") or day != tsv("record.tsv")[0]["value"] or "today's hearing" not in mk.straight(post["text"]):
                bad.append("the post's day is not the hearing's")
        else:
            bad.append("a note in a form the check does not know: " + when)
    for p in ("figure.html", "elements.tsv"):
        body = (HERE / p).read_text(encoding="utf-8") if (HERE / p).exists() else ""
        body = re.sub(r"<style.*?</style>|<script.*?</script>", " ", body, flags=re.S)
        if re.search(r"\b\d{1,2}:\d\d\b|\b[ap]\.m\.|\b\d{1,2} ?[AP]M\b|Eastern", body):
            bad.append(f"{p}: a clock time is printed")
    test("times", bad)
    # 6
    bad = []
    el = tsv("elements.tsv")
    wit = [r for r in spec["rows"] if r.get("witness")]
    if len(wit) != 1 or not quotes.get(wit[0].get("quote_id", ""), {}).get("speaker", "").startswith("Secretary"):
        bad.append("the witness's row is not one row, or not the Secretary's")
    hl_listed = [e["text"] for e in el if e["part"] == "highlight"]
    drawn = [h for r in spec["rows"] for h in mk.highlights(r["text"])]
    if hl_listed != drawn:
        bad.append("elements.tsv does not list the highlighted words as drawn")
    for r in spec["rows"]:
        for h in mk.highlights(r["text"]):
            if r.get("post"):
                if h not in mk.straight(post["text"]): bad.append("a highlight outside the post")
            elif r.get("quote_id") not in sound_ok or norm(h) not in norm(quotes[r["quote_id"]]["sound_reading"]):
                bad.append(f"{r.get('quote_id')}: a highlight outside the sound reading")
    page = (HERE / "figure.html").read_text() if (HERE / "figure.html").exists() else ""
    css = "".join(re.findall(r"<style>(.*?)</style>", page, flags=re.S))
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        sel = sel.strip()
        if any(a in body for a in ACCENTS) and sel not in ACCENT_PLACES:
            bad.append("the accent colour on " + sel)
        if re.search(r"(^|[\s,.])who\b", sel) and "color" in body and not any(g in body for g in GREYS):
            bad.append("a speaker's name not grey: " + sel)
    if not re.search(r"\.who\{[^}]*color:(#4a4843|#77736a)", css):
        bad.append("the names' colour is not grey")
    readme = (HERE / "README.md").read_text() if (HERE / "README.md").exists() else ""
    for need in ("accent colour", "grey", "heavier", "pink highlight"):
        if need not in readme: bad.append("README.md does not say what the marks mean: " + need)
    test("marks", bad)
    # 7
    text = norm(html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page, flags=re.S)))
    bad = [e["element_id"] for e in el if norm(e["text"]) not in text]
    if page.count('class="hl"') != len(drawn): bad.append("the page's highlights are not those of the spec")
    test("figure", bad)
    # 8
    bad = []
    png = HERE / "figure.png"
    if png.exists():
        w, h = struct.unpack(">II", png.read_bytes()[16:24])
        if w != 3000 or h > 1.25 * w: bad.append(f"{w} by {h}")
    else:
        bad.append("no figure.png")
    test("shape", bad)
    # 9
    pron = re.compile(r"\b(he|she|him|his|her|hers|himself|herself)\b", re.I)
    bad = []
    for name in ["LIMITS.md", "CHECKS.md", "REPRODUCE.md", "README.md", "claims.tsv", "sources.tsv", "record.tsv"]:
        p = HERE / name
        if p.exists():
            body = re.sub(r'"[^"\n]*"', " ", p.read_text())
            body = re.sub(r"(?m)^.*as captioned[^:]*: .*$", " ", body)
            body = re.sub(r"(?m)^ *> .*$", " ", body)          # caption words set as a block quotation
            for m_ in pron.finditer(body):
                bad.append(f"{name}: {m_.group(0)}")
    for e in el:
        if e["part"] != "highlight" and pron.search(re.sub(r'"[^"\n]*"', " ", e["text"])): bad.append("elements.tsv: " + e["element_id"])
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel in HELD_AS_PUBLISHED or rel.startswith("MANIFEST"):
            continue
        body = p.read_text(encoding="utf-8", errors="replace")
        for w in BARRED:
            if re.search(r"\b" + w + r"\b", body, re.I): bad.append(f"{rel}: a barred word")
        if TRACK2.search(body): bad.append(f"{rel}: names the second caption track")
        if rel.endswith((".md", ".tsv", ".json", ".html")) and re.search("[“”‘’]", body): bad.append(f"{rel}: a curly quotation mark")
    pool = norm(" ".join(r["as_heard"] for r in heard.values()) + " " + " ".join(mk.flat(n) for n in (mk.F8K, mk.Q25, mk.Q26)) + " " +
                mk.straight(post["text"]) + " " + json.dumps(spec, ensure_ascii=False))
    for name in ("README.md", "LIMITS.md", "claims.tsv"):
        p = HERE / name
        if not p.exists():
            continue
        body = "\n".join(r["sentence"] for r in tsv(name)) if name.endswith(".tsv") else p.read_text()
        for qq in re.findall(r'"([^"\n]+)"', body):
            if len(qq.split()) >= 3 and norm(qq.replace("...", " ")) and not all(norm(x) in pool for x in qq.split("...") if norm(x)):
                bad.append(f"{name}: a quotation found in no held source: {qq[:50]}")
    test("words", bad)
    # 10
    bad = []
    try:
        P2 = mk.passages()
        for key, p in P2.items():
            if p["sentence"] not in " ".join((HERE / p["file"]).read_text().split()): bad.append(key)
    except AssertionError as e:
        bad.append(str(e))
    rec = {r["key"]: r for r in tsv("record.tsv")}
    for key, p in (P or {}).items():
        if rec.get(key, {}).get("basis") != p["sentence"]: bad.append(f"record.tsv {key} is not the held sentence")
    if list(post) != ["address", "id", "posted_utc", "author_handle", "author_name", "text_as_returned_json", "reader_answer_sha256", "text"]:
        bad.append("X.post: the table's fields")
    if post["address"] != f"https://x.com/{post['author_handle']}/status/{post['id']}" or post["posted_utc"] != rec["X.post"]["value"]:
        bad.append("X.post: the address or the time")
    xr = next(r for r in spec["rows"] if r.get("post"))
    shown = xr["text"].replace("[[", "").replace("]]", "")
    if not (shown.startswith('"') and shown.endswith('"')) or shown.strip('"') not in mk.straight(post["text"]) or xr["post"] != post["id"]:
        bad.append("the post's sentence on the card is not in the post's table")
    tbl = importlib.util.spec_from_file_location("xt", HERE / "build" / "make_x_post_table.py"); xt = importlib.util.module_from_spec(tbl); tbl.loader.exec_module(xt)
    if post["reader_answer_sha256"] != xt.SHA: bad.append("the table does not name the reader's answer")
    for p in HERE.rglob("*.json"):
        if p.name != "spec.json": bad.append("a reader's answer is held: " + p.name)
    test("passages", bad)
    # 11
    bad = []
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel in HELD_AS_PUBLISHED - {"record/turns.tsv", "record/x_post_2133616967063888160.tsv"} or rel == "build/check.py":
            continue
        if re.search(r"(?<![\w.])/(mnt|home|tmp|Users)/", p.read_text(encoding="utf-8", errors="replace")):
            bad.append(rel)
    test("paths", bad)
    # 12
    bad = []
    mf = HERE / "MANIFEST.sha256"
    if mf.exists():
        listed_ = {}
        for line in mf.read_text().splitlines():
            s, _, name = line.partition("  ")
            listed_[name] = s
        for p in sorted(HERE.rglob("*")):
            rel = p.relative_to(HERE).as_posix()
            if p.is_file() and not rel.startswith("MANIFEST") and "__pycache__" not in rel:
                if listed_.get(rel) != sha(p): bad.append(rel)
        bad += [name for name in listed_ if not (HERE / name).exists()]
    else:
        bad.append("no MANIFEST.sha256")
    test("manifest", bad)
    k = sum(1 for v in faults.values() if v)
    print(f"check: {'PASS' if not k else 'FAIL'} ({len(faults)} tests, {k} faults)")
    return 1 if k else 0


if __name__ == "__main__":
    sys.exit(main())
