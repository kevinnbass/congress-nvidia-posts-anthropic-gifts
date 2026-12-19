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


def f_copied_word(d):     # a copied word changed (row 5's words said)
    swap(d / "build/rows_spec.tsv", "I have tried to double their budget.", "I have tried to triple their budget.")
    return True


def f_label_word(d):      # a copied label changed in the made table only
    swap(d / "record/rows_cited.tsv", "the charge Nvidia took after", "the loss Nvidia took after")
    return False


def f_wrong_file_row(d):  # a copied string looked for in another row of the cited file
    swap(d / "build/rows_spec.tsv", "elements.tsv big.num\t2 of 3\t", "elements.tsv big.label\t2 of 3\t")
    return True


def f_note_place(d):      # a note looked for in another claims row
    swap(d / "build/rows_spec.tsv", "claims.tsv 8\tLicenses for the H20", "claims.tsv 7\tLicenses for the H20")
    return True


def f_who_row1(d):        # row 1's grey line changed so that it is no run of the cited foot
    swap(d / "build/rows_spec.tsv", "Lutnick's written testimony, page 3: penalties", "Lutnick's written statement, page 3: penalties")
    return True


def f_clock(d):           # a clock not the quotes row's
    swap(d / "build/spec.json", '"clock": "01:45"', '"clock": "01:46"')
    return False


def f_clock_row1(d):      # a clock given to the written testimony
    t = (d / "build/spec.json").read_text(encoding="utf-8")
    i = t.index('"clock": ""')
    (d / "build/spec.json").write_text(t[:i] + '"clock": "00:10"' + t[i + len('"clock": ""'):], encoding="utf-8")
    return False


def f_order(d):           # two rows out of the hearing's order (rows 3 and 4 swapped in the input)
    t = (d / "build/rows_spec.tsv").read_text(encoding="utf-8").split("\n")
    i3 = next(i for i, l in enumerate(t) if l.startswith("3\t")); i4 = next(i for i, l in enumerate(t) if l.startswith("4\t"))
    t[i3], t[i4] = "3\t" + t[i4][2:], "4\t" + t[i3][2:]
    (d / "build/rows_spec.tsv").write_text("\n".join(t), encoding="utf-8")
    return True


def f_heavier_spec(d):    # one row drawn heavier (in the spec)
    swap(d / "build/spec.json", '"clock": "02:37",', '"clock": "02:37",\n   "weight": 700,')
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
    swap(d / "build/card_template.json", '"the Secretary said"', '"the Secretary\'s answer"')
    return True


def f_count_kind(d):      # the count's 2 changed
    swap(d / "build/spec.json", "Nvidia's SEC filings 2", "Nvidia's SEC filings 3")
    return False


def f_count_rows(d):      # the count of statements changed
    swap(d / "build/spec.json", '"statements": "7"', '"statements": "8"')
    return False


def f_kind_unlisted(d):   # a kind of record not in the template's order
    swap(d / "build/rows_spec.tsv", "\tFederal Register\t", "\tthe Federal Register\t")
    return True


def f_limits_sentence(d): # a copied limits sentence changed (in the input, so the cited file no longer carries it)
    swap(d / "build/limits_copied.tsv", "Two words for one increase.", "Two words for two increases.")
    return True


def f_limits_dropped(d):  # a copied limits sentence cut from LIMITS.md
    swap(d / "LIMITS.md", "     > The license requirement of April 2025 was followed by licenses.\n", "")
    return False


def f_limits_item3(d):    # LH8's sentence cut from item 3
    swap(d / "LIMITS.md", "   > The senator's facts stand.\n", "")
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


def f_oath_row1(d):       # "under oath" said of the written testimony
    swap(d / "build/spec.json", '"who": "Lutnick\'s written testimony, page 3: penalties"', '"who": "Lutnick\'s written testimony, under oath, page 3: penalties"')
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
        fh.write("\nSen. Cramer heard his budget twice.\n")
    return False


def f_marks(d):           # the accent colour on a speaker's name
    text = (d / "figure.html").read_text(encoding="utf-8")
    i = text.index(".who{"); j = text.index("}", i)
    (d / "figure.html").write_text(text[:i] + text[i:j].replace("color:#77736a", "color:#9a3e20") + text[j:], encoding="utf-8")
    return False


def f_text_pronoun(d):    # a pronoun for a named person in a TEXT row
    swap(d / "build/text_rows.tsv", "The Secretary told Sen. Ruben Gallego", "The Secretary told him")
    return True


def f_text_copied(d):     # a string the TEXT rows rest on changed, so the cited entry no longer carries it
    swap(d / "build/text_record.tsv", "ties a $4.5 billion charge", "ties a $5.5 billion charge")
    return True


def f_text_rests(d):      # a TEXT row resting on a row record.tsv does not have
    swap(d / "build/text_rows.tsv", "\tW.step\n", "\tW.step; T.nowhere\n")
    return True


def f_text_quote(d):      # a run inside quotation marks in a TEXT row that no row of record.tsv carries
    swap(d / "build/text_rows.tsv", '"Step back and look at what this is."', '"Step back and look hard at what this is."')
    return True


def f_text_none(d):       # README says there are no TEXT rows
    swap(d / "README.md", "then the TEXT rows (T1 on)", "TEXT rows: none yet")
    return False


def f_text_count(d):      # the rows with a document miscounted in the made table
    swap(d / "record.tsv", "N.with_document\t6\t", "N.with_document\t7\t")
    return False


def f_figure(d):          # a string listed in elements.tsv that the page does not draw
    swap(d / "figure.html", "wrote that rule", "wrote the rule")
    return False


def f_manifest(d):        # a file changed after the manifest was made
    with (d / "REPRODUCE.md").open("a", encoding="utf-8") as fh:
        fh.write("\n")
    return False


def f_note_kind_line(d):  # a note moved back to the tail of the kind line
    swap(d / "figure.html", '<div class="note">Licenses for the H20 were granted in August 2025</div>', ' <span class="note">· Licenses for the H20 were granted in August 2025</span>')
    return False


def f_note_inline(d):     # the notes' rule made inline, so that each runs on after the kind
    swap(d / "figure.html", ".note{display:block;", ".note{display:inline;")
    return False


def f_note_grey(d):       # the notes drawn in grey
    swap(d / "figure.html", ".note{display:block;font-weight:500;font-size:28px;line-height:1.08;color:#141413}", ".note{display:block;font-weight:500;font-size:28px;line-height:1.08;color:#77736a}")
    return False


def f_note_small(d):      # the notes set smaller and lighter than the label
    swap(d / "figure.html", ".note{display:block;font-weight:500;font-size:28px;", ".note{display:block;font-weight:400;font-size:24px;")
    return False


def f_count_selection(d): # the count's label without its selection
    swap(d / "build/card_template.json", "{N_SPELLED_LOWER} of the Secretary's statements: {N_HEARING} at the hearing and {N_WRITTEN} in the written testimony; those this repository holds", "of the Secretary's, each held in an entry of this repository")
    return True


def f_count_at_hearing(d): # the count's label says all seven were statements at the hearing (round 6's label)
    swap(d / "build/card_template.json", "{N_SPELLED_LOWER} of the Secretary's statements: {N_HEARING} at the hearing and {N_WRITTEN} in the written testimony; those this repository holds", "{N_SPELLED_LOWER} of the Secretary's statements at the hearing: those this repository holds")
    return True


def f_entry_tail(d):
    swap(d / "build/card_template.json", "holds in {N_ENTRIES} entries", "holds, each in an entry of its own")
    return True


def f_entry_count(d):
    swap(d / "record.tsv", "N.entries\t6\t", "N.entries\t7\t")
    return False


def f_entry_claim(d):
    swap(d / "claims.tsv", "those this repository holds in six entries.", "those this repository holds in seven entries.")
    return False


def f_count_written(d):   # the rows of the written testimony miscounted in the made table
    swap(d / "record.tsv", "N.written\t1\t", "N.written\t0\t")
    return False


def f_note2_word(d):      # row 6's second note changed, so the cited LIMITS item no longer carries it
    swap(d / "build/rows_spec.tsv", "The paragraph of the law funds all of the Bureau's operations and administration", "The paragraph of the law funds the Bureau's enforcement and licensing")
    return True


def f_note2_dropped(d):   # row 6's second note not drawn
    swap(d / "figure.html", "<div class=\"note\">The paragraph of the law funds all of the Bureau's operations and administration</div>", "")
    return False


def f_nb_missing(d):      # "Cortez Masto" set without its span, so the name may break
    swap(d / "figure.html", '<span class="nb">Cortez Masto</span>', "Cortez Masto")
    return False


def f_nb_rule(d):         # the spans' rule lets them break
    swap(d / "figure.html", ".nb{white-space:nowrap}", ".nb{white-space:normal}")
    return False


def f_nb_breaks(d):       # one span made narrow, so that "18-fold" breaks over two lines (measured in the page)
    t = (d / "figure.html").read_text(encoding="utf-8")
    i = t.index('<span class="nb">18-fold</span>', t.index('class="label"'))
    (d / "figure.html").write_text(t[:i] + '<span class="nb" style="display:inline-block;width:40px;white-space:normal">18-fold</span>' + t[i + len('<span class="nb">18-fold</span>'):], encoding="utf-8")
    return False


def f_left_out(d):        # item 1 no longer names LH12 among the entries left out
    swap(d / "build/LIMITS.template.md", "; LH12 (a senator's words at the hearing", "; (a senator's words at the hearing")
    return True


def f_limits_lowyear(d):  # LH2's "2024 was a low year." not copied
    t = (d / "build/limits_copied.tsv").read_text(encoding="utf-8").split("\n")
    (d / "build/limits_copied.tsv").write_text("\n".join(l for l in t if not l.endswith("\t2024 was a low year.")), encoding="utf-8")
    return True


def f_limits_state(d):    # LH8's "The State Department disagreed" not copied
    t = (d / "build/limits_copied.tsv").read_text(encoding="utf-8").split("\n")
    (d / "build/limits_copied.tsv").write_text("\n".join(l for l in t if "The State Department disagreed" not in l), encoding="utf-8")
    return True


def f_l_row(d):           # a copied sentence with no row L.* in record.tsv
    t = (d / "record.tsv").read_text(encoding="utf-8").split("\n")
    (d / "record.tsv").write_text("\n".join(l for l in t if not l.startswith("L.4.7\t")), encoding="utf-8")
    return False


def f_limits_number(d):   # a number in LIMITS.md that no row of record.tsv holds
    swap(d / "LIMITS.md", "(`record.tsv`, row P.civil2023)", "(`record.tsv`, row P.civil2023; $310,000,000 in all)")
    return False


def f_pronoun_w(d):       # a pronoun put back into a W.* row
    swap(d / "build/text_record.tsv", '"told Senator Tina Smith that the H20 chip was"', '"He told Senator Tina Smith that the H20 chip was"')
    return True


def f_pronoun_limits(d):  # a pronoun put back into LIMITS.md
    swap(d / "LIMITS.md", "and the one statement that rests on the Secretary's oath alone are counted", "and \"one rests on his oath alone\" are counted")
    return False


FAULTS = [("control: nothing planted", None, None),
          ("a copied word changed", f_copied_word, "copied"),
          ("a copied label changed in rows_cited.tsv", f_label_word, "copied"),
          ("a copied string looked for in another row", f_wrong_file_row, "copied"),
          ("a note looked for in another claims row", f_note_place, "copied"),
          ("row 1's grey line not the cited run", f_who_row1, "copied"),
          ("a clock not the quotes row's", f_clock, "copied"),
          ("a clock given to the written testimony", f_clock_row1, "order"),
          ("rows 3 and 4 out of the hearing's order", f_order, "order"),
          ("one row drawn heavier (spec)", f_heavier_spec, "alike"),
          ("one row drawn heavier (page)", f_heavier_page, "alike"),
          ("\"refuted\" put in the title", f_refuted, "words"),
          ("\"answer\" on the card", f_answer, "words"),
          ("the count's 2 changed", f_count_kind, "count"),
          ("the count of statements changed", f_count_rows, "count"),
          ("a kind of record not in the template's order", f_kind_unlisted, "count"),
          ("a copied limits sentence changed", f_limits_sentence, "limits"),
          ("a copied limits sentence cut", f_limits_dropped, "limits"),
          ("LH8's sentence cut from item 3", f_limits_item3, "limits"),
          ("LIMITS items swapped", f_limits_swap, "limits"),
          ("a commit changed in sources.tsv", f_commit, "commits"),
          ("a commit cut short", f_commit_short, "commits"),
          ("a cited quotes table held a second time", f_held_copy, "inputs"),
          ("\"under oath\" said of the written testimony", f_oath_row1, "oath"),
          ("a picture too tall", f_shape, "shape"),
          ("README's size changed", f_readme_size, "shape"),
          ("a kicker that wraps", f_kicker_long, "layout"),
          ("the title's two runs on one line", f_title_one_line, "layout"),
          ("a pronoun for a named person", f_pronoun, "words"),
          ("the accent colour on a speaker's name", f_marks, "marks"),
          ("a pronoun for a named person in a TEXT row", f_text_pronoun, "words"),
          ("a string a TEXT row rests on changed", f_text_copied, "text"),
          ("a TEXT row resting on a row not in record.tsv", f_text_rests, "text"),
          ("a quoted run in a TEXT row not in record.tsv", f_text_quote, "text"),
          ("README saying there are no TEXT rows", f_text_none, "text"),
          ("the rows with a document miscounted", f_text_count, "text"),
          ("a note moved back to the kind line", f_note_kind_line, "layout"),
          ("the notes' rule made inline", f_note_inline, "layout"),
          ("the notes drawn in grey", f_note_grey, "marks"),
          ("the notes smaller and lighter than the label", f_note_small, "layout"),
          ("the count's label without its selection", f_count_selection, "count"),
          ("the previous one-entry-per-statement label", f_entry_tail, "count"),
          ("a count of entries that double-counts LH7", f_entry_count, "count"),
          ("the entry count changed in C8", f_entry_claim, "count"),
          ("the count's label saying all seven were said at the hearing", f_count_at_hearing, "count"),
          ("the rows of the written testimony miscounted", f_count_written, "count"),
          ("row 6's second note changed", f_note2_word, "copied"),
          ("row 6's second note not drawn", f_note2_dropped, "figure"),
          ("\"Cortez Masto\" without its span", f_nb_missing, "layout"),
          ("the spans' rule lets them break", f_nb_rule, "layout"),
          ("\"18-fold\" broken over two lines", f_nb_breaks, "layout"),
          ("item 1 not naming LH12 among the entries left out", f_left_out, "limits"),
          ("LH2's \"2024 was a low year.\" not copied", f_limits_lowyear, "limits"),
          ("LH8's \"The State Department disagreed\" not copied", f_limits_state, "limits"),
          ("a copied sentence with no row L.* in record.tsv", f_l_row, "limits"),
          ("a number in LIMITS.md no row of record.tsv holds", f_limits_number, "limits"),
          ("a pronoun put back into a W.* row", f_pronoun_w, "words"),
          ("a pronoun put back into LIMITS.md", f_pronoun_limits, "words"),
          ("a listed string not drawn", f_figure, "figure"),
          ("a file changed after the manifest", f_manifest, "manifest")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default=tempfile.gettempdir())
    a = ap.parse_args()
    os.environ["REPO_FIGURES"] = os.environ.get("REPO_FIGURES") or str(HERE.parent)
    root = Path(tempfile.mkdtemp(prefix="LH14_planted_faults_", dir=a.scratch))
    missed = 0
    for i, (what, plant, expect) in enumerate(FAULTS):
        d = root / f"copy{i}"
        shutil.copytree(HERE, d, ignore=shutil.ignore_patterns("__pycache__"))
        redo = plant(d) if plant else False
        if redo:      # the tables and the spec are made again from the changed input, as a builder would
            subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "make_record.py")], capture_output=True, text=True, check=True)
        check = subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "check.py")], capture_output=True, text=True)
        faulted = [line.split()[0] for line in check.stdout.splitlines() if " FAULT" in line]
        last = check.stdout.strip().splitlines()[-1] if check.stdout.strip() else "no output"
        ok = (check.returncode == 0 and not faulted and last.startswith("check: PASS")) if expect is None else (check.returncode == 1 and expect in faulted and last.startswith("check: FAIL"))
        missed += 0 if ok else 1
        print(f"{'ok    ' if ok else 'MISSED'} {what}: " + ("passes" if expect is None and ok else f"expected a fault in {expect}; faults in: {', '.join(faulted) or 'none'}") + f" [{last}]")
    print(f"planted faults: {'ALL CAUGHT' if not missed else 'MISSED ' + str(missed)} ({len(FAULTS) - 1} faults and a control)")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
