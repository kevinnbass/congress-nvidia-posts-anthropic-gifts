#!/usr/bin/env python3
"""Show that build/check.py can fail: copy this entry, plant one fault in the copy, run the copy's check, and see that the
test named for that fault reports it. A control run on an untouched copy must pass.

    python3 -I -B build/planted_faults.py [--scratch FOLDER]

The copies stand outside the repository's tree, so each copy's check is given the folder of the cited entries: the
environment variable REPO_FIGURES as set, or else this entry's parent folder. Where a fault is planted in an input of the
build, the copy's tables are made again first, as a builder would. The copies are left in the scratch folder (default: the
system's temporary folder). The entry itself is not changed.
"""
import argparse, os, shutil, struct, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True


def swap(path, old, new):
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{path.name}: nothing to change: {old[:40]}"
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def f_copied_word(d):     # a copied word changed (row 1's words claimed)
    swap(d / "build/rows_spec.tsv", '"refused to enforce our export control laws."', '"refused to obey our export control laws."')
    return True


def f_label_word(d):      # a copied label changed in the made table only
    swap(d / "record/rows_cited.tsv", "the charge Nvidia took after", "the loss Nvidia took after")
    return False


def f_wrong_file_row(d):  # a copied string looked for in another row of the cited file
    swap(d / "build/rows_spec.tsv", "\tbig.num\t$324 million\t", "\tbig.label\t$324 million\t")
    swap(d / "build/rows_spec.tsv", "\tbig.label\tin export-control penalties", "\ttitle\tin export-control penalties")
    return True


def f_clock(d):           # a clock not the quotes row's
    swap(d / "build/spec.json", '"clock": "01:45"', '"clock": "01:46"')
    return False


def f_order(d):           # two rows out of the hearing's order (rows 3 and 4 swapped in the input)
    t = (d / "build/rows_spec.tsv").read_text(encoding="utf-8").split("\n")
    i3 = next(i for i, l in enumerate(t) if l.startswith("3\t")); i4 = next(i for i, l in enumerate(t) if l.startswith("4\t"))
    t[i3], t[i4] = "3\t" + t[i4][2:], "4\t" + t[i3][2:]
    (d / "build/rows_spec.tsv").write_text("\n".join(t), encoding="utf-8")
    return True


def f_heavier_spec(d):    # one row drawn heavier (in the spec)
    swap(d / "build/spec.json", '"clock": "02:41",', '"clock": "02:41",\n   "weight": 700,')
    return False


def f_heavier_page(d):    # one row drawn heavier on the page alone
    text = (d / "figure.html").read_text(encoding="utf-8")
    i = text.rindex('<span class="claimed">')
    (d / "figure.html").write_text(text[:i] + '<span class="claimed" style="font-weight:700">' + text[i + len('<span class="claimed">'):], encoding="utf-8")
    return False


def f_refuted(d):         # "refuted" put in the title
    swap(d / "build/card_template.json", "Each one beside what the record prints.", "Each one refuted by what the record prints.")
    return True


def f_answer(d):          # "answer" on the card
    swap(d / "build/card_template.json", '"claimed at the hearing"', '"the charge and the answer"')
    return True


def f_count_kind(d):      # the count's 3 changed
    swap(d / "build/spec.json", "Federal Register 3", "Federal Register 4")
    return False


def f_count_senators(d):  # the count of senators changed
    swap(d / "build/spec.json", '"senators": "6"', '"senators": "7"')
    return False


def f_limits_sentence(d): # a copied limits sentence changed (in the input, so the cited file no longer carries it)
    swap(d / "build/limits_copied.tsv", "2024 was a low year.", "2024 was a slow year.")
    return True


def f_limits_dropped(d):  # a copied limits sentence cut from LIMITS.md
    swap(d / "LIMITS.md", "     > The senator's facts stand.\n", "")
    return False


def f_limits_swap(d):     # LIMITS items swapped (3 and 4)
    t = (d / "build/LIMITS.template.md").read_text(encoding="utf-8").split("\n")
    i3 = next(i for i, l in enumerate(t) if l.startswith("3. ")); i4 = next(i for i, l in enumerate(t) if l.startswith("4. "))
    t[i3], t[i4] = "3. " + t[i4][3:], "4. " + t[i3][3:]
    (d / "build/LIMITS.template.md").write_text("\n".join(t), encoding="utf-8")
    return True


def f_commit(d):          # a commit changed in sources.tsv
    swap(d / "sources.tsv", "e38d76385c859734b9347243f10ecbafd6cd740a\tnot held", "e38d76385c859734b9347243f10ecbafd6cd740b\tnot held")
    return False


def f_commit_short(d):    # a commit cut short in the input
    swap(d / "build/rows_spec.tsv", "127f02eb1b5a291992bf404a6a957beefa286c56", "127f02eb1b5a")
    return True


def f_held_copy(d):       # a cited entry's quotes table held a second time
    shutil.copy(Path(os.environ["REPO_FIGURES"]) / "LH2-lutnick-hearing-the-enforcement-record" / "quotes.tsv", d / "record" / "quotes.tsv")
    return False


def f_shape(d):           # a picture too tall
    b = bytearray((d / "figure.png").read_bytes())
    b[20:24] = struct.pack(">I", 3900)
    (d / "figure.png").write_bytes(bytes(b))
    return False


def f_readme_size(d):     # README gives a size the picture does not have
    w, h = struct.unpack(">II", (d / "figure.png").read_bytes()[16:24])
    swap(d / "README.md", f"({w} by {h} pixels)", f"({w} by {h - 1} pixels)")
    return False


def f_kicker_long(d):     # a long kicker that wraps to a second line
    swap(d / "figure.html", '<div class="kicker"><span>Senate Banking', '<div class="kicker"><span>Senate Banking Committee, open session, Oversight of U.S. Export Controls · Senate Banking')
    return False


def f_title_one_line(d):  # the title's two runs on one line
    swap(d / "figure.html", '</span><br><span class="accent">', '</span> <span class="accent">')
    return False


def f_pronoun(d):         # a pronoun for a named person
    with (d / "README.md").open("a", encoding="utf-8") as fh:
        fh.write("\nSen. Kennedy put his question twice.\n")
    return False


def f_text_pronoun(d):    # a pronoun for a named person in a TEXT row
    swap(d / "build/text_rows.tsv", "Sen. Gallego told Secretary Lutnick", "Sen. Gallego told him")
    return True


def f_text_copied(d):     # a string the TEXT rows rest on changed, so the cited entry no longer carries it
    swap(d / "build/text_record.tsv", "ties a $4.5 billion charge", "ties a $5.5 billion charge")
    return True


def f_text_rests(d):      # a TEXT row resting on a row record.tsv does not have
    swap(d / "build/text_rows.tsv", "W.personal", "W.personal; T.nowhere")
    return True


def f_text_quote(d):      # a run inside quotation marks in a TEXT row that no row of record.tsv carries
    swap(d / "build/text_rows.tsv", '"And it got personal."', '"And it got very personal."')
    return True


def f_text_none(d):       # README says there are no TEXT rows
    swap(d / "README.md", "then the TEXT rows (T1 on)", "TEXT rows: none yet")
    return False


def f_note2_word(d):      # row 2's note changed by a word
    swap(d / "build/rows_spec.tsv", "the senator's sentence is what the rule says.", "the senator's sentence is what the law says.")
    return True


def f_note4_word(d):      # row 4's note changed by a word
    swap(d / "build/rows_spec.tsv", "The senator's account of the announcement stands.", "The senator's account of the rescission stands.")
    return True


def f_note4_gone(d):      # row 4 without its note
    swap(d / "build/rows_spec.tsv", "LIMITS.md item 1\tThe senator's account of the announcement stands.", "\t")
    return True


def f_note_kind_line(d):  # the notes moved back to the tail of the kind line
    swap(d / "figure.html", ".note{display:block;", ".note{display:inline;")
    return False


def f_note_grey(d):       # the notes drawn in grey
    text = (d / "figure.html").read_text(encoding="utf-8")
    i = text.index(".note{"); j = text.index("}", i)
    (d / "figure.html").write_text(text[:i] + text[i:j].replace("color:#141413", "color:#77736a") + text[j:], encoding="utf-8")
    return False


def f_note_small(d):      # the notes set smaller than the label
    text = (d / "figure.html").read_text(encoding="utf-8")
    i = text.index(".note{"); j = text.index("}", i)
    (d / "figure.html").write_text(text[:i] + text[i:j].replace("font-size:28px", "font-size:26px") + text[j:], encoding="utf-8")
    return False


def f_note_light(d):      # the notes set lighter than the label
    text = (d / "figure.html").read_text(encoding="utf-8")
    i = text.index(".note{"); j = text.index("}", i)
    (d / "figure.html").write_text(text[:i] + text[i:j].replace("font-weight:500", "font-weight:400") + text[j:], encoding="utf-8")
    return False


def f_text_w_pronoun(d):  # a pronoun inside a quotation of the texts in a TEXT row (and its W row)
    swap(d / "build/text_rows.tsv", '("facts stand.", after', '("Her facts stand.", after')
    swap(d / "build/text_record.tsv", '\t"facts stand."', '\t"Her facts stand."')
    return True


def f_limits_pronoun(d):  # a pronoun for a named person in LIMITS.md (through its template)
    swap(d / "build/LIMITS.template.md", "name the government; the Secretary's own words", "name the government; his own words")
    return True


def f_count_selection(d): # the count's label without its selection
    swap(d / "build/card_template.json", "{N_SPELLED_LOWER} of the hearing's charges: those this repository has checked, each in an entry of its own", "the charges this repository has checked, each in an entry of its own")
    return True


def f_same_clock(d):      # row 4's fixed words with a clock that is not row 2's
    swap(d / "build/spec.json", '"same": "the same rule as at 01:32"', '"same": "the same rule as at 01:33"')
    return False


def f_lh11_item8_gone(d):  # LH11's item 8 (the PDF's date, 3 days) cut from the copied sentences
    p = d / "build/limits_copied.tsv"
    p.write_text("".join(l for l in p.read_text(encoding="utf-8").splitlines(True) if "by the PDF's date" not in l), encoding="utf-8")
    return True


def f_lh4_item7_gone(d):   # LH4's item 7 (inventory and purchase obligations) cut from the copied sentences
    p = d / "build/limits_copied.tsv"
    p.write_text("".join(l for l in p.read_text(encoding="utf-8").splitlines(True) if "\t7\tThe charge is for inventory" not in l), encoding="utf-8")
    return True


def f_l_row(d):            # a copied LIMITS sentence changed in record.tsv only (its number no longer held)
    swap(d / "record.tsv", "came 3 days before the compliance date", "came 4 days before the compliance date")
    return False


def f_kept_word(d):       # a word the repository keeps out
    with (d / "LIMITS.md").open("a", encoding="utf-8") as fh:
        fh.write("\nEvery row was " + "verif" + "ied.\n")
    return False


def f_marks(d):           # the accent colour on a speaker's name
    text = (d / "figure.html").read_text(encoding="utf-8")
    i = text.index(".who{"); j = text.index("}", i)
    (d / "figure.html").write_text(text[:i] + text[i:j].replace("color:#77736a", "color:#9a3e20") + text[j:], encoding="utf-8")
    return False


def f_figure(d):          # a string listed in elements.tsv that the page does not draw
    swap(d / "figure.html", "wrote that rule", "drafted that rule")
    return False


def f_path(d):            # a folder of the maker's machine in a build file
    swap(d / "build/build_card.py", 'dir=os.environ.get("CARD_SCRATCH") or None)', 'dir="' + "/" + 'mnt/work/scratch")')
    return False


def f_broadcaster(d):     # the other broadcaster named in a table
    swap(d / "record.tsv", "the webcast's clock", "C-" + "SPAN's clock")
    return False


def f_same(d):            # row 4 said to rest on another rule
    swap(d / "record.tsv", "SAME.rule\tyes", "SAME.rule\tno")
    return False


def f_manifest(d):        # a file changed after the manifest was made
    with (d / "REPRODUCE.md").open("a", encoding="utf-8") as fh:
        fh.write("\n")
    return False


FAULTS = [("control: nothing planted", None, None),
          ("a copied word changed", f_copied_word, "copied"),
          ("a copied label changed in rows_cited.tsv", f_label_word, "copied"),
          ("a copied string looked for in another row", f_wrong_file_row, "copied"),
          ("a clock not the quotes row's", f_clock, "copied"),
          ("rows 3 and 4 out of the hearing's order", f_order, "order"),
          ("one row drawn heavier (spec)", f_heavier_spec, "alike"),
          ("one row drawn heavier (page)", f_heavier_page, "alike"),
          ("\"refuted\" put in the title", f_refuted, "words"),
          ("\"answer\" on the card", f_answer, "words"),
          ("the count's 3 changed", f_count_kind, "count"),
          ("the count of senators changed", f_count_senators, "count"),
          ("a copied limits sentence changed", f_limits_sentence, "limits"),
          ("a copied limits sentence cut", f_limits_dropped, "limits"),
          ("LIMITS items swapped", f_limits_swap, "limits"),
          ("a commit changed in sources.tsv", f_commit, "commits"),
          ("a commit cut short", f_commit_short, "commits"),
          ("a cited quotes table held a second time", f_held_copy, "inputs"),
          ("a picture too tall", f_shape, "shape"),
          ("README's size changed", f_readme_size, "shape"),
          ("a kicker that wraps", f_kicker_long, "layout"),
          ("the title's two runs on one line", f_title_one_line, "layout"),
          ("a pronoun for a named person", f_pronoun, "words"),
          ("a pronoun for a named person in a TEXT row", f_text_pronoun, "words"),
          ("a string a TEXT row rests on changed", f_text_copied, "text"),
          ("a TEXT row resting on a row not in record.tsv", f_text_rests, "text"),
          ("a quoted run in a TEXT row not in record.tsv", f_text_quote, "text"),
          ("README saying there are no TEXT rows", f_text_none, "text"),
          ("row 2's note changed by a word", f_note2_word, "copied"),
          ("row 4's note changed by a word", f_note4_word, "copied"),
          ("row 4 without its note", f_note4_gone, "copied"),
          ("the notes moved back to the kind line", f_note_kind_line, "layout"),
          ("the notes drawn in grey", f_note_grey, "marks"),
          ("the notes set smaller than the label", f_note_small, "layout"),
          ("the notes set lighter than the label", f_note_light, "layout"),
          ("a pronoun in a quotation of the texts (TEXT row and W row)", f_text_w_pronoun, "words"),
          ("a pronoun for a named person in LIMITS.md", f_limits_pronoun, "words"),
          ("the count's label without its selection", f_count_selection, "count"),
          ("row 4's fixed words with another clock", f_same_clock, "same"),
          ("LH11's item 8 cut from the copied sentences", f_lh11_item8_gone, "limits"),
          ("LH4's item 7 cut from the copied sentences", f_lh4_item7_gone, "limits"),
          ("a copied LIMITS sentence changed in record.tsv only", f_l_row, "limits"),
          ("a word the repository keeps out", f_kept_word, "words"),
          ("the accent colour on a speaker's name", f_marks, "marks"),
          ("a listed string not drawn", f_figure, "figure"),
          ("a folder of the maker's machine in a build file", f_path, "paths"),
          ("the other broadcaster named in a table", f_broadcaster, "cspan"),
          ("rows 2 and 4 said to rest on another rule", f_same, "same"),
          ("a file changed after the manifest", f_manifest, "manifest")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default=tempfile.gettempdir())
    a = ap.parse_args()
    os.environ["REPO_FIGURES"] = os.environ.get("REPO_FIGURES") or str(HERE.parent)
    root = Path(tempfile.mkdtemp(prefix="LH13_planted_faults_", dir=a.scratch))
    missed = 0
    for i, (what, plant, expect) in enumerate(FAULTS):
        d = root / f"copy{i}"
        shutil.copytree(HERE, d, ignore=shutil.ignore_patterns("__pycache__"))
        redo = plant(d) if plant else False
        if redo:      # the tables and the spec are made again from the changed input, as a builder would
            subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "make_record.py")], capture_output=True, text=True)
        out = subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "check.py")], capture_output=True, text=True).stdout
        faulted = [line.split()[0] for line in out.splitlines() if " FAULT" in line]
        last = out.strip().splitlines()[-1] if out.strip() else "no output"
        ok = (not faulted and "check: PASS" in last) if expect is None else (expect in faulted and "check: FAIL" in last)
        missed += 0 if ok else 1
        print(f"{'ok    ' if ok else 'MISSED'} {what}: " + ("passes" if expect is None and ok else f"expected a fault in {expect}; faults in: {', '.join(faulted) or 'none'}") + f" [{last}]")
    print(f"planted faults: {'ALL CAUGHT' if not missed else 'MISSED ' + str(missed)} ({len(FAULTS) - 1} faults and a control)")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
