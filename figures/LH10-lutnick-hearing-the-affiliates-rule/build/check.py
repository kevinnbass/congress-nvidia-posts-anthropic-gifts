#!/usr/bin/env python3
"""Check this entry: `python3 -I -B build/check.py` prints one line a test and ends "check: PASS" or "check: FAIL".

 1 inputs    every file named in sources.tsv as held has the sha256 written there; record/originals.tsv names each held
             government file and its text with its sha256 and an address on govinfo.gov or whitehouse.gov; the four
             government files and the two readings of record are the copies named in the task (sha256); the public readings
             hold only rows LH10-; the answers behind the chairman's two lines are the row LH9-S1 (and LH9-S1b, if any) of
             the keeper's table sound_readings_public_5.tsv named by sha256, whose committee_line_as_spoken holds both lines,
             and sources.tsv S2b says where they are held; the member rows and the money row name their tables
 2 numbers   the big number is the figure of the rule's summary sentence read again from its held text (row R.fifty), and
             the label quotes a run of that sentence; the days in effect (row N.days, computed again from the effective date
             and the first day of the suspension) are printed in LIMITS.md item 1 with their mirror, and never in the title,
             as the big number or in its label; the label opens "or more owned", so that the number and the label read as the
             rule's "at least 50 percent owned"; every number drawn on the card is one read from a held file
 3 dates     every date drawn (the strip, the rows' notes, the label, the foot) is a date read from a held text by its
             sentence; the strip runs in date order; all four points are drawn alike (none hollow); the fact
             sheet's first day is the suspension's; the extension follows the suspension's end
 4 sound     every piece of the hearing printed inside quotation marks stands word for word in column as_heard of its row,
             holds no string of two or more words that the row's column not_settled_by_the_sound names (a clause that names
             only a spelling aside), and no string of build/keeper_points.tsv; every quotation in LIMITS.md, claims.tsv,
             README.md and on the card stands in a held government text or in ONE row's column as_heard (so two pieces of a
             split line joined are refused); the foot says the words were checked against the sound
 5 card      the rows are the pieces of build/quotes_spec.tsv joined by "..."; the chairman's from a turn of CHAIR SCOTT,
             the Secretary's from turns of SEC. LUTNICK after the oath; the title's quotation is inside row 1's highlight;
             the names carry the member rows' party and state
 6 passages  the rule's row quotes the AGENCY and ACTION lines as held; the rule's title is drawn as held; the strip's
             events rest on the suspension, the fact sheet and the extension as held
 7 crop      crop.png is there; the words under its highlight are the title's "Affiliates of Certain Listed Entities" and the
             AGENCY line's "Bureau of Industry and Security", both in the held text; it keeps whole lines of column 1 of page 1
             from the title's first line to the ACTION line; the caption names the page
 8 marks     every highlighted stretch is a row of elements.tsv; the accent colour is on the title's second sentence, the
             big number, its rule and the strip's dates and points only; names are grey; the rows' quotations are set in
             one weight; README.md says each mark
 9 figure    every text of elements.tsv is read back from figure.html, and the page shows the crop
10 shape     figure.png is 3000 px wide and at most 1.25 times as tall
11 words     no third-person pronoun for a named person in the public text files (quotations aside), and none of four
             words this repository keeps out (the oath row's own captions aside)
12 cspan     no file of C-SPAN's captions is held, and no text file of the entry names that broadcaster but the keeper's
             reading of record, held unchanged (its row LH10-L4 names it)
13 paths     no file of build/ and no text file of the entry names a folder of the machine it was made on
14 manifest  MANIFEST.sha256 names every file and each sum is right
15 money     claims.tsv's money row (resting on G.scott) is the money row's, read again; README.md names that row by its id
             (a TEXT row of claims.tsv resting on G.scott); the card prints no money
"""
import csv, hashlib, html, importlib.util, json, re, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
CSPAN_SHA = "6b9cd423ed068fe4c149a21dc50580f78ce54b7647f3963172b4ad66a9c362b9"     # the copy of C-SPAN's transcript other entries read
GOV = {"fr-2025-19001.pdf": "fba7b32df315aee883ff33d7633b2b55a9a139d71e2b5fd672656faa203bd2a3",
       "fr-2025-19846.pdf": "86aacb65d3c9d7e39f698bc16fd347e46703c4dedcc8020f3c42889547988026",
       "fr-2026-22793.pdf": "f1d032624efa8fc1a1c86b6588e705c23a9b80a8f82e9d9231dc6d21ba466b53",
       "wh-factsheet-china-deal.html": "7431aea6aa0c9894363a5961332f62fd03d5eb63b355bcb3fdbc875af93f091f"}
SOUND_SHA = {"record/sound_reading_of_record_3_lh10.tsv": "84475bba9dee898eae7d9438b177c1c6619e246d0e35d35eb7d14f792fe632a7",
             "record/sound_reading_of_record_5_lh9_roster.tsv": "5332c0e21b8056bc3f574786b594d998a452d039be15e255a2ae9a3800dc5d42"}
PUBLIC5 = ("record/sound_readings_public_5_lh9_s1.tsv", "d349f893af726ba8385b2eb7e280f5f5e9145dc2627134aa644d09d8a613531b")   # the keeper's table, as named in the task
TITLES = ["the chairman and the affiliates rule", "Oversight of U.S. Export Controls"]     # this entry's own name and the hearing's title
TEXTS = ["record/fr-2025-19001.txt", "record/fr-2025-19846.txt", "record/fr-2025-19846.words.txt", "record/fr-2026-22793.txt", "record/wh-factsheet-china-deal.txt", "record/crop.tsv"]
KEPT_OUT = ["verif" + "ied", "audi" + "ted", "book" + "marks", "swo" + "rn"]
BROADCASTER = re.compile("C-" + "SPAN", re.I)
HELD_AS_GIVEN = ("record/sound_reading_of_record_3_lh10.tsv",)
GREY = ("#4a4843", "#77736a")
SPELLING = re.compile(r"a spelling|spellings|the same words written", re.I)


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
    norm = mk.norm
    spec = json.loads((HERE / "build" / "spec.json").read_text(encoding="utf-8"))
    rows = spec["rows"]
    rec = {r["key"]: r for r in tsv("record.tsv")}
    page = read("figure.html")
    text = norm(html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page, flags=re.S)))
    limits, readme, claims_text = read("LIMITS.md"), read("README.md"), read("claims.tsv")
    try:
        P = mk.passages(); N, D, days = mk.dates(P)
        read_error = ""
    except (AssertionError, ValueError, KeyError) as e:
        P, N, D, days = {}, {}, {}, None
        read_error = str(e)
    ap = mk.ap
    # 1 inputs
    bad = []
    for r in tsv("sources.tsv"):
        p = HERE / r["held_here"]
        if not p.exists() or sha(p) != r["sha256_of_the_saved_copy_read"]:
            bad.append(r["held_here"])
    orig = tsv("record/originals.tsv")
    for r in orig:
        p = HERE / "record" / r["file"]
        if not p.exists() or sha(p) != r["sha256"] or not re.match(r"https://www\.(govinfo\.gov|whitehouse\.gov)/", r["address"]):
            bad.append("record/originals.tsv: " + r["file"])
    for f, s in GOV.items():
        if not (HERE / "record" / f).exists() or sha(HERE / "record" / f) != s or f not in {r["file"] for r in orig}:
            bad.append("not the government file named in the task: " + f)
    for f, s in SOUND_SHA.items():
        if sha(HERE / f) != s:
            bad.append("the reading of record is not the keeper's file: " + f)
    if any(r["member_table_sha256"] != load("make_member_rows").SHA for r in tsv("record/members.tsv")):
        bad.append("a member row names another table")
    if tsv("record/member_money_scott.tsv")[0]["source_sha256"] != load("make_money_row").SHA:
        bad.append("the money row names another table")
    pub = [l.split("\t", 1)[0] for l in read("record/sound_readings_public_3_lh10.tsv").splitlines()[1:] if l]
    s7 = next((r for r in tsv("sources.tsv") if r["source_id"] == "S7"), {})
    if not pub or any(not i.startswith("LH10-") for i in pub) or load("make_public_rows").SHA not in s7.get("what", ""):
        bad.append("the public readings are not the LH10 rows of the named table")
    p5 = tsv(PUBLIC5[0]) if (HERE / PUBLIC5[0]).exists() else []
    s10 = next((r for r in tsv("sources.tsv") if r["held_here"] == PUBLIC5[0]), {})
    s2b = next((r for r in tsv("sources.tsv") if r["source_id"] == "S2b"), {})
    if load("make_public_rows_5").SHA != PUBLIC5[1] or PUBLIC5[1] not in s10.get("what", ""):
        bad.append("the answers behind the chairman's lines do not name the keeper's table sound_readings_public_5.tsv by its sha256")
    if not p5 or p5[0]["id"] != "LH9-S1" or any(r["id"] not in ("LH9-S1", "LH9-S1b") for r in p5):
        bad.append("the answers behind the chairman's lines are not the row LH9-S1 of the named table")
    else:
        spoken = mk.norm(p5[0]["committee_line_as_spoken"])
        for sid in ("LH9-S1", "LH9-S1b"):
            heard_s = next((r["as_heard"] for r in tsv("record/sound_reading_of_record_5_lh9_roster.tsv") if r["id"] == sid), "")
            if not heard_s or mk.norm(heard_s) not in spoken:
                bad.append(f"the held answers do not hold the chairman's line {sid}")
    if "not public" in s2b.get("what", "") or PUBLIC5[0] not in s2b.get("what", ""):
        bad.append("sources.tsv S2b does not say where the answers behind the chairman's lines are held")
    test("inputs", bad)
    # 2 numbers
    bad = []
    if read_error:
        bad.append("a sentence is not found: " + read_error)
    else:
        if spec["number"] != f"{N['fifty']}%" or rec.get("R.fifty", {}).get("value") != f"{N['fifty']} percent":
            bad.append(f"the big number {spec['number']} is not the figure of the rule's summary sentence ({N['fifty']} percent)")
        runs = re.findall(r'"([^"]+)"', spec["number_label"])
        if not spec["number_label"].startswith("or more owned") or "at least " + N["fifty"] + " percent owned" not in P["R.fifty"]["sentence"]:
            bad.append("the number's label does not open \"or more owned\" (the rule's \"at least " + str(N["fifty"]) + " percent owned\")")
        if not runs or any(r_ not in P["R.fifty"]["sentence"] for r_ in runs):
            bad.append("the label's quotation is not a run of the rule's summary sentence")
        if rec.get("N.days", {}).get("value") != str(days):
            bad.append(f"record.tsv N.days is not the {days} computed from the held texts")
        for where_, s_ in (("the title", " ".join(x for x, _ in spec["headline"])), ("the big number", spec["number"]), ("the number's label", spec["number_label"])):
            if re.search(rf"(?<![\d,.]){days}(?![\d,])", s_):
                bad.append(f"{where_} prints the {days} days")
        if not re.search(rf"^1\. The rule the title names is not in effect\. It was in effect for {days} days", limits, re.M):
            bad.append("LIMITS.md item 1 does not give the days in effect first")
        off = (D["hearing"] - D["susp_from"]).days
        if rec.get("N.off", {}).get("value") != str(off) or f"are {off} days on which the rule was not in effect" not in limits:
            bad.append("the mirror count is not the one computed again")
        allowed = {str(x) for x in N.values() if x} | {p.strip(".,") for x in N.values() if x for p in re.findall(r"\d[\d,.]*\d|\d", x)} | {"2026", "17"}
        drawn = " ".join([spec["kicker"], *(t for t, _ in spec["headline"]), *(r["who"] + " " + r.get("when", "") + " " + plain(r["text"]) + " " + r.get("crop", {}).get("caption", "") for r in rows),
                          *(p["date"] + " " + p["event"] for p in spec["strip"]), spec["number"], spec["number_label"], *spec.get("foot_small", [])])
        for n in re.findall(r"\d[\d,.]*\d|\d", drawn):
            if n.strip(".,") not in allowed:
                bad.append(f"a number drawn that no held file gives: {n}")
    test("numbers", bad)
    # 3 dates
    bad = []
    if D:
        want = [ap(D["effective"]), ap(D["susp_from"]), ap(D["ext_from"]), ap(D["hearing"])]
        if [p["date"] for p in spec["strip"]] != want:
            bad.append("the strip's dates are not those read from the held texts")
        order = [D["effective"], D["susp_from"], D["ext_from"], D["hearing"]]
        if order != sorted(order):
            bad.append("the strip is not in date order")
        if any("hollow" in p_ for p_ in spec["strip"]) or 'sdot hollow' in page or page.count('class="sdot"') != 4:
            bad.append("a point of the strip is not drawn as the other three (a hollow point)")
        if D["ws_from"] != D["susp_from"] or rec.get("N.same_start", {}).get("value") != "yes":
            bad.append("the fact sheet's first day is not the suspension's")
        if D["ext_from"] != D["susp_end"] or D["was_end"] != D["susp_end"] or D["ext_until"] != D["ext_to"]:
            bad.append("the extension's dates do not follow the suspension's end")
        if f"extended to {ap(D['ext_to'])}" not in spec["strip"][2]["event"]:
            bad.append("the extension's end date on the strip is not the one read")
        if f"(effective {ap(D['effective'])}; suspended since {ap(D['susp_from'])})" not in spec["number_label"]:
            bad.append("the label's dates are not those read")
        if f"Federal Register, {ap(D['printed'])}, page {N['fr_page']}" not in rows[2]["when"]:
            bad.append("the rule's row date is not the one read")
        foot = spec["foot_small"][0]
        for want_s in (f"({ap(D['printed'])})", f"({ap(D['printed2'])})", f"the rule of {ap(D['printed3'])}", f"fact sheet of {ap(D['ws_date'])}.", f"webcast, {ap(D['hearing'])}"):
            if want_s not in foot:
                bad.append("the foot's date is not the one read: " + want_s)
        found = set(re.findall(r"(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.) \d{1,2}, \d{4}", " ".join([spec["kicker"], *(t for t, _ in spec["headline"]), *(r.get("when", "") + " " + plain(r["text"]) + " " + r.get("crop", {}).get("caption", "") for r in rows), *(p["date"] + " " + p["event"] for p in spec["strip"]), spec["number_label"], *spec["foot_small"]])))
        known = {ap(d) for d in D.values()}
        if found - known:
            bad.append("a date drawn that no held text gives: " + ", ".join(sorted(found - known)))
        for key in ("R.header", "R.effective", "U.header", "U.phase", "E.header", "E.dates", "E.extends", "W.date", "W.suspend"):
            if rec.get(key, {}).get("value") is None or mk.straight(P[key]["sentence"]) not in rec[key]["basis"]:
                bad.append(f"record.tsv row {key} is not the sentence read again from its held text")
    else:
        bad.append("the dates could not be read: " + read_error)
    test("dates", bad)
    # 4 sound
    bad = []
    S = mk.heard()
    qs = tsv("build/quotes_spec.tsv")
    lines, turns = mk.committee_turns()
    keeper = tsv("build/keeper_points.tsv")
    title_q = re.findall(r'"([^"]+)"', spec["headline"][0][0])
    def words_in(small, big):
        return f" {norm(small)} " in f" {norm(big)} "
    def keeper_hits(piece):
        return [k["never_inside_quotation_marks"] for k in keeper if words_in(k["never_inside_quotation_marks"], piece)]
    for q in qs:
        s = S.get(q["sound_id"])
        if not s or not s["as_heard"].strip():
            bad.append(q["id"] + ": no sound reading"); continue
        unsettled = [u for clause in re.split(r";\s*(?![^()]*\))", s["not_settled_by_the_sound"]) if not SPELLING.search(clause)
                     for u in re.findall(r'"([^"]+)"', clause) if len(norm(u).split()) >= 2]
        pcs = [x for x in (q["printed_on_the_card"], q["title_piece"]) if x.strip()] + mk.pieces(q, "printed_in_the_text")
        for piece in pcs:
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
    gov = " ".join(norm(mk.straight(read(f))) for f in TEXTS)
    heard_all = [norm(r["as_heard"]) for r in S.values()]
    drawn = [t for t, _ in spec["headline"]] + [r["text"] for r in rows] + [r.get("when", "") for r in rows] + [p["event"] for p in spec["strip"]]
    for where, body in (("LIMITS.md", limits), ("claims.tsv", claims_text), ("README.md", readme), ("card", "\n".join(drawn))):
        for span in re.findall(r'"([^"\n]*)"', plain(body)):
            n = norm(span)
            if not n or span in TITLES:
                continue
            if any(n in h for h in heard_all):
                for out in keeper_hits(span):
                    bad.append(f"{where}: a quotation of the hearing holds words the keeper keeps out: {out}")
            elif n not in gov:
                bad.append(f"{where}: a quotation found in no held text and in no one line as heard: {span[:60]}")
    for r in rows[:2]:
        pcs = [x for x in re.split(r"\s*\.\.\.\s*", plain(r["text"])) if x.strip()]
        if not all(x.strip().startswith('"') and x.strip().endswith('"') for x in pcs):
            bad.append("a row's three dots are not outside the quotation marks")
    if "the words checked against the sound" not in spec["foot_small"][0]:
        bad.append("the foot does not say the words were checked against the sound")
    test("sound", bad)
    # 5 card
    bad = []
    Q = {q["id"]: q for q in qs}
    try:
        same = rows[0]["text"] == mk.card_row(qs, ["S1"]) and rows[1]["text"] == mk.card_row(qs, ["L1d", "L2c"])
    except (AssertionError, StopIteration):
        same = False
    if not same:
        bad.append("a row is not the pieces of quotes_spec.tsv joined by ... (with their highlighted words)")
    oath = next((t for t in turns if mk.OATH in t["text"]), None)
    for qid, who in (("S1", "CHAIR SCOTT"), ("L1d", "SEC. LUTNICK"), ("L2c", "SEC. LUTNICK"), ("M1", "SEN. MORENO")):
        t = next((t for t in turns if norm(Q[qid]["caption_words"]) in norm(t["text"])), None)
        if not t or t["speaker"] != who:
            bad.append(f"{qid}: not in a turn of {who}")
        elif who == "SEC. LUTNICK" and (not oath or t["turn"] <= oath["turn"]):
            bad.append(f"{qid}: not after the oath")
    if rec.get("H.oath", {}).get("value") != "yes":
        bad.append("record.tsv H.oath is not yes")
    hl = mk.highlights(rows[0]["text"])
    if len(title_q) != 1 or title_q[0] != Q["S1"]["title_piece"] or not hl or title_q[0] not in hl[0]:
        bad.append("the title's quotation is not the named piece inside row 1's highlight")
    M = mk.members()
    if rows[0]["who"] != f"Chairman Tim Scott ({mk.party(M['Tim Scott']['party_state'])})" or f"Sen. Bernie Moreno ({mk.party(M['Bernie Moreno']['party_state'])})" not in rows[1]["when"]:
        bad.append("a senator's party or state is not that of the member row")
    test("card", bad)
    # 6 passages
    bad = []
    if P:
        typeset = plain(rows[2]["text"]).strip('"')
        if typeset not in P["R.agency"]["sentence"]:
            bad.append("the rule's row is not the AGENCY and ACTION lines as held")
        if f'"{P["R.title"]["sentence"]}"' not in rows[2]["when"]:
            bad.append("the rule's title is not drawn as held")
        if "suspended for one year" not in spec["strip"][1]["event"] or "suspend for one year" not in P["W.suspend"]["sentence"] or "one-year suspension" not in P["U.phase"]["sentence"]:
            bad.append("the strip's second event does not rest on the fact sheet and the suspension as held")
        if "extends the suspension through" not in P["E.extends"]["sentence"]:
            bad.append("the strip's third event does not rest on the extension as held")
        if "BIS imposes a one- year suspension" not in P["U.imposes"]["sentence"]:
            bad.append("the suspension's sentence is not read from its word places")
    else:
        bad.append("the held texts could not be read: " + read_error)
    test("passages", bad)
    # 7 crop
    bad = []
    c = tsv("record/crop.tsv")[0]
    if not (HERE / "crop.png").exists() or (HERE / "crop.png").read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
        bad.append("no crop.png")
    under = c["words_under_the_highlight"].split(" | ")
    if under != ["Affiliates of Certain Listed Entities", "Bureau of Industry and Security,"]:
        bad.append("the words under the highlight are not the title's and the AGENCY line's named: " + " | ".join(under))
    if P and (under[0] not in P["R.title"]["sentence"] or under[-1].rstrip(",") not in P["R.agency"]["sentence"]):
        bad.append("the words under the highlight are not in the rule's held text")
    if c["file"] != "fr-2025-19001.pdf" or c["page_of_the_file"] != "1" or c["column"] != "1":
        bad.append("not page 1, column 1 of the rule")
    if c["first_line_kept"] != "Expansion of End-User Controls To" or c["last_line_kept"] != "ACTION: Interim final rule.":
        bad.append("not the lines from the title's first line to the ACTION line")
    if P and rows[2].get("crop", {}).get("caption") != f"At right, the page: Federal Register, Vol. {N['vol']}, No. {N['no']}, {ap(D['printed'])}, page {N['fr_page']}":
        bad.append("the crop's caption is not the page's")
    test("crop", bad)
    # 8 marks
    el = tsv("elements.tsv")
    hl_listed = [e["text"] for e in el if e["part"] == "highlight"]
    hl_rows = [h for r in rows for h in mk.highlights(r["text"])]
    bad = [] if hl_listed == hl_rows + under else ["elements.tsv does not list the highlighted words as drawn"]
    acc = re.findall(r'<span class="accent">([^<]*)</span>', page)
    if acc != [html.escape(spec["headline"][1][0], quote=False)] or page.count('class="bar0"') != 1:
        bad.append("the accent colour in the title is not on its second sentence alone")
    css = re.search(r"<style>(.*?)</style>", page, re.S).group(1) if "<style>" in page else ""
    colour = lambda sel, prop="color": (re.search(re.escape(sel) + r"\{[^}]*?" + prop + r":(#[0-9a-f]{6})", css) or [None, None])[1]
    accents = {colour(".num"), colour(".sdate"), colour(".bar0", "background"), colour(".sdot", "background"), colour("h1 .accent")}
    if None in accents or accents & set(GREY) or "#141413" in accents:
        bad.append("the accent colour is missing from the number, its rule, the strip or the title")
    if colour(".who") not in GREY or colour(".when") not in GREY:
        bad.append("a speaker's or document's name is not grey")
    if any(colour(sel) in accents for sel in (".who", ".when", ".said", ".sevent", ".numlabel", ".cropcap", ".foots", "body")):
        bad.append("the accent colour is on something other than the marks named")
    heavy = re.search(r"\.said\.heavy\{font-weight:(\d+)\}", css)
    if page.count('class="said heavy"') or any(r.get("heavy") for r in rows):
        bad.append("a row's quotation is set heavier than the others: the rows are drawn in one weight")
    for must in ("accent colour marks what the record says of the rule", "every speaker's or document's name is grey", "the rows' quotations are all set in one weight",
                 "pink highlight marks the words the title and the number rest on", "all four are drawn alike"):
        if must not in readme.lower(): bad.append("README.md does not say: " + must)
    test("marks", bad)
    # 9 figure
    bad = [e["element_id"] for e in el if e["part"] != "highlight" and not e["text"].startswith("(") and not e["element_id"].endswith(".picture") and norm(e["text"]) not in text]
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
    for name in ["LIMITS.md", "CHECKS.md", "REPRODUCE.md", "README.md", "claims.tsv", "sources.tsv", "record.tsv", "elements.tsv", "quotes.tsv"]:
        body = re.sub(r'"[^"\n]*"', " ", read(name))
        if name in ("record.tsv", "quotes.tsv"):
            body = "\n".join(l for l in body.splitlines() if not re.match(r"(S\.|[A-Z]\d)", l))      # rows that copy the readings' own notes
        for m_ in pron.finditer(body):
            bad.append(f"{name}: {m_.group(0)}")
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel.startswith("record/") and rel not in ("record/crop.tsv", "record/members.tsv", "record/originals.tsv", "record/member_money_scott.tsv"):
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
        if rel in ("build/check.py", "build/planted_faults.py") or rel in HELD_AS_GIVEN:
            continue
        if BROADCASTER.search(p.read_text(encoding="utf-8", errors="replace")):
            bad.append("names the broadcaster: " + rel)
    test("cspan", bad)
    # 13 paths
    bad = []
    own = ("record/crop.tsv", "record/turns.tsv", "record/originals.tsv", "record/members.tsv", "record/member_money_scott.tsv",
           "record/sound_reading_of_record_3_lh10.tsv", "record/sound_reading_of_record_5_lh9_roster.tsv", "record/sound_readings_public_3_lh10.tsv",
           PUBLIC5[0])
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if (rel.startswith("record/") and rel not in own) or rel == "build/check.py":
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
    # 15 money
    bad = []
    m = tsv("record/member_money_scott.tsv")[0]
    t8 = next((r for r in tsv("claims.tsv") if r["rests_on"].startswith("G.scott")), {})
    if f"${float(m['corrected_usd']):,.2f}" not in t8.get("sentence", "") or rec.get("G.scott", {}).get("value") != m["corrected_usd"]:
        bad.append("claims.tsv's money row or record.tsv G.scott is not the money row read again")
    named = re.findall(r"members' totals named in `claims\.tsv` (T\d+)", readme)
    rows_c = {r["n"]: r for r in tsv("claims.tsv")}
    if len(named) != 1 or rows_c.get(named[0], {}).get("where") != "TEXT" or not rows_c.get(named[0], {}).get("rests_on", "").startswith("G.scott"):
        bad.append("README.md does not name the money row by the id of the TEXT row of claims.tsv resting on G.scott: " + (", ".join(named) or "none"))
    if "$" in " ".join(e["text"] for e in el):
        bad.append("the card prints money")
    if "The card prints no money" not in limits or "No line here ties a gift to anything a senator said or did" not in limits:
        bad.append("LIMITS.md does not say the card prints no money and ties no gift")
    test("money", bad)
    k = sum(1 for v in faults.values() if v)
    print(f"check: {'PASS' if not k else 'FAIL'} ({len(faults)} tests, {k} faults)")
    return 1 if k else 0


if __name__ == "__main__":
    sys.exit(main())
