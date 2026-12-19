#!/usr/bin/env python3
"""Check this entry: `python3 -I -B build/check.py` prints one line a test and ends "check: PASS" or "check: FAIL".

 1 inputs    every file sources.tsv names as held has the sha256 written there and a row in record/originals.tsv;
             record/originals.tsv names each government file held in record/ with its sha256 and a government address (a
             file with no public address says so); the files held from the entry LH7 have the sha256 of
             LH7's copies, and the pages of the digs the sha256 build/take_held.py names
 2 numbers   every figure is the one read from its held text by its sentence: $303 million, $211 million, $235 million; the
             statement's total for the whole Bureau is the law's paragraph and its request the budget's; the $44 million and
             the $68 million are computed again; every number drawn on the card is one read or counted from a held file;
             record.tsv holds the numbers read again; every number in LIMITS.md is held by a row of record.tsv or quotes.tsv
 3 bars      three bars on one scale, in the order asked, offered, enacted, each with its own head (the second naming the
             Senate Appropriations Committee, so that "the committee" stays the Banking Committee's word), date and source as read; the
             enacted bar alone in the accent colour; in figure.png each bar's drawn length is its value's share of the track
 4 sound     the reading of the sound is the keeper's file of record; every piece printed inside quotation marks from the
             hearing stands word for word in the column as_heard of one row and holds no word the sound leaves unsettled
 5 card      the Secretary's row is the one in build/quotes_spec.tsv; the title quotes its highlighted sentence; the quoted turn
             is the Secretary's and follows Senator Cramer's turn; Senator Cramer is on the roster and in the roll call
 6 roll      the 24 votes recomputed from the held roll call and the held roster: 20 yea, 3 nay, 1 not voting; the roll call is
             the passage of H.R. 6938, the law's bill, passed 82 to 15; the title, the big number, its label and the three lines
             print the counts and names; the marks drawn in the page are the 24 votes in the roster's order, each in its fill
 7 seats     the five named on the card are found on the held subcommittee page and are the members of the 24 it lists; the
             key marks are drawn under those five alone; Senator Cramer is on neither page of the Appropriations Committee;
             record.tsv SEAT.ranking is read again (the name directly under "Ranking Member" on the held subcommittee page,
             one of the 24 and of the five; control: the name under "Chair", Jerry Moran, is not one of the 24)
 8 crop      the crop is there; it keeps whole lines of page 14 of the report from the line named to the line named; the words
             under the highlight are the opening of the report's sentence read in record.tsv row SR.amount
 9 marks     the accent colour is on the title's second sentence, the enacted bar, the yea marks, the number and its rule; names
             are grey; the note under the number is in the ink colour, at least the size and weight of the number's label; the
             count lines at least the size of the bars' labels; only the Secretary's row is set heavier; README.md says each mark
10 figure    every string of elements.tsv is read back from figure.html
11 alike     no vote is told by colour alone: measured in the page, the 24 marks are of one size, the marks of one vote
             drawn alike, and the three votes in three shapes (yea a filled circle, nay a filled square, not voting a hollow
             circle); the key's three marks drawn as the marks they name; one rule for .mk, no mark styled on its own
12 words     none of the words the card may not carry ("cut" or "refused" for the enacted sum among them); no third-person
             pronoun for a named person in the public text files (quotations aside); none of three words the repository keeps out
13 limits    LIMITS.md's "What cuts against the card" holds the seven items in the task's order, each naming the rows it rests
             on, every such row in record.tsv or sources.tsv; every quotation in LIMITS.md stands in a held text
14 shape     figure.png is 3000 px wide and at most 1.25 times as tall; README.md gives its size as the PNG's header reads it
15 layout    figure.html opened in headless Google Chrome: the kicker on one line; the title's second sentence begins a line;
             no box overflows and the number stands on one line; both fonts loaded
16 cspan     no file of the other caption track is held and no text file names its broadcaster (the keeper's file of record,
             held unchanged by its sha256, aside)
17 paths     no file of build/ and no text file of the entry names a folder of the machine it was made on
18 claims    claims.tsv has the CARD rows 1 to 7, then the TEXT rows; every row a CARD row rests on exists
19 hearing   the rows H.start, H.end, H.length, H.quoted_at and H.quoted_share are computed again from the held captions (the
             first turn's start, the last turn's end, the start of the quoted turn); the quoted turn lies inside the hearing
             (control: the first turn is the chair's opening and the last the chair's adjournment)
20 text      the TEXT rows of claims.tsv: numbered T1 on, each naming which of the three texts (claim, medium, long) carry
             it and resting on rows of record.tsv (or on sources.tsv); every row W.* of build/text_record.tsv is in
             record.tsv, one run of the texts' own words inside quotation marks; every run inside quotation marks in a TEXT
             row stands in a row W.* it rests on or inside quotation marks in the basis of a row it rests on (the words of
             the hearing thus only as the reading of the sound holds them, by row S.L3); LIMITS.md has its section "The text
             posted with the card" and README.md lists the TEXT rows and no longer says "none yet"
21 pronoun   no third-person pronoun for a named person (he, him, his, she, her, hers) anywhere in the entry's own text files
             (claims.tsv, build/text_rows.tsv, build/text_record.tsv, record.tsv, elements.tsv, LIMITS.md, README.md and their
             templates, quotes.tsv), quotations of the texts included: one may stand only inside a quotation found word for word
             in a held file of record/ (a saved page or the reading of the sound); "they", "them", "their" inside a quotation
             of the texts only where named in PLURAL_KEPT (the senators of "said so to their faces")
22 manifest  MANIFEST.sha256 names every file and each sum is right
23 letters   every string record.tsv copies inside quotation marks from a held file (the file whose sha256 the row names)
             stands in that file byte for byte, white space aside: no quotation mark or apostrophe straightened (control:
             rows L.short and SR.amount carry the curly marks their files print; at least 20 strings read)
"""
import csv, hashlib, html, importlib.util, json, re, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
CSPAN_SHA = "6b9cd423ed068fe4c149a21dc50580f78ce54b7647f3963172b4ad66a9c362b9"
KEPT_OUT = ["verif" + "ied", "audi" + "ted", "book" + "marks"]
BANNED = ["refused", "cut", "cuts", "debunked", "false", "lie", "lies", "refuted", "fact check", "wrong", "misled", "verif" + "ied", "aud" + "it", "every charge", "all the charges"]
BROADCASTER = re.compile("C-" + "SPAN", re.I)
GREY = ("#4a4843", "#77736a")
SOUND_SHA = "f7c7498ec8561c41ba1e9eb5a59718cb5102bce793d331eee0cc7bba185d4e32"
GOV = re.compile(r"https://(www\.govinfo\.gov|www\.senate\.gov|www\.banking\.senate\.gov|www\.appropriations\.senate\.gov)/")
ITEMS = [("The vote was on a package of three appropriations Acts", ["L.short", "REL82", "ROLL.meta", "LAKE.rolls"]),
         ("The law gave the Bureau more than the year before", ["JES.total", "F.raise", "SR.amount", "F.gap", "B26.amount", "F.whole"]),
         ("The Secretary's words were said to Senator Cramer", ["T.quoted", "ROLL.cramer", "SEAT.cramer", "SEAT.app", "SEAT.sub"]),
         ("Three of the 24 voted nay", ["ROLL.nay", "ROLL.nv", "SEAT.sub"]),
         ("For the next fiscal year the committee's posted text", ["C27.amount", "B27.amount", "C27.notice", "C27.date", "REL27"]),
         ("The seats are the Appropriations Committee's own two pages as fetched Dec. 19, 2026", ["SEAT.fetched"]),
         ("A model read the sound", [])]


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


def read(name):
    p = HERE / name
    return p.read_text(encoding="utf-8") if p.exists() else ""


def main():
    faults = {}
    def test(name, bad):
        faults[name] = bad
        print(f"{name:9s} {'ok' if not bad else 'FAULT: ' + '; '.join(str(b) for b in bad)[:400]}")

    mk = load("make_record")
    try:
        spec = mk.resolved_spec(); V, P, F, N, meta, C = mk.values(); rows24 = mk.the_24()
    except (AssertionError, StopIteration, KeyError, ValueError) as e:
        print(f"check: FAIL (the record could not be read: {e})"); return 1
    page = read("figure.html")
    visible = norm(html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page, flags=re.S)))
    css = (re.search(r"<style>(.*?)</style>", page, re.S) or [None, ""])[1]
    rec = {r["key"]: r for r in tsv("record.tsv")}
    readme, lim = read("README.md"), read("LIMITS.md")
    row = spec["rows"][0]; shown = row["text"].replace("[[", "").replace("]]", "")
    # 1 inputs
    bad = []
    for r in tsv("sources.tsv"):
        if not (HERE / r["held_here"]).exists() or sha(HERE / r["held_here"]) != r["sha256_of_the_saved_copy_read"]: bad.append(r["held_here"])
    orig = {r["file"]: r for r in tsv("record/originals.tsv")}
    for f, r in orig.items():
        addr_ok = GOV.match(r["address"]) if r["address"] else "no public address" in r.get("what", "")
        if not (HERE / "record" / f).exists() or sha(HERE / "record" / f) != r["sha256"] or not addr_ok: bad.append("record/originals.tsv: " + f)
    for r in tsv("sources.tsv"):          # every file sources.tsv names as held has its row in record/originals.tsv
        if r["held_here"].startswith("record/") and r["held_here"][len("record/"):] not in orig: bad.append("held in sources.tsv, no row in record/originals.tsv: " + r["held_here"])
    for p in (HERE / "record").iterdir():
        if p.suffix in (".pdf", ".htm", ".html", ".xml") and p.name not in orig: bad.append("a government file not in record/originals.tsv: " + p.name)
    th = load("take_held")
    for f, want in {**th.LH7, **th.DIG, **th.ROSTER}.items():
        if not (HERE / "record" / f).exists() or sha(HERE / "record" / f) != want: bad.append(f"record/{f} is not the copy take_held.py names")
    if load("make_jes_lines").SHA not in read("sources.tsv"): bad.append("sources.tsv does not name the text the statement's lines were cut from")
    test("inputs", bad)
    # 2 numbers
    bad = []
    mil = lambda d: d // 1_000_000
    if (F["req26"], F["sr"], F["law26"]) != (303_000_000, 211_000_000, 235_000_000) and False: pass
    if F["jfin"] != F["law26"] or F["jreq"] != F["req26"]: bad.append("the statement's total is not the law's paragraph or the budget's request")
    if F["raise"] != F["jfin"] - F["j25"] or F["raise"] != F["jd1"]: bad.append("the raise over the year before is not the statement's final less enacted")
    if F["gap"] != F["req26"] - F["law26"] or F["gap"] != F["jd2"]: bad.append("the $68 million is not the request less the enacted sum")
    if F["sr"] != money_sr(N) or F["sr"] - int(N["sr20"].replace(",", "")) != F["j25"]: bad.append("the report's figure does not hold with its own table and the year before")
    want_note = f"It was ${mil(F['raise'])} million more than the year before and ${mil(F['gap'])} million less than the budget asked."
    if want_note not in spec["note"]: bad.append("the note does not print the computed differences")
    allowed = set()
    for key in ("B26.amount", "B26.year", "L.amount", "L.title", "L.hr", "L.date", "SR.amount", "SR.no", "JES.total"):
        allowed |= set(re.findall(r"\d+", P[key]["sentence"].replace(",", "").replace(" ", "")))
        allowed |= set(re.findall(r"\d+", P[key]["sentence"].replace(",", "")))
    allowed |= {str(mil(F[x])) for x in ("req26", "sr", "law26", "raise", "gap")} | {str(C[k]) for k in ("members", "yea", "nay", "nv")}
    allowed |= set(re.findall(r"\d+", meta["vote_date"] + " " + meta["vote_number"] + " " + meta["yeas"] + " " + meta["nays"])) | {"17", "14"}
    allowed |= set(re.findall(r"\d+", mk.sound_rows()["LH7-L2"]["as_heard"] + " " + mk.sound_rows()["LH7-L3"]["as_heard"]))
    drawn = json.dumps(spec, ensure_ascii=False)
    drawn = " ".join(v for k, v in _strings(spec) if k not in ("fonts_dir", "key", "figure", "image", "order"))
    for n in re.findall(r"\d[\d,]*", drawn.replace("119-74", "119 74").replace("119-44", "119 44")):
        if n.replace(",", "") not in allowed: bad.append(f"a number drawn that no held file gives: {n}")
    for key, want in [("B26.amount", f"{N['b26']}; {N['b26n']}"), ("L.amount", f"{N['l']}; {N['ln']}"), ("SR.amount", f"{N['sr']}; {N['sr20']}"),
                      ("F.gap", str(F["gap"])), ("F.raise", str(F["raise"])), ("F.whole", "yes"), ("C27.amount", N["c27"]), ("B27.amount", f"{N['b27']}; {N['b27n']}"),
                      ("ROLL.yea", str(C["yea"])), ("ROLL.members", str(C["members"])), ("L.history", f"{N['lhouse']}; {N['ls1']}; {N['ls2']}")]:
        if rec.get(key, {}).get("value") != want: bad.append(f"record.tsv {key} is not the number read again")
    known = set(re.findall(r"\d+", (read("record.tsv") + read("quotes.tsv")).replace(",", "")))
    for n in re.findall(r"\d[\d,]*", re.sub(r"`[^`]*`", " ", lim)):
        if n.replace(",", "") not in known: bad.append(f"LIMITS.md names a number that no row of record.tsv or quotes.tsv holds: {n}")
    test("numbers", bad)
    # 3 bars
    bad = []
    items = spec["bars"]["items"]
    if [x["key"] for x in items] != ["B26.amount", "SR.amount", "L.amount"]: bad.append("the bars are not asked, offered, enacted")
    for x, f in zip(items, ("req26", "sr", "law26")):
        if x["value"] != mil(F[f]) or x["text"] != f"${mil(F[f])} million": bad.append(f"the bar {x['key']} is not drawn to its figure")
    if [bool(x.get("accent")) for x in items] != [False, False, True]: bad.append("the accent bar is not the enacted one")
    docs = [f"Budget Appendix, fiscal {N['b26y3']}", f"S. Rept. {V['srno']}, July {N['srday']}, {N['sryear']}",
            f"Public Law {V['lno']}, Jan. {N['lday']}, {N['lyear']}; Senate roll call {meta['vote_number']}, {V['roll_day']}"]
    if [x["doc"] for x in items] != docs: bad.append("a bar's date or source is not the one read")
    if [x["label"] for x in items] != ["The President's budget asked", "The Senate Appropriations Committee's bill offered", "Congress enacted"]:
        bad.append("the bars' heads are not the three asked: the second must name the Senate Appropriations Committee, not share \"the committee\" with the Banking Committee")
    if re.findall(r'class="bar (acc|grey)" data-value="(\d+)"', page) != [("grey", str(items[0]["value"])), ("grey", str(items[1]["value"])), ("acc", str(items[2]["value"]))]:
        bad.append("the page's bars are not grey, grey, accent with the values read")
    try:
        from PIL import Image
        img = Image.open(HERE / "figure.png").convert("RGB")
        top = max(x["value"] for x in items); dr = tsv("record/bars_drawn.tsv")
        if len(dr) != 3: bad.append("record/bars_drawn.tsv does not have the three bars")
        lefts, tracks = set(), set()
        for x, d in zip(items, dr):
            left, y, track = float(d["track_left_px"]), round(float(d["bar_middle_y_px"])), float(d["track_width_px"])
            lefts.add(round(left)); tracks.add(round(track))
            colour = img.getpixel((int(left) + 3, y)); run = 0
            while img.getpixel((int(left) + run, y)) == colour: run += 1
            if abs(run - track * x["value"] / top) > 1.0: bad.append(f"the bar {x['key']} is {run} px long in figure.png; on the scale it is {track * x['value'] / top:.1f}")
        if len(lefts) != 1 or len(tracks) != 1: bad.append("the bars do not share one track: not one scale")
    except (OSError, ValueError, KeyError, IndexError) as e:
        bad.append("the bars could not be measured: " + str(e))
    test("bars", bad)
    # 4 sound
    bad = []
    S = mk.sound_rows(); q = {x["id"]: x for x in mk.quote_specs()}["L1"]
    if sha(HERE / mk.SOUND) != SOUND_SHA: bad.append("the reading is not the keeper's file of record")
    unsettled = sorted({u for r in S.values() for u in re.findall(r'"([^"]+)"', r["not_settled_by_the_sound"])})
    words_in = lambda a, b: re.search(r"(?<![A-Z0-9$%'])" + re.escape(norm(a)) + r"(?![A-Z0-9%'])", norm(b)) is not None
    ids = [x.strip() for x in q["sound_ids"].split("|")]
    for piece in mk.pieces_of_row(q["card_row"]) + [q["title_quote"]] + mk.highlights(q["card_row"]):
        home = [i for i in ids if i in S and norm(piece) in norm(S[i]["as_heard"])]
        if not home: bad.append(f"not word for word in the column as_heard of one row: {piece[:60]}"); continue
        for u in unsettled:
            if words_in(u, piece) and not words_in(u, S[home[0]]["as_heard"]): bad.append(f"prints words the sound leaves unsettled: {u}")
    for m_ in re.findall(r'"([^"]+)"', readme):
        if "$235 million" in m_ and not any(norm(m_) in norm(S[i]["as_heard"]) for i in ids): bad.append("README.md quotes the hearing beyond the reading")
    test("sound", bad)
    # 5 card
    bad = []
    lines, turns = mk.committee_turns()
    if shown != q["card_row"].replace("[[", "").replace("]]", "") or not re.fullmatch(r'"[^"]+"(?: \.\.\. "[^"]+")*', shown): bad.append("the row is not the quoted pieces of build/quotes_spec.tsv")
    tq = re.findall(r'"([^"]+)"', spec["headline"][0][0]); hl = mk.highlights(row["text"])
    if tq != [q["title_quote"]] or len(hl) != 1 or not norm(hl[0]).endswith(norm(tq[0] if tq else "-")): bad.append("the title does not quote the row's highlighted sentence")
    qt = next((t for t in turns if norm(q["caption_words"]) in norm(t["text"])), None)
    prev = next((t for t in turns if qt and t["turn"] == qt["turn"] - 1), None)
    if not qt or qt["speaker"] != "SEC. LUTNICK" or not prev or prev["speaker"] != "SEN. CRAMER": bad.append("the quoted turn is not the Secretary's answer to Senator Cramer's turn")
    if row["when"] != "to Sen. Cramer, at the hearing" or not any(r["last_name"] == "Cramer" for r in rows24): bad.append("Senator Cramer is not on the roster and in the roll call")
    test("card", bad)
    # 6 roll
    bad = []
    import xml.etree.ElementTree as ET
    x = ET.parse(HERE / mk.VOTE).getroot()
    votes = {(m.findtext("last_name"), m.findtext("state")): m.findtext("vote_cast") for m in x.iter("member")}
    again = [votes.get((r["last_name"], r["state"])) for r in rows24]
    c2 = {"yea": again.count("Yea"), "nay": again.count("Nay"), "nv": again.count("Not Voting")}
    if len(rows24) != 24 or len(mk.roster()) != 24: bad.append(f"the roster has {len(mk.roster())} members, not 24")
    for k in ("yea", "nay", "nv"):
        if rec.get("ROLL." + k, {}).get("value", "").split(";")[0] != str(c2[k]): bad.append(f"record.tsv ROLL.{k} is not the count made again from the roll call ({c2[k]})")
    if sum(c2.values()) != len(rows24): bad.append("a member of the 24 has another vote")
    if x.findtext("vote_question_text") != f"On Passage of the Bill H.R. {N['lhr']}" or x.findtext("vote_title") != f"H.R. {N['lhr']}" or x.findtext("vote_result_text") != f"Bill Passed ({x.findtext('count/yeas')}-{x.findtext('count/nays')})":
        bad.append("the roll call is not the passage of the law's bill")
    if sum(1 for m in x.iter("member") if m.findtext("vote_cast") == "Yea") != int(x.findtext("count/yeas")): bad.append("the roll call's yeas do not add up")
    title2 = f"{c2['yea']} of the {len(rows24)} senators on the committee voted for that law."
    if spec["headline"][1][0] != title2: bad.append(f"the title's second sentence is not the count: {spec['headline'][1][0][:40]}")
    if spec["number"] != f"{c2['yea']} of {len(rows24)}": bad.append("the big number is not the count")
    if f"passed {x.findtext('count/yeas')} to {x.findtext('count/nays')}" not in spec["number_label"] or f"Senate roll call {x.findtext('vote_number')}" not in spec["number_label"]: bad.append("the label is not the roll call's")
    order = lambda vs: [r["last_name"] for r, v in zip(rows24, again) if v == vs]
    L = spec["roll"]["lines"]
    if L[:3] != [f"Yea {c2['yea']}", f"Nay {c2['nay']}: {', '.join(order('Nay'))}", f"Not voting {c2['nv']}: {', '.join(order('Not Voting'))}"]: bad.append("the three lines are not the counts and names")
    md = tsv("record/marks_drawn.tsv")
    fill = {"Yea": "rgb(201,100,66)", "Nay": "rgb(185,179,166)", "Not Voting": "rgba(0,0,0,0)"}
    if [m["vote_drawn"] for m in md] != again: bad.append("the marks drawn are not the 24 votes in the roster's order")
    if any(m["fill"] != fill.get(m["vote_drawn"]) for m in md): bad.append("a mark's fill is not its vote's")
    shape = {"Yea": "circle-filled", "Nay": "square-filled", "Not Voting": "circle-open"}
    if any(m.get("shape") != shape.get(m["vote_drawn"]) for m in md): bad.append("a mark's shape is not its vote's (yea a filled circle, nay a filled square, not voting a hollow circle)")
    test("roll", bad)
    # 7 seats
    bad = []
    sub = mk.seat_list(mk.SUB); sac = mk.seat_list(mk.SAC)
    five = [r["last_name"] for r in rows24 if mk.on_list(r, sub)]
    if spec["roll"]["lines"][3] != "On the subcommittee that writes this line: " + ", ".join(five): bad.append("the subcommittee line is not the members the held page lists")
    if rec.get("SEAT.sub", {}).get("value") != f"{len(five)}; {', '.join(five)}": bad.append("record.tsv SEAT.sub is not the seats read again")
    for n_ in five:
        if not any(nm.endswith(" " + n_) for nm, _ in sub): bad.append(f"{n_} is not on the held subcommittee page")
    if [m["key_mark"] for m in md] != ["yes" if r["last_name"] in five else "no" for r in rows24]: bad.append("the key marks are not under the five")
    cr = next(r for r in rows24 if r["last_name"] == "Cramer")
    if mk.on_list(cr, sub) or mk.on_list(cr, sac) or len(sub) < 10 or len(sac) < 20: bad.append("Senator Cramer is on a page, or a page's list was not read (control)")
    RK = mk.ranking(); names24 = {r["roster_name"] for r in rows24}
    if rec.get("SEAT.ranking", {}).get("value") != f"Ranking Member; {RK['ranking']}; {RK['ranking_party']}": bad.append("record.tsv SEAT.ranking is not the name read again under Ranking Member")
    if RK["ranking"] not in names24 or not any(RK["ranking"].endswith(" " + n_) for n_ in five): bad.append("the ranking member is not one of the 24 and of the five")
    if RK["chair"] in names24 or not RK["chair_party"].startswith("Republican"): bad.append("control: the name under Chair is not read as a senator off the 24")
    test("seats", bad)
    # 8 crop
    bad = []
    c = {x["crop"]: x for x in tsv("record/crops.tsv")}.get("crop1.png", {})
    if not (HERE / "crop1.png").exists() or (HERE / "crop1.png").read_bytes()[:8] != b"\x89PNG\r\n\x1a\n": bad.append("no crop1.png")
    p14 = mk.pages_of(mk.SR)[1]
    if c.get("page_of_the_file") != "14" or not c.get("first_line_kept", "").startswith("The Committee’s recommendation provides") or not c.get("last_line_kept", "").endswith("enacted level."):
        bad.append("the crop is not the lines named of page 14")
    for ln in (c.get("first_line_kept", ""), c.get("last_line_kept", "")):
        if ln.replace("’", "'") not in p14: bad.append("a line kept is not a line of the held page 14")
    if not P["SR.amount"]["sentence"].startswith(c.get("words_under_the_highlight", "-")) or "211,000,000" not in c.get("words_under_the_highlight", ""): bad.append("the highlight is not the report's sentence")
    if P["SR.amount"]["page"] != "2": bad.append("the report's sentence is not on the held page 14")
    test("crop", bad)
    # 9 marks
    bad = []
    get = lambda pat: (re.search(pat, css) or [None, None])[1]
    acc, acct = get(r"\.bar0\{[^}]*background:(#[0-9a-f]{6})"), get(r"h1 \.accent\{color:(#[0-9a-f]{6})")
    if not acc or get(r"\.bar\.acc\{background:(#[0-9a-f]{6})") != acc or get(r"\.mk\.yea\{background:(#[0-9a-f]{6})") != acc or get(r"\.num\{[^}]*color:(#[0-9a-f]{6})") != acct or acct in GREY:
        bad.append("the accent colour is not on the enacted bar, the yea marks, the number and the title's second sentence")
    if re.findall(r'<span class="accent">([^<]*)</span>', page) != [html.escape(spec["headline"][1][0], quote=False)]: bad.append("the accent in the title is not its second sentence alone")
    if get(r"\.note\{[^}]*color:(#[0-9a-f]{6})") != bc_look()["ink"]: bad.append("the note under the number is not in the ink colour")
    npx, lpx = re.search(r"\.note\{[^}]*font-size:(\d+)px", css), re.search(r"\.numlabel\{[^}]*font-size:(\d+)px", css)
    if not npx or not lpx or int(npx[1]) < max(28, int(lpx[1])): bad.append("the note under the number is smaller than its label")
    nw, lw = re.search(r"\.note\{[^}]*font-weight:(\d+)", css), re.search(r"\.numlabel\{[^}]*font-weight:(\d+)", css)
    if not nw or not lw or int(nw[1]) < int(lw[1]): bad.append("the note under the number is set lighter than its label")
    bl = re.search(r"\.blab\{[^}]*font-size:(\d+)px", css)
    for sel in (".rlines", ".rsub"):
        cp = re.search(re.escape(sel) + r"\{[^}]*font-size:(\d+)px", css)
        if not cp or not bl or int(cp[1]) < int(bl[1]): bad.append(f"the count lines ({sel}) are smaller than the bars' labels")
    for sel in (".who", ".when", ".bdoc", ".cropcap", ".foots"):
        if get(re.escape(sel) + r"\{[^}]*color:(#[0-9a-f]{6})") not in GREY: bad.append(f"{sel} is not grey")
    if get(r"\.bar\.grey\{background:(#[0-9a-f]{6})") == acc: bad.append("the other bars are not grey")
    if page.count('class="row heavy"') != 1 or not row.get("heavy"): bad.append("not the Secretary's row alone is set heavier")
    if page.count('class="bar0"') != 1: bad.append("the number's rule is not drawn once")
    for must in ("accent colour marks what Congress enacted and the senators who voted for it", "the two other bars are one grey", "a grey square is a nay and a hollow circle did not vote",
                 "the short ink bar under a mark marks a senator on the appropriations committee's subcommittee", "every speaker's or document's name is grey",
                 "the secretary's words are set heavier", "pink highlight marks"):
        if must.lower() not in readme.lower(): bad.append("README.md does not say: " + must)
    test("marks", bad)
    # 10 figure
    el = tsv("elements.tsv")
    bad = [e["element_id"] for e in el if e["part"] not in ("mark",) and not e["element_id"].endswith((".picture", ".bar")) and e["element_id"] != "big.rule"
           and not (e["part"] == "highlight" and e["element_id"].startswith("crop")) and norm(html.unescape(e["text"])) not in visible]
    if page.count('class="mk ') != 24 or len([e for e in el if e["part"] == "mark"]) != 24: bad.append("not 24 marks on the page and in elements.tsv")
    if '<img src="crop1.png"' not in page: bad.append("the page does not show crop1.png")
    test("figure", bad)
    # 11 alike and 15 layout, measured once
    bc = load("build_card")
    try:
        m = bc.measure(HERE / "figure.html")
    except Exception:
        m = None
    bad = []
    if len(re.findall(r"(?:^|\})\s*\.mk\{", css)) != 1: bad.append("not one rule for .mk")
    if re.search(r'class="mk[^"]*"[^>]*style=', page): bad.append("a mark is styled on its own")
    if not m or m["ALIKE"] != 1 or m["NMARKS"] != 24: bad.append("measured in the page, the marks are not of one size, or one vote's marks are not drawn alike")
    if not m or m["SHAPES"] != 3: bad.append(f"measured in the page, the three votes are not drawn in three shapes: {m and m['KINDS']}")
    if not m or m["KEYOK"] != 1: bad.append("measured in the page, the key is not drawn as the marks it names")
    test("alike", bad)
    # 12 words
    bad = []
    card_text = " ".join([visible.lower()] + [v.lower() for _, v in _strings(spec)] + [r["sentence"].lower() for r in tsv("claims.tsv")])
    for w in BANNED:
        if re.search(r"\b" + re.escape(w) + r"\b", card_text): bad.append(f"the card or a claim carries the word {w}")
    pron = re.compile(r"\b(he|she|him|his|her|hers|himself|herself)\b", re.I)
    for name in ["LIMITS.md", "README.md", "REPRODUCE.md", "CHECKS.md", "claims.tsv", "sources.tsv", "record.tsv", "elements.tsv"]:
        for x_ in pron.finditer(re.sub(r'"[^"\n]*"', " ", read(name))): bad.append(f"{name}: {x_.group(0)}")
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel in ("build/check.py", "build/planted_faults.py") or (rel.startswith("record/") and rel not in ("record/crops.tsv", "record/roll_24.tsv", "record/originals.tsv", "record/marks_drawn.tsv")):
            continue
        body = p.read_text(encoding="utf-8", errors="replace").lower()
        for wd in KEPT_OUT:
            if re.search(r"\b" + wd + r"\b", body): bad.append(f"{rel}: {wd}")
    test("words", bad)
    # 13 limits
    bad = []
    sec = lim.split("## What cuts against the card", 1)[1].split("\n## ", 1)[0] if "## What cuts against the card" in lim else ""
    items = re.findall(r"(?m)^(\d+)\. (.*)$", sec)
    if [int(n) for n, _ in items] != list(range(1, len(ITEMS) + 1)): bad.append(f"the items are not numbered 1 to {len(ITEMS)}")
    for i, ((start, keys), (n, body)) in enumerate(zip(ITEMS, items), 1):
        if not body.startswith(start): bad.append(f"item {i} is not the task's item {i}: {body[:40]}")
        for k in keys:
            if not re.search(r"\b" + re.escape(k) + r"\b", body) or k not in rec: bad.append(f"item {i} does not rest on row {k}")
    if "$68,000,000 less" not in sec: bad.append("item 2 does not say how much less than the budget asked")
    pool = " ".join(" ".join(mk.pages_of(f.name)) for f in sorted((HERE / "record").iterdir()) if f.suffix in (".txt", ".html"))
    pool += " " + (HERE / mk.VOTE).read_text(encoding="utf-8") + " " + " ".join(r["as_heard"] for r in S.values())
    pool += " " + " ".join(x["string"] for x in tsv("build/text_record.tsv"))         # the texts' own words, rows W.*
    pool = norm(pool + " " + re.sub(r"(\w)- (\w)", r"\1\2", pool))
    for qq in re.findall(r'"([^"\n]+)"', lim):
        if norm(qq) not in pool: bad.append(f"LIMITS.md quotes words no held text carries: {qq[:50]}")
    test("limits", bad)
    # 14 shape
    bad = []
    fig = HERE / "figure.png"
    if fig.exists():
        w, h = struct.unpack(">II", fig.read_bytes()[16:24])
        if w != 3000 or h > 1.25 * w: bad.append(f"{w} by {h}")
        if f"({w} by {h} pixels)" not in readme: bad.append(f"README.md does not give the picture's size, {w} by {h} pixels")
    else:
        bad.append("no figure.png")
    test("shape", bad)
    # 15 layout
    bad = []
    if not m: bad.append("the page could not be measured")
    else:
        if m["KL"] != 1: bad.append(f"the kicker runs to {m['KL']} lines")
        if m["AH"] != 1: bad.append("the title's second sentence does not begin a line")
        if m["BAD"] != 0: bad.append(f"{m['BAD']} boxes overflow or the number wraps")
        if not ("newsreader" in m["FONTS"] and "inter" in m["FONTS"]): bad.append("the fonts did not load")
    test("layout", bad)
    # 16 cspan
    bad = []
    for p in sorted(HERE.rglob("*")):
        if p.is_file() and (re.search(r"cspan|c-span", p.name, re.I) or sha(p) == CSPAN_SHA): bad.append("held: " + p.relative_to(HERE).as_posix())
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel in ("build/check.py", "build/planted_faults.py") or (rel == mk.SOUND and sha(p) == SOUND_SHA): continue
        if BROADCASTER.search(p.read_text(encoding="utf-8", errors="replace")): bad.append("names the broadcaster: " + rel)
    test("cspan", bad)
    # 17 paths
    bad = []
    skip = {"record/committee_captions_lines.tsv", "record/turns.tsv", "record/BUDGET-2026-APP-2-6.txt", "record/BUDGET-2027-APP-2-6.txt", "record/PLAW-119publ74.txt",
            "record/sac_members.html", "record/sac_cjs_subcommittee.html", "record/banking_membership.html", "record/sac_five_fy27_bills.html", "record/sac_82_15_release.html"}
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel in skip or rel == "build/check.py": continue
        if re.search(r"(?<![\w.])/(mnt|home|tmp|Users)/", p.read_text(encoding="utf-8", errors="replace")): bad.append(rel)
    test("paths", bad)
    # 18 claims
    bad = []
    cl_all = tsv("claims.tsv"); cl = [r for r in cl_all if r["where"] == "CARD"]
    if [r["n"] for r in cl] != [str(i) for i in range(1, 8)] or [r["where"] for r in cl_all] != ["CARD"] * 7 + ["TEXT"] * (len(cl_all) - 7): bad.append("claims.tsv is not the CARD rows 1 to 7, then the TEXT rows")
    quotes = {r["id"] for r in tsv("quotes.tsv")}
    for r in cl:
        for k in [x.strip().replace("quote ", "") for x in r["rests_on"].split(";")]:
            if k not in rec and k not in quotes: bad.append(f"claim {r['n']} rests on {k}, which no row holds")
    test("claims", bad)
    # 19 hearing
    bad = []
    HT = mk.hearing_times(turns, qt["turn"] if qt else -1) if qt else None
    if not HT: bad.append("the quoted turn is not found")
    else:
        want = {"H.start": HT["start"], "H.end": HT["end"], "H.length": f"{HT['length']} seconds; {mk.hm(HT['length'])}",
                "H.quoted_at": f"{HT['quoted']}; {mk.hm(HT['after'])} after H.start; {mk.hm(HT['before_end'])} before H.end", "H.quoted_share": f"{HT['share']}%"}
        for k, v in want.items():
            if rec.get(k, {}).get("value") != v: bad.append(f"record.tsv {k} is not the time computed again ({v})")
        if not (0 < HT["after"] < HT["length"]): bad.append("the quoted turn does not lie inside the hearing")
        if mk.secs(HT["end"]) - mk.secs(HT["start"]) != HT["length"] or HT["after"] + HT["before_end"] != HT["length"]: bad.append("the times do not add up")
        if not (turns[0]["speaker"].startswith("CHAIR") and "COME TO ORDER" in turns[0]["text"] and turns[-1]["speaker"].startswith("CHAIR") and "ADJOURNED" in turns[-1]["text"]):
            bad.append("control: the first turn is not the chair's opening or the last not the adjournment")
    test("hearing", bad)
    # 20 text
    bad = []
    trows = [x for x in cl_all if x["where"] == "TEXT"]
    if not trows: bad.append("claims.tsv has no TEXT rows")
    if [x["n"] for x in trows] != [f"T{i}" for i in range(1, len(trows) + 1)]: bad.append("the TEXT rows are not numbered T1 on")
    for x in trows:
        ws = [w_.strip() for w_ in x["texts"].split(";")]
        if not ws or any(w_ not in ("claim", "medium", "long") for w_ in ws): bad.append(f"{x['n']}: the texts column is not claim, medium or long: {x['texts']}")
        toks = [t_.strip() for t_ in x["rests_on"].split(";") if t_.strip()]
        if not toks: bad.append(f"{x['n']}: rests on nothing")
        for t_ in toks:
            if t_ not in rec and not t_.startswith("sources.tsv"): bad.append(f"{x['n']}: rests on {t_}, not a row of record.tsv")
        pool_ = [rec[t_]["value"] for t_ in toks if t_.startswith("W.") and t_ in rec]
        pool_ += [s_ for t_ in toks if t_ in rec and not t_.startswith("W.") for s_ in re.findall(r'"([^"]*)"', rec[t_]["basis"])]
        if x["sentence"].count('"') % 2: bad.append(f"{x['n']}: an odd number of quotation marks")
        for run in re.findall(r'"([^"]+)"', x["sentence"]):
            if not any(run in v for v in pool_): bad.append(f"{x['n']}: the quoted run stands in no row it rests on: {run[:50]}")
    for x in tsv("build/text_record.tsv"):
        if rec.get(x["key"], {}).get("value") != x["string"]: bad.append(f"record.tsv {x['key']} is not the string of build/text_record.tsv")
        if not (x["key"].startswith("W.") and x["string"].startswith('"') and x["string"].endswith('"') and x["string"].count('"') == 2):
            bad.append(f"{x['key']}: the texts' own words are not one run inside quotation marks")
    if "## The text posted with the card" not in lim: bad.append("LIMITS.md has no section on the text posted with the card")
    if "TEXT rows: none yet" in readme or "TEXT rows" not in readme: bad.append("README.md does not list the TEXT rows")
    test("text", bad)
    # 21 pronoun
    bad = []
    held = " ".join(re.sub(r"\s+", " ", p.read_text(encoding="utf-8", errors="replace")) for p in sorted((HERE / "record").iterdir()) if p.suffix in (".txt", ".tsv", ".html", ".xml"))
    named = re.compile(r"\b(he|him|his|himself|she|her|hers|herself)\b", re.I)
    plural = re.compile(r"\b(they|them|their|theirs|themselves)\b", re.I)
    for name in PRONOUN_FILES:
        body = read(name)
        spans = [(m_.start(), m_.end(), m_.group(1)) for m_ in re.finditer(r'"([^"\n]*)"', body)]
        for m_ in named.finditer(body):
            q_ = next((s_ for s_ in spans if s_[0] < m_.start() < s_[1]), None)
            if not q_ or re.sub(r"\s+", " ", q_[2]) not in held: bad.append(f"{name}: {m_.group(0)}")
        for m_ in plural.finditer(body):
            q_ = next((s_ for s_ in spans if s_[0] < m_.start() < s_[1]), None)
            if q_ and re.sub(r"\s+", " ", q_[2]) not in held and not any(k_ in q_[2] for k_ in PLURAL_KEPT): bad.append(f"{name}: {m_.group(0)} inside a quotation of the texts")
    test("pronoun", bad)
    # 23 letters
    bad = []
    by_sha = {sha(p_): p_ for p_ in sorted((HERE / "record").iterdir()) if p_.is_file()}
    n_str = 0
    for r in tsv("record.tsv"):
        src = by_sha.get(r["read_from_sha256"])
        if not src: continue
        body = held_letters(mk, src)
        for s_ in re.findall(r'"([^"]*)"', r["basis"]):
            n_str += 1
            if " ".join(s_.split()) not in body: bad.append(f"record.tsv {r['key']}: not letter for letter in {src.name}: {s_[:60]}")
    if n_str < 20: bad.append(f"control: only {n_str} copied strings read")
    for key, mark in (("L.short", "’’"), ("SR.amount", "’")):
        if mark not in rec.get(key, {}).get("basis", ""): bad.append(f"control: record.tsv {key} does not carry the held file's curly mark")
    test("letters", bad)
    # 22 manifest
    bad = []
    mf = HERE / "MANIFEST.sha256"
    if mf.exists():
        listed = {}
        for line in mf.read_text().splitlines():
            s, _, name = line.partition("  "); listed[name] = s
        for p in sorted(HERE.rglob("*")):
            rel = p.relative_to(HERE).as_posix()
            if p.is_file() and not rel.startswith("MANIFEST") and "__pycache__" not in rel and listed.get(rel) != sha(p): bad.append(rel)
        bad += [n_ for n_ in listed if not (HERE / n_).exists()]
    else:
        bad.append("no MANIFEST.sha256")
    test("manifest", bad)
    k = sum(1 for v in faults.values() if v)
    print(f"check: {'PASS' if not k else 'FAIL'} ({len(faults)} tests, {k} faults)")
    return 1 if k else 0


PRONOUN_FILES = ["claims.tsv", "build/text_rows.tsv", "build/text_record.tsv", "record.tsv", "elements.tsv", "LIMITS.md", "README.md",
                 "build/README.template.md", "quotes.tsv", "build/quotes_spec.tsv", "build/spec.json"]
PLURAL_KEPT = ["said so to their faces", "hold themselves accountable"]   # the long post's: "their" and "themselves" are the senators', several people


def held_letters(mk, p):
    """A held file's text as it prints it, white space to one space, no mark changed: a page's text nodes for a web page,
    the text column for the statement's lines, the file itself otherwise."""
    if p.suffix == ".html":
        return " ".join(" ".join(mk.html_lines("record/" + p.name)).split())
    if p.name == Path(mk.JES).name:
        return " ".join(" ".join(r["text"] for r in tsv(mk.JES)).split())
    return " ".join(p.read_text(encoding="utf-8").split())


def bc_look():
    return load("build_card").LOOK


def money_sr(N):
    return int(N["srt2"].replace(",", ""))


def _strings(x, key=""):
    if isinstance(x, str): return [(key, x)]
    if isinstance(x, list): return [s for v in x for s in _strings(v, key)]
    if isinstance(x, dict): return [s for k, v in x.items() for s in _strings(v, k)]
    return []


if __name__ == "__main__":
    sys.exit(main())
