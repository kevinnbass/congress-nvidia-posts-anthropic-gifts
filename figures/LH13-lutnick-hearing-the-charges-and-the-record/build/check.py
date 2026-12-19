#!/usr/bin/env python3
"""Check this entry: `python3 -I -B build/check.py` prints one line a test and ends "check: PASS" or "check: FAIL".

The cited entries are read by their paths beside this entry (../<entry>/<file>): from this entry's parent folder, or from
the folder named in the environment variable REPO_FIGURES when it is set.

 1 inputs    sources.tsv names one row per cited entry, each cited by its path and not held, its folder present beside
             this entry; the entry holds no copy of a cited entry's quotes.tsv or claims.tsv (record/ holds rows_cited.tsv
             alone); the build inputs are present
 2 commits   each cited entry's commit is 40 hex digits and is the same in build/rows_spec.tsv, record/rows_cited.tsv and
             sources.tsv (column commit and the address)
 3 copied    rows 2, 4 and 5 each carry a note copied from the named item of their own entry's LIMITS.md;
             every copied string (the words claimed, the number, the label, the note) stands letter for letter in the named
             row of the cited entry's file (elements.tsv, or the named item of its LIMITS.md), read as the line lies in the
             file or as csv's own quoting reads it; the quotation marks drawn only where rows_spec says so; the clock is the
             hours and minutes of the quotes row's turn start, or of its caption start only where it gives no turn start;
             the quotes row and every claims row named stand in the cited files; the card, record.tsv and
             record/rows_cited.tsv carry the same strings
 4 order     the rows are numbered 1 to N and stand in the order of the hearing's clock, on the card as in the tables
 5 count     the number of rows, of distinct senators and the rows by kind of record are counted again; the title's
             number word, the count on the card, record.tsv and claims.tsv carry them; the count's label begins with the
             selection ("seven of the hearing's charges: those this repository has checked")
 6 alike     the rows are drawn alike: no row carries a style of its own in the spec or on the page; one rule for each
             kind of cell; measured in the page, every row has the same classes, sizes, weights and colours
 7 words     none of the words this card may not carry on the title or the card; the title says "what the record prints";
             no third-person pronoun for a named person in the entry's own text files and templates (build/text_rows.tsv,
             build/text_record.tsv and the templates among them): a run inside quotation marks is set aside only where a
             page prints it (a row of record.tsv that is not the texts' own words, W.*) and lines copied from a cited
             LIMITS.md are set aside; the texts' own words (rows W.*) hold no such pronoun at all;
             none of three words the repository keeps out, in any file
 8 limits    LIMITS.md's "What cuts against the card" holds the seven items in the task's order; every sentence given as
             copied from a cited entry stands letter for letter in that entry's LIMITS.md, in the item named, and in this
             LIMITS.md under the row it is given for, and is a row L.* of record.tsv; every row of the card has its
             sentences; LH4's items 2 and 7 and LH11's item 8 (the two forms and dates of the release, and the 3 days by
             the PDF's date) are among them
 9 same      rows 2 and 4 rest on the same rule and the same sentence: rows R.header and R.compliance of the two cited
             entries' record.tsv are the same, read from the same file; record.tsv SAME.rule says so; row 4 carries the
             fixed words "the same rule as at" with row 2's clock as the card prints it, and README.md lists them
10 marks     the accent colour is on the title's second sentence, the numbers with their rule and the count's figures
             only; names, times, kinds and row 4's fixed words are grey; the notes are in ink; README.md says each mark
11 figure    every text of elements.tsv is read back from figure.html
12 shape     figure.png is 3000 px wide and at most 1.25 times as tall; README.md gives its size as the PNG's header reads it
13 layout    figure.html opened in headless Google Chrome at the card's width, measured in the page: the kicker stands on
             one line; the title's accent sentence begins a line of its own; no box overflows and every number stands on
             one line; the claimed text and the label of each row take at most four lines; both fonts loaded; every
             note stands on a line of its own under its row's kind, at the head of the cell, in the label's colour and
             at the label's size and weight or larger
14 paths     no file of the entry names a folder of the machine it was made on
15 cspan     no text file names the other broadcaster of the hearing
16 text      the TEXT rows of claims.tsv: numbered T1 on, each naming which of the three texts (claim, medium, long) carry
             it and resting on rows of record.tsv (or on sources.tsv); every row T.* stands letter for letter in the named
             row of the cited entry's file; every run inside quotation marks in a TEXT row stands in a row of record.tsv
             (a cited string, or the texts' own words, rows W.*); LIMITS.md has its section "The text posted with the
             card" and README.md lists the TEXT rows
17 manifest  MANIFEST.sha256 names every file and each sum is right
"""
import csv, hashlib, html, importlib.util, json, os, re, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
BANNED = ["debunked", "false", "lie", "lies", "refuted", "fact check", "wrong", "misled", "verif" + "ied", "aud" + "it", "every charge", "all the charges", "answer", "reply"]
KEPT_OUT = ["verif" + "ied", "audi" + "ted", "book" + "marks"]
BROADCASTER = re.compile("C-" + "SPAN", re.I)
GREY = ("#4a4843", "#77736a")
ORDER = ["How the rows were chosen.", "The card is no tally of who is right.", "Rows 2 and 4 rest on the same rule",
         "Row 5's number is the Secretary's sworn testimony, not a document.", "Each number and label is the cited entry's own",
         "A model read the sound in the cited entries; no person has listened.", "Nothing here says why a senator said something"]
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


def text_files():
    return [p for p in sorted(HERE.rglob("*")) if p.is_file() and p.suffix in (".md", ".tsv", ".py", ".json", ".html", ".txt", ".sha256") and "__pycache__" not in p.parts]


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
    visible = norm(html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page, flags=re.S)))
    css = (re.search(r"<style>(.*?)</style>", page, re.S) or [None, ""])[1] if "<style>" in page else ""
    limits, readme = read("LIMITS.md"), read("README.md")
    claims = tsv(HERE / "claims.tsv") if (HERE / "claims.tsv").exists() else []
    # 1 inputs
    bad = []
    if [s["path_beside_this_entry"] for s in src] != [f"../{r['entry']}" for r in spec_rows]:
        bad.append("sources.tsv is not one row per cited entry, in the rows' order")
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
        def at(el, s, what):
            if not s or not mk.holds(mk.row_texts(e, "elements.tsv", el), s):
                bad.append(f"row {n}: the {what} does not stand in ../{e}/elements.tsv row {el}: {s[:40]}")
        at(r["claimed_element"], r["claimed"], "words claimed")
        at(r["number_element"], r["number"], "number")
        at(r["label_element"], r["label"], "label")
        if r["note"]:
            f, place = mk.note_place(r)
            if f == "LIMITS.md":
                if r["note"] not in mk.limits_item(e, place): bad.append(f"row {n}: the note does not stand in ../{e}/LIMITS.md item {place}")
            else:
                at(place, r["note"], "note")
        printed = f'"{r["claimed"]}"' if r["marks_drawn"] == "yes" else r["claimed"]
        if r["marks_drawn"] == "yes" and r["claimed"].startswith('"'):
            bad.append(f"row {n}: marks drawn around a run that holds them")
        q = [x for x in tsv(mk.cited(e, "quotes.tsv"))] if mk.cited(e, "quotes.tsv").exists() else []
        qr = next((x for x in q if x.get("id") == r["quotes_row"]), None)
        if not qr:
            bad.append(f"row {n}: no row {r['quotes_row']} in ../{e}/quotes.tsv")
        else:
            col = "turn_start" if qr.get("turn_start") else "caption_start"
            want = qr.get(col, "")[:5]
            if r["clock_column"] != col or not re.fullmatch(r"\d\d:\d\d", want):
                bad.append(f"row {n}: the clock is not read from the turn start, or from the caption start where no turn start is given")
            c = cit[i] if i < len(cit) else {}
            if c.get("clock") != want or (rows[i].get("clock") if i < len(rows) else None) != want:
                bad.append(f"row {n}: the clock printed is not {want}, from ../{e}/quotes.tsv {r['quotes_row']} {col}")
        cl = {x["n"] for x in tsv(mk.cited(e, "claims.tsv"))} if mk.cited(e, "claims.tsv").exists() else set()
        for cid in [x.strip() for x in r["claims_rows"].split(";")]:
            if cid not in cl: bad.append(f"row {n}: no claims row {cid} in ../{e}/claims.tsv")
        c = cit[i] if i < len(cit) else {}
        for k_c, k_s in (("claimed_as_copied", "claimed"), ("number", "number"), ("label", "label"), ("note", "note"), ("entry", "entry"), ("claimed_row", "claimed_element"), ("number_row", "number_element"), ("label_row", "label_element"), ("quotes_row", "quotes_row"), ("claims_rows", "claims_rows")):
            if c.get(k_c) != r[k_s]: bad.append(f"rows_cited.tsv row {n}: {k_c} is not the cited string")
        if c.get("claimed_as_printed") != printed: bad.append(f"rows_cited.tsv row {n}: the words as printed are not the copied run")
        if i < len(rows):
            d = rows[i]
            if (d.get("claimed"), d.get("number"), d.get("label"), d.get("note", ""), d.get("who"), d.get("kind")) != (printed, r["number"], r["label"], r["note"], r["who_line"], r["kind"]):
                bad.append(f"the card's row {n} is not the cited strings")
        for k, v in ((f"R{n}.claimed", r["claimed"]), (f"R{n}.number", r["number"]), (f"R{n}.label", r["label"])):
            if rec.get(k, {}).get("value") != v: bad.append(f"record.tsv {k} is not the cited string")
    for n in ("2", "4", "5"):
        r = next((x for x in spec_rows if x["row"] == n), {})
        if not r.get("note") or not r.get("note_where", "").startswith("LIMITS.md"):
            bad.append(f"row {n} carries no note copied from its own entry's LIMITS.md")
    test("copied", bad)
    # 4 order
    bad = []
    if [r["row"] for r in spec_rows] != [str(i) for i in range(1, len(spec_rows) + 1)]:
        bad.append("the rows are not numbered 1 to N")
    clocks = [r.get("clock", "") for r in rows]
    if clocks != sorted(clocks) or len(set(clocks)) != len(clocks):
        bad.append("the rows are not in the order of the hearing's clock: " + ", ".join(clocks))
    if [c["clock"] for c in cit] != clocks:
        bad.append("the card's order is not the order of rows_cited.tsv")
    test("order", bad)
    # 5 count
    bad = []
    nrows = len(spec_rows)
    sens = []
    for r in spec_rows:
        s = mk.senator(r["who_line"])
        if s not in sens: sens.append(s)
    kinds = {}
    for r in spec_rows: kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    order = sorted(kinds, key=lambda k: (-kinds[k], [r["kind"] for r in spec_rows].index(k)))
    kl = "by kind of record: " + " · ".join(f"{k} {kinds[k]}" for k in order)
    c = spec.get("count", {})
    if c.get("charges") != str(nrows) or c.get("senators") != str(len(sens)) or c.get("kinds_line") != kl:
        bad.append(f"the count on the card is not {nrows} charges, {len(sens)} senators, {kl}")
    if not spec.get("headline") or not spec["headline"][0][0].startswith(SPELLED.get(nrows, "?") + " charges"):
        bad.append("the title's number word is not the number of rows")
    if rec.get("N.rows", {}).get("value") != str(nrows) or rec.get("N.senators", {}).get("value") != str(len(sens)):
        bad.append("record.tsv's counts are not counted again")
    if [rec.get(f"N.kind.{i}", {}).get("value") for i in range(1, len(order) + 1)] != [f"{k}: {kinds[k]}" for k in order]:
        bad.append("record.tsv's kinds are not counted again")
    card_rows = [x for x in claims if x.get("where") == "CARD"]
    last = card_rows[-1]["sentence"] if card_rows else ""
    if f"{nrows} charges, put by {len(sens)} senators" not in last or kl.split(": ", 1)[1] not in last:
        bad.append("claims.tsv's count row is not the count")
    sel = f"{SPELLED.get(nrows, '?').lower()} of the hearing's charges: those this repository has checked"
    if not c.get("label", "").startswith(sel) or not spec.get("count_label", "").startswith(sel):
        bad.append("the count's label does not begin with the selection: " + sel)
    if f"{nrows} charges · {len(sens)} senators" not in visible or kl not in visible:
        bad.append("the page does not print the count")
    test("count", bad)
    # 6 alike and 13 layout (measured once)
    bc = load("build_card")
    try:
        m = bc.measure(HERE / "figure.html")
    except Exception as e:
        m = None
    bad = []
    allowed = {"clock", "who", "claimed", "number", "label", "kind", "same", "note"}
    if any(set(r) - allowed for r in rows):
        bad.append("a row carries a style of its own in the spec")
    if re.search(r'class="(?:grid row|left|right|clock|who|claimed|num|label|kind|same|note)"\s+style=', page):
        bad.append("a row is styled on its own on the page")
    for sel in (".row", ".clock", ".who", ".claimed", ".num", ".label", ".kind", ".same", ".note"):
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
        if re.search(r"\b" + re.escape(w) + r"\w*" if w in ("aud" + "it", "answer") else r"\b" + re.escape(w) + r"\b", card_text, re.I):
            bad.append(f"the card carries the word {w}")
    if "what the record prints" not in " ".join(t for t, _ in spec.get("headline", [])):
        bad.append("the title does not say what the record prints")
    pron = re.compile(r"\b(he|she|him|his|her|hers|himself|herself)\b", re.I)
    page_words = [v["value"] for k, v in rec.items() if not k.startswith("W.")] + [x["sentence"] for x in tsv(HERE / "build" / "limits_copied.tsv")]
    def unquote(m_):
        return " " if any(m_.group(1) in v for v in page_words) else m_.group(0)
    for name in ["LIMITS.md", "README.md", "REPRODUCE.md", "CHECKS.md", "claims.tsv", "sources.tsv", "record.tsv", "elements.tsv", "record/rows_cited.tsv",
                 "build/text_rows.tsv", "build/text_record.tsv", "build/rows_spec.tsv", "build/limits_copied.tsv", "build/README.template.md", "build/LIMITS.template.md", "build/card_template.json"]:
        body = "\n".join(l for l in read(name).splitlines() if not l.lstrip().startswith(">"))
        if name == "build/limits_copied.tsv":
            body = "\n".join("\t".join(l.split("\t")[:3]) for l in body.splitlines())
        body = re.sub(r'"([^"\n]*)"', unquote, body)
        for x in pron.finditer(body): bad.append(f"{name}: {x.group(0)} in ...{body[max(0, x.start() - 30):x.end() + 10]}...")
    for k, v in rec.items():
        if k.startswith("W.") and pron.search(v["value"]): bad.append(f"record.tsv {k}: the texts' words hold a pronoun")
    for q in text_files():
        rel = q.relative_to(HERE).as_posix()
        if rel in ("build/check.py", "build/planted_faults.py"): continue
        body = q.read_text(encoding="utf-8", errors="replace").lower()
        for wd in KEPT_OUT:
            if re.search(r"\b" + wd + r"\b", body): bad.append(f"{rel}: {wd}")
    test("words", bad)
    # 8 limits
    bad = []
    sec = mk.limits_section(limits)
    items = re.findall(r"(?m)^(\d+)\. (.*)$", sec)
    if [int(n) for n, _ in items] != list(range(1, len(ORDER) + 1)):
        bad.append(f"the items are not numbered 1 to {len(ORDER)}")
    for i, (want, (n, body)) in enumerate(zip(ORDER, items), 1):
        if not body.startswith(want): bad.append(f"item {i} is not the task's item {i}: {body[:40]}")
    lc = tsv(HERE / "build" / "limits_copied.tsv")
    parts = re.split(r"(?m)^   - Row (\d+) ", sec)
    under = {parts[k]: parts[k + 1] for k in range(1, len(parts) - 1, 2)}
    for x in lc:
        if x["sentence"] not in mk.limits_item(x["entry"], x["item_of_its_limits"]):
            bad.append(f"not letter for letter in ../{x['entry']}/LIMITS.md item {x['item_of_its_limits']}: {x['sentence'][:50]}")
        if x["card_row"] == "item4":
            if f"   > {x['sentence']}" not in sec: bad.append("item 4 does not carry the cited limit")
        elif f"> {x['sentence']}" not in under.get(x["card_row"], ""):
            bad.append(f"LIMITS.md does not carry under row {x['card_row']}: {x['sentence'][:50]}")
    for r in spec_rows:
        if r["row"] not in under or not any(x["card_row"] == r["row"] for x in lc) or f"`../{r['entry']}/LIMITS.md`" not in under.get(r["row"], ""):
            bad.append(f"item 2 has no sentence for row {r['row']} from its entry")
    if "they are not every charge of the hearing" not in limits: bad.append("item 1 does not say the rows are not every charge")
    lvals = [v["value"] for k, v in rec.items() if k.startswith("L.")]
    for x in lc:
        if lvals.count(x["sentence"]) < 1: bad.append(f"record.tsv holds no row L.* for the copied sentence: {x['sentence'][:50]}")
    if len(lvals) != len(lc): bad.append("record.tsv's rows L.* are not the sentences of build/limits_copied.tsv")
    for e_, it_, head in (("LH4-lutnick-hearing-the-accomplice-charge", "2", "The senator's sentence closes a turn about Megaspeed"),
                          ("LH4-lutnick-hearing-the-accomplice-charge", "7", "The charge is for inventory and purchase obligations"),
                          ("LH11-lutnick-hearing-the-plain-language", "8", "The release exists in two forms with two dates."),
                          ("LH11-lutnick-hearing-the-plain-language", "8", "by the PDF's date the release came 3 days before the compliance date")):
        if not any(x["entry"] == e_ and x["item_of_its_limits"] == it_ and head in x["sentence"] for x in lc):
            bad.append(f"LIMITS.md does not carry ../{e_}/LIMITS.md item {it_}: {head}")
    test("limits", bad)
    # 9 same
    bad = []
    a, b = mk.tsv(mk.cited("LH6-lutnick-hearing-kennedys-rule", "record.tsv")), mk.tsv(mk.cited("LH11-lutnick-hearing-the-plain-language", "record.tsv"))
    A = {x["key"]: (x["value"], x.get("read_from_sha256")) for x in a}; B = {x["key"]: (x["value"], x.get("read_from_sha256")) for x in b}
    if not all(k in A and A.get(k) == B.get(k) for k in ("R.header", "R.compliance")) or rec.get("SAME.rule", {}).get("value") != "yes":
        bad.append("rows 2 and 4 do not rest on the same rule and sentence")
    if [r["entry"][:4] for r in spec_rows][1:4:2] != ["LH11", "LH6-"]:
        bad.append("rows 2 and 4 are not LH11 and LH6")
    tmpl = json.loads(read("build/card_template.json") or "{}").get("same_rule", "")
    want = tmpl.replace("{CLOCK}", rows[1].get("clock", "?")) if len(rows) > 3 and tmpl.startswith("the same rule as at ") else None
    el_same = [e for e in (tsv(HERE / "elements.tsv") if (HERE / "elements.tsv").exists() else []) if e["element_id"].endswith(".same")]
    if not want or rows[3].get("same") != want or [e["element_id"] for e in el_same] != ["row4.same"] or el_same[0]["text"] != want:
        bad.append(f"row 4 does not carry the fixed words with row 2's clock: {want}")
    elif want not in readme or "Fixed wording of this entry" not in readme:
        bad.append("README.md does not list row 4's fixed words with the fixed wording")
    if any(r.get("same") for i, r in enumerate(rows) if i != 3): bad.append("a row other than row 4 carries the fixed words")
    test("same", bad)
    # 10 marks
    bad = []
    colour = lambda sel, prop="color": (re.search(r"(?:^|\})\s*" + re.escape(sel) + r"\{[^}]*?(?<![-\w])" + prop + r":(#[0-9a-f]{6})", css) or [None, None])[1]
    accents = {colour("h1 .accent"), colour(".num"), colour(".cfig .cn")}
    if None in accents or accents & set(GREY) or "#141413" in accents:
        bad.append("the accent colour is missing from the title's second sentence, the numbers or the count")
    for sel in (".who", ".clock", ".kind", ".same", ".head"):
        if colour(sel) not in GREY: bad.append(f"{sel} is not grey")
    if colour(".note") != "#141413" or colour(".label") != "#141413": bad.append(".note is not in ink, the label's colour")
    for sel in (".claimed", ".label", ".who", ".clock", ".kind", ".same", ".note", "body", ".cfig"):
        if colour(sel) in accents: bad.append(f"the accent colour is on {sel}")
    if re.findall(r'<span class="accent">([^<]*)</span>', page) != [html.escape(spec.get("headline", [["", ""], ["", ""]])[1][0], quote=False)]:
        bad.append("the accent in the title is not its second sentence alone")
    for must in ("accent colour marks what the record prints", "every speaker's name, every time and every kind of record is grey", "the seven rows are drawn alike", "stand on a line of their own under the row's label and kind, in ink, at the label's size and weight"):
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
        nn = sum(1 for r in rows if r.get("note"))
        if m["NOTE"] != 1 or m["NNOTES"] != nn: bad.append(f"a note does not stand on a line of its own, in ink, at the label's size and weight ({m['NNOTES']} of {nn} notes drawn)")
    test("layout", bad)
    # 14 paths
    bad = []
    for q in text_files():
        rel = q.relative_to(HERE).as_posix()
        if rel == "build/check.py": continue
        if re.search(r"(?<![\w.])/(mnt|home|tmp|Users)/", q.read_text(encoding="utf-8", errors="replace")): bad.append(rel)
    test("paths", bad)
    # 15 cspan
    bad = []
    for q in text_files():
        rel = q.relative_to(HERE).as_posix()
        if rel in ("build/check.py", "build/planted_faults.py"): continue
        if BROADCASTER.search(q.read_text(encoding="utf-8", errors="replace")): bad.append("names the broadcaster: " + rel)
    test("cspan", bad)
    # 16 text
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
            found = (x["string"] in mk.limits_item(x["entry"], x["row"])) if x["file"] == "LIMITS.md" else mk.holds(mk.row_texts(x["entry"], x["file"], x["row"]), x["string"])
            if not x["key"].startswith("T.") or not found:
                bad.append(f"{x['key']}: not letter for letter in ../{x['entry']}/{x['file']} row {x['row']}: {x['string'][:50]}")
        elif not (x["key"].startswith("W.") and x["string"].startswith('"') and x["string"].endswith('"') and x["string"].count('"') == 2):
            bad.append(f"{x['key']}: the texts' own words are not one run inside quotation marks")
    if "## The text posted with the card" not in limits: bad.append("LIMITS.md has no section on the text posted with the card")
    if "TEXT rows: none yet" in readme or "TEXT rows" not in readme: bad.append("README.md does not list the TEXT rows")
    test("text", bad)
    # 17 manifest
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
