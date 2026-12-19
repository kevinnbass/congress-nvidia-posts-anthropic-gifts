#!/usr/bin/env python3
"""Check this entry: `python3 -I -B build/check.py` prints one line a test and ends "check: PASS" or "check: FAIL".

 1 inputs    every file named in sources.tsv as held has the sha256 written there; record/originals.tsv names each held
             government file with its sha256 and a government address; the member row names the table its script accepts
 2 numbers   every figure of the card is the one read from its held text by its sentence: $303 million, $235 million and
             $450 million for the Bureau's paragraph, the Under Secretary's $122 and $301 million; the $68 million is the
             request less the enacted sum; every number drawn on the card is one read from a held file; record.tsv holds
             the numbers read again here
 3 bars      three bars on one scale: each bar's value is the figure read for its document, the enacted bar alone is in
             the accent colour, and in figure.png each bar's drawn length is its value's share of the track, within a pixel
 4 sound     the reading of the sound is the keeper's file of record (its sha256); every piece printed inside quotation
             marks from the hearing stands word for word in the column as_heard of ONE row (pieces are printed apart, never
             joined), and holds no word that the column not_settled_by_the_sound of any row names (a word the same row's
             as_heard also carries is settled there)
 5 card      the Secretary's row is made of the pieces quotes.tsv lists and the title quotes the highlighted sentence;
             "to Sen. Kevin Cramer" stands on the captions (the quoted turn is the Secretary's and answers the senator's
             turn) and "R-N.D." on the member row; "under oath": the witness was sworn in an earlier turn of the hearing
 6 passages  the Under Secretary's row (testimony of June 12, 2025) stands word for word in the held testimony, piece by
             piece, its highlights in the sentences read and its name line the testimony's own; every quotation in LIMITS.md stands in a
             held text, the reading of the sound, the committee's captions or the card's title
 7 crop      the three crops are there; each keeps whole lines from the line named to the line named, on the page of the
             held text that carries the passage; the words under the highlights are the two amounts
 8 marks     every highlighted stretch is a row of elements.tsv and stands in its source; only the Secretary's row is set
             heavier; the accent colour is used for the enacted bar, the big number and the rule beside it only (the title
             is ink); the requested bars are one grey; names are grey; README.md says what each mark means
 9 figure    every text of elements.tsv is read back from figure.html, and the page shows the crops with the "..." between
10 shape     figure.png is 3000 px wide and at most 1.25 times as tall
11 words     no third-person pronoun for a named person in the public text files (quotations aside), and none of three
             words this repository keeps out
12 cspan     no file of C-SPAN's captions is held and no text file of the entry names that broadcaster (the keeper's file of
             record, copied unchanged and checked by its sha256, aside: its row LH7-L1, which this card does not use, names it)
13 paths     no file of build/ and no text file of the entry names a folder of the machine it was made on
14 negatives claim T5: the count of caption turns that carry BUDGET, by speaker, is the one record.tsv and claims.tsv give, and
             the control (ENTITY LIST or ENTITIES LIST) finds turns, so the search can find a word that is there
15 captions  the caption words LIMITS.md gives with turn numbers stand in those turns; the turn of the question on the
             security detail and the senator's next turn carry different labels, so LIMITS.md names no senator there; claim
             T1's hours and minutes and claim T4's minutes are those of the captions' clock, and T4's line answers Senator Cramer
16 member    the money row is one row, "cramer", of the members' table whose sha256 build/make_member_money.py names; claim T7
             prints its sum, lines and people; the card prints no money of it, and LIMITS.md says so
17 claims    claims.tsv has the CARD rows 1 to 6 and the TEXT rows T1 to T7; every row of record.tsv a claim rests on exists;
             T6 is card 1 of the entry BH2 letter for letter
18 manifest  MANIFEST.sha256 names every file and each sum is right
"""
import csv, hashlib, html, importlib.util, json, os, re, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
CSPAN_SHA = "6b9cd423ed068fe4c149a21dc50580f78ce54b7647f3963172b4ad66a9c362b9"     # the copy of C-SPAN's transcript other entries read
KEPT_OUT = ["verif" + "ied", "audi" + "ted", "book" + "marks"]
BROADCASTER = re.compile("C-" + "SPAN", re.I)
GREY = ("#4a4843", "#77736a")
SOUND_SHA = "f7c7498ec8561c41ba1e9eb5a59718cb5102bce793d331eee0cc7bba185d4e32"    # the keeper's file of record
GOV = re.compile(r"https://(www\.govinfo\.gov|docs\.house\.gov|www\.banking\.senate\.gov)/")


def tsv(name):
    return list(csv.DictReader((HERE / name).open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9$%' ]+", " ", s.upper().replace("’", "'"))).strip()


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

    mk = load("make_record")
    spec = mk.resolved_spec()
    raw_spec = json.loads((HERE / "build" / "spec.json").read_text())
    rows = {r["quote_id"]: r for r in spec["rows"]}
    shown = {k: r["text"].replace("[[", "").replace("]]", "") for k, r in rows.items()}
    page = (HERE / "figure.html").read_text() if (HERE / "figure.html").exists() else ""
    text = norm(html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page, flags=re.S)))
    rec = {r["key"]: r for r in tsv("record.tsv")}
    # 1 inputs
    bad = []
    for r in tsv("sources.tsv"):
        p = HERE / r["held_here"]
        if not p.exists() or sha(p) != r["sha256_of_the_saved_copy_read"]:
            bad.append(r["held_here"])
    for r in tsv("record/originals.tsv"):
        p = HERE / "record" / r["file"]
        if not p.exists() or sha(p) != r["sha256"] or not GOV.match(r["address"]):
            bad.append("record/originals.tsv: " + r["file"])
    held = {r["file"] for r in tsv("record/originals.tsv")}
    for p in (HERE / "record").iterdir():
        if p.suffix in (".pdf", ".htm") and p.name not in held:
            bad.append("a government file not in record/originals.tsv: " + p.name)
    if tsv("record/member_cramer.tsv")[0]["member_table_sha256"] != load("make_member_row").SHA: bad.append("the member row names another table")
    if sha(HERE / mk.SOUND) != SOUND_SHA: bad.append("the reading of the sound is not the keeper's file of record")
    pub = tsv("record/sound_readings_public_3_lh7.tsv")
    if not pub or any(not r["id"].startswith("LH7-") for r in pub): bad.append("the answers as returned hold a row that is not LH7")
    if "b4bbdb92708f04ad592a67c172f13a3798b2d4a9be26ab72a91b532f283da9e5" not in (HERE / "sources.tsv").read_text(): bad.append("sources.tsv does not state the answers' source sha256")
    test("inputs", bad)
    # 2 numbers
    bad = []
    try:
        P = mk.passages(); F = mk.figures(P)
        N = {k: v for p in P.values() for k, v in p["numbers"].items()}
    except (AssertionError, StopIteration, KeyError) as e:
        P, F, N = {}, {}, {}; bad.append("a sentence is not found: " + str(e))
    S = mk.sound_rows()
    if N:
        mil = lambda d: f"${d // 1_000_000} million"
        if F["gap"] != F["req26"] - F["law26"] or spec["number"] != mil(F["gap"]):
            bad.append(f"the big number {spec['number']} is not the request less the enacted sum ({mil(F['req26'] - F['law26'])})")
        for want in (f"({mil(F['req26'])} asked, {mil(F['law26'])} given)", "fiscal " + N["lfy"]):
            if want not in spec["number_label"]: bad.append("the label does not print: " + want)
        if mil(F["req26"]) not in spec["headline"][1][0]: bad.append("the title's second sentence is not the request read")
        k = shown.get("K25", "")
        for want in (f"${N['k25m']} million for BIS", f"almost {N['k25a']} Export Enforcement Special Agents", f"The {N['k25fy']} President's Budget"):
            if want not in k: bad.append("row 2 does not print: " + want)
        if int(N["k25m"]) * 1_000_000 != F["req26"]: bad.append(f"the testimony's ${N['k25m']} million is not the Budget Appendix's {N['b26']}")
        if f"June {N['k25day']}, {N['k25year']}" not in spec["foot_small"][0] or f"June {N['k25day']}, {N['k25year']}" not in rows["K25"]["when"]:
            bad.append("the testimony's date is not the one read")
        allowed = set()
        for key in ("B26.amount", "B26.year", "L.amount", "L.title", "B27.amount", "B27.year", "K25.who", "K25.request", "K25.agents"):
            allowed |= set(re.findall(r"\d+", P[key]["sentence"].replace(",", "")))
        allowed |= {str(F[x] // 1_000_000) for x in ("req26", "law26", "req27", "gap")} | set(re.findall(r"\d+", rec["H.date"]["value"])) | {"17"}
        for sid in ("LH7-L2", "LH7-L3"):
            allowed |= set(re.findall(r"\d+", S[sid]["as_heard"].replace(",", "")))
        b = spec["bars"]
        drawn = " ".join([spec["kicker"], *(t for t, _ in spec["headline"]), *(r["who"] + " " + r.get("when", "") + " " + r["text"] for r in spec["rows"]),
                          b["head"], *(x["when"] + " " + x["who"] + " " + x["doc"] + " " + x["text"] for x in b["items"]),
                          spec["number"], spec["number_label"], *(c["caption"] for c in spec["crops"]), *spec.get("foot_small", [])])
        for n in re.findall(r"\d[\d,]*", drawn.replace("119-74", "119 74")):
            if n.replace(",", "") not in allowed:
                bad.append(f"a number drawn that no held file gives: {n}")
        for key, want in [("B26.amount", f"{N['b26']}; {N['b26n']}"), ("L.amount", f"{N['l']}; {N['ln']}"), ("B27.amount", f"{N['b27']}; {N['b27n']}"),
                          ("K.request", f"{N['k122']}; {N['k301']}; {N['k147']}"), ("K.positions", f"{N['k299']}; {N['k669']}"), ("F.gap", str(F["gap"])),
                          ("K25.request", f"{N['k25fy']}; {N['k25m']}"), ("K25.agents", N["k25a"]), ("F.k25", str(int(N["k25m"]) * 1_000_000)),
                          ("B26.enf", f"{N['b26e1']}; {N['b26e2']}; {N['b26e3']}"), ("B27.enf", f"{N['b27e1']}; {N['b27e2']}; {N['b27e3']}"),
                          ("B26.ba", f"{N['b26ba1']}; {N['b26ba2']}; {N['b26ba3']}"), ("P118.amount", f"{N['p118']}; {N['p118n']}"), ("W.staff", N["w20"])]:
            if rec.get(key, {}).get("value") != want:
                bad.append(f"record.tsv {key} is not the number read again")
    known = set(re.findall(r"\d+", ((HERE / "record.tsv").read_text() + (HERE / "quotes.tsv").read_text()).replace(",", "")))
    lim = (HERE / "LIMITS.md").read_text() if (HERE / "LIMITS.md").exists() else ""
    for n in re.findall(r"\d[\d,]*", re.sub(r"`[^`]*`", " ", lim)):
        if n.replace(",", "") not in known: bad.append(f"LIMITS.md names a number that no row of record.tsv or quotes.tsv holds: {n}")
    test("numbers", bad)
    # 3 bars
    bad = []
    items = spec["bars"]["items"]
    if F:
        want = {"B26.amount": F["req26"], "L.amount": F["law26"], "B27.amount": F["req27"]}
        if [x["key"] for x in items] != ["B26.amount", "L.amount", "B27.amount"]: bad.append("the bars are not the three figures in order")
        for x in items:
            if x["value"] * 1_000_000 != want.get(x["key"]) or x["text"] != f"${x['value']} million":
                bad.append(f"the bar {x['key']} is drawn to {x['value']}, not to the figure read")
        if [bool(x.get("accent")) for x in items] != [False, True, False]: bad.append("the accent bar is not the enacted one")
        if [x["when"] for x in items] != [f"Fiscal {N['b26y3']}", f"Fiscal {N['lfy']}", f"Fiscal {N['b27y3']}"]: bad.append("a bar's year is not its document's")
        if [x["doc"] for x in items] != [f"Budget Appendix, fiscal {N['b26y3']}", "Public Law " + N["lno"].replace("–", "-"), f"Budget Appendix, fiscal {N['b27y3']}"]:
            bad.append("a bar's document is not named as read")
    drawn_rows = tsv("record/bars_drawn.tsv") if (HERE / "record/bars_drawn.tsv").exists() else []
    try:
        from PIL import Image
        img = Image.open(HERE / "figure.png").convert("RGB")
        top = max(x["value"] for x in items)
        if len(drawn_rows) != len(items): bad.append("record/bars_drawn.tsv does not have the three bars")
        for x, d in zip(items, drawn_rows):
            if int(d["value"]) != x["value"]: bad.append(f"the page draws {d['value']} where the spec has {x['value']}")
            left, y, track = float(d["track_left_px"]), round(float(d["bar_middle_y_px"])), float(d["track_width_px"])
            colour = img.getpixel((int(left) + 3, y))
            run = 0
            while img.getpixel((int(left) + run, y)) == colour: run += 1
            expect = track * x["value"] / top
            if abs(run - expect) > 1.0:
                bad.append(f"the bar for {x['key']} is {run} px long in figure.png; {x['value']} of {top} on a {track:.0f} px track is {expect:.1f}")
    except (OSError, ValueError, KeyError, IndexError) as e:
        bad.append("the bars could not be measured: " + str(e))
    test("bars", bad)
    # 4 sound
    bad = []
    quotes = {q["id"]: q for q in tsv("quotes.tsv")}
    qs = {q["id"]: q for q in mk.quote_specs()}
    lines, turns = mk.committee_turns()
    if sha(HERE / mk.SOUND) != SOUND_SHA: bad.append("the reading is not the keeper's file of record")
    unsettled = sorted({u for r in S.values() for u in re.findall(r'"([^"]+)"', r["not_settled_by_the_sound"])})
    def words_in(a, b):
        return re.search(r"(?<![A-Z0-9$%'])" + re.escape(norm(a)) + r"(?![A-Z0-9%'])", norm(b)) is not None
    for qid, q in qs.items():
        ids = [x.strip() for x in q["sound_ids"].split("|")]
        if any(i not in S or not S[i]["as_heard"].strip() for i in ids): bad.append(f"{qid}: a line has no reading of the sound")
        printed = []
        if q["card_row"]:
            printed += mk.pieces_of_row(q["card_row"]) + [q["title_quote"]] + mk.highlights(q["card_row"])
        printed += [x for x in q["printed_in_limits"].split(" | ") if x.strip()]
        for piece in printed:
            home = [i for i in ids if i in S and norm(piece) in norm(S[i]["as_heard"])]
            if not home:
                bad.append(f"{qid}: not word for word in the column as_heard of one row: {piece[:60]}"); continue
            for u in unsettled:
                if words_in(u, piece) and not words_in(u, S[home[0]]["as_heard"]):
                    bad.append(f"{qid}: prints words the sound leaves unsettled: {u}")
        if quotes.get(qid, {}).get("sound_reading") != " | ".join(S[i]["as_heard"] for i in ids if i in S): bad.append(f"{qid}: quotes.tsv does not carry the reading")
    if shown.get("L1") != qs["L1"]["card_row"].replace("[[", "").replace("]]", ""): bad.append("L1: the row is not the one in build/quotes_spec.tsv")
    sound_ok = not bad
    test("sound", bad)
    # 5 card
    bad = []
    r1 = shown.get("L1", "").strip()
    for qid in ("L1", "K25"):
        if not re.fullmatch(r'"[^"]+"(?: \.\.\. "[^"]+")*', shown.get(qid, "").strip()): bad.append(f"{qid}: the row is not quoted pieces with the three dots between them, outside the marks")
    if [norm(x) for x in quotes.get("L1", {}).get("printed_on_the_card", "").split(" | ")] != [norm(x) for x in mk.pieces_of_row(rows["L1"]["text"])] + [norm(qs["L1"]["title_quote"])]:
        bad.append("L1: the card's pieces differ from quotes.tsv")
    tq = re.findall(r'"([^"]+)"', spec["headline"][0][0])
    hl1 = mk.highlights(rows["L1"]["text"])
    if tq != [qs["L1"]["title_quote"]] or len(hl1) != 1 or not norm(hl1[0]).endswith(norm(tq[0] if tq else "-")): bad.append("the title does not quote the row's highlighted sentence")
    sworn = next((t for t in turns if mk.SWORN in t["text"]), None)
    qt = next((t for t in turns if norm(qs["L1"]["caption_words"]) in norm(t["text"])), None)
    prev = next((t for t in turns if qt and t["turn"] == qt["turn"] - 1), None)
    m = tsv("record/member_cramer.tsv")[0]
    if not qt or qt["speaker"] != "SEC. LUTNICK" or not prev or prev["speaker"] != "SEN. " + m["senator"].split()[-1].upper():
        bad.append("L1: the quoted turn is not the Secretary's answer to the senator's turn")
    if f"Sen. {m['senator']} ({mk.party(m['party_state'])})" not in rows["L1"]["when"]: bad.append("L1: the senator's name, party or state is not that of the member row")
    if "under oath" in rows["L1"]["when"] and not (sworn and qt and sworn["turn"] < qt["turn"] and "SECRETARY LUTNICK" in sworn["text"] and rec.get("H.sworn", {}).get("value") == "yes"):
        bad.append("L1: no swearing-in of the witness before the quoted turn")
    test("card", bad)
    # 6 passages
    bad = []
    if P:
        kes = " ".join(" ".join(mk.pages_of(mk.K25)).split())
        for piece in mk.pieces_of_row(rows["K25"]["text"]):
            if piece not in kes: bad.append(f"K25: not in the held testimony: {piece[:50]}")
        sents = P["K25.request"]["sentence"] + " " + P["K25.agents"]["sentence"]
        for h in mk.highlights(rows["K25"]["text"]):
            if h not in sents: bad.append("K25: a highlight is not in the sentences read")
        first = " ".join(mk.pages_of(mk.K25)[0].split())
        sub = re.search(r"HFAC - (.+? Subcommittee)", first)
        if not sub or rows["K25"]["when"] != f"written testimony to the House {sub.group(1)}, June {N['k25day']}, {N['k25year']}": bad.append("K25: the name line is not the testimony's own words and date")
    held_text = " ".join(" ".join(mk.pages_of(f.name)) for f in sorted((HERE / "record").iterdir()) if f.suffix in (".txt", ".htm"))
    held_text += " " + re.sub(r"(\w)- (\w)", r"\1\2", held_text)          # a word broken at a line's end, joined again
    pool = norm(held_text + " " + " ".join(r["as_heard"] for r in S.values()) + " " + " ".join(t["text"] for t in turns) + " " + " ".join(t for t, _ in spec["headline"]))
    lim = (HERE / "LIMITS.md").read_text() if (HERE / "LIMITS.md").exists() else ""
    for q in re.findall(r'"([^"\n]+)"', lim):
        if norm(q) not in pool: bad.append(f"LIMITS.md quotes words no held text or reading carries: {q[:50]}")
    test("passages", bad)
    # 7 crop
    bad = []
    crops = {c["crop"]: c for c in tsv("record/crops.tsv")}
    want = {"crop1a.png": ("UREAU", "OPERATIONS AND ADMINISTRATION", [], "L.heading"),
            "crop1b.png": ("to any price limitation", "shall remain available until expended: Pro-", [f"${N.get('l', '?')},"], "L.amount"),
            "crop2.png": ("without regard to any price limitation", "shall remain available until expended: Provided, That the", [f"${N.get('b26', '?')},"], "B26.amount")}
    for n, (first, last, under, key) in want.items():
        p = HERE / n
        if not p.exists() or p.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n": bad.append("no " + n); continue
        c = crops.get(n, {})
        if not c.get("first_line_kept", "").replace(" ", "").find(first.replace(" ", "")) >= 0 or not c.get("last_line_kept", "").endswith(last):
            bad.append(f"{n}: not the lines named")
        if [x for x in c.get("words_under_the_highlight", "").split(" | ") if x] != under: bad.append(f"{n}: the words under the highlight are not the amount")
        if P and (str(P[key]["page"]) != c.get("page_of_the_file") or Path(P[key]["file"]).stem + ".pdf" != c.get("file")):
            bad.append(f"{n}: not the page of the passage {key}")
        if P and n != "crop1a.png":
            flat = mk.pages_of(Path(P[key]["file"]).name)[int(c["page_of_the_file"]) - 1]
            if c.get("first_line_kept", "") not in flat.replace("Pro- vided", "Pro-") and c.get("first_line_kept", "") not in flat: bad.append(f"{n}: a line kept is not a line of the held text")
            for u in under:
                if u not in P[key]["sentence"] + ",": bad.append(f"{n}: the highlighted amount is not the passage's")
    used_imgs = [i for c in spec["crops"] for i in c["images"]]
    if not all(i in crops for i in used_imgs): bad.append("the card shows a crop that crops.tsv does not describe")
    test("crop", bad)
    # 8 marks
    el = tsv("elements.tsv")
    hl_listed = [e["text"] for e in el if e["part"] == "highlight"]
    hl_rows = [h for r in spec["rows"] for h in mk.highlights(r["text"])]
    hl_want = hl_rows + [h for i in used_imgs for h in crops.get(i, {}).get("words_under_the_highlight", "").split(" | ") if h]
    bad = [] if hl_listed == hl_want else ["elements.tsv does not list the highlighted words as drawn"]
    for h in mk.highlights(rows["L1"]["text"]):
        if not sound_ok or norm(h) not in norm(S["LH7-L3"]["as_heard"]): bad.append("L1: a highlight outside the sound reading")
    heavy = re.findall(r'<div class="row( heavy)?"><div class="who">([^<]*)', page)
    if [bool(h) for h, _ in heavy] != [bool(r.get("heavy")) for r in spec["rows"]] or [r["quote_id"] for r in spec["rows"] if r.get("heavy")] != ["L1"]:
        bad.append("not the Secretary's row alone is set heavier")
    if re.findall(r'<span class="accent">', page) or [k for _, k in spec["headline"]] != ["ink", "ink"] or page.count('class="bar0"') != 1:
        bad.append("the title is not all ink, or the number's rule is not drawn once")
    if re.findall(r'class="bar (acc|grey)" data-value="(\d+)"', page) != [("grey", "303"), ("acc", "235"), ("grey", "450")]:
        bad.append("the bars' colours are not grey, accent, grey")
    css = re.search(r"<style>(.*?)</style>", page, re.S).group(1) if "<style>" in page else ""
    get = lambda pat: (re.search(pat, css) or [None, None])[1]
    who, when, bwho, bdoc = get(r"\.who\{[^}]*color:(#[0-9a-f]{6})"), get(r"\.when\{[^}]*color:(#[0-9a-f]{6})"), get(r"\.bwho\{[^}]*color:(#[0-9a-f]{6})"), get(r"\.bdoc\{[^}]*color:(#[0-9a-f]{6})")
    acc, acct, accbar, grey = get(r"\.bar0\{[^}]*background:(#[0-9a-f]{6})"), get(r"h1 \.accent\{color:(#[0-9a-f]{6})"), get(r"\.bar\.acc\{background:(#[0-9a-f]{6})"), get(r"\.bar\.grey\{background:(#[0-9a-f]{6})")
    if any(c not in GREY for c in (who, when, bwho, bdoc)): bad.append("a speaker's or document's name is not grey")
    num = get(r"\.num\{[^}]*color:(#[0-9a-f]{6})")
    if not acc or not acct or acc in GREY or accbar != acc or num != acct: bad.append("the accent colour is not on the enacted bar, the rule and the big number")
    if not grey or grey == acc: bad.append("the requested bars are not grey")
    readme = (HERE / "README.md").read_text() if (HERE / "README.md").exists() else ""
    for must in ("accent colour marks what Congress enacted", "the two requested bars are one grey", "every speaker's or document's name is grey",
                 "the Secretary's words are set heavier", "pink highlight marks"):
        if must.lower() not in readme.lower(): bad.append("README.md does not say: " + must)
    test("marks", bad)
    # 9 figure
    bad = [e["element_id"] for e in el if e["part"] != "highlight" and not e["element_id"].endswith((".picture", ".bar")) and e["element_id"] != "big.rule" and norm(e["text"]) not in text]
    bad += [e["element_id"] for e in el if e["part"] == "highlight" and not e["element_id"].startswith("crop") and norm(e["text"]) not in text]
    for c in spec["crops"]:
        for i in c["images"]:
            if f'<img src="{i}"' not in page: bad.append("the page does not show " + i)
        if c.get("gap") and '<p class="gap">...</p>' not in page: bad.append("no '...' between the two pieces of the law")
    if page.count('class="hl"') != len(hl_rows): bad.append("the page's highlights are not those of the spec")
    test("figure", bad)
    # 10 shape
    bad = []
    fig = HERE / "figure.png"
    if fig.exists():
        w, h = struct.unpack(">II", fig.read_bytes()[16:24])
        if w != 3000 or h > 1.25 * w: bad.append(f"{w} by {h}")
    else:
        bad.append("no figure.png")
    test("shape", bad)
    # 11 words
    pron = re.compile(r"\b(he|she|him|his|her|hers|himself|herself)\b", re.I)
    bad = []
    for name in ["LIMITS.md", "CHECKS.md", "REPRODUCE.md", "README.md", "claims.tsv", "sources.tsv", "record.tsv"]:
        p = HERE / name
        if p.exists():
            body = re.sub(r'"[^"\n]*"', " ", p.read_text())
            for m_ in pron.finditer(body):
                bad.append(f"{name}: {m_.group(0)}")
    for e in el:
        if e["part"] != "highlight" and pron.search(re.sub(r'"[^"\n]*"', " ", e["text"])): bad.append("elements.tsv: " + e["element_id"])
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel.startswith("record/") and rel not in ("record/crops.tsv", "record/member_cramer.tsv", "record/originals.tsv", "record/sound_reading_of_record_3_lh7.tsv",
                                                    "record/sound_readings_public_3_lh7.tsv", "record/member_money_cramer.tsv"):
            continue
        body = p.read_text(encoding="utf-8", errors="replace").lower()
        for wd in KEPT_OUT:
            if re.search(r"\b" + wd + r"\b", body): bad.append(f"{rel}: {wd}")
    test("words", bad)
    # 12 cspan
    bad = []
    for p in sorted(HERE.rglob("*")):
        if p.is_file() and (re.search(r"cspan|c-span", p.name, re.I) or sha(p) == CSPAN_SHA):
            bad.append("a file of C-SPAN's captions is held: " + p.relative_to(HERE).as_posix())
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel in ("build/check.py", "build/planted_faults.py"):
            continue
        if rel == "record/sound_reading_of_record_3_lh7.tsv" and sha(p) == SOUND_SHA:
            continue      # the keeper's file of record, copied unchanged: its row LH7-L1 (not used here) names the broadcaster once
        if BROADCASTER.search(p.read_text(encoding="utf-8", errors="replace")):
            bad.append("names the broadcaster: " + rel)
    test("cspan", bad)
    # 13 paths
    bad = []
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if (rel.startswith("record/") and rel not in ("record/crops.tsv", "record/turns.tsv", "record/originals.tsv", "record/member_cramer.tsv",
                                                       "record/sound_reading_of_record_3_lh7.tsv", "record/sound_readings_public_3_lh7.tsv",
                                                       "record/member_money_cramer.tsv", "record/bars_drawn.tsv")) or rel == "build/check.py":
            continue
        if re.search(r"(?<![\w.])/(mnt|home|tmp|Users)/", p.read_text(encoding="utf-8", errors="replace")):
            bad.append(rel)
    test("paths", bad)
    # 14 negatives
    bad = []
    C = mk.counts(turns)
    if C["control_turns"] == 0: bad.append("the control (ENTITY LIST or ENTITIES LIST) finds no turn: the search cannot be trusted")
    if rec.get("CAP.budget", {}).get("value") != f"{C['word_turns']}; {C['word_secretary']}; {C['word_senator']}": bad.append("record.tsv CAP.budget is not the count made again")
    if rec.get("CAP.control", {}).get("value") != f"{C['control_turns']}; {C['control_not_secretary']}": bad.append("record.tsv CAP.control is not the count made again")
    cl = {r["n"]: r for r in tsv("claims.tsv")}
    t5 = cl.get("T5", {}).get("sentence", "")
    for want in (f"BUDGET stands in {C['word_turns']} turns", f"in {C['word_senator']} turns of a senator", f"stands in {C['control_turns']} turns, {C['control_not_secretary']} of them"):
        if want not in t5: bad.append("claim T5 does not print: " + want)
    test("negatives", bad)
    # 15 captions
    bad = []
    tn = {t["turn"]: t for t in turns}
    for key, (n, words) in mk.CAPTION_TURNS.items():
        if norm(words) not in norm(tn.get(n, {}).get("text", "")): bad.append(f"{key}: turn {n} does not carry the words given")
    if tn.get(123, {}).get("label") == tn.get(125, {}).get("label"): bad.append("turns 123 and 125 carry the same label: the rule for naming the senator must be read again")
    sec = [l for l in lim.splitlines() if "security detail" in l]
    if not sec: bad.append("LIMITS.md has no item on the security detail")
    for l in sec:
        if re.search(r"\b(Sen\.|Senator [A-Z]|Warner|Scott)\b", l): bad.append("LIMITS.md names a senator in the item on the security detail")
        for n in (123, 126):
            if str(n) not in l: bad.append(f"the item on the security detail does not give turn {n}")
        if '"' in l: bad.append("the item on the security detail sets the captions' words in quotation marks")
    for n, words in ((34, "290 LAW-ENFORCEMENT AGENTS"), (661, "290 LAW ENFORCEMENT OFFICIALS")):
        if not re.search(re.escape(words) + r"[^\n]{0,40}\b" + str(n) + r"\b", lim):
            bad.append(f"LIMITS.md does not give the captions' words of turn {n} with the turn's number")
    try:
        ft, _, _ = lines[0]; st, _ = mk.caption_line(lines, mk.SAID); tt, _ = mk.caption_line(lines, mk.TRIED)
        el_s, tr_s = int(mk.secs(st) - mk.secs(ft)), int(mk.secs(st) - mk.secs(tt))
        if rec.get("CAP.elapsed", {}).get("value") != f"{el_s // 3600} hours {el_s % 3600 // 60} minutes" or not 2.5 * 3600 <= el_s < 3 * 3600:
            bad.append("claim T1: the hours and minutes are not the captions' clock, or not almost three hours")
        if f"{el_s // 3600} hours {el_s % 3600 // 60} minutes" not in cl.get("T1", {}).get("sentence", ""): bad.append("claim T1 does not print the hours and minutes")
        if rec.get("CAP.tried", {}).get("value") != f"{tr_s // 60} minutes {tr_s % 60} seconds" or not 60 <= tr_s <= 600:
            bad.append("claim T4: the minutes are not the captions' clock, or not a few minutes")
        if f"({tr_s // 60} minutes by the captions' clock)" not in cl.get("T4", {}).get("sentence", ""): bad.append("claim T4 does not print the minutes")
        tturn = next(t for t in turns if norm("I HAVE TRIED TO DOUBLE THEIR BUDGET") in norm(t["text"]))
        if tturn["speaker"] != "SEC. LUTNICK" or tn[tturn["turn"] - 1]["speaker"] != "SEN. CRAMER": bad.append("claim T4: the line does not answer Senator Cramer")
    except (StopIteration, KeyError, ValueError) as e:
        bad.append("the captions' clock could not be read: " + str(e))
    test("captions", bad)
    # 16 member
    bad = []
    mm = tsv("record/member_money_cramer.tsv")
    if len(mm) != 1 or mm[0]["member_key"] != "cramer": bad.append("the money row is not the one row cramer")
    elif mm[0]["member_totals_sha256"] != load("make_member_money").SHA: bad.append("the money row names another table")
    else:
        m0 = mm[0]
        if rec.get("MONEY.cramer", {}).get("value") != f"{m0['corrected_usd']}; {m0['corrected_lines']}; {m0['people']}": bad.append("record.tsv MONEY.cramer is not the row")
        t7 = cl.get("T7", {}).get("sentence", "")
        for want in (f"${float(m0['corrected_usd']):,.2f}", f"({m0['corrected_lines']} gifts, {m0['people']} people", "The card prints no money"):
            if want not in t7: bad.append("claim T7 does not print: " + want)
        if f"{float(m0['corrected_usd']):,.0f}".replace(",", " ") in text or "ANTHROPIC" in text: bad.append("the card prints the money")
        if "card prints no money" not in lim or "no line here ties a gift to anything a senator said or did" not in lim: bad.append("LIMITS.md does not say the card prints no money and ties no gift to a senator's words")
    test("member", bad)
    # 17 claims
    bad = []
    if [r["n"] for r in tsv("claims.tsv")] != ["1", "2", "3", "4", "5", "6", "T1", "T2", "T3", "T4", "T5", "T6", "T7"]: bad.append("claims.tsv does not have rows 1 to 6 and T1 to T7")
    for r in tsv("claims.tsv"):
        if r["n"] == "T6": continue
        for k in [x.strip() for x in r["rests_on"].split(";")]:
            k = k.replace("quote ", "")
            if k not in rec and k not in quotes: bad.append(f"claim {r['n']} rests on {k}, which no row holds")
    if cl.get("T6", {}).get("sentence") != mk.BH2_SENTENCE + "." or cl.get("T6", {}).get("rests_on") != mk.BH2_CITE: bad.append("claim T6 is not card 1 of BH2 letter for letter, cited as the other entries cite it")
    if any(cl.get(k, {}).get("where") != "CARD" for k in "123456") or any(cl.get(f"T{i}", {}).get("where") != "TEXT" for i in range(1, 8)): bad.append("a row is marked CARD or TEXT wrongly")
    test("claims", bad)
    # 18 manifest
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
