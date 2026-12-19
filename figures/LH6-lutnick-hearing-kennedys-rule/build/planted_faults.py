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


def f_rule_date(d):       # the compliance date changed in the rule's held text
    swap(d / "record/fr-2025-00636.txt", "this rule until May 15,\n2025, except", "this rule until May 12,\n2025, except")
    return False


def f_release_date(d):    # the release's dateline changed in its held text
    swap(d / "record/bis-pr-20250513.txt", "May 13, 2025\n|", "May 16, 2025\n|")
    return False


def f_2026_date(d):       # the 2026 rule's effective date changed in its held text
    swap(d / "record/fr-2026-23529.txt", "effective\nNovember 19, 2026.", "effective\nNovember 18, 2026.")
    return False


def f_number(d):          # a big number that is not the one computed
    swap(d / "build/spec.json", '"number": "0"', '"number": "2"')
    return False


def f_hollow(d):          # a point of the strip drawn hollow (all four are drawn alike)
    swap(d / "build/spec.json", '"key": "R.header",\n   "hollow": false', '"key": "R.header",\n   "hollow": true')
    return False


def f_passage(d):         # a changed word in the highlighted passage of the rule's row
    swap(d / "build/card_template.json", "[[are not required to comply", "[[were not required to comply")
    return True


def f_crop(d):            # other words under the crop's highlight
    swap(d / "record/crop.tsv", "are not required to comply with the changes", "are not required to comply with changes")
    return False


def f_not_heard(d):       # a quoted word that is not in the reading
    swap(d / "build/quotes_spec.tsv", "would not have gotten any advanced Nvidia chips.", "would not have gotten any of the advanced Nvidia chips.")
    return True


def f_unsettled(d):       # words the reading leaves unsettled ("the your"), printed in a quotation of LIMITS.md
    swap(d / "build/quotes_spec.tsv", "\twith a beating heart not to enforce", "\tin the your department with a beating heart not to enforce")
    return True


def f_if(d):              # the senator's "If" inside the quotation marks (heard in 3 of 4 readings)
    swap(d / "build/quotes_spec.tsv", "\tyou had followed that rule, then Megaspeed", "\tIf you had followed that rule, then Megaspeed")
    return True


def f_fit(d):             # the Secretary's 1,700 sentence quoted in LIMITS.md (never inside quotation marks)
    swap(d / "build/LIMITS.template.md", '"{Q_L1}" (row S.L1', '"{Q_L1}, was not, it was really not for a purpose" (row S.L1')
    return True


def f_joint_date(d):      # a changed date in the joint statement's held text
    swap(d / "record/doj-joint-statement-megaspeed.txt", "Tuesday, November 17, 2026", "Tuesday, November 16, 2026")
    return False


def f_pdf_date(d):        # a changed date in the release PDF's held text (C.3)
    swap(d / "record/bis-release-pdf-20250512.txt", "May 12, 2025", "May 13, 2025")
    return False


def f_control(d):         # the negatives' control spelled so that it finds nothing
    swap(d / "build/make_record.py", '("C.n.diffusion", "DIFFUSION", ["DIFFUSION"])', '("C.n.diffusion", "DIFFUSION", ["DIFFUSIONZ"])')
    return True


def f_negative_count(d):  # a count of the negatives that is not the one made again
    swap(d / "record.tsv", "C.n.may15\t0\t", "C.n.may15\t2\t")
    return False


def f_never_bound(d):     # a line saying the rule never bound anyone
    swap(d / "README.md", "One card on the Senate Banking Committee's hearing", "The rule never bound anyone. One card on the Senate Banking Committee's hearing")
    return False


def f_never_applied(d):   # a line saying the rule never applied
    swap(d / "LIMITS.md", "# Limits", "# Limits\n\nThe rule never applied.")
    return False


def f_never_law(d):       # a line saying the rule was never law
    swap(d / "claims.tsv", "\tCARD\t", "\tCARD\tThe rule was never law. ")
    return False


def f_sworn(d):           # "sworn" for the record's "testified"
    swap(d / "LIMITS.md", "Nvidia's general counsel", "Nvidia's general counsel, sworn,")
    return False


def f_party(d):           # the senator's state not that of the member row
    swap(d / "build/spec.json", "Sen. John Kennedy (R-La.)", "Sen. John Kennedy (R-Miss.)")
    return False


def f_marks(d):           # the accent colour on a speaker's name
    swap(d / "figure.html", ".who{font-weight:700;font-size:28px;line-height:1.2;letter-spacing:0.6px;text-transform:uppercase;color:#4a4843}",
         ".who{font-weight:700;font-size:28px;line-height:1.2;letter-spacing:0.6px;text-transform:uppercase;color:#c96442}")
    return False


def f_shape(d):           # a picture too tall
    b = bytearray((d / "figure.png").read_bytes())
    b[20:24] = struct.pack(">I", 3900)
    (d / "figure.png").write_bytes(bytes(b))
    return False


def f_pronoun(d):         # a pronoun for a named person
    with (d / "LIMITS.md").open("a", encoding="utf-8") as fh:
        fh.write("\nThe senator said so in his question.\n")
    return False


def f_kept_word(d):       # a word the repository keeps out
    with (d / "README.md").open("a", encoding="utf-8") as fh:
        fh.write("\nEvery date was " + "verif" + "ied.\n")
    return False


def f_cspan(d):           # a file of the broadcaster's captions held
    (d / "record" / ("cs" + "pan_turns.txt")).write_text("[turn 1] WORDS\n", encoding="utf-8")
    return False


def f_path(d):            # a folder of the maker's machine in a build file
    swap(d / "build/build_card.py", 'dir=os.environ.get("CARD_SCRATCH") or None', 'dir="' + "/" + 'mnt/work/scratch"')
    return False


FAULTS = [("control: nothing planted", None, None),
          ("a changed date in the rule's held text", f_rule_date, "dates"),
          ("a changed date in the release's held text", f_release_date, "dates"),
          ("a changed date in the 2026 rule's held text", f_2026_date, "dates"),
          ("a big number that is not the one computed", f_number, "numbers"),
          ("a point of the strip drawn hollow", f_hollow, "dates"),
          ("a changed word in the highlighted passage", f_passage, "passages"),
          ("other words under the crop's highlight", f_crop, "crop"),
          ("a quoted word not in the reading", f_not_heard, "sound"),
          ("words the reading leaves unsettled, printed", f_unsettled, "sound"),
          ("a quoted \"If\" before \"you had followed\"", f_if, "sound"),
          ("the word fit and the 1,700 sentence quoted", f_fit, "sound"),
          ("a changed date in the joint statement's held text", f_joint_date, "dates"),
          ("a changed date in the release PDF's held text", f_pdf_date, "dates"),
          ("the negatives' control finds nothing", f_control, "negatives"),
          ("a count of the negatives not the one made again", f_negative_count, "negatives"),
          ("sworn for testified", f_sworn, "words"),
          ("a line saying the rule never bound anyone", f_never_bound, "words"),
          ("a line saying the rule never applied", f_never_applied, "words"),
          ("a line saying the rule was never law", f_never_law, "words"),
          ("the senator's state not that of the member row", f_party, "card"),
          ("the accent colour on a speaker's name", f_marks, "marks"),
          ("a picture too tall", f_shape, "shape"),
          ("a pronoun for a named person", f_pronoun, "words"),
          ("a word the repository keeps out", f_kept_word, "words"),
          ("a file of the broadcaster's captions held", f_cspan, "cspan"),
          ("a folder of the maker's machine in a build file", f_path, "paths")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default=tempfile.gettempdir())
    a = ap.parse_args()
    root = Path(tempfile.mkdtemp(prefix="LH6_planted_faults_", dir=a.scratch))
    missed = 0
    for i, (what, plant, expect) in enumerate(FAULTS):
        d = root / f"copy{i}"
        shutil.copytree(HERE, d, ignore=shutil.ignore_patterns("__pycache__"))
        redo = plant(d) if plant else False
        env = dict(os.environ)
        if redo:      # the tables and the spec are made again from the changed spec, as a builder would
            subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "make_record.py")], capture_output=True, text=True)
        out = subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "check.py")], capture_output=True, text=True, env=env).stdout
        faulted = [line.split()[0] for line in out.splitlines() if " FAULT" in line]
        last = out.strip().splitlines()[-1] if out.strip() else "no output"
        ok = (not faulted and "check: PASS" in last) if expect is None else (expect in faulted and "check: FAIL" in last)
        missed += 0 if ok else 1
        print(f"{'ok    ' if ok else 'MISSED'} {what}: " + ("passes" if expect is None and ok else f"expected a fault in {expect}; faults in: {', '.join(faulted) or 'none'}") + f" [{last}]")
    print(f"planted faults: {'ALL CAUGHT' if not missed else 'MISSED ' + str(missed)} ({len(FAULTS) - 1} faults and a control; copies in {root.name} under the scratch folder)")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
