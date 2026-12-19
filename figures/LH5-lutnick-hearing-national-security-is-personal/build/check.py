#!/usr/bin/env python3
"""Check this entry: `python3 -I -B build/check.py` prints one line a test and ends "check: PASS" or "check: FAIL".

 1 inputs    every file named in sources.tsv as held has the sha256 written there; record/originals.tsv names each held
             government file with its sha256 and an address on senate.gov; the two one-row tables name the answers their
             scripts accept
 2 numbers   the big number is the 658 of the sound reading and of both sentences of the written testimony; the label
             prints the testimony's sentence on the funerals and its date; the row prints the reading's 658 and 36; every
             number drawn on the card is one read from a held file; record.tsv holds the numbers read again here
 3 sound     every piece printed inside quotation marks from the hearing stands word for word in the reading of record
             (row LH5-L1) and holds none of the words that reading leaves unsettled
 4 card      the Secretary's row is made of the pieces quotes.tsv lists, and the title's second sentence quotes the last;
             "opening statement, under oath" stands on the captions: the chairman swears the witness in, and the next turn
             is the Secretary's, the turn that carries the quotation; the senator's name carries the party and state of
             record/member_kim.tsv; "that night" is the evening of the hearing's day in Eastern time
 5 passages  the senator's row and the title's first sentence quote the post's second sentence as held in its one-row table;
             nothing of the post's first sentence is drawn
 6 crop      crop1.png and crop2.png are there; the words under their highlights are the testimony's sentences; each crop
             keeps whole lines from the line named to the line named, on the page of the held text
 7 marks     every highlighted stretch is a row of elements.tsv and stands in its source; only the Secretary's row is set
             heavier; the accent colour is used for the title's second sentence and the rule beside the number only; the
             speakers' names are grey; README.md says what each mark means
 8 figure    every text of elements.tsv is read back from figure.html, and the page shows both crops
 9 shape     figure.png is 3000 px wide and at most 1.25 times as tall
10 words     no third-person pronoun for a named person in the public text files (quotations aside), and none of three
             words this repository keeps out
11 cspan     no file of C-SPAN's captions is held and no text file of the entry names that broadcaster
12 paths     no file of build/ and no text file of the entry names a folder of the machine it was made on
13 manifest  MANIFEST.sha256 names every file and each sum is right
"""
import csv, hashlib, html, importlib.util, json, re, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
CSPAN_SHA = "6b9cd423ed068fe4c149a21dc50580f78ce54b7647f3963172b4ad66a9c362b9"     # the copy of C-SPAN's transcript other entries read
KEPT_OUT = ["verif" + "ied", "audi" + "ted", "book" + "marks"]
BROADCASTER = re.compile("C-" + "SPAN", re.I)      # the broadcaster's name (the test's own name, cspan, is not it)
GREY = ("#4a4843", "#77736a")


def tsv(name):
    return list(csv.DictReader((HERE / name).open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9$%' ]+", " ", s.upper().replace("’", "'"))).strip()


def pieces(cell):
    return [x for x in cell.split(" | ") if x.strip()]


def load(name):
    sp = importlib.util.spec_from_file_location(name, HERE / "build" / (name + ".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def text_files():
    return [p for p in sorted(HERE.rglob("*")) if p.is_file() and p.suffix in (".md", ".tsv", ".py", ".json", ".html", ".txt", ".sha256") and "__pycache__" not in p.parts]


def main():
    faults = {}
    def test(name, bad):
        faults[name] = bad
        print(f"{name:9s} {'ok' if not bad else 'FAULT: ' + '; '.join(str(b) for b in bad)[:400]}")

    spec = json.loads((HERE / "build" / "spec.json").read_text())
    mk = load("make_record")
    rows = {r["quote_id"]: r for r in spec["rows"]}
    shown = {k: r["text"].replace("[[", "").replace("]]", "") for k, r in rows.items()}
    # 1
    bad = []
    for r in tsv("sources.tsv"):
        p = HERE / r["held_here"]
        if not p.exists() or sha(p) != r["sha256_of_the_saved_copy_read"]:
            bad.append(r["held_here"])
    for r in tsv("record/originals.tsv"):
        p = HERE / "record" / r["file"]
        if not p.exists() or sha(p) != r["sha256"] or not re.match(r"https://www\.banking\.senate\.gov/", r["address"]):
            bad.append("record/originals.tsv: " + r["file"])
    if tsv(mk.POST)[0]["reader_answer_sha256"] != load("make_x_post_table").SHA: bad.append("the post's table names another answer")
    if tsv("record/member_kim.tsv")[0]["member_table_sha256"] != load("make_member_row").SHA: bad.append("the member row names another table")
    test("inputs", bad)
    # 2
    bad = []
    try:
        P, S = mk.passages(), mk.heard()
        lines, turns = mk.committee_turns(); sworn, op = mk.opening(turns); C = mk.captioned(op)
        N = {k: v for d in (P, S, C) for p in d.values() for k, v in p["numbers"].items()}
    except (AssertionError, StopIteration) as e:
        P, S, C, N, turns = {}, {}, {}, {}, []; bad.append("a sentence or turn is not found: " + str(e))
    rec = {r["key"]: r for r in tsv("record.tsv")}
    if N:
        if not (spec["number"] == N["s658"] == N["p658"] == N["f658"]):
            bad.append(f"the big number {spec['number']} is not the 658 of the sound and of the testimony ({N['s658']}, {N['p658']}, {N['f658']})")
        for where, piece in [(spec["number_label"], f"\"There were {N['f658']} funerals over the next {N['f45']} days.\""),
                             (spec["number_label"], f"September {N['p_day']}, {N['p_year']}"),
                             (shown.get("L1", ""), f"murdered {N['s658']} of my friends"), (shown.get("L1", ""), f"He was {N['s36']}.")]:
            if piece not in where:
                bad.append("the card does not print: " + piece)
        allowed = {N[k] for k in ("s658", "s36", "p_day", "p_year", "f45")} | set(re.findall(r"\d+", rec["H.date"]["value"])) | {"1", "17"}
        drawn = " ".join([spec["kicker"], *(t for t, _ in spec["headline"]), *(r["who"] + " " + r.get("when", "") + " " + r["text"] for r in spec["rows"]),
                          spec["number"], spec["number_label"], spec["crops"]["caption"], *spec.get("foot_small", [])])
        for n in re.findall(r"\d[\d,.]*\d|\d", drawn):
            if n.strip(".,") not in allowed and n.strip(".,").lstrip("0") not in allowed:
                bad.append(f"a number drawn that no held file gives: {n}")
        for key, want in [("S.658", N["s658"]), ("S.brother", N["s36"]), ("P.658", f"{N['p658']}; September {N['p_day']}, {N['p_year']}"),
                          ("P.funerals", f"{N['f658']}; {N['f45']}"), ("C.funerals", N["c40"]), ("S.floors", f"{N['s101']}; {N['s105']}"), ("P.floors", f"{N['p101']}; {N['p105']}")]:
            if rec.get(key, {}).get("value") != want:
                bad.append(f"record.tsv {key} is not the number read again")
    test("numbers", bad)
    # 3
    bad, sound_ok = [], False
    quotes = {q["id"]: q for q in tsv("quotes.tsv")}
    hr = mk.heard_row()
    reading = hr["as_heard"]
    unsettled = mk.unsettled()
    q = quotes.get("L1", {})
    if not reading.strip() or q.get("sound_reading") != reading:
        bad.append("L1: no sound reading, or not the reading of record")
    title_acc = re.findall(r'"([^"]+)"', spec["headline"][1][0])
    for piece in pieces(q.get("printed_on_the_card", "")) + title_acc + [x for x in re.split(r"\s*\.\.\.\s*", shown.get("L1", "").strip('"')) if x.strip()]:
        if norm(piece) not in norm(reading):
            bad.append(f"L1: not in the sound reading: {piece[:50]}")
        for out in unsettled:
            if norm(out) in norm(piece):
                bad.append(f"L1: prints words the sound leaves unsettled: {out}")
    if len(unsettled) < 2: bad.append("the unsettled words were not read from the sound reading")
    sound_ok = not bad
    test("sound", bad)
    # 4
    bad = []
    r1 = shown.get("L1", "").strip()
    if not (r1.startswith('"') and r1.endswith('"')) or r1.count('"') != 2:
        bad.append("L1: the row is not one quotation")
    got = [norm(x) for x in re.split(r"\s*\.\.\.\s*", r1.strip('"')) if norm(x)]
    listed = [norm(x) for x in pieces(q.get("printed_on_the_card", ""))]
    if got != listed[:2] or [norm(x) for x in title_acc] != listed[2:]:
        bad.append("L1: the card's pieces differ from quotes.tsv")
    if turns:
        quoted = next((t for t in turns if norm(q.get("committee_captions", "")) and norm(q["committee_captions"]) in norm(t["text"])), None)
        if "under oath" in rows["L1"].get("when", "") or "under oath" in spec["headline"][1][0]:
            if not (SWORN_OK := (op["speaker"] == "SEC. LUTNICK" and quoted is not None and quoted["turn"] == op["turn"] == sworn["turn"] + 1 == int(q.get("turn") or 0))):
                bad.append("L1: the quotation is not in the Secretary's turn right after the swearing-in")
            if q.get("turn_after_the_witness_is_sworn") != "yes" or rec.get("H.sworn", {}).get("value") != "yes":
                bad.append("L1: quotes.tsv or record.tsv does not show the oath")
    else:
        bad.append("no swearing-in turn in the captions")
    m = tsv("record/member_kim.tsv")[0]
    if f"({m['party_state'].split('-')[0]}-{mk.party(m['party_state']).split('-')[1]})" not in rows["K1"]["who"] or m["senator"].split()[-1] not in rows["K1"]["who"].upper().title():
        bad.append("K1: the senator's name, party or state is not that of the member row")
    X = mk.post()
    if "that night" in rows["K1"].get("when", "") and not (X["eastern"].strftime("%Y-%m-%d") == rec["H.date"]["value"] and X["eastern"].hour >= 18):
        bad.append("K1: the post is not of the evening of the hearing's day, Eastern time")
    test("card", bad)
    # 5
    bad = []
    second, first = X["sentences"][1], X["sentences"][0]
    if X["sentences"] != [s.strip() for s in re.findall(r"[^.!?]+[.!?]", json.loads(tsv(mk.POST)[0]["text_as_returned_json"]).replace("’", "'"))] or len(X["sentences"]) != 2:
        bad.append("the post is not two sentences")
    k = shown.get("K1", "").strip()
    if not (k.startswith('"... ') and k.endswith('"')) or k[5:-1] != second:
        bad.append("K1: the row is not the post's second sentence, word for word")
    ink = re.findall(r'"([^"]+)"', spec["headline"][0][0])
    if len(ink) != 1 or ink[0] not in second:
        bad.append("the title's first sentence does not quote the post's second sentence")
    if quotes.get("K1", {}).get("printed_on_the_card", "").split(" | ") != [second, ink[0] if ink else ""]:
        bad.append("quotes.tsv K1 is not what the card prints")
    page = (HERE / "figure.html").read_text() if (HERE / "figure.html").exists() else ""
    text = norm(html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page, flags=re.S)))
    if norm("corrupt") in text or norm(first) in text: bad.append("the post's first sentence is drawn")
    test("passages", bad)
    # 6
    bad = []
    crops = {c["crop"]: c for c in tsv("record/crops.tsv")}
    for n in ("crop1.png", "crop2.png"):
        p = HERE / n
        if not p.exists() or p.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
            bad.append("no " + n)
    if P:
        part = P["P.658"]["sentence"][P["P.658"]["sentence"].find("terrorists"):]
        want = {"crop1.png": [P["P.personal"]["sentence"], part], "crop2.png": [P["P.quietly"]["sentence"]]}
        ends = {"crop1.png": ("National security is personal to me.", "he was 36. So was"), "crop2.png": ("That day, I learned", "Not now. Not ever.")}
        for n, w in want.items():
            c = crops.get(n, {})
            if c.get("words_under_the_highlight", "").split(" | ") != w:
                bad.append(f"{n}: the words under the highlight are not the testimony's sentences")
            if not c.get("first_line_kept", "").startswith(ends[n][0]) or not c.get("last_line_kept", "").endswith(ends[n][1]):
                bad.append(f"{n}: not the lines named")
            if str(P["P.personal"]["page"]) != c.get("page_of_the_file") or c.get("file") != Path(P["P.personal"]["file"]).stem + ".pdf":
                bad.append(f"{n}: not the page of the passage")
            flat = " ".join((HERE / P["P.personal"]["file"]).read_text(encoding="utf-8").split("\f")[0].split())
            if c.get("first_line_kept", "") not in flat or c.get("last_line_kept", "") not in flat:
                bad.append(f"{n}: a line kept is not a line of the held text")
    if spec["crops"]["images"] != ["crop1.png", "crop2.png"] or spec["crops"]["caption"] != "Secretary Lutnick's written testimony to the committee, page 1":
        bad.append("the card's crop block is not the two crops of page 1")
    test("crop", bad)
    # 7
    el = tsv("elements.tsv")
    hl_listed = [e["text"] for e in el if e["part"] == "highlight"]
    hl_rows = [h for r in spec["rows"] for h in mk.highlights(r["text"])]
    hl_want = hl_rows + [h for n in ("crop1.png", "crop2.png") for h in crops.get(n, {}).get("words_under_the_highlight", "").split(" | ")]
    bad = [] if hl_listed == hl_want else ["elements.tsv does not list the highlighted words as drawn"]
    for h in mk.highlights(rows["L1"]["text"]):
        if not sound_ok or norm(h) not in norm(reading): bad.append("L1: a highlight outside the sound reading")
    for h in mk.highlights(rows["K1"]["text"]):
        if h not in second: bad.append("K1: a highlight outside the post")
    heavy = re.findall(r'<div class="row( heavy)?"><div class="who">([^<]*)', page)
    if [bool(h) for h, _ in heavy] != [bool(r.get("heavy")) for r in spec["rows"]] or [r["quote_id"] for r in spec["rows"] if r.get("heavy")] != ["L1"]:
        bad.append("not the Secretary's row alone is set heavier")
    if re.findall(r'<span class="accent">([^<]*)</span>', page) != [html.escape(spec["headline"][1][0], quote=False)] or page.count('class="bar0"') != 1:
        bad.append("the accent colour is not on the title's second sentence and the number's rule alone")
    css = re.search(r"<style>(.*?)</style>", page, re.S).group(1) if "<style>" in page else ""
    who = re.search(r"\.who\{[^}]*color:(#[0-9a-f]{6})", css); when = re.search(r"\.when\{[^}]*color:(#[0-9a-f]{6})", css)
    acc = re.search(r"\.bar0\{[^}]*background:(#[0-9a-f]{6})", css); acct = re.search(r"h1 \.accent\{color:(#[0-9a-f]{6})", css)
    if not who or who.group(1) not in GREY or not when or when.group(1) not in GREY: bad.append("a speaker's name is not grey")
    if not acc or not acct or acc.group(1) in GREY: bad.append("the accent colour is missing")
    readme = (HERE / "README.md").read_text() if (HERE / "README.md").exists() else ""
    for must in ("accent colour marks the Secretary's statement", "every speaker's name is grey", "the Secretary's words are set heavier", "pink highlight marks"):
        if must.lower() not in readme.lower(): bad.append("README.md does not say: " + must)
    test("marks", bad)
    # 8
    bad = [e["element_id"] for e in el if e["part"] not in ("highlight",) and not e["element_id"].endswith(".picture") and e["element_id"] != "big.rule" and norm(e["text"]) not in text]
    bad += [e["element_id"] for e in el if e["part"] == "highlight" and not e["element_id"].startswith("crop") and norm(e["text"]) not in text]
    for n in ("crop1.png", "crop2.png"):
        if f'<img src="{n}"' not in page: bad.append("the page does not show " + n)
    if page.count('class="hl"') != len(hl_rows): bad.append("the page's highlights are not those of the spec")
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
        if e["part"] != "highlight" and pron.search(re.sub(r'"[^"\n]*"', " ", e["text"])): bad.append("elements.tsv: " + e["element_id"])
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel.startswith("record/") and rel not in ("record/crops.tsv", "record/member_kim.tsv"):
            continue
        body = p.read_text(encoding="utf-8", errors="replace").lower()
        for wd in KEPT_OUT:
            if re.search(r"\b" + wd + r"\b", body): bad.append(f"{rel}: {wd}")
    test("words", bad)
    # 11
    bad = []
    for p in sorted(HERE.rglob("*")):
        if p.is_file() and (re.search(r"cspan|c-span", p.name, re.I) or sha(p) == CSPAN_SHA):
            bad.append("a file of C-SPAN's captions is held: " + p.relative_to(HERE).as_posix())
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel in ("build/check.py", "build/planted_faults.py"):
            continue
        if BROADCASTER.search(p.read_text(encoding="utf-8", errors="replace")):
            bad.append("names the broadcaster: " + rel)
    test("cspan", bad)
    # 12
    bad = []
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if (rel.startswith("record/") and rel not in ("record/crops.tsv", "record/turns.tsv", "record/originals.tsv", "record/member_kim.tsv")) or rel == "build/check.py":
            continue      # the saved sources are as their publishers made them
        if re.search(r"(?<![\w.])/(mnt|home|tmp|Users)/", p.read_text(encoding="utf-8", errors="replace")):
            bad.append(rel)
    test("paths", bad)
    # 13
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
    k = sum(1 for v in faults.values() if v)
    print(f"check: {'PASS' if not k else 'FAIL'} ({len(faults)} tests, {k} faults)")
    return 1 if k else 0


if __name__ == "__main__":
    sys.exit(main())
