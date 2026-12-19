#!/usr/bin/env python3
"""Show that build/check.py can fail: copy this entry, plant one fault in the copy, run the copy's check, and see that the
test named for that fault reports it. A control run on an untouched copy must pass.

    python3 -I -B build/planted_faults.py [--scratch FOLDER]

The copies are left in the scratch folder (default: the folder named in CARD_SCRATCH, else the system's temporary folder).
The entry itself is not changed.
"""
import argparse, os, shutil, struct, subprocess, sys, tempfile, zlib
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True


def swap(path, old, new):
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{path.name}: nothing to change: {old}"
    path.write_text(text.replace(old, new), encoding="utf-8")


def f_track_word(d):      # the caption track's word in place of the word heard
    for name in ("build/quotes_spec.tsv", "build/spec.json"):
        swap(d / name, "H20 chip, and ", "H20 chip in ")
    return True


def f_unsettled(d):       # the start of the sentence whose amount the sound does not settle, printed inside the quotation
    swap(d / "build/quotes_spec.tsv", "dollar write-off.\t", "dollar write-off. And the next quarter he wrote off\t")
    swap(d / "build/spec.json", "dollar write-off.]]", "dollar write-off. And the next quarter he wrote off]]")
    return True


def f_minutes(d):         # a distance from the answer that is not the measured one
    swap(d / "build/spec.json", '"3 minutes after that answer"', '"4 minutes after that answer"')
    return False


def f_clock(d):           # a clock time beside a row
    swap(d / "build/spec.json", '"when": "to Sen. Gallego"', '"when": "11:22 AM"')
    return False


def f_panel(d):           # a figure of the panel that is not the filing's
    swap(d / "build/spec.json", '"figure": "$4.0 billion"', '"figure": "$8.0 billion"')
    return False


def f_big(d):             # a big number that is not the filing's
    swap(d / "build/spec.json", '"number": "$4.5 billion"', '"number": "$5.5 billion"')
    return False


def f_negative(d):        # the control of the panel's None taken out of the held filing
    p = d / "record/nvda-10q-20250727.txt"
    t = p.read_text(encoding="utf-8")
    i = t.find("unrestricted customer outside of China")
    assert i > 0
    p.write_text(t[:i] + "unrestricted customer outside the region" + t[i + len("unrestricted customer outside of China"):], encoding="utf-8")
    return False


def f_witness(d):         # the senator's row marked as the witness's
    swap(d / "build/spec.json", '"who": "Sen. Ruben Gallego (D-Ariz.)",', '"who": "Sen. Ruben Gallego (D-Ariz.)", "witness": true,')
    return False


def f_name_colour(d):     # a speaker's name in the accent colour
    swap(d / "figure.html", "color:#4a4843}", "color:#9a3e20}")
    return False


def f_title(d):           # the title's quotation longer than the piece listed for it
    swap(d / "build/spec.json", 'told Lutnick \\"you sold us out, just like Jensen sold us out\\"', 'told Lutnick \\"you sold us out, just like Jensen sold us out, to keep\\"')
    return False


def f_post(d):            # the post's sentence changed on the card
    swap(d / "build/spec.json", "it's clear he had an accomplice.", "it's clear Lutnick was an accomplice.")
    return False


def f_barred(d):          # a barred word in a file of the entry
    with (d / "LIMITS.md").open("a", encoding="utf-8") as fh:
        fh.write("\nThe card was " + "ver" + "ified.\n")
    return False


def f_pronoun(d):         # a third-person pronoun for a named person
    with (d / "LIMITS.md").open("a", encoding="utf-8") as fh:
        fh.write("\nSenator Gallego posted " + "h" + "is sentence the same day.\n")
    return False


def f_path(d):            # a folder of the maker's machine in a build file
    swap(d / "build/build_card.py", 'dir=os.environ.get("CARD_SCRATCH") or None', 'dir="' + "/" + 'mnt/work/scratch"')
    return False


def f_input(d):           # a held filing that is not the copy read
    with (d / "record/nvda-8k-20250415.txt").open("a", encoding="utf-8") as fh:
        fh.write(" ")
    return False


def f_figure(d):          # a string of elements.tsv that the page does not draw
    swap(d / "figure.html", ">None<", ">Nil<")
    return False


def f_shape(d):           # a picture taller than 1.25 times its width
    p = d / "figure.png"
    b = bytearray(p.read_bytes())
    b[20:24] = struct.pack(">I", 3900)
    b[29:33] = struct.pack(">I", zlib.crc32(bytes(b[12:29])) & 0xffffffff)
    p.write_bytes(bytes(b))
    return False


def f_answer_held(d):     # the reader's whole answer held in the entry
    (d / "record" / "2133616967063888160.json").write_text('{"tweet": {}}\n', encoding="utf-8")
    return False


def f_manifest(d):        # a file changed after the manifest was written
    with (d / "REPRODUCE.md").open("a", encoding="utf-8") as fh:
        fh.write("\n")
    return False


FAULTS = [("control: nothing planted", None, None),
          ("the caption track's words in a quotation", f_track_word, "sound"),
          ("words the sound leaves unsettled inside a quotation", f_unsettled, "sound"),
          ("a wrong distance from the answer", f_minutes, "times"),
          ("a clock time beside a row", f_clock, "times"),
          ("a panel figure that is not the filing's", f_panel, "numbers"),
          ("a big number that is not the filing's", f_big, "numbers"),
          ("the negative's control gone from the filing", f_negative, "numbers"),
          ("the senator's row marked as the witness's", f_witness, "marks"),
          ("a speaker's name in the accent colour", f_name_colour, "marks"),
          ("the title's quotation not the piece listed", f_title, "card"),
          ("the post's sentence changed on the card", f_post, "passages"),
          ("a barred word in LIMITS.md", f_barred, "words"),
          ("a pronoun for a named person in LIMITS.md", f_pronoun, "words"),
          ("a folder of the maker's machine in a build file", f_path, "paths"),
          ("a held filing changed", f_input, "inputs"),
          ("a string of elements.tsv not drawn", f_figure, "figure"),
          ("a picture too tall", f_shape, "shape"),
          ("the reader's answer held", f_answer_held, "passages"),
          ("a file changed after the manifest", f_manifest, "manifest")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default=os.environ.get("CARD_SCRATCH") or tempfile.gettempdir())
    a = ap.parse_args()
    root = Path(tempfile.mkdtemp(prefix="LH4_planted_faults_", dir=a.scratch))
    missed = 0
    for i, (what, plant, expect) in enumerate(FAULTS):
        d = root / f"copy{i:02d}"
        shutil.copytree(HERE, d, ignore=shutil.ignore_patterns("__pycache__"))
        if plant and plant(d):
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
