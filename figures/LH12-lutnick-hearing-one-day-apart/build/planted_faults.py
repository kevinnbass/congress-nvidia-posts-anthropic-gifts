#!/usr/bin/env python3
"""Show that build/check.py can fail: copy this entry, plant one fault in the copy, run the copy's check, and see that the
test named for that fault reports it. A control run on an untouched copy must pass.

    python3 -I -B build/planted_faults.py [--scratch FOLDER]

Where a fault is planted in a spec or a build script, the copy's tables are made again first, as a builder would. The copies
are left in the scratch folder (default: the system's temporary folder). The entry itself is not changed.
"""
import argparse, os, shutil, struct, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True


def swap(path, old, new):
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{path.name}: nothing to change: {old[:40]}"
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def f_hearing_word(d):    # a word changed in a quoted hearing line (row 1's first piece and the title)
    swap(d / "build/quotes_spec.tsv", "\tSo this tells the story of complete negligence", "\tSo this tells the story of total negligence")
    return True


def f_stable(d):          # "stable" taken out of LH12-V7 (the committee's captions drop it; the sound gives it)
    swap(d / "build/quotes_spec.tsv", "\tA great, stable relationship with China, where China gets high-end advanced US chips\t\t\t",
         "\tA great relationship with China, where China gets high-end advanced US chips\t\t\t")
    return True


def f_joined(d):          # the two pieces of row 1 joined without the dots
    swap(d / "build/spec.json", 'national security.]]\\" ... \\"A great', 'national security.]] A great')
    return False


def f_post_word(d):       # a word changed in the post's text on the card
    swap(d / "build/spec.json", "policy of unrestricted frontier AI", "policy of unregulated frontier AI")
    return False


def f_apostrophe(d):      # the post's typographic apostrophe drawn straight on the card
    swap(d / "build/spec.json", "isn’t China]], it is", "isn't China]], it is")
    return False


def f_days(d):            # a day count that is not the one computed
    swap(d / "build/spec.json", '"number": "1 day"', '"number": "2 days"')
    return False


def f_strip_date(d):      # a date of the strip changed
    swap(d / "build/spec.json", '"date": "Dec. 18, 2026"', '"date": "Dec. 19, 2026"')
    return False


def f_weight(d):          # the rows' weights made unequal (in the spec, and drawn so)
    swap(d / "build/spec.json", '"quote_id": "P",', '"quote_id": "P",\n   "weight": 600,')
    return False


def f_weight_page(d):     # the rows' weights made unequal on the page alone
    text = (d / "figure.html").read_text(encoding="utf-8")
    i = text.rindex('<div class="said">')
    (d / "figure.html").write_text(text[:i] + '<div class="said" style="font-weight:600">' + text[i + len('<div class="said">'):], encoding="utf-8")
    return False


def f_money_card(d):      # a money figure put on the card
    swap(d / "build/spec.json", '"kicker": "The Lutnick', '"kicker": "$84,000 · The Lutnick')
    return False


def f_held_post(d):       # a held file changed: a word of the post's table
    swap(d / "record/x_post_2134065757109563484.tsv", "leading the world off of a cliff", "leading the world over a cliff")
    return False


def f_held_reading(d):    # a held file changed: a word of the reading of record
    swap(d / "record/sound_reading_of_record_6_lh12.tsv", "So this tells the story of complete negligence", "So this tells the story of utter negligence")
    return False


def f_limits_swap(d):     # LIMITS items swapped (3 and 4)
    t = (d / "build/LIMITS.template.md").read_text(encoding="utf-8").split("\n")
    i3 = next(i for i, l in enumerate(t) if l.startswith("3. ")); i4 = next(i for i, l in enumerate(t) if l.startswith("4. "))
    t[i3], t[i4] = "3. " + t[i4][3:], "4. " + t[i3][3:]
    (d / "build/LIMITS.template.md").write_text("\n".join(t), encoding="utf-8")
    return True


def f_records_show(d):    # words the sound leaves unsettled ("the records show"), quoted in LIMITS.md
    swap(d / "build/quotes_spec.tsv", "\tyou've completely dropped the ball on it\t", "\tthe records show you've completely dropped the ball on it\t")
    return True


def f_ball_on_us(d):      # "on US national security" after "dropping the ball", inside quotation marks
    swap(d / "build/LIMITS.template.md", "(row S.V5b).", "(row S.V5b), and at the end of the round \"dropping the ball on US national security\".")
    return True


def f_reply_quoted(d):    # the reading's note (the second voice) printed as speech inside quotation marks
    swap(d / "build/LIMITS.template.md", "second voice say: {V7_REPLY}", 'second voice say: "{V7_REPLY}"')
    return True


def f_post_date(d):       # the post's created_at changed in its held table
    swap(d / "record/x_post_2134065757109563484.tsv", "Fri Dec 18 23:18:20 +0000 2026", "Sat Dec 19 23:18:20 +0000 2026")
    return False


def f_weekday(d):         # a weekday typed into the title that is not the date's
    swap(d / "build/spec.json", '"Thursday, Sen. Van Hollen to Lutnick', '"Wednesday, Sen. Van Hollen to Lutnick')
    return False


def f_second_missing(d):  # the post's second sentence not printed whole in LIMITS.md
    swap(d / "LIMITS.md", "leading the world off of a cliff.\" (row X.s2)", "leading the world.\" (row X.s2)")
    return False


def f_money_text(d):      # a sum in the text that is not the held row's
    swap(d / "claims.tsv", "84,000 dollars", "48,000 dollars")
    return False


def f_round(d):           # a round length that is not the one counted
    swap(d / "record.tsv", "N.round_seconds\t423\t", "N.round_seconds\t420\t")
    return False


def f_party(d):           # the senator's state not that of the member row
    swap(d / "build/spec.json", "Sen. Chris Van Hollen (D-Md.)", "Sen. Chris Van Hollen (D-Del.)")
    return False


def f_marks(d):           # the accent colour on a speaker's name
    text = (d / "figure.html").read_text(encoding="utf-8")
    i = text.index(".who{"); j = text.index("}", i)
    (d / "figure.html").write_text(text[:i] + text[i:j].replace("color:#4a4843", "color:#c96442") + text[j:], encoding="utf-8")
    return False


def f_shape(d):           # a picture too tall
    b = bytearray((d / "figure.png").read_bytes())
    b[20:24] = struct.pack(">I", 3900)
    (d / "figure.png").write_bytes(bytes(b))
    return False


def f_pronoun(d):         # a pronoun for a named person
    with (d / "LIMITS.md").open("a", encoding="utf-8") as fh:
        fh.write("\nThe senator wrote the post on his own account.\n")
    return False


def f_testified(d):       # "testified" for a senator
    with (d / "README.md").open("a", encoding="utf-8") as fh:
        fh.write("\nThe senator testified at the hearing.\n")
    return False


def f_kept_word(d):       # a word the repository keeps out
    with (d / "README.md").open("a", encoding="utf-8") as fh:
        fh.write("\nEvery date was " + "verif" + "ied.\n")
    return False


def f_cspan(d):           # the other broadcaster's name in a table of the entry
    swap(d / "quotes.tsv", "sound_reading", "C-" + "SPAN_reading")
    return False


def f_path(d):            # a folder of the maker's machine in a build file
    swap(d / "build/build_card.py", 'dir=os.environ.get("CARD_SCRATCH") or None', 'dir="' + "/" + 'mnt/work/scratch"')
    return False


def f_kicker_long(d):     # the long kicker of round 1 back on the page: it wraps to a second line
    swap(d / "figure.html", '<div class="kicker"><span>The Lutnick hearing', '<div class="kicker"><span>Senate Banking · The Lutnick hearing')
    return False


def f_title_one_line(d):  # the title's two runs on one line again (no line break before the accent run)
    swap(d / "figure.html", '</span><br><span class="accent">', '</span><span class="accent">')
    return False


FAULTS = [("control: nothing planted", None, None),
          ("a word changed in a quoted hearing line", f_hearing_word, "sound"),
          ("\"stable\" taken out of LH12-V7", f_stable, "sound"),
          ("the two pieces of row 1 joined without the dots", f_joined, "sound"),
          ("a word changed in the post's text", f_post_word, "post"),
          ("the post's apostrophe changed", f_apostrophe, "post"),
          ("the day count changed", f_days, "numbers"),
          ("a date of the strip changed", f_strip_date, "dates"),
          ("the rows' weights made unequal", f_weight, "rows"),
          ("the rows' weights made unequal on the page", f_weight_page, "rows"),
          ("a money figure put on the card", f_money_card, "numbers"),
          ("a held file changed: the post's table", f_held_post, "inputs"),
          ("a held file changed: the reading of record", f_held_reading, "inputs"),
          ("LIMITS items swapped", f_limits_swap, "limits"),
          ("\"the records show\" inside quotation marks", f_records_show, "sound"),
          ("\"on US national security\" inside quotation marks", f_ball_on_us, "sound"),
          ("the reading's note printed as speech", f_reply_quoted, "sound"),
          ("the post's created_at changed", f_post_date, "inputs"),
          ("a weekday not the date's", f_weekday, "dates"),
          ("the post's second sentence cut in LIMITS.md", f_second_missing, "post"),
          ("a sum in the text not the held row's", f_money_text, "numbers"),
          ("a round length not the one counted", f_round, "numbers"),
          ("the senator's state not that of the member row", f_party, "card"),
          ("the accent colour on a speaker's name", f_marks, "marks"),
          ("a picture too tall", f_shape, "shape"),
          ("a pronoun for a named person", f_pronoun, "words"),
          ("\"testified\" for a senator", f_testified, "words"),
          ("a word the repository keeps out", f_kept_word, "words"),
          ("the other broadcaster's name in a table", f_cspan, "cspan"),
          ("a folder of the maker's machine in a build file", f_path, "paths"),
          ("the long kicker back (it wraps)", f_kicker_long, "layout"),
          ("the title's two runs on one line", f_title_one_line, "layout")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default=tempfile.gettempdir())
    a = ap.parse_args()
    root = Path(tempfile.mkdtemp(prefix="LH12_planted_faults_", dir=a.scratch))
    missed = 0
    for i, (what, plant, expect) in enumerate(FAULTS):
        d = root / f"copy{i}"
        shutil.copytree(HERE, d, ignore=shutil.ignore_patterns("__pycache__"))
        redo = plant(d) if plant else False
        if redo:      # the tables and the spec are made again from the changed spec, as a builder would
            subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "make_record.py")], capture_output=True, text=True)
        out = subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "check.py")], capture_output=True, text=True).stdout
        faulted = [line.split()[0] for line in out.splitlines() if " FAULT" in line]
        last = out.strip().splitlines()[-1] if out.strip() else "no output"
        ok = (not faulted and "check: PASS" in last) if expect is None else (expect in faulted and "check: FAIL" in last)
        missed += 0 if ok else 1
        print(f"{'ok    ' if ok else 'MISSED'} {what}: " + ("passes" if expect is None and ok else f"expected a fault in {expect}; faults in: {', '.join(faulted) or 'none'}") + f" [{last}]")
    print(f"planted faults: {'ALL CAUGHT' if not missed else 'MISSED ' + str(missed)} ({len(FAULTS) - 1} faults and a control; copies in {root.name} under the scratch folder)")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
