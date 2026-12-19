#!/usr/bin/env python3
"""Check this entry: `python3 -I -B build/check.py [--cspan PATH/TO/cspan_transcript.json]` prints one line a test and ends
"check: PASS" or "check: FAIL".

 1 inputs    every file of record/ named in sources.tsv has the sha256 written there
 2 recount   the count of who named the H20 is made again from the committee's captions and equals record.tsv, C-SPAN's count
             and the count printed on the card (title and label); the control finds the H200; the search for the company's
             name is made again, with its control
 3 sound     every piece printed inside quotation marks, on the card or in the text, stands word for word in the reading of
             record against the webcast's sound, and holds none of the words that reading leaves unsettled
 4 card      each quotation row of the card is made of the pieces quotes.tsv lists for it, and of nothing else
 5 times     an Eastern minute beside a row holds from the earliest to the latest Eastern time the words can have (the sound
             clip's start under the lowest clock anchor, the caption's start under the highest); "N minutes later" holds
             from the earliest to the latest distance from the Secretary's answer; no other form of time is printed
 6 marks     one row is the witness's and it is the Secretary's; every highlighted stretch is a row of elements.tsv and lies
             inside a quotation that passed test 3
 7 figure    every text of elements.tsv is read back from figure.html
 8 shape     figure.png is 3000 px wide and at most 1.25 times as tall
 9 words     no third-person pronoun for a named person in the public text files (quotations of the record aside)
10 passages  the Nvidia passages, the oath and the post's sentence stand in the saved files
11 cspan     C-SPAN's captions are not held: no transcript file; the three C-SPAN tables hold only counts, speakers, times
             and yes or no; the words this entry marks as C-SPAN's count at most 14 over all files; with --cspan, every run of
             seven or more words that a file shares with the transcript and that stands neither in the committee's captions
             nor in the sound readings is counted too
12 paths     no file of build/ and no text file of the entry names a folder of the machine it was made on
13 manifest  MANIFEST.sha256 names every file and each sum is right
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


def text_files():
    return [p for p in sorted(HERE.rglob("*")) if p.is_file() and p.suffix in (".md", ".tsv", ".py", ".json", ".html", ".txt", ".sha256") and "__pycache__" not in p.parts]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cspan", help="C-SPAN's caption transcript (not held in the entry), for the shared-run part of test 11")
    args = ap.parse_args()
    faults, notes = {}, []
    def test(name, bad):
        faults[name] = bad
        print(f"{name:9s} {'ok' if not bad else 'FAULT: ' + '; '.join(bad)[:400]}")

    spec = json.loads((HERE / "build" / "spec.json").read_text())
    # 1
    bad = []
    for r in tsv("sources.tsv"):
        if r["held_here"] == "not held here":
            continue
        p = HERE / r["held_here"]
        if not p.exists() or sha(p) != r["sha256_of_the_saved_copy_read"]:
            bad.append(r["held_here"])
    test("inputs", bad)
    # 2
    spec_ = importlib.util.spec_from_file_location("mk", HERE / "build" / "make_record.py"); mk = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(mk)
    lines, turns = mk.committee_turns()
    named = mk.named(turns, mk.H20)
    control = sorted({t["speaker"] for t in turns if mk.CONTROL.search(t["text"])})
    rec = {r["key"]: r for r in tsv("record.tsv")}
    cs = {r["key"]: r["value"] for r in tsv("record/cspan_checks.tsv")}
    bad = []
    n, m = rec["N.named_h20"]["value"], rec["N.members"]["value"]
    if str(len(named)) != n: bad.append(f"named {len(named)} against {n}")
    if rec["N.named_h20_cspan"]["value"] != n or cs["named_h20.count"] != n: bad.append("the two caption tracks give different counts")
    yes = {r["speaker"] for r in tsv("record/cspan_h20_named.tsv") if r["chip"] == "H20" and r["counted"] == "yes"}
    if str(len(yes)) != cs["named_h20.count"]: bad.append("record/cspan_h20_named.tsv and record/cspan_checks.tsv differ")
    if len(control) < 5: bad.append("the control finds too few speakers")
    if m != "24" or rec["N.spoke"]["value"] != "24": bad.append("members or spoke is not 24")
    label = re.sub(r"</?b>", "", spec["number_label"])
    title = "".join(t for t, _ in spec["headline"])
    if f"Senators who named the H20: {n} of the committee's {m}." not in label: bad.append("the card's label does not print the count of record.tsv")
    if f"{n} of {m} senators named the H20" not in title: bad.append("the card's title does not print the count of record.tsv")
    comp = sum(1 for t in turns if mk.COMPANY.search(t["text"]))
    if str(comp) != rec["N.company_named"]["value"] or cs["company_named.turns"] != rec["N.company_named_cspan"]["value"]: bad.append("the company's count differs from record.tsv")
    if sum(len(mk.COMPANY_CONTROL.findall(t["text"])) for t in turns) < 50 or int(cs["company_control.times"]) < 50: bad.append("the company search's control finds too little")
    test("recount", bad)
    # 3
    quotes = {q["id"]: q for q in tsv("quotes.tsv")}
    heard = {r["id"]: r["as_heard"] for r in tsv("record/sound_reading_of_record_1.tsv")}
    qspec = {q["id"]: q for q in tsv("build/quotes_spec.tsv")}
    bad, sound_ok = [], set()
    for q in quotes.values():
        reading = heard.get(qspec[q["id"]]["sound_id"], "")
        if not reading.strip() or reading != q["sound_reading"]:
            bad.append(f"{q['id']}: no sound reading, or not the reading of record"); continue
        printed = pieces(q["printed_on_the_card"]) + pieces(q["printed_in_the_text"])
        mine = []
        if not printed:
            mine.append(f"{q['id']}: nothing printed")
        for piece in printed:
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
    for r in spec["rows"]:
        q = quotes.get(r.get("quote_id", ""))
        if not q:
            bad.append("a row without a quotation id"); continue
        shown = r["text"].replace("[[", "").replace("]]", "").strip()
        if not (shown.startswith('"') and shown.endswith('"')) or shown.count('"') != 2:
            bad.append(f"{q['id']}: the row is not one quotation")
        got = [norm(x) for x in shown.strip('"').split(" ... ") if norm(x)]
        listed = [norm(x) for x in pieces(q["printed_on_the_card"])]
        if got != listed:
            bad.append(f"{q['id']}: the card's pieces differ from quotes.tsv")
    test("card", bad)
    # 5
    bad = []
    ck = mk.clock()
    clips = {r["id"]: r for r in tsv("record/sound_readings_public.tsv")}
    spans = mk.caption_spans(lines)
    ans = spans[mk.ANSWER]
    for r in spec["rows"]:
        q = spans.get(r.get("quote_id", ""))
        when = r.get("when", "")
        if not q or not when:
            continue
        lo, hi = int(mk.secs(clips[q["clip_id"]]["clip_start"])), int(mk.secs(q["caption_start"]))
        if lo > hi:
            bad.append(f"{r['quote_id']}: the clip starts after the caption")
        me = re.fullmatch(r"(\d{1,2}:\d\d [AP]M) Eastern", when)
        ml = re.fullmatch(r"(\d+) minutes later", when)
        if me:
            a, b = mk.eastern(lo, ck["low"]), mk.eastern(hi, ck["high"])
            if not (a == b == me.group(1)):
                bad.append(f"{r['quote_id']}: prints {when}; the words lie between {mk.eastern(lo, ck['low'], True)} and {mk.eastern(hi, ck['high'], True)}")
        elif ml:
            a = lo - int(mk.secs(ans["caption_start"])); b = hi - int(mk.secs(clips[ans["clip_id"]]["clip_start"]))
            if not (a > 0 and a // 60 == b // 60 == int(ml.group(1))):
                bad.append(f"{r['quote_id']}: prints {when}; the distance from the answer lies between {a} and {b} seconds")
        else:
            bad.append(f"{r['quote_id']}: a time in a form the check does not know: {when}")
    if ck["near"] < 30 or ck["anchors"] - ck["near"] > ck["anchors"] // 20: bad.append("too few clock anchors agree")
    test("times", bad)
    # 6
    bad = []
    el = tsv("elements.tsv")
    wit = [r for r in spec["rows"] if r.get("witness")]
    if len(wit) != 1 or not quotes.get(wit[0].get("quote_id", ""), {}).get("speaker", "").startswith("Secretary"):
        bad.append("the witness's row is not one row, or not the Secretary's")
    listed = [e["text"] for e in el if e["part"] == "highlight"]
    drawn = [h for r in spec["rows"] for h in mk.highlights(r["text"])]
    if listed != drawn:
        bad.append("elements.tsv does not list the highlighted words as drawn")
    for r in spec["rows"]:
        for h in mk.highlights(r["text"]):
            if r.get("quote_id") not in sound_ok or norm(h) not in norm(quotes[r["quote_id"]]["sound_reading"]):
                bad.append(f"{r.get('quote_id')}: a highlight outside the sound reading")
    test("marks", bad)
    # 7
    page = (HERE / "figure.html").read_text() if (HERE / "figure.html").exists() else ""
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
            body = re.sub(r'"[^"\n]*"', " ", p.read_text())      # quotations of the record are left as they are
            body = re.sub(r"(?m)^.*as captioned: .*$|^.*as read against the sound: .*$", " ", body)   # so are rows that carry the record's words
            for m_ in pron.finditer(body):
                bad.append(f"{name}: {m_.group(0)}")
    for e in el:
        body = re.sub(r'"[^"\n]*"', " ", e["text"])
        if e["part"] != "highlight" and pron.search(body): bad.append("elements.tsv: " + e["element_id"])
    test("words", bad)
    # 10
    bad = []
    for key, f in (("F.notice", "record/nvda-8k-20250415.txt"), ("F.charge", "record/nvda-10q-20250727.txt"),
                   ("F.licenses", "record/nvda-10q-20250727.txt"), ("F.unsold", "record/nvda-10q-20260726.txt")):
        if rec[key]["basis"] not in " ".join((HERE / f).read_text().split()): bad.append(key)
    if not any("RAISE YOUR RIGHT HAND TO SWEAR YOU IN" in t["text"] for t in turns): bad.append("H.sworn")
    post = mk.x_post()
    if "straight from the horse's mouth. Not Dario's horse, of course." not in post["text"].replace("’", "'"): bad.append("X.post")
    if list(post) != ["address", "id", "posted_utc", "author_handle", "author_name", "text_as_returned_json", "reader_answer_sha256", "text"] or post["posted_utc"] != rec["X.post"]["value"]:
        bad.append("X.post: the table's fields")
    if (HERE / "record" / "x_post_2133042053911130466.json").exists(): bad.append("the reader's whole answer is held")
    test("passages", bad)
    # 11
    bad = []
    files = text_files()
    for p in sorted(HERE.rglob("*")):
        if p.is_file() and (re.search(r"cspan_(transcript|turns)", p.name) or sha(p) == CSPAN_SHA):
            bad.append("a file of C-SPAN's captions is held: " + p.relative_to(HERE).as_posix())
    shape = {"record/cspan_h20_named.tsv": {"turn": r"c\d+", "offset": r"\d\d:\d\d:\d\d", "speaker": r"(SEN\.|SEC\.|CHAIR) [A-Z .'\-]{2,28}", "chip": r"H20|H800",
                                            "counted": r"yes|the witness|no: a broken spelling of the H200"},
             "record/clock_anchors.tsv": {"anchor": r"\d+", "committee_line": r"\d+", "committee_webcast_time": r"\d\d:\d\d:\d\d\.\d+", "cspan_part": r"\d+",
                                          "cspan_eastern_stamp": r"\d\d:\d\d:\d\d", "difference_seconds": r"-?\d+\.\d"}}
    for name, cols in shape.items():
        rows = tsv(name)
        if rows and list(rows[0].keys()) != list(cols):
            bad.append(f"{name}: columns other than {', '.join(cols)}")
        for r in rows:
            for c, pat in cols.items():
                if not re.fullmatch(pat, r.get(c) or ""):
                    bad.append(f"{name}: {c} holds {str(r.get(c))[:30]}"); break
    for r in tsv("record/cspan_checks.tsv"):
        if list(r.keys()) != ["key", "value", "what"] or not re.fullmatch(r"yes|no|\d+|[0-9a-f]{64}|(SEN\.|CHAIR)[A-Z .;'\-]+", r["value"]):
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
            own = norm(" ".join(x[2] for x in lines) + " " + " ".join(" ".join(r.values()) for r in tsv("record/sound_reading_of_record_1.tsv"))
                       + " " + " ".join(" ".join(v for v in r.values() if v) for r in tsv("record/sound_readings_public.tsv"))).split()
            owng = {tuple(own[i:i + 7]) for i in range(len(own) - 6)}
            for p in files:
                rel = p.relative_to(HERE).as_posix()
                if rel in ("record/committee_captions_lines.tsv", "record/turns.tsv", "record/sound_reading_of_record_1.tsv", "record/sound_readings_public.tsv") or rel.startswith("MANIFEST"):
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
    # 12
    bad = []
    for p in files:
        rel = p.relative_to(HERE).as_posix()
        if rel.startswith("record/") and not rel.startswith("record/cspan") and rel not in ("record/clock_anchors.tsv", "record/h20_named.tsv", "record/turns.tsv"):
            continue      # the saved sources are as their publishers made them
        if rel == "build/check.py":
            continue
        if re.search(r"(?<![\w.])/(mnt|home|tmp|Users)/", p.read_text(encoding="utf-8", errors="replace")):
            bad.append(rel)
    test("paths", bad)
    # 13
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
