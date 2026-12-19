#!/usr/bin/env python3
"""Show that build/check.py can fail: copy this entry, plant one fault in the copy, run the copy's check, and see that the
test named for that fault reports it. A control run on an untouched copy must pass.

    python3 -I -B build/planted_faults.py [--scratch FOLDER]

The copies are left in the scratch folder (default: the system's temporary folder). The entry itself is not changed.
"""
import argparse, shutil, struct, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True


def swap(path, old, new):
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{path.name}: nothing to change"
    path.write_text(text.replace(old, new), encoding="utf-8")


def f_number(d):          # a big number that is not the Secretary's
    swap(d / "build/spec.json", '"number": "658"', '"number": "685"')
    return False


def f_testimony(d):       # the testimony's sentence changed in the held text
    swap(d / "record/Lutnick-Testimony-12-17-26.txt", "There\nwere 658 funerals", "There\nwere 568 funerals")
    return False


def f_label_days(d):      # the label gives the captions' 40 days for the testimony's 45
    swap(d / "build/spec.json", "over the next 45 days", "over the next 40 days")
    return False


def f_unsettled(d):       # words the sound reading leaves unsettled, printed inside the quotation
    swap(d / "build/quotes_spec.tsv", "| terrorists murdered", "| On September 11, 2001, terrorists murdered")
    swap(d / "build/spec.json", "... [[terrorists murdered", "On September 11, 2001, [[terrorists murdered")
    return True


def f_caption(d):         # the caption track's words in place of the words heard
    swap(d / "build/quotes_spec.tsv", "terrorists murdered 658 of my", "terrorists murdered 650 eight of my")
    swap(d / "build/spec.json", "[[terrorists murdered 658 of my", "[[terrorists murdered 650 eight of my")
    return True


def f_no_oath(d):         # the swearing-in taken out of the captions: "under oath" stands on nothing
    swap(d / "record/committee_captions_lines.tsv", "SWEAR YOU IN?", "SEE YOU IN?")
    return False


def f_post(d):            # the senator's row is not the post's sentence
    swap(d / "build/spec.json", "[[No wonder they don't care about our national security.]]", "[[No wonder they do not care about our national security.]]")
    return False


def f_crop(d):            # other words under a crop's highlight
    swap(d / "record/crops.tsv", "So, I will not sit quietly", "I will not sit quietly")
    return False


def f_marks(d):           # the senator's words set heavier too
    swap(d / "build/spec.json", '"quote_id": "K1",', '"quote_id": "K1",\n   "heavy": true,')
    return "card"


def f_shape(d):           # a picture too tall
    b = bytearray((d / "figure.png").read_bytes())
    b[20:24] = struct.pack(">I", 3900)
    (d / "figure.png").write_bytes(bytes(b))
    return False


def f_pronoun(d):         # a pronoun for a named person
    with (d / "LIMITS.md").open("a", encoding="utf-8") as fh:
        fh.write("\nThe Secretary said so in his opening.\n")
    return False


def f_kept_word(d):       # a word the repository keeps out
    with (d / "README.md").open("a", encoding="utf-8") as fh:
        fh.write("\nEvery figure was " + "verif" + "ied.\n")
    return False


def f_cspan(d):           # a file of the broadcaster's captions held
    (d / "record" / ("cs" + "pan_turns.txt")).write_text("[turn 1] WORDS\n", encoding="utf-8")
    return False


def f_path(d):            # a folder of the maker's machine in a build file
    swap(d / "build/build_card.py", 'dir=os.environ.get("CARD_SCRATCH") or None', 'dir="' + "/" + 'mnt/work/scratch"')
    return False


FAULTS = [("control: nothing planted", None, None),
          ("a big number that is not the Secretary's", f_number, "numbers"),
          ("the testimony's sentence changed in the held text", f_testimony, "numbers"),
          ("the label gives the captions' 40 days", f_label_days, "numbers"),
          ("unsettled words inside the quotation", f_unsettled, "sound"),
          ("the caption track's words in place of the words heard", f_caption, "sound"),
          ("the swearing-in taken out of the captions", f_no_oath, "card"),
          ("the senator's row is not the post's sentence", f_post, "passages"),
          ("other words under a crop's highlight", f_crop, "crop"),
          ("the senator's words set heavier too", f_marks, "marks"),
          ("a picture too tall", f_shape, "shape"),
          ("a pronoun for a named person", f_pronoun, "words"),
          ("a word the repository keeps out", f_kept_word, "words"),
          ("a file of the broadcaster's captions held", f_cspan, "cspan"),
          ("a folder of the maker's machine in a build file", f_path, "paths")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default=tempfile.gettempdir())
    a = ap.parse_args()
    root = Path(tempfile.mkdtemp(prefix="LH5_planted_faults_", dir=a.scratch))
    missed = 0
    for i, (what, plant, expect) in enumerate(FAULTS):
        d = root / f"copy{i}"
        shutil.copytree(HERE, d, ignore=shutil.ignore_patterns("__pycache__"))
        redo = plant(d) if plant else False
        if redo:      # the tables are made again from the changed spec, as a builder would
            subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "make_record.py")], capture_output=True, text=True)
        if redo == "card":      # and the page drawn again
            subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "build_card.py"), str(d / "build" / "spec.json"), str(d / "figure")], capture_output=True, text=True, cwd=d)
        out = subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "check.py")], capture_output=True, text=True).stdout
        faulted = [line.split()[0] for line in out.splitlines() if " FAULT" in line]
        last = out.strip().splitlines()[-1] if out.strip() else "no output"
        ok = (not faulted and "check: PASS" in last) if expect is None else (expect in faulted and "check: FAIL" in last)
        missed += 0 if ok else 1
        print(f"{'ok    ' if ok else 'MISSED'} {what}: " + ("passes" if expect is None and ok else f"expected a fault in {expect}; faults in: {', '.join(faulted) or 'none'}") + f" [{last}]")
    print(f"planted faults: {'ALL CAUGHT' if not missed else 'MISSED ' + str(missed)} ({len(FAULTS) - 1} faults and a control; copies in {root})")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
