#!/usr/bin/env python3
"""Check this entry: `python3 -I -B build/check.py` prints one line a test and ends "check: PASS" or "check: FAIL".

 1 inputs    every file named in sources.tsv as held has the sha256 written there; record/originals.tsv names each held
             source file with its sha256 and an address on the committee's site or on x.com; the captions, the two readings
             of record and the answers as returned are the copies named in the task (sha256); the post's table, the member row
             and the money row name the files they were cut from
 2 numbers   the big number is the count of days computed again here from the hearing's date and the date in the post's
             own created_at; record.tsv holds the same; every number drawn on the card is a part of one of the two dates or
             the count; the card prints no money; claims.tsv T17 and record.tsv M.money are the held money row read again;
             the senator's round (turns, seconds, whole minutes) is counted again from the captions and matches record.tsv
             and claims.tsv T6
 3 dates     the strip's two dates, the rows' notes, the label, the kicker and the foot carry the two dates computed again;
             the title's two weekday names are computed from them; the strip runs in date order; both points drawn alike
 4 sound     every piece of the hearing printed inside quotation marks (build/quotes_spec.tsv: the row, the title, the lines
             in LIMITS.md and claims.tsv) stands word for word in column as_heard of its row of a held reading of record,
             holds no string of two or more words that the row's column not_settled_by_the_sound names, and no string of
             build/keeper_points.tsv; row 1's pieces are LH12-V6 and LH12-V7 whole, in that order, each in its own marks,
             the three dots outside them; the title's first quotation is a run of LH12-V6; every quotation in LIMITS.md,
             claims.tsv, README.md and on the card stands in a line as heard or in the post; the foot says the words were
             checked against the sound
 5 card      row 1 is the pieces of build/quotes_spec.tsv, from turns of SEN. VAN HOLLEN inside the senator's round; the
             title's first quotation sits inside row 1's highlight; party and state are the member row's
 6 post      row 2's pieces are the post's first and third sentences letter for letter as saved (typographic apostrophes
             kept), the three dots outside the marks; the title's second quotation is a run of the first sentence, inside
             row 2's highlight; LIMITS.md prints the second sentence whole; the post's table is the one row named
 7 rows      the two rows are drawn alike: the same class, the same size, the same weight, no row styled on its own
 8 marks     every highlighted stretch is a row of elements.tsv; the accent colour is on the title's second sentence, the big
             number, its rule and the strip's dates and points only; names are grey; README.md says each mark
 9 figure    every text of elements.tsv is read back from figure.html
10 shape     figure.png is 3000 px wide and at most 1.25 times as tall
11 words     no third-person pronoun for a named person in the public text files (quotations aside); none of three words
             this repository keeps out; no word of an oath, no "testified" outside quotations, no "nobody said"
12 cspan     no file of the other broadcaster's captions is held and no text file of the entry names that broadcaster, but
             the keeper's reading of record held unchanged (by its sha256)
13 paths     no file of build/ and no text file of the entry names a folder of the machine it was made on
14 manifest  MANIFEST.sha256 names every file and each sum is right
15 limits    LIMITS.md's "What cuts against the card" holds the nine items in the order the task gives, each naming the
             rows it rests on (the ninth, a statement about this entry, aside)
16 layout    figure.html opened in headless Google Chrome at the card's width, measured in the page as the build measures
             overflow: the kicker stands on one line; the title's second sentence (the accent run) begins a line of its
             own, at the line's head, below the first; both fonts loaded
"""
import csv, hashlib, html, importlib.util, json, re, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
CSPAN_SHA = "6b9cd423ed068fe4c149a21dc50580f78ce54b7647f3963172b4ad66a9c362b9"     # the copy of the other broadcaster's transcript other entries read
HELD = {"record/sound_reading_of_record_6_lh12.tsv": "78b4fdf6810b570eb878d7f55c60801c4b98ea5e748aa61029543c8433dc217e",
        "record/sound_readings_public_6.tsv": "9ebaef616da525124b0c7f5442bc76bbb6972581710492fade7d76ca12c435bc",
        "record/sound_reading_of_record_3_lh6.tsv": "67e754c510642a7e3374884d28ce6afc0aa0e4e39e6c0d0a1674705b3302d5b3",
        "record/committee_captions_lines.tsv": "4d1dd2cc0435a3d1289267d6e955b8409604290b796acd8236194d311c34d7c8"}
EXEMPT_BROADCASTER = {"record/sound_reading_of_record_6_lh12.tsv": HELD["record/sound_reading_of_record_6_lh12.tsv"]}
TITLES = ["One day apart", "Oversight of U.S. Export Controls"]     # this entry's own name and the hearing's title, not quotations
OATH = "sw" + "orn"
KEPT_OUT = ["verif" + "ied", "audi" + "ted", "book" + "marks"]
BROADCASTER = re.compile("C-" + "SPAN", re.I)
GREY = ("#4a4843", "#77736a")
# LIMITS.md, "What cuts against the card": the opening words of each item, in the task's order
ORDER = ["The two statements do not contradict each other in logic.", "The post's second sentence is not on the card.",
         "What the first line was said of.", "After the second line the reading's note to row LH12-V7",
         "The senator went on, by the reading's note to LH12-V7:", "\"1 day\" is counted by the two dates alone",
         "The card prints no money.", "A model read the sound", "Nothing here says why a senator said something."]


def tsv(name):
    return list(csv.DictReader((HERE / name).open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(name):
    sp = importlib.util.spec_from_file_location(name, HERE / "build" / (name + ".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def text_files():
    return [p for p in sorted(HERE.rglob("*")) if p.is_file() and p.suffix in (".md", ".tsv", ".py", ".json", ".html", ".txt", ".sha256") and "__pycache__" not in p.parts]


def plain(t):
    return t.replace("[[", "").replace("]]", "")


def read(name):
    return (HERE / name).read_text(encoding="utf-8") if (HERE / name).exists() else ""


def main():
    faults = {}
    def test(name, bad):
        faults[name] = bad
        print(f"{name:9s} {'ok' if not bad else 'FAULT: ' + '; '.join(str(b) for b in bad)[:400]}")

    mk = load("make_record")
    norm, ap = mk.norm, mk.ap
    spec = json.loads(read("build/spec.json"))
    rows = spec["rows"]
    rec = {r["key"]: r for r in tsv("record.tsv")}
    page = read("figure.html")
    text = norm(html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page, flags=re.S)))
    limits, readme, claims_text = read("LIMITS.md"), read("README.md"), read("claims.tsv")
    claims = {r["n"]: r for r in tsv("claims.tsv")}
    try:
        p, ptext, sentences, created = mk.post()
    except Exception as e:      # a post table that cannot be read
        p, ptext, sentences, created = {}, "", ["", "", ""], None
    import datetime as dt
    hearing = dt.date.fromisoformat(mk.HEARING_DAY)
    posted = created.date() if created else None
    days = (posted - hearing).days if posted else None
    # 1 inputs
    bad = []
    for r in tsv("sources.tsv"):
        q = HERE / r["held_here"]
        if not q.exists() or sha(q) != r["sha256_of_the_saved_copy_read"]:
            bad.append(r["held_here"])
    orig = tsv("record/originals.tsv")
    for r in orig:
        q = HERE / "record" / r["file"]
        if not q.exists() or sha(q) != r["sha256"] or not re.match(r"https://(www\.banking\.senate\.gov|x\.com)/", r["address"]):
            bad.append("record/originals.tsv: " + r["file"])
    for f, s in HELD.items():
        if not (HERE / f).exists() or sha(HERE / f) != s or f.split("/")[1] not in {r["file"] for r in orig}:
            bad.append("not the copy named in the task: " + f)
    if p.get("reader_answer_sha256") != load("make_x_post_table").SHA or p.get("id") != load("make_x_post_table").ID:
        bad.append("the post's table names another answer")
    if tsv("record/member_van_hollen.tsv")[0]["member_table_sha256"] != load("make_member_row").SHA:
        bad.append("the member row names another table")
    money = tsv("record/member_money_van_hollen.tsv")
    mm = load("make_money_row")
    if len(money) != 1 or money[0]["member_key"] != mm.KEY or money[0]["source_sha256"] != mm.SHA or money[0]["source_file"] != mm.SOURCE:
        bad.append("the money row is not the one row of the members' totals named")
    test("inputs", bad)
    # 2 numbers
    bad = []
    if days is None:
        bad.append("the post's date could not be read")
    else:
        if spec["number"] != f"{days} {'day' if days == 1 else 'days'}" or rec.get("N.days", {}).get("value") != str(days):
            bad.append(f"the big number {spec['number']} is not the {days} computed from the two dates")
        allowed = {str(x) for d in (hearing, posted) for x in (d.day, d.year)} | {str(days)}
        drawn = " ".join([spec["kicker"], *(t for t, _ in spec["headline"]), *(r["who"] + " " + r.get("when", "") + " " + plain(r["text"]) for r in rows),
                          *(q["date"] + " " + q["event"] for q in spec["strip"]), spec["number"], spec["number_label"], *spec.get("foot_small", [])])
        for n in re.findall(r"\d[\d,.]*\d|\d", drawn):
            if n.strip(".,") not in allowed:
                bad.append(f"a number drawn that is not part of the two dates or the count: {n}")
        if "$" in drawn or re.search(r"dollar", drawn, re.I):
            bad.append("the card prints money")
    usd = (money or [{}])[0].get("corrected_usd", "")
    want = f"{int(float(usd)):,} dollars" if re.fullmatch(r"\d+\.\d\d", usd) else None
    if not want or want not in claims.get("T17", {}).get("sentence", "") or rec.get("M.money", {}).get("value") != usd:
        bad.append("claims.tsv T17 or record.tsv M.money is not the money row read again")
    if "The card prints no money" not in limits or "no line here ties a gift to anything a senator said or did" not in limits:
        bad.append("LIMITS.md does not say the card prints no money and ties no gift to anything said or done")
    lines, turns = mk.committee_turns()
    T = {t["turn"]: t for t in turns}
    a, b = mk.ROUND
    secs = mk.secs(T[b]["end"]) - mk.secs(T[a]["start"])
    if not (T[a]["speaker"] == T[b]["speaker"] == mk.SPEAKER and T[a - 1]["speaker"] == T[b + 1]["speaker"] == "CHAIR SCOTT"):
        bad.append("the senator's round is not bounded by the chair's calls")
    if rec.get("N.round_seconds", {}).get("value") != str(secs) or rec.get("N.round_minutes", {}).get("value") != str(secs // 60) or rec.get("T.round", {}).get("value") != f"turns {a} to {b}":
        bad.append("record.tsv's round is not the round counted again")
    if f"{secs // 60} minutes long by the captions' clock ({secs} seconds, turns {a} to {b})" not in claims.get("T6", {}).get("sentence", ""):
        bad.append("claims.tsv T6 is not the round counted again")
    if f"turns {a} to {b} of the committee's captions, {secs} seconds by their clock" not in limits:
        bad.append("LIMITS.md does not give the round counted again")
    test("numbers", bad)
    # 3 dates
    bad = []
    if posted:
        H, P_ = ap(hearing), ap(posted)
        if [q["date"] for q in spec["strip"]] != [H, P_] or [q["key"] for q in spec["strip"]] != ["H.date", "X.created"]:
            bad.append("the strip's dates are not the two dates read")
        if not hearing < posted:
            bad.append("the strip is not in date order")
        if any(q.get("hollow") for q in spec["strip"]) or page.count('class="sdot hollow"') or page.count('class="sdot"') != 2:
            bad.append("the strip's two points are not drawn alike")
        if not spec["headline"][0][0].startswith(hearing.strftime("%A") + ",") or not spec["headline"][1][0].startswith(posted.strftime("%A") + ","):
            bad.append("the title's weekdays are not those of the two dates")
        if rec.get("N.weekdays", {}).get("value") != f"{hearing.strftime('%A')}; {posted.strftime('%A')}":
            bad.append("record.tsv N.weekdays is not computed again")
        if rows[0]["when"] != f"to Secretary Lutnick, at the hearing, {H}" or rows[1]["when"] != f"on X, {P_}":
            bad.append("a row's date is not the one read")
        if f"({H} at the hearing; {P_} on X)" not in spec["number_label"] or f"webcast, {H}," not in spec["foot_small"][0] or f"post on X of {P_}." not in spec["foot_small"][0] or f"· {H}, and the day after" not in spec["kicker"]:
            bad.append("the label, the foot or the kicker does not carry the two dates")
        if rec.get("X.created", {}).get("value") != posted.isoformat() or p.get("created_at_as_given", "") not in rec.get("X.created", {}).get("basis", "-"):
            bad.append("record.tsv X.created is not the post's created_at read again")
        found = set(re.findall(r"(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.) \d{1,2}, \d{4}", plain(json.dumps(spec, ensure_ascii=False))))
        if found - {H, P_}:
            bad.append("a date drawn that is neither date: " + ", ".join(sorted(found - {H, P_})))
        if f"the date in the post's own created_at ({posted.isoformat()}, {created.strftime('%H:%M:%S')} UTC" not in limits:
            bad.append("LIMITS.md does not give the post's created_at")
    else:
        bad.append("the post's date could not be read")
    test("dates", bad)
    # 4 sound
    bad = []
    S = mk.heard()
    qs = tsv("build/quotes_spec.tsv")
    keeper = tsv("build/keeper_points.tsv")
    def words_in(small, big):
        return f" {norm(small)} " in f" {norm(big)} "
    def keeper_hits(piece):
        return [k["never_inside_quotation_marks"] for k in keeper if words_in(k["never_inside_quotation_marks"], piece)]
    for q in qs:
        s = S.get(q["sound_id"])
        if not s or not s["as_heard"].strip():
            bad.append(q["id"] + ": no sound reading"); continue
        unsettled = [u for u in re.findall(r'"([^"]+)"', s["not_settled_by_the_sound"]) if len(norm(u).split()) >= 2]
        for piece in [x for x in (q["printed_on_the_card"],) if x.strip()] + mk.pieces(q["title_piece"]) + mk.pieces(q["printed_in_the_text"]):
            if norm(piece) not in norm(s["as_heard"]):
                bad.append(f"{q['id']}: not in column as_heard of {q['sound_id']}: {piece[:50]}")
            for out in unsettled:
                if words_in(out, piece):
                    bad.append(f"{q['id']}: prints words the sound leaves unsettled: {out}")
            for out in keeper_hits(piece):
                bad.append(f"{q['id']}: prints words the keeper keeps out of quotation marks: {out}")
        for piece in mk.pieces(q["printed_in_the_text"]):
            if f'"{piece}"' not in limits and f'"{piece}"' not in claims_text:
                bad.append(f"{q['id']}: neither LIMITS.md nor claims.tsv quotes the line as read: {piece[:40]}")
    Qs = {q["id"]: q for q in qs}
    for qid, sid in (("V6", "LH12-V6"), ("V7", "LH12-V7")):
        if Qs.get(qid, {}).get("printed_on_the_card") != S[sid]["as_heard"]:
            bad.append(f"row 1's piece {qid} is not {sid} whole")
    if "A great, stable relationship" not in Qs.get("V7", {}).get("printed_on_the_card", ""):
        bad.append("row 1's second piece drops the word stable, which the sound gives")
    if Qs.get("V9", {}).get("printed_in_the_text") != S["LH12-V9"]["as_heard"] or f'"{S["LH12-V9"]["as_heard"]}"' not in limits:
        bad.append("LIMITS.md does not print LH12-V9 whole")
    row1 = [x for x in re.split(r"\s*\.\.\.\s*", plain(rows[0]["text"])) if x.strip()]
    if len(row1) != 2 or not all(x.strip().startswith('"') and x.strip().endswith('"') and x.strip().count('"') == 2 for x in row1):
        bad.append("row 1 is not two pieces, each in its own marks, the three dots outside them")
    elif [x.strip().strip('"') for x in row1] != [S["LH12-V6"]["as_heard"], S["LH12-V7"]["as_heard"]]:
        bad.append("row 1's pieces are not LH12-V6 and LH12-V7 as heard, in that order")
    title_q = re.findall(r'"([^"]+)"', spec["headline"][0][0])
    if len(title_q) != 1 or title_q[0] not in S["LH12-V6"]["as_heard"]:
        bad.append("the title's first quotation is not a run of LH12-V6")
    heard_all = [norm(r["as_heard"]) for r in S.values()]
    postn = norm(ptext)
    allowed_spans = TITLES + [spec["number"]]
    drawn = [t for t, _ in spec["headline"]] + [r["text"] for r in rows] + [r.get("when", "") for r in rows] + [q["event"] for q in spec["strip"]]
    for where, body in (("LIMITS.md", limits), ("claims.tsv", claims_text), ("README.md", readme), ("card", "\n".join(drawn))):
        for span in re.findall(r'"([^"\n]*)"', plain(body)):
            n = norm(span)
            if not n or span in allowed_spans:
                continue
            if any(n in h for h in heard_all):
                for out in keeper_hits(span):
                    bad.append(f"{where}: a quotation of the hearing holds words the keeper keeps out: {out}")
            elif n not in postn:
                bad.append(f"{where}: a quotation found in no line as heard and not in the post: {span[:50]}")
    if "the words checked against the sound" not in spec["foot_small"][0]:
        bad.append("the foot does not say the words were checked against the sound")
    test("sound", bad)
    # 5 card
    bad = []
    try:
        want_row1 = mk.senator_row(qs)
    except AssertionError as e:
        want_row1 = None; bad.append(str(e))
    if rows[0]["text"] != want_row1:
        bad.append("row 1 is not the pieces of quotes_spec.tsv joined by ...")
    for qid in ("V6", "V7"):
        t = next((t for t in turns if norm(Qs[qid]["caption_words"]) in norm(t["text"])), None)
        if not t or t["speaker"] != mk.SPEAKER or not a <= t["turn"] <= b:
            bad.append(qid + ": not in a turn of SEN. VAN HOLLEN inside the round")
    hl = mk.highlights(rows[0]["text"])
    if not hl or not title_q or title_q[0] not in hl[0]:
        bad.append("the title's first quotation is not inside row 1's highlight")
    m = tsv("record/member_van_hollen.tsv")[0]
    if rows[0]["who"] != f"Sen. Chris Van Hollen ({mk.party(m['party_state'])})" or m["senator"] != "Chris Van Hollen" or rows[1]["who"] != "Sen. Chris Van Hollen":
        bad.append("the senator's name, party or state is not that of the member row")
    test("card", bad)
    # 6 post
    bad = []
    row2 = [x.strip() for x in re.split(r"\s*\.\.\.\s*", plain(rows[1]["text"])) if x.strip()]
    if len(sentences) != 3:
        bad.append("the post's text is not three sentences")
    elif row2 != [f'"{sentences[0]}"', f'"{sentences[2]}"']:
        bad.append("row 2 is not the post's first and third sentences letter for letter, each in its own marks")
    if ptext.count("’") != 2 or "isn’t" not in sentences[0] or "admin’s" not in sentences[0]:
        bad.append("the post's text as held does not carry its two typographic apostrophes")
    tq = re.findall(r'"([^"]+)"', spec["headline"][1][0])
    hl2 = mk.highlights(rows[1]["text"])
    if len(tq) != 1 or not sentences[0].startswith(tq[0]) or not hl2 or hl2[0] != tq[0]:
        bad.append("the title's second quotation is not the highlighted run of the post's first sentence")
    if len(sentences) == 3 and f'"{sentences[1]}" (row X.s2)' not in limits:
        bad.append("LIMITS.md does not print the post's second sentence whole")
    if rec.get("X.post", {}).get("value", "").split(";")[0] != load("make_x_post_table").ID:
        bad.append("record.tsv X.post is not the post's table")
    test("post", bad)
    # 7 rows
    bad = []
    if any(set(r.keys()) != {"who", "when", "quote_id", "text"} for r in rows):
        bad.append("a row carries a style of its own: " + ", ".join(sorted({k for r in rows for k in r} - {"who", "when", "quote_id", "text"})))
    said = re.findall(r'<div class="said"([^>]*)>', page)
    if len(said) != 2 or any(x.strip() for x in said):
        bad.append("the page's two rows are not drawn alike")
    css = re.search(r"<style>(.*?)</style>", page, re.S).group(1) if "<style>" in page else ""
    if len(re.findall(r"(?:^|\})\s*\.said\{", css)) != 1 or re.search(r"\.row:(nth|first|last)", css):
        bad.append("the rows' style is not one rule for both")
    test("rows", bad)
    # 8 marks
    el = tsv("elements.tsv")
    hl_listed = [e["text"] for e in el if e["part"] == "highlight"]
    hl_rows = [h for r in rows for h in mk.highlights(r["text"])]
    bad = [] if hl_listed == hl_rows and len(hl_rows) == 2 else ["elements.tsv does not list the two highlighted stretches as drawn"]
    acc = re.findall(r'<span class="accent">([^<]*)</span>', page)
    if acc != [html.escape(spec["headline"][1][0], quote=False)] or page.count('class="bar0"') != 1:
        bad.append("the accent colour in the title is not on its second sentence alone")
    colour = lambda sel, prop="color": (re.search(re.escape(sel) + r"\{[^}]*" + prop + r":(#[0-9a-f]{6})", css) or [None, None])[1]
    accents = {colour(".num"), colour(".sdate"), colour(".bar0", "background"), colour(".sdot", "background"), colour("h1 .accent")}
    if None in accents or accents & set(GREY) or "#141413" in accents:
        bad.append("the accent colour is missing from the number, its rule, the strip or the title")
    if colour(".who") not in GREY or colour(".when") not in GREY:
        bad.append("a speaker's name is not grey")
    if any(colour(sel) in accents for sel in (".who", ".when", ".said", ".sevent", ".numlabel", ".foots", "body")):
        bad.append("the accent colour is on something other than the marks named")
    for must in ("accent colour marks the dates and the count between them", "every speaker's name is grey", "pink highlight marks the words the title quotes", "the two rows are drawn alike", "both are drawn alike"):
        if must.lower() not in readme.lower(): bad.append("README.md does not say: " + must)
    test("marks", bad)
    # 9 figure
    bad = [e["element_id"] for e in el if e["element_id"] != "big.rule" and norm(e["text"]) not in text]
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
    for name in ["LIMITS.md", "CHECKS.md", "REPRODUCE.md", "README.md", "claims.tsv", "sources.tsv", "record.tsv", "elements.tsv"]:
        body = re.sub(r'"[^"\n]*"', " ", read(name))
        for m_ in pron.finditer(body):
            bad.append(f"{name}: {m_.group(0)}")
    for name in ["LIMITS.md", "README.md", "claims.tsv", "elements.tsv", "figure.html"]:
        body = re.sub(r'"[^"\n]*"', " ", read(name))
        if re.search(r"\b" + OATH + r"\b", body, re.I):
            bad.append(f"{name}: {OATH}")
        if re.search(r"\btestif", body, re.I):
            bad.append(f"{name}: testified is for the witness alone")
        if re.search(r"\b(no senator|nobody|no one) said\b", body, re.I):
            bad.append(f"{name}: a sentence of who did not say something")
    for q in text_files():
        rel = q.relative_to(HERE).as_posix()
        if rel.startswith("record/") and rel not in ("record/member_van_hollen.tsv", "record/member_money_van_hollen.tsv", "record/originals.tsv", "record/x_post_2134065757109563484.tsv"):
            continue
        body = q.read_text(encoding="utf-8", errors="replace").lower()
        for wd in KEPT_OUT:
            if re.search(r"\b" + wd + r"\b", body): bad.append(f"{rel}: {wd}")
    test("words", bad)
    # 12 cspan
    bad = []
    for q in sorted(HERE.rglob("*")):
        if q.is_file() and (re.search(r"cspan|c-span", q.name, re.I) or sha(q) == CSPAN_SHA):
            bad.append("a file of the other broadcaster's captions is held: " + q.relative_to(HERE).as_posix())
    for q in text_files():
        rel = q.relative_to(HERE).as_posix()
        if rel in ("build/check.py", "build/planted_faults.py") or (rel in EXEMPT_BROADCASTER and sha(q) == EXEMPT_BROADCASTER[rel]):
            continue
        if BROADCASTER.search(q.read_text(encoding="utf-8", errors="replace")):
            bad.append("names the broadcaster: " + rel)
    test("cspan", bad)
    # 13 paths
    bad = []
    for q in text_files():
        rel = q.relative_to(HERE).as_posix()
        if rel == "build/check.py":
            continue
        if re.search(r"(?<![\w.])/(mnt|home|tmp|Users)/", q.read_text(encoding="utf-8", errors="replace")):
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
        for q in sorted(HERE.rglob("*")):
            rel = q.relative_to(HERE).as_posix()
            if q.is_file() and not rel.startswith("MANIFEST") and "__pycache__" not in rel:
                if listed_m.get(rel) != sha(q): bad.append(rel)
        bad += [name for name in listed_m if not (HERE / name).exists()]
    else:
        bad.append("no MANIFEST.sha256")
    test("manifest", bad)
    # 15 limits
    bad = []
    sec = limits.split("## What cuts against the card", 1)[1].split("\n## ", 1)[0] if "## What cuts against the card" in limits else ""
    items = re.findall(r"^(\d+)\. (.*)$", sec, re.M)
    if [int(n) for n, _ in items] != list(range(1, len(ORDER) + 1)):
        bad.append("the items are not numbered 1 to 9")
    for i, (want, (n, body)) in enumerate(zip(ORDER, items), 1):
        if not body.startswith(want):
            bad.append(f"item {i} is not the task's item {i}: {body[:40]}")
        if i < len(ORDER) and not re.search(r"\brows? [A-Z]", body):
            bad.append(f"item {i} names no row")
    if len(items) != len(ORDER):
        bad.append(f"{len(items)} items, not {len(ORDER)}")
    test("limits", bad)
    # 16 layout
    bad = []
    try:
        bc = load("build_card")
        import os, shutil, tempfile
        prof = tempfile.mkdtemp(prefix="hearing_check_chrome_", dir=os.environ.get("CARD_SCRATCH") or None)
        try:
            r = bc.chrome(["--dump-dom", f"--window-size={bc.W},1600", (HERE / "figure.html").as_uri()], prof)
        finally:
            shutil.move(prof, prof + ".done")
        m = re.search(r"<title>H=\d+;BAD=(\d+);KL=(\d+);AH=(\d+);FONTS=([^<]*)</title>", r.stdout)
        if not m:
            bad.append("the page could not be measured")
        else:
            if m.group(2) != "1": bad.append(f"the kicker runs to {m.group(2)} lines")
            if m.group(3) != "1": bad.append("the title's second sentence does not begin a line of its own")
            if m.group(1) != "0": bad.append(f"{m.group(1)} boxes overflow")
            if not ("newsreader" in m.group(4) and "inter" in m.group(4)): bad.append("the fonts did not load")
    except Exception as e:
        bad.append(f"the page could not be measured: {type(e).__name__}")
    test("layout", bad)
    k = sum(1 for v in faults.values() if v)
    print(f"check: {'PASS' if not k else 'FAIL'} ({len(faults)} tests, {k} faults)")
    return 1 if k else 0


if __name__ == "__main__":
    sys.exit(main())
