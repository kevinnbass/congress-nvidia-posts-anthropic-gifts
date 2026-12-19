#!/usr/bin/env python3
"""Make this entry's tables from build/rows_spec.tsv, build/limits_copied.tsv and the cited entries of this repository,
read by their paths beside this entry (../<entry>/<file>):

    python3 -I -B build/make_record.py

The folder of the cited entries is the environment variable REPO_FIGURES when it is set, and this entry's parent folder
when it is not (in the published tree the cited entries stand beside this one). Writes record/rows_cited.tsv (one row a
row of the card: the cited entry, its commit, the clock read from its quotes.tsv, the file and row id of each copied
string and the strings themselves), sources.tsv (one row per cited entry, cited by its path, not held), record.tsv,
build/spec.json (the card's words from build/card_template.json, filled), elements.tsv, claims.tsv and LIMITS.md (from
build/LIMITS.template.md); the TEXT rows of claims.tsv and the record rows they rest on come from build/text_rows.tsv
and build/text_record.tsv. Nothing is checked here: build/check.py checks.

A place in build/rows_spec.tsv ("said_where", "number_where", "label_where", "note_where") is a file of the cited entry
and a row id ("quotes.tsv L1", "elements.tsv big.label", "claims.tsv T2"), or "LIMITS.md <item>" for an item of the cited
entry's "What cuts against the card".
"""
import csv, json, os, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
REPO_ADDR = "github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts"
SPELLED = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten", 11: "Eleven", 12: "Twelve"}


def figures_dir():
    """The folder that holds the cited entries: REPO_FIGURES if set, else this entry's parent folder."""
    return Path(os.environ["REPO_FIGURES"]) if os.environ.get("REPO_FIGURES") else HERE.parent


def tsv(path):
    return list(csv.DictReader(Path(path).open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))


def spec_rows():
    return tsv(HERE / "build" / "rows_spec.tsv")


def short(entry):
    return entry.split("-", 1)[0]


def cited(entry, name):
    """A file of a cited entry, by its path beside this entry."""
    return figures_dir() / entry / name


def row_texts(entry, name, row_id):
    """The texts of one row of a cited table, found by its first cell: the line as it lies in the file, and each cell as
    csv's own quoting reads it (some entries write their tables with quoting, some without). [] if no row has that id."""
    out = []
    p = cited(entry, name)
    if not p.exists():
        return out
    for line in p.read_text(encoding="utf-8").splitlines():
        first = line.split("\t", 1)[0]
        dec = next(csv.reader([line], delimiter="\t"), [""])
        if first == row_id or (dec and dec[0] == row_id):
            out.append(line)
            out.extend(dec)
    return out


def limits_section(text):
    return text.split("## What cuts against the card", 1)[1].split("\n## ", 1)[0] if "## What cuts against the card" in text else ""


def limits_item(entry, item):
    """The text of one item of a cited entry's LIMITS.md, "What cuts against the card": item "first" is the paragraph
    before item 1; a number is that item, with its continuation lines."""
    p = cited(entry, "LIMITS.md")
    if not p.exists():
        return ""
    sec = limits_section(p.read_text(encoding="utf-8"))
    parts = re.split(r"(?m)^(\d+)\. ", sec)
    if item == "first":
        return parts[0].strip()
    for i in range(1, len(parts) - 1, 2):
        if parts[i] == str(item):
            return parts[i + 1].strip()
    return ""


def holds(texts, s):
    return any(s in t for t in texts)


def place(where):
    """("quotes.tsv", "L1") from "quotes.tsv L1"; ("LIMITS.md", "4") from "LIMITS.md 4"."""
    f, _, rid = where.partition(" ")
    return f, rid


def stands(entry, where, s):
    """Whether the string s stands letter for letter at the named place of the cited entry."""
    f, rid = place(where)
    if not s or not f:
        return False
    if f == "LIMITS.md":
        return s in limits_item(entry, rid)
    return holds(row_texts(entry, f, rid), s)


def clock(entry, qrow, column):
    if column == "none" or not qrow:
        return ""
    for r in tsv(cited(entry, "quotes.tsv")) if cited(entry, "quotes.tsv").exists() else []:
        if r.get("id") == qrow:
            v = r.get(column, "") or ""
            return v[:5] if re.fullmatch(r"\d\d:\d\d:\d\d", v) else ""
    return ""


def kinds_in_order(rows, order):
    """The kinds of record in the order build/card_template.json gives (kinds_order), each with its count of rows."""
    counts = {}
    for r in rows:
        counts[r["kind"]] = counts.get(r["kind"], 0) + 1
    return [k for k in order if k in counts], counts


def printed_said(r):
    return f'"{r["said"]}"'


def where_words(entry, where):
    f, rid = place(where)
    return f"../{entry}/LIMITS.md, item {rid} of \"What cuts against the card\"" if f == "LIMITS.md" else f"../{entry}/{f}, row {rid}"


def count_label(template, cit):
    """The count's label, its number words counted from the rows: all, those said at the hearing (a quotes row) and those
    of the written testimony (no quotes row)."""
    written = sum(1 for r in cit if not r["quotes_row"])
    return (template.replace("{N_SPELLED_LOWER}", SPELLED[len(cit)].lower()).replace("{N_HEARING}", SPELLED[len(cit) - written].lower())
            .replace("{N_WRITTEN}", SPELLED[written].lower())
            .replace("{N_ENTRIES}", SPELLED[len(entries_in_order(cit))].lower()))


def entries_in_order(rows):
    seen = []
    for r in rows:
        if r["entry"] not in seen:
            seen.append(r["entry"])
    return seen


def write_tsv(path, head, rows):
    Path(path).write_text("\t".join(head) + "\n" + "".join("\t".join(str(x) for x in r) + "\n" for r in rows), encoding="utf-8")


def main():
    rows = spec_rows()
    t = json.loads((HERE / "build" / "card_template.json").read_text(encoding="utf-8"))
    # record/rows_cited.tsv
    head = ["row", "entry", "commit", "clock", "clock_from", "who_line", "quotes_file", "quotes_row", "claims_file", "claims_rows",
            "said_place", "said_as_copied", "said_as_printed", "number_place", "number", "label_place", "label", "kind", "note_place", "note", "note2_place", "note2"]
    out = []
    for r in rows:
        cf = f"quotes.tsv {r['quotes_row']} {r['clock_column']}" if r["quotes_row"] else "none: written testimony, no clock"
        out.append([r["row"], r["entry"], r["commit"], clock(r["entry"], r["quotes_row"], r["clock_column"]), cf, r["who_line"],
                    "quotes.tsv" if r["quotes_row"] else "", r["quotes_row"], "claims.tsv", r["claims_rows"], r["said_where"], r["said"], printed_said(r),
                    r["number_where"], r["number"], r["label_where"], r["label"], r["kind"], r["note_where"], r["note"], r["note2_where"], r["note2"]])
    (HERE / "record").mkdir(exist_ok=True)
    write_tsv(HERE / "record" / "rows_cited.tsv", head, out)
    cit = tsv(HERE / "record" / "rows_cited.tsv")
    # sources.tsv: one row per cited entry, cited by its path, not held
    src = []
    ents = entries_in_order(cit)
    for i, e in enumerate(ents, 1):
        com = next(r["commit"] for r in cit if r["entry"] == e)
        nums = [r["row"] for r in cit if r["entry"] == e]
        which = ("row " + nums[0]) if len(nums) == 1 else ("rows " + " and ".join(nums))
        src.append([f"S{i}", f"The published entry {e} of this repository, read at commit {com}: its elements.tsv, quotes.tsv, claims.tsv and LIMITS.md, for {which} of the card; cited by its path, not held here; its quotes.tsv and claims.tsv are not held a second time",
                    f"{REPO_ADDR}/tree/{com}/figures/{e}", com, "not held here: cited by its path", f"../{e}"])
    write_tsv(HERE / "sources.tsv", ["source_id", "what", "public_address", "commit", "sha256_of_the_saved_copy_read", "path_beside_this_entry"], src)
    # record.tsv
    rec = []
    for r in cit:
        e, n = r["entry"], r["row"]
        if r["clock"]:
            rec.append([f"R{n}.clock", r["clock"], f"../{e}/quotes.tsv, row {r['quotes_row']}, column {r['clock_from'].split()[-1]} (hours and minutes of the webcast's clock)", e])
        else:
            rec.append([f"R{n}.clock", "", "none: the words are from the Secretary's written testimony, not said at the hearing", e])
        rec.append([f"R{n}.who", r["who_line"], "this entry's own words (build/rows_spec.tsv)" + ("; a run of " + where_words(e, "elements.tsv foot.bold") if n == "1" else ""), e])
        rec.append([f"R{n}.said", r["said_as_copied"], where_words(e, r["said_place"]) + "; the quotation marks drawn around the run", e])
        rec.append([f"R{n}.number", r["number"], where_words(e, r["number_place"]), e])
        rec.append([f"R{n}.label", r["label"], where_words(e, r["label_place"]), e])
        rec.append([f"R{n}.kind", r["kind"], "this entry's own words for the kind of record the cited entry's number rests on", e])
        if r["note"]:
            rec.append([f"R{n}.note", r["note"], where_words(e, r["note_place"]), e])
        if r["note2"]:
            rec.append([f"R{n}.note2", r["note2"], where_words(e, r["note2_place"]) + " (the sentence up to its colon)", e])
    order, counts = kinds_in_order(cit, t["kinds_order"])
    rec.append(["N.entries", str(len(ents)), "distinct entry paths in record/rows_cited.tsv, where rows 5 and 6 share LH7", ""])
    rec.append(["N.rows", str(len(cit)), "the rows of record/rows_cited.tsv", ""])
    for k in order:
        rec.append([f"N.kind.{order.index(k) + 1}", f"{k}: {counts[k]}", "rows of record/rows_cited.tsv by column kind (in the order of build/card_template.json, kinds_order)", ""])
    nodoc = sum(1 for r in cit if r["kind"].startswith("no document"))
    rec.append(["N.with_document", str(len(cit) - nodoc), "rows of record/rows_cited.tsv whose kind names a document (every kind but one beginning \"no document\")", ""])
    rec.append(["N.without_document", str(nodoc), "rows of record/rows_cited.tsv whose kind begins \"no document\"", ""])
    nwritten = sum(1 for r in cit if not r["quotes_row"])
    rec.append(["N.at_hearing", str(len(cit) - nwritten), "rows of record/rows_cited.tsv with a quotes row of the hearing (said at the hearing, with the webcast's clock)", ""])
    rec.append(["N.written", str(nwritten), "rows of record/rows_cited.tsv with no quotes row (the Secretary's written testimony, no clock)", ""])
    # the rows the TEXT rows of claims.tsv rest on: strings copied from the cited entries (T.*) and the texts' own words (W.*)
    for x in tsv(HERE / "build" / "text_record.tsv"):
        if x["entry"]:
            rec.append([x["key"], x["string"], f"../{x['entry']}/{x['file']}, " + (f"item {x['row']} of \"What cuts against the card\"" if x["file"] == "LIMITS.md" else f"row {x['row']}") + " (copied letter for letter)", x["entry"]])
        else:
            rec.append([x["key"], x["string"], f"the texts posted with the card ({x['row']}): their own words", ""])
    # the sentences LIMITS.md copies from the cited entries' LIMITS.md (build/limits_copied.tsv), held here as rows L.*,
    # so that every number they bring stands in record.tsv beside the entry it was copied from
    seen = {}
    for x in tsv(HERE / "build" / "limits_copied.tsv"):
        k = f"L.{x['card_row']}.{x['item_of_its_limits']}"
        seen[k] = seen.get(k, 0) + 1
        key = k if seen[k] == 1 else f"{k}.{seen[k]}"
        under = "item 3" if x["card_row"] == "item3" else f"item 2, under row {x['card_row']}"
        rec.append([key, x["sentence"], f"../{x['entry']}/LIMITS.md, item {x['item_of_its_limits']} of \"What cuts against the card\" (copied letter for letter; printed in this entry's LIMITS.md, {under})", x["entry"]])
    write_tsv(HERE / "record.tsv", ["key", "value", "basis", "entry"], rec)
    # build/spec.json
    nrows = len(cit)
    entries = sorted({short(e) for e in ents}, key=lambda s: int(s[2:]))
    elist = ", ".join(entries[:-1]) + " and " + entries[-1]
    spec = {k: v for k, v in t.items() if k not in ("kinds_order", "count_label")}
    spec["headline"] = [[t["headline"][0][0].replace("{N_SPELLED}", SPELLED[nrows]), "ink"], [t["headline"][1][0], "accent"]]
    spec["rows"] = [{"clock": r["clock"], "who": r["who_line"], "claimed": r["said_as_printed"], "number": r["number"], "label": r["label"],
                     "kind": r["kind"], **({"note": r["note"]} if r["note"] else {}), **({"note2": r["note2"]} if r["note2"] else {})} for r in cit]
    kl = " · ".join(f"{k} {counts[k]}" for k in order)
    spec["count"] = {"statements": str(nrows), "label": count_label(t["count_label"], cit), "kinds_line": f"by kind of record: {kl}"}
    spec["foot_small"] = [x.replace("{ENTRIES}", elist) for x in t["foot_small"]]
    (HERE / "build" / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    # elements.tsv
    el = [["kicker", "kicker", spec["kicker"], "the hearing's committee and date"],
          ["title.ink", "title", spec["headline"][0][0], "N.rows (the number spelled)"],
          ["title.accent", "title", spec["headline"][1][0], "rows R1 to R7 (the accent colour: the record's side)"],
          ["head.left", "head", spec["heads"][0], "grey column head"], ["head.right", "head", spec["heads"][1], "grey column head"]]
    for r in cit:
        n = r["row"]
        if r["clock"]:
            el.append([f"row{n}.clock", "row", r["clock"], f"R{n}.clock (grey)"])
        el += [[f"row{n}.who", "row", r["who_line"], f"R{n}.who (grey)"],
               [f"row{n}.said", "row", r["said_as_printed"], f"R{n}.said (ink)"],
               [f"row{n}.number", "row", r["number"], f"R{n}.number (the accent colour, with the accent rule beside it)"],
               [f"row{n}.label", "row", r["label"], f"R{n}.label (ink)"], [f"row{n}.kind", "row", r["kind"], f"R{n}.kind (grey)"]]
        if r["note"]:
            el.append([f"row{n}.note", "row", r["note"], f"R{n}.note (ink, a line of its own)"])
        if r["note2"]:
            el.append([f"row{n}.note2", "row", r["note2"], f"R{n}.note2 (ink, a line of its own)"])
    el += [["count.statements", "count", spec["count"]["statements"] + " statements", "N.rows (the figure in the accent colour)"],
           ["count.label", "count", spec["count"]["label"], "N.rows; N.at_hearing; N.written; N.entries"], ["count.kinds", "count", spec["count"]["kinds_line"], "N.kind.*"]]
    el += [[f"foot.small{i}", "foot", x, "sources.tsv"] for i, x in enumerate(spec["foot_small"], 1)]
    write_tsv(HERE / "elements.tsv", ["element_id", "part", "text", "rests_on"], el)
    # claims.tsv: CARD rows, then TEXT rows
    cl = []
    for r in cit:
        n = r["row"]
        if r["clock"]:
            end = "" if r["said_as_printed"].rstrip('"').endswith((".", "?", "!")) else "."
            lead = f"At {r['clock']} by the webcast's clock, the Secretary of Commerce, Howard Lutnick, said to {r['who_line'].split(' to ', 1)[1]}: {r['said_as_printed']}{end}"
        else:
            lead = f"The written testimony of the Secretary of Commerce, Howard Lutnick, page 3, says penalties {r['said_as_printed']}."
        s = f"{lead} The entry {short(r['entry'])} of this repository sets beside it, by its record ({r['kind']}): {r['number']}: {r['label']}"
        if r["note"]:
            s += f" ({r['note']})"
        if r["note2"]:
            s += f" ({r['note2']})"
        rests = f"R{n}.clock; R{n}.said; R{n}.number; R{n}.label; R{n}.kind" + (f"; R{n}.note" if r["note"] else "") + (f"; R{n}.note2" if r["note2"] else "") + f"; ../{r['entry']}/claims.tsv rows {r['claims_rows']}"
        cl.append([f"C{n}", "CARD", "card", s, rests])
    cl.append([f"C{nrows + 1}", "CARD", "card", f"The card counts {nrows} statements of the Secretary's, those this repository holds in {SPELLED[len(ents)].lower()} entries. The record kinds are this entry's labels. The counts by kind of record: {kl}.", "N.rows; N.entries; N.at_hearing; N.written; N.kind.*"])
    # TEXT rows: each statement of the three texts posted with the card, from build/text_rows.tsv
    for i, x in enumerate(tsv(HERE / "build" / "text_rows.tsv"), 1):
        cl.append([f"T{i}", "TEXT", x["texts"], x["sentence"], x["rests_on"]])
    write_tsv(HERE / "claims.tsv", ["n", "where", "texts", "sentence", "rests_on"], cl)
    # LIMITS.md
    lc = tsv(HERE / "build" / "limits_copied.tsv")
    by_row = {}
    for x in lc:
        by_row.setdefault(x["card_row"], []).append(x)
    lines = []
    for r in cit:
        if r["row"] in by_row:
            lines.append(f"   - Row {r['row']} ({short(r['entry'])}; `../{r['entry']}/LIMITS.md`):")
            for x in by_row[r["row"]]:
                lines.append(f"     > {x['sentence']}")
                lines.append(f"     (item {x['item_of_its_limits']})")
    item3 = []
    for x in by_row.get("item3", []):
        item3.append(f"   > {x['sentence']}")
        item3.append(f"   (item {x['item_of_its_limits']})")
    clock_note = ", ".join(f"row {r['row']} ({short(r['entry'])})" for r in cit if r["clock_from"].endswith("caption_start"))
    lim = (HERE / "build" / "LIMITS.template.md").read_text(encoding="utf-8")
    lim = (lim.replace("{ITEM2}", "\n".join(lines)).replace("{ITEM3}", "\n".join(item3)).replace("{N}", str(nrows))
           .replace("{CAPTION_ROWS}", clock_note).replace("{ENTRIES}", elist))
    (HERE / "LIMITS.md").write_text(lim, encoding="utf-8")
    print(f"make_record: {nrows} rows from {len(ents)} entries; kinds: {kl}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
