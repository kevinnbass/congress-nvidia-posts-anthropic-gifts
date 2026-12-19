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


def clock(entry, qrow, column):
    for r in tsv(cited(entry, "quotes.tsv")) if cited(entry, "quotes.tsv").exists() else []:
        if r.get("id") == qrow:
            v = r.get(column, "")
            return v[:5] if re.fullmatch(r"\d\d:\d\d:\d\d", v) else ""
    return ""


def senator(who_line):
    m = re.match(r"^(?:Sen\.|Chairman) (.+?) (?:said|told|asked|closed)\b", who_line)
    return m.group(1) if m else who_line


def kinds_in_order(rows):
    seen = []
    for r in rows:
        if r["kind"] not in seen:
            seen.append(r["kind"])
    counts = {k: sum(1 for r in rows if r["kind"] == k) for k in seen}
    return sorted(seen, key=lambda k: (-counts[k], seen.index(k))), counts


def printed_claim(r):
    return f'"{r["claimed"]}"' if r["marks_drawn"] == "yes" else r["claimed"]


def note_place(r):
    return ("LIMITS.md", r["note_where"].split()[-1]) if r["note_where"].startswith("LIMITS.md") else ("elements.tsv", r["note_where"])


def write_tsv(path, head, rows):
    Path(path).write_text("\t".join(head) + "\n" + "".join("\t".join(str(x) for x in r) + "\n" for r in rows), encoding="utf-8")


def main():
    rows = spec_rows()
    # record/rows_cited.tsv
    head = ["row", "entry", "commit", "clock", "clock_from", "who_line", "quotes_file", "quotes_row", "claims_file", "claims_rows",
            "claimed_file", "claimed_row", "claimed_as_copied", "claimed_as_printed", "number_file", "number_row", "number",
            "label_file", "label_row", "label", "kind", "note_file", "note_row", "note"]
    out = []
    for r in rows:
        nf, nr = note_place(r) if r["note"] else ("", "")
        out.append([r["row"], r["entry"], r["commit"], clock(r["entry"], r["quotes_row"], r["clock_column"]), f"quotes.tsv {r['quotes_row']} {r['clock_column']}",
                    r["who_line"], "quotes.tsv", r["quotes_row"], "claims.tsv", r["claims_rows"], "elements.tsv", r["claimed_element"], r["claimed"],
                    printed_claim(r), "elements.tsv", r["number_element"], r["number"], "elements.tsv", r["label_element"], r["label"], r["kind"], nf, nr, r["note"]])
    (HERE / "record").mkdir(exist_ok=True)
    write_tsv(HERE / "record" / "rows_cited.tsv", head, out)
    cit = tsv(HERE / "record" / "rows_cited.tsv")
    t = json.loads((HERE / "build" / "card_template.json").read_text(encoding="utf-8"))
    spec_by_row = {r["row"]: r for r in rows}
    clock_of = {r["row"]: r["clock"] for r in cit}
    def same_of(r):
        m = spec_by_row[r["row"]].get("same_rule_as", "")
        return t["same_rule"].replace("{CLOCK}", clock_of[m]) if m else ""
    # sources.tsv: one row per cited entry, cited by its path, not held
    src = []
    for i, r in enumerate(cit, 1):
        src.append([f"S{i}", f"The published entry {r['entry']} of this repository, read at commit {r['commit']}: its elements.tsv, quotes.tsv, claims.tsv and LIMITS.md, for row {r['row']} of the card; cited by its path, not held here; its quotes.tsv and claims.tsv are not held a second time",
                    f"{REPO_ADDR}/tree/{r['commit']}/figures/{r['entry']}", r["commit"], "not held here: cited by its path", f"../{r['entry']}"])
    write_tsv(HERE / "sources.tsv", ["source_id", "what", "public_address", "commit", "sha256_of_the_saved_copy_read", "path_beside_this_entry"], src)
    # record.tsv
    rec = []
    for r in cit:
        e, n = r["entry"], r["row"]
        rec.append([f"R{n}.clock", r["clock"], f"../{e}/quotes.tsv, row {r['quotes_row']}, column {r['clock_from'].split()[-1]} (hours and minutes of the webcast's clock)", e])
        rec.append([f"R{n}.who", r["who_line"], "this entry's own words (build/rows_spec.tsv)", e])
        rec.append([f"R{n}.claimed", r["claimed_as_copied"], f"../{e}/elements.tsv, row {r['claimed_row']}" + ("; the quotation marks drawn around the run" if r["claimed_as_copied"] != r["claimed_as_printed"] else ""), e])
        rec.append([f"R{n}.number", r["number"], f"../{e}/elements.tsv, row {r['number_row']}", e])
        rec.append([f"R{n}.label", r["label"], f"../{e}/elements.tsv, row {r['label_row']}", e])
        rec.append([f"R{n}.kind", r["kind"], "this entry's own words for the kind of record the cited entry's number rests on", e])
        if r["note"]:
            rec.append([f"R{n}.note", r["note"], f"../{e}/{r['note_file']}, " + (f"item {r['note_row']} of \"What cuts against the card\"" if r["note_file"] == "LIMITS.md" else f"row {r['note_row']}"), e])
        if same_of(r):
            rec.append([f"R{n}.same", same_of(r), f"this entry's fixed wording (build/card_template.json, same_rule), with the clock of row {spec_by_row[n]['same_rule_as']} (R{spec_by_row[n]['same_rule_as']}.clock); rows SAME.rule", ""])
    order, counts = kinds_in_order(cit)
    sens = []
    for r in cit:
        if senator(r["who_line"]) not in sens:
            sens.append(senator(r["who_line"]))
    rec.append(["N.rows", str(len(cit)), "the rows of record/rows_cited.tsv", ""])
    rec.append(["N.senators", str(len(sens)), "distinct names in the rows' who lines: " + ", ".join(sens), ""])
    for k in order:
        rec.append([f"N.kind.{order.index(k) + 1}", f"{k}: {counts[k]}", "rows of record/rows_cited.tsv by column kind", ""])
    a, b = "LH6-lutnick-hearing-kennedys-rule", "LH11-lutnick-hearing-the-plain-language"
    ra = {x["key"]: x for x in tsv(cited(a, "record.tsv"))} if cited(a, "record.tsv").exists() else {}
    rb = {x["key"]: x for x in tsv(cited(b, "record.tsv"))} if cited(b, "record.tsv").exists() else {}
    same = all(k in ra and k in rb and ra[k]["value"] == rb[k]["value"] and ra[k].get("read_from_sha256") == rb[k].get("read_from_sha256") for k in ("R.header", "R.compliance"))
    rec.append(["SAME.rule", "yes" if same else "no", f"rows R.header and R.compliance of ../{a}/record.tsv and ../{b}/record.tsv: the same values, read from the same file (the same sha256)", ""])
    # the rows the TEXT rows of claims.tsv rest on: strings copied from the cited entries (T.*) and the texts' own words (W.*)
    for x in tsv(HERE / "build" / "text_record.tsv"):
        if x["entry"] and x["file"] == "LIMITS.md":
            rec.append([x["key"], x["string"], f"../{x['entry']}/LIMITS.md, item {x['row']} of \"What cuts against the card\" (copied letter for letter)", x["entry"]])
        elif x["entry"]:
            rec.append([x["key"], x["string"], f"../{x['entry']}/{x['file']}, row {x['row']} (copied letter for letter)", x["entry"]])
        else:
            rec.append([x["key"], x["string"], f"the texts posted with the card ({x['row']}): their own words", ""])
    # the sentences LIMITS.md copies from the cited entries' LIMITS.md (build/limits_copied.tsv), held here as rows L.*,
    # so that every number they bring stands in record.tsv beside the entry it was copied from
    seen = {}
    for x in tsv(HERE / "build" / "limits_copied.tsv"):
        k = f"L.{x['card_row']}.{x['item_of_its_limits']}"
        seen[k] = seen.get(k, 0) + 1
        key = k if seen[k] == 1 else f"{k}.{seen[k]}"
        where = "the paragraph before item 1" if x["item_of_its_limits"] == "first" else f"item {x['item_of_its_limits']}"
        rec.append([key, x["sentence"], f"../{x['entry']}/LIMITS.md, {where} of \"What cuts against the card\" (copied letter for letter; printed in this entry's LIMITS.md, item 2" + ("" if x["card_row"] == "item4" else f", under row {x['card_row']}") + (", and item 4)" if x["card_row"] == "item4" else ")"), x["entry"]])
    write_tsv(HERE / "record.tsv", ["key", "value", "basis", "entry"], rec)
    # build/spec.json
    nrows = len(cit)
    entries = sorted({short(r["entry"]) for r in cit}, key=lambda s: int(s[2:]))
    elist = ", ".join(entries[:-1]) + " and " + entries[-1]
    spec = dict(t)
    spec["headline"] = [[t["headline"][0][0].replace("{N_SPELLED}", SPELLED[nrows]), "ink"], [t["headline"][1][0], "accent"]]
    spec["rows"] = [{"clock": r["clock"], "who": r["who_line"], "claimed": r["claimed_as_printed"], "number": r["number"], "label": r["label"],
                     "kind": r["kind"], **({"same": same_of(r)} if same_of(r) else {}), **({"note": r["note"]} if r["note"] else {})} for r in cit]
    kl = " · ".join(f"{k} {counts[k]}" for k in order)
    spec["count_label"] = t["count_label"].replace("{N_SPELLED_LOWER}", SPELLED[nrows].lower())
    spec.pop("same_rule", None)
    spec["count"] = {"charges": str(nrows), "senators": str(len(sens)), "label": spec["count_label"], "kinds_line": f"by kind of record: {kl}"}
    spec["foot_small"] = [x.replace("{ENTRIES}", elist) for x in t["foot_small"]]
    (HERE / "build" / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    # elements.tsv
    el = [["kicker", "kicker", spec["kicker"], "the hearing's committee and date"],
          ["title.ink", "title", spec["headline"][0][0], "N.rows (the number spelled)"],
          ["title.accent", "title", spec["headline"][1][0], "rows R1 to R7 (the accent colour: the record's side)"],
          ["head.left", "head", spec["heads"][0], "grey column head"], ["head.right", "head", spec["heads"][1], "grey column head"]]
    for r in cit:
        n = r["row"]
        el += [[f"row{n}.clock", "row", r["clock"], f"R{n}.clock (grey)"], [f"row{n}.who", "row", r["who_line"], f"R{n}.who (grey)"],
               [f"row{n}.claimed", "row", r["claimed_as_printed"], f"R{n}.claimed (ink)"],
               [f"row{n}.number", "row", r["number"], f"R{n}.number (the accent colour, with the accent rule beside it)"],
               [f"row{n}.label", "row", r["label"], f"R{n}.label (ink)"], [f"row{n}.kind", "row", r["kind"], f"R{n}.kind (grey)"]]
        if same_of(r):
            el.append([f"row{n}.same", "row", same_of(r), f"R{n}.same (grey; fixed wording of this entry, the clock read from row {spec_by_row[n]['same_rule_as']})"])
        if r["note"]:
            el.append([f"row{n}.note", "row", r["note"], f"R{n}.note (ink, at the label's size and weight, on a line of its own)"])
    el += [["count.charges", "count", spec["count"]["charges"], "N.rows (the accent colour)"], ["count.senators", "count", spec["count"]["senators"], "N.senators (the accent colour)"],
           ["count.label", "count", spec["count"]["label"], "N.rows (the number spelled; fixed wording of this entry)"], ["count.kinds", "count", spec["count"]["kinds_line"], "N.kind.*"]]
    el += [[f"foot.small{i}", "foot", x, "sources.tsv"] for i, x in enumerate(spec["foot_small"], 1)]
    write_tsv(HERE / "elements.tsv", ["element_id", "part", "text", "rests_on"], el)
    # claims.tsv: CARD rows, then TEXT rows
    cl = []
    for r in cit:
        n = r["row"]
        rhs = f"{r['number']} {r['label']}" if r["number"] != "Commerce" else f"{r['number']} {r['label']} ({r['note']})"
        said = r["claimed_as_printed"] if r["claimed_as_printed"].rstrip('"').endswith((".", "?")) or r["claimed_as_printed"].endswith(".") else r["claimed_as_printed"] + "."
        s = (f"At {r['clock']} by the webcast's clock, {r['who_line']} {said} The entry {short(r['entry'])} of this repository sets beside it, "
             f"by its record ({r['kind']}): {rhs}")
        if not s.endswith((".", "?", '"')):
            s += "."
        if same_of(r):
            s += f" Row {n} rests on the same rule as row {spec_by_row[n]['same_rule_as']} (row SAME.rule)."
        if r["note"] and r["note_file"] == "LIMITS.md":
            s += f" The same entry's LIMITS.md: \"{r['note']}\""
        rests = f"R{n}.clock; R{n}.claimed; R{n}.number; R{n}.label; R{n}.kind" + (f"; R{n}.same; SAME.rule" if same_of(r) else "") + (f"; R{n}.note" if r["note"] else "") + f"; ../{r['entry']}/claims.tsv rows {r['claims_rows']}"
        cl.append([f"C{n}", "CARD", "card", s, rests])
    cl.append([f"C{nrows + 1}", "CARD", "card", f"The card counts {nrows} charges, put by {len(sens)} senators, each checked in an entry of its own; by kind of record: {kl}.", "N.rows; N.senators; N.kind.*"])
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
        lines.append(f"   - Row {r['row']} ({short(r['entry'])}; `../{r['entry']}/LIMITS.md`):")
        for x in by_row.get(r["row"], []):
            where = "the paragraph before item 1" if x["item_of_its_limits"] == "first" else f"item {x['item_of_its_limits']}"
            lines.append(f"     > {x['sentence']}")
            lines.append(f"     ({where})")
    item4 = by_row.get("item4", [{}])[0]
    clock_note = ", ".join(f"row {r['row']} ({short(r['entry'])})" for r in cit if r["clock_from"].endswith("caption_start"))
    lim = (HERE / "build" / "LIMITS.template.md").read_text(encoding="utf-8")
    lim = (lim.replace("{ITEM2}", "\n".join(lines)).replace("{ITEM4}", item4.get("sentence", "")).replace("{N}", str(nrows))
           .replace("{CAPTION_ROWS}", clock_note).replace("{ENTRIES}", elist)
           .replace("{SAME_WORDS}", next((same_of(r) for r in cit if same_of(r)), "")))
    (HERE / "LIMITS.md").write_text(lim, encoding="utf-8")
    print(f"make_record: {nrows} rows, {len(sens)} senators; kinds: {kl}; same rule in rows 2 and 4: {'yes' if same else 'no'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
