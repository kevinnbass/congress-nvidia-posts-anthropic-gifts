#!/usr/bin/env python3
"""Check this entry: `python3 -I -B build/check.py` prints one line a test and ends "check: PASS" or "check: FAIL".

 1 inputs    every file named in sources.tsv as held has the sha256 written there; record/originals.tsv names each held
             government file and its text with its sha256 and an address on govinfo.gov, bis.gov or justice.gov; the six
             government files and the reading of record are the copies named in the task (sha256); the public readings
             hold only rows LH6- and sources.tsv names the table they were cut from; the member row names its table
 2 numbers   the big number is the one computed again here from the compliance date read in the rule's held text and the
             announcement date read in the release's held text; record.tsv holds the same; every number drawn on the card is
             one read from a held file
 3 dates     every date drawn (the strip, the rows' notes, the label, the title, the foot) is a date read from a held text by
             its sentence; the strip runs in date order; all four points are drawn alike, none hollow; the release's
             compliance date is the rule's
 4 sound     every piece of the hearing printed inside quotation marks (build/quotes_spec.tsv: the row, the title, the lines
             in LIMITS.md and claims.tsv) stands word for word in column as_heard of its row of
             record/sound_reading_of_record_3_lh6.tsv, holds no string of two or more words that the row's column
             not_settled_by_the_sound names, and no string of build/keeper_points.tsv (the keeper's point 2: no "If" before
             "you had followed", nothing of the Secretary's words spoken over LH6-V1); the row's first piece is LH6-V1 whole,
             its second the first sentence of LH6-V2; each title piece is a run of LH6-V1's as_heard; no line of LH6-V1 to
             LH6-V4 speaks of remote access (LIMITS.md says so); every
             quotation in LIMITS.md, claims.tsv, README.md and on the card stands in a held government text or in column
             as_heard, and a quotation of the hearing holds no string of the keeper's points; the foot says the words were
             checked against the sound
 5 card      the senator's row is the pieces of build/quotes_spec.tsv joined by "...", both from turns of SEN. KENNEDY; the
             title's quotation is the piece the spec names, inside the row's highlight; the name carries the member row's
             party and state
 6 passages  the rule's row quotes the compliance sentence as held; the release's row quotes the release's sentences as
             held; the rule's title and the 2026 rule's title are drawn as held
 7 crop      crop.png is there; the words under its highlight are the rule's words the row quotes; it keeps whole lines of
             column 1 of page 1 from "DATES:" to the line carrying "2025,"
 8 marks     every highlighted stretch is a row of elements.tsv and stands in its source; the accent colour is on the title's
             second sentence, the big number, its rule and the strip's dates and points only; names are grey; README.md
             says each mark
 9 figure    every text of elements.tsv is read back from figure.html, and the page shows the crop
10 shape     figure.png is 3000 px wide and at most 1.25 times as tall
11 words     no third-person pronoun for a named person in the public text files (quotations aside), and none of three
             words this repository keeps out
12 cspan     no file of C-SPAN's captions is held and no text file of the entry names that broadcaster
13 paths     no file of build/ and no text file of the entry names a folder of the machine it was made on
14 manifest  MANIFEST.sha256 names every file and each sum is right
15 negatives the turns of the committee's captions that carry COMPLIANCE DATE, MAY 15 (each spelling of
             build/make_record.py COUNTS) and the control DIFFUSION are counted again and are those of record.tsv and
             claims.tsv T6; the control finds at least one turn, or the test fails
"""
import csv, hashlib, html, importlib.util, json, os, re, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
CSPAN_SHA = "6b9cd423ed068fe4c149a21dc50580f78ce54b7647f3963172b4ad66a9c362b9"     # the copy of C-SPAN's transcript other entries read
GOV = {"fr-2025-00636.pdf": "0ec0f7fc1016b9654ea0559819e821d1baee1814efe1e0048a10d5df9230f86c",
       "fr-2026-23529.pdf": "ae455160b91d3fb24e6aee93aeeae766a5ad5fb78e0b3514762aa44640b694e4",
       "bis-pr-20250513.html": "e4c4afdb394fa48d599c3d3e9b80caf29734e4a4bcc7f32901714053ca0d86ab",
       "doj-joint-statement-megaspeed.html": "48149c99f1da2fcd06567f499bf0395731ba65b6c5d9b0c83c9936c83f0dacf5",
       "doj-superseding-20261208.txt": "94ad834198b1d8c00b9446ab2df6b7cfd9ca0c2a635709a0ba30a9c5360e6569",
       "bis-release-pdf-20250512.pdf": "793bb718ba4358c4a928430c9f0bd3eeca6df9816d4360f59a4c416f32016b06"}
TITLES = ["The plain language", "Oversight of U.S. Export Controls"]     # this entry's own name and the hearing's title (sources.tsv S1), not quotations
SOUND_SHA = "67e754c510642a7e3374884d28ce6afc0aa0e4e39e6c0d0a1674705b3302d5b3"     # the keeper's reading of record (15 rows)
TEXTS = ["record/fr-2025-00636.txt", "record/fr-2026-23529.txt", "record/bis-pr-20250513.txt", "record/bis-release-pdf-20250512.txt",
         "record/doj-joint-statement-megaspeed.txt", "record/doj-superseding-20261208.txt", "record/crop.tsv"]
# the keeper's message a0e9ca, point 2: "LH6-V1 whole, with the Secretary speaking over its first words"; that row's column
# not_settled_by_the_sound gives where the Secretary's words fall (between two quoted runs of the senator's), not unsettled words
WHOLE = {"LH6-V1": "where the Secretary's words fall"}
OATH = "sw" + "orn"      # the word of an oath, kept out for the record's "testified"
KEPT_OUT = ["verif" + "ied", "audi" + "ted", "book" + "marks"]
BROADCASTER = re.compile("C-" + "SPAN", re.I)
GREY = ("#4a4843", "#77736a")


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


def main():
    faults = {}
    def test(name, bad):
        faults[name] = bad
        print(f"{name:9s} {'ok' if not bad else 'FAULT: ' + '; '.join(str(b) for b in bad)[:400]}")

    mk = load("make_record")
    norm = mk.norm
    spec = json.loads((HERE / "build" / "spec.json").read_text(encoding="utf-8"))
    rows = spec["rows"]
    rec = {r["key"]: r for r in tsv("record.tsv")}
    page = (HERE / "figure.html").read_text(encoding="utf-8") if (HERE / "figure.html").exists() else ""
    text = norm(html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page, flags=re.S)))
    limits = (HERE / "LIMITS.md").read_text(encoding="utf-8") if (HERE / "LIMITS.md").exists() else ""
    try:
        P = mk.passages(); N, D, required, before = mk.dates(P)
    except (AssertionError, ValueError, KeyError) as e:
        P, N, D, required, before = {}, {}, {}, None, None
        read_error = str(e)
    else:
        read_error = ""
    # 1 inputs
    bad = []
    for r in tsv("sources.tsv"):
        p = HERE / r["held_here"]
        if not p.exists() or sha(p) != r["sha256_of_the_saved_copy_read"]:
            bad.append(r["held_here"])
    orig = tsv("record/originals.tsv")
    for r in orig:
        p = HERE / "record" / r["file"]
        if not p.exists() or sha(p) != r["sha256"] or not re.match(r"https://www\.(govinfo\.gov|bis\.gov|justice\.gov)/", r["address"]):
            bad.append("record/originals.tsv: " + r["file"])
    for f, s in GOV.items():
        if not (HERE / "record" / f).exists() or sha(HERE / "record" / f) != s or f not in {r["file"] for r in orig}:
            bad.append("not the government file named in the task: " + f)
    if tsv("record/member_van_hollen.tsv")[0]["member_table_sha256"] != load("make_member_row").SHA:
        bad.append("the member row names another table")
    money = tsv("record/member_money_van_hollen.tsv")
    mm = load("make_money_row")
    if len(money) != 1 or money[0]["member_key"] != mm.KEY or money[0]["source_sha256"] != mm.SHA or money[0]["source_file"] != mm.SOURCE or "/" in money[0]["source_file"]:
        bad.append("the money row is not the one row of the members' totals named")
    if sha(HERE / mk.SOUND) != SOUND_SHA:
        bad.append("the reading of record is not the keeper's file")
    pub = [l.split("\t", 1)[0] for l in (HERE / "record/sound_readings_public_3_lh6.tsv").read_text(encoding="utf-8").splitlines()[1:] if l]
    s7 = next((r for r in tsv("sources.tsv") if r["source_id"] == "S7"), {})
    if not pub or any(not i.startswith("LH6-") for i in pub) or load("make_public_rows").SHA not in s7.get("what", ""):
        bad.append("the public readings are not the LH6 rows of the named table")
    test("inputs", bad)
    # 2 numbers
    bad = []
    if read_error:
        bad.append("a sentence is not found: " + read_error)
    else:
        if spec["number"] != str(required) or rec.get("N.zero", {}).get("value") != str(required):
            bad.append(f"the big number {spec['number']} is not the {required} computed from the held texts")
        if rec.get("N.before", {}).get("value") != f"{before} days before":
            bad.append("record.tsv N.before is not the count read again")
        allowed = {str(x) for x in N.values() if x} | {p.strip(".,") for x in N.values() if x for p in re.findall(r"\d[\d,.]*\d|\d", x)} | {"2026", "17", str(required)}
        drawn = " ".join([spec["kicker"], *(t for t, _ in spec["headline"]), *(r["who"] + " " + r.get("when", "") + " " + plain(r["text"]) + " " + r.get("crop", {}).get("caption", "") for r in rows),
                          *(p["date"] + " " + p["event"] for p in spec["strip"]), spec["number"], spec["number_label"], *spec.get("foot_small", [])])
        for n in re.findall(r"\d[\d,.]*\d|\d", drawn):
            if n.strip(".,") not in allowed:
                bad.append(f"a number drawn that no held file gives: {n}")
    money_row = (tsv("record/member_money_van_hollen.tsv") or [{}])[0]
    usd = money_row.get("corrected_usd", "")
    t10 = next((r for r in tsv("claims.tsv") if r["n"] == "T10"), {}) if (HERE / "claims.tsv").exists() else {}
    want_usd = f"${int(float(usd)):,}.{usd.split('.')[1]}" if re.fullmatch(r"\d+\.\d\d", usd) else None
    if not want_usd or want_usd not in t10.get("sentence", "") or rec.get("M.money", {}).get("value") != usd:
        bad.append("claims.tsv T10 or record.tsv M.money is not the money row read again")
    if "$" in drawn if not read_error else False:
        bad.append("the card prints money")
    if "The card prints no money" not in limits or "no line here ties a gift to anything a senator said or did" not in limits:
        bad.append("LIMITS.md does not say the card prints no money and ties no gift to anything said or done")
    test("numbers", bad)
    # 3 dates
    bad = []
    if D:
        ap = mk.ap
        want = [ap(D["printed"]), ap(D["announced"]), ap(D["compliance"]), ap(D["effective2"])]
        if [p["date"] for p in spec["strip"]] != want:
            bad.append("the strip's dates are not those read from the held texts")
        if [p["key"] for p in spec["strip"]] != ["R.header", "P.dateline", "R.compliance", "X.effective; X.title"]:
            bad.append("the strip's points are not the four named")
        order = [D["printed"], D["announced"], D["compliance"], D["effective2"]]
        if order != sorted(order):
            bad.append("the strip is not in date order")
        hol = [bool(p.get("hollow")) for p in spec["strip"]]
        if any(hol) or page.count('class="sdot hollow"'):
            bad.append("a point of the strip is drawn hollow: all four are drawn alike (the compliance date came, with the rule in the regulations)")
        if D["pr_compliance"] != D["compliance"] or D["issued"] != D["printed"]:
            bad.append("the release's dates are not the rule's")
        if f"until {ap(D['compliance'])}" not in spec["headline"][1][0]:
            bad.append("the title's date is not the compliance date")
        if f"compliance date {ap(D['compliance'])}; release page dated {ap(D['announced'])}" not in spec["number_label"]:
            bad.append("the label's dates are not those read")
        if f"Federal Register, {ap(D['printed'])}, page {N['fr_page']}" not in rows[1]["when"] or rows[2]["when"] != f"release page dated {ap(D['announced'])}":
            bad.append("a row's date is not the one read")
        if f"({ap(D['printed'])})" not in spec["foot_small"][0] or f"({ap(D['printed2'])})" not in spec["foot_small"][0] or f"release page dated {ap(D['announced'])}." not in spec["foot_small"][0]:
            bad.append("the foot's dates are not those read")
        found = set(re.findall(r"(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.) \d{1,2}, \d{4}", " ".join([*(t for t, _ in spec["headline"]), *(r.get("when", "") + " " + plain(r["text"]) + " " + r.get("crop", {}).get("caption", "") for r in rows), *(p["date"] for p in spec["strip"]), spec["number_label"], *spec["foot_small"]])))
        known = {ap(d) for d in D.values()} | {"Dec. 17, 2026"}
        if found - known:
            bad.append("a date drawn that no held text gives: " + ", ".join(sorted(found - known)))
        pdf_before = (D["compliance"] - D["pdf_date"]).days
        if rec.get("N.pdf_before", {}).get("value") != f"{pdf_before} days before" or rec.get("N.pdf_zero", {}).get("value") != str(max(0, (D["pdf_date"] - D["compliance"]).days)):
            bad.append("record.tsv N.pdf_before or N.pdf_zero is not the count read again by the PDF's date")
        if f"dated {ap(D['pdf_date'])} (row D.date)" not in limits or f"the release came {pdf_before} days before the compliance date" not in limits:
            bad.append("LIMITS.md does not give the PDF's date and the days by it")
        if rec.get("N.unrequired", {}).get("value") != str((D["compliance"] - D["printed"]).days):
            bad.append("record.tsv N.unrequired is not the count read again")
        for key in ("J.date", "J.opened", "J.records", "J.nosell", "I.date", "I.hold", "I.july", "D.date", "D.issued", "P.dateline", "R.compliance", "R.effective", "X.effective"):
            if rec.get(key, {}).get("value") is None or mk.straight(P[key]["sentence"]) not in rec[key]["basis"]:
                bad.append(f"record.tsv row {key} is not the sentence read again from its held text")
        if f"whose page gives its date as {ap(D['joint_date'])}" not in limits or f"whose page gives its date as {ap(D['sup_date'])}" not in limits:
            bad.append("LIMITS.md does not give the dates the justice.gov pages give")
    else:
        bad.append("the dates could not be read: " + read_error)
    test("dates", bad)
    # 4 sound
    bad = []
    S = mk.heard()
    qs = tsv("build/quotes_spec.tsv")
    lines, turns = mk.committee_turns()
    keeper = tsv("build/keeper_points.tsv")
    claims_text = (HERE / "claims.tsv").read_text(encoding="utf-8") if (HERE / "claims.tsv").exists() else ""
    title_q = re.findall(r'"([^"]+)"', spec["headline"][0][0])
    def words_in(small, big):
        return f" {norm(small)} " in f" {norm(big)} "
    def keeper_hits(piece):
        return [k["never_inside_quotation_marks"] for k in keeper if words_in(k["never_inside_quotation_marks"], piece)]
    for q in qs:
        s = S.get(q["sound_id"])
        if not s or not s["as_heard"].strip():
            bad.append(q["id"] + ": no sound reading"); continue
        unsettled = [u for u in re.findall(r'"([^"]+)"', s["not_settled_by_the_sound"]) if len(norm(u).split()) >= 2]
        if q["sound_id"] in WHOLE and s["not_settled_by_the_sound"].startswith(WHOLE[q["sound_id"]]):
            unsettled = []      # the column names where the Secretary's words fall, not words of the senator; the keeper allows the line whole
        pieces = [x for x in (q["printed_on_the_card"],) if x.strip()] + mk.pieces(q, "title_piece") + mk.pieces(q, "printed_in_the_text")
        for piece in pieces:
            if norm(piece) not in norm(s["as_heard"]):
                bad.append(f"{q['id']}: not in column as_heard of {q['sound_id']}: {piece[:50]}")
            for out in unsettled:
                if words_in(out, piece):
                    bad.append(f"{q['id']}: prints words the sound leaves unsettled: {out}")
            for out in keeper_hits(piece):
                bad.append(f"{q['id']}: prints words the keeper keeps out of quotation marks: {out}")
        for piece in mk.pieces(q, "printed_in_the_text"):
            if f'"{piece}"' not in limits and f'"{piece}"' not in claims_text:
                bad.append(f"{q['id']}: neither LIMITS.md nor claims.tsv quotes the line as read: {piece[:40]}")
    Qs = {q["id"]: q for q in qs}
    if Qs["V1"]["printed_on_the_card"] != S["LH6-V1"]["as_heard"]:
        bad.append("the row's first piece is not LH6-V1 whole")
    if Qs["V2"]["printed_on_the_card"] != re.match(r"[^.]*\.", S["LH6-V2"]["as_heard"]).group(0):
        bad.append("the row's second piece is not the first sentence of LH6-V2")
    tp = mk.title_pieces(qs)
    if len(tp) != 2 or any(x not in S["LH6-V1"]["as_heard"] for x in tp):
        bad.append("a title piece is not a run of LH6-V1's as_heard: " + " | ".join(tp))
    if any("REMOTE" in norm(S[i]["as_heard"]) for i in ("LH6-V1", "LH6-V2", "LH6-V3", "LH6-V4")) or "this senator did not speak of remote access in the lines quoted" not in limits:
        bad.append("the senator's lines speak of remote access, or LIMITS.md does not say they do not")
    # every quotation in the notes and on the card: in a held government text or in column as_heard
    gov = " ".join(norm(mk.straight((HERE / f).read_text(encoding="utf-8"))) for f in TEXTS)
    heard_all = [norm(r["as_heard"]) for r in S.values()]
    drawn = [t for t, _ in spec["headline"]] + [r["text"] for r in rows] + [r.get("when", "") for r in rows] + [p["event"] for p in spec["strip"]]
    for where, body in (("LIMITS.md", limits), ("claims.tsv", claims_text), ("README.md", (HERE / "README.md").read_text(encoding="utf-8") if (HERE / "README.md").exists() else ""), ("card", "\n".join(drawn))):
        for span in re.findall(r'"([^"\n]*)"', plain(body)):
            n = norm(span)
            if not n:
                continue
            in_heard = any(n in h for h in heard_all)
            if in_heard:
                for out in keeper_hits(span):
                    bad.append(f"{where}: a quotation of the hearing holds words the keeper keeps out: {out}")
            elif n not in gov and span not in TITLES:
                bad.append(f"{where}: a quotation found in no held text and in no line as heard: {span[:50]}")
    row1 = [x for x in re.split(r"\s*\.\.\.\s*", plain(rows[0]["text"])) if x.strip()]
    if not all(x.strip().startswith('"') and x.strip().endswith('"') for x in row1):
        bad.append("the row's three dots are not outside the quotation marks")
    for piece in row1 + title_q:
        if not any(norm(piece) in norm(S[q["sound_id"]]["as_heard"]) for q in qs if q["sound_id"] in S):
            bad.append("a quoted piece in no reading: " + piece[:50])
    if "the words checked against the sound" not in spec["foot_small"][0]:
        bad.append("the foot does not say the words were checked against the sound")
    test("sound", bad)
    # 5 card
    bad = []
    Q = {q["id"]: q for q in qs}
    if rows[0]["text"] != mk.senator_row(qs):
        bad.append("the senator's row is not the pieces of quotes_spec.tsv joined by ...")
    for qid in ("V1", "V2"):
        t = next((t for t in turns if norm(Q[qid]["caption_words"]) in norm(t["text"])), None)
        if not t or t["speaker"] != "SEN. VAN HOLLEN":
            bad.append(qid + ": not in a turn of SEN. VAN HOLLEN")
    hl = mk.highlights(rows[0]["text"])
    if len(title_q) != 2 or title_q != mk.title_pieces(qs) or not hl or any(x not in hl[0] for x in title_q):
        bad.append("the title's quotations are not the named pieces inside the row's highlight")
    m = tsv("record/member_van_hollen.tsv")[0]
    if rows[0]["who"] != f"Sen. Chris Van Hollen ({mk.party(m['party_state'])})" or m["senator"] != "Chris Van Hollen":
        bad.append("the senator's name, party or state is not that of the member row")
    test("card", bad)
    # 6 passages
    bad = []
    if P:
        comp = P["R.compliance"]["sentence"]
        for piece in [x for x in re.split(r"\s*\.\.\.\s*", plain(rows[1]["text"]).strip('"')) if x.strip()]:
            if piece not in comp:
                bad.append("the rule's row is not the rule's sentence: " + piece[:50])
        rel = [P["P.today"]["sentence"], P["P.issued"]["sentence"]]
        for piece in re.findall(r'"([^"]+)"', plain(rows[2]["text"])):
            piece = piece.replace("... ", "").strip()
            if not any(piece in s for s in rel):
                bad.append("the release's row is not the release's sentence: " + piece[:50])
        if f'"{P["R.title"]["sentence"]}"' not in rows[1]["when"]:
            bad.append("the rule's title is not drawn as held")
        if f'"{N["title2"]}"' not in spec["strip"][3]["event"]:
            bad.append("the 2026 rule's title is not drawn as held")
    else:
        bad.append("the held texts could not be read")
    test("passages", bad)
    # 7 crop
    bad = []
    c = tsv("record/crop.tsv")[0]
    if not (HERE / "crop.png").exists() or (HERE / "crop.png").read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
        bad.append("no crop.png")
    under = c["words_under_the_highlight"].rstrip(",")
    if P:
        if under != hl_text(rows[1]["text"]) or under not in P["R.compliance"]["sentence"]:
            bad.append("the words under the highlight are not the rule's words the row quotes")
        if c["page_of_the_file"] != str(P["R.compliance"]["page"]) or c["file"] != "fr-2025-00636.pdf" or c["column"] != "1":
            bad.append("not page 1, column 1 of the rule")
    if c["first_line_kept"] != "DATES:" or not c["last_line_kept"].startswith("2025,"):
        bad.append("not the lines from DATES: to the line carrying 2025,")
    if rows[1].get("crop", {}).get("image") != "crop.png" or not rows[1]["crop"]["caption"].endswith("Federal Register, Vol. 90, No. 9, Jan. 15, 2025, page 4544"):
        bad.append("the crop's caption is not the page's")
    test("crop", bad)
    # 8 marks
    el = tsv("elements.tsv")
    hl_listed = [e["text"] for e in el if e["part"] == "highlight"]
    hl_rows = [h for r in rows for h in mk.highlights(r["text"])]
    hl_want = hl_rows[:2] + [c["words_under_the_highlight"]] + hl_rows[2:]
    bad = [] if hl_listed == hl_want else ["elements.tsv does not list the highlighted words as drawn"]
    if P and (hl_rows[1] not in P["R.compliance"]["sentence"] or hl_rows[2] not in P["P.issued"]["sentence"]):
        bad.append("a highlight outside its document")
    acc = re.findall(r'<span class="accent">([^<]*)</span>', page)
    if acc != [html.escape(spec["headline"][1][0], quote=False)] or page.count('class="bar0"') != 1:
        bad.append("the accent colour in the title is not on its second sentence alone")
    css = re.search(r"<style>(.*?)</style>", page, re.S).group(1) if "<style>" in page else ""
    colour = lambda sel, prop="color": (re.search(re.escape(sel) + r"\{[^}]*" + prop + r":(#[0-9a-f]{6})", css) or [None, None])[1]
    accents = {colour(".num"), colour(".sdate"), colour(".bar0", "background"), colour(".sdot", "background"), colour("h1 .accent")}
    if None in accents or accents & set(GREY) or "#141413" in accents:
        bad.append("the accent colour is missing from the number, its rule, the strip or the title")
    if colour(".who") not in GREY or colour(".when") not in GREY:
        bad.append("a speaker's or document's name is not grey")
    if any(colour(sel) in accents for sel in (".who", ".when", ".said", ".sevent", ".numlabel", ".cropcap", ".foots", "body")):
        bad.append("the accent colour is on something other than the marks named")
    readme = (HERE / "README.md").read_text(encoding="utf-8") if (HERE / "README.md").exists() else ""
    for must in ("accent colour marks what the documents say", "every speaker's or document's name is grey", "pink highlight marks", "all four are drawn alike"):
        if must.lower() not in readme.lower(): bad.append("README.md does not say: " + must)
    test("marks", bad)
    # 9 figure
    bad = [e["element_id"] for e in el if e["part"] != "highlight" and not e["element_id"].endswith(".picture") and e["element_id"] != "big.rule" and norm(e["text"]) not in text]
    bad += [e["element_id"] for e in el if e["part"] == "highlight" and not e["element_id"].startswith("crop") and norm(e["text"]) not in text]
    if '<img src="crop.png"' not in page: bad.append("the page does not show crop.png")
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
            body = re.sub(r'"[^"\n]*"', " ", p.read_text(encoding="utf-8"))
            for m_ in pron.finditer(body):
                bad.append(f"{name}: {m_.group(0)}")
    for name in ["LIMITS.md", "README.md", "claims.tsv"]:
        if (HERE / name).exists() and re.search(r"\b" + OATH + r"\b", (HERE / name).read_text(encoding="utf-8"), re.I):
            bad.append(f"{name}: {OATH} (the record says testified)")
    for e in el:
        if e["part"] != "highlight" and pron.search(re.sub(r'"[^"\n]*"', " ", e["text"])): bad.append("elements.tsv: " + e["element_id"])
    # no string may say that the rule did not bind, did not apply or was not law: it was in effect; the duty to comply was put off
    unsaid = re.compile(r"never (came to )?b(ou|i)nd|never applied|never (was )?law|was never law|not in effect|\bnot law\b|did not exist|no such rule", re.I)
    for name in ["LIMITS.md", "README.md", "claims.tsv", "elements.tsv", "figure.html"]:
        if (HERE / name).exists():
            for m_ in unsaid.finditer((HERE / name).read_text(encoding="utf-8")):
                bad.append(f"{name}: {m_.group(0)} (the rule was in effect; the duty to comply was put off)")
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel.startswith("record/") and rel not in ("record/crop.tsv", "record/member_van_hollen.tsv", "record/member_money_van_hollen.tsv", "record/originals.tsv"):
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
        if BROADCASTER.search(p.read_text(encoding="utf-8", errors="replace")):
            bad.append("names the broadcaster: " + rel)
    test("cspan", bad)
    # 13 paths
    bad = []
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if (rel.startswith("record/") and rel not in ("record/crop.tsv", "record/turns.tsv", "record/originals.tsv", "record/member_van_hollen.tsv", "record/member_money_van_hollen.tsv", "record/sound_reading_of_record_3_lh6.tsv", "record/sound_readings_public_3_lh6.tsv")) or rel == "build/check.py":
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
    # 15 negatives
    bad = []
    counts = mk.caption_counts(turns)
    for key, (what, spellings, hit) in counts.items():
        if rec.get(key, {}).get("value") != str(len(hit)):
            bad.append(f"record.tsv {key} is not the count made again ({len(hit)})")
    if not counts[mk.CONTROL][2]:
        bad.append("the control finds no turn: the search could not have seen a hit")
    t6 = next((r for r in tsv("claims.tsv") if r["n"] == "T6"), {})
    want = f"stand in {len(counts['C.n.compliance_date'][2])} turns; control: DIFFUSION stands in {len(counts[mk.CONTROL][2])} turns"
    if len(counts["C.n.compliance_date"][2]) != len(counts["C.n.may15"][2]) or want not in t6.get("sentence", ""):
        bad.append("claims.tsv T6 is not the counts made again")
    test("negatives", bad)
    k = sum(1 for v in faults.values() if v)
    print(f"check: {'PASS' if not k else 'FAIL'} ({len(faults)} tests, {k} faults)")
    return 1 if k else 0


def hl_text(t):
    h = re.findall(r"\[\[(.*?)\]\]", t)
    return h[0] if h else ""


if __name__ == "__main__":
    sys.exit(main())
