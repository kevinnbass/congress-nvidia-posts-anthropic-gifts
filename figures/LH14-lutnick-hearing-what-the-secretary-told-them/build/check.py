#!/usr/bin/env python3
"""Check this entry: `python3 -I -B build/check.py` prints one line a test and ends "check: PASS" or "check: FAIL".

The cited entries are read by their paths beside this entry (../<entry>/<file>): from this entry's parent folder, or from
the folder named in the environment variable REPO_FIGURES when it is set.

 1 inputs    sources.tsv names one row per cited entry (in the order of first use), each cited by its path and not held, its folder present beside
             this entry; the entry holds no copy of a cited entry's quotes.tsv or claims.tsv (record/ holds rows_cited.tsv
             alone); the build inputs are present
 2 commits   each cited entry's commit is 40 hex digits and is the same in build/rows_spec.tsv, record/rows_cited.tsv and
             sources.tsv (column commit and the address)
 3 copied    every copied string (the words said, the number, the label, the note and row 6's second note; row 1's grey line) stands letter for
             letter in the named row of the cited entry's file (quotes.tsv, elements.tsv, claims.tsv, or the named item of
             its LIMITS.md), read as the line lies in the file or as csv's own quoting reads it; the quotation marks drawn
             around every run of words said; the clock is the hours and minutes of the quotes row's turn start, or of its
             caption start only where it gives no turn start; row 1 alone (written testimony) has no quotes row and no
             clock; the quotes row and every claims row named stand in the cited files; the card, record.tsv and
             record/rows_cited.tsv carry the same strings
 4 order     the rows are numbered 1 to N; row 1 (no clock) stands first and rows 2 to N in the order of the hearing's
             clock, on the card as in the tables
 5 count     the number of rows and the rows by kind of record are counted again; every kind is in the template's order;
             the title's number word, the count on the card, record.tsv and claims.tsv carry them; the count's label
             names what it counts, its number words counted from the rows ("seven of the Secretary's statements: six at
             the hearing and one in the written testimony; those this repository holds in six entries"), rows N.at_hearing, N.written and N.entries
 6 alike     the rows are drawn alike: no row carries a style of its own in the spec or on the page; one rule for each
             kind of cell; measured in the page, every row has the same classes, sizes, weights and colours
 7 words     none of the words this card may not carry on the title or the card; the title says "what the record prints";
             no third-person pronoun for a named person (he, him, his, she, her, hers) in any file the entry makes for
             itself or writes by hand (tables, LIMITS.md, README.md, their templates, the TEXT rows and the strings they
             rest on), also inside a quotation of the texts; the only pronoun that stands is one the sound reading
             prints, inside a quotation of it (a quoted run that stands in a row's words said, or in a cited string
             that quotes them, rows T.restricted, T.huang, T.tried, T.tried_more), and only a word those words carry.
 8 limits    LIMITS.md's "What cuts against the card" holds the six items in the task's order; every sentence given as
             copied from a cited entry stands letter for letter in that entry's LIMITS.md, in the item named, and in this
             LIMITS.md under the row (item 2) or in item 3 as it is given; rows 1 and 3 to 7 have their sentences in item 2,
             row 2 its entry's sentences in item 3; every copied sentence is a row L.* of record.tsv; item 1 names, with
             why, each entry of the same hearing that is left out (BH2, BH3, LH5, LH6, LH9, LH11, LH12, LH13); every number
             of LIMITS.md with a thousands comma, a decimal point or five digits or more stands in a row of record.tsv
 9 oath      "oath" and "sworn" stand in no cell of row 1 (the written testimony), on the card or in the tables
10 marks     the accent colour is on the title's second sentence, the numbers with their rule and the count's figures
             only; names, times and kinds are grey; each row's note is in ink; README.md says each mark
11 figure    every text of elements.tsv is read back from figure.html
12 shape     figure.png is 3000 px wide and at most 1.25 times as tall; README.md gives its size as the PNG's header reads it
13 layout    figure.html opened in headless Google Chrome at the card's width, measured in the page: the kicker stands on
             one line; the title's accent sentence begins a line of its own; no box overflows and every number stands on
             one line; the claimed text and the label of each row take at most four lines; every row's note (and row 6's
             second note) stands on a line of its own under the label and kind, in ink, at the label's size and weight
             or larger; every "-fold" figure, date, dollar figure with its "million" or "billion", and "Cortez Masto" of
             the drawn strings stands in a span that does not break (counted again here, by the check's own pattern),
             and the page measures each on one line; both fonts loaded
14 text      the TEXT rows of claims.tsv: numbered T1 on, each naming which of the three texts (claim, medium, long) carry
             it and resting on rows of record.tsv (or on sources.tsv); every row T.* stands letter for letter in the named
             row of the cited entry's file (or the named item of its LIMITS.md); every run inside quotation marks in a TEXT
             row stands in a row of record.tsv (a cited string, or the texts' own words, rows W.*); the rows with a document
             and without one (N.with_document, N.without_document) counted again from the kinds; LIMITS.md has its section
             "The text posted with the card" and README.md lists the TEXT rows
15 manifest  MANIFEST.sha256 names every file and each sum is right
"""
import csv, hashlib, html, importlib.util, json, os, re, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
BANNED = ["debunked", "false", "lie", "lies", "refuted", "fact check", "wrong", "misled", "every charge", "all the charges", "answer", "reply"]
GREY = ("#4a4843", "#77736a")
ORDER = ["How the rows were chosen.", "Where the record prints the statement with a difference.", "Row 2 rests on the Secretary's sworn statement.",
         "Each number, date or name and its label come from the cited entry", "A model read the sound in the cited entries; no person has listened.",
         "Nothing here says why anyone said something"]
ITEM2_MUST = {"1": "Two words for one increase.", "3": "The license requirement of April 2025 was followed by licenses.",
              "4": "\"write-off\" is the Secretary's word; the filing's word is \"charge\".", "5": "\"a 147% increase\"",
              "6": "The paragraph of the law funds all of the Bureau's operations and administration", "7": "It was in effect for 42 days"}
ITEM3_MUST = ["That the Pentagon approved the licenses is the Secretary's sworn statement at this hearing", "The senator's facts stand.",
              "The State Department disagreed, by the same testimony"]
ITEM2_ALSO = {"1": "2024 was a low year.", "4": "The charge is for inventory and purchase obligations, not lost sales",
              "7": "The suspension is the administration's own act, and the Bureau's."}
LEFT_OUT = ["BH2", "BH3", "LH5", "LH6", "LH9", "LH11", "LH12", "LH13"]
NB_CHECK = re.compile(r"\d+-fold|\$[\d.,]+ (?:million|billion)|(?:Jan|Feb|Aug|Sept|Oct|Nov|Dec)\. \d{1,2}, \d{4}"
                      r"|(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, \d{4}|Cortez Masto")
SPELLED = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten", 11: "Eleven", 12: "Twelve"}


def load(name):
    sp = importlib.util.spec_from_file_location(name, HERE / "build" / (name + ".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def read(name):
    return (HERE / name).read_text(encoding="utf-8") if (HERE / name).exists() else ""


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def norm(t):
    return re.sub(r"\s+", " ", t).strip()


def main():
    faults = {}
    def test(name, bad):
        faults[name] = bad
        print(f"{name:9s} {'ok' if not bad else 'FAULT: ' + '; '.join(str(b) for b in bad)[:500]}")

    mk = load("make_record")
    tsv = mk.tsv
    spec_rows = mk.spec_rows()
    cit = tsv(HERE / "record" / "rows_cited.tsv") if (HERE / "record" / "rows_cited.tsv").exists() else []
    src = tsv(HERE / "sources.tsv") if (HERE / "sources.tsv").exists() else []
    rec = {r["key"]: r for r in tsv(HERE / "record.tsv")} if (HERE / "record.tsv").exists() else {}
    spec = json.loads(read("build/spec.json") or "{}")
    rows = spec.get("rows", [])
    page = read("figure.html")
    page_v = re.sub(r'<span class="nb"[^>]*>([^<]*)</span>', r"\1", page)   # the spans that do not break add no space
    visible = norm(html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page_v, flags=re.S)))
    css = (re.search(r"<style>(.*?)</style>", page, re.S) or [None, ""])[1] if "<style>" in page else ""
    limits, readme = read("LIMITS.md"), read("README.md")
    claims = tsv(HERE / "claims.tsv") if (HERE / "claims.tsv").exists() else []
    # 1 inputs
    bad = []
    if [s["path_beside_this_entry"] for s in src] != [f"../{e}" for e in mk.entries_in_order(spec_rows)]:
        bad.append("sources.tsv is not one row per cited entry, in the order of first use")
    for s in src:
        e = s["path_beside_this_entry"][3:]
        if not (mk.figures_dir() / e).is_dir():
            bad.append(f"the cited entry is not beside this one: {e}")
        if not s["sha256_of_the_saved_copy_read"].startswith("not held here") or "cited by its path, not held" not in s["what"]:
            bad.append(f"{s['source_id']}: not cited by its path")
    held = sorted(p.relative_to(HERE).as_posix() for p in (HERE / "record").rglob("*") if p.is_file())
    if held != ["record/rows_cited.tsv"]:
        bad.append("record/ holds more than rows_cited.tsv: " + ", ".join(held))
    for p in HERE.rglob("*"):
        if p.is_file() and p.name in ("quotes.tsv",) or (p.is_file() and p.name == "claims.tsv" and p.parent != HERE):
            bad.append("a cited table held a second time: " + p.relative_to(HERE).as_posix())
    for f in ("build/rows_spec.tsv", "build/limits_copied.tsv", "build/card_template.json", "build/LIMITS.template.md", "build/README.template.md", "build/text_rows.tsv", "build/text_record.tsv", "build/fonts/newsreader.woff2", "build/fonts/inter.woff2"):
        if not (HERE / f).exists(): bad.append("missing " + f)
    test("inputs", bad)
    # 2 commits
    bad = []
    by_entry = {r["entry"]: r["commit"] for r in spec_rows}
    for r in spec_rows:
        if not re.fullmatch(r"[0-9a-f]{40}", r["commit"]): bad.append(f"row {r['row']}: the commit is not 40 hex digits")
    for r in cit:
        if r["commit"] != by_entry.get(r["entry"]): bad.append(f"rows_cited row {r['row']}: another commit")
    for s in src:
        e = s["path_beside_this_entry"][3:]
        if s["commit"] != by_entry.get(e) or not s["public_address"].endswith(f"/tree/{by_entry.get(e)}/figures/{e}"):
            bad.append(f"{s['source_id']}: the commit is not the one the rows name")
    test("commits", bad)
    # 3 copied
    bad = []
    if len(cit) != len(spec_rows) or len(rows) != len(spec_rows):
        bad.append("the card, rows_cited.tsv and rows_spec.tsv do not have the same rows")
    for i, r in enumerate(spec_rows):
        e, n = r["entry"], r["row"]
        for what, wk, sk in (("words said", "said_where", "said"), ("number", "number_where", "number"), ("label", "label_where", "label"), ("note", "note_where", "note"), ("second note", "note2_where", "note2")):
            if sk in ("note", "note2") and not r[sk] and not r[wk]:
                continue
            if not mk.stands(e, r[wk], r[sk]):
                bad.append(f"row {n}: the {what} does not stand at ../{e}/{r[wk]}: {r[sk][:40]}")
        if n == "1" and not mk.stands(e, "elements.tsv foot.bold", r["who_line"]):
            bad.append("row 1: the grey line does not stand in ../" + e + "/elements.tsv foot.bold")
        printed = f'"{r["said"]}"'
        if r["said"].startswith('"') or r["said"].endswith('"'):
            bad.append(f"row {n}: marks drawn around a run that holds them")
        c = cit[i] if i < len(cit) else {}
        if not r["quotes_row"]:
            if n != "1" or r["clock_column"] != "none" or c.get("clock") != "" or (rows[i].get("clock") if i < len(rows) else None) != "":
                bad.append(f"row {n}: a row without a quotes row is row 1 alone, with no clock")
        else:
            q = [x for x in tsv(mk.cited(e, "quotes.tsv"))] if mk.cited(e, "quotes.tsv").exists() else []
            qr = next((x for x in q if x.get("id") == r["quotes_row"]), None)
            if not qr:
                bad.append(f"row {n}: no row {r['quotes_row']} in ../{e}/quotes.tsv")
            else:
                col = "turn_start" if qr.get("turn_start") else "caption_start"
                want = (qr.get(col, "") or "")[:5]
                if r["clock_column"] != col or not re.fullmatch(r"\d\d:\d\d", want):
                    bad.append(f"row {n}: the clock is not read from the turn start, or from the caption start where no turn start is given")
                if c.get("clock") != want or (rows[i].get("clock") if i < len(rows) else None) != want:
                    bad.append(f"row {n}: the clock printed is not {want}, from ../{e}/quotes.tsv {r['quotes_row']} {col}")
        cl = {x["n"] for x in tsv(mk.cited(e, "claims.tsv"))} if mk.cited(e, "claims.tsv").exists() else set()
        for cid in [x.strip() for x in r["claims_rows"].split(";")]:
            if cid not in cl: bad.append(f"row {n}: no claims row {cid} in ../{e}/claims.tsv")
        for k_c, k_s in (("said_as_copied", "said"), ("number", "number"), ("label", "label"), ("note", "note"), ("note2", "note2"), ("note2_place", "note2_where"), ("entry", "entry"), ("said_place", "said_where"), ("number_place", "number_where"), ("label_place", "label_where"), ("note_place", "note_where"), ("quotes_row", "quotes_row"), ("claims_rows", "claims_rows"), ("who_line", "who_line"), ("kind", "kind")):
            if c.get(k_c) != r[k_s]: bad.append(f"rows_cited.tsv row {n}: {k_c} is not the cited string")
        if c.get("said_as_printed") != printed: bad.append(f"rows_cited.tsv row {n}: the words as printed are not the copied run in drawn marks")
        if i < len(rows):
            d = rows[i]
            if (d.get("claimed"), d.get("number"), d.get("label"), d.get("note", ""), d.get("note2", ""), d.get("who"), d.get("kind")) != (printed, r["number"], r["label"], r["note"], r["note2"], r["who_line"], r["kind"]):
                bad.append(f"the card's row {n} is not the cited strings")
        for k, v in ((f"R{n}.said", r["said"]), (f"R{n}.number", r["number"]), (f"R{n}.label", r["label"])):
            if rec.get(k, {}).get("value") != v: bad.append(f"record.tsv {k} is not the cited string")
    test("copied", bad)
    # 4 order
    bad = []
    if [r["row"] for r in spec_rows] != [str(i) for i in range(1, len(spec_rows) + 1)]:
        bad.append("the rows are not numbered 1 to N")
    clocks = [r.get("clock", "") for r in rows]
    if not clocks or clocks[0] != "" or "" in clocks[1:] or clocks[1:] != sorted(clocks[1:]) or len(set(clocks)) != len(clocks):
        bad.append("the rows are not in the order of the hearing's clock: " + ", ".join(clocks))
    if [c["clock"] for c in cit] != clocks:
        bad.append("the card's order is not the order of rows_cited.tsv")
    test("order", bad)
    # 5 count
    bad = []
    nrows = len(spec_rows)
    tmpl = json.loads(read("build/card_template.json") or "{}")
    korder = tmpl.get("kinds_order", [])
    kinds = {}
    for r in spec_rows: kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    if set(kinds) - set(korder):
        bad.append("a kind of record is not in the template's order: " + ", ".join(sorted(set(kinds) - set(korder))))
    order = [k for k in korder if k in kinds]
    kl = "by kind of record: " + " · ".join(f"{k} {kinds[k]}" for k in order)
    c = spec.get("count", {})
    if c.get("statements") != str(nrows) or c.get("kinds_line") != kl:
        bad.append(f"the count on the card is not {nrows} statements, {kl}")
    if not spec.get("headline") or not spec["headline"][0][0].startswith(SPELLED.get(nrows, "?") + " things"):
        bad.append("the title's number word is not the number of rows")
    if rec.get("N.rows", {}).get("value") != str(nrows):
        bad.append("record.tsv's count is not counted again")
    if [rec.get(f"N.kind.{i}", {}).get("value") for i in range(1, len(order) + 1)] != [f"{k}: {kinds[k]}" for k in order]:
        bad.append("record.tsv's kinds are not counted again")
    card_rows = [x for x in claims if x.get("where") == "CARD"]
    last = card_rows[-1]["sentence"] if card_rows else ""
    if f"The card counts {nrows} statements" not in last or kl.split(": ", 1)[1] not in last:
        bad.append("claims.tsv's count row is not the count")
    nwritten = sum(1 for r in spec_rows if not r["quotes_row"])
    sp = lambda k: SPELLED.get(k, "?").lower()
    distinct = len({r["entry"] for r in spec_rows})
    if rec.get("N.entries", {}).get("value") != str(distinct) or f"those this repository holds in {sp(distinct)} entries." not in last:
        bad.append("the count of distinct entries in the record or C8 differs from the paths")
    if "N.entries" not in card_rows[-1]["rests_on"] or "N.entries" not in read("elements.tsv"):
        bad.append("missing entry-count basis")
    want_label = f"{sp(nrows)} of the Secretary's statements: {sp(nrows - nwritten)} at the hearing and {sp(nwritten)} in the written testimony; those this repository holds in {sp(distinct)} entries"
    if c.get("label") != want_label or tmpl.get("count_label") != "{N_SPELLED_LOWER} of the Secretary's statements: {N_HEARING} at the hearing and {N_WRITTEN} in the written testimony; those this repository holds in {N_ENTRIES} entries":
        bad.append("the count's label does not name what it counts, counted from the rows: " + want_label)
    if rec.get("N.at_hearing", {}).get("value") != str(nrows - nwritten) or rec.get("N.written", {}).get("value") != str(nwritten):
        bad.append("record.tsv's rows at the hearing and in the written testimony are not counted again")
    if f"{nrows} statements" not in visible or kl not in visible or norm(c.get("label", "")) not in visible:
        bad.append("the page does not print the count")
    test("count", bad)
    # 6 alike and 13 layout (measured once)
    bc = load("build_card")
    try:
        m = bc.measure(HERE / "figure.html")
    except Exception as e:
        m = None
    bad = []
    allowed = {"clock", "who", "claimed", "number", "label", "kind", "note", "note2"}
    if any(set(r) - allowed for r in rows):
        bad.append("a row carries a style of its own in the spec")
    if re.search(r'class="(?:grid row|left|right|clock|who|claimed|num|label|kind|note)"\s+style=', page):
        bad.append("a row is styled on its own on the page")
    for sel in (".row", ".clock", ".who", ".claimed", ".num", ".label", ".kind", ".note"):
        if len(re.findall(r"(?:^|\})\s*" + re.escape(sel) + r"\{", css)) != 1:
            bad.append(f"not one rule for {sel}")
    if re.search(r"\.row:(nth|first|last)", css): bad.append("a row picked out by its place")
    if not m or m["ALIKE"] != 1 or m["NROWS"] != nrows:
        bad.append("measured in the page, the rows are not drawn alike")
    test("alike", bad)
    # 7 words
    bad = []
    def strings(x):
        return [x] if isinstance(x, str) else [s for v in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else []) for s in strings(v)]
    card_text = " ".join([visible, *strings({k: v for k, v in spec.items() if k not in ("cols", "fonts_dir")})])
    for w in BANNED:
        if re.search(r"\b" + re.escape(w) + r"\w*" if w == "answer" else r"\b" + re.escape(w) + r"\b", card_text, re.I):
            bad.append(f"the card carries the word {w}")
    if "what the record prints" not in " ".join(t for t, _ in spec.get("headline", [])):
        bad.append("the title does not say what the record prints")
    pron = re.compile(r"\b(he|she|him|his|her|hers|himself|herself)\b", re.I)
    sound = [r["said"] for r in spec_rows]
    trec = {x["key"]: x["string"] for x in tsv(HERE / "build" / "text_record.tsv")} if (HERE / "build" / "text_record.tsv").exists() else {}
    sound_quoting = [trec[k] for k in ("T.restricted", "T.huang", "T.tried", "T.tried_more") if k in trec]
    sound_words = {w.lower() for s in sound for w in re.findall(r"[A-Za-z]+", s)}
    def exempt(run):
        low = run.lower()
        return any(low in s.lower() for s in sound + sound_quoting) and all(p.lower() in sound_words for p in pron.findall(run))
    for name in ["LIMITS.md", "README.md", "REPRODUCE.md", "CHECKS.md", "claims.tsv", "sources.tsv", "record.tsv", "elements.tsv", "record/rows_cited.tsv",
                 "build/text_rows.tsv", "build/text_record.tsv", "build/rows_spec.tsv", "build/limits_copied.tsv", "build/LIMITS.template.md",
                 "build/README.template.md", "build/spec.json", "build/card_template.json"]:
        body = read(name)
        if name == "CHECKS.md":   # the check's own output names the planted faults inside quotation marks
            body = re.sub(r"(?m)^(ok|MISSED) .*$", " ", body)
        for s in sound:
            body = body.replace(s, " ")
        body = re.sub(r'"([^"\n]*)"', lambda mo: " " if exempt(mo.group(1)) else mo.group(0), body)
        for x in pron.finditer(body): bad.append(f"{name}: {x.group(0)}")
    test("words", bad)
    # 8 limits
    bad = []
    sec = mk.limits_section(limits)
    items = re.findall(r"(?m)^(\d+)\. (.*)$", sec)
    if [int(n) for n, _ in items] != list(range(1, len(ORDER) + 1)):
        bad.append(f"the items are not numbered 1 to {len(ORDER)}")
    for i, (want, (n, body)) in enumerate(zip(ORDER, items), 1):
        if not body.startswith(want): bad.append(f"item {i} is not the task's item {i}: {body[:40]}")
    blocks = re.split(r"(?m)^(\d+)\. ", sec)
    item = {blocks[k]: blocks[k + 1] for k in range(1, len(blocks) - 1, 2)}
    lc = tsv(HERE / "build" / "limits_copied.tsv")
    parts = re.split(r"(?m)^   - Row (\d+) ", item.get("2", ""))
    under = {parts[k]: parts[k + 1] for k in range(1, len(parts) - 1, 2)}
    for x in lc:
        if x["sentence"] not in mk.limits_item(x["entry"], x["item_of_its_limits"]):
            bad.append(f"not letter for letter in ../{x['entry']}/LIMITS.md item {x['item_of_its_limits']}: {x['sentence'][:50]}")
        if x["card_row"] == "item3":
            if f"   > {x['sentence']}" not in item.get("3", ""): bad.append("item 3 does not carry the cited sentence: " + x["sentence"][:50])
        elif f"> {x['sentence']}" not in under.get(x["card_row"], ""):
            bad.append(f"LIMITS.md does not carry under row {x['card_row']}: {x['sentence'][:50]}")
    by_n = {r["row"]: r for r in spec_rows}
    for n, must in ITEM2_MUST.items():
        r = by_n.get(n, {})
        if n not in under or must not in under[n] or f"`../{r.get('entry')}/LIMITS.md`" not in under[n]:
            bad.append(f"item 2 has not row {n}'s sentence from its entry: {must[:40]}")
    for must in ITEM3_MUST:
        if must not in item.get("3", ""): bad.append("item 3 does not carry: " + must[:50])
    if by_n.get("2", {}).get("entry", "").split("-")[0] != "LH8": bad.append("row 2 is not LH8's")
    if "The card is no count of how often the Secretary was right." not in item.get("1", ""): bad.append("item 1 does not say the card is no count")
    for n, must in ITEM2_ALSO.items():
        if must not in under.get(n, ""): bad.append(f"item 2 has not under row {n}: {must[:40]}")
    for e in LEFT_OUT:
        if not re.search(r"\b" + e + r"\b", item.get("1", "")): bad.append(f"item 1 does not name the entry left out: {e}")
    if "Left out, with why, the other entries of this repository on the same hearing" not in item.get("1", ""): bad.append("item 1 does not say why the other entries are left out")
    lvals = [v["value"] for k, v in rec.items() if k.startswith("L.")]
    for x in lc:
        if x["sentence"] not in lvals: bad.append(f"record.tsv holds no row L.* for the copied sentence: {x['sentence'][:50]}")
    if len(lvals) != len(lc): bad.append("record.tsv's rows L.* are not the sentences of build/limits_copied.tsv")
    hay = "\n".join(v["value"] for v in rec.values()).replace(",", "")
    for mo in re.finditer(r"(?<![\w./-])\$?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d{2}|\d{5,})(?![\w-])", limits):
        plain = mo.group(1).replace(",", "")
        if not re.search(r"(?<![\d.])" + re.escape(plain) + r"(?![\d])", hay): bad.append(f"a number of LIMITS.md in no row of record.tsv: {mo.group(1)}")
    test("limits", bad)
    # 9 oath
    bad = []
    oath = re.compile(r"\b(oath|sworn)\b", re.I)
    r1 = spec_rows[0] if spec_rows else {}
    for k in ("who_line", "said", "number", "label", "kind", "note"):
        if oath.search(r1.get(k, "")): bad.append(f"rows_spec row 1 {k}")
    for x in (rows[0].values() if rows else []):
        if oath.search(str(x)): bad.append("the card's row 1")
    for x in tsv(HERE / "elements.tsv") if (HERE / "elements.tsv").exists() else []:
        if x["element_id"].startswith("row1.") and oath.search(x["text"]): bad.append("elements.tsv " + x["element_id"])
    for k, x in rec.items():
        if k.startswith("R1.") and oath.search(x["value"]): bad.append("record.tsv " + k)
    if not oath.search(rows[1].get("kind", "") if len(rows) > 1 else ""): bad.append("row 2's kind does not say the testimony is sworn")
    test("oath", bad)
    # 10 marks
    bad = []
    colour = lambda sel, prop="color": (re.search(r"(?:^|\})\s*" + re.escape(sel) + r"\{[^}]*?(?<![-\w])" + prop + r":(#[0-9a-f]{6})", css) or [None, None])[1]
    accents = {colour("h1 .accent"), colour(".num"), colour(".cfig .cn")}
    if None in accents or accents & set(GREY) or "#141413" in accents:
        bad.append("the accent colour is missing from the title's second sentence, the numbers or the count")
    for sel in (".who", ".clock", ".kind", ".head"):
        if colour(sel) not in GREY: bad.append(f"{sel} is not grey")
    if colour(".note") != "#141413": bad.append(".note is not in ink")
    for sel in (".claimed", ".label", ".who", ".clock", ".kind", ".note", "body", ".cfig", ".clabel", ".ckinds"):
        if colour(sel) in accents: bad.append(f"the accent colour is on {sel}")
    if re.findall(r'<span class="accent">([^<]*)</span>', page) != [html.escape(spec.get("headline", [["", ""], ["", ""]])[1][0], quote=False)]:
        bad.append("the accent in the title is not its second sentence alone")
    for must in ("accent colour marks what the record prints", "every speaker's name, every time and every kind of record is grey", "the seven rows are drawn alike", "each row's note stands on a line of its own, in ink"):
        if must.lower() not in readme.lower(): bad.append("README.md does not say: " + must)
    test("marks", bad)
    # 11 figure
    el = tsv(HERE / "elements.tsv") if (HERE / "elements.tsv").exists() else []
    bad = [e["element_id"] for e in el if norm(html.unescape(e["text"])) not in visible]
    test("figure", bad)
    # 12 shape
    bad = []
    fig = HERE / "figure.png"
    if fig.exists():
        w, h = struct.unpack(">II", fig.read_bytes()[16:24])
        if w != 3000 or h > 1.25 * w: bad.append(f"{w} by {h}")
        if f"({w} by {h} pixels)" not in readme: bad.append(f"README.md does not give the picture's size, {w} by {h} pixels")
    else:
        bad.append("no figure.png")
    test("shape", bad)
    # 13 layout
    bad = []
    if not m:
        bad.append("the page could not be measured")
    else:
        if m["KL"] != 1: bad.append(f"the kicker runs to {m['KL']} lines")
        if m["AH"] != 1: bad.append("the title's accent sentence does not begin a line of its own")
        if m["BAD"] != 0: bad.append(f"{m['BAD']} boxes overflow or numbers wrap")
        if m["CLAIMED"] > 4 or m["LABEL"] > 4: bad.append(f"a row's claimed text runs to {m['CLAIMED']} lines or its label to {m['LABEL']}")
        if not ("newsreader" in m["FONTS"] and "inter" in m["FONTS"]): bad.append("the fonts did not load")
        nnotes = sum(1 for r in spec_rows if r["note"]) + sum(1 for r in spec_rows if r["note2"])
        if len(re.findall(r'<div class="note">', page)) != nnotes or len(re.findall(r'class="note"', page)) != nnotes or "display:block" not in (re.search(r"(?:^|\})\s*\.note\{([^}]*)\}", css) or [None, ""])[1]:
            bad.append("a note is not a block of its own on the page")
        if m["NOTES"] != nnotes or m["NOTEBAD"] != 0:
            bad.append(f"of {nnotes} notes, {m['NOTES']} drawn, {m['NOTEBAD']} not on a line of their own in ink at the label's size and weight")
        drawn = [x["text"] for x in (tsv(HERE / "elements.tsv") if (HERE / "elements.tsv").exists() else []) if not x["element_id"].startswith("title.")]
        want_nb = [s for x in drawn for s in NB_CHECK.findall(x)]
        got_nb = [html.unescape(s) for s in re.findall(r'<span class="nb"[^>]*>([^<]*)</span>', page)]
        if sorted(got_nb) != sorted(want_nb):
            bad.append("the spans that do not break are not the figures, dates, sums and names of the drawn strings: " + ", ".join(sorted(set(want_nb) ^ set(got_nb)) or ["a count differs"]))
        if not re.search(r"(?:^|\})\s*\.nb\{white-space:nowrap\}", css) or len(re.findall(r"(?:^|\})\s*\.nb\{", css)) != 1:
            bad.append("the spans that do not break have not their one rule, white-space:nowrap")
        if m["NB"] != len(want_nb) or m["NBBAD"] != 0:
            bad.append(f"of {len(want_nb)} spans that must not break, {m['NB']} drawn, {m['NBBAD']} broken over two lines")
    test("layout", bad)
    # 14 text
    bad = []
    trows = [x for x in claims if x.get("where") == "TEXT"]
    if not trows: bad.append("claims.tsv has no TEXT rows")
    if [x["n"] for x in trows] != [f"T{i}" for i in range(1, len(trows) + 1)]: bad.append("the TEXT rows are not numbered T1 on")
    if [x.get("where") for x in claims] != ["CARD"] * len(card_rows) + ["TEXT"] * len(trows): bad.append("claims.tsv: rows that are neither CARD nor TEXT, or out of order")
    values = [v["value"] for v in rec.values()]
    for x in trows:
        ws = [w.strip() for w in x["texts"].split(";")]
        if not ws or any(w not in ("claim", "medium", "long") for w in ws): bad.append(f"{x['n']}: the texts column is not claim, medium or long: {x['texts']}")
        toks = [t.strip() for t in x["rests_on"].split(";") if t.strip()]
        if not toks: bad.append(f"{x['n']}: rests on nothing")
        for t in toks:
            if t not in rec and not t.startswith("sources.tsv"): bad.append(f"{x['n']}: rests on {t}, not a row of record.tsv")
        if x["sentence"].count('"') % 2: bad.append(f"{x['n']}: an odd number of quotation marks")
        for run in re.findall(r'"([^"]+)"', x["sentence"]):
            if not any(run in v for v in values): bad.append(f"{x['n']}: the quoted run is in no row of record.tsv: {run[:50]}")
    for x in tsv(HERE / "build" / "text_record.tsv"):
        if rec.get(x["key"], {}).get("value") != x["string"]: bad.append(f"record.tsv {x['key']} is not the string of build/text_record.tsv")
        if x["entry"]:
            if not x["key"].startswith("T.") or not mk.stands(x["entry"], f"{x['file']} {x['row']}", x["string"]):
                bad.append(f"{x['key']}: not letter for letter in ../{x['entry']}/{x['file']} row {x['row']}: {x['string'][:50]}")
        elif not (x["key"].startswith("W.") and x["string"].startswith('"') and x["string"].endswith('"') and x["string"].count('"') == 2):
            bad.append(f"{x['key']}: the texts' own words are not one run inside quotation marks")
    nodoc = sum(1 for r in spec_rows if r["kind"].startswith("no document"))
    if rec.get("N.with_document", {}).get("value") != str(len(spec_rows) - nodoc) or rec.get("N.without_document", {}).get("value") != str(nodoc):
        bad.append("record.tsv's rows with and without a document are not counted again")
    if "## The text posted with the card" not in limits: bad.append("LIMITS.md has no section on the text posted with the card")
    if "TEXT rows: none yet" in readme or "TEXT rows" not in readme: bad.append("README.md does not list the TEXT rows")
    test("text", bad)
    # 15 manifest
    bad = []
    mf = HERE / "MANIFEST.sha256"
    if mf.exists():
        listed = {}
        for line in mf.read_text().splitlines():
            s, _, name = line.partition("  ")
            listed[name] = s
        for q in sorted(HERE.rglob("*")):
            rel = q.relative_to(HERE).as_posix()
            if q.is_file() and not rel.startswith("MANIFEST") and "__pycache__" not in rel:
                if listed.get(rel) != sha(q): bad.append(rel)
        bad += [name for name in listed if not (HERE / name).exists()]
    else:
        bad.append("no MANIFEST.sha256")
    test("manifest", bad)
    k = sum(1 for v in faults.values() if v)
    print(f"check: {'PASS' if not k else 'FAIL'} ({len(faults)} tests, {k} faults)")
    return 1 if k else 0


if __name__ == "__main__":
    sys.exit(main())
