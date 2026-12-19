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


def f_rule_date(d):       # the effective date changed in the rule's held text
    swap(d / "record/fr-2025-19001.txt", "This rule is effective\nSeptember 29, 2025.", "This rule is effective\nSeptember 28, 2025.")
    return False


def f_susp_date(d):       # the first day of the suspension changed in its held text
    swap(d / "record/fr-2025-19846.txt", "effective on\nNovember 10, 2025, and ending", "effective on\nNovember 11, 2025, and ending")
    return False


def f_ext_date(d):        # the extension's end date changed in its held text
    swap(d / "record/fr-2026-22793.txt", "through January\n10, 2027.", "through January\n11, 2027.")
    return False


def f_wh_date(d):         # the fact sheet's first day changed in its held text
    swap(d / "record/wh-factsheet-china-deal.txt", "starting on November 10, 2025, the implementation", "starting on November 12, 2025, the implementation")
    return False


def f_number(d):          # the big number changed to 42 (round 1's number)
    swap(d / "build/spec.json", '"number": "50%"', '"number": "42"')
    return False


def f_number_other(d):    # a big number that is not the rule's figure
    swap(d / "build/spec.json", '"number": "50%"', '"number": "51%"')
    return False


def f_accent_42(d):       # round 1's accent sentence put back in the title
    swap(d / "build/spec.json", "Lutnick's department wrote that rule.\"", "Lutnick's department wrote that rule. It was in effect for 42 days.\"")
    return False


def f_label_42(d):        # the 42 put into the number's label
    swap(d / "build/spec.json", "\": the rule Commerce wrote (", "\": the rule Commerce wrote, in effect for 42 days (")
    return False


def f_label_run(d):       # the label's quotation not a run of the rule's sentence
    swap(d / "build/spec.json", "will itself automatically be subject", "will itself at once be subject")
    return False


def f_hollow(d):          # a point of the strip drawn hollow
    swap(d / "build/spec.json", '"key": "U.phase; W.suspend"', '"key": "U.phase; W.suspend",\n   "hollow": true')
    return False


def f_limits_first(d):    # LIMITS.md without the days in effect as its first item
    swap(d / "LIMITS.md", "1. The rule the title names is not in effect.", "1. The rule the title names was suspended.")
    return False


def f_word(d):            # a word of a quotation changed
    swap(d / "build/quotes_spec.tsv", "We wrote the affiliate rule. The entire administration", "We wrote the affiliates rule. The entire administration")
    return True


def f_joined(d):          # two pieces of a split line joined
    swap(d / "build/LIMITS.template.md", '"I wrote the" ... "{Q_L3B}"', '"I wrote the {Q_L3B}"')
    return True


def f_crop(d):            # a changed word under the crop's highlight
    swap(d / "record/crop.tsv", "Affiliates of Certain Listed Entities |", "Affiliates of Certain Named Entities |")
    return False


def f_unsettled(d):       # words the keeper keeps out ("And so") printed
    swap(d / "build/quotes_spec.tsv", "\tSo we need an affiliate rule", "\tAnd so we need an affiliate rule")
    return True


def f_party(d):           # the chairman's state not that of the member row
    swap(d / "build/spec.json", "Chairman Tim Scott (R-S.C.)", "Chairman Tim Scott (R-N.C.)")
    return False


def f_heavy(d):           # one row's quotation set heavier than the others
    swap(d / "build/spec.json", '"quote_id": "L",', '"quote_id": "L",\n   "heavy": true,')
    return False


def f_marks(d):           # the accent colour on a speaker's name
    swap(d / "figure.html", ".who{font-weight:700;font-size:28px;line-height:1.2;letter-spacing:0.6px;text-transform:uppercase;color:#4a4843}",
         ".who{font-weight:700;font-size:28px;line-height:1.2;letter-spacing:0.6px;text-transform:uppercase;color:#c96442}")
    return False


def f_money(d):           # a money figure that is not the row's
    swap(d / "claims.tsv", "$75,000.00", "$76,000.00")
    return False


def f_shape(d):           # a picture too tall
    b = bytearray((d / "figure.png").read_bytes())
    b[20:24] = struct.pack(">I", 3900)
    (d / "figure.png").write_bytes(bytes(b))
    return False


def f_pronoun(d):         # a pronoun for a named person
    with (d / "LIMITS.md").open("a", encoding="utf-8") as fh:
        fh.write("\nThe chairman said so in his closing.\n")
    return False


def f_kept_word(d):       # a word the repository keeps out
    with (d / "README.md").open("a", encoding="utf-8") as fh:
        fh.write("\nThe Secretary was " + "swo" + "rn.\n")
    return False


def f_cspan(d):           # a file of the broadcaster's captions held
    (d / "record" / ("cs" + "pan_turns.txt")).write_text("[turn 1] WORDS\n", encoding="utf-8")
    return False


def f_path(d):            # a folder of the maker's machine in a build file
    swap(d / "build/build_card.py", 'dir=os.environ.get("CARD_SCRATCH") or None', 'dir="' + "/" + 'mnt/work/scratch"')
    return False


def f_label_opens(d):     # the label without "or more", so that "50%" reads as exactly half
    swap(d / "build/spec.json", '"number_label": "or more owned by listed companies', '"number_label": "owned by listed companies')
    return False


def f_label_since(d):     # round 3's "suspended from" put back in the label
    swap(d / "build/spec.json", "; suspended since Nov. 10, 2025)", "; suspended from Nov. 10, 2025)")
    return False


def f_readme_row(d):      # README names round 3's T8 for the money row
    swap(d / "README.md", "members' totals named in `claims.tsv` T13,", "members' totals named in `claims.tsv` T8,")
    return False


def f_public5_row(d):     # a word changed in the held answers behind the chairman's lines
    swap(d / "record/sound_readings_public_5_lh9_s1.tsv", "join me in cosponsoring this legislation.\t", "join me in sponsoring this legislation.\t")
    return False


def f_s2b_not_public(d):  # sources.tsv S2b saying again that the answers are not public
    swap(d / "sources.tsv", "are held in record/sound_readings_public_5_lh9_s1.tsv (row S10)", "stand in a later table of the keeper's that is not public yet")
    return False


def f_manifest(d):        # a file changed after the manifest was made
    with (d / "REPRODUCE.md").open("a", encoding="utf-8") as fh:
        fh.write("\n")
    return False


FAULTS = [("control: nothing planted", None, None),
          ("a changed date in the rule's held text", f_rule_date, "dates"),
          ("a changed date in the suspension's held text", f_susp_date, "dates"),
          ("a changed date in the extension's held text", f_ext_date, "dates"),
          ("a changed date in the fact sheet's held text", f_wh_date, "dates"),
          ("the big number changed to 42", f_number, "numbers"),
          ("a big number that is not the rule's figure", f_number_other, "numbers"),
          ("round 1's accent sentence put back in the title", f_accent_42, "numbers"),
          ("the 42 put into the number's label", f_label_42, "numbers"),
          ("the label's quotation not a run of the rule's sentence", f_label_run, "numbers"),
          ("LIMITS.md without the days in effect first", f_limits_first, "numbers"),
          ("a point of the strip drawn hollow", f_hollow, "dates"),
          ("a word of a quotation changed", f_word, "sound"),
          ("two pieces of a split line joined", f_joined, "sound"),
          ("a changed word under the crop's highlight", f_crop, "crop"),
          ("words the keeper keeps out, printed", f_unsettled, "sound"),
          ("the chairman's state not that of the member row", f_party, "card"),
          ("a row's quotation set heavier than the others", f_heavy, "marks"),
          ("the accent colour on a speaker's name", f_marks, "marks"),
          ("a money figure not the row's", f_money, "money"),
          ("a picture too tall", f_shape, "shape"),
          ("a pronoun for a named person", f_pronoun, "words"),
          ("a word the repository keeps out", f_kept_word, "words"),
          ("a file of the broadcaster's captions held", f_cspan, "cspan"),
          ("a folder of the maker's machine in a build file", f_path, "paths"),
          ("the label without \"or more\" before \"owned\"", f_label_opens, "numbers"),
          ("round 3's \"suspended from\" in the label", f_label_since, "dates"),
          ("README naming T8 for the money row", f_readme_row, "money"),
          ("a word changed in the held answers behind the chairman's lines", f_public5_row, "inputs"),
          ("sources.tsv S2b saying the answers are not public", f_s2b_not_public, "inputs"),
          ("a file changed after the manifest", f_manifest, "manifest")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default=tempfile.gettempdir())
    a = ap.parse_args()
    root = Path(tempfile.mkdtemp(prefix="LH10_planted_faults_", dir=a.scratch))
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
